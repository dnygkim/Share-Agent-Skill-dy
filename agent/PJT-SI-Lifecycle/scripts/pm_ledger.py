#!/usr/bin/env python3
"""H-4 WBS · H-5 통합관리대장 도구 — 구글 시트 호환 xlsx 생성 · xlsx → 입력 JSON · 입력 점검.

사용법 (리포 루트 기준 · macOS 는 python3):
    python scripts/pm_ledger.py wbs    입력.json [--xlsx 경로] [--html 경로] [--pin-holidays] [--force]
    python scripts/pm_ledger.py ledger 입력.json [--xlsx 경로] [--html 경로] [--pin-holidays] [--force]
    python scripts/pm_ledger.py read   파일.xlsx [-o 결과.json]
    python scripts/pm_ledger.py check  입력.json

wbs     WBS 입력(JSON)으로 WBS 를 만든다. xlsx 는 스킬 사본(.claude/skills/wbs-generator)이 만들고 이 도구가 구글 시트 호환 후처리를 한다.
ledger  통합관리대장(WBS · 이슈 관리 대장 · 인력 현황)을 한 파일로 만든다. WBS 워크북에 시트 두 장을 더하고 요약 · 사용안내를 늘리고 표지에 문서 이름을 적는다.
read    이 도구가 만든 xlsx(구글 시트에서 고친 뒤 xlsx 로 내려받은 것 포함)를 입력 JSON 으로 되돌린다.
check   입력을 점검한다(WBS 인지 통합관리대장인지는 키로 판별). 지적은 「위치 — 내용」 한 줄씩.

--xlsx 는 구글 드라이브에 올려 구글 스프레드시트로 변환해 쓰는 엑셀 파일, --html 은 scripts/pm_ledger_html.py 가 만드는 문서형 HTML 이다.
둘 가운데 하나는 반드시 준다(--pin-holidays 만 주면 공휴일 고정만 한다). 생성 전에 check 와 같은 점검을 돌리고 지적이 있으면 멈춘다(--force 로 무시).
--force 로 넘어온 영향도 · 긴급도 · 우선순위의 옛 값 이름은 새 값 이름으로 바꿔 적는다(입력 파일은 그대로) — 산출물에 옛 값 이름을 남기지 않는다.

공휴일 = 입력에 holidays 목록이 있으면 그 값(고정값 · 빈 목록이면 0일), 없으면 holidays 패키지로 계산한 기간 안 대한민국 공휴일.
  · --pin-holidays 는 계산값을 입력 파일의 holidays 로 적어 넣는다 — 패키지 판이 달라도 같은 산출물이 나온다. 이미 있으면 그 값을 그대로 쓴다.
  · 제헌절(7/17)은 2026년부터 공휴일로 센다(2025년까지는 스킬 규칙대로 뺀다 · 근거는 kr_holiday_pairs 의 주석).
구글 시트 호환 후처리(스킬이 채운 값 · 수식 · 서식은 아래에 적은 것만 바꾼다)
  · 조건부 서식 수식의 다른 시트 직접 참조(공휴일!$A:$A)를 INDIRECT("공휴일!$A:$A") 로 감싼다 — 엑셀에서도 그대로 동작한다.
  · 템플릿에 남은 겹친 열 정의 · 참조가 끊긴 이름(#REF!) · 두 시트에 걸린 선택 표시 · 마지막 저장자 이름(문서 속성)을 정리한다.
  · 상위(L1 · L2) 행의 상태 칸을 하위 행 상태로 판정하는 수식으로 바꾼다(status_formula) — 입력에 상위 상태를 적었으면 그 값을 고정값으로 둔다.
    요약 시트의 전체 상태도 단계(L1) 상태로 같은 판정을 하고, 사용안내 끝에 판정 규칙 한 줄을 더한다.
  · 입력에 history(개정 이력 · 최신이 맨 위)가 있으면 시트 「개정이력」에 오래된 것부터 적는다(set_history) — 없으면 스킬의 「최초 작성」 한 줄 그대로.
read 가 되돌리지 못하는 값: project.code · service · base_date 와 HTML 판 선택 키(headlines) — xlsx 에 적는 자리가 없다.
history 는 시트 「개정이력」에서 되읽는다(read_history) — 시트에 구분 열이 없어 구분은 추정한다(맨 처음 줄 = 최초작성 · 「승인」으로 시작하는 줄 = 승인 · 그 밖 = 수정).
상위 행의 날짜 · 진척율 · 수식인 상태는 계산값이라 버리고, 고정값으로 적힌 상위 행의 상태만 남긴다(상위 상태 수식이 하나도 없는 옛 판 파일은 스킬 추정값과 다를 때만).
영향도 · 긴급도 · 우선순위의 옛 값 이름(높음 · 중간 · 낮음)은 새 값(상 · 중 · 하)으로 바꿔 읽는다. HTML 모듈이 쓰도록 load_input(path) 를 공개한다(통합 입력의 wbs 를 항상 dict 로 맞춤).
종료 코드: 0 정상 · 1 점검 지적 · 2 잘못된 입력 · 실행 오류.
의존: openpyxl · holidays(없으면 경고 뒤 공휴일 없이 진행). 파일 쓰기는 open(..., newline="\n") 만 쓴다. Python 3.9 호환.
"""
import argparse
import copy
import datetime
import json
import os
import re
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = ROOT / ".claude" / "skills" / "wbs-generator"
SKILL_SCRIPT = SKILL_DIR / "scripts" / "build_wbs.py"
SKILL_TEMPLATE = SKILL_DIR / "template" / "WBS_template.xlsx"

# 스킬의 한계와 허용 값
L1_FIXED = ("프로젝트 관리", "기획", "디자인", "퍼블리싱", "개발", "테스트", "오픈", "안정화")
MAX_TASKS = 60
MAX_DAYS = 370
MAX_HOLIDAYS = 79                       # 스킬 수식의 공휴일 범위(공휴일!$A$2:$A$80)
WBS_STATUS = ("대기", "진행중", "고객검토", "수정반영", "완료", "보류")
OPTIONAL_COLUMNS = ("필요자료", "마감기한", "수행사")
ISSUE_KIND = ("이슈", "리스크", "업무", "인프라")
ISSUE_PART = ("기획", "디자인", "퍼블리싱", "개발", "사업관리")
LEVEL3 = ("상", "중", "하")
PRIORITY = ("긴급", "상", "중", "하")
LEGACY_LEVEL = {"높음": "상", "중간": "중", "낮음": "하"}   # 옛 값 이름 → 새 값 이름 — read · --force 생성은 바꿔 적고 check 는 새 값을 알려 준다
ISSUE_STATUS = ("대기", "검토중", "진행중", "보류", "완료")
GRADE = ("특급", "고급", "중급", "초급")

# 시트 자리
WBS_SHEET, COVER_SHEET, SUMMARY_SHEET, GUIDE_SHEET, HOLIDAY_SHEET = "WBS", "표지", "요약", "사용안내", "공휴일"
ISSUE_SHEET, PEOPLE_SHEET = "이슈 관리 대장", "인력 현황"
HISTORY_SHEET, HISTORY_FIRST_ROW = "개정이력", 4      # 3행 = 머리(버전 · 날짜 · 작성자 · 변경 내용) · 4행부터 자료
SKILL_FIRST_NOTE = "최초 작성"           # 스킬이 개정이력 시트에 적는 한 줄 — 이 한 줄뿐이면 입력에 history 가 없던 파일
SHEET_ORDER = (COVER_SHEET, GUIDE_SHEET, HISTORY_SHEET, SUMMARY_SHEET, WBS_SHEET, ISSUE_SHEET, PEOPLE_SHEET, HOLIDAY_SHEET)
WBS_FIRST_ROW, WBS_LAST_ROW = 7, 66
ISSUE_FIRST_ROW, ISSUE_ROWS = 4, 200     # 4 ~ 203행
PEOPLE_FIRST_ROW, PEOPLE_ROWS = 5, 40    # 5 ~ 44행 · 그 아래가 합계 행
ISSUE_HEAD = ("No", "구분", "파트", "제목/항목", "상세 내용", "요청자 소속", "요청자 업무", "요청자 이름", "요청일", "완료 희망일", "완료일",
              "담당 소속", "담당 업무", "담당 이름", "영향도", "긴급도", "우선순위", "지연여부", "상태", "대응·조치 계획", "비고")
ISSUE_WIDTH = (10, 8, 9, 28, 40, 10, 8, 9, 11, 11, 11, 10, 8, 9, 8, 8, 9, 9, 9, 36, 20)
ISSUE_LEFT = (4, 5, 20, 21)              # 왼쪽 맞춤 열(제목 · 상세 · 대응 · 비고)
ISSUE_DATE = (9, 10, 11)
PEOPLE_HEAD = ("No", "소속", "구분", "역할", "등급", "이름", "투입일", "철수일")
PEOPLE_WIDTH = (5, 12, 10, 22, 7, 9, 11, 11)
FONT = "Malgun Gothic"
C_LINE = "FFD1D5DB"
DATE_FMT = "yyyy-mm-dd"
STATUS_COL = 20                          # WBS 시트 T 열(상태)
COVER_TITLE_CELL = "B4"                  # 표지의 빈 병합 칸(B4:G4 · 프로젝트명 위 13pt 굵은 글자) — 통합관리대장의 문서 이름 자리
LEDGER_TITLE = "통합관리대장"
CONSTITUTION_DAY_FROM = 2026             # 제헌절(7/17)을 다시 공휴일로 세는 첫 해 — 근거는 kr_holiday_pairs 의 주석
AUTO_MARK = "_holidays_auto"             # 이번 실행에서 패키지로 계산해 채운 공휴일이라는 표식(HTML 판의 출처 문구용 · 입력 파일에는 적지 않는다)
STATUS_GUIDE = ("· 상위(L1 · L2) 행의 상태 = 하위 행 상태 자동 판정(전부 완료 = 완료 / 전부 보류 = 보류 / 대기 · 보류뿐 = 대기 / 그 밖 = 진행중)"
                "   ← 목록에서 직접 고른 값은 수식 대신 고정")

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
MONTH_RE = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")


class ToolError(Exception):
    """한 줄 오류로 끝내는 입력 · 실행 오류(종료 코드 2)."""


# ------------------------------------------------------------------ 공통

def nfc(s):
    return unicodedata.normalize("NFC", str(s))


def nfc_deep(v):
    """입력 전체의 글자(키 · 값)를 NFC 로 맞춘다 — macOS 에서 풀어쓴 한글이 섞여도 목록 값 · 조건부 서식 비교가 어긋나지 않게."""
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
    """'YYYY-MM-DD' → date. 형식이 다르거나 달력에 없는 날짜면 None."""
    if isinstance(v, datetime.datetime):
        return v.date()
    if isinstance(v, datetime.date):
        return v
    if not isinstance(v, str) or not DATE_RE.match(v.strip()):
        return None
    try:
        return datetime.datetime.strptime(v.strip(), "%Y-%m-%d").date()
    except ValueError:
        return None


