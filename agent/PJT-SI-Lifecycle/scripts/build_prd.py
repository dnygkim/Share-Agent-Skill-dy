#!/usr/bin/env python3
"""build_prd.py — 추적형 PRD 원고(md) 세트를 단일 HTML 한 파일로 만든다.

사용법 (리포 루트 기준):
    python scripts/build_prd.py "output/{slug}/B. PRD/원고"                 # 빌드 (결과는 원고 폴더의 윗 폴더)
    python scripts/build_prd.py "…/원고" -o "…/TCM-AN-PRD-v0.1-20261130.html"
    python scripts/build_prd.py "…/원고" --check                             # 빌드 없이 연결 점검만
    python scripts/build_prd.py "…/원고" --assign-ids                        # 번호 없는 미결 · 내부 정의 · 가정 블록에 번호를 적어 넣고 빌드

원고 폴더에 두는 것 (guides/prd-trace-guide.md 가 정본):
    prd.config.json            표지 · 채널 · 버전
    README.md                  근거 문서 · 다음 단계 · 미결 사항      → 장 「근거」
    01_PRD.md                  PRD 본문 10절 (필수)                  → 장 「PRD」
    01-N_화면상세_{채널}.md      화면별 기능 행 (채널마다 1개)          → 장 「{채널}」
    02_DATA_MODEL.md           데이터 모델                          → 장 「데이터」
    03_REQUIREMENTS.md         요구사항 목록                        → 장 「요구사항」
    04_PROJECT_SPEC.md         프로젝트 스펙                        → 장 「스펙」
    05_POLICY.md               용어 · 공통 기능 · 업무 정책           → 장 「정책」
    06_IA.md                   채널별 메뉴 구조                      → 장 「IA」
    99_HISTORY.md              버전 · 수정 기록                      → 장 「개정 이력」
  없는 원고의 장은 빠진다. 「사용법」 · 「목록」 · 「점검」 장은 빌드가 만든다.

표시 계층(templates/prd-trace/assets/) 은 그대로 넣는다 — 연결 계산 · 목록 · 점검 · 영향 범위 판은
결과 HTML 안의 스크립트가 화면에서 계산한다. 이 스크립트는 원고를 그 스크립트가 읽는 표식
(id · data-t · data-k · data-f …)이 붙은 HTML 로 바꾸고, 같은 규칙으로 연결을 미리 점검한다.

표준 라이브러리만 사용 · Python 3.9 호환.
"""
import glob
import argparse
import fnmatch
import html as htmllib
import json
import re
import sys
import unicodedata
from datetime import date
from pathlib import Path

HARNESS = Path(__file__).resolve().parent.parent
ASSETS = HARNESS / "templates" / "prd-trace" / "assets"
CHANNEL_DOC = "01-*_화면상세_*.md"                             # 채널별 화면 상세 원고 이름 (prd.config.json 에 channels 가 없을 때 이 꼴로 찾는다)


def nfc(s):
    """글자를 NFC(완성형)로 — macOS 가 자모 분리형(NFD)으로 돌려주는 한글 파일 이름을 견주거나 산출물에 적을 때 쓴다."""
    return unicodedata.normalize("NFC", str(s))


def write_text(path, text, newline="\n"):
    """UTF-8 쓰기. 줄바꿈은 LF 고정(newline="" 이면 글자에 든 줄바꿈 그대로) — Path.write_text(newline=) 는 Python 3.10 부터라 쓰지 않는다."""
    with open(path, "w", encoding="utf-8", newline=newline) as f:
        return f.write(text)


def disk_names(folder):
    """폴더 안 파일의 {완성형(NFC) 이름: 디스크의 실제 이름}. 원고를 이름의 정규화 방식(NFC · NFD)과 무관하게 찾는 데 쓴다."""
    names = {}
    try:
        for p in sorted(Path(folder).iterdir(), key=lambda x: x.name):
            if p.is_file() and (nfc(p.name) not in names or p.name == nfc(p.name)):    # 두 표기가 함께 있으면 완성형 이름을 쓴다
                names[nfc(p.name)] = p.name
    except OSError:
        pass
    return names

DEFAULT_DOCS = {
    "prd": "01_PRD.md",
    "requirements": "03_REQUIREMENTS.md",
    "policy": "05_POLICY.md",
    "ia": "06_IA.md",
    "data": "02_DATA_MODEL.md",
    "spec": "04_PROJECT_SPEC.md",
    "readme": "README.md",
    "history": "99_HISTORY.md",
}
# 화면 ID: screen-spec-id 기본 채번(FO-SB-PW-BR-00012 · 접미사 P1/L1/T1/B1) · 채널 글자 + 5자리(F01000)
DEFAULT_SCREEN_PATTERNS = [
    r"[A-Z]{2}-[A-Z]{2}-[A-Z]{2}-[A-Z0-9]{2}-\d{5}(?:[PLTB]\d{1,2})?",
    r"[A-Z]\d{5}",
]
REQ_PATTERN = r"REQ-(?:[A-Z][A-Z0-9]{1,3}-)?\d{3}"
POL_PATTERN = r"POL-[A-Z]{2,4}-\d{2}"
CF_PATTERN = r"CF-[A-Z][A-Z0-9]{1,3}-(?:\d{2}|EX)"
MISC_PATTERN = r"[SMQN]-\d{3}|[DRI]-\d{2}|P-\d|ACT-\d{2}"

EST_HEADERS = ("추정 정책", "추정")
LINK_HEADERS = ("확정 정책", "확정")
COLLECT_COLS = {
    "Q": ["#", "채널", "화면ID", "소절", "확인할 내용", "{PL}", "근거"],
    "N": ["#", "채널", "화면ID", "소절", "정할 내용", "{PL}"],
    "A": ["#", "가정", "위치", "확인"],
}
ASK_COLS = ["답 전 처리", "답 기한"]                          # 블록의 「답 전」 · 「기한」이 모이는 칸 (guides/prd-trace-guide.md §6.1)
REQ_HEAD = ["NO", "ID", "채널", "대분류", "요구사항", "상세 내용", "수용 여부", "확인 주체", "협의 상태"]


def esc(s):
    return htmllib.escape(s, quote=False)


def esc_attr(s):
    return htmllib.escape(s, quote=True)


def plain(s):
    """md 표식을 걷어 낸 글자만 (속성값 · 제목용)."""
    s = re.sub(r"<br\s*/?>", " ", s, flags=re.I)
    s = re.sub(r"\*\*(.+?)\*\*", r"\1", s)
    s = re.sub(r"`([^`]+)`", r"\1", s)
    s = re.sub(r"\\([\\*_`\[\]<>#|~])", r"\1", s)
    return " ".join(s.split())


INLINE_RE = re.compile(r"(\\[\\*_`\[\]<>#|~])|(`[^`]+`)|(<br\s*/?>)|(\*\*(.+?)\*\*)|(\[([^\]]+)\]\(([^)\s]+)\))", re.I)
LINK_OK = re.compile(r"^(https?://|mailto:|#|\./|\.\./|/)")


def inline(text):
    """한 줄 안 표식 → HTML. 그 밖의 글자는 모두 이스케이프한다."""
    out, pos = [], 0
    for m in INLINE_RE.finditer(text):
        out.append(esc(text[pos:m.start()]))
        if m.group(1):                      # 역슬래시로 표식을 글자 그대로 쓰기
            out.append(esc(m.group(1)[1:]))
        elif m.group(2):
            out.append("<code>%s</code>" % esc(m.group(2)[1:-1]))
        elif m.group(3):
            out.append("<br>")
        elif m.group(4):
            inner = m.group(5)
            cls = ' class="k"' if inner.rstrip().endswith((":", "：")) else ""
            out.append("<b%s>%s</b>" % (cls, inline(inner)))
        else:
            label, url = m.group(7), m.group(8)
            if LINK_OK.match(url):          # [버튼](설명) 처럼 주소가 아닌 괄호는 링크로 만들지 않는다
                ext = ' target="_blank" rel="noopener"' if url.startswith("http") else ""
                out.append('<a href="%s"%s>%s</a>' % (esc_attr(url), ext, esc(label)))
            else:
                out.append(esc(m.group(6)))
        pos = m.end()
    out.append(esc(text[pos:]))
    return "".join(out)


# ───────────────────────── 원고(md) → 블록 ─────────────────────────

LIST_RE = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$")
HEAD_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
HR_RE = re.compile(r"^\s*([-*_])(\s*\1){2,}\s*$")
FENCE_RE = re.compile(r"^\s*(```|~~~)\s*([\w-]*)\s*$")


def split_row(line):
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    cells, cur, i, in_code = [], "", 0, False
    while i < len(s):
        c = s[i]
        if c == "\\" and i + 1 < len(s) and s[i + 1] == "|":
            cur += "|"
            i += 2
            continue
        if c == "`":
            in_code = not in_code
        if c == "|" and not in_code:
            cells.append(cur.strip())
            cur = ""
        else:
            cur += c
        i += 1
    cells.append(cur.strip())
    return cells


def is_sep(cells):
    return bool(cells) and all(re.match(r"^:?-+:?$", c.replace(" ", "")) for c in cells)


def starts_block(line):
    s = line.strip()
    return bool(HEAD_RE.match(line) or s.startswith(("|", ">", "<!--")) or LIST_RE.match(line)
                or FENCE_RE.match(line) or HR_RE.match(line))


