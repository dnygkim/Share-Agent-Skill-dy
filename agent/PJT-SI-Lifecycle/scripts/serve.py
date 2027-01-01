#!/usr/bin/env python3
"""산출물 폴더 로컬 미리보기 서버 (내부용) — 챗봇 SB 출력 · 퍼블리싱 화면(G-3 테스트 대상) · 모듈 스크립트를 쓰는 디자인 시안(taste-skill 키트 화면) 등.

사용 (리포 루트 기준 · macOS 는 python3):
  python scripts/serve.py                        # ~/Downloads/SB_챗봇 (환경변수 CHATBOT_OUT 으로 변경) → http://127.0.0.1:8765/
  python scripts/serve.py --dir 폴더 --port 8765
  python scripts/serve.py --dir 폴더 --port 0     # 빈 포트 자동 선택 — 출력한 주소 사용

모듈 스크립트(<script type="module">)를 쓰는 화면은 파일을 바로 열면(file://) 브라우저가 그 스크립트를 막는다 — 이 서버로 연 주소에서 본다.
스크립트 · 스타일의 파일 종류(MIME)는 OS 설정과 무관하게 고정한다(Windows 는 레지스트리 값에 따라 .js 가 text/plain 으로 나갈 수 있다).

멈출 때는 Ctrl+C. 127.0.0.1 에만 연다(같은 PC 에서만 접속). 표준 라이브러리만 사용 · Python 3.9 호환.
"""
import argparse
import http.server
import os
import socketserver
import sys


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import envtools                                          # 파일 종류(MIME) 표를 함께 쓴다
    TYPES = dict(envtools.STATIC_TYPES)
except Exception:                                            # 이 파일만 따로 떼어 쓸 때
    TYPES = {".js": "text/javascript", ".mjs": "text/javascript", ".css": "text/css", ".json": "application/json", ".svg": "image/svg+xml"}


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = dict(http.server.SimpleHTTPRequestHandler.extensions_map, **TYPES)


class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    allow_reuse_address = True
    daemon_threads = True


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description="산출물 폴더 로컬 미리보기 서버 (내부용 · 127.0.0.1 전용 · 종료 Ctrl+C)")
    ap.add_argument("--dir", default=os.environ.get("CHATBOT_OUT", "~/Downloads/SB_챗봇"),
                    help="보여 줄 폴더 (기본: 환경변수 CHATBOT_OUT 또는 ~/Downloads/SB_챗봇)")
    ap.add_argument("--port", type=int, default=8765, help="포트 (기본 8765 · 0 = 빈 포트 자동 선택)")
    args = ap.parse_args(argv)
    folder = os.path.expanduser(args.dir)
    if not os.path.isdir(folder):
        sys.stderr.write("[ERROR] 폴더 미발견: %s — --dir 또는 환경변수 CHATBOT_OUT 으로 지정 필요\n" % folder)
        return 2
    os.chdir(folder)
    try:
        httpd = Server(("127.0.0.1", args.port), Handler)
    except OSError as e:
        sys.stderr.write("[ERROR] 포트 %d 사용 불가 — %s · --port 0 = 빈 포트 자동 선택\n" % (args.port, e))
        return 2
    with httpd:
        port = httpd.server_address[1]
        print("미리보기 주소 http://127.0.0.1:%d/ · 폴더 %s · 종료 Ctrl+C" % (port, folder))
        sys.stdout.flush()
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("서버 종료")
    return 0


if __name__ == "__main__":
    sys.exit(main())
