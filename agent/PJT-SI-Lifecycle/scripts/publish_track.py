#!/usr/bin/env python3
"""F 퍼블리싱 도구 — 마크업 환경 점검 · 코딩리스트 원본 · 코딩리스트 HTML · 누락 점검. 표준 라이브러리만 쓴다.

사용법 (리포 루트 기준):
    python scripts/publish_track.py env
    python scripts/publish_track.py init  --ws "output/{slug}/F. 퍼블리싱/{폴더}" --screens "{화면 목록.json | contract.json}" \
        --design "../../E. 디자인/{시안 폴더}" [--name --code --responsive 반응형|적응형 --method static|react --markup "HTML · SCSS · JavaScript"]
    python scripts/publish_track.py sass  --ws "…" [--sass "sass 실행 명령"]
    python scripts/publish_track.py check --ws "…" [--require all|made]
    python scripts/publish_track.py list  --ws "…" [--title --author --date]

env    Node · Sass 컴파일러가 있는지 본다(F-1 마크업 환경 확인의 준비 점검).
init   화면코드(D-2 화면명세서의 화면 목록 screen-list.json, 또는 디자인의 contract.json)에서 코딩리스트 원본 publish.json 을 만든다.
       --method 는 F-1에서 확정한 퍼블리싱 방식이다(정해진 기본이 없다 — static = 정적 HTML · SCSS · JavaScript / react = 페이지 컴포넌트 + 화면별 미리보기).
       주지 않으면 마크업 환경에 「퍼블리싱 방식 미확인」으로 적힌다.
       다시 돌리면 화면 목록은 새것으로, 퍼블리싱 쪽에서 적은 값(done · note · file · markup)은 그대로 둔다.
sass   assets/scss/*.scss(밑줄로 시작하지 않는 파일)를 assets/css/ 로 컴파일한다. 컴파일러가 없으면 설치 방법을 알린다.
check  화면코드 ↔ 디자인 화면 ↔ 퍼블리싱 화면을 맞춰 본다. 셋 중 하나라도 없는 화면이 있으면 실패(exit 1).
list   00_코딩리스트.html 을 만든다 — 화면마다 화면ID · 화면명 · 유형 · 상태 · 디자인 · 퍼블리싱 링크(새 탭) · 비고.

파일 규칙: 퍼블리싱 화면 = {작업 폴더}/{화면ID}.html · 디자인 화면 = {design}/{pc|mobile}/{화면ID}.html
          React 방식도 같다 — {화면ID}.html 은 그 화면의 미리보기(빌드 결과)이고 원본은 React 프로젝트의 페이지 컴포넌트다.
          팝업 · 레이어처럼 본 화면에 들어가는 화면ID(화면코드의 parent 가 있는 줄)는 파일을 따로 두지 않아도 된다 —
          본 화면 파일이나 상태 모음({본 화면ID}.states.html) 안의 data-screen="화면ID" 표시로 찾는다.
규칙 정본 rules/publishing.md. Python 3.9 호환.
"""
import argparse
import html
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import envtools                                              # Node · Sass 탐지 (Windows · macOS 공통)

TPL = ROOT / "templates" / "publish"
SKIP_TYPES = ("Menu", "Folder", "Group")
INSIDE_RE = re.compile(r"^(.+-\d{5})[PLTB]\d{1,2}$")       # 본 화면에 들어가는 화면ID(팝업 · 레이어 · 탭 · 바텀시트) = 본 화면ID + 접미사
KEEP = ("done", "note", "file", "design_file")          # 다시 만들 때 지키는 퍼블리싱 쪽 값
DEFAULT_MARKUP = {"구성": "HTML · SCSS · JavaScript", "HTML": "정적 HTML · 화면 하나 = 파일 하나(파일 이름 = 화면ID)",
                  "CSS": "SCSS(Sass) → CSS 컴파일 · 토큰 → 기본 → 컴포넌트 → 화면 순서의 부분 파일",
                  "JavaScript": "프레임워크 없이 순수 JavaScript",
                  "화면 대응 방식": "(PRD 프로젝트 스펙의 값 — 반응형 / 적응형)",
                  "지원 브라우저": "Chrome · Edge · Safari 최신 2개 판 · 삼성 인터넷",
                  "접근성": "키보드 조작 · 대체 글자 · 본문 대비 4.5:1 · 동작 줄이기 대응"}