def parse_blocks(text):
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    blocks, i = [], 0
    while i < len(lines):
        line = lines[i]
        s = line.strip()
        if not s:
            i += 1
            continue
        m = FENCE_RE.match(line)
        if m:
            fence, lang, j, buf = m.group(1), m.group(2), i + 1, []
            while j < len(lines) and not lines[j].strip().startswith(fence):
                buf.append(lines[j])
                j += 1
            blocks.append({"t": "pre", "lang": lang, "text": "\n".join(buf), "line": i + 1})
            i = j + 1
            continue
        if s.startswith("<!--"):
            j, buf = i, [lines[i]]
            while "-->" not in lines[j] and j + 1 < len(lines):
                j += 1
                buf.append(lines[j])
            body = " ".join(buf)
            body = body[body.find("<!--") + 4:body.rfind("-->")].strip()
            dm = re.match(r"^([a-z]+)\s*:\s*(.*)$", body, re.S)
            if dm:
                blocks.append({"t": "dir", "name": dm.group(1), "arg": dm.group(2).strip(), "line": i + 1})
            i = j + 1
            continue
        m = HEAD_RE.match(line)
        if m:
            blocks.append({"t": "h", "level": len(m.group(1)), "text": m.group(2).strip(), "line": i + 1})
            i += 1
            continue
        if HR_RE.match(line):
            blocks.append({"t": "hr", "line": i + 1})
            i += 1
            continue
        if s.startswith("|"):
            j, rows = i, []
            while j < len(lines) and lines[j].strip().startswith("|"):
                rows.append(split_row(lines[j]))
                j += 1
            if len(rows) >= 2 and is_sep(rows[1]):
                header, body = rows[0], rows[2:]
            else:
                header, body = None, rows
            blocks.append({"t": "table", "header": header, "rows": body, "line": i + 1})
            i = j
            continue
        if s.startswith(">"):
            j, paras, cur = i, [], []
            while j < len(lines) and lines[j].strip().startswith(">"):
                inner = re.sub(r"^\s*>\s?", "", lines[j]).strip()
                if inner:
                    cur.append(inner)
                elif cur:
                    paras.append(" ".join(cur))
                    cur = []
                j += 1
            if cur:
                paras.append(" ".join(cur))
            blocks.append({"t": "bq", "paras": paras, "line": i + 1})
            i = j
            continue
        if LIST_RE.match(line):
            j, items = i, []
            while j < len(lines):
                lm = LIST_RE.match(lines[j])
                if lm:
                    items.append([len(lm.group(1).replace("\t", "  ")), lm.group(2), lm.group(3).strip()])
                    j += 1
                elif lines[j].strip() and lines[j][:1] in (" ", "\t") and not starts_block(lines[j]):
                    items[-1][2] += " " + lines[j].strip()
                    j += 1
                else:
                    break
            blocks.append({"t": "ul", "items": items, "line": i + 1})
            i = j
            continue
        buf, j = [s], i + 1
        while j < len(lines) and lines[j].strip() and not starts_block(lines[j]):
            buf.append(lines[j].strip())
            j += 1
        blocks.append({"t": "p", "text": " ".join(buf), "line": i + 1})
        i = j
    return blocks


# ───────────────────────── 빌드 상태 ─────────────────────────

class Build:
    def __init__(self, src, cfg):
        self.src = src
        self.cfg = cfg
        self.errors, self.warns = [], []
        self.nodes = {}            # id → {"t","doc","line","title"}
        self.screens = []          # {"id","name","ch","bd","raw":[…],"rows":n,"rows_nopol":n}
        self.docs_raw = {}         # kind/파일 → (파일명, 원문)
        self.assign = []           # (경로, 줄, 새 ID)
        self.rec_next = {"Q": 0, "N": 0, "A": 0}
        self.req_total = self.req_ok = 0
        self.req_ids = []
        self.req_rejected = set()
        self.ask_used = set()      # 「답 전」 · 「기한」을 적은 블록 종류 (Q · N)
        self.pl = cfg.get("proposal_label") or "제안"
        self.ql = cfg.get("customer_label") or "고객 확인"
        pats = cfg.get("screen_id_patterns") or DEFAULT_SCREEN_PATTERNS
        self.scr_alt = "|".join("(?:%s)" % p for p in pats)
        self.scr_full = re.compile(r"^(?:%s)$" % self.scr_alt)
        self.extra_req = []        # 기본 형식 밖 요구 ID 의 형식 (SFR-\d{3} 등)

    def err(self, msg):
        self.errors.append(msg)

    def warn(self, msg):
        self.warns.append(msg)

    def add_node(self, nid, t, doc, line, title=""):
        if nid in self.nodes:
            first = self.nodes[nid]
            self.err("ID 중복: %s — %s %d줄 · %s %d줄" % (nid, first["doc"], first["line"], doc, line))
            return
        self.nodes[nid] = {"t": t, "doc": doc, "line": line, "title": title}

    def next_rec(self, k):
        self.rec_next[k] += 1
        return "%s-%03d" % (k, self.rec_next[k])

    @property
    def rx_source(self):
        parts = [REQ_PATTERN] + self.extra_req + [POL_PATTERN, CF_PATTERN,
                                                   "(?:%s)(?:~(?:%s))?" % (self.scr_alt, self.scr_alt), MISC_PATTERN]
        return "|".join(parts)


# ───────────────────────── 블록 → HTML ─────────────────────────

BLK_ID_RE = re.compile(r"^\[([QNA])-(\d{1,3})\]\s*")
BLK_LABELS = [
    ("Q", re.compile(r"^(?:\*\*)?미결(?:\s*\([^)]*\))?\s*[:：](?:\*\*)?\s*")),
    ("N", re.compile(r"^(?:\*\*)?내부 정의(?: 필요)?\s*[:：](?:\*\*)?\s*")),
    ("A", re.compile(r"^(?:\*\*)?(?:⚠️?\s*)?가정\s*[:：](?:\*\*)?\s*")),
    ("X", re.compile(r"^(?:\*\*)?메모\s*[:：](?:\*\*)?\s*")),
]


def parse_blk(text):
    """블록 인용 첫 문단 → (종류, 적어 둔 번호 또는 None, 나머지) · 표식이 없으면 None."""
    explicit = None
    m = BLK_ID_RE.match(text)
    rest = text
    if m:
        explicit = "%s-%03d" % (m.group(1), int(m.group(2)))
        rest = text[m.end():]
    for k, rx in BLK_LABELS:
        lm = rx.match(rest)
        if lm:
            if explicit and explicit[0] != k:
                return None
            return k, explicit, rest[lm.end():]
    return None


def split_fields(rest, labels):
    """「본문 / 제안: … / 근거: …」 → (본문, [(라벨, 값)…])  라벨이 붙은 조각에서만 나눈다."""
    pat = re.compile(r"\s/\s(?:\*\*)?(%s)\s*[:：](?:\*\*)?\s*" % "|".join(re.escape(x) for x in labels))
    parts = pat.split(rest)
    main, fields = parts[0].strip(), []
    for i in range(1, len(parts) - 1, 2):
        fields.append((parts[i], parts[i + 1].strip()))
    return main, fields


