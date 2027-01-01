#!/usr/bin/env python3
"""H-4 WBS 상세판(화면별 진척) 도구 — 화면코드 기준 공정별 · 담당자별 진척 체크표(구글 시트 호환 xlsx).

사용법 (리포 루트 기준 · macOS 는 python3):
    python scripts/wbs_detail.py init  --screens 화면목록.json [--wbs wbs.json] -o wbs-detail.json
    python scripts/wbs_detail.py check 입력.json
    python scripts/wbs_detail.py build 입력.json --xlsx 경로.xlsx [--force]
    python scripts/wbs_detail.py read  파일.xlsx [-o 결과.json] [--keep 기존입력.json]
    python scripts/wbs_detail.py selftest

init   D-2 화면코드의 화면 목록(ia_to_prd.py 가 만든 screen-list.json)에서 입력을 만든다. 단위 = 업무 구분(FO · BO) x 채널(PW · MW ...).
check  입력을 점검한다. 지적은 「위치 — 내용」 한 줄씩.
build  xlsx 를 만든다. 시트 = 「01.단위진척」(단위별 집계) + 단위마다 한 장(A.{단위명} · B.{단위명} ...).
read   이 도구가 만든 xlsx(구글 시트에서 고친 뒤 xlsx 로 내려받은 것 포함)를 입력 JSON 으로 되돌린다.

단위 시트 한 행 = 화면 하나. 앞쪽 = NO · 상태 · WBS 변경 이력 · 화면ID · 경로 · Page · 구분 · Description,
뒤쪽 = 공정(기본 기획 · 디자인 · 퍼블리싱 · 개발)마다 7칸 — 시작일 · 예정 완료일 · 최종 완료일 · 예정 진척율 · 진척율 · 작업 상태 · 담당자.
  · 진척율 = 작업 상태로 환산(예정 0 · 진행중 50 · 내부검수 60 · 고객검토 70 · 수정반영 90 · 완료 100 %)
  · 예정 진척율 = 기준일이 예정 완료일 이후면 100 %, 시작일 전이면 0 %, 그 사이는 평일 수 비례. 시작일이 없으면 예정 완료일 10일 전부터 하루 10 %p
  · 해당 없는 공정은 일곱 칸 모두 「-」 — 평균에서 빠진다
  · 묶음(기본 = 1뎁스)마다 소계 행, 맨 아래 합계 행(화면 전체 평균) · 「01.단위진척」은 각 단위의 합계 행을 참조
기준일 = 「01.단위진척」 D5 한 칸(입력 project.base_date · 비우면 =TODAY()). 단위 시트의 기준일은 그 칸을 따른다.
머리 3행 가운데 맨 아래 회색 행(6행)이 필터 행이다 — 세로로 합친 칸을 필터 범위에 넣지 않으려는 자리(구글 시트 호환).
read 가 되돌리지 못하는 값: project.code · author(xlsx 에 적는 자리가 없다 — --keep 으로 기존 입력에서 가져온다).
종료 코드: 0 정상 · 1 점검 지적 · 2 잘못된 입력 · 실행 오류.
의존: openpyxl. 파일 쓰기는 open(..., newline="\n") 만 쓴다. Python 3.9 호환.
"""
import argparse
import datetime
import decimal
import json
import re
import sys
import tempfile
import unicodedata
from pathlib import Path

PROCESSES_DEFAULT = ("기획", "디자인", "퍼블리싱", "개발")
MAX_PROCESSES = 8
STATE = ("예정", "진행중", "내부검수", "고객검토", "수정반영", "완료")
STATE_RATE = {"예정": 0, "진행중": 0.5, "내부검수": 0.6, "고객검토": 0.7, "수정반영": 0.9, "완료": 1}
NA = "-"                                  # 해당 없음
SCREEN_STATUS = ("신규", "개선", "유지")
CHANGE = ("-", "추가", "삭제", "이동", "메뉴명변경")
WORK_KEYS = ("시작일", "예정완료일", "최종완료일", "상태", "담당자")
SUB_HEAD = ("시작일", "예정\n완료일", "최종\n완료일", "예정\n진척율", "진척율", "작업\n상태", "담당자")
SUB_WIDTH = (5.6, 5.6, 5.6, 5.4, 5.4, 7.6, 7.4)
GROUP = len(SUB_HEAD)                     # 공정 하나의 열 수
# 앞쪽 열 — (입력 키, 머리글, 열 너비)
IDENT = (("no", "NO", 4), ("상태", "상태", 5.2), ("변경", "WBS\n변경\n이력", 7.7), ("화면ID", "화면ID", 19),
         ("구분", "구분", 9), ("0뎁스", "0뎁스", 9), ("1뎁스", "1뎁스", 15.2), ("2뎁스", "2뎁스", 19), ("탭", "탭", 14),
         ("프로세스 페이지", "프로세스 페이지", 16), ("팝업", "팝업", 18), ("page", "Page", 7), ("유형", "구분", 6.5),
         ("설명", "Description", 24))
PATH_FIRST, PATH_LAST = 7, 11             # 「경로」로 묶는 열(1뎁스 ~ 팝업)
COL_ID, COL_GROUPNAME, COL_PAGE = 4, 7, 12
PROC_FIRST = len(IDENT) + 1               # 첫 공정의 첫 열(O)
REMARK_WIDTH = 28
HEAD_TOP, HEAD_SUB, FILTER_ROW, FIRST_ROW = 4, 5, 6, 7
SUMMARY = "01.단위진척"
SUM_FIRST = 10                            # 「01.단위진척」 첫 단위 행
BASE_CELL = "D5"
TITLE_TAIL = " WBS (Work Breakdown Structure)"
SUBTOTAL, TOTAL, GRAND = "소계", "합계", "총합"
NOTE_SEP = "  "                           # 공정 머리글에서 이름과 메모(예 ~3/20) 사이
FONT = "Malgun Gothic"
TAB_COLORS = ("0070C0", "00B050", "7030A0", "ED7D31", "FFC000", "5B9BD5", "A5A5A5", "C00000")
PROC_FONT = ("ED7D31", "00B050", "7030A0", "000000")      # 공정별 자료 글자색(네 번째부터 검정)
C_HEAD, C_HEAD2, C_SUB, C_LIGHT, C_FILTER, C_TOTAL = "595959", "404040", "808080", "F2F2F2", "C0C0C0", "003366"
BIZ_LABEL = {"FO": "사용자", "BO": "관리자"}
DEVICE_LABEL = {"PW": "PC", "PC": "PC", "MW": "MW", "MO": "MW", "AP": "App", "APP": "App"}
POPUP_TYPES = ("Popup", "Layer", "Bottom Sheet")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
CODE_RE = re.compile(r"^[A-Z0-9]{1,3}$")
SHEET_BAD = re.compile(r"[\[\]:*?/\\]")
GUIDE = ("※ 진척율 = 작업 상태 환산 — 예정 0% · 진행중 50% · 내부검수 60% · 고객검토 70% · 수정반영 90% · 완료 100%",
         "※ 예정 진척율 = 「업데이트」 칸의 기준일로 계산 — 예정 완료일 이후 100% · 시작일 전 0% · 그 사이 평일 수 비례",
         "   (시작일이 없으면 예정 완료일 10일 전부터 하루 10%p)",
         "※ 해당 없는 공정은 일곱 칸 모두 「-」 · 단위 시트 6행(회색)의 필터로 담당자 · 작업 상태별 확인")
INPUT_GUIDE = [
    "H-4 WBS 상세판(화면별 진척) 입력 — rules/communication.md §4.3 · scripts/wbs_detail.py 가 읽는 파일(output/{slug}/_workspace/communication/wbs-detail.json)",
    "units = 시트 한 장씩(code = A · B · C ... · name = 단위 이름) · screens = 화면 한 줄씩 · 묶음(비우면 1뎁스)이 바뀌는 자리에 소계 행",
    "processes = 공정 목록(기본 기획 · 디자인 · 퍼블리싱 · 개발) · 단위에 processes 를 적으면 그 단위만 다른 공정 구성",
    "작업.{공정} = 시작일 · 예정완료일 · 최종완료일(YYYY-MM-DD) · 상태(예정 · 진행중 · 내부검수 · 고객검토 · 수정반영 · 완료) · 담당자 — 해당 없는 공정은 값 전체를 \"-\"",
    "상태 = 신규 · 개선 · 유지 / 변경 = - · 추가 · 삭제 · 이동 · 메뉴명변경 / page = 본수(숫자)",
    "예정 진척율 · 진척율은 수식 계산 — 직접 정할 때만 작업.{공정}.예정진척율 · 진척율(0 ~ 1) 기입",
    "받지 않은 일정 · 담당자는 지어 넣지 않고 빈 칸 유지 · project.base_date 를 비우면 여는 날 기준(=TODAY())",
    "이 _안내 키는 도구가 읽지 않는 키 — 삭제 가능",
]


