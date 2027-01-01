#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""헤드리스 Chrome 원격 조종(DevTools 프로토콜)으로 웹 화면을 찍는다 — 표준 라이브러리만 쓴다 (Windows · macOS 공통).

사용:
    python scripts/chrome_cdp.py "https://example.com/" --out "폴더" [--view pc|mobile] [--long 3200] [--keep-layers]

--screenshot 으로 한 번 찍는 방식과 다른 점
  · 화면을 가리는 층(쿠키 안내 · 뉴스레터 팝업 · 국가 선택 창 · 상담 버튼)을 숨기고 찍는다 — 누르거나 동의하지 않고 화면에서만 감춘다
  · 긴 화면은 한 화면씩 내려가며 찍어 이어 붙인다 — 화면 높이(100vh)에 맞춘 첫 화면이 늘어나지 않고,
    스크롤에 맞춰 나타나는 구역도 보이는 상태로 찍힌다. 따라오는 머리 · 떠 있는 막대는 한 번만 나오게 가린다
  · 아래로 한 번 훑어 늦게 불러오는 이미지를 채운 뒤 찍는다
  · 모바일 폭(390 · 터치 · 2배)으로도 찍는다 — 폭에 따라 바뀌는 반응형 화면만. 기기를 가려 다른 주소로 보내는 사이트는 받은 이미지를 쓴다

