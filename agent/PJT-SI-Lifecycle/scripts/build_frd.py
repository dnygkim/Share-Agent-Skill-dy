#!/usr/bin/env python3
"""화면설계서(FRD 시트) HTML 만들기 — D-3 화면설계 기본 양식(ETRIBE 화면설계 가이드). 표준 라이브러리만 쓴다.

    python scripts/build_frd.py --input "output/{slug}/_workspace/frd-fo.json" "output/{slug}/_workspace/frd-bo.json" \\
        --output "output/{slug}/D-3. 화면설계/{폴더}" [--screen-flow]

화면 하나 = 시트 한 장(3840 × 2173, 내용이 길면 아래로 늘어남) = HTML 한 파일({화면ID}.html) + 목록 index.html.
입력 양식은 templates/frd/screens.json, 쓰는 규칙은 guides/frd-writing.md.

--screen-flow (선택 사항)  화면 플로우를 함께 만든다 — 플로우맵 flowmap.html(시트를 흐름 묶음별로 늘어놓고 누르는 곳에서
        다음 화면까지를 선으로 이은 것)과 화면 사이 연결(data-link) 점검. D-3에서 적용 여부를 묻고 사용자가 확인했을 때만 준다.
        C Service Flow의 플로우차트(업무 · 사용자 흐름)와는 다른 것이다 — guides/frd-writing.md §5.

번호는 두 단계 — N(본 화면의 영역 · 요소) · N-k(N에 딸린 것: 영역 안 세부 요소, N에서 열리는 팝업 · 레이어 · 상태 조각,
그 조각 안의 요소). 와이어의 번호마다 같은 번호의 항목정의가 하나 있어야 한다(화면 ID가 있는 팝업 조각은 구역 제목 줄이 맡는다).

같은 입력으로 Figma를 만드는 것은 scripts/frd_to_figma.py, PRD 화면 상세로 옮기는 것은 scripts/sb_to_prd.py 다.

설명(lines) 한 줄의 첫머리
    **소제목**  굵은 소제목(줄 전체)     - …  상세내용       가. …  항목명       • …  하위 상세내용(점 목록)
    > …        참고 · 근거(파랑)         * …  주의 · 예외(빨강)                 (빈 줄)  빈 줄      **굵게**  줄 안 강조
    줄 첫머리에 번호(1. · 1-1.)를 다시 매기지 않는다 — 나눌 것이 와이어에 표시할 만하면 하위 번호(N-k) 항목으로 뺀다.
"""
import argparse
import html
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

ROOT = Path(__file__).resolve().parent.parent
TPL = ROOT / "templates" / "frd"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import wirekit as K                                          # noqa: E402 — 관리자 화면의 와이어 키트 혼용


def _write(path, text):
    """LF 고정 쓰기 — Path.write_text(newline=) 는 Python 3.10 부터라 쓰지 않는다."""
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
FONT_LINKS = ('<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard-dynamic-subset.min.css">\n'
              '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans:wght@400;700&family=Noto+Sans+KR:wght@400;500;700&family=Poppins:wght@700&display=swap">')
VARIANT_CHANNEL = {"pc": "PC WEB", "mobile": "MO WEB"}
REQ_LABELS = (("purpose", "목적"), ("actor", "권한"), ("entry", "진입"), ("move", "이동"), ("data", "데이터"))
# 화면의 예외 점검 10항목(edge) — guides/exception-check.md · build_prd.py · sb_to_prd.py 와 같은 값
EDGE_ITEMS = ("실패", "빈 값", "동시", "시간", "개수", "옛 데이터", "권한", "상태 중복", "좁은 폭", "다른 경로")
# 화면의 「검색 · AI 노출」 정의(seo) — SEO · GEO 적용 대상 프로젝트의 화면만 쓴다 (rules/seo-geo.md §3.3 · 점검 scripts/seo_geo.py plan)
SEO_LABELS = (("index", "색인"), ("query", "대표 질의"), ("title", "제목"), ("desc", "설명"), ("h1", "큰 제목"), ("answer", "답 문장 자리"),
              ("schema", "구조화 데이터"), ("note", "그 밖"))
SEO_INDEX = ("대상", "제외")


def esc(s):
    return html.escape(str(s), quote=False)


# ------------------------------------------------------------------ 입력 읽기 (다른 스크립트도 씀)

