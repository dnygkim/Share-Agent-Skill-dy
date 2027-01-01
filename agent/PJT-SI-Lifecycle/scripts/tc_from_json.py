#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""테스트케이스 입력(JSON) → 테스트케이스 엑셀 (qa-master 양식 고정)

G-2 테스트케이스 생성(rules/qa-track.md §2) 전용 도구. 설계한 시나리오와 테스트케이스는 JSON 한 파일로 보관,
엑셀 생성은 qa-master 사본의 make_tc_excel.build_workbook() 전담 — 시트 3개 · 테스트케이스 19열 · 드롭다운 · 서식은 그 모듈 소관
하는 일 = 입력 점검 → 엑셀 생성 → 만든 엑셀을 다시 읽어 입력과 대조 → GATE(TC 확정)에 낼 요약과 추적 커버리지 출력

입력 JSON
  meta        project · version · date · author · tool · output(엑셀 파일명)
  overview    [[항목, 내용], …]  개요 시트의 행. 내용 안의 아래 낱말은 집계 글로 치환
              @auto:counts(시나리오 · TC 수) · @auto:techniques(기법별 TC 수) · @auto:categories(대분류 약어 대응표) · @auto:open_items([확인 필요] 목록)
  categories  [{code, name, screens[]}]  대분류 약어(= 화면 ID의 대분류 코드)와 이름
  scenarios   [{id, category, name, desc, source[]}]
  testcases   [{id, category, mid, sub, scenario, priority, technique, type, precond, steps[], data, expected, source[], note, open[]}]
              type = 정상 | 부정 (양식에 열이 없어 집계에만 사용) · note = 비고 칸의 설계 메모 · open = 확인 항목 번호
  open_items  [{id, status, summary, ref, register}]  [확인 필요] 목록
  trace       추적 커버리지의 기준 목록 — requirements · policies · common · screens · flows(nodes · basic_path) · prd_rows · design_items
              · criteria(성공 기준 · 시나리오) · pending(미결 · 가정 번호) · excluded(추적에서 빼는 ID와 사유)

출처 표기 (rules/qa-track.md §2)
  PRD {요구 ID | 정책 ID | 공통 기능 ID | 기능 행 ID | 미결 · 가정 번호}   PRD 본문 N절 …   PRD 데이터 모델 N-N   PRD 프로젝트 스펙 N절 …
  플로우 {FL-ID}[ 노드 · 노드]   화면설계서 {화면ID}[ 항목번호 · 항목번호]   AI보완(기법명)
  노드를 적지 않은 「플로우 {FL-ID}」는 그 플로우의 기본 경로(trace.flows[].basic_path) 전체를 지나는 케이스로 계산

사용
  python scripts/tc_from_json.py --input samples/pipeline/G2_testcase/tc-input.json
  python scripts/tc_from_json.py --input 입력.json --output 결과.xlsx
  python scripts/tc_from_json.py --input 입력.json --check     # 저장소에 파일을 만들지 않고 점검

