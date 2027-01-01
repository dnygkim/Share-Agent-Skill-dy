#!/usr/bin/env python3
"""sb_to_prd.py — 화면설계서 입력(screens.json)의 Description 을 추적형 PRD 의 화면 상세 원고 초안으로 옮긴다.

D-3 화면설계의 PRD 반영에서 쓴다. 화면설계서가 끝난 화면을 PRD 원고(01-N_화면상세_{채널}.md)에 화면 단위로 더한다.
옮긴 것은 초안이다 — 근거 요구사항 · 사용자·권한 · 생성·변경 데이터, 소절 나누기, 정책 ID, 미결 블록은 사람이 채운다.

사용법 (리포 루트 기준):
    python scripts/sb_to_prd.py "output/{slug}/_workspace/frd-fo.json" \
        --screens "output/{slug}/_workspace/screen-list.json" \
        --flow "output/{slug}/C. Service Flow/{코드}-AN-플로우차트-v0.1-{YYYYMMDD}.md" \
        --config "output/{slug}/B. PRD/원고/prd.config.json" -o "output/{slug}/B. PRD/원고"

    --replace 화면ID …   이미 원고에 있는 화면을 화면설계서 내용으로 다시 쓴다(손으로 채운 내용이 지워진다)
    --edge               이미 원고에 있는 화면의 개요 표에 「예외 점검」 행만 더하거나 맞춘다(다른 내용은 건드리지 않는다)
    --seo                이미 원고에 있는 화면의 개요 표에 「검색 · AI 노출」 행만 더하거나 맞춘다(다른 내용은 건드리지 않는다)
    --dry-run            파일을 쓰지 않고 무엇이 더해질지만 보여 준다

입력은 두 가지를 모두 받는다 — FRD 시트 입력("form": "frd" · build_frd.py 와 같은 파일)과 종전 2560 시트 입력(generate_sb.py).

옮기는 대응 — FRD 시트 (기본):
    화면 · subs 하나              → ### {화면ID} {화면명}
    purpose · actor · entry · move · data · req → 개요 표 「목적」 · 「사용자·권한」 · 「진입」 · 「이동」 · 「생성·변경 데이터」 · 「근거 요구사항」
    edge (예외 점검 10항목)              → 개요 표 「예외 점검」 — 적용 · 확인 필요 · 미해당 (guides/exception-check.md)
    seo (SEO · GEO 적용 대상 프로젝트)  → 개요 표 「검색 · AI 노출」 — 색인 · 대표 질의 · 제목 · 설명 · 큰 제목 · 답 문장 자리 · 구조화 데이터 (rules/seo-geo.md §3.2)
    항목정의(items) 하나            → 기능 행 하나 — title = 「항목」, 줄 = 「규칙」, 「* …」(빨강) = 「예외·안내 문구」
    예외 줄만 있는 하위 항목(N-k)    → 행을 따로 만들지 않고 부모 항목(N)의 「예외·안내 문구」에 합친다(상태 조각)
    굵은 소제목(**…**)이 둘 이상     → 그 제목을 줄 앞에 붙인다(하나뿐이면 제목은 뺀다)
    「> …」(파랑)                  → 「규칙」 끝에 「근거: …」
    와이어 번호 인용 (3-1) (4-2)    → 뺀다 (PRD 에는 그 번호가 없다)

옮기는 대응 — 종전 2560 시트:
    screens[].id · 화면명        → ### {화면ID} {화면명}          (화면명은 화면 목록의 이름, 없으면 title)
    「화면 설명」 문단             → 개요 표 「목적」
    Description 섹션 하나          → 소절 하나 (#### N. …)          「Description」 섹션의 소절 이름은 「화면 구성」
    번호 항목 하나(lvl1)           → 기능 행 하나 — 「항목」
    그 아래 lvl2 · lvl3 · lvl4      → 「규칙」 (줄마다 <br>)
    note(* …)                      → 「예외·안내 문구」
    섹션 제목에 다른 화면 ID        → 그 화면(Popup · Layer · Bottom Sheet)을 따로 ### 화면으로
    플로우차트 문서 「화면 연결」 표 → 개요 표 「진입」 · 「이동」      (--flow 를 넘겼을 때)
    Description 안의 요구 ID        → 개요 표 「근거 요구사항」

이미 원고에 있는 화면은 건드리지 않는다(--replace 로 지정한 화면만 다시 쓴다).
표준 라이브러리만 사용 · Python 3.9 호환.
"""
import argparse
import glob
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