def load_screens(path):
    """screens.json 을 읽고 빠진 값을 채운다."""
    p = Path(path)
    if not p.exists():
        sys.exit("[ERROR] 입력 파일 없음: %s" % p)
    try:
        data = json.loads(p.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as e:
        sys.exit("[ERROR] %s: JSON 오류 %d행 %d열 — %s" % (p.name, e.lineno, e.colno, e.msg))
    if data.get("form") != "frd":
        sys.exit("[ERROR] %s: \"form\": \"frd\" 가 아닙니다. 종전 2560 시트 입력은 generate_sb.py 를 쓰세요." % p.name)
    screens = data.get("screens") or []
    if not screens:
        sys.exit("[ERROR] %s: screens 가 비어 있습니다." % p.name)
    parts = load_parts(p.parent, data)
    for s in screens:
        if s.get("wire_file") and not s.get("wire"):
            wf = p.parent / s["wire_file"]
            if not wf.exists():
                sys.exit("[ERROR] %s: 와이어 파일 없음 — %s" % (p.name, wf))
            s["wire"] = wf.read_text(encoding="utf-8-sig")
        for k in ("id", "title", "wire"):
            if not s.get(k):
                sys.exit("[ERROR] %s: 화면 %s 에 「%s」이 없습니다." % (p.name, s.get("id") or s.get("title") or "?", k))
        s.setdefault("subs", [])
        s.setdefault("items", [])
        s.setdefault("policy", [])
        if isinstance(s["wire"], list):
            s["wire"] = "\n".join(s["wire"])
        s["wire"] = fill_parts(s["wire"], parts, s["id"])
    return data


def load_parts(base, data):
    """와이어 공통 조각 — parts_file 안의 <!-- part:이름 --> … <!-- /part --> 를 {{이름}} 자리에 끼운다."""
    if not data.get("parts_file"):
        return {}
    p = Path(base) / data["parts_file"]
    if not p.exists():
        sys.exit("[ERROR] 와이어 공통 조각 파일 없음: %s" % p)
    return {m.group(1): m.group(2).strip() for m in
            re.finditer(r"<!--\s*part:([\w-]+)\s*-->(.*?)<!--\s*/part\s*-->", p.read_text(encoding="utf-8-sig"), re.S)}


def fill_parts(wire, parts, sid):
    def one(m):
        if m.group(1) not in parts:
            sys.exit("[ERROR] %s: 와이어 공통 조각 {{%s}} 이 없습니다." % (sid, m.group(1)))
        return parts[m.group(1)]
    for _ in range(3):                       # 조각 안에 조각을 쓸 수 있다
        wire = re.sub(r"\{\{([\w-]+)\}\}", one, wire)
    return wire


def req_text(entry):
    """REQ 한 건 → 'REQ-FO-004 주문 · 결제'"""
    if isinstance(entry, str):
        return entry
    return ("%s %s" % (entry.get("id", ""), entry.get("name", ""))).strip()


def req_ids(s):
    out = []
    for r in s.get("req", []):
        rid = r if isinstance(r, str) else r.get("id", "")
        m = re.match(r"^[A-Z]+(?:-[A-Z0-9]+)+-\d+", rid)
        out.append(m.group(0) if m else rid)
    return [r for r in out if r]


def info_lines(s, with_req=True):
    """REQ. ID 칸(과 팝업 소개 칸)에 적는 줄."""
    out = [req_text(r) for r in s.get("req", [])] if with_req else []
    for key, label in REQ_LABELS:
        v = s.get(key)
        if v:
            out.append("%s: %s" % (label, " / ".join(v) if isinstance(v, list) else v))
    return out


def seo_lines(s):
    """화면의 「검색 · AI 노출」 정의(seo) → 설명에 적는 줄. 칸이 없으면 빈 목록."""
    seo = s.get("seo")
    if not isinstance(seo, dict):
        return []
    out = []
    for key, label in SEO_LABELS:
        v = seo.get(key)
        if isinstance(v, (list, tuple)):
            v = " / ".join(str(x).strip() for x in v if str(x).strip())
        v = str(v if v is not None else "").strip()
        if v:
            out.append("%s: %s" % (label, v))
    return out


def parse_line(raw):
    """설명 한 줄 → {k: 종류, t: 글}. 종류 = b 굵게 · p 보통 · ul 점 목록 · ref 참고(파랑) · warn 주의(빨강) · blank"""
    t = str(raw).strip()
    if not t:
        return {"k": "blank", "t": ""}
    m = re.match(r"^\*\*([^*]+)\*\*$", t)
    if m:
        return {"k": "b", "t": m.group(1).strip()}             # 굵은 소제목
    if re.match(r"^\d+(-\d+)*\.\s", t):
        return {"k": "b" if re.match(r"^\d+\.\s", t) else "p", "t": t}    # 옛 표기(1. · 1-1.) — 점검이 지적한다
    if t[:2] in ("• ", "· "):
        return {"k": "ul", "t": t[2:].strip()}
    if t.startswith("> "):
        return {"k": "ref", "t": t[2:].strip()}
    if t.startswith("* "):
        return {"k": "warn", "t": t}
    return {"k": "p", "t": t}


def spans(text):
    """'보통 **굵게** 보통' → [(글, 굵게 여부)]"""
    out = []
    for i, part in enumerate(re.split(r"\*\*(.+?)\*\*", text)):
        if part:
            out.append((part, i % 2 == 1))
    return out or [("", False)]


def item_groups(s):
    """항목을 [(None 또는 하위 화면, [항목])] 로 묶는다 — 팝업 항목은 뒤에 따로 모인다."""
    groups = [(None, [it for it in s["items"] if not it.get("screen") or it.get("screen") == s["id"]])]
    for sub in s["subs"]:
        groups.append((sub, [it for it in s["items"] if it.get("screen") == sub["id"]]))
    return groups


def flow_groups(data, screens=None):
    """흐름 묶음 [{id, title, desc, screens}] — 입력의 flows 가 없으면 경로의 둘째 마디로 묶는다."""
    screens = screens if screens is not None else data["screens"]
    left = {s["id"]: s for s in screens}
    out = []
    for f in data.get("flows") or []:
        got = [left.pop(i) for i in f.get("screens", []) if i in left]
        if got:
            out.append({"id": str(f.get("id", "")), "title": f.get("title", ""), "desc": f.get("desc", ""), "screens": got})
    if left:
        rest = {}
        for s in screens:
            if s["id"] in left:
                seg = [x.strip() for x in re.split(r"[>›]", s.get("path", "")) if x.strip()]
                rest.setdefault(seg[1] if len(seg) > 1 else (seg[0] if seg else "그 밖의 화면"), []).append(s)
        for name, got in rest.items():
            out.append({"id": "%02d" % (len(out) + 1), "title": name, "desc": "", "screens": got})
    return out


def wire_links(s):
    """와이어의 화면 사이 연결 [(도착 화면ID, 이름)] — data-link · data-label"""
    out = []
    for tag in re.findall(r"<[a-zA-Z][^>]*data-link=[^>]*>", s["wire"]):
        to = re.search(r'data-link="([^"]+)"', tag)
        lab = re.search(r'data-label="([^"]+)"', tag)
        if to:
            out.append((to.group(1), lab.group(1) if lab else ""))
    return out


def check_links(sets):
    """시트 사이 연결 점검 — 없는 화면으로 가는 연결, 「이동」에 적혔는데 연결이 없는 화면."""
    known = {}
    for data, screens in sets:
        for s in screens:
            known[s["id"]] = s["id"]
            for x in s["subs"]:
                known[x["id"]] = s["id"]                      # 팝업은 소속 시트로 본다
    warn = []
    for data, screens in sets:
        for s in screens:
            tos = {t for t, _l in wire_links(s)}
            for t in sorted(tos):
                if t not in known:
                    warn.append("%s %s — 화면 사이 연결(data-link)의 도착 %s 이 입력에 없음" % (s["id"], s["title"], t))
            text = " ".join(str(v) for v in (s.get("move") if isinstance(s.get("move"), list) else [s.get("move") or ""]))
            for t in re.findall(r"[A-Z]{2}-[A-Z]{2}-[A-Z]{2}-[A-Z0-9]{2}-\d{5}(?:[PLTB]\d{1,2})?", text):
                if t in known and known[t] != s["id"] and t not in tos:
                    warn.append("%s %s — 「이동」에 적힌 %s 로 가는 화면 사이 연결(data-link)이 없음" % (s["id"], s["title"], t))
    return warn


NO_RE = re.compile(r"^\d{1,2}(-\d{1,2})?$")           # 번호 = N 또는 N-k
VOID = {"br", "img", "input", "hr", "meta", "link", "area", "base", "col", "embed", "source", "track", "wbr"}


class _Tree(HTMLParser):
    """와이어 HTML → 나무({tag, at, kids, text})"""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = {"tag": "", "at": {}, "kids": [], "text": ""}
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        n = {"tag": tag, "at": dict(attrs), "kids": [], "text": ""}
        self.stack[-1]["kids"].append(n)
        if tag not in VOID:
            self.stack.append(n)

    def handle_startendtag(self, tag, attrs):
        self.stack[-1]["kids"].append({"tag": tag, "at": dict(attrs), "kids": [], "text": ""})

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i]["tag"] == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        self.stack[-1]["text"] += data


