#!/usr/bin/env python3
"""Figma 전송 도우미 — flow_to_figma.py · sb_to_figma.py 가 함께 쓴다. 표준 라이브러리만 쓴다.

산출물 내용을 사람이(또는 에이전트가) Figma에 다시 타이핑하지 않게 하는 것이 목적이다.

    로컬 산출물(md · HTML)
      → 헤드리스 Chrome에서 글자 크기와 자리를 잰다        run_in_chrome()
      → 레이어 나무(JSON)                                   각 변환 스크립트
      → 전송 파일(SVG — 글자 칸에 JSON을 나눠 실은 것)       write_payload()
      → Figma upload_assets 로 올림 → scripts/figma_build.js 를 use_figma 로 실행해 편집 가능한 레이어로 조립

SVG를 그대로 그림으로 쓰는 것이 아니라 나르는 그릇으로만 쓴다. 조립이 끝나면 전송 프레임은 figma_build.js 가 지운다.

레이어 나무의 칸 (figma_build.js 와 짝)
    t   종류  SEC 섹션 · F 프레임 · T 글자 · V 벡터(선·도형) · E 타원 · S 아이콘(SVG) · I 그림
    n 이름 · x y w h 자리와 크기(부모 기준) · f 채움색 · s [선색, 굵기, 자리(I|C|O), 점선] · sb [위,오,아래,왼] 변별 굵기
    r 모서리(값 하나 또는 [좌상,우상,우하,좌하]) · e 그림자 [x, y, 번짐, 색] · o 불투명도 · clip 넘침 자르기
    al  자동 레이아웃 {d: V|H, g: 간격, p: [위,오,아래,왼], a: 주축 정렬, c: 교차축 정렬, hw: 폭 맞춤, hh: 높이 맞춤}
    bk  1이면 부모의 맨 뒤에 넣음 · ab  1이면 자동 레이아웃 안에서 떠 있는 자리(절대 배치) · fl 폭 채움 · fv 높이 채움 · mh 최소 높이(자동 레이아웃 안에서만)
    글자 — tx 내용 · z 크기 · fw 굵기 · ff 글꼴(없으면 Noto Sans KR) · k 색 · lh 줄 높이 · ls 자간 · ta L|C|R · ar W(한 줄) | H(폭 고정, 높이 자동)
           runs [[시작, 끝, {fw, z, k, u}]] · ul [[시작, 끝]] 점 목록 · ps 문단 간격
    컴포넌트(t=C) — key 라이브러리 컴포넌트 · tx 글자 · fb 못 불러올 때 대신 넣을 레이어
    벡터 — d 경로(M L C Q Z · 절대 좌표 · shift 는 경로의 위쪽 빈 높이) 또는 net {v: [[x, y, 둥글기, 끝모양]], g: [[시작, 끝]], fill 1이면 닫힌 면}
    c   자식 목록
"""
import base64
import html as _html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import envtools                                              # noqa: E402 — Chrome 탐지 · 공용 인자 · LF 쓰기 (Windows · macOS 공통)

FONT = "Noto Sans KR"          # Figma MCP 실행 환경에 있는 한글 글꼴. Pretendard는 없다.
FONT_LINK = ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
             'family=Noto+Sans+KR:wght@400;500;700&family=Poppins:wght@700&display=block">')      # Poppins = 번호 글꼴
CHUNK = 3000                   # 전송 SVG의 글자 칸 하나에 싣는 길이
FONT_FAIL = ("[ERROR] 웹폰트 %s 로드 실패 — 대체 글꼴로 잰 값은 Figma 배치와 불일치하므로 중단\n"
             "  원인 후보: 인터넷 연결 단절 · fonts.googleapis.com / fonts.gstatic.com 차단(방화벽 · 프록시 · 보안 프로그램) · 느린 회선(가상 시간 %dms 안 미도착)\n"
             "  조치: 연결 확인 뒤 재실행 · 환경 점검 명령 %s scripts/doctor.py")

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass


def find_chrome():
    """Chrome(없으면 Edge · Chromium) 실행 파일을 찾는다. CHROME_PATH 환경 변수가 우선이다. 탐지 순서는 envtools.py (Windows · macOS 공통)."""
    return envtools.find_chrome(required=True)