def write_text(path, text):
    """글자 파일 쓰기 — UTF-8 · 줄 끝 LF (Path.write_text 의 newline 인자는 Python 3.10 부터라 쓰지 않는다)."""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(str(p), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def resolve_path(p):
    """경로를 찾는다. 그대로 없으면 같은 폴더에서 이름을 NFC 로 맞춰 다시 찾는다(macOS 의 풀어쓴 한글 파일명 대응)."""
    p = Path(p)
    if p.exists():
        return p
    parent = p.parent
    if parent.is_dir():
        want = nfc(p.name)
        for c in parent.iterdir():
            if nfc(c.name) == want:
                return c
    return p


def need_openpyxl():
    try:
        import openpyxl
    except ImportError:
        raise ToolError("openpyxl 패키지 부재 — 설치: pip install openpyxl")
    return openpyxl


def warn(msg):
    print("[경고] %s" % msg, file=sys.stderr)


# ------------------------------------------------------------------ 입력

def read_json(path):
    p = resolve_path(path)
    if not p.is_file():
        raise ToolError("입력 파일 부재 — %s" % p)
    try:
        with open(str(p), "r", encoding="utf-8-sig") as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        raise ToolError("%s: JSON 오류 %d행 %d열 — %s" % (p.name, e.lineno, e.colno, e.msg))
    except UnicodeDecodeError:
        raise ToolError("%s: UTF-8 아닌 인코딩 — UTF-8 저장 필요" % p.name)
    except OSError as e:
        raise ToolError("%s: 읽기 실패 — %s" % (p.name, e.strerror or e))
    if not isinstance(data, dict):
        raise ToolError("%s: 최상위 객체({ }) 필요" % p.name)
    return nfc_deep(data)


def kind_of(data):
    """입력 종류 — wbs · issues · people · months 키가 하나라도 있으면 'ledger', tasks 가 있으면 'wbs', 둘 다 아니면 ''."""
    if any(k in data for k in ("wbs", "issues", "people", "months")):
        return "ledger"
    if "tasks" in data:
        return "wbs"
    return ""


def load_input(path):
    """입력 JSON 을 읽어 정규화한 dict 를 돌려준다(진입점이 쓴다 — HTML 판 pm_ledger_html.py 는 단독 실행 때 같은 규칙의 자체 읽기 함수를 쓴다).

    WBS 입력은 그대로 돌려준다. 통합관리대장 입력은 data["wbs"] 를 항상 WBS 입력 dict 로 맞춘다 —
    문자열이면 입력 파일이 있는 폴더 기준 상대 경로의 WBS 입력 파일을 읽어 넣고, project 가 없으면 바깥 project 를 넣는다.
    """
    p = resolve_path(path)
    data = read_json(p)
    if kind_of(data) != "ledger":
        return data
    w = data.get("wbs")
    if isinstance(w, str):
        if blank(w):
            raise ToolError("%s: wbs — 빈 경로" % p.name)
        wp = resolve_path(p.parent / w)
        if not wp.is_file():
            raise ToolError("%s: wbs 파일 부재 — %s" % (p.name, wp))
        w = read_json(wp)
    if isinstance(w, dict):
        w = dict(w)
        if not isinstance(w.get("project"), dict) or not w.get("project"):
            w["project"] = copy.deepcopy(data.get("project")) if isinstance(data.get("project"), dict) else {}
        data["wbs"] = w
    return data


def effective_wbs(data):
    """통합 입력에서 xlsx · 점검에 쓰는 WBS 입력 — 표지 · 기간은 바깥 project 를 쓴다."""
    w = data.get("wbs")
    w = dict(w) if isinstance(w, dict) else {}
    if isinstance(data.get("project"), dict) and data.get("project"):
        w["project"] = data["project"]
    return w


def month_list(data):
    """인력 현황의 월 열 목록('YYYY-MM'). months 가 없으면 project.start ~ end 의 달력 월 전체."""
    months = data.get("months")
    if isinstance(months, list) and months:
        return [str(m).strip() for m in months]
    proj = data.get("project") if isinstance(data.get("project"), dict) else {}
    s, e = parse_date(proj.get("start")), parse_date(proj.get("end"))
    if not s or not e or s > e:
        return []
    out, y, m = [], s.year, s.month
    while (y, m) <= (e.year, e.month):
        out.append("%04d-%02d" % (y, m))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def month_label(m):
    """'2026-12' → '26.12' (인력 현황 머리 칸)."""
    return "%s.%s" % (m[2:4], m[5:7])


def issue_numbers(issues):
    """이슈 번호 목록 — 입력의 no, 없으면 순서대로 ISSUE001 꼴(이미 쓴 번호는 건너뜀)."""
    used = set(nfc(it.get("no")) for it in issues if isinstance(it, dict) and not blank(it.get("no")))
    out = []
    for i, it in enumerate(issues):
        no = it.get("no") if isinstance(it, dict) else None
        if blank(no):
            n = i + 1
            while "ISSUE%03d" % n in used:
                n += 1
            no = "ISSUE%03d" % n
            used.add(no)
        out.append(str(no).strip())
    return out


def kr_holiday_pairs(kr, s, e):
    """holidays 패키지의 대한민국 공휴일(날짜 → 명칭) → 기간 안 [(date, 명칭)] (날짜순). HTML 판(pm_ledger_html._kr_holiday_pairs)과 같은 규칙이다.

    제헌절(7/17)은 2025년까지 스킬 규칙대로 빼고 2026년부터는 빼지 않는다. 패키지가 옛 판이라 2026년 이후 7/17 이 없으면 「제헌절」로 채운다
    (대체 휴일은 채우지 않는다 — 옛 판 환경에서는 --pin-holidays 로 적어 둔 고정값을 쓴다).
    """
    # 근거: 제헌절(7/17) 2026년부터 다시 공휴일 — 2026-01-29 「공휴일에 관한 법률」 개정 의결 · 2026-02-03 인사혁신처 발표
    found = {}
    for d in kr:
        name = str(kr[d])
        if d.year < CONSTITUTION_DAY_FROM and ("제헌절" in name or "Constitution Day" in name):
            continue
        found[d] = name
    for y in range(max(s.year, CONSTITUTION_DAY_FROM), e.year + 1):
        d = datetime.date(y, 7, 17)
        if d not in found:
            found[d] = "제헌절"
    return [(d, found[d]) for d in sorted(found) if s <= d <= e]


def _package_pairs(s, e):
    """holidays 패키지로 기간 안 공휴일을 계산한다 — ([(date, 명칭)], 실패 까닭). 까닭 = "" 정상 · "부재" · "호출 실패(오류 이름)"."""
    try:
        import holidays as _hol
    except ImportError:
        return [], "부재"
    years = list(range(s.year, e.year + 1))
    try:
        try:
            kr = _hol.SouthKorea(years=years, language="ko")
        except TypeError:                   # language 인자가 없는 옛 판
            kr = _hol.SouthKorea(years=years)
        return kr_holiday_pairs(kr, s, e), ""
    except Exception as e2:                 # 패키지 내부 오류 — 공휴일 없이 계속
        return [], "호출 실패(%s)" % type(e2).__name__


def _period(wbs, period_from=None):
    """WBS 입력의 프로젝트 기간 (시작일, 종료일) — period_from(바깥 project)을 주면 그 값. 읽을 수 없으면 (None, None)."""
    proj = period_from if period_from is not None else wbs.get("project")
    proj = proj if isinstance(proj, dict) else {}
    s, e = parse_date(proj.get("start")), parse_date(proj.get("end"))
    return (s, e) if s and e and s <= e else (None, None)


def holiday_pairs(wbs):
    """WBS 입력의 공휴일 — ([(date, 명칭)], 자동 계산 여부, 경고 문구).

    입력에 holidays 목록이 있으면 그 값(고정값 · 빈 목록이면 0일), 없으면 프로젝트 기간 안의 대한민국 공휴일(한글 명칭 · 규칙은 kr_holiday_pairs)이다.
    명칭 언어를 한글로 고정해 실행 환경(LANG)에 따라 결과가 달라지지 않게 한다. holidays 패키지가 없으면 빈 목록과 경고를 돌려준다.
    """
    given = wbs.get("holidays")
    if isinstance(given, list):
        pairs = []
        for h in given:
            if isinstance(h, (list, tuple)):
                d = parse_date(h[0]) if h else None
                name = str(h[1]) if len(h) > 1 and h[1] is not None else ""
            else:
                d, name = parse_date(h), ""
            if d:
                pairs.append((d, name))
        return pairs, False, ""
    s, e = _period(wbs)
    if not s:
        return [], True, ""
    pairs, why = _package_pairs(s, e)
    if why == "부재":
        return [], True, "holidays 패키지 부재 — 공휴일 0일로 진행(설치: pip install holidays)"
    if why:
        return [], True, "holidays 패키지 %s — 공휴일 0일로 진행" % why
    return pairs, True, ""


def fill_holidays(wbs, period_from=None):
    """입력에 holidays 가 없으면 자동 계산한 공휴일을 채워 넣는다 — xlsx 판과 HTML 판이 같은 공휴일을 쓰게 한다. (건수, 경고)."""
    src = dict(wbs)
    if period_from is not None:
        src["project"] = period_from
    pairs, auto, msg = holiday_pairs(src)
    if auto and pairs:
        wbs["holidays"] = [[d.isoformat(), name] for d, name in pairs]
        wbs[AUTO_MARK] = True               # 입력 고정값이 아니라 이번에 계산한 값 — HTML 판이 출처를 패키지 계산으로 적는다
    return len(pairs), msg


def holiday_drift(wbs, period_from=None):
    """입력에 고정한 공휴일이 지금 패키지 계산과 다르면 알림 문구(산출물은 입력값 그대로 — 점검 지적이 아니다). 같거나 견줄 수 없으면 ""."""
    if not isinstance(wbs.get("holidays"), list) or wbs.get(AUTO_MARK):
        return ""
    s, e = _period(wbs, period_from)
    if not s:
        return ""
    auto, why = _package_pairs(s, e)
    if why:
        return ""
    mine = set(d for d, _n in holiday_pairs(wbs)[0] if s <= d <= e)
    calc = set(d for d, _n in auto)
    if mine == calc:
        return ""
    return ("입력 holidays(기간 안 %d일)와 지금 계산값(%d일) 차이 — 입력에만 %d일 · 계산에만 %d일 · 산출물은 입력값 기준"
            "(기간을 바꾼 뒤라면 holidays 키 삭제 후 --pin-holidays 재실행)"
            % (len(mine), len(calc), len(mine - calc), len(calc - mine)))


# ------------------------------------------------------------------ 점검

def _allowed(label, key, v, allowed, out, legacy=None):
    if blank(v) or nfc(v) in allowed:
        return
    new = (legacy or {}).get(nfc(v).strip())
    if new:                                  # 옛 값 이름 — 새 값을 함께 알린다
        out.append("%s.%s — 옛 값 이름(%s) → 새 값 「%s」 · 허용: %s" % (label, key, v, new, " · ".join(allowed)))
    else:
        out.append("%s.%s — 허용 값 밖(%s) · 허용: %s" % (label, key, v, " · ".join(allowed)))


def _date_of(label, key, v, out):
    if blank(v):
        return None
    d = parse_date(v)
    if d is None:
        out.append("%s.%s — 날짜 형식 오류(%s) · YYYY-MM-DD 필요" % (label, key, v))
    return d


def to_level(v):
    if isinstance(v, bool):
        return None
    if isinstance(v, int):
        return v
    if isinstance(v, float) and v == int(v):
        return int(v)
    if isinstance(v, str) and v.strip().isdigit():
        return int(v.strip())
    return None


def check_project(proj, where, out):
    """프로젝트 정보 점검 — (시작일, 종료일) 을 돌려준다."""
    if not isinstance(proj, dict) or not proj:
        out.append("%s — 필수 키 부재(name · start · end)" % where)
        return None, None
    for k in ("name", "start", "end"):
        if blank(proj.get(k)):
            out.append("%s.%s — 필수 키 부재" % (where, k))
    got = {}
    for k in ("start", "end", "author_date", "base_date"):
        got[k] = _date_of(where, k, proj.get(k), out)
    s, e = got["start"], got["end"]
    if s and e:
        if s > e:
            out.append("%s — 시작일(%s)이 종료일(%s)보다 늦은 날짜" % (where, s, e))
        elif (e - s).days + 1 > MAX_DAYS:
            out.append("%s — 기간 %d일 · 최대 %d일 초과" % (where, (e - s).days + 1, MAX_DAYS))
    return s, e


def check_wbs(wbs, prefix=""):
    """WBS 입력 점검 — 지적 목록('위치 — 내용')."""
    out = []
    if not isinstance(wbs, dict):
        return ["%swbs — WBS 입력 객체 필요" % prefix]
    ps, pe = check_project(wbs.get("project"), prefix + "project", out)
    tasks = wbs.get("tasks")
    if not isinstance(tasks, list):
        out.append("%stasks — 필수 키 부재(작업 목록 필요)" % prefix)
        tasks = []
    elif not tasks:
        out.append("%stasks — 작업 0건" % prefix)
    if len(tasks) > MAX_TASKS:
        out.append("%stasks — 작업 %d행 · 최대 %d행 초과" % (prefix, len(tasks), MAX_TASKS))
    levels = [to_level(t.get("level")) if isinstance(t, dict) else None for t in tasks]
    prev, prev_bad = 0, False                # prev_bad — 앞 행의 레벨을 알 수 없어 단계 비교를 건너뛸 때
    for i, t in enumerate(tasks):
        loc = "%stasks[%d]" % (prefix, i + 1)
        if not isinstance(t, dict):
            out.append("%s — 객체 필요" % loc)
            continue
        name = t.get("name")
        label = loc if blank(name) else "%s(%s)" % (loc, name)
        if blank(name):
            out.append("%s.name — 필수 키 부재" % loc)
        lv = levels[i]
        if lv not in (1, 2, 3):
            out.append("%s.level — 허용 값 밖(%s) · 허용: 1 · 2 · 3" % (label, t.get("level")))
            prev_bad = True
        else:
            if not prev_bad:
                if prev == 0 and lv != 1:
                    out.append("%s — 첫 작업 레벨 L%d · L1 시작 필요" % (label, lv))
                elif prev and lv > prev + 1:
                    out.append("%s — 레벨 단계 누락(L%d 다음 L%d)" % (label, prev, lv))
            prev, prev_bad = lv, False
            if lv == 1 and not blank(name) and nfc(name).strip() not in L1_FIXED:
                out.append("%s — L1 고정 8종 밖 이름 · 허용: %s" % (label, " · ".join(L1_FIXED)))
        last = i + 1 >= len(tasks)
        nxt = None if last else levels[i + 1]
        if lv not in (1, 2, 3) or (not last and nxt not in (1, 2, 3)):
            leaf = False                     # 레벨을 알 수 없는 자리 — 말단 여부 판별 보류
        else:
            leaf = last or nxt <= lv
        s = _date_of(label, "시작일", t.get("시작일"), out)
        e = _date_of(label, "종료일", t.get("종료일"), out)
        _date_of(label, "마감기한", t.get("마감기한"), out)
        if leaf and (blank(t.get("시작일")) or blank(t.get("종료일"))):
            out.append("%s — 말단 작업 일정 부재(시작일 · 종료일 필요)" % label)
        if s and e and s > e:
            out.append("%s — 시작일(%s)이 종료일(%s)보다 늦은 날짜" % (label, s, e))
        if ps and pe and ps <= pe:
            if (s and not ps <= s <= pe) or (e and not ps <= e <= pe):
                out.append("%s — 프로젝트 기간(%s ~ %s) 밖 일정(%s ~ %s)" % (label, ps, pe, s or "-", e or "-"))
        prog = t.get("진척율")
        if prog is not None and prog != "":
            if not is_num(prog):
                out.append("%s.진척율 — 숫자 형식 오류(%r) · 0 ~ 1 숫자 필요" % (label, prog))
            elif not 0 <= prog <= 1:
                out.append("%s.진척율 — 범위 밖 값(%s) · 0 ~ 1 필요" % (label, prog))
        _allowed(label, "상태", t.get("상태"), WBS_STATUS, out)
    oc = wbs.get("optional_columns")
    if oc is not None:
        if not isinstance(oc, list):
            out.append("%soptional_columns — 목록 필요" % prefix)
        else:
            for v in oc:
                if blank(v) or nfc(v) not in OPTIONAL_COLUMNS:
                    out.append("%soptional_columns — 허용 값 밖(%s) · 허용: %s" % (prefix, v, " · ".join(OPTIONAL_COLUMNS)))
    hol = wbs.get("holidays")
    if hol is not None:
        if not isinstance(hol, list):
            out.append("%sholidays — 목록 필요" % prefix)
        else:
            for i, h in enumerate(hol):
                d = h[0] if isinstance(h, (list, tuple)) and h else h
                if parse_date(d) is None:
                    out.append("%sholidays[%d] — 날짜 형식 오류(%s) · YYYY-MM-DD 필요" % (prefix, i + 1, d))
            if len(hol) > MAX_HOLIDAYS:
                out.append("%sholidays — %d건 · 진행일 계산 범위 %d건 초과" % (prefix, len(hol), MAX_HOLIDAYS))
    return out


def check_ledger(data):
    """통합관리대장 입력 점검 — 지적 목록. data 는 load_input 을 거친 dict."""
    out = []
    proj = data.get("project")
    check_project(proj, "project", out)
    proj = proj if isinstance(proj, dict) else {}
    w = data.get("wbs")
    if not isinstance(w, dict):
        out.append("wbs — 필수 키 부재(WBS 입력 객체 또는 WBS 입력 파일 경로 필요)")
    else:
        out.extend(x for x in check_wbs(effective_wbs(data), "wbs.") if not x.startswith("wbs.project"))
        wp = w.get("project") if isinstance(w.get("project"), dict) else {}
        for k in ("start", "end"):
            if not blank(wp.get(k)) and not blank(proj.get(k)) and wp.get(k) != proj.get(k):
                out.append("wbs.project.%s — 바깥 project.%s 와 불일치(%s ≠ %s)" % (k, k, wp.get(k), proj.get(k)))
    months = data.get("months")
    n_before = len(out)
    if months is not None:
        if not isinstance(months, list):
            out.append("months — 목록 필요(YYYY-MM)")
        else:
            seen = set()
            for i, m in enumerate(months):
                if not isinstance(m, str) or not MONTH_RE.match(m.strip()):
                    out.append("months[%d] — 월 형식 오류(%s) · YYYY-MM 필요" % (i + 1, m))
                elif m.strip() in seen:
                    out.append("months[%d] — 중복 월(%s)" % (i + 1, m))
                else:
                    seen.add(m.strip())
    mlist = month_list(data) if len(out) == n_before else None     # months 자체에 지적이 있으면 mm 월 대조 보류
    issues = data.get("issues")
    if issues is None:
        issues = []
    if not isinstance(issues, list):
        out.append("issues — 목록 필요")
        issues = []
    seen = set()
    for i, it in enumerate(issues):
        loc = "issues[%d]" % (i + 1)
        if not isinstance(it, dict):
            out.append("%s — 객체 필요" % loc)
            continue
        no = it.get("no")
        label = loc if blank(no) else "%s(%s)" % (loc, no)
        for k in ("구분", "제목", "요청일", "상태"):
            if blank(it.get(k)):
                out.append("%s.%s — 필수 값 부재" % (label, k))
        for k, allowed, legacy in (("구분", ISSUE_KIND, None), ("파트", ISSUE_PART, None), ("영향도", LEVEL3, LEGACY_LEVEL),
                                   ("긴급도", LEVEL3, LEGACY_LEVEL), ("우선순위", PRIORITY, LEGACY_LEVEL), ("상태", ISSUE_STATUS, None)):
            _allowed(label, k, it.get(k), allowed, out, legacy)
        for k in ("요청일", "완료희망일", "완료일"):
            _date_of(label, k, it.get(k), out)
        for k in ("요청자", "담당"):
            if it.get(k) is not None and not isinstance(it.get(k), dict):
                out.append("%s.%s — 객체 필요(소속 · 업무 · 이름)" % (label, k))
        if not blank(no):
            if nfc(no) in seen:
                out.append("%s — no 중복" % label)
            seen.add(nfc(no))
    people = data.get("people")
    if people is None:
        people = []
    if not isinstance(people, list):
        out.append("people — 목록 필요")
        people = []
    for i, p in enumerate(people):
        loc = "people[%d]" % (i + 1)
        if not isinstance(p, dict):
            out.append("%s — 객체 필요" % loc)
            continue
        label = loc if blank(p.get("이름")) else "%s(%s)" % (loc, p.get("이름"))
        for k in ("소속", "역할", "이름"):
            if blank(p.get(k)):
                out.append("%s.%s — 필수 값 부재" % (label, k))
        _allowed(label, "등급", p.get("등급"), GRADE, out)
        s = _date_of(label, "투입일", p.get("투입일"), out)
        e = _date_of(label, "철수일", p.get("철수일"), out)
        if s and e and s > e:
            out.append("%s — 투입일(%s)이 철수일(%s)보다 늦은 날짜" % (label, s, e))
        mm = p.get("mm")
        if mm is None:
            continue
        if not isinstance(mm, dict):
            out.append("%s.mm — 객체 필요(월: 숫자)" % label)
            continue
        for k, v in mm.items():
            if mlist is not None and k not in mlist:
                out.append("%s.mm[%s] — months 밖의 월" % (label, k))
            if not is_num(v) or v < 0:
                out.append("%s.mm[%s] — 0 이상 숫자 필요(%r)" % (label, k, v))
    return out


def history_rows(data):
    """입력의 개정 이력(history) — 최신이 맨 위. 입력 맨 위에 없으면 project 안의 것. 없으면 빈 목록(객체가 아닌 행은 뺀다)."""
    rows = data.get("history") if isinstance(data.get("history"), list) else None
    if rows is None and isinstance(data.get("project"), dict):
        rows = data["project"].get("history")
    return [r for r in rows if isinstance(r, dict)] if isinstance(rows, list) else []


def check_history(data):
    """개정 이력(history) 점검 — 지적 목록('위치 — 내용'). 키가 없으면 지적 0건."""
    rows = data.get("history")
    if rows is None and isinstance(data.get("project"), dict):
        rows = data["project"].get("history")
    if rows is None:
        return []
    if not isinstance(rows, list):
        return ["history — 목록 필요([{버전, 개정일자, 구분, 개정 내용, 작성자}])"]
    out = []
    for i, h in enumerate(rows, 1):
        if not isinstance(h, dict):
            out.append("history[%d] — 객체 필요({버전, 개정일자, 구분, 개정 내용, 작성자})" % i)
            continue
        if blank(h.get("개정 내용", h.get("개정내용"))):
            out.append("history[%d].개정 내용 — 필수 키 부재" % i)
        day = h.get("개정일자")
        if not blank(day) and parse_date(str(day).strip()) is None:
            out.append("history[%d].개정일자 — 날짜 형식 불일치(YYYY-MM-DD · %r)" % (i, day))
    return out


def check_input(data, kind=None):
    kind = kind or kind_of(data)
    if kind == "ledger":
        return check_ledger(data) + check_history(data)
    if kind == "wbs":
        return check_wbs(data) + check_history(data)
    raise ToolError("입력 종류 판별 불가 — tasks(WBS) 또는 wbs · issues · people(통합관리대장) 키 필요")


# ------------------------------------------------------------------ xlsx — WBS (스킬 호출 + 구글 시트 호환 후처리)

def skill_limit(wbs):
    """스킬이 받지 못하는 입력(--force 로도 넘지 못하는 한계)을 실행 전에 가려낸다 — 한 줄 설명, 해당 없으면 ""."""
    tasks = wbs.get("tasks")
    if isinstance(tasks, list) and len(tasks) > MAX_TASKS:
        return "작업 %d행 · 스킬 한계 %d행 초과" % (len(tasks), MAX_TASKS)
    pj = wbs.get("project") if isinstance(wbs.get("project"), dict) else {}
    s, e = parse_date(pj.get("start")), parse_date(pj.get("end"))
    if not s or not e:
        return "project.start · project.end 날짜(YYYY-MM-DD) 필요"
    if s > e:
        return "project.start(%s) · project.end(%s) 순서 역전" % (s.isoformat(), e.isoformat())
    if (e - s).days + 1 > MAX_DAYS:
        return "프로젝트 기간 %d일 · 스킬 한계 %d일 초과" % ((e - s).days + 1, MAX_DAYS)
    return ""


def run_skill(wbs):
    """스킬 사본(build_wbs.py)을 고치지 않고 그대로 실행해, 만든 워크북을 열어 돌려준다.

    공휴일은 이 도구가 정한 목록(holiday_pairs)을 넘긴다. 0일이면 스킬이 직접 계산하지 않게(스킬은 빈 목록을 「직접 계산」으로 읽는다)
    기간 밖 자리 표시 날짜 하나를 넘기고, 만든 뒤 공휴일 시트를 비운다.
    """
    openpyxl = need_openpyxl()
    for p in (SKILL_SCRIPT, SKILL_TEMPLATE):
        if not p.is_file():
            raise ToolError("WBS 스킬 사본 부재 — %s" % p)
    limit = skill_limit(wbs)
    if limit:
        raise ToolError("WBS xlsx 생성 불가 — %s(--force 로도 진행 불가)" % limit)
    pairs = holiday_pairs(wbs)[0]
    payload = dict(wbs)
    payload.pop(AUTO_MARK, None)
    if pairs:
        payload["holidays"] = [[d.isoformat(), name] for d, name in pairs]
    else:
        before = parse_date(wbs["project"].get("start")) - datetime.timedelta(days=366)
        payload["holidays"] = [[before.isoformat(), ""]]
    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    env["LANGUAGE"] = "ko"                   # 스킬이 내는 글자(경고 · 명칭)가 실행 환경에 따라 달라지지 않게
    with tempfile.TemporaryDirectory(prefix="pm_ledger_") as td:
        tj, tx = Path(td) / "wbs.json", Path(td) / "wbs.xlsx"
        write_text(tj, json.dumps(payload, ensure_ascii=False))
        try:
            r = subprocess.run([sys.executable, "-X", "utf8", str(SKILL_SCRIPT), str(tj), str(tx), str(SKILL_TEMPLATE)],
                               capture_output=True, env=env)
        except OSError as e:
            raise ToolError("WBS 스킬 실행 실패 — %s" % (e.strerror or e))
        log = (r.stdout + b"\n" + r.stderr).decode("utf-8", "replace")
        if r.returncode != 0 or not tx.is_file():
            lines = [x.strip() for x in log.splitlines() if x.strip()]
            raise ToolError("WBS 스킬 실행 실패(종료 코드 %s) — 스킬 출력: %s" % (r.returncode, lines[-1] if lines else "0줄"))
        wb = openpyxl.load_workbook(str(tx))
    if not pairs:
        clear_holiday_sheet(wb)
    return wb


def clear_holiday_sheet(wb):
    """공휴일 시트의 자료 행(2행부터)을 비운다 — 공휴일 0일로 만들 때 스킬에 넘긴 자리 표시 날짜를 지운다."""
    ws = _sheet(wb, HOLIDAY_SHEET)
    if ws is None:
        return
    for r in range(2, ws.max_row + 1):
        ws.cell(row=r, column=1).value = None
        ws.cell(row=r, column=2).value = None


_NAME_CH = r"A-Za-z0-9_\.ㄱ-ㆎ가-힣"
_SHEET_PAT = r"(?:'(?:[^']|'')+'|[" + _NAME_CH + r"]+)"
_ABS_PAT = r"\$[A-Z]{1,3}(?:\$[0-9]+)?"
_XREF_ABS = re.compile(r"(?<![" + _NAME_CH + r"'!])(" + _SHEET_PAT + r")!(" + _ABS_PAT + r"(?::" + _ABS_PAT + r")?)(?![A-Za-z0-9_$:(!])")
_XREF_ANY = re.compile(_SHEET_PAT + r"!")
_STR_SPLIT = re.compile(r'("(?:[^"]|"")*")')


def wrap_cross_sheet(formula):
    """수식 안의 다른 시트 절대 참조(공휴일!$A:$A)를 INDIRECT("공휴일!$A:$A") 로 감싼다. (바꾼 수식, 감싼 수, 남은 다른 시트 참조 수).

    구글 시트의 조건부 서식 맞춤 수식은 다른 시트 범위를 직접 가리키지 못한다. 절대 참조만 감싼다 —
    상대 참조는 INDIRECT 로 옮기면 칸마다 달라지는 뜻이 사라지므로 그대로 두고 남은 수로 알린다. 큰따옴표 안의 글자는 건드리지 않는다.
    """
    parts = _STR_SPLIT.split(formula)
    count = 0
    for i in range(0, len(parts), 2):
        parts[i], n = _XREF_ABS.subn(lambda m: 'INDIRECT("%s!%s")' % (m.group(1), m.group(2)), parts[i])
        count += n
    out = "".join(parts)
    left = sum(len(_XREF_ANY.findall(seg)) for seg in _STR_SPLIT.split(out)[0::2])
    return out, count, left


def wrap_cf(ws):
    """시트의 조건부 서식 수식에서 다른 시트 직접 참조를 INDIRECT 로 감싼다. (감싼 수, 감싸지 못한 수식 목록)."""
    wrapped, left = 0, []
    for cf in ws.conditional_formatting:
        for rule in cf.rules:
            new = []
            for f in rule.formula:
                g, n, rest = wrap_cross_sheet(f)
                wrapped += n
                if rest:
                    left.append(f)
                new.append(g)
            rule.formula = new
    return wrapped, left


def count_cross_dv(ws):
    """다른 시트 범위를 목록으로 쓰는 데이터 확인 수."""
    n = 0
    for dv in ws.data_validations.dataValidation:
        f = dv.formula1 or ""
        if not f.startswith('"') and _XREF_ANY.search(f):
            n += 1
    return n


def _rgb(color):
    if color is None:
        return None
    try:
        return color.rgb if color.type == "rgb" else "%s:%s" % (color.type, color.value)
    except Exception:
        return None


def cf_signature(ws, with_formula=False):
    """조건부 서식 규칙의 범위 · 종류 · 우선순위 · 멈춤 · 채움색 · 글자색 목록(후처리 앞뒤 대조용)."""
    sig = []
    for cf in ws.conditional_formatting:
        for r in cf.rules:
            d = r.dxf
            fill = _rgb(d.fill.bgColor) if d is not None and d.fill is not None else None
            font = (_rgb(d.font.color), bool(d.font.b)) if d is not None and d.font is not None else None
            row = (str(cf.sqref), r.type, r.priority, bool(r.stopIfTrue), fill, font, len(r.formula))
            sig.append(row + (tuple(r.formula),) if with_formula else row)
    return sig


def normalize_col_ranges(ws):
    """겹치는 열 정의(<col min max>)를 풀어 열마다 한 번만 정의되게 한다. 겹침이 없으면 손대지 않는다. 고친 겹침 수를 돌려준다.

    스킬 템플릿의 WBS 시트는 원본 범위(1~7 · 15~17 · 21~22 · 25~146열)가 열별 정의와 겹쳐 있다. 스킬은 열 글자마다
    폭 · 숨김을 정하므로 「뒤에 적힌 정의가 앞 범위를 덮는다」로 풀면 스킬이 뜻한 폭 · 숨김 그대로다.
    """
    from openpyxl.utils import column_index_from_string, get_column_letter
    from openpyxl.worksheet.dimensions import ColumnDimension
    dims = ws.column_dimensions
    spans = []
    for key in list(dims.keys()):
        cd = dims[key]
        lo = column_index_from_string(key)
        hi = cd.max if (cd.max and cd.max >= lo) else lo
        spans.append((lo, hi, cd))
    spans.sort(key=lambda s: s[0])
    overlaps = sum(1 for a, b in zip(spans, spans[1:]) if b[0] <= a[1])
    if not overlaps:
        return 0
    owner = {}
    for lo, hi, cd in spans:                 # min 오름차순 = 파일에 적히는 순서
        for c in range(lo, hi + 1):
            owner[c] = cd
    cols = sorted(owner)
    new, used, i = [], set(), 0
    while i < len(cols):
        j = i
        while j + 1 < len(cols) and cols[j + 1] == cols[j] + 1 and owner[cols[j + 1]] is owner[cols[i]]:
            j += 1
        src = owner[cols[i]]
        letter = get_column_letter(cols[i])
        if id(src) in used:                  # 한 정의가 둘로 갈린 뒤쪽 조각 — 같은 속성으로 새로 만든다
            cd = ColumnDimension(ws, index=letter, width=src.width, bestFit=src.bestFit, hidden=src.hidden,
                                 outlineLevel=src.outlineLevel, collapsed=src.collapsed)
            cd._style = copy.copy(src._style)
        else:
            cd = src
            cd.index = letter
        used.add(id(src))
        cd.min, cd.max = cols[i], cols[j]
        new.append((letter, cd))
        i = j + 1
    for key in list(dims.keys()):
        del dims[key]
    for letter, cd in new:
        dims[letter] = cd
    return overlaps


def drop_broken_names(wb):
    """참조가 끊긴(#REF!) 이름 정의를 지운다 — 템플릿에 남은 HOLIDAYS 두 건. 지운 수를 돌려준다."""
    n = 0
    holders = [getattr(wb, "defined_names", None)] + [getattr(ws, "defined_names", None) for ws in wb.worksheets]
    for h in holders:
        if h is None or not hasattr(h, "items"):
            continue
        for name in [k for k, dn in list(h.items()) if "#REF!" in str(getattr(dn, "attr_text", "") or "")]:
            del h[name]
            n += 1
    return n


def status_formula(rng):
    """상위 행의 상태 수식 — rng(같은 시트의 연속 범위) 안 하위 행 상태로 판정한다. 엑셀 · 구글 시트 공통 함수(IF · COUNTIF · ROWS · COUNTA)만 쓴다.

    전부 완료 → 완료 · 전부 보류 → 보류 · 대기와 보류뿐(빈 칸 포함) → 대기 · 그 밖 → 진행중. HTML 판(pm_ledger_html._rollup_status)과 같은 순서다.
    중간 묶음(L2) 행이 범위에 들어도 판정은 말단 행만 센 것과 같다 — L2 도 같은 수식이라 그 아래가 전부 완료(보류)일 때만 완료(보류)다.
    """
    return ('=IF(COUNTIF({r},"완료")=ROWS({r}),"완료",IF(COUNTIF({r},"보류")=ROWS({r}),"보류",'
            'IF(COUNTIF({r},"대기")+COUNTIF({r},"보류")=COUNTA({r}),"대기","진행중")))').format(r=rng)


def branch_ends(tasks):
    """(작업마다의 레벨, 작업마다 그 아래 묶음의 마지막 작업 번호) — 하위가 없으면 자기 번호."""
    levels = [(to_level(t.get("level")) if isinstance(t, dict) else None) or 1 for t in tasks]
    ends = []
    for i, lv in enumerate(levels):
        j = i
        while j + 1 < len(levels) and levels[j + 1] > lv:
            j += 1
        ends.append(j)
    return levels, ends


def set_status_formulas(wb, wbs):
    """상위(L1 · L2) 행의 상태 칸을 하위 행 상태로 판정하는 수식으로 바꾼다. 수식으로 바꾼 상위 행 수를 돌려준다.

    스킬은 상위 상태를 만들 때의 추정값(고정값)으로 적어 말단 상태를 고쳐도 따라오지 않는다 — 그래서 수식으로 바꾼다.
    입력에 상태를 적은 상위 행은 그 값 그대로 둔다(직접 적은 값 우선). 요약 시트의 전체 상태도 단계(L1) 행 상태로 같은 판정을 한다.
    """
    ws = wb[WBS_SHEET]
    tasks = wbs.get("tasks") if isinstance(wbs.get("tasks"), list) else []
    levels, ends = branch_ends(tasks)
    for i, lv in enumerate(levels):          # 스킬이 작업 한 건을 한 행씩 순서대로 적었는지 확인 — 어긋난 채 넣으면 엉뚱한 행을 세는 수식이 된다
        if lv not in (1, 2, 3) or _val(ws, WBS_FIRST_ROW + i, 3 + lv) is None:
            warn("상위 상태 수식 미적용 — WBS 시트 %d행과 입력 tasks[%d] 배치 불일치 · 상위 상태는 스킬 추정값(고정값) 유지"
                 % (WBS_FIRST_ROW + i, i + 1))
            return 0
    n = 0
    for i, last in enumerate(ends):
        t = tasks[i] if isinstance(tasks[i], dict) else {}
        if last == i or not blank(t.get("상태")):
            continue
        r = WBS_FIRST_ROW + i
        ws.cell(row=r, column=STATUS_COL).value = status_formula("T%d:T%d" % (r + 1, WBS_FIRST_ROW + last))
        n += 1
    sm = _sheet(wb, SUMMARY_SHEET)
    stages = sum(1 for lv in levels if lv == 1)
    if sm is not None and stages and _text(_val(sm, 4, 1)) == "전체":
        sm.cell(row=4, column=5).value = status_formula("E5:E%d" % (4 + stages))
    return n


def add_status_guide(wb):
    """시트 「사용안내」 끝(스킬 안내의 「참고」 묶음 다음 줄)에 상위 행 상태 판정 규칙 한 줄을 같은 서식으로 더한다."""
    ws = _sheet(wb, GUIDE_SHEET)
    if ws is None:
        return
    r = ws.max_row
    while r > 1 and blank(ws.cell(row=r, column=2).value):
        r -= 1
    src, cell = ws.cell(row=r, column=2), ws.cell(row=r + 1, column=2)
    cell.value = STATUS_GUIDE
    cell.font, cell.alignment = copy.copy(src.font), copy.copy(src.alignment)


def set_history(wb, data):
    """시트 「개정이력」에 입력의 history 를 적는다 — 시트는 오래된 것부터(입력 · HTML 판은 최신이 맨 위). 적은 행 수.

    history 가 없으면 스킬이 적은 「최초 작성」 한 줄을 그대로 둔다. 시트에 구분 열이 없어 버전 · 날짜 · 작성자 · 변경 내용만 적는다.
    """
    ws = _sheet(wb, HISTORY_SHEET)
    rows = history_rows(data)
    if ws is None or not rows:
        return 0
    first = [ws.cell(row=HISTORY_FIRST_ROW, column=c) for c in range(1, 5)]
    height = ws.row_dimensions[HISTORY_FIRST_ROW].height
    for n, h in enumerate(reversed(rows)):
        r = HISTORY_FIRST_ROW + n
        day = parse_date(_text(h.get("개정일자")).strip())
        vals = (_text(h.get("버전")).strip(),
                datetime.datetime(day.year, day.month, day.day) if day else _text(h.get("개정일자")).strip(),
                _text(h.get("작성자")).strip(), _text(h.get("개정 내용", h.get("개정내용"))).strip())
        for c, v in enumerate(vals, 1):
            cell, src = ws.cell(row=r, column=c), first[c - 1]
            cell.value = None if v == "" else v
            if r != HISTORY_FIRST_ROW:
                cell.font, cell.alignment = copy.copy(src.font), copy.copy(src.alignment)
                cell.border, cell.fill = copy.copy(src.border), copy.copy(src.fill)
                cell.number_format = src.number_format
        if height and r != HISTORY_FIRST_ROW:
            ws.row_dimensions[r].height = height
    return len(rows)


def make_wbs_workbook(wbs, history_from=None):
    """스킬로 WBS 워크북을 만들고 구글 시트 호환 후처리를 한다. (워크북, 처리 내역). history_from = 개정 이력을 읽을 입력(없으면 wbs)."""
    wb = run_skill(wbs)
    before = dict((ws.title, cf_signature(ws)) for ws in wb.worksheets)
    info = {"cf_wrapped": 0, "cf_left": [], "col_fixed": 0, "dv_cross": 0, "names_dropped": 0, "status_formulas": 0,
            "tasks": len(wbs.get("tasks") or [])}
    for ws in wb.worksheets:
        n, left = wrap_cf(ws)
        info["cf_wrapped"] += n
        info["cf_left"] += ["%s — %s" % (ws.title, f) for f in left]
        info["col_fixed"] += normalize_col_ranges(ws)
        info["dv_cross"] += count_cross_dv(ws)
        ws.sheet_view.tabSelected = ws is wb.active     # 선택 표시는 열리는 시트 한 장만(여러 장이면 엑셀이 시트를 묶어 연다)
    info["names_dropped"] = drop_broken_names(wb)
    props = getattr(wb, "properties", None)
    if props is not None and getattr(props, "lastModifiedBy", None):
        props.lastModifiedBy = None          # 템플릿을 마지막으로 저장한 사람의 이름이 산출물 속성에 따라 나가지 않게
    after = dict((ws.title, cf_signature(ws)) for ws in wb.worksheets)
    if before != after:
        raise ToolError("조건부 서식 후처리 검증 실패 — 규칙 수 · 범위 · 색 · 우선순위 변동")
    info["status_formulas"] = set_status_formulas(wb, wbs)
    add_status_guide(wb)
    info["history"] = set_history(wb, history_from if history_from is not None else wbs)
    return wb, info


def save_workbook(wb, out):
    out = Path(out)
    if out.suffix.lower() != ".xlsx":
        raise ToolError("xlsx 경로 확장자 오류 — .xlsx 필요: %s" % out.name)
    tmp = out.with_name(out.name + ".tmp")
    try:
        out.parent.mkdir(parents=True, exist_ok=True)
        wb.save(str(tmp))
        os.replace(str(tmp), str(out))
    except PermissionError:
        _unlink(tmp)
        raise ToolError("xlsx 쓰기 실패 — 다른 프로그램의 파일 사용 여부 · 폴더 권한 확인 필요: %s" % out)
    except OSError as e:
        _unlink(tmp)
        raise ToolError("xlsx 쓰기 실패 — %s: %s" % (out, e.strerror or e))
    return out


def _unlink(p):
    try:
        os.remove(str(p))
    except OSError:
        pass


# ------------------------------------------------------------------ xlsx — 통합관리대장 (이슈 관리 대장 · 인력 현황 · 요약 · 사용안내)

def _styles():
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    thin = Side(style="thin", color=C_LINE)
    return {
        "border": Border(left=thin, right=thin, top=thin, bottom=thin),
        "head_font": Font(name=FONT, size=10, bold=True, color="FFFFFFFF"),
        "head_fill": PatternFill("solid", fgColor="FF000000"),
        "body": Font(name=FONT, size=9),
        "bold": Font(name=FONT, size=9, bold=True),
        "text10": Font(name=FONT, size=10),
        "tag_font": Font(name=FONT, size=9, bold=True, color="FF000000"),
        "tag_fill": PatternFill("solid", fgColor="FFFFF2CC"),
        "val_font": Font(name=FONT, size=9, bold=True, color="FFC00000"),
        "sum_fill": PatternFill("solid", fgColor="FFF3F4F6"),
        "center": Alignment(horizontal="center", vertical="center", wrap_text=True),
        "left": Alignment(horizontal="left", vertical="center", wrap_text=True),
    }


def _cf_fill(color):
    from openpyxl.styles import PatternFill
    return PatternFill("solid", fgColor=color, bgColor=color)     # 조건부 서식은 bgColor 를 색으로 읽는다


def _dt(v):
    """입력 날짜 → 칸 값(datetime). 날짜로 읽을 수 없는 글자는 그대로 둔다."""
    d = parse_date(v)
    if d:
        return datetime.datetime(d.year, d.month, d.day)
    return None if blank(v) else v


def _title(ws, wb, text, ncols):
    """A1 시트 제목 — WBS 시트 A1(01. WBS)의 글꼴 · 맞춤 · 밑줄 · 행 높이를 그대로 따른다."""
    from openpyxl.styles import Alignment, Font
    c = ws["A1"]
    c.value = text
    src = wb[WBS_SHEET]["A1"] if WBS_SHEET in wb.sheetnames else None
    if src is not None and src.font is not None and src.font.sz:
        c.font, c.alignment, c.fill, c.border = copy.copy(src.font), copy.copy(src.alignment), copy.copy(src.fill), copy.copy(src.border)
        ws.row_dimensions[1].height = wb[WBS_SHEET].row_dimensions[1].height or 30
        nxt = wb[WBS_SHEET]["B1"]
        line = src.border.bottom.style if src.border is not None and src.border.bottom is not None else None
        if line and nxt.border is not None and nxt.border.bottom is not None and nxt.border.bottom.style == line:
            for col in range(2, ncols + 1):
                cc = ws.cell(row=1, column=col)
                cc.border, cc.fill = copy.copy(nxt.border), copy.copy(src.fill)
    else:
        c.font, c.alignment = Font(name=FONT, size=13, bold=True), Alignment(vertical="center")
        ws.row_dimensions[1].height = 30


def _tag(ws, col, label, formula, st, fmt=None):
    """1행 요약 칸 한 쌍(이름 칸 + 값 칸) — WBS 시트 3행의 시작일 · 종료일 · 기준일 칸과 같은 모양."""
    a = ws.cell(row=1, column=col)
    a.value, a.font, a.fill, a.alignment = label, st["tag_font"], st["tag_fill"], st["center"]
    b = ws.cell(row=1, column=col + 1)
    b.value, b.font, b.alignment = formula, st["val_font"], st["center"]
    if fmt:
        b.number_format = fmt


def _head(ws, row, col, text, st):
    c = ws.cell(row=row, column=col)
    if text is not None:
        c.value = text
    c.font, c.fill, c.alignment, c.border = st["head_font"], st["head_fill"], st["center"], st["border"]
    return c


def _list_dv(ws, values, sqref):
    from openpyxl.worksheet.datavalidation import DataValidation
    dv = DataValidation(type="list", formula1='"%s"' % ",".join(values), allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(sqref)


def build_issue_sheet(wb, issues, st):
    """시트 「이슈 관리 대장」 — 머리 3행 · 자료 4행부터 200행(입력이 더 많으면 그만큼) 서식 · 데이터 확인 · 수식 사전 배치."""
    from openpyxl.formatting.rule import FormulaRule
    from openpyxl.styles import Font
    from openpyxl.utils import get_column_letter as L
    ws = wb.create_sheet(ISSUE_SHEET, wb.sheetnames.index(HOLIDAY_SHEET))
    ws.sheet_view.showGridLines = False
    ncol = len(ISSUE_HEAD)
    first = ISSUE_FIRST_ROW
    last = first + max(ISSUE_ROWS, len(issues)) - 1
    rng = lambda c: "%s%d:%s%d" % (c, first, c, last)
    _title(ws, wb, "02. 이슈 관리 대장", ncol)
    _tag(ws, 9, "기준일", "=%s!$T$3" % WBS_SHEET, st, DATE_FMT)
    _tag(ws, 11, "전체 건수", "=COUNTA(%s)" % rng("D"), st)
    _tag(ws, 13, "미완료 건수", '=COUNTIFS(%s,"<>",%s,"<>완료")' % (rng("D"), rng("S")), st)
    _tag(ws, 15, "지연 건수", '=COUNTIF(%s,"지연")' % rng("R"), st)
    for i, h in enumerate(ISSUE_HEAD):
        _head(ws, 3, i + 1, h, st)
        ws.column_dimensions[L(i + 1)].width = ISSUE_WIDTH[i]
    ws.row_dimensions[3].height = 30
    numbers = issue_numbers(issues)
    for k in range(last - first + 1):
        r = first + k
        it = issues[k] if k < len(issues) else None
        vals = [None] * ncol
        if it is not None:
            rq = it.get("요청자") if isinstance(it.get("요청자"), dict) else {}
            ow = it.get("담당") if isinstance(it.get("담당"), dict) else {}
            vals = [numbers[k], it.get("구분"), it.get("파트"), it.get("제목"), it.get("상세"),
                    rq.get("소속"), rq.get("업무"), rq.get("이름"),
                    _dt(it.get("요청일")), _dt(it.get("완료희망일")), _dt(it.get("완료일")),
                    ow.get("소속"), ow.get("업무"), ow.get("이름"),
                    it.get("영향도"), it.get("긴급도"), it.get("우선순위"), None, it.get("상태"), it.get("대응"), it.get("비고")]
        for c in range(1, ncol + 1):
            cell = ws.cell(row=r, column=c)
            cell.font, cell.border = st["body"], st["border"]
            cell.alignment = st["left"] if c in ISSUE_LEFT else st["center"]
            if c in ISSUE_DATE:
                cell.number_format = DATE_FMT
            if not blank(vals[c - 1]):
                cell.value = vals[c - 1]
        if blank(vals[16]):                  # 우선순위 — 입력값이 없으면 영향도 · 긴급도 가운데 높은 쪽
            ws.cell(row=r, column=17).value = ('=IF(AND(O{r}="",P{r}=""),"",IF(OR(O{r}="{a}",P{r}="{a}"),"{a}",'
                                               'IF(OR(O{r}="{b}",P{r}="{b}"),"{b}","{c}")))').format(r=r, a=LEVEL3[0], b=LEVEL3[1], c=LEVEL3[2])
        ws.cell(row=r, column=18).value = ('=IF(D%d="","",IF(S%d="완료",IF(AND(J%d<>"",K%d<>"",K%d>J%d),"지연 완료",""),'
                                           'IF(AND(J%d<>"",J%d<%s!$T$3),"지연","")))' % ((r,) * 8 + (WBS_SHEET,)))
    _list_dv(ws, ISSUE_KIND, rng("B"))
    _list_dv(ws, ISSUE_PART, rng("C"))
    _list_dv(ws, LEVEL3, "O%d:P%d" % (first, last))
    _list_dv(ws, PRIORITY, rng("Q"))
    _list_dv(ws, ISSUE_STATUS, rng("S"))
    cfl = ws.conditional_formatting              # 같은 시트 참조만 — 규칙끼리 겹치지 않게 조건을 나눈다
    cfl.add("A%d:%s%d" % (first, L(ncol), last), FormulaRule(formula=['$S%d="완료"' % first], fill=_cf_fill("FFEFEFEF")))
    cfl.add(rng("Q"), FormulaRule(formula=['AND($Q%d="긴급",$S%d<>"완료")' % (first, first)],
                                  fill=_cf_fill("FFF4CCCC"), font=Font(color="FFC00000")))
    cfl.add(rng("R"), FormulaRule(formula=['$R%d="지연"' % first], font=Font(color="FFC00000", bold=True)))
    ws.freeze_panes = "A%d" % first
    ws.auto_filter.ref = "A3:%s%d" % (L(ncol), last)
    return {"first": first, "last": last}


def build_people_sheet(wb, people, months, st):
    """시트 「인력 현황」 — 머리 3 ~ 4행 · 자료 5행부터 40행(입력이 더 많으면 그만큼) · 그 아래 합계 행."""
    from openpyxl.formatting.rule import FormulaRule
    from openpyxl.styles import Font
    from openpyxl.utils import get_column_letter as L
    if not months:
        raise ToolError("months 산출 불가 — months 또는 project.start · end 확인 필요")
    ws = wb.create_sheet(PEOPLE_SHEET, wb.sheetnames.index(HOLIDAY_SHEET))
    ws.sheet_view.showGridLines = False
    nm = len(months)
    c_m0 = len(PEOPLE_HEAD) + 1                  # I — 첫 월 열
    c_m1 = c_m0 + nm - 1
    c_tot, c_st, c_note = c_m1 + 1, c_m1 + 2, c_m1 + 3
    first = PEOPLE_FIRST_ROW
    last = first + max(PEOPLE_ROWS, len(people)) - 1
    total = last + 1
    col_rng = lambda c: "%s%d:%s%d" % (L(c), first, L(c), last)
    _title(ws, wb, "03. 인력 현황", c_note)
    _tag(ws, 7, "기준일", "=%s!$T$3" % WBS_SHEET, st, DATE_FMT)
    _tag(ws, 9, "투입 중 인원", '=COUNTIF(%s,"투입 중")' % col_rng(c_st), st)
    _tag(ws, 11, "총 M/M", "=SUM(%s)" % col_rng(c_tot), st, "0.00")
    for i, h in enumerate(PEOPLE_HEAD):          # A ~ H — 3 ~ 4행 세로 병합
        _head(ws, 3, i + 1, h, st)
        _head(ws, 4, i + 1, None, st)
        ws.merge_cells(start_row=3, start_column=i + 1, end_row=4, end_column=i + 1)
        ws.column_dimensions[L(i + 1)].width = PEOPLE_WIDTH[i]
    for k, m in enumerate(months):               # 월 열 — 3행 「M/M」 가로 병합 · 4행 월 이름
        _head(ws, 3, c_m0 + k, "M/M" if k == 0 else None, st)
        _head(ws, 4, c_m0 + k, month_label(m), st)
        ws.column_dimensions[L(c_m0 + k)].width = 7
    if nm > 1:
        ws.merge_cells(start_row=3, start_column=c_m0, end_row=3, end_column=c_m1)
    for col, h, width in ((c_tot, "합계", 8), (c_st, "상태", 10), (c_note, "비고", 26)):
        _head(ws, 3, col, h, st)
        _head(ws, 4, col, None, st)
        ws.merge_cells(start_row=3, start_column=col, end_row=4, end_column=col)
        ws.column_dimensions[L(col)].width = width
    ws.row_dimensions[3].height = 16.5
    ws.row_dimensions[4].height = 16.5
    for k in range(last - first + 1):
        r = first + k
        p = people[k] if k < len(people) else None
        for c in range(1, c_note + 1):
            cell = ws.cell(row=r, column=c)
            cell.font, cell.border = st["body"], st["border"]
            cell.alignment = st["left"] if c in (4, c_note) else st["center"]
            if c in (7, 8):
                cell.number_format = DATE_FMT
            elif c_m0 <= c <= c_tot:
                cell.number_format = "0.00"
        ws.cell(row=r, column=1).value = '=IF(F%d="","",ROW()-%d)' % (r, first - 1)
        if p is not None:
            vals = [p.get("소속"), p.get("구분"), p.get("역할"), p.get("등급"), p.get("이름"), _dt(p.get("투입일")), _dt(p.get("철수일"))]
            for i, v in enumerate(vals):
                if not blank(v):
                    ws.cell(row=r, column=i + 2).value = v
            mm = p.get("mm") if isinstance(p.get("mm"), dict) else {}
            for i, m in enumerate(months):
                if is_num(mm.get(m)):
                    ws.cell(row=r, column=c_m0 + i).value = mm[m]
            if not blank(p.get("비고")):
                ws.cell(row=r, column=c_note).value = p.get("비고")
        mr = "%s%d:%s%d" % (L(c_m0), r, L(c_m1), r)
        ws.cell(row=r, column=c_tot).value = '=IF(COUNT(%s)=0,"",SUM(%s))' % (mr, mr)
        ws.cell(row=r, column=c_st).value = ('=IF(G%d="","",IF(%s!$T$3<G%d,"투입 예정",IF(AND(H%d<>"",%s!$T$3>H%d),"철수","투입 중")))'
                                             % (r, WBS_SHEET, r, r, WBS_SHEET, r))
    for c in range(1, c_note + 1):               # 합계 행
        cell = ws.cell(row=total, column=c)
        cell.font, cell.fill, cell.border, cell.alignment = st["bold"], st["sum_fill"], st["border"], st["center"]
        if c_m0 <= c <= c_tot:
            cell.number_format = "0.00"
    ws.cell(row=total, column=1).value = "합계"
    ws.merge_cells(start_row=total, start_column=1, end_row=total, end_column=6)   # 틀 고정 열(A ~ F) 안에서만 병합
    for c in range(c_m0, c_m1 + 1):
        ws.cell(row=total, column=c).value = "=SUM(%s)" % col_rng(c)
    ws.cell(row=total, column=c_tot).value = "=SUM(%s%d:%s%d)" % (L(c_m0), total, L(c_m1), total)
    _list_dv(ws, GRADE, "E%d:E%d" % (first, last))
    ws.conditional_formatting.add("A%d:%s%d" % (first, L(c_note), last),
                                  FormulaRule(formula=['$%s%d="철수"' % (L(c_st), first)], font=Font(color="FF9CA3AF")))
    ws.freeze_panes = "G%d" % first
    return {"first": first, "last": last, "total": total, "tot": L(c_tot), "st": L(c_st)}


def extend_summary(wb, isu, ppl, st):
    """시트 「요약」 — 스킬이 채운 진척 표 아래 한 줄 띄우고 이슈 · 인력 블록을 수식으로 더한다."""
    ws = wb[SUMMARY_SHEET]
    last = 4
    while last < 200 and not blank(ws.cell(row=last + 1, column=1).value):
        last += 1
    iq, pq = "'%s'!" % ISSUE_SHEET, "'%s'!" % PEOPLE_SHEET
    ir = lambda c: "%s%s%d:%s%d" % (iq, c, isu["first"], c, isu["last"])
    pr = lambda c: "%s%s%d:%s%d" % (pq, c, ppl["first"], c, ppl["last"])
    blocks = [
        ("이슈", "건수", [("전체", "=COUNTA(%s)" % ir("D"), None),
                         ("미완료", '=COUNTIFS(%s,"<>",%s,"<>완료")' % (ir("D"), ir("S")), None),
                         ("지연", '=COUNTIF(%s,"지연")' % ir("R"), None),
                         ("우선순위 %s 이상 미완료" % PRIORITY[1], '=COUNTIFS(%s,"%s",%s,"<>완료")+COUNTIFS(%s,"%s",%s,"<>완료")'
                          % (ir("Q"), PRIORITY[0], ir("S"), ir("Q"), PRIORITY[1], ir("S")), None)]),
        ("인력", "값", [("투입 중 인원", '=COUNTIF(%s,"투입 중")' % pr(ppl["st"]), None),
                        ("총 M/M", "=SUM(%s)" % pr(ppl["tot"]), "0.00")]),
    ]
    r = last + 2
    for title, unit, rows in blocks:
        _head(ws, r, 1, title, st)
        _head(ws, r, 2, unit, st)
        for label, formula, fmt in rows:
            r += 1
            a, b = ws.cell(row=r, column=1), ws.cell(row=r, column=2)
            a.value, a.font, a.alignment, a.border = label, st["text10"], st["left"], st["border"]
            b.value, b.font, b.alignment, b.border = formula, st["text10"], st["center"], st["border"]
            if fmt:
                b.number_format = fmt
        r += 2
    return last + 2


GUIDE_LINES = (
    ("blank", ""),
    ("h", "통합관리대장 — 시트 구성"),
    ("b", "표지 · 사용안내 · 개정이력 · 요약 · WBS · 이슈 관리 대장 · 인력 현황 · 공휴일"),
    ("b", "관리 대상 세 가지 = WBS(일정 · 진척) · 이슈 관리 대장 · 인력 현황   ← 요약 시트에 세 가지 수치 자동 집계"),
    ("blank", ""),
    ("h", "이슈 관리 대장 — 직접 넣는 칸"),
    ("b", "No · 구분 · 파트 · 제목/항목 · 상세 내용 · 요청자(소속 · 업무 · 이름) · 요청일 · 완료 희망일 · 완료일 · 담당(소속 · 업무 · 이름) · 영향도 · 긴급도 · 상태 · 대응·조치 계획 · 비고"),
    ("b", "목록 선택 칸 = 구분 · 파트 · 영향도 · 긴급도 · 우선순위 · 상태"),
    ("b2", "· 값: 영향도 · 긴급도 = {level3} / 우선순위 = {priority}"),
    ("blank", ""),
    ("h", "이슈 관리 대장 — 자동으로 채워지는 칸"),
    ("b", "우선순위 = 영향도 · 긴급도 가운데 높은 쪽 자동 표시   ← 목록에서 직접 고른 값 우선(「긴급」은 직접 선택)"),
    ("b", "지연여부 = 미완료 건의 완료 희망일이 기준일보다 앞이면 「지연」 · 완료 건의 완료일이 완료 희망일보다 뒤면 「지연 완료」"),
    ("b", "1행 요약 = 기준일 · 전체 건수 · 미완료 건수 · 지연 건수"),
    ("b2", "· 표시: 완료 건 = 행 전체 회색 / 우선순위 「긴급」 = 붉은 바탕색 / 「지연」 = 붉은 굵은 글자"),
    ("blank", ""),
    ("h", "인력 현황 — 직접 넣는 칸"),
    ("b", "소속 · 구분 · 역할 · 등급(목록 선택) · 이름 · 투입일 · 철수일 · 월별 M/M · 비고"),
    ("blank", ""),
    ("h", "인력 현황 — 자동으로 채워지는 칸"),
    ("b", "No = 이름 입력 시 자동 번호 / 합계 = 월별 M/M 합 / 상태 = 기준일과 투입일 · 철수일 비교(투입 예정 · 투입 중 · 철수)"),
    ("b", "맨 아래 합계 행 = 월별 M/M 합과 총합 / 1행 요약 = 기준일 · 투입 중 인원 · 총 M/M"),
    ("b2", "· 표시: 철수 인원 = 행 전체 회색 글자"),
    ("blank", ""),
    ("h", "통합관리대장 — 참고"),
    ("b", "· 기준일 = 오늘 날짜 자동(WBS 시트 기준일 칸) · 이슈 지연여부와 인력 상태에 같은 기준일 적용"),
    ("b", "· 서식 · 수식 사전 배치 범위 = 이슈 {issue_rows}행 · 인력 {people_rows}행 / 행 추가 = 범위 안(마지막 서식 행 위쪽)에 행 삽입 뒤 윗행 복사 — 범위 아래에 이어 적은 행은 집계 제외"),
    ("b", "· 자동 칸(우선순위 · 지연여부 · No · 합계 · 상태)에 값을 직접 넣으면 수식 삭제 — 되돌릴 때는 위 · 아래 행의 같은 칸 복사"),
)


def extend_guide(wb, isu, ppl):
    """시트 「사용안내」 — 끝에 통합관리대장 안내를 스킬 안내와 같은 서식(소제목 · 본문 · 보조 줄)으로 더한다."""
    from openpyxl.styles import Alignment, Font, PatternFill
    ws = wb[GUIDE_SHEET]
    r = ws.max_row
    while r > 1 and blank(ws.cell(row=r, column=2).value):
        r -= 1
    align = Alignment(horizontal="left", vertical="center")
    fmt = {"issue_rows": isu["last"] - isu["first"] + 1, "people_rows": ppl["last"] - ppl["first"] + 1,
           "level3": " · ".join(LEVEL3), "priority": " · ".join(PRIORITY)}
    for kind, text in GUIDE_LINES:
        r += 1
        cell = ws.cell(row=r, column=2)
        if kind != "blank":
            cell.value = text.format(**fmt)
        if kind == "h":
            cell.font = Font(name=FONT, size=11, bold=True, color="FF1F2937")
            cell.fill = PatternFill("solid", fgColor="FFF3F4F6")
            ws.row_dimensions[r].height = 20
        elif kind == "b2":
            cell.font = Font(name=FONT, size=10, color="FF444444")
        else:
            cell.font = Font(name=FONT, size=10)
        cell.alignment = align


def order_sheets(wb):
    """시트 순서를 약속한 순서(SHEET_ORDER)로 맞춘다 — 목록에 없는 시트는 원래 순서대로 뒤에 둔다."""
    rank = dict((name, i) for i, name in enumerate(SHEET_ORDER))
    active = wb.active
    wb._sheets.sort(key=lambda ws: rank.get(nfc(ws.title), len(rank)))
    wb.active = wb._sheets.index(active)


def set_cover_title(wb, text):
    """표지의 빈 병합 칸(COVER_TITLE_CELL — 프로젝트명 위)에 문서 이름을 적는다. 그 칸에 이미 값이 있으면 그대로 둔다. 적었으면 True."""
    ws = _sheet(wb, COVER_SHEET)
    if ws is None or not blank(ws[COVER_TITLE_CELL].value):
        return False
    ws[COVER_TITLE_CELL].value = text
    return True


def make_ledger_workbook(data):
    """통합관리대장 워크북 — WBS 워크북에 이슈 관리 대장 · 인력 현황을 더하고 표지에 문서 이름을 적는다. (워크북, 처리 내역)."""
    wbs = effective_wbs(data)
    months = month_list(data)
    wb, info = make_wbs_workbook(wbs, data)
    if HOLIDAY_SHEET not in wb.sheetnames or SUMMARY_SHEET not in wb.sheetnames or GUIDE_SHEET not in wb.sheetnames:
        raise ToolError("WBS 스킬 산출물 구성 불일치 — 요약 · 사용안내 · 공휴일 시트 필요")
    issues = [x for x in (data.get("issues") or []) if isinstance(x, dict)]
    people = [x for x in (data.get("people") or []) if isinstance(x, dict)]
    st = _styles()
    isu = build_issue_sheet(wb, issues, st)
    ppl = build_people_sheet(wb, people, months, st)
    extend_summary(wb, isu, ppl, st)
    extend_guide(wb, isu, ppl)
    order_sheets(wb)
    set_cover_title(wb, LEDGER_TITLE)
    info.update(issues=len(issues), people=len(people), months=len(months))
    return wb, info


# ------------------------------------------------------------------ read — xlsx → 입력 JSON

def _val(ws, r, c):
    """칸 값 — 수식 · 빈 글자 · 참 · 거짓은 None(입력값으로 치지 않는다)."""
    v = ws.cell(row=r, column=c).value
    if v is None or isinstance(v, bool):
        return None
    if isinstance(v, str):
        if v.startswith("="):
            return None
        return v.strip() or None
    if isinstance(v, (int, float, datetime.datetime, datetime.date)):
        return v
    return None                              # 배열 수식 등


def _date_text(v):
    """날짜 칸 → 'YYYY-MM-DD'. 날짜로 읽을 수 없으면 적힌 글자 그대로."""
    if v is None:
        return ""
    if isinstance(v, datetime.datetime):
        return v.date().isoformat()
    if isinstance(v, datetime.date):
        return v.isoformat()
    if is_num(v):
        if 20000 < v < 80000:                # 날짜 서식이 풀린 일련번호
            try:
                from openpyxl.utils.datetime import from_excel
                d = from_excel(v)
                return (d.date() if isinstance(d, datetime.datetime) else d).isoformat()
            except Exception:
                pass
        return _text(v)
    s = str(v).strip()
    m = re.match(r"^(\d{4})[./-]\s?(\d{1,2})[./-]\s?(\d{1,2})\.?$", s)
    if m:
        try:
            return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3))).isoformat()
        except ValueError:
            return s
    return s