class ToolError(Exception):
    """한 줄 오류로 끝내는 입력 · 실행 오류(종료 코드 2)."""


# ------------------------------------------------------------------ 공통

def nfc_deep(v):
    if isinstance(v, str):
        return unicodedata.normalize("NFC", v)
    if isinstance(v, list):
        return [nfc_deep(x) for x in v]
    if isinstance(v, dict):
        return dict((nfc_deep(k), nfc_deep(x)) for k, x in v.items())
    return v


def blank(v):
    return v is None or (isinstance(v, str) and not v.strip())


def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def parse_date(v):
    if isinstance(v, str) and DATE_RE.match(v.strip()):
        try:
            return datetime.date.fromisoformat(v.strip())
        except ValueError:
            return None
    return None


def read_json(path):
    p = Path(path)
    if not p.is_file():
        raise ToolError("파일 없음: %s" % path)
    try:
        with open(p, encoding="utf-8-sig") as f:
            return nfc_deep(json.load(f))
    except json.JSONDecodeError as e:
        raise ToolError("JSON 형식 오류: %s (%d행 %d열)" % (path, e.lineno, e.colno))


def write_json(path, data):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def need_openpyxl():
    try:
        import openpyxl  # noqa: F401
    except ImportError:
        raise ToolError("openpyxl 없음 — python -m pip install -r requirements.txt")


def col_letter(n):
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def sheet_title(unit):
    return "%s.%s" % (unit.get("code", ""), unit.get("name", ""))


def sheet_ref(title):
    return "'%s'" % title.replace("'", "''")


def processes_of(data, unit=None):
    top = list(data.get("processes") or PROCESSES_DEFAULT)
    if unit is not None and unit.get("processes"):
        return list(unit["processes"])
    return top


def sections_of(unit):
    """화면을 묶음(비우면 1뎁스) 순서대로 나눈다 — [(묶음 이름, [화면 ...]) ...]."""
    out = []
    for s in unit.get("screens") or []:
        name = s.get("묶음") if not blank(s.get("묶음")) else (s.get("1뎁스") or "")
        if out and out[-1][0] == name:
            out[-1][1].append(s)
        else:
            out.append((name, [s]))
    return out


def work_of(screen, proc):
    w = (screen.get("작업") or {}).get(proc)
    if w == NA:
        return NA
    return w if isinstance(w, dict) else {}


# ------------------------------------------------------------------ 계산(수식과 같은 규칙 — 출력 안내 · 검증용)

def workdays(a, b):
    if b < a:
        return 0
    n, d = 0, a
    while d <= b:
        if d.weekday() < 5:
            n += 1
        d += datetime.timedelta(days=1)
    return n


def rnd(x, n):
    """엑셀 ROUND 와 같은 반올림(5 는 올림) — 파이썬 round 는 짝수 쪽으로 가서 0.625 가 0.62 가 된다."""
    q = decimal.Decimal(1).scaleb(-n)
    return float(decimal.Decimal(repr(float(x))).quantize(q, rounding=decimal.ROUND_HALF_UP))


def plan_rate(w, base):
    if w == NA:
        return None
    if is_num(w.get("예정진척율")):
        return float(w["예정진척율"])
    due, start = parse_date(w.get("예정완료일")), parse_date(w.get("시작일"))
    if due is None:
        return None
    if base >= due:
        return 1.0
    if start is None:
        return max(0.0, rnd(1 - (due - base).days / 10.0, 1))
    if base < start:
        return 0.0
    total = workdays(start, due)
    return 1.0 if total == 0 else rnd(workdays(start, base) / float(total), 2)


def actual_rate(w):
    if w == NA:
        return None
    if is_num(w.get("진척율")):
        return float(w["진척율"])
    st = w.get("상태", "예정")
    if blank(st) or st == NA:
        return None
    return float(STATE_RATE.get(st, 0))


def mean(vals):
    v = [x for x in vals if x is not None]
    return sum(v) / len(v) if v else None


def calc(data, base=None):
    """단위별 Page 합 · 공정별(예정 · 실적) · 전체(예정 · 실적) — xlsx 수식과 같은 규칙."""
    base = base or parse_date((data.get("project") or {}).get("base_date")) or datetime.date.today()
    out = []
    for u in data.get("units") or []:
        procs = processes_of(data, u)
        screens = u.get("screens") or []
        per = {}
        for p in procs:
            ws = [work_of(s, p) for s in screens]
            per[p] = (mean([plan_rate(w, base) for w in ws]), mean([actual_rate(w) for w in ws]))
        out.append({"code": u.get("code"), "name": u.get("name"),
                    "page": sum((s.get("page", 1) if is_num(s.get("page", 1)) else 0) for s in screens),
                    "proc": per, "plan": mean([v[0] for v in per.values()]), "actual": mean([v[1] for v in per.values()])})
    return out


# ------------------------------------------------------------------ 점검

def check(data):
    issues = []
    add = issues.append
    if not isinstance(data, dict):
        return ["입력 — 객체(JSON object) 필요"]
    proj = data.get("project") or {}
    if blank(proj.get("name")):
        add("project.name — 프로젝트명 없음")
    if not blank(proj.get("base_date")) and parse_date(proj.get("base_date")) is None:
        add("project.base_date — 날짜 형식(YYYY-MM-DD) 아님: %s" % proj.get("base_date"))
    top = list(data.get("processes") or PROCESSES_DEFAULT)
    if not (1 <= len(top) <= MAX_PROCESSES):
        add("processes — 공정 수 1 ~ %d개" % MAX_PROCESSES)
    if len(set(top)) != len(top) or any(blank(p) for p in top):
        add("processes — 빈 이름 · 같은 이름 금지")
    if any(NOTE_SEP in p for p in top if isinstance(p, str)):
        add("processes — 공정 이름에 빈칸 두 개 연속 금지")
    units = data.get("units")
    if not isinstance(units, list) or not units:
        add("units — 단위(시트) 하나 이상 필요")
        return issues
    seen_code, seen_title = set(), set()
    for ui, u in enumerate(units):
        at = "units[%d]" % ui
        code, name = u.get("code"), u.get("name")
        if not isinstance(code, str) or not CODE_RE.match(code):
            add("%s.code — 영문 대문자 · 숫자 1 ~ 3자: %s" % (at, code))
        elif code in seen_code:
            add("%s.code — 같은 코드 중복: %s" % (at, code))
        seen_code.add(code)
        if blank(name):
            add("%s.name — 단위 이름 없음" % at)
        title = sheet_title(u)
        if len(title) > 31 or SHEET_BAD.search(title):
            add("%s — 시트 이름 31자 이하 · [ ] : * ? / \\ 금지: %s" % (at, title))
        if title == SUMMARY or title in seen_title:
            add("%s — 같은 시트 이름 중복: %s" % (at, title))
        seen_title.add(title)
        procs = processes_of(data, u)
        if u.get("processes"):
            if len(set(procs)) != len(procs) or [p for p in procs if p not in top]:
                add("%s.processes — processes 에 있는 공정만 · 중복 금지: %s" % (at, " · ".join(str(p) for p in procs)))
        for k in (u.get("notes") or {}):
            if k not in procs:
                add("%s.notes — 없는 공정: %s" % (at, k))
        screens = u.get("screens")
        if not isinstance(screens, list) or not screens:
            add("%s.screens — 화면 하나 이상 필요" % at)
            continue
        ids = set()
        for si, s in enumerate(screens):
            sat = "%s.screens[%d]" % (at, si)
            if not isinstance(s, dict):
                add("%s — 객체 필요" % sat)
                continue
            sid = s.get("화면ID")
            if not blank(sid) and sid != NA:
                if sid in ids:
                    add("%s.화면ID — 단위 안 중복: %s" % (sat, sid))
                ids.add(sid)
            if not blank(s.get("상태")) and s.get("상태") not in SCREEN_STATUS:
                add("%s.상태 — %s 가운데 하나: %s" % (sat, " · ".join(SCREEN_STATUS), s.get("상태")))
            if not blank(s.get("변경")) and s.get("변경") not in CHANGE:
                add("%s.변경 — %s 가운데 하나: %s" % (sat, " · ".join(CHANGE), s.get("변경")))
            if "page" in s and not (is_num(s["page"]) and s["page"] >= 0):
                add("%s.page — 0 이상 숫자: %s" % (sat, s.get("page")))
            works = s.get("작업") or {}
            if not isinstance(works, dict):
                add("%s.작업 — 객체 필요" % sat)
                continue
            for p, w in works.items():
                wat = "%s.작업.%s" % (sat, p)
                if p not in procs:
                    add("%s — 이 단위에 없는 공정" % wat)
                    continue
                if w == NA:
                    continue
                if not isinstance(w, dict):
                    add("%s — 객체 또는 \"-\"" % wat)
                    continue
                for k in ("시작일", "예정완료일", "최종완료일"):
                    if not blank(w.get(k)) and w.get(k) != NA and parse_date(w.get(k)) is None:
                        add("%s.%s — 날짜 형식(YYYY-MM-DD) 아님: %s" % (wat, k, w.get(k)))
                a, b = parse_date(w.get("시작일")), parse_date(w.get("예정완료일"))
                if a and b and a > b:
                    add("%s — 시작일이 예정완료일보다 늦음" % wat)
                st = w.get("상태", "예정")
                if not blank(st) and st != NA and st not in STATE:
                    add("%s.상태 — %s 가운데 하나: %s" % (wat, " · ".join(STATE), st))
                for k in ("예정진척율", "진척율"):
                    if k in w and not blank(w[k]) and not (is_num(w[k]) and 0 <= w[k] <= 1):
                        add("%s.%s — 0 ~ 1 숫자: %s" % (wat, k, w.get(k)))
    return issues