REQ_RE = re.compile(r"REQ-(?:[A-Z][A-Z0-9]{1,3}-)?\d{3}")          # build_prd.py 와 같은 값
SUFFIX_TYPES = {"Popup", "Layer", "Tab", "Bottom Sheet", "BottomSheet"}
LINE_CLASSES = ("lvl1", "lvl2", "lvl3", "lvl4", "note", "reason")
# 서브 캔버스 섹션 제목 앞에 붙는 말 (「DIALOG — 화면ID 화면명」 → 소절 이름은 화면명만)
SUB_WORD_RE = re.compile(r"^\[?(?:DIALOG|MODAL|POPUP|LAYER|BOTTOM\s*SHEET|다이얼로그|모달|팝업|레이어|바텀\s*시트)\]?[\s\-—·:]*", re.I)
NOTE = ("<!-- 화면 상세 원고 — 화면은 scripts/sb_to_prd.py 가 화면설계서 Description 에서 초안으로 옮기고 사람이 채운다.\n"
        "     이미 있는 화면은 스크립트가 건드리지 않는다. 표기 규칙은 guides/prd-trace-guide.md §4.9 -->")
META_ROWS = ["화면 유형", "근거 요구사항", "목적", "사용자·권한", "진입", "이동", "생성·변경 데이터", "미결 표시"]
# SEO · GEO 적용 대상 프로젝트 — 화면설계서에 seo 칸이 있는 화면만 개요 표 끝에 이 행을 둔다 (build_prd.py 가 유무를 점검)
SEO_ROW = "검색 · AI 노출"
SEO_LABELS = (("index", "색인"), ("query", "대표 질의"), ("title", "제목"), ("desc", "설명"), ("h1", "큰 제목"), ("answer", "답 문장 자리"),
              ("schema", "구조화 데이터"), ("note", "그 밖"))          # build_frd.py 와 같은 값
# 화면마다 돌리는 예외 점검 10항목 — 화면설계서 입력의 edge 칸 → 개요 표 「예외 점검」 (guides/exception-check.md · build_prd.py 와 같은 값)
EDGE_ROW = "예외 점검"
EDGE_ITEMS = ("실패", "빈 값", "동시", "시간", "개수", "옛 데이터", "권한", "상태 중복", "좁은 폭", "다른 경로")
EDGE_OF = {}
SEO_OF = {}                                                          # {화면ID: 「검색 · AI 노출」 칸의 줄} — --seo 가 이미 있는 화면에 쓴다


def warn(msg):
    print("  [주의] " + msg, file=sys.stderr)


def read_text(path):
    raw = Path(path).read_bytes()
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return raw.decode("utf-16")
    if raw[:3] == b"\xef\xbb\xbf":
        return raw[3:].decode("utf-8")
    return raw.decode("utf-8")


def read_json(path):
    try:
        return json.loads(read_text(path))
    except (OSError, ValueError) as e:
        sys.exit("[오류] JSON 을 읽지 못함: %s — %s" % (path, e))


def clean(s):
    return re.sub(r"\s+", " ", str(s or "").replace("\xa0", " ")).strip()


def cell(lines):
    """표 한 칸 — 여러 줄은 <br>, 세로선은 이스케이프. 빈 칸은 「-」"""
    if isinstance(lines, str):
        lines = [lines]
    out = [clean(x).replace("|", "\\|") for x in lines if clean(x)]
    return "<br>".join(out) if out else "-"


# ───────────────────────── Description 읽기 ─────────────────────────