def _text(v):
    if v is None:
        return ""
    if isinstance(v, (datetime.datetime, datetime.date)):
        return _date_text(v)
    if isinstance(v, float) and v == int(v):
        return str(int(v))
    return str(v)


def _number(v):
    if is_num(v):
        x = float(v)
    elif isinstance(v, str):
        s = v.strip()
        try:
            x = float(s[:-1]) / 100 if s.endswith("%") else float(s)
        except ValueError:
            return None
    else:
        return None
    x = round(x, 4)
    return int(x) if x == int(x) else x


def _month_of(v):
    """월 머리 칸 → 'YYYY-MM' ('26.12' · '2026-12' · 날짜 값)."""
    if isinstance(v, (datetime.datetime, datetime.date)):
        return "%04d-%02d" % (v.year, v.month)
    if is_num(v):
        v = "%.2f" % v
    if v is None:
        return None
    m = re.match(r"^(\d{2}|\d{4})[./-](\d{1,2})$", str(v).strip())
    if not m:
        return None
    y, mo = int(m.group(1)), int(m.group(2))
    y = y + 2000 if y < 100 else y
    return "%04d-%02d" % (y, mo) if 1 <= mo <= 12 else None


def _col_hidden(ws, idx):
    """열 숨김 여부 — 범위로 묶인 열 정의(min ~ max)까지 본다."""
    from openpyxl.utils import column_index_from_string
    hidden = False
    for key, cd in sorted(ws.column_dimensions.items(), key=lambda kv: column_index_from_string(kv[0])):
        lo = column_index_from_string(key)
        hi = cd.max if (cd.max and cd.max >= lo) else lo
        if lo <= idx <= hi:
            hidden = bool(cd.hidden)
    return hidden