class Renderer:
    def __init__(self, build, kind, fname, channel=None, tab=""):
        self.b = build
        self.kind = kind
        self.fname = fname
        self.ch = channel or {}
        self.tab = tab
        self.out = []
        self.h2 = ""
        self.bd = ""
        self.scr = None
        self.sub = None
        self.node_open = False
        self.ent_seq = 0
        self.expect_meta = False
        self.pending = None           # collect 지시문 대기
        self.first_p = True

    # ── 닫기 ──
    def close_sub(self):
        if self.sub:
            self.out.append("</section>")
            self.sub = None

    def close_scr(self):
        self.close_sub()
        if self.scr:
            self.out.append("</section>")
            self.scr = None

    def close_node(self):
        if self.node_open:
            self.out.append("</section>")
            self.node_open = False

    def close_all(self):
        self.close_scr()
        self.close_node()

    def flush_collect(self):
        if self.pending:
            k, cols = self.pending
            self.pending = None
            self.out.append('<div class="collect" data-k="%s" data-cols="%s"></div>' % (k, esc_attr("|".join(cols))))

    # ── 표 ──
    def table(self, header, rows, cls="", row_attr=None, nw=()):
        n = len(header) if header else max((len(r) for r in rows), default=0)
        h = ["<table%s>" % (' class="%s"' % cls if cls else "")]
        if header:
            h.append("<thead><tr>%s</tr></thead>" % "".join("<th>%s</th>" % inline(c) for c in header))
        h.append("<tbody>")
        for i, r in enumerate(rows):
            r = list(r) + [""] * (n - len(r))
            if len(r) > n:
                r = r[:n - 1] + [" | ".join(r[n - 1:])]
            attrs = row_attr(i, r) if row_attr else ""
            tds = "".join("<td%s>%s</td>" % (' class="nw"' if j in nw else "", inline(c)) for j, c in enumerate(r))
            h.append("<tr%s>%s</tr>" % (attrs, tds))
        h.append("</tbody></table>")
        return "\n".join(h)

    # ── 화면 상세 ──
    def open_scr(self, text, line):
        parts = text.split(None, 1)
        sid = parts[0]
        name = parts[1].strip() if len(parts) > 1 else ""
        if not self.b.scr_full.match(sid):
            self.b.err("%s %d줄: 화면 제목은 「### {화면ID} {화면명}」 — 화면 ID 형식이 아님: %s" % (self.fname, line, sid))
        self.b.add_node(sid, "scr", self.fname, line, plain(name))
        info = {"id": sid, "name": plain(name), "ch": self.ch.get("code", ""), "bd": self.bd,
                "raw": [text], "rows": 0, "rows_nopol": 0, "subs": 0, "seq": {}, "blk": {}}
        self.b.screens.append(info)
        self.scr = info
        self.expect_meta = True
        self.out.append('<section class="scr" id="%s" data-t="scr" data-ch="%s" data-bd="%s" data-name="%s">'
                        % (esc_attr(sid), esc_attr(info["ch"]), esc_attr(self.bd), esc_attr(info["name"])))
        self.out.append("<h3>%s %s</h3>" % (esc(sid), inline(name)))

    def open_sub(self, text, line):
        m = re.match(r"^(\d+)[.)]\s*(.*)$", text)
        self.scr["subs"] += 1
        num = m.group(1) if m else str(self.scr["subs"])
        # 제목 끝의 꼬리표만 떼어 낸다 — [결제하기] 같은 버튼 이름은 제목의 일부다
        allowed = {"[고객 확인]", "[내부 정의]", "[확정]", "[%s]" % self.b.ql}
        tm = re.match(r"^(.*?)((?:\s*\[[^\]]+\])+)\s*$", text)
        title, tags = text, []
        if tm:
            found = re.findall(r"\[[^\]]+\]", tm.group(2))
            if tm.group(1).strip() and all(t in allowed for t in found):
                title, tags = tm.group(1).strip(), found
        sub_id = "%s-%s" % (self.scr["id"], num)
        self.b.add_node(sub_id, "sub", self.fname, line, plain(title))
        self.sub = {"id": sub_id, "n": num, "title": plain(re.sub(r"^\d+[.)]\s*", "", title))}
        self.out.append('<section class="sub" id="%s" data-t="sub">' % esc_attr(sub_id))
        self.out.append("<h4>%s%s</h4>" % (inline(title), "".join(' <span class="tg">%s</span>' % esc(t) for t in tags)))

    def scope_n(self):
        return self.sub["n"] if self.sub else "0"

    def rows_table(self, blk):
        header, rows = list(blk["header"]), [list(r) for r in blk["rows"]]
        est_i = [i for i, h in enumerate(header) if h.strip() in EST_HEADERS]
        link_i = [i for i, h in enumerate(header) if h.strip() in LINK_HEADERS]
        drop = set(est_i + link_i)
        keep = [i for i in range(len(header)) if i not in drop]
        n, sid = self.scope_n(), self.scr["id"]
        seq = self.scr["seq"]

        def ids(cell):
            return " ".join(x for x in re.split(r"[,\s]+", plain(cell)) if x and x != "-")

        attrs_by_row, new_rows = [], []
        for r in rows:
            r = r + [""] * (len(header) - len(r))
            seq[n] = seq.get(n, 0) + 1
            rid = "%s-%s-%02d" % (sid, n, seq[n])
            self.b.add_node(rid, "row", self.fname, blk["line"], plain(r[keep[0]]) if keep else "")
            est = " ".join(ids(r[i]) for i in est_i).strip()
            link = " ".join(ids(r[i]) for i in link_i).strip()
            a = ' id="%s" data-t="row"' % esc_attr(rid)
            if est:
                a += ' data-est="%s"' % esc_attr(est)
            if link:
                a += ' data-link="%s"' % esc_attr(link)
            attrs_by_row.append(a)
            body = [r[i] for i in keep]
            new_rows.append(body)
            self.scr["rows"] += 1
            if not (est or link or re.search("%s|%s" % (POL_PATTERN, CF_PATTERN), " ".join(body))):
                self.scr["rows_nopol"] += 1
        return self.table([header[i] for i in keep], new_rows, "rows", lambda i, r: attrs_by_row[i])

    def blk_block(self, blk):
        parsed = parse_blk(blk["paras"][0]) if blk["paras"] else None
        if not parsed:
            return None
        k, explicit, rest = parsed
        pl = self.b.pl
        labels = {"Q": ["제안", pl, "답 전", "기한", "근거"], "N": ["제안", pl, "답 전", "기한"], "A": ["확인"], "X": []}[k]
        main, fields = split_fields(rest, labels) if labels else (rest, [])
        got = {}
        for lbl, val in fields:
            got[pl if lbl in ("제안", pl) else lbl] = val
        if got.get("답 전") or got.get("기한"):
            self.b.ask_used.add(k)
        n, sid = self.scope_n(), self.scr["id"]
        key = (n, k)
        self.scr["blk"][key] = self.scr["blk"].get(key, 0) + 1
        blk_id = "%s-%s-%s%d" % (sid, n, k, self.scr["blk"][key])
        rec_id = None
        if k in "QNA":
            rec_id = explicit
            if not rec_id:
                rec_id = self.b.next_rec(k)
                self.b.assign.append((self.fname, blk["line"], rec_id))
        self.b.add_node(blk_id, "blk", self.fname, blk["line"], plain(main))
        head = {"Q": '<b class="k kq">미결(%s):</b>' % esc(self.b.ql), "N": '<b class="k">내부 정의 필요:</b>',
                "A": '<b class="k">⚠️ 가정:</b>', "X": '<b class="k">메모:</b>'}[k]
        p = head + " " + inline(main)
        for lbl in ([pl, "답 전", "기한", "근거"] if k == "Q" else [pl, "답 전", "기한"] if k == "N" else ["확인"] if k == "A" else []):
            if lbl in got:
                p += ' / <b class="k k2">%s:</b> %s' % (esc(lbl), inline(got[lbl]))
        h = ['<blockquote id="%s" data-t="blk" data-k="%s"%s class="blk"><p>%s</p>%s</blockquote>'
             % (esc_attr(blk_id), k, ' data-rec="%s"' % rec_id if rec_id else "", p,
                "".join("<p>%s</p>" % inline(x) for x in blk["paras"][1:]))]
        if rec_id:
            self.b.add_node(rec_id, "rec", self.fname, blk["line"], plain(main))
            chl = (self.ch.get("code", "") + (" " + self.bd if self.bd else "")).strip() or "-"
            sub_t = ("%s. %s" % (self.sub["n"], self.sub["title"])) if self.sub else "-"
            if k == "Q":
                f = [("채널", esc(chl)), ("화면ID", esc(sid)), ("소절", esc(sub_t)), ("확인할 내용", inline(main)),
                     (pl, inline(got.get(pl, "-"))), ("답 전 처리", inline(got.get("답 전", "-"))),
                     ("답 기한", inline(got.get("기한", "-"))), ("근거", inline(got.get("근거", "-")))]
            elif k == "N":
                f = [("채널", esc(chl)), ("화면ID", esc(sid)), ("소절", esc(sub_t)), ("정할 내용", inline(main)),
                     (pl, inline(got.get(pl, "-"))), ("답 전 처리", inline(got.get("답 전", "-"))),
                     ("답 기한", inline(got.get("기한", "-")))]
            else:
                where = " ".join(x for x in (self.tab, sid, sub_t if sub_t != "-" else "개요") if x)
                f = [("가정", inline(main)), ("위치", esc(where)), ("확인", inline(got.get("확인", "미확인")))]
            h.append('<div class="rec" id="%s" data-t="rec" data-k="%s" data-blk="%s">%s</div>'
                     % (rec_id, k, esc_attr(blk_id),
                        "".join('<span data-f="%s">%s</span>' % (esc_attr(n2), v) for n2, v in f)))
        return "\n".join(h)

    # ── PRD 본문: 모음 목록 ──
    def collect_table(self, blk):
        k, cols = self.pending
        self.pending = None
        header = [c.strip() for c in blk["header"]]
        cols = ["#"] + header[1:]
        gone = [c for c in ASK_COLS if c not in cols]
        if k in self.b.ask_used and gone:
            self.b.warn("%s %d줄: 블록에 적은 「답 전」 · 「기한」이 이 모음 표에 미표시 — 머리글에 추가할 칸: %s" % (self.fname, blk["line"], " · ".join(gone)))
        recs = []
        for r in blk["rows"]:
            r = list(r) + [""] * (len(header) - len(r))
            raw = plain(r[0])
            m = re.match(r"^(?:%s-)?(\d{1,3})$" % k, raw)
            if not m:
                self.b.err("%s %d줄: 모음 목록 첫 칸은 %s-001 형식 — %s" % (self.fname, blk["line"], k, raw))
                continue
            rid = "%s-%03d" % (k, int(m.group(1)))
            self.b.add_node(rid, "rec", self.fname, blk["line"], plain(r[1]) if len(r) > 1 else "")
            recs.append('<div class="rec" id="%s" data-t="rec" data-k="%s">%s</div>'
                        % (rid, k, "".join('<span data-f="%s">%s</span>' % (esc_attr(header[i]), inline(r[i]))
                                           for i in range(1, len(header)))))
        return '<div class="collect" data-k="%s" data-cols="%s">%s</div>' % (k, esc_attr("|".join(cols)), "".join(recs))

    # ── 요구사항 ──
    def reqs_table(self, blk):
        b = self.b
        cols = {plain(h): i for i, h in enumerate(blk["header"])}

        def col(*names):
            for nm in names:
                if nm in cols:
                    return cols[nm]
            return None

        ix = {"id": col("ID"), "ch": col("채널"), "cat": col("대분류", "분류"), "name": col("요구사항", "요구사항명"),
              "det": col("상세 내용", "상세", "내용"), "acc": col("수용 여부", "수용"), "own": col("확인 주체"),
              "st": col("협의 상태", "거절 협의 상태", "비고")}
        ch_map = dict(b.cfg.get("requirement_channels") or {})
        for c in b.cfg.get("channels") or []:
            ch_map.setdefault(c.get("name", ""), c.get("code", ""))
            ch_map.setdefault(c.get("code", ""), c.get("code", ""))
        groups, order = {}, []
        for r in blk["rows"]:
            r = list(r) + [""] * (len(blk["header"]) - len(r))

            def g(key):
                return r[ix[key]] if ix[key] is not None else ""
            rid = plain(g("id"))
            if not rid:
                continue
            ch = plain(g("ch")) or "공통"
            if ch not in groups:
                groups[ch] = []
                order.append(ch)
            groups[ch].append((rid, r, g))
        h = ['<table class="reqs"><thead><tr>%s</tr></thead><tbody>' % "".join("<th>%s</th>" % x for x in REQ_HEAD)]
        no = 0
        req_rx = re.compile(r"^(?:%s)$" % REQ_PATTERN)
        for ch in order:
            h.append('<tr class="grp"><td colspan="9">%s · %d건</td></tr>' % (esc(ch), len(groups[ch])))
            code = ch_map.get(ch) or ("CM" if ch.startswith("공통") else (re.sub(r"[^A-Za-z]", "", ch)[:2].upper() or "XX"))
            for rid, r, _ in groups[ch]:
                def g(key, r=r):
                    return r[ix[key]] if ix[key] is not None else ""
                no += 1
                acc = plain(g("acc")) or "수용"
                rejected = bool(re.search("비수용|미수용|제외|불수용", acc))
                b.add_node(rid, "req", self.fname, blk["line"], plain(g("name")))
                b.req_ids.append(rid)
                b.req_total += 1
                if rejected:
                    b.req_rejected.add(rid)
                else:
                    b.req_ok += 1
                if not req_rx.match(rid):
                    shape = re.sub(r"\d+", lambda m: r"\d{%d}" % len(m.group(0)), re.escape(rid).replace("\\-", "-"))
                    if shape not in b.extra_req:
                        b.extra_req.append(shape)
                h.append('<tr id="%s" data-t="req" data-v="%s" data-ch="%s" data-a="-" data-o="-">'
                         '<td>%d</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td class="det">%s</td><td>%s</td><td>%s</td><td>%s</td></tr>'
                         % (esc_attr(rid), "no" if rejected else "ok", esc_attr(code), no, esc(rid), esc(ch),
                            inline(g("cat")), inline(g("name")), render_det(g("det")), esc(acc),
                            inline(g("own")) or "-", inline(g("st"))))
        h.append("</tbody></table>")
        return "\n".join(h)

    # ── 본 처리 ──
    def render(self, blocks):
        b, kind = self.b, self.kind
        for blk in blocks:
            t = blk["t"]
            if self.pending and not (t == "table" and blk["header"]):
                self.flush_collect()
            if self.scr and t != "h":
                self.scr["raw"].append(json.dumps(blk, ensure_ascii=False))
            if t == "h":
                lv, text = blk["level"], blk["text"]
                if lv <= 2:
                    self.close_all()
                    if lv == 2:
                        self.h2 = plain(text)
                        if kind == "screens":
                            m = re.match(r"^묶음\s*(\S+)", self.h2)
                            self.bd = m.group(1) if m else ("공통" if self.h2.startswith("공통") else "")
                    self.out.append("<h%d>%s</h%d>" % (lv, inline(text), lv))
                elif lv == 3 and kind == "screens":
                    self.close_scr()
                    self.open_scr(text, blk["line"])
                elif lv == 3 and kind == "data" and "엔티티" in self.h2:
                    self.close_node()
                    self.ent_seq += 1
                    eid = "E-%02d" % self.ent_seq
                    name = re.sub(r"^\d+(?:-\d+)*[.)]?\s*", "", plain(text))
                    b.add_node(eid, "ent", self.fname, blk["line"], name)
                    self.out.append('<section class="node" id="%s" data-t="ent" data-name="%s">' % (eid, esc_attr(name)))
                    self.out.append("<h3>%s</h3>" % inline(text))
                    self.node_open = True
                elif lv == 4 and kind == "screens" and self.scr:
                    self.close_sub()
                    self.expect_meta = False
                    self.open_sub(text, blk["line"])
                else:
                    if lv == 3:
                        self.close_node()
                    self.out.append("<h%d>%s</h%d>" % (lv, inline(text), lv))
            elif t == "p":
                cls = ' class="src"' if (kind == "requirements" and self.first_p) else ""
                self.first_p = False
                self.out.append("<p%s>%s</p>" % (cls, inline(blk["text"])))
            elif t == "ul":
                li = []
                for ind, marker, text in blk["items"]:
                    a = ""
                    if marker[0].isdigit():
                        a += ' data-m="%s"' % esc_attr(marker.replace(")", "."))
                    if ind >= 2:
                        a += ' data-ind="%d"' % min(ind, 5)
                    li.append("<li%s>%s</li>" % (a, inline(text)))
                self.out.append('<ul class="md">%s</ul>' % "".join(li))
            elif t == "bq":
                done = self.blk_block(blk) if (kind == "screens" and self.scr) else None
                self.out.append(done or "<blockquote>%s</blockquote>" % "".join("<p>%s</p>" % inline(x) for x in blk["paras"]))
            elif t == "pre":
                self.out.append('<pre data-lang="%s">%s</pre>' % (esc_attr(blk["lang"]), esc(blk["text"])))
            elif t == "hr":
                self.out.append("<hr>")
            elif t == "dir":
                if blk["name"] == "collect" and kind == "prd":
                    parts = [x.strip() for x in blk["arg"].split("|")]
                    k = parts[0].upper()
                    if k not in COLLECT_COLS:
                        b.err("%s %d줄: collect 종류는 Q · N · A — %s" % (self.fname, blk["line"], k))
                    else:
                        cols = [c for c in parts[1:] if c]
                        if not cols:                                     # 「답 전」 · 「기한」을 쓴 원고에만 두 칸을 더한다 — 안 쓴 원고의 표는 그대로
                            i = COLLECT_COLS[k].index("{PL}") + 1 if k in b.ask_used else 0
                            cols = COLLECT_COLS[k][:i] + ASK_COLS + COLLECT_COLS[k][i:] if i else COLLECT_COLS[k]
                        self.pending = (k, [b.pl if c == "{PL}" else c for c in cols])
            elif t == "table":
                self.out.append(self.table_block(blk))
        self.flush_collect()
        self.close_all()
        return "\n".join(self.out)

    def table_block(self, blk):
        b, kind, header, rows = self.b, self.kind, blk["header"], blk["rows"]
        hp = [plain(x) for x in header] if header else []
        if kind == "prd" and self.pending and header:
            return self.collect_table(blk)
        if kind == "screens" and self.scr:
            if self.expect_meta and header and len(header) == 2:
                self.expect_meta = False
                return self.table(header, rows, "scr-meta", lambda i, r: ' data-f="%s"' % esc_attr(plain(r[0])))
            self.expect_meta = False
            if header and "규칙" in hp:
                return self.rows_table(blk)
        if kind == "requirements" and header:
            if "ID" in hp and ("요구사항" in hp or "요구사항명" in hp):
                return self.reqs_table(blk)
            if hp and hp[0] == "버전":
                return self.table(header, rows, "hist", nw=(0, 1))
        if kind == "history" and header:
            if hp[0] == "버전":
                return self.table(header, rows, "hist", nw=(0, 1))
            if hp[0] in ("날짜", "일자"):
                return self.table(header, rows, "log", nw=(0,))

        def attr(i, r):
            first = plain(r[0]) if r else ""
            if kind == "policy":
                if re.match(r"^(?:%s)$" % POL_PATTERN, first):
                    b.add_node(first, "pol", self.fname, blk["line"], plain(r[1]) if len(r) > 1 else "")
                    return ' id="%s" data-t="pol"' % first
                if re.match(r"^(?:%s)$" % CF_PATTERN, first):
                    b.add_node(first, "cf", self.fname, blk["line"], plain(r[1]) if len(r) > 1 else "")
                    return ' id="%s" data-t="cf"' % first
                if len(hp) > 2 and hp[2] == "용어" and first.isdigit():
                    gid = "G-%02d" % int(first)
                    b.add_node(gid, "term", self.fname, blk["line"], plain(r[2]))
                    return ' id="%s" data-t="term"' % gid
            if kind == "prd":
                if re.match(r"^[DRI]-\d{2}$", first):
                    b.add_node(first, "item", self.fname, blk["line"], plain(r[1]) if len(r) > 1 else "")
                    return ' id="%s" data-t="item"' % first
                if re.match(r"^ACT-\d{2}$", first):
                    b.add_node(first, "act", self.fname, blk["line"], plain(r[-1]))
                    return ' id="%s" data-t="act"' % first
            if kind == "spec" and "테스트" in self.h2 and first.isdigit():
                tid = "TS-%02d" % int(first)
                b.add_node(tid, "test", self.fname, blk["line"], plain(r[1]) if len(r) > 1 else "")
                return ' id="%s" data-t="test"' % tid
            return ""
        return self.table(header, rows, "", attr)


