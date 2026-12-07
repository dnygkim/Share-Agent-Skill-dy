#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SEO · GEO 점검 도구 — 설계(화면설계서 입력) · 디자인(시안) · 퍼블리싱 화면(정적 HTML 폴더)을 읽어 SEO · GEO 12항목 가운데 기계로 잴 수 있는 것을 재고,
G-4 리포트 원고(md)를 쓴다. 표준 라이브러리만 쓴다. 단계별로 무엇을 넣고 무엇으로 확인하는지는 rules/seo-geo.md §3.

사용법 (리포 루트 기준):
    python scripts/seo_geo.py plan   --frd "{화면설계서 입력 frd-*.json}" [...] [--json]
    python scripts/seo_geo.py check  --ws "output/{slug}/F. 퍼블리싱/{폴더}" --out "{결과 폴더}" [--brand 서비스명] [--start 화면ID]
        [--exclude "패턴,패턴"] [--frd "{화면설계서 입력}" ...] [--stage design] [--site-root 폴더] [--prd "PRD 원고 폴더나 파일"]
        [--manual 파일] [--date YYYY-MM-DD] [--json]
    python scripts/seo_geo.py report --data "{결과 폴더}/seo-geo.json" -o "{원고}.md" [--project 프로젝트명] [--code 코드]
        [--author 작성자] [--date YYYY-MM-DD] [--version v0.1] [--prev "{앞 판 원고}.md"] [--change "개정 내용"]
    python scripts/seo_geo.py skills [--json]

plan    설계 단계(D-3) 점검 — 화면설계서 입력의 화면별 「검색 · AI 노출」 정의(seo 칸)를 읽어, 색인 여부가 정해졌는지와 색인 대상 화면에
        제목 · 설명 · 큰 제목이 적혔는지 본다(답 문장의 자리 · 대표 질의 · 구조화 데이터 타입이 비면 주의). 관리자 화면은 정의가 없어도 색인 제외로 본다.
        파일을 쓰지 않는다. 종료 코드: 실패 1건 이상이면 1 · 없으면 0 · 입력 오류 2.
check   퍼블리싱 폴더는 읽기만 하고 측정 원본 {결과 폴더}/seo-geo.json 을 쓴다. 요약을 출력한다(--json 이면 요약 JSON).
        사람 확인 결과는 {결과 폴더}/seo-geo.manual.json(또는 --manual 파일)에서 읽어 함께 싣는다. 파일이 없으면 양식을 만들어 두고
        (있으면 건드리지 않는다) 전부 「미확인」으로 적는다 — 양식을 채운 뒤 check 를 다시 돌리면 판단 결과와 「미흡」 지적이 측정 원본에 실린다.
        종료 코드: 실패 판정(자동 점검의 실패 · 사람 확인의 미흡 「상」)이 1건이라도 있으면 1 · 없으면 0 · 입력 오류 2.
        --frd 를 주면 화면설계서에서 색인 제외로 정한 화면을 --exclude 에 더하고, 색인 대상 화면의 제목 · 설명 · 큰 제목이 화면설계서에 정한 값과
        같은지도 본다(다르면 주의). --stage design 은 디자인 단계(E) 구조 점검이다 — --ws 에 시안 폴더({시안}/{pc|mobile})를 주면 시안이 정하는
        구조 · 내용 점검(아래 DESIGN_SCOPE)만 재고 측정 원본을 seo-geo.design.json 으로 쓴다. 사람 확인은 읽지도 만들지도 않는다.
report  seo-geo.json 을 읽어 리포트 원고(md)를 쓴다. 원고는 scripts/build_doc.py 의 규칙을 따른다 — 넘기기 전에
        python scripts/build_doc.py {원고}.md --check 로 점검하고, 같은 도구로 문서형 HTML 을 만든다.
        재점검으로 판을 올릴 때는 --version 과 함께 --prev 로 앞 판 원고를 알려 준다 — 그 개정 이력 행을 이어 받고 이번 판의 행(--change)을 맨 위에 더한다.
skills  외부 SEO · GEO 스킬(선택 설치 · 아래 SKILLS)이 설치돼 있는지 본다. 없어도 check · report 는 그대로 쓴다. 이 명령도 네트워크를 쓰지
        않는다 — 최신 판 확인 · 갱신은 scripts/skills_update.py 가 한다.

점검 화면    publish.json 이 있으면 screens[] 가운데 파일(file 값, 없으면 {화면ID}.html)이 있는 Page 화면이다. 본 화면에 들어가는 화면ID(팝업 · 레이어 등)는
            따로 세고 점검하지 않는다. publish.json 이 없으면 폴더 바로 아래 *.html 전부다(00_ 로 시작하는 것 · .states.html 로 끝나는 것 제외).
색인 대상    관리자(channel 이 BO 이거나 화면ID가 BO- 로 시작) · --exclude 패턴(화면ID 기준 글롭)에 맞는 화면을 뺀 나머지 — 추정값이다.
            색인 제외 화면은 색인 지시(1-5)와 마크업 · 링크 결함(아래 EVERY_SCREEN)만 판정하고, 검색 · AI 답변 노출용 값과 구조(설명 · 대표 주소 ·
            제목 위계 · 고아 화면 · 공유 메타 · 사이트 이름 등)는 색인 대상 화면만 판정한다.
시작 화면    --start → publish.json 의 no 가 "1" 인 화면 → index.html → 첫 점검 화면. 채널이 여럿이면 채널마다 첫 화면을 시작점으로 더한다.
사이트 파일  robots.txt · sitemap.xml · llms.txt 는 --site-root(없으면 퍼블리싱 폴더)에서 찾는다. 「/」로 시작하는 주소도 그 폴더를 뿌리로 푼다.
판정        통과 / 주의 / 실패 / 대상 외 / 인계. 문턱값은 아래 LIMITS, 점검 목록은 CHECKS 에 모았다.
사람 확인    충족 / 미흡 / 미확인 / 대상 외. 확인할 것은 아래 MANUAL 에 모았다.