def _sheet(wb, name):
    """이름으로 시트 찾기(NFC 로 맞춰 비교). 없으면 None."""
    for n in wb.sheetnames:
        if nfc(n) == name:
            return wb[n]
    return None


def read_project(wb):
    """표지 · WBS 시트에서 project 를 읽는다. (project, 알림 문구 목록)."""
    cv, ws = _sheet(wb, COVER_SHEET), _sheet(wb, WBS_SHEET)
    notes = []
    get = (lambda r, c: _val(cv, r, c)) if cv is not None else (lambda r, c: None)
    cs = ce = ""
    m = re.search(r"(\d{4}-\d{2}-\d{2})\s*~\s*(\d{4}-\d{2}-\d{2})", _text(get(18, 4)))
    if m:
        cs, ce = m.group(1), m.group(2)
    ms, me = _val(ws, 3, 13), _val(ws, 3, 18)            # WBS!M3 시작일 · R3 종료일 — 달력이 따르는 값
    ss = _date_text(ms) if parse_date(_date_text(ms)) else ""
    se = _date_text(me) if parse_date(_date_text(me)) else ""
    if cs and ss and (cs, ce) != (ss, se):
        notes.append("표지 기간(%s ~ %s)과 WBS 시트 기간(%s ~ %s) 불일치 — WBS 시트 값 사용" % (cs, ce, ss, se))
    proj = {"name": _text(get(11, 2)), "start": ss or cs, "end": se or ce, "author": _text(get(20, 4)),
            "author_date": _date_text(get(22, 4)), "version": _text(get(24, 4))}
    return proj, notes