def wire_numbers(s):
    """와이어의 번호를 문서 순서로 — [{no, kind: el(요소) | block(팝업 · 상태 조각), ctx: 감싸고 있는 번호, sub: 팝업 화면ID, name}]"""
    tree = _Tree()
    tree.feed(s["wire"])
    tree.close()
    out = []

    def classes(n):
        return (n["at"].get("class") or "").split()

    def text(n):
        return n["text"] + "".join(text(k) for k in n["kids"])

    def find(n, cls):
        for k in n["kids"]:
            if cls in classes(k):
                return k
            got = find(k, cls)
            if got:
                return got
        return None

    def walk(n, ctx):
        if "pop" in classes(n):
            sj, sid = find(n, "sj"), find(n, "sj-id")
            no = next((text(k).strip() for k in sj["kids"] if k["tag"] == "b"), "") if sj else ""
            name = next((text(k).strip() for k in sj["kids"] if k["tag"] == "span"), "") if sj else ""
            out.append({"no": no, "kind": "block", "ctx": ctx, "sub": text(sid).strip() if sid else "", "name": name})
            ctx = no or ctx
        elif "data-no" in n["at"]:
            no = (n["at"]["data-no"] or "").strip()
            out.append({"no": no, "kind": "el", "ctx": ctx, "sub": "", "name": ""})
            ctx = no or ctx
        for k in n["kids"]:
            walk(k, ctx)

    walk(tree.root, None)
    return out


def sub_numbers(s):
    """팝업 화면ID → 그 조각의 번호 (와이어의 sj-id 로 찾는다)"""
    return {n["sub"]: n["no"] for n in wire_numbers(s) if n["kind"] == "block" and n["sub"]}


def no_width(items):
    """설명의 번호 칸 너비 — 가이드 값 54, 번호가 길면(10-10 …) 늘린다."""
    longest = max([len(str(it.get("no", ""))) for it in items] + [1])
    return 54 if longest <= 4 else 54 + 14 * (longest - 4)