사용자의 Chrome 프로필은 건드리지 않는다(임시 프로필 · 끝나면 삭제). 브라우저 이름(User-Agent)은 바꾸지 않는다 — 자동 접속을 막는 사이트는
막힌 화면이 그대로 찍히므로 캡처 이미지를 받아 쓴다. 쓰는 곳: scripts/design_track.py ref add.
"""
import argparse
import base64
import json
import os
import re
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

sys.path.insert(0, str(Path(__file__).resolve().parent))
import envtools                                              # Chrome 탐지 · 공용 인자

VIEW = {"pc": (1440, 900, 1, False), "mobile": (390, 844, 2, True)}     # 폭 · 높이 · 배율 · 터치
LOAD_WAIT = 25           # 화면을 다 불러올 때까지 기다리는 한도(초)
SETTLE = 3.0             # 불러온 뒤 늦게 뜨는 팝업을 기다리는 시간(초)

# 화면을 가리는 층 숨기기 + 스크롤 잠금 풀기. 한 번 넣으면 0.2초마다 다시 돌아 늦게 뜨는 팝업도 숨긴다.
# 숨기는 것: 열린 dialog · aria-modal · 이름에 쿠키/팝업류 낱말이 있는 고정 층 · 쌓임 순서(z-index) 10 이상인 고정 층.
# 남기는 것: 위에 붙은 머리 · 알림 띠, header · nav, 아래 탭 줄(짧은 글자의 링크 3개 이상), 화면 요소의 절반 이상을 담은 틀(본문 틀).
HIDE_JS = r"""
(function () {
  if (window.__dtHide) { return window.__dtHide(); }
  var NAME = /cookie|consent|gdpr|onetrust|usercentrics|newsletter|subscribe|signup|popup|pop-up|modal|overlay|backdrop|lightbox|klaviyo|privy|attentive|geoip|geo-ip|country|locale|region|chat|intercom|zendesk|launcher|accessib|userway/i;
  var COOKIE = /cookie|consent|gdpr|onetrust|usercentrics/i;
  var hidden = 0;
  function len(el) { return (el.innerText || '').length; }
  function hide(el) {
    if (el.style.getPropertyValue('display') !== 'none') { el.style.setProperty('display', 'none', 'important'); hidden++; }
  }
  function scan(root, nodes) {
    var all = root.querySelectorAll('*');
    for (var i = 0; i < all.length; i++) {
      var el = all[i];
      if (el.shadowRoot) { scan(el.shadowRoot, nodes); }
      var cs = getComputedStyle(el);
      if (cs.display === 'none') { continue; }
      var tag = el.tagName.toLowerCase();
      var modal = (tag === 'dialog' && el.open) || el.getAttribute('aria-modal') === 'true';
      if (cs.position !== 'fixed' && !modal) { continue; }
      var label = tag + ' ' + (el.id || '') + ' ' + (typeof el.className === 'string' ? el.className : '');
      var cookie = COOKIE.test(label);
      var r = el.getBoundingClientRect();
      var top = r.top <= 4 && r.height <= 240 && r.width >= innerWidth * 0.6;
      var bar = r.bottom >= innerHeight - 4 && r.height <= 120 && r.width >= innerWidth * 0.9 && el.querySelectorAll('a,button').length >= 3 && len(el) < 80;
      if (!cookie && !modal && (top || bar || tag === 'header' || tag === 'nav' || (el.closest && el.closest('header')))) { continue; }
      if (el.getElementsByTagName('*').length > nodes * 0.5) { continue; }
      var z = parseInt(cs.zIndex, 10);
      if (modal || NAME.test(label) || (!isNaN(z) && z >= 10)) { hide(el); }
    }
  }
  function unlock(el) {
    if (!el) { return; }
    var cs = getComputedStyle(el);
    if (cs.overflowY === 'hidden' || cs.overflowY === 'clip') { el.style.setProperty('overflow-y', 'visible', 'important'); }
    if (el === document.body && cs.position === 'fixed') { el.style.setProperty('position', 'static', 'important'); }
  }
  window.__dtHide = function () {
    try {
      scan(document, Math.max(document.body.getElementsByTagName('*').length, 1));
      unlock(document.documentElement);
      unlock(document.body);
    } catch (e) {}
    return hidden;
  };
  setInterval(window.__dtHide, 200);
  return window.__dtHide();
})()
"""

# 아래로 한 번 훑어 늦게 불러오는 이미지 · 나타나는 효과를 채우고 맨 위로 돌아온다. 돌려주는 값 = 문서 높이.
SCROLL_JS = r"""
(async function (max, step) {
  function full() { return Math.max(document.documentElement.scrollHeight, document.body ? document.body.scrollHeight : 0); }
  function rest(ms) { return new Promise(function (ok) { setTimeout(ok, ms); }); }
  for (var y = 0; y < Math.min(full(), max); y += step) { window.scrollTo({ top: y, behavior: 'instant' }); await rest(220); }
  window.scrollTo({ top: 0, behavior: 'instant' });
  await rest(600);
  return full();
})(__MAX__, __STEP__)
"""


# 긴 화면을 한 화면씩 찍을 때 따라오는 층 가리기(자리는 남기고 보이지만 않게). k = 조각 번호.
#   k = 0  : 아래에 붙어 떠 있는 층(탭 줄 · 구매 막대)만 가린다 — 이어 붙이면 화면 중간에 끼기 때문
#   k >= 1 : 고정(fixed) 층 전부 + 위에 붙어 따라오는(sticky) 머리를 가린다 — 조각마다 되풀이되지 않게
# 돌려주는 값 = 가린 층 수.
TILE_JS = r"""
(function (k) {
  if (!window.__dtStuck) {
    window.__dtStuck = [];
    var all = document.querySelectorAll('body *');
    for (var i = 0; i < all.length; i++) {
      var p = getComputedStyle(all[i]).position;
      if (p === 'fixed' || p === 'sticky') { window.__dtStuck.push([all[i], p]); }
    }
  }
  var n = 0;
  for (var j = 0; j < window.__dtStuck.length; j++) {
    var el = window.__dtStuck[j][0], pos = window.__dtStuck[j][1];
    el.style.removeProperty('visibility');
    var r = el.getBoundingClientRect();
    if (r.width === 0 || r.height === 0) { continue; }
    var off = k === 0 ? (pos === 'fixed' && r.top > innerHeight / 2)
                      : (pos === 'fixed' || (r.top <= 4 && r.height <= 240));
    if (off) { el.style.setProperty('visibility', 'hidden', 'important'); n++; }
  }
  return n;
})(__K__)
"""

# y 까지 내려가 잠깐 기다린 뒤 실제로 내려간 위치를 돌려준다(문서 끝에서는 덜 내려간다).
GOTO_JS = r"""
(async function (y) {
  window.scrollTo({ top: y, behavior: 'instant' });
  await new Promise(function (ok) { setTimeout(ok, 450); });
  return Math.round(window.scrollY);
})(__Y__)
"""

# 이어 붙인 화면의 이미지가 다 그려질 때까지 기다린다.
READY_JS = r"""
Promise.all(Array.prototype.map.call(document.images, function (im) {
  return im.decode ? im.decode().catch(function () {}) : null;
})).then(function () { return document.images.length; })
"""


class _Ws:
    """DevTools 프로토콜용 최소 웹소켓 — 글자 프레임 보내기 · 받기(조각 프레임 · 핑 포함)."""

    def __init__(self, url, timeout=20):
        m = re.match(r"^ws://([^/:]+):(\d+)(/.*)$", url)
        if not m:
            raise RuntimeError("웹소켓 주소 형식 불일치: %s" % url)
        host, port, path = m.group(1), int(m.group(2)), m.group(3)
        self.sock = socket.create_connection((host, port), timeout=timeout)
        key = base64.b64encode(os.urandom(16)).decode("ascii")
        self.sock.sendall(("GET %s HTTP/1.1\r\nHost: %s:%d\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                           "Sec-WebSocket-Key: %s\r\nSec-WebSocket-Version: 13\r\n\r\n" % (path, host, port, key)).encode("ascii"))
        self.buf = bytearray()
        while b"\r\n\r\n" not in self.buf:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise ConnectionError("웹소켓 연결 실패")
            self.buf.extend(chunk)
        head, _, rest = bytes(self.buf).partition(b"\r\n\r\n")
        if b" 101 " not in head.split(b"\r\n", 1)[0] + b" ":
            raise ConnectionError("웹소켓 연결 거부: %s" % head.split(b"\r\n", 1)[0].decode("ascii", "replace"))
        self.buf = bytearray(rest)
        self.parts, self.events, self.next_id = [], [], 0

    def _need(self, n):
        while len(self.buf) < n:
            chunk = self.sock.recv(1 << 16)
            if not chunk:
                raise ConnectionError("웹소켓 연결 끊김")
            self.buf.extend(chunk)

    def _frame(self):
        """프레임 하나. 다 오기 전에 시간이 끝나도 받은 만큼은 버퍼에 남아 다음 호출이 이어 받는다."""
        self._need(2)
        b1, b2 = self.buf[0], self.buf[1]
        n, pos = b2 & 0x7F, 2
        if n == 126:
            self._need(4)
            n, pos = struct.unpack(">H", bytes(self.buf[2:4]))[0], 4
        elif n == 127:
            self._need(10)
            n, pos = struct.unpack(">Q", bytes(self.buf[2:10]))[0], 10
        masked = bool(b2 & 0x80)
        if masked:
            pos += 4
        self._need(pos + n)
        data = bytes(self.buf[pos:pos + n])
        if masked:
            mask = bytes(self.buf[pos - 4:pos])
            data = bytes(c ^ mask[i % 4] for i, c in enumerate(data))
        del self.buf[:pos + n]
        return bool(b1 & 0x80), b1 & 0x0F, data

    def _send(self, op, payload):
        n, mask = len(payload), os.urandom(4)
        head = bytes([0x80 | op])
        if n < 126:
            head += bytes([0x80 | n])
        elif n < 65536:
            head += bytes([0x80 | 126]) + struct.pack(">H", n)
        else:
            head += bytes([0x80 | 127]) + struct.pack(">Q", n)
        key = (mask * (n // 4 + 1))[:n]                         # 큰 본문(이어 붙일 이미지)도 한 번에 가린다
        self.sock.sendall(head + mask + (int.from_bytes(payload, "big") ^ int.from_bytes(key, "big")).to_bytes(n, "big"))

    def recv(self, timeout):
        """메시지 하나(dict). 시간 안에 오지 않으면 None."""
        end = time.time() + timeout
        while True:
            left = end - time.time()
            if left <= 0:
                return None
            self.sock.settimeout(left)
            try:
                fin, op, data = self._frame()
            except socket.timeout:
                return None
            if op == 8:
                raise ConnectionError("웹소켓 연결 종료")
            if op == 9:
                self._send(10, data)
                continue
            if op == 10:
                continue
            self.parts.append(data)
            if fin:
                text, self.parts = b"".join(self.parts).decode("utf-8", "replace"), []
                return json.loads(text)

    def call(self, method, params=None, timeout=60):
        self.next_id += 1
        mid = self.next_id
        self._send(1, json.dumps({"id": mid, "method": method, "params": params or {}}).encode("utf-8"))
        end = time.time() + timeout
        while True:
            msg = self.recv(end - time.time())
            if msg is None:
                raise TimeoutError("%s 응답 시간 초과" % method)
            if msg.get("id") == mid:
                if "error" in msg:
                    raise RuntimeError("%s 오류: %s" % (method, msg["error"].get("message")))
                return msg.get("result") or {}
            if "method" in msg:
                self.events.append(msg)

    def wait_event(self, name, timeout):
        end = time.time() + timeout
        while True:
            for i, e in enumerate(self.events):
                if e.get("method") == name:
                    del self.events[:i + 1]
                    return True
            msg = self.recv(end - time.time())
            if msg is None:
                return False
            if "method" in msg:
                self.events.append(msg)

    def close(self):
        try:
            self.sock.close()
        except OSError:
            pass


def _port(profile, proc, wait=25):
    """Chrome 이 프로필 폴더에 적는 원격 조종 포트."""
    f = Path(profile) / "DevToolsActivePort"
    end = time.time() + wait
    while time.time() < end:
        if proc.poll() is not None:
            raise RuntimeError("Chrome 즉시 종료(종료 코드 %s)" % proc.returncode)
        try:
            line = f.read_text(encoding="utf-8").splitlines()[0].strip()
            if line.isdigit():
                return int(line)
        except (OSError, IndexError):
            pass
        time.sleep(0.2)
    raise RuntimeError("Chrome 원격 조종 포트 미수신")


def _page_ws(port, wait=10):
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))     # 프록시 설정이 있어도 내 PC 주소는 바로 연다
    end = time.time() + wait
    while True:
        try:
            with opener.open("http://127.0.0.1:%d/json/list" % port, timeout=5) as r:
                pages = [t for t in json.loads(r.read().decode("utf-8")) if t.get("type") == "page" and t.get("webSocketDebuggerUrl")]
            if pages:
                return pages[0]["webSocketDebuggerUrl"]
        except (OSError, ValueError):
            pass
        if time.time() > end:
            raise RuntimeError("Chrome 화면 탭 미발견")
        time.sleep(0.2)


def _fmt(path):
    """저장할 파일 이름의 확장자 → 캡처 형식(png · jpeg · webp)."""
    ext = Path(path).suffix.lower()
    return "jpeg" if ext in (".jpg", ".jpeg") else "webp" if ext == ".webp" else "png"


def _grab(ws, clip=None, beyond=False, fmt="png"):
    """화면을 찍어 base64 글자로 돌려준다(기본 PNG). clip 이 없으면 지금 보이는 화면."""
    params = {"format": fmt}
    if fmt != "png":
        params["quality"] = 90
    if clip:
        params.update({"clip": clip, "captureBeyondViewport": bool(beyond)})
    data = ws.call("Page.captureScreenshot", params, timeout=90).get("data") or ""
    if not data:
        raise RuntimeError("캡처 결과 0바이트")
    return data


def _save(out, data):
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_bytes(base64.b64decode(data))


def _stitch(ws, js, tiles, w, out):
    """화면 조각(base64 PNG · 위에서 잘라 낼 높이 · 쓸 높이)을 Chrome 안에서 세로로 이어 붙여 한 장으로 저장한다."""
    parts = ['<div style="height:%dpx;overflow:hidden"><img alt="" src="data:image/png;base64,%s" style="display:block;width:%dpx;margin-top:-%dpx"></div>'
             % (keep, data, w, crop) for data, crop, keep in tiles]
    page = '<!DOCTYPE html><html><body style="margin:0;background:#fff">' + "".join(parts) + "</body></html>"
    ws.events = []
    ws.call("Page.navigate", {"url": "about:blank"})
    ws.wait_event("Page.loadEventFired", 10)
    frame = ws.call("Page.getFrameTree")["frameTree"]["frame"]["id"]
    ws.call("Page.setDocumentContent", {"frameId": frame, "html": page}, timeout=120)
    js(READY_JS, wait=60)
    total = sum(keep for _, _, keep in tiles)
    _save(out, _grab(ws, {"x": 0, "y": 0, "width": w, "height": total, "scale": 1}, True, _fmt(out)))
    return total


def capture(chrome, url, first, long=None, view="pc", long_max=3200, layers=True, scale=None):
    """주소를 열어 첫 화면(first)과 긴 화면(long · 높이 long_max 까지)을 저장한다 — 형식은 파일 이름의 확장자(.png · .jpg · .webp).

    돌려주는 값: {"height": 문서 높이, "long_height": 찍은 긴 화면 높이, "hidden": 숨긴 층 수}. 실패하면 예외 —
    부르는 쪽이 한 번 찍기 방식으로 돌아가거나 캡처 이미지를 받는다. layers=False 면 가리는 층을 숨기지 않는다.
    first 가 None 이면 첫 화면은 저장하지 않는다. scale 을 주면 그 배율로 찍는다(기본: 화면 종류의 배율 — pc 1 · mobile 2).
    """
    w, h, scale0, touch = VIEW[view]
    scale = scale or scale0
    tmp = tempfile.mkdtemp(prefix="pjt-cdp-")
    proc, ws = None, None
    try:
        profile = Path(tmp) / "profile"
        cmd = [str(chrome)] + envtools.CHROME_BASE + ["--remote-debugging-port=0", "--user-data-dir=" + str(profile),
                                                     "--window-size=%d,%d" % (max(w, 500), h), "about:blank"]
        proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        ws = _Ws(_page_ws(_port(profile, proc)))

        def js(expr, wait=40):
            r = ws.call("Runtime.evaluate", {"expression": expr, "awaitPromise": True, "returnByValue": True}, timeout=wait)
            if r.get("exceptionDetails"):
                raise RuntimeError("화면 스크립트 오류: %s" % (r["exceptionDetails"].get("text") or ""))
            return (r.get("result") or {}).get("value")

        ws.call("Page.enable")
        ws.call("Emulation.setDeviceMetricsOverride", {"width": w, "height": h, "deviceScaleFactor": scale, "mobile": touch})
        if touch:
            ws.call("Emulation.setTouchEmulationEnabled", {"enabled": True})
        nav = ws.call("Page.navigate", {"url": url})
        if nav.get("errorText"):
            raise RuntimeError("주소 열기 실패: %s" % nav["errorText"])
        ws.wait_event("Page.loadEventFired", LOAD_WAIT)
        time.sleep(SETTLE)
        if layers:
            js(HIDE_JS)
        height = int(js(SCROLL_JS.replace("__MAX__", str(int(long_max))).replace("__STEP__", str(int(h * 0.8)))) or h)
        hidden = int(js(HIDE_JS) or 0) if layers else 0
        time.sleep(0.3)
        shot = _grab(ws)
        if first:
            _save(first, shot if _fmt(first) == "png" else _grab(ws, fmt=_fmt(first)))
        full = 0
        if long:
            total = max(h, min(height, int(long_max)))
            if js(TILE_JS.replace("__K__", "0")):               # 아래에 떠 있는 층이 있었다 — 그것만 가린 첫 조각을 다시 찍는다
                shot = _grab(ws)
            tiles, y, k = [(shot, 0, min(h, total))], h, 1
            while y < total:
                at = int(js(GOTO_JS.replace("__Y__", str(y))) or 0)
                crop = max(0, y - at)                           # 문서 끝이라 덜 내려간 만큼 조각의 위를 잘라 낸다
                keep = min(h - crop, total - y)
                if keep <= 0:
                    break
                js(TILE_JS.replace("__K__", str(k)))
                tiles.append((_grab(ws), crop, keep))
                y, k = y + keep, k + 1
            full = _stitch(ws, js, tiles, w, long)
        return {"height": height, "long_height": full, "hidden": hidden}
    finally:
        if ws:
            try:
                ws.call("Browser.close", timeout=5)
            except Exception:
                pass
            ws.close()
        if proc:
            try:
                proc.wait(timeout=8)
            except subprocess.TimeoutExpired:
                proc.kill()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    pass
        shutil.rmtree(tmp, ignore_errors=True)


def main(argv=None):
    ap = argparse.ArgumentParser(description="헤드리스 Chrome 원격 조종으로 웹 화면 찍기 — 가리는 층을 숨긴 첫 화면 · 긴 화면")
    ap.add_argument("url", help="http:// · https:// 주소")
    ap.add_argument("--out", required=True, help="저장할 폴더 — first.png · long.png")
    ap.add_argument("--view", choices=sorted(VIEW), default="pc", help="pc(1440 × 900) · mobile(390 × 844 · 2배)")
    ap.add_argument("--long", type=int, default=3200, help="긴 화면 높이 한도(기본 3200)")
    ap.add_argument("--keep-layers", action="store_true", help="가리는 층(쿠키 안내 · 팝업)을 숨기지 않고 찍기")
    args = ap.parse_args(argv)
    if not re.match(r"^https?://", args.url, re.I):
        print("[ERROR] http:// · https:// 주소만 지원: %s" % args.url, file=sys.stderr)
        return 2
    chrome = envtools.find_chrome(required=True)
    out = Path(args.out)
    try:
        info = capture(chrome, args.url, out / "first.png", out / "long.png", view=args.view, long_max=args.long, layers=not args.keep_layers)
    except Exception as e:
        print("[ERROR] 캡처 실패 — %s" % (str(e) or e.__class__.__name__), file=sys.stderr)
        return 1
    print("[캡처] %s → %s — 문서 높이 %d · 긴 화면 %d · 숨긴 층 %d" % (args.url, out, info["height"], info["long_height"], info["hidden"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