def _networkdays(s, e, hol):
    """평일(월 ~ 금) 가운데 공휴일을 뺀 일수 — 스킬의 networkdays 와 같은 셈."""
    if not s or not e or e < s:
        return 0
    n, d = 0, s
    while d <= e:
        if d.weekday() < 5 and d not in hol:
            n += 1
        d += datetime.timedelta(days=1)
    return n


def inferred_statuses(tasks, hol):
    """상태를 비운 작업에 스킬이 채우는 추정값(스킬 compute_structure 와 같은 규칙). (작업 순서대로의 상태 목록, 하위 유무 목록).

    말단은 진행일 × 진척율, 상위는 직속 하위의 합으로 실적 ÷ 총량을 내어 1 이상 완료 · 0 초과 진행중 · 그 밖 대기.
    """
    n = len(tasks)
    levels = [to_level(t.get("level")) or 1 for t in tasks]
    children = [[] for _ in range(n)]
    stack = []
    for i in range(n):
        while stack and stack[-1][0] >= levels[i]:
            stack.pop()
        if stack:
            children[stack[-1][1]].append(i)
        stack.append((levels[i], i))
    total, done, out = [0.0] * n, [0.0] * n, [""] * n
    for i in sorted(range(n), key=lambda k: levels[k], reverse=True):
        if not children[i]:
            total[i] = _networkdays(parse_date(tasks[i].get("시작일")), parse_date(tasks[i].get("종료일")), hol)
            p = tasks[i].get("진척율")
            done[i] = total[i] * (float(p) if is_num(p) else 0.0)
        else:
            total[i] = sum(total[c] for c in children[i])
            done[i] = sum(done[c] for c in children[i])
        v = (done[i] / total[i]) if total[i] else 0
        out[i] = "완료" if v >= 1 else ("진행중" if v > 0 else "대기")
    return out, [bool(c) for c in children]