def blanks(data):
    """비워 둔 칸 — 공정별 담당자 · 예정완료일 빈 화면 수."""
    out = []
    for u in data.get("units") or []:
        for p in processes_of(data, u):
            ws = [work_of(s, p) for s in u.get("screens") or []]
            ws = [w for w in ws if w != NA]
            no_owner = sum(1 for w in ws if blank(w.get("담당자")))
            no_due = sum(1 for w in ws if blank(w.get("예정완료일")))
            if no_owner or no_due:
                out.append("%s · %s — 담당자 빈 칸 %d · 예정 완료일 빈 칸 %d (화면 %d)" % (sheet_title(u), p, no_owner, no_due, len(ws)))
    return out


# ------------------------------------------------------------------ xlsx 만들기

class Style(object):
    def __init__(self):
        from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
        self.A, self.B, self.F, self.P, self.S = Alignment, Border, Font, PatternFill, Side
        self._f, self._p, self._b = {}, {}, {}

    def font(self, size=8, bold=False, color="000000"):
        k = (size, bold, color)
        if k not in self._f:
            self._f[k] = self.F(name=FONT, size=size, bold=bold, color="FF" + color)
        return self._f[k]

    def fill(self, color):
        if color is None:
            return None
        if color not in self._p:
            self._p[color] = self.P(fill_type="solid", start_color="FF" + color, end_color="FF" + color)
        return self._p[color]

    def border(self, left="thin", right="thin", top="hair", bottom="hair"):
        k = (left, right, top, bottom)
        if k not in self._b:
            mk = lambda s: self.S(style=s, color="FF000000") if s else self.S()
            self._b[k] = self.B(left=mk(left), right=mk(right), top=mk(top), bottom=mk(bottom))
        return self._b[k]

    def align(self, h="center", wrap=False):
        return self.A(horizontal=h, vertical="center", wrap_text=wrap)


def put(ws, st, row, col, value=None, size=8, bold=False, color="000000", fill=None, h="center", wrap=False, fmt=None, border=None):
    c = ws.cell(row=row, column=col)
    if value is not None:
        c.value = value
    c.font = st.font(size, bold, color)
    f = st.fill(fill)
    if f is not None:
        c.fill = f
    c.alignment = st.align(h, wrap)
    if fmt:
        c.number_format = fmt
    if border is not None:
        c.border = border
    return c


def date_value(v):
    d = parse_date(v)
    if d is not None:
        return d
    return v if not blank(v) else None


def plan_formula(r, s, d, base):
    return ('=IF(NOT(ISNUMBER({d}{r})),IF({d}{r}="-","-",""),IF({b}>={d}{r},1,IF(NOT(ISNUMBER({s}{r})),MAX(0,ROUND(1-({d}{r}-{b})/10,1)),'
            'IF({b}<{s}{r},0,IFERROR(ROUND(NETWORKDAYS({s}{r},{b})/NETWORKDAYS({s}{r},{d}{r}),2),1)))))').format(r=r, s=s, d=d, b=base)


def actual_formula(r, t):
    return ('=IF({t}{r}="","",IF({t}{r}="-","-",IF({t}{r}="완료",1,IF({t}{r}="수정반영",0.9,IF({t}{r}="고객검토",0.7,'
            'IF({t}{r}="내부검수",0.6,IF({t}{r}="진행중",0.5,0)))))))').format(r=r, t=t)


def avg(ranges):
    return '=IFERROR(AVERAGE(%s),"-")' % ",".join(ranges)