METHOD_KEY = "퍼블리싱 방식"                                 # F-1에서 확정하는 값 — 정해진 기본이 없다(정적 / React)
METHOD_WORD = {"static": "정적(HTML · SCSS · JavaScript)", "react": "React(페이지 컴포넌트)"}
METHOD_UNSET = "미확인 — F-1에서 확정(정적 / React)"
STATIC_ROWS = ("구성", "HTML", "CSS", "JavaScript")
REACT_MARKUP = {"구성": "React · TypeScript(페이지 컴포넌트)", "HTML": "화면 하나 = 페이지 컴포넌트 하나(파일 이름 = 화면ID) · {화면ID}.html 은 화면별 미리보기(빌드 결과)",
                "CSS": "프로젝트의 스타일 방식 · 토큰 → 공통 컴포넌트 → 화면 순서", "JavaScript": "React · TypeScript"}
STATIC_TREE = ("00_코딩리스트.html        이 문서\n{화면ID}.html            퍼블리싱 화면 (화면 하나 = 파일 하나)\n"
               "assets/scss/            SCSS 원본 — _tokens · _base · _components · 화면별 부분 파일 → site.scss\n"
               "assets/css/             컴파일 결과 (직접 고치지 않음)\nassets/js/              스크립트\npublish.json            코딩리스트 원본 (상태 · 비고 · 마크업 환경)")
REACT_TREE = ("00_코딩리스트.html        이 문서\n{화면ID}.html            화면별 미리보기 (빌드 결과 — 직접 수정 금지)\n"
              "{React 프로젝트 폴더}/   package.json · 페이지 컴포넌트 {화면ID}.tsx (화면 하나 = 파일 하나) · 공통 컴포넌트 · 토큰\n"
              "publish.json            코딩리스트 원본 (상태 · 비고 · 마크업 환경)")


def esc(s):
    return html.escape(str(s if s is not None else ""), quote=True)


def today():
    return date.today().isoformat()


