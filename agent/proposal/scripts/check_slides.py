#!/usr/bin/env python3
"""제안서 산출물(HTML) 1차 자동 점검 — 표준 라이브러리만 사용.
사용법: python scripts/check_slides.py output/<파일>.html [--release] [--client "고객사,서비스"]
점검: 미해결 플래그([CI 확인 필요]/[미검증]/[정책 확인 필요]/[추가 제안]),
      미치환 자리표시자({...}), 「헤드카피가 들어갑니다」류 자리 문구, 슬라이드 수,
      (1600 덱) 페이지 번호 1..N 연속 여부, 장표 코드/페이지 자리표시자(B0X·A0X·00) 잔존, 피그마 벡터 슬라이드 id 접두 중복,
      (2026-11-30) 절 번호 역전 · 중복 · 건너뜀 · 크럼 표기 흔들림.
--release (제출 · 공유 직전): 화면에 안 보이는 곳(<style>·<script>·주석·<title>·<meta>)에 남은
      다른 건의 수정 이력 · 제목 · 빌드 경로 · 다른 고객 이름, <title> 버전 ≠ 파일명 버전을 보완필요로 센다
      (평소에는 [주의]로만 보인다). --client 에 적은 이름은 이번 고객이라 세지 않는다.
      다른 고객 이름 목록 = 리포의 guard-private/denylist.txt + deck-references/_state.json(있을 때만 · 원본 리포).
      (2026-12-18) 수정 이력에 「rNN 삭제」로 적었는데 남아 있는 <style id="rNN"> 블록도 집계.
임시 수치(2026-12-18): data-tmp 표식이 남아 있으면 보완필요 — 근거 수치로 교체 또는 삭제.
숨긴 문장 [주의](2026-12-18): CSS display:none(인쇄 전용 규칙 제외) · 인라인 display:none 안에 글자 존재 시 [주의] 표시
      — 화면 밖이어도 복사 · 검색 · 파일로 노출. 확대 창 · 팝업 · 발표 메모처럼 일부러 숨긴 요소는 유지.
PDF 호환 [주의]: PDF 뷰어에 따라 분홍색 · 투명으로 깨지는 배경(반복 · 원뿔 · 반투명 그라데이션)이 CSS에 있으면 알린다.
종료코드: 잔존 플래그/미치환/(--release) 숨은 잔재가 있으면 1, 깨끗하면 0.
"""
import sys, re, json, html, pathlib

# Windows 콘솔(cp949)에서도 한글·기호 출력이 깨지지 않도록 UTF-8 강제
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

FLAGS = ["[CI 확인 필요]", "[미검증]", "[정책 확인 필요]", "[추가 제안]"]
# {CI_메인컬러} 같은 한글/영문 자리표시자 (CSS의 {} 블록은 공백/개행 포함이라 제외됨)
PLACEHOLDER = re.compile(r"\{[가-힣A-Za-z_][가-힣A-Za-z0-9_]*\}")
# 헤드라인 · 본문 자리 문구 — 작업본에 남았다가 최종본까지 가기 쉬운 말
FILLER = re.compile(r"헤드카피가 들어|거버닝 메시지(?:가|를)?\s?(?:들어|삽입)|(?:내용|문구|설명)이 들어\s?갑니다|lorem ipsum", re.I)
DATA = re.compile(r"data:[a-z0-9./+-]+;base64,[A-Za-z0-9+/=]+", re.I)
HIST = re.compile(r"\[20\d{6}\][^\n<]{0,60}?·\s*수정 페이지")
BUILD = re.compile(r"[A-Za-z]:\\\\?Users\\\\?[A-Za-z0-9._-]+|/Users/[A-Za-z0-9._-]+|\b\d{2}_work/|_workspace/|\b[\w/-]+\.py\b")
HERE = pathlib.Path(__file__).resolve()


def visible_text(h):
    h = re.sub(r"<(style|script|template)\b.*?</\1>", " ", h, flags=re.S | re.I)
    h = re.sub(r"<!--.*?-->", " ", h, flags=re.S)
    h = re.sub(r"<head\b.*?</head>", " ", h, flags=re.S | re.I)
    return html.unescape(re.sub(r"<[^>]+>", " ", h))