def write_unit(ws, st, data, unit, tab_color):
    from openpyxl.formatting.rule import FormulaRule
    from openpyxl.styles import Font, PatternFill
    from openpyxl.styles.differential import DifferentialStyle
    from openpyxl.worksheet.datavalidation import DataValidation

    proj = data.get("project") or {}
    procs = processes_of(data, unit)
    notes = unit.get("notes") or {}
    last_col = PROC_FIRST + GROUP * len(procs)                 # 비고 열
    LC = col_letter(last_col)
    pc = {}                                                    # 공정 → 열 글자 7개
    for i, p in enumerate(procs):
        pc[p] = [col_letter(PROC_FIRST + GROUP * i + k) for k in range(GROUP)]
    ws.sheet_properties.tabColor = tab_color
    ws.sheet_view.showGridLines = False
    ws.sheet_view.zoomScale = 85

    for i, (_, _, w) in enumerate(IDENT, 1):
        ws.column_dimensions[col_letter(i)].width = w
    for p in procs:
        for letter, w in zip(pc[p], SUB_WIDTH):
            ws.column_dimensions[letter].width = w
    ws.column_dimensions[LC].width = REMARK_WIDTH
    for r, h in ((1, 27.75), (2, 20), (3, 12), (HEAD_TOP, 21), (HEAD_SUB, 23.25), (FILTER_ROW, 16.5)):
        ws.row_dimensions[r].height = h

    sections = sections_of(unit)
    # 행 자리 미리 계산 — 합계 행을 위에서 참조한다
    row = FIRST_ROW
    plan_rows = []
    for name, screens in sections:
        first = row
        row += len(screens)
        plan_rows.append((name, screens, first, row - 1, row))   # 소계 행 = row
        row += 1
    total_row = row
    last_data = total_row - 1

    # 1 ~ 2행 — 제목 · 진척율 · 기준일
    put(ws, st, 1, 1, "%s_ %s" % (proj.get("name", ""), unit.get("name", "")), size=14, bold=True, h="left")
    box = st.border("medium", "medium", "medium", "medium")
    put(ws, st, 1, 9, "현재진행 진척율 :", color="FF0000", h="right", border=st.border("medium", None, "medium", "medium"))
    put(ws, st, 1, 10, avg(["%s%d" % (pc[p][GROUP - 1], HEAD_TOP) for p in procs]), size=11, bold=True, color="FF0000", fmt="0.0%",
        border=st.border(None, "medium", "medium", "medium"))
    put(ws, st, 1, 11, "예정목표 진척율 :", color="FF0000", h="right", border=st.border("medium", None, "medium", "medium"))
    put(ws, st, 1, 12, avg(["%s%d" % (pc[p][3], total_row) for p in procs]), size=11, bold=True, color="FF0000", fmt="0.0%",
        border=st.border(None, "medium", "medium", "medium"))
    del box
    put(ws, st, 2, 1, "기준일", size=9, bold=True, color="404040", h="left")
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=2)
    put(ws, st, 2, 3, "=%s!$%s$%s" % (sheet_ref(SUMMARY), BASE_CELL[0], BASE_CELL[1:]), size=9, bold=True, h="left", fmt="yyyy-mm-dd")
    ws.merge_cells(start_row=2, start_column=3, end_row=2, end_column=4)
    base_ref = "$C$2"

    # 4 ~ 6행 — 머리
    thin = st.border("thin", "thin", "thin", "thin")
    for i, (_, head, _) in enumerate(IDENT, 1):
        if PATH_FIRST <= i <= PATH_LAST:
            put(ws, st, HEAD_TOP, i, "경로" if i == PATH_FIRST else None, bold=True, color="FFFFFF", fill=C_HEAD, border=thin)
            put(ws, st, HEAD_SUB, i, head, bold=True, color="FFFFFF", fill=C_HEAD, border=thin)
        else:
            put(ws, st, HEAD_TOP, i, head, bold=True, color="FFFFFF", fill=C_HEAD, wrap=True, border=thin)
            put(ws, st, HEAD_SUB, i, None, bold=True, color="FFFFFF", fill=C_HEAD, border=thin)
            ws.merge_cells(start_row=HEAD_TOP, start_column=i, end_row=HEAD_SUB, end_column=i)
    ws.merge_cells(start_row=HEAD_TOP, start_column=PATH_FIRST, end_row=HEAD_TOP, end_column=PATH_LAST)
    for i, p in enumerate(procs):
        c0 = PROC_FIRST + GROUP * i
        label = p + (NOTE_SEP + str(notes[p]) if not blank(notes.get(p)) else "")
        for k in range(GROUP):
            left = "thin" if k == 0 else None
            right = "thin" if k == GROUP - 1 else None
            if k < GROUP - 1:
                put(ws, st, HEAD_TOP, c0 + k, label if k == 0 else None, size=9, bold=True, fill=C_LIGHT, h="left",
                    border=st.border(left, right, "thin", "thin"))
            else:
                put(ws, st, HEAD_TOP, c0 + k, "=%s%d" % (pc[p][4], total_row), size=9, bold=True, color="FF0000", fill=C_LIGHT, fmt="0%",
                    border=st.border(left, right, "thin", "thin"))
            fc = "92D050" if k in (1, 3) else ("FFFF00" if k == 4 else "FFFFFF")
            put(ws, st, HEAD_SUB, c0 + k, SUB_HEAD[k], bold=True, color=fc, fill=C_HEAD, wrap=True,
                border=st.border("thin" if k == 0 else "hair", "thin" if k == GROUP - 1 else "hair", "thin", "hair"))
        ws.merge_cells(start_row=HEAD_TOP, start_column=c0, end_row=HEAD_TOP, end_column=c0 + GROUP - 2)
    put(ws, st, HEAD_TOP, last_col, "비고", bold=True, color="FFFFFF", fill=C_HEAD, border=thin)
    put(ws, st, HEAD_SUB, last_col, None, bold=True, color="FFFFFF", fill=C_HEAD, border=thin)
    ws.merge_cells(start_row=HEAD_TOP, start_column=last_col, end_row=HEAD_SUB, end_column=last_col)
    for c in range(1, last_col + 1):                           # 필터 행 — 앞쪽 · 비고는 머리 색, 공정 칸은 회색
        mid = PROC_FIRST <= c < last_col
        put(ws, st, FILTER_ROW, c, None, color="FFFFFF", fill=C_FILTER if mid else C_HEAD,
            border=st.border("hair" if mid else "thin", "hair" if mid else "thin", "hair", "thin"))

    # 자료 행
    no = 0
    for name, screens, first, last, sub in plan_rows:
        for off, s in enumerate(screens):
            r = first + off
            no += 1
            ws.row_dimensions[r].height = 16.5
            for i, (key, _, _) in enumerate(IDENT, 1):
                if key == "no":
                    v = no
                elif key == "page":
                    v = s.get("page", 1)
                elif key == "상태":
                    v = s.get("상태") or None
                elif key == "변경":
                    v = s.get("변경") or NA
                else:
                    v = s.get(key) or None
                h = "center" if key in ("no", "page", "유형") else "left"
                put(ws, st, r, i, v, bold=key in ("화면ID", "구분", "0뎁스", "1뎁스"), h=h, wrap=key in ("1뎁스", "2뎁스", "설명"),
                    border=st.border("thin", "thin", "hair", "hair"))
            for pi, p in enumerate(procs):
                L = pc[p]
                w = work_of(s, p)
                fc = PROC_FONT[pi] if pi < len(PROC_FONT) else "000000"
                vals = [NA] * GROUP if w == NA else [
                    date_value(w.get("시작일")), date_value(w.get("예정완료일")), date_value(w.get("최종완료일")),
                    w["예정진척율"] if is_num(w.get("예정진척율")) else plan_formula(r, L[0], L[1], base_ref),
                    w["진척율"] if is_num(w.get("진척율")) else actual_formula(r, L[5]),
                    w.get("상태", "예정") or None, w.get("담당자") or None]
                for k in range(GROUP):
                    fmt = 'm"/"d;@' if k < 3 else ("0%" if k in (3, 4) else None)
                    put(ws, st, r, PROC_FIRST + GROUP * pi + k, vals[k], color=fc, fmt=fmt,
                        border=st.border("thin" if k == 0 else "hair", "thin" if k == GROUP - 1 else "hair", "hair", "hair"))
            put(ws, st, r, last_col, s.get("비고") or None, h="left", border=st.border("thin", "thin", "hair", "hair"))
        # 소계 행
        ws.row_dimensions[sub].height = 16.5
        for c in range(1, last_col + 1):
            put(ws, st, sub, c, None, bold=True, color="FFFFFF", fill=C_HEAD, h="center" if c >= COL_PAGE else "left",
                border=st.border("thin", "thin", "thin", "medium"))
        ws.cell(row=sub, column=COL_ID).value = SUBTOTAL
        ws.cell(row=sub, column=COL_GROUPNAME).value = name or None
        ws.cell(row=sub, column=COL_PAGE).value = "=SUM(%s%d:%s%d)" % (col_letter(COL_PAGE), first, col_letter(COL_PAGE), last)
        for p in procs:
            for k in (3, 4):
                c = ws[pc[p][k] + str(sub)]
                c.value = avg(["%s%d:%s%d" % (pc[p][k], first, pc[p][k], last)])
                c.number_format = "0%"

    # 합계 행
    ws.row_dimensions[total_row].height = 24.75
    for c in range(1, last_col + 1):
        put(ws, st, total_row, c, None, size=10, bold=True, color="FFFFFF", fill=C_TOTAL, h="center" if c >= COL_PAGE else "left",
            border=st.border(None, None, "medium", "thin"))
    ws.cell(row=total_row, column=COL_ID).value = TOTAL
    PL = col_letter(COL_PAGE)
    ws.cell(row=total_row, column=COL_PAGE).value = "=SUM(%s)" % ",".join("%s%d" % (PL, x[4]) for x in plan_rows)
    for p in procs:
        for k in (3, 4):
            c = ws[pc[p][k] + str(total_row)]
            c.value = avg(["%s%d:%s%d" % (pc[p][k], x[2], pc[p][k], x[3]) for x in plan_rows])
            c.number_format = "0%"

    # 목록 · 조건부 서식 · 필터 · 틀 고정
    def dv(values, ranges):
        v = DataValidation(type="list", formula1='"%s"' % ",".join(values), allow_blank=True)
        v.error, v.errorTitle = "목록에서 선택", "입력 값"
        ws.add_data_validation(v)
        for rg in ranges:
            v.add(rg)
    dv(SCREEN_STATUS, ["B%d:B%d" % (FIRST_ROW, last_data)])
    dv(CHANGE, ["C%d:C%d" % (FIRST_ROW, last_data)])
    dv(STATE + (NA,), ["%s%d:%s%d" % (pc[p][5], FIRST_ROW, pc[p][5], last_data) for p in procs])
    area = "A%d:%s%d" % (FIRST_ROW, LC, last_data)

    def rule(expr, fill=None, font=None):
        d = DifferentialStyle(fill=PatternFill(fill_type="solid", start_color="FF" + fill, end_color="FF" + fill) if fill else None,
                              font=Font(color="FF" + font) if font else None)
        r = FormulaRule(formula=[expr], stopIfTrue=False)
        r.dxf = d
        return r
    ws.conditional_formatting.add(area, rule('$C%d="삭제"' % FIRST_ROW, fill="FF0000", font="FFFFFF"))
    ws.conditional_formatting.add(area, rule('$C%d="추가"' % FIRST_ROW, fill="CCFF99"))
    ws.conditional_formatting.add(area, rule('$C%d="메뉴명변경"' % FIRST_ROW, fill="FFFF00"))
    ws.conditional_formatting.add(area, rule('$C%d="이동"' % FIRST_ROW, fill="FFF2CC"))
    brange = "B%d:B%d" % (FIRST_ROW, last_data)
    ws.conditional_formatting.add(brange, rule('$B%d="개선"' % FIRST_ROW, font="0070C0"))
    ws.conditional_formatting.add(brange, rule('$B%d="신규"' % FIRST_ROW, font="FF0000"))
    ws.auto_filter.ref = "A%d:%s%d" % (FILTER_ROW, LC, last_data)
    ws.freeze_panes = "E%d" % FIRST_ROW
    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = 8                                # A3
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_title_rows = "%d:%d" % (HEAD_TOP, FILTER_ROW)
    return {"title": ws.title, "total": total_row, "cols": pc, "procs": procs, "unit": unit}