def render_det(text):
    """요구사항 「상세 내용」 칸: <br> 로 나눈 줄 — 「- 」 항목 · 「# 」 날짜·결정 라벨 · 「! 」 전제조건 · 「> 」 참조."""
    out, ul = [], []

    def flush():
        if ul:
            out.append("<ul>%s</ul>" % "".join("<li>%s</li>" % x for x in ul))
            del ul[:]
    for seg in re.split(r"<br\s*/?>", text, flags=re.I):
        seg = seg.strip()
        if not seg:
            continue
        if seg.startswith("# "):
            flush()
            out.append('<div class="lb">%s</div>' % inline(seg[2:]))
        elif seg.startswith("! "):
            flush()
            out.append('<div class="lb flag">%s</div>' % inline(seg[2:]))
        elif seg.startswith("> "):
            flush()
            out.append('<div class="ref">%s</div>' % inline(seg[2:]))
        else:
            ul.append(inline(re.sub(r"^[-·•]\s+", "", seg)))
    flush()
    return "".join(out)


# ───────────────────────── IA 장 ─────────────────────────

def render_ia(build, fname, blocks):
    out, chans, cur, intro_done = [], [], None, False
    for blk in blocks:
        if blk["t"] == "h" and blk["level"] == 1:
            continue
        if blk["t"] == "h" and blk["level"] == 2:
            cur = {"title": blk["text"], "table": None, "extra": []}
            chans.append(cur)
            intro_done = True
        elif cur is not None and blk["t"] == "table" and blk["header"] and cur["table"] is None:
            cur["table"] = blk
        elif not intro_done:
            if blk["t"] == "p":
                out.append('<p class="src">%s</p>' % inline(blk["text"]))
            elif blk["t"] == "ul":
                out.append('<ul class="md">%s</ul>' % "".join("<li>%s</li>" % inline(x[2]) for x in blk["items"]))
        elif cur is not None and blk["t"] == "p":
            cur["extra"].append("<p>%s</p>" % inline(blk["text"]))
    grid, tables = [], []
    for ch in chans:
        tb = ch["table"]
        if not tb:
            build.warn("%s: 「%s」 아래에 표가 없음" % (fname, plain(ch["title"])))
            continue
        hp = [plain(x) for x in tb["header"]]
        depth_i = [i for i, x in enumerate(hp) if re.match(r"^(?:\d\s*Depth|Depth\s*\d)$", x, re.I)]
        id_i = next((i for i, x in enumerate(hp) if x.replace(" ", "") in ("화면ID",)), None)
        type_i = next((i for i, x in enumerate(hp) if x.replace(" ", "") in ("화면유형", "화면타입")), None)
        no_i = next((i for i, x in enumerate(hp) if x.rstrip(".").lower() == "no"), None)
        if not depth_i or id_i is None:
            build.err("%s %d줄: IA 표는 「No · 1Depth … · 화면 ID · 화면 유형」 열이 필요" % (fname, tb["line"]))
            continue
        root, prev, count, rows = {"kids": []}, [], 0, []
        for r in tb["rows"]:
            r = list(r) + [""] * (len(hp) - len(r))
            names = [plain(r[i]) for i in depth_i]
            path = []
            for d, nm in enumerate(names):
                if nm:
                    path.append(nm)
                elif any(names[d + 1:]):
                    path.append(prev[d] if d < len(prev) else "")
                else:
                    break
            if not path:
                continue
            prev = path
            node = root
            for nm in path:
                if node["kids"] and node["kids"][-1]["name"] == nm:
                    node = node["kids"][-1]
                else:
                    child = {"name": nm, "kids": [], "id": "", "type": ""}
                    node["kids"].append(child)
                    node = child
            sid = plain(r[id_i])
            stype = plain(r[type_i]) if type_i is not None else ""
            if sid and sid != "-":
                node["id"], node["type"] = sid, stype
                count += 1
            rows.append((plain(r[no_i]) if no_i is not None else "", path, names, sid if sid != "-" else "", stype))

        def id_html(sid):
            if not sid:
                return ""
            if sid in build.nodes:
                return '<a class="ia-id" href="#%s">%s</a>' % (esc_attr(sid), esc(sid))
            return '<span class="ia-id">%s</span>' % esc(sid)

        def tree(nodes):
            h = []
            for nd in nodes:
                s = '<li><span class="ia-n">%s</span>' % esc(nd["name"])
                if nd["type"] and nd["type"] not in ("Page", "Menu"):
                    s += '<span class="ia-t">%s</span>' % esc(nd["type"])
                s += id_html(nd["id"])
                if nd["kids"]:
                    s += "<ul>%s</ul>" % tree(nd["kids"])
                h.append(s + "</li>")
            return "".join(h)
        grid.append('<div class="ia-col"><p class="ia-h">%s <span class="ia-c">%d개</span></p><ul class="ia-tree">%s</ul></div>'
                    % (inline(ch["title"]), count, tree(root["kids"])))
        head = ["No"] + ["%dDepth" % (i + 1) for i in range(len(depth_i))] + ["화면 ID", "화면 유형"]
        h = ['<table class="ia-tb"><thead><tr>%s</tr></thead><tbody>' % "".join("<th>%s</th>" % x for x in head)]
        i = 0
        while i < len(rows):
            j = i
            while j + 1 < len(rows) and rows[j + 1][1][0] == rows[i][1][0]:
                j += 1
            for k in range(i, j + 1):
                no, path, names, sid, stype = rows[k]
                tds = '<td class="nw">%s</td>' % esc(no)
                if k == i:
                    tds += '<td rowspan="%d" class="ia-d1">%s</td>' % (j - i + 1, esc(path[0]))
                tds += "".join("<td>%s</td>" % esc(x) for x in names[1:])
                tds += '<td class="nw">%s</td><td>%s</td>' % (id_html(sid), esc(stype))
                h.append("<tr>%s</tr>" % tds)
            i = j + 1
        h.append("</tbody></table>")
        tables.append("<h2>%s</h2>\n%s\n%s" % (inline(ch["title"]), "\n".join(ch["extra"]), "\n".join(h)))
    if grid:
        out.append('<h2>한눈에 보기</h2>\n<div class="ia-grid">%s</div>' % "".join(grid))
    out.extend(tables)
    return "\n".join(out)