def hidden_text(h):
    out = [m.group(0) for m in re.finditer(r"<(style|script|template)\b.*?</\1>", h, re.S | re.I)]
    out += [m.group(0) for m in re.finditer(r"<!--.*?-->", h, re.S)]
    out += re.findall(r"<title\b.*?</title>", h, re.S | re.I) + re.findall(r"<meta\b[^>]*>", h, re.I)
    return "\n".join(out)


def deny_names():
    """다른 고객 이름 — 원본 리포에만 있는 비공개 목록. 공유 리포에서는 빈 목록(검사 생략)."""
    names, allow = set(), set()
    f = HERE.parents[3] / "guard-private" / "denylist.txt"
    if f.exists():
        for ln in f.read_text(encoding="utf-8", errors="replace").splitlines():
            ln = ln.split("#", 1)[0].strip()
            if not ln:
                continue
            (allow if ln.startswith("!") else names).add(ln.lstrip("!").removeprefix("w:").strip())
    f = HERE.parents[1] / "deck-references" / "_state.json"
    if f.exists():
        try:
            names |= set(json.loads(f.read_text(encoding="utf-8")).get("deny", []))
        except ValueError:
            pass
    own = {"이트라이브", "ETRIBE"} | allow
    return sorted((n for n in names if n not in own and len(n) >= 3), key=len, reverse=True)


def count_name(name, text):
    if re.fullmatch(r"[\x20-\x7e]+", name):
        return len(re.findall(r"(?<![A-Za-z0-9])" + re.escape(name) + r"(?![A-Za-z0-9])", text))
    return text.count(name)


def section_numbers(parts):
    """태그라인 앞 번호(1.2.3)로 순서 역전 · 중복 · 건너뜀, 크럼(장 절)으로 표기 흔들림을 찾는다."""
    strip = lambda t: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", t))).strip()
    out, prev, crumbs = [], None, {}
    for i, q in enumerate(parts, 1):
        q = re.sub(r'<span class="(?:prog|stg)"[^>]*>\s*(?:<em[^>]*>.*?</em>\s*)+</span>', "", q, flags=re.S)
        m = re.search(r'class="tagline"[^>]*>(.*?)</div>', q, re.S) or re.search(r'class="tag(?:\s[^"]*)?">(.*?)</div>', q, re.S)
        tag = strip(m.group(1)) if m else ""
        k = re.match(r"(\d+)\.(\d+)\.(\d+)(?!\d)", tag)
        if k:
            key, multi = tuple(map(int, k.groups())), bool(re.search(r"\d\s?/\s?\d", tag))
            if prev:
                if key < prev[0]:
                    out.append(f"역전 {i - 1}쪽 「{prev[1]}」 → {i}쪽 「{tag[:24]}」")
                elif key == prev[0] and not (multi and prev[2]):
                    out.append(f"같은 번호 {i}쪽 「{tag[:24]}」")
                elif key[:2] == prev[0][:2] and key[2] - prev[0][2] > 1:
                    out.append(f"건너뜀 {i - 1}쪽 「{prev[1]}」 → {i}쪽 「{tag[:24]}」")
            prev = (key, tag[:24], multi)
        c = re.search(r'class="crumb"[^>]*>(.*?)</div>', q, re.S)
        sec = strip(re.search(r"<span>(.*?)</span>", c.group(1), re.S).group(1)) if c and re.search(r"<span>(.*?)</span>", c.group(1), re.S) else ""
        if not sec:
            s = re.search(r'<span class="sec">(.*?)</span>', q, re.S)
            sec = strip(s.group(1)) if s else ""
        n = re.match(r"(\d+\.\d+)\s+(.+)", sec)
        if n:
            crumbs.setdefault(n.group(1), {}).setdefault(n.group(2), i)
    for num, names in crumbs.items():
        if len(names) > 1:
            out.append(f"크럼 {num} 표기 {len(names)}종: " + " / ".join(f"「{k}」({v}쪽)" for k, v in names.items()))
    return out