def write_summary(ws, st, data, infos):
    proj = data.get("project") or {}
    top = list(data.get("processes") or PROCESSES_DEFAULT)
    last_col = 7 + 2 * len(top)
    ws.sheet_view.zoomScale = 90
    ws.sheet_view.showGridLines = False
    for letter, w in (("A", 2.3), ("B", 2.3), ("C", 7.7), ("D", 23.5), ("E", 9.2)):
        ws.column_dimensions[letter].width = w
    for c in range(6, last_col + 1):
        ws.column_dimensions[col_letter(c)].width = 10.7
    for r, h in ((2, 18), (3, 30), (4, 17), (5, 18), (6, 20), (7, 21), (8, 20), (9, 30)):
        ws.row_dimensions[r].height = h
    for r in (2, 3):
        for c in range(3, last_col + 1):
            put(ws, st, r, c, None, size=9, color="FFFFFF", fill="000000", h="left")
    put(ws, st, 2, 3, "%s%s" % (proj.get("name", ""), TITLE_TAIL), size=12, bold=True, color="FFFFFF", fill="000000", h="left")
    put(ws, st, 3, 3, "01. 단위진척", size=12, bold=True, color="FFFFFF", fill="000000", h="left")
    thin = st.border("thin", "thin", "thin", "thin")
    put(ws, st, 5, 3, "업데이트", size=9, border=thin)
    base = parse_date(proj.get("base_date"))
    put(ws, st, 5, 4, base if base else "=TODAY()", size=12, color="FF0000", fmt="yyyy-mm-dd", border=thin)
    put(ws, st, 7, 3, "■ 단위별 진척율", size=14, bold=True, h="left")

    med = "medium"
    for c, text in ((3, "코드명"), (4, "구분"), (5, "page")):
        put(ws, st, 8, c, text, size=10, bold=True, color="FFFFFF", fill=C_HEAD2, wrap=True, border=st.border(med if c == 3 else "thin", "thin", med, "thin"))
        put(ws, st, 9, c, None, size=10, bold=True, color="FFFFFF", fill=C_HEAD2, border=st.border(med if c == 3 else "thin", "thin", "thin", "thin"))
        ws.merge_cells(start_row=8, start_column=c, end_row=9, end_column=c)
    put(ws, st, 8, 6, "전체", size=10, bold=True, color="FFFFFF", fill=C_HEAD2, border=st.border("thin", None, med, "thin"))
    put(ws, st, 8, 7, None, size=10, bold=True, color="FFFFFF", fill=C_HEAD2, border=st.border(None, "thin", med, "thin"))
    ws.merge_cells(start_row=8, start_column=6, end_row=8, end_column=7)
    put(ws, st, 9, 6, "예정 진척률", size=10, bold=True, color="FFFFFF", fill=C_HEAD2, wrap=True, border=thin)
    put(ws, st, 9, 7, "진척률", size=10, bold=True, color="FFFFFF", fill=C_HEAD2, wrap=True, border=thin)
    for i, p in enumerate(top):
        c = 8 + 2 * i
        put(ws, st, 8, c, p, size=10, bold=True, color="FFFFFF", fill=C_HEAD2, wrap=True, border=st.border(med, None, med, med))
        put(ws, st, 8, c + 1, None, size=10, color="FFFFFF", fill=C_HEAD2, border=st.border(None, med, med, med))
        ws.merge_cells(start_row=8, start_column=c, end_row=8, end_column=c + 1)
        put(ws, st, 9, c, "예정\n진척율", size=10, color="FFFFFF", fill=C_SUB, wrap=True, border=st.border("thin", "thin", None, "thin"))
        put(ws, st, 9, c + 1, "진척률", size=10, color="FFFF00", fill=C_SUB, wrap=True, border=st.border("thin", med, None, "thin"))

    r = SUM_FIRST
    for info in infos:
        u, ref, tot = info["unit"], sheet_ref(info["title"]), info["total"]
        ws.row_dimensions[r].height = 33.75
        put(ws, st, r, 3, u.get("code"), size=10, bold=True, color="0D0D0D", fill="A6A6A6", border=st.border(med, "thin", "thin", "thin"))
        put(ws, st, r, 4, u.get("name"), size=10, bold=True, fill="A6A6A6", h="left", border=thin)
        put(ws, st, r, 5, "=%s!%s%d" % (ref, col_letter(COL_PAGE), tot), size=11, bold=True, fill="DBDBDB", fmt="#,##0_ ", border=thin)
        put(ws, st, r, 6, "=%s!L1" % ref, size=11, bold=True, fill="FFE699", fmt="0.0%", border=thin)
        put(ws, st, r, 7, "=%s!J1" % ref, size=11, bold=True, fill="FFE699", fmt="0.0%", border=thin)
        for i, p in enumerate(top):
            c = 8 + 2 * i
            if p in info["cols"]:
                v1 = "=%s!%s%d" % (ref, info["cols"][p][3], tot)
                v2 = "=%s!%s%d" % (ref, info["cols"][p][4], tot)
            else:
                v1 = v2 = NA
            put(ws, st, r, c, v1, size=11, bold=True, color="FFFFFF", fill=C_SUB, fmt="0.0%", border=thin)
            put(ws, st, r, c + 1, v2, size=11, bold=True, color="FFFFFF", fill="000000", fmt="0.0%", border=st.border("thin", med, "thin", "thin"))
        r += 1
    first, last = SUM_FIRST, r - 1
    ws.row_dimensions[r].height = 33.75
    put(ws, st, r, 3, None, size=10, bold=True, fill="FFFF00", border=st.border(med, "thin", "thin", med))
    put(ws, st, r, 4, GRAND, size=10, bold=True, fill="FFFF00", h="left", border=st.border("thin", "thin", "thin", med))
    put(ws, st, r, 5, "=SUM(E%d:E%d)" % (first, last), size=11, bold=True, fill="FFFF00", fmt="#,##0_ ", border=st.border("thin", "thin", "thin", med))
    for c in range(6, last_col + 1):
        L = col_letter(c)
        put(ws, st, r, c, avg(["%s%d:%s%d" % (L, first, L, last)]), size=11, bold=True, color="FF0000", fill="FFFF00", fmt="0.0%",
            border=st.border("thin", med if c == last_col else "thin", "thin", med))
    for i, line in enumerate(GUIDE):
        put(ws, st, r + 2 + i, 3, line, size=9, color="595959", h="left")
    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = 9                                # A4
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    return {"total": r, "first": first, "last": last}


def build_xlsx(data, path):
    need_openpyxl()
    from openpyxl import Workbook
    wb = Workbook()
    ws0 = wb.active
    ws0.title = SUMMARY
    st = Style()
    infos = []
    for i, u in enumerate(data.get("units") or []):
        ws = wb.create_sheet(sheet_title(u))
        infos.append(write_unit(ws, st, data, u, TAB_COLORS[i % len(TAB_COLORS)]))
    summary = write_summary(ws0, st, data, infos)
    proj = data.get("project") or {}
    wb.properties.creator = proj.get("author") or "PJT-SI-Lifecycle"
    wb.properties.lastModifiedBy = wb.properties.creator
    wb.properties.title = "%s WBS 상세(화면별 진척)" % proj.get("name", "")
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(p))
    return infos, summary


# ------------------------------------------------------------------ xlsx → 입력

