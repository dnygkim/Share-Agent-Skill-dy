#!/usr/bin/env python3
"""doctor.py — 실행 환경 · 견본 재생성 점검 (Windows · macOS · Linux 에서 같은 항목을 같은 순서로 본다).

사용법 (리포 루트 기준 · macOS 는 python3):
    python scripts/doctor.py                      전체 점검
    python scripts/doctor.py --json 결과.json      결과를 JSON 으로도 저장 — Windows 결과와 macOS 결과를 줄 단위로 비교한다
    python scripts/doctor.py --offline            인터넷이 필요한 점검(웹폰트 로드 · 글자 폭)을 건너뛴다
    python scripts/doctor.py --no-chrome          헤드리스 Chrome 기동 · 웹폰트 점검을 건너뛴다
    python scripts/doctor.py --no-samples         견본 재생성 점검을 건너뛴다

점검 항목
    환경    Python 버전 · 실행 낱말(python · python3 · py -3) · 패키지 · 출력 인코딩 · Node · npx · Sass · Chrome 경로 ·
            헤드리스 기동 · 웹폰트와 글자 폭 기준값 · git 설정 · 작업본 줄바꿈 · 셸 스크립트 실행 권한 · 파일 이름(NFC · 대소문자) ·
            작업 폴더 쓰기와 볼륨 성질 · bash · curl
    견본    PRD 재생성 비교 · 화면설계서(FRD) 재생성 비교 · NFD 이름 모의 · CRLF 원고 모의 · Python 3.9 호환 코드 검사(scripts · 사본 폴더) ·
            WBS · 통합관리대장 입력 점검 · SEO · GEO 점검 견본 재현

출력은 항목마다 한 줄([통과] · [주의] · [실패] · [생략] 이름 — 근거)이고 끝에 요약 한 줄이 붙는다.
종료 코드: 0 실패 0건 · 1 실패 1건 이상 · 2 잘못된 입력.

리포는 바꾸지 않는다 — 쓰기는 OS 임시 폴더 안의 작업 폴더 한 곳(끝나면 지운다)과 --json 으로 지정한 파일뿐이다.
창을 띄우는 프로그램은 실행하지 않는다(Chrome 은 헤드리스로만 · Windows 에서는 chrome --version 도 부르지 않는다).
표준 라이브러리와 scripts/envtools.py 만 쓴다. Python 3.9 호환.
"""
import sys

sys.dont_write_bytecode = True                               # 리포를 바꾸지 않는다 — scripts/__pycache__ 에도 쓰지 않는다

import argparse                                              # noqa: E402
import ast                                                   # noqa: E402
import datetime                                              # noqa: E402
import hashlib                                               # noqa: E402
import html                                                  # noqa: E402
import importlib                                             # noqa: E402
import json                                                  # noqa: E402
import locale                                                # noqa: E402
import os                                                    # noqa: E402
import platform                                              # noqa: E402
import re                                                    # noqa: E402
import shutil                                                # noqa: E402
import subprocess                                            # noqa: E402
import sysconfig                                             # noqa: E402
import tempfile                                              # noqa: E402
import unicodedata                                           # noqa: E402
from pathlib import Path                                     # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import envtools                                              # noqa: E402 — Node · Sass · Chrome 탐지 · LF 쓰기 · NFC

WIN, MAC = envtools.WIN, envtools.MAC
MIN_PY = (3, 9)
PASS, WARN, FAIL, SKIP = "pass", "warn", "fail", "skip"
LABEL = {PASS: "통과", WARN: "주의", FAIL: "실패", SKIP: "생략"}

WORDS = ("python", "python3", "py -3")
WORD_STATE = {"ok": "실행 가능", "missing": "미발견", "stub": "Windows 스토어 대체 실행기(실행 불가)", "fail": "실행 실패"}
# (import 이름, pip 이름, 없으면 실패인가) — 쓰는 단계는 requirements.txt 의 주석
PACKAGES = (("openpyxl", "openpyxl", True), ("pptx", "python-pptx", False), ("docx", "python-docx", False),
            ("holidays", "holidays", False))

FONT = "Noto Sans KR"
# 측정 페이지가 쓰는 글꼴 주소 — scripts/figma_kit.py 의 FONT_LINK 를 읽을 수 있으면 그 값을 쓰고, 못 읽으면 이 값을 쓴다
FONT_LINK = ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
             'family=Noto+Sans+KR:wght@400;500;700&family=Poppins:wght@700&display=block">')
# 글자 폭 기준값(배율 1 · canvas measureText) — OS 가 달라도 같은 값이어야 Figma 로 옮긴 배치가 같다
WIDTHS = (("ga", '400 18px "Noto Sans KR"', "가", 16.56),
          ("mixed", '400 18px "Noto Sans KR"', "가나다 ABC 123", 121.968),
          ("pay", '500 24px "Noto Sans KR"', "결제하기", 88.32))
TOL = 0.01

SAMPLES = ROOT / "samples" / "pipeline"
PRD_SRC_NAME = "원고"
FRD_INPUTS = ("frd-fo.json", "frd-bo.json")
LEDGER_INPUTS = ("wbs.data.json", "ledger.data.json")
SEO_SAMPLE = "G4_seo-geo"                                    # SEO · GEO 점검 견본 폴더 — 측정 원본 · 사람 확인 입력
TEXT_SUFFIX = (".md", ".json", ".txt", ".csv")
COPY_DIRS = (".claude/skills", "screen-spec-id", "test-runner")   # 원본 리포에서 가져온 사본 — 고치는 곳은 원본 리포
WALK_SKIP = {".git", "node_modules", "__pycache__", ".venv", "venv", "output", "Output", "_workspace", "_build"}
GIT_KEYS = ("core.autocrlf", "core.eol", "core.precomposeunicode", "core.filemode", "core.ignorecase")
BLK_ID = re.compile(rb"^(\s*>\s?)\[[QNA]-\d{1,3}\]\s*")           # 번호가 적힌 미결 · 내부 정의 · 가정 블록의 첫 줄

nfc = envtools.nfc


# ------------------------------------------------------------------ 도우미

def nfd(s):
    return unicodedata.normalize("NFD", str(s))


def text_of(b):
    return (b or b"").decode("utf-8", "replace")


def last_line(text, n=200):
    lines = [x.strip() for x in (text or "").splitlines() if x.strip()]
    return lines[-1][:n] if lines else ""


def sha(data):
    return hashlib.sha256(data).hexdigest()


def lf(data):
    return data.replace(b"\r\n", b"\n")