def hidden_check(text, p, clients):
    """제출 · 공유 전 숨은 영역 점검 — 이전 덱을 복제해 만든 HTML에는 앞 건의 이력 · 제목이 <style> 안에 남는다."""
    found = []
    lean = DATA.sub("data:", text)
    nosvg = re.sub(r"<svg\b.*?</svg>", " ", lean, flags=re.S | re.I)
    titles = [re.sub(r"\s+", " ", t).strip() for t in re.findall(r"<title\b[^>]*>(.*?)</title>", nosvg, re.S | re.I)]
    if len(titles) > 1:
        found.append(f"<title> {len(titles)}개: " + " / ".join(dict.fromkeys(titles)))
    fv, tv = re.search(r"v(\d+\.\d+)", p.stem, re.I), re.search(r"v(\d+\.\d+)", titles[0], re.I) if titles else None
    if fv and tv and fv.group(1) != tv.group(1):
        found.append(f"<title> 버전 v{tv.group(1)} ≠ 파일명 v{fv.group(1)} — PDF 속성 제목도 이 값이 된다")
    hid, vis = hidden_text(lean), visible_text(lean)
    # 맨 앞 <head> 의 공식 「수정 이력」 주석 블록은 정상 — 그 밖(<style> 안 · 본문 주석)에 있는 이력만 센다
    head = lean[:lean.lower().find("</head>")] if "</head>" in lean.lower() else lean[:20000]
    official = next((m.group(0) for m in re.finditer(r"<!--.*?-->", re.sub(r"<(style|script)\b.*?</\1>", " ", head, flags=re.S | re.I), re.S)
                     if "수정 이력" in m.group(0)), "")
    stray = len(HIST.findall(hid)) - len(HIST.findall(official))
    if stray > 0:
        found.append(f"숨은 수정 이력 {stray}줄 (<style> · 본문 주석 안 — 앞 건의 작업 이력인지 확인)")
    elif official:
        print(f"  [정보] 수정 이력 주석 {len(HIST.findall(official))}줄 — 제출용 사본에서 지울지 확인")
    # 이력에 「r108 삭제」처럼 삭제로 적은 스타일 블록이 실제로 남은 경우(2026-12-18 사례)
    gone = set(re.findall(r"\b([a-z]\d{2,3})\s*삭제", official))
    left = sorted(g for g in gone if re.search(r'<style\b[^>]*\bid="%s"' % re.escape(g), lean, re.I))
    if left:
        found.append(f"이력에 삭제로 적은 스타일 블록 잔존: {', '.join(left)} — 블록 삭제 또는 이력 수정")
    b = sorted(set(BUILD.findall(hid)))
    if b:
        found.append(f"빌드 경로 · 스크립트 이름 {len(b)}종: {', '.join(b[:5])}{' …' if len(b) > 5 else ''}")
    names = []
    for n in deny_names():
        if any(c and (c in n or n in c) for c in clients):
            continue
        h, v = count_name(n, hid), count_name(n, vis)
        if h > v and not n.lower().startswith(("etribe", "이트라이브")):   # 화면보다 숨은 곳에 더 많은 이름 = 앞 건에서 딸려 온 것
            names.append((n, h, v))
    # 긴 이름이 짧은 이름을 포함해 두 번 세지 않게 — 긴 쪽만 남긴다
    names = [x for x in names if not any(x[0] != y[0] and x[0] in y[0] and x[1] <= y[1] for y in names)]
    if names:
        names.sort(key=lambda x: -x[1])
        found.append("숨은 영역의 다른 고객 · 서비스 이름: " + ", ".join(f"{n} {h}회(화면 {v})" for n, h, v in names[:8]) + (" …" if len(names) > 8 else ""))
    return found


