#!/usr/bin/env python3
"""seo-geo 점검 스크립트 — 퍼블리싱 폴더 · 운영 사이트의 SEO · GEO 12항목 자동 점검 (표준 라이브러리만)

사용
  python seo_geo_check.py --dir <퍼블리싱 폴더> [--base https://도메인] --out <결과 폴더>
  python seo_geo_check.py --url https://도메인/ [--max-pages 30] --out <결과 폴더>
  선택: --brand brand.json   브랜드 사실(회사명 · 대표번호 · 주소 · 공식 채널)과 대조
        --notes notes.json   진단 에이전트 결과(수동 항목 5 · 9 · 10 등)를 점검표에 합침
        --staging            스테이징 기준 — noindex · 전체 차단을 오류 대신 「오픈 때 제거」로 표시
        --name 파일이름.html  --client 고객 --project 사업 --author 작성자 --version v0.1
        --colors "P,S,D"     컬러 3종(HEX 또는 default) — 하우스 스타일 §2b 토큰에 반영
결과
  <out>/seo-geo-check.json  항목 · 페이지별 발견 사항
  <out>/<name>              점검표 HTML(하우스 스타일 문서형 · ~/.claude/house-style/house-style.css 인라인)
종료 코드  0 = 오류 0건 · 1 = 오류 있음 · 2 = 실행 실패
"""

from __future__ import annotations

import argparse
import datetime as dt
import fnmatch
import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

ITEMS = {
    1: "크롤링 · 색인", 2: "속도 · 모바일", 3: "내부 링크", 4: "FAQ · 구조화 데이터",
    5: "구매 의도", 6: "답 먼저 페이지 구조", 7: "브랜드 정보 일관성", 8: "콘텐츠 갱신",
    9: "링크 · 언급", 10: "리뷰", 11: "AI 답변 노출", 12: "측정",
}
OWNER = {1: "seo-tech-auditor", 2: "seo-tech-auditor", 3: "seo-tech-auditor", 4: "seo-tech-auditor",
         5: "geo-content-auditor", 6: "geo-content-auditor", 7: "geo-content-auditor", 8: "geo-content-auditor",
         9: "seo-offsite-planner", 10: "seo-offsite-planner", 11: "geo-content-auditor", 12: "seo-offsite-planner"}
MANUAL_ONLY = {5, 9}          # 마크업으로 판정할 근거가 없는 항목 — 에이전트 결과(--notes)로 채움
SEV_ORDER = {"오류": 0, "주의": 1, "정보": 2}
UA = "seo-geo-check/1.0 (site audit; +https://github.com/dnygkim)"

# AI 답변 · 검색 로봇 — 용도별 (2026-12 기준 · 적용 전 각 사 문서 확인)
AI_BOTS = [
    ("Googlebot", "검색", "구글 검색 · AI 개요의 수집"),
    ("Yeti", "검색", "네이버 검색 · AI 브리핑의 수집"),
    ("Daumoa", "검색", "다음 검색 수집"),
    ("Bingbot", "검색", "빙 · Copilot · ChatGPT 검색이 쓰는 색인"),
    ("OAI-SearchBot", "AI 검색", "ChatGPT 검색 노출"),
    ("ChatGPT-User", "AI 사용자 요청", "ChatGPT가 사용자 요청으로 여는 페이지"),
    ("PerplexityBot", "AI 검색", "Perplexity 노출"),
    ("Perplexity-User", "AI 사용자 요청", "Perplexity 사용자 요청"),
    ("Claude-SearchBot", "AI 검색", "Claude 검색 노출"),
    ("Claude-User", "AI 사용자 요청", "Claude 사용자 요청"),
    ("GPTBot", "AI 학습", "OpenAI 모델 학습"),
    ("ClaudeBot", "AI 학습", "Anthropic 모델 학습"),
    ("Google-Extended", "AI 학습", "Gemini 학습 · 근거 활용 제어(검색 노출과 무관)"),
    ("Applebot-Extended", "AI 학습", "Apple 모델 학습"),
    ("CCBot", "AI 학습", "Common Crawl 데이터셋"),
]
GENERIC_ANCHORS = {"더보기", "더 보기", "자세히", "자세히 보기", "여기", "바로가기", "click here", "here", "more", "read more", "link"}
REQUIRED = {
    "Organization": ["name", "url"], "Corporation": ["name", "url"], "WebSite": ["name", "url"],
    "BreadcrumbList": ["itemListElement"], "FAQPage": ["mainEntity"],
    "Article": ["headline", "datePublished"], "NewsArticle": ["headline", "datePublished"], "BlogPosting": ["headline", "datePublished"],
    "Product": ["name"], "LocalBusiness": ["name", "address"], "FinancialService": ["name", "address"],
    "Event": ["name", "startDate"], "JobPosting": ["title", "datePosted", "hiringOrganization"],
}
RECOMMENDED = {"Organization": ["logo", "sameAs"], "Corporation": ["logo", "sameAs"],
               "Article": ["dateModified", "author"], "NewsArticle": ["dateModified", "author"], "BlogPosting": ["dateModified", "author"]}
PHONE_RE = re.compile(r"(?<!\d)(0\d{1,2}[-.\s)]?\d{3,4}[-.\s]?\d{4}|1[5-9]\d{2}[-.\s]?\d{4})(?!\d)")


# ───────────────────────────────────────────────────────────── 파싱

class Page(HTMLParser):
    """한 페이지에서 점검에 쓰는 요소만 모은다 (줄 번호 포함)"""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lang = None
        self.title = None
        self._in = {"title": False, "script": False, "style": False, "noscript": False}
        self._script_attrs = {}
        self._buf = []
        self.metas = []            # (name/property 소문자, content, line)
        self.links = []            # (rel, href, hreflang, line)
        self.heads = []            # (level, text, line)
        self._h = None
        self.imgs = []             # dict
        self.anchors = []          # dict(href, rel, text, line)
        self._a = None
        self.scripts = []          # dict(src, type, defer, async, in_head, line)
        self.jsonld = []           # (text, line)
        self.times = []            # datetime 값
        self.paras = []            # (text, line, after_h1)
        self._p = None
        self.text = []             # 스크립트 밖 본문 글자
        self.in_head = False
        self.seen_h1 = False
        self.breadcrumb_nav = False
        self.itemtypes = []

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        line = self.getpos()[0]
        if tag == "html":
            self.lang = a.get("lang")
        elif tag == "head":
            self.in_head = True
        elif tag == "body":
            self.in_head = False
        elif tag == "title":
            self._in["title"] = True
            self._buf = []
        elif tag == "meta":
            key = (a.get("name") or a.get("property") or a.get("http-equiv") or "").lower()
            if key:
                self.metas.append((key, a.get("content", ""), line))
        elif tag == "link":
            self.links.append((a.get("rel", "").lower(), a.get("href", ""), a.get("hreflang", ""), line))
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._h = (int(tag[1]), [], line)
            if tag == "h1":
                self.seen_h1 = True
        elif tag == "img":
            self.imgs.append({"src": a.get("src", ""), "alt": a.get("alt"), "width": a.get("width"), "height": a.get("height"),
                              "loading": a.get("loading", ""), "line": line})
        elif tag == "a":
            self._a = {"href": a.get("href"), "rel": a.get("rel", "").lower(), "text": [], "line": line,
                       "aria": a.get("aria-label", "")}
        elif tag == "script":
            self._in["script"] = True
            self._script_attrs = {"src": a.get("src", ""), "type": a.get("type", "").lower(), "defer": "defer" in a,
                                  "async": "async" in a, "in_head": self.in_head, "line": line}
            self._buf = []
        elif tag in ("style", "noscript"):
            self._in[tag] = True
        elif tag == "time" and a.get("datetime"):
            self.times.append(a.get("datetime"))
        elif tag == "p":
            self._p = ([], line, self.seen_h1)
        elif tag == "nav":
            lab = (a.get("aria-label", "") + " " + a.get("class", "")).lower()
            if "breadcrumb" in lab or "이동 경로" in lab or "현재 위치" in lab:
                self.breadcrumb_nav = True
        if a.get("itemtype"):
            self.itemtypes.append(a.get("itemtype"))

    def handle_endtag(self, tag):
        if tag == "title" and self._in["title"]:
            self._in["title"] = False
            self.title = " ".join("".join(self._buf).split())
        elif tag == "head":
            self.in_head = False
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6") and self._h:
            lv, buf, line = self._h
            self.heads.append((lv, " ".join("".join(buf).split()), line))
            self._h = None
        elif tag == "a" and self._a is not None:
            self._a["text"] = " ".join("".join(self._a["text"]).split())
            self.anchors.append(self._a)
            self._a = None
        elif tag == "script" and self._in["script"]:
            self._in["script"] = False
            s = dict(self._script_attrs)
            if s.get("type") == "application/ld+json":
                self.jsonld.append(("".join(self._buf), s["line"]))
            else:
                self.scripts.append(s)
        elif tag in ("style", "noscript"):
            self._in[tag] = False
        elif tag == "p" and self._p is not None:
            buf, line, after = self._p
            t = " ".join("".join(buf).split())
            if t:
                self.paras.append((t, line, after))
            self._p = None

    def handle_data(self, data):
        if self._in["title"] or self._in["script"]:
            self._buf.append(data)
            return
        if self._in["style"]:
            return
        if self._h:
            self._h[1].append(data)
        if self._a is not None:
            self._a["text"].append(data)
        if self._p is not None:
            self._p[0].append(data)
        if not self.in_head and not self._in["noscript"]:
            self.text.append(data)

    def meta(self, key):
        for k, v, _ in self.metas:
            if k == key:
                return v
        return None