class DescParser(HTMLParser):
    """desc-panel 안의 섹션 · 번호 항목 · 줄을 모은다.
    sections = [{"header": 제목, "blocks": [[(종류, 글), …], …]}]  — 종류: lvl1~4 · note · reason · text"""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.sections, self.depth, self.panel = [], 0, None
        self.in_header = False
        self.block, self.line = None, None

    @staticmethod
    def classes(attrs):
        return (dict(attrs).get("class") or "").split()

    def handle_starttag(self, tag, attrs):
        cls = self.classes(attrs)
        if tag == "div":
            self.depth += 1
            if "desc-panel" in cls and self.panel is None:
                self.panel = self.depth
            elif self.panel is not None and "desc-section" in cls:
                self.sections.append({"header": "", "blocks": []})
            elif self.panel is not None and "desc-section-header" in cls:
                self.in_header = True
            return
        if self.panel is None:
            return
        if tag == "p" and "desc-block" in cls:
            if not self.sections:
                self.sections.append({"header": "", "blocks": []})
            self.block, self.line = [], None
        elif self.block is not None and tag == "span":
            kind = next((c for c in cls if c in LINE_CLASSES), None)
            if kind:
                self.end_line()
                self.line = [kind, ""]
        elif self.block is not None and tag == "br":
            self.end_line()

    def handle_endtag(self, tag):
        if tag == "div":
            if self.panel is not None and self.depth == self.panel:
                self.panel = -1                      # 패널 끝 — 이후는 읽지 않는다
            self.in_header = False
            self.depth -= 1
        elif tag == "p" and self.block is not None:
            self.end_line()
            if self.block:
                self.sections[-1]["blocks"].append(self.block)
            self.block = None

    def handle_data(self, data):
        if self.panel is None or self.panel == -1:
            return
        if self.in_header and self.sections:
            self.sections[-1]["header"] += data
        elif self.block is not None:
            if self.line is None:
                self.line = ["text", ""]
            self.line[1] += data

    def end_line(self):
        if self.line is not None and clean(self.line[1]):
            self.block.append((self.line[0], clean(self.line[1])))
        self.line = None


def parse_desc(body):
    p = DescParser()
    p.feed(body or "")
    p.close()
    for s in p.sections:
        s["header"] = clean(s["header"])
    return [s for s in p.sections if s["blocks"] or s["header"]]


def strip_no(s):
    return re.sub(r"^\s*(?:\(?\d{1,2}[.)]|[①-⑳])\s*", "", s).strip()


def block_rows(block):
    """번호 항목 하나 → [(항목, 규칙 줄들, 예외 줄들)]"""
    rows, cur = [], None
    for kind, text in block:
        if kind == "lvl1":
            cur = [strip_no(text), [], []]
            rows.append(cur)
            continue
        if cur is None:
            cur = ["(항목명 없음)", [], []]
            rows.append(cur)
        if kind == "note":
            cur[2].append(re.sub(r"^[*※]\s*", "", text))
        elif kind == "lvl2":
            cur[1].append(re.sub(r"^[•·\-–]\s*", "", text))
        elif kind == "reason":
            cur[1].append(text if re.match(r"^(이유|근거|※)", text) else "이유: " + text)
        else:
            cur[1].append(text)
    return [tuple(r) for r in rows]


# ───────────────────────── 화면 목록 · 화면 연결 ─────────────────────────

def load_screen_list(path):
    data = read_json(path)
    scr = data.get("screens") if isinstance(data, dict) else data
    return [s for s in (scr or []) if isinstance(s, dict)]


def flow_links(path):
    """플로우차트 문서의 「화면 연결」 표들 → [(출발, 트리거, 도착)]"""
    out, on, head = [], False, None
    for ln in read_text(path).replace("\r\n", "\n").split("\n"):
        s = ln.strip()
        if s.startswith("#"):
            on, head = bool(re.match(r"^#{2,5}\s*화면 연결\s*$", s)), None
            continue
        if not on or not s.startswith("|"):
            continue
        c = [x.strip() for x in re.split(r"(?<!\\)\|", s.strip("|"))]
        if head is None:
            head = c
            continue
        if set("".join(c)) <= set("-: "):
            continue
        row = dict(zip(head, c))
        a, t, b = row.get("출발", ""), row.get("트리거", ""), row.get("도착", "")
        if a and b and not a.startswith("("):
            out.append((a, t, b))
    return out


def base_name(s):
    return re.sub(r"\((?:%s)\)\s*$" % "|".join(sorted(SUFFIX_TYPES)), "", s).strip()


# ───────────────────────── 화면 하나 → 원고 ─────────────────────────

