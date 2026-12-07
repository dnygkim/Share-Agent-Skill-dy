#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""md 원고 → 문서형 HTML (자기완결 단일 파일)

산출물 형태 확인에서 「HTML」을 고른 단계 가운데 전용 생성 도구가 없는 단계
(A 요구사항 정의 · C Service Flow · D-1 IA · D-2 화면코드 · E-1 · G-1 · G-2 · G-4 · H-2)가 쓴다.
골격 = templates/html/문서형.html · 스타일 = templates/prd-trace/assets/base.css (rules/output-contract.md §3.5)

원고(md)에서 읽는 것
  # 제목                      → 표지 제목(문서명)
  > 제목 바로 아래 인용 줄      → 표지 안내 문장(lead). 「> **기준:** …」 줄은 표지 「기준」 칸
  ## N. 장 이름               → 장(탭 · 목차 이름). 「개정 이력」 장은 id=history, 그 표의 행은 head 수정 이력 주석으로 기록
  ### 소제목 · 표 · 목록 · 문단 · 인용(> = 알림 상자, 「> !」 = 주의 상자) · 코드 블록(mermaid 포함)
주석으로 더하는 것(md 보기에는 안 보인다)
  <!-- head: 장 헤드라인 -->   → 그 장의 큰 제목(없으면 장 이름)
  <!-- note: 무엇 · 범위 · 기준 --> → 장 제목 아래 보조 줄
  <!-- concept: 결론 한 문장 | 근거 한 줄 -->
  <!-- stats: 값|라벨 ; 값|라벨 ; … -->  → 큰 숫자 줄
표기
  표 칸의 **상** · **중** · **하** 처럼 굵게 쓴 낱말은 굵은 글자 그대로 나온다. 칸 안 줄바꿈은 <br>

사용
  python scripts/build_doc.py 원고.md -o 결과.html --service 테스트커머스 --project "쇼핑몰 구축"
      --author 김기획 --date 2026-12-03 --scope 내부 [--version v0.1] [--state 작성] [--basis "…"]
  python scripts/build_doc.py 원고.md --check      # 원고 규칙만 점검