def _is_formula(ws, r, c):
    v = ws.cell(row=r, column=c).value
    return isinstance(v, str) and v.startswith("=")


def _has_status_formulas(ws, rows, parent):
    """상위 상태를 수식으로 넣은 판인지 — 상위 행 상태 칸의 수식, 또는 요약 시트 전체 상태 칸의 판정 수식(COUNTIF)으로 가린다.

    요약 시트도 보는 까닭: 시트에서 상위 상태를 전부 목록 값으로 고정해 상위 행에 수식이 하나도 남지 않은 파일을 옛 판으로 잘못 읽지 않게.
    """
    if any(has_child and _is_formula(ws, row[0], STATUS_COL) for row, has_child in zip(rows, parent)):
        return True
    sm = _sheet(ws.parent, SUMMARY_SHEET)
    v = sm.cell(row=4, column=5).value if sm is not None else None
    return isinstance(v, str) and v.startswith("=") and "COUNTIF" in v.upper()


def read_tasks(ws, hol=()):
    """WBS 시트 7행부터 — 이름이 든 열(D · E · F)로 레벨을 정하고, 말단 행만 시작일 · 종료일 · 진척율을 읽는다.

    상위 행의 상태 칸이 수식(하위 행 상태 판정)이면 입력으로 읽지 않는다. 고정값으로 적힌 상위 상태는 입력값으로 남긴다 — 시트에서 목록으로 직접 고른 값이다.
    상위 상태 수식이 하나도 없는 옛 판 · 스킬 직접 산출 파일은 스킬이 하위 진척으로 추정해 적어 둔 값과 같은 상위 상태를 적지 않는다(다시 만들 때 수식이 되게) —
    추정값과 달라진 상태만 입력값으로 남긴다. 말단 행의 상태는 그대로 읽는다.
    """
    rows = []
    for r in range(WBS_FIRST_ROW, max(WBS_LAST_ROW, ws.max_row) + 1):
        lv, name = 0, None
        for i, c in enumerate((4, 5, 6)):
            v = _val(ws, r, c)
            if v is not None:
                lv, name = i + 1, _text(v)
        if lv:
            rows.append((r, lv, name))
    tasks = []
    for k, (r, lv, name) in enumerate(rows):
        t = {"level": lv, "name": name}
        if k + 1 >= len(rows) or rows[k + 1][1] <= lv:   # 말단 — 상위 행의 날짜 · 진척율은 계산값이라 버린다
            s, e, p = _val(ws, r, 12), _val(ws, r, 13), _number(_val(ws, r, 19))
            if s is not None:
                t["시작일"] = _date_text(s)
            if e is not None:
                t["종료일"] = _date_text(e)
            if p is not None:
                t["진척율"] = p
        for key, c, is_date in (("담당자", 10, False), ("산출물", 11, False), ("상태", STATUS_COL, False), ("비고", 21, False),
                                ("필요자료", 7, False), ("마감기한", 8, True), ("수행사", 9, False)):
            v = _val(ws, r, c)
            if v is not None:
                t[key] = _date_text(v) if is_date else _text(v)
        tasks.append(t)
    guess, parent = inferred_statuses(tasks, set(hol))
    if not _has_status_formulas(ws, rows, parent):
        for t, g, has_child in zip(tasks, guess, parent):
            if has_child and t.get("상태") == g:
                del t["상태"]
    return tasks