def screen_md(sid, name, typ, purpose, sections, enter, move, req_text, over=None, made_rows=False):
    """made_rows=True 면 sections 는 [(소절 이름, [(항목, 규칙 줄들, 예외 줄들)])] — 줄 파싱을 건너뛴다."""
    reqs = []
    for m in REQ_RE.findall(req_text):
        if m not in reqs:
            reqs.append(m)
    meta = {"화면 유형": typ or "Page", "근거 요구사항": ", ".join(reqs) or "-", "목적": cell(purpose),
            "사용자·권한": "-", "진입": cell(enter), "이동": cell(move), "생성·변경 데이터": "-",
            "미결 표시": "고객 확인 0 · 내부 정의 0"}
    for k, v in (over or {}).items():
        if v:
            meta[k] = cell(v)
    L = ["### %s %s" % (sid, name), "", "| 구분 | 내용 |", "|---|---|"]
    L += ["| %s | %s |" % (k, meta[k]) for k in META_ROWS]
    if meta.get(EDGE_ROW):
        L.append("| %s | %s |" % (EDGE_ROW, meta[EDGE_ROW]))
    if meta.get(SEO_ROW):
        L.append("| %s | %s |" % (SEO_ROW, meta[SEO_ROW]))
    n = 0
    for title, blocks in sections:
        rows = blocks if made_rows else [r for b in blocks for r in block_rows(b)]
        if not rows:
            continue
        n += 1
        L += ["", "#### %d. %s" % (n, title), "", "| 항목 | 규칙 | 예외·안내 문구 |", "|---|---|---|"]
        L += ["| %s | %s | %s |" % (cell(a), cell(b), cell(c)) for a, b, c in rows]
    return "\n".join(L), n, bool(reqs)


def section_title(header):
    h = clean(header)
    return "화면 구성" if not h or h.lower() == "description" else h


# ───────────────────────── FRD 시트 입력 ─────────────────────────

MARK_RE = re.compile(r"\s*\((?:[SPL]\d{1,2}|\d{1,2}-\d{1,2})(?:\s*·\s*([^)]*))?\)")     # 와이어 번호 인용 (3-1) · (4-1 · 설명) · 옛 표기 (S1)


def frd_text(s):
    s = re.sub(r"\*\*(.+?)\*\*", r"\1", str(s))
    return clean(MARK_RE.sub(lambda m: "(%s)" % m.group(1).strip() if m.group(1) else "", s))


def labeled(head, heads, text):
    """제목이 둘 이상이면 줄 앞에 붙인다 — 이미 「라벨: …」 꼴이면 그대로 둔다."""
    if not head or len(heads) < 2 or re.match(r"^[^:「]{1,24}: ", text):
        return text
    return "%s: %s" % (head, text)


def head_of(x):
    """소제목 줄이면 그 글, 아니면 None — 「**소제목**」 (옛 표기 「1. 소제목」도 읽는다)"""
    m = re.match(r"^\*\*([^*]+)\*\*$", x) or re.match(r"^(?:\d+|[a-z])\.\s+(.+)$", x)
    return frd_text(m.group(1)) if m else None


def frd_rows(items):
    """항목정의 → [(항목, 규칙 줄들, 예외 줄들)] — 예외 줄만 있는 하위 항목(N-k)은 부모 항목의 예외로 합친다."""
    out, at = [], {}
    for it in items:
        lines = [str(x).strip() for x in it.get("lines", []) if str(x).strip()]
        heads = [x for x in lines if head_of(x) is not None]
        rules, notes, refs, head, used = [], [], [], "", True
        for x in lines + [None]:
            if x is None or x in heads:
                if head and not used and len(heads) >= 1:
                    rules.append(head)                                  # 아래 줄이 없는 제목은 그 자체가 규칙
                if x is not None:
                    head, used = head_of(x), False
                continue
            used = True
            if x.startswith("* "):
                notes.append(labeled(head, heads, frd_text(x[2:])))
            elif x.startswith("> "):
                refs.append(frd_text(x[2:]))
            else:
                rules.append(labeled(head, heads, frd_text(re.sub(r"^(?:\d+(?:-\d+)+\.|[-•·]|[가-힣]\.)\s*", "", x))))
        no = str(it.get("no", ""))
        parent = at.get(no.split("-")[0]) if "-" in no else None
        if parent is not None and not rules:                            # 상태 조각 — 부모 항목의 예외로
            parent[2].extend(n for n in notes if n not in parent[2])
            parent[3].extend(r for r in refs if r not in parent[3])
            continue
        row = [frd_text(it.get("title", "")) or "(항목명 없음)", rules, notes, refs]
        out.append(row)
        at[no] = row
    for row in out:
        if row[3]:
            row[1].append("근거: " + ", ".join(row[3]))
    return [(t, r, n) for t, r, n, _refs in out]


