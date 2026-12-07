#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""관리자 화면 만들기 — 화면설계서의 관리자 와이어(관리자 템플릿 부품)를 디자인 · 퍼블리싱 화면 파일로 옮긴다.

관리자(백오피스) 화면은 화면설계서(D-3)에서 이미 관리자 템플릿(templates/admin-{이름}.html 의 .adm-* 부품)으로 그린다.
그래서 E 디자인 · F 퍼블리싱에서는 새로 그리지 않고 그 와이어를 화면 파일로 옮긴다 — 방향 수립 · 시안 비평 대상이 아니고,
화면코드 기준 누락 0 을 채우는 대상이다(rules/design-track.md · rules/publishing.md 「관리자 화면」).

  # E-3 — 디자인 작업 폴더: pc/{화면ID}.html · pc/{화면ID}.states.html · assets/admin.css
  python scripts/admin_screen.py --frd <frd-bo.json> --design <디자인 작업 폴더> --author <작성자>
  # F-2 — 퍼블리싱 폴더: {화면ID}.html · {화면ID}.states.html · assets/css/admin.css · assets/scss/admin.scss
  python scripts/admin_screen.py --frd <frd-bo.json> --publish <퍼블리싱 폴더> --author <작성자>
  (두 폴더를 한 번에 줘도 된다)

관리자 템플릿에 없어 와이어 키트 부품(templates/frd/wire.css)을 섞어 쓴 화면은 그 부품의 키트 스타일 · 아이콘을 함께 싣고, 화면마다 [안내] 줄로
부품 이름을 알린다 — E-3 에서 관리자 템플릿 톤에 맞춰 다듬을 후보다(guides/frd-writing.md §4.1).

옮길 때 바뀌는 것: 번호 표시(class="mk" data-no) → data-sb · 시트 전용 속성(data-go · data-at · data-area) 삭제 ·
<body data-screen="화면ID"> · 팝업 조각 구역에 data-screen="팝업 화면ID".
이미 있는 화면 파일은 --force 없이 덮어쓰지 않는다 — 손으로 고친 화면을 지키려는 것이다. 스타일(admin.css)은 템플릿에서 매번 다시 만든다.
"""
import argparse
import datetime
import re
import sys
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_frd as B                                        # noqa: E402
import wirekit as K                                          # noqa: E402

PAGE_CSS = ROOT / "templates" / "publish" / "admin-page.css"
FONT = ('<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/'
        'pretendard-dynamic-subset.min.css">')
find_class, element_at = K.find_class, K.element_at


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def plain(html):
    """시트 전용 표시를 걷어 낸다 — mk 클래스 · data-no → data-sb · data-go · data-at · data-area · data-from."""
    def tag(m):
        t = re.sub(r'\sdata-(?:go|at|area|from)="[^"]*"', "", m.group(0))
        t = re.sub(r'\sdata-no="([^"]*)"', r' data-sb="\1"', t)

        def cls(c):
            names = [x for x in c.group(1).split() if x != "mk"]
            return ' class="%s"' % " ".join(names) if names else ""
        return re.sub(r'\sclass="([^"]*)"', cls, t)
    return re.sub(r"<[a-zA-Z][^>]*>", tag, html)


def split_wire(s):
    """와이어 → (본 화면의 관리자 캔버스 HTML, 조각 목록[{no, name, sub, body}])."""
    wire = s["wire"]
    at = find_class(wire, "cv")
    canvas = find_class(wire, "admin-canvas", at if at >= 0 else 0)
    if at < 0 or canvas < 0:
        sys.exit("[ERROR] %s: 관리자 템플릿으로 그린 와이어가 아닙니다(.cv 안에 .admin-canvas 없음) — guides/frd-writing.md §4.1" % s["id"])
    main = element_at(wire, canvas)[0]
    pieces, pos = [], 0
    while True:
        p = find_class(wire, "pop", pos)
        if p < 0:
            break
        whole, inner, pos = element_at(wire, p)
        no = re.search(r'class="sj"[^>]*>\s*<b>([^<]*)</b>\s*<span>(.*?)</span>', inner, re.S)
        sub = re.search(r'class="sj-id"[^>]*>([^<]+)<', inner)
        c = find_class(inner, "admin-canvas")
        if c < 0:
            sys.exit("[ERROR] %s: 조각 %s 이 관리자 템플릿 조각이 아닙니다(.pop 안에 .admin-canvas.adm-piece 없음)" % (s["id"], no.group(1) if no else "?"))
        pieces.append({"no": no.group(1).strip() if no else "", "name": re.sub(r"<[^>]+>", "", no.group(2)).strip() if no else "",
                       "sub": sub.group(1).strip() if sub else "", "body": element_at(inner, c)[0]})
    return main, pieces


def page(sid, title, author, rev, note, css, body, body_class=""):
    icons = K.sprite(body)                                   # 섞어 쓴 와이어 키트 아이콘(<use href="#i-…">)만 화면 파일에 싣는다
    if icons:
        body = icons + "\n" + body
    return """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="revision" content="%s">