def read_json(p):
    p = Path(p)
    if not p.exists():
        sys.exit("[ERROR] 파일 없음: %s" % p)
    try:
        return json.loads(p.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as e:
        sys.exit("[ERROR] %s: JSON 오류 %d행 %d열 — %s" % (p.name, e.lineno, e.colno, e.msg))


def write_json(p, data):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    envtools.write_text(Path(p), json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def plist(ws):
    data = read_json(Path(ws) / "publish.json")
    if data.get("form") != "publish-list":
        sys.exit('[ERROR] publish.json: "form": "publish-list" 가 아닙니다.')
    return data


# ------------------------------------------------------------------ 환경

def find_sass(cmd=None, dirs=()):
    """Sass 컴파일러 실행 명령(리스트) — 지정값 → PATH · 전역 설치 → 작업 폴더의 node_modules → npx(설치된 것만). 탐지는 envtools.py."""
    return envtools.find_sass(cmd, dirs=list(dirs) + [ROOT])


def cmd_env(args):
    node = envtools.find_node()
    sass = find_sass(args.sass)
    print("[F 퍼블리싱 준비 점검]")
    print("  퍼블리싱 방식 정해진 기본 없이 F-1에서 확정 — 정적(HTML · SCSS · JavaScript) / React(페이지 컴포넌트) · 아래 Sass 는 정적 방식에서 사용")
    print("  Node         %s" % (node or "미설치 — SCSS 컴파일(sass)에 필요. CSS만 쓰기로 하면 없어도 된다"))
    print("  Sass         %s" % (" ".join(sass) if sass else "미설치 — npm install --save-dev sass (또는 npm i -g sass) 뒤 다시 확인"))
    print("  확인할 것    퍼블리싱 방식 · 마크업 구성 · 템플릿 방식 · CSS 방식 · JavaScript 라이브러리 · 화면 대응 방식(PRD) · 분기점 · 지원 브라우저 · 폴더와 파일 이름 · 접근성 수준")
    return 0


# ------------------------------------------------------------------ 코딩리스트 원본

def screens_from(path):
    data = read_json(path)
    rows = data.get("screens") if isinstance(data, dict) else data
    out = []
    for r in rows or []:
        sid = r.get("id") or r.get("screen_id") or r.get("화면ID")
        typ = r.get("type") or r.get("screen_type") or r.get("화면타입") or "Page"
        if not sid or str(sid).strip() in ("", "-") or typ in SKIP_TYPES:
            continue
        path_ = r.get("path") or []
        if isinstance(path_, str):
            path_ = [x.strip() for x in re.split(r"[>›]", path_) if x.strip()]
        group = r.get("group") or (path_[0] if path_ else "") or r.get("channel") or "화면"
        out.append({"id": str(sid).strip(), "title": r.get("title") or r.get("name") or r.get("label") or r.get("화면명") or "",
                    "type": typ, "no": str(r.get("no") or ""), "group": group, "channel": r.get("channel") or "",
                    "path": " › ".join(path_), "variant": r.get("variant") or "pc", "parent": str(r.get("parent") or "").strip(),
                    "done": False, "note": "", "file": "", "design_file": ""})
    ids = {s["id"] for s in out}
    for s in out:
        s["parent"] = parent_of(s, ids)
    return out


def parent_of(s, ids):
    """본 화면에 들어가는 화면(팝업 · 레이어)의 본 화면ID. 화면코드의 parent 값, 없으면 「본 화면ID + P1」 꼴에서 읽는다."""
    parent = str(s.get("parent") or "").strip()
    if not parent and (s.get("type") or "Page") != "Page":
        m = INSIDE_RE.match(s["id"])
        parent = m.group(1) if m else ""
    return parent if parent in ids and parent != s["id"] else ""


def cmd_init(args):
    ws = Path(args.ws)
    ws.mkdir(parents=True, exist_ok=True)
    pj = ws / "publish.json"
    old = read_json(pj) if pj.exists() else {}
    if args.screens:
        screens = screens_from(args.screens)
        prev = {s["id"]: s for s in old.get("screens", [])}
        for s in screens:
            for k in KEEP:
                if k in prev.get(s["id"], {}):
                    s[k] = prev[s["id"]][k]
        gone = [i for i in prev if i not in {s["id"] for s in screens}]
        added = [s["id"] for s in screens if s["id"] not in prev] if prev else []
    elif old:
        screens, gone, added = old.get("screens", []), [], []
    else:
        sys.exit("[ERROR] --screens 로 화면 목록(화면코드)을 주세요.")
    markup = dict(DEFAULT_MARKUP)
    markup.update(old.get("markup") or {})
    if args.method == "react":
        markup.update(REACT_MARKUP)
    elif args.method == "static":
        markup.update({k: DEFAULT_MARKUP[k] for k in STATIC_ROWS})
    known = (old.get("markup") or {})                                         # 방식 값이 생기기 전에 만든 원본 — 확정해 둔 구성이 HTML 이면 정적으로 읽는다
    legacy = METHOD_WORD["static"] if (known and METHOD_KEY not in known and str(known.get("구성") or "").startswith("HTML")) else ""
    method = METHOD_WORD.get(args.method or "") or markup.get(METHOD_KEY) or legacy or METHOD_UNSET
    markup = dict([(METHOD_KEY, method)] + [(k, v) for k, v in markup.items() if k != METHOD_KEY])   # 표의 첫 줄
    if args.markup:
        markup["구성"] = args.markup
    if args.responsive:
        markup["화면 대응 방식"] = args.responsive
    data = {"form": "publish-list",
            "_안내": "코딩리스트 원본 — 화면 목록은 init 을 다시 돌리면 화면코드 기준으로 갱신된다. 퍼블리싱 쪽에서 적는 값은 markup(F-1에서 확인한 마크업 환경) · "
                     "screens[].done(완료 여부) · note(비고) · file(파일 이름이 화면ID와 다를 때) · design_file · history 이고 다시 돌려도 지켜진다.",
            "project": args.name or old.get("project", ""), "code": args.code or old.get("code", ""),
            "source": envtools.nfc(Path(args.screens).name) if args.screens else old.get("source", ""),
            "design": (args.design if args.design is not None else old.get("design", "")).replace("\\", "/"),
            "markup": markup, "history": old.get("history", []), "updated": today(), "screens": screens}
    write_json(pj, data)
    for d in (("assets/scss", "assets/css", "assets/js") if method == METHOD_WORD["static"] else ()):   # 정적 방식의 폴더 — React 방식은 그 프로젝트의 구성을 따르고, 미확인이면 만들지 않는다
        (ws / d).mkdir(parents=True, exist_ok=True)
    print("[완료] 코딩리스트 원본 %s — 화면 %d (출처: %s) · 퍼블리싱 방식: %s" % (pj, len(screens), data["source"] or "-", method))
    if method == METHOD_UNSET:
        print("[확인] 퍼블리싱 방식 미확인 — F-1에서 확정한 뒤 --method static|react 로 다시 돌린다(정해진 기본이 없다)")
    if added or gone:
        print("[변경] 화면코드가 바뀜 — 더한 화면 %s / 빠진 화면 %s" % (" · ".join(added) or "-", " · ".join(gone) or "-"))
    return 0


# ------------------------------------------------------------------ 대조

def holds(path, sid):
    """파일 안에 그 화면ID 표시(data-screen="화면ID")가 있는가 — 본 화면 파일 안에 그린 팝업 · 레이어를 찾는다."""
    try:
        text = Path(path).read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return False
    return bool(re.search(r"data-screen\s*=\s*[\"'][^\"']*" + re.escape(sid) + r"(?![A-Za-z0-9])", text))


def inside(base, parent, sid):
    for name in (parent + ".states.html", parent + ".html"):
        p = Path(base) / name
        if p.exists() and holds(p, sid):
            return p
    return None


def files_of(ws, data, s, ids=()):
    ws = Path(ws)
    parent = parent_of(s, set(ids)) if ids else ""
    pub = ws / (s.get("file") or (s["id"] + ".html"))
    if parent and not s.get("file") and not pub.exists():
        pub = inside(ws, parent, s["id"]) or pub
    design = None
    if data.get("design"):
        base = (ws / data["design"]).resolve()
        variant = s.get("variant") or "pc"
        design = base / (s.get("design_file") or ("%s/%s.html" % (variant, s["id"])))
        if parent and not s.get("design_file") and not design.exists():
            design = inside(base / variant, parent, s["id"]) or design
    return pub, design


def survey(ws, data):
    rows = []
    ids = {s["id"] for s in data["screens"]}
    done_of = {s["id"]: bool(s.get("done")) for s in data["screens"]}
    for s in data["screens"]:
        pub, design = files_of(ws, data, s, ids)
        parent = parent_of(s, ids)
        has_pub, has_design = pub.exists(), bool(design and design.exists())
        held = bool(parent and has_pub and pub.name != s["id"] + ".html")      # 본 화면 파일 안에 있는 화면
        done = bool(s.get("done")) or (held and done_of.get(parent, False))
        status = "완료" if (has_pub and done) else ("작업 중" if has_pub else "미착수")
        rows.append({"s": s, "pub": pub, "design": design, "has_pub": has_pub, "has_design": has_design, "status": status,
                     "parent": parent, "held": held})
    n = len(rows)
    summary = {"screens": n, "design": sum(r["has_design"] for r in rows), "publish": sum(r["has_pub"] for r in rows),
               "done": sum(r["status"] == "완료" for r in rows), "doing": sum(r["status"] == "작업 중" for r in rows),
               "todo": sum(r["status"] == "미착수" for r in rows),
               "files": len({str(r["pub"]) for r in rows if r["has_pub"]})}
    return rows, summary


def cmd_check(args):
    data = plist(args.ws)
    rows, s = survey(args.ws, data)
    print("[코딩리스트 점검] 화면코드 %d · 디자인 화면 %d · 퍼블리싱 화면 %d · 완료 %d · 작업 중 %d · 미착수 %d" % (
        s["screens"], s["design"], s["publish"], s["done"], s["doing"], s["todo"]))
    bad = 0
    for r in rows:
        miss = [k for k, ok in (("디자인", r["has_design"]), ("퍼블리싱", r["has_pub"])) if not ok]
        if args.require == "made" and not r["has_pub"]:
            miss = [m for m in miss if m == "디자인" and r["has_pub"]]
        if miss:
            bad += 1
            hint = ' (본 화면 %s 의 파일이나 상태 모음 .states.html 안에 data-screen="%s" 표시가 있으면 찾는다)' % (r["parent"], r["s"]["id"]) if r["parent"] else ""
            print("  [누락] %s %s — %s 화면 없음%s" % (r["s"]["id"], r["s"]["title"], " · ".join(miss), hint))
    extra = sorted(p.name for p in Path(args.ws).glob("*.html")
                   if p.name not in {r["pub"].name for r in rows} and not p.name.startswith("00_") and not p.name.endswith(".states.html"))
    if extra:
        print("  [참고] 화면코드에 없는 퍼블리싱 파일: %s — 화면코드(D-2)에 먼저 넣는다" % " · ".join(extra))
    ok = bad == 0
    print("  결과: %s" % (("통과 — 화면코드 · 디자인 · 퍼블리싱이 모두 있음" if args.require == "all" else "통과 — 만든 화면 기준(전체 확인은 --require all)") if ok else
                         "미통과 — 누락 %d개 화면. 만들거나, 범위에서 뺀 화면이면 화면코드(D-2)에서 먼저 뺀다" % bad))
    return 0 if ok else 1


# ------------------------------------------------------------------ Sass

def cmd_sass(args):
    ws = Path(args.ws)
    src, dst = ws / "assets" / "scss", ws / "assets" / "css"
    entries = sorted(p for p in src.glob("*.scss") if not p.name.startswith("_"))
    if not entries:
        sys.exit("[ERROR] 컴파일할 SCSS 0건: %s (밑줄로 시작하지 않는 .scss 대상)" % src)
    sass = find_sass(args.sass, dirs=[ws])
    if not sass:
        sys.exit("[ERROR] Sass 컴파일러 미발견 — npm install --save-dev sass 뒤 `--sass \"npx sass\"` 로 재실행. "
                 "CSS만 쓰기로 정한 경우 이 단계 생략")
    env = envtools.tool_env()                                # 찾은 node 의 폴더를 PATH 맨 앞에 — PATH 밖 설치(nvm · Homebrew · 사용자 영역)에서도 sass 가 node 를 찾는다
    dst.mkdir(parents=True, exist_ok=True)
    for e in entries:
        out = dst / (e.stem + ".css")
        try:
            r = subprocess.run(sass + ["--no-source-map", "--style=expanded", str(e), str(out)], capture_output=True, env=env)
        except OSError as err:
            sys.exit("[ERROR] Sass 실행 실패 — %s (%s: %s) · --sass 값 또는 SASS 환경 변수 확인 필요" % (" ".join(sass), type(err).__name__, err))
        if r.returncode != 0:
            sys.exit("[ERROR] %s 컴파일 실패\n%s" % (e.name, r.stderr.decode("utf-8", "replace")))
        print("[완료] %s → %s" % (e.name, out))
    return 0


# ------------------------------------------------------------------ 코딩리스트 HTML

def rel(ws, p):
    """작업 폴더(ws)에서 본 p 의 상대 경로 — 구분자는 / 로 고정. 두 경로를 실제 위치로 푼 뒤 잰다(연결 폴더 · 상대 입력에서도 같은 값).

    드라이브가 달라 상대 경로를 만들 수 없으면(Windows) file:// 주소를 돌려준다.
    """
    a, b = Path(p).resolve(), Path(ws).resolve()
    try:
        return Path(os.path.relpath(str(a), str(b))).as_posix()
    except ValueError:
        return a.as_uri()


def link(ws, p, text):
    return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (esc(rel(ws, p)), esc(text))


def cmd_list(args):
    ws = Path(args.ws)
    data = plist(ws)
    rows, s = survey(ws, data)
    css = (TPL / "list.css").read_text(encoding="utf-8")
    title = args.title or ("%s 퍼블리싱 코딩리스트" % (data.get("project") or envtools.nfc(ws.name)))
    day = args.date or today()
    if args.author and not any(h.get("date") == day for h in data.get("history", [])):
        data.setdefault("history", []).insert(0, {"date": day, "author": args.author, "pages": "전체", "note": "코딩리스트 생성"})
        write_json(ws / "publish.json", data)
    groups = {}
    for r in rows:
        groups.setdefault(r["s"].get("group") or "화면", []).append(r)
    mark = {"완료": "y", "작업 중": "p", "미착수": "b"}
    blocks = []
    for i, (g, rs) in enumerate(groups.items(), 1):
        trs = []
        for r in rs:
            x = r["s"]
            d = link(ws, r["design"], "디자인 열기") if r["has_design"] else '<span class="none">미제작</span>'
            p = link(ws, r["pub"], envtools.nfc(r["pub"].name)) if r["has_pub"] else '<span class="none">미제작</span>'
            name = esc(x.get("path") or x["title"])
            trs.append('<tr><td data-label="IA No" class="nw num">%s</td><td data-label="화면 ID" class="nw"><code>%s</code></td>'
                       '<td data-label="화면">%s</td><td data-label="유형" class="nw">%s</td>'
                       '<td data-label="상태" class="nw"><span class="kd kd-%s"><i class="mk" aria-hidden="true"></i>%s</span></td>'
                       '<td data-label="디자인" class="nw">%s</td><td data-label="퍼블리싱" class="nw">%s</td><td data-label="비고">%s</td></tr>' % (
                           esc(x.get("no") or "-"), esc(x["id"]), name, esc(x.get("type") or "Page"),
                           mark[r["status"]], r["status"], d, p, esc(x.get("note") or "")))
        blocks.append('<h3 id="screens-%d">%s <span class="cnt num">%d</span></h3>\n<div class="tbl"><table class="stack">'
                      '<tr class="th-row"><th>IA No</th><th>화면 ID</th><th>화면</th><th>유형</th><th>상태</th><th>디자인</th><th>퍼블리싱</th><th>비고</th></tr>\n%s</table></div>'
                      % (i, esc(g), len(rs), "\n".join(trs)))
    env_rows = "\n".join("<tr><th>%s</th><td>%s</td></tr>" % (esc(k), esc(v)) for k, v in (data.get("markup") or {}).items())
    hist = data.get("history") or []
    hist_rows = "\n".join('<tr><td class="nw num">%s</td><td class="nw">%s</td><td>%s</td><td>%s</td></tr>' % (
        esc(h.get("date", "")), esc(h.get("author", "")), esc(h.get("pages", "")), esc(h.get("note", ""))) for h in hist) or \
        '<tr><td colspan="4" class="none">기록 전</td></tr>'
    hist_comment = "\n".join("  [%s] %s · 수정 페이지: %s · 내역: %s" % (
        str(h.get("date", "")).replace("-", ""), h.get("author") or "-", h.get("pages") or "전체", h.get("note") or "-") for h in hist) or \
        "  [%s] %s · 수정 페이지: 전체 · 내역: 코딩리스트 생성" % (day.replace("-", ""), args.author or "-")
    stats = "".join('<div class="stat"><div class="v num">%d<span class="u">개</span></div><div class="l">%s</div></div>' % (v, k) for k, v in (
        ("화면코드", s["screens"]), ("디자인 화면", s["design"]), ("퍼블리싱 화면", s["publish"]),
        ("완료", s["done"]), ("작업 중", s["doing"]), ("미착수", s["todo"])))
    page = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="revision" content="%(rev)s">
<!-- ═══ 수정 이력 ═══
%(hc)s
-->
<meta name="robots" content="noindex, nofollow">
<title>%(title)s</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<style>
%(css)s
</style>
</head>
<body>
<header class="cover">
  <div class="in">
    <p class="run">%(project)s</p>
    <h1>%(title)s</h1>
    <i class="mark" aria-hidden="true"></i>
    <p class="lead">화면코드 순서로 디자인 화면과 퍼블리싱 화면을 맞춰 본 목록. 링크를 누르면 그 화면이 새 탭으로 열림</p>
    <dl class="meta"><div><dt>기준</dt><dd>화면코드 %(source)s</dd></div><div><dt>마크업</dt><dd>%(markup)s</dd></div><div><dt>화면 대응</dt><dd>%(resp)s</dd></div><div><dt>작성</dt><dd>%(author)s · %(day)s</dd></div></dl>
  </div>
</header>
<nav class="bar" aria-label="장">
  <div class="in tabs"><a class="tab" href="#screens"><span class="tab-n num">01</span>화면 목록</a><a class="tab" href="#env"><span class="tab-n num">02</span>마크업 환경과 폴더 규칙</a><a class="tab" href="#history"><span class="tab-n num">03</span>개정 이력</a></div>
</nav>
<main class="in page">
<section class="sec" id="screens">
  <header class="sec-head"><h2>화면 목록</h2><span class="sec-num num" aria-hidden="true">01</span></header>
  <div class="stats">%(stats)s</div>
  <p class="note">상태 표시: <span class="kd kd-y"><i class="mk" aria-hidden="true"></i>완료</span> <span class="kd kd-p"><i class="mk" aria-hidden="true"></i>작업 중</span> <span class="kd kd-b"><i class="mk" aria-hidden="true"></i>미착수</span> · 화면코드 · 디자인 · 퍼블리싱이 모두 있어야 완료 처리 가능</p>
%(blocks)s
</section>
<section class="sec" id="env">
  <header class="sec-head"><h2>마크업 환경과 폴더 규칙</h2><span class="sec-num num" aria-hidden="true">02</span></header>
  <div class="tbl"><table class="kv">
%(env)s
  </table></div>
  <pre class="tree">%(tree)s</pre>
</section>
<section class="sec" id="history">
  <header class="sec-head"><h2>개정 이력</h2><span class="sec-num num" aria-hidden="true">03</span></header>
  <div class="tbl"><table><tr class="th-row"><th>날짜</th><th>작성</th><th>수정 화면</th><th>내역</th></tr>
%(hist)s
  </table></div>
</section>
</main>
</body>
</html>
""" % {"rev": day.replace("-", ""), "hc": hist_comment, "title": esc(title), "css": css, "project": esc(data.get("project") or ""),
       "source": esc(data.get("source") or "-"), "markup": esc((data.get("markup") or {}).get("구성", "")),
       "resp": esc((data.get("markup") or {}).get("화면 대응 방식", "")), "author": esc(args.author or "-"), "day": esc(day),
       "stats": stats, "blocks": "\n".join(blocks), "env": env_rows, "hist": hist_rows,
       "tree": esc(REACT_TREE if (data.get("markup") or {}).get(METHOD_KEY) == METHOD_WORD["react"] else STATIC_TREE)}
    out = ws / "00_코딩리스트.html"
    envtools.write_text(out, page)
    print("[완료] %s — 화면코드 %d · 디자인 %d · 퍼블리싱 %d · 완료 %d" % (out, s["screens"], s["design"], s["publish"], s["done"]))
    return 0


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="F 퍼블리싱 도구 — 환경 점검 · 코딩리스트 원본 · 코딩리스트 HTML · 누락 점검")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("env", help="Node · Sass 준비 점검")
    p.add_argument("--sass", help="Sass 실행 명령(예: \"npx sass\")")
    p.set_defaults(fn=cmd_env)
    p = sub.add_parser("init", help="화면코드에서 코딩리스트 원본(publish.json) 만들기")
    p.add_argument("--ws", required=True, help="퍼블리싱 폴더")
    p.add_argument("--screens", help="화면 목록(screen-list.json) 또는 디자인의 contract.json")
    p.add_argument("--design", help="디자인 시안 폴더 — 퍼블리싱 폴더 기준 상대 경로")
    p.add_argument("--name", help="서비스명")
    p.add_argument("--code", help="프로젝트 코드")
    p.add_argument("--method", choices=("static", "react"), help="F-1에서 확정한 퍼블리싱 방식 — static 정적 HTML · SCSS · JavaScript / react 페이지 컴포넌트 + 화면별 미리보기 (기본값 미지정)")
    p.add_argument("--markup", help="마크업 구성을 직접 적을 때(예: \"HTML · CSS · JavaScript\")")
    p.add_argument("--responsive", help="화면 대응 방식 — PRD에 적힌 값(반응형 / 적응형 · 분기점)")
    p.set_defaults(fn=cmd_init)
    p = sub.add_parser("sass", help="SCSS → CSS 컴파일")
    p.add_argument("--ws", required=True)
    p.add_argument("--sass", help="Sass 실행 명령(예: \"npx sass\")")
    p.set_defaults(fn=cmd_sass)
    p = sub.add_parser("check", help="화면코드 ↔ 디자인 ↔ 퍼블리싱 대조")
    p.add_argument("--ws", required=True)
    p.add_argument("--require", choices=("all", "made"), default="all", help="all 전 화면(기본) · made 만든 화면만")
    p.set_defaults(fn=cmd_check)
    p = sub.add_parser("list", help="00_코딩리스트.html 만들기")
    p.add_argument("--ws", required=True)
    p.add_argument("--title", help="문서 제목")
    p.add_argument("--author", default="", help="작성자")
    p.add_argument("--date", help="작성일자 YYYY-MM-DD (기본 오늘)")
    p.set_defaults(fn=cmd_list)
    args = ap.parse_args()
    sys.exit(args.fn(args))


if __name__ == "__main__":
    main()