def as_list(v):
    return list(v) if isinstance(v, (list, tuple)) else ([v] if v else [])


def seo_lines(seo, items=()):
    """화면설계서의 seo 칸 → 개요 표 「검색 · AI 노출」 칸에 적을 줄. 칸이 없으면 빈 목록.
    답 문장 자리가 와이어 번호면 그 항목의 이름으로 바꾸고, 글 안의 와이어 번호 인용 (3-1) 은 뺀다(PRD 에는 와이어 번호가 없다)."""
    if not isinstance(seo, dict):
        return []
    titles = {str(it.get("no", "")).strip(): frd_text(it.get("title") or "") for it in items if isinstance(it, dict)}
    out = []
    for key, label in SEO_LABELS:
        v = seo.get(key)
        if isinstance(v, (list, tuple)):
            v = " / ".join(clean(x) for x in v if clean(x))
        v = clean(v)
        v = titles[v] if key == "answer" and titles.get(v) else frd_text(v)
        if v:
            out.append("%s: %s" % (label, v))
    return out


def edge_lines(edge):
    """화면설계서의 edge 칸 → 개요 표 「예외 점검」 칸에 적을 줄. 칸이 없으면 빈 목록.
    {"적용": {"실패": "저장 실패 때 입력 유지"}, "확인 필요": {"동시": "Q-003"}, "미해당": "나머지"}"""
    if not isinstance(edge, dict):
        return []
    out = []
    for label in ("적용", "확인 필요", "미해당"):
        v = edge.get(label)
        if isinstance(v, dict):
            v = " · ".join("%s(%s)" % (k, frd_text(x)) if frd_text(x or "") else k for k, x in v.items())
        elif isinstance(v, (list, tuple)):
            v = " · ".join(clean(x) for x in v if clean(x))
        if v:
            out.append("%s: %s" % (label, v))
    return out


def put_row(text, name, lines):
    """화면 하나의 원고에서 개요 표의 한 행(「검색 · AI 노출」 · 「예외 점검」)을 맞춘다 — 있으면 바꾸고 없으면 개요 표 끝에 더한다(「예외 점검」은 「검색 · AI 노출」 행 앞). → (새 글, 바뀌었는가)"""
    row = "| %s | %s |" % (name, cell(lines))
    L = text.split("\n")
    for i, ln in enumerate(L):
        if re.match(r"^\|\s*%s\s*\|" % re.escape(name), ln):
            if ln == row:
                return text, False
            L[i] = row
            return "\n".join(L), True
    start = next((i for i, ln in enumerate(L) if ln.startswith("|")), None)
    if start is None or not re.match(r"^\|\s*구분\s*\|", L[start]):          # 개요 표(구분 | 내용)가 첫 표가 아니면 건드리지 않는다
        return text, False
    end = start
    while end + 1 < len(L) and L[end + 1].startswith("|"):
        end += 1
    at = end + 1
    if name == EDGE_ROW:                                     # 새 화면과 같은 순서 — 「예외 점검」은 「검색 · AI 노출」 앞
        seo_at = next((i for i in range(start, end + 1) if re.match(r"^\|\s*%s\s*\|" % re.escape(SEO_ROW), L[i])), None)
        if seo_at is not None:
            at = seo_at
    L.insert(at, row)
    return "\n".join(L), True