def run(cmd, timeout=180, cwd=None, env=None):
    """하위 프로세스 실행 → (종료 코드, stdout, stderr). 실행하지 못했거나 시간이 넘으면 종료 코드는 None 이고 stderr 자리에 까닭."""
    try:
        r = subprocess.run([str(c) for c in cmd], capture_output=True, timeout=timeout, cwd=str(cwd) if cwd else None,
                           env=env, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        return None, "", "시간 초과(%d초)" % timeout
    except OSError as e:
        return None, "", "%s: %s" % (type(e).__name__, e)
    return r.returncode, text_of(r.stdout), text_of(r.stderr)


def run_py(script, args, timeout=180):
    """리포의 스크립트를 지금 도는 Python 으로 실행한다(리포 루트에서 · UTF-8 출력 · 바이트코드 파일 안 만듦)."""
    env = dict(os.environ)
    env.update(PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
    return run([sys.executable, "-X", "utf8", str(script)] + [str(a) for a in args], timeout=timeout, cwd=ROOT, env=env)


def child(parent, name):
    """parent 안에서 이름이 같은 항목(정규화 방식 무관)의 실제 경로. 없으면 parent / name."""
    try:
        for p in Path(parent).iterdir():
            if nfc(p.name) == nfc(name):
                return p
    except OSError:
        pass
    return Path(parent) / name


def rel(p):
    """리포 루트에서 본 경로(/ 구분 · NFC) — 출력과 JSON 에 적는 꼴."""
    try:
        return nfc(Path(p).relative_to(ROOT).as_posix())
    except ValueError:
        return nfc(Path(p).as_posix())


def some(names, n=3):
    names = list(names)
    return ", ".join(names[:n]) + (" 외 %d개" % (len(names) - n) if len(names) > n else "")


def copy_tree(src, dst, name_form=None, crlf=False):
    """폴더 사본. name_form 을 주면 이름을 그 정규화 방식으로 바꾸고, crlf 면 텍스트 파일의 줄바꿈을 CRLF 로 바꾼다."""
    dst.mkdir(parents=True, exist_ok=True)
    for p in sorted(Path(src).iterdir(), key=lambda x: x.name):
        if p.name.startswith("."):
            continue
        target = dst / (unicodedata.normalize(name_form, p.name) if name_form else p.name)
        if p.is_dir():
            copy_tree(p, target, name_form, crlf)
        elif p.is_file():
            data = p.read_bytes()
            if crlf and p.suffix.lower() in TEXT_SUFFIX:
                data = lf(data).replace(b"\n", b"\r\n")
            with open(target, "wb") as f:
                f.write(data)


def git(*args, **kw):
    exe = shutil.which("git")
    if not exe:
        return None, "", "git 미발견"
    return run([exe, "-C", str(ROOT)] + list(args), timeout=kw.get("timeout", 60))


def git_ready():
    if not shutil.which("git"):
        return False, "git 미발견"
    rc, out, _err = git("rev-parse", "--is-inside-work-tree")
    if rc != 0 or out.strip() != "true":
        return False, "git 작업본 미해당(.git 부재)"
    return True, ""


def externally_managed():
    """시스템 Python 이 pip 설치를 막는가(PEP 668 표지 EXTERNALLY-MANAGED). 가상 환경 안이면 해당 없다."""
    try:
        marker = Path(sysconfig.get_path("stdlib")) / "EXTERNALLY-MANAGED"
        return marker.is_file() and sys.prefix == getattr(sys, "base_prefix", sys.prefix)
    except Exception:
        return False


def tool_font_link():
    """figma_kit.py 의 FONT_LINK 값(실행하지 않고 원문에서 읽는다). 못 읽으면 이 파일의 값."""
    try:
        tree = ast.parse((HERE / "figma_kit.py").read_text(encoding="utf-8"))
        for node in tree.body:
            if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "FONT_LINK" for t in node.targets):
                value = ast.literal_eval(node.value)
                if isinstance(value, str) and "fonts.googleapis.com" in value:
                    return value, True
    except Exception:
        pass
    return FONT_LINK, False


def chrome_version(chrome, ua=""):
    """Chrome 버전. Windows 는 창이 뜰 수 있어 --version 을 부르지 않고 설치 폴더의 버전 폴더 이름으로 읽는다."""
    try:
        if WIN:
            vers = [x.name for x in Path(chrome).parent.iterdir() if x.is_dir() and re.match(r"^\d+(\.\d+){3}$", x.name)]
            if vers:
                return max(vers, key=lambda v: [int(x) for x in v.split(".")])
        else:
            rc, out, _err = run([chrome, "--version"], timeout=30)
            m = re.search(r"(\d+(?:\.\d+){2,3})", out or "")
            if rc == 0 and m:
                return m.group(1)
    except OSError:
        pass
    m = re.search(r"(?:HeadlessChrome|Chrome|Edg)/(\d+(?:\.\d+){1,3})", ua or "")
    return m.group(1) if m else ""


def chrome_profiles():
    try:
        return {n for n in os.listdir(tempfile.gettempdir()) if n.startswith("pjt-chrome-")}
    except OSError:
        return set()


def page_out(d, name, page_html, budget, timeout):
    """페이지를 헤드리스로 열어 <pre id="doc-out"> 의 JSON 을 읽는다 → (값 또는 None, 실패 까닭)."""
    page = d.work / name
    envtools.write_text(page, page_html)
    res = envtools.run_chrome(d.chrome, ["--force-device-scale-factor=1", "--window-size=1280,800",
                                         "--virtual-time-budget=%d" % budget, "--dump-dom", envtools.file_url(page)], timeout=timeout)
    if res is None:
        return None, "시간 초과(%d초)" % timeout
    m = re.search(r'<pre id="doc-out"[^>]*>(.*?)</pre>', text_of(res.stdout), re.S)
    if not m:
        return None, "결과 읽기 실패(종료 코드 %s) %s" % (res.returncode, last_line(text_of(res.stderr)))
    try:
        return json.loads(html.unescape(m.group(1))), ""
    except ValueError as e:
        return None, "결과 해석 실패 — %s" % e


OUT_JS = "var p=document.createElement('pre');p.id='doc-out';p.textContent=JSON.stringify(o);document.body.appendChild(p)"


def launch_page():
    js = "(function(){var o={ua:navigator.userAgent,dpr:window.devicePixelRatio,w:window.innerWidth,h:window.innerHeight};" + OUT_JS + "})();"
    return '<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>doctor</title></head><body><p>가나다</p><script>' + js + "</script></body></html>\n"


def font_page(link):
    specs = json.dumps([[k, f, t] for k, f, t, _w in WIDTHS], ensure_ascii=False)
    js = ("(async function(){var o={},F=" + json.dumps(FONT) + ",S=" + specs + ";"
          "try{await Promise.all(S.map(function(s){return document.fonts.load(s[1],s[2])}));}catch(e){o.load_error=String(e)}"
          "try{await document.fonts.ready;}catch(e){}"
          "try{var fs=Array.from(document.fonts).filter(function(f){return f.family.replace(/[\"']/g,'')===F});"
          "o.faces=fs.length;o.loaded=fs.filter(function(f){return f.status==='loaded'}).length;o.dpr=window.devicePixelRatio;"
          "var cv=document.createElement('canvas').getContext('2d');o.w={};"
          "S.forEach(function(s){cv.font=s[1];o.w[s[0]]=cv.measureText(s[2]).width});"
          "cv.font='400 18px sans-serif';o.fallback=cv.measureText(S[0][2]).width;"
          "}catch(e){o.error=String(e&&e.stack||e)}" + OUT_JS + "})();")
    return ('<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>doctor font</title>' + link + "</head><body>"
            "<p style=\"font:400 18px 'Noto Sans KR',sans-serif\">가나다 ABC 123</p>"
            "<p style=\"font:500 24px 'Noto Sans KR',sans-serif\">결제하기</p>"
            "<script>" + js + "</script></body></html>\n")


def scan_source(src):
    """Python 3.9 에서 돌지 않는 표기 → [(종류, 줄, 내용)]. 종류: newline(3.10+ 인자) · syntax(3.9 문법 오류) · py310(3.10+ 전용 표기)."""
    try:
        tree = ast.parse(src, feature_version=(3, 9))
    except SyntaxError as e:
        return [("syntax", e.lineno or 0, e.msg or "문법 오류")]
    found = []
    future = any(isinstance(n, ast.ImportFrom) and n.module == "__future__" and any(a.name == "annotations" for a in n.names)
                 for n in tree.body)
    match_node = getattr(ast, "Match", None)
    for node in ast.walk(tree):
        if match_node is not None and isinstance(node, match_node):
            found.append(("syntax", node.lineno, "match 문"))
        if isinstance(node, ast.Call):
            f, kws = node.func, {k.arg for k in node.keywords if k.arg}
            if isinstance(f, ast.Attribute) and f.attr in ("write_text", "read_text") and "newline" in kws:
                if not (isinstance(f.value, ast.Name) and f.value.id == "envtools"):       # envtools.write_text 는 open() 을 쓰는 도우미
                    found.append(("newline", node.lineno, "%s(newline=)" % f.attr))
            elif isinstance(f, ast.Name) and f.id == "zip" and "strict" in kws:
                found.append(("py310", node.lineno, "zip(strict=)"))
        anns = []
        if not future:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                a = node.args
                anns += [x.annotation for x in list(getattr(a, "posonlyargs", [])) + a.args + a.kwonlyargs if x.annotation is not None]
                anns += [x.annotation for x in (a.vararg, a.kwarg) if x is not None and x.annotation is not None]
                if node.returns is not None:
                    anns.append(node.returns)
            elif isinstance(node, ast.AnnAssign):
                anns.append(node.annotation)
        for ann in anns:
            if any(isinstance(n, ast.BinOp) and isinstance(n.op, ast.BitOr) for n in ast.walk(ann)):
                found.append(("py310", getattr(ann, "lineno", node.lineno), "X | Y 타입 표기"))
    return found


def scan_files(paths):
    found = []
    for p in paths:
        try:
            src = p.read_bytes().decode("utf-8-sig")
        except (OSError, UnicodeDecodeError) as e:
            found.append(("syntax", "%s:0" % rel(p), "읽기 실패 %s" % type(e).__name__))
            continue
        found += [(kind, "%s:%d" % (rel(p), line), what) for kind, line, what in scan_source(src)]
    return found


def scan_note(n, found, label):
    cnt = {k: sum(1 for f in found if f[0] == k) for k in ("newline", "syntax", "py310")}
    note = "%s %d개 · write_text · read_text 의 newline 인자 %d건 · 3.9 문법 오류 %d건 · 3.10 전용 표기 %d건" % (
        label, n, cnt["newline"], cnt["syntax"], cnt["py310"])
    if found:
        note += " — " + some(["%s %s" % (where, what) for _k, where, what in found], 4)
    return cnt, note


def disk_names():
    """리포 폴더에 실제로 있는 이름(상대 경로 · / 구분). 가상 환경 · node_modules · 결과 폴더는 뺀다."""
    out = []
    for base, dirs, files in os.walk(str(ROOT)):
        dirs[:] = [x for x in dirs if x not in WALK_SKIP]
        head = os.path.relpath(base, str(ROOT))
        for n in files + dirs:
            out.append(n if head == "." else (Path(head) / n).as_posix())
    return out


def volume_text(v):
    parts = ["대소문자 %s" % ("구분" if v["case_sensitive"] else "비구분")]
    if v.get("normalization_sensitive") is not None:
        parts.append("정규화(NFC · NFD) %s" % ("구분" if v["normalization_sensitive"] else "비구분"))
    if v.get("listing"):
        parts.append("목록 이름 %s" % v["listing"])
    return " · ".join(parts)


def repo_volume():
    """리포가 놓인 볼륨의 성질 — 읽기만 한다."""
    me = Path(__file__).resolve()
    case_free = me.with_name(me.name.upper()).exists()
    norm_free, listing = None, ""
    for top in ("templates", "samples"):
        for base, _dirs, files in os.walk(str(ROOT / top)):
            for n in files:
                if nfc(n) != nfd(n):
                    norm_free = os.path.exists(os.path.join(base, nfd(n) if n == nfc(n) else nfc(n)))
                    listing = "NFC" if n == nfc(n) else "NFD"
                    break
            if norm_free is not None:
                break
        if norm_free is not None:
            break
    return {"case_sensitive": not case_free, "normalization_sensitive": None if norm_free is None else not norm_free,
            "listing": listing, "writable": os.access(str(ROOT), os.W_OK)}


# ------------------------------------------------------------------ 점검 — 환경

def c_python(d):
    v = sys.version_info
    ver = "%d.%d.%d" % (v[0], v[1], v[2])
    ok = tuple(v[:2]) >= MIN_PY
    note = "%s (기준 %d.%d 이상%s) · %s" % (ver, MIN_PY[0], MIN_PY[1], "" if ok else " 미달", sys.executable)
    return (PASS if ok else FAIL), note, {"min": "%d.%d" % MIN_PY, "ok": ok}, {"version": ver, "executable": sys.executable}


def probe_word(word):
    """명령 낱말이 실제로 Python 을 띄우는가. --version 만 붙여 부른다(스토어 대체 실행기는 인자 없이 부르면 스토어 창을 연다)."""
    parts = word.split()
    exe = shutil.which(parts[0])
    if not exe:
        return {"state": "missing", "version": "", "path": ""}
    rc, out, err = run([exe] + parts[1:] + ["--version"], timeout=30)
    m = re.search(r"Python (\d+)\.(\d+)(?:\.(\d+))?", out + " " + err)
    if rc == 0 and m:
        return {"state": "ok", "version": ".".join(x for x in m.groups() if x), "path": exe}
    if WIN and "windowsapps" in exe.lower():
        return {"state": "stub", "version": "", "path": exe}
    return {"state": "fail", "version": "", "path": exe}


def c_words(d):
    got = {w: probe_word(w) for w in WORDS}

    def usable(w):
        g = got[w]
        return g["state"] == "ok" and tuple(int(x) for x in g["version"].split(".")[:2]) >= MIN_PY

    rec = envtools.python_word()
    d.word = rec if usable(rec) else next((w for w in WORDS if usable(w)), rec)
    shown = " · ".join("%s %s%s" % (w, WORD_STATE[got[w]["state"]], "(%s)" % got[w]["version"] if got[w]["version"] else "")
                       for w in WORDS)
    if usable(rec):
        status, tail = PASS, "문서 명령의 %s 사용 가능" % rec
    elif d.word != rec:
        status, tail = WARN, "문서 명령의 %s 사용 불가 · %s 로 바꿔 실행" % (rec, d.word)
    else:
        status, tail = WARN, "%s 사용 불가 · 지금 도는 해석기의 전체 경로로 실행 필요" % rec
    return status, "%s — %s" % (shown, tail), {w: got[w]["state"] for w in WORDS}, {"words": got, "recommended": rec}


def c_packages(d):
    found, vers, need, opt = {}, {}, [], []
    for mod, pip, required in PACKAGES:
        try:
            importlib.import_module(mod)
            found[mod] = True
            try:
                from importlib import metadata
                vers[pip] = metadata.version(pip)
            except Exception:
                vers[pip] = ""
        except Exception as e:
            found[mod] = False
            vers[pip] = "미설치" if isinstance(e, ImportError) else "import 오류 %s" % type(e).__name__
            (need if required else opt).append(pip)
    shown = " · ".join("%s %s" % (pip, vers[pip] or "설치") for _m, pip, _r in PACKAGES)
    missing = need + opt
    if not missing:
        return PASS, shown, found, {"versions": vers}
    word = getattr(d, "word", None) or envtools.python_word()
    has_req = (ROOT / "requirements.txt").is_file()
    target = "-r requirements.txt" if has_req else " ".join(missing)
    if externally_managed():
        act = ".venv\\Scripts\\activate" if WIN else "source .venv/bin/activate"
        how = "시스템 Python 설치 제한(EXTERNALLY-MANAGED) — 가상 환경 사용: %s -m venv .venv → %s → python -m pip install %s" % (word, act, target)
    else:
        how = "설치: %s -m pip install %s" % (word, target)
    tail = "필수 %s 미설치" % ", ".join(need) if need else "선택 패키지 %s 미설치(해당 단계에서만 필요)" % ", ".join(opt)
    return (FAIL if need else WARN), "%s — %s · %s" % (shown, tail, how), found, {"versions": vers, "install": how}


def c_stdout(d):
    def norm(x):
        return (x or "").lower().replace("_", "-")

    now = norm(getattr(sys.stdout, "encoding", ""))
    ok = now in ("utf-8", "utf8")
    was = norm(d.enc0)
    pref = locale.getpreferredencoding(False)
    local = {"stdout_default": d.enc0, "stdout_now": now, "file_default": pref, "utf8_mode": int(getattr(sys.flags, "utf8_mode", 0))}
    if ok and was in ("utf-8", "utf8"):
        return PASS, "기본 UTF-8 · 파일 기본 인코딩 %s" % pref, {"utf8": True}, local
    if ok:
        return PASS, "기본 %s → 시작 때 UTF-8 재설정 정상(스크립트 공통 처리) · 파일 기본 인코딩 %s(스크립트는 encoding 명시)" % (d.enc0 or "미상", pref), {"utf8": True}, local
    return WARN, "출력 인코딩 %s · UTF-8 재설정 불가 — 한글 · 기호 표시 오류 위험 · PYTHONUTF8=1 설정 또는 python -X utf8 실행 권장" % (now or "미상"), {"utf8": False}, local


def c_node(d):
    node = envtools.find_node()
    if not node:
        return WARN, "미설치 — F 퍼블리싱 SCSS 컴파일 · E 디자인 점검 도구에 필요(CSS 만 쓰면 불필요)", {"found": False}, {}
    ver = envtools.version_of([node])
    on_path = bool(shutil.which("node"))
    note = "%s — %s%s" % (ver or "버전 미확인", node, "" if on_path else " · PATH 밖 설치(envtools.tool_env 가 PATH 보강)")
    return PASS, note, {"found": True}, {"path": node, "version": ver, "on_path": on_path}


def c_npx(d):
    node = envtools.find_node()
    npx = envtools.node_tool("npx", node)
    if not npx:
        return WARN, "미발견 — Node 설치에 포함되는 명령%s" % ("" if node else " · Node 미설치"), {"found": False, "runs": False}, {}
    ver = envtools.version_of([npx], envtools.tool_env(node))
    if not ver:
        return FAIL, "실행 실패 — %s (envtools.tool_env 환경으로 실행)" % npx, {"found": True, "runs": False}, {"path": npx}
    return PASS, "%s — %s" % (ver, npx), {"found": True, "runs": True}, {"path": npx, "version": ver}


def c_sass(d):
    sass = envtools.find_sass(dirs=[ROOT])
    if not sass:
        return WARN, "미설치 — npm install --save-dev sass 뒤 재점검(CSS 만 쓰면 불필요)", {"found": False, "runs": False}, {}
    ver = envtools.version_of(sass, envtools.tool_env())
    if not ver:
        return FAIL, "실행 실패 — %s (envtools.tool_env 환경으로 실행)" % " ".join(sass), {"found": True, "runs": False}, {"cmd": sass}
    return PASS, "%s — %s" % (ver, " ".join(sass)), {"found": True, "runs": True}, {"cmd": sass, "version": ver}


def c_chrome(d):
    d.chrome = envtools.find_chrome()
    if not d.chrome:
        return FAIL, "미발견 — Chrome(또는 Edge) 설치 또는 CHROME_PATH 지정 필요(D-3 Figma 전송 측정 · E 시안 캡처에 사용)", {"found": False}, {}
    ver = "" if d.args.no_chrome and not WIN else chrome_version(d.chrome)
    d.chrome_ver = ver
    return PASS, "%s%s" % (d.chrome, " · 버전 %s" % ver if ver else ""), {"found": True}, {"path": d.chrome, "version": ver}


def c_launch(d):
    if d.args.no_chrome:
        return SKIP, "--no-chrome 지정", {}, {}
    if not d.chrome:
        return SKIP, "Chrome 미발견", {}, {}
    before = chrome_profiles()
    data, why = page_out(d, "launch.html", launch_page(), 3000, 120)
    left = len(chrome_profiles() - before)
    if data is None:
        return FAIL, "헤드리스 기동 실패 — %s" % why, {"launched": False}, {"leftover_profiles": left}
    ua = str(data.get("ua") or "")
    engine = re.search(r"(HeadlessChrome|Chrome|Edg)/[\d.]+", ua)
    dpr = data.get("dpr")
    note = "기동 정상 · 임시 프로필 사용 · 배율 %s · %s%s" % (dpr, engine.group(0) if engine else "UA 미확인",
                                                          " · 임시 프로필 잔여 %d개(Chrome 종료 지연)" % left if left else " · 임시 프로필 삭제 확인")
    status = PASS if dpr == 1 else FAIL
    return status, note, {"launched": True, "dpr": dpr}, {"ua": ua, "window": [data.get("w"), data.get("h")], "leftover_profiles": left}


def c_font(d):
    if d.args.no_chrome:
        return SKIP, "--no-chrome 지정", {}, {}
    if d.args.offline:
        return SKIP, "--offline 지정", {}, {}
    if not d.chrome:
        return SKIP, "Chrome 미발견", {}, {}
    link, from_tool = tool_font_link()
    data, why = page_out(d, "font.html", font_page(link), 20000, 180)
    if data is None:
        return FAIL, "측정 페이지 실행 실패 — %s" % why, {"loaded": False}, {}
    if data.get("error"):
        return FAIL, "측정 스크립트 오류 — %s" % last_line(str(data["error"])), {"loaded": False}, {"raw": data}
    loaded, faces = int(data.get("loaded") or 0), int(data.get("faces") or 0)
    widths = {k: round(float((data.get("w") or {}).get(k, 0)), 3) for k, _f, _t, _w in WIDTHS}
    value = {"loaded": loaded > 0, "faces_loaded": loaded, "dpr": data.get("dpr")}
    value.update({"width_" + k: widths[k] for k, _f, _t, _w in WIDTHS})
    local = {"faces": faces, "fallback_width": data.get("fallback"), "link_from_figma_kit": from_tool, "load_error": data.get("load_error", "")}
    if loaded == 0:
        return FAIL, ("웹폰트 %s 미로드(FontFace %d개 중 로드 0개) — 인터넷 연결 · fonts.googleapis.com / fonts.gstatic.com 접근 확인 · "
                      "연결 불가 환경은 --offline" % (FONT, faces)), value, local
    shown = " · ".join("%s %s" % (t, ("%.3f" % widths[k]).rstrip("0").rstrip(".")) for k, _f, t, _w in WIDTHS)
    off = ["%s %s(기준 %s)" % (t, widths[k], w) for k, _f, t, w in WIDTHS if abs(widths[k] - w) > TOL]
    if data.get("dpr") != 1 or off:
        return FAIL, "글자 폭 기준값 불일치 — %s · 배율 %s" % (" · ".join(off) or shown, data.get("dpr")), value, local
    return PASS, "로드된 %s FontFace %d개 · 배율 1 · %s (기준값 일치)" % (FONT, loaded, shown), value, local


def c_git_config(d):
    if not d.git_ok:
        return SKIP, d.git_why, {}, {}
    conf = {}
    for k in GIT_KEYS:
        rc, out, _err = git("config", "--get", k)
        conf[k] = out.strip() if rc == 0 else ""
    attr, rule = ROOT / ".gitattributes", False
    if attr.is_file():
        rule = bool(re.search(r"(?m)^\*\s+text=auto\s+eol=lf\s*$", attr.read_text(encoding="utf-8", errors="replace")))
    warns = []
    if not rule:
        warns.append(".gitattributes 의 줄바꿈 규칙(* text=auto eol=lf) 부재 — OS 마다 작업본 줄바꿈 상이")
    if MAC and conf["core.precomposeunicode"].lower() == "false":
        warns.append("core.precomposeunicode=false — 한글 파일 이름의 자모 분리형(NFD) 기록 위험 · git config core.precomposeunicode true 권장")
    shown = " · ".join("%s=%s" % (k.split(".", 1)[1], conf[k] or "(미설정)") for k in GIT_KEYS)
    note = shown + (" · .gitattributes 줄바꿈 규칙 적용" if rule else "") + (" — " + " · ".join(warns) if warns else "")
    return (WARN if warns else PASS), note, {"gitattributes_lf_rule": rule}, {"config": conf}


def c_git_eol(d):
    if not d.git_ok:
        return SKIP, d.git_why, {}, {}
    rc, out, err = git("ls-files", "--eol", "-z")
    if rc != 0:
        return FAIL, "git ls-files --eol 실패 — %s" % last_line(err), {}, {}
    total, crlf, mixed = 0, [], []
    for ent in out.split("\0"):
        if not ent:
            continue
        info, _tab, path = ent.partition("\t")
        total += 1
        if "eol=crlf" in info:                               # CRLF 로 두기로 정한 파일(.ps1)
            continue
        work = next((t for t in info.split() if t.startswith("w/")), "")
        if work == "w/crlf":
            crlf.append(nfc(path))
        elif work == "w/mixed":
            mixed.append(nfc(path))
    value = {"tracked": total, "crlf": len(crlf), "mixed": len(mixed)}
    if total == 0:                                           # 상위 리포의 하위 폴더로 옮긴 직후처럼 아직 기록된 파일이 없으면 본 것이 없다 — 통과로 적지 않는다
        return SKIP, "추적 파일 0개 — 이 폴더가 git 에 기록되기 전(커밋 뒤 재점검)", value, {}
    if not crlf and not mixed:
        return PASS, "작업본 CRLF 0개 · 섞인 줄바꿈 0개 (추적 %d개)" % total, value, {}
    note = "작업본 CRLF %d개 · 섞인 줄바꿈 %d개 (추적 %d개) — 저장소 안은 LF · .gitattributes 커밋 뒤 git add --renormalize 와 재체크아웃으로 통일 · 예: %s" % (
        len(crlf), len(mixed), total, some(crlf + mixed))
    return WARN, note, value, {"crlf": crlf, "mixed": mixed}


def c_git_exec(d):
    if not d.git_ok:
        return SKIP, d.git_why, {}, {}
    rc, out, err = git("ls-files", "-s", "-z", "--", "*.sh")
    if rc != 0:
        return FAIL, "git ls-files -s 실패 — %s" % last_line(err), {}, {}
    rows = [ent.partition("\t") for ent in out.split("\0") if ent]
    if not rows:
        rc2, out2, _err2 = git("ls-files", "-z", "--others", "--exclude-standard", "--", "*.sh")
        waiting = [ent for ent in out2.split("\0") if ent] if rc2 == 0 else []
        if waiting:                                          # 셸 스크립트는 있는데 아직 기록 전 — 실행 권한을 볼 수 없다
            return SKIP, "셸 스크립트 %d개 추적 전 — 실행 권한 기록은 커밋 뒤 재점검" % len(waiting), {"sh": 0, "untracked_sh": len(waiting)}, {}
    plain = [nfc(path) for info, _t, path in rows if not info.startswith("100755")]
    value = {"sh": len(rows), "not_executable": len(plain)}
    if not plain:
        return PASS, "셸 스크립트 %d개 모두 실행 권한(100755) 기록" % len(rows), value, {}
    return WARN, ("실행 권한 미기록 %d개(%s) — bash 파일.sh 꼴 실행은 가능 · 직접 실행(./파일.sh)에는 git update-index --chmod=+x 필요"
                  % (len(plain), some(plain))), value, {"not_executable": plain}


def c_names(d):
    tracked, untracked = [], []
    disk = disk_names()
    if d.git_ok:
        rc, out, _err = git("-c", "core.quotepath=false", "ls-files", "-z")
        tracked = [n for n in out.split("\0") if n] if rc == 0 else []
        rc, out, _err = git("-c", "core.quotepath=false", "ls-files", "-z", "--others", "--exclude-standard")
        untracked = [n for n in out.split("\0") if n] if rc == 0 else []
    names = (tracked + untracked) if d.git_ok else disk
    bad = sorted(n for n in names if n != nfc(n))
    groups = {}
    for n in names:
        groups.setdefault(nfc(n).casefold(), set()).add(nfc(n))
    dup = sorted(" = ".join(sorted(v)) for v in groups.values() if len(v) > 1)
    disk_nfd = sorted(n for n in disk if n != nfc(n))
    value = {"tracked": len(tracked), "non_nfc": len(bad), "case_only_dup": len(dup)}
    local = {"source": "git" if d.git_ok else "disk", "untracked": len(untracked), "disk_nfd": len(disk_nfd), "non_nfc": bad[:20],
             "case_only_dup": dup[:20], "disk_nfd_names": disk_nfd[:20]}
    head = "추적 %d개 · 신규 %d개" % (len(tracked), len(untracked)) if d.git_ok else "디스크 %d개(git 미사용)" % len(disk)
    if bad or dup:
        parts = []
        if bad:
            parts.append("NFC 아닌 이름 %d개(%s)" % (len(bad), some(bad)))
        if dup:
            parts.append("대소문자만 다른 이름 %d쌍(%s)" % (len(dup), some(dup, 2)))
        return FAIL, "%s — %s" % (head, " · ".join(parts)), value, local
    if disk_nfd:
        return WARN, "%s · NFC 아닌 이름 0개 · 대소문자만 다른 이름 0쌍 — 디스크의 자모 분리형(NFD) 이름 %d개(%s) · 산출물에는 NFC 로 기록" % (
            head, len(disk_nfd), some(disk_nfd)), value, local
    return PASS, "%s · NFC 아닌 이름 0개 · 대소문자만 다른 이름 0쌍" % head, value, local


def c_fs(d):
    base = d.work / "fs"
    base.mkdir(parents=True, exist_ok=True)
    name, text = "한글 이름 점검.txt", "가나다 ABC 123\n결제하기\n"
    p = base / name
    envtools.write_text(p, text)
    ok = p.read_bytes() == text.encode("utf-8") and p.read_text(encoding="utf-8") == text
    listed = os.listdir(str(base))
    norm_free = (base / nfd(name)).exists()
    envtools.write_text(base / "Case.txt", "x\n")
    case_free = (base / "case.txt").exists()
    temp = {"case_sensitive": not case_free, "normalization_sensitive": not norm_free,
            "listing": "NFC" if listed and listed[0] == nfc(listed[0]) else "NFD"}
    repo = repo_volume()
    note = "한글 이름 파일 쓰기 · 읽기 %s(UTF-8 · LF) · 임시 폴더 볼륨: %s · 리포 볼륨: %s" % (
        "정상" if ok else "불일치", volume_text(temp), volume_text(repo))
    return (PASS if ok else FAIL), note, {"write_read": ok}, {"temp_volume": temp, "repo_volume": repo, "temp_dir": tempfile.gettempdir()}


def c_shell(d):
    bash, curl = shutil.which("bash") or "", shutil.which("curl") or ""
    wsl = bool(bash) and WIN and "system32" in bash.lower()
    git_bash = ""
    if WIN and (not bash or wsl):
        for base in (os.environ.get("PROGRAMFILES"), os.environ.get("LOCALAPPDATA") and os.path.join(os.environ["LOCALAPPDATA"], "Programs")):
            cand = base and Path(base) / "Git" / "bin" / "bash.exe"
            if cand and cand.is_file():
                git_bash = str(cand)
                break
    value = {"bash": bool(bash) and not wsl, "curl": bool(curl)}
    local = {"bash": bash, "curl": curl, "wsl_launcher": wsl, "git_bash": git_bash}
    parts = ["bash %s" % (bash or "미발견"), "curl %s" % (curl or "미발견")]
    if value["bash"] and value["curl"]:
        return PASS, " · ".join(parts), value, local
    why = []
    if wsl:
        why.append("PATH 의 bash 는 WSL 실행기%s" % (" · Git Bash 위치 %s" % git_bash if git_bash else ""))
    elif not bash:
        why.append("bash 미발견 — sync-linked.sh · figma_upload.sh 실행 불가%s" % (
            " · Git Bash 위치 %s(PATH 밖)" % git_bash if git_bash else " · Windows 는 Git for Windows 설치 또는 sync-linked.ps1 사용" if WIN else ""))
    if not curl:
        why.append("curl 미발견 — figma_upload.sh 실행 불가")
    return WARN, "%s — %s" % (" · ".join(parts), " · ".join(why)), value, local


# ------------------------------------------------------------------ 점검 — 견본 재생성

def build_prd(d, src, out, extra=()):
    """PRD 생성 → {"rc","chapters","rows","sha","size","lf","err"}. 결과는 반드시 -o 로 임시 폴더에 쓴다(-o 없이 돌리면 리포에 쓴다)."""
    out.parent.mkdir(parents=True, exist_ok=True)
    rc, so, se = run_py(HERE / "build_prd.py", [src, "--date", d.prd_date, "-o", out] + list(extra))
    got = {"rc": rc, "chapters": None, "rows": None, "sha": "", "size": 0, "lf": None, "err": last_line(se or so)}
    if rc == 0 and out.is_file():
        data = out.read_bytes()
        m = re.search(r"\((\d+)장", so)
        got.update(chapters=int(m.group(1)) if m else None, rows=data.count(b"<tr"), sha=sha(data), size=len(data), lf=b"\r" not in data)
    return got


def c_prd(d):
    if d.args.no_samples:
        return SKIP, "--no-samples 지정", {}, {}
    folder = child(SAMPLES, "B_prd")
    src = child(folder, PRD_SRC_NAME)
    cands = sorted((p for p in folder.iterdir() if p.is_file() and re.match(r"^.+-PRD-v\d+\.\d+-\d{8}\.html$", nfc(p.name))),
                   key=lambda p: nfc(p.name)) if folder.is_dir() else []
    if not src.is_dir() or not cands:
        return SKIP, "견본 원고 폴더 또는 견본 PRD HTML 미발견 (%s)" % rel(folder), {}, {}
    sample = cands[-1]
    m = re.search(r"-(\d{4})(\d{2})(\d{2})\.html$", sample.name)
    d.prd_src, d.prd_date = src, "%s-%s-%s" % m.groups()
    out = d.work / "prd" / "prd.html"
    got = build_prd(d, src.relative_to(ROOT), out)
    if got["rc"] != 0 or not got["sha"]:
        return FAIL, "생성 실패(종료 코드 %s) — %s" % (got["rc"], got["err"]), {"built": False}, {}
    data, base = out.read_bytes(), lf(sample.read_bytes())
    same = data == base
    d.prd = got
    value = {"built": True, "same_as_sample": same, "lf_only": got["lf"], "chapters": got["chapters"], "rows": got["rows"], "sha256": got["sha"]}
    local = {"sample": rel(sample), "date": d.prd_date, "size": got["size"]}
    if same and got["lf"]:
        return PASS, "견본과 바이트 동일 · %s장 · 표 행 %d · %d KB · 줄바꿈 LF" % (got["chapters"], got["rows"], got["size"] // 1024), value, local
    a, b = data.split(b"\n"), base.split(b"\n")
    first = next((i + 1 for i in range(min(len(a), len(b))) if a[i] != b[i]), min(len(a), len(b)) + 1)
    why = "견본과 차이 — 크기 %d / 견본 %d바이트 · 첫 차이 %d번째 줄" % (len(data), len(base), first) if not same else "결과에 CR 포함"
    return FAIL, "%s · %s장 · 표 행 %d (견본 %s)" % (why, got["chapters"], got["rows"], rel(sample)), value, local


def c_frd(d):
    if d.args.no_samples:
        return SKIP, "--no-samples 지정", {}, {}
    base = child(SAMPLES, "D3_screen-design")
    script, inputs = HERE / "build_frd.py", [base / n for n in FRD_INPUTS]
    if not script.is_file() or not all(p.is_file() for p in inputs):
        return SKIP, "scripts/build_frd.py 또는 견본 입력(%s) 미발견" % " · ".join(FRD_INPUTS), {}, {}
    out = d.work / "frd"
    rc, so, se = run_py(script, ["--input"] + [p.relative_to(ROOT) for p in inputs] + ["--output", out, "--screen-flow"])
    files = sorted((p for p in out.rglob("*") if p.is_file()), key=lambda p: nfc(p.relative_to(out).as_posix())) if out.is_dir() else []
    if rc != 0 or not files:
        return FAIL, "생성 실패(종료 코드 %s) — %s" % (rc, last_line(se or so)), {"built": False}, {}
    sample, same, differ, absent, h = base / "pc", 0, [], [], hashlib.sha256()
    for p in files:
        name = nfc(p.relative_to(out).as_posix())
        data = p.read_bytes()
        h.update(name.encode("utf-8") + b"\0" + sha(data).encode("ascii") + b"\n")
        sp = sample.joinpath(*p.relative_to(out).parts)
        if not sp.is_file():
            absent.append(name)
        elif lf(sp.read_bytes()) == data:
            same += 1
        else:
            differ.append(name)
    value = {"built": True, "files": len(files), "same": same, "differ": len(differ), "absent_in_sample": len(absent), "sha256": h.hexdigest()}
    note = "생성 %d개 · 견본과 동일 %d · 차이 %d · 견본에 없는 파일 %d" % (len(files), same, len(differ), len(absent))
    if differ or absent:
        return WARN, note + " — 견본(%s) 재생성 여부 확인 대상" % rel(sample), value, {"differ": differ, "absent_in_sample": absent}
    return PASS, note, value, {}


def drop_channels(folder):
    """사본의 prd.config.json 에서 channels 를 지운다 — 화면 상세 원고를 파일 이름으로 찾는 길을 타게 한다."""
    cfg = child(folder, "prd.config.json")
    data = json.loads(cfg.read_bytes().decode("utf-8-sig"))
    data.pop("channels", None)
    envtools.write_text(cfg, json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def c_nfd(d):
    if d.args.no_samples:
        return SKIP, "--no-samples 지정", {}, {}
    if not getattr(d, "prd", None):
        return SKIP, "PRD 기준 결과 부재(앞 항목 미통과)", {}, {}
    src = d.prd_src
    a = d.work / "nfd-a" / nfd(src.name)
    copy_tree(src, a, name_form="NFD")
    listed = os.listdir(str(a))
    if not any(n != nfc(n) for n in listed):
        return SKIP, "이 볼륨은 파일 이름을 완성형(NFC)으로 바꿔 저장 — NFD 모의 불가", {}, {"listing": "NFC"}
    ga = build_prd(d, a, d.work / "nfd-a" / "prd.html")
    b0, b1 = d.work / "nfd-b0" / src.name, d.work / "nfd-b1" / nfd(src.name)
    copy_tree(src, b0)
    copy_tree(src, b1, name_form="NFD")
    drop_channels(b0)
    drop_channels(b1)
    g0, g1 = build_prd(d, b0, d.work / "nfd-b0" / "prd.html"), build_prd(d, b1, d.work / "nfd-b1" / "prd.html")
    ok_a = ga["rc"] == 0 and ga["chapters"] == d.prd["chapters"] and ga["rows"] == d.prd["rows"]
    ok_b = g0["rc"] == 0 and g1["rc"] == 0 and g1["chapters"] == g0["chapters"] and g1["rows"] == g0["rows"] and bool(g1["sha"])
    value = {"chapters": ga["chapters"], "rows": ga["rows"], "bytes_same": bool(ga["sha"]) and ga["sha"] == d.prd["sha"],
             "auto_chapters": g1["chapters"], "auto_rows": g1["rows"], "auto_bytes_same": bool(g1["sha"]) and g1["sha"] == g0["sha"]}
    note = "NFD 이름 사본: %s장 · 표 행 %s(기준 %s장 · %s · 바이트 %s) · channels 미지정: NFD 사본 %s장 · 표 행 %s(NFC 사본 %s장 · %s · 바이트 %s)" % (
        ga["chapters"], ga["rows"], d.prd["chapters"], d.prd["rows"], "동일" if value["bytes_same"] else "상이",
        g1["chapters"], g1["rows"], g0["chapters"], g0["rows"], "동일" if value["auto_bytes_same"] else "상이")
    if ok_a and ok_b:
        return PASS, note, value, {}
    errs = [g["err"] for g in (ga, g0, g1) if g["rc"] != 0 and g["err"]]
    return FAIL, note + (" — " + errs[0] if errs else " — 장 수 · 표 행 수 불일치"), value, {}


def strip_first_id(folder):
    """CRLF 사본의 원고에서 첫 번호 블록의 번호를 지운다 → (파일, 줄 자리). 번호 블록이 없으면 None."""
    for p in sorted(folder.iterdir(), key=lambda x: nfc(x.name)):
        if not p.is_file() or p.suffix.lower() != ".md":
            continue
        lines = p.read_bytes().split(b"\r\n")
        for i, line in enumerate(lines):
            m = BLK_ID.match(line)
            if m:
                lines[i] = m.group(1) + line[m.end():]
                with open(p, "wb") as f:
                    f.write(b"\r\n".join(lines))
                return p, i
    return None


def c_crlf(d):
    if d.args.no_samples:
        return SKIP, "--no-samples 지정", {}, {}
    if not getattr(d, "prd", None):
        return SKIP, "PRD 기준 결과 부재(앞 항목 미통과)", {}, {}
    c = d.work / "crlf" / d.prd_src.name
    copy_tree(d.prd_src, c, crlf=True)
    g = build_prd(d, c, d.work / "crlf" / "prd.html")
    same = bool(g["sha"]) and g["sha"] == d.prd["sha"]
    keeps, hit = None, strip_first_id(c)
    if hit:
        p, i = hit
        build_prd(d, c, d.work / "crlf" / "prd-ids.html", ["--assign-ids"])
        after = p.read_bytes()
        lines = after.split(b"\r\n")
        keeps = after.count(b"\r\n") == after.count(b"\n") > 0 and i < len(lines) and bool(BLK_ID.match(lines[i]))
    value = {"output_same": same, "assign_ids_keeps_crlf": keeps}
    note = "CRLF 원고 결과 %s · 번호 기입(--assign-ids) 뒤 원고 줄바꿈 %s" % (
        "기준과 바이트 동일" if same else "기준과 상이(%s)" % (g["err"] or "내용 차이"),
        "모의 대상 블록 부재" if keeps is None else "CRLF 유지 · 번호 복원" if keeps else "CRLF 미유지 또는 번호 미기입")
    return (PASS if same and keeps is not False else FAIL), note, value, {}


def c_code(d):
    paths = sorted(HERE.glob("*.py"))
    found = scan_files(paths)
    cnt, note = scan_note(len(paths), found, "scripts")
    value = {"files": len(paths), "newline_arg": cnt["newline"], "py39_syntax": cnt["syntax"], "py310_only": cnt["py310"]}
    return (FAIL if found else PASS), note, value, {"found": ["%s %s" % (w, x) for _k, w, x in found]}


def c_code_copies(d):
    paths = []
    for name in COPY_DIRS:
        base = ROOT.joinpath(*name.split("/"))
        if base.is_dir():
            paths += [p for p in base.rglob("*.py") if not (set(p.relative_to(ROOT).parts) & WALK_SKIP)]
    paths = sorted(paths, key=lambda p: rel(p))
    if not paths:
        return SKIP, "사본 폴더의 Python 파일 0개", {}, {}
    found = scan_files(paths)
    cnt, note = scan_note(len(paths), found, "사본 폴더")
    value = {"files": len(paths), "newline_arg": cnt["newline"], "py39_syntax": cnt["syntax"], "py310_only": cnt["py310"]}
    return (WARN if found else PASS), note + (" · 수정 위치는 원본 리포" if found else ""), value, {"found": ["%s %s" % (w, x) for _k, w, x in found]}


def c_ledger(d):
    if d.args.no_samples:
        return SKIP, "--no-samples 지정", {}, {}
    script = HERE / "pm_ledger.py"
    if not script.is_file():
        return SKIP, "scripts/pm_ledger.py 부재", {}, {}
    base, value, parts = child(SAMPLES, "H_communication"), {}, []
    for name in LEDGER_INPUTS:
        p = base / name
        if not p.is_file():
            value[name] = "absent"
            parts.append("%s 부재" % name)
            continue
        rc, so, se = run_py(script, ["check", p.relative_to(ROOT)])
        value[name] = rc
        parts.append("%s 종료 코드 %s%s" % (name, rc, "" if rc == 0 else " — " + last_line(se or so)))
    ran = [v for v in value.values() if v != "absent"]
    if not ran:
        return SKIP, "견본 입력 부재 (%s)" % rel(base), value, {}
    return (PASS if all(v == 0 for v in ran) else FAIL), "pm_ledger.py check · " + " · ".join(parts), value, {}


def c_wbs_detail(d):
    if d.args.no_samples:
        return SKIP, "--no-samples 지정", {}, {}
    script = HERE / "wbs_detail.py"
    if not script.is_file():
        return SKIP, "scripts/wbs_detail.py 부재", {}, {}
    p = child(SAMPLES, "H_communication") / "wbs-detail.data.json"
    if not p.is_file():
        return SKIP, "견본 입력 부재 (%s)" % rel(p), {}, {}
    rc, so, se = run_py(script, ["check", p.relative_to(ROOT)])
    note = "wbs_detail.py check · %s 종료 코드 %s%s" % (p.name, rc, "" if rc == 0 else " — " + last_line(se or so))
    return (PASS if rc == 0 else FAIL), note, {p.name: rc}, {}


def c_seo(d):
    """SEO · GEO 점검 견본 재현 — 견본의 측정 원본에 적힌 인자로 다시 재서 내용이 같은지 본다(파싱한 JSON 끼리 비교)."""
    if d.args.no_samples:
        return SKIP, "--no-samples 지정", {}, {}
    script, base = HERE / "seo_geo.py", child(SAMPLES, SEO_SAMPLE)
    data, manual = base / "seo-geo.json", base / "seo-geo.manual.json"
    if not script.is_file() or not data.is_file():
        return SKIP, "scripts/seo_geo.py 또는 견본 측정 원본(%s) 미발견" % rel(data), {}, {}
    try:
        want = json.loads(data.read_bytes().decode("utf-8-sig"))
    except ValueError as e:
        return FAIL, "견본 측정 원본 읽기 실패 — %s" % e, {"ran": False}, {}
    meta = want.get("meta") or {}
    ws = child(child(SAMPLES, "F_publishing"), meta.get("ws") or "-")
    if not meta.get("ws") or not ws.is_dir():
        return WARN, "견본이 잰 퍼블리싱 폴더(%s) 부재 — SEO · GEO 견본 재점검 대상" % (meta.get("ws") or "기록 0건"), {"ran": False}, {}
    out = d.work / "seo"
    args = ["check", "--ws", ws.relative_to(ROOT), "--out", out]
    for flag, val in (("--date", meta.get("date")), ("--brand", meta.get("brand")), ("--exclude", ",".join(meta.get("exclude") or []))):
        if val:
            args += [flag, val]
    prd = child(child(SAMPLES, "B_prd"), PRD_SRC_NAME)
    if want.get("prd") and prd.is_dir():
        args += ["--prd", prd.relative_to(ROOT)]
    if manual.is_file():
        args += ["--manual", manual.relative_to(ROOT)]
    if meta.get("frd"):                                       # 견본이 화면설계서 입력과 견줘 쟀으면 같은 입력을 넘긴다
        frd_dir = child(SAMPLES, "D3_screen-design")
        frd = [frd_dir / n for n in meta["frd"] if (frd_dir / n).is_file()]
        if len(frd) != len(meta["frd"]):
            return WARN, "견본이 견준 화면설계서 입력(%s) 부재 — SEO · GEO 견본 재점검 대상" % " · ".join(meta["frd"]), {"ran": False}, {}
        args += ["--frd"] + [p.relative_to(ROOT) for p in frd]
    rc, so, se = run_py(script, args)
    made = out / "seo-geo.json"
    if rc not in (0, 1) or not made.is_file():                # 0 · 1 = 점검을 마친 것(1 = 실패 판정 보유) · 2 = 입력 오류
        return FAIL, "점검 실패(종료 코드 %s) — %s" % (rc, last_line(se or so)), {"ran": False}, {}
    try:
        got = json.loads(made.read_bytes().decode("utf-8-sig"))
    except ValueError as e:
        return FAIL, "다시 잰 측정 원본 읽기 실패 — %s" % e, {"ran": True}, {}
    same = got == want
    checks = sum(len(i.get("checks") or []) for i in got.get("items") or [])
    found = ((got.get("summary") or {}).get("findings") or {}).get("total")
    value = {"ran": True, "same_as_sample": same, "rc": rc, "checks": checks, "findings": found}
    note = "점검 %d개 · 지적 %s건 · 종료 코드 %s" % (checks, found, rc)
    if same:
        return PASS, "견본과 내용 동일 · " + note, value, {}
    keys = sorted(k for k in set(got) | set(want) if got.get(k) != want.get(k))
    return WARN, "견본과 차이(%s) · %s — 견본(%s) 재생성 여부 확인 대상" % (" · ".join(keys), note, rel(base)), value, {"differ": keys}


CHECKS = (
    ("환경", (
        ("python.version", "Python 버전", c_python),
        ("python.words", "Python 실행 낱말", c_words),
        ("python.packages", "Python 패키지", c_packages),
        ("python.stdout", "출력 인코딩", c_stdout),
        ("node", "Node", c_node),
        ("npx", "npx", c_npx),
        ("sass", "Sass", c_sass),
        ("chrome.path", "Chrome 경로", c_chrome),
        ("chrome.launch", "Chrome 헤드리스 기동", c_launch),
        ("chrome.font", "웹폰트 · 글자 폭", c_font),
        ("git.config", "git 설정", c_git_config),
        ("git.eol", "작업본 줄바꿈", c_git_eol),
        ("git.exec", "셸 스크립트 실행 권한", c_git_exec),
        ("names", "파일 이름(NFC · 대소문자)", c_names),
        ("fs", "작업 폴더 쓰기 · 볼륨", c_fs),
        ("shell", "bash · curl", c_shell),
    )),
    ("견본 재생성", (
        ("sample.prd", "PRD 견본 재생성", c_prd),
        ("sample.frd", "화면설계서(FRD) 견본 재생성", c_frd),
        ("sample.nfd", "NFD 파일 이름 모의", c_nfd),
        ("sample.crlf", "CRLF 원고 모의", c_crlf),
        ("code.py39", "Python 3.9 호환(scripts)", c_code),
        ("code.py39.copies", "Python 3.9 호환(사본 폴더)", c_code_copies),
        ("sample.ledger", "WBS · 통합관리대장 입력 점검", c_ledger),
        ("sample.wbs_detail", "WBS 상세판 입력 점검", c_wbs_detail),
        ("sample.seo", "SEO · GEO 점검 견본 재현", c_seo),
    )),
)


# ------------------------------------------------------------------ 실행

class Doctor:
    def __init__(self, args, enc0):
        self.args, self.enc0 = args, enc0
        self.items, self.local = [], {}
        self.work, self.chrome, self.chrome_ver, self.prd = None, "", "", None
        self.git_ok, self.git_why = git_ready()

    def check(self, cid, name, fn):
        try:
            status, note, value, local = fn(self)
        except Exception as e:                               # 한 항목의 오류가 나머지 점검을 멈추지 않게 한다
            status, note, value, local = FAIL, "점검 중 오류 — %s: %s" % (type(e).__name__, e), {}, {}
        self.items.append({"id": cid, "name": name, "status": status, "value": value})
        entry = {"note": note}
        entry.update(local or {})
        self.local[cid] = entry
        print("[%s] %s — %s" % (LABEL[status], name, note))
        sys.stdout.flush()

    def count(self):
        return {k: sum(1 for i in self.items if i["status"] == k) for k in (PASS, WARN, FAIL, SKIP)}

    def to_json(self):
        """checks 는 OS 가 달라도 같아야 하는 값(키 순서 고정), local 은 그 PC 에서만 뜻이 있는 값(시각 · 절대 경로 · 버전 · 근거 문구)."""
        return {"tool": "doctor", "format": 1, "summary": self.count(), "checks": self.items,
                "local": {"time": datetime.datetime.now().isoformat(timespec="seconds"),
                          "os": "%s (%s)" % ("Windows" if WIN else "macOS" if MAC else sys.platform, sys.platform),
                          "platform": platform.platform(), "python": sys.version.split()[0], "executable": sys.executable,
                          "root": str(ROOT), "checks": self.local}}


class KoHelp(argparse.RawDescriptionHelpFormatter):
    def add_usage(self, usage, actions, groups, prefix=None):
        return super().add_usage(usage, actions, groups, "사용법: " if prefix is None else prefix)


class Parser(argparse.ArgumentParser):
    def error(self, message):
        message = re.sub(r"^unrecognized arguments: ", "알 수 없는 인자: ", message)
        message = re.sub(r"^argument (.+?): expected one argument$", r"\1 값 누락", message)
        sys.stderr.write("[ERROR] 인자 오류 — %s (도움말: --help)\n" % message)
        sys.exit(2)


def stop(msg):
    sys.stderr.write("[ERROR] %s\n" % msg)
    sys.exit(2)


def parse_args(argv):
    ap = Parser(prog="doctor.py", add_help=False, formatter_class=KoHelp,
                description="실행 환경 · 견본 재생성 점검 (Windows · macOS · Linux 공통) — 리포 무변경 · 쓰기는 OS 임시 폴더의 작업 폴더 한 곳",
                epilog="종료 코드: 0 실패 0건 · 1 실패 1건 이상 · 2 잘못된 입력\n"
                       "예시 (macOS 는 python3):\n"
                       "  python scripts/doctor.py\n"
                       "  python scripts/doctor.py --json doctor-windows.json\n"
                       "JSON 의 checks 는 OS 가 달라도 같아야 하는 값 · local 은 그 PC 고유 값(시각 · 절대 경로 · 버전)")
    ap._optionals.title = "선택 인자"
    ap.add_argument("-h", "--help", action="help", help="도움말 표시 후 종료")
    ap.add_argument("--json", metavar="경로", help="결과 JSON 저장 경로 (키 순서 고정 · 두 OS 결과의 줄 단위 비교용)")
    ap.add_argument("--offline", action="store_true", help="인터넷이 필요한 점검(웹폰트 로드 · 글자 폭) 생략")
    ap.add_argument("--no-chrome", action="store_true", help="헤드리스 Chrome 기동 · 웹폰트 점검 생략")
    ap.add_argument("--no-samples", action="store_true", help="견본 재생성 점검(PRD · 화면설계서 · NFD · CRLF · 입력 점검 · SEO · GEO) 생략")
    ap.add_argument("--keep", action="store_true", help="임시 작업 폴더 유지 (경로 출력)")
    return ap.parse_args(argv)


def main(argv=None):
    enc0 = getattr(sys.stdout, "encoding", "") or ""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    args = parse_args(argv)
    json_path = None
    if args.json:
        json_path = Path(args.json).expanduser()
        if json_path.is_dir():
            stop("--json 값이 폴더 — 파일 경로 지정 필요: %s" % json_path)
        if not json_path.resolve().parent.is_dir():
            stop("--json 저장 폴더 미발견: %s" % json_path.resolve().parent)
    d = Doctor(args, enc0)
    d.work = Path(tempfile.mkdtemp(prefix="pjt-doctor-"))
    try:
        print("PJT-SI-Lifecycle 환경 점검 — %s · Python %s" % ("Windows" if WIN else "macOS" if MAC else sys.platform, sys.version.split()[0]))
        for title, checks in CHECKS:
            print("■ %s" % title)
            for cid, name, fn in checks:
                d.check(cid, name, fn)
    finally:
        if args.keep:
            print("임시 작업 폴더 유지: %s" % d.work)
        else:
            shutil.rmtree(str(d.work), ignore_errors=True)
    n = d.count()
    print("요약: 통과 %d · 주의 %d · 실패 %d · 생략 %d" % (n[PASS], n[WARN], n[FAIL], n[SKIP]))
    if json_path:
        try:
            envtools.write_text(json_path, json.dumps(d.to_json(), ensure_ascii=False, indent=2) + "\n")
        except OSError as e:
            stop("--json 저장 실패 — %s: %s" % (type(e).__name__, e))
        print("JSON 저장: %s" % json_path)
    return 1 if n[FAIL] else 0


if __name__ == "__main__":
    sys.exit(main())