# ───────────────────────── 고정 장 · 골격 ─────────────────────────

def guide_html(build):
    ql = esc(build.ql)
    rows = [
        ("근거", "요구사항 ID가 본문에 적힌 연결"),
        ("언급", "화면 · 정책 · 공통 기능 · PRD 항목의 ID가 본문에 적힌 연결"),
        ("추정", "기능 행 내용으로 추정해 붙인 정책 연결 · 확인 전"),
        ("확정", "본문에 ID는 없지만 확인을 거쳐 붙인 연결"),
        ("데이터", "데이터 모델의 엔티티 이름이 화면의 「생성·변경 데이터」 칸이나 데이터 모델 표에 나오는 연결"),
        ("같은 항목", "PRD 본문 모음 목록의 항목과 화면 상세의 블록이 같은 내용인 연결"),
        ("하위 연결", "화면 · 소절 아래 기능 행과 블록에 걸린 연결"),
    ]
    items = [
        "위쪽 장 탭을 누르면 그 장만 표시. 장 안 이동은 오른쪽 목차",
        "오른쪽 위 찾기 칸에 ID나 이름을 넣으면 모든 장에서 검색. <code>/</code> 키로 찾기 칸 이동",
        "화면 · 소절 · 기능 행 · 블록 · 정책 · 요구사항을 누르면 검은 판에 영향 범위 표시(직접 연결 · 그다음 연결)",
        "화면 가로 1,728px 이상: 판이 오른쪽 끝에 뜨고 본문이 그만큼 축소, [닫기]로 닫기. 그보다 좁은 화면: 판이 목차 자리에 뜨고 [목차로]로 복귀",
        "본문의 점선 밑줄 ID를 누르면 그 항목으로 이동(다른 장이면 탭 전환). 마우스를 올리면 연결 수 표시",
        "목록 장: 요구사항 · 화면 · 정책 등을 표로 놓고 종류별 연결 수 비교. 점검 장: 연결 없는 요구사항 · 화면, 정책 연결 없는 기능 행, 추정 연결, 없는 ID 모음",
        "요구사항은 화면 단위 연결(화면 상세의 「근거 요구사항」 칸이 근거). 정책은 기능 행까지 연결",
        "미결(%s) · 내부 정의 필요 · 가정 블록은 화면 상세에 적고, PRD 본문 9~10절이 한곳에 모아 표시" % ql,
    ]
    return ('<p class="src">%s</p>\n<h2>보는 법</h2>\n<ul class="md">%s</ul>\n<h2>연결 종류</h2>\n'
            '<table><thead><tr><th>종류</th><th>뜻</th></tr></thead><tbody>%s</tbody></table>'
            % (esc(build.cfg.get("lead_short") or build.cfg.get("title", "PRD")),
               "".join("<li>%s</li>" % x for x in items),
               "".join("<tr><td>%s</td><td>%s</td></tr>" % r for r in rows)))


def section(sid, n, title, body, doc=None, kind=None):
    attrs = 'class="sec" id="%s" data-n="%s" data-title="%s"' % (sid, n, esc_attr(title))
    if doc:
        attrs += ' data-doc="%s"' % esc_attr(doc)
    if kind:
        attrs += ' data-kind="%s"' % kind
    return ('<section %s>\n<header class="sec-head"><div><h2>%s</h2><i class="mark" aria-hidden="true"></i></div>'
            '<span class="sec-num num" aria-hidden="true">%s</span></header>\n<div class="body">\n%s\n</div>\n</section>'
            % (attrs, esc(title), n, body))


def fill(text, values):
    for k, v in values.items():
        text = text.replace("{%s}" % k, str(v))
    return text


def read_asset(name):
    p = ASSETS / name
    if not p.exists():
        sys.exit("[ERROR] 표시 계층 파일 없음: %s" % p)
    return p.read_text(encoding="utf-8")


# ───────────────────────── 점검 ─────────────────────────

def check_links(build, docs):
    """결과 HTML 의 스크립트와 같은 규칙으로 ID 표기를 훑는다 — 없는 ID · 연결 없는 요구사항 · 근거 없는 화면."""
    rx = re.compile(r"(?<![A-Za-z0-9-])(%s)(?![A-Za-z0-9])" % build.rx_source)
    scr_ids = [s["id"] for s in build.screens]
    refs, broken = {}, []
    for kind, fname, text in docs:
        in_fence = False
        # 작성 안내 주석은 결과에 들어가지 않으므로 점검에서도 뺀다 (줄 번호는 유지)
        text = re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"), text.replace("\r\n", "\n"), flags=re.S)
        for ln, line in enumerate(text.split("\n"), 1):
            if FENCE_RE.match(line):
                in_fence = not in_fence
            for m in rx.finditer(line):
                tok = m.group(1)
                if "~" in tok:
                    a, z = tok.split("~", 1)
                    pre = re.sub(r"\d+[A-Z]?\d*$", "", a)
                    hit = [x for x in scr_ids if len(x) == len(a) and x.startswith(pre) and a <= x <= z]
                    ok = bool(hit)
                    ids = hit
                else:
                    ok = tok in build.nodes
                    ids = [tok] if ok else []
                if not ok:
                    if kind != "history":
                        broken.append((fname, ln, tok))
                    continue
                for i in ids:
                    refs.setdefault(i, set()).add(kind)
    req_unlinked = [r for r in build.req_ids
                    if r not in build.req_rejected and not (refs.get(r, set()) - {"requirements", "history"})]
    req_rx = re.compile(r"(?<![A-Za-z0-9-])(?:%s)(?![A-Za-z0-9])" % "|".join([REQ_PATTERN] + build.extra_req))
    scr_noreq = [s["id"] for s in build.screens if not req_rx.search(" ".join(s["raw"]))]
    return broken, req_unlinked, scr_noreq


# ───────────────────────── 메인 ─────────────────────────

# SEO · GEO 적용 대상 프로젝트가 PRD 에 적어야 하는 것 (rules/seo-geo.md §3.2 · guides/prd-trace-guide.md §4.6)
SEO_SCOPE_ROW = "SEO · GEO 적용"
SEO_SPEC_ROWS = ("색인 대상 화면 범위", "색인에서 뺄 화면 범위", "대표 질의와 구매 단계", "제목 · 설명 작성 규칙", "구조화 데이터 범위")
SEO_SCREEN_ROW = "검색 · AI 노출"