def convert_frd(scr, by_id, links, name_to_id):
    """FRD 시트 한 장 → [(화면ID, 원고, 소절 수, 요구 ID 있음)] — subs(팝업 등)는 따로 낸다."""
    sid = str(scr["id"]).strip()
    subs = [s for s in scr.get("subs") or [] if s.get("id")]
    sub_ids = {s["id"] for s in subs}
    req_text = " ".join(x if isinstance(x, str) else str(x.get("id", "")) for x in scr.get("req") or [])
    out = []
    for one in [scr] + subs:
        oid = str(one["id"]).strip()
        info = by_id.get(oid, {})
        items = [it for it in scr.get("items") or [] if (it.get("screen") == oid if oid in sub_ids else it.get("screen") not in sub_ids)]
        name = info.get("name") or clean(one.get("title")) or oid
        enter, move = as_list(one.get("entry")), as_list(one.get("move"))
        if not enter:
            enter = ["%s %s" % (a, t) if t else a for a, t, b in links if base_name(b) == name]
        if not move:
            for a, t, b in links:
                if base_name(a) == name:
                    bid = name_to_id.get(base_name(b), "")
                    move.append("%s: %s%s" % (t or "이동", base_name(b), "(%s)" % bid if bid else ""))
        own = " ".join(x if isinstance(x, str) else str(x.get("id", "")) for x in one.get("req") or []) or req_text
        over = {"사용자·권한": one.get("actor"), "생성·변경 데이터": one.get("data")}
        if one is scr:                                       # 팝업 · 레이어는 본 화면에 속한다 — 검색 · AI 노출 정의는 본 화면에만 있다
            SEO_OF[oid] = seo_lines(scr.get("seo"), scr.get("items") or [])
            over[SEO_ROW] = SEO_OF[oid]
            EDGE_OF[oid] = edge_lines(scr.get("edge"))
            over[EDGE_ROW] = EDGE_OF[oid]
        out.append((oid,) + screen_md(oid, name, info.get("type") or one.get("type") or "Page", as_list(one.get("purpose")),
                                      [("화면 구성", frd_rows(items))], enter, move, own, over, made_rows=True))
    return out


def convert(sb_screen, by_id, id_set, id_pat, links, name_to_id):
    """화면설계서 한 장 → [(화면ID, 원고, 소절 수, 요구 ID 있음)] — 서브 캔버스 화면은 따로 낸다."""
    if sb_screen.get("_frd"):
        return convert_frd(sb_screen, by_id, links, name_to_id)
    sid = str(sb_screen.get("id") or "").strip()
    info = by_id.get(sid, {})
    secs = parse_desc(sb_screen.get("body"))
    purpose, main, subs = [], [], {}
    for s in secs:
        if re.search(r"화면\s*설명", s["header"]):
            purpose += [re.sub(r"^[•·\-–*]\s*", "", t) for b in s["blocks"] for _, t in b]
            continue
        other = next((x for x in id_pat.findall(s["header"]) if x != sid and (not id_set or x in id_set)), None)
        if other:
            title = clean(s["header"].replace(other, "")).strip(" -—·:()[]")
            title = SUB_WORD_RE.sub("", title).strip() or by_id.get(other, {}).get("name") or "화면 구성"
            subs.setdefault(other, []).append((title, s["blocks"]))
        else:
            main.append((section_title(s["header"]), s["blocks"]))

    def nav(name):
        enter = ["%s %s" % (a, t) if t else a for a, t, b in links if base_name(b) == name]
        move = []
        for a, t, b in links:
            if base_name(a) == name:
                bid = name_to_id.get(base_name(b), "")
                move.append("%s: %s%s" % (t or "이동", base_name(b), "(%s)" % bid if bid else ""))
        return enter, move

    out = []
    name = info.get("name") or clean(sb_screen.get("title")) or sid
    text = " ".join(t for s in secs for b in s["blocks"] for _, t in b)
    enter, move = nav(info.get("name") or name)
    out.append((sid,) + screen_md(sid, name, info.get("type"), purpose, main, enter, move, text))
    for oid, parts in subs.items():
        oi = by_id.get(oid, {})
        oname = oi.get("name") or parts[0][0]
        enter, move = nav(oname)
        if not enter:
            enter = ["%s에서 열림" % name]
        sub_text = " ".join(t for _, bl in parts for b in bl for _, t in b)
        out.append((oid,) + screen_md(oid, oname, oi.get("type") or "Popup", [], parts, enter, move, sub_text))
    return out


# ───────────────────────── 원고 파일 ─────────────────────────

def split_screens(text):
    """원고 → (머리말, [(화면ID, 그 화면의 글)])"""
    parts = re.split(r"(?m)^(?=### )", text)
    head, screens = parts[0], []
    for p in parts[1:]:
        m = re.match(r"### (\S+)", p)
        screens.append((m.group(1) if m else "", p))
    return head, screens