"""
import argparse, html, io, re, sys
from datetime import date
from pathlib import Path


def write_text(path, text, newline="\n"):
    """UTF-8 · LF 고정 쓰기 — Path.write_text(newline=) 는 Python 3.10 부터라 쓰지 않는다(macOS 기본 Python 3.9 호환)."""
    with open(path, "w", encoding="utf-8", newline=newline) as f:
        return f.write(text)


ROOT = Path(__file__).resolve().parent.parent
BASE_CSS = ROOT / "templates" / "prd-trace" / "assets" / "base.css"
FONT = ('<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/'
        'dist/web/variable/pretendardvariable-dynamic-subset.min.css">')
DOC_CSS = """
/* ===== 문서형 보정 — 장을 탭으로 나누지 않고 한 화면에 이어 보여 준다 ===== */
.sec-head h2{text-wrap:balance}
.tbl table{width:100%}
.tbl td b{color:var(--ink)}
.body pre{max-width:100%;overflow-x:auto;padding:var(--s4);background:var(--band);font-size:var(--t-xs);line-height:20px}
.body pre.mermaid{background:none;padding:0;text-align:center}
.body ol{padding-left:var(--s5)}
.step .n.t{font-size:20px;line-height:36px;font-weight:var(--w-b);word-break:keep-all}
@media (max-width:1100px){.page{grid-template-columns:minmax(0,1fr)}.toc{display:none}}
@media print{.bar{position:static}.toc{display:none}.page{display:block}.sec{break-inside:auto}tr{break-inside:avoid}}
"""
MERMAID = ('<script type="module">import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs";'
           'mermaid.initialize({startOnLoad:true,theme:"neutral"});</script>')


def esc(s):
    return html.escape(s, quote=False)


def inline(s):
    """칸 · 문단 안 표기: 백틱 코드 · **굵게** · [글](주소) · <br>"""
    keep = []

    def stash(m):
        keep.append("<code>" + esc(m.group(1)) + "</code>")
        return "\x00%d\x00" % (len(keep) - 1)

    s = re.sub(r"\x60([^\x60]+)\x60", stash, s)
    s = esc(s)
    s = re.sub(r"&lt;br\s*/?&gt;", "<br>", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)",
               r'<a class="ext" href="\2" target="_blank" rel="noopener">\1</a>', s)
    # 문서 ID(REQ-FO-001 · FO-SB-PW-MA-00001 · QA-01)는 가운데에서 줄을 바꾸지 않는다
    s = re.sub(r"(?<![\w/\"=-])([A-Z]{1,5}(?:-[A-Z0-9]+)+)(?![\w\"-])", r'<span class="nw">\1</span>', s)
    # 항목 번호(5-2) · 날짜(2026-12-03)도 가운데에서 줄을 바꾸지 않는다
    s = re.sub(r"(?<![\w/\"=>-])(\d+(?:-\d+)+)(?![\w\"-])", r'<span class="nw">\1</span>', s)
    return re.sub(r"\x00(\d+)\x00", lambda m: keep[int(m.group(1))], s)


def split_row(line):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|") and not line.endswith("\\|"):
        line = line[:-1]
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", line)]


def plain_len(s):
    return len(re.sub(r"[*\x60]|<br\s*/?>", "", s))


def table(rows):
    head, body = rows[0], rows[2:]
    n = len(head)
    # 짧은 칸만 있는 열은 줄바꿈하지 않는다
    nw = [all(plain_len(r[i]) <= 12 and "<br" not in r[i] for r in body if i < len(r)) for i in range(n)]
    out = ['<div class="tbl"><table>', "<thead><tr>" + "".join("<th>%s</th>" % inline(c) for c in head) + "</tr></thead>", "<tbody>"]
    for r in body:
        r = (r + [""] * n)[:n]
        out.append("<tr>" + "".join('<td%s>%s</td>' % (' class="nw"' if nw[i] else "", inline(c)) for i, c in enumerate(r)) + "</tr>")
    out.append("</tbody></table></div>")
    return "\n".join(out)


def blocks(lines):
    """장 본문 줄 → HTML 조각 목록"""
    out, i, n = [], 0, len(lines)
    while i < n:
        ln = lines[i]
        s = ln.strip()
        if not s:
            i += 1
            continue
        m = re.match(r"<!--\s*(concept|stats)\s*:\s*(.*?)\s*-->$", s)
        if m:
            kind, val = m.groups()
            if kind == "concept":
                a, _, b = val.partition("|")
                out.append('<div class="concept"><p>%s</p>%s</div>' % (inline(a.strip()), '<p class="sub">%s</p>' % inline(b.strip()) if b.strip() else ""))
            else:
                cells = []
                for part in val.split(";"):
                    v, _, l = part.partition("|")
                    if v.strip():
                        cells.append('<div class="stat"><div class="v num">%s</div><div class="l">%s</div></div>' % (inline(v.strip()), inline(l.strip())))
                out.append('<div class="stats">%s</div>' % "".join(cells))
            i += 1
            continue
        if s.startswith("<!--"):
            while i < n and "-->" not in lines[i]:
                i += 1
            i += 1
            continue
        if s.startswith("\x60\x60\x60"):
            lang = s[3:].strip()
            j = i + 1
            buf = []
            while j < n and not lines[j].strip().startswith("\x60\x60\x60"):
                buf.append(lines[j])
                j += 1
            code = esc("\n".join(buf))
            out.append('<pre class="mermaid">%s</pre>' % code if lang == "mermaid" else "<pre><code>%s</code></pre>" % code)
            i = j + 1
            continue
        if s.startswith("### "):
            out.append("<h3>%s</h3>" % inline(s[4:].strip()))
            i += 1
            continue
        if s.startswith("#### "):
            out.append("<h3>%s</h3>" % inline(s[5:].strip()))
            i += 1
            continue
        if s.startswith("|") and i + 1 < n and re.match(r"^\s*\|?\s*:?-{2,}", lines[i + 1]):
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                rows.append(split_row(lines[i]))
                i += 1
            out.append(table(rows))
            continue
        if s.startswith(">"):
            buf = []
            while i < n and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip()[1:].strip())
                i += 1
            text = "<br>".join(inline(b) for b in buf if b)
            warn = text.startswith("!")
            out.append('<div class="callout%s">%s</div>' % (" warn" if warn else "", text[1:].strip() if warn else text))
            continue
        m = re.match(r"^(\s*)([-*]|\d+\.)\s+", ln)
        if m:
            tag = "ol" if m.group(2)[0].isdigit() else "ul"
            items = []
            while i < n and re.match(r"^\s*([-*]|\d+\.)\s+", lines[i]):
                items.append(inline(re.sub(r"^\s*([-*]|\d+\.)\s+", "", lines[i]).strip()))
                i += 1
                while i < n and lines[i].startswith("  ") and lines[i].strip() and not re.match(r"^\s*([-*]|\d+\.)\s+", lines[i]):
                    items[-1] += " " + inline(lines[i].strip())
                    i += 1
            out.append("<%s>%s</%s>" % (tag, "".join("<li>%s</li>" % it for it in items), tag))
            continue
        if s == "---":
            i += 1
            continue
        buf = []
        while i < n and lines[i].strip() and not re.match(r"^\s*(#{2,4} |\||>|[-*] |\d+\. |\x60\x60\x60|<!--)", lines[i]):
            buf.append(lines[i].strip())
            i += 1
        if buf:
            out.append("<p>%s</p>" % inline(" ".join(buf)))
        else:
            i += 1
    return out


def parse(md):
    lines = md.replace("\r\n", "\n").split("\n")
    doc = {"title": "", "lead": [], "basis": "", "secs": []}
    i, n = 0, len(lines)
    while i < n and not lines[i].startswith("# "):
        i += 1
    if i < n:
        doc["title"] = lines[i][2:].strip()
        i += 1
    cur = None
    pre = []
    while i < n:
        ln = lines[i]
        m = re.match(r"^## +(.*)$", ln)
        if m:
            name = re.sub(r"^\d+[.)]\s*", "", m.group(1).strip())
            cur = {"name": name, "head": "", "note": "", "lines": []}
            doc["secs"].append(cur)
        elif cur is None:
            pre.append(ln)
        else:
            mm = re.match(r"^\s*<!--\s*(head|note)\s*:\s*(.*?)\s*-->\s*$", ln)
            if mm:
                cur[mm.group(1)] = mm.group(2)
            else:
                cur["lines"].append(ln)
        i += 1
    rest = []
    for ln in pre:
        s = ln.strip()
        if s.startswith(">"):
            t = s[1:].strip()
            mb = re.match(r"^\*\*기준:?\*\*:?\s*(.*)$", t)
            if mb:
                doc["basis"] = mb.group(1).strip()
            elif t:
                doc["lead"].append(t)
        elif s and s != "---":
            rest.append(ln)
    if rest and doc["secs"]:
        doc["secs"][0]["lines"] = rest + [""] + doc["secs"][0]["lines"]
    return doc


def check(doc):
    """원고 점검 — 넘기기 전에 볼 것"""
    warn = []
    if not doc["title"]:
        warn.append("제목(# ) 없음")
    if not doc["secs"]:
        warn.append("장(## ) 없음")
    if not any("개정" in s["name"] for s in doc["secs"]):
        warn.append("「개정 이력」 장 없음")
    for s in doc["secs"]:
        body = [l for l in s["lines"] if l.strip()]
        if not body:
            warn.append("빈 장: %s" % s["name"])
        for k, l in enumerate(s["lines"]):
            if l.strip().startswith("|") and k + 1 < len(s["lines"]) and re.match(r"^\s*\|?\s*:?-{2,}", s["lines"][k + 1]):
                cols = len(split_row(l))
                j = k + 2
                while j < len(s["lines"]) and s["lines"][j].strip().startswith("|"):
                    c = len(split_row(s["lines"][j]))
                    if c != cols:
                        warn.append("표 칸 수 다름(%s): 머리 %d칸 · %d번째 줄 %d칸 — %s" % (s["name"], cols, j - k - 1, c, s["lines"][j].strip()[:40]))
                    j += 1
    return warn


def rev_lines(doc, a, ymd):
    """「개정 이력」 표의 행 → <head> 수정 이력 주석(최신이 위). 표가 없으면 최초 작성 한 줄"""
    out = []
    for s in doc["secs"]:
        if not ("개정" in s["name"] and "이력" in s["name"]):
            continue
        rows = [split_row(l) for l in s["lines"] if l.strip().startswith("|")]
        if len(rows) < 3:
            continue
        head = [c.strip() for c in rows[0]]

        def col(*names):
            for k, c in enumerate(head):
                if any(nm in c for nm in names):
                    return k
            return -1

        cv, cd, cc, ca = col("버전"), col("일자", "날짜"), col("내용"), col("작성자")
        for r in rows[2:]:
            def get(k, r=r):
                return re.sub(r"<br\s*/?>", " ", r[k]).strip() if 0 <= k < len(r) else ""
            day = re.sub(r"\D", "", get(cd))[:8] or ymd
            text = " ".join(x for x in (get(cv), get(cc)) if x).replace("--", "—")
            out.append((day, "  [%s] %s · 수정 페이지: 전체 · 내역: %s" % (day, get(ca) or a.author, text)))
    if not out:
        return "  [%s] %s · 수정 페이지: 전체 · 내역: %s 최초 작성" % (ymd, a.author, doc["title"])
    order = sorted(range(len(out)), key=lambda k: (out[k][0], -k), reverse=True)
    return "\n".join(out[k][1] for k in order)


def build(doc, a):
    css = BASE_CSS.read_text(encoding="utf-8")
    d = a.date
    ymd = d.replace("-", "")
    tabs, toc, secs = [], [], []
    has_mermaid = False
    for k, s in enumerate(doc["secs"], 1):
        sid = "history" if "개정" in s["name"] and "이력" in s["name"] else "s%d" % k
        num = "%02d" % k
        tabs.append('<a class="tab" href="#%s"><span class="tab-n num">%s</span>%s</a>' % (sid, num, esc(s["name"])))
        toc.append('<a href="#%s">%s</a>' % (sid, esc(s["name"])))
        body = blocks(s["lines"])
        has_mermaid = has_mermaid or any('class="mermaid"' in b for b in body)
        note = '<p class="sec-note">%s</p>' % inline(s["note"]) if s["note"] else ""
        secs.append(
            '<section class="sec" id="%s">\n<header class="sec-head"><div><h2>%s</h2><i class="mark" aria-hidden="true"></i>%s</div>'
            '<span class="sec-num num" aria-hidden="true">%s</span></header>\n<div class="body">\n  %s\n</div>\n</section>'
            % (sid, inline(s["head"] or s["name"]), note, num, "\n  ".join(body)))
    run = " · ".join(x for x in (a.service, a.project) if x)
    lead = " ".join(doc["lead"]) or a.lead or ""
    meta = [("버전·상태", "%s · %s" % (a.version, a.state)), ("기준", a.basis or doc["basis"] or "-"),
            ("작성", "%s · %s" % (a.author, d)), ("공유 범위", a.scope)]
    title = doc["title"]
    return """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="revision" content="%(ymd)s">