def read_holidays(wb):
    ws = _sheet(wb, HOLIDAY_SHEET)
    if ws is None:
        return None
    out = []
    for r in range(2, ws.max_row + 1):
        d = _date_text(_val(ws, r, 1))
        if parse_date(d):
            name = _text(_val(ws, r, 2))
            out.append([d, name] if name else d)
    return out


def read_issues(ws):
    """(이슈 목록, 옛 값 이름을 새 값으로 바꾼 칸 수) — 영향도 · 긴급도 · 우선순위의 높음 · 중간 · 낮음은 상 · 중 · 하로 바꿔 읽는다."""
    if not _text(_val(ws, 3, 4)).startswith("제목"):
        raise ToolError("이슈 관리 대장 머리 행 불일치 — 3행 D열 「제목/항목」 필요")
    out, swapped = [], [0]

    def level(v):
        s = _text(v)
        if nfc(s) in LEGACY_LEVEL:
            swapped[0] += 1
            return LEGACY_LEVEL[nfc(s)]
        return s

    for r in range(ISSUE_FIRST_ROW, ws.max_row + 1):
        v = [_val(ws, r, c) for c in range(1, len(ISSUE_HEAD) + 1)]
        if all(x is None for i, x in enumerate(v) if i not in (0, 16, 17)):
            continue                         # No · 우선순위 · 지연여부만 있는 행은 빈 행
        out.append({"no": _text(v[0]), "구분": _text(v[1]), "파트": _text(v[2]), "제목": _text(v[3]), "상세": _text(v[4]),
                    "요청자": {"소속": _text(v[5]), "업무": _text(v[6]), "이름": _text(v[7])},
                    "요청일": _date_text(v[8]), "완료희망일": _date_text(v[9]), "완료일": _date_text(v[10]),
                    "담당": {"소속": _text(v[11]), "업무": _text(v[12]), "이름": _text(v[13])},
                    "영향도": level(v[14]), "긴급도": level(v[15]), "우선순위": level(v[16]),
                    "상태": _text(v[18]), "대응": _text(v[19]), "비고": _text(v[20])})
    return out, swapped[0]


def read_people(ws):
    """(months, people) — 월 열은 4행 I열부터 3행 「합계」 열 앞까지, 자료는 5행부터 「합계」 행 앞까지."""
    months, col = [], len(PEOPLE_HEAD) + 1
    while col <= ws.max_column and _text(_val(ws, 3, col)) != "합계":
        m = _month_of(_val(ws, 4, col))
        if m is None:
            break
        months.append(m)
        col += 1
    if _text(_val(ws, 3, col)) != "합계":
        raise ToolError("인력 현황 머리 행 불일치 — 월 열 뒤 「합계」 열 필요")
    c_note = col + 2
    people = []
    for r in range(PEOPLE_FIRST_ROW, ws.max_row + 1):
        if _text(_val(ws, r, 1)) == "합계":
            break
        base = [_val(ws, r, c) for c in range(2, 9)]
        mm = {}
        for i, m in enumerate(months):
            x = _number(_val(ws, r, len(PEOPLE_HEAD) + 1 + i))
            if x is not None:
                mm[m] = x
        note = _val(ws, r, c_note)
        if all(x is None for x in base) and not mm and note is None:
            continue
        people.append({"소속": _text(base[0]), "구분": _text(base[1]), "역할": _text(base[2]), "등급": _text(base[3]),
                       "이름": _text(base[4]), "투입일": _date_text(base[5]), "철수일": _date_text(base[6]),
                       "mm": mm, "비고": _text(note)})
    return months, people


def read_history(wb):
    """시트 「개정이력」 → history(최신이 맨 위). 스킬이 적은 「최초 작성」 한 줄뿐이거나 빈 시트면 None(입력에 history 가 없던 파일).

    시트에 구분 열이 없어 구분은 추정한다 — 맨 처음 줄 = 최초작성 · 변경 내용이 「승인」으로 시작하는 줄 = 승인 · 그 밖 = 수정.
    """
    ws = _sheet(wb, HISTORY_SHEET)
    if ws is None:
        return None
    rows = []
    for r in range(HISTORY_FIRST_ROW, ws.max_row + 1):
        ver, day, who, what = (_val(ws, r, c) for c in range(1, 5))
        if ver is None and day is None and who is None and what is None:
            continue
        rows.append((_text(ver).strip(), _date_text(day), _text(who).strip(), _text(what).strip()))
    if not rows or (len(rows) == 1 and rows[0][3] == SKILL_FIRST_NOTE):
        return None
    out = []
    for n, (ver, day, who, what) in enumerate(rows):
        kind = "최초작성" if n == 0 else ("승인" if what.startswith("승인") else "수정")
        out.append({"버전": ver, "개정일자": day, "구분": kind, "개정 내용": what, "작성자": who})
    out.reverse()
    return out


def read_xlsx(path):
    """이 도구가 만든 xlsx 를 입력 dict 로 되돌린다. (입력 dict, 알림 문구 목록).

    이슈 관리 대장 · 인력 현황 시트가 있으면 통합 입력(wbs 는 객체로 내장), 없으면 WBS 입력이다.
    공휴일 시트가 지금의 자동 계산 결과와 같으면 holidays 키를 적지 않는다(기간을 바꿔 다시 만들 때 새 기간의 공휴일이 계산되게).
    다르면 시트 값을 holidays 로 적는다(0일 포함 · 고정값) — 고정이 필요하면 되읽은 입력에 --pin-holidays 를 다시 쓴다.
    """
    openpyxl = need_openpyxl()
    p = resolve_path(path)
    if not p.is_file():
        raise ToolError("xlsx 파일 부재 — %s" % p)
    try:
        wb = openpyxl.load_workbook(str(p))
    except Exception as e:
        raise ToolError("xlsx 열기 실패 — %s (%s)" % (p.name, type(e).__name__))
    ws = _sheet(wb, WBS_SHEET)
    if ws is None:
        raise ToolError("%s: WBS 시트 부재 — 이 도구로 만든 xlsx 형식과 불일치" % p.name)
    project, notes = read_project(wb)
    history = read_history(wb)
    hol = read_holidays(wb)
    wbs = {"optional_columns": [n for n, c in zip(OPTIONAL_COLUMNS, (7, 8, 9)) if not _col_hidden(ws, c)],
           "tasks": read_tasks(ws, [parse_date(h if isinstance(h, str) else h[0]) for h in (hol or [])])}
    if hol is not None:
        auto, _, msg = holiday_pairs({"project": project})
        same = not msg and sorted(h if isinstance(h, str) else h[0] for h in hol) == sorted(d.isoformat() for d, _n in auto)
        if (hol or not msg) and not same:    # 자동 계산과 다른 공휴일 시트 — 시트 값(0일 포함)을 고정값으로 남긴다
            wbs["holidays"] = hol
            if not msg:
                notes.append("공휴일 시트(%d일)와 지금 계산값(%d일) 차이 — 시트 값을 holidays 로 기록(새로 계산하려면 holidays 키 삭제)"
                             % (len(hol), len(auto)))
    isu, ppl = _sheet(wb, ISSUE_SHEET), _sheet(wb, PEOPLE_SHEET)
    if isu is None and ppl is None:
        data = {"project": project}
        if history:
            data["history"] = history
        data.update(wbs)
        return data, notes
    months, people = read_people(ppl) if ppl is not None else ([], [])
    issues, swapped = read_issues(isu) if isu is not None else ([], 0)
    if swapped:
        notes.append("옛 값 이름 %d칸 새 값으로 변환(높음 → 상 · 중간 → 중 · 낮음 → 하)" % swapped)
    data = {"project": project}
    if history:
        data["history"] = history
    data["wbs"] = wbs
    if months:
        data["months"] = months
    data["issues"] = issues
    data["people"] = people
    return data, notes


# ------------------------------------------------------------------ 명령

def _gate(data, kind, force):
    """생성 전 점검 — 지적이 있으면 목록을 보여 주고 멈춘다(--force 면 계속)."""
    found = check_input(data, kind)
    if not found:
        return True
    for line in found:
        print(line, file=sys.stderr)
    if force:
        warn("점검 지적 %d건 무시(--force)" % len(found))
        return True
    print("[중단] 점검 지적 %d건 — 입력 수정 뒤 재실행 · 무시하고 진행은 --force" % len(found), file=sys.stderr)
    return False


def swap_legacy_levels(data):
    """통합 입력에 남은 옛 값 이름(영향도 · 긴급도 · 우선순위)을 새 값 이름으로 바꾼다 — 읽어 들인 dict 만 바꾸고 입력 파일은 그대로. 바꾼 칸 수.

    점검은 옛 값 이름을 지적하므로 여기서 바뀌는 것은 --force 로 넘어온 입력뿐이다(옛 값 그대로 적으면 목록 밖 값이 되고 우선순위 수식이 「하」로 계산한다).
    """
    issues = data.get("issues")
    if not isinstance(issues, list):
        return 0
    n = 0
    for it in issues:
        if not isinstance(it, dict):
            continue
        for key in ("영향도", "긴급도", "우선순위"):
            v = it.get(key)
            new = LEGACY_LEVEL.get(nfc(v).strip()) if isinstance(v, str) else None
            if new:
                it[key] = new
                n += 1
    return n


def _post_notes(info):
    if info["cf_left"]:
        warn("조건부 서식의 다른 시트 참조 %d건 미변환(상대 참조) — 구글 시트 변환 뒤 확인 필요: %s"
             % (len(info["cf_left"]), " / ".join(info["cf_left"][:3])))
    if info["dv_cross"]:
        warn("데이터 확인의 다른 시트 참조 %d건 — 구글 시트 변환 뒤 확인 필요" % info["dv_cross"])
    return " · 구글 시트 호환 처리(조건부 서식 %d건 · 열 범위 %d곳 · 끊긴 이름 %d건) · 상위 상태 수식 %d행" % (
        info["cf_wrapped"], info["col_fixed"], info["names_dropped"], info["status_formulas"])


def html_renderer(kind):
    """HTML 판 생성 함수 — scripts/pm_ledger_html.py 를 이때 불러 render_wbs · render_ledger 를 찾아 돌려준다.

    --html 을 준 명령이 xlsx 를 만들기 전에 부른다 — 모듈이 없으면 아무것도 만들지 않고 멈추게.
    """
    here = str(Path(__file__).resolve().parent)
    if here not in sys.path:
        sys.path.insert(0, here)
    name = "render_wbs" if kind == "wbs" else "render_ledger"
    try:
        import pm_ledger_html
    except ImportError as e:
        if getattr(e, "name", None) in (None, "pm_ledger_html"):
            raise ToolError("HTML 생성 모듈 부재 — scripts/pm_ledger_html.py")
        raise ToolError("HTML 생성 모듈 불러오기 실패 — 패키지 부재: %s" % e.name)
    fn = getattr(pm_ledger_html, name, None)
    if not callable(fn):
        raise ToolError("HTML 생성 모듈에 %s 함수 부재" % name)
    return fn


def write_html(fn, data, out, base_dir, label):
    """HTML 판 생성 — HTML 모듈이 입력 오류로 던지는 InputError(ValueError)는 한 줄 오류로 바꾼다."""
    out = Path(out)
    try:
        fn(data, out, base_dir)
    except ValueError as e:
        raise ToolError("%s HTML 생성 실패 — %s" % (label, e))
    print("[완료] %s HTML — %s" % (label, out))


def _need_output(args):
    if not args.xlsx and not args.html and not args.pin_holidays:
        raise ToolError("출력 지정 필요 — --xlsx · --html 가운데 하나 이상(공휴일 고정만 할 때는 --pin-holidays)")


# ------------------------------------------------------------------ 공휴일 고정 (--pin-holidays)

def _skip_ws(text, i):
    n = len(text)
    while i < n and text[i] in " \t\r\n":
        i += 1
    return i


def _members(text, start):
    """text[start] 가 '{' 인 JSON 객체의 멤버 자리 — ([(키, 키 시작, 값 시작, 값 끝)], 닫는 중괄호 자리). JSON 으로 읽히는 글자에만 쓴다."""
    dec = json.JSONDecoder()
    out, i = [], _skip_ws(text, start + 1)
    while text[i] != "}":
        key, j = dec.raw_decode(text, i)
        v0 = _skip_ws(text, _skip_ws(text, j) + 1)       # 키 뒤 ':' 을 건너뛴 자리
        _v, v1 = dec.raw_decode(text, v0)
        out.append((key, i, v0, v1))
        i = _skip_ws(text, v1)
        if text[i] == ",":
            i = _skip_ws(text, i + 1)
    return out, i


def _indent_at(text, i):
    """i 자리가 그 줄의 첫 글자면 그 앞의 들여쓰기 글자, 아니면 None."""
    nl = text.rfind("\n", 0, i)
    if nl < 0:
        return None
    lead = text[nl + 1:i]
    return lead if not lead.strip(" \t") else None