<!-- ═══ 수정 이력 ═══
    [%s] %s · 수정 페이지: %s · 내역: %s
-->
<title>%s</title>
%s
<link rel="stylesheet" href="%s">
</head>
<body data-screen="%s"%s>
%s
</body>
</html>
""" % (rev, rev, author or "-", sid, note, esc(title), FONT, css, esc(sid), ' class="%s"' % body_class if body_class else "", body)


def main_body(canvas):
    canvas = plain(canvas)
    return re.sub(r'class="admin-canvas"', 'class="admin-canvas adm-page"', canvas, count=1)


def states_body(pieces):
    out = ['<main class="adm-state-list">']
    for p in pieces:
        key = re.sub(r"[^0-9A-Za-z-]", "", p["no"]) or "x"
        out.append('<section class="state" data-sb="%s"%s aria-labelledby="st-%s">\n  <h2 id="st-%s">%s %s%s</h2>\n  %s\n</section>' % (
            esc(p["no"]), ' data-screen="%s"' % esc(p["sub"]) if p["sub"] else "", key, key, esc(p["no"]), esc(p["name"]),
            " <code>%s</code>" % esc(p["sub"]) if p["sub"] else "", plain(p["body"])))
    out.append("</main>")
    return "\n".join(out)


def put(path, text, force):
    path = Path(path)
    if path.exists() and not force:
        if path.read_text(encoding="utf-8-sig") == text:
            return "그대로"
        return "건너뜀(이미 있음 · 덮어쓰려면 --force)"
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:    # Path.write_text(newline=) 는 Python 3.10 부터
        f.write(text)
    return "작성"


def stylesheet(name, kit_names=()):
    """관리자 화면 스타일 — (섞어 쓴 와이어 키트 부품) → 관리자 템플릿 → 이름 겹침 정리 → 화면 틀. 시트와 같은 순서라 같은 모양이 나온다."""
    p = ROOT / "templates" / ("admin-%s.html" % name)
    if not p.exists():
        sys.exit("[ERROR] 관리자 템플릿 없음: %s" % p)
    css = re.sub(r"</?style[^>]*>", "", p.read_text(encoding="utf-8")).strip()
    out = "/* 관리자 화면 스타일 — templates/admin-%s.html + templates/publish/admin-page.css 에서 admin_screen.py 가 만든 파일.\n" \
          "   직접 고치지 않는다(다시 만들면 덮인다) — 부품 모양은 템플릿에서 고친다. */\n" % name
    kit_css = K.css_for(kit_names)
    if kit_css:
        out += "\n/* 와이어프레임 키트 부품 — 관리자 템플릿에 없어 화면설계서에서 섞어 쓴 부품의 스타일(templates/frd/wire.css 에서 쓰인 것만).\n" \
               "   쓰인 클래스: %s */\n" % " ".join(sorted(kit_names)) + kit_css + "\n\n/* 관리자 템플릿 */\n"
    return out + css + "\n\n" + K.MIX_CSS.read_text(encoding="utf-8") + "\n" + PAGE_CSS.read_text(encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description="화면설계서의 관리자 와이어(관리자 템플릿 부품)를 디자인 · 퍼블리싱 화면 파일로 옮긴다")
    ap.add_argument("--frd", required=True, nargs="+", help="관리자 채널의 화면설계서 입력 frd-*.json")
    ap.add_argument("--design", help="디자인 작업 폴더 — pc/{화면ID}.html · assets/admin.css")
    ap.add_argument("--publish", help="퍼블리싱 폴더 — {화면ID}.html · assets/css/admin.css · assets/scss/admin.scss")
    ap.add_argument("--only", action="append", help="이 화면ID 만 (여러 번 쓸 수 있음)")
    ap.add_argument("--author", default="", help="수정 이력에 적을 작성자")
    ap.add_argument("--date", help="수정 이력 날짜 YYYYMMDD (기본 오늘)")
    ap.add_argument("--force", action="store_true", help="이미 있는 화면 파일도 다시 쓴다")
    args = ap.parse_args()
    if not args.design and not args.publish:
        ap.error("--design 과 --publish 가운데 하나는 필요합니다")
    rev = args.date or datetime.date.today().strftime("%Y%m%d")

    made = 0
    for path in args.frd:
        data = B.load_screens(path)
        name = B.admin_template(data)
        if not name:
            sys.exit("[ERROR] %s: 관리자 템플릿을 쓰지 않는 입력입니다(와이어에 .admin-canvas 없음 또는 \"admin_template\": \"none\")" % Path(path).name)
        kit_names = set()                                    # 섞어 쓴 와이어 키트 부품 · 배치 보조 — 스타일 파일은 화면 전체가 함께 쓴다
        for s in data["screens"]:
            parts, helpers = K.used(s["wire"])
            kit_names.update(parts)
            kit_names.update(helpers)
        css = stylesheet(name, kit_names)
        variant = data.get("variant") or "pc"
        project = data.get("project") or ""
        note = "화면설계서 %s 와이어에서 관리자 템플릿(admin-%s) 화면 생성" % (data.get("version") or "", name)
        targets = []                                         # (화면 폴더, 스타일 파일, 화면에서 본 스타일 경로, 제목 꼬리)
        if args.design:
            ws = Path(args.design)
            put(ws / "assets" / "admin.css", css, True)
            targets.append((ws / variant, "../assets/admin.css", "디자인 시안"))
        if args.publish:
            ws = Path(args.publish)
            put(ws / "assets" / "css" / "admin.css", css, True)
            put(ws / "assets" / "scss" / "admin.scss", css, True)
            targets.append((ws, "assets/css/admin.css", "관리자"))
        for s in data["screens"]:
            if args.only and s["id"] not in args.only:
                continue
            canvas, pieces = split_wire(s)
            for folder, href, tail in targets:
                title = "%s %s — %s %s" % (s["id"], s["title"], project, tail)
                res = [put(folder / (s["id"] + ".html"), page(s["id"], title, args.author, rev, note, href, main_body(canvas)), args.force)]
                if pieces:
                    res.append(put(folder / (s["id"] + ".states.html"),
                                   page(s["id"], title + " 상태 모음", args.author, rev, note, href, states_body(pieces), "adm-states"), args.force))
                print("  %s  %s — 본 화면 %s%s → %s" % (s["id"], s["title"], res[0],
                                                     " · 상태 모음 %s(조각 %d)" % (res[1], len(pieces)) if pieces else "", folder))
                made += 1
            for line in K.notes(s["wire"]):
                print("      [안내] %s" % line)
    print("관리자 화면 %d건 처리 (템플릿 스타일은 매번 다시 작성)" % made)


if __name__ == "__main__":
    main()