def seo_scope_warns(spec, prd, policy, screen_texts):
    """프로젝트 스펙 9절의 「SEO · GEO 적용」 값을 읽어, PRD 에 빠진 것을 주의 문장으로 돌려준다.

    값이 「대상」이면 9절의 필수 행 · 정책(POL-SEO) · 화면 상세의 「검색 · AI 노출」 행을, 「대상 제외 — 사유」면 사유를 본다.
    어느 쪽이든 본문에 SEO · GEO 표기가 있는지 본다. 작성 안내 주석은 세지 않는다."""
    def bare(text):
        return re.sub(r"<!--.*?-->", "", text or "", flags=re.S)

    def placeholder(v):
        return v in ("", "-", "미정") or bool(re.match(r"^\(.*\)$", v))

    spec = bare(spec)

    def row(name):
        m = re.search(r"(?m)^\|\s*%s\s*\|([^|\r\n]*)\|" % re.escape(name), spec)
        return None if m is None else m.group(1).strip()

    val = row(SEO_SCOPE_ROW)
    if val is None:
        return ["프로젝트 스펙에 「SEO · GEO 적용」 행 부재 — 9절 첫 행에 「대상」 또는 「대상 제외 — 사유」 기재 필요 (D 설계 · E 디자인 · F 퍼블리싱이 쓰는 값)"]
    excluded = val.startswith("대상 제외")
    if not excluded and (not val.startswith("대상") or "대상 제외" in val):
        return ["프로젝트 스펙 「SEO · GEO 적용」 미확정(%s) — 「대상」 또는 「대상 제외 — 사유」로 확정 필요 (D 설계 착수 전)" % (val or "빈 칸")]
    warns = []
    if excluded:
        if placeholder(re.sub(r"^대상 제외[\s\-—–·:]*", "", val)):
            warns.append("프로젝트 스펙 「SEO · GEO 적용」이 대상 제외인데 사유 미기재")
    else:
        empty = [n for n in SEO_SPEC_ROWS if placeholder(row(n) or "")]
        if empty:
            warns.append("SEO · GEO 적용 대상인데 프로젝트 스펙 9절에 비어 있는 행 %d개: %s — 정해지지 않은 값은 「미정(미결 번호)」으로 기재"
                         % (len(empty), " · ".join(empty)))
        if not re.search(r"(?m)^\|\s*POL-SEO-\d{2}\s*\|", bare(policy)):
            warns.append("SEO · GEO 적용 대상인데 정책에 POL-SEO 정책 부재 — 색인 범위 · 제목과 설명 · 구조화 데이터 규칙을 업무 정책으로 등록 필요")
        screens = [bare(t) for t in screen_texts]
        n_scr = sum(len(re.findall(r"(?m)^### \S", t)) for t in screens)
        if n_scr and not any(re.search(r"(?m)^\|\s*%s\s*\|" % re.escape(SEO_SCREEN_ROW), t) for t in screens):
            warns.append("SEO · GEO 적용 대상인데 화면 상세 %d개 화면의 개요 표에 「검색 · AI 노출」 행 0건 — 화면설계서의 화면별 정의 이관 필요 (sb_to_prd.py --seo)" % n_scr)
    m = re.search(r"(?m)^>\s*\*\*SEO · GEO 적용:\*\*[ \t]*(.*)$", bare(prd))
    if m is None:
        warns.append("PRD 본문 머리에 「SEO · GEO 적용」 줄 부재 — 인용 블록에 프로젝트 스펙 9절과 같은 값 한 줄 기재 필요")
    elif placeholder(m.group(1).strip()):
        warns.append("PRD 본문 머리의 「SEO · GEO 적용」 줄이 자리 표시 그대로 — 프로젝트 스펙 9절과 같은 값 기재 필요")
    elif m.group(1).strip().startswith("대상 제외") != excluded:
        warns.append("PRD 본문 머리와 프로젝트 스펙 9절의 「SEO · GEO 적용」 값 불일치 — 한 값으로 통일 필요")
    return warns


# 화면마다 돌리는 예외 점검 10항목 (guides/exception-check.md · sb_to_prd.py · build_frd.py 와 같은 값)
EDGE_ROW = "예외 점검"
EDGE_ITEMS = ("실패", "빈 값", "동시", "시간", "개수", "옛 데이터", "권한", "상태 중복", "좁은 폭", "다른 경로")


def strip_notes(text):
    """작성 안내 주석을 뺀다 — 줄 번호는 유지."""
    return re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"), (text or "").replace("\r\n", "\n"), flags=re.S)


def edge_status(screen_texts):
    """화면 상세의 개요 표 「예외 점검」 행을 읽는다
    → (대상 화면 수, 행이 없는 화면, [(화면, 빠진 항목)], 번호 없는 「확인 필요」 화면, [(화면, [문제])])
    문제 = 없는 판정 · 항목 이름(오타) · 두 번 판정한 항목 · 양식 자리 표시가 남은 칸 — 손으로 고친 행도 build_frd.py --check 와 같은 기준.
    팝업 · 레이어 · 바텀시트는 본 화면에서 함께 보므로 세지 않는다."""
    total, missing, partial, unnumbered, odd = 0, [], [], [], []
    for text in screen_texts:
        for part in re.split(r"(?m)^### ", strip_notes(text))[1:]:
            sid = (part.split(None, 1) or [""])[0]
            typ = re.search(r"(?m)^\|\s*화면 유형\s*\|([^|\n]*)\|", part)
            if typ and re.search(r"popup|layer|sheet|팝업|레이어|바텀", typ.group(1), re.I):
                continue
            total += 1
            m = re.search(r"(?m)^\|\s*%s\s*\|(.*)\|\s*$" % EDGE_ROW, part)
            val = m.group(1).strip() if m else ""
            if val in ("", "-", "미정") or (val.startswith("(") and val.endswith(")")):     # 괄호로 감싼 것은 양식의 자리 표시
                missing.append(sid)
                continue
            named, rest, seen, dup, bad, bad_label = set(), False, [], [], [], []
            for seg in re.split(r"<br\s*/?>", val):
                label, _, body = seg.partition(":")
                if label.strip() not in ("적용", "확인 필요", "미해당"):
                    bad_label.append(label.strip()[:12])
                flat = body
                while re.search(r"\([^()]*\)", flat):                     # 괄호 안 설명은 빼고 항목 이름만 본다
                    flat = re.sub(r"\([^()]*\)", "", flat)
                names = [x.strip() for x in flat.split("·") if x.strip() not in ("", "-")]
                for x in names:
                    if x == "나머지":
                        continue
                    if x not in EDGE_ITEMS:
                        bad.append(x)
                    elif x in seen:
                        dup.append(x)
                    seen.append(x)
                named |= set(names)
                if label.strip() == "미해당" and "나머지" in names:
                    rest = True
                if label.strip() == "확인 필요" and body.strip(" -"):
                    if len(re.findall(r"\b[QNA]-\d{3}\b", body)) < len(set(names) & set(EDGE_ITEMS)):
                        unnumbered.append(sid)
            probs = []
            if bad_label:
                probs.append("판정 이름 「%s」(적용 · 확인 필요 · 미해당 중 하나)" % " · ".join(bad_label))
            if bad:
                probs.append("없는 항목 이름 「%s」" % " · ".join(bad))
            if dup:
                probs.append("두 번 판정한 항목 「%s」" % " · ".join(dict.fromkeys(dup)))
            if re.search(r"규칙 한 줄 또는 정책 ID|\(\((?![^()]*\b[A-Z]{1,4}-[A-Z0-9-]*\d)[^()]*\)\)", val):   # 화면설계서 입력 양식의 자리 표시가 그대로 옮겨 온 칸
                probs.append("양식 자리 표시가 남은 칸")
            if probs:
                odd.append((sid, probs))
            left = [] if rest else [x for x in EDGE_ITEMS if x not in named]
            if left:
                partial.append((sid, left))
    return total, missing, partial, unnumbered, odd


def retired_hits(terms, docs, also=()):
    """바뀐 결정의 옛 표현이 남은 줄을 찾는다. terms = [{"old","new","except":[…]}] · docs = [(종류, 파일명, 글)]
    → [(옛말, 새말, [(파일, 줄, 글)])] — 개정 이력은 옛 표현이 남는 것이 맞으므로 보지 않는다.
    새말 안에 옛말이 들어 있으면(휴대폰 → 휴대폰번호) 새말 자리는 세지 않는다. except 의 글이 그 줄이나 그 화면 제목에 있으면 넘어간다."""
    out = []
    for t in terms:
        old, newer = str(t.get("old") or ""), str(t.get("new") or "")
        if not old:
            continue
        skip, hits = [str(x) for x in t.get("except") or [] if x], []
        for kind, fname, text in list(docs) + [("also", f, x) for f, x in also]:
            if kind == "history":
                continue
            scr = ""
            for ln, line in enumerate(strip_notes(text).split("\n"), 1):
                if line.startswith("### "):
                    scr = line
                bare = line.replace(newer, "\0") if newer and old in newer else line
                if old in bare and not any(x in line or x in scr for x in skip):
                    hits.append((fname, ln, line.strip()))
        out.append((old, newer, hits))
    return out


VAL_RE = re.compile(r"(?<![\d.\-])(\d[\d,]*(?:\.\d+)?)\s*(개월|시간|영업일|MB|GB|kg|분|초|일|년|자|건|개|회|종|명|원|%)(?![A-Za-z])")