같은 입력이면 같은 출력이다 — 목록은 정렬해 쓰고, 날짜는 인자로 받는다(없을 때만 오늘). 파일 이름은 대소문자까지 글자 그대로 견준다
(Windows · macOS 가 같은 답을 내고, 대소문자를 가리는 배포 서버에서 끊어질 링크를 잡는다). 네트워크를 쓰지 않는다. Python 3.9 호환.
"""
import argparse
import fnmatch
import glob
import json
import os
import posixpath
import re
import sys
import unicodedata
from datetime import date
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

TOOL = "seo_geo.py v0.1"
FORM = "seo-geo-check"

# 문턱값 — 판정 기준을 바꿀 때는 여기만 고친다.
LIMITS = {
    "title_min": 10,        # 1-2 제목 글자 수 하한
    "title_max": 60,        # 1-2 제목 글자 수 상한
    "desc_min": 40,         # 1-3 설명 글자 수 하한
    "desc_max": 160,        # 1-3 설명 글자 수 상한
    "text_min": 200,        # 1-8 스크립트 없이 보이는 본문 글자 수 하한
    "img_warn_kb": 300,     # 2-4 이미지 파일 주의 기준(KB 초과)
    "img_fail_kb": 1024,    # 2-4 이미지 파일 실패 기준(KB 초과 · 1MB)
    "css_kb": 200,          # 2-6 화면이 불러오는 로컬 CSS 합계(KB 초과)
    "js_kb": 300,           # 2-6 화면이 불러오는 로컬 JS 합계(KB 초과)
    "ext_domains": 4,       # 2-7 외부 자원 도메인 수(이상)
    "click_depth": 4,       # 3-4 시작 화면에서 누르는 횟수(이상)
    "lead_min": 40,         # 6-3 h1 다음 첫 문단 글자 수 하한
    "screens_show": 5,      # 지적 · 표에 적는 화면ID 수(넘으면 「외 N」)
}

PASS, WARN, FAIL, NA, HAND = "통과", "주의", "실패", "대상 외", "인계"
ASK = "사람 확인"                                            # 항목 상태 — 자동 점검으로 판정이 나지 않은 항목
R_OK, R_BAD, R_WAIT = "충족", "미흡", "미확인"               # 사람 확인의 판단 결과(대상이 아니면 NA)
MANUAL_FORM, MANUAL_FILE = "seo-geo-manual", "seo-geo.manual.json"
LEVELS = ("상", "중", "하")

SKIP_TYPES = ("Menu", "Folder", "Group")                     # publish_track.py 와 같은 값 — 화면이 아닌 줄
INSIDE_RE = re.compile(r"^(.+-\d{5})[PLTB]\d{1,2}$")         # publish_track.py 의 INSIDE_RE 와 같은 식 — 본 화면에 들어가는 화면ID
SCREEN_ID_RE = re.compile(r"(?<![A-Za-z0-9])[A-Z]{2,3}(?:-[A-Z0-9]{2,4}){2,4}-\d{5}(?:[PLTB]\d{1,2})?(?![A-Za-z0-9])")

ITEMS = [(1, "크롤링 · 색인"), (2, "속도 · 모바일"), (3, "내부 링크"), (4, "FAQ · 구조화 데이터"), (5, "구매 의도"), (6, "답 먼저 구조"),
         (7, "브랜드 정보 일관성"), (8, "콘텐츠 갱신"), (9, "링크 · 언급"), (10, "리뷰"), (11, "AI 답변 노출"), (12, "측정")]

# 자동 점검 — (점검 ID, 이름, 되돌릴 단계). 점검 ID = 항목 번호-순번. 5 구매 의도는 자동 점검이 없다.
CHECKS = [
    ("1-1", "문서 언어", "F"), ("1-2", "제목", "F"), ("1-3", "설명", "F"), ("1-4", "대표 주소", "F · 개발 인계"),
    ("1-5", "색인 지시", "F · 개발 인계"), ("1-6", "사이트 파일", "개발 인계"), ("1-7", "이동 방식", "F"), ("1-8", "본문 글자", "F"),
    ("2-1", "화면 폭 지정", "F"), ("2-2", "이미지 크기 속성", "F"), ("2-3", "지연 로딩", "F"), ("2-4", "이미지 용량", "F"),
    ("2-5", "렌더 차단 스크립트", "F"), ("2-6", "스타일 · 스크립트 용량", "F"), ("2-7", "외부 자원", "F"),
    ("3-1", "끊어진 내부 링크", "F"), ("3-2", "빈 링크", "F"), ("3-3", "고아 화면", "D-1 · F"), ("3-4", "클릭 깊이", "D-1"),
    ("3-5", "링크 글자", "F · D-3"), ("3-6", "경로 표시", "D-3 · F"),
    ("4-1", "구조화 데이터 문법", "F"), ("4-2", "화면 유형별 타입", "F · 값은 개발 인계"), ("4-3", "필수 속성", "F · 값은 개발 인계"),
    ("4-4", "화면과 일치", "F · D-3"), ("4-5", "공유 메타", "F"),
    ("6-1", "큰 제목", "F · D-3"), ("6-2", "제목 위계", "F"), ("6-3", "첫 문단", "D-3 · B"), ("6-4", "질문형 소제목", "D-3 · F"),
    ("7-1", "사이트 이름 표기", "F · B"), ("7-2", "연락처 · 사업자 정보", "F · B"),
    ("8-1", "날짜 표기", "F"), ("8-2", "연도 표기", "F"),
    ("9-1", "외부 링크 표기", "F"),
    ("10-1", "리뷰 표기", "F · 개발 인계"),
    ("11-1", "AI 크롤러 정책", "개발 인계"), ("11-2", "미리보기 차단", "F"), ("11-3", "llms.txt", "개발 인계"), ("11-4", "근거 표기", "D-3 · B"),
    ("12-1", "분석 태그", "개발 인계"), ("12-2", "소유 확인", "운영 인계"),
]

# 사람 확인 — 기계로 재지 못해 문서와 화면을 보고 판단하는 것. (확인 ID, 확인할 것, 미흡일 때 되돌릴 단계). 확인 ID = 항목 번호-M순번.
MANUAL = [
    ("1-M1", "색인에서 뺄 화면 범위(로그인 뒤 · 주문 · 결제 · 관리자)의 확정과 --exclude 반영 여부", "D-1"),
    ("4-M1", "자주 묻는 질문 영역이 필요한 화면의 화면설계 반영 여부", "D-3"),
    ("5-M1", "PRD 의 페르소나 · 구매 단계별 대표 질의와 그 질의에 답하는 화면의 대응 여부", "B"),
    ("6-M1", "검색으로 들어올 화면의 첫 문단이 그 화면이 답해야 하는 질문의 답인지 여부", "D-3"),
    ("7-M1", "서비스 이름 · 주소 · 연락처 표기 정본의 확정 여부", "B"),
    ("8-M1", "값이 바뀌는 화면(가격 · 일정 · 수치)의 갱신일 표기 자리 유무", "D-3"),
    ("9-M1", "다른 곳에서 인용할 만한 근거 자료(수치 · 출처)의 화면 수록 여부", "B"),
    ("10-M1", "리뷰 · 평점 표기가 실제 사용자 리뷰의 값인지 여부(임의 값 · 대가성 리뷰 표기 금지)", "B"),
    ("11-M1", "AI 크롤러 허용 / 차단 정책의 결정 여부", "B"),
    ("12-M1", "성과로 볼 측정 지표의 PRD 기재 여부", "B"),
]
# 인계 항목의 고정 문구 (항목 번호 → (받는 쪽, 문구)). 「인계」 판정에서 나온 것은 점검할 때 뒤에 더한다.
HANDOFF = {
    1: [("개발", "robots.txt · sitemap.xml · canonical · 응답 코드(404 · 301) · 서버 렌더링 여부")],
    2: [("개발", "실제 속도 측정(Core Web Vitals — LCP · INP · CLS)")],
    4: [("개발", "구조화 데이터의 실제 값 채우기")],
    8: [("운영", "콘텐츠 갱신 주기와 담당")],
    9: [("운영", "외부 링크 · 언급 확보(사람이 하는 일)")],
    10: [("운영", "리뷰 수집 · 답글")],
    11: [("운영", "AI 답변 언급 측정 — 대표 질의를 AI 서비스에 물어 본 결과 기록(배포 뒤)")],
    12: [("개발", "분석 태그 · 전환 이벤트"), ("운영", "검색 등록(구글 서치 콘솔 · 네이버 서치어드바이저)과 기준선 기록")],
}

AI_BOTS = ("GPTBot", "OAI-SearchBot", "ClaudeBot", "PerplexityBot", "Google-Extended", "Applebot-Extended", "CCBot")
ANALYTICS = ("googletagmanager.com", "gtag(", "google-analytics.com", "wcs.naver.net")
VERIFY = ("google-site-verification", "naver-site-verification")
VAGUE = ("더보기", "자세히", "자세히보기", "여기", "클릭", "바로가기", "more")      # 빈칸 · 기호를 뺀 글자가 이것뿐인 링크
REVIEW_WORDS = ("리뷰", "후기", "평점", "별점")
CRUMB_WORDS = ("breadcrumb", "경로", "현재 위치")                # nav 의 aria-label 에 이 말이 있으면 경로 표시로 본다
AUTHOR_RE = re.compile(r"작성자|글쓴이|저자|에디터|기자")
IMG_EXT = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".avif", ".svg", ".bmp")
FONT_EXT = (".woff2", ".woff", ".ttf", ".otf", ".eot")

# 구조화 데이터 — 타입별 필수 속성 · 같은 계열로 보는 타입 · 화면 유형별 권장 타입
REQUIRED = {"Product": ("name", "image", "offers"), "Organization": ("name", "url"), "WebSite": ("name", "url"),
            "BreadcrumbList": ("itemListElement",), "FAQPage": ("mainEntity",), "Article": ("headline", "datePublished")}
ALIAS = {"NewsArticle": "Article", "BlogPosting": "Article", "TechArticle": "Article", "Corporation": "Organization",
         "LocalBusiness": "Organization", "OnlineStore": "Organization", "Store": "Organization", "ProductGroup": "Product"}
RECOMMEND = {"메인": ("Organization", "WebSite"), "상품 상세": ("Product",), "목록": ("ItemList", "BreadcrumbList"),
             "FAQ": ("FAQPage",), "글 상세": ("Article",)}
MAIN_NAMES = ("메인", "홈", "main", "home", "메인화면", "홈화면", "메인페이지")     # 화면 이름이 이 말과 같으면 메인으로 본다(빈칸 무시)
# 색인 제외 화면(관리자 · --exclude)에도 판정하는 점검 — 색인 지시와, 어느 화면에서든 결함인 마크업 · 링크. 나머지는 색인 대상 화면만 판정한다.
# 점검 함수가 cx.pages(전 화면)를 도는지 cx.index(색인 대상)를 도는지와 맞춰 둔다. 1-2 는 title 유무만 전 화면이다.
EVERY_SCREEN = ("1-1", "1-2", "1-5", "1-7", "2-1", "2-2", "2-3", "2-4", "2-5", "2-6", "2-7", "3-1", "3-2", "3-5", "4-1", "4-3", "4-4", "8-2", "9-1")
# 디자인 단계 구조 점검(check --stage design)의 범위 — 시안이 정하는 구조 · 내용만 잰다. 머리 정보 · 구조화 데이터 · 사이트 파일은 퍼블리싱 화면에서 잰다
DESIGN_SCOPE = ("1-8", "2-4", "3-5", "3-6", "6-1", "6-2", "6-3", "6-4", "7-2", "11-4")

TEL_RE = re.compile(r"(?<![\d-])(?:0\d{1,2}-\d{3,4}-\d{4}|1[5-8]\d{2}-\d{4})(?![\d-])")       # 대표번호는 15xx ~ 18xx (연도 범위 1999-2024 와 구분)
BIZ_RE = re.compile(r"(?<![\d-])\d{3}-\d{2}-\d{5}(?![\d-])")
DATE_RE = re.compile(r"(?<!\d)(?:19|20)\d{2}[-./]\s?(?:0?[1-9]|1[0-2])[-./]\s?(?:0?[1-9]|[12]\d|3[01])(?!\d)"
                     r"|(?:19|20)\d{2}년\s*\d{1,2}월\s*\d{1,2}일")
COPY_RE = re.compile(r"(?:©|ⓒ|\(c\)|copyright)[^0-9]{0,40}?((?:19|20)\d{2})(?:\s?[-–~]\s?((?:19|20)\d{2}))?", re.I)
CSS_URL_RE = re.compile(r"url\(\s*(?:\"([^\"]*)\"|'([^']*)'|([^)\"']*))\s*\)", re.I)
CSS_IMPORT_RE = re.compile(r"@import\s+(?:url\(\s*)?[\"']?([^\"')\s;]+)", re.I)

INLINE = frozenset(("a", "abbr", "b", "bdi", "bdo", "cite", "code", "data", "del", "dfn", "em", "font", "i", "ins", "kbd", "mark", "q", "s",
                    "samp", "small", "span", "strong", "sub", "sup", "time", "u", "var", "wbr"))
HEAD_TAGS = ("h1", "h2", "h3", "h4", "h5", "h6")
PARA_TAGS = ("p", "dd", "li", "blockquote")                  # 「문단」으로 세는 요소 — 링크 밖 글자가 있을 때만 문단이다
P_CLOSERS = frozenset(("address", "article", "aside", "blockquote", "details", "div", "dl", "fieldset", "figcaption", "figure", "footer", "form",
                       "h1", "h2", "h3", "h4", "h5", "h6", "header", "hr", "main", "menu", "nav", "ol", "p", "pre", "section", "table", "ul"))
NATIVE_CLICK = frozenset(("a", "button", "input", "select", "textarea", "summary", "label", "option", "area", "details"))


# ------------------------------------------------------------------ 도우미

def nfc(s):
    """글자를 완성형(NFC)으로 — macOS 가 자모 분리형으로 돌려주는 한글 파일 이름을 적거나 견줄 때 쓴다."""
    return unicodedata.normalize("NFC", str(s))


def squash(s):
    """빈칸 · 줄바꿈 묶음을 빈칸 하나로."""
    return re.sub(r"\s+", " ", s or "").strip()


def today():
    return date.today().isoformat()


def valid_day(s):
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", s or ""):
        return False
    try:
        date(int(s[:4]), int(s[5:7]), int(s[8:10]))
    except ValueError:
        return False
    return True


def die(msg):
    """입력 오류 — 종료 코드 2."""
    sys.stderr.write("[ERROR] %s\n" % msg)
    sys.exit(2)


def read_text(path, sniff=False):
    """파일을 글자로 읽는다 — BOM 을 떼고 UTF-8 로 읽되 깨진 글자는 바꿔 둔다. sniff 면 문서 머리에 적힌 charset(HTML 의 meta)을 먼저 따른다."""
    raw = Path(path).read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        return raw[3:].decode("utf-8", "replace")
    if sniff:
        m = re.search(br"charset\s*=\s*[\"']?\s*([A-Za-z0-9_\-]+)", raw[:4096], re.I)
        if m:
            try:
                return raw.decode(m.group(1).decode("ascii", "replace").lower())
            except (LookupError, UnicodeDecodeError):
                pass
    return raw.decode("utf-8", "replace")


def write_text(path, text):
    """UTF-8 · LF 고정 쓰기 — Path.write_text(newline=) 는 Python 3.10 부터라 쓰지 않는다."""
    with open(str(path), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def read_json(p):
    p = Path(p)
    if not p.is_file():
        die("파일 부재: %s" % p)
    try:
        return json.loads(read_text(p))
    except json.JSONDecodeError as e:
        die("%s: JSON 오류 %d행 %d열 — %s" % (p.name, e.lineno, e.colno, e.msg))


def write_json(p, data):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    write_text(p, json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def text_size(path):
    """글자 파일(CSS · JS)의 크기 — 줄바꿈을 LF 로 맞춘 바이트 수. 받는 쪽 OS 의 줄바꿈 변환(CRLF)에 따라 측정값이 달라지지 않게 한다."""
    try:
        with open(str(path), "rb") as f:
            return len(f.read().replace(b"\r\n", b"\n"))
    except OSError:
        return 0


def fmt_size(n):
    if n >= 1024 * 1024:
        return "%.1fMB" % (n / (1024.0 * 1024.0))
    return "%dKB" % (max(1, int(round(n / 1024.0))) if n else 0)


def span(vals, unit=""):
    """값 범위 한 줄 — 하나면 그 값, 여럿이면 최소~최대."""
    lo, hi = min(vals), max(vals)
    return "%d%s" % (lo, unit) if lo == hi else "%d~%d%s" % (lo, hi, unit)


def brief(ids, n=None):
    """화면ID 목록 한 줄 — n개까지 적고 넘으면 「외 N」."""
    n = n or LIMITS["screens_show"]
    ids = list(ids)
    return " · ".join(ids) if len(ids) <= n else " · ".join(ids[:n]) + " 외 %d" % (len(ids) - n)


def tally(values):
    """값 → 나온 횟수."""
    cnt = {}
    for v in values:
        cnt[v] = cnt.get(v, 0) + 1
    return cnt


# ------------------------------------------------------------------ HTML 읽기

class Scan(HTMLParser):
    """화면 파일을 한 번 훑어 점검에 쓰는 값을 모은다. 깨진 마크업은 읽은 데까지만 쓴다."""

    def __init__(self):
        HTMLParser.__init__(self, convert_charrefs=True)
        self.lang = None            # html lang (None = 속성 없음)
        self.title = None           # 문서 제목 (None = title 요소 없음)
        self.metas = []             # (이름, content) — name · property · http-equiv · itemprop
        self.links = []             # link 요소 {rel, href, as}
        self.scripts = []           # {src, async, defer, type, head, text}
        self.jsonld = []            # JSON-LD 블록 원문
        self.styles = []            # style 요소 원문 · style 속성 값
        self.headings = []          # {level, text, paras: [제목 뒤 문단 글자 수 …]}
        self.anchors = []           # {href, text, aria, title, rel, target, alts, onclick}
        self.images = []            # {src, alt, width, height, loading, srcset}
        self.media = []             # source[srcset] · video[poster] 주소
        self.times = []             # time[datetime] 값
        self.onclick = 0            # onclick 이 달린 비링크 요소 수
        self.nosnippet = 0          # data-nosnippet 요소 수
        self.tables = 0
        self.lists = 0
        self.dls = 0
        self.navs = []              # {aria, cls}
        self.crumb = False          # class 에 breadcrumb 이 든 요소가 있는가
        self.author_mark = False    # rel=author · class 의 author · byline · writer
        self.ids = set()            # id · a[name] — 조각 링크의 도착점
        self.itemtypes = set()      # 마이크로데이터 itemtype 의 끝 낱말
        self.text = []              # 스크립트 없이 보이는 본문 글자 조각
        self._head = False
        self._raw = None            # script · style 안(원문 수집 중)
        self._raw_buf = []
        self._script = None
        self._hide = 0              # noscript · template 깊이
        self._svg = 0
        self._svg_skip = 0          # svg 안 title · desc · metadata
        self._title_buf = None
        self._a = None              # 열려 있는 a
        self._btn = 0               # 열려 있는 button 수
        self._hx = None             # 열려 있는 제목
        self._blocks = []           # 열려 있는 문단 수집기
        self._list_depth = 0
        self._dl_depth = 0

    # -- 수집기 --------------------------------------------------
    def _ld(self):
        return (1 if self._a is not None else 0) + self._btn

    def _sep(self):
        """블록 경계 — 글자 조각 사이에 빈칸 하나를 둔다(붙여 쓴 마크업에서 낱말이 붙지 않게)."""
        self.text.append(" ")
        if self._a is not None:
            self._a["text"].append(" ")
        if self._hx is not None:
            self._hx["buf"].append(" ")
        for b in self._blocks:
            b["buf"].append(" ")

    def _close_a(self):
        a = self._a
        if a is None:
            return
        self._a = None
        a["text"] = squash("".join(a["text"]))
        self.anchors.append(a)

    def _close_hx(self):
        if self._hx is not None:
            text = squash("".join(self._hx["buf"])) or squash(" ".join(self._hx["alts"]))      # 글자 없이 로고 이미지만 든 제목 → alt
            self.headings.append({"level": self._hx["level"], "text": text, "paras": []})
            self._hx = None

    def _close_block(self, tag, depth=None):
        """열려 있는 문단 수집기 가운데 맨 뒤의 tag 하나를 닫는다. depth 를 주면 그 목록 깊이의 것만."""
        for k in range(len(self._blocks) - 1, -1, -1):
            b = self._blocks[k]
            if b["tag"] == tag and (depth is None or b["depth"] == depth):
                del self._blocks[k]
                total, plain = len(squash("".join(b["buf"]))), len(squash("".join(b["plain"])))
                if plain and 0 <= b["h"] < len(self.headings):      # 링크 글자뿐인 조각(메뉴 · 더보기)은 문단으로 세지 않는다
                    self.headings[b["h"]]["paras"].append(total)
                return

    def finish(self):
        """끝까지 닫히지 않은 수집기를 닫는다."""
        self._close_a()
        self._close_hx()
        while self._blocks:
            self._close_block(self._blocks[-1]["tag"])
        if self._title_buf is not None:
            self.title = squash("".join(self._title_buf))
            self._title_buf = None

    # -- html.parser 가 부르는 것 -----------------------------------
    def handle_starttag(self, tag, attrs):
        if tag in ("noscript", "template"):
            self._hide += 1
            return
        if self._hide:
            return
        a = {}
        for k, v in attrs:
            if k not in a:                                   # 같은 속성이 겹치면 브라우저처럼 첫 값을 쓴다
                a[k] = "" if v is None else v
        if tag not in INLINE:
            self._sep()
        if tag in P_CLOSERS:
            self._close_block("p")
        if tag == "li":
            self._close_block("li", self._list_depth)
        elif tag in ("dd", "dt"):
            self._close_block("dd", self._dl_depth)
        # 어느 요소에나 올 수 있는 속성
        if a.get("id", "").strip():
            self.ids.add(a["id"].strip())
        if "data-nosnippet" in a:
            self.nosnippet += 1
        cls = a.get("class", "").lower()
        if "breadcrumb" in cls:
            self.crumb = True
        if "author" in cls or "byline" in cls or "writer" in cls:
            self.author_mark = True
        for t in a.get("itemtype", "").split():
            self.itemtypes.add(re.split(r"[/#]", t)[-1])
        if a.get("style", "").strip():
            self.styles.append(a["style"])
        if "onclick" in a and tag not in NATIVE_CLICK:
            self.onclick += 1
        # 요소별
        if tag == "html":
            if "lang" in a:
                self.lang = a["lang"].strip()
        elif tag == "head":
            self._head = True
        elif tag == "body":
            self._head = False
        elif tag == "title":
            if self._svg:
                self._svg_skip += 1
            elif self.title is None and self._title_buf is None:
                self._title_buf = []
        elif tag in ("desc", "metadata"):
            if self._svg:
                self._svg_skip += 1
        elif tag == "svg":
            self._svg += 1
        elif tag == "meta":
            key = (a.get("name") or a.get("property") or a.get("http-equiv") or a.get("itemprop") or "").strip().lower()
            if key:
                self.metas.append((key, a.get("content", "")))
        elif tag == "link":
            self.links.append({"rel": a.get("rel", "").lower().split(), "href": a.get("href", "").strip(), "as": a.get("as", "").strip().lower()})
        elif tag == "script":
            self._script = {"src": a.get("src", "").strip(), "async": "async" in a, "defer": "defer" in a,
                            "type": a.get("type", "").strip().lower(), "head": self._head, "text": ""}
            self.scripts.append(self._script)
            self._raw, self._raw_buf = "script", []
        elif tag == "style":
            self._raw, self._raw_buf = "style", []
        elif tag == "a":
            self._close_a()
            if a.get("name", "").strip():
                self.ids.add(a["name"].strip())
            self._a = {"href": a["href"].strip() if "href" in a else None, "text": [], "aria": squash(a.get("aria-label", "")),
                       "title": squash(a.get("title", "")), "rel": a.get("rel", "").lower().split(),
                       "target": a.get("target", "").strip().lower(), "alts": [], "onclick": "onclick" in a}
            if "author" in self._a["rel"]:
                self.author_mark = True
        elif tag == "button":
            self._btn += 1
        elif tag == "img":
            img = {"src": a.get("src", "").strip(), "alt": squash(a["alt"]) if "alt" in a else None, "width": a.get("width", "").strip(),
                   "height": a.get("height", "").strip(), "loading": a.get("loading", "").strip().lower(), "srcset": a.get("srcset", "")}
            self.images.append(img)
            if self._a is not None and img["alt"]:
                self._a["alts"].append(img["alt"])
            if self._hx is not None and img["alt"]:
                self._hx["alts"].append(img["alt"])
        elif tag == "source":
            if a.get("srcset", "").strip():
                self.media.append(a["srcset"])
        elif tag == "video":
            if a.get("poster", "").strip():
                self.media.append(a["poster"].strip())
        elif tag == "time":
            if a.get("datetime", "").strip():
                self.times.append(a["datetime"].strip())
        elif tag == "table":
            self.tables += 1
        elif tag in ("ul", "ol"):
            self.lists += 1
            self._list_depth += 1
        elif tag == "dl":
            self.dls += 1
            self._dl_depth += 1
        elif tag == "nav":
            self.navs.append({"aria": squash(a.get("aria-label", "")), "cls": a.get("class", "")})
        elif tag in HEAD_TAGS:
            self._close_hx()
            self._hx = {"level": int(tag[1]), "buf": [], "alts": []}
        if tag in PARA_TAGS:
            depth = self._list_depth if tag == "li" else (self._dl_depth if tag == "dd" else 0)
            self._blocks.append({"tag": tag, "depth": depth, "buf": [], "plain": [], "a0": self._ld(), "h": len(self.headings) - 1})

    def handle_endtag(self, tag):
        if self._raw:
            if tag == self._raw:
                text = "".join(self._raw_buf)
                if tag == "script" and self._script is not None:
                    self._script["text"] = text
                    if self._script["type"].startswith("application/ld+json"):
                        self.jsonld.append(text)
                    self._script = None
                elif tag == "style":
                    self.styles.append(text)
                self._raw, self._raw_buf = None, []
            return
        if tag in ("noscript", "template"):
            self._hide = max(0, self._hide - 1)
            return
        if self._hide:
            return
        if tag == "head":
            self._head = False
        elif tag == "title":
            if self._svg:
                self._svg_skip = max(0, self._svg_skip - 1)
            elif self._title_buf is not None:
                self.title = squash("".join(self._title_buf))
                self._title_buf = None
        elif tag in ("desc", "metadata"):
            if self._svg:
                self._svg_skip = max(0, self._svg_skip - 1)
        elif tag == "svg":
            self._svg = max(0, self._svg - 1)
            if not self._svg:
                self._svg_skip = 0
        elif tag == "a":
            self._close_a()
        elif tag == "button":
            self._btn = max(0, self._btn - 1)
        elif tag in HEAD_TAGS:
            self._close_hx()
        elif tag in ("ul", "ol"):
            self._close_block("li", self._list_depth)
            self._list_depth = max(0, self._list_depth - 1)
        elif tag == "dl":
            self._close_block("dd", self._dl_depth)
            self._dl_depth = max(0, self._dl_depth - 1)
        if tag in PARA_TAGS:
            self._close_block(tag)
        if tag not in INLINE:
            self._sep()

    def handle_data(self, data):
        if self._raw:
            self._raw_buf.append(data)
            return
        if self._hide or self._svg_skip:
            return
        if self._title_buf is not None:
            self._title_buf.append(data)
            return
        if self._head:                                       # head 안에 잘못 놓인 글자는 본문으로 세지 않는다
            return
        self.text.append(data)
        if self._a is not None:
            self._a["text"].append(data)
        if self._hx is not None:
            self._hx["buf"].append(data)
        depth = self._ld()
        for b in self._blocks:
            b["buf"].append(data)
            if depth <= b["a0"]:                             # 문단 안에서 새로 열린 링크 · 버튼의 글자는 본문 글자로 세지 않는다
                b["plain"].append(data)


# ------------------------------------------------------------------ 파일 · 주소

class Tree(object):
    """폴더 목록을 한 번씩만 읽어 두고, 경로가 글자 그대로(대소문자까지) 있는지 본다.

    Windows · macOS 는 대소문자를 가리지 않고 파일을 열지만 배포 서버는 가리는 경우가 많다 — 어느 OS에서 돌려도 같은 답이 나오게 이름을 직접 견준다.
    한글 이름은 완성형(NFC)으로 맞춰 견준다(macOS 의 자모 분리형 대응).
    """

    def __init__(self):
        self._ls = {}

    def names(self, folder):
        """그 폴더의 {완성형 이름: 디스크의 이름}."""
        key = str(folder)
        if key not in self._ls:
            try:
                got = os.listdir(key)
            except OSError:
                got = []
            self._ls[key] = dict((nfc(n), n) for n in got)
        return self._ls[key]

    def find(self, base, rel):
        """base 아래 rel(「/」 구분)의 실제 경로와 「대소문자만 다른 이름이 있는가」. 없으면 경로 자리에 None."""
        cur = Path(base)
        for part in rel.split("/"):
            if part in ("", "."):
                continue
            if part == "..":
                cur = cur.parent
                continue
            names = self.names(cur)
            want = nfc(part)
            if want not in names:
                low = want.lower()
                return None, any(k.lower() == low for k in names)
            cur = cur / names[want]
        return cur, False


class Ctx(object):
    """점검 한 번에 쓰는 값 묶음."""

    def __init__(self):
        self.ws = None              # 퍼블리싱 폴더
        self.root = None            # 사이트 뿌리(사이트 파일 · 「/」 주소의 기준)
        self.ws_prefix = ""         # 사이트 뿌리에서 본 퍼블리싱 폴더("" = 같은 폴더 · None = 뿌리 밖)
        self.tree = Tree()
        self.from_publish = False
        self.pages = []             # 점검 화면
        self.index = []             # 그 가운데 색인 대상
        self.order = {}             # 화면ID → 순서
        self.by_sid = {}
        self.by_rel = {}            # 파일 경로 → 점검 화면ID
        self.todo_rel = {}          # 파일 경로 → 미제작 · 본 화면에 포함된 화면ID
        self.own_hosts = set()      # canonical · og:url 에 적힌 자기 도메인
        self.start = ""
        self.start_why = ""
        self.starts = []            # 시작 화면(채널별 포함)
        self.site = {}
        self.brand = ""
        self.year = 0
        self.counts = {}
        self.checks = []
        self.plan = {}              # 화면ID → 화면설계서의 「검색 · AI 노출」 정의(색인 대상 화면 · --frd 를 준 때만)
        self._css = {}

    def sort(self, sids):
        return sorted(set(sids), key=lambda s: self.order.get(s, 1 << 30))

    def css_text(self, path):
        key = str(path)
        if key not in self._css:
            try:
                self._css[key] = read_text(path)
            except OSError:
                self._css[key] = ""
        return self._css[key]

    def scope(self):
        """색인 대상만 판정하는 점검의 측정값 꼬리."""
        n = len(self.pages) - len(self.index)
        return " · 색인 제외 %d장은 판정 대상 밖" % n if n else ""


def ref_kind(href):
    """주소 글자의 종류 — blank(빈 href) · hash(#) · void(javascript:void 류) · script(javascript: 실행) · frag(화면 안 조각) ·
    ext(http · https) · other(mailto · tel 등) · local(로컬 파일)."""
    h = (href or "").strip()
    low = h.lower()
    if h == "":
        return "blank"
    if h == "#":
        return "hash"
    if low.startswith("javascript:"):
        code = low[len("javascript:"):].strip().rstrip(";").strip()
        return "void" if (code == "" or code.startswith("void") or code in ("return false", "//")) else "script"
    if h.startswith("#"):
        return "frag"
    if h.startswith("//"):
        return "ext"
    m = re.match(r"^([a-zA-Z][a-zA-Z0-9+.\-]*):", h)
    if m:
        return "ext" if m.group(1).lower() in ("http", "https") else "other"
    return "local"


def host_of(url):
    u = url.strip()
    if u.startswith("//"):
        u = "https:" + u
    try:
        return (urlsplit(u).hostname or "").lower()
    except ValueError:
        return ""


def locate(cx, base_rel, url):
    """로컬 주소가 가리키는 파일을 찾는다. base_rel = 그 주소가 적힌 파일의 퍼블리싱 폴더 기준 경로.

    돌려주는 값: rel(퍼블리싱 폴더 기준 경로 · 폴더 밖이면 None) · path(실제 파일 · 없으면 None) · loose(대소문자만 다른 이름이 있는가) · self(같은 파일인가)
    """
    none = {"rel": None, "path": None, "loose": False, "self": False}
    try:
        path = unquote(urlsplit(url).path)
    except ValueError:
        return none
    if not path:
        return {"rel": base_rel, "path": None, "loose": False, "self": True}
    if path.startswith("/"):                                 # 사이트 뿌리 기준
        base, rel = cx.root, posixpath.normpath(path.lstrip("/") or ".")
        if cx.ws_prefix == "":
            ws_rel = rel
        elif cx.ws_prefix is not None and (rel + "/").startswith(cx.ws_prefix):
            ws_rel = rel[len(cx.ws_prefix):] or "."
        else:
            ws_rel = None
    else:
        if base_rel is None:
            return none
        base, rel = cx.ws, posixpath.normpath(posixpath.join(posixpath.dirname(base_rel), path))
        ws_rel = None if rel == ".." or rel.startswith("../") else rel
    found, loose = cx.tree.find(base, rel)
    if found is not None and (path.endswith("/") or os.path.isdir(str(found))):     # 폴더 주소 → 그 안의 index.html
        found, loose = cx.tree.find(found, "index.html")
        ws_rel = posixpath.normpath(posixpath.join(ws_rel, "index.html")) if ws_rel is not None else None
    if found is not None and not os.path.isfile(str(found)):
        found = None
    return {"rel": ws_rel, "path": found, "loose": loose, "self": False}


def css_refs(text):
    """CSS 글자에서 url(…) · @import 주소를 뽑는다(주석 · data: 제외)."""
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    out = []
    for m in CSS_URL_RE.finditer(text):
        u = (m.group(1) or m.group(2) or m.group(3) or "").strip()
        if u and not u.lower().startswith("data:") and u not in out:
            out.append(u)
    for m in CSS_IMPORT_RE.finditer(text):
        u = m.group(1).strip()
        if u and not u.lower().startswith("url(") and u not in out:
            out.append(u)
    return out


def srcset_urls(value):
    value = (value or "").strip()
    if not value or value.lower().startswith("data:"):
        return []
    return [u for u in (part.strip().split(" ")[0] for part in value.split(",")) if u]


# ------------------------------------------------------------------ 점검 화면 고르기

def index_of(row, patterns):
    """색인 대상 추정 — (대상인가, 근거 문구)."""
    if row["channel"].upper() == "BO" or row["sid"].upper().startswith("BO-"):
        return False, "관리자 화면(BO) — 색인 제외"
    for pat in patterns:
        if fnmatch.fnmatchcase(row["sid"], pat):
            return False, "--exclude 패턴 %s 일치 — 색인 제외" % pat
    return True, "관리자 · 제외 패턴 밖 — 색인 대상 추정"


def pick_screens(cx, patterns):
    """점검 화면 · 미제작 · 본 화면에 들어가는 화면ID 를 가른다. (점검 화면, 화면 수, 화면코드에 없는 HTML 이름)"""
    ws, tree = cx.ws, cx.tree
    top = tree.names(ws)
    htmls = sorted(k for k, n in top.items() if k.lower().endswith(".html") and not k.startswith("00_")
                   and not k.lower().endswith(".states.html") and os.path.isfile(str(ws / n)))
    rows, pending, inside, unlisted, total = [], [], [], [], 0
    cx.from_publish = "publish.json" in top and os.path.isfile(str(ws / top["publish.json"]))
    if cx.from_publish:
        data = read_json(ws / top["publish.json"])
        if not isinstance(data, dict) or data.get("form") != "publish-list" or not isinstance(data.get("screens"), list):
            die('publish.json: "form": "publish-list" 와 screens 목록 필요')
        seen = set()
        for s in data["screens"]:
            if not isinstance(s, dict):
                continue
            sid = nfc(str(s.get("id") or "").strip())
            typ = str(s.get("type") or "Page").strip() or "Page"
            if not sid or sid in seen or typ in SKIP_TYPES:
                continue
            seen.add(sid)
            total += 1
            fname = nfc(str(s.get("file") or "").strip().replace("\\", "/")) or (sid + ".html")
            row = {"sid": sid, "name": squash(str(s.get("title") or "")), "rel": posixpath.normpath(fname), "no": str(s.get("no") or "").strip(),
                   "channel": str(s.get("channel") or "").strip()}
            if str(s.get("parent") or "").strip() or typ != "Page" or INSIDE_RE.match(sid):
                inside.append(row)                           # 팝업 · 레이어 — 본 화면 파일 안에 그려지는 화면ID
                continue
            found, _loose = tree.find(ws, row["rel"])
            if found is not None and os.path.isfile(str(found)):
                row["path"] = found
                rows.append(row)
            else:
                pending.append(row)
        listed = set(r["rel"] for r in rows + pending + inside)
        unlisted = [n for n in htmls if n not in listed]
    else:
        for n in htmls:
            total += 1
            rows.append({"sid": n[:-5], "name": "", "rel": n, "no": "", "channel": "", "path": ws / top[n]})
    for r in rows:
        r["index"], r["index_reason"] = index_of(r, patterns)
    cx.todo_rel = dict((r["rel"], r["sid"]) for r in pending + inside)
    cx.counts = {"total": total, "checked": len(rows), "pending": len(pending), "inside": len(inside),
                 "index": sum(1 for r in rows if r["index"]), "noindex": sum(1 for r in rows if not r["index"]), "unlisted": len(unlisted)}
    return rows, unlisted


def pick_start(cx, want):
    """시작 화면 — --start → publish.json 의 no 가 "1" 인 화면 → index.html → 첫 점검 화면. 채널이 여럿이면 채널마다 첫 화면을 시작점에 더한다."""
    pages = cx.pages
    pref = [p for p in pages if p["index"]] or pages         # 색인 대상을 먼저 본다
    if want:
        hit = [p for p in pages if p["sid"] == want or p["rel"] == want]
        if not hit:
            die("--start 화면 미발견: %s (점검 화면의 화면ID 지정 필요)" % want)
        start, why, sure = hit[0], "--start 지정", True
    else:
        ones = [p for p in pref if p["no"] == "1"] or [p for p in pages if p["no"] == "1"]
        idx = [p for p in pref if p["rel"].lower() == "index.html"] or [p for p in pages if p["rel"].lower() == "index.html"]
        if ones:
            start, why, sure = ones[0], "publish.json 의 no 1", True
        elif idx:
            start, why, sure = idx[0], "index.html", True
        else:
            start, why, sure = pref[0], "첫 점검 화면", False
    cx.start, cx.start_why, cx.starts = start["sid"], why, [start["sid"]]
    seen = set([start["channel"]])
    for p in pages:                                          # 다른 채널(관리자 등)의 첫 화면 — 그 채널 안의 고아 화면 · 클릭 깊이 기준점
        if p["channel"] not in seen:
            seen.add(p["channel"])
            ones = [q for q in pages if q["channel"] == p["channel"] and q["no"] == "1"]
            cx.starts.append((ones[0] if ones else p)["sid"])
    return sure


def guess_type(name):
    """화면 이름으로 화면 유형을 추정한다. 알 수 없으면 빈 글자."""
    n = re.sub(r"\s+", "", name or "")
    if n.lower() in MAIN_NAMES:
        return "메인"
    if "faq" in n.lower() or "자주묻는" in n:
        return "FAQ"
    if "상세" in n and "상품" in n:
        return "상품 상세"
    if "상세" in n and any(w in n for w in ("공지", "글", "매거진", "블로그", "뉴스")):
        return "글 상세"
    if "목록" in n:
        return "목록"
    return ""


# ------------------------------------------------------------------ 화면 읽기

def ld_types(node):
    """JSON-LD 노드의 @type 이름들(주소 · 접두사는 떼고 끝 낱말만)."""
    t = node.get("@type")
    return [re.split(r"[/#:]", v.strip())[-1] for v in (t if isinstance(t, list) else [t]) if isinstance(v, str) and v.strip()]


def ld_top(doc):
    """맨 위 노드 — 배열 · @graph 안까지 편다."""
    out = []

    def walk(x):
        if isinstance(x, list):
            for i in x:
                walk(i)
        elif isinstance(x, dict):
            if "@type" in x:
                out.append(x)
            if isinstance(x.get("@graph"), list):
                walk(x["@graph"])
    walk(doc)
    return out


def ld_all_types(doc):
    """안쪽 노드까지 훑은 타입 이름 전부."""
    out = set()

    def walk(x):
        if isinstance(x, list):
            for i in x:
                walk(i)
        elif isinstance(x, dict):
            out.update(ld_types(x))
            for v in x.values():
                walk(v)
    walk(doc)
    return out


def title_parts(title):
    """제목을 구분 글자( | · - · · )로 나눈 (머리 조각, 꼬리 조각). 구분 글자가 없으면 끝 괄호 안을 꼬리로 본다."""
    t = squash(title)
    segs = [x.strip() for x in re.split(r"\s(?:\||-|·|—|–)\s", t) if x.strip()]
    if len(segs) >= 2:
        return segs[0], segs[-1]
    m = re.search(r"[(（\[]([^()（）\[\]]+)[)）\]]$", t)
    return None, (m.group(1).strip() if m else None)


def load_page(cx, row):
    """화면 파일 하나를 읽어 점검에 쓰는 값으로 정리한다."""
    src = read_text(row["path"], sniff=True)
    sc = Scan()
    try:
        sc.feed(src)
        sc.close()
    except Exception:                                        # 깨진 마크업 — 읽은 데까지만 쓴다
        pass
    sc.finish()
    metas = {}
    for k, v in sc.metas:
        metas.setdefault(k, []).append(squash(v))

    def meta(key):
        return next((v for v in metas.get(key, []) if v), "")

    canon = next((ln["href"] for ln in sc.links if "canonical" in ln["rel"] and ln["href"]), "")
    robots = [v.lower() for key in ("robots", "googlebot", "yeti") for v in metas.get(key, []) if v]
    tokens = set(t.strip() for v in robots for t in v.split(",") if t.strip())
    docs, errors = [], []
    for raw in sc.jsonld:
        try:
            docs.append(json.loads(raw))
        except ValueError as e:
            errors.append(str(e))
    top = [n for d in docs for n in ld_top(d)]
    every = set()
    for d in docs:
        every |= ld_all_types(d)
    text = squash("".join(sc.text))
    pg = dict(row)
    pg.update({
        "scan": sc, "metas": metas, "src_low": src.lower(), "lang": sc.lang or "", "title": sc.title or "",
        "desc": meta("description"), "canonical": canon, "robots": ", ".join(robots), "robots_tokens": tokens,
        "og": dict((k, meta("og:" + k)) for k in ("title", "description", "image", "url", "site_name")),
        "app_name": meta("application-name"), "author_meta": meta("author"), "viewport": meta("viewport").lower(),
        "text": text, "text_tight": re.sub(r"\s+", "", text), "text_len": len(text),
        "h1": [h["text"] for h in sc.headings if h["level"] == 1],
        "ld_docs": len(sc.jsonld), "ld_errors": errors, "ld_top": top, "ld_types": every,
    })
    return pg


def gather_resources(cx, pg):
    """화면이 불러오는 스타일 · 스크립트 · 이미지 파일과 외부 도메인."""
    sc = pg["scan"]
    hosts, css, js, img, miss = set(), {}, {}, {}, set()

    def keep(store, loc, shown):
        size = os.path.getsize(str(loc["path"])) if store is img else text_size(loc["path"])
        store[str(loc["path"])] = (nfc(shown), size)

    def image(url, base_rel):
        if ref_kind(url) != "local":
            return
        loc = locate(cx, base_rel, url)
        if loc["self"]:
            return
        if loc["path"] is None:
            miss.add(url)
        else:
            keep(img, loc, loc["rel"] or url)

    def style_text(text, base_rel):
        for u in css_refs(text):
            kind = ref_kind(u)
            ext = posixpath.splitext(u.split("?")[0].split("#")[0])[1].lower()
            if kind == "ext":
                if ext in FONT_EXT or ext in (".css", ""):   # 글꼴 · 스타일(확장자 없는 글꼴 서비스 주소 포함)
                    hosts.add(host_of(u))
            elif kind == "local" and ext in IMG_EXT:
                image(u, base_rel)
            elif kind == "local" and ext == ".css":          # @import 한 로컬 스타일 — 화면이 함께 내려받는 파일
                loc = locate(cx, base_rel, u)
                if loc["path"] is not None and str(loc["path"]) not in css:
                    keep(css, loc, loc["rel"] or u)
                    style_text(cx.css_text(loc["path"]), loc["rel"])

    for ln in sc.links:
        is_style = "stylesheet" in ln["rel"]
        is_pre = ("preload" in ln["rel"] and ln["as"] in ("style", "font", "script")) or "modulepreload" in ln["rel"]
        if not ln["href"] or not (is_style or is_pre):
            continue
        kind = ref_kind(ln["href"])
        if kind == "ext":
            hosts.add(host_of(ln["href"]))
        elif kind == "local" and is_style:
            loc = locate(cx, pg["rel"], ln["href"])
            if loc["path"] is not None:
                keep(css, loc, loc["rel"] or ln["href"])
                style_text(cx.css_text(loc["path"]), loc["rel"])
    for s in sc.scripts:
        if not s["src"]:
            continue
        kind = ref_kind(s["src"])
        if kind == "ext":
            hosts.add(host_of(s["src"]))
        elif kind == "local":
            loc = locate(cx, pg["rel"], s["src"])
            if loc["path"] is not None:
                keep(js, loc, loc["rel"] or s["src"])
    for t in sc.styles:
        style_text(t, pg["rel"])
    for im in sc.images:
        if im["src"] and not im["src"].lower().startswith("data:"):
            image(im["src"], pg["rel"])
        for u in srcset_urls(im["srcset"]):
            image(u, pg["rel"])
    for m in sc.media:
        for u in srcset_urls(m):
            image(u, pg["rel"])
    hosts.discard("")
    head_ext = [s for s in sc.scripts if s["head"] and s["src"]]
    block = [s for s in head_ext if not (s["defer"] or s["async"] or s["type"] == "module")]
    pg["res"] = {"hosts": sorted(hosts), "css": css, "js": js, "img": img, "img_missing": len(miss),
                 "head_ext": len(head_ext), "head_block": len(block)}


def gather_links(cx, pg):
    """a 요소를 종류별로 센다 — 내부 · 외부 · 끊어진 링크 · 미제작 도착 · 빈 링크 · 스크립트 이동."""
    sc = pg["scan"]
    st = {"internal": 0, "external": 0, "broken": [], "loose": 0, "pending": [], "empty": {"hash": 0, "blank": 0, "void": 0, "frag": 0},
          "script": 0, "bare": 0, "out": set(), "blank_ext": 0, "no_opener": 0, "vague": []}
    for a in sc.anchors:
        href = a["href"]
        if href is None:                                     # href 없는 a — onclick 만 달렸으면 스크립트 이동이다
            if a["onclick"]:
                st["bare"] += 1
            continue
        if not (a["aria"] or a["title"] or a["alts"]) and re.sub(r"[\s>›»→+＋·:!.\-]+", "", a["text"]).lower() in VAGUE:
            st["vague"].append(a["text"])
        kind = ref_kind(href)
        if kind in ("hash", "blank", "void"):
            st["empty"][kind] += 1
        elif kind == "script":
            st["script"] += 1
        elif kind == "frag":
            name = unquote(href[1:])
            if name.lower() != "top" and name not in sc.ids:      # 도착 id 가 화면에 없는 조각 링크(#none 등)
                st["empty"]["frag"] += 1
        elif kind == "ext":
            if host_of(href) in cx.own_hosts:
                st["internal"] += 1
                continue
            st["external"] += 1
            if a["target"] == "_blank":
                st["blank_ext"] += 1
                if "noopener" not in a["rel"] and "noreferrer" not in a["rel"]:
                    st["no_opener"] += 1
        elif kind == "local":
            st["internal"] += 1
            loc = locate(cx, pg["rel"], href)
            if loc["self"]:
                continue
            key = nfc(loc["rel"]) if loc["rel"] else None
            if loc["path"] is not None:
                to = cx.by_rel.get(key)
                if to and to != pg["sid"]:
                    st["out"].add(to)
            elif key in cx.todo_rel:
                st["pending"].append(cx.todo_rel[key])
            else:
                st["broken"].append(href.split("#")[0].split("?")[0])
                if loc["loose"]:
                    st["loose"] += 1
    pg["links"] = st


# ------------------------------------------------------------------ 사이트 파일 · PRD

def read_site(cx):
    """robots.txt · sitemap.xml · llms.txt 를 사이트 뿌리에서 읽는다."""
    def get(name):
        p, _loose = cx.tree.find(cx.root, name)
        return read_text(p) if p is not None and os.path.isfile(str(p)) else None

    robots = {"found": False, "lines": 0, "block_all": False, "sitemaps": 0, "ai_lines": 0, "ai_bots": []}
    text = get("robots.txt")
    if text is not None:
        groups, agents, rules, bots = [], [], [], set()
        robots["found"] = True
        for raw in text.splitlines():
            line = raw.split("#", 1)[0].strip()
            if not line:
                continue
            robots["lines"] += 1
            hit = [b for b in AI_BOTS if b.lower() in line.lower()]
            if hit:
                robots["ai_lines"] += 1
                bots.update(hit)
            if ":" not in line:
                continue
            k, v = line.split(":", 1)
            k, v = k.strip().lower(), v.strip()
            if k == "user-agent":
                if rules:                                    # 규칙 뒤에 오는 User-agent 는 새 묶음의 시작
                    groups.append((agents, rules))
                    agents, rules = [], []
                agents.append(v)
            elif k in ("allow", "disallow"):
                rules.append((k, v))
            elif k == "sitemap":
                robots["sitemaps"] += 1
        groups.append((agents, rules))
        robots["block_all"] = any("*" in ag and ("disallow", "/") in ru and ("allow", "/") not in ru for ag, ru in groups)
        robots["ai_bots"] = [b for b in AI_BOTS if b in bots]
    text = get("sitemap.xml")
    sitemap = {"found": text is not None, "locs": len(re.findall(r"<loc\b[^>]*>\s*[^<\s]", text, re.I)) if text is not None else 0}
    text = get("llms.txt")
    llms = {"found": text is not None, "lines": len([ln for ln in text.splitlines() if ln.strip()]) if text is not None else 0}
    return {"robots": robots, "sitemap": sitemap, "llms": llms}


PRD_EXT = (".md", ".txt", ".json", ".html", ".htm", ".yaml", ".yml", ".csv")
PRD_WORDS = (("persona", ("페르소나",)), ("journey", ("구매 단계", "구매단계", "구매 여정", "구매여정")),
             ("query", ("대표 질의", "대표질의", "검색 질의", "검색질의", "유입 키워드", "검색 키워드", "타깃 키워드", "타겟 키워드")))
PRD_UNSET = re.compile(r"\|\s*미정\s*\|")                   # 상태 칸이 「미정」인 표 행 — 양식 그대로인 행


def prd_words(prd):
    """PRD 낱말 유무 한 줄."""
    return " · ".join("%s %s" % (t, "보유" if prd.get(k) else "부재") for k, t in (("persona", "페르소나"), ("journey", "구매 단계"), ("query", "대표 질의")))


def read_prd(path):
    """PRD 원고에서 낱말 유무만 본다(5 구매 의도의 참고값). 내용을 판정하지 않는다.
    양식 그대로인 줄 — 작성 안내 주석과 상태 칸이 「미정」인 표 행 — 은 세지 않는다."""
    p = Path(path)
    files = []
    if p.is_file():
        files = [p]
    elif p.is_dir():
        for base, dirs, names in os.walk(str(p)):
            dirs.sort()
            files += [Path(base) / n for n in sorted(names) if n.lower().endswith(PRD_EXT)]
    else:
        die("--prd 경로 부재: %s" % p)
    text = re.sub(r"<!--.*?-->", "", "\n".join(read_text(f) for f in files), flags=re.S)
    text = "\n".join(x for x in text.split("\n") if not PRD_UNSET.search(x))
    out = {"source": nfc(p.name or p.resolve().name), "files": len(files)}
    for key, words in PRD_WORDS:
        out[key] = any(w in text for w in words)
    return out


# ------------------------------------------------------------------ 사람 확인

def manual_template():
    """사람 확인 입력 양식 — 결과 폴더에 없을 때만 만든다."""
    guide = "result = %s / %s / %s / %s 가운데 하나 · %s 이면 level(상 · 중 · 하) · note(모자란 것) · fix(고칠 곳) 기재 · screens = 화면ID 목록(선택) · 채운 뒤 check 재실행" % (
        R_OK, R_BAD, R_WAIT, NA, R_BAD)
    return {"form": MANUAL_FORM, "guide": guide,
            "checks": [{"id": mid, "ask": ask, "result": R_WAIT, "level": "", "note": "", "fix": "", "back": back, "screens": []} for mid, ask, back in MANUAL]}


def load_manual(path, explicit=False):
    """사람 확인 결과를 읽는다. (확인 목록, 파일을 읽었는지). 파일이 없으면 전부 「미확인」이다. 확인할 것(ask)은 MANUAL 이 정본이다."""
    rows = [{"id": mid, "item": int(mid.split("-")[0]), "ask": ask, "back": back, "result": R_WAIT, "level": "", "note": "", "fix": "", "screens": []}
            for mid, ask, back in MANUAL]
    p = Path(path)
    if not p.is_file():
        if explicit:
            die("--manual 파일 부재: %s" % p)
        return rows, False
    data = read_json(p)
    if not isinstance(data, dict) or data.get("form") != MANUAL_FORM or not isinstance(data.get("checks"), list):
        die('%s: "form": "%s" 와 checks 목록 필요' % (p.name, MANUAL_FORM))
    by_id = dict((r["id"], r) for r in rows)
    for c in data["checks"]:
        if not isinstance(c, dict):
            continue
        mid = squash(str(c.get("id") or ""))
        if mid not in by_id:
            die("%s: 등록되지 않은 확인 ID %s — 가능한 값: %s" % (p.name, mid or "(빈 값)", " · ".join(r["id"] for r in rows)))
        r = by_id[mid]
        res = squash(str(c.get("result") or R_WAIT))
        if res not in (R_OK, R_BAD, R_WAIT, NA):
            die("%s: %s 의 result 값 오류(%s) — %s / %s / %s / %s 가운데 하나" % (p.name, mid, res, R_OK, R_BAD, R_WAIT, NA))
        level = squash(str(c.get("level") or ""))
        if res == R_BAD and level not in LEVELS:
            die("%s: %s 의 result 가 %s — level(상 · 중 · 하) 필요" % (p.name, mid, R_BAD))
        scr = c.get("screens")
        r.update({"result": res, "level": level if res == R_BAD else "", "note": squash(str(c.get("note") or "")),
                  "fix": squash(str(c.get("fix") or "")) if res == R_BAD else "", "back": squash(str(c.get("back") or "")) or r["back"],
                  "screens": [nfc(str(s).strip()) for s in scr if str(s).strip()] if isinstance(scr, list) else []})
    return rows, True


# ------------------------------------------------------------------ 점검

class Check(object):
    """점검 하나 — 걸린 조건(issues) · 인계할 것(hands) · 측정값을 모아 판정 한 줄을 만든다."""

    def __init__(self, cx, cid, label, back):
        self.cx, self.id, self.label, self.back = cx, cid, label, back
        self.item = int(cid.split("-")[0])
        self.issues = []            # {result, level, text, fix, screens}
        self.hands = []             # {to, text, screens}
        self.applied = 0            # 판정 대상이 된 화면(사이트 파일) 수 — 0 이면 대상 외
        self.value = ""

    def add(self, result, level, text, fix, screens=()):
        self.issues.append({"result": result, "level": level, "text": text, "fix": fix, "screens": self.cx.sort(screens)})

    def hand(self, to, text, screens=()):
        self.hands.append({"to": to, "text": text, "screens": self.cx.sort(screens)})

    def result(self):
        if any(i["result"] == FAIL for i in self.issues):
            return FAIL
        if self.issues:
            return WARN
        if self.hands:
            return HAND
        return PASS if self.applied else NA

    def entry(self):
        res = self.result()
        level, screens = "", []
        if res in (FAIL, WARN):
            level = min((i["level"] for i in self.issues), key=LEVELS.index)
            screens = self.cx.sort(s for i in self.issues for s in i["screens"])
        elif res == HAND:
            screens = self.cx.sort(s for h in self.hands for s in h["screens"])
        return {"id": self.id, "item": self.item, "label": self.label, "result": res, "level": level, "back": self.back,
                "value": self.value, "screens": screens}

    def finding(self):
        """지적 한 줄 — 걸린 조건이 여럿이면 한 줄에 묶고, 조건마다 화면이 다르면 조건 뒤에 화면을 적는다."""
        e = self.entry()
        parts, fixes = [], []
        for i in self.issues:
            text = i["text"]
            if len(self.issues) > 1 and i["screens"] and i["screens"] != e["screens"]:
                text += " [%s]" % brief(i["screens"], 3)
            parts.append(text)
            if i["fix"] not in fixes:
                fixes.append(i["fix"])
        return {"id": "", "level": e["level"], "item": self.item, "check": self.id, "screens": e["screens"],
                "what": " / ".join(parts), "fix": " / ".join(fixes), "back": self.back}


def chk_lang(cx, c):                                         # 1-1
    bad = [p["sid"] for p in cx.pages if not p["lang"]]
    c.applied = len(cx.pages)
    if bad:
        c.add(FAIL, "중", "html lang 미지정 %d장" % len(bad), "html 요소의 lang 속성 지정(예 ko)", bad)
    vals = sorted(set(p["lang"] for p in cx.pages if p["lang"]))
    c.value = "lang 지정 %d/%d장" % (len(cx.pages) - len(bad), len(cx.pages)) + (" · 값 " + " · ".join(vals) if vals else "")


def off_plan(cx, pages, key, got):
    """화면설계서의 「검색 · AI 노출」 정의와 값이 다른 화면ID — --frd 를 준 때만 값이 있다. got(화면) = 견줄 값(없으면 빈 글)."""
    out = []
    for p in pages:
        want = cx.plan.get(p["sid"], {}).get(key, "")
        have = squash(got(p))
        if want and have and have != want:
            out.append(p["sid"])
    return out


PLAN_FIX = "화면설계서의 「검색 · AI 노출」 정의와 같은 값으로 교체 · 바꿀 사유가 있으면 화면설계서 갱신"


def chk_title(cx, c):                                        # 1-2
    c.applied = len(cx.pages)
    none = [p["sid"] for p in cx.pages if not p["title"]]
    idx = [p for p in cx.index if p["title"]]                # 중복 · 길이 · 화면ID 는 검색 결과에 실리는 색인 대상만 본다
    groups = {}
    for p in idx:
        groups.setdefault(p["title"], []).append(p["sid"])
    dup = [g for g in groups.values() if len(g) > 1]
    with_id = [p["sid"] for p in idx if SCREEN_ID_RE.search(p["title"]) or (cx.from_publish and p["sid"] in p["title"])]
    short = [p["sid"] for p in idx if len(p["title"]) < LIMITS["title_min"]]
    long_ = [p["sid"] for p in idx if len(p["title"]) > LIMITS["title_max"]]
    if none:
        c.add(FAIL, "상", "title 미지정 %d장" % len(none), "head 의 title 요소 작성", none)
    if dup:
        c.add(WARN, "중", "화면 사이 같은 제목 %d장(%d묶음)" % (sum(len(g) for g in dup), len(dup)), "화면마다 다른 title 작성",
              [s for g in dup for s in g])
    if with_id:
        c.add(WARN, "중", "제목에 화면ID가 든 화면 %d장(운영용 제목 필요)" % len(with_id), "title 의 화면ID 삭제 · 운영용 제목으로 교체", with_id)
    if short or long_:
        c.add(WARN, "하", "제목 글자 수 범위 밖 %d장(%d자 미만 %d · %d자 초과 %d)" % (
            len(short) + len(long_), LIMITS["title_min"], len(short), LIMITS["title_max"], len(long_)),
            "title 글자 수 %d~%d자로 조정" % (LIMITS["title_min"], LIMITS["title_max"]), short + long_)
    drift = off_plan(cx, idx, "title", lambda p: p["title"])
    if drift:
        c.add(WARN, "하", "화면설계서에 정한 제목과 다른 화면 %d장" % len(drift), PLAN_FIX, drift)
    lens = [len(p["title"]) for p in cx.pages if p["title"]]
    c.value = "title 보유 %d/%d장" % (len(lens), len(cx.pages)) + (" · 글자 수 " + span(lens, "자") if lens else "")


def chk_desc(cx, c):                                         # 1-3
    idx = cx.index
    c.applied = len(idx)
    none = [p["sid"] for p in idx if not p["desc"]]
    have = [p for p in idx if p["desc"]]
    groups = {}
    for p in have:
        groups.setdefault(p["desc"], []).append(p["sid"])
    dup = [g for g in groups.values() if len(g) > 1]
    short = [p["sid"] for p in have if len(p["desc"]) < LIMITS["desc_min"]]
    long_ = [p["sid"] for p in have if len(p["desc"]) > LIMITS["desc_max"]]
    if none:
        c.add(FAIL, "중", "meta description 미지정 %d장" % len(none), "head 의 meta description 작성", none)
    if dup:
        c.add(WARN, "중", "화면 사이 같은 설명 %d장(%d묶음)" % (sum(len(g) for g in dup), len(dup)), "화면마다 다른 설명 작성",
              [s for g in dup for s in g])
    if short or long_:
        c.add(WARN, "하", "설명 글자 수 범위 밖 %d장(%d자 미만 %d · %d자 초과 %d)" % (
            len(short) + len(long_), LIMITS["desc_min"], len(short), LIMITS["desc_max"], len(long_)),
            "설명 글자 수 %d~%d자로 조정" % (LIMITS["desc_min"], LIMITS["desc_max"]), short + long_)
    drift = off_plan(cx, have, "desc", lambda p: p["desc"])
    if drift:
        c.add(WARN, "하", "화면설계서에 정한 설명과 다른 화면 %d장" % len(drift), PLAN_FIX, drift)
    c.value = "설명 보유 %d/%d장" % (len(have), len(idx)) + (" · 글자 수 " + span([len(p["desc"]) for p in have], "자") if have else "") + cx.scope()


def chk_canonical(cx, c):                                    # 1-4
    idx = cx.index
    full = [p["sid"] for p in idx if re.match(r"^https?://", p["canonical"], re.I)]
    none = [p["sid"] for p in idx if not p["canonical"]]
    rel = [p["sid"] for p in idx if p["canonical"] and p["sid"] not in full]
    c.applied = len(full) + len(rel)
    if rel:
        c.add(WARN, "중", "canonical 상대 주소 %d장" % len(rel), "canonical 을 https 로 시작하는 절대 주소로 교체", rel)
    if none:
        c.hand("개발", "canonical 미지정 %d장 — 운영 도메인 확정 뒤 화면별 절대 주소 지정" % len(none), none)
    c.value = "절대 주소 %d장 · 상대 주소 %d장 · 미지정 %d장" % (len(full), len(rel), len(none)) + cx.scope()


def chk_robots_meta(cx, c):                                  # 1-5
    c.applied = len(cx.pages)
    blocked = [p for p in cx.pages if p["robots_tokens"] & set(("noindex", "none"))]
    on_index = [p["sid"] for p in blocked if p["index"]]
    off = [p["sid"] for p in cx.pages if not p["index"] and p not in blocked]
    if on_index:
        c.add(WARN, "상", "색인 대상 화면의 noindex %d장(작업본 보호용이면 오픈 전 제거)" % len(on_index),
              "오픈 전 robots meta 의 noindex 삭제(개발 인계 목록에 등록)", on_index)
    if off:
        c.add(WARN, "하", "색인 제외 화면의 noindex 미지정 %d장" % len(off), "색인 제외 화면의 robots meta 에 noindex 지정 또는 서버 접근 제한", off)
    c.value = "noindex 지정 %d장(색인 대상 %d · 색인 제외 %d)" % (len(blocked), len(on_index), len(blocked) - len(on_index))


def chk_site_files(cx, c):                                   # 1-6
    rb, sm = cx.site["robots"], cx.site["sitemap"]
    c.applied = int(rb["found"]) + int(sm["found"])
    if rb["found"] and rb["block_all"]:
        c.add(WARN, "상", "robots.txt 의 전체 차단(User-agent: * 아래 Disallow: /)", "오픈 시점에 robots.txt 의 전체 차단 해제")
    missing = [n for n, s in (("robots.txt", rb), ("sitemap.xml", sm)) if not s["found"]]
    if missing:
        c.hand("개발", "%s 부재 — 배포 서버 기준으로 작성" % " · ".join(missing))
    parts = ["robots.txt 보유(Sitemap 줄 %d · 전체 차단 %s)" % (rb["sitemaps"], "해당" if rb["block_all"] else "미해당") if rb["found"] else "robots.txt 부재",
             "sitemap.xml 보유(loc %d개)" % sm["locs"] if sm["found"] else "sitemap.xml 부재"]
    c.value = " · ".join(parts)


def chk_nav_script(cx, c):                                   # 1-7
    c.applied = len(cx.pages)
    click = dict((p["sid"], p["scan"].onclick + p["links"]["bare"]) for p in cx.pages)
    js = dict((p["sid"], p["links"]["script"]) for p in cx.pages)
    bad = [s for s in click if click[s] + js[s]]
    n_click, n_js = sum(click.values()), sum(js.values())
    if bad:
        parts = [t for t in ("onclick 만 달린 비링크 요소 %d건" % n_click if n_click else "", "javascript: 주소 링크 %d건" % n_js if n_js else "") if t]
        c.add(FAIL, "중", " · ".join(parts) + "(%d장)" % len(bad), "화면 이동을 a 요소의 href(도착 화면 파일 이름)로 교체", bad)
    c.value = "onclick 비링크 요소 %d건 · javascript: 주소 링크 %d건" % (n_click, n_js)


def chk_text(cx, c):                                         # 1-8
    idx = cx.index
    c.applied = len(idx)
    thin = [p["sid"] for p in idx if p["text_len"] < LIMITS["text_min"]]
    if thin:
        c.add(WARN, "중", "스크립트 없이 보이는 본문 %d자 미만 %d장" % (LIMITS["text_min"], len(thin)),
              "스크립트 없이도 본문이 보이도록 HTML 에 본문 글자 작성", thin)
    c.value = ("본문 글자 수 " + span([p["text_len"] for p in idx], "자") if idx else "색인 대상 0장") + cx.scope()


def chk_viewport(cx, c):                                     # 2-1
    c.applied = len(cx.pages)
    none, lock = [], []
    for p in cx.pages:
        kv = dict((k.strip(), v.strip()) for k, _eq, v in (part.partition("=") for part in re.split(r"[,;]", p["viewport"])))
        if kv.get("width") != "device-width":
            none.append(p["sid"])
        try:
            small = float(kv.get("maximum-scale", "")) <= 1.0
        except ValueError:
            small = False
        if kv.get("user-scalable") in ("no", "0") or small:
            lock.append(p["sid"])
    if none:
        c.add(FAIL, "상", "viewport 의 width=device-width 미지정 %d장" % len(none), "head 의 meta viewport 에 width=device-width 지정", none)
    if lock:
        c.add(WARN, "중", "확대 제한(user-scalable=no · maximum-scale=1) %d장" % len(lock), "viewport 의 확대 제한 값 삭제", lock)
    c.value = "width=device-width 지정 %d/%d장 · 확대 제한 %d장" % (len(cx.pages) - len(none), len(cx.pages), len(lock))


def chk_img_size(cx, c):                                     # 2-2
    total, miss, bad = 0, 0, []
    for p in cx.pages:
        imgs = p["scan"].images
        n = sum(1 for im in imgs if not (im["width"] and im["height"]))
        total, miss = total + len(imgs), miss + n
        c.applied += 1 if imgs else 0
        if n:
            bad.append(p["sid"])
    if bad:
        c.add(WARN, "하", "width · height 누락 이미지 %d개(%d장)" % (miss, len(bad)), "img 요소에 width · height 속성 지정", bad)
    c.value = "img %d개 · 크기 속성 누락 %d개" % (total, miss)


def chk_lazy(cx, c):                                         # 2-3
    late, first, n_late = [], [], 0
    for p in cx.pages:
        imgs = p["scan"].images
        if len(imgs) < 2:
            continue
        c.applied += 1
        n = sum(1 for im in imgs[1:] if im["loading"] != "lazy")
        n_late += n
        if n:
            late.append(p["sid"])
        if imgs[0]["loading"] == "lazy":
            first.append(p["sid"])
    if late:
        c.add(WARN, "하", "둘째 이후 이미지의 loading=lazy 누락 %d개(%d장)" % (n_late, len(late)), "첫 화면 밖 이미지에 loading=lazy 지정", late)
    if first:
        c.add(WARN, "하", "첫 이미지의 lazy 지정 %d장" % len(first), "첫 이미지의 loading=lazy 삭제", first)
    c.value = "img 2개 이상 %d장 · lazy 누락 %d개 · 첫 이미지 lazy %d장" % (c.applied, n_late, len(first))


def chk_img_weight(cx, c):                                   # 2-4
    files, over, huge, missing = {}, [], [], 0
    warn_b, fail_b = LIMITS["img_warn_kb"] * 1024, LIMITS["img_fail_kb"] * 1024
    for p in cx.pages:
        img = p["res"]["img"]
        missing += p["res"]["img_missing"]
        if not img:
            continue
        c.applied += 1
        files.update(img)
        if any(size > fail_b for _name, size in img.values()):
            huge.append(p["sid"])
        if any(warn_b < size <= fail_b for _name, size in img.values()):
            over.append(p["sid"])
    sizes = sorted(files.values(), key=lambda x: (-x[1], x[0]))
    n_huge = sum(1 for _n, s in sizes if s > fail_b)
    n_over = sum(1 for _n, s in sizes if warn_b < s <= fail_b)
    fix = "이미지 압축 · 크기 축소 또는 WebP · AVIF 변환"
    if n_huge:
        c.add(FAIL, "중", "1MB 초과 이미지 %d개(최대 %s · %s)" % (n_huge, fmt_size(sizes[0][1]), sizes[0][0]), fix, huge)
    if n_over:
        c.add(WARN, "중", "%dKB 초과 이미지 %d개" % (LIMITS["img_warn_kb"], n_over), fix, over)
    c.value = ("로컬 이미지 %d개 · 최대 %s(%s)" % (len(sizes), fmt_size(sizes[0][1]), sizes[0][0]) if sizes else "로컬 이미지 0개") + (
        " · 파일 부재 %d건" % missing if missing else "")


def chk_blocking(cx, c):                                     # 2-5
    c.applied = len(cx.pages)
    bad = [p["sid"] for p in cx.pages if p["res"]["head_block"]]
    n = sum(p["res"]["head_block"] for p in cx.pages)
    if bad:
        c.add(WARN, "중", "head 안 렌더 차단 스크립트 %d개(%d장)" % (n, len(bad)), "head 의 script 에 defer 지정 또는 body 끝으로 이동", bad)
    c.value = "head 안 외부 스크립트 %d개 · 렌더 차단 %d개" % (sum(p["res"]["head_ext"] for p in cx.pages), n)


def chk_weight(cx, c):                                       # 2-6
    c.applied = len(cx.pages)
    css = dict((p["sid"], sum(s for _n, s in p["res"]["css"].values())) for p in cx.pages)
    js = dict((p["sid"], sum(s for _n, s in p["res"]["js"].values())) for p in cx.pages)
    big_css = [s for s in css if css[s] > LIMITS["css_kb"] * 1024]
    big_js = [s for s in js if js[s] > LIMITS["js_kb"] * 1024]
    fix = "쓰지 않는 스타일 · 스크립트 정리와 압축(minify)"
    if big_css:
        c.add(WARN, "하", "로컬 CSS 합계 %dKB 초과 %d장(최대 %s)" % (LIMITS["css_kb"], len(big_css), fmt_size(max(css.values()))), fix, big_css)
    if big_js:
        c.add(WARN, "하", "로컬 JS 합계 %dKB 초과 %d장(최대 %s)" % (LIMITS["js_kb"], len(big_js), fmt_size(max(js.values()))), fix, big_js)
    c.value = "화면당 로컬 CSS 합계 최대 %s · JS 합계 최대 %s" % (fmt_size(max(css.values())), fmt_size(max(js.values())))


def chk_ext_hosts(cx, c):                                    # 2-7
    c.applied = len(cx.pages)
    many = [p["sid"] for p in cx.pages if len(p["res"]["hosts"]) >= LIMITS["ext_domains"]]
    top = max(cx.pages, key=lambda p: (len(p["res"]["hosts"]), -cx.order[p["sid"]]))["res"]["hosts"]
    if many:
        c.add(WARN, "하", "외부 자원 도메인 %d곳 이상 %d장(최대 %d곳)" % (LIMITS["ext_domains"], len(many), len(top)),
              "외부 자원 도메인 축소 · 글꼴과 라이브러리 자체 호스팅 검토", many)
    c.value = "화면당 외부 자원 도메인 최대 %d곳" % len(top) + ("(%s)" % " · ".join(top) if top else "")


def chk_broken(cx, c):                                       # 3-1
    c.applied = len(cx.pages)
    broken = dict((p["sid"], p["links"]["broken"]) for p in cx.pages if p["links"]["broken"])
    pend = dict((p["sid"], p["links"]["pending"]) for p in cx.pages if p["links"]["pending"])
    n_b, n_p = sum(len(v) for v in broken.values()), sum(len(v) for v in pend.values())
    loose = sum(p["links"]["loose"] for p in cx.pages)
    if broken:
        targets = sorted(set(h for v in broken.values() for h in v))
        c.add(FAIL, "상", "끊어진 내부 링크 %d건(%d장) — %s" % (n_b, len(broken), brief(targets, 3)) + (
            " · 대소문자만 다른 경로 %d건" % loose if loose else ""), "href 의 파일 이름 · 경로 수정", list(broken))
    if pend:
        dest = sorted(set(s for v in pend.values() for s in v))
        c.add(WARN, "하", "미제작 화면으로 가는 링크 %d건(도착 화면 %d개)" % (n_p, len(dest)), "미제작 화면 제작 뒤 재점검", list(pend))
    c.value = "내부 링크 %d건 · 끊어진 링크 %d건 · 미제작 도착 %d건" % (sum(p["links"]["internal"] for p in cx.pages), n_b, n_p)


def chk_empty_link(cx, c):                                   # 3-2
    c.applied = len(cx.pages)
    tot = {"hash": 0, "blank": 0, "void": 0, "frag": 0}
    bad = []
    for p in cx.pages:
        e = p["links"]["empty"]
        if sum(e.values()):
            bad.append(p["sid"])
        for k in tot:
            tot[k] += e[k]
    n = sum(tot.values())
    if bad:
        names = (("hash", "# 링크"), ("blank", "빈 href"), ("void", "javascript:void"), ("frag", "도착 id 부재 조각 링크"))
        c.add(FAIL, "중", "빈 링크 %d건(%d장) — %s" % (n, len(bad), " · ".join("%s %d건" % (t, tot[k]) for k, t in names if tot[k])),
              "빈 링크에 도착 화면 지정 또는 button 요소로 교체", bad)
    c.value = "빈 링크 %d건" % n


def link_graph(cx):
    """점검 화면 사이 링크 — (화면별 들어오는 화면, 시작 화면에서의 클릭 수)."""
    incoming = dict((p["sid"], set()) for p in cx.pages)
    for p in cx.pages:
        for to in p["links"]["out"]:
            incoming[to].add(p["sid"])
    depth = dict((s, 0) for s in cx.starts)
    queue = list(cx.starts)
    while queue:
        cur = queue.pop(0)
        for to in cx.sort(cx.by_sid[cur]["links"]["out"]):
            if to not in depth:
                depth[to] = depth[cur] + 1
                queue.append(to)
    return incoming, depth


def chk_orphan(cx, c):                                       # 3-3
    if len(cx.index) < 2:
        c.value = "색인 대상 화면 %d장" % len(cx.index) + cx.scope()
        return
    c.applied = len(cx.index)
    incoming, _depth = link_graph(cx)
    lone = [p["sid"] for p in cx.index if not incoming[p["sid"]] and p["sid"] not in cx.starts]
    if lone:
        c.add(WARN, "중", "다른 점검 화면에서 들어오는 링크 0건인 화면 %d장" % len(lone) + (
            "(미제작 %d장 제작 뒤 재확인)" % cx.counts["pending"] if cx.counts["pending"] else ""),
            "IA(D-1)의 메뉴 구조 확인 뒤 들어오는 링크 추가", lone)
    c.value = "시작 화면 %s · 고아 화면 %d장" % (" · ".join(s for s in cx.starts if cx.by_sid[s]["index"]) or cx.start, len(lone)) + cx.scope()


def chk_depth(cx, c):                                        # 3-4
    if len(cx.index) < 2:
        c.value = "색인 대상 화면 %d장" % len(cx.index) + cx.scope()
        return
    c.applied = len(cx.index)
    _incoming, depth = link_graph(cx)
    seen = dict((p["sid"], depth[p["sid"]]) for p in cx.index if p["sid"] in depth)
    top = max(seen.values()) if seen else 0
    deep = [s for s in seen if seen[s] >= LIMITS["click_depth"]]
    if deep:
        c.add(WARN, "하", "시작 화면에서 %d번 이상 눌러야 닿는 화면 %d장(최대 %d번)" % (LIMITS["click_depth"], len(deep), top),
              "IA(D-1)에서 메뉴 깊이 축소 또는 상위 화면에 바로 가는 링크 추가", deep)
    c.value = "최대 클릭 깊이 %d · 시작 화면에서 닿지 않는 화면 %d장" % (top, len(cx.index) - len(seen)) + cx.scope()


def chk_link_text(cx, c):                                    # 3-5
    c.applied = len(cx.pages)
    bad = [p["sid"] for p in cx.pages if p["links"]["vague"]]
    words = sorted(set(w for p in cx.pages for w in p["links"]["vague"]))
    n = sum(len(p["links"]["vague"]) for p in cx.pages)
    if bad:
        c.add(WARN, "하", "도착 화면이 드러나지 않는 링크 글자 %d건(%d장) — %s" % (n, len(bad), brief(words, 3)),
              "링크 글자를 도착 화면 내용이 드러나는 말로 교체 또는 aria-label 지정", bad)
    c.value = "글자가 모호한 링크 %d건" % n


def chk_crumb(cx, c):                                        # 3-6
    deep = [p for p in cx.index if "." in p["no"]]
    c.applied = len(deep)

    def has(p):
        sc = p["scan"]
        return sc.crumb or any(w in nav["aria"].lower() for nav in sc.navs for w in CRUMB_WORDS)
    none = [p["sid"] for p in deep if not has(p)]
    if none:
        c.add(WARN, "하", "깊이 2 이상 화면의 경로 표시 부재 %d장" % len(none), "화면설계(D-3)에 경로 표시 추가 뒤 nav 요소(aria-label 경로)로 마크업", none)
    c.value = "깊이 2 이상 화면 %d장 · 경로 표시 보유 %d장" % (len(deep), len(deep) - len(none)) + cx.scope()


def chk_ld_syntax(cx, c):                                    # 4-1
    c.applied = sum(1 for p in cx.pages if p["ld_docs"])
    bad = [p["sid"] for p in cx.pages if p["ld_errors"]]
    n = sum(len(p["ld_errors"]) for p in cx.pages)
    if bad:
        c.add(FAIL, "상", "JSON-LD 문법 오류 %d블록(%d장)" % (n, len(bad)), "JSON-LD 블록의 JSON 문법 수정(쉼표 · 따옴표 · 괄호)", bad)
    c.value = "JSON-LD 블록 %d개 · 문법 오류 %d개" % (sum(p["ld_docs"] for p in cx.pages), n)


def top_types(p):
    """맨 위 노드의 타입 이름(같은 계열은 대표 이름으로)."""
    return set(ALIAS.get(t, t) for n in p["ld_top"] for t in ld_types(n))


def chk_ld_type(cx, c):                                      # 4-2
    typed = [p for p in cx.index if p["type"]]
    c.applied = len(typed)
    none = [p for p in typed if not (top_types(p) & set(RECOMMEND[p["type"]]))]
    if none:
        kinds = tally(p["type"] for p in none)
        c.add(WARN, "중", "화면 유형의 권장 타입 미지정 %d장 — %s" % (len(none), " · ".join(
            "%s(%s) %d장" % (k, " 또는 ".join(RECOMMEND[k]), kinds[k]) for k in RECOMMEND if k in kinds)),
            "화면 유형에 맞는 JSON-LD 타입 추가(값은 개발 단계에서 실제 데이터로 채우기)", [p["sid"] for p in none])
    kinds = tally(p["type"] for p in typed)
    c.value = ("유형 추정 %d장(%s) · 권장 타입 보유 %d장" % (len(typed), " · ".join("%s %d" % (k, kinds[k]) for k in RECOMMEND if k in kinds),
                                                  len(typed) - len(none)) if typed else "유형 추정 0장") + cx.scope()


def chk_ld_props(cx, c):                                     # 4-3
    lacks, bad, nodes = [], [], 0
    for p in cx.pages:
        found = False
        for n in p["ld_top"]:
            kinds = {}                                       # 대표 타입 → 적힌 이름(같은 계열을 겹쳐 적은 노드는 한 번만 본다)
            for t in ld_types(n):
                kinds.setdefault(ALIAS.get(t, t), t)
            for kind in sorted(k for k in kinds if k in REQUIRED):
                nodes, found = nodes + 1, True
                miss = [k for k in REQUIRED[kind] if n.get(k) in (None, "", [], {})]
                if miss:
                    lacks.append("%s 의 %s" % (kinds[kind], " · ".join(miss)))
                    bad.append(p["sid"])
        c.applied += 1 if found else 0
    if lacks:
        c.add(WARN, "중", "필수 속성 누락 %d건(%d장) — %s" % (len(lacks), len(set(bad)), brief(sorted(set(lacks)), 4)),
              "타입별 필수 속성 추가(값은 개발 인계)", bad)
    c.value = "필수 속성을 보는 타입 노드 %d개 · 누락 %d건" % (nodes, len(lacks))


def faq_questions(node):
    me = node.get("mainEntity")
    out = []
    for q in (me if isinstance(me, list) else [me]):
        name = (q.get("name") or q.get("text")) if isinstance(q, dict) else None
        if isinstance(name, str) and name.strip():
            out.append(squash(name))
    return out


def chk_ld_match(cx, c):                                     # 4-4
    faq_pages, q_total, hidden, hidden_pages, rate_pages, rate_bad = 0, 0, 0, [], 0, []
    for p in cx.pages:
        qs = [q for n in p["ld_top"] if "FAQPage" in ld_types(n) for q in faq_questions(n)]
        rated = bool(p["ld_types"] & set(("AggregateRating", "Review")))
        if "FAQPage" in top_types(p) or rated:
            c.applied += 1
        if "FAQPage" in top_types(p):
            faq_pages += 1
            q_total += len(qs)
            miss = [q for q in qs if re.sub(r"\s+", "", q) not in p["text_tight"]]
            if miss:
                hidden += len(miss)
                hidden_pages.append(p["sid"])
        if rated:
            rate_pages += 1
            if not any(w in p["text"] for w in REVIEW_WORDS):
                rate_bad.append(p["sid"])
    fix = "화면에 보이는 내용과 같은 값만 마크업(보이지 않는 FAQ · 평점 마크업 삭제)"
    if hidden_pages:
        c.add(FAIL, "상", "화면 글자에서 찾지 못한 FAQPage 질문 %d건(%d장)" % (hidden, len(hidden_pages)), fix, hidden_pages)
    if rate_bad:
        c.add(FAIL, "상", "리뷰 · 평점 글자가 보이지 않는 화면의 AggregateRating · Review 마크업 %d장" % len(rate_bad), fix, rate_bad)
    c.value = "FAQPage %d장(질문 %d건 · 화면 부재 %d건) · 평점 / 리뷰 마크업 %d장" % (faq_pages, q_total, hidden, rate_pages)


def chk_og(cx, c):                                           # 4-5
    idx = cx.index
    c.applied = len(idx)
    keys = ("title", "description", "image", "url")
    bad = [p["sid"] for p in idx if not all(p["og"][k] for k in keys)]
    if bad:
        c.add(WARN, "하", "공유 메타 누락 %d장 — %s" % (len(bad), " · ".join(
            "og:%s %d장" % (k, sum(1 for p in idx if not p["og"][k])) for k in keys if any(not p["og"][k] for p in idx))),
            "head 에 og:title · og:description · og:image · og:url 지정", bad)
    c.value = "og 4종 보유 %d/%d장" % (len(idx) - len(bad), len(idx)) + cx.scope()


def chk_h1(cx, c):                                           # 6-1
    c.applied = len(cx.index)
    none = [p["sid"] for p in cx.index if not p["h1"]]
    many = [p["sid"] for p in cx.index if len(p["h1"]) > 1]
    if none:
        c.add(FAIL, "상", "h1 0개 %d장" % len(none), "화면의 큰 제목 하나를 h1 로 마크업", none)
    if many:
        c.add(WARN, "중", "h1 2개 이상 %d장" % len(many), "h1 은 화면당 하나로 정리 · 나머지는 h2 이하로 조정", many)
    drift = off_plan(cx, [p for p in cx.index if len(p["h1"]) == 1], "h1", lambda p: p["h1"][0])
    if drift:
        c.add(WARN, "하", "화면설계서에 정한 큰 제목과 다른 화면 %d장" % len(drift), PLAN_FIX, drift)
    c.value = "h1 1개 %d장 · 0개 %d장 · 2개 이상 %d장" % (len(cx.index) - len(none) - len(many), len(none), len(many)) + cx.scope()


def chk_h_order(cx, c):                                      # 6-2
    c.applied = len(cx.index)
    jumps, bad, total = [], [], 0
    for p in cx.index:
        hs = p["scan"].headings
        total += len(hs)
        got = ["h%d → h%d" % (a["level"], b["level"]) for a, b in zip(hs, hs[1:]) if b["level"] > a["level"] + 1]
        if got:
            jumps += got
            bad.append(p["sid"])
    if bad:
        c.add(WARN, "하", "제목 단계 건너뛰기 %d곳(%d장) — %s" % (len(jumps), len(bad), brief(sorted(set(jumps)), 3)),
              "제목 수준을 한 단계씩 내려가도록 조정", bad)
    c.value = "제목 %d개 · 단계 건너뛰기 %d곳" % (total, len(jumps)) + cx.scope()


def chk_lead(cx, c):                                         # 6-3
    with_h1 = [p for p in cx.index if p["h1"]]
    c.applied = len(with_h1)
    none = []
    for p in with_h1:
        first = next(h for h in p["scan"].headings if h["level"] == 1)
        if not any(n >= LIMITS["lead_min"] for n in first["paras"]):
            none.append(p["sid"])
    if none:
        c.add(WARN, "하", "h1 다음 제목 전까지 %d자 이상 문단 부재 %d장" % (LIMITS["lead_min"], len(none)),
              "h1 바로 아래에 화면의 핵심 답을 담은 %d자 이상 문단 배치" % LIMITS["lead_min"], none)
    c.value = "첫 문단 보유 %d/%d장" % (len(with_h1) - len(none), len(with_h1)) + cx.scope()


def chk_question(cx, c):                                     # 6-4
    total, lacks, bad = 0, 0, []
    for p in cx.index:
        qs = [h for h in p["scan"].headings if 2 <= h["level"] <= 4 and h["text"].rstrip().endswith(("?", "？"))]
        if not qs:
            continue
        c.applied += 1
        total += len(qs)
        n = sum(1 for h in qs if not h["paras"])
        if n:
            lacks += n
            bad.append(p["sid"])
    if bad:
        c.add(WARN, "하", "질문형 소제목 바로 뒤 문단 부재 %d곳(%d장)" % (lacks, len(bad)), "질문형 소제목 바로 아래에 답 문단 배치", bad)
    c.value = "질문형 소제목 %d개 · 답 문단 부재 %d개" % (total, lacks) + cx.scope()


def chk_brand(cx, c):                                        # 7-1
    idx = cx.index
    c.applied = len(idx)
    if not idx:
        c.value = "색인 대상 0장"
        return
    heads, tails = {}, {}
    for p in idx:
        h, t = title_parts(p["title"])
        if h:
            heads[p["sid"]] = h
        if t:
            tails[p["sid"]] = t
    top = lambda d: max(tally(d.values()).values()) if d else 0     # noqa: E731
    side = heads if top(heads) > top(tails) else tails              # 사이트 이름을 제목 앞에 두는 사이트면 머리 조각을 본다
    found = {}                                                      # 표기 → {출처 → [화면ID]}

    def note(val, src, sid):
        val = squash(val or "")
        if val:
            found.setdefault(val, {}).setdefault(src, []).append(sid)
    for p in idx:
        note(side.get(p["sid"]), "제목", p["sid"])
        note(p["og"]["site_name"], "og:site_name", p["sid"])
        note(p["app_name"], "application-name", p["sid"])
        for n in p["ld_top"]:
            if set(ALIAS.get(t, t) for t in ld_types(n)) & set(("Organization", "WebSite")) and isinstance(n.get("name"), str):
                note(n["name"], "구조화 데이터", p["sid"])
    weight = dict((v, len(set(s for ids in srcs.values() for s in ids))) for v, srcs in found.items())
    names = sorted(found, key=lambda v: (-weight[v], v))
    if cx.brand:
        names = [cx.brand] + [v for v in names if v != cx.brand]
    shown = ["%s(%s)" % (v, " · ".join("%s %d장" % (s, len(set(ids))) for s, ids in sorted(found[v].items())) if v in found else "--brand 지정 값")
             for v in names]
    if len(names) > 1:
        off = [s for v in names[1:] for ids in found[v].values() for s in ids]
        c.add(WARN, "중", "사이트 이름 표기 %d종 — %s" % (len(names), " / ".join(shown)),
              "서비스 이름 표기를 정본 하나로 통일(title · og:site_name · 구조화 데이터)", off)
    no_og = [p["sid"] for p in idx if not p["og"]["site_name"]]
    if no_og:
        c.add(WARN, "하", "og:site_name 미지정 %d장" % len(no_og), "head 에 og:site_name 지정", no_og)
    c.value = "사이트 이름 표기 %d종%s · og:site_name 보유 %d/%d장" % (
        len(names), "(%s)" % " / ".join(shown) if names else "", len(idx) - len(no_og), len(idx)) + cx.scope()


def chk_contact(cx, c):                                      # 7-2
    idx = cx.index
    tel = dict((p["sid"], set(TEL_RE.findall(p["text"]))) for p in idx)
    biz = dict((p["sid"], set(BIZ_RE.findall(p["text"]))) for p in idx)
    n_tel, n_biz = len(set(v for s in tel.values() for v in s)), len(set(v for s in biz.values() for v in s))
    c.value = "전화번호 %d종 · 사업자등록번호 %d종" % (n_tel, n_biz) + cx.scope()
    if len(idx) < 2 or not (n_tel or n_biz):
        return
    c.applied = len(idx)

    def odd(sets):
        """여러 화면에 공통으로 적힌 값(절반 넘는 화면)이 하나도 없는 화면 — 값이 어긋난 화면."""
        have = [s for s in sets if sets[s]]
        if len(have) < 2:
            return []
        cnt = tally(v for s in have for v in sets[s])
        common = set(v for v in cnt if cnt[v] * 2 > len(have))
        return [s for s in have if not (sets[s] & common)]
    for sets, name in ((tel, "전화번호"), (biz, "사업자등록번호")):
        off = odd(sets)
        if off:
            vals = sorted(set(v for s in sets.values() for v in s))
            c.add(WARN, "중", "화면 사이 %s 불일치 %d장 — %s" % (name, len(off), brief(vals, 4)), "푸터의 연락처 · 사업자 정보를 정본 값으로 통일", off)


def chk_date(cx, c):                                         # 8-1
    dated = [p for p in cx.index if DATE_RE.search(p["text"])]
    c.applied = len(dated)
    bare = [p["sid"] for p in dated if not p["scan"].times]
    if bare:
        c.add(WARN, "하", "날짜 글자에 time 요소 미사용 %d장" % len(bare), "날짜 글자를 time 요소(datetime 속성)로 마크업", bare)
    c.value = "날짜 글자 보유 %d장 · time 요소 사용 %d장" % (len(dated), len(dated) - len(bare)) + cx.scope()


def chk_year(cx, c):                                         # 8-2
    years, old = {}, []
    for p in cx.pages:
        got = [max(int(y) for y in m.groups() if y) for m in COPY_RE.finditer(p["text"])]
        if got:
            years[p["sid"]] = max(got)
            if max(got) < cx.year:
                old.append(p["sid"])
    c.applied = len(years)
    if old:
        c.add(WARN, "하", "저작권 표기 연도가 점검 연도(%d년)보다 과거인 화면 %d장 — %s년" % (
            cx.year, len(old), " · ".join(str(y) for y in sorted(set(years[s] for s in old)))), "저작권 표기 연도 갱신", old)
    c.value = "저작권 연도 표기 %d장" % len(years) + (" · 값 " + " · ".join(str(y) for y in sorted(set(years.values()))) if years else "")


def chk_noopener(cx, c):                                     # 9-1
    c.applied = sum(1 for p in cx.pages if p["links"]["external"])
    bad = [p["sid"] for p in cx.pages if p["links"]["no_opener"]]
    n = sum(p["links"]["no_opener"] for p in cx.pages)
    if bad:
        c.add(WARN, "하", "새 창 외부 링크의 rel=noopener 누락 %d건(%d장)" % (n, len(bad)), "새 창으로 여는 외부 링크에 rel=noopener 지정", bad)
    c.value = "외부 링크 %d건 · 새 창 %d건 · noopener 누락 %d건" % (
        sum(p["links"]["external"] for p in cx.pages), sum(p["links"]["blank_ext"] for p in cx.pages), n)


def chk_review(cx, c):                                       # 10-1
    said = [p for p in cx.index if any(w in p["text"] for w in REVIEW_WORDS)]
    c.applied = len(said)
    marks = set(("Review", "AggregateRating"))
    bare = [p["sid"] for p in said if not ((p["ld_types"] | p["scan"].itemtypes) & marks)]
    if bare:
        c.add(WARN, "하", "리뷰 · 평점 글자는 보이나 Review · AggregateRating 마크업 부재 %d장" % len(bare),
              "실제 사용자 리뷰면 Review · AggregateRating 마크업 검토(값은 개발 인계)", bare)
    c.value = "리뷰 · 평점 글자 보유 %d장 · 마크업 보유 %d장" % (len(said), len(said) - len(bare)) + cx.scope()


def chk_ai_bots(cx, c):                                      # 11-1
    rb = cx.site["robots"]
    if not rb["found"]:
        c.hand("개발", "robots.txt 작성 때 AI 크롤러(%s) 허용 / 차단 정책 반영" % " · ".join(AI_BOTS))
        c.value = "robots.txt 부재"
        return
    c.applied = 1
    if not rb["ai_lines"]:
        c.add(WARN, "중", "robots.txt 에 AI 크롤러 이름이 든 줄 0건(허용 / 차단 정책 미정)", "robots.txt 에 AI 크롤러별 허용 / 차단 정책 명시")
    c.value = "AI 크롤러 줄 %d건" % rb["ai_lines"] + ("(%s)" % " · ".join(rb["ai_bots"]) if rb["ai_bots"] else "")


def chk_snippet(cx, c):                                      # 11-2
    idx = cx.index
    c.applied = len(idx)
    meta = [p["sid"] for p in idx if "nosnippet" in p["robots_tokens"] or any(re.match(r"max-snippet\s*:\s*0$", t) for t in p["robots_tokens"])]
    attr = [p["sid"] for p in idx if p["scan"].nosnippet]
    if meta or attr:
        parts = [t for t in ("robots meta 의 nosnippet · max-snippet:0 %d장" % len(meta) if meta else "",
                             "data-nosnippet 요소 %d개(%d장)" % (sum(p["scan"].nosnippet for p in idx), len(attr)) if attr else "") if t]
        c.add(WARN, "중", "미리보기 차단 지정 — " + " · ".join(parts), "검색 · AI 답변 노출이 필요한 화면의 미리보기 차단 지정 해제", meta + attr)
    c.value = "미리보기 차단 지정 %d장" % len(set(meta + attr)) + cx.scope()


def chk_llms(cx, c):                                         # 11-3
    ll = cx.site["llms"]
    if ll["found"]:
        c.applied = 1
        c.value = "llms.txt 보유(%d줄)" % ll["lines"]
    else:
        c.hand("개발", "llms.txt 작성 여부 결정(선택 항목)")
        c.value = "llms.txt 부재"


def chk_byline(cx, c):                                       # 11-4
    posts = [p for p in cx.index if p["type"] == "글 상세"]
    c.applied = len(posts)
    no_author, no_date = [], []
    for p in posts:
        sc = p["scan"]
        nodes = [n for n in p["ld_top"] if "Article" in set(ALIAS.get(t, t) for t in ld_types(n))]
        if not (p["author_meta"] or sc.author_mark or AUTHOR_RE.search(p["text"]) or any(n.get("author") for n in nodes)):
            no_author.append(p["sid"])
        if not (sc.times or DATE_RE.search(p["text"]) or any(n.get("datePublished") for n in nodes)):
            no_date.append(p["sid"])
    bad = no_author + no_date
    if bad:
        c.add(WARN, "하", "글 상세 화면의 근거 표기 부재 %d장(작성자 부재 %d · 날짜 부재 %d)" % (len(set(bad)), len(no_author), len(no_date)),
              "글 상세 화면에 작성자 · 작성일 표기 추가", bad)
    c.value = "글 상세 %d장 · 작성자와 날짜 표기 보유 %d장" % (len(posts), len(posts) - len(set(bad))) + cx.scope()


def chk_analytics(cx, c):                                    # 12-1
    idx = cx.index
    none = [p["sid"] for p in idx if not any(a in p["src_low"] for a in ANALYTICS)]
    c.applied = len(idx) - len(none)
    if none:
        c.hand("개발", "분석 태그 미설치 %d장 — 운영 계정 확정 뒤 공통 영역에 설치" % len(none), none)
    c.value = "분석 태그 보유 %d/%d장" % (len(idx) - len(none), len(idx)) + cx.scope()


def chk_verify(cx, c):                                       # 12-2
    have = [v for v in VERIFY if any(v in p["metas"] and any(p["metas"][v]) for p in cx.pages)]
    c.applied = len(have)
    if not have:
        c.hand("운영", "소유 확인 메타(%s) 미지정 — 검색 등록 때 발급 값을 메인 head 에 반영" % " · ".join(VERIFY))
    c.value = " · ".join("%s %s" % (v, "보유" if v in have else "부재") for v in VERIFY)


RUN = {
    "1-1": chk_lang, "1-2": chk_title, "1-3": chk_desc, "1-4": chk_canonical, "1-5": chk_robots_meta, "1-6": chk_site_files,
    "1-7": chk_nav_script, "1-8": chk_text,
    "2-1": chk_viewport, "2-2": chk_img_size, "2-3": chk_lazy, "2-4": chk_img_weight, "2-5": chk_blocking, "2-6": chk_weight, "2-7": chk_ext_hosts,
    "3-1": chk_broken, "3-2": chk_empty_link, "3-3": chk_orphan, "3-4": chk_depth, "3-5": chk_link_text, "3-6": chk_crumb,
    "4-1": chk_ld_syntax, "4-2": chk_ld_type, "4-3": chk_ld_props, "4-4": chk_ld_match, "4-5": chk_og,
    "6-1": chk_h1, "6-2": chk_h_order, "6-3": chk_lead, "6-4": chk_question,
    "7-1": chk_brand, "7-2": chk_contact, "8-1": chk_date, "8-2": chk_year, "9-1": chk_noopener, "10-1": chk_review,
    "11-1": chk_ai_bots, "11-2": chk_snippet, "11-3": chk_llms, "11-4": chk_byline, "12-1": chk_analytics, "12-2": chk_verify,
}


# ------------------------------------------------------------------ check

def run_check(args):
    """퍼블리싱 폴더를 읽어 seo-geo.json 에 쓸 값을 만든다. (값, 점검 묶음, 화면코드에 없는 HTML 이름, 제외 패턴)"""
    ws = Path(args.ws)
    if not ws.is_dir():
        die("퍼블리싱 폴더 부재: %s" % ws)
    out = Path(args.out)
    ws_real, out_real = ws.resolve(), out.resolve()
    if out_real == ws_real or ws_real in out_real.parents:
        die("--out 은 퍼블리싱 폴더 밖 지정 필요 — 점검 대상 폴더는 읽기 전용: %s" % out)
    day = args.date or today()
    if not valid_day(day):
        die("--date 형식 오류: %s (YYYY-MM-DD)" % day)
    cx = Ctx()
    cx.ws, cx.root = ws, (Path(args.site_root) if args.site_root else ws)
    if not cx.root.is_dir():
        die("--site-root 폴더 부재: %s" % cx.root)
    try:
        relp = os.path.relpath(str(ws_real), str(cx.root.resolve()))
        cx.ws_prefix = "" if relp == "." else (None if relp == ".." or relp.startswith(".." + os.sep) else relp.replace(os.sep, "/") + "/")
    except ValueError:                                       # 드라이브가 다른 경로(Windows)
        cx.ws_prefix = None
    cx.brand, cx.year = squash(args.brand or ""), int(day[:4])
    patterns = [x.strip() for x in (args.exclude or "").split(",") if x.strip()]
    design = getattr(args, "stage", "publish") == "design"   # 디자인 단계 구조 점검 — 시안 폴더를 DESIGN_SCOPE 만 잰다
    plan_rows = read_plan(args.frd) if getattr(args, "frd", None) else []
    plan_ex = plan_excluded(plan_rows)                       # 화면설계서에서 색인 제외로 정한 화면
    cx.plan = dict((r["sid"], r["seo"]) for r in plan_rows if r["seo"]["index"] == "대상")
    by_plan = set(plan_ex) - set(patterns)
    rows, unlisted = pick_screens(cx, patterns + sorted(by_plan))
    for r in rows:
        if r["sid"] in by_plan and r["index_reason"].startswith("--exclude"):
            r["index_reason"] = "화면설계서의 색인 제외 지정 — 색인 제외"
    if not rows:
        die("점검 화면 0장 — 퍼블리싱 화면 파일({화면ID}.html) 확인 필요: %s" % ws)
    cx.pages = [load_page(cx, r) for r in rows]
    cx.index = [p for p in cx.pages if p["index"]]
    cx.order = dict((p["sid"], k) for k, p in enumerate(cx.pages))
    cx.by_sid = dict((p["sid"], p) for p in cx.pages)
    cx.by_rel = dict((p["rel"], p["sid"]) for p in cx.pages)
    for p in cx.pages:
        for u in (p["canonical"], p["og"]["url"]):
            if re.match(r"^https?://", u, re.I) and host_of(u):
                cx.own_hosts.add(host_of(u))
    sure = pick_start(cx, args.start)
    for p in cx.pages:
        kind = guess_type(p["name"] or p["title"])
        p["type"] = "메인" if p["sid"] == cx.start and (sure or not kind) else kind
        gather_resources(cx, p)
        gather_links(cx, p)
    cx.site = read_site(cx)
    prd = read_prd(args.prd) if args.prd else None
    for cid, label, back in CHECKS:
        c = Check(cx, cid, label, back)
        if design and cid not in DESIGN_SCOPE:
            c.value = "디자인 단계 점검 범위 밖 — 퍼블리싱 화면에서 측정"
        else:
            RUN[cid](cx, c)
        cx.checks.append(c)

    entries = dict((c.id, c.entry()) for c in cx.checks)
    if design:                                               # 사람 확인은 G-4 의 일 — 디자인 단계에서는 읽지 않는다
        manual, man_read = [], False
    else:
        manual, man_read = load_manual(Path(args.manual) if args.manual else out / MANUAL_FILE, explicit=bool(args.manual))
    findings = [dict(c.finding(), by="자동 점검") for c in cx.checks if entries[c.id]["result"] in (FAIL, WARN)]
    for m in manual:                                         # 사람 확인의 「미흡」도 지적으로 싣는다
        if m["result"] == R_BAD:
            findings.append({"id": "", "level": m["level"], "item": m["item"], "check": m["id"],
                             "screens": sorted(set(m["screens"]), key=lambda s: (cx.order.get(s, 1 << 30), s)),
                             "what": m["note"] or m["ask"], "fix": m["fix"] or "-", "back": m["back"], "by": ASK})

    def rank(f):
        tail = f["check"].split("-")[1]
        return (LEVELS.index(f["level"]), f["item"], 1 if tail.startswith("M") else 0, int(tail.lstrip("M")))
    findings.sort(key=rank)
    for k, f in enumerate(findings, 1):
        f["id"] = "SG-%02d" % k
    items = []
    for no, name in ITEMS:
        mine = [c for c in cx.checks if c.item == no]
        asks = [m for m in manual if m["item"] == no]
        results = [entries[c.id]["result"] for c in mine]
        bad = [m["level"] for m in asks if m["result"] == R_BAD]
        judged = [m["result"] for m in asks]
        if FAIL in results or "상" in bad:
            status = FAIL
        elif WARN in results or bad:
            status = WARN
        elif PASS in results or (R_OK in judged and R_WAIT not in judged):
            status = PASS
        else:
            status = NA if design else ASK                   # 디자인 단계 — 재지 않은 항목은 대상 외로 적는다
        hand = [{"to": to, "text": text} for to, text in HANDOFF.get(no, [])]
        hand += [{"to": h["to"], "text": h["text"]} for c in mine for h in c.hands]
        items.append({"no": no, "name": name, "status": status, "checks": [entries[c.id] for c in mine], "manual": asks, "handoff": hand})
    results = [e["result"] for e in entries.values()]
    levels = [f["level"] for f in findings]
    judged = [m["result"] for m in manual]
    blocked = results.count(FAIL) + sum(1 for m in manual if m["result"] == R_BAD and m["level"] == "상")
    summary = {"pass": results.count(PASS), "warn": results.count(WARN), "fail": results.count(FAIL), "na": results.count(NA),
               "handoff": results.count(HAND), "blocked": blocked,
               "manual": {"ok": judged.count(R_OK), "bad": judged.count(R_BAD), "wait": judged.count(R_WAIT), "na": judged.count(NA), "read": man_read},
               "findings": {"total": len(findings), "high": levels.count("상"), "mid": levels.count("중"), "low": levels.count("하")},
               "screens": cx.counts}
    pages = []
    for p in cx.pages:
        sc, ln = p["scan"], p["links"]
        pages.append({
            "screen": p["sid"], "title_screen": p["name"], "file": p["rel"], "index": p["index"], "index_reason": p["index_reason"],
            "type": p["type"], "lang": p["lang"], "title": p["title"], "description": p["desc"], "canonical": p["canonical"],
            "robots": p["robots"], "h1": p["h1"], "headings": [[h["level"], h["text"]] for h in sc.headings],
            "jsonld_types": sorted(p["ld_types"]),
            "links": {"internal": ln["internal"], "external": ln["external"], "broken": len(ln["broken"]), "pending": len(ln["pending"]),
                      "empty": sum(ln["empty"].values())},
            "images": {"count": len(sc.images), "no_size": sum(1 for im in sc.images if not (im["width"] and im["height"])),
                       "no_alt": sum(1 for im in sc.images if im["alt"] is None)},
            "text_len": p["text_len"], "og": p["og"],
        })
    data = {"form": FORM,
            "meta": {"tool": TOOL, "date": day, "ws": nfc(ws.name or ws_real.name), "brand": cx.brand, "start": cx.start, "exclude": patterns},
            "summary": summary, "items": items, "findings": findings, "pages": pages, "site": cx.site, "prd": prd}
    if design:                                               # 기본 실행의 측정 원본과 같은 모양을 지키려고 값이 있을 때만 싣는다
        data["meta"]["stage"] = "design"
    if plan_ex:
        data["meta"]["exclude_plan"] = plan_ex
    if plan_rows:                                            # 견준 화면설계서 입력의 파일 이름 — 같은 인자로 다시 잴 때 쓴다
        data["meta"]["frd"] = sorted(set(r["file"] for r in plan_rows))
    return data, cx, unlisted, patterns


def cmd_check(args):
    data, cx, unlisted, patterns = run_check(args)
    design = data["meta"].get("stage") == "design"           # 디자인 단계 — 측정 원본 이름을 달리하고 사람 확인 양식은 만들지 않는다
    out_file = Path(args.out) / ("seo-geo.design.json" if design else "seo-geo.json")
    man_file = Path(args.manual) if args.manual else Path(args.out) / MANUAL_FILE
    made = False
    try:
        write_json(out_file, data)
        if not design and not args.manual and not man_file.exists():       # 사람 확인 입력 양식 — 없을 때만 만든다(채운 것은 건드리지 않는다)
            write_json(man_file, manual_template())
            made = True
    except OSError as e:
        die("결과 쓰기 실패: %s" % e)
    s, labels = data["summary"], dict((cid, label) for cid, label, _back in CHECKS)
    notes = []
    if not cx.from_publish:
        notes.append("publish.json 부재 — 폴더 바로 아래 *.html 을 화면으로 간주")
    if unlisted:
        notes.append("화면코드에 없는 HTML %d개 점검 제외: %s" % (len(unlisted), brief(unlisted)))
    if data["meta"].get("exclude_plan"):
        notes.append("화면설계서의 색인 제외 지정 %d장 반영(--frd)" % len(data["meta"]["exclude_plan"]))
    if design:
        notes.append("디자인 단계 구조 점검 — 점검 %d개(%s)만 측정 · 나머지는 퍼블리싱 화면에서 측정(G-4)" % (len(DESIGN_SCOPE), " · ".join(DESIGN_SCOPE)))
    idle = [pat for pat in patterns if not any(fnmatch.fnmatchcase(p["sid"], pat) for p in cx.pages)]
    if idle:
        notes.append("맞는 점검 화면이 0장인 --exclude 패턴: %s" % " · ".join(idle))
    if args.json:
        print(json.dumps({"form": "seo-geo-summary", "file": out_file.as_posix(), "meta": data["meta"], "summary": s,
                          "items": [{"no": i["no"], "name": i["name"], "status": i["status"]} for i in data["items"]],
                          "findings": data["findings"], "notes": notes, "manual_file": man_file.as_posix(), "manual_made": made},
                         ensure_ascii=False, indent=2))
        return 1 if s["blocked"] else 0
    n, f = s["screens"], s["findings"]
    print("[SEO · GEO %s] %s · 점검 일자 %s" % ("구조 점검 · 디자인 단계" if design else "점검", data["meta"]["ws"], data["meta"]["date"]))
    print("  화면   %s %d · 점검 %d · 미제작 %d · 본 화면에 포함 %d / 색인 대상 %d · 색인 제외 %d" % (
        "화면코드" if cx.from_publish else "HTML 파일", n["total"], n["checked"], n["pending"], n["inside"], n["index"], n["noindex"]))
    print("  시작   %s (%s)" % (cx.start, cx.start_why))
    print("  판정   통과 %d · 주의 %d · 실패 %d · %s %d · 인계 %d" % (s["pass"], s["warn"], s["fail"], NA, s["na"], s["handoff"]))
    m = s["manual"]
    if not design:
        print("  사람   %s %d · %s %d · %s %d · %s %d (%s)" % (R_OK, m["ok"], R_BAD, m["bad"], R_WAIT, m["wait"], NA, m["na"],
                                                       "입력 양식 새로 생성" if made else ("입력 반영" if m["read"] else "입력 파일 부재")))
    print("  항목   " + " · ".join("%d %s" % (i["no"], i["status"]) for i in data["items"]))
    print("  지적   %d건(상 %d · 중 %d · 하 %d)" % (f["total"], f["high"], f["mid"], f["low"]))
    for x in data["findings"]:
        print("    %s [%s] %s %s — %s%s" % (x["id"], x["level"], x["check"], labels.get(x["check"], ASK), x["what"],
                                         " · 화면 " + brief(x["screens"]) if x["screens"] else ""))
    prd = data.get("prd")
    if prd:
        print("  PRD    %s (참고값 · 읽은 파일 %d개 · 낱말 유무만 확인)" % (prd_words(prd), prd.get("files", 0)))
    for note in notes:
        print("  [참고] " + note)
    print("[완료] 측정 원본 %s" % out_file.as_posix())
    if m["wait"] and not design:
        print("  다음: 사람 확인 %d건 판단 → %s 기입 → check 재실행" % (m["wait"], man_file.as_posix()))
    if design:
        print("  결과: %s" % ("미통과 — 실패 %d건 · 시안 수정 뒤 재점검(시안 검사 지적 「상」)" % s["blocked"] if s["blocked"] else
                             "통과 — 실패 0건" + (" · 지적 %d건은 시안 검사 리포트에 수록" % f["total"] if f["total"] else "")))
        return 1 if s["blocked"] else 0
    print("  결과: %s" % ("미통과 — 실패 %d건 · 지적의 되돌릴 단계에서 수정 뒤 재점검" % s["blocked"] if s["blocked"] else
                         "통과 — 실패 0건" + (" · 지적 %d건은 리포트에서 확인" % f["total"] if f["total"] else "")))
    return 1 if s["blocked"] else 0


# ------------------------------------------------------------------ report

def cell(v):
    """표 칸 글자 — 칸 구분 글자(|)와 줄바꿈이 표를 깨지 않게 바꾼다. 백틱은 build_doc 의 코드 표기와 겹쳐 작은따옴표로 바꾼다."""
    s = "" if v is None else str(v)
    s = s.replace("\r\n", "\n").replace("\r", "\n").strip()
    s = re.sub(r"[ \t]*\n[ \t\n]*", "<br>", s)
    s = s.replace("|", "\\|").replace("\x60", "'")
    return s or "-"


def row(*cells):
    return "| " + " | ".join(cell(x) for x in cells) + " |"


def screens_cell(ids, none="-"):
    """화면ID 칸 — 한 줄에 하나씩 screens_show 개까지, 넘으면 「외 N」."""
    ids, n = list(ids), LIMITS["screens_show"]
    if not ids:
        return none
    return "\n".join(ids[:n]) + ("\n외 %d" % (len(ids) - n) if len(ids) > n else "")


def prior_history(path):
    """앞 판 리포트 원고의 「개정 이력」 표 행 → [[버전, 개정일자, 구분, 개정 내용, 작성자]] (적힌 순서 그대로). 파일이나 표가 없으면 빈 목록."""
    try:
        text = Path(path).read_bytes().decode("utf-8-sig").replace("\r\n", "\n")
    except (OSError, ValueError):
        return []
    m = re.search(r"(?m)^##\s*개정 이력\s*$", text)
    if not m:
        return []
    rows = []
    for ln in text[m.end():].split("\n"):
        s = ln.strip()
        if s.startswith("#"):
            break
        if not s.startswith("|"):
            if rows:
                break
            continue
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", s.strip("|"))]
        if len(cells) == 5 and cells[0] != "버전" and not re.match(r"^:?-{3,}:?$", cells[0]):
            rows.append(cells)
    return rows


def build_report(data, a, day):
    """seo-geo.json → 리포트 원고(md). build_doc.py 의 원고 규칙(제목 · 안내 줄 · 기준 줄 · 장 · head / note / stats 주석 · 개정 이력)을 따른다."""
    meta, s, items, findings, pages = data["meta"], data["summary"], data["items"], data["findings"], data["pages"]
    n, f = s["screens"], s["findings"]
    labels = dict((c["id"], c["label"]) for it in items for c in it["checks"])
    who = squash(" ".join(x for x in (a.project or "", "(%s)" % a.code if a.code else "") if x))
    L = ["# SEO · GEO 점검 리포트", "",
         "> %s퍼블리싱 화면 %d장을 정적 파일 기준으로 잰 SEO · GEO 12항목 점검 결과. 지적은 이 리포트가 아니라 되돌릴 단계의 산출물에서 수정" % (
             who + " " if who else "", n["checked"]),
         "> **기준:** 퍼블리싱 폴더 %s · 점검 일자 %s · 측정 도구 %s" % (squash(meta["ws"]), meta["date"], meta["tool"]), ""]
    # 개정 이력 — 앞 판 원고(--prev · 없으면 -o 경로에 이미 있는 원고)의 행을 이어 받는다. 같은 판의 행은 이번 행으로 바꾼다(다시 만들어도 행이 늘지 않는다).
    prior = [r for r in prior_history(getattr(a, "prev", None) or a.out) if r[0] != squash(a.version or "")]
    change = squash(getattr(a, "change", None) or "") or ("재점검 결과 반영" if prior else "SEO · GEO 점검 리포트 최초 작성")
    L += ["## 개정 이력", "", row("버전", "개정일자", "구분", "개정 내용", "작성자"), "|---|---|---|---|---|",
          "| %s | %s | %s | %s | %s |" % (cell(a.version), day, "수정" if prior else "최초작성", cell(change), cell(a.author) if squash(a.author or "") else "")]
    L += ["| " + " | ".join(r) + " |" for r in prior] + [""]

    if s["blocked"] or f["high"]:
        head = "오픈 전에 고쳐야 하는 지적이 남은 상태"
    elif f["total"]:
        head = "막는 지적 없이 다듬을 곳이 남은 상태"
    else:
        head = "지적 0건 · 사람 확인이 남은 상태" if s["manual"]["wait"] else "자동 측정과 사람 확인 범위의 지적 0건"
    L += ["## 1. 점검 결과", "<!-- head: %s -->" % head,
          "<!-- note: SEO · GEO 12항목 · 점검 화면 %d장 · 자동 측정과 사람 확인 · 인계 구분 -->" % n["checked"], "",
          "<!-- stats: %d|통과 ; %d|주의 ; %d|실패 ; %d|인계 ; %d|지적 ; %d|확인 대기 -->" % (
              s["pass"], s["warn"], s["fail"], s["handoff"], f["total"], s["manual"]["wait"]), "",
          row("항목", "상태", "자동 점검 요약", "사람 확인", "인계"), "|---|---|---|---|---|"]
    for it in items:
        res = [c["result"] for c in it["checks"]]
        auto = " · ".join("%s %d" % (r, res.count(r)) for r in (FAIL, WARN, PASS, HAND, NA) if res.count(r)) or "자동 점검 0건"
        asked = [m["result"] for m in it["manual"]]
        to = [h["to"] for h in it["handoff"]]
        L.append(row("%d %s" % (it["no"], it["name"]), "**실패**" if it["status"] == FAIL else it["status"], auto,
                     " · ".join("%s %d" % (r, asked.count(r)) for r in (R_BAD, R_WAIT, R_OK, NA) if asked.count(r)) or "-",
                     " · ".join("%s %d건" % (t, to.count(t)) for t in ("개발", "운영") if to.count(t)) or "-"))
    L += ["",
          "- 판정(점검 단위): 통과 %d · 주의 %d · 실패 %d · %s %d · 인계 %d" % (s["pass"], s["warn"], s["fail"], NA, s["na"], s["handoff"]),
          "- 사람 확인: %s %d · %s %d · %s %d · %s %d" % (R_OK, s["manual"]["ok"], R_BAD, s["manual"]["bad"], R_WAIT, s["manual"]["wait"], NA, s["manual"]["na"]),
          "- 지적: %d건(상 %d · 중 %d · 하 %d)" % (f["total"], f["high"], f["mid"], f["low"]),
          "- 화면 수: 전체 %d · 점검 %d · 미제작 %d · 본 화면에 포함된 화면ID %d / 색인 대상 %d · 색인 제외 %d" % (
              n["total"], n["checked"], n["pending"], n["inside"], n["index"], n["noindex"])]

    L += ["", "## 2. 지적 사항", "<!-- note: 자동 점검의 실패 · 주의와 사람 확인의 미흡 %d건 · 중요도순 · 화면은 화면ID 기준 -->" % f["total"], ""]
    if findings:
        L += [row("No", "중요도", "항목", "화면", "내용", "고칠 곳", "되돌릴 단계"), "|---|---|---|---|---|---|---|"]
        for x in findings:
            L.append(row(x["id"], "**상**" if x["level"] == "상" else x["level"], "%s %s" % (x["check"], labels.get(x["check"], ASK)),
                         screens_cell(x["screens"], "사이트 공통"), x["what"], x["fix"], x["back"]))
    else:
        L.append("지적 0건")

    L += ["", "## 3. 항목별 측정", "<!-- note: 점검 ID = 항목 번호-순번 · 결과 = 통과 / 주의 / 실패 / %s / 인계 -->" % NA, ""]
    for it in items:
        L += ["### %d %s" % (it["no"], it["name"]), ""]
        if it["checks"]:
            L += [row("점검", "결과", "측정값", "해당 화면"), "|---|---|---|---|"]
            for c in it["checks"]:
                res = ("**실패**" if c["result"] == FAIL else c["result"]) + ("(%s)" % c["level"] if c["level"] else "")
                L.append(row("%s %s" % (c["id"], c["label"]), res, c["value"], screens_cell(c["screens"])))
        else:
            L.append("- 자동 점검 0건 · 사람 확인 항목")
            prd = data.get("prd")
            if it["no"] == 5 and prd:
                L.append("- PRD 낱말 유무(참고값): %s — 읽은 곳 %s · 파일 %d개 · 내용 판정 제외" % (
                    prd_words(prd), squash(prd.get("source", "")) or "-", prd.get("files", 0)))
        L.append("")

    L += ["## 4. 화면별 머리 정보", "<!-- note: 점검 화면 %d장 · head 요소와 본문에서 읽은 값 -->" % len(pages), "",
          row("화면ID", "화면", "색인", "제목", "설명 글자 수", "h1", "구조화 데이터", "내부 / 외부 링크", "이미지"), "|---|---|---|---|---|---|---|---|---|"]
    for p in pages:
        ln, im = p["links"], p["images"]
        more = [t for t in ("끊어진 링크 %d" % ln["broken"] if ln["broken"] else "", "미제작 도착 %d" % ln["pending"] if ln["pending"] else "",
                            "빈 링크 %d" % ln["empty"] if ln["empty"] else "") if t]
        L.append(row(p["screen"], p["title_screen"], "대상" if p["index"] else "제외", p["title"] or "미지정",
                     "%d자" % len(p["description"]) if p["description"] else "미지정", "\n".join(p["h1"]) or "0개",
                     " · ".join(p["jsonld_types"]) or "0개", "%d / %d" % (ln["internal"], ln["external"]) + ("\n" + " · ".join(more) if more else ""),
                     "%d개" % im["count"] + ("(크기 속성 누락 %d · alt 속성 누락 %d)" % (im["no_size"], im["no_alt"]) if im["count"] else "")))

    L += ["", "## 5. 사람 확인 항목", "<!-- note: 기계로 재지 못하는 항목 · 문서와 화면을 보고 내린 판단 · 미흡은 지적 사항 표에 수록 -->", "",
          row("확인", "항목", "확인할 것", "판단", "근거 · 메모", "미흡일 때 되돌릴 단계"), "|---|---|---|---|---|---|"]
    L += [row(m["id"], "%d %s" % (it["no"], it["name"]), m["ask"], "**%s**(%s)" % (R_BAD, m["level"]) if m["result"] == R_BAD else m["result"],
              m["note"], m["back"]) for it in items for m in it["manual"]]

    L += ["", "## 6. 개발 · 운영 인계", "<!-- note: 퍼블리싱에서 정할 수 없는 일 · 개발과 운영 구분 -->", "", row("구분", "항목", "할 일"), "|---|---|---|"]
    L += [row(to, "%d %s" % (it["no"], it["name"]), h["text"]) for to in ("개발", "운영") for it in items for h in it["handoff"] if h["to"] == to]

    L += ["", "## 7. 점검 범위와 한계", "<!-- note: 측정 범위 · 추정값 · 문턱값 기준 -->", "",
          "- 점검 화면 %d장(색인 대상 %d · 색인 제외 %d) · 미제작 %d장과 본 화면에 포함된 화면ID %d개는 점검 제외" % (
              n["checked"], n["index"], n["noindex"], n["pending"], n["inside"])]
    if n.get("unlisted"):
        L.append("- 화면코드에 없는 HTML 파일 %d개는 점검 제외" % n["unlisted"])
    L += ["- 정적 파일 기준 측정 — 실제 속도(Core Web Vitals) · 서버 응답 코드 · 검색 엔진의 색인 상태는 범위 밖",
          "- 색인 대상은 추정값 — 관리자(BO) 화면과 지정한 제외 패턴(%s)만 제외 처리 · 로그인 뒤 화면은 사람이 지정" % (
              " · ".join(meta.get("exclude") or []) or "지정 0건"),
          "- 색인 제외 화면은 색인 지시와 마크업 · 링크 오류 점검(%s)만 판정 · 그 밖의 점검은 색인 대상 화면만 판정" % " · ".join(EVERY_SCREEN),
          "- 고아 화면 · 클릭 깊이는 시작 화면 %s 기준" % meta["start"] + (" — 미제작 %d장 제작 뒤 재점검 필요" % n["pending"] if n["pending"] else ""),
          "- 화면 유형(메인 · 목록 · 상품 상세 · FAQ · 글 상세)은 화면 이름으로 추정한 값 · 구조화 데이터는 JSON-LD 의 문법과 필수 속성만 확인(값의 사실 여부는 범위 밖)",
          "- 문턱값: 제목 %d~%d자 · 설명 %d~%d자 · 본문 %d자 · 이미지 %dKB(주의) / %dKB(실패) · CSS %dKB · JS %dKB · 외부 도메인 %d곳 · 클릭 깊이 %d" % (
              LIMITS["title_min"], LIMITS["title_max"], LIMITS["desc_min"], LIMITS["desc_max"], LIMITS["text_min"], LIMITS["img_warn_kb"],
              LIMITS["img_fail_kb"], LIMITS["css_kb"], LIMITS["js_kb"], LIMITS["ext_domains"], LIMITS["click_depth"]),
          "- 사이트 파일(robots.txt · sitemap.xml · llms.txt)은 퍼블리싱 폴더(지정했으면 사이트 뿌리 폴더) 기준 — 배포 서버의 실제 파일은 개발 인계 뒤 확인"]

    return "\n".join(L) + "\n"


def cmd_report(args):
    data = read_json(args.data)
    if not isinstance(data, dict) or data.get("form") != FORM:
        die('%s: "form": "%s" 인 측정 원본 필요' % (Path(args.data).name, FORM))
    day = args.date or today()
    if not valid_day(day):
        die("--date 형식 오류: %s (YYYY-MM-DD)" % day)
    if args.prev and not Path(args.prev).is_file():
        die("--prev 원고 미발견: %s" % args.prev)
    try:
        md = build_report(data, args, day)
    except (KeyError, TypeError, IndexError, AttributeError) as e:
        die("%s: 측정 원본 구조 오류 — %s: %s" % (Path(args.data).name, type(e).__name__, e))
    out = Path(args.out)
    try:
        out.parent.mkdir(parents=True, exist_ok=True)
        write_text(out, md)
    except OSError as e:
        die("원고 쓰기 실패: %s" % e)
    print("[완료] 리포트 원고 %s — 개정 이력 + 장 7개 · 지적 %d건" % (out.as_posix(), data["summary"]["findings"]["total"]))
    print("  다음: python scripts/build_doc.py \"%s\" --check 로 원고 점검 뒤 문서형 HTML 생성" % out.as_posix())
    return 0


# ------------------------------------------------------------------ skills

# 외부 SEO · GEO 스킬 — 선택 설치. 없어도 check · report 만으로 G-4 를 끝낸다(rules/seo-geo.md §5).
# 스킬 폴더 단위로만 들인다 — 저장소의 플러그인을 통째로 설치하면 훅 · 명령 · 다른 분야 스킬이 함께 들어온다.
# 대상 스킬과 받아 오는 곳(저장소 · 폴더)의 정본은 여기다. scripts/skills_update.py 가 이 목록을 읽어 설치(install — 사용자 확인 뒤)하고,
# 그렇게 설치한 것만 하루 1회 최신 판을 확인한다.
AARON, COREY = "aaron-he-zhu/aaron-marketing-skills", "coreyhaines31/marketingskills"


def _skill(name, stage, role, repo, path, fallback):
    return {"name": name, "stage": stage, "role": role, "tool": "SKILL.md", "repo": repo, "branch": "main", "path": path,
            "license": "Apache-2.0" if repo == AARON else "MIT",
            "install": ["python scripts/skills_update.py install --only %s (사용자 확인 뒤 · 이 하네스의 .claude/skills/%s/ 에 그 폴더만 받기)" % (name, name)],
            "fallback": fallback}


SKILLS = [
    _skill("technical-seo-checker", "G-4 · 1 크롤링 · 색인 · 2 속도 · 모바일", "운영 · 스테이징 주소가 생긴 뒤 색인 차단 요인과 속도 측정값 검토",
           AARON, "seo-geo/tune/technical-seo-checker", "1 · 2 자동 점검(정적 요소)까지 진행 · 실제 속도와 색인 상태는 개발 인계에 기록"),
    _skill("on-page-seo-checker", "G-4 · 1 · 3 · 6 화면 단위 판단", "제목 · 설명 · 제목 위계 · 링크가 대표 질의에 맞는지 화면 단위 판단",
           AARON, "seo-geo/tune/on-page-seo-checker", "자동 점검 결과와 PRD 의 대표 질의를 직접 견줘 판단"),
    _skill("site-structure-optimizer", "G-4 · 3 내부 링크", "고아 화면 · 깊이 진단과 링크 계획(출발 · 도착 · 링크 글자)",
           AARON, "seo-geo/tune/site-structure-optimizer", "3-1 ~ 3-6 자동 점검과 IA 를 견줘 링크 계획 직접 작성"),
    _skill("serp-markup-builder", "G-4 · 4 FAQ · 구조화 데이터", "화면 유형별 JSON-LD 작성과 필수 속성 검토",
           AARON, "seo-geo/implement/serp-markup-builder", "4-2 · 4-3 지적의 권장 타입 · 필수 속성 목록으로 직접 작성(값은 개발 인계)"),
    _skill("geo-content-optimizer", "G-4 · 6 답 먼저 구조 · 11 AI 답변 노출", "첫 문단의 답 판정과 다시 쓰기 · 인용 준비도 점검",
           AARON, "seo-geo/implement/geo-content-optimizer", "6 · 11 자동 점검과 사람 확인(6-M1 · 11-M1)으로 판단"),
    _skill("customer-research", "B · G-4 · 5 구매 의도", "페르소나와 구매 단계별 질의 정리",
           COREY, "skills/customer-research", "PRD 의 페르소나 · 요구사항에서 대표 질의를 직접 뽑아 사용자 확인"),
    _skill("analytics", "G-4 · 12 측정", "추적 계획(이벤트 이름 · 태그 · UTM) 초안 — 개발 · 운영 인계 자료",
           COREY, "skills/analytics", "측정 지표와 연결할 도구(서치 콘솔 · 분석 도구)만 인계 목록에 기록"),
]


def locate_skill(name):
    """설치된 스킬 폴더 — design_track.py 의 찾기 규칙(설정 폴더 · 프로젝트 스킬 · 플러그인)을 그대로 쓴다. 불러오지 못하면 미설치로 본다."""
    try:
        import design_track
        return design_track.locate_skill(name)
    except Exception:
        return {"installed": False, "how": "", "dir": "", "version": ""}


def skill_origin(folder):
    """스킬 폴더의 출처 표시 — scripts/skills_update.py install 이 남긴 .source.json. 없거나 읽지 못하면 빈 값."""
    try:
        data = json.loads((Path(folder) / ".source.json").read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def cmd_skills(args):
    rows = []
    for s in SKILLS:
        got = locate_skill(s["name"])
        origin = skill_origin(got["dir"]) if got["installed"] else {}
        # 이름이 흔한 스킬(analytics 등)은 다른 곳의 같은 이름 스킬과 섞일 수 있다 — 출처 표시가 맞는 스킬 폴더만 「설치」로 센다
        sure = bool(got["installed"] and got["how"] != "플러그인" and origin.get("repo") == s["repo"] and origin.get("path") == s["path"])
        rows.append(dict(s, **dict(got, state="설치" if sure else ("확인 필요" if got["installed"] else "미설치"))))
    if args.json:
        keys = ("name", "stage", "role", "repo", "path", "license", "state", "installed", "how", "dir", "version")
        print(json.dumps({"form": "seo-geo-skills", "skills": [dict((k, r[k]) for k in keys) for r in rows]}, ensure_ascii=False, indent=2))
        return 0
    print("[G-4 외부 SEO · GEO 스킬 준비 점검] 선택 설치 — 미설치여도 check · report 로 진행")
    for r in rows:
        print("  %-26s %s%s  — %s" % (r["name"], r["state"], (" " + r["version"]) if r["version"] else "", r["stage"]))
        print("      역할: %s (%s · %s)" % (r["role"], r["repo"], r["license"]))
        if r["installed"]:
            print("      폴더: %s (%s)" % (r["dir"], r["how"]))
            if r["how"] == "플러그인":
                print("      주의: 플러그인 안의 같은 이름 스킬 — 출처 확인 필요 · 이 저장소의 플러그인 통째 설치는 비권장(rules/seo-geo.md §5)")
            elif r["state"] != "설치":
                print("      주의: 출처 표시(.source.json) 부재 — 이름이 같은 다른 스킬일 가능성 · 일일 갱신 대상 제외")
        else:
            print("      설치: " + " ".join(r["install"]))
            print("      미설치일 때: " + r["fallback"])
    done = [r for r in rows if r["state"] == "설치"]
    unsure = [r["name"] for r in rows if r["state"] == "확인 필요"]
    missing = [r["name"] for r in rows if r["state"] == "미설치"]
    print("  결과: %d/%d 설치%s%s" % (len(done), len(rows), (" · 확인 필요 " + ", ".join(unsure)) if unsure else "",
                                (" · 미설치 " + ", ".join(missing)) if missing else ""))
    print("  주의: 저장소의 플러그인 통째 설치 금지 — 훅 · 명령 · 다른 분야 스킬 동반(rules/seo-geo.md §5) · 설치는 사용자 확인 뒤")
    print("  최신 판 확인: python scripts/skills_update.py status --refresh (이 명령은 네트워크 미사용)")
    return 0


# ------------------------------------------------------------------ plan — 설계 단계: 화면설계서의 「검색 · AI 노출」 정의 점검

PLAN_KEYS = ("index", "query", "title", "desc", "h1", "answer", "schema", "note")      # scripts/build_frd.py 의 SEO_LABELS 와 같은 칸
PLAN_INDEX = ("대상", "제외")
PLAN_MUST = (("title", "제목"), ("desc", "설명"), ("h1", "큰 제목"))                      # 색인 대상 화면에 없으면 실패
PLAN_WANT = (("answer", "답 문장의 자리"), ("query", "대표 질의"), ("schema", "구조화 데이터 타입"))   # 없으면 주의


def plan_text(v):
    if isinstance(v, (list, tuple)):
        v = " / ".join(squash(str(x)) for x in v if squash(str(x)))
    return squash(str(v if v is not None else ""))


def frd_files(paths):
    """--frd 값 → 파일 경로 목록. 와일드카드(frd-*.json)는 여기서 푼다 — Windows 셸은 풀어 주지 않는다."""
    out = []
    for raw in paths or []:
        hits = sorted(glob.glob(str(raw))) if re.search(r"[*?\[]", str(raw)) else []
        for p in hits or [str(raw)]:
            if p not in out:
                out.append(p)
    return out


def read_plan(paths):
    """화면설계서 입력(frd-*.json)의 화면별 「검색 · AI 노출」 정의(seo)를 읽는다. [{sid, name, admin, seo, extra, file}]"""
    rows, seen = [], set()
    for raw in frd_files(paths):
        p = Path(raw)
        if not p.is_file():
            die("화면설계서 입력 부재: %s" % p)
        data = read_json(p)
        if not isinstance(data, dict) or not isinstance(data.get("screens"), list):
            die("%s: 화면설계서 입력 형식 오류 — screens 목록 필요" % p.name)
        admin = str(data.get("admin_template") or "").strip().lower() not in ("", "none") or "ADMIN" in str(data.get("channel") or "").upper()
        for s in data["screens"]:
            if not isinstance(s, dict):
                continue
            sid = nfc(str(s.get("id") or "").strip())
            if not sid or sid in seen:
                continue
            seen.add(sid)
            seo = s.get("seo") if isinstance(s.get("seo"), dict) else {}
            rows.append({"sid": sid, "name": squash(str(s.get("title") or "")), "admin": admin or sid.upper().startswith("BO-"),
                         "seo": dict((k, plan_text(seo.get(k))) for k in PLAN_KEYS), "extra": sorted(k for k in seo if k not in PLAN_KEYS),
                         "file": p.name})
    if not rows:
        die("화면 0장 — 화면설계서 입력의 screens 확인 필요")
    return rows


def plan_excluded(rows):
    """색인 제외로 정한 화면ID — 관리자 화면은 도구가 스스로 빼므로 넣지 않는다."""
    return [r["sid"] for r in rows if r["seo"]["index"] == "제외" and not r["admin"]]


def judge_plan(rows):
    """화면마다 걸린 것을 단다 — issues = [(결과, 글)]. 관리자 화면은 정의가 없어도 색인 제외로 본다."""
    titles = {}
    for r in rows:
        seo, iss = r["seo"], []
        r["issues"] = iss
        r["index"] = seo["index"] or ("제외" if r["admin"] else "")
        if r["extra"]:
            iss.append((WARN, "쓰지 않는 칸 %s — 쓰는 칸: %s" % (" · ".join(r["extra"]), " · ".join(PLAN_KEYS))))
        if r["index"] not in PLAN_INDEX:
            iss.append((FAIL, "index 값 「%s」 — 「대상」 또는 「제외」만 사용" % r["index"] if r["index"]
                        else "색인 여부 미정 — index 칸에 「대상」 또는 「제외」 기재 필요"))
            continue
        if r["index"] == "제외":
            continue
        for key, label in PLAN_MUST:
            if not seo[key]:
                iss.append((FAIL, "%s 미기재" % label))
        for key, label in PLAN_WANT:
            if not seo[key]:
                iss.append((WARN, "%s 미기재" % label))
        t, d = seo["title"], seo["desc"]
        if t:
            titles.setdefault(t, []).append(r["sid"])
            if not LIMITS["title_min"] <= len(t) <= LIMITS["title_max"]:
                iss.append((WARN, "제목 %d자 — 권장 %d ~ %d자" % (len(t), LIMITS["title_min"], LIMITS["title_max"])))
            if SCREEN_ID_RE.search(t):
                iss.append((WARN, "제목에 화면ID 포함"))
        if d and not LIMITS["desc_min"] <= len(d) <= LIMITS["desc_max"]:
            iss.append((WARN, "설명 %d자 — 권장 %d ~ %d자" % (len(d), LIMITS["desc_min"], LIMITS["desc_max"])))
    by = dict((r["sid"], r) for r in rows)
    for sids in titles.values():
        if len(sids) > 1:
            for sid in sids:
                by[sid]["issues"].append((WARN, "같은 제목을 쓰는 화면 %d장 — 화면마다 다른 제목 필요" % len(sids)))
    return rows


def cmd_plan(args):
    files = frd_files(args.frd)
    rows = judge_plan(read_plan(files))
    target = [r for r in rows if r["index"] == "대상"]
    off = [r for r in rows if r["index"] == "제외"]
    unset = [r for r in rows if r["index"] not in PLAN_INDEX]
    fails = sum(1 for r in rows for res, _text in r["issues"] if res == FAIL)
    warns = sum(1 for r in rows for res, _text in r["issues"] if res == WARN)
    defined = sum(1 for r in rows if any(r["seo"].values()))
    excluded = plan_excluded(rows)
    if args.json:
        print(json.dumps({"form": "seo-geo-plan", "files": [Path(f).name for f in files],
                          "summary": {"screens": len(rows), "index": len(target), "noindex": len(off), "unset": len(unset), "defined": defined,
                                      "fail": fails, "warn": warns},
                          "exclude": excluded,
                          "screens": [{"screen": r["sid"], "title_screen": r["name"], "index": r["index"], "admin": r["admin"], "seo": r["seo"],
                                       "issues": [{"result": res, "text": text} for res, text in r["issues"]]} for r in rows]},
                         ensure_ascii=False, indent=2))
        return 1 if fails else 0
    print("[SEO · GEO 설계 점검] 화면설계서 입력 %d개 · 화면 %d장" % (len(files), len(rows)))
    print("  색인   대상 %d · 제외 %d(관리자 화면 %d 포함) · 미정 %d" % (len(target), len(off), sum(1 for r in off if r["admin"]), len(unset)))
    for r in rows:
        seo = r["seo"]
        if r["index"] == "대상":
            body = "제목 %s · 설명 %s · 큰 제목 %s · 답 문장 자리 %s · 대표 질의 %s · 구조화 데이터 %s" % (
                "%d자" % len(seo["title"]) if seo["title"] else "-", "%d자" % len(seo["desc"]) if seo["desc"] else "-",
                "「%s」" % seo["h1"] if seo["h1"] else "-", seo["answer"] or "-", seo["query"] or "-", seo["schema"] or "-")
        elif r["index"] == "제외":
            body = "색인 제외" + (" · 관리자 화면" if r["admin"] and not seo["index"] else "") + (" · " + seo["note"] if seo["note"] else "")
        else:
            body = "색인 여부 미정"
        print("  %s %s — %s" % (r["sid"], r["name"], body))
        for res, text in r["issues"]:
            print("      [%s] %s" % (res, text))
    print("  판정   실패 %d · 주의 %d" % (fails, warns))
    if not defined:
        print("  [참고] 「검색 · AI 노출」 정의 0건 — SEO · GEO 적용 대상 프로젝트면 화면마다 seo 칸 작성 필요 · 대상 제외 프로젝트면 이 점검 생략")
    if excluded:
        print('  [참고] 색인 제외 화면 %d장 — G-4 점검에 그대로 반영: check --frd … (같은 값: --exclude "%s")' % (len(excluded), ",".join(excluded)))
    print("  결과: %s" % ("미통과 — 실패 %d건 · 화면설계서 입력 보완 뒤 재점검" % fails if fails else
                         "통과 — 실패 0건" + (" · 주의 %d건" % warns if warns else "")))
    return 1 if fails else 0


def main():
    for st in (sys.stdout, sys.stderr):
        try:
            st.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description="SEO · GEO 점검 도구 — 설계 점검(plan) · 디자인 단계 구조 점검 · 퍼블리싱 화면 측정(seo-geo.json) · 리포트 원고(md) · 외부 스킬 준비 점검")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("check", help="퍼블리싱 폴더 측정 → seo-geo.json (실패 판정 1건 이상이면 exit 1)")
    p.add_argument("--ws", required=True, help="퍼블리싱 폴더(읽기 전용)")
    p.add_argument("--out", required=True, help="결과 폴더 — seo-geo.json 저장 위치(퍼블리싱 폴더 밖)")
    p.add_argument("--brand", help="서비스 이름 정본 — 사이트 이름 표기(7-1) 비교 기준")
    p.add_argument("--start", help="시작 화면의 화면ID (기본: publish.json 의 no 1 → index.html → 첫 점검 화면)")
    p.add_argument("--exclude", help="색인 제외 화면 — 화면ID 글롭 패턴, 쉼표 구분(예: \"FO-SB-PW-MY-*,FO-SB-PW-OR-*\")")
    p.add_argument("--frd", nargs="+", help="화면설계서 입력(frd-*.json) — 색인 제외로 정한 화면을 --exclude 에 더하고, 제목 · 설명 · 큰 제목을 화면설계서 정의와 견준다")
    p.add_argument("--stage", choices=("publish", "design"), default="publish",
                   help="publish(기본 · G-4 퍼블리싱 화면 측정) | design(디자인 단계 구조 점검 — 시안 폴더의 구조 · 내용 점검만 · 결과 seo-geo.design.json)")
    p.add_argument("--site-root", dest="site_root", help="robots.txt · sitemap.xml · llms.txt 위치 (기본: 퍼블리싱 폴더)")
    p.add_argument("--prd", help="PRD 원고 폴더나 파일 — 5 구매 의도의 낱말 유무 참고값")
    p.add_argument("--manual", help="사람 확인 결과 파일 (기본: 결과 폴더의 seo-geo.manual.json — 없으면 양식 생성)")
    p.add_argument("--date", help="점검 일자 YYYY-MM-DD (기본 오늘)")
    p.add_argument("--json", action="store_true", help="요약을 JSON 으로 출력")
    p.set_defaults(fn=cmd_check)
    p = sub.add_parser("report", help="seo-geo.json → 리포트 원고(md · build_doc.py 규칙)")
    p.add_argument("--data", required=True, help="측정 원본 seo-geo.json")
    p.add_argument("-o", "--out", required=True, help="원고 md 경로")
    p.add_argument("--project", default="", help="프로젝트명")
    p.add_argument("--code", default="", help="프로젝트 코드")
    p.add_argument("--author", default="", help="작성자")
    p.add_argument("--date", help="작성일자 YYYY-MM-DD (기본 오늘)")
    p.add_argument("--version", default="v0.1", help="버전 (기본 v0.1)")
    p.add_argument("--prev", help="앞 판 리포트 원고(md) — 그 개정 이력 행을 이어 받는다 (기본: -o 경로에 이미 있는 원고)")
    p.add_argument("--change", help="이번 판의 개정 내용 (기본: 처음이면 「SEO · GEO 점검 리포트 최초 작성」 · 앞 판이 있으면 「재점검 결과 반영」)")
    p.set_defaults(fn=cmd_report)
    p = sub.add_parser("plan", help="설계 단계 점검 — 화면설계서 입력의 「검색 · AI 노출」 정의(색인 대상 화면의 제목 · 설명 · 큰 제목이 비면 exit 1)")
    p.add_argument("--frd", nargs="+", required=True, help="화면설계서 입력(frd-*.json) — 채널 · 디바이스별 파일 전부")
    p.add_argument("--json", action="store_true", help="결과를 JSON 으로 출력")
    p.set_defaults(fn=cmd_plan)
    p = sub.add_parser("skills", help="외부 SEO · GEO 스킬(선택 설치) 준비 점검 — 네트워크 미사용")
    p.add_argument("--json", action="store_true", help="결과를 JSON 으로 출력")
    p.set_defaults(fn=cmd_skills)
    args = ap.parse_args()
    sys.exit(args.fn(args))


if __name__ == "__main__":
    main()