def holidays_into_text(text, path, rows):
    """입력 JSON 글자에 holidays 멤버를 끼워 넣은 글자를 돌려준다 — 그 밖의 글자(키 순서 · 들여쓰기 · 줄 나눔)는 그대로 둔다.

    path = 대상 객체까지의 키 목록(WBS 입력 = [] · 통합 입력에 내장된 WBS = ["wbs"]). 자리 = tasks 멤버 앞, tasks 가 없으면 마지막 멤버 뒤.
    """
    start = _skip_ws(text, 0)
    root = _members(text, start)[0]
    unit = (_indent_at(text, root[0][1]) if root else None) or "  "
    for key in path:
        start = [m for m in _members(text, start)[0] if nfc(m[0]) == key][0][2]
    members, close = _members(text, start)
    items = [json.dumps(row, ensure_ascii=False) for row in rows]
    anchor = next((m for m in members if nfc(m[0]) == "tasks"), None)
    before = anchor is not None
    if anchor is None and members:
        anchor = members[-1]
    ind = _indent_at(text, anchor[1]) if anchor is not None else None
    if ind is None or not items:
        body = '"holidays": [%s]' % ", ".join(items)
    else:
        body = '"holidays": [\n%s\n%s]' % (",\n".join(ind + unit + x for x in items), ind)
    if anchor is None:                       # 멤버가 없는 객체
        return text[:close] + body + text[close:]
    sep = ", " if ind is None else ",\n" + ind
    if before:
        return text[:anchor[1]] + body + sep + text[anchor[1]:]
    return text[:anchor[3]] + sep + body + text[anchor[3]:]


def _replace_text(path, text):
    """글자 파일을 통째로 바꿔 쓴다 — 임시 파일에 쓴 뒤 바꿔치기(쓰다 멈춰도 원본이 남게). UTF-8 · 줄 끝 LF."""
    p = Path(path)
    tmp = p.with_name(p.name + ".tmp")
    try:
        write_text(tmp, text)
        os.replace(str(tmp), str(p))
    except OSError as e:
        _unlink(tmp)
        raise ToolError("입력 파일 쓰기 실패 — %s: %s" % (p, e.strerror or e))


def write_holidays(target, path, rows):
    """입력 파일(target)의 WBS 입력 객체에 holidays 를 적어 넣는다. 다시 썼으면 True.

    다른 글자는 그대로 두는 끼워 넣기가 원칙이다. 끼워 넣은 글자가 기대한 내용으로 읽히지 않으면(또는 holidays 키가 목록 아닌 값으로 이미 있으면)
    파일 전체를 들여쓰기 2칸으로 다시 쓴다.
    """
    try:
        with open(str(target), "r", encoding="utf-8-sig") as f:
            text = f.read()
        want = json.loads(text)
        holder = want
        for key in path:
            holder = holder[key]
        fresh = "holidays" not in holder
        holder["holidays"] = rows
    except (OSError, ValueError, KeyError, TypeError) as e:
        raise ToolError("공휴일 고정 불가 — 입력 파일 읽기 실패: %s (%s)" % (target, type(e).__name__))
    new = None
    if fresh:
        try:
            new = holidays_into_text(text, path, rows)
            if json.loads(new) != want:
                new = None
        except (ValueError, IndexError, KeyError, TypeError):
            new = None
    if new is None:
        _replace_text(target, json.dumps(want, ensure_ascii=False, indent=2) + "\n")
        return True
    _replace_text(target, new)
    return False


def pin_holidays(src, data, kind):
    """--pin-holidays — 입력에 holidays 가 없으면 지금 계산한 공휴일을 입력 파일에 적어 넣고 data 에도 채운다(패키지 판이 달라도 같은 산출물).

    통합 입력의 wbs 가 파일 경로면 그 WBS 입력 파일에 적는다(H-4 와 한 벌). 이미 holidays 목록이 있으면 파일을 그대로 두고 그 값을 쓴다.
    """
    wbs = data if kind == "wbs" else data.get("wbs")
    if not isinstance(wbs, dict):
        raise ToolError("wbs — WBS 입력 부재")
    if isinstance(wbs.get("holidays"), list):
        print("[완료] 공휴일 고정값 유지 — 입력의 holidays %d일 사용 · 입력 파일 변경 0건" % len(holiday_pairs(wbs)[0]))
        return
    target, path, outer = Path(src), [], None
    if kind == "ledger":
        raw = read_json(src).get("wbs")
        if isinstance(raw, str):
            target = resolve_path(Path(src).parent / raw)
        else:
            path = ["wbs"]
        outer = data.get("project") if isinstance(data.get("project"), dict) and data.get("project") else None
    s, e = _period(wbs, outer)
    if not s:
        raise ToolError("공휴일 고정 불가 — project.start · project.end 날짜(YYYY-MM-DD) 필요")
    pairs, why = _package_pairs(s, e)
    if why:
        raise ToolError("공휴일 고정 불가 — holidays 패키지 %s%s" % (why, "(설치: pip install holidays)" if why == "부재" else ""))
    rows = [[d.isoformat(), name] for d, name in pairs]
    rewritten = write_holidays(target, path, rows)
    wbs["holidays"] = rows
    print("[완료] 공휴일 고정 — %s · holidays %d일 기록(%s ~ %s)%s"
          % (target, len(rows), s, e, " · 파일 전체 재기록(들여쓰기 2칸)" if rewritten else ""))


def _note_drift(data, kind):
    """입력에 고정한 공휴일이 지금 계산값과 다르면 stderr 에 [주의] 한 줄(점검 지적 아님 · 종료 코드에 영향 없음)."""
    if kind == "ledger":
        w = data.get("wbs")
        outer = data.get("project") if isinstance(data.get("project"), dict) and data.get("project") else None
    else:
        w, outer = data, None
    note = holiday_drift(w, outer) if isinstance(w, dict) else ""
    if note:
        print("[주의] %s" % note, file=sys.stderr)


def cmd_wbs(args):
    _need_output(args)
    src = resolve_path(args.input)
    data = load_input(src)
    kind = kind_of(data)
    if kind != "wbs":
        raise ToolError("WBS 입력 형식 불일치 — " + ("통합관리대장 입력은 ledger 명령 사용" if kind == "ledger" else "tasks 키 필요"))
    html_fn = html_renderer("wbs") if args.html else None
    if not _gate(data, "wbs", args.force):
        return 1
    if args.pin_holidays:
        pin_holidays(src, data, "wbs")
    n_hol, msg = fill_holidays(data)
    if msg:
        warn(msg)
    _note_drift(data, "wbs")
    if args.xlsx:
        wb, info = make_wbs_workbook(data)
        out = save_workbook(wb, args.xlsx)
        print("[완료] WBS xlsx — %s · 작업 %d행 · 공휴일 %d일%s" % (out, info["tasks"], n_hol, _post_notes(info)))
    if html_fn is not None:
        write_html(html_fn, data, args.html, src.resolve().parent, "WBS")
    return 0


def cmd_ledger(args):
    _need_output(args)
    src = resolve_path(args.input)
    data = load_input(src)
    kind = kind_of(data)
    if kind != "ledger":
        raise ToolError("통합관리대장 입력 형식 불일치 — " + ("WBS 입력은 wbs 명령 사용" if kind == "wbs" else "wbs · issues · people 키 필요"))
    html_fn = html_renderer("ledger") if args.html else None
    if not _gate(data, "ledger", args.force):
        return 1
    if not isinstance(data.get("wbs"), dict):
        raise ToolError("wbs — WBS 입력 부재")
    swapped = swap_legacy_levels(data)
    if swapped:
        print("[주의] 옛 값 이름 %d칸 새 값으로 변환(높음 → 상 · 중간 → 중 · 낮음 → 하) · 입력 파일 변경 0건" % swapped, file=sys.stderr)
    if args.pin_holidays:
        pin_holidays(src, data, "ledger")
    outer = data.get("project") if isinstance(data.get("project"), dict) and data.get("project") else None
    n_hol, msg = fill_holidays(data["wbs"], outer)
    if msg:
        warn(msg)
    _note_drift(data, "ledger")
    if args.xlsx:
        wb, info = make_ledger_workbook(data)
        out = save_workbook(wb, args.xlsx)
        print("[완료] 통합관리대장 xlsx — %s · 작업 %d행 · 이슈 %d건 · 인력 %d명 · 공휴일 %d일%s"
              % (out, info["tasks"], info["issues"], info["people"], n_hol, _post_notes(info)))
    if html_fn is not None:
        write_html(html_fn, data, args.html, src.resolve().parent, "통합관리대장")
    return 0


def cmd_read(args):
    data, notes = read_xlsx(args.xlsx)
    for n in notes:
        print("[주의] %s" % n, file=sys.stderr)
    text = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    if not args.output:
        sys.stdout.write(text)
        return 0
    write_text(args.output, text)
    if "wbs" in data:
        print("[완료] 통합관리대장 입력 JSON — %s · 작업 %d행 · 이슈 %d건 · 인력 %d명"
              % (args.output, len(data["wbs"]["tasks"]), len(data["issues"]), len(data["people"])))
    else:
        print("[완료] WBS 입력 JSON — %s · 작업 %d행" % (args.output, len(data["tasks"])))
    return 0


def cmd_check(args):
    data = load_input(args.input)
    kind = kind_of(data)
    found = check_input(data, kind)
    for line in found:
        print(line)
    _note_drift(data, kind)
    print("[점검] %s 입력 — 지적 %d건" % ("WBS" if kind == "wbs" else "통합관리대장", len(found)))
    return 1 if found else 0


class _Help(argparse.RawDescriptionHelpFormatter):
    def add_usage(self, usage, actions, groups, prefix=None):
        return super().add_usage(usage, actions, groups, "사용법: " if prefix is None else prefix)


def _arg_error_text(message):
    """argparse 의 영문 오류를 한 줄 우리말로 — 판마다 문구가 달라 자주 나오는 꼴만 옮기고 나머지는 그대로 둔다."""
    for pat, text in ((r"the following arguments are required: (.+)", "필수 인자 부재: %s"),
                      (r"unrecognized arguments: (.+)", "알 수 없는 인자: %s"),
                      (r"invalid choice: '?([^' ]+)'?", "알 수 없는 명령: %s"),
                      (r"argument ([^:]+): expected .+", "값 필요: %s")):
        m = re.search(pat, message)
        if m:
            return text % m.group(1)
    return message


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, "[ERROR] 인자 오류 — %s · 도움말: %s --help\n" % (_arg_error_text(message), self.prog))


def _ko(p):
    p._positionals.title = "위치 인자"
    p._optionals.title = "선택 인자"
    p.add_argument("-h", "--help", action="help", help="도움말 표시 후 종료")
    return p


EPILOG = """예시:
  python scripts/pm_ledger.py check  wbs.data.json
  python scripts/pm_ledger.py wbs    wbs.data.json    --xlsx TCM-PM-WBS-v0.1-20261203.xlsx
  python scripts/pm_ledger.py wbs    wbs.data.json    --pin-holidays
  python scripts/pm_ledger.py ledger ledger.data.json --xlsx TCM-PM-통합관리대장-v0.1-20261203.xlsx --html TCM-PM-통합관리대장-v0.1-20261203.html
  python scripts/pm_ledger.py read   TCM-PM-통합관리대장-v0.1-20261203.xlsx -o ledger.data.json

종료 코드: 0 정상 · 1 점검 지적 · 2 잘못된 입력 · 실행 오류
xlsx 는 구글 드라이브에 올려 구글 스프레드시트로 변환해 쓰는 파일(엑셀에서도 그대로 사용 가능)
공휴일 = 입력의 holidays 우선 · 없으면 holidays 패키지 계산 · --pin-holidays = 계산값을 입력 파일에 고정(패키지 판이 달라도 같은 산출물)
값 이름 = 영향도 · 긴급도 상 · 중 · 하 / 우선순위 긴급 · 상 · 중 · 하(옛 값 높음 · 중간 · 낮음 = read · --force 생성은 새 값으로 변환 · check 는 새 값 안내)"""


def build_parser():
    ap = _Parser(prog="pm_ledger.py", formatter_class=_Help, add_help=False, epilog=EPILOG,
                 description="H-4 WBS · H-5 통합관리대장 — 구글 시트 호환 xlsx 생성 · xlsx → 입력 JSON · 입력 점검")
    _ko(ap)
    sub = ap.add_subparsers(dest="cmd", title="명령")

    def add(name, text, fn):
        p = _ko(sub.add_parser(name, help=text, description=text, formatter_class=_Help, add_help=False))
        p.set_defaults(fn=fn)
        return p

    for name, text, fn in (("wbs", "WBS 생성 — WBS 입력(JSON) → xlsx · HTML", cmd_wbs),
                           ("ledger", "통합관리대장 생성 — 통합 입력(JSON) → xlsx · HTML", cmd_ledger)):
        p = add(name, text, fn)
        p.add_argument("input", metavar="입력.json", help="입력 JSON 경로")
        p.add_argument("--xlsx", metavar="경로", help="구글 시트 호환 xlsx 출력 경로")
        p.add_argument("--html", metavar="경로", help="문서형 HTML 출력 경로(scripts/pm_ledger_html.py 사용)")
        p.add_argument("--pin-holidays", dest="pin_holidays", action="store_true",
                       help="공휴일 고정 — 입력에 holidays 가 없으면 계산값을 입력 파일에 기록(이미 있으면 그 값 사용)")
        p.add_argument("--force", action="store_true", help="점검 지적 무시 후 생성")
    p = add("read", "xlsx → 입력 JSON 복원(구글 시트에서 고쳐 내려받은 xlsx 포함)", cmd_read)
    p.add_argument("xlsx", metavar="파일.xlsx", help="이 도구가 만든 xlsx 경로")
    p.add_argument("-o", "--output", metavar="결과.json", help="결과 JSON 경로(생략 시 표준 출력)")
    p = add("check", "입력 점검 — 종류(WBS · 통합관리대장)는 키로 판별 · 지적 시 종료 코드 1", cmd_check)
    p.add_argument("input", metavar="입력.json", help="입력 JSON 경로")
    return ap


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    sys.modules.setdefault("pm_ledger", sys.modules[__name__])   # HTML 모듈이 import pm_ledger 로 같은 모듈을 쓰게
    ap = build_parser()
    args = ap.parse_args(argv)
    if not getattr(args, "cmd", None):
        print("[ERROR] 명령 필요 — wbs · ledger · read · check 가운데 하나 · 도움말: %s --help" % ap.prog, file=sys.stderr)
        return 2
    try:
        return args.fn(args)
    except ToolError as e:
        print("[ERROR] %s" % e, file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("[ERROR] 사용자 중단", file=sys.stderr)
        return 2
    except Exception as e:                   # 잘못된 입력은 한 줄 오류로 — 자세한 경로는 PM_LEDGER_DEBUG=1
        if os.environ.get("PM_LEDGER_DEBUG"):
            raise
        print("[ERROR] 예기치 못한 오류 — %s: %s" % (type(e).__name__, e), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
