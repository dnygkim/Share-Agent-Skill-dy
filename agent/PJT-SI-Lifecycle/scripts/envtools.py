#!/usr/bin/env python3
"""실행 환경 탐지 — Node · npx · Sass · Chrome 을 Windows · macOS · Linux 에서 같은 순서로 찾는다. 표준 라이브러리만 쓴다.

design_track.py · publish_track.py · figma_kit.py · doctor.py 가 함께 쓴다. 어느 OS든 찾는 순서는 같다.
    ① 환경 변수로 지정한 경로  ② PATH  ③ 그 OS의 표준 설치 위치
PATH 에 없어도 표준 위치에 있으면 찾는다(Windows 의 사용자 영역 설치, macOS 의 Homebrew · nvm · volta · fnm).

    python scripts/envtools.py          찾은 도구를 한 줄씩 출력 (macOS 는 python3)

환경 변수: NODE(Node 실행 파일) · SASS(Sass 실행 명령 — 공백이 든 경로는 따옴표로 묶는다) ·
          CHROME_PATH(Chrome 계열 실행 파일 — macOS 는 .app 묶음 경로도 된다). Python 3.9 호환.

함께 쓰는 도우미
    write_text(path, text)      LF 고정 UTF-8 쓰기 — Path.write_text(newline=) 는 Python 3.10 부터라 쓰지 않는다
    nfc(s)                      파일 · 폴더 이름을 산출물에 글자로 적을 때의 정규화(macOS 의 자모 분리형 → 완성형)
    tool_env()                  Node 기반 명령(npx · sass)에 넘기는 환경 — 찾은 node 의 폴더를 PATH 맨 앞에 둔다
    CHROME_BASE · run_chrome()  헤드리스 Chrome 공용 인자 · 임시 프로필로 한 번 실행
    serve_folder(root)          폴더를 127.0.0.1 의 빈 포트로 열기 — 모듈 스크립트를 쓰는 화면을 재거나 찍을 때(file:// 에서는 브라우저가 막는다)
"""
import argparse
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

WIN = os.name == "nt"
MAC = sys.platform == "darwin"

# 헤드리스 Chrome 공용 인자. 임시 프로필(--user-data-dir) · 창 크기 · 배율 · 주소는 부르는 쪽이 붙인다.
# --use-mock-keychain · --password-store=basic 은 macOS 키체인 · Linux 키링 확인 창이 뜨지 않게 한다(Windows 에서는 뜻 없는 인자).
CHROME_BASE = ["--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check", "--hide-scrollbars",
               "--use-mock-keychain", "--password-store=basic"]


def python_word():
    """안내 문구에 적는 Python 명령 — Windows 는 python, 그 밖은 python3."""
    return "python" if WIN else "python3"


def nfc(s):
    """글자를 NFC(완성형)로. macOS 가 자모 분리형(NFD)으로 돌려주는 한글 파일 · 폴더 이름을 산출물에 글자로 적거나 서로 견줄 때 쓴다.

    파일을 여는 경로 값에는 쓰지 않는다 — 디스크에 있는 이름 그대로 열어야 한다.
    """
    return unicodedata.normalize("NFC", str(s))


def write_text(path, text, newline="\n"):
    """UTF-8 텍스트 쓰기. 줄바꿈은 LF 고정(newline="" 이면 글자에 든 줄바꿈 그대로).

    Path.write_text(newline=) 는 Python 3.10 부터 있다 — macOS 기본 Python 3.9 에서는 TypeError 라 이 도우미를 쓴다.
    """
    with open(path, "w", encoding="utf-8", newline=newline) as f:
        return f.write(text)


def _is_file(p):
    try:
        return bool(p) and Path(p).is_file()
    except (OSError, ValueError):
        return False


def _is_dir(p):
    try:
        return bool(p) and Path(p).is_dir()
    except (OSError, ValueError):
        return False


def _first(cands):
    return next((str(c) for c in cands if _is_file(c)), "")


def _version_key(name):
    """버전 폴더 이름(v20.11.1)만으로 만든 정렬 열쇠 — 경로의 다른 숫자(사용자 이름 등)는 보지 않는다."""
    return [int(x) for x in re.findall(r"\d+", str(name))][:4]


def _versions(base, pattern):
    """버전 폴더가 여럿인 설치(nvm · fnm)에서 높은 버전부터. pattern 의 첫 조각이 버전 폴더다(v*/bin/node)."""
    base = Path(os.path.expanduser(str(base)))
    if not _is_dir(base):
        return []
    head, _sep, rest = pattern.partition("/")
    try:
        dirs = [d for d in base.glob(head) if d.is_dir()]
    except OSError:
        return []
    dirs.sort(key=lambda d: _version_key(d.name), reverse=True)
    return [d.joinpath(*rest.split("/")) if rest else d for d in dirs]


