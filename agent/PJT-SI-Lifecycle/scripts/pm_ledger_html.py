#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""H-4 WBS · H-5 통합관리대장 → 문서형 HTML (자기완결 단일 파일)

그 시점의 현황(일정 · 이슈 · 인력)을 읽기 좋게 보여 주는 스냅샷 문서를 만든다. 엑셀 판(scripts/pm_ledger.py)과
같은 입력(JSON)을 읽고, 계산은 wbs-generator 스킬의 수식(.claude/skills/wbs-generator/scripts/build_wbs.py)을 그대로 따른다.
상위 행 · 전체의 상태만 엑셀 판 후처리 수식(pm_ledger.status_formula)과 같은 하위 상태 판정이다.
골격 · 표지 · 장 탭 · 목차 · head 의 revision 메타와 수정 이력 주석은 scripts/build_doc.py 가 만든다(같은 문서형 골격).
스타일 = templates/prd-trace/assets/base.css + templates/communication/ledger.css(일정표 막대 같은 전용 부품)

모듈로 쓸 때
  render_wbs(data, out_path, base_dir=None)      data = WBS 입력 dict
  render_ledger(data, out_path, base_dir=None)   data = 통합 입력 dict (data["wbs"] = WBS 입력 dict)
  compute_wbs(data) · compute_ledger(data)       계산 결과 dict (엑셀 판과 수치를 맞춰 볼 때)
  check_wbs(data) · check_ledger(data)           계산 · 표시에 영향을 주는 입력 지적 목록
  build_wbs_html(data) · build_ledger_html(data) HTML 문자열만 (파일을 쓰지 않는다)
  잘못된 입력은 InputError(ValueError)를 던진다.
단독 실행(시험용)
  python scripts/pm_ledger_html.py wbs    입력.json -o 결과.html
  python scripts/pm_ledger_html.py ledger 입력.json -o 결과.html [--calc 계산.json] [--check]
  종료 코드: 0 정상 · 1 점검 지적 있음(파일은 만든다) · 2 입력 오류

입력
  WBS  = project{name, code, service, start, end, author, author_date, version, base_date}
         + tasks[{level(1~3), name, 담당자, 산출물, 시작일, 종료일, 진척율(0~1), 상태, 비고}]
         + holidays(선택 — 있으면 그 값이 고정값 · 없으면 holidays 패키지 계산)
  통합 = project + wbs(WBS 입력 또는 그 파일의 상대 경로) + months(선택) + issues[...] + people[...]
         issues[].영향도 · 긴급도 = 상 · 중 · 하 / 우선순위 = 긴급 · 상 · 중 · 하 (옛 값 이름 높음 · 중간 · 낮음은 점검이 새 값과 함께 알린다)
  선택 키
    headlines{키: 문구}   장 헤드라인 교체. WBS 문서 = summary · schedule · tasks · calc / 통합 = summary · wbs · issues · people
    history[{버전, 개정일자, 구분, 개정 내용, 작성자}]   개정 이력 행(없으면 최초작성 한 줄)
    project.state(상태 · 기본 작성) · project.scope(공유 범위 · 기본 내부)