def read_text(path: Path) -> str:
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "cp949", "euc-kr"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", "replace")


def fetch(url, timeout=15):
    """(상태, 최종 URL, 본문 문자열, 헤더) — 실패하면 (0, url, '', {})"""
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "identity"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read()
            ctype = r.headers.get("Content-Type", "")
            m = re.search(r"charset=([\w-]+)", ctype)
            enc = m.group(1) if m else "utf-8"
            try:
                text = body.decode(enc, "replace")
            except LookupError:
                text = body.decode("utf-8", "replace")
            return r.status, r.geturl(), text, dict(r.headers)
    except urllib.error.HTTPError as e:
        return e.code, url, "", {}
    except Exception:
        return 0, url, "", {}


# ───────────────────────────────────────────────────────────── robots.txt

def parse_robots(text):
    """{에이전트 소문자: [(allow?, 경로)]} · Sitemap 줄 목록"""
    groups, sitemaps, cur, last_ua = {}, [], [], False
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        k, v = [x.strip() for x in line.split(":", 1)]
        k = k.lower()
        if k == "user-agent":
            if not last_ua:
                cur = []
            cur.append(v.lower())
            groups.setdefault(v.lower(), [])
            last_ua = True
        elif k in ("allow", "disallow"):
            last_ua = False
            for ua in cur:
                groups.setdefault(ua, []).append((k == "allow", v))
        elif k == "sitemap":
            sitemaps.append(v)
            last_ua = False
        else:
            last_ua = False
    return groups, sitemaps


def robots_allows(groups, agent, path="/"):
    rules = groups.get(agent.lower())
    if rules is None:
        rules = groups.get("*", [])
    best, allow = -1, True
    for is_allow, p in rules:
        if p == "":
            if not is_allow and best < 0:
                allow = True
            continue
        pat = re.escape(p).replace(r"\*", ".*")
        if pat.endswith(r"\$"):
            pat = pat[:-2] + "$"
        if re.match(pat, path) and len(p) > best:
            best, allow = len(p), is_allow
    return allow


# ───────────────────────────────────────────────────────────── 점검