def check(s):
    """번호 규칙(N · N-k) · 와이어와 설명의 1:1 등 작성 규칙 점검 — 경고 목록."""
    warn = []
    nums = wire_numbers(s)
    wire_nos = [n["no"] for n in nums]
    item_nos = [str(it.get("no", "")).strip() for it in s["items"]]
    sub_ids = {x["id"] for x in s["subs"]}
    titled = {n["no"] for n in nums if n["kind"] == "block" and n["sub"] in sub_ids}     # 팝업 구역 제목 줄이 설명을 맡는 번호

    for n in nums:
        if not NO_RE.match(n["no"]):
            what = "팝업 · 상태 조각 「%s」" % n["name"] if n["kind"] == "block" else "요소"
            warn.append("번호 「%s」(%s) — 번호는 N 또는 N-k(부모 번호-순번) 형태" % (n["no"] or "없음", what))
    good = [n for n in nums if NO_RE.match(n["no"])]
    roots = [n["no"] for n in good if "-" not in n["no"]]
    for n in good:
        root = n["no"].split("-")[0]
        if n["kind"] == "block" and "-" not in n["no"]:
            warn.append("팝업 · 상태 조각 「%s」의 번호 %s — 그것을 여는 요소의 번호에 -1, -2 를 붙인 하위 번호여야 함" % (n["name"], n["no"]))
        if "-" in n["no"] and root not in roots:
            warn.append("하위 번호 %s 의 부모 번호 %s 이 와이어에 없음" % (n["no"], root))
        if n["ctx"] and NO_RE.match(n["ctx"]):
            up = n["ctx"].split("-")[0]
            if "-" not in n["no"] or root != up:
                warn.append("번호 %s 는 %s 안에 있음 — 하위 번호 %s-k 로 적어야 함" % (n["no"], n["ctx"], up))

    def seq(vals, label):
        vals = sorted(set(vals))
        if vals and vals != list(range(1, len(vals) + 1)):
            warn.append("%s 번호가 1부터 이어지지 않음: %s" % (label, ", ".join(map(str, vals))))

    seq([int(r) for r in roots], "1단계")
    for r in sorted(set(roots), key=int):
        seq([int(n["no"].split("-")[1]) for n in good if n["no"].startswith(r + "-")], "%s 의 하위" % r)
    for n in sorted({x for x in wire_nos if x and wire_nos.count(x) > 1}):
        warn.append("와이어 번호 %s 가 두 번 이상 쓰임" % n)

    for n in good:
        if n["no"] not in item_nos and n["no"] not in titled:
            warn.append("와이어 번호 %s 에 짝이 되는 항목정의가 없음" % n["no"])
    for n in item_nos:
        if n and n not in wire_nos:
            warn.append("항목정의 %s 에 짝이 되는 와이어 번호가 없음" % n)
        if n in titled:
            warn.append("항목정의 %s — 팝업 구역 제목 줄이 이미 이 번호를 맡음(항목에서 뺌)" % n)
    for n in sorted({n for n in item_nos if n and item_nos.count(n) > 1}):
        warn.append("항목정의 번호 %s 가 두 번 이상 쓰임" % n)
    for x in s["subs"]:
        if x["id"] not in {n["sub"] for n in nums}:
            warn.append("팝업 %s — 와이어에 이 화면 ID(sj-id)를 단 조각이 없음" % x["id"])
    for _sub, items in item_groups(s):
        here, seen = {str(it.get("no", "")) for it in items}, set()
        for it in items:
            no = str(it.get("no", ""))
            if "-" in no and no.split("-")[0] in here and no.split("-")[0] not in seen:
                warn.append("항목정의 %s 가 부모 %s 보다 앞에 있음" % (no, no.split("-")[0]))
            seen.add(no)

    ids = set(re.findall(r'id="([^"]+)"', s["wire"]))
    for g in re.findall(r'data-go="#([^"]+)"', s["wire"]):
        if g not in ids:
            warn.append("연결선 대상 #%s 이 와이어에 없음" % g)
    known = sub_ids | {s["id"], None, ""}
    for it in s["items"]:
        if it.get("screen") not in known:
            warn.append("항목정의 %s 의 screen(%s)이 subs 에 없음" % (it.get("no"), it.get("screen")))
        for ln in it.get("lines", []):
            if re.match(r"^\d+(-\d+)*\.\s", str(ln).strip()):
                warn.append("항목정의 %s 의 줄 「%s」 — 행 안에서 번호를 다시 매기지 않음(하위 번호 항목으로 빼거나 굵은 소제목 · 가. 나.)" % (it.get("no"), str(ln).strip()[:18]))
    for m in re.findall(r"#[0-9a-fA-F]{6}\b|\b\d+px\b", "\n".join("\n".join(it.get("lines", [])) for it in s["items"])):
        warn.append("설명에 색상값 · 픽셀 크기(%s) — 디자인 단계에서 정할 값" % m)
    edge = s.get("edge")
    if edge is not None:                                     # 예외 점검의 꼴 — 화면마다 채웠는지는 PRD 로 옮긴 뒤 build_prd.py 가 본다
        if not isinstance(edge, dict) or set(edge) - {"적용", "확인 필요", "미해당"}:
            warn.append("edge — 「적용」 · 「확인 필요」 · 「미해당」 세 칸의 묶음 형태 필요")
        else:
            names = [x for v in edge.values() for x in (v if isinstance(v, (dict, list, tuple)) else [p.strip() for p in str(v or "").split("·")]) if x]
            bad = [x for x in names if x not in EDGE_ITEMS and x != "나머지"]
            if bad:
                warn.append("edge 의 항목 「%s」 — 쓰는 항목은 %s" % (" · ".join(bad), " · ".join(EDGE_ITEMS)))
            if "나머지" not in names and set(EDGE_ITEMS) - set(names):
                warn.append("edge 에 판정이 없는 항목: %s" % " · ".join(x for x in EDGE_ITEMS if x not in names))
            held = [k for v in edge.values() if isinstance(v, dict) for k, x in v.items()
                    if re.fullmatch(r"\s*\(.*\)\s*", str(x or ""), re.S) and not re.search(r"\b[A-Z]{1,4}-[A-Z0-9-]*\d", str(x))]
            if held:                                             # 양식의 「(규칙 한 줄 또는 정책 ID)」 같은 자리 표시가 그대로 남은 칸
                warn.append("edge 의 「%s」 설명 — 양식 자리 표시 그대로(규칙 한 줄 · 정책 ID · 미결 번호로 교체)" % " · ".join(held))
    seo = s.get("seo")
    if seo is not None:                                      # 「검색 · AI 노출」 정의의 꼴 — 채웠는지는 scripts/seo_geo.py plan 이 본다
        if not isinstance(seo, dict):
            warn.append("seo — 칸 이름과 값의 묶음 형태 필요(index · query · title · desc · h1 · answer · schema · note)")
        else:
            for k in seo:
                if k not in dict(SEO_LABELS):
                    warn.append("seo 의 칸 「%s」 — 쓰는 칸은 %s" % (k, " · ".join(k2 for k2, _l in SEO_LABELS)))
            if str(seo.get("index") or "").strip() not in SEO_INDEX:
                warn.append("seo.index 값 「%s」 — 「대상」 또는 「제외」" % str(seo.get("index") or "").strip())
            ans = str(seo.get("answer") or "").strip()
            if NO_RE.match(ans) and ans not in wire_nos:
                warn.append("seo.answer 의 번호 %s — 와이어에 없는 번호(답 문장이 놓이는 요소의 번호 필요)" % ans)
    return warn