def hidden_css_text(text):
    """CSS · 인라인 display:none 으로 숨긴 요소 안의 글자 — 인쇄 전용(@media print) 규칙은 제외. 휴리스틱이라 [주의]로만."""
    lean = DATA.sub("data:", text)
    css = " ".join(re.findall(r"<style\b[^>]*>(.*?)</style>", lean, re.S | re.I))
    # @media print { … } 블록 제거(중괄호 짝 맞추기)
    out, i = [], 0
    for m in re.finditer(r"@media[^{]*\bprint\b[^{]*\{", css):
        if m.start() < i:
            continue
        out.append(css[i:m.start()])
        depth, j = 1, m.end()
        while j < len(css) and depth:
            depth += (css[j] == "{") - (css[j] == "}")
            j += 1
        i = j
    css = "".join(out) + css[i:]
    body = lean[lean.lower().find("<body"):] if "<body" in lean.lower() else lean
    body = re.sub(r"<(style|script|template)\b.*?</\1>", " ", body, flags=re.S | re.I)
    hits = []
    for sel_list in re.findall(r"([^{}]+)\{[^{}]*display\s*:\s*none[^{}]*\}", css):
        for sel in sel_list.split(","):
            sel = sel.strip()
            if not sel or re.search(r":(?:hover|focus|active|not|checked)|\[", sel):
                continue
            parts = sel.split()
            last = parts[-1]
            m = re.match(r"^([a-z0-9]*)((?:\.[\w-]+)*)$", last, re.I)
            if not m:
                continue
            tag, cls = m.group(1), [c for c in m.group(2).split(".") if c]
            scope = None
            if not cls and len(parts) > 1:   # 「.lt-cc span」처럼 클래스 + 태그
                pm = re.findall(r"\.([\w-]+)", parts[-2])
                scope = pm[-1] if pm else None
            if cls:
                rx = r'<(%s)\b[^>]*class="[^"]*\b%s\b[^"]*"[^>]*>(.*?)</\1>' % (tag or r"\w+", re.escape(cls[-1]))
                found = [(sel, x[1]) for x in re.findall(rx, body, re.S | re.I)]
            elif scope and tag:
                found = []
                for x in re.findall(r'<(\w+)\b[^>]*class="[^"]*\b%s\b[^"]*"[^>]*>(.*?)</\1>' % re.escape(scope), body, re.S | re.I):
                    found += [(sel, y) for y in re.findall(r"<%s\b[^>]*>(.*?)</%s>" % (tag, tag), x[1], re.S | re.I)]
            else:
                continue
            for s, inner in found:
                t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", inner))).strip()
                if re.search(r"[가-힣A-Za-z]{2}", t):
                    hits.append((s, t))
    for inner in re.findall(r'<(\w+)\b[^>]*style="[^"]*display\s*:\s*none[^"]*"[^>]*>(.*?)</\1>', body, re.S | re.I):
        t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", inner[1]))).strip()
        if re.search(r"[가-힣A-Za-z]{2}", t):
            hits.append(("인라인 style", t))
    return hits


def pdf_risk(text):
    css = " ".join(re.findall(r"<style\b[^>]*>(.*?)</style>", DATA.sub("data:", text), re.S | re.I)) + " ".join(re.findall(r'style="([^"]*)"', text))
    risk = []
    for name, rx in (("반복 그라데이션", r"repeating-(?:linear|radial)-gradient\("), ("원뿔 그라데이션", r"conic-gradient\(")):
        n = len(re.findall(rx, css))
        if n:
            risk.append(f"{name} {n}곳")
    grads = re.findall(r"(?<!repeating-)(?:linear|radial)-gradient\(((?:[^()]|\([^()]*\))*)\)", css)
    n = sum(1 for g in grads if re.search(r"rgba\([^)]*,\s*(?:0?\.\d+|0)\s*\)|transparent", g))
    if n:
        risk.append(f"반투명 그라데이션 {n}곳")
    return risk