def cell_text(v):
    if isinstance(v, datetime.datetime):
        return v.date().isoformat()
    if isinstance(v, datetime.date):
        return v.isoformat()
    if v is None:
        return ""
    if isinstance(v, float) and v == int(v):
        return str(int(v))
    return unicodedata.normalize("NFC", str(v)).strip()


def read_xlsx(path, keep=None):
    need_openpyxl()
    from openpyxl import load_workbook
    p = Path(path)
    if not p.is_file():
        raise ToolError("파일 없음: %s" % path)
    wb = load_workbook(str(p))
    if SUMMARY not in wb.sheetnames:
        raise ToolError("이 도구가 만든 파일 아님 — 시트 「%s」 없음" % SUMMARY)
    s0 = wb[SUMMARY]
    name = cell_text(s0["C2"].value)
    if name.endswith(TITLE_TAIL.strip()):
        name = name[:-len(TITLE_TAIL.strip())].rstrip()
    b = s0[BASE_CELL].value
    proj = {"name": name, "code": "", "author": "", "base_date": cell_text(b) if isinstance(b, (datetime.date, datetime.datetime)) else ""}
    if keep:
        old = (keep.get("project") or {})
        for k in ("code", "author"):
            proj[k] = old.get(k, "")
    units, top = [], []
    for ws in wb.worksheets:
        m = re.match(r"^([A-Z0-9]{1,3})\.(.+)$", ws.title)
        if not m or cell_text(ws.cell(row=HEAD_TOP, column=1).value) != "NO":
            continue
        procs, notes, c = [], {}, PROC_FIRST
        while cell_text(ws.cell(row=HEAD_SUB, column=c).value) == SUB_HEAD[0]:
            label = cell_text(ws.cell(row=HEAD_TOP, column=c).value)
            pname, _, note = label.partition(NOTE_SEP)
            procs.append(pname.strip())
            if note.strip():
                notes[pname.strip()] = note.strip()
            c += GROUP
        remark_col = c
        for q in procs:
            if q not in top:
                top.append(q)
        screens, pending = [], []
        r = FIRST_ROW
        while r <= ws.max_row:
            idv = cell_text(ws.cell(row=r, column=COL_ID).value)
            if idv == TOTAL:
                break
            if idv == SUBTOTAL:
                g = cell_text(ws.cell(row=r, column=COL_GROUPNAME).value)
                for s in pending:
                    if g != (s.get("1뎁스") or ""):
                        s["묶음"] = g
                screens.extend(pending)
                pending = []
                r += 1
                continue
            row = dict((key, cell_text(ws.cell(row=r, column=i).value)) for i, (key, _, _) in enumerate(IDENT, 1))
            if not any(v for k, v in row.items() if k != "no") and not any(
                    cell_text(ws.cell(row=r, column=x).value) for x in range(PROC_FIRST, remark_col + 1)):
                r += 1
                continue                                        # 빈 줄
            s = {"화면ID": row["화면ID"], "상태": row["상태"], "변경": row["변경"] or NA}
            for k in ("구분", "0뎁스", "1뎁스", "2뎁스", "탭", "프로세스 페이지", "팝업"):
                s[k] = row[k]
            pv = ws.cell(row=r, column=COL_PAGE).value
            s["page"] = pv if is_num(pv) else (int(row["page"]) if row["page"].isdigit() else 0)
            s["유형"], s["설명"] = row["유형"], row["설명"]
            s["비고"] = cell_text(ws.cell(row=r, column=remark_col).value)
            works = {}
            for i, q in enumerate(procs):
                raw = [ws.cell(row=r, column=PROC_FIRST + GROUP * i + k).value for k in range(GROUP)]
                txt = [cell_text(v) for v in raw]
                if txt[0] == NA and txt[1] == NA and txt[5] == NA:
                    works[q] = NA
                    continue
                w = {"시작일": txt[0], "예정완료일": txt[1], "최종완료일": txt[2], "상태": txt[5], "담당자": txt[6]}
                if is_num(raw[3]):
                    w["예정진척율"] = raw[3]
                if is_num(raw[4]):
                    w["진척율"] = raw[4]
                works[q] = w
            s["작업"] = works
            pending.append(s)
            r += 1
        screens.extend(pending)
        u = {"code": m.group(1), "name": m.group(2), "screens": screens}
        if notes:
            u["notes"] = notes
        u["_procs"] = procs
        units.append(u)
    if not units:
        raise ToolError("단위 시트 없음 — 시트 이름 「A.{단위명}」 꼴과 4행 머리(NO)를 확인")
    for u in units:
        procs = u.pop("_procs")
        if procs != top:
            u["processes"] = procs
    return {"project": proj, "processes": top, "units": units}


# ------------------------------------------------------------------ 화면 목록 → 입력

def from_screens(listing, project=None, processes=None):
    screens = listing.get("screens") if isinstance(listing, dict) else listing
    if not isinstance(screens, list) or not screens:
        raise ToolError("화면 목록에 screens 없음 — D-2 화면코드의 screen-list.json 인지 확인")
    procs = list(processes or PROCESSES_DEFAULT)
    order, bucket = [], {}
    for s in screens:
        ids = s.get("ids") if isinstance(s.get("ids"), dict) and s.get("ids") else {"": s.get("id", "")}
        for dev, sid in ids.items():
            key = (s.get("channel") or "", dev or "")
            if key not in bucket:
                bucket[key] = []
                order.append(key)
            path = [str(x) for x in (s.get("path") or [s.get("name", "")])]
            typ = s.get("type") or "Page"
            row = {"화면ID": sid or "", "상태": "신규", "변경": NA, "구분": "", "0뎁스": "", "1뎁스": "", "2뎁스": "", "탭": "",
                   "프로세스 페이지": "", "팝업": "", "page": 1, "유형": typ, "설명": "", "비고": ""}
            base = path
            if typ in POPUP_TYPES and len(path) > 1:
                row["팝업"], base = path[-1], path[:-1]
            elif typ == "Tab" and len(path) > 1:
                row["탭"], base = path[-1], path[:-1]
            if base:
                row["1뎁스"] = base[0]
            if len(base) > 1:
                row["2뎁스"] = base[1]
            if len(base) > 2:
                row["프로세스 페이지"] = " > ".join(base[2:])
            row["작업"] = dict((p, {"시작일": "", "예정완료일": "", "최종완료일": "", "상태": "예정", "담당자": ""}) for p in procs)
            bucket[key].append(row)
    if len(order) > 26:
        raise ToolError("단위가 26개를 넘음 — 화면 목록의 channel · ids 구성을 확인")
    units = []
    for i, (biz, dev) in enumerate(order):
        b, d = BIZ_LABEL.get(biz, biz), DEVICE_LABEL.get(dev.upper(), dev)
        name = "%s(%s)" % (b, d) if b and d else (b or d or "화면")
        units.append({"code": chr(65 + i), "name": name, "screens": bucket[(biz, dev)]})
    proj = {"name": "", "code": "", "author": "", "base_date": ""}
    proj.update(dict((k, v) for k, v in (project or {}).items() if k in proj and not blank(v)))
    return {"_안내": list(INPUT_GUIDE), "project": proj, "processes": procs, "units": units}


# ------------------------------------------------------------------ 명령

def pct(v):
    return "-" if v is None else "%.1f%%" % rnd(v * 100, 1)


def cmd_init(a):
    out = Path(a.output)
    if out.exists() and not a.force:
        raise ToolError("이미 있는 파일 — 덮어쓰려면 --force: %s" % out)
    project = {}
    if a.wbs:
        w = read_json(a.wbs)
        w = w.get("wbs") if isinstance(w.get("wbs"), dict) else w
        project = dict((w.get("project") or {}))
    for k, v in (("name", a.name), ("code", a.code), ("author", a.author), ("base_date", a.base_date)):
        if v:
            project[k] = v
    procs = [x.strip() for x in a.processes.split(",") if x.strip()] if a.processes else None
    data = from_screens(read_json(a.screens), project, procs)
    write_json(out, data)
    print("입력 생성: %s" % out)
    for u in data["units"]:
        print("  %s — 화면 %d" % (sheet_title(u), len(u["screens"])))
    print("공정: %s" % " · ".join(data["processes"]))
    if blank(data["project"]["name"]):
        print("[주의] project.name 빈 칸 — 프로젝트명 기입 뒤 build")
    print("일정 · 담당자는 빈 칸 — 받은 값만 기입")
    return 0