# ------------------------------------------------------------------ HTML

KNOWN = {}                    # 화면ID → 그 화면이 있는 시트 파일의 화면ID (main 에서 채운다)


def linked(text):
    """글 속의 화면 ID 를 그 시트로 가는 링크로 바꾼다(없는 화면은 그대로)."""
    def one(m):
        return '<a href="%s.html">%s</a>' % (KNOWN[m.group(0)], m.group(0)) if m.group(0) in KNOWN else m.group(0)
    return re.sub(r"[A-Z]{2}-[A-Z]{2}-[A-Z]{2}-[A-Z0-9]{2}-\d{5}(?:[PLTB]\d{1,2})?", one, esc(text))


def line_html(raw):
    ln = parse_line(raw)
    cls = {"b": "ln b", "p": "ln", "ul": "ln ul", "ref": "ln ul ref", "warn": "ln warn", "blank": "ln"}[ln["k"]]
    body = "".join("<b>%s</b>" % linked(t) if b else linked(t) for t, b in spans(ln["t"]))
    return '<span class="%s">%s</span>' % (cls, body or "&nbsp;")


def desc_html(s):
    wide, sub_no = no_width(s["items"]), sub_numbers(s)
    out = ['<aside class="ds"%s>' % (' style="--no-w:%dpx"' % wide if wide != 54 else ""), '<div class="ds-req">REQ. ID</div>',
           '<div class="ds-txt"><p>%s</p></div>' % "<br>".join(linked(x) for x in info_lines(s) or ["-"])]
    for sub, items in item_groups(s):
        if sub is None:
            out.append('<div class="ds-fix">Description</div>')
            if s["policy"]:
                out.append('<div class="ds-com"><p><b>공통정책 및 정의</b></p>%s</div>' % "".join("<p>%s</p>" % esc(x) for x in s["policy"]))
            seo = seo_lines(s)
            if seo:                                          # SEO · GEO 적용 대상 프로젝트 — 화면별 검색 · AI 노출 정의
                out.append('<div class="ds-com ds-seo"><p><b>검색 · AI 노출</b></p>%s</div>' % "".join("<p>%s</p>" % esc(x) for x in seo))
        else:
            if not items:
                continue
            out.append('<div class="ds-fix">%s%s — %s %s</div>' % (esc(sub_no[sub["id"]] + " · " if sub_no.get(sub["id"]) else ""),
                                                             esc(str(sub.get("type", "Popup")).upper()), esc(sub["id"]), esc(sub["title"])))
            lines = info_lines(sub, with_req=False) + list(sub.get("policy", []))
            if lines:
                out.append('<div class="ds-com">%s</div>' % "".join("<p>%s</p>" % linked(x) for x in lines))
        for it in items:
            rows = [line_html(it.get("title", "")).replace('class="ln"', 'class="ln b"')]
            if it.get("lines"):
                rows += [line_html(x) for x in it["lines"]]
            out.append('<div class="ds-item"><div class="ds-no">%s</div><div class="ds-body">%s</div></div>'
                       % (esc(it.get("no", "")), "".join(rows)))
    out.append("</aside>")
    return "\n".join(out)