class Checker:
    def __init__(self, args):
        self.args = args
        self.findings = []
        self.pages = []           # dict(id, url, file, parser, size, status, raw)
        self.site = {"robots": None, "sitemap": None, "llms": None, "ai_bots": [], "mode": "", "target": ""}
        self.brand = json.loads(Path(args.brand).read_text(encoding="utf-8-sig")) if args.brand else None

    def add(self, item, sev, msg, page="(사이트)", line=None, fix="", code=""):
        if self.args.staging and code in ("noindex", "disallow-all"):
            sev = "정보"
            msg += " — 스테이징 기준 정상, 오픈 때 제거 대상"
        self.findings.append({"item": item, "sev": sev, "code": code, "page": page, "line": line, "msg": msg, "fix": fix})

    # ── 대상 모으기
    def load_dir(self, root: Path):
        self.site["mode"], self.site["target"] = "dir", str(root)
        ex = [x.strip() for x in (self.args.exclude or "").split(",") if x.strip()]
        for f in sorted(root.rglob("*.html")):
            rel = f.relative_to(root).as_posix()
            if any(fnmatch.fnmatch(f.name, e) or fnmatch.fnmatch(rel, e) for e in ex):
                continue
            raw = read_text(f)
            p = Page()
            p.feed(raw)
            url = urllib.parse.urljoin(self.args.base.rstrip("/") + "/", rel) if self.args.base else None
            self.pages.append({"id": rel, "url": url, "file": f, "p": p, "size": f.stat().st_size, "status": 200, "raw": raw})
        for name in ("robots.txt", "sitemap.xml", "llms.txt"):
            f = root / name
            self.site[name.split(".")[0]] = read_text(f) if f.is_file() else None

    def load_url(self, start):
        self.site["mode"], self.site["target"] = "url", start
        u = urllib.parse.urlsplit(start)
        origin = "%s://%s" % (u.scheme, u.netloc)
        st, _, rtxt, _ = fetch(origin + "/robots.txt")
        self.site["robots"] = rtxt if st == 200 else None
        groups, smaps = parse_robots(self.site["robots"] or "")
        st, _, stxt, _ = fetch(smaps[0] if smaps else origin + "/sitemap.xml")
        self.site["sitemap"] = stxt if st == 200 and ("<urlset" in stxt or "<sitemapindex" in stxt) else None
        st, _, ltxt, _ = fetch(origin + "/llms.txt")
        self.site["llms"] = ltxt if st == 200 and ltxt.strip() and "<html" not in ltxt[:200].lower() else None
        queue, seen, skipped = [start], set(), []
        while queue and len(self.pages) < self.args.max_pages:
            url = queue.pop(0).split("#", 1)[0]
            if url in seen:
                continue
            seen.add(url)
            path = urllib.parse.urlsplit(url).path or "/"
            if not robots_allows(groups, "seo-geo-check", path):
                skipped.append(url)
                continue
            st, final, body, hdr = fetch(url)
            time.sleep(self.args.delay)
            ctype = (hdr.get("Content-Type") or hdr.get("content-type") or "")
            if st and "html" not in ctype.lower() and body and "<html" not in body[:500].lower():
                continue
            p = Page()
            p.feed(body or "")
            self.pages.append({"id": urllib.parse.urlsplit(final).path or "/", "url": final, "file": None, "p": p,
                               "size": len(body.encode("utf-8")), "status": st, "raw": body, "redirected": final != url})
            for a in p.anchors:
                href = (a["href"] or "").strip()
                if not href or href.startswith(("#", "mailto:", "tel:", "javascript:")):
                    continue
                nxt = urllib.parse.urljoin(final, href).split("#", 1)[0]
                if urllib.parse.urlsplit(nxt).netloc == u.netloc and nxt not in seen and not re.search(r"\.(pdf|jpe?g|png|gif|zip|hwp|xlsx?|docx?)$", nxt, re.I):
                    queue.append(nxt)
        if skipped:
            self.add(1, "정보", "robots.txt 규칙으로 점검에서 건너뛴 주소 %d개" % len(skipped), fix="필요하면 담당자 확인 뒤 범위 조정", code="crawl-skipped")

    # ── 사이트 단위
    def site_checks(self):
        robots = self.site["robots"]
        groups, smaps = parse_robots(robots or "")
        if robots is None:
            self.add(1, "주의", "robots.txt 누락", fix="사이트 루트에 robots.txt 추가 — Sitemap 줄 포함", code="robots-missing")
        else:
            if not robots_allows(groups, "Googlebot") and not robots_allows(groups, "Yeti"):
                self.add(1, "오류", "전체 수집 차단(Disallow: /)", fix="오픈 전 차단 해제 · 비공개 경로만 Disallow", code="disallow-all")
            if not smaps:
                self.add(1, "주의", "robots.txt에 Sitemap 줄 누락", fix="Sitemap: https://도메인/sitemap.xml 한 줄 추가", code="robots-no-sitemap")
        # AI · 검색 로봇 접근 표
        rows = []
        for name, kind, use in AI_BOTS:
            ok = robots_allows(groups, name) if robots is not None else True
            rows.append({"bot": name, "kind": kind, "use": use, "allowed": ok})
            if not ok and kind in ("검색", "AI 검색", "AI 사용자 요청"):
                self.add(11 if kind != "검색" else 1, "주의", "%s 차단(%s)" % (name, use),
                         fix="노출이 목표면 허용 — 학습 거부는 학습 로봇(GPTBot · ClaudeBot · Google-Extended)만 따로 차단", code="bot-blocked")
        self.site["ai_bots"] = rows
        # 사이트맵
        sm = self.site["sitemap"]
        if sm is None:
            self.add(1, "주의", "sitemap.xml 누락", fix="전체 공개 페이지를 담은 sitemap.xml 생성 · 서치어드바이저 · 서치 콘솔 제출", code="sitemap-missing")
        else:
            locs = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", sm)
            if "<lastmod>" not in sm:
                self.add(8, "정보", "sitemap lastmod 누락", fix="페이지 갱신일을 lastmod로 기록", code="sitemap-lastmod")
            if self.site["mode"] == "dir":
                names = {urllib.parse.urlsplit(x).path.rsplit("/", 1)[-1] for x in locs}
                miss = [pg["id"] for pg in self.pages if Path(pg["id"]).name not in names and not self._noindex(pg)]
            else:
                norm = {x.rstrip("/") for x in locs}
                miss = [pg["id"] for pg in self.pages if (pg["url"] or "").rstrip("/") not in norm and not self._noindex(pg)]
            if miss:
                self.add(1, "주의", "사이트맵에 빠진 페이지 %d개: %s" % (len(miss), ", ".join(miss[:6]) + (" 외" if len(miss) > 6 else "")),
                         fix="공개 페이지 전부를 sitemap.xml에 추가", code="sitemap-coverage")
        if self.site["llms"] is None:
            self.add(11, "정보", "llms.txt 미제공(선택 사항)", fix="효과 근거가 약한 선택 항목 — 대표 페이지 안내가 필요할 때만 추가", code="llms-missing")
        # 구조화 데이터 · 측정 · 브랜드 — 사이트 전체로 본다
        types_all = {t for pg in self.pages for t in pg.get("types", [])}
        if not ({"Organization", "Corporation"} & types_all):
            self.add(4, "주의", "Organization 구조화 데이터 누락(사이트 전체)", fix="메인에 Organization(name · url · logo · sameAs) 추가", code="org-missing")
        if "WebSite" not in types_all:
            self.add(4, "정보", "WebSite 구조화 데이터 누락", fix="메인에 WebSite(name · url) 추가", code="website-missing")
        metas = {k for pg in self.pages for k, _, _ in pg["p"].metas}
        missing_v = [label for key, label in (("naver-site-verification", "네이버"), ("google-site-verification", "구글")) if key not in metas]
        if missing_v:
            self.add(12, "정보", "사이트 소유 확인 메타 미설정: %s" % " · ".join(missing_v),
                     fix="등록 때 메타 또는 확인 파일 중 하나로 소유 확인 — 파일 방식이면 생략", code="verify-meta")
        raws = " ".join(pg["raw"] for pg in self.pages)
        tags = []
        if re.search(r"googletagmanager\.com/(gtag/js|gtm\.js)|gtag\(\s*['\"]config['\"]", raws):
            tags.append("GA4 · GTM")
        if "wcs.naver.net" in raws or "wcslog" in raws:
            tags.append("네이버 애널리틱스")
        self.site["analytics"] = tags
        if not tags:
            self.add(12, "정보", "분석 태그 미설치(GA4 · 네이버 애널리틱스)", fix="오픈 전 설치 · 핵심 이벤트(문의 · 신청 · 다운로드) 정의", code="analytics-missing")
        self.brand_checks()

    def _noindex(self, pg):
        return "noindex" in (pg["p"].meta("robots") or "").lower()

    # ── 페이지 단위
    def page_checks(self):
        titles, descs = {}, {}
        inbound = {pg["id"]: 0 for pg in self.pages}
        ids_by_name = {Path(pg["id"]).name: pg["id"] for pg in self.pages}
        home = self.args.home or next((pg["id"] for pg in self.pages if Path(pg["id"]).name.lower() == "index.html"), self.pages[0]["id"])
        self.site["home"] = home
        for pg in self.pages:
            p, pid = pg["p"], pg["id"]
            # 1 크롤링 · 색인
            if pg.get("status") and pg["status"] != 200:
                self.add(1, "오류", "응답 코드 %s" % pg["status"], pid, fix="정상(200) 응답 · 옮긴 페이지는 301", code="status")
            if self._noindex(pg):
                self.add(1, "오류", "검색 제외(noindex) 설정", pid, fix="공개 페이지는 noindex 제거", code="noindex")
            cans = [h for rel, h, _, _ in p.links if "canonical" in rel.split()]
            if not cans:
                self.add(1, "주의", "canonical 누락", pid, fix="자기 주소를 가리키는 절대 URL canonical 추가", code="canonical-missing")
            elif len(cans) > 1:
                self.add(1, "오류", "canonical 2개 이상", pid, fix="canonical 하나로 정리", code="canonical-multi")
            elif not re.match(r"https?://", cans[0]):
                self.add(1, "주의", "canonical 상대 경로(%s)" % cans[0], pid, fix="https:// 로 시작하는 절대 URL", code="canonical-relative")
            hl = [(h, hl) for rel, h, hl, _ in p.links if "alternate" in rel.split() and hl]
            if hl and not any(x == "x-default" for _, x in hl):
                self.add(1, "정보", "hreflang x-default 누락", pid, fix="언어 선택 페이지 또는 기본 언어에 x-default", code="hreflang")
            if not p.lang:
                self.add(1, "주의", "html lang 누락", pid, fix='<html lang="ko">', code="lang-missing")
            # 2 속도 · 모바일
            if not p.meta("viewport"):
                self.add(2, "오류", "viewport 누락", pid, fix='<meta name="viewport" content="width=device-width, initial-scale=1">', code="viewport")
            nodim = [i for i in p.imgs if not (i["width"] and i["height"])]
            if nodim:
                self.add(2, "주의", "이미지 크기 속성(width · height) 누락 %d개" % len(nodim), pid, nodim[0]["line"],
                         fix="width · height 지정 — 화면 이동(CLS) 방지", code="img-dim")
            lazy = [i for i in p.imgs[2:] if i["loading"] != "lazy"]
            if len(lazy) >= 3:
                self.add(2, "정보", "지연 로딩 미적용 이미지 %d개(첫 화면 아래)" % len(lazy), pid, lazy[0]["line"], fix='loading="lazy"', code="img-lazy")
            if pg["file"]:
                big = []
                for i in p.imgs:
                    src = i["src"].split("?", 1)[0]
                    if src and not re.match(r"(https?:)?//|data:", src):
                        f = (pg["file"].parent / urllib.parse.unquote(src)).resolve()
                        if f.is_file() and f.stat().st_size > 300 * 1024:
                            big.append("%s(%dKB)" % (Path(src).name, f.stat().st_size // 1024))
                if big:
                    self.add(2, "주의", "큰 이미지(300KB 초과) %d개: %s" % (len(big), ", ".join(big[:4])), pid,
                             fix="WebP · AVIF 변환 · 표시 크기에 맞춘 해상도", code="img-heavy")
            if pg["size"] > 200 * 1024:
                self.add(2, "주의", "HTML 용량 %dKB(200KB 초과)" % (pg["size"] // 1024), pid, fix="인라인 SVG · 데이터 분리", code="html-heavy")
            block = [s for s in p.scripts if s["in_head"] and s["src"] and not (s["defer"] or s["async"]) and s["type"] != "module"]
            if block:
                self.add(2, "주의", "head 안 동기 스크립트 %d개(defer · async 미지정)" % len(block), pid, block[0]["line"],
                         fix="defer 지정 또는 body 끝으로", code="render-block")
            # 3 내부 링크
            dead, broken, nof, generic = [], [], [], []
            for a in p.anchors:
                href = (a["href"] or "").strip()
                if href in ("", "#") or href.lower().startswith("javascript:"):
                    dead.append(a)
                    continue
                if (a["text"] or "").strip().lower() in GENERIC_ANCHORS and not a.get("aria"):
                    generic.append(a)
                tgt = self._internal_target(pg, href, ids_by_name)
                if tgt is None:
                    continue
                if "nofollow" in a["rel"].split():
                    nof.append(a)
                if tgt == "__broken__":
                    broken.append(a)
                elif tgt != pid:
                    inbound[tgt] = inbound.get(tgt, 0) + 1
            if broken:
                self.add(3, "오류", "끊긴 내부 링크 %d개: %s" % (len(broken), ", ".join(sorted({x["href"] for x in broken})[:5])), pid, broken[0]["line"],
                         fix="대상 페이지 제작 또는 링크 수정(퍼블리싱이 끝나지 않은 화면이면 완료 뒤 재점검)", code="link-broken")
            if dead:
                self.add(3, "주의", "빈 링크(# · javascript:) %d개" % len(dead), pid, dead[0]["line"], fix="실제 주소 또는 button 요소로", code="link-dead")
            if nof:
                self.add(3, "주의", "내부 링크 nofollow %d개" % len(nof), pid, nof[0]["line"], fix="내부 링크에서 nofollow 제거", code="link-nofollow")
            if generic:
                self.add(3, "정보", "뜻이 드러나지 않는 링크 문구 %d개(%s)" % (len(generic), generic[0]["text"]), pid, generic[0]["line"],
                         fix="도착 페이지를 말하는 문구(예: 「대출 금리 비교 보기」)", code="link-generic")
            # 4 구조화 데이터
            types = []
            for txt, line in p.jsonld:
                try:
                    data = json.loads(txt)
                except Exception as e:
                    self.add(4, "오류", "JSON-LD 해석 오류(%s)" % str(e)[:60], pid, line, fix="JSON 문법 수정 · 리치 결과 테스트로 확인", code="jsonld-parse")
                    continue
                for node in walk_nodes(data):
                    t = node.get("@type")
                    for tt in (t if isinstance(t, list) else [t]):
                        if not isinstance(tt, str):
                            continue
                        types.append(tt)
                        miss = [k for k in REQUIRED.get(tt, []) if not node.get(k)]
                        if miss:
                            self.add(4, "주의", "%s 필수 속성 누락: %s" % (tt, ", ".join(miss)), pid, line, fix="references/structured-data.md 견본 참고", code="jsonld-required")
                        rec = [k for k in RECOMMENDED.get(tt, []) if not node.get(k)]
                        if rec:
                            self.add(4 if tt in ("Organization", "Corporation") else 8, "정보", "%s 권장 속성 누락: %s" % (tt, ", ".join(rec)), pid, line,
                                     fix="Organization은 logo · sameAs, 글은 dateModified · author", code="jsonld-recommended")
                        if tt == "FAQPage":
                            body = " ".join("".join(p.text).split())
                            qs = [" ".join(str(q.get("name", "")).split()) for q in as_list(node.get("mainEntity")) if isinstance(q, dict)]
                            hidden = [q for q in qs if q and q[:20] not in body]
                            if hidden:
                                self.add(4, "주의", "FAQ 구조화 데이터 질문 %d개가 화면 본문에 미표시" % len(hidden), pid, line,
                                         fix="화면에 보이는 질문 · 답만 구조화 데이터로", code="faq-hidden")
                        if node.get("aggregateRating") or node.get("review"):
                            if tt in ("Organization", "Corporation", "LocalBusiness", "FinancialService", "WebSite"):
                                self.add(10, "주의", "자기 회사에 대한 별점 구조화 데이터(%s)" % tt, pid, line,
                                         fix="자사 · 자기 서비스 자체 별점은 리치 결과 대상 외 — 삭제 또는 실제 고객 리뷰가 보이는 상품 페이지로", code="review-self")
                            else:
                                self.add(10, "정보", "리뷰 · 별점 구조화 데이터(%s)" % tt, pid, line,
                                         fix="화면에 실제 고객 리뷰가 보이는지 확인", code="review-markup")
            pg["types"] = sorted(set(types))
            if not types and not p.itemtypes:
                self.add(4, "정보", "구조화 데이터 미적용 페이지", pid, fix="페이지 성격에 맞는 유형(BreadcrumbList · Article · Product · FAQPage 등)", code="jsonld-none")
            if pid != home and "BreadcrumbList" not in types and not p.breadcrumb_nav:
                self.add(3, "정보", "이동 경로(breadcrumb) 표시 · 구조화 데이터 누락", pid, fix="2단계 이하 페이지에 이동 경로 + BreadcrumbList", code="breadcrumb")
            og_miss = [k for k in ("og:title", "og:description", "og:image") if not p.meta(k)]
            if og_miss:
                self.add(4, "주의", "공유 미리보기 OG 태그 누락: %s" % ", ".join(og_miss), pid, fix="카카오톡 · 네이버 공유 미리보기용 og:title · og:description · og:image(1200×630)", code="og-missing")
            elif not re.match(r"https?://", p.meta("og:image") or ""):
                self.add(4, "주의", "og:image 상대 경로", pid, fix="절대 URL", code="og-relative")
            # 6 답 먼저 구조(제목 · 설명 · 제목 단계 · 첫 문단)
            t = p.title or ""
            if not t:
                self.add(6, "오류", "title 누락", pid, fix="페이지 핵심을 앞에 둔 제목(30자 안팎)", code="title-missing")
            else:
                titles.setdefault(t, []).append(pid)
                if len(t) > 40 or len(t) < 8:
                    self.add(6, "주의", "title %d자(권장 8~40자)" % len(t), pid, fix="검색 결과에서 잘리지 않게 — 핵심어를 앞 20자 안에", code="title-length")
            d = p.meta("description")
            if not d:
                self.add(6, "주의", "meta description 누락", pid, fix="첫 두 줄 요약을 50~120자로", code="desc-missing")
            else:
                descs.setdefault(d.strip(), []).append(pid)
                if len(d) > 160 or len(d) < 40:
                    self.add(6, "정보", "meta description %d자(권장 50~120자)" % len(d), pid, code="desc-length", fix="앞 80자 안에 답 한 문장 + 근거")
            h1 = [h for h in p.heads if h[0] == 1]
            if not h1:
                self.add(6, "오류", "h1 누락", pid, fix="페이지 주제 한 줄을 h1로", code="h1-missing")
            elif len(h1) > 1:
                self.add(6, "주의", "h1 %d개" % len(h1), pid, h1[1][2], fix="h1 하나 · 나머지는 h2 이하", code="h1-multi")
            prev = 0
            for lv, txt, line in p.heads:
                if prev and lv > prev + 1:
                    self.add(6, "정보", "제목 단계 누락(h%d 다음 h%d)" % (prev, lv), pid, line, fix="단계를 차례로", code="heading-skip")
                    break
                prev = lv
            after = [x for x in p.paras if x[2]]
            if not after:
                self.add(6, "정보", "h1 뒤 요약 문단 미확인", pid, fix="첫 두 줄에 질문에 대한 답(사람 확인)", code="answer-first")
            elif len(after[0][0]) > 300:
                self.add(6, "정보", "첫 문단 %d자 — 핵심 답을 앞으로" % len(after[0][0]), pid, after[0][1], fix="첫 문장에 결론 · 수치", code="answer-first")
            # 8 콘텐츠 갱신
            dates = [p.meta("article:modified_time") or ""] + re.findall(r'"dateModified"\s*:\s*"([^"]+)"', pg["raw"])
            dates = [x for x in dates if x]
            articleish = any(t in ("Article", "NewsArticle", "BlogPosting") for t in types)
            if articleish and not re.search(r'"dateModified"', pg["raw"]):
                self.add(8, "주의", "글 페이지 dateModified 누락", pid, fix="구조화 데이터 dateModified · 화면 갱신일 표시", code="date-missing")
            for x in dates:
                m = re.match(r"(\d{4})-(\d{2})-(\d{2})", x)
                if m:
                    try:
                        age = (dt.date.today() - dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))).days
                    except ValueError:
                        continue
                    if age > 365:
                        self.add(8, "주의", "갱신일 %s — 12개월 경과" % x[:10], pid, fix="내용 확인 뒤 갱신 · 갱신일 표기", code="date-stale")
                        break
            # 11 AI 답변 노출 — 스크립트 없이 읽히는 본문
            body = " ".join("".join(p.text).split())
            pg["text_len"] = len(body)
            if len(body) < 200:
                self.add(11, "주의", "스크립트 없이 읽히는 본문 %d자" % len(body), pid,
                         fix="핵심 문장을 HTML에 직접 — AI 로봇 다수의 스크립트 미실행 대비", code="js-only")
        for t, ps in titles.items():
            if len(ps) > 1:
                self.add(6, "주의", "title 중복 %d개 페이지(%s)" % (len(ps), t[:30]), ", ".join(ps[:4]), fix="페이지마다 다른 제목", code="title-dup")
        for d, ps in descs.items():
            if len(ps) > 1:
                self.add(6, "정보", "meta description 중복 %d개 페이지" % len(ps), ", ".join(ps[:4]), fix="페이지마다 다른 요약", code="desc-dup")
        if len(self.pages) > 1:
            for pid, n in inbound.items():
                if n == 0 and pid != home and not self._noindex(next(x for x in self.pages if x["id"] == pid)):
                    self.add(3, "주의", "들어오는 내부 링크 0개(고아 페이지)", pid, fix="메뉴 · 관련 링크 · 이동 경로에서 연결", code="orphan")

    def _internal_target(self, pg, href, ids_by_name):
        """내부 링크면 대상 페이지 id, 대상이 없으면 '__broken__', 외부면 None"""
        if re.match(r"(mailto|tel|sms|data):", href, re.I):
            return None
        if self.site["mode"] == "dir":
            if re.match(r"(https?:)?//", href):
                if self.args.base and href.startswith(self.args.base.rstrip("/")):
                    href = href[len(self.args.base.rstrip("/")):].lstrip("/")
                else:
                    return None
            path = urllib.parse.unquote(href.split("#", 1)[0].split("?", 1)[0])
            if not path:
                return None
            if not path.lower().endswith((".html", ".htm", "/")):
                return None
            f = (pg["file"].parent / path).resolve()
            if f.is_dir():
                f = f / "index.html"
            for x in self.pages:
                if x["file"] and x["file"].resolve() == f:
                    return x["id"]
            return "__broken__"
        u = urllib.parse.urljoin(pg["url"], href).split("#", 1)[0]
        if urllib.parse.urlsplit(u).netloc != urllib.parse.urlsplit(pg["url"]).netloc:
            return None
        for x in self.pages:
            if (x["url"] or "").rstrip("/") == u.rstrip("/"):
                return x["id"]
        return None   # 웹 점검은 쪽수 상한 때문에 못 연 페이지가 있어 끊김으로 보지 않음

    # ── 7 브랜드
    def brand_checks(self):
        phones, names = {}, {}
        for pg in self.pages:
            body = " ".join("".join(pg["p"].text).split())
            for m in PHONE_RE.finditer(body):
                key = re.sub(r"\D", "", m.group(0))
                phones.setdefault(key, set()).add(m.group(0).strip())
            for txt, _ in pg["p"].jsonld:
                try:
                    data = json.loads(txt)
                except Exception:
                    continue
                for node in walk_nodes(data):
                    if node.get("@type") in ("Organization", "Corporation", "LocalBusiness", "FinancialService") and node.get("name"):
                        names.setdefault(node["name"], set()).add(pg["id"])
            sn = pg["p"].meta("og:site_name")
            if sn:
                names.setdefault(sn, set()).add(pg["id"])
        fmt = {k: v for k, v in phones.items() if len(v) > 1}
        if fmt:
            k, v = next(iter(fmt.items()))
            self.add(7, "주의", "같은 번호의 표기 %d가지(%s)" % (len(v), " / ".join(sorted(v)[:3])), fix="대표번호 표기 하나로 통일", code="phone-format")
        if len(names) > 1 and not self.brand:
            self.add(7, "정보", "회사 · 사이트 이름 표기 %d가지(%s)" % (len(names), " / ".join(sorted(names)[:4])),
                     fix="브랜드 사실 시트(--brand)로 공식 표기 · 허용 별칭 확정", code="name-variants")
        self.site["brand_seen"] = {"names": sorted(names), "phones": sorted({sorted(v)[0] for v in phones.values()})}
        b = self.brand
        if b:
            official = {b.get("name", "")} | set(b.get("alt_names", []))
            off = [n for n in names if n not in official]
            if off:
                self.add(7, "주의", "브랜드 사실과 다른 회사명 표기: %s" % ", ".join(off[:4]), fix="공식 표기(%s)" % b.get("name", ""), code="brand-name")
            want = {re.sub(r"\D", "", x) for x in b.get("phones", [])}
            extra = [sorted(v)[0] for k, v in phones.items() if want and k not in want and len(k) >= 8]
            if extra:
                self.add(7, "정보", "브랜드 사실에 없는 전화번호 %d개(%s)" % (len(extra), ", ".join(extra[:3])), fix="담당 부서 번호인지 확인", code="brand-phone")
            if b.get("sameAs"):
                found = any(re.search(r'"sameAs"', pg["raw"]) for pg in self.pages)
                if not found:
                    self.add(7, "주의", "공식 채널(sameAs) 연결 누락", fix="Organization sameAs에 공식 채널 주소", code="brand-sameas")

    # ── 합치기
    def merge_notes(self):
        self.notes = {}
        if not self.args.notes:
            return
        data = json.loads(Path(self.args.notes).read_text(encoding="utf-8-sig"))
        for k, v in (data.get("items") or {}).items():
            n = int(k)
            self.notes[n] = v
            for f in v.get("findings", []):
                self.findings.append({"item": n, "sev": f.get("sev", "정보"), "code": "agent", "page": f.get("page", "(사이트)"),
                                      "line": f.get("line"), "msg": f.get("msg", ""), "fix": f.get("fix", "")})
        self.human = data.get("human_tasks", [])
        self.panel = data.get("prompt_panel", [])

    def item_status(self):
        st = {}
        for n in ITEMS:
            fs = [f for f in self.findings if f["item"] == n]
            note = self.notes.get(n, {}) if hasattr(self, "notes") else {}
            if note.get("status"):
                s = note["status"]
            elif any(f["sev"] == "오류" for f in fs):
                s = "미흡"
            elif any(f["sev"] == "주의" for f in fs):
                s = "보완"
            elif n in MANUAL_ONLY:
                s = "수동 확인"
            else:
                s = "양호"
            st[n] = {"status": s, "오류": sum(f["sev"] == "오류" for f in fs), "주의": sum(f["sev"] == "주의" for f in fs),
                     "정보": sum(f["sev"] == "정보" for f in fs), "summary": note.get("summary", ""), "actions": note.get("actions", [])}
        return st


def walk_nodes(data):
    if isinstance(data, list):
        for x in data:
            yield from walk_nodes(x)
    elif isinstance(data, dict):
        yield data
        for k, v in data.items():
            if k.startswith("@") and k != "@graph":
                continue
            if isinstance(v, (dict, list)):
                yield from walk_nodes(v)


def as_list(v):
    return v if isinstance(v, list) else ([v] if v else [])


# ───────────────────────────────────────────────────────────── 점검표 HTML

def colors_block(spec):
    if not spec:
        return ""
    parts = [x.strip() for x in spec.split(",")] + ["default"] * 3
    p, s, d = parts[:3]
    hexok = lambda x: re.fullmatch(r"#[0-9A-Fa-f]{6}", x or "")
    out = []
    if hexok(p):   # --accent · --warn 은 house-style.css 가 --primary · --secondary 를 따라가게 묶어 둠
        out.append("--primary:%s;--on-primary-rgb:255,255,255;" % p)
        out.append("--secondary:%s;" % (s if hexok(s) else p))
    elif hexok(s):
        out.append("--secondary:%s;" % s)
    if hexok(d):
        r, g, b = (int(d[i:i + 2], 16) for i in (1, 3, 5))
        mix = lambda k: "#%02x%02x%02x" % tuple(int(c * (1 - k) + 20 * k) for c in (r, g, b))
        out.append("--paper:%s;--paper-rgb:%d,%d,%d;--paper-2:%s;--line:%s;--line-2:%s;--ink-2:%s;--ink-3:%s;" % (
            d, r, g, b, mix(.04), mix(.14), mix(.24), mix(.72), mix(.55)))
    return ":root{%s}" % "".join(out) if out else ""


def render(ck, st, args, out_json):
    e = lambda x: html.escape(str(x if x is not None else ""))
    css_path = Path.home() / ".claude" / "house-style" / "house-style.css"
    css = css_path.read_text(encoding="utf-8") if css_path.is_file() else (
        "body{font-family:Pretendard,system-ui,sans-serif;margin:0;background:#F1EDE5;color:#14130F}"
        ".doc{max-width:1100px;margin:0 auto;padding:32px}table{border-collapse:collapse;width:100%}"
        "td,th{border-bottom:1px solid #ccc;padding:6px;text-align:left;vertical-align:top}.tag{border:1px solid;padding:0 6px}")
    today = dt.date.today()
    day, ymd = today.isoformat(), today.strftime("%Y%m%d")
    client = args.client or "대상 사이트"
    title = "SEO · GEO 점검표"
    cnt = {k: sum(1 for f in ck.findings if f["sev"] == k) for k in ("오류", "주의", "정보")}
    sc = {k: sum(1 for v in st.values() if v["status"] == k) for k in ("양호", "보완", "미흡", "수동 확인")}
    tag = lambda s: {"미흡": '<span class="tag chk">미흡</span>', "보완": '<span class="tag">보완</span>',
                     "수동 확인": '<span class="tag chk">수동 확인</span>'}.get(s, e(s))
    sev = lambda s: '<span class="tag chk">오류</span>' if s == "오류" else ('<span class="tag">주의</span>' if s == "주의" else "정보")
    worst = [n for n in ITEMS if st[n]["status"] == "미흡"] + [n for n in ITEMS if st[n]["status"] == "보완"]
    lead_items = " · ".join(ITEMS[n] for n in worst[:3]) or "큰 결함 없음 — 수동 항목 확인"
    # 12항목 표
    rows12 = []
    first_fix = {}
    for f in sorted(ck.findings, key=lambda f: (f["item"], SEV_ORDER.get(f["sev"], 3))):
        first_fix.setdefault(f["item"], f)
    for n, name in ITEMS.items():
        s = st[n]
        f = first_fix.get(n)
        auto = ("오류 %d · 주의 %d · 정보 %d" % (s["오류"], s["주의"], s["정보"])) if (s["오류"] + s["주의"] + s["정보"]) else ("수동 항목" if n in MANUAL_ONLY else "자동 점검 통과")
        nxt = s["actions"][0] if s["actions"] else (f["fix"] if f and f["sev"] != "정보" else (f["fix"] if f else "-"))
        rows12.append('<tr><td class="col-n">%d</td><td class="nw"><b>%s</b></td><td class="c nw">%s</td><td>%s%s</td><td>%s</td><td class="nw">%s</td></tr>' % (
            n, e(name), tag(s["status"]), e(auto), ("<br><span class=\"small muted\">%s</span>" % e(s["summary"])) if s["summary"] else "", e(nxt), e(OWNER[n])))
    # 항목별 발견 사항
    blocks = []
    for n, name in ITEMS.items():
        fs = sorted([f for f in ck.findings if f["item"] == n], key=lambda f: SEV_ORDER.get(f["sev"], 3))
        if not fs:
            continue
        trs = "".join('<tr><td class="c nw">%s</td><td class="path">%s%s</td><td>%s</td><td>%s</td></tr>' % (
            sev(f["sev"]), e(f["page"]), (":%s" % f["line"]) if f["line"] else "", e(f["msg"]), e(f["fix"])) for f in fs[:60])
        more = '<p class="small muted">외 %d건 — seo-geo-check.json</p>' % (len(fs) - 60) if len(fs) > 60 else ""
        blocks.append('<h3 id="s3-%d">%d. %s %s</h3>\n<div class="table-scroll"><table><thead><tr><th class="c">구분</th><th>위치</th><th>내용</th><th>조치</th></tr></thead><tbody>%s</tbody></table></div>%s' % (
            n, n, e(name), tag(st[n]["status"]), trs, more))
    # 페이지 표
    prow = []
    for pg in ck.pages:
        fs = [f for f in ck.findings if f["page"] == pg["id"]]
        p = pg["p"]
        prow.append('<tr><td class="path">%s</td><td>%s</td><td class="c">%s</td><td class="c">%s</td><td>%s</td><td class="c">%d</td><td class="c">%d</td></tr>' % (
            e(pg["id"]), e((p.title or "—")[:60]), len(p.meta("description") or ""), sum(1 for h in p.heads if h[0] == 1),
            e(" · ".join(pg.get("types", [])) or "—"), sum(f["sev"] == "오류" for f in fs), sum(f["sev"] == "주의" for f in fs)))
    # 로봇 표
    brow = "".join('<tr><td class="nw"><code>%s</code></td><td class="nw">%s</td><td>%s</td><td class="c">%s</td></tr>' % (
        e(b["bot"]), e(b["kind"]), e(b["use"]), "허용" if b["allowed"] else '<span class="tag chk">차단</span>') for b in ck.site.get("ai_bots", []))
    # 사람이 할 일
    human = list(getattr(ck, "human", []) or [])
    if not human:
        human = ["네이버 서치어드바이저 · 구글 서치 콘솔(필요하면 다음 · 빙) 사이트 등록 · 소유 확인 · sitemap 제출",
                 "GA4 · 네이버 애널리틱스 계정 권한 정리 · 핵심 이벤트 확정",
                 "링크 · 언급 계획(보도자료 · 협회 · 파트너 페이지) 실행 — 유료 게재는 광고 표시",
                 "리뷰 요청 · 응답 운영 — 대가 지급 시 경제적 이해관계 표시 · 규제 업종은 심의",
                 "월 1회 AI 질문 패널(ChatGPT · Perplexity · Gemini · 네이버 AI 브리핑) 확인 · 기록"]
    hum = "".join("<li>%s</li>" % e(h) for h in human)
    panel = ""
    if getattr(ck, "panel", None):
        engines = sorted({k for q in ck.panel for k in (q.get("engines") or {})})
        panel = '<h3 id="s5-2">AI 질문 패널</h3><div class="table-scroll"><table><thead><tr><th>질문</th>%s</tr></thead><tbody>%s</tbody></table></div>' % (
            "".join('<th class="c">%s</th>' % e(x) for x in engines),
            "".join("<tr><td>%s</td>%s</tr>" % (e(q.get("q", "")), "".join('<td class="c">%s</td>' % e((q.get("engines") or {}).get(x, "—")) for x in engines)) for q in ck.panel))
    stats = "".join('<div class="stat"><div class="v">%s<span class="u">%s</span></div><div class="l">%s</div></div>' % (v, u, l) for v, u, l in (
        (len(ck.pages), "쪽", "점검 페이지"), (cnt["오류"], "건", "오류"), (cnt["주의"], "건", "주의"),
        (sc["미흡"], "항목", "미흡"), (sc["보완"], "항목", "보완"), (sc["양호"], "항목", "양호")))
    target = ck.site["target"]
    if ck.site["mode"] == "dir":
        target = "…/" + "/".join(Path(target).parts[-2:])
    mode = "퍼블리싱 폴더" if ck.site["mode"] == "dir" else "운영 사이트"
    ver = args.version or "v0.1"
    lnb = [("s0", "·", "문서 구성"), ("s1", "1", "요약"), ("s2", "2", "12항목 점검표"), ("s3", "3", "항목별 발견 사항"),
           ("s4", "4", "페이지 · AI 로봇"), ("s5", "5", "사람이 할 일"), ("ssrc", "·", "점검 기준")]
    return """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="revision" content="%(ymd)s">
<!-- ═══ 수정 이력 ═══
  [%(ymd)s] %(author)s · 수정 페이지: 전체 · 내역: seo_geo_check.py 자동 점검 결과로 생성(%(ver)s)
-->
<meta name="robots" content="noindex, nofollow">
<title>%(title)s — %(client)s</title>
<style>
%(css)s
%(colors)s
</style>
</head>
<body id="top">
<header class="topbar"><div class="topbar-inner"><span class="logo">%(client)s<span class="divider">-</span><span class="sub">%(title)s</span></span><span class="topbar-meta">%(ymd)s<span class="divider">/</span><b>%(author)s</b></span></div></header>
<div class="layout">
<aside class="lnb" aria-label="섹션 이동"><ul>%(lnb)s</ul></aside>
<div class="doc">
<header class="cover">
  <p class="eyebrow">%(client)s · %(project)s</p>
  <h1><span class="lead">검색과 AI 답변에 어떻게 보이는가</span>%(title)s</h1>
  <p class="muted" style="margin:0;max-width:660px;">12개 항목(기술 4 · 콘텐츠 · GEO 5 · 사이트 밖 · 측정 3)의 자동 점검 결과와 진단 에이전트 소견. <strong>오류부터 고치고, 문구 변경은 승인 뒤 반영</strong></p>
  <div class="meta"><span><b>대상</b> %(mode)s %(target)s · %(npages)d쪽</span><span><b>작성일</b> %(day)s</span><span><b>상태</b> 초안 %(ver)s</span><span><b>작성</b> %(author)s</span></div>
</header>
<nav class="toc" id="s0" aria-label="목차"><h2>구성내용 (목차)</h2><ol>%(toc)s</ol></nav>
<section>
  <h2 id="s1"><span class="num">1</span>요약</h2>
  <div class="concept"><p>먼저 볼 항목 — %(lead)s</p><ul class="sub"><li>오류 %(e)d건 · 주의 %(w)d건 · 정보 %(i)d건</li><li>12항목 중 미흡 %(m)d · 보완 %(b)d · 양호 %(g)d · 수동 확인 %(h)d</li></ul></div>
  <div class="stats">%(stats)s</div>
  <p class="note key"><b>자동 점검 범위</b> 마크업 · robots.txt · sitemap · 구조화 데이터 · 링크 구조. 속도 실측(Core Web Vitals) · 순위 · 백링크 · AI 인용 횟수는 범위 밖 — 서치 콘솔 · Lighthouse · AI 질문 패널로 확인</p>
</section>
<section>
  <h2 id="s2"><span class="num">2</span>12항목 점검표</h2>
  <div class="table-scroll"><table><thead><tr><th class="col-n">#</th><th>항목</th><th class="c">상태</th><th>자동 점검 · 소견</th><th>다음 조치</th><th>담당</th></tr></thead><tbody>%(rows12)s</tbody></table></div>
  <p class="small muted">상태 — 미흡: 오류 1건 이상 · 보완: 주의 1건 이상 · 양호: 자동 점검 통과 · 수동 확인: 에이전트 · 사람 확인 대상</p>
</section>
<section>
  <h2 id="s3"><span class="num">3</span>항목별 발견 사항</h2>
  %(blocks)s
</section>
<section>
  <h2 id="s4"><span class="num">4</span>페이지 · AI 로봇</h2>
  <h3 id="s4-1">페이지별 요약</h3>
  <div class="table-scroll"><table><thead><tr><th>페이지</th><th>title</th><th class="c">설명 글자 수</th><th class="c">h1</th><th>구조화 데이터</th><th class="c">오류</th><th class="c">주의</th></tr></thead><tbody>%(prow)s</tbody></table></div>
  <h3 id="s4-2">검색 · AI 로봇 접근(robots.txt 기준)</h3>
  <div class="table-scroll"><table><thead><tr><th>로봇</th><th>용도</th><th>설명</th><th class="c">접근</th></tr></thead><tbody>%(brow)s</tbody></table></div>
  <p class="small muted">로봇 이름 · 용도는 2026-12 기준 — 정책은 각 사 문서로 재확인. 노출 목표면 검색 · AI 검색 로봇 허용, 학습 거부는 학습 로봇만 차단</p>
</section>
<section>
  <h2 id="s5"><span class="num">5</span>사람이 할 일</h2>
  <div class="findings"><ul>%(hum)s</ul></div>
  %(panel)s
</section>
<section>
  <h2 id="ssrc"><span class="num">·</span>점검 기준</h2>
  <div class="table-scroll"><table class="src"><thead><tr><th class="col-n">#</th><th>자료</th><th>경로 · URL</th></tr></thead><tbody>
  <tr><td class="col-n">1</td><td>점검 결과 원본</td><td class="path">%(json)s</td></tr>
  <tr><td class="col-n">2</td><td>항목별 판정 기준</td><td class="path">skills/seo-geo/references/checklist-12.md</td></tr>
  <tr><td class="col-n">3</td><td><a class="ext" href="https://developers.google.com/search/docs" target="_blank" rel="noopener">Google 검색 센터 문서</a></td><td><a href="https://developers.google.com/search/docs" target="_blank" rel="noopener">https://developers.google.com/search/docs</a></td></tr>
  <tr><td class="col-n">4</td><td><a class="ext" href="https://searchadvisor.naver.com/guide" target="_blank" rel="noopener">네이버 서치어드바이저 가이드</a></td><td><a href="https://searchadvisor.naver.com/guide" target="_blank" rel="noopener">https://searchadvisor.naver.com/guide</a></td></tr>
  </tbody></table></div>
</section>
<footer>%(client)s · %(title)s — %(author)s, %(day)s<br>내부 검토용 · 외부 배포 시 별도 승인 필요</footer>
</div></div>
<a class="totop" href="#top" aria-label="맨 위로">↑</a>
</body>
</html>
""" % {
        "ymd": ymd, "day": day, "author": e(args.author or "작성자"), "ver": e(ver), "title": title, "client": e(client),
        "project": e(args.project or "SEO · GEO 최적화"), "css": css, "colors": colors_block(args.colors),
        "lnb": "".join('<li><a href="#%s"><b>%s</b>%s</a></li>' % x for x in lnb),
        "toc": "".join('<li><a href="#%s"><span class="n">%s</span>%s</a></li>' % x for x in lnb[1:]),
        "mode": mode, "target": e(target), "npages": len(ck.pages), "lead": e(lead_items),
        "e": cnt["오류"], "w": cnt["주의"], "i": cnt["정보"], "m": sc["미흡"], "b": sc["보완"], "g": sc["양호"], "h": sc["수동 확인"],
        "stats": stats, "rows12": "".join(rows12), "blocks": "\n".join(blocks) or "<p>발견 사항 0건</p>",
        "prow": "".join(prow), "brow": brow, "hum": hum, "panel": panel, "json": e(out_json.name),
    }


# ───────────────────────────────────────────────────────────── 실행

def main():
    ap = argparse.ArgumentParser(description="SEO · GEO 12항목 자동 점검 → 점검표 HTML")
    ap.add_argument("--dir", help="퍼블리싱 결과 폴더(정적 HTML)")
    ap.add_argument("--url", help="운영 사이트 시작 주소")
    ap.add_argument("--base", help="--dir 의 공개 도메인(예 https://www.example.co.kr) — canonical · 내부 링크 판정")
    ap.add_argument("--max-pages", type=int, default=30, help="--url 점검 쪽수 상한(기본 30)")
    ap.add_argument("--delay", type=float, default=0.5, help="--url 요청 간격 초(기본 0.5)")
    ap.add_argument("--exclude", default="00_*.html,*.states.html", help="--dir 에서 뺄 파일 패턴(쉼표)")
    ap.add_argument("--home", help="메인 페이지 id(기본 index.html, 없으면 첫 페이지) — 고아 · 이동 경로 판정에서 제외")
    ap.add_argument("--brand", help="브랜드 사실 JSON")
    ap.add_argument("--notes", help="진단 에이전트 결과 JSON")
    ap.add_argument("--staging", action="store_true", help="스테이징 기준(noindex · 전체 차단을 정보로)")
    ap.add_argument("--out", required=True, help="결과 폴더")
    ap.add_argument("--name", default="SEOGEO점검표.html", help="점검표 파일 이름")
    ap.add_argument("--client"); ap.add_argument("--project"); ap.add_argument("--author"); ap.add_argument("--version")
    ap.add_argument("--colors", help='컬러 3종 "Primary,Secondary,Default" — HEX 또는 default')
    args = ap.parse_args()
    if not (args.dir or args.url):
        ap.error("--dir 또는 --url 필요")
    ck = Checker(args)
    try:
        if args.dir:
            root = Path(args.dir)
            if not root.is_dir():
                print("[오류] 폴더 없음: %s" % root, file=sys.stderr)
                return 2
            ck.load_dir(root)
        else:
            ck.load_url(args.url)
    except Exception as e:  # 읽기 · 네트워크 실패
        print("[오류] 대상 읽기 실패 — %s: %s" % (type(e).__name__, e), file=sys.stderr)
        return 2
    if not ck.pages:
        print("[오류] 점검할 HTML 페이지 0개", file=sys.stderr)
        return 2
    ck.page_checks()
    ck.site_checks()
    ck.merge_notes()
    st = ck.item_status()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    jpath = out / "seo-geo-check.json"
    jpath.write_text(json.dumps({
        "generated": dt.datetime.now().isoformat(timespec="seconds"), "mode": ck.site["mode"], "target": ck.site["target"],
        "items": {str(n): {"name": ITEMS[n], **st[n]} for n in ITEMS},
        "findings": ck.findings,
        "pages": [{"id": pg["id"], "url": pg["url"], "title": pg["p"].title, "types": pg.get("types", []), "text_len": pg.get("text_len", 0)} for pg in ck.pages],
        "site": {"robots": ck.site["robots"] is not None, "sitemap": ck.site["sitemap"] is not None, "llms": ck.site["llms"] is not None,
                 "ai_bots": ck.site.get("ai_bots", []), "analytics": ck.site.get("analytics", []), "brand_seen": ck.site.get("brand_seen", {})},
    }, ensure_ascii=False, indent=1), encoding="utf-8")
    hpath = out / args.name
    hpath.write_text(render(ck, st, args, jpath), encoding="utf-8")
    n_err = sum(f["sev"] == "오류" for f in ck.findings)
    print("점검 %d쪽 · 오류 %d · 주의 %d · 정보 %d" % (len(ck.pages), n_err, sum(f["sev"] == "주의" for f in ck.findings), sum(f["sev"] == "정보" for f in ck.findings)))
    for n in ITEMS:
        print("  %2d %-14s %s" % (n, ITEMS[n], st[n]["status"]))
    print("저장 %s\n     %s" % (jpath, hpath))
    return 1 if n_err else 0


if __name__ == "__main__":
    sys.exit(main())