def cmd_check(a):
    issues = check(read_json(a.input))
    if issues:
        for i in issues:
            print(i)
        print("지적 %d건" % len(issues))
        return 1
    print("점검 통과")
    return 0


def cmd_build(a):
    data = read_json(a.input)
    issues = check(data)
    if issues:
        for i in issues:
            print(i)
        if not a.force:
            print("지적 %d건 — 고친 뒤 다시 실행(무시하려면 --force)" % len(issues))
            return 1
        print("[주의] 지적 %d건 무시(--force)" % len(issues))
    infos, _ = build_xlsx(data, a.xlsx)
    base = parse_date((data.get("project") or {}).get("base_date"))
    print("저장: %s" % a.xlsx)
    print("기준일: %s" % (base.isoformat() if base else "여는 날(=TODAY()) — 아래 수치는 오늘 기준"))
    for c in calc(data):
        print("  %s.%s — Page %s · 예정 %s · 실적 %s (%s)" % (
            c["code"], c["name"], c["page"], pct(c["plan"]), pct(c["actual"]),
            " · ".join("%s %s/%s" % (p, pct(v[0]), pct(v[1])) for p, v in c["proc"].items())))
    bl = blanks(data)
    if bl:
        print("비워 둔 칸:")
        for line in bl:
            print("  " + line)
    print("구글 스프레드시트: 드라이브에 올려 Google 스프레드시트로 연 뒤 「파일 > Google Sheets로 저장」")
    return 0


def cmd_read(a):
    keep = read_json(a.keep) if a.keep else None
    data = read_xlsx(a.xlsx, keep)
    if a.output:
        write_json(a.output, data)
        print("저장: %s (단위 %d · 화면 %d)" % (a.output, len(data["units"]), sum(len(u["screens"]) for u in data["units"])))
    else:
        sys.stdout.write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    return 0


def selftest_data():
    def w(s, d, f, st, o):
        return {"시작일": s, "예정완료일": d, "최종완료일": f, "상태": st, "담당자": o}
    return {
        "project": {"name": "시험 프로젝트", "code": "TST", "author": "시험", "base_date": "2026-12-15"},
        "processes": ["기획", "디자인", "퍼블리싱", "개발"],
        "units": [
            {"code": "A", "name": "사용자(PC)", "notes": {"기획": "~12/18"}, "screens": [
                {"화면ID": "FO-PW-MA-00001", "상태": "신규", "변경": "-", "1뎁스": "메인", "page": 1, "유형": "Page", "작업": {
                    "기획": w("2026-12-01", "2026-12-10", "2026-12-10", "완료", "가"),
                    "디자인": w("2026-12-11", "2026-12-18", "", "진행중", "나"),
                    "퍼블리싱": w("2026-12-21", "2026-12-24", "", "예정", "다"),
                    "개발": w("", "2026-12-20", "", "예정", "")}},
                {"화면ID": "FO-PW-PD-00001", "상태": "개선", "변경": "추가", "1뎁스": "상품", "2뎁스": "상품 목록", "page": 1, "유형": "Page", "작업": {
                    "기획": w("2026-12-01", "2026-12-12", "", "고객검토", "가"),
                    "디자인": w("2026-12-14", "2026-12-18", "", "예정", "나"),
                    "퍼블리싱": w("", "", "", "예정", ""),
                    "개발": "-"}},
                {"화면ID": "FO-PW-PD-00001P1", "상태": "신규", "변경": "-", "1뎁스": "상품", "2뎁스": "상품 목록", "팝업": "필터", "page": 1,
                 "유형": "Popup", "비고": "시험", "작업": {
                    "기획": w("2026-12-01", "2026-12-12", "2026-12-11", "완료", "가"),
                    "디자인": "-", "퍼블리싱": w("2026-12-21", "2026-12-24", "", "예정", "다"),
                    "개발": w("2026-12-28", "2027-01-08", "", "예정", "라")}}]},
            {"code": "B", "name": "관리자(PC)", "processes": ["기획", "퍼블리싱", "개발"], "screens": [
                {"화면ID": "BO-PW-PD-00001", "상태": "신규", "변경": "-", "1뎁스": "상품 관리", "page": 1, "유형": "Page", "작업": {
                    "기획": w("2026-12-07", "2026-12-16", "", "내부검수", "가"),
                    "퍼블리싱": w("2026-12-17", "2026-12-23", "", "예정", "다"),
                    "개발": w("2026-12-24", "2027-01-06", "", "예정", "라")}}]},
        ],
    }