def header_cells(data, s):
    """Page Index 두 줄 — [(글, 라벨인지)] × 7 씩."""
    channel = s.get("channel") or data.get("channel") or VARIANT_CHANNEL.get(data.get("variant", "pc"), "PC WEB")
    date = str(data.get("date", ""))
    ver = data.get("version", "")
    top = [("Page Name", 1), (s["title"], 0), ("Local", 1), (data.get("local", "KO"), 0), ("Page Code", 1), ("Author", 1), ("Date (Ver.)", 1)]
    low = [("Route", 1), (s.get("path", ""), 0), ("Channel", 1), (channel, 0), (s["id"], 0), (data.get("author", "-"), 0),
           ("%s (%s)" % (date, ver) if ver else date, 0)]
    return top, low


def history_html(data):
    rows = data.get("history") or []
    if not rows:
        return ""
    lines = ["    [%s] %s · 수정 페이지: %s · 내역: %s" % (r.get("date", ""), r.get("author", ""), r.get("pages", ""), r.get("note", "")) for r in rows]
    return '<meta name="revision" content="%s">\n<!-- ═══ 수정 이력 ═══\n%s\n-->' % (esc(rows[0].get("date", "")), "\n".join(lines).replace("--", "—"))


def frd_block(data, s):
    """시트 한 장의 본문(<div class="frd"> …) — 시트 파일과 플로우맵이 함께 쓴다."""
    top, low = header_cells(data, s)
    cells = "".join('<div class="%s">%s</div>' % (("l " if lab else "") + "r1", esc(t)) for t, lab in top)
    cells += "".join('<div class="%s">%s</div>' % ("l" if lab else "", esc(t)) for t, lab in low)
    return """<div class="frd">
<div class="frd-in">
<header class="pi">%s</header>
<div class="bd">
<section class="wf">
%s
</section>
%s
</div>
</div>
</div>""" % (cells, s["wire"], desc_html(s))


def page_html(data, s, prev, nxt, css, icons, js, flow=False):
    nav = '<a href="index.html">목록</a>' + ('<a href="flowmap.html#%s">화면 플로우맵</a>' % esc(s["id"]) if flow else "")
    if prev:
        nav = '<a href="%s.html">이전</a>' % prev["id"] + nav
    if nxt:
        nav += '<a href="%s.html">다음</a>' % nxt["id"]
    return """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
%s
<title>%s %s</title>
%s
<style>
%s
</style>
</head>
<body>
%s
%s
<div class="tool">%s<button id="fit" type="button">100%%로 보기</button></div>
<script>
%s
</script>
</body>
</html>
""" % (history_html(data), esc(s["id"]), esc(s["title"]), FONT_LINKS, css, icons, frd_block(data, s), nav, js)


def flowmap_html(sets, css, icons, js):
    """화면 플로우맵 — 모든 시트를 흐름 묶음별로 늘어놓고 화면 사이 연결(data-link)을 그린다. 배치 · 길 찾기는 route.js."""
    first = sets[0][0]
    groups, owner, info, sheets = [], {}, {}, []
    for data, screens in sets:
        low = header_cells(data, screens[0])[1]
        for g in flow_groups(data, screens):
            groups.append({"id": g["id"], "title": g["title"], "desc": g["desc"], "screens": [x["id"] for x in g["screens"]]})
            for x in g["screens"]:
                owner[x["id"]] = x["id"]
                for y in x["subs"]:
                    owner[y["id"]] = x["id"]
                info[x["id"]] = {"title": x["title"], "path": x.get("path", ""), "channel": low[3][0], "items": len(x["items"]),
                                 "subs": ["%s %s" % (y["id"], y["title"]) for y in x["subs"]], "purpose": x.get("purpose", "")}
                sheets.append('<article class="fm-sheet" data-id="%s">\n%s\n</article>' % (esc(x["id"]), frd_block(data, x)))
    conf = json.dumps({"project": first.get("project", ""), "groups": groups, "owner": owner, "info": info},
                      ensure_ascii=False).replace("</", "<\\/")
    return """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
%s
<title>%s 화면 플로우맵</title>
%s
<style>
%s
%s
</style>
</head>
<body class="map">
%s
<header class="fm-top">
<a class="fm-back" href="index.html">목록</a>
<strong>%s 화면 플로우맵</strong><span id="count"></span>
<div class="fm-tools"><button id="lines" type="button" aria-pressed="true">연결선</button><button id="out" type="button" aria-label="축소">−</button><span id="zoom">100%%</span><button id="in" type="button" aria-label="확대">+</button><button id="all" type="button">전체 <kbd>1</kbd></button></div>
</header>
<nav class="fm-list" id="list" aria-label="화면 목록"></nav>
<main class="fm-view" id="view"><div class="fm-stage" id="stage">
%s
<svg id="flows" xmlns="http://www.w3.org/2000/svg"></svg>
</div><p class="fm-hint">끌어서 이동 · <kbd>Ctrl</kbd> + 휠 확대 · <kbd>1</kbd> 전체 · <kbd>2</kbd> 고른 화면 · 연결선을 누르면 연결 정보 · <kbd>Esc</kbd> 선택 해제</p></main>
<aside class="fm-info" id="info" aria-live="polite"></aside>
<script>window.frdMap = true; window.FRD = %s;</script>
<script>
%s
</script>
<script>
%s
</script>
<script>
%s
</script>
</body>
</html>
""" % (history_html(first), esc(first.get("project", "")), FONT_LINKS, css, (TPL / "flowmap.css").read_text(encoding="utf-8"), icons,
       esc(first.get("project", "")), "\n".join(sheets), conf, js, (TPL / "route.js").read_text(encoding="utf-8"),
       (TPL / "flowmap.js").read_text(encoding="utf-8"))