종료 코드  0 정상(주의는 표시만) · 1 점검 오류 · 2 실행 환경 문제(openpyxl · qa-master 사본 · 입력 파일)
표준 라이브러리 + openpyxl · Python 3.9 호환 · Windows와 macOS 공통(경로 pathlib · 파일 utf-8 · 임시 폴더 tempfile)
"""
import argparse
import json
import re
import sys
import tempfile
import unicodedata
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True  # qa-master 사본 폴더에 __pycache__ 생성 방지

ROOT = Path(__file__).resolve().parent.parent
QA_SCRIPTS = ROOT / ".claude" / "skills" / "qa-master" / "scripts"

# qa-master 양식 고정값 (.claude/skills/qa-master/SKILL.md 1-5)
SHEETS = ["개요", "테스트 시나리오", "테스트케이스"]
SCN_COLS, TC_COLS = 6, 19
DESIGN_COLS = ["TC ID", "대분류", "중분류", "소분류", "시나리오 ID", "우선순위", "적용 기법",
               "사전조건", "테스트 절차", "입력 데이터", "기대결과", "출처"]
RUN_COLS = ["실제 결과", "재현 절차", "발견 환경", "상태", "결함 ID"]
RESULTS = ("Pass", "Fail", "Block", "미실행")

PRIORITIES = ("상", "중", "하")
TYPES = ("정상", "부정")
TECHNIQUES = ("동등분할", "경계값분석", "결정테이블", "상태전이", "시나리오", "CRUD",
              "페어와이즈", "분류 트리", "오류추정", "체크리스트", "탐색적")
TBD = "[확인 필요]"
RE_TBD_BAD = re.compile(r"\[확인\s*필요(?!\])")
RE_ID = {"TS": re.compile(r"^TS-([A-Z]{2,4})-(\d{3})$"), "TC": re.compile(r"^TC-([A-Z]{2,4})-(\d{3})$")}
RE_PENDING = re.compile(r"^[A-Z]-\d{2,3}$")
SEP = " · "
SHOW = 12  # 같은 종류의 지적을 화면에 보여 주는 최대 줄 수


class EnvError(Exception):
    """실행 환경 문제 — 종료 코드 2"""


def rel(path):
    """저장소 안의 경로는 저장소 기준, 밖이면 전체 경로. 구분자는 OS와 무관하게 /"""
    p = Path(path).resolve()
    try:
        return p.relative_to(ROOT).as_posix()
    except ValueError:
        return p.as_posix()


def load_input(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        raise EnvError("입력 파일 부재: %s" % path)
    except json.JSONDecodeError as e:
        raise EnvError("입력 JSON 해석 실패: %s (줄 %d · 칸 %d)" % (e.msg, e.lineno, e.colno))


def load_builder():
    """qa-master 사본의 make_tc_excel 모듈 불러오기. 사본은 읽기 전용"""
    src = QA_SCRIPTS / "make_tc_excel.py"
    if not src.is_file():
        raise EnvError("qa-master 사본 부재: %s" % rel(src))
    sys.path.insert(0, str(QA_SCRIPTS))
    try:
        import make_tc_excel
    except ImportError as e:
        raise EnvError("openpyxl 불러오기 실패 — 「python -m pip install --user openpyxl」 실행 후 재시도 (%s)" % e)
    return make_tc_excel


# ───────────────────────── 추적 기준 목록과 출처 해석 ─────────────────────────

class Trace:
    def __init__(self, tr):
        def ids(key):
            return [x["id"] for x in tr.get(key, [])]
        self.req, self.pol, self.cf = ids("requirements"), ids("policies"), ids("common")
        self.scr, self.rows = ids("screens"), ids("prd_rows")
        self.flows = dict((f["id"], f) for f in tr.get("flows", []))
        self.items = tr.get("design_items", {})
        self.criteria = [c["ref"] for c in tr.get("criteria", [])]
        self.pending = set(tr.get("pending", []))
        self.excluded = dict((x["id"], x.get("reason", "")) for x in tr.get("excluded", []))
        self.names = {}
        for key in ("requirements", "policies", "common", "screens", "flows", "prd_rows"):
            for x in tr.get(key, []):
                self.names[x["id"]] = x.get("name", "")
        for c in tr.get("criteria", []):
            self.names[c["ref"]] = c.get("name", "")

    def sets(self):
        """[(이름, 종류, 전체 키 목록, 필수 여부)] — 필수 = 빠지면 오류, 그 밖은 주의"""
        items = [sid + " " + no for sid in self.scr for no in self.items.get(sid, [])]
        nodes = [fid + " " + n for fid, f in self.flows.items() for n in f.get("nodes", [])]
        return [("요구사항", "req", self.req, True), ("정책", "pol", self.pol, True),
                ("화면", "screen", self.scr, True), ("플로우", "flow", list(self.flows), True),
                ("공통 기능", "cf", self.cf, False), ("PRD 기능 행", "row", self.rows, False),
                ("화면설계서 항목", "item", items, False), ("플로우 노드", "node", nodes, False),
                ("성공 기준 · 시나리오", "place", self.criteria, False)]


def parse_source(s, tr):
    """출처 한 줄 → [(종류, 키), …]. 형식이나 ID가 맞지 않으면 ValueError"""
    if s.startswith("AI보완(") and s.endswith(")") and len(s) > 6:
        return [("ai", s[5:-1])]
    if s.startswith("플로우 "):
        parts = s[4:].split(" ", 1)
        fid = parts[0]
        if fid not in tr.flows:
            raise ValueError("추적 목록에 없는 플로우 ID")
        hits = [("flow", fid)]
        if len(parts) == 2:
            for n in parts[1].split(SEP):
                if n not in tr.flows[fid].get("nodes", []):
                    raise ValueError("플로우 %s에 없는 노드 「%s」" % (fid, n))
                hits.append(("node", fid + " " + n))
        else:
            hits += [("node", fid + " " + n) for n in tr.flows[fid].get("basic_path", [])]
        return hits
    if s.startswith("화면설계서 "):
        parts = s[6:].split(" ", 1)
        sid = parts[0]
        if sid not in tr.scr:
            raise ValueError("추적 목록에 없는 화면 ID")
        hits = [("screen", sid)]
        if len(parts) == 2:
            for no in parts[1].split(SEP):
                if no not in tr.items.get(sid, []):
                    raise ValueError("화면 %s에 없는 항목 번호 「%s」" % (sid, no))
                hits.append(("item", sid + " " + no))
        return hits
    if s.startswith("PRD "):
        key = s[4:]
        if key in tr.req:
            return [("req", key)]
        if key in tr.pol:
            return [("pol", key)]
        if key in tr.cf:
            return [("cf", key)]
        if key in tr.rows:
            owner = [sid for sid in tr.scr if key.startswith(sid + "-")]
            return [("row", key)] + ([("screen", max(owner, key=len))] if owner else [])
        if RE_PENDING.match(key):
            if tr.pending and key not in tr.pending:
                raise ValueError("추적 목록에 없는 미결 · 가정 번호")
            return [("pending", key)]
        if "가" <= key[:1] <= "힣":  # 본문 N절 · 데이터 모델 N-N · 프로젝트 스펙 N절 같은 위치 표기
            return [("place", s)]
        raise ValueError("추적 목록에 없는 ID")
    raise ValueError("형식 밖 — PRD · 플로우 · 화면설계서 · AI보완( 가운데 하나로 시작")


# ───────────────────────── 입력 점검 ─────────────────────────

def blank(v):
    return v is None or not str(v).strip()


def check_input(data):
    """(오류, 주의, 커버리지) — 커버리지 = {종류: {키: [TC ID, …]}}"""
    err, warn = [], []
    for key in ("meta", "overview", "categories", "scenarios", "testcases", "open_items", "trace"):
        if key not in data:
            err.append("입력에 %s 부재" % key)
    if err:
        return err, warn, None
    for key in ("project", "date", "output"):
        if blank(data["meta"].get(key)):
            err.append("meta.%s 빈 값" % key)
    for i, row in enumerate(data["overview"], 1):
        if not (isinstance(row, list) and len(row) == 2 and all(isinstance(x, str) for x in row)):
            err.append("overview %d행 — [항목, 내용] 글 2칸 형식 밖" % i)
    tr = Trace(data["trace"])

    cats = {}
    for c in data["categories"]:
        if c.get("code") in cats:
            err.append("대분류 코드 중복: %s" % c.get("code"))
        cats[c.get("code")] = c
        for sid in c.get("screens", []):
            if sid not in tr.scr:
                err.append("대분류 %s — 추적 목록에 없는 화면 ID %s" % (c.get("code"), sid))
            elif c.get("code") not in sid.split("-"):
                warn.append("대분류 %s — 화면 ID %s에 같은 대분류 코드 부재" % (c.get("code"), sid))
    assigned = [sid for c in data["categories"] for sid in c.get("screens", [])]
    for sid in tr.scr:
        if sid not in assigned:
            warn.append("대분류에 배정되지 않은 화면: %s" % sid)

    opens = {}
    for o in data["open_items"]:
        if o.get("id") in opens:
            err.append("확인 항목 번호 중복: %s" % o.get("id"))
        opens[o.get("id")] = o
        for key in ("status", "summary"):
            if blank(o.get(key)):
                err.append("확인 항목 %s — %s 빈 값" % (o.get("id"), key))

    scn = {}
    for s in data["scenarios"]:
        sid = str(s.get("id", ""))
        m = RE_ID["TS"].match(sid)
        if not m:
            err.append("시나리오 ID 형식 밖: 「%s」 (TS-대분류-3자리)" % sid)
        elif m.group(1) != s.get("category"):
            err.append("%s — ID의 대분류와 category(%s) 불일치" % (sid, s.get("category")))
        if s.get("category") not in cats:
            err.append("%s — 대분류 약어 대응표에 없는 코드 %s" % (sid, s.get("category")))
        if sid in scn:
            err.append("시나리오 ID 중복: %s" % sid)
        scn[sid] = s
        for key in ("name", "desc"):
            if blank(s.get(key)):
                err.append("%s — %s 빈 값" % (sid, key))
        srcs = s.get("source")
        if not isinstance(srcs, list) or not srcs or any(blank(x) for x in srcs):
            err.append("%s — 근거(출처) 빈칸 또는 목록 형식 밖" % sid)
            srcs = []
        for src in srcs:
            try:
                parse_source(str(src), tr)
            except ValueError as e:
                err.append("%s 근거 「%s」 — %s" % (sid, src, e))

    cover = dict((k, {}) for k in ("req", "pol", "cf", "screen", "flow", "row", "item", "node", "place", "pending", "ai"))
    seen, linked, used_open, labels = set(), Counter(), set(), Counter()
    for t in data["testcases"]:
        tid = str(t.get("id", ""))
        m = RE_ID["TC"].match(tid)
        if not m:
            err.append("TC ID 형식 밖: 「%s」 (TC-대분류-3자리)" % tid)
        elif m.group(1) != t.get("category"):
            err.append("%s — ID의 대분류와 category(%s) 불일치" % (tid, t.get("category")))
        if t.get("category") not in cats:
            err.append("%s — 대분류 약어 대응표에 없는 코드 %s" % (tid, t.get("category")))
        if tid in seen:
            err.append("TC ID 중복: %s" % tid)
        seen.add(tid)
        s = scn.get(t.get("scenario"))
        if s is None:
            err.append("%s — 시나리오 목록에 없는 시나리오 ID 「%s」" % (tid, t.get("scenario")))
        else:
            linked[t["scenario"]] += 1
            if s.get("category") != t.get("category"):
                err.append("%s — 시나리오 %s와 대분류 불일치" % (tid, t["scenario"]))
        if t.get("priority") not in PRIORITIES:
            err.append("%s — 우선순위 「%s」 (상 · 중 · 하)" % (tid, t.get("priority")))
        if t.get("type") not in TYPES:
            err.append("%s — type 「%s」 (정상 · 부정)" % (tid, t.get("type")))
        for key in ("mid", "sub", "technique", "expected"):
            if blank(t.get(key)):
                err.append("%s — %s 빈 값" % (tid, key))
        steps = t.get("steps")
        if not isinstance(steps, list) or not steps or any(blank(x) for x in steps):
            err.append("%s — 테스트 절차(steps) 빈칸" % tid)
        base = str(t.get("technique", "")).split("(")[0].strip()
        if base and base not in TECHNIQUES:
            warn.append("%s — 기법 이름 「%s」 확인(qa-master 기법 목록 밖)" % (tid, base))
        exp = str(t.get("expected", ""))
        if RE_TBD_BAD.search(exp):
            err.append("%s — 기대결과의 [확인 필요]는 닫는 괄호를 바로 붙여 표기(test-runner 불러오기의 탐지 형식)" % tid)
        mine = t.get("open") or []
        if not isinstance(mine, list):
            err.append("%s — open(확인 항목 번호) 목록 형식 밖" % tid)
            mine = []
        if TBD in exp and not mine:
            err.append("%s — 기대결과에 [확인 필요]가 있으나 open(확인 항목 번호) 부재" % tid)
        for o in mine:
            if o not in opens:
                err.append("%s — 확인 항목 목록에 없는 번호 %s" % (tid, o))
            used_open.add(o)
        for key in ("precond", "data", "note"):
            if t.get(key) is not None and not isinstance(t.get(key), str):
                err.append("%s — %s 글 형식 밖(여러 줄은 \\n 으로 구분해 한 칸에 기재)" % (tid, key))
        srcs = t.get("source")
        if not isinstance(srcs, list) or not srcs or any(blank(x) for x in srcs):
            err.append("%s — 출처 빈칸 또는 목록 형식 밖" % tid)
            srcs = []
        for src in srcs:
            try:
                for kind, key in parse_source(str(src), tr):
                    hit = cover[kind].setdefault(key, [])
                    if not hit or hit[-1] != tid:  # 한 TC가 같은 대상을 여러 줄에 적어도 1건으로 계산
                        hit.append(tid)
            except ValueError as e:
                err.append("%s 출처 「%s」 — %s" % (tid, src, e))
        labels[(t.get("mid"), t.get("sub"))] += 1

    for sid in scn:
        if not linked[sid]:
            err.append("%s — 연결된 TC 0건" % sid)
    for o in opens:
        if o not in used_open:
            warn.append("확인 항목 %s — 연결된 TC 0건" % o)
    for (mid, sub), n in labels.items():
        if n > 1:
            warn.append("중분류 · 소분류 이름 중복 %d건: %s / %s" % (n, mid, sub))
    for kind, rows in (("TS", data["scenarios"]), ("TC", data["testcases"])):
        nums = {}
        for r in rows:
            m = RE_ID[kind].match(str(r.get("id", "")))
            if m:
                nums.setdefault(m.group(1), []).append(int(m.group(2)))
        for code, arr in nums.items():
            if sorted(arr) != list(range(1, len(arr) + 1)):
                warn.append("%s-%s 일련번호 불연속(기대 범위 001 ~ %03d)" % (kind, code, len(arr)))
    for code, c in cats.items():
        kinds = Counter(t.get("type") for t in data["testcases"] if t.get("category") == code)
        if not (kinds["정상"] and kinds["부정"]):
            warn.append("대분류 %s — 정상 %d건 · 부정 %d건 (한쪽이 0건이면 사유 명시 필요)" % (code, kinds["정상"], kinds["부정"]))

    pri = dict((t.get("id"), t.get("priority")) for t in data["testcases"])
    for name, kind, keys, required in tr.sets():
        for key in keys:
            if cover[kind].get(key) or key in tr.excluded:
                continue
            (err if required else warn).append("추적 누락 — %s %s: 출처에 0회" % (name, key))
    for ref in tr.criteria:
        tcs = cover["place"].get(ref, [])
        if tcs and not any(pri.get(x) == "상" for x in tcs):
            warn.append("%s — 우선순위 「상」 TC 부재(성공 기준 · 스펙 시나리오는 상 배정)" % ref)
    return err, warn, cover


# ───────────────────────── 집계와 개요 글 ─────────────────────────

def tech_base(t):
    return str(t.get("technique", "")).split("(")[0].strip()


def collect(data):
    st = {"cats": [], "tech": Counter(), "detail": {}, "pri": Counter(), "type": Counter(), "tbd": 0, "open_a": {}, "open_b": {}}
    for c in data["categories"]:
        tcs = [t for t in data["testcases"] if t.get("category") == c["code"]]
        st["cats"].append({"code": c["code"], "name": c["name"], "screens": c.get("screens", []),
                           "scn": sum(1 for s in data["scenarios"] if s.get("category") == c["code"]),
                           "tc": len(tcs), "type": Counter(t["type"] for t in tcs), "pri": Counter(t["priority"] for t in tcs),
                           "tbd": sum(1 for t in tcs if TBD in t["expected"]), "tech": Counter(tech_base(t) for t in tcs)})
    for t in data["testcases"]:
        base = tech_base(t)
        st["tech"][base] += 1
        tail = str(t["technique"])[len(base):].strip()
        if tail.startswith("(") and tail.endswith(")"):
            st["detail"].setdefault(base, Counter())[tail[1:-1]] += 1
        st["pri"][t["priority"]] += 1
        st["type"][t["type"]] += 1
        is_tbd = TBD in t["expected"]
        st["tbd"] += 1 if is_tbd else 0
        for o in t.get("open") or []:
            st["open_a" if is_tbd else "open_b"].setdefault(o, []).append(t["id"])
    return st


def ranked(counter):
    return sorted(counter.items(), key=lambda kv: (-kv[1], kv[0]))


def status_line(data):
    by = Counter(o["status"] for o in data["open_items"])
    order = []
    for o in data["open_items"]:
        if o["status"] not in order:
            order.append(o["status"])
    return "%d건 = %s" % (len(data["open_items"]), SEP.join("%s %d" % (s, by[s]) for s in order))


def auto_text(token, data, st):
    if token == "@auto:counts":
        lines = ["시나리오 %d개 / TC %d건(정상 %d · 부정 %d)" % (len(data["scenarios"]), len(data["testcases"]), st["type"]["정상"], st["type"]["부정"])]
        for c in st["cats"]:
            lines.append("%s(%s): 시나리오 %d개 · TC %d건(정상 %d · 부정 %d)" % (c["name"], c["code"], c["scn"], c["tc"], c["type"]["정상"], c["type"]["부정"]))
        lines.append("우선순위: " + SEP.join("%s %d건" % (p, st["pri"][p]) for p in PRIORITIES))
        lines.append("기대결과에 %s를 병기한 TC %d건" % (TBD, st["tbd"]))
        return "\n".join(lines)
    if token == "@auto:techniques":
        return "기법별 TC 수: " + SEP.join("%s %d" % kv for kv in ranked(st["tech"]))
    if token == "@auto:categories":
        return "\n".join("%s = %s(%s)" % (c["code"], c["name"], SEP.join(c["screens"])) for c in st["cats"])
    if token == "@auto:open_items":
        lines = [status_line(data)]
        for o in data["open_items"]:
            head = "%s [%s] %s" % (o["id"], o["status"], o["summary"])
            if not blank(o.get("ref")):
                head += " (대조: %s)" % o["ref"]
            a, b = st["open_a"].get(o["id"], []), st["open_b"].get(o["id"], [])
            tail = []
            if a:
                tail.append("기대결과 병기 " + SEP.join(a))
            if b:
                tail.append("비고 표기 " + SEP.join(b))
            lines.append(head + (" → " + " / ".join(tail) if tail else ""))
        return "\n".join(lines)
    return token


def fill_tokens(text, data, st):
    for token in ("@auto:counts", "@auto:techniques", "@auto:categories", "@auto:open_items"):
        if token in text:
            text = text.replace(token, auto_text(token, data, st))
    return text


# ───────────────────────── 엑셀 행 만들기 · 생성 · 대조 ─────────────────────────

def note_of(t):
    """비고 칸 = 설계 메모 + 메모에 적히지 않은 확인 항목 번호"""
    note = str(t.get("note") or "").strip()
    rest = [o for o in (t.get("open") or []) if o not in note]
    if rest:
        line = "확인 항목 " + SEP.join(rest)
        note = note + "\n" + line if note else line
    return note


def make_rows(mod, data, st):
    names = dict((c["code"], c["name"]) for c in data["categories"])
    count = Counter(t["scenario"] for t in data["testcases"])
    overview = [(str(k), fill_tokens(str(v), data, st)) for k, v in data["overview"]]
    scn_maps = [{"시나리오 ID": s["id"], "구분(대분류)": names[s["category"]], "시나리오명": s["name"],
                 "설명(사용자 관점 흐름)": s["desc"], "연관 TC 수": count[s["id"]], "근거(출처)": "\n".join(s["source"])}
                for s in data["scenarios"]]
    tc_maps = [{"TC ID": t["id"], "대분류": names[t["category"]], "중분류": t["mid"], "소분류": t["sub"],
                "시나리오 ID": t["scenario"], "우선순위": t["priority"], "적용 기법": t["technique"],
                "사전조건": t.get("precond") or "-",
                "테스트 절차": "\n".join("%d. %s" % (i, x) for i, x in enumerate(t["steps"], 1)),
                "입력 데이터": t.get("data") or "-", "기대결과": t["expected"], "출처": "\n".join(t["source"]),
                "실행결과": "미실행", "비고": note_of(t)}
               for t in data["testcases"]]
    moved = [h for h in (scn_maps[0] if scn_maps else {}) if h not in mod.SCN_HEADER]
    moved += [h for h in (tc_maps[0] if tc_maps else {}) if h not in mod.TC_HEADER]
    if moved or len(mod.SCN_HEADER) != SCN_COLS or len(mod.TC_HEADER) != TC_COLS:
        raise ValueError("qa-master 양식 변경 감지 — 열 %d · %d개, 이 스크립트에 없는 이름: %s"
                         % (len(mod.SCN_HEADER), len(mod.TC_HEADER), SEP.join(moved) or "0건"))
    scn_rows = [[m.get(h, "") for h in mod.SCN_HEADER] for m in scn_maps]
    tc_rows = [[m.get(h, "") for h in mod.TC_HEADER] for m in tc_maps]
    return overview, scn_rows, tc_rows


def build(mod, rows, out_path):
    overview, scn_rows, tc_rows = rows
    try:
        mod.build_workbook(overview, scn_rows, tc_rows, str(out_path))
    except SystemExit as e:  # make_tc_excel 의 입력 검증 실패 신호 = SystemExit
        raise ValueError("make_tc_excel 입력 검증 실패 — %s" % e)


def text(v):
    return "" if v is None else str(v)


def verify(mod, path, rows, fresh):
    """엑셀을 다시 읽어 양식 · ID · 연결 · 입력과의 일치 확인. fresh = 방금 만든 파일(실행 기록 칸까지 초기 상태 확인)"""
    from openpyxl import load_workbook
    from openpyxl.utils import get_column_letter
    overview, scn_rows, tc_rows = rows
    err, diff = [], []
    wb = load_workbook(str(path))
    try:
        if wb.sheetnames != SHEETS:
            return ["시트 구성 불일치 — %s (기준: %s)" % (SEP.join(wb.sheetnames), SEP.join(SHEETS))], {}
        grid = [[[text(v) for v in row] for row in wb[name].iter_rows(values_only=True)] for name in SHEETS]
        ov, sc, tc = grid
        if not ov or ov[0][:2] != ["항목", "내용"]:
            err.append("개요 시트 머리행 불일치")
        if len(ov) - 1 != len(overview):
            err.append("개요 행 수 %d — 입력 %d" % (len(ov) - 1, len(overview)))
        for i, (k, v) in enumerate(overview, 1):
            if i < len(ov) and ov[i][:2] != [k, v]:
                diff.append("개요 「%s」 행" % k)
        if not sc or sc[0] != list(mod.SCN_HEADER):
            err.append("테스트 시나리오 머리행 불일치")
        if not tc or tc[0] != list(mod.TC_HEADER):
            err.append("테스트케이스 머리행 불일치")
        cols = len(tc[0]) if tc else 0
        if cols != TC_COLS:
            err.append("테스트케이스 열 수 %d — 기준 %d" % (cols, TC_COLS))
        if len(sc) - 1 != len(scn_rows):
            err.append("시나리오 행 수 %d — 입력 %d" % (len(sc) - 1, len(scn_rows)))
        if len(tc) - 1 != len(tc_rows):
            err.append("테스트케이스 행 수 %d — 입력 %d" % (len(tc) - 1, len(tc_rows)))
        facts = {"sheets": len(wb.sheetnames), "scn": len(sc) - 1, "tc": len(tc) - 1, "cols": cols}
        if err:
            return err, facts

        head = list(mod.TC_HEADER)
        at = dict((h, i) for i, h in enumerate(head))
        for i, want in enumerate(scn_rows, 1):
            if sc[i] != [text(v) for v in want]:
                diff.append("시나리오 %s" % want[0])
        for i, want in enumerate(tc_rows, 1):
            got = tc[i]
            if any(got[at[h]] != text(want[at[h]]) for h in DESIGN_COLS):
                diff.append("테스트케이스 %s" % want[at["TC ID"]])
            if fresh:
                if got[at["실행결과"]] != "미실행" or got[at["비고"]] != text(want[at["비고"]]) or any(got[at[h]] for h in RUN_COLS):
                    diff.append("테스트케이스 %s 실행 기록 칸" % want[at["TC ID"]])
            elif got[at["실행결과"]] not in RESULTS:
                err.append("%s — 실행결과 「%s」 (%s)" % (got[at["TC ID"]], got[at["실행결과"]], SEP.join(RESULTS)))

        ids = [r[at["TC ID"]] for r in tc[1:]]
        scn_ids = [r[0] for r in sc[1:]]
        dup = sorted(k for k, n in Counter(ids).items() if n > 1) + sorted(k for k, n in Counter(scn_ids).items() if n > 1)
        bad_id = [x for x in ids if not RE_ID["TC"].match(x)] + [x for x in scn_ids if not RE_ID["TS"].match(x)]
        unlinked = [r[at["TC ID"]] for r in tc[1:] if r[at["시나리오 ID"]] not in scn_ids]
        nosrc = [r[at["TC ID"]] for r in tc[1:] if not r[at["출처"]].strip()]
        linked = Counter(r[at["시나리오 ID"]] for r in tc[1:])
        cnt_at = list(mod.SCN_HEADER).index("연관 TC 수")
        miscount = [r[0] for r in sc[1:] if r[cnt_at] != str(linked[r[0]])]
        facts.update({"dup": len(dup), "bad_id": len(bad_id), "unlinked": len(unlinked), "nosrc": len(nosrc), "miscount": len(miscount)})
        for label, found in (("ID 중복", dup), ("ID 형식 밖", bad_id), ("시나리오 연결 누락", unlinked),
                             ("출처 빈칸", nosrc), ("연관 TC 수 불일치", miscount)):
            if found:
                err.append("%s %d건: %s" % (label, len(found), SEP.join(found[:SHOW])))

        ws = wb[SHEETS[2]]
        last = max(len(tc), 2)
        ranges = [str(dv.sqref) for dv in ws.data_validations.dataValidation]
        for h in ("실행결과", "상태"):
            col = get_column_letter(at[h] + 1)
            if "%s2:%s%d" % (col, col, last) not in ranges:
                err.append("%s 열 드롭다운 범위 부재(%s2:%s%d)" % (h, col, col, last))
        for name in SHEETS[1:]:
            if wb[name].freeze_panes != "A2":
                err.append("%s 시트 머리행 고정 부재" % name)
            if not wb[name].auto_filter.ref:
                err.append("%s 시트 자동 필터 부재" % name)
        if diff:
            err.append("입력과 다른 곳 %d건: %s%s" % (len(diff), SEP.join(diff[:SHOW]), " 외" if len(diff) > SHOW else ""))
        facts["diff"] = len(diff)
        return err, facts
    finally:
        wb.close()


# ───────────────────────── 출력 ─────────────────────────

def print_list(title, items):
    for x in items[:SHOW * 3]:
        print("  %s: %s" % (title, x))
    if len(items) > SHOW * 3:
        print("  %s: … 외 %d건" % (title, len(items) - SHOW * 3))


def print_summary(data, st):
    m = data["meta"]
    print("")
    print("[TC 확정 요약] %s · %s · %s" % (m.get("project", ""), m.get("version", ""), m.get("date", "")))
    print("  시나리오 %d개 · TC %d건 · 정상 %d · 부정 %d · 우선순위 %s · 기대결과 %s 병기 %d건"
          % (len(data["scenarios"]), len(data["testcases"]), st["type"]["정상"], st["type"]["부정"],
             " / ".join("%s %d" % (p, st["pri"][p]) for p in PRIORITIES), TBD, st["tbd"]))
    print("  대분류별")
    for c in st["cats"]:
        print("    %s(%s)  시나리오 %d개 · TC %d건 · 정상 %d · 부정 %d · %s · %s 병기 %d건"
              % (c["name"], c["code"], c["scn"], c["tc"], c["type"]["정상"], c["type"]["부정"],
                 " / ".join("%s %d" % (p, c["pri"][p]) for p in PRIORITIES), TBD, c["tbd"]))
        print("      기법: " + SEP.join("%s %d" % kv for kv in ranked(c["tech"])))
    print("  적용 기법")
    for base, n in ranked(st["tech"]):
        detail = st["detail"].get(base)
        print("    %s %d건%s" % (base, n, " — " + ", ".join("%s %d" % kv for kv in ranked(detail)) if detail else ""))
    print("  %s %s" % (TBD, status_line(data)))
    for o in data["open_items"]:
        a, b = st["open_a"].get(o["id"], []), st["open_b"].get(o["id"], [])
        print("    %s [%s] %s (대조: %s) — 기대결과 병기 %d건 · 비고 표기 %d건"
              % (o["id"], o["status"], o["summary"], o.get("ref", "-"), len(a), len(b)))


def print_coverage(data, cover):
    tr = Trace(data["trace"])
    print("")
    print("[추적 커버리지] TC 출처 기준")
    totals = []
    for name, kind, keys, required in tr.sets():
        done = [k for k in keys if cover[kind].get(k)]
        totals.append("%s %d/%d" % (name, len(done), len(keys)))
    print("  " + SEP.join(totals))
    for name, kind, keys, required in tr.sets():
        listed = kind in ("req", "pol", "screen", "flow", "cf", "place")
        missing = [k for k in keys if not cover[kind].get(k)]
        if listed:
            print("  %s" % name)
            for k in keys:
                tcs = cover[kind].get(k, [])
                label = (k + " " + tr.names.get(k, "")).strip()
                if tcs:
                    print("    %s — TC %d건(%s%s)" % (label, len(tcs), tcs[0], " 외" if len(tcs) > 1 else ""))
                else:
                    print("    %s — 0건%s" % (label, " · 제외 사유: " + tr.excluded[k] if k in tr.excluded else ""))
        elif missing:
            print("  %s 빠진 곳 %d건: %s" % (name, len(missing), SEP.join(
                k + ("(제외: %s)" % tr.excluded[k] if k in tr.excluded else "") for k in missing)))
    ai = sum(len(v) for v in cover["ai"].values())
    print("  AI보완 출처 %d회 — %s" % (ai, SEP.join("%s %d" % (k, len(v)) for k, v in sorted(cover["ai"].items(), key=lambda kv: (-len(kv[1]), kv[0])))))


def facts_line(f):
    return ("시트 %d개 · 시나리오 %d행 · 테스트케이스 %d행 · %d열 · ID 중복 %d건 · ID 형식 밖 %d건 · 시나리오 연결 누락 %d건 · 출처 빈칸 %d건 · 연관 TC 수 불일치 %d건 · 입력과 다른 곳 %d건"
            % (f.get("sheets", 0), f.get("scn", 0), f.get("tc", 0), f.get("cols", 0), f.get("dup", 0), f.get("bad_id", 0),
               f.get("unlinked", 0), f.get("nosrc", 0), f.get("miscount", 0), f.get("diff", 0)))


class KoHelp(argparse.RawDescriptionHelpFormatter):
    def add_usage(self, usage, actions, groups, prefix=None):
        return super().add_usage(usage, actions, groups, "사용법: ")


class KoParser(argparse.ArgumentParser):
    def error(self, message):
        message = message.replace("expected one argument", "값 1개 필요").replace("argument ", "인자 ")
        self.print_usage(sys.stderr)
        self.exit(2, "인자 오류: %s\n" % message)


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    p = KoParser(
        prog="tc_from_json.py", add_help=False, formatter_class=KoHelp,
        description="테스트케이스 입력(JSON) → 테스트케이스 엑셀. 양식은 qa-master 사본의 make_tc_excel.build_workbook() 고정",
        epilog="예)\n"
               "  python scripts/tc_from_json.py --input samples/pipeline/G2_testcase/tc-input.json\n"
               "  python scripts/tc_from_json.py --input 입력.json --output 결과.xlsx\n"
               "  python scripts/tc_from_json.py --input 입력.json --check\n"
               "종료 코드  0 정상(주의는 표시만) · 1 점검 오류 · 2 실행 환경 문제\n"
               "입력 JSON의 구조와 출처 표기는 이 파일 맨 위 설명 참조")
    p._optionals.title = "옵션"
    p.add_argument("-h", "--help", action="help", help="이 도움말을 보여 주고 끝내기")
    p.add_argument("--input", metavar="JSON", help="입력 JSON 경로(필수)")
    p.add_argument("--output", metavar="XLSX", help="결과 엑셀 경로 (기본: 입력 파일과 같은 폴더 · meta.output 의 파일명)")
    p.add_argument("--check", action="store_true",
                   help="저장소에 파일을 만들지 않고 점검 — 입력 점검 · 임시 폴더에 만들어 대조 · 결과 엑셀이 이미 있으면 입력과 비교")
    a, extra = p.parse_known_args()
    if extra:
        p.print_usage(sys.stderr)
        print("인자 오류: 알 수 없는 인자 %s" % " ".join(extra), file=sys.stderr)
        return 2
    if not a.input:
        p.print_help()
        print("\n인자 부족: --input 필수", file=sys.stderr)
        return 2
    try:
        data = load_input(a.input)
        mod = load_builder()
    except EnvError as e:
        print("환경 문제: %s" % e, file=sys.stderr)
        return 2

    err, warn, cover = check_input(data)
    print_list("주의", warn)
    print_list("오류", err)
    if err:
        print("입력 점검 실패 — 오류 %d건 · 주의 %d건. 엑셀 생성 중단" % (len(err), len(warn)))
        return 1
    print("입력 점검: 시나리오 %d개 · TC %d건 · 확인 항목 %d건 — 오류 0건 · 주의 %d건"
          % (len(data["scenarios"]), len(data["testcases"]), len(data["open_items"]), len(warn)))

    st = collect(data)
    name = unicodedata.normalize("NFC", str(data["meta"]["output"]))
    out = Path(a.output) if a.output else Path(a.input).parent / name
    fail = []
    try:
        rows = make_rows(mod, data, st)
        if a.check:
            with tempfile.TemporaryDirectory() as tmp:
                trial = Path(tmp) / name
                build(mod, rows, trial)
                bad, facts = verify(mod, trial, rows, True)
            fail += bad
            print("임시 생성 대조: %s — %s" % (facts_line(facts), "일치" if not bad else "불일치"))
            if out.is_file():
                bad, facts = verify(mod, out, rows, False)
                fail += bad
                print("기존 엑셀 대조: %s — %s (%s)" % (facts_line(facts), "일치" if not bad else "불일치", rel(out)))
            else:
                print("기존 엑셀 부재 — 입력 점검과 임시 생성 대조만 수행 (%s)" % rel(out))
        else:
            out.parent.mkdir(parents=True, exist_ok=True)
            build(mod, rows, out)
            print("만듦: %s (%d KB)" % (rel(out), max(1, out.stat().st_size // 1024)))
            bad, facts = verify(mod, out, rows, True)
            fail += bad
            print("다시 읽어 대조: %s — %s" % (facts_line(facts), "일치" if not bad else "불일치"))
    except ValueError as e:
        fail.append(str(e))
    except PermissionError as e:
        print("환경 문제: 결과 파일 쓰기 실패 — 엑셀에서 열려 있으면 닫은 뒤 재시도 (%s)" % e, file=sys.stderr)
        return 2
    print_list("오류", fail)
    print_summary(data, st)
    print_coverage(data, cover)
    print("")
    print("점검 끝 — 오류 %d건 · 주의 %d건" % (len(fail), len(warn)))
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