def value_gaps(docs):
    """정책 · 공통 기능 ID 를 적은 줄의 수치가 그 정책 문장의 수치와 다른 곳 — 같은 단위가 양쪽에 있을 때만. 확인 후보일 뿐 오류는 아니다."""
    def vals(x):
        out = {}
        for n, u in VAL_RE.findall(re.sub(r"\b[A-Z][A-Z0-9-]*-\d+\b", " ", x)):
            out.setdefault(u, set()).add(n.replace(",", ""))
        return out
    id_rx = re.compile(r"(?<![A-Za-z0-9-])(?:%s|%s)(?![A-Za-z0-9])" % (POL_PATTERN, CF_PATTERN))
    rules = {}
    for kind, _f, text in docs:
        if kind == "policy":
            for line in strip_notes(text).split("\n"):
                m = re.match(r"^\|\s*(%s|%s)\s*\|" % (POL_PATTERN, CF_PATTERN), line)
                if m:
                    rules[m.group(1)] = vals(line)
    out = []
    for kind, fname, text in docs:
        if kind in ("policy", "history", "requirements"):
            continue
        for ln, line in enumerate(strip_notes(text).split("\n"), 1):
            for seg in re.split(r"<br\s*/?>|(?<!\\)\|", line):
                ids = [i for i in dict.fromkeys(id_rx.findall(seg)) if i in rules]
                if len(ids) != 1:                                        # 정책 둘을 함께 적은 줄은 어느 쪽 수치인지 알 수 없다
                    continue
                for u, ns in vals(seg).items():
                    ref = rules[ids[0]].get(u)
                    if ref and not ns <= ref:
                        out.append((fname, ln, ids[0], "%s%s" % ("·".join(sorted(ns - ref)), u), "%s%s" % ("·".join(sorted(ref)), u)))
    return out


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="추적형 PRD 원고(md) → 단일 HTML")
    ap.add_argument("src", help="원고 폴더 (prd.config.json 과 md 원고)")
    ap.add_argument("-o", "--out", default=None, help="결과 HTML 경로 (기본: 원고 폴더의 윗 폴더/{코드}-AN-PRD-{버전}-{날짜}.html)")
    ap.add_argument("--date", default=None, help="작성일자 YYYY-MM-DD (기본 오늘)")
    ap.add_argument("--no-font", action="store_true", help="글꼴을 넣지 않음 (파일이 약 0.6MB 가벼워짐 · 기기 글꼴로 표시)")
    ap.add_argument("--check", action="store_true", help="HTML 을 만들지 않고 점검만")
    ap.add_argument("--strict", action="store_true", help="없는 ID 표기가 있으면 실패로 처리")
    ap.add_argument("--assign-ids", action="store_true", help="번호 없는 미결 · 내부 정의 · 가정 블록에 번호를 원고에 적어 넣음")
    ap.add_argument("--find", action="append", default=[], metavar="옛말=새말", help="바뀐 결정의 옛 표현이 남은 줄 찾기 (여러 번 가능). 늘 볼 것은 prd.config.json 의 retired_terms 에 등록")
    ap.add_argument("--also", nargs="*", default=[], metavar="파일", help="옛 표현을 함께 찾을 PRD 밖의 글자 파일 — frd-*.json · 플로우차트 md 등 (와일드카드 가능)")
    args = ap.parse_args()

    src = Path(args.src)
    cfg_path = src / "prd.config.json"
    if not cfg_path.exists():
        sys.exit("[ERROR] 설정 파일 없음: %s" % cfg_path)
    try:
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    except ValueError as e:
        sys.exit("[ERROR] prd.config.json 형식 오류: %s" % e)
    today = args.date or date.today().isoformat()
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", today):
        sys.exit("[ERROR] --date 는 YYYY-MM-DD: " + today)

    build = Build(src, cfg)
    names = dict(DEFAULT_DOCS)
    names.update(cfg.get("docs") or {})
    on_disk = disk_names(src)                 # {완성형 이름: 실제 이름} — 한글 glob 은 macOS 의 자모 분리형(NFD) 이름을 놓쳐서 폴더를 직접 훑는다

    def real(fname):
        """원고 이름 → 디스크의 실제 경로. 설정 · 기본값에 적힌 이름과 디스크 이름의 정규화 방식이 달라도 같은 파일을 찾는다."""
        return src / on_disk.get(nfc(fname), fname)

    channels = cfg.get("channels")
    if channels is None:
        channels = []
        for name in sorted(n for n in on_disk if fnmatch.fnmatchcase(n.lower(), CHANNEL_DOC.lower())):
            code = name.rsplit(".", 1)[0].split("_")[-1]
            channels.append({"code": code, "name": code, "doc": name})   # doc 은 완성형 표기 — 산출물에 그대로 적힌다. 열 때는 real() 이 실제 이름으로 바꾼다
        if not channels:
            build.warn("화면 상세 원고(%s) 0건 — prd.config.json 의 channels 미지정 상태라 화면 장 없이 생성 (D-3 화면설계 전이면 정상)" % CHANNEL_DOC)

    def load(fname):
        if not fname:
            return None
        p = real(fname)
        return p.read_text(encoding="utf-8") if p.is_file() else None

    texts = {k: load(v) for k, v in names.items()}
    if texts["prd"] is None:
        sys.exit("[ERROR] PRD 본문 원고 없음: %s" % (src / names["prd"]))
    ch_texts = [(c, load(c.get("doc", ""))) for c in channels if c.get("doc")]

    # 원고에 적어 둔 모음 번호의 최댓값 — 번호 없는 블록은 그다음 번호를 받는다
    every = [t for t in texts.values() if t] + [t for _, t in ch_texts if t]
    for t in every:
        for m in re.finditer(r"(?m)^\s*(?:>\s*\[|\|\s*)([QNA])-(\d{1,3})(?:\]|\s*\|)", t):
            build.rec_next[m.group(1)] = max(build.rec_next[m.group(1)], int(m.group(2)))

    # 연결 대상(요구사항 · 정책 · 화면)을 먼저 읽어야 IA 의 링크와 모음 목록이 맞는다
    bodies, docs_for_check = {}, []

    def run(kind, fname, text, channel=None, tab=""):
        r = Renderer(build, kind, fname, channel, tab)
        docs_for_check.append((kind, fname, text))
        return r.render(parse_blocks(text))

    if texts["requirements"]:
        bodies["requirements"] = run("requirements", names["requirements"], texts["requirements"])
    if texts["policy"]:
        bodies["policy"] = run("policy", names["policy"], texts["policy"])
    ch_bodies = []
    for c, t in ch_texts:
        if t is None:
            continue
        tab = c.get("tab") or c.get("code", "")
        ch_bodies.append((c, run("screens", c["doc"], t, c, tab)))
    bodies["prd"] = run("prd", names["prd"], texts["prd"])
    for kind in ("data", "spec", "readme", "history"):
        if texts[kind]:
            bodies[kind] = run(kind, names[kind], texts[kind])
    if texts["ia"]:
        docs_for_check.append(("ia", names["ia"], texts["ia"]))
        bodies["ia"] = render_ia(build, names["ia"], parse_blocks(texts["ia"]))

    broken, req_unlinked, scr_noreq = check_links(build, docs_for_check)
    counts = {}
    for n in build.nodes.values():
        counts[n["t"]] = counts.get(n["t"], 0) + 1
    rows_total = sum(s["rows"] for s in build.screens)
    rows_nopol = sum(s["rows_nopol"] for s in build.screens)

    print("[원고] %s" % src)
    print("  요구사항 %d(수용 %d) · 화면 %d · 소절 %d · 기능 행 %d · 정책 %d · 공통 기능 %d · 용어 %d · 엔티티 %d"
          % (build.req_total, build.req_ok, counts.get("scr", 0), counts.get("sub", 0), rows_total,
             counts.get("pol", 0), counts.get("cf", 0), counts.get("term", 0), counts.get("ent", 0)))
    recs = [i for i, n in build.nodes.items() if n["t"] == "rec"]
    print("  미결(%s) %d · 내부 정의 필요 %d · 가정 %d · 테스트 시나리오 %d"
          % (build.ql, sum(1 for i in recs if i[0] == "Q"), sum(1 for i in recs if i[0] == "N"),
             sum(1 for i in recs if i[0] == "A"), counts.get("test", 0)))
    print("[점검]")
    print("  없는 ID 표기 %d건" % len(broken))
    for fname, ln, tok in broken[:30]:
        print("    %s %d줄: %s" % (fname, ln, tok))
    if len(broken) > 30:
        print("    … 외 %d건" % (len(broken) - 30))
    print("  어디에도 연결되지 않은 요구사항(비수용 제외) %d건%s"
          % (len(req_unlinked), (": " + ", ".join(req_unlinked[:20]) + (" …" if len(req_unlinked) > 20 else "")) if req_unlinked else ""))
    print("  요구사항 연결이 없는 화면 %d건%s"
          % (len(scr_noreq), (": " + ", ".join(scr_noreq[:20]) + (" …" if len(scr_noreq) > 20 else "")) if scr_noreq else ""))
    print("  정책 · 공통 기능 연결이 없는 기능 행 %d / %d" % (rows_nopol, rows_total))
    e_total, e_missing, e_partial, e_unnum, e_odd = edge_status([t for _, t in ch_texts if t])
    if e_total:
        print("  예외 점검을 적은 화면 %d / %d%s" % (e_total - len(e_missing), e_total,
              (" — 빈 화면: " + ", ".join(e_missing[:20]) + (" …" if len(e_missing) > 20 else "")) if e_missing else ""))
    for sid, left in e_partial:
        build.warn("%s 예외 점검에 판정이 없는 항목: %s — 적용 · 확인 필요 · 미해당 가운데 하나 기재(나머지가 모두 미해당이면 「미해당: 나머지」)" % (sid, " · ".join(left)))
    if e_unnum:
        build.warn("예외 점검 「확인 필요」에 미결 번호(Q · N · A)가 빠진 화면 %d개: %s" % (len(e_unnum), ", ".join(e_unnum[:20])))
    for sid, probs in e_odd:
        build.warn("%s 예외 점검 행 — %s · 항목 이름과 적는 법은 guides/exception-check.md" % (sid, " · ".join(probs)))
    gaps = value_gaps(docs_for_check)
    if gaps:
        print("  정책과 수치가 다른 곳(확인 후보) %d건" % len(gaps))
        for fname, ln, pid, a, b in gaps[:20]:
            print("    %s %d줄: %s — 이 줄 %s / 정책 %s" % (fname, ln, pid, a, b))
        if len(gaps) > 20:
            print("    … 외 %d건" % (len(gaps) - 20))
    terms = [t for t in cfg.get("retired_terms") or [] if isinstance(t, dict)]
    for x in args.find:
        old, _, newer = x.partition("=")
        terms.append({"old": old.strip(), "new": newer.strip()})
    if args.also and not terms:
        build.warn("--also 는 옛 표현과 함께 쓴다 — --find \"옛말=새말\" 또는 prd.config.json 의 retired_terms 필요")
    also = []
    for pat in args.also:
        found = sorted(glob.glob(pat)) or ([pat] if Path(pat).is_file() else [])
        if not found:
            build.warn("--also 파일 부재: %s" % pat)
        also += [(Path(f).name, Path(f).read_text(encoding="utf-8-sig")) for f in found]
    for old, newer, hits in retired_hits(terms, docs_for_check, also):
        if not hits:
            print("  옛 표현 「%s」%s 0건" % (old, " → 「%s」" % newer if newer else ""))
            continue
        build.warn("옛 표현 「%s」%s %d건" % (old, " → 「%s」" % newer if newer else "", len(hits)) +
                   "".join("\n    %s %d줄: %s" % (f, ln, t if len(t) <= 110 else t[:110] + "…") for f, ln, t in hits[:20]) +
                   ("\n    … 외 %d건" % (len(hits) - 20) if len(hits) > 20 else ""))
    m = re.search(r"(?m)^\|\s*화면 대응 방식\s*\|([^|\r\n]*)\|", re.sub(r"<!--.*?-->", "", texts.get("spec") or "", flags=re.S))
    if not (m and re.search(r"반응형|적응형", m.group(1)) and "/ 적응형" not in m.group(1)):
        build.warns.append("프로젝트 스펙에 「화면 대응 방식」(반응형 / 적응형 가운데 하나)이 없음 — D-3 화면설계 · E 디자인 · F 퍼블리싱이 이 값을 쓴다")
    build.warns.extend(seo_scope_warns(texts.get("spec"), texts.get("prd"), texts.get("policy"), [t for _, t in ch_texts if t]))
    for w in build.warns:
        print("  [주의] " + w)
    if build.assign:
        if args.assign_ids:
            by_file = {}
            for fname, line, rid in build.assign:
                by_file.setdefault(fname, []).append((line, rid))
            for fname, items in by_file.items():
                p = real(fname)
                raw = p.read_bytes().decode("utf-8")           # 바이트로 읽어 원고의 줄바꿈(CRLF · LF)을 그대로 본다 — 텍스트 모드는 CRLF 를 LF 로 바꿔 읽는다
                nl = "\r\n" if "\r\n" in raw else "\n"
                lines = raw.replace("\r\n", "\n").split("\n")
                for line, rid in items:
                    lines[line - 1] = re.sub(r"^(\s*>\s?)", lambda m: m.group(1) + "[%s] " % rid, lines[line - 1], count=1)
                write_text(p, nl.join(lines), newline="")
            print("  원고에 번호 기입 %d건: %s" % (len(build.assign), ", ".join(x[2] for x in build.assign)))
        else:
            print("  [주의] 번호 없는 블록 %d건 — 이번 빌드에만 임시 번호 %s 사용. 번호 고정은 --assign-ids"
                  % (len(build.assign), ", ".join(x[2] for x in build.assign[:8]) + (" …" if len(build.assign) > 8 else "")))
    if build.errors:
        print("[오류] %d건" % len(build.errors))
        for e in build.errors:
            print("  " + e)
        sys.exit(1)
    if args.strict and broken:
        sys.exit("[실패] 없는 ID 표기 %d건 (--strict)" % len(broken))
    if args.check:
        return

    # ── 장 조립 ──
    chapters = [("GUIDE", "사용법", "사용법", guide_html(build), None, None),
                ("list", "목록", "목록", '<p class="src">이 장을 열 때 계산해 채우는 표</p>', None, None),
                ("D01", "PRD", "PRD 본문", bodies["prd"], names["prd"], None)]
    if "requirements" in bodies:
        chapters.append(("REQS", "요구사항", "요구사항", bodies["requirements"], names["requirements"], None))
    if "policy" in bodies:
        chapters.append(("D05", "정책", "정책", bodies["policy"], names["policy"], "policy"))
    if "ia" in bodies:
        chapters.append(("IA", "IA", "IA(정보구조)", bodies["ia"], names["ia"], None))
    for i, (c, body) in enumerate(ch_bodies, 1):
        tab = c.get("tab") or c.get("code", "")
        chapters.append(("D01%d" % i, tab, "화면 상세: %s(%s)" % (c.get("name", tab), c.get("code", tab)), body, c["doc"], "screens"))
    if "data" in bodies:
        chapters.append(("D02", "데이터", "데이터 모델", bodies["data"], names["data"], "data"))
    if "spec" in bodies:
        chapters.append(("D04", "스펙", "프로젝트 스펙", bodies["spec"], names["spec"], None))
    if "readme" in bodies:
        chapters.append(("D00", "근거", "근거 문서와 다음 단계", bodies["readme"], names["readme"], None))
    chapters.append(("check", "점검", "점검", '<p class="src">이 장을 열 때 계산해 채우는 표</p>', None, None))
    if "history" in bodies:
        chapters.append(("history", "개정 이력", "개정 이력", bodies["history"], names["history"], None))

    tabs, secs = [], []
    for i, (sid, tab, title, body, doc, kind) in enumerate(chapters, 1):
        n = "%02d" % i
        tabs.append('<a class="tab" href="#%s"><span class="tab-n num">%s</span>%s</a>' % (sid, n, esc(tab)))
        secs.append(section(sid, n, title, body, doc, kind))

    values = {"reqs": build.req_total, "reqs_ok": build.req_ok, "screens": counts.get("scr", 0),
              "policies": counts.get("pol", 0), "rows": rows_total, "version": cfg.get("version", "v0.1"), "date": today}
    for c, _ in ch_bodies:
        values["screens_%s" % c.get("code", "")] = sum(1 for s in build.screens if s["ch"] == c.get("code"))
    meta = "".join("<div><dt>%s</dt><dd>%s</dd></div>" % (esc(m.get("k", "")), inline(fill(m.get("v", ""), values)))
                   for m in cfg.get("meta") or [])
    title = cfg.get("title", "PRD")
    cover = ('<header class="cover">\n  <div class="in">\n    <p class="run">%s</p>\n    <h1>%s</h1>\n'
             '    <i class="mark" aria-hidden="true"></i>\n    <p class="lead">%s</p>\n    <dl class="meta">%s</dl>\n  </div>\n</header>'
             % (esc(cfg.get("project", "")), esc(title), inline(fill(cfg.get("lead", ""), values)), meta))

    # 수정 이력 주석 (개정 이력 원고의 「수정 기록」 표)
    log = []
    if texts["history"]:
        for blk in parse_blocks(texts["history"]):
            if blk["t"] == "table" and blk["header"] and plain(blk["header"][0]) in ("날짜", "일자"):
                for r in blk["rows"]:
                    r = list(r) + ["", "", ""]
                    log.append("  [%s] %s · 수정 페이지: %s · 내역: %s"
                               % (plain(r[0]).replace("-", ""), cfg.get("author", ""), plain(r[1]), plain(r[2])))
    comment = ("<!-- ═══ 수정 이력 ═══\n%s\n-->" % "\n".join(x.replace("--", "—") for x in log)) if log else ""

    colors = cfg.get("colors") or {}
    token = ""
    if colors.get("primary") or colors.get("secondary"):
        token = "<style id=\"prd-colors\">:root{%s%s}</style>" % (
            "--black:%s;" % colors["primary"] if colors.get("primary") else "",
            "--warn:%s;" % colors["secondary"] if colors.get("secondary") else "")
    sample_id = build.req_ids[0] if build.req_ids else (build.screens[0]["id"] if build.screens else "")
    js_cfg = json.dumps({"rx": build.rx_source, "scr": build.scr_alt, "qLabel": build.ql, "proposal": build.pl,
                         "sample": sample_id}, ensure_ascii=False).replace("</", "<\\/")
    font = "" if args.no_font else '<style id="app-font">%s</style>\n' % read_asset("font.css").strip()
    page = "\n".join([
        "<!doctype html>",
        '<html lang="ko"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        '<meta name="revision" content="%s">' % today.replace("-", ""),
        comment,
        '<meta name="robots" content="noindex, nofollow">',
        '<meta name="generator" content="PJT-SI-Lifecycle build_prd.py">',
        "<title>%s</title>" % esc(title),
        '<style id="base-css">\n%s</style>' % read_asset("base.css"),
        '<style id="trace-css">\n%s</style>' % read_asset("trace.css"),
        token + font + "</head>",
        '<body class="trace">',
        cover,
        "",
        '<nav class="bar" aria-label="장">\n  <div class="in tabs">%s</div>\n</nav>' % "".join(tabs),
        "",
        '<div class="in page">',
        '<main id="doc" class="doc">',
        "\n\n".join(secs),
        "</main>",
        '<aside class="toc" aria-label="이 장의 목차"><p class="toc-h"></p><ol class="toc-l"></ol></aside>',
        "</div>",
        "<script>window.PRD_CFG = %s;</script>" % js_cfg,
        '<script id="trace-js">\n%s</script>' % read_asset("trace.js"),
        "</body></html>",
        "",
    ])
    if args.out:
        out = Path(args.out)
    else:
        code = cfg.get("code", "")
        stem = "-".join(x for x in (code, "AN" if code else "", "PRD", cfg.get("version", "v0.1"), today.replace("-", "")) if x)
        out = src.resolve().parent / (stem + ".html")
    out.parent.mkdir(parents=True, exist_ok=True)
    write_text(out, page)
    print("[완료] %s  (%d장 · %.0f KB)" % (out, len(chapters), out.stat().st_size / 1024.0))
    # 같은 PRD 의 앞 판(작성 중 · v1.0 미만)은 old/ 로 — 전역 「산출물 파일명」 규칙. 확정본(v1.0 이상)은 그 자리에 둔다
    if not args.out and cfg.get("code"):
        for p in sorted(out.parent.glob("%s-AN-PRD-v*-*.html" % cfg["code"])):
            vm = re.match(r"^.*-PRD-v(\d+)\.(\d+)-\d{8}\.html$", p.name)
            if p.resolve() == out.resolve() or not vm or int(vm.group(1)) >= 1:
                continue
            old = out.parent / "old"
            old.mkdir(exist_ok=True)
            p.replace(old / p.name)
            print("[이동] 앞 판 → old/%s" % p.name)


if __name__ == "__main__":
    main()