INDEX_CSS = """*{margin:0;padding:0;box-sizing:border-box}body{font-family:Pretendard,'Noto Sans KR','Apple SD Gothic Neo','Malgun Gothic',sans-serif;color:#14130f;background:#f1ede5;word-break:keep-all}
main{max-width:1120px;margin:0 auto;padding:56px 24px 80px}h1{font-size:28px;line-height:1.4;margin-bottom:6px}h2{font-size:18px;line-height:1.5;margin:32px 0 10px}p{font-size:15px;line-height:1.6;color:#5c574c}
.tw{overflow-x:auto}table{width:100%;min-width:760px;border-collapse:collapse;background:#fff;font-size:15px;line-height:1.5}th,td{padding:12px 14px;border:1px solid #d9d2c3;text-align:left;vertical-align:top}th{background:#e5e5e5}a{color:inherit}"""


def index_rows(screens):
    return "".join("<tr><td><a href=\"%s.html\">%s</a></td><td>%s</td><td>%s</td><td>%d</td><td>%s</td></tr>" % (
        esc(s["id"]), esc(s["id"]), esc(s["title"]), esc(s.get("path", "")), len(s["items"]),
        "<br>".join(esc("%s %s" % (x["id"], x["title"])) for x in s["subs"]) or "-") for s in screens)


def index_html(sets, flow=False):
    """목록 — sets = [(입력, 화면들)] 을 채널별 표로. flow = 플로우맵을 함께 만들 때"""
    first = sets[0][0]
    total = sum(len(sc) for _d, sc in sets)
    body = ""
    for data, screens in sets:
        low = header_cells(data, screens[0])[1]
        body += ('<h2>%s</h2><div class="tw"><table><thead><tr><th>Page Code</th><th>Page Name</th><th>Route</th><th>항목</th>'
                 "<th>함께 있는 화면</th></tr></thead><tbody>%s</tbody></table></div>") % (esc(low[3][0]), index_rows(screens))
    low = header_cells(first, sets[0][1][0])[1]
    return """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
%s
<title>%s 화면설계서 목록</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard-dynamic-subset.min.css">
<style>%s</style>
</head>
<body><main>
<h1>%s 화면설계서</h1>
<p>%s · 작성자 %s · 화면 %d장%s</p>
%s
</main></body>
</html>
""" % (history_html(first), esc(first.get("project", "")), INDEX_CSS, esc(first.get("project", "")), esc(low[6][0]),
       esc(first.get("author", "-")), total, ' · <a href="flowmap.html">화면 플로우맵 보기</a>' if flow else "", body)


def assets():
    return ((TPL / "frd.css").read_text(encoding="utf-8") + "\n" + (TPL / "wire.css").read_text(encoding="utf-8"),
            (TPL / "icons.svg").read_text(encoding="utf-8"), (TPL / "frd.js").read_text(encoding="utf-8"))


# ------------------------------------------------------------------ 관리자 템플릿
# 관리자(백오피스) 화면의 와이어는 관리자 템플릿(templates/admin-{이름}.html — 원본 feature-spec-sb 에서 온 .adm-* 부품)으로 그린다.
# 입력의 "admin_template" 값: common(기본) · krds · chatbot · none(쓰지 않음). 적지 않았으면 와이어에 .admin-canvas 가 있을 때 common.
ADMIN_CHANNEL_RE = re.compile(r"admin|관리자|어드민|백오피스|back\s*office|(?<![a-z])bo(?![a-z])", re.I)
ADMIN_OFF = ("none", "no", "off", "-")


def admin_template(data):
    """이 입력이 쓰는 관리자 템플릿 이름 — 쓰지 않으면 빈 문자열."""
    name = re.sub(r"^admin-", "", str(data.get("admin_template") or "").strip().lower())
    if name in ADMIN_OFF:
        return ""
    if not name and any("admin-canvas" in (s.get("wire") or "") for s in data.get("screens") or []):
        name = "common"
    return name


def admin_css(names):
    """관리자 템플릿 스타일 + 시트 맞춤(admin-fit.css) + 와이어 키트 혼용 정리(admin-mix.css). 템플릿을 쓰지 않으면 빈 문자열."""
    out = ""
    for name in sorted({n for n in names if n}):
        p = ROOT / "templates" / ("admin-%s.html" % name)
        if not p.exists():
            have = sorted(x.stem[len("admin-"):] for x in (ROOT / "templates").glob("admin-*.html"))
            sys.exit("[ERROR] 관리자 템플릿 없음: %s (쓸 수 있는 템플릿: %s)" % (p, " · ".join(have) or "-"))
        out += "\n/* 관리자 템플릿 — templates/admin-%s.html */\n" % name + re.sub(r"</?style[^>]*>", "", p.read_text(encoding="utf-8")).strip() + "\n"
    if out:
        out += (TPL / "admin-fit.css").read_text(encoding="utf-8") + "\n" + K.MIX_CSS.read_text(encoding="utf-8")
    return out