def _env(name):
    return (os.environ.get(name) or "").strip().strip('"')


_NODE_CACHE = {}


def _node_ok(p):
    """그 경로의 node 가 실제로 도는가 — 버전 관리 도구의 연결 파일(shim)은 버전을 정하지 않았으면 파일은 있어도 실행에 실패한다."""
    try:
        r = subprocess.run([str(p), "--version"], capture_output=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        return False
    return r.returncode == 0 and bool(re.match(rb"\s*v?\d+\.\d+", r.stdout or b""))


def find_node():
    """Node 실행 파일 경로. 없으면 빈 문자열. 파일이 있어도 --version 에 답하지 않으면 다음 후보로 넘어간다."""
    key = (_env("NODE"), os.environ.get("PATH", ""))
    if key in _NODE_CACHE:
        return _NODE_CACHE[key]
    exe = "node.exe" if WIN else "node"
    cand = [_env("NODE"), shutil.which("node") or ""]
    home = Path.home()
    if WIN:
        for base in (_env("LOCALAPPDATA") and Path(_env("LOCALAPPDATA")) / "Programs" / "nodejs",
                     _env("PROGRAMFILES") and Path(_env("PROGRAMFILES")) / "nodejs",
                     _env("PROGRAMFILES(X86)") and Path(_env("PROGRAMFILES(X86)")) / "nodejs",
                     _env("NVM_SYMLINK") and Path(_env("NVM_SYMLINK")),
                     _env("LOCALAPPDATA") and Path(_env("LOCALAPPDATA")) / "Volta" / "bin",
                     home / "scoop" / "apps" / "nodejs" / "current",
                     home / "scoop" / "apps" / "nodejs-lts" / "current"):
            if base:
                cand.append(Path(base) / exe)
        if _env("APPDATA"):
            cand += [p / exe for p in _versions(Path(_env("APPDATA")) / "nvm", "v*")]
    else:
        cand += ["/opt/homebrew/bin/node", "/usr/local/bin/node", "/opt/local/bin/node",
                 home / ".volta" / "bin" / "node"]
        cand += _versions(home / ".nvm" / "versions" / "node", "v*/bin/node")
        for base in (home / "Library" / "Application Support" / "fnm", home / ".local" / "share" / "fnm", home / ".fnm"):
            cand += _versions(base / "node-versions", "v*/installation/bin/node")
        cand += [home / ".asdf" / "shims" / "node", home / ".local" / "share" / "mise" / "shims" / "node",
                 home / ".nodenv" / "shims" / "node", home / "n" / "bin" / "node", "/usr/bin/node", "/snap/bin/node"]
    got, seen = "", set()
    for c in cand:
        c = str(c) if c else ""
        if not c or c in seen:
            continue
        seen.add(c)
        if _is_file(c) and _node_ok(c):
            got = c
            break
    _NODE_CACHE[key] = got
    return got


def tool_env(node=None, base=None):
    """Node 기반 명령(npx · sass)에 넘기는 환경 — 찾은 node 의 폴더를 PATH 맨 앞에 붙인다.

    PATH 밖(nvm · Homebrew · 사용자 영역 설치)에서 node 를 찾았을 때, 첫 줄이 "#!/usr/bin/env node" 인 npx · sass 가
    "env: node: No such file or directory" 로 멈추지 않게 한다. node 가 없으면 환경을 그대로 돌려준다.
    """
    env = dict(os.environ if base is None else base)
    node = node or find_node()
    if node:
        d = str(Path(node).parent)
        parts = [p for p in env.get("PATH", "").split(os.pathsep) if p]
        if not parts or os.path.normcase(parts[0]) != os.path.normcase(d):
            env["PATH"] = os.pathsep.join([d] + parts)
    return env


def node_tool(name, node=None):
    """Node 와 함께 설치되는 명령(npx · npm)이나 전역 설치 명령(sass)의 경로. 없으면 빈 문자열."""
    names = [name + ".cmd", name + ".exe", name] if WIN else [name]
    for n in names:
        hit = shutil.which(n)
        if hit:
            return hit
    node = node or find_node()
    cand = []
    if node:
        cand += [Path(node).parent / n for n in names]
    if WIN and _env("APPDATA"):
        cand += [Path(_env("APPDATA")) / "npm" / n for n in names]
    if not WIN:
        cand += [Path(b) / name for b in ("/opt/homebrew/bin", "/usr/local/bin", "/opt/local/bin")]
        cand += [Path.home() / ".npm-global" / "bin" / name]
    return _first(cand)


def split_cmd(cmd):
    """실행 명령 글자를 조각으로 나눈다 — 공백이 든 경로는 따옴표로 묶은 대로 한 조각이 된다.

    Windows 는 역슬래시를 경로 글자로 그대로 둔다(posix=False). 따옴표 없이 적은 경로라도 그 파일이 있으면 통째로 한 조각이다.
    """
    if not isinstance(cmd, str):
        return [str(c) for c in cmd]
    whole = cmd.strip()
    if len(whole) >= 2 and whole[0] == whole[-1] and whole[0] in "\"'":
        whole = whole[1:-1]
    if _is_file(whole):
        return [whole]
    try:
        parts = shlex.split(cmd, posix=not WIN)
    except ValueError:                                       # 따옴표 짝이 맞지 않음 — 공백으로만 나눈다
        parts = cmd.split()
    out = []
    for p in parts:
        if len(p) >= 2 and p[0] == p[-1] and p[0] in "\"'":
            p = p[1:-1]
        if p:
            out.append(p)
    return out


def _resolve_first(parts, node=None):
    """명령의 첫 조각이 이름뿐이면(npx · sass) 찾은 경로로 바꾼다 — Windows 는 .cmd 까지 붙은 경로라야 실행된다."""
    parts = list(parts)
    if parts and not os.path.dirname(parts[0]) and not _is_file(parts[0]):
        hit = node_tool(parts[0], node)
        if hit:
            parts[0] = hit
    return parts


def find_sass(cmd=None, dirs=()):
    """Sass 컴파일러 실행 명령(리스트). 지정값 → SASS 환경 변수 → PATH · 전역 설치 → 프로젝트의 node_modules → npx(설치된 것만). 없으면 None.

    지정값 · SASS 는 명령 글자("npx sass")나 실행 파일 경로다. 실행할 때는 env=tool_env() 를 함께 넘긴다.
    """
    cmd = cmd or (os.environ.get("SASS") or "").strip()
    if cmd:
        return _resolve_first(split_cmd(cmd))
    hit = node_tool("sass")
    if hit:
        return [hit]
    names = ["sass.cmd", "sass"] if WIN else ["sass"]
    for d in list(dirs) + [Path.cwd()]:
        local = _first(Path(d) / "node_modules" / ".bin" / n for n in names)
        if local:
            return [local]
    npx = node_tool("npx")
    if npx:
        try:
            r = subprocess.run([npx, "--no-install", "sass", "--version"], capture_output=True, timeout=60, env=tool_env())
            if r.returncode == 0:
                return [npx, "--no-install", "sass"]
        except Exception:
            pass
    return None


def _app_exe(p):
    """macOS 의 .app 묶음 경로면 그 안의 실행 파일(Contents/MacOS/…)로 바꾼다. 그 밖에는 그대로."""
    if not p:
        return ""
    path = Path(p)
    if path.suffix.lower() != ".app" or not _is_dir(path):
        return str(p)
    macos = path / "Contents" / "MacOS"
    if _is_file(macos / path.stem):
        return str(macos / path.stem)
    try:
        for f in sorted(macos.iterdir()):
            if f.is_file() and os.access(str(f), os.X_OK):
                return str(f)
    except OSError:
        pass
    return ""


def find_chrome(required=False):
    """Chrome(없으면 Edge · Chromium) 실행 파일. CHROME_PATH 환경 변수가 우선이다(macOS 는 .app 묶음 경로도 받는다)."""
    cand = [_app_exe(_env("CHROME_PATH"))]
    if WIN:
        bases = [_env("PROGRAMFILES"), _env("PROGRAMFILES(X86)"), _env("LOCALAPPDATA")]
        for rel in (("Google", "Chrome", "Application", "chrome.exe"), ("Microsoft", "Edge", "Application", "msedge.exe"),
                    ("Chromium", "Application", "chrome.exe")):
            cand += [Path(b).joinpath(*rel) for b in bases if b]
    elif MAC:
        apps = ["/Applications", str(Path.home() / "Applications")]
        for app, exe in (("Google Chrome", "Google Chrome"), ("Microsoft Edge", "Microsoft Edge"), ("Chromium", "Chromium"),
                         ("Google Chrome Canary", "Google Chrome Canary"), ("Brave Browser", "Brave Browser")):
            cand += [Path(a) / (app + ".app") / "Contents" / "MacOS" / exe for a in apps]
    cand += [shutil.which(n) or "" for n in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome",
                                             "microsoft-edge", "msedge")]
    got = _first(cand)
    if not got and required:
        sys.exit("[ERROR] Chrome 미발견 — Chrome(또는 Edge) 설치 또는 CHROME_PATH 환경 변수에 실행 파일 경로 지정 필요")
    return got