def main():
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except Exception:
            pass
    ap = argparse.ArgumentParser(description="화면설계서 Description → 추적형 PRD 화면 상세 원고 초안")
    ap.add_argument("inputs", nargs="+", help="screens.json (여러 개 · 와일드카드 가능)")
    ap.add_argument("-o", "--out", required=True, help="PRD 원고 폴더")
    ap.add_argument("--screens", help="화면 목록 JSON (ia_to_prd.py --screens-out)")
    ap.add_argument("--flow", help="플로우차트 문서 — 「화면 연결」 표로 진입 · 이동을 채운다")
    ap.add_argument("--config", help="prd.config.json (기본: 원고 폴더의 prd.config.json)")
    ap.add_argument("--channel", help="화면 목록이 없을 때 채널 코드")
    ap.add_argument("--replace", nargs="*", default=[], metavar="화면ID", help="원고에 이미 있어도 다시 쓸 화면")
    ap.add_argument("--seo", action="store_true", help="이미 원고에 있는 화면의 개요 표에 화면설계서의 「검색 · AI 노출」 정의만 더하거나 맞춘다")
    ap.add_argument("--edge", action="store_true", help="이미 원고에 있는 화면의 개요 표에 화면설계서의 「예외 점검」만 더하거나 맞춘다")
    ap.add_argument("--dry-run", action="store_true", help="파일을 쓰지 않는다")
    args = ap.parse_args()

    out_dir = Path(args.out)
    cfg_path = Path(args.config) if args.config else out_dir / "prd.config.json"
    cfg = read_json(cfg_path) if cfg_path.exists() else {}
    files = []
    for pat in args.inputs:
        files += sorted(glob.glob(pat)) or [pat]
    sb = []
    for f in files:
        data = read_json(f)
        sb += [dict(s, _frd=data.get("form") == "frd") for s in (data.get("screens") or []) if isinstance(s, dict) and s.get("id")]
    if not sb:
        sys.exit("[오류] screens.json 에 화면이 없음")

    slist = load_screen_list(args.screens) if args.screens else []
    by_id = {s["id"]: s for s in slist if s.get("id")}
    alias = {v: s["id"] for s in slist if s.get("id") for v in (s.get("ids") or {}).values() if v != s["id"]}
    name_to_id = {}
    for s in slist:
        if s.get("id") and s.get("name"):
            name_to_id[s["name"]] = "" if s["name"] in name_to_id else s["id"]     # 같은 이름이 둘이면 잇지 않는다
    pats = cfg.get("screen_id_patterns") or [r"[A-Z]{2}-[A-Z]{2}-[A-Z]{2}-[A-Z0-9]{2}-\d{5}(?:[PLTB]\d{1,2})?", r"[A-Z]\d{5}"]
    id_pat = re.compile("|".join("(?:%s)" % p for p in pats))
    links = flow_links(args.flow) if args.flow else []

    done, other_ch, unknown, made = set(), [], [], []          # made = [(채널, 화면ID, 원고, 소절 수, 요구 있음)]
    for scr in sb:
        sid = str(scr["id"]).strip()
        if by_id and sid not in by_id:
            if sid in alias:
                if alias[sid] in done or any(str(x["id"]).strip() == alias[sid] for x in sb):
                    other_ch.append(sid)
                    continue
                scr = dict(scr, id=alias[sid])               # PRD 에 적는 채널의 화면설계서가 없으면 이쪽을 쓴다
                sid = alias[sid]
            else:
                unknown.append(sid)
        for oid, md, n, has_req in convert(scr, by_id, set(by_id), id_pat, links, name_to_id):
            if oid in done:
                continue
            done.add(oid)
            ch = by_id.get(oid, {}).get("channel") or by_id.get(sid, {}).get("channel") or args.channel or ""
            if not ch:
                m = re.match(r"^([A-Z]{2})-", oid)
                ch = m.group(1) if m else ""
            if not ch:
                sys.exit("[오류] 화면 %s 의 채널을 알 수 없음 — --screens 나 --channel 을 넘길 것" % oid)
            made.append((ch, oid, md, n, has_req))

    order = {s["id"]: i for i, s in enumerate(slist) if s.get("id")}
    made.sort(key=lambda x: order.get(x[1], len(order)))
    chans = cfg.get("channels") or []
    title = cfg.get("title") or "PRD"
    total_add = 0
    for ch in sorted({m[0] for m in made}, key=lambda c: next((i for i, x in enumerate(chans) if x.get("code") == c), 99)):
        idx = next((i for i, x in enumerate(chans) if x.get("code") == ch), None)
        cname = chans[idx]["name"] if idx is not None and chans[idx].get("name") else ch
        doc = (chans[idx].get("doc") if idx is not None else None) or "01-%d_화면상세_%s.md" % (
            (idx + 1) if idx is not None else len(chans) + 1, ch)
        path = out_dir / doc
        raw = path.read_bytes() if path.exists() else b""
        crlf = b"\r\n" in raw
        text = raw.decode("utf-8").replace("\r\n", "\n") if raw else ""
        if text:
            head, cur = split_screens(text)
        else:
            head = ("%s\n# %s 부록%s. 화면 상세: %s(%s)\n\n> **기준:** 이 PRD가 요구사항과 기능 명세의 단일 기준 문서. "
                    "공통 내용(개요 · 흐름 · 미결 · 가정 원장)은 PRD 본문 장에 수록\n\n> **범위:** %s 화면 0개\n\n"
                    % (NOTE, title, " %d" % (idx + 1) if idx is not None else "", cname, ch, ch))
            cur = []
        have = {sid for sid, _ in cur}
        added, replaced, kept, no_req, seo_put, edge_put = [], [], [], [], [], []
        for _, sid, md, n, has_req in [m for m in made if m[0] == ch]:
            if sid in have and sid not in args.replace:
                for on, name, src_of, put in ((args.edge, EDGE_ROW, EDGE_OF, edge_put), (args.seo, SEO_ROW, SEO_OF, seo_put)):
                    if not (on and src_of.get(sid)):
                        continue
                    for j, (i, t) in enumerate(cur):
                        if i == sid:
                            t2, changed = put_row(t, name, src_of[sid])
                            if changed:
                                cur[j] = (i, t2)
                                put.append(sid)
                kept.append(sid)
                continue
            if not has_req:
                no_req.append(sid)
            if sid in have:
                cur = [(i, md + "\n\n" if i == sid else t) for i, t in cur]
                replaced.append(sid)
            else:
                if cur and not cur[-1][1].endswith("\n\n"):
                    cur[-1] = (cur[-1][0], cur[-1][1].rstrip("\n") + "\n\n")
                cur.append((sid, md + "\n\n"))
                added.append(sid)
        count = len(cur)
        head = re.sub(r"(> \*\*범위:\*\* .*?화면 )\(?\d+\)?(개)", lambda m: "%s%d%s" % (m.group(1), count, m.group(2)), head, count=1)
        new = (head + "".join(t for _, t in cur)).rstrip("\n") + "\n"
        print("%s(%s) → %s: 더함 %d · 다시 씀 %d · 그대로 둠 %d (화면 %d개)"
              % (cname, ch, doc, len(added), len(replaced), len(kept), count))
        if added:
            print("  더한 화면: " + " · ".join(added))
        if seo_put:
            print("  「검색 · AI 노출」 행을 맞춘 화면 %d개: %s" % (len(seo_put), " · ".join(seo_put)))
        if edge_put:
            print("  「예외 점검」 행을 맞춘 화면 %d개: %s" % (len(edge_put), " · ".join(edge_put)))
        if no_req:
            warn("근거 요구사항을 찾지 못한 화면 %d개 — 개요 표에 요구 ID 를 적을 것: %s" % (len(no_req), " · ".join(no_req)))
        if idx is None or not (chans[idx].get("doc")):
            warn('prd.config.json 의 channels 에 추가할 것: {"code": "%s", "name": "%s", "doc": "%s"}' % (ch, cname, doc))
        total_add += len(added) + len(replaced)
        if not args.dry_run and (added or replaced or seo_put or edge_put):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes((new.replace("\n", "\r\n") if crlf else new).encode("utf-8"))
    if other_ch:
        print("  PRD 에 적는 채널이 아니라 건너뛴 화면설계서 %d장: %s" % (len(other_ch), " · ".join(other_ch[:6])))
    if unknown:
        warn("화면 목록에 없는 화면 ID %d개(화면명세서와 화면설계서의 ID 를 맞출 것): %s" % (len(unknown), " · ".join(unknown[:6])))
    if slist:
        rest = [s["id"] for s in slist if s.get("id") and s["id"] not in done and s.get("type") != "Tab"]
        if rest:
            print("  화면설계서가 아직 없는 화면 %d개: %s" % (len(rest), " · ".join(rest[:8]) + (" …" if len(rest) > 8 else "")))
    if total_add:
        print("다음: 개요 표의 「-」 칸과 소절 · 정책 ID · 미결 블록을 채운 뒤 build_prd.py --check" + (" (dry-run — 파일은 쓰지 않음)" if args.dry_run else ""))


if __name__ == "__main__":
    main()