def check_admin(data, s):
    """관리자 채널의 화면은 관리자 템플릿 부품으로 그렸는지 본다."""
    warn = []
    off = str(data.get("admin_template") or "").strip().lower() in ADMIN_OFF
    used = "admin-canvas" in s["wire"]
    if ADMIN_CHANNEL_RE.search(str(data.get("channel") or "")) and not off and not used:
        warn.append('관리자 화면인데 관리자 템플릿 미적용 — 와이어를 templates/admin-common.html 부품(.admin-canvas · .adm-*)으로 작성'
                    '(guides/frd-writing.md §4.1 · 쓰지 않기로 정했으면 입력에 "admin_template": "none")')
    if used and off:
        warn.append('와이어가 관리자 템플릿(.admin-canvas)을 쓰는데 입력은 "admin_template": "none" — 스타일이 실리지 않음')
    if used and re.search(r'class="[^"]*\badm-num\b', s["wire"]):
        warn.append("템플릿의 번호 배지(.adm-num)는 쓰지 않음 — 번호는 시트 방식(class=\"mk\" data-no)으로 단다")
    return warn


def main():
    ap = argparse.ArgumentParser(description="화면설계서(FRD 시트) HTML 만들기")
    ap.add_argument("--input", required=True, nargs="+", help="screens.json (form: frd) — 채널마다 하나, 여러 개 가능")
    ap.add_argument("--output", help="결과 폴더 (--check 만 할 때는 생략)")
    ap.add_argument("--only", action="append", help="이 화면ID 만 (여러 번 쓸 수 있음)")
    ap.add_argument("--check", action="store_true", help="작성 규칙만 점검하고 파일은 만들지 않음")
    ap.add_argument("--screen-flow", dest="flow", action="store_true",
                    help="화면 플로우 적용(선택 사항 · 사용자가 확인했을 때만) — 플로우맵 flowmap.html 을 함께 만들고 화면 사이 연결(data-link)을 점검")
    args = ap.parse_args()
    if not args.check and not args.output:
        ap.error("--output 이 필요합니다")

    sets = [(d, d["screens"]) for d in (load_screens(x) for x in args.input)]
    flat = [(d, s) for d, sc in sets for s in sc]
    bad, seen = 0, set()
    vers = sorted({str(d.get("version") or "") for d, _sc in sets})
    if len(vers) > 1:                                               # 화면설계서는 한 문서 — 입력 파일을 나눠도 판은 하나(guides/frd-writing.md)
        bad += 1
        print("  [점검] 입력 파일의 version 이 서로 다름(%s) — 화면설계서 한 문서의 판으로 맞춤" % " · ".join(vers))
    for d_, s in flat:
        if s["id"] in seen:
            sys.exit("[ERROR] 화면ID 가 두 번 나옵니다: %s" % s["id"])
        seen.add(s["id"])
        for w in check(s) + check_admin(d_, s):
            bad += 1
            print("  [점검] %s %s — %s" % (s["id"], s["title"], w))
        if admin_template(d_) and "admin-canvas" in s["wire"]:        # 섞어 쓴 와이어 키트 부품 — 지적이 아니라 안내
            for line in K.notes(s["wire"]):
                print("  [안내] %s %s — %s" % (s["id"], s["title"], line))
    links = sum(len(wire_links(s)) for _d, s in flat)
    if args.flow:
        for w in check_links(sets):
            bad += 1
            print("  [점검] " + w)
        if not links:
            bad += 1
            print("  [점검] 화면 플로우 적용(--screen-flow)인데 화면 사이 연결(data-link)이 하나도 없음")
    if args.check:
        print("점검 끝 — 화면 %d장%s · 지적 %d건" % (len(flat), " · 화면 사이 연결 %d개" % links if args.flow else "", bad))
        sys.exit(1 if bad else 0)

    for _d, s in flat:
        KNOWN[s["id"]] = s["id"]
        for x in s["subs"]:
            KNOWN[x["id"]] = s["id"]
    css, icons, js = assets()
    extra = {id(d): admin_css([admin_template(d)]) for d, _sc in sets}        # 관리자 템플릿을 쓰는 입력의 시트에만 싣는다
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    done = 0
    for i, (data, s) in enumerate(flat):
        if args.only and s["id"] not in args.only:
            continue
        text = page_html(data, s, flat[i - 1][1] if i else None, flat[i + 1][1] if i + 1 < len(flat) else None, css + extra[id(data)], icons, js, args.flow)
        _write(out / (s["id"] + ".html"), text)
        done += 1
        print("  %s.html  %s — 항목 %d · 함께 있는 화면 %d (%s바이트)" % (s["id"], s["title"], len(s["items"]), len(s["subs"]), format(len(text.encode("utf-8")), ",")))
    if not args.only:
        _write(out / "index.html", index_html(sets, args.flow))
        if args.flow:
            _write(out / "flowmap.html", flowmap_html(sets, css + admin_css([admin_template(d) for d, _sc in sets]), icons, js))
            print("  index.html · flowmap.html  목록 · 화면 플로우맵(화면 사이 연결 %d개)" % links)
        elif (out / "flowmap.html").exists():
            (out / "flowmap.html").unlink()                              # 플로우 없이 다시 만들면 옛 플로우맵은 남기지 않는다
            print("  flowmap.html 삭제 — 화면 플로우 미적용(--screen-flow 없음)")
    for d, sc in sets:
        if admin_template(d):
            print("  관리자 템플릿 admin-%s 적용 — %s (%d장)" % (admin_template(d), d.get("channel") or "관리자", len(sc)))
    print("시트 %d장 → %s%s" % (done, out, " · 점검 지적 %d건" % bad if bad else ""))


if __name__ == "__main__":
    main()