def run_chrome(chrome, args, timeout=120):
    """헤드리스 Chrome 을 임시 프로필로 한 번 돌린다 — 사용자의 Chrome 프로필은 건드리지 않는다.

    CompletedProcess 를 돌려주고, 시간 안에 끝나지 않으면 None. 임시 프로필 폴더는 끝나면 지운다
    (Chrome 이 파일을 아직 쥐고 있어도 오류 없이 넘어간다).
    """
    tmp = tempfile.mkdtemp(prefix="pjt-chrome-")
    try:
        cmd = [str(chrome)] + CHROME_BASE + ["--user-data-dir=" + str(Path(tmp) / "profile")] + [str(a) for a in args]
        try:
            return subprocess.run(cmd, capture_output=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            return None
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def file_url(p):
    """파일 경로 → file:// 주소 (공백 · 한글이 있어도 열리게 인코딩)."""
    return Path(p).resolve().as_uri()


# 127.0.0.1 미리보기 서버가 내보내는 파일 종류(MIME). OS 설정을 따르면 Windows 는 레지스트리 값에 따라 .js 가 text/plain 으로 나갈 수 있고,
# 그러면 브라우저가 모듈 스크립트(<script type="module">)를 거부한다 — 스크립트 · 스타일 · 글꼴은 여기 값으로 고정한다.
STATIC_TYPES = {".js": "text/javascript", ".mjs": "text/javascript", ".css": "text/css", ".json": "application/json",
                ".svg": "image/svg+xml", ".wasm": "application/wasm", ".webp": "image/webp", ".avif": "image/avif",
                ".woff": "font/woff", ".woff2": "font/woff2"}
_SERVED = {}


def static_handler(quiet=True):
    """http.server 의 응답 클래스 — 파일 종류는 STATIC_TYPES 로 고정하고, quiet 면 접속 기록을 찍지 않는다."""
    import http.server

    class Handler(http.server.SimpleHTTPRequestHandler):
        extensions_map = dict(http.server.SimpleHTTPRequestHandler.extensions_map, **STATIC_TYPES)

        def log_message(self, fmt, *args):
            if not quiet:
                http.server.SimpleHTTPRequestHandler.log_message(self, fmt, *args)

    return Handler


def serve_folder(root):
    """폴더를 127.0.0.1 의 빈 포트로 연다(같은 PC 에서만 접속) — "http://127.0.0.1:{포트}/" 를 돌려준다.

    모듈 스크립트를 쓰는 화면을 헤드리스 Chrome 으로 재거나 찍을 때 쓴다(file:// 로 열면 브라우저가 모듈 스크립트를 막는다).
    같은 폴더는 한 번만 열고, 뒤에서 도는 스레드라 이 프로세스가 끝나면 함께 닫힌다.
    """
    import functools
    import http.server
    import threading
    folder = str(Path(root).resolve())
    key = os.path.normcase(folder)
    if key not in _SERVED:
        httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(static_handler(), directory=folder))
        httpd.daemon_threads = True
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        _SERVED[key] = "http://127.0.0.1:%d/" % httpd.server_address[1]
    return _SERVED[key]