계산 결과의 행 키는 엑셀 판의 열 이름과 같다(진행일 · 총작업량 · 목표작업량 · 실작업량 · 목표진척율 · 진척율 · 상태).
Python 3.9 호환 · 의존 패키지 = holidays(없으면 경고 뒤 공휴일 없이 계산)
"""
import argparse
import datetime
import html
import json
import re
import sys
import unicodedata
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
LEDGER_CSS = ROOT / "templates" / "communication" / "ledger.css"

if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import build_doc  # noqa: E402 — 같은 폴더의 문서형 생성 도구. 골격 조립과 표기 함수를 그대로 쓴다

try:
    import holidays as _holidays
except Exception:  # 패키지가 없거나 깨져 있으면 경고만 내고 공휴일 없이 계산한다
    _holidays = None

__all__ = ["InputError", "compute_wbs", "compute_ledger", "check_wbs", "check_ledger", "normalize_ledger", "load_input",
           "build_wbs_html", "build_ledger_html", "render_wbs", "render_ledger", "networkdays"]

WBS_STATUS = ("대기", "진행중", "고객검토", "수정반영", "완료", "보류")
ISSUE_STATUS = ("대기", "검토중", "진행중", "보류", "완료")
RUNNING = ("진행중", "고객검토", "수정반영", "검토중")
LEVELS3 = ("상", "중", "하")
PRIORITY = ("긴급", "상", "중", "하")
LEGACY_LEVEL = {"높음": "상", "중간": "중", "낮음": "하"}   # 옛 값 이름 → 새 값 이름(점검이 새 값을 알려 줄 때 쓴다)
CONSTITUTION_DAY_FROM = 2026    # 제헌절(7/17)을 다시 공휴일로 세는 첫 해 — 근거는 _kr_holiday_pairs 의 주석
AUTO_MARK = "_holidays_auto"    # 진입점(pm_ledger.py)이 이번 실행에서 패키지로 계산해 채운 공휴일이라는 표식
WEEKDAY = "월화수목금토일"
XLSX_WBS_FIRST_ROW, XLSX_ISSUE_FIRST_ROW, XLSX_PEOPLE_FIRST_ROW = 7, 4, 5  # 엑셀 판의 첫 자료 행(수치를 맞춰 볼 때 쓰는 참고값)
TOKEN = "@@PMLEDGERBLOCK%d@@"
PRINT_W = 936   # 인쇄 본문 폭(px) = A4 가로 297mm − 쪽 여백 12mm × 2 − 본문 좌우 여백 48px × 2 (ledger.css @page 와 한 쌍)
TRACK_W = 520   # 일정표 눈금 라벨을 넣을지 가늠할 때 쓰는 막대 영역 폭(px) — 가장 좁을 때(표 최소 폭 760 − 이름 칸 176 − 진척률 칸 56)보다 조금 작게

HEADLINES = {
    "wbs": [("summary", "진척 요약", "계획과 실적을 단계마다 나란히 보는 진척 현황"),
            ("schedule", "일정표", "작업 기간 위에 진행분을 겹쳐 보는 일정표"),
            ("tasks", "작업 목록", "말단 작업의 일정과 진척만 적는 작업 목록"),
            ("calc", "계산 기준", "진척률을 평일 수로 환산하는 계산 기준")],
    "ledger": [("summary", "현황 요약", "일정 · 이슈 · 인력을 한 화면에서 보는 프로젝트 현황"),
               ("wbs", "WBS", "작업 기간 위에 진행분을 겹쳐 보는 일정표"),
               ("issues", "이슈 관리 대장", "요청부터 조치까지 한 줄로 따라가는 이슈 대장"),
               ("people", "인력 현황", "투입 시점과 월별 투입량을 함께 보는 인력 현황")],
}


class InputError(ValueError):
    """입력이 잘못됐을 때 — 단독 실행에서는 한 줄 오류와 종료 코드 2"""


# ───────────────────────────── 값 다루기 ─────────────────────────────

def _nfc(o):
    """입력을 복사하면서 글자를 NFC 로 맞춘다(macOS 에서 온 한글 키 · 값도 같은 글자로 비교되게)"""
    if isinstance(o, str):
        return unicodedata.normalize("NFC", o)
    if isinstance(o, dict):
        return dict((_nfc(k) if isinstance(k, str) else k, _nfc(v)) for k, v in o.items())
    if isinstance(o, (list, tuple)):
        return [_nfc(v) for v in o]
    return o


def _s(v):
    return "" if v is None else str(v).strip()


def _date(v, where=""):
    """YYYY-MM-DD 문자열 · date · datetime → date. 빈 값은 None"""
    if v is None or v == "":
        return None
    if isinstance(v, datetime.datetime):
        return v.date()
    if isinstance(v, datetime.date):
        return v
    s = str(v).strip()
    if not s:
        return None
    try:
        return datetime.datetime.strptime(s[:10], "%Y-%m-%d").date()
    except ValueError:
        raise InputError("%s 날짜 형식 오류(YYYY-MM-DD 필요): %s" % (where or "날짜", s))


def _iso(d):
    return d.isoformat() if d else None


def _num(v, where=""):
    """숫자 · 숫자 문자열 → float. 빈 값은 None"""
    if v is None or v == "" or isinstance(v, bool):
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        raise InputError("%s 숫자 형식 오류: %s" % (where or "숫자", v))


def _is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _r(x):
    """계산 결과에 싣는 실수 — 소수 열째 자리에서 맞춘다(0.3 + 0.6 = 0.8999999999999999 같은 이진 오차 정리)"""
    return None if x is None else round(float(x), 10)


def _dict(v, where):
    if v is None:
        return {}
    if not isinstance(v, dict):
        raise InputError("%s 형식 오류 — 객체 필요" % where)
    return v


def _list(v, where):
    if v is None:
        return []
    if not isinstance(v, list):
        raise InputError("%s 형식 오류 — 배열 필요" % where)
    return v


def _fix(v, digits=1):
    """소수 자리 고정 표기 — 엑셀 표시 형식(0.0)처럼 5 는 올린다"""
    q = Decimal(1).scaleb(-digits)
    d = Decimal(repr(round(float(v), 10))).quantize(q, rounding=ROUND_HALF_UP)
    s = format(d, "f")
    return s[1:] if s.startswith("-") and float(s) == 0 else s


def _pct(x):
    return "-" if x is None else _fix(x * 100) + "%"


def _css_pct(x):
    """0 ~ 100 값 → CSS 길이(소수 셋째 자리까지)"""
    s = ("%.3f" % x).rstrip("0").rstrip(".")
    return (s if s not in ("", "-0") else "0") + "%"


def _md(d):
    return "%d/%d" % (d.month, d.day)


def networkdays(start, end, hol):
    """평일(월 ~ 금) 가운데 공휴일을 뺀 일수, 양 끝 포함 — 엑셀 NETWORKDAYS · 스킬의 networkdays 와 같은 값"""
    if not start or not end or end < start:
        return 0
    n, d, one = 0, start, datetime.timedelta(days=1)
    while d <= end:
        if d.weekday() < 5 and d not in hol:
            n += 1
        d += one
    return n


def _kr_holiday_pairs(kr, start, end):
    """holidays 패키지의 대한민국 공휴일(날짜 → 명칭) → 기간 안 [(date, 명칭)] (날짜순). 엑셀 판 진입점(pm_ledger.kr_holiday_pairs)과 같은 규칙:
    제헌절(7/17)은 2025년까지 스킬 규칙대로 빼고 2026년부터는 빼지 않는다 · 패키지가 옛 판이라 2026년 이후 7/17 이 없으면 「제헌절」로 채운다"""
    # 근거: 제헌절(7/17) 2026년부터 다시 공휴일 — 2026-01-29 「공휴일에 관한 법률」 개정 의결 · 2026-02-03 인사혁신처 발표
    found = {}
    for d in kr:
        name = str(kr[d])
        if d.year < CONSTITUTION_DAY_FROM and ("제헌절" in name or "Constitution Day" in name):
            continue
        found[d] = name
    for y in range(max(start.year, CONSTITUTION_DAY_FROM), end.year + 1):
        d = datetime.date(y, 7, 17)
        if d not in found:
            found[d] = "제헌절"
    return [(d, found[d]) for d in sorted(found) if start <= d <= end]


def _package_holidays(start, end):
    """holidays 패키지의 기간 안 대한민국 공휴일(한글 명칭 · 규칙은 _kr_holiday_pairs). 패키지가 없으면 None — 엑셀 판 진입점과 같은 목록"""
    if _holidays is None:
        return None
    years = list(range(start.year, end.year + 1))
    try:
        kr = _holidays.SouthKorea(years=years, language="ko")   # 명칭 언어 고정 — 실행 환경(LANG)에 따라 달라지지 않게
    except TypeError:                                            # language 인자가 없는 옛 판
        kr = _holidays.SouthKorea(years=years)
    return _kr_holiday_pairs(kr, start, end)


def _holiday_pairs(data, start, end):
    """(날짜, 명칭) 목록 · 출처 · 경고. 입력에 holidays 목록이 있으면 그 값(고정값 · 빈 목록이면 0일), 없으면 holidays 패키지의 기간 안 공휴일.
    출처 = "input"(입력 고정값) · "package"(패키지 계산 — 진입점이 이번 실행에서 계산해 채워 넣은 값 포함) · "none"(패키지 없음).
    입력값의 출처는 설치된 패키지와 견주지 않는다 — 패키지 판이 달라도 같은 문서가 나오게"""
    given = data.get("holidays")
    if isinstance(given, list) or given:
        pairs, seen = [], set()
        for k, h in enumerate(_list(given, "holidays")):
            where = "holidays[%d]" % k
            if isinstance(h, (list, tuple)):
                if not h:
                    raise InputError("%s 형식 오류 — 날짜 필요" % where)
                d, name = _date(h[0], where), _s(h[1]) if len(h) > 1 else ""
            else:
                d, name = _date(h, where), ""
            if not d:
                raise InputError("%s 형식 오류 — 날짜 필요" % where)
            if d not in seen:                        # 같은 날짜가 두 번 오면 앞의 것만
                seen.add(d)
                pairs.append((d, name))
        pairs.sort(key=lambda p: p[0])
        return pairs, "package" if data.get(AUTO_MARK) else "input", []
    try:
        auto = _package_holidays(start, end)
    except Exception as e:      # 패키지 판이 달라 목록을 만들지 못할 때
        return [], "none", ["holidays 패키지 호출 실패(%s) — 공휴일 0일로 계산" % e.__class__.__name__]
    if auto is None:
        return [], "none", ["holidays 패키지 부재 — 공휴일 0일로 계산(설치: pip install holidays)"]
    return auto, "package", []


# ───────────────────────────── 계산: WBS ─────────────────────────────

def _target_ratio(start, end, base, hol):
    """목표 작업량 가중치 — 기준일 < 시작 0 · 기준일 ≥ 종료 1 · 그 사이 평일수(시작 ~ 기준일) ÷ 평일수(시작 ~ 종료)"""
    if not start or not end:
        return 0.0
    if base < start:
        return 0.0
    if base >= end:
        return 1.0
    den = networkdays(start, end, hol)
    return networkdays(start, base, hol) / float(den) if den else 0.0


def _auto_status(v):
    """말단 작업의 상태 추정 — 진척률 100% 이상 완료 · 0% 초과 진행중 · 그 밖 대기(스킬과 같은 규칙)"""
    return "완료" if v >= 1 else ("진행중" if v > 0 else "대기")


def _rollup_status(values):
    """상위 행 · 전체의 상태 — 하위 행 상태 목록으로 판정한다. 엑셀 판 수식(pm_ledger.status_formula)과 같은 순서:
    전부 완료 = 완료 · 전부 보류 = 보류 · 대기와 보류뿐(빈 값 포함) = 대기 · 그 밖 = 진행중"""
    vals = list(values)
    if vals and all(v == "완료" for v in vals):
        return "완료"
    if vals and all(v == "보류" for v in vals):
        return "보류"
    if all(v in ("대기", "보류") for v in vals if v):
        return "대기"
    return "진행중"


def compute_wbs(data, base_date=None):
    """WBS 입력 → 계산 결과 dict. 스킬(build_wbs.py)의 compute_structure 와 셀 수식을 옮긴 것이다 — 상위 행 · 전체의 상태만
    엑셀 판 후처리 수식(pm_ledger.status_formula)과 같은 하위 상태 판정(_rollup_status)이다.

    rows[i] = 입력 tasks[i] 의 계산 결과. 작업량 · 진척율은 반올림하지 않은 실수다(표시 자리는 HTML 쪽에서 맞춘다).
    base_date 를 주면 project.base_date 대신 그 날짜를 기준일로 쓴다(통합관리대장이 문서 전체의 기준일을 하나로 맞출 때).
    """
    data = _nfc(data)
    if not isinstance(data, dict):
        raise InputError("WBS 입력 형식 오류 — 객체 필요")
    proj = _dict(data.get("project"), "project")
    start, end = _date(proj.get("start"), "project.start"), _date(proj.get("end"), "project.end")
    if not start or not end:
        raise InputError("project.start · project.end 필수(YYYY-MM-DD)")
    if end < start:
        raise InputError("project.end(%s) 가 project.start(%s) 보다 앞선 날짜" % (end, start))
    base = _date(base_date, "base_date") or _date(proj.get("base_date"), "project.base_date") or datetime.date.today()
    tasks = _list(data.get("tasks"), "tasks")
    pairs, hol_src, warnings = _holiday_pairs(data, start, end)
    hol = set(d for d, _ in pairs)

    n = len(tasks)
    levels = []
    for i, t in enumerate(tasks):
        if not isinstance(t, dict):
            raise InputError("tasks[%d] 형식 오류 — 객체 필요" % i)
        try:
            lv = int(t.get("level", 1))
        except (TypeError, ValueError):
            raise InputError("tasks[%d].level 형식 오류: %s" % (i, t.get("level")))
        if lv not in (1, 2, 3):
            raise InputError("tasks[%d].level %s — 1 ~ 3 범위 밖" % (i, lv))
        levels.append(lv)
    children = [[] for _ in range(n)]
    parent = [None] * n
    stack = []
    for i in range(n):
        while stack and stack[-1][0] >= levels[i]:
            stack.pop()
        if stack:
            children[stack[-1][1]].append(i)
            parent[i] = stack[-1][1]
        stack.append((levels[i], i))

    calc = [None] * n
    no_plan = 0
    for i in sorted(range(n), key=lambda k: levels[k], reverse=True):   # 깊은 레벨부터(하위 합산)
        t = tasks[i]
        where = "tasks[%d]" % i
        kids = children[i]
        if not kids:                                   # 말단 — 총 작업량 = 진행일, 실 작업량 = 총 × 진척율
            s, e = _date(t.get("시작일"), where + ".시작일"), _date(t.get("종료일"), where + ".종료일")
            raw = _num(t.get("진척율"), where + ".진척율") or 0.0
            if not (s and e) or e < s:
                no_plan += 1
            total = float(networkdays(s, e, hol))
            rate = round(raw, 4)                       # 엑셀 판이 셀에 적는 값(소수 넷째 자리)
            actual, est = total * rate, total * raw    # est = 상태 추정용(스킬의 _T)
        else:                                          # 상위 — 직속 자식 합 · 일정은 입력값 또는 자식의 최소 ~ 최대
            total = sum(calc[c]["total"] for c in kids)
            actual = sum(calc[c]["actual"] for c in kids)
            est = sum(calc[c]["est"] for c in kids)
            starts = [calc[c]["s"] for c in kids if calc[c]["s"]]
            ends = [calc[c]["e"] for c in kids if calc[c]["e"]]
            s = _date(t.get("시작일"), where + ".시작일") or (min(starts) if starts else None)
            e = _date(t.get("종료일"), where + ".종료일") or (max(ends) if ends else None)
            rate = actual / total if total else None
        target = total * _target_ratio(s, e, base, hol)
        if kids:                                       # 상위 — 그 아래 묶음의 모든 행(중간 묶음 포함) 상태로 판정 · 엑셀 판 수식의 범위와 같다
            last = i
            while last + 1 < n and levels[last + 1] > levels[i]:
                last += 1
            auto = _rollup_status(calc[c]["status"] for c in range(i + 1, last + 1))
        else:                                          # 말단 — 진척으로 추정(스킬과 같은 규칙)
            auto = _auto_status(est / total if total else 0)
        status = _s(t.get("상태")) or auto
        calc[i] = {"s": s, "e": e, "total": total, "target": target, "actual": actual, "est": est, "rate": rate,
                   "days": networkdays(s, e, hol) if (s and e) else None, "status": status}

    if no_plan:                                        # 점검 지적을 무시하고 만든 경우 — 엑셀 판은 이 행과 상위 행에 오류 값 · 음수를 보인다
        warnings.append("일정 없는(또는 종료일이 시작일보다 앞선) 말단 작업 %d건 — 작업량 0일 처리 · 엑셀 판과 수치 차이 발생 가능" % no_plan)

    rows = []
    a = c = d = 0
    for i, t in enumerate(tasks):
        lv, k = levels[i], calc[i]
        if lv == 1:
            a += 1
            c = d = 0
        elif lv == 2:
            c += 1
            d = 0
        else:
            d += 1
        leaf = not children[i]
        rows.append({
            "index": i, "xlsx_row": XLSX_WBS_FIRST_ROW + i, "no": ".".join(str(x) for x in (a, c, d)[:lv]),
            "level": lv, "name": _s(t.get("name")), "말단": leaf, "parent": parent[i], "children": children[i],
            "담당자": _s(t.get("담당자")), "산출물": _s(t.get("산출물")), "비고": _s(t.get("비고")),
            "시작일": _iso(k["s"]), "종료일": _iso(k["e"]), "진행일": k["days"],
            "총작업량": _r(k["total"]), "목표작업량": _r(k["target"]), "실작업량": _r(k["actual"]),
            "목표진척율": _r(k["target"] / k["total"]) if k["total"] else None, "진척율": _r(k["rate"]),
            "상태": k["status"], "상태입력": bool(_s(t.get("상태"))),
            "지연": bool(leaf and k["e"] and k["e"] < base and k["status"] != "완료"),
        })

    l1 = [i for i in range(n) if levels[i] == 1]
    o, p, q = (sum(calc[i][key] for i in l1) for key in ("total", "target", "actual"))
    rate = q / o if o else None
    leaves = [r for r in rows if r["말단"]]
    by_status = {}
    for r in leaves:
        by_status[r["상태"]] = by_status.get(r["상태"], 0) + 1
    return {
        "project": dict((key, _s(proj.get(key))) for key in ("name", "code", "service", "author", "version")),
        "start": _iso(start), "end": _iso(end), "base_date": _iso(base),
        "author_date": _iso(_date(proj.get("author_date"), "project.author_date")),
        "holiday_source": hol_src,
        "holidays": [{"date": _iso(d), "name": name, "요일": WEEKDAY[d.weekday()], "평일": d.weekday() < 5,
                      "기간안": start <= d <= end} for d, name in pairs],
        "rows": rows,
        "전체": {"기간": "%s ~ %s" % (_iso(start), _iso(end)), "진행일": networkdays(start, end, hol),
               "총작업량": _r(o), "목표작업량": _r(p), "실작업량": _r(q), "목표진척율": _r(p / o) if o else None,
               "진척율": _r(rate), "상태": _rollup_status(calc[i]["status"] for i in l1) if l1 else ""},
        "counts": {"작업": n, "단계": len(l1), "말단": len(leaves), "지연": sum(1 for r in rows if r["지연"]), "상태별": by_status},
        "지연작업": [r["index"] for r in rows if r["지연"]],
        "warnings": warnings,
    }


# ───────────────────────────── 계산: 통합관리대장 ─────────────────────────────

def _ledger_parts(data):
    """통합 입력 → (문서 project, WBS 입력). 바깥 project 가 있으면 WBS 도 그 값으로 계산하고, 없을 때만 WBS 쪽 project 를 쓴다"""
    if not isinstance(data, dict):
        raise InputError("통합관리대장 입력 형식 오류 — 객체 필요")
    outer = _dict(data.get("project"), "project")
    wbs_in = data.get("wbs")
    if isinstance(wbs_in, str):
        raise InputError("wbs 가 경로 문자열(%s) — normalize_ledger(data, base_dir) 로 먼저 읽어 넣기 필요" % wbs_in)
    if not isinstance(wbs_in, dict):
        raise InputError("wbs 필수 — WBS 입력 객체 필요")
    proj = outer or _dict(wbs_in.get("project"), "wbs.project")   # 표지 · 기간 · 기준일 = 바깥 project (엑셀 판과 같은 규칙)
    wbs = dict(wbs_in)
    wbs["project"] = proj
    return proj, wbs


def _derived_priority(impact, urgency):
    """엑셀 판 수식과 같은 판정 — 둘 다 비면 빈 값 · 한쪽이라도 상이면 상 · 중이면 중 · 그 밖 하"""
    if not impact and not urgency:
        return ""
    for level in LEVELS3[:2]:
        if level in (impact, urgency):
            return level
    return LEVELS3[2]


def _who(v):
    if isinstance(v, dict):
        return {"소속": _s(v.get("소속")), "업무": _s(v.get("업무")), "이름": _s(v.get("이름"))}
    return {"소속": "", "업무": "", "이름": _s(v)}


def _months(data, start, end):
    given = data.get("months")
    if given:
        out = []
        for k, m in enumerate(_list(given, "months")):
            m = _s(m)
            if not re.match(r"^\d{4}-(0[1-9]|1[0-2])$", m):
                raise InputError("months[%d] 형식 오류(YYYY-MM 필요): %s" % (k, m))
            out.append(m)
        return out
    out, y, m = [], start.year, start.month
    while (y, m) <= (end.year, end.month):
        out.append("%04d-%02d" % (y, m))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def compute_ledger(data):
    """통합 입력(data["wbs"] = WBS 입력 dict) → 계산 결과 dict. 이슈 · 인력의 파생값은 엑셀 판 수식과 같은 판정이다."""
    data = _nfc(data)
    lproj, wbs_in = _ledger_parts(data)
    base = (_date(lproj.get("base_date"), "project.base_date") or datetime.date.today())
    w = compute_wbs(wbs_in, base_date=base)
    start = _date(lproj.get("start"), "project.start") or _date(w["start"])
    end = _date(lproj.get("end"), "project.end") or _date(w["end"])
    months = _months(data, start, end)

    issues = []
    issues_in = _list(data.get("issues"), "issues")
    used = set(_s(it.get("no")) for it in issues_in if isinstance(it, dict) and _s(it.get("no")))
    for i, it in enumerate(issues_in):
        where = "issues[%d]" % i
        if not isinstance(it, dict):
            raise InputError("%s 형식 오류 — 객체 필요" % where)
        no = _s(it.get("no"))
        if not no:                                     # 번호가 없으면 순서대로 ISSUE001 꼴 — 이미 쓴 번호는 건너뛴다(엑셀 판과 같은 규칙)
            k = i + 1
            while "ISSUE%03d" % k in used:
                k += 1
            no = "ISSUE%03d" % k
            used.add(no)
        title, status = _s(it.get("제목")), _s(it.get("상태"))
        due = _date(it.get("완료희망일"), where + ".완료희망일")
        done_on = _date(it.get("완료일"), where + ".완료일")
        impact, urgency, given = _s(it.get("영향도")), _s(it.get("긴급도")), _s(it.get("우선순위"))
        if not title:
            delay = ""
        elif status == "완료":
            delay = "지연 완료" if (due and done_on and done_on > due) else ""
        else:
            delay = "지연" if (due and due < base) else ""
        issues.append({
            "index": i, "xlsx_row": XLSX_ISSUE_FIRST_ROW + i, "no": no, "no입력": bool(_s(it.get("no"))),
            "구분": _s(it.get("구분")), "파트": _s(it.get("파트")), "제목": title, "상세": _s(it.get("상세")),
            "요청자": _who(it.get("요청자")), "요청일": _iso(_date(it.get("요청일"), where + ".요청일")),
            "완료희망일": _iso(due), "완료일": _iso(done_on), "담당": _who(it.get("담당")),
            "영향도": impact, "긴급도": urgency, "우선순위": given or _derived_priority(impact, urgency),
            "우선순위입력": bool(given), "지연여부": delay, "상태": status, "완료": status == "완료",
            "대응": _s(it.get("대응")), "비고": _s(it.get("비고")),
        })
    open_rows = [r for r in issues if not r["완료"]]
    titled = [r for r in issues if r["제목"]]           # 엑셀 판의 건수 = 제목이 있는 행만

    people = []
    month_total = dict((m, 0.0) for m in months)
    for i, pp in enumerate(_list(data.get("people"), "people")):
        where = "people[%d]" % i
        if not isinstance(pp, dict):
            raise InputError("%s 형식 오류 — 객체 필요" % where)
        mm_in = _dict(pp.get("mm"), where + ".mm")
        mm = dict((m, float(mm_in[m]) if _is_num(mm_in.get(m)) else None) for m in months)   # 숫자만 값으로(엑셀 판과 같은 규칙)
        vals = [mm[m] for m in months if mm[m] is not None]
        for m in months:
            month_total[m] += mm[m] or 0.0
        join, leave = _date(pp.get("투입일"), where + ".투입일"), _date(pp.get("철수일"), where + ".철수일")
        if not join:
            status = ""
        elif base < join:
            status = "투입 예정"
        elif leave and base > leave:
            status = "철수"
        else:
            status = "투입 중"
        people.append({
            "index": i, "xlsx_row": XLSX_PEOPLE_FIRST_ROW + i, "no": i + 1 if _s(pp.get("이름")) else None,
            "소속": _s(pp.get("소속")), "구분": _s(pp.get("구분")), "역할": _s(pp.get("역할")), "등급": _s(pp.get("등급")),
            "이름": _s(pp.get("이름")), "투입일": _iso(join), "철수일": _iso(leave), "mm": mm,
            "합계": _r(sum(vals)) if vals else None, "상태": status, "비고": _s(pp.get("비고")),
            "mm_밖": sorted(str(k) for k in mm_in if k not in months),
            "mm_비수치": sorted(str(k) for k in mm_in if k in months and mm_in[k] not in (None, "") and not _is_num(mm_in[k])),
        })
    by_status = {}
    for r in people:
        if r["상태"]:
            by_status[r["상태"]] = by_status.get(r["상태"], 0) + 1
    return {
        "project": dict((key, _s(lproj.get(key))) for key in ("name", "code", "service", "author", "version")),
        "start": _iso(start), "end": _iso(end), "base_date": _iso(base),
        "author_date": _iso(_date(lproj.get("author_date"), "project.author_date")),
        "wbs": w,
        "months": months,
        "issues": {"rows": issues,
                   "표시순서": [r["index"] for r in open_rows] + [r["index"] for r in issues if r["완료"]],
                   "counts": {"전체": len(titled), "미완료": sum(1 for r in titled if not r["완료"]),
                              "완료": sum(1 for r in titled if r["완료"]),
                              "지연": sum(1 for r in issues if r["지연여부"] == "지연"),
                              "지연완료": sum(1 for r in issues if r["지연여부"] == "지연 완료"),
                              "상이상미완료": sum(1 for r in open_rows if r["우선순위"] in PRIORITY[:2])}},
        "people": {"rows": people, "월합계": dict((m, _r(month_total[m])) for m in months),
                   "총합계": _r(sum(month_total[m] for m in months)),
                   "counts": {"전체": len(people), "투입중": by_status.get("투입 중", 0),
                              "투입예정": by_status.get("투입 예정", 0), "철수": by_status.get("철수", 0)}},
        "warnings": list(w["warnings"]),
    }


# ───────────────────────────── 점검(계산 · 표시에 영향을 주는 것만) ─────────────────────────────

def _at_task(prefix, i, name):
    return "%stasks[%d]%s" % (prefix, i, " 「%s」" % name if name else "")


def check_wbs(data, base_date=None, prefix=""):
    """WBS 입력의 지적 목록(「위치 — 내용」). 전체 점검은 엑셀 판 진입점(pm_ledger.py check)의 몫이고,
    여기서는 HTML 의 계산 · 표시가 달라지는 것만 본다. 형식이 깨진 입력은 InputError 를 던진다."""
    w = compute_wbs(data, base_date)
    tasks = _nfc(data).get("tasks") or []
    start, end = _date(w["start"]), _date(w["end"])
    out = []
    if not tasks:
        out.append("%stasks — 작업 0건" % prefix)
    for r in w["rows"]:
        t = tasks[r["index"]]
        at = _at_task(prefix, r["index"], r["name"])
        if not r["name"]:
            out.append("%s — 작업 이름 부재" % at)
        if r["parent"] is None and r["level"] != 1:
            out.append("%s — 상위 단계(L1) 없이 시작하는 L%d 작업(전체 진척률 집계 밖)" % (at, r["level"]))
        elif r["parent"] is not None and r["level"] - w["rows"][r["parent"]]["level"] > 1:
            out.append("%s — 레벨 누락(L%d 바로 아래 L%d)" % (at, w["rows"][r["parent"]]["level"], r["level"]))
        s, e = _date(t.get("시작일")), _date(t.get("종료일"))
        if r["말단"] and not (s and e):
            out.append("%s — 말단 작업의 시작일 · 종료일 부재(작업량 0일 처리)" % at)
        if s and e and e < s:
            out.append("%s — 종료일(%s)이 시작일(%s)보다 앞선 일정(진행일 0일 처리)" % (at, e, s))
        if (s and (s < start or s > end)) or (e and (e < start or e > end)):
            out.append("%s — 사업 기간(%s ~ %s) 밖 일정(일정표에서 잘린 막대)" % (at, start, end))
        raw = _num(t.get("진척율"))
        if raw is not None and not 0 <= raw <= 1:
            out.append("%s — 진척율 %s · 0 ~ 1 범위 밖" % (at, t.get("진척율")))
        if r["상태"] not in WBS_STATUS:
            out.append("%s — 상태 「%s」 · 표준값(%s) 밖" % (at, r["상태"], " · ".join(WBS_STATUS)))
    return out


def _level_note(at, key, value, allowed):
    """영향도 · 긴급도 · 우선순위 값 지적 — 옛 값 이름이면 새 값을 함께 알린다"""
    new = LEGACY_LEVEL.get(value)
    if new:
        return "%s — %s 「%s」 · 옛 값 이름 → 새 값 「%s」 · 허용 값(%s)" % (at, key, value, new, " · ".join(allowed))
    return "%s — %s 「%s」 · 허용 값(%s) 밖" % (at, key, value, " · ".join(allowed))


def check_ledger(data):
    """통합 입력의 지적 목록. WBS 지적에는 「wbs.」를 앞에 붙인다."""
    data = _nfc(data)
    lg = compute_ledger(data)
    _, wbs_in = _ledger_parts(data)
    out = check_wbs(wbs_in, base_date=lg["base_date"], prefix="wbs.")
    outer, inner = _dict(data.get("project"), "project"), _dict(data["wbs"].get("project"), "wbs.project")
    for key in ("start", "end", "base_date"):
        a, b = _s(inner.get(key)), _s(outer.get(key))
        if outer and a and a != b:
            out.append("wbs.project.%s(%s) — 바깥 project.%s(%s)와 다른 값 · 바깥 값 적용" % (key, a, key, b or "미입력"))
    seen = {}
    for r in lg["issues"]["rows"]:
        at = "issues[%d]%s" % (r["index"], " 「%s」" % r["제목"] if r["제목"] else "")
        if not r["제목"]:
            out.append("%s — 제목 부재(지연 여부 빈 값 처리)" % at)
        if r["no"] in seen:
            out.append("%s — no 「%s」 중복(issues[%d] 와 같은 값)" % (at, r["no"], seen[r["no"]]))
        seen.setdefault(r["no"], r["index"])
        if not r["상태"]:
            out.append("%s — 상태 부재(미완료로 집계)" % at)
        elif r["상태"] not in ISSUE_STATUS:
            out.append("%s — 상태 「%s」 · 허용 값(%s) 밖" % (at, r["상태"], " · ".join(ISSUE_STATUS)))
        for key in ("영향도", "긴급도"):
            if r[key] and r[key] not in LEVELS3:
                out.append(_level_note(at, key, r[key], LEVELS3))
        if r["우선순위입력"] and r["우선순위"] not in PRIORITY:
            out.append(_level_note(at, "우선순위", r["우선순위"], PRIORITY))
    for r in lg["people"]["rows"]:
        at = "people[%d]%s" % (r["index"], " 「%s」" % r["이름"] if r["이름"] else "")
        if not r["이름"]:
            out.append("%s — 이름 부재" % at)
        if r["mm_밖"]:
            out.append("%s — months 밖의 mm 키(%s) · 합계 제외" % (at, " · ".join(r["mm_밖"])))
        if r["mm_비수치"]:
            out.append("%s — 숫자 아닌 mm 값(%s) · 빈 칸 처리" % (at, " · ".join(r["mm_비수치"])))
        if r["투입일"] and r["철수일"] and r["철수일"] < r["투입일"]:
            out.append("%s — 철수일(%s)이 투입일(%s)보다 앞선 날짜" % (at, r["철수일"], r["투입일"]))
    return out


# ───────────────────────────── HTML 조각 ─────────────────────────────

esc = build_doc.esc          # 글자 그대로
inline = build_doc.inline    # 자유 글 칸 — 문서형과 같은 표기(굵게 · 코드 · 문서 ID 줄바꿈 방지)


def _attr(s):
    return html.escape(_s(s), quote=True)


def _or_dash(s):
    return esc(s) if s else "-"


def _stats(items):
    """큰 숫자 줄 — items = [(값, 단위, 라벨)]"""
    cells = "".join('<div class="stat"><div class="v num">%s%s</div><div class="l">%s</div></div>'
                    % (esc(v), '<span class="u">%s</span>' % esc(u) if u else "", esc(label)) for v, u, label in items)
    return '<div class="stats pl-stats">%s</div>' % cells


def _pct_stat(x, label):
    return ("-", "", label) if x is None else (_fix(x * 100), "%", label)


def _concept(main, sub=""):
    return '<div class="concept"><p>%s</p>%s</div>' % (inline(main), '<p class="sub">%s</p>' % inline(sub) if sub else "")


def _table(head, rows, cls="", wide=None, foot=""):
    """표 한 개 — head = [(머리글, 칸 class)]. wide = 표 최소 폭(px): 넘치면 바깥에서 가로 스크롤 · 인쇄에서는 축소"""
    box, style = "tbl", ""
    if wide:
        box += " pl-wide"
        style = ' style="--pl-w:%dpx;--pl-z:%s"' % (wide, ("%.3f" % min(1.0, PRINT_W / float(wide))).rstrip("0").rstrip("."))
    th = "".join("<th%s>%s</th>" % (' class="%s"' % c if c else "", esc(h)) for h, c in head)
    return ('<div class="%s"%s><table class="pl-t%s">\n<thead><tr>%s</tr></thead>\n<tbody>\n%s\n</tbody>%s</table></div>'
            % (box, style, " " + cls if cls else "", th, "\n".join(rows), "\n<tfoot>\n%s\n</tfoot>" % foot if foot else ""))


def _kd(status):
    """상태 표시 — 완료 = 채운 원 · 진행 계열 = 반 채운 원 · 보류 = 점선 원 · 그 밖 = 빈 원"""
    if not status:
        return ""
    cls = " kd-y" if status == "완료" else " kd-p" if status in RUNNING else " pl-hold" if status == "보류" else ""
    return '<span class="kd%s"><i class="mk" aria-hidden="true"></i>%s</span>' % (cls, esc(status))


def _period(s, e):
    if not s and not e:
        return "-"
    return '<span class="pl-d">%s ~ %s</span>' % (s or "미정", e or "미정")


def _gap(w):
    """목표 대비 실적 — (앞 구절, 판단 구절). 화면에 적는 숫자끼리 뺀 값이라 표시와 어긋나지 않는다"""
    t, a = w["전체"]["목표진척율"], w["전체"]["진척율"]
    if t is None or a is None:
        return "", "일정이 입력된 작업량 0일 · 진척률 산출 대상 부재"
    tp, ap = Decimal(_fix(t * 100)), Decimal(_fix(a * 100))
    diff = ap - tp
    tail = "계획보다 %s%%p 앞선 상태" % diff if diff > 0 else "계획보다 %s%%p 늦은 상태" % (-diff) if diff < 0 else "계획과 같은 수준"
    return "목표 %s%% 대비 실적 %s%%" % (tp, ap), tail


def _status_counts(w):
    by = w["counts"]["상태별"]
    order = [s for s in WBS_STATUS if s in by] + sorted(s for s in by if s not in WBS_STATUS)
    order.sort(key=lambda s: {"완료": 0, "진행중": 1, "고객검토": 2, "수정반영": 3, "대기": 4, "보류": 5}.get(s, 6))
    return " · ".join("%s %d건" % (s, by[s]) for s in order)


def _rate_cell(x, target=False):
    if x is None:
        return '<td class="num">-</td>'
    return ('<td class="num"><span class="pl-rate"><span class="pl-m%s" aria-hidden="true"><i style="width:%s"></i></span><span class="pl-p">%s</span></span></td>'
            % (" pl-m-t" if target else "", _css_pct(max(0.0, min(1.0, x)) * 100), _pct(x)))


def _stage_table(w):
    """단계(L1)별 표 — 단계 · 기간 · 진행일 · 목표 진척률 · 진척률 · 상태 + 전체 행"""
    rows = []
    for r in w["rows"]:
        if r["level"] != 1:
            continue
        rows.append('<tr><td class="nw"><b>%s</b></td><td>%s</td><td class="num">%s</td>%s%s<td class="nw">%s</td></tr>'
                    % (_or_dash(r["name"]), _period(r["시작일"], r["종료일"]), "-" if r["진행일"] is None else r["진행일"],
                       _rate_cell(r["목표진척율"], True), _rate_cell(r["진척율"]), _kd(r["상태"])))
    if not rows:
        rows.append('<tr class="pl-empty"><td colspan="6">단계(L1) 0건</td></tr>')
    al = w["전체"]
    foot = ('<tr class="pl-sum"><td class="nw">전체</td><td>%s</td><td class="num">%s</td>%s%s<td class="nw">%s</td></tr>'
            % (_period(w["start"], w["end"]), al["진행일"], _rate_cell(al["목표진척율"], True), _rate_cell(al["진척율"]), _kd(al["상태"])))
    return _table([("단계", ""), ("기간", ""), ("진행일", "num"), ("목표 진척률", "num"), ("진척률", "num"), ("상태", "")], rows, wide=640, foot=foot)


def _task_table(w):
    """작업 목록 — No · 작업 · 담당자 · 산출물 · 시작일 · 종료일 · 진행일 · 목표 진척률 · 진척률 · 상태 · 비고"""
    rows = []
    for r in w["rows"]:
        lv = r["level"]
        name = '<span class="pl-in%d">%s</span>' % (lv, _or_dash(r["name"])) if lv > 1 else _or_dash(r["name"])
        status = _kd(r["상태"]) + (' <span class="pl-late">지연</span>' if r["지연"] else "")
        rows.append('<tr class="pl-l%d%s"><td class="pl-d">%s</td><td class="pl-nm">%s</td><td class="pl-x">%s</td><td class="pl-x">%s</td>'
                    '<td class="pl-d">%s</td><td class="pl-d">%s</td><td class="num">%s</td><td class="num">%s</td><td class="num">%s</td>'
                    '<td class="pl-st">%s</td><td class="pl-x">%s</td></tr>'
                    % (lv, " pl-late-row" if r["지연"] else "", r["no"], name, esc(r["담당자"]), inline(r["산출물"]), r["시작일"] or "-", r["종료일"] or "-",
                       "-" if r["진행일"] is None else r["진행일"], _pct(r["목표진척율"]), _pct(r["진척율"]), status, inline(r["비고"])))
    if not rows:
        rows.append('<tr class="pl-empty"><td colspan="11">작업 0건</td></tr>')
    head = [("No", ""), ("작업", ""), ("담당자", ""), ("산출물", ""), ("시작일", ""), ("종료일", ""), ("진행일", "num"),
            ("목표 진척률", "num"), ("진척률", "num"), ("상태", ""), ("비고", "pl-c-memo")]
    return _table(head, rows, cls="pl-task", wide=880)


def _gantt(w):
    """일정표 — 가로축 = 사업 기간. 막대 위치 · 길이는 날짜를 % 로 환산한 값(일 단위). 돌려주는 값 = (표, 범례)"""
    start, end, base = _date(w["start"]), _date(w["end"]), _date(w["base_date"])
    one = datetime.timedelta(days=1)
    span = (end - start).days + 1
    px = TRACK_W / float(span)                       # 하루 폭(가늠값)

    def at(d):                                       # 날짜 d 가 시작하는 자리(%)
        return (d - start).days * 100.0 / span

    def room(label):                                 # 라벨 한 개가 차지하는 폭(가늠값 px)
        return len(label) * 7 + 10

    # 주 눈금 — 월요일. 주가 많으면 눈금 · 격자를 성기게 둔다
    mondays, d = [], start + datetime.timedelta(days=(7 - start.weekday()) % 7)
    while d <= end:
        mondays.append(d)
        d += datetime.timedelta(days=7)
    step = next((n for n in (1, 2, 4, 8, 13, 26) if n * 7 * px >= room("12/28")), 52)   # 눈금 라벨 간격(주)
    ticks = mondays if len(mondays) <= 30 else mondays[::step]
    bounds = [start] + [m for m in ticks if m > start] + [end + one]
    cols = " ".join("minmax(0,%dfr)" % (bounds[k + 1] - bounds[k]).days for k in range(len(bounds) - 1))

    axis = ['<span class="pl-vh">기간 %s ~ %s</span>' % (w["start"], w["end"])]
    # 월 머리 — 한 달 폭이 좁으면 표기를 줄이고, 더 좁으면 몇 달씩 묶는다
    month_px = 30.4 * px
    yy = month_px < room("2026.12")
    group = 1
    if month_px < room("26.12"):
        group = next((g for g in (2, 3, 4, 6, 12) if month_px * g >= room("26.12")), 12)
    y, m = start.year, start.month
    while (y, m) <= (end.year, end.month):
        gy, gm = y, m
        seg_s = max(datetime.date(y, m, 1), start)
        while True:                                  # 같은 묶음의 마지막 달까지
            ny, nm = (y + 1, 1) if m == 12 else (y, m + 1)
            last = (ny, nm) > (end.year, end.month) or (nm - 1) % group == 0
            if last:
                break
            y, m = ny, nm
        seg_e = min(datetime.date(ny, nm, 1) - one, end)
        days = (seg_e - seg_s).days + 1
        label = ("%02d.%02d" % (gy % 100, gm)) if yy else ("%04d.%02d" % (gy, gm))
        axis.append('<span class="gt-mo" style="left:%s;width:%s">%s</span>'
                    % (_css_pct(at(seg_s)), _css_pct(days * 100.0 / span), label if days * px >= room(label) else ""))
        y, m = ny, nm
    for k, mon in enumerate(mondays):
        label = _md(mon)
        show = k % step == 0 and ((end - mon).days + 1) * px >= room(label)
        if show or mon in ticks:
            axis.append('<span class="gt-wk%s" style="left:%s">%s</span>' % ("" if show else " gt-wk-t", _css_pct(at(mon)), label if show else ""))
    now = at(base + one) if start <= base <= end else None      # 기준일이 끝나는 자리 — 목표 작업량이 기준일까지를 세는 것과 같다
    if now is not None:
        axis.append('<span class="gt-flag%s" style="left:%s">기준일 %s</span>'
                    % (" gt-flag-r" if now > 50 else "", _css_pct(now), _md(base)))

    grid = '<span class="gt-g" aria-hidden="true">%s</span>' % ("<i></i>" * (len(bounds) - 1))
    line = '<i class="gt-now" aria-hidden="true"></i>' if now is not None else ""
    body = []
    for r in w["rows"]:
        s, e = _date(r["시작일"]), _date(r["종료일"])
        done, rate = r["상태"] == "완료", r["진척율"]
        info = "%s ~ %s · %s" % (r["시작일"] or "미정", r["종료일"] or "미정", r["상태"]) + (" · 지연" if r["지연"] else "")
        bar = ""
        if s and e and e >= s:
            lo, hi = max(at(s), 0.0), min(at(e + one), 100.0)
            if hi > lo:
                fill = max(0.0, min(1.0, rate or 0.0)) * 100
                cls = (" gt-done" if done else " gt-hold" if r["상태"] == "보류" else "") + (" gt-late" if r["지연"] else "")
                tip = "%s · %s · 진행일 %s일 · 진척률 %s" % (r["name"], info, r["진행일"], _pct(rate))
                bar = ('<span class="gt-bar%s" style="left:%s;width:%s" title="%s">%s</span>'
                       % (cls, _css_pct(lo), _css_pct(hi - lo), _attr(tip), "" if done or fill <= 0 else '<i style="width:%s"></i>' % _css_pct(fill)))
        if not bar:
            bar = '<span class="gt-none">%s</span>' % ("일정 미입력" if not (s and e) else "표시 범위 밖")
        body.append('<tr class="gt-l%d"><th scope="row" class="gt-lab"><span><span class="gt-nm">%s</span><span class="gt-ow">%s</span></span></th>'
                    '<td class="gt-track">%s%s%s<span class="pl-vh">%s</span></td><td class="gt-pct num">%s</td></tr>'
                    % (r["level"], _or_dash(r["name"]), esc(r["담당자"]), grid, line, bar, esc(info), _pct(rate)))
    if not body:
        body.append('<tr><th scope="row" class="gt-lab"><span><span class="gt-nm">작업 0건</span></span></th><td class="gt-track">%s%s</td><td class="gt-pct num">-</td></tr>' % (grid, line))
    style = "--gt-cols:%s" % cols + (";--gt-now:%s" % _css_pct(now) if now is not None else "")
    table = ('<div class="gt-wrap"><table class="gt" style="%s">\n'
             '<caption class="pl-vh">일정표 · 가로축 %s ~ %s · 기준일 %s</caption>\n'
             '<thead><tr><th scope="col" class="gt-h-lab">작업 · 담당자</th><th scope="col" class="gt-axis">%s</th><th scope="col" class="gt-h-pct">진척률</th></tr></thead>\n'
             '<tbody>\n%s\n</tbody></table></div>'
             % (style, w["start"], w["end"], w["base_date"], "".join(axis), "\n".join(body)))
    half = '<i style="width:50%"></i>'
    keys = [('<span class="gt-bar gt-done"></span>', "완료"),
            ('<span class="gt-bar">' + half + '</span>', "진행중 · 고객검토 · 수정반영(진한 구간 = 진척률)"),
            ('<span class="gt-bar"></span>', "대기"),
            ('<span class="gt-bar gt-hold"></span>', "보류"),
            ('<span class="gt-bar gt-late"></span>', "지연(종료일 경과 · 미완료)"),
            ('<span class="gt-bar gt-thin">' + half + '</span>', "상위 단계(하위 합산)"),
            ('<span class="gt-line"></span>', "기준일 %s" % w["base_date"] + ("" if now is not None else "(사업 기간 밖 · 기준선 생략)"))]
    legend = '<div class="gt-legend">%s</div>' % "".join('<span class="gt-k">%s%s</span>' % (mark, esc(text)) for mark, text in keys)
    return table, legend


def _formula_table(w):
    """산식 표 — 항목 · 산식 · 전체 값"""
    al, cnt = w["전체"], w["counts"]

    def days(x):
        return _fix(x) + "일"

    rows = [
        ("진행일", "시작일 ~ 종료일의 평일 수 − 평일 공휴일 수 · 양 끝 날짜 포함", "사업 기간 %d일" % al["진행일"]),
        ("총 작업량", "말단 = 진행일 · 상위 = 직속 하위 작업의 합", days(al["총작업량"])),
        ("목표 작업량", "총 작업량 × 경과 비율 · 기준일 < 시작일 = 0 · 기준일 ≥ 종료일 = 1 · 그 사이 = 평일 수(시작일 ~ 기준일) ÷ 평일 수(시작일 ~ 종료일)", days(al["목표작업량"])),
        ("실 작업량", "말단 = 총 작업량 × 진척률 · 상위 = 직속 하위 작업의 합", days(al["실작업량"])),
        ("목표 진척률", "목표 작업량 ÷ 총 작업량 · 모든 레벨에서 그 행의 시작일과 종료일 기준", _pct(al["목표진척율"])),
        ("진척률", "말단 = 입력값 · 상위 = 실 작업량 ÷ 총 작업량", _pct(al["진척율"])),
        ("전체", "단계(L1) 행의 목표 · 실 작업량 합 ÷ 총 작업량 합", "단계 %d개 · 말단 %d건" % (cnt["단계"], cnt["말단"])),
        ("말단 상태", "입력값 우선 · 미입력 시 진척률 100% 이상 = 완료 · 0% 초과 = 진행중 · 그 밖 = 대기", "말단 %d건" % cnt["말단"]),
        ("상위 · 전체 상태", "하위 행 상태 판정 · 전부 완료 = 완료 · 전부 보류 = 보류 · 대기와 보류뿐 = 대기 · 그 밖 = 진행중 · 상위 행에 적은 입력값 우선",
         al["상태"] or "-"),
        ("지연 작업", "말단 작업 가운데 종료일 < 기준일 · 상태 완료 제외", "%d건" % cnt["지연"]),
    ]
    return _table([("항목", ""), ("산식", ""), ("전체 값", "")],
                  ['<tr><td class="nw"><b>%s</b></td><td>%s</td><td class="nw">%s</td></tr>' % (esc(a), esc(b), esc(c)) for a, b, c in rows])


def _holiday_blocks(w):
    """공휴일 표 — 기간 안 공휴일(날짜 · 요일 · 명칭 · 구분)"""
    inside = [h for h in w["holidays"] if h["기간안"]]
    work = sum(1 for h in inside if h["평일"])
    src = {"input": "입력 고정값(holidays)", "package": "holidays 패키지(대한민국 공휴일 · 제헌절은 2026년부터 포함)",
           "none": "holidays 패키지 부재"}[w["holiday_source"]]
    out = []
    if w["holiday_source"] == "none":
        out.append('<div class="callout warn"><b>공휴일 미반영</b> holidays 패키지 부재 · 공휴일 0일로 계산한 진행일과 진척률</div>')
    rows = ['<tr><td class="pl-d">%s</td><td class="nw">%s</td><td>%s</td><td class="nw">%s</td></tr>'
            % (h["date"], h["요일"], _or_dash(h["name"]), "평일 · 진행일 제외" if h["평일"] else "주말")
            for h in inside]
    if not rows:
        rows.append('<tr class="pl-empty"><td colspan="4">기간 안 공휴일 0일</td></tr>')
    out.append(_table([("날짜", ""), ("요일", ""), ("명칭", ""), ("구분", "")], rows))
    out.append('<p class="src">기간 안 공휴일 %d일 · 진행일에서 빼는 평일 공휴일 %d일 · 출처 = %s</p>' % (len(inside), work, esc(src)))
    return out


def _person(p):
    sub = " · ".join(x for x in (p["소속"], p["업무"]) if x)
    if not p["이름"] and not sub:
        return ""
    return '<span class="pl-who">%s</span>%s' % (_or_dash(p["이름"]), '<span class="pl-sub">%s</span>' % esc(sub) if sub else "")


def _issue_table(lg):
    """이슈 관리 대장 — 열 16개. 미완료가 위, 완료가 아래(각각 입력 순서) · 완료 행은 옅게"""
    by = dict((r["index"], r) for r in lg["issues"]["rows"])
    rows = []
    for i in lg["issues"]["표시순서"]:
        r = by[i]
        pri = ('<span class="pl-pri-u">%s</span>' % esc(r["우선순위"]) if r["우선순위"] == PRIORITY[0]
               else '<span class="pl-pri-h">%s</span>' % esc(r["우선순위"]) if r["우선순위"] == PRIORITY[1] else esc(r["우선순위"]))
        delay = '<span class="pl-late">지연</span>' if r["지연여부"] == "지연" else esc(r["지연여부"])
        title = '<span class="pl-ttl">%s</span>%s' % (inline(r["제목"]) or "-", '<span class="pl-sub">%s</span>' % inline(r["상세"]) if r["상세"] else "")
        rows.append('<tr%s><td class="pl-d">%s</td><td class="nw">%s</td><td class="nw">%s</td><td>%s</td><td>%s</td>'
                    '<td class="pl-d">%s</td><td class="pl-d">%s</td><td class="pl-d">%s</td><td>%s</td>'
                    '<td class="nw">%s</td><td class="nw">%s</td><td class="nw">%s</td><td class="nw">%s</td><td class="nw">%s</td><td>%s</td><td>%s</td></tr>'
                    % (' class="pl-done"' if r["완료"] else ' class="pl-late-row"' if r["지연여부"] == "지연" else "",
                       esc(r["no"]), esc(r["구분"]), esc(r["파트"]), title, _person(r["요청자"]),
                       r["요청일"] or "", r["완료희망일"] or "", r["완료일"] or "", _person(r["담당"]),
                       esc(r["영향도"]), esc(r["긴급도"]), pri, delay, _kd(r["상태"]), inline(r["대응"]), inline(r["비고"])))
    if not rows:
        rows.append('<tr class="pl-empty"><td colspan="16">등록 이슈 0건</td></tr>')
    has = bool(lg["issues"]["rows"])                 # 0건이면 넓힐 까닭이 없다 — 본문 폭에 맞춘 머리 줄만
    wide = {"제목": "pl-c-ttl", "대응·조치 계획": "pl-c-act", "비고": "pl-c-memo"} if has else {}
    head = [(h, wide.get(h, "")) for h in ("No", "구분", "파트", "제목", "요청자", "요청일", "완료 희망일", "완료일", "담당", "영향도", "긴급도",
                                           "우선순위", "지연 여부", "상태", "대응·조치 계획", "비고")]
    return _table(head, rows, cls="pl-issue", wide=1480 if has else None)


def _people_table(lg):
    """인력 현황 — No · 소속 · 구분 · 역할 · 등급 · 이름 · 투입일 · 철수일 · 월 열 · 합계 · 상태 · 비고 + 합계 행"""
    months, pp = lg["months"], lg["people"]
    vals = [v for r in pp["rows"] for v in r["mm"].values() if v is not None]
    digits = 2 if any(abs(v * 10 - round(v * 10)) > 1e-9 for v in vals) else 1

    def mm(v):
        return "" if v is None else _fix(v, digits)

    rows = []
    for r in pp["rows"]:
        cls = {"투입 중": "pl-on", "철수": "pl-off"}.get(r["상태"], "")
        rows.append('<tr><td class="pl-d">%s</td><td class="nw">%s</td><td class="nw">%s</td><td>%s</td><td class="nw">%s</td><td class="nw"><b>%s</b></td>'
                    '<td class="pl-d">%s</td><td class="pl-d">%s</td>%s<td class="num"><b>%s</b></td><td class="nw">%s</td><td>%s</td></tr>'
                    % ("" if r["no"] is None else r["no"], esc(r["소속"]), esc(r["구분"]), esc(r["역할"]), esc(r["등급"]), _or_dash(r["이름"]),
                       r["투입일"] or "", r["철수일"] or "", "".join('<td class="num">%s</td>' % mm(r["mm"][m]) for m in months),
                       mm(r["합계"]), '<span class="%s">%s</span>' % (cls, esc(r["상태"])) if cls else esc(r["상태"]), inline(r["비고"])))
    ncol = 11 + len(months)
    if not rows:
        rows.append('<tr class="pl-empty"><td colspan="%d">등록 인원 0명</td></tr>' % ncol)
    foot = ('<tr class="pl-sum"><td colspan="8">합계</td>%s<td class="num">%s</td><td colspan="2"></td></tr>'
            % ("".join('<td class="num">%s</td>' % _fix(pp["월합계"][m], digits) for m in months), _fix(pp["총합계"], digits)))
    head = ([(h, "pl-c-role" if h == "역할" else "") for h in ("No", "소속", "구분", "역할", "등급", "이름", "투입일", "철수일")]
            + [("%s.%s" % (m[2:4], m[5:7]), "num") for m in months] + [("합계", "num"), ("상태", ""), ("비고", "")])
    return _table(head, rows, cls="pl-people", wide=716 + 46 * len(months) if pp["rows"] else None, foot=foot), digits


# ───────────────────────────── 문서 조립 ─────────────────────────────

NOTE_RATE = '<p class="src pl-note">목표 진척률 = 기준일까지의 계획 작업량 ÷ 총 작업량 · 진척률 = 실 작업량 ÷ 총 작업량 · 막대 눈금 = 0 ~ 100%</p>'
NOTE_ISSUE = ('<p class="src pl-note">우선순위 = 입력값 우선 · 미입력 시 영향도와 긴급도 가운데 높은 쪽<br>'
              '지연 여부 = 완료 희망일이 기준일보다 앞선 미완료 건 「지연」(행 왼쪽 주의색 선) · 완료일이 완료 희망일보다 늦은 완료 건 「지연 완료」'
              '%s</p>')
NOTE_SCROLL = '<span class="pl-screen"><br>열 16개 · 화면보다 넓은 구간은 표 안 좌우 스크롤</span>'   # 화면 전용 — 인쇄에서는 표를 줄여 싣는다
NOTE_PEOPLE = '<p class="src pl-note">상태 = 기준일과 투입일 · 철수일 비교(투입 예정 · 투입 중 · 철수) · 합계 = 표에 적은 월의 M/M 합 · 월 표기 = 연.월</p>'


def _headlines(kind, data):
    given = data.get("headlines")
    given = given if isinstance(given, dict) else {}
    return dict((key, _s(given.get(key)) or _s(given.get(name)) or default) for key, name, default in HEADLINES[kind])


def _history_lines(title, data, proj, version, author, day):
    """개정 이력 장의 원고(md 표) — build_doc 이 표와 head 의 수정 이력 주석으로 옮긴다"""
    def cell(v):
        return _s(v).replace("\r", " ").replace("\n", " ").replace("|", "\\|") or "-"

    rows = data.get("history") if isinstance(data.get("history"), list) else proj.get("history")
    out = ["| 버전 | 개정일자 | 구분 | 개정 내용 | 작성자 |", "|---|---|---|---|---|"]
    for r in rows if isinstance(rows, list) else []:
        if isinstance(r, dict):
            vals = [r.get("버전"), r.get("개정일자"), r.get("구분"), r.get("개정 내용", r.get("개정내용")), r.get("작성자")]
        else:
            vals = (list(r) if isinstance(r, (list, tuple)) else [r]) + [""] * 5
        out.append("| " + " | ".join(cell(v) for v in vals[:5]) + " |")
    if len(out) == 2:
        out.append("| %s | %s | 최초작성 | %s 최초 작성 | %s |" % (cell(version), day, title, cell(author)))
    return out


def _read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except OSError:
        raise RuntimeError("스타일 파일 부재: %s" % path)


def _assemble(title, lead, data, proj, calc, heads, secs):
    """build_doc.build() 로 문서형 골격(표지 · 장 탭 · 장 머리 · 목차 · head 의 revision 메타와 수정 이력 주석)을 만들고,
    장 본문 자리에 전용 HTML 을, <style> 끝에 ledger.css 를 넣는다. secs = [(키, 장 이름, 보조 줄, [본문 조각])]"""
    p = calc["project"]
    name = p["name"]
    service = p["service"] or name
    project = name[len(service):].strip() if (service and name.startswith(service + " ")) else ("" if name == service else name)
    day = calc["author_date"] or datetime.date.today().isoformat()
    version = p["version"] or "v0.1"
    doc = {"title": title, "lead": [lead], "basis": "",
           "secs": [{"name": "개정 이력", "head": "", "note": "", "lines": _history_lines(title, data, proj, version, p["author"], day)}]}
    bodies = []
    for k, (key, sec_name, note, blocks) in enumerate(secs):
        doc["secs"].append({"name": sec_name, "head": heads[key], "note": note, "lines": [TOKEN % k]})
        bodies.append("\n  ".join(blocks))
    a = argparse.Namespace(date=day, author=p["author"], service=service, project=project, lead="", version=version,
                           state=_s(proj.get("state")) or "작성", scope=_s(proj.get("scope")) or "내부",
                           basis="기준일 %s · 사업 기간 %s ~ %s" % (calc["base_date"], calc["start"], calc["end"]))
    out = build_doc.build(doc, a)
    for k, body in enumerate(bodies):
        mark = "<p>%s</p>" % (TOKEN % k)
        if out.count(mark) != 1:
            raise RuntimeError("build_doc 골격 변경 감지 — 장 본문 자리(%s) 불일치" % (TOKEN % k))
        out = out.replace(mark, body)
    tail = "\n</style>\n</head>"
    if out.count(tail) != 1:
        raise RuntimeError("build_doc 골격 변경 감지 — 스타일 끝 자리 불일치")
    out = out.replace(tail, "\n" + _read(LEDGER_CSS).strip("\n") + tail)
    return out.replace('content="PJT-SI-Lifecycle build_doc.py"', 'content="PJT-SI-Lifecycle pm_ledger_html.py"')


def _wbs_doc(data):
    data = _nfc(data)
    w = compute_wbs(data)
    heads = _headlines("wbs", data)
    al, cnt, base = w["전체"], w["counts"], w["base_date"]
    gantt, legend = _gantt(w)
    lead, tail = _gap(w)
    stats = _stats([_pct_stat(al["진척율"], "전체 진척률"), _pct_stat(al["목표진척율"], "목표 진척률"),
                    (str(cnt["말단"]), "건", "말단 작업 수"), (str(cnt["지연"]), "건", "지연 작업 수")])
    sub = ("말단 작업 %d건" % cnt["말단"] + (" 가운데 %s" % _status_counts(w) if cnt["말단"] else "")
           + " · 지연 작업 %d건" % cnt["지연"])
    secs = [
        ("summary", "진척 요약", "단계(L1)별 기간 · 목표 진척률 · 진척률 · 기준일 %s" % base,
         [stats, _concept(" · ".join(x for x in (lead, tail) if x), sub), _stage_table(w), NOTE_RATE]),
        ("schedule", "일정표", "L1 ~ L3 · 주 단위 눈금 · 주말과 공휴일 제외 계산", [gantt, legend]),
        ("tasks", "작업 목록", "작업량 = 진행일 · 상위 단계는 하위 합산", [_task_table(w)]),
        ("calc", "계산 기준", "진행일 · 작업량 · 진척률 산식 · 기간 안 공휴일",
         ["<h3>산식</h3>", _formula_table(w), "<h3>기간 안 공휴일</h3>"] + _holiday_blocks(w)),
    ]
    lead_text = ("%s 작업 분해 구조 · 일정 · 진척" % w["project"]["name"]).strip()
    return _assemble("WBS", lead_text, data, _dict(data.get("project"), "project"), w, heads, secs), w


def _ledger_doc(data):
    data = _nfc(data)
    lg = compute_ledger(data)
    w = lg["wbs"]
    heads = _headlines("ledger", data)
    ic, pc, base = lg["issues"]["counts"], lg["people"]["counts"], lg["base_date"]
    gantt, legend = _gantt(w)
    people_table, digits = _people_table(lg)
    total_mm = _fix(lg["people"]["총합계"], digits)
    lead, tail = _gap(w)
    issue_part = "미완료 이슈 %d건 가운데 지연 %d건" % (ic["미완료"], ic["지연"]) if ic["미완료"] else "미완료 이슈 0건"
    main = ("일정은 %s" % tail if lead else tail) + " · " + issue_part
    sub = " · ".join(x for x in (lead, "지연 작업 %d건" % w["counts"]["지연"],
                                 "우선순위 %s 이상 미완료 이슈 %d건" % (PRIORITY[1], ic["상이상미완료"]),
                                 "투입 중 %d명" % pc["투입중"], "총 %s M/M" % total_mm) if x)
    secs = [
        ("summary", "현황 요약", "WBS · 이슈 관리 대장 · 인력 현황 · 기준일 %s" % base,
         [_stats([_pct_stat(w["전체"]["진척율"], "전체 진척률"), (str(ic["미완료"]), "건", "미완료 이슈"),
                  (str(ic["지연"]), "건", "지연 이슈"), (str(pc["투입중"]), "명", "투입 중 인원")]),
          _concept(main, sub)]),
        ("wbs", "WBS", "단계별 진척 · 일정표 · 작업 목록 · 주말과 공휴일 제외 계산",
         ["<h3>단계별 진척</h3>", _stage_table(w), NOTE_RATE, "<h3>일정표</h3>", gantt, legend, "<h3>작업 목록</h3>", _task_table(w)]),
        ("issues", "이슈 관리 대장", "구분 · 파트 · 요청자 · 담당 · 우선순위 · 지연 여부 · 상태",
         [_stats([(str(ic["전체"]), "건", "전체 이슈"), (str(ic["미완료"]), "건", "미완료"), (str(ic["지연"]), "건", "지연"),
                  (str(ic["상이상미완료"]), "건", "우선순위 %s 이상 미완료" % PRIORITY[1])]),
          _issue_table(lg), NOTE_ISSUE % (NOTE_SCROLL if lg["issues"]["rows"] else "")]),
        ("people", "인력 현황", "소속 · 역할 · 등급 · 투입일 · 철수일 · 월별 M/M",
         [_stats([(str(pc["투입중"]), "명", "투입 중 인원"), (str(pc["전체"]), "명", "전체 인원"), (total_mm, "M/M", "총 투입량")]),
          people_table, NOTE_PEOPLE]),
    ]
    lead_text = ("%s 일정 · 이슈 · 인력 현황" % lg["project"]["name"]).strip()
    return _assemble("통합관리대장", lead_text, data, _ledger_parts(data)[0], lg, heads, secs), lg


def build_wbs_html(data):
    """WBS 입력 dict → HTML 문자열"""
    return _wbs_doc(data)[0]


def build_ledger_html(data, base_dir=None):
    """통합 입력 dict → HTML 문자열. wbs 가 경로 문자열이면 base_dir 기준으로 읽는다"""
    return _ledger_doc(normalize_ledger(data, base_dir))[0]


# ───────────────────────────── 입력 읽기 · 파일 쓰기 ─────────────────────────────

def _find(path):
    """파일 찾기 — 한글 파일명이 NFC · NFD 로 달리 저장돼 있어도 같은 이름으로 본다"""
    path = Path(path)
    if path.exists():
        return path
    want = unicodedata.normalize("NFC", path.name)
    try:
        for cand in path.parent.iterdir():
            if unicodedata.normalize("NFC", cand.name) == want:
                return cand
    except OSError:
        pass
    raise InputError("입력 파일 부재: %s" % path)


def _read_json(path):
    try:
        with open(path, encoding="utf-8-sig") as f:
            return json.load(f)
    except OSError as e:
        raise InputError("입력 파일 읽기 실패: %s (%s)" % (path, e.strerror or e.__class__.__name__))
    except ValueError as e:      # JSON 문법 · 글자 인코딩
        raise InputError("JSON 해석 실패: %s — %s" % (path, e))


def normalize_ledger(data, base_dir=None):
    """통합 입력의 wbs 가 경로 문자열이면 base_dir(없으면 현재 폴더) 기준으로 읽어 dict 로 바꾸고,
    WBS 쪽 project 가 없으면 바깥 project 를 넣는다. 받은 입력은 고치지 않고 새 dict 를 돌려준다."""
    if not isinstance(data, dict):
        raise InputError("통합관리대장 입력 형식 오류 — 객체 필요")
    out = dict(data)
    wbs = out.get("wbs")
    if isinstance(wbs, str):
        rel = wbs.strip().replace("\\", "/")
        path = _find(Path(base_dir) / rel if base_dir else Path(rel))
        wbs = _read_json(path)
        if not isinstance(wbs, dict):
            raise InputError("wbs 파일 형식 오류 — 객체 필요: %s" % path)
    if isinstance(wbs, dict) and not wbs.get("project") and out.get("project"):
        wbs = dict(wbs)
        wbs["project"] = out["project"]
    out["wbs"] = wbs
    return out


def load_input(kind, path):
    """입력 JSON 읽기 → (입력 dict, 입력 파일 폴더). kind = "wbs" | "ledger" — 통합 입력은 wbs 를 읽어 넣은 상태로 돌려준다"""
    src = _find(path)
    data = _read_json(src)
    if not isinstance(data, dict):
        raise InputError("입력 형식 오류 — 객체 필요: %s" % src)
    if kind == "wbs" and "tasks" not in data and any(k in data for k in ("wbs", "issues", "people")):
        raise InputError("통합관리대장 입력으로 보이는 파일 — 문서 종류 ledger 로 실행 필요: %s" % src)
    if kind == "ledger" and "wbs" not in data and "tasks" in data:
        raise InputError("WBS 입력으로 보이는 파일 — 문서 종류 wbs 로 실행 필요: %s" % src)
    base = src.resolve().parent
    return (normalize_ledger(data, base) if kind == "ledger" else data), base


def _write(path, text):
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as f:      # Python 3.9 — Path.write_text 의 newline 인자를 쓰지 않는다
        f.write(text)
    return out


def _finish(out_path, text, calc):
    out = _write(out_path, text)
    for msg in calc["warnings"]:
        print("[경고] " + msg, file=sys.stderr)
    return {"path": str(out), "bytes": out.stat().st_size, "sections": text.count('<section class="sec"'),
            "warnings": list(calc["warnings"]), "calc": calc}


def render_wbs(data, out_path, base_dir=None):
    """WBS 입력 dict → 문서형 HTML 파일. base_dir 는 render_ledger 와 부르는 모양을 맞추려고 받는다(쓰지 않는다).
    돌려주는 값 = {"path", "bytes", "sections", "warnings", "calc"}. 경고(공휴일 패키지 없음 등)는 stderr 에 한 줄씩 낸다."""
    text, calc = _wbs_doc(data)
    return _finish(out_path, text, calc)


def render_ledger(data, out_path, base_dir=None):
    """통합 입력 dict → 문서형 HTML 파일. data["wbs"] 는 WBS 입력 dict(경로 문자열로 남아 있으면 base_dir 기준으로 읽는다).
    돌려주는 값은 render_wbs 와 같다."""
    text, calc = _ledger_doc(normalize_ledger(data, base_dir))
    return _finish(out_path, text, calc)


# ───────────────────────────── 단독 실행(시험용) ─────────────────────────────

class _Help(argparse.RawDescriptionHelpFormatter):
    def add_usage(self, usage, actions, groups, prefix=None):
        return super().add_usage(usage, actions, groups, "사용법: " if prefix is None else prefix)


def _arg_error_text(message):
    """argparse 의 영문 오류를 한 줄 우리말로 — 판마다 문구가 달라 자주 나오는 꼴만 옮기고 나머지는 그대로 둔다."""
    for pat, text in ((r"the following arguments are required: (.+)", "필수 인자 부재: %s"),
                      (r"unrecognized arguments: (.+)", "알 수 없는 인자: %s"),
                      (r"invalid choice: '?([^' ]+)'?", "알 수 없는 문서 종류: %s (wbs · ledger 가운데 하나)"),
                      (r"argument ([^:]+): expected .+", "값 필요: %s")):
        m = re.search(pat, message)
        if m:
            return text % m.group(1)
    return message


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, "[ERROR] 인자 오류 — %s · 도움말: %s --help\n" % (_arg_error_text(message), self.prog))


def _parser():
    p = _Parser(prog="pm_ledger_html.py", add_help=False, formatter_class=_Help,
                description="H-4 WBS · H-5 통합관리대장의 문서형 HTML 생성 (단독 실행은 시험용 · 정식 진입점은 scripts/pm_ledger.py)",
                epilog="예시:\n"
                       "  python scripts/pm_ledger_html.py wbs    wbs.data.json    -o TCM-PM-WBS-v0.1-20261203.html\n"
                       "  python scripts/pm_ledger_html.py ledger ledger.data.json -o TCM-PM-통합관리대장-v0.1-20261203.html --calc calc.json\n"
                       "  python scripts/pm_ledger_html.py ledger ledger.data.json --check\n\n"
                       "종료 코드: 0 정상 · 1 점검 지적(파일은 생성) · 2 잘못된 입력 · 실행 오류")
    p.add_argument("kind", metavar="{wbs,ledger}", choices=("wbs", "ledger"), help="문서 종류 — wbs(WBS) · ledger(통합관리대장)")
    p.add_argument("src", metavar="입력.json", help="입력 JSON 경로 (ledger 의 wbs 가 상대 경로면 이 파일의 폴더 기준)")
    p.add_argument("-o", "--out", metavar="결과.html", help="결과 HTML 경로")
    p.add_argument("--calc", metavar="결과.json", help="계산 결과(compute_wbs · compute_ledger) JSON 저장 경로")
    p.add_argument("--check", action="store_true", help="입력 점검만 (파일 미생성 · 지적 시 종료 코드 1)")
    p.add_argument("--trace", action="store_true", help="오류 발생 시 traceback 출력 (디버깅용)")
    p.add_argument("-h", "--help", action="help", help="도움말 표시 후 종료")
    for group, title in ((getattr(p, "_positionals", None), "위치 인자"), (getattr(p, "_optionals", None), "선택 인자")):
        if group is not None:
            group.title = title
    return p


def main(argv=None):
    for st in (sys.stdout, sys.stderr):
        try:
            st.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    p = _parser()
    a = p.parse_args(argv)
    if not (a.out or a.calc or a.check):
        print("[ERROR] 할 일 부재 — -o(결과 HTML) · --calc(계산 결과) · --check(점검) 가운데 하나 필요 · 도움말: %s --help" % p.prog,
              file=sys.stderr)
        return 2
    label = "WBS" if a.kind == "wbs" else "통합관리대장"
    try:
        data, base_dir = load_input(a.kind, a.src)
        check, compute, render = ((check_wbs, compute_wbs, render_wbs) if a.kind == "wbs"
                                  else (check_ledger, compute_ledger, render_ledger))
        notes = check(data)
        for msg in notes:
            print(msg)
        if a.check:
            print("[점검] %s 입력 — 지적 %d건" % (label, len(notes)))
            return 1 if notes else 0
        if a.calc:
            calc = compute(data)
            out = _write(a.calc, json.dumps(calc, ensure_ascii=False, indent=2) + "\n")
            if not a.out:
                for msg in calc["warnings"]:
                    print("[경고] " + msg, file=sys.stderr)
            print("[완료] %s 계산 결과 JSON — %s" % (label, out))
        if a.out:
            info = render(data, a.out, base_dir)
            print("[완료] %s HTML — %s · 장 %d개 · %d KB%s" % (label, info["path"], info["sections"], info["bytes"] // 1024,
                                                          " · 점검 지적 %d건" % len(notes) if notes else ""))
        return 1 if notes else 0
    except InputError as e:
        print("[ERROR] %s" % e, file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("[ERROR] 사용자 중단", file=sys.stderr)
        return 2
    except OSError as e:        # 읽기 · 쓰기 실패(권한 · 경로) — traceback 대신 한 줄
        if a.trace:
            raise
        print("[ERROR] 파일 입출력 실패 — %s: %s" % (e.__class__.__name__, e), file=sys.stderr)
        return 2
    except Exception as e:      # 예상하지 못한 입력 구조 — traceback 대신 한 줄
        if a.trace:
            raise
        print("[ERROR] 예기치 못한 오류 — %s: %s" % (e.__class__.__name__, e), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