<!-- ═══ 수정 이력 ═══
%(revs)s
-->
<meta name="robots" content="noindex, nofollow">
<meta name="generator" content="PJT-SI-Lifecycle build_doc.py">
<title>%(title)s — %(service)s</title>
%(font)s
<style>
%(css)s
%(doc_css)s
</style>
</head>
<body>
<header class="cover">
  <div class="in">
    <p class="run">%(run)s</p>
    <h1>%(title)s</h1>
    <i class="mark" aria-hidden="true"></i>
    <p class="lead">%(lead)s</p>
    <dl class="meta">%(meta)s</dl>
  </div>
</header>

<nav class="bar" aria-label="장">
  <div class="in tabs">%(tabs)s</div>
</nav>

<div class="in page">
<main class="doc">

%(secs)s

<footer class="foot">%(service)s · %(title)s — %(author)s, %(date)s</footer>
</main>

<aside class="toc" aria-label="이 문서">
  <p class="toc-h">이 문서</p>
  <nav class="toc-l">%(toc)s</nav>
</aside>
</div>
%(mermaid)s
</body>
</html>
""" % dict(ymd=ymd, revs=rev_lines(doc, a, ymd), author=esc(a.author), title=esc(title), service=esc(a.service), font=FONT, css=css, doc_css=DOC_CSS,
           run=esc(run), lead=inline(lead), date=d,
           meta="".join("<div><dt>%s</dt><dd>%s</dd></div>" % (k, inline(v)) for k, v in meta),
           tabs="".join(tabs), toc="".join(toc), secs="\n".join(secs), mermaid=MERMAID if has_mermaid else "")


def main():
    for st in (sys.stdout, sys.stderr):
        if hasattr(st, "reconfigure"):
            st.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description="md 원고 → 문서형 HTML (전용 생성 도구가 없는 단계의 HTML 형태)")
    p.add_argument("src", help="원고 md")
    p.add_argument("-o", "--out", help="결과 HTML 경로 (기본: 원고와 같은 이름 .html)")
    p.add_argument("--service", default="", help="서비스명")
    p.add_argument("--project", default="", help="사업명")
    p.add_argument("--author", default="", help="작성자")
    p.add_argument("--date", default=date.today().isoformat(), help="작성일자 YYYY-MM-DD (기본 오늘)")
    p.add_argument("--version", default="v0.1")
    p.add_argument("--state", default="작성", help="상태 (작성 · 검토 · 승인)")
    p.add_argument("--basis", default="", help="표지 「기준」 칸 (없으면 원고의 「> **기준:**」 줄)")
    p.add_argument("--scope", default="내부", help="공유 범위")
    p.add_argument("--lead", default="", help="표지 안내 문장 (없으면 원고 제목 아래 인용 줄)")
    p.add_argument("--check", action="store_true", help="원고 규칙만 점검하고 파일은 만들지 않음")
    a = p.parse_args()
    src = Path(a.src)
    doc = parse(src.read_text(encoding="utf-8"))
    warn = check(doc)
    for w in warn:
        print("  주의: " + w)
    if a.check:
        print("점검 끝 — 장 %d개 · 주의 %d건" % (len(doc["secs"]), len(warn)))
        return 1 if warn else 0
    out = Path(a.out) if a.out else src.with_suffix(".html")
    out.parent.mkdir(parents=True, exist_ok=True)
    write_text(out, build(doc, a))
    print("생성 완료: %s (장 %d개 · %d KB)" % (out, len(doc["secs"]), out.stat().st_size // 1024))
    return 0


if __name__ == "__main__":
    sys.exit(main())