def cmd_selftest(a):
    need_openpyxl()
    from openpyxl import load_workbook
    results = []

    def ok(name, cond, detail=""):
        results.append((name, bool(cond), detail))
    data = selftest_data()
    ok("점검 통과(정상 입력)", check(data) == [], str(check(data)))
    bad = json.loads(json.dumps(data))
    bad["units"][0]["screens"][1]["화면ID"] = "FO-PW-MA-00001"
    bad["units"][0]["screens"][0]["작업"]["기획"]["시작일"] = "2026/12/01"
    bad["units"][0]["screens"][0]["작업"]["디자인"]["상태"] = "검토"
    bad["units"][1]["processes"] = ["기획", "스크립트"]
    got = check(bad)
    ok("점검 지적(화면ID 중복 · 날짜 · 상태 · 없는 공정)", len(got) >= 4 and any("중복" in x for x in got) and any("날짜" in x for x in got)
       and any("상태" in x for x in got) and any("processes" in x for x in got), str(got))
    c = calc(data)
    a0 = c[0]
    ok("계산 — 실적(상태 환산 · 해당 없음 제외)", abs(a0["proc"]["기획"][1] - (1 + 0.7 + 1) / 3) < 1e-9 and abs(a0["proc"]["디자인"][1] - 0.25) < 1e-9
       and abs(a0["proc"]["개발"][1] - 0) < 1e-9, str(a0["proc"]))
    # 기준일 12/15(화): 디자인 12/11 ~ 12/18 = 평일 6일 가운데 3일 → 0.5 · 12/14 ~ 12/18 = 5일 가운데 2일 → 0.4
    ok("계산 — 예정(평일 비례)", abs(a0["proc"]["디자인"][0] - (0.5 + 0.4) / 2) < 1e-9, str(a0["proc"]["디자인"]))
    ok("계산 — 엑셀 ROUND 와 같은 반올림", rnd(0.625, 2) == 0.63 and rnd(0.875, 2) == 0.88 and rnd(2 / 7.0, 2) == 0.29 and rnd(0.45, 1) == 0.5)
    # 개발: 시작일 없음 · 완료 12/20 → 5일 전 = 0.5 / 12/28 시작 → 0
    ok("계산 — 예정(시작일 없음 = 완료 10일 전부터)", abs(a0["proc"]["개발"][0] - (0.5 + 0) / 2) < 1e-9, str(a0["proc"]["개발"]))
    ok("계산 — 예정 완료일 빈 칸은 평균 제외", abs(a0["proc"]["퍼블리싱"][0] - 0) < 1e-9 and a0["page"] == 3)
    with tempfile.TemporaryDirectory() as td:
        x = Path(td) / "t.xlsx"
        infos, summary = build_xlsx(data, x)
        wb = load_workbook(str(x))
        ok("시트 구성", wb.sheetnames == [SUMMARY, "A.사용자(PC)", "B.관리자(PC)"], str(wb.sheetnames))
        ws = wb["A.사용자(PC)"]
        heads = [ws.cell(row=HEAD_SUB, column=PROC_FIRST + k).value for k in range(GROUP)]
        ok("머리 — 공정 7칸", heads == list(SUB_HEAD) and ws.cell(row=HEAD_TOP, column=PROC_FIRST).value == "기획  ~12/18"
           and ws.cell(row=HEAD_TOP, column=PROC_FIRST + GROUP).value == "디자인", str(heads))
        ok("머리 — 앞쪽 열", ws["A4"].value == "NO" and ws["D4"].value == "화면ID" and ws["G4"].value == "경로" and ws["G5"].value == "1뎁스"
           and ws["K5"].value == "팝업" and ws["L4"].value == "Page" and ws["N4"].value == "Description")
        tot = infos[0]["total"]
        ok("소계 · 합계 행", ws["D8"].value == SUBTOTAL and ws["G8"].value == "메인" and ws["D11"].value == SUBTOTAL and tot == 12
           and ws["D12"].value == TOTAL and ws["L12"].value == "=SUM(L8,L11)", "total=%s" % tot)
        ok("수식 — 진척율 · 예정 진척율 · 합계", str(ws["S7"].value).startswith('=IF(T7=""') and "NETWORKDAYS(O7,$C$2)" in str(ws["R7"].value)
           and ws["S12"].value == '=IFERROR(AVERAGE(S7:S7,S9:S10),"-")' and ws["U4"].value == "=S12", str(ws["S12"].value))
        ok("해당 없는 공정 = 「-」 일곱 칸", [ws.cell(row=9, column=PROC_FIRST + 3 * GROUP + k).value for k in range(GROUP)] == [NA] * GROUP)
        ok("필터 · 틀 고정 · 세로 병합 없는 필터 범위", ws.auto_filter.ref == "A6:AQ11" and ws.freeze_panes == "E7"
           and not [m for m in ws.merged_cells.ranges if m.max_row >= FILTER_ROW and m.min_row != m.max_row], ws.auto_filter.ref)
        ok("목록 3종 · 조건부 서식 6종", len(ws.data_validations.dataValidation) == 3
           and sum(len(v) for v in ws.conditional_formatting._cf_rules.values()) == 6)
        s0 = wb[SUMMARY]
        ok("단위진척 — 참조 · 총합", s0["E10"].value == "='A.사용자(PC)'!L12" and s0["G10"].value == "='A.사용자(PC)'!J1"
           and s0["H10"].value == "='A.사용자(PC)'!R12" and s0["J11"].value == NA and s0["L11"].value == "='B.관리자(PC)'!Y9"
           and s0["D12"].value == GRAND and s0["E12"].value == "=SUM(E10:E11)", "%s %s" % (s0["L11"].value, s0["E12"].value))
        ok("단위진척 — 기준일 한 칸", s0[BASE_CELL].value is not None and ws["C2"].value == "='01.단위진척'!$D$5", str(ws["C2"].value))
        back = read_xlsx(x, keep=data)
        strip = lambda d: json.loads(json.dumps(d))

        def norm(d):
            d = strip(d)
            d.pop("_안내", None)
            for u in d["units"]:
                for s in u["screens"]:
                    for k in ("구분", "0뎁스", "1뎁스", "2뎁스", "탭", "프로세스 페이지", "팝업", "설명", "비고", "유형", "상태"):
                        s.setdefault(k, "")
                    s.setdefault("변경", NA)
                    s.setdefault("page", 1)
            return d
        ok("되읽기 — 입력과 같은 내용", norm(back) == norm(data), "")
    listing = {"screens": [
        {"id": "FO-PW-MA-00001", "name": "메인", "type": "Page", "channel": "FO", "path": ["메인"], "ids": {"PW": "FO-PW-MA-00001", "MW": "FO-MW-MA-00001"}},
        {"id": "FO-PW-MY-00001P1", "name": "취소 확인", "type": "Popup", "channel": "FO", "path": ["마이", "주문 조회", "취소 확인"], "ids": {"PW": "FO-PW-MY-00001P1"}},
        {"id": "BO-PW-OR-00001", "name": "주문 관리", "type": "Page", "channel": "BO", "path": ["주문 관리"], "ids": {"PW": "BO-PW-OR-00001"}}]}
    made = from_screens(listing, {"name": "시험", "code": "TST"})
    ok("화면 목록 → 입력(단위 = 업무 구분 x 채널)", [sheet_title(u) for u in made["units"]] == ["A.사용자(PC)", "B.사용자(MW)", "C.관리자(PC)"]
       and made["units"][0]["screens"][1]["팝업"] == "취소 확인" and made["units"][0]["screens"][1]["2뎁스"] == "주문 조회"
       and made["units"][1]["screens"][0]["화면ID"] == "FO-MW-MA-00001" and check(made) == [], str([sheet_title(u) for u in made["units"]]))
    fail = [r for r in results if not r[1]]
    for name, good, detail in results:
        print("[%s] %s%s" % ("통과" if good else "실패", name, "" if good or not detail else " — " + detail))
    print("자체 점검 %d항목 · 통과 %d · 실패 %d" % (len(results), len(results) - len(fail), len(fail)))
    return 1 if fail else 0


class _Help(argparse.RawDescriptionHelpFormatter):
    def _format_usage(self, usage, actions, groups, prefix):
        return super(_Help, self)._format_usage(usage, actions, groups, "사용법: ")


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        sys.stderr.write("인자 오류: %s\n" % message)
        sys.exit(2)


def _ko(p):
    p._positionals.title, p._optionals.title = "인자", "선택 인자"
    p.add_argument("-h", "--help", action="help", help="도움말 표시 후 종료")
    return p


def build_parser():
    epilog = ("예시:\n"
              "  python scripts/wbs_detail.py init  --screens screen-list.json --wbs wbs.json -o wbs-detail.json\n"
              "  python scripts/wbs_detail.py check wbs-detail.json\n"
              "  python scripts/wbs_detail.py build wbs-detail.json --xlsx TCM-PM-WBS_상세-v0.1-20261215.xlsx\n"
              "  python scripts/wbs_detail.py read  TCM-PM-WBS_상세-v0.1-20261215.xlsx -o wbs-detail.json --keep wbs-detail.json\n\n"
              "종료 코드: 0 정상 · 1 점검 지적 · 2 잘못된 입력 · 실행 오류")
    p = _ko(_Parser(prog="wbs_detail.py", description="H-4 WBS 상세판(화면별 진척) — 화면코드 기준 공정별 · 담당자별 진척 체크표(구글 시트 호환 xlsx)",
                    epilog=epilog, formatter_class=_Help, add_help=False))
    sub = p.add_subparsers(dest="cmd", title="명령", parser_class=_Parser)
    q = _ko(sub.add_parser("init", help="화면 목록(D-2) → 입력 JSON", formatter_class=_Help, add_help=False))
    q.add_argument("--screens", required=True, metavar="화면목록.json", help="D-2 화면코드의 화면 목록(screen-list.json)")
    q.add_argument("--wbs", metavar="wbs.json", help="H-4 WBS 입력 — 프로젝트명 · 코드 · 작성자 · 기준일을 가져온다")
    q.add_argument("--name", help="프로젝트명")
    q.add_argument("--code", help="프로젝트 코드")
    q.add_argument("--author", help="작성자")
    q.add_argument("--base-date", dest="base_date", metavar="YYYY-MM-DD", help="기준일(생략 시 여는 날)")
    q.add_argument("--processes", metavar="기획,디자인,...", help="공정 목록(쉼표 구분 · 기본 기획,디자인,퍼블리싱,개발)")
    q.add_argument("-o", "--output", required=True, metavar="결과.json", help="입력 JSON 저장 경로")
    q.add_argument("--force", action="store_true", help="이미 있는 파일 덮어쓰기")
    q = _ko(sub.add_parser("check", help="입력 점검 — 지적 시 종료 코드 1", formatter_class=_Help, add_help=False))
    q.add_argument("input", metavar="입력.json")
    q = _ko(sub.add_parser("build", help="xlsx 생성", formatter_class=_Help, add_help=False))
    q.add_argument("input", metavar="입력.json")
    q.add_argument("--xlsx", required=True, metavar="경로", help="구글 시트 호환 xlsx 출력 경로")
    q.add_argument("--force", action="store_true", help="점검 지적 무시 후 생성")
    q = _ko(sub.add_parser("read", help="xlsx → 입력 JSON 복원", formatter_class=_Help, add_help=False))
    q.add_argument("xlsx", metavar="파일.xlsx")
    q.add_argument("-o", "--output", metavar="결과.json", help="결과 JSON 경로(생략 시 표준 출력)")
    q.add_argument("--keep", metavar="기존입력.json", help="project.code · author 를 가져올 기존 입력")
    _ko(sub.add_parser("selftest", help="자체 점검", formatter_class=_Help, add_help=False))
    return p


def main(argv=None):
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    p = build_parser()
    a = p.parse_args(argv)
    if not a.cmd:
        p.print_help()
        return 2
    try:
        return {"init": cmd_init, "check": cmd_check, "build": cmd_build, "read": cmd_read, "selftest": cmd_selftest}[a.cmd](a)
    except ToolError as e:
        sys.stderr.write("오류: %s\n" % e)
        return 2


if __name__ == "__main__":
    sys.exit(main())