def version_of(cmd, env=None):
    """명령의 --version 첫 줄. 실행하지 못하면 빈 문자열. Node 기반 명령은 env=tool_env() 를 넘긴다."""
    try:
        r = subprocess.run(list(cmd) + ["--version"], capture_output=True, timeout=60, env=env)
        return (r.stdout or r.stderr).decode("utf-8", "replace").strip().splitlines()[0] if r.returncode == 0 else ""
    except Exception:
        return ""


def report():
    node = find_node()
    env = tool_env(node)
    sass = find_sass()
    chrome = find_chrome()
    rows = [("OS", "%s (%s)" % ("Windows" if WIN else "macOS" if MAC else sys.platform, sys.platform)),
            ("Python", "%s — %s" % (sys.version.split()[0], sys.executable)),
            ("Node", "%s — %s" % (version_of([node]), node) if node else "미설치"),
            ("npx", node_tool("npx", node) or "미설치"),
            ("Sass", "%s — %s" % (version_of(sass, env), " ".join(sass)) if sass else "미설치"),
            ("Chrome", chrome or "미설치")]
    return rows


class _KoHelp(argparse.HelpFormatter):
    def add_usage(self, usage, actions, groups, prefix=None):
        return super().add_usage(usage, actions, groups, "사용법: " if prefix is None else prefix)


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(prog="envtools.py", add_help=False, formatter_class=_KoHelp,
                                 description="실행 환경 탐지 결과 출력 — OS · Python · Node · npx · Sass · Chrome (한 줄씩)",
                                 epilog="경로 지정용 환경 변수: NODE · SASS · CHROME_PATH · 전체 점검: scripts/doctor.py")
    ap._optionals.title = "선택 인자"
    ap.add_argument("-h", "--help", action="help", help="도움말 표시 후 종료")
    ap.parse_args(argv)
    for k, v in report():
        print("%-8s %s" % (k, v))
    return 0


if __name__ == "__main__":
    sys.exit(main())