def main():
    args = sys.argv[1:]
    release = "--release" in args
    clients = []
    if "--client" in args:
        k = args.index("--client")
        clients = [c.strip() for c in (args[k + 1] if k + 1 < len(args) else "").split(",") if c.strip()]
        del args[k:k + 2]
    args = [a for a in args if not a.startswith("--")]
    if not args:
        print('사용법: python scripts/check_slides.py <파일.html> [--release] [--client "고객사,서비스"]')
        return 2
    p = pathlib.Path(args[0])
    if not p.exists():
        print(f"[ERROR] 파일 없음: {p}")
        return 2
    text = p.read_text(encoding="utf-8", errors="replace")

    issues = 0
    print(f"== 점검: {p.name}{' (제출 전)' if release else ''} ==")

    # 1) 잔존 플래그
    for f in FLAGS:
        n = text.count(f)
        if n:
            print(f"  [잔존] {f} × {n}")
            issues += n

    # 2) 미치환 자리표시자 · 자리 문구
    ph = sorted(set(m.group() for m in PLACEHOLDER.finditer(text)))
    if ph:
        print(f"  [미치환 자리표시자] {len(ph)}종: {', '.join(ph[:12])}{' ...' if len(ph)>12 else ''}")
        issues += len(ph)
    fl = FILLER.findall(visible_text(DATA.sub("data:", text)))
    if fl:
        print(f"  [자리 문구 잔존] {sorted(set(fl))} × {len(fl)}")
        issues += len(fl)

    # 3-0) 1600 덱(section.slide 나열 + data-chap) 전용 점검
    if 'data-chap="' in text and '<section class="slide' in text:
        parts = [q for q in re.split(r'(?=<section class="slide)', text[text.index('<section class="slide'):]) if q.strip()]
        seq, empty = [], 0
        for q in parts:
            m = re.search(r'(?:<span class="pg">|class="pg figpg" style="top:865px">)(\d+)<', q) or re.search(r'&lt;b&gt;(\d{2})&lt;/b&gt;', q)
            seq.append(int(m.group(1)) if m else None)
            empty += bool(re.search(r'<span class="pg">\s*</span>', q))
        if empty >= len(parts) * 0.6:
            print(f"  [정보] 쪽 번호를 스크립트로 그리는 덱({empty}장) — 렌더 · PDF 로 1..N 연속을 확인")
        elif seq != list(range(1, len(seq) + 1)):
            bad = [(i + 1, v) for i, v in enumerate(seq) if v != i + 1]
            print(f"  [페이지 번호 불연속] {bad[:10]}{' ...' if len(bad) > 10 else ''}  → scripts/deck_edit.py 로 재번호")
            issues += 1
        ph = re.findall(r'class="code">([A-Z]0X)<', text) + re.findall(r'<span class="pg">(00)</span>', text)
        if ph:
            print(f"  [장표 코드/페이지 자리표시자 잔존] {sorted(set(ph))} × {len(ph)}")
            issues += len(ph)
        pref = re.findall(r'id="([a-z]\d{2}_)', text)
        dup = {k for k in set(pref) if [q for q in parts if 'id="%s' % k in q].__len__() > 1}
        if dup:
            print(f"  [SVG id 접두 중복 — 슬라이드 간 충돌] {sorted(dup)}")
            issues += len(dup)
        for s in section_numbers(parts):
            print(f"  [절 번호] {s}")
            issues += 1

    # 3) 슬라이드 수 (참고)
    # class 속성에서 'slide'가 (하이픈 없는) 독립 토큰인 경우만 = 슬라이드 컨테이너
    slides = len(re.findall(r'class="(?:[^"]*\s)?slide(?:\s[^"]*)?"', text))
    print(f"  [정보] 슬라이드 수: {slides}")

    # 4) 숨은 영역 (제출 · 공유 전 필수)
    for f in hidden_check(text, p, clients):
        print(f"  [{'숨은 잔재' if release else '주의 · 숨은 잔재'}] {f}")
        issues += 1 if release else 0

    # 4-1) 임시 수치 표식 · 숨긴 문장 (2026-12-18)
    nt = len(re.findall(r"<[a-z][^<>]*\sdata-tmp\b", re.sub(r"<(style|script)\b.*?</\1>", " ", DATA.sub("data:", text), flags=re.S | re.I), re.I))
    if nt:
        print(f"  [임시 수치] data-tmp {nt}곳 — 근거 수치로 교체 또는 삭제(제출본 0)")
        issues += nt
    hc = hidden_css_text(text)
    if hc:
        sels = list(dict.fromkeys(s for s, _ in hc))
        print(f"  [주의 · 숨긴 문장] {len(hc)}곳(선택자 {len(sels)}종: {', '.join(sels[:3])}{' …' if len(sels) > 3 else ''}) — 예: 「{hc[0][1][:40]}」 · 화면 밖이어도 복사 · 검색으로 노출 · 팝업 · 확대 창 · 발표 메모가 아니면 삭제")

    # 5) PDF 뷰어 호환
    risk = pdf_risk(text)
    if risk:
        print(f"  [주의 · PDF] {' · '.join(risk)} — 뷰어에 따라 분홍색 · 투명으로 깨짐. 쓰는 장을 pdf.js(파이어폭스) · Windows 미리보기로 확인하고 단색 rgba 층 · 불투명 그라데이션 · 테두리 선으로 바꾼다")

    print("== 결과:", "통과(PASS)" if issues == 0 else f"보완필요 - {issues}건", "==")
    return 0 if issues == 0 else 1

if __name__ == "__main__":
    sys.exit(main())