def run_in_chrome(page_html, *, width=2800, height=1800, budget=20000, timeout=180):
    """페이지를 헤드리스로 열어 <pre id="figma-out"> 에 담긴 JSON 을 돌려준다.

    페이지 안 스크립트가 일을 마치면 <pre id="figma-out">{...}</pre> 를 body 에 붙여야 한다.
    사용자의 Chrome 프로필을 건드리지 않도록 임시 프로필을 쓰고, 끝나면 지운다(Chrome 이 파일을 쥐고 있어도 오류 없이 넘어간다).
    결과의 font 가 false 면(웹폰트 Noto Sans KR 을 불러오지 못함) 대체 글꼴로 잰 값이라 멈춘다.
    """
    chrome = find_chrome()
    tmp = tempfile.mkdtemp(prefix="figma_kit_")
    try:
        page = Path(tmp) / "page.html"
        envtools.write_text(page, page_html)
        cmd = [chrome] + envtools.CHROME_BASE + [
            "--force-device-scale-factor=1",
            "--user-data-dir=" + str(Path(tmp) / "profile"),
            "--window-size=%d,%d" % (width, height),
            "--virtual-time-budget=%d" % budget, "--dump-dom", page.resolve().as_uri()]
        try:
            res = subprocess.run(cmd, capture_output=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            sys.exit("[ERROR] 헤드리스 Chrome 시간 초과 — %d초 안에 미종료" % timeout)
        dom = res.stdout.decode("utf-8", errors="replace")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    m = re.search(r'<pre id="figma-out"[^>]*>(.*?)</pre>', dom, re.S)
    if not m:
        tail = res.stderr.decode("utf-8", "replace").strip().splitlines()[-3:]
        sys.exit("[ERROR] 측정 결과 읽기 실패 — 인터넷 연결(글꼴 · 라이브러리 CDN) 확인 필요\n  " + "\n  ".join(tail))
    data = json.loads(_html.unescape(m.group(1)))
    if isinstance(data, dict) and data.get("error"):
        sys.exit("[ERROR] " + str(data["error"]))
    if isinstance(data, dict) and data.get("font") is False:
        sys.exit(FONT_FAIL % (FONT, budget, envtools.python_word()))
    return data


def count_layers(tree):
    """레이어 나무의 종류별 수 — Figma 조립 결과와 대조한다."""
    out = {}

    def walk(n):
        out[n["t"]] = out.get(n["t"], 0) + 1
        for c in n.get("c", []):
            walk(c)

    for n in tree:
        walk(n)
    return out


def write_payload(path, name, tree, into=False):
    """레이어 나무를 전송 SVG 로 쓴다. into=True 면 페이지가 아니라 섹션 안에 놓을 것(자리도 섹션 기준)."""
    raw = json.dumps({"name": name, "tree": tree, "into": 1 if into else 0}, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    b64 = base64.b64encode(raw).decode("ascii")
    parts = [b64[i:i + CHUNK] for i in range(0, len(b64), CHUNK)]
    rows = ['<text id="c%04d" x="8" y="%d" font-family="Inter" font-size="8" fill="#999999">%s</text>'
            % (i, 20 + i * 12, p) for i, p in enumerate(parts)]
    height = 40 + len(parts) * 12
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="640" height="%d" viewBox="0 0 640 %d">\n'
           '<rect id="payload-bg" x="0" y="0" width="640" height="%d" fill="#FFFFFF"/>\n'
           '<g id="payload">\n%s\n</g>\n</svg>\n') % (height, height, height, "\n".join(rows))
    envtools.write_text(path, svg)
    return {"file": Path(path).as_posix(), "bytes": len(svg.encode("utf-8")), "chunks": len(parts), "layers": count_layers(tree)}


# ---------------------------------------------------------------- 미리보기(올리기 전에 눈으로 보는 SVG)

def _esc(s):
    return _html.escape(str(s), quote=True)


def _rgba(h):
    if not h:
        return "none", 1
    return h[:7], (int(h[7:9], 16) / 255 if len(h) == 9 else 1)


def _net_path(net):
    v = net["v"]
    if net.get("fill"):
        return "M " + " L ".join("%.1f %.1f" % (q[0], q[1]) for q in v) + " Z"
    pts = [v[net["g"][0][0]]] + [v[b] for _a, b in net["g"]]
    out = ["M %.1f %.1f" % (pts[0][0], pts[0][1])]
    for i in range(1, len(pts)):
        x, y, rad = pts[i][0], pts[i][1], pts[i][2]
        if rad and i < len(pts) - 1:
            px, py = pts[i - 1][0], pts[i - 1][1]
            nx, ny = pts[i + 1][0], pts[i + 1][1]
            d1 = max(abs(x - px) + abs(y - py), 0.01)
            d2 = max(abs(nx - x) + abs(ny - y), 0.01)
            r = min(rad, d1 / 2, d2 / 2)
            out.append("L %.1f %.1f Q %.1f %.1f %.1f %.1f" % (
                x - (x - px) / d1 * r, y - (y - py) / d1 * r, x, y, x + (nx - x) / d2 * r, y + (ny - y) / d2 * r))
        else:
            out.append("L %.1f %.1f" % (x, y))
    return " ".join(out)


def preview_svg(tree, pad=40):
    """레이어 나무를 미리보기 SVG 로 그린다. 자동 레이아웃 프레임은 잰 자리(x, y)를 그대로 쓴다."""
    out, box = [], [0, 0]

    def walk(n, ox, oy):
        x, y = ox + n.get("x", 0), oy + n.get("y", 0)
        w, h = n.get("w", 0), n.get("h", 0)
        box[0], box[1] = max(box[0], x + w), max(box[1], y + h)
        fill, fo = _rgba(n.get("f"))
        st = n.get("s") or [None, 0]
        sc, so = _rgba(st[0])
        sw = st[1] if len(st) > 1 else 0
        dash = st[3] if len(st) > 3 and st[3] else None
        attr = 'fill="%s" fill-opacity="%.3f" stroke="%s" stroke-opacity="%.3f" stroke-width="%s"%s' % (
            fill, fo, sc, so, sw, ' stroke-dasharray="%s"' % " ".join(map(str, dash)) if dash else "")
        t = n["t"]
        if t in ("F", "SEC"):
            r = n.get("r") or 0
            r = r[0] if isinstance(r, list) else r
            if n.get("sb"):
                out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%s" fill="%s" fill-opacity="%.3f"/>'
                           % (x, y, w, h, r, fill, fo))
                tb, rb, bb, lb = n["sb"]
                for on, x1, y1, x2, y2 in ((tb, x, y, x + w, y), (rb, x + w, y, x + w, y + h),
                                           (bb, x, y + h, x + w, y + h), (lb, x, y, x, y + h)):
                    if on:
                        out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%s"/>'
                                   % (x1, y1, x2, y2, sc, on))
            else:
                out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%s" %s/>' % (x, y, w, h, r, attr))
        elif t == "E":
            out.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" %s/>' % (x + w / 2, y + h / 2, w / 2, h / 2, attr))
        elif t == "V":
            d = n.get("d") or _net_path(n["net"])
            mk = ' marker-end="url(#ar)"' if n.get("net") and n["net"]["v"][-1][3] else ""
            out.append('<path transform="translate(%.1f %.1f)" d="%s" %s%s/>' % (x, y - n.get("shift", 0), d, attr, mk))
        elif t == "T":
            z, lh = n["z"], n.get("lh") or n["z"] * 1.5
            lines = n["tx"].split("\n")
            anchor = {"C": "middle", "R": "end"}.get(n.get("ta"), "start")
            tx = x + (w / 2 if anchor == "middle" else w if anchor == "end" else 0)
            for i, line in enumerate(lines):
                out.append('<text x="%.1f" y="%.1f" font-family="%s" font-size="%s" font-weight="%s" fill="%s" text-anchor="%s" xml:space="preserve">%s</text>'
                           % (tx, y + lh * i + lh / 2 + z * 0.36, FONT, z, n.get("fw", 400), n.get("k", "#000000"), anchor, _esc(line)))
        elif t == "S":
            out.append('<g transform="translate(%.1f %.1f)">%s</g>' % (x, y, n.get("svg", "")))
        elif t == "I":
            out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#EEEEEE" stroke="#CCCCCC"/>' % (x, y, w, h))
        for c in n.get("c", []):
            walk(c, x, y)

    for n in tree:
        walk(n, pad, pad)
    w, h = box[0] + pad, box[1] + pad
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">'
            '<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
            '<path d="M0 0 L10 5 L0 10 Z" fill="context-stroke"/></marker></defs>'
            '<rect width="100%%" height="100%%" fill="#F7F7F5"/>%s</svg>') % (w, h, w, h, "".join(out))
