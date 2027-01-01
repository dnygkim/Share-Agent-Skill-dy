#!/usr/bin/env python3
"""E 디자인 도구 — 준비 점검 · 화면 계약 · 추적 점검 · 내보내기 · 레퍼런스. 표준 라이브러리만 쓴다.

    python scripts/design_track.py skills [--json] [--no-update]
    python scripts/design_track.py init   --ws "output/{slug}/_workspace/design" --frd "output/{slug}/_workspace/frd-*.json"
    python scripts/design_track.py check  --ws "output/{slug}/_workspace/design" [--require key|all|none] [--md 표.md] [--screens 화면목록.json]
    python scripts/design_track.py export --ws "output/{slug}/_workspace/design" --output "output/{slug}/E. 디자인/{폴더}" [--shots [--narrow] [--shot-format jpg]]
    python scripts/design_track.py measure --ws "output/{slug}/_workspace/design" [--widths 1440,768,390] [--screen 화면ID] [--json 결과.json]
    python scripts/design_track.py kit    --ws "output/{slug}/_workspace/design" [--check] [--force]
    python scripts/design_track.py astryx setup  --ws "output/{slug}/_workspace/design" [--version 판 | --upgrade]
    python scripts/design_track.py astryx run    --ws "output/{slug}/_workspace/design" -- build "화면이 하는 일"
    python scripts/design_track.py astryx export --ws "output/{slug}/_workspace/design" [--screen 화면ID …] [--author 작성자] [--note "바꾼 것"]
    python scripts/design_track.py astryx export --ws "output/{slug}/F. 퍼블리싱/{폴더}" --flat [--author 작성자]    # 퍼블리싱 방식이 React 일 때의 화면별 미리보기
    python scripts/design_track.py astryx status --ws "output/{slug}/_workspace/design" [--latest]
    python scripts/design_track.py ref add    --ws "output/{slug}/_workspace/design" (--url 주소 | --image 파일 …) [--view mobile] [--take "가져올 것"] [--role anchor] [--by self]
    python scripts/design_track.py ref list   --ws "output/{slug}/_workspace/design" [--md]
    python scripts/design_track.py ref remove --ws "output/{slug}/_workspace/design" --no 번호
    python scripts/design_track.py ref sheet  --ws "output/{slug}/_workspace/design" [--screen 화면ID]

skills  E 디자인이 쓰는 스킬 6종(ui-ux-pro-max · impeccable · taste-skill · hallmark · web-design-guidelines · frontend-design)이
        이 PC에 설치돼 있는지, 스킬 폴더가 어디인지(스킬의 스크립트를 부를 때 쓰는 경로), 없으면 어떻게 대신하는지 보여 준다.
kit     taste-skill 키트(그 스킬의 assets/)를 작업 폴더 assets/ 에 맞춘다 — 없는 파일은 복사하고, 복사한 뒤 손대지 않은 옛 판은 지금 스킬 판으로 바꾼다.
        키트에 없는 프로젝트 파일(tokens.css · site.css …)과 손댄 키트 파일은 그대로 둔다(--force 는 손댄 파일도 스킬의 것으로 되돌린다). --check 는 대조만 한다.
        스킬이 갱신되면 옛 키트 사본은 그 스킬의 마감 게이트에서 kit-edited(면제 불가)로 걸린다 — 갱신 뒤에 한 번 돌린다. 기록: {작업 폴더}/taste-kit.json
astryx  작업 화면의 컴포넌트 시스템 Astryx(meta/astryx · npm 패키지 · 스킬이 아니다)를 작업 폴더 astryx/ 에 판을 고정해 설치하고(setup),
        그 CLI 에 명령을 넘기고(run — 맞는 페이지 템플릿 찾기 build · 부품 문서 component · 틀 받기 template), 화면 원본(astryx/src/pages/{화면ID}.tsx)을
        시안 파일({pc|mobile}/{화면ID}.html — 한 파일 · 스크립트 포함)로 내보낸다(export — 테마 빌드 · lang · data-screen · 수정 이력 메타 · 웹폰트 조각까지).
        내보낸 HTML 은 손으로 고치지 않는다 — 원본을 고치고 다시 내보낸다. Node 22.13 이상 필요. 기록: {작업 폴더}/astryx.json
init    화면 계약(contract.json)을 만든다 — 화면설계서 입력(frd-*.json)에서 화면별 요소 번호 · 이름 · 규칙 · 상태 · 이동을 옮긴다.
        화면설계서 없이 시작하면 --screens(화면 목록)로 뼈대만 만들거나 templates/design/contract.json 을 베껴 직접 쓴다.
        이미 있는 계약에 다시 돌리면 화면설계서가 바뀐 곳만 갱신하고, 시안 쪽에서 적은 값(mode · key · waived · note)은 지킨다.
check   추적 점검 — 계약의 요소 번호가 시안에 data-sb 로 있는지, 화면 사이 이동이 표시됐는지 본다. 디자인 품질은 보지 않는다.
        --screens(D-2 화면 목록)를 주면 화면 목록에는 있고 계약에는 없는 화면ID 도 알린다(--require all 이면 누락으로 센다).
measure 화면 깨짐 측정 — 시안을 정한 폭으로 열어 문서 폭 넘침 · 화면 밖으로 나간 요소 · 좁은 폭(500 이하)의 44px 미만 누르는 영역을 잰다. Chrome 필요.
        요소 중첩 · 잘린 글자는 재지 않는다 — 캡처에서 눈으로 본다.
export  산출물 폴더를 만든다 — 시안(assets · pc · mobile) 복사 + 시안 보드 index.html + trace.json (+ --shots 발송용 이미지 — 좁은 폭은 첫 화면 한 장 포함).
ref     레퍼런스(수준의 기준) — add 는 주소의 첫 화면 · 긴 화면을 찍거나 받은 이미지를 복사해 {작업 폴더}/refs/ 에 모으고,
        list 는 목록(--md 는 프롬프트 md 에 붙일 표), remove 는 등록 취소, sheet 는 시안 첫 화면과 레퍼런스 첫 화면을 나란히 놓은 refs/compare.png 를 만든다.
        주소 캡처는 scripts/chrome_cdp.py — 쿠키 안내 · 팝업처럼 화면을 가리는 층을 숨기고 찍는다(누르거나 동의하지 않는다).
        refs/ 는 작업 폴더에만 둔다 — export 가 복사하지 않는다.

시안 파일     {작업 폴더}/{pc|mobile}/{화면ID}.html           본 화면   <body data-screen="화면ID"> · 요소에 data-sb="번호"
              {작업 폴더}/{pc|mobile}/{화면ID}.states.html    상태 시안 (팝업 · 빈 결과 · 오류 같은 조각을 모아 그린 것 · 있을 때)
모듈 스크립트(<script type="module">)를 쓰는 화면(taste-skill 키트로 만든 화면)은 file:// 로 열면 브라우저가 그 스크립트를 막는다 — measure ·
export --shots · ref sheet 는 그런 화면을 만나면 화면 폴더의 위 폴더를 127.0.0.1 임시 서버로 열어 스크립트가 도는 모습으로 재고 찍는다.
발송용 이미지는 창 높이를 고정한 채 한 화면씩 내려가며 이어 붙인다(화면 높이에 맞춘 구역이 늘어나지 않는다 · scripts/chrome_cdp.py).
규칙은 rules/design-track.md, 시안 쓰는 법은 guides/design-draft.md.
"""
import argparse
import datetime
import glob
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.parse
from html.parser import HTMLParser
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import envtools                                              # Node · Chrome 탐지 (Windows · macOS 공통)

TPL = ROOT / "templates" / "design"
VARIANTS = ("pc", "mobile")
VIEWPORT = {"pc": (1440, 900), "mobile": (390, 844)}
MEASURE_PREFIX, WRAP_PREFIX = ".dt-measure-", ".dt-wrap-"    # 측정용 임시 사본 접두사 — "._" 로 시작하면 macOS 의 동반 파일(AppleDouble)로 다뤄진다
JUNK_NAMES = ("thumbs.db", "desktop.ini")                     # OS 가 폴더에 끼워 넣는 파일 (숨김 파일 · .DS_Store 는 점으로 시작해 따로 걸린다)
SHOT_WAIT = 3000                                             # 캡처 전 기다리는 가상 시간(ms) — 자동 전환(보통 5초)이 돌기 전의 첫 모습을 찍는다
TOUCH_MIN = 44                                               # 좁은 폭에서 누르는 영역의 하한(px) — guides/design-draft.md §6 의 5번
KIND_LABEL = {"el": "요소", "state": "상태", "popup": "팝업"}
MODE_LABEL = {"persuade": "설득", "operate": "작업", "read": "읽기", "experience": "작품"}
KEEP_SCREEN = ("mode", "key", "waived", "note")            # 다시 만들 때 지키는 시안 쪽 값
KEEP_TOP = ("history", "direction", "note")
LIVE_MAX = 20000                                             # 이어 붙이는 캡처(모듈 스크립트를 쓰는 화면)의 높이 한도(px)
TASTE_NODE_MIN = 22                                          # taste-skill 의 스크립트(뽑기 · 검사 · 게이트 · 캡처)가 요구하는 Node 판
KIT_NOTE = "taste-kit.json"                                  # 작업 폴더에 남기는 키트 복사 기록 — 스킬 판 · 날짜 · 파일별 지문
INSIDE_RE = re.compile(r"^(.+-\d{5})[PLTB]\d{1,2}$")       # 본 화면에 들어가는 화면ID(팝업 · 레이어 · 탭 · 바텀시트) = 본 화면ID + 접미사


def esc(s):
    return html.escape(str(s), quote=True)


def today():
    return datetime.date.today().isoformat()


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


def expand(patterns):
    out = []
    for pat in patterns or []:
        got = sorted(glob.glob(pat))
        out += got if got else [pat]
    return out


# ------------------------------------------------------------------ skills

SKILLS = [
    {"name": "ui-ux-pro-max", "stage": "E-1 자료 조사", "role": "스타일 · 색 · 서체 조합 · UX 지침 검색(추천값)",
     "tool": "scripts/search.py",
     "install": ["claude plugin marketplace add nextlevelbuilder/ui-ux-pro-max-skill",
                 "claude plugin install ui-ux-pro-max@ui-ux-pro-max-skill"],
     "fallback": "자료 조사를 건너뛰고 방향 라운드로 간다 — 프롬프트 md 「입력 자료」에 「자료 조사 미실시」"},
    {"name": "impeccable", "stage": "E-1 · E-2 · E-3 제작(작업 · 읽기 화면) · 기준 문서 · 검사", "role": "제품 사실 · 화면 모드 · 방향 라운드 · 제작(taste-skill 이 없으면 전 화면) · 마감 검토 · DESIGN.md · 비평 · 감사 · 다듬기",
     "tool": "scripts/impeccable",
     "install": ["claude plugin marketplace add pbakaus/impeccable", "claude plugin install impeccable@impeccable"],
     "fallback": "frontend-design의 2단계(설계 계획 → 제작)로 만들고 guides/design-draft.md 의 하한을 직접 지킨다"},
    {"name": "taste-skill", "stage": "E-1 · E-2 · E-3 설득 화면 제작 · 마감 게이트", "role": "설득 화면(메인 · 랜딩 · 소개 · 프로모션) 제작 — 팔레트 · 서체 · 첫 화면 뽑기(deal) · 키트 · 브라우저 검사 · 마감 게이트",
     "tool": "scripts/gate.mjs",
     "install": ["claude plugin marketplace add Leonxlnx/taste-skill", "claude plugin install taste-skill@taste-skill"],
     "fallback": "설득 화면도 impeccable로 만든다(방향 라운드 → 제작 → 마감 검토 — 종전 경로)"},
    {"name": "hallmark", "stage": "E-2 · E-3 AI 티 점검", "role": "audit(고치지 않는 리포트) · sloplint",
     "tool": "scripts/sloplint.mjs",
     "install": ["claude plugin marketplace add Nutlope/hallmark", "claude plugin install hallmark@hallmark"],
     "fallback": "impeccable detect 결과만으로 AI 티 점검을 대신하고 리포트에 「hallmark 미실행」"},
    {"name": "web-design-guidelines", "stage": "E-2 · E-3 규칙 검사", "role": "웹 인터페이스 지침 대조(파일:줄)",
     "tool": "references/command.md",
     "install": ["npx skills add https://github.com/vercel-labs/agent-skills --skill web-design-guidelines",
                 "(또는 그 리포의 skills/web-design-guidelines 폴더를 ~/.claude/skills/ 에 복사)"],
     "fallback": "impeccable audit의 접근성 · 반응형 항목으로 대신하고 리포트에 「규칙 검사 미실행」"},
    {"name": "frontend-design", "stage": "E-2 빠른 시안 · 대체 제작", "role": "설계 계획(색 · 서체 · 레이아웃 · 원칙) 후 한 장 제작",
     "tool": "SKILL.md",
     "install": ["claude plugin install frontend-design@claude-plugins-official"],
     "fallback": "빠른 시안도 impeccable로 만든다(표준 경로)"},
]
# 설치 방법에 따라 스킬 폴더 이름이 다른 것 — 플러그인은 taste-skill, 스킬 폴더로 들이면 SKILL.md 의 이름(design-taste-frontend)이다.
ALIASES = {"taste-skill": ("design-taste-frontend",)}
# SKILL.md 머리에 version 줄이 없는 스킬 — 설명 글에서 판을 읽는다.
VERSION_RE = {"taste-skill": r"tasteskill\s+(\d+(?:\.\d+)+)"}


def skill_entry(name):
    return next((s for s in SKILLS if s["name"] == name), None)


def config_dirs():
    out = []
    for c in (os.environ.get("CLAUDE_CONFIG_DIR"), str(Path.home() / ".claude")):
        if c and Path(c).is_dir() and Path(c).resolve() not in [p.resolve() for p in out]:
            out.append(Path(c))
    return out


def plugin_roots(cfg):
    """설치된 플러그인 폴더 — installed_plugins.json, 없으면 cache 아래를 훑는다."""
    roots = []
    reg = cfg / "plugins" / "installed_plugins.json"
    if reg.exists():
        try:
            data = json.loads(reg.read_text(encoding="utf-8-sig"))
            for entries in (data.get("plugins") or {}).values():
                for e in entries if isinstance(entries, list) else []:
                    if e.get("installPath"):
                        roots.append((Path(e["installPath"]), str(e.get("version") or "")))
        except (json.JSONDecodeError, OSError):
            pass
    if not roots:
        for p in (cfg / "plugins" / "cache").glob("*/*/*"):
            if p.is_dir():
                roots.append((p, p.name))
    return roots


def find_skill_md(base, name, depth=5):
    """base 아래에서 폴더 이름이 name 인 SKILL.md 를 찾는다(얕은 쪽 먼저)."""
    base = Path(base)
    if not base.is_dir():
        return None
    level = [base]
    for _ in range(depth + 1):
        nxt = []
        for d in level:
            if d.name == name and (d / "SKILL.md").exists():
                return d / "SKILL.md"
            try:
                nxt += [c for c in d.iterdir() if c.is_dir() and c.name not in ("node_modules", ".git", "site", "docs", "eval")]
            except OSError:
                pass
        level = nxt
    return None


def skill_version(md, hint="", pattern=""):
    """SKILL.md 머리의 version 줄. 없으면 pattern(그 스킬의 설명 글에서 판을 읽는 정규식)으로 찾고, 그래도 없으면 hint."""
    try:
        head = md.read_text(encoding="utf-8-sig", errors="replace")[:1500]
    except OSError:
        return hint
    fm = re.match(r"^---\s*\n(.*?)\n---", head, re.S)
    m = re.search(r'^\s*version:\s*"?([\w.\-]+)"?', fm.group(1), re.M) if fm else None
    if not m and pattern:
        m = re.search(pattern, head)
    return m.group(1) if m else hint


def locate_skill(name):
    names = (name,) + tuple(ALIASES.get(name, ()))               # 폴더 이름 후보 — 스킬 이름과 다른 이름(ALIASES)까지
    pattern = VERSION_RE.get(name, "")
    seen = []
    for n in names:
        for cfg in config_dirs():
            seen.append((cfg / "skills" / n / "SKILL.md", "스킬 폴더", ""))
        seen.append((Path.home() / ".agents" / "skills" / n / "SKILL.md", "스킬 폴더", ""))
        for base in (ROOT, Path.cwd()):
            seen.append((base / ".claude" / "skills" / n / "SKILL.md", "프로젝트 스킬", ""))
    for md, how, ver in seen:
        if md.exists():
            return {"installed": True, "how": how, "dir": str(md.parent), "version": skill_version(md, ver, pattern)}
    for cfg in config_dirs():
        for root, ver in plugin_roots(cfg):
            for n in names:
                md = find_skill_md(root, n)
                if md:
                    return {"installed": True, "how": "플러그인", "dir": str(md.parent), "version": skill_version(md, ver, pattern)}
    return {"installed": False, "how": "", "dir": "", "version": ""}


def node_major(version):
    """Node 판 글자("v24.1.0")의 맨 앞 숫자. 읽지 못하면 0."""
    m = re.match(r"v?(\d+)", version or "")
    return int(m.group(1)) if m else 0


def find_node():
    return envtools.find_node()


def find_chrome(required=False):
    return envtools.find_chrome(required)


def cmd_skills(args):
    upd = {}
    if not getattr(args, "no_update", False):                    # 외부 스킬 최신 판 확인 · 갱신 — 하루 1회(scripts/skills_update.py)
        try:
            import skills_update
            skills_update.daily(quiet=bool(args.json))
            upd = skills_update.load_state()
        except Exception as e:                                   # 갱신이 실패해도 준비 점검은 계속한다
            if not args.json:
                print("[외부 스킬] 최신 판 확인 생략 — %s" % e)
    rows = []
    for s in SKILLS:
        got = locate_skill(s["name"])
        tool = str(Path(got["dir"]) / s["tool"]) if got["installed"] else ""
        rows.append(dict(s, **got, tool_path=tool, tool_ok=bool(tool) and Path(tool).exists()))
    node, chrome = find_node(), find_chrome()
    node_ver = envtools.version_of([node]) if node else ""
    ax = astryx_ready()
    if args.json:
        print(json.dumps({"skills": {r["name"]: {k: r[k] for k in ("installed", "version", "how", "dir", "tool_path", "tool_ok", "stage")}
                                     for r in rows}, "node": node, "node_version": node_ver, "chrome": chrome,
                          "astryx": {k: ax[k] for k in ("usable", "why", "npm")},
                          "update": {k: upd.get(k) for k in ("date", "at", "summary")}}, ensure_ascii=False, indent=2))
        return 0
    print("[E 디자인 준비 점검]")
    for r in rows:
        mark = "설치" if r["installed"] else "미설치"
        ver = (" " + r["version"]) if r["version"] else ""
        print("  %-22s %s%s  — %s" % (r["name"], mark, ver, r["stage"]))
        if r["installed"]:
            print("      폴더: %s (%s)" % (r["dir"], r["how"]))
            if not r["tool_ok"]:
                print("      주의: %s 를 찾지 못했습니다 — 스킬 판이 달라졌을 수 있으니 SKILL.md 를 먼저 읽으세요." % r["tool"])
        else:
            print("      설치: " + " → ".join(r["install"]))
            print("      없을 때: " + r["fallback"])
    print("  실행 도구")
    print("      Node   %s" % (("%s (%s)" % (node, node_ver) if node_ver else node) if node else
                               "미설치 — hallmark sloplint · theme 스크립트와 taste-skill 의 뽑기 · 검사 · 게이트를 못 돌린다(판정 게이트만 사람이 보고, 설득 화면은 impeccable 로 만든다)"))
    print("      Chrome %s" % (chrome or "미설치 — 렌더 점검 · 발송용 이미지(--shots) · taste-skill 의 검사 · 게이트를 못 돌린다"))
    taste = next((r for r in rows if r["name"] == "taste-skill"), None)
    if taste and taste["installed"] and node and 0 < node_major(node_ver) < TASTE_NODE_MIN:
        print("      주의: taste-skill 의 스크립트는 Node %d 이상이 필요합니다(지금 %s) — 올리기 전에는 설득 화면도 impeccable 로 만듭니다." % (TASTE_NODE_MIN, node_ver))
    print("  작업 화면 컴포넌트 시스템 (스킬 아님 · npm 패키지 — 작업 폴더마다 판을 고정해 설치)")
    print("      astryx %s" % ("사용 가능 — 설치: %s scripts/design_track.py astryx setup --ws \"{작업 폴더}\"" % envtools.python_word() if ax["usable"] else
                             "사용 불가 — %s · 작업 화면은 종전 경로(impeccable)로 만든다" % ax["why"]))
    missing = [r["name"] for r in rows if not r["installed"]]
    print("  결과: %d/%d 설치%s" % (len(rows) - len(missing), len(rows), (" · 없는 것 " + ", ".join(missing)) if missing else ""))
    return 0


# ------------------------------------------------------------------ taste-skill 키트

def file_sha(p):
    h = hashlib.sha1()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def cmd_kit(args):
    """taste-skill 키트(그 스킬의 assets/)를 작업 폴더 assets/ 에 맞춘다.

    없는 파일 → 복사 · 복사한 뒤 손대지 않은 옛 판(기록의 지문과 같은 파일) → 지금 스킬 판으로 교체 · 손댄 파일(기록과 다른 파일 · 기록 없는 사본) → 그대로 두고 알림.
    키트에 없는 파일(프로젝트의 tokens.css · site.css · 받아 온 사진 등)은 세기만 하고 건드리지 않는다.
    """
    ws = Path(args.ws)
    got = locate_skill("taste-skill")
    if not got["installed"]:
        print("[ERROR] taste-skill 미설치 — 설치: %s" % " → ".join(skill_entry("taste-skill")["install"]), file=sys.stderr)
        return 2
    src, dst = Path(got["dir"]) / "assets", ws / "assets"
    if not (src / "system.css").is_file():
        print("[ERROR] 키트 폴더 확인 실패: %s — 스킬 판이 달라졌을 수 있으니 그 스킬의 SKILL.md 를 먼저 확인" % src, file=sys.stderr)
        return 2
    note_path = ws / KIT_NOTE
    note = read_json(note_path) if note_path.exists() else {}
    known = note.get("files") if isinstance(note.get("files"), dict) else {}
    new, stale, edited, same, record = [], [], [], 0, {}
    for p in sorted(src.rglob("*")):
        rel = p.relative_to(src)
        if not p.is_file() or any(is_junk(part) for part in rel.parts):
            continue
        key, sha, target = rel.as_posix(), file_sha(p), dst / rel
        if not target.exists():
            new.append(key)
        else:
            have = file_sha(target)
            if have == sha:
                same += 1
                record[key] = sha
            elif known.get(key) == have:
                stale.append(key)                            # 복사한 뒤 손대지 않은 옛 판
            else:
                edited.append(key)                           # 복사한 뒤 내용이 바뀐 파일 · 기록 없이 둔 사본
                if key in known:
                    record[key] = known[key]
    own = 0
    if dst.is_dir():
        kit_keys = set(new) | set(stale) | set(edited) | set(record)
        own = sum(1 for p in dst.rglob("*") if p.is_file() and not any(is_junk(part) for part in p.relative_to(dst).parts)
                  and p.relative_to(dst).as_posix() not in kit_keys)
    ver = got["version"] or "판 미확인"
    if args.check:
        print("[키트 대조] taste-skill %s ↔ %s — 없는 파일 %d · 옛 판 %d · 손댄 파일 %d · 같은 파일 %d · 프로젝트 파일(키트 밖) %d%s" % (
            ver, dst, len(new), len(stale), len(edited), same, own,
            " · 기록한 판 %s(%s)" % (note.get("version") or "-", note.get("copied") or "-") if note else " · 복사 기록 0건"))
    else:
        todo = new + stale + (edited if args.force else [])
        for key in todo:
            target = dst.joinpath(*key.split("/"))
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src.joinpath(*key.split("/")), target)
            record[key] = file_sha(target)
        write_json(note_path, {"skill": "taste-skill", "version": got["version"], "copied": today(), "count": len(record), "files": record})
        print("[키트] taste-skill %s → %s — 새 파일 %d · 옛 판 교체 %d · %s · 같은 파일 %d · 프로젝트 파일(키트 밖) %d" % (
            ver, dst, len(new), len(stale), "손댄 파일 복원 %d" % len(edited) if args.force else "손댄 파일 %d(그대로)" % len(edited), same, own))
        print("  기록: %s" % note_path)
    for label, keys in (("옛 판", stale), ("손댄 파일", edited)):
        if keys and (args.check or label == "손댄 파일"):
            print("      [%s] %s%s" % (label, " · ".join(keys[:8]), " … 외 %d" % (len(keys) - 8) if len(keys) > 8 else ""))
    if edited and not args.force:
        print("  주의: 키트 파일은 고치지 않는다 — 그 스킬의 마감 게이트가 kit-edited(면제 불가)로 막는다. 화면 쪽 CSS(tokens.css · site.css · 화면 파일)로 옮기고 --force 로 되돌린다.")
    if stale and args.check:
        print("  안내: 스킬이 갱신돼 키트가 달라졌다 — 확정한 화면이 있으면 사용자에게 알린 뒤 --check 없이 돌려 맞추고, 설득 화면마다 게이트를 다시 돌린다(rules/design-track.md §2).")
    return (1 if (new or stale or edited) else 0) if args.check else (1 if edited and not args.force else 0)


# ------------------------------------------------------------------ Astryx (작업 화면의 컴포넌트 시스템)

ASTRYX_NODE_MIN = (22, 13)                                       # Astryx CLI 가 요구하는 Node 판(그 패키지의 engines)
ASTRYX_DIR = "astryx"                                            # 작업 폴더 안 Astryx 프로젝트 — package.json · node_modules · src/pages · src/themes
ASTRYX_NOTE = "astryx.json"                                      # 작업 폴더에 남기는 설치 기록 — 고정한 판 · 날짜 · Node 판
ASTRYX_CORE, ASTRYX_CLI = "@astryxdesign/core", "@astryxdesign/cli"
ASTRYX_PEERS = ("react@19", "react-dom@19", "@stylexjs/stylex", "@heroicons/react")   # 화면이 함께 읽는 패키지(페이지 템플릿의 아이콘 포함)
ASTRYX_BIN = ("node_modules", "@astryxdesign", "cli", "clients", "cli", "bin", "astryx.mjs")
ASTRYX_THEME = ("src", "themes", "project", "projectTheme.ts")
ASTRYX_SKIP = ("node_modules", "AGENTS.md", "GEMINI.md", "CLAUDE.md")   # 산출물 폴더로 원본을 옮길 때 빼는 것(받아 온 패키지 · 그 도구가 쓴 안내 파일)
ASTRYX_GEN_RE = re.compile(r'<meta\s+name="generator"\s+content="Astryx\b', re.I)
ASTRYX_HIST_RE = re.compile(r"<!-- ═══ 수정 이력 ═══\n(.*?)\n-->", re.S)
ASTRYX_SEED_RE = {"accent": re.compile(r"--(?:p-accent|color-accent|accent)\s*:\s*(#[0-9a-fA-F]{6})\b")}   # 무채색 씨앗은 옮기지 않는다 — 글자색(거의 검정)은 씨앗으로 맞지 않는다


def node_tuple(version):
    """Node 판 글자("v24.1.0")의 앞 두 숫자. 읽지 못하면 (0, 0)."""
    m = re.match(r"v?(\d+)\.(\d+)", version or "")
    return (int(m.group(1)), int(m.group(2))) if m else (0, 0)


def astryx_ready():
    """Astryx 를 쓸 수 있는가 — Node(22.13 이상)와 npm. 패키지는 작업 폴더마다 설치한다(astryx setup)."""
    node = find_node()
    ver = envtools.version_of([node]) if node else ""
    npm = envtools.node_tool("npm", node) if node else ""
    if not node:
        why = "Node.js 미설치"
    elif node_tuple(ver) < ASTRYX_NODE_MIN:
        why = "Node.js %d.%d 이상 필요(지금 %s)" % (ASTRYX_NODE_MIN + (ver,))
    elif not npm:
        why = "npm 미발견(Node.js 와 함께 설치되는 명령)"
    else:
        why = ""
    return {"usable": not why, "node": node, "node_version": ver, "npm": npm, "why": why}


def astryx_home(ws):
    return Path(ws) / ASTRYX_DIR


def astryx_bin(ws):
    return astryx_home(ws).joinpath(*ASTRYX_BIN)


def astryx_pins(home):
    """작업 폴더의 package.json 에 고정한 판 — {core, cli}. 없으면 빈 값."""
    try:
        deps = json.loads((Path(home) / "package.json").read_text(encoding="utf-8-sig")).get("dependencies") or {}
    except (OSError, ValueError):
        deps = {}
    return {"core": str(deps.get(ASTRYX_CORE) or ""), "cli": str(deps.get(ASTRYX_CLI) or ""), "deps": deps}


def astryx_call(ws, argv, capture=True, timeout=600):
    """작업 폴더의 Astryx CLI 를 그 폴더에서 부른다 — (종료 코드, 출력). node 폴더를 PATH 앞에 붙인다(그 CLI 가 node 를 이름으로 다시 부른다)."""
    node = find_node()
    cmd = [node, str(astryx_bin(ws).resolve())] + [str(a) for a in argv]
    try:
        r = subprocess.run(cmd, cwd=str(astryx_home(ws)), env=envtools.tool_env(node), capture_output=capture, timeout=timeout, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        return 124, "시간 초과(%d초)" % timeout
    except OSError as e:
        return 127, str(e)
    out = ((r.stdout or b"") + (r.stderr or b"")).decode("utf-8", "replace") if capture else ""
    return r.returncode, out


def astryx_need(ws):
    """내보내기 · 명령 실행 앞의 확인 — 설치돼 있지 않으면 안내하고 False."""
    if astryx_bin(ws).is_file():
        return True
    print('[ERROR] Astryx 미설치 — 먼저: %s scripts/design_track.py astryx setup --ws "%s"' % (envtools.python_word(), ws), file=sys.stderr)
    return False


def astryx_seeds(ws):
    """프로젝트 토큰(assets/tokens.css)의 강조색 · 글자색 — 테마 시작 파일의 씨앗 색으로 쓴다. 없으면 빈 값."""
    try:
        css = (Path(ws) / "assets" / "tokens.css").read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return {}
    return {k: m.group(1) for k, m in ((k, rx.search(css)) for k, rx in ASTRYX_SEED_RE.items()) if m}


def astryx_setup(args):
    """작업 폴더에 Astryx 프로젝트를 만든다 — 판을 고정해 설치하고(이미 있으면 그 판 유지), 테마 시작 파일 · 웹폰트 조각을 깐다."""
    ws, home = Path(args.ws), astryx_home(args.ws)
    rd = astryx_ready()
    if not rd["usable"]:
        print("[ERROR] Astryx 사용 불가 — %s. 작업 화면은 종전 경로(impeccable)로 만든다." % rd["why"], file=sys.stderr)
        return 2
    (home / "src" / "pages").mkdir(parents=True, exist_ok=True)
    pkg = home / "package.json"
    if not pkg.exists():
        write_json(pkg, {"name": "design-astryx", "private": True, "version": "0.0.0", "type": "module",
                         "description": "E 디자인 작업 화면 — Astryx 원본(화면 .tsx · 테마). scripts/design_track.py astryx 가 관리"})
    pins = astryx_pins(home)
    want = args.version or ("" if args.upgrade else pins["core"]) or "latest"
    if astryx_bin(ws).is_file() and not args.upgrade and not args.version:
        print("[Astryx] 설치 완료 상태 — core %s · cli %s (판을 올리려면 --upgrade · 특정 판은 --version)" % (pins["core"] or "-", pins["cli"] or "-"))
    else:
        specs = ["%s@%s" % (ASTRYX_CORE, want), "%s@%s" % (ASTRYX_CLI, want)]
        for p in ASTRYX_PEERS:
            name = p.rsplit("@", 1)[0] if p.count("@") > (1 if p.startswith("@") else 0) else p
            if name not in pins["deps"]:
                specs.append(p)
        print("[Astryx] 설치 — %s (%s · 인터넷 필요 · 1~2분)" % (" ".join(specs[:2]), home))
        try:
            r = subprocess.run([rd["npm"], "install", "--save-exact", "--no-fund", "--no-audit"] + specs, cwd=str(home),
                               env=envtools.tool_env(rd["node"]), capture_output=True, timeout=900, stdin=subprocess.DEVNULL)
            code, out = r.returncode, ((r.stdout or b"") + (r.stderr or b"")).decode("utf-8", "replace")
        except subprocess.TimeoutExpired:
            code, out = 124, "시간 초과(900초)"
        except OSError as e:
            code, out = 127, str(e)
        if code != 0 or not astryx_bin(ws).is_file():
            print("[ERROR] 설치 실패(종료 코드 %d) — 인터넷 연결 · npm 저장소 접근 확인\n%s" % (code, out.strip()[-600:]), file=sys.stderr)
            return 1
        pins = astryx_pins(home)
    theme = home.joinpath(*ASTRYX_THEME)
    laid = []
    if not theme.exists() and (TPL / "astryx" / "projectTheme.ts").exists():
        text = (TPL / "astryx" / "projectTheme.ts").read_text(encoding="utf-8")
        seeds = astryx_seeds(ws)
        if seeds.get("accent"):
            text = re.sub(r"(const ACCENT = ')#[0-9a-fA-F]{6}(')", lambda m: m.group(1) + seeds["accent"] + m.group(2), text, count=1)
        theme.parent.mkdir(parents=True, exist_ok=True)
        envtools.write_text(theme, text)
        laid.append("테마 시작 파일%s" % (" (tokens.css 의 강조색 %s 반영 — 무채색 씨앗 · 서체 · 모서리는 프로젝트 토큰에 맞춰 고친다)" % " · ".join(seeds.values()) if seeds else " (색은 프로젝트 토큰에 맞춰 고친다)"))
    if not (home / "head.html").exists() and (TPL / "astryx" / "head.html").exists():
        shutil.copy2(TPL / "astryx" / "head.html", home / "head.html")
        laid.append("웹폰트 조각 head.html")
    if not (home / "AGENTS.md").exists():                        # 그 판의 사용 안내를 프로젝트 폴더에 받아 둔다(그 도구의 init — 묻지 않고 안내 파일만 쓴다)
        astryx_call(ws, ["init"], timeout=120)
    write_json(ws / ASTRYX_NOTE, {"tool": "astryx", "core": pins["core"], "cli": pins["cli"], "installed": today(),
                                  "node": rd["node_version"], "dir": ASTRYX_DIR})
    print("[Astryx] 준비 완료 — core %s · cli %s · Node %s%s" % (pins["core"] or "-", pins["cli"] or "-", rd["node_version"], (" · " + " · ".join(laid)) if laid else ""))
    word = envtools.python_word()
    print('  틀 찾기   %s scripts/design_track.py astryx run --ws "%s" -- build "화면이 하는 일"' % (word, ws))
    print('  부품 읽기 %s scripts/design_track.py astryx run --ws "%s" -- component Table Button' % (word, ws))
    print('  내보내기  %s scripts/design_track.py astryx export --ws "%s" [--screen 화면ID] --author "작성자"' % (word, ws))
    print("  화면 원본 %s · 테마 %s · 기록 %s" % (home / "src" / "pages" / "{화면ID}.tsx", theme, ws / ASTRYX_NOTE))
    return 0


def astryx_run(args):
    """작업 폴더의 Astryx CLI 에 명령을 그대로 넘긴다 — build · template · component · search · docs · theme."""
    if not astryx_need(args.ws):
        return 2
    rest = [a for a in (args.rest or []) if a != "--"] if (args.rest or [None])[0] == "--" else list(args.rest or [])
    if not rest:
        rest = ["--help"]
    if rest[0] == "gap-report" and "--confirm-public" in rest:   # 공개 전송(깃허브 이슈 등록) — 사용자 확인 없이 하지 않는다
        print("[ERROR] gap-report --confirm-public 은 이 도구로 돌리지 않는다 — 공개 전송은 사용자가 직접 결정", file=sys.stderr)
        return 2
    code, _ = astryx_call(args.ws, rest, capture=False)
    return code


def astryx_history(path):
    """앞서 내보낸 파일의 수정 이력 줄 — 다시 내보낼 때 이어 쓴다."""
    try:
        with open(path, "rb") as f:
            head = f.read(200000).decode("utf-8", "replace")
    except OSError:
        return []
    m = ASTRYX_HIST_RE.search(head)
    return [l.rstrip() for l in m.group(1).split("\n") if l.strip()] if m else []


def astryx_finish(text, sid, lines, head_extra=""):
    """Astryx 가 내보낸 HTML 을 시안 파일의 꼴로 맞춘다 — lang · data-screen · 수정 이력 메타 · 웹폰트 조각. 화면의 내용과 스크립트는 건드리지 않는다."""
    text = re.sub(r'<html lang="en"', '<html lang="ko"', text, count=1)
    cut = text.find("</head>")
    if cut < 0:
        return text
    head, rest = text[:cut], text[cut:]
    meta = '<meta name="revision" content="%s">\n<!-- ═══ 수정 이력 ═══\n%s\n-->\n' % (today().replace("-", ""), "\n".join(lines))
    m = re.search(r'<meta\s+name="viewport"[^>]*>', head)
    head = (head[:m.end()] + "\n" + meta + head[m.end():]) if m else (head + meta)
    if head_extra.strip():
        head += head_extra.strip() + "\n"
    rest = re.sub(r"<body(?![^>]*\bdata-screen=)([^>]*)>", lambda mm: '<body data-screen="%s"%s>' % (esc(sid), mm.group(1)), rest, count=1)
    return head + rest


def is_astryx(page):
    """Astryx 가 내보낸 화면인가 — 한 파일에 스크립트까지 든 화면이라 파일을 바로 열어도 스크립트가 돈다."""
    try:
        with open(page, "rb") as f:
            return bool(ASTRYX_GEN_RE.search(f.read(4000).decode("utf-8", "replace")))
    except OSError:
        return False


def astryx_pages(ws, only=None):
    base = astryx_home(ws) / "src" / "pages"
    out = []
    for p in sorted(base.glob("*.tsx")) if base.is_dir() else []:
        stem = p.name[:-4]
        sid = stem[:-7] if stem.endswith(".states") else stem
        if p.name.startswith("_") or (only and sid not in only):
            continue
        out.append((p, stem, sid))
    return out


def astryx_export(args):
    """Astryx 화면 원본(src/pages/{화면ID}.tsx)을 시안 파일({pc|mobile}/{화면ID}.html)로 내보낸다 — 테마 빌드 → 그 도구의 단일 HTML 내보내기 → 시안 꼴 맞추기."""
    ws, home = Path(args.ws), astryx_home(args.ws)
    if not astryx_need(ws):
        return 2
    pages = astryx_pages(ws, set(args.screen or []))
    if not pages:
        print("[ERROR] 내보낼 화면 원본 0건 — %s 에 {화면ID}.tsx 를 둔다(꼴: templates/design/astryx/page.example.tsx)" % (home / "src" / "pages"), file=sys.stderr)
        return 2
    flat = bool(getattr(args, "flat", False))
    data = astryx_screens(ws, flat)
    theme = home.joinpath(*ASTRYX_THEME)
    css = theme.with_name("theme.css")
    if theme.exists() and (not css.exists() or css.stat().st_mtime < theme.stat().st_mtime):
        code, out = astryx_call(ws, ["theme", "build", theme.relative_to(home).as_posix(), "-o", css.relative_to(home).as_posix()])
        if code != 0 or not css.exists():
            print("[ERROR] 테마 빌드 실패 — %s\n%s" % (theme, out.strip()[-800:]), file=sys.stderr)
            return 1
        print("[Astryx] 테마 빌드 — %s" % css)
    head_extra = (home / "head.html").read_text(encoding="utf-8-sig") if (home / "head.html").exists() else ""
    head_extra = re.sub(r"<!--.*?-->\s*", "", head_extra, flags=re.S)
    review = (home / "export-log") if flat else (ws / "review")             # 퍼블리싱 폴더에는 검사 원자료 폴더를 만들지 않는다
    review.mkdir(parents=True, exist_ok=True)
    done, failed = 0, []
    for src, stem, sid in pages:
        s = next((x for x in data.get("screens") or [] if x.get("id") == sid), None)
        variant = (s or {}).get("variant") or args.variant
        out_path = astryx_out(ws, s, stem, args.variant, flat).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        seo_title = ((s or {}).get("seo") or {}).get("title") if isinstance((s or {}).get("seo"), dict) else ""
        name = (s or {}).get("title") or (s or {}).get("name") or ""
        if flat:                                                             # 퍼블리싱 화면 — 제목에 화면ID 를 넣지 않는다
            title = seo_title or " — ".join(x for x in (name or sid, data.get("project") or "") if x)
        else:
            title = seo_title or " ".join(x for x in (sid, name) if x) + ((" — %s 디자인 시안" % data["project"]) if data.get("project") else "")
        prev = astryx_history(out_path)
        code, out = astryx_call(ws, ["experimental", "export", src.relative_to(home).as_posix(), "--out", str(out_path), "--title", title])
        envtools.write_text(review / ("astryx-export.%s.txt" % stem), out)
        if code != 0 or not out_path.exists():
            failed.append(stem)
            print("  [실패] %s — %s" % (stem, (out.strip().splitlines() or ["출력 0줄"])[-1][:300]))
            continue
        note = args.note or ("Astryx 원본에서 다시 내보내기" if prev else "Astryx 원본에서 신규 내보내기")
        line = "  [%s] %s · 수정 페이지: %s · 내역: %s" % (today().replace("-", ""), args.author or "-", sid, note)
        lines = prev if (prev and prev[0].strip() == line.strip()) else [line] + prev
        text = astryx_finish(out_path.read_bytes().decode("utf-8"), sid, lines, head_extra)
        out_path.write_bytes(text.encode("utf-8"))                # 줄바꿈을 바꾸지 않고 쓴다 — 파일에 실린 원본이 글자 그대로 되돌아와야 한다
        warns = [l.strip() for l in out.splitlines() if re.match(r"\s*(warning|warn)\b", l, re.I)]
        done += 1
        print("  [내보내기] %s — %d KB%s%s" % (out_path.name if flat else "%s/%s.html" % (variant, stem), len(text.encode("utf-8")) // 1024,
                                                    "" if s else (" · 코딩리스트 원본에 없는 화면ID" if flat else " · 계약에 없는 화면ID"),
                                                    (" · 경고 %d건(%s)" % (len(warns), (review / ("astryx-export.%s.txt" % stem)).relative_to(ws).as_posix())) if warns else ""))
    print("[Astryx 내보내기] %d장 완료%s — 이어서 %s" % (done, (" · 실패 %d장(%s)" % (len(failed), " · ".join(failed))) if failed else "",
                                                 "누락 점검(publish_track.py check)" if flat else "추적 점검(check) · 화면 깨짐 측정(measure)"))
    print("  주의: 내보낸 HTML 은 손으로 고치지 않는다 — 원본(.tsx · 테마)을 고치고 다시 내보낸다(그 파일의 스크립트가 화면을 다시 그린다).")
    return 1 if failed else 0


def astryx_status(args):
    """설치한 판 · 화면 원본 · 내보내기가 뒤처진 화면."""
    ws, home = Path(args.ws), astryx_home(args.ws)
    rd, pins = astryx_ready(), astryx_pins(home)
    print("[Astryx 현황] %s" % home)
    print("  실행 도구  %s" % ("Node %s · npm" % rd["node_version"] if rd["usable"] else "사용 불가 — " + rd["why"]))
    print("  설치한 판  %s" % (("core %s · cli %s" % (pins["core"] or "-", pins["cli"] or "-")) if astryx_bin(ws).is_file() else "미설치 — astryx setup"))
    if args.latest and rd["usable"]:
        try:
            r = subprocess.run([rd["npm"], "view", ASTRYX_CLI, "version"], env=envtools.tool_env(rd["node"]), capture_output=True, timeout=60, stdin=subprocess.DEVNULL)
            latest = (r.stdout or b"").decode("utf-8", "replace").strip()
        except (OSError, subprocess.SubprocessError):
            latest = ""
        print("  공개된 판  %s%s" % (latest or "확인 실패", " (올리기: astryx setup --upgrade — 확정한 화면이 있으면 사용자에게 알린 뒤)" if latest and latest != pins["cli"] else ""))
    flat = bool(getattr(args, "flat", False))
    data = astryx_screens(ws, flat)
    theme = home.joinpath(*ASTRYX_THEME)
    t_theme = theme.stat().st_mtime if theme.exists() else 0
    stale = 0
    for src, stem, sid in astryx_pages(ws):
        s = next((x for x in data.get("screens") or [] if x.get("id") == sid), None)
        out = astryx_out(ws, s, stem, "pc", flat)
        if not out.exists():
            state = "내보내기 전"
        elif out.stat().st_mtime < max(src.stat().st_mtime, t_theme):
            state = "원본이 더 새것 — 다시 내보내기"
        else:
            state = "최신"
        stale += state != "최신"
        print("  %-28s %s%s" % (stem, state, "" if s else (" · 코딩리스트 원본에 없는 화면ID" if flat else " · 계약에 없는 화면ID")))
    print("  결과: 화면 원본 %d개 · 다시 내보낼 것 %d개" % (len(astryx_pages(ws)), stale))
    return 1 if stale else 0


def astryx_screens(ws, flat):
    """화면 이름을 읽을 목록 — 디자인 작업 폴더는 화면 계약, 퍼블리싱 폴더(--flat)는 코딩리스트 원본(publish.json)."""
    ws = Path(ws)
    if flat:
        try:
            d = json.loads((ws / "publish.json").read_text(encoding="utf-8-sig"))
        except (OSError, ValueError):
            d = {}
        return {"screens": d.get("screens") or [], "project": d.get("project") or ""}
    return load_contract(ws) if contract_path(ws).exists() else {"screens": []}


def astryx_out(ws, s, stem, variant, flat):
    """내보낸 화면의 자리 — 디자인 작업 폴더는 {pc|mobile}/{화면ID}.html, 퍼블리싱 폴더(--flat)는 {화면ID}.html."""
    return Path(ws) / (stem + ".html") if flat else Path(ws) / ((s or {}).get("variant") or variant) / (stem + ".html")


def astryx_copy_skip(folder, names):
    return [n for n in names if n in ASTRYX_SKIP or is_junk(n) or re.search(r"-restored(-\d+)?$", n)]


# ------------------------------------------------------------------ 화면 계약

def contract_path(ws):
    return Path(ws) / "contract.json"


def load_contract(ws):
    data = read_json(contract_path(ws))
    if data.get("form") != "design-contract":
        sys.exit('[ERROR] %s: "form": "design-contract" 가 아닙니다.' % contract_path(ws))
    for s in data.get("screens") or []:
        if not s.get("id"):
            sys.exit("[ERROR] contract.json: id 가 없는 화면이 있습니다.")
        s.setdefault("title", "")
        s.setdefault("variant", data.get("variant") or "pc")
        s.setdefault("elements", [])
        s.setdefault("links", [])
        s.setdefault("waived", [])
        s.setdefault("common", {"texts": [], "icons": []})
        if "popups" not in s:                                # 본 화면에 들어가는 화면(팝업 · 레이어) — 화면코드에는 따로 있는 화면ID
            s["popups"] = [{"id": e["sub"], "title": e.get("name", ""), "no": e.get("no", "")} for e in s["elements"] if e.get("sub")]
        if s["variant"] not in VARIANTS:
            sys.exit("[ERROR] contract.json: %s 의 variant 는 pc 또는 mobile 이어야 합니다." % s["id"])
    return data


def part_roots(B, parts):
    """와이어 공통 조각(머리 · 바닥 · 좌측 메뉴 …)의 바깥 요소 class — 화면 와이어에서 공통 영역을 알아보는 표지."""
    roots = set()
    for html in parts.values():
        tree = B._Tree()
        tree.feed(html)
        tree.close()
        for n in tree.root["kids"]:
            cls = (n["at"].get("class") or "").split()
            if cls:
                roots.add(cls[0])
    return roots


def unnumbered(B, s, roots):
    """공통 영역(와이어 공통 조각과 같은 class 의 영역) 안에서 번호(data-no)가 없는 글자와 아이콘. 시안은 이 글자를 그대로 옮긴다."""
    tree = B._Tree()
    tree.feed(s.get("wire") or "")
    tree.close()
    texts, icons = [], []

    def walk(n, inside):
        cls = (n["at"].get("class") or "").split()
        if "pop" in cls or "data-no" in n["at"] or n["tag"] in ("script", "style"):
            return
        inside = inside or bool(roots.intersection(cls))
        if inside:
            if n["tag"] == "use":
                name = re.sub(r"^#?(i-)?", "", n["at"].get("href") or n["at"].get("xlink:href") or "")
                if name and name not in icons:
                    icons.append(name)
            t = " ".join((n["text"] or "").split())
            if t and t not in texts:
                texts.append(t)
        for k in n["kids"]:
            walk(k, inside)

    walk(tree.root, False)
    return {"texts": texts, "icons": icons}


def numbered_texts(B, s):
    """번호(data-no · 팝업 · 상태 조각)마다 와이어에 그려진 글자 — 더 안쪽 번호의 글자는 그 번호 몫으로 센다.

    계약에 실어 두면 시안 문구의 근거가 되고, 검토자가 와이어에 있던 문구를 지어낸 문구로 잘못 짚지 않는다.
    """
    tree = B._Tree()
    tree.feed(s.get("wire") or "")
    tree.close()
    out = {}

    def classes(n):
        return (n["at"].get("class") or "").split()

    def text(n):
        return n["text"] + "".join(text(k) for k in n["kids"])

    def find(n, cls):
        for k in n["kids"]:
            if cls in classes(k):
                return k
            got = find(k, cls)
            if got:
                return got
        return None

    def walk(n, no, skip):
        if n is skip or n["tag"] in ("script", "style"):
            return
        if "pop" in classes(n):
            sj = find(n, "sj")
            no = (next((text(k).strip() for k in sj["kids"] if k["tag"] == "b"), "") if sj else "") or no
            skip = sj                                            # 구역 제목 줄(번호 · 이름 · 화면ID)은 화면에 나오는 글자가 아니다
        elif "data-no" in n["at"]:
            no = (n["at"]["data-no"] or "").strip() or no
        t = " ".join((n["text"] or "").split())
        if t and no:
            got = out.setdefault(no, [])
            if t not in got and len(got) < 40:
                got.append(t)
        for k in n["kids"]:
            walk(k, no, skip)

    walk(tree.root, "", None)
    return out



def screens_from_frd(paths):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import build_frd as B
    out, meta = [], {}
    for path in paths:
        data = B.load_screens(path)
        meta.setdefault("project", data.get("project", ""))
        variant = data.get("variant") or "pc"
        template = B.admin_template(data)                    # 관리자 템플릿으로 그린 채널이면 그 이름(common …)
        roots = part_roots(B, B.load_parts(Path(path).parent, data))
        for s in data["screens"]:
            items = {str(it.get("no", "")).strip(): it for it in s["items"]}
            wire_txt = numbered_texts(B, s)
            subs = {x["id"]: x for x in s["subs"]}
            elements = []
            for n in B.wire_numbers(s):
                no = n["no"]
                it = items.get(no, {})
                kind = ("popup" if n["sub"] else "state") if n["kind"] == "block" else "el"
                parent = no.rsplit("-", 1)[0] if "-" in no else ""
                el = {"no": no, "kind": kind, "parent": parent,
                      "name": it.get("title") or n["name"] or subs.get(n["sub"], {}).get("title", ""),
                      "lines": list(it.get("lines") or []), "wire": wire_txt.get(no, [])}
                if n["sub"]:
                    el["sub"] = n["sub"]
                    sub = subs.get(n["sub"], {})
                    el["lines"] = el["lines"] or ["- %s" % t for t in B.info_lines(sub, with_req=False)]
                if n["ctx"] and n["ctx"] != parent:
                    el["in"] = n["ctx"]                       # 팝업 · 상태 조각 안에 있는 요소
                elements.append(el)
            links, seen = [], set()
            for to, label in B.wire_links(s):
                if (to, label) not in seen:
                    seen.add((to, label))
                    links.append({"to": to, "label": label})
            seg = [x.strip() for x in re.split(r"[>›]", s.get("path", "")) if x.strip()]
            out.append({
                "id": s["id"], "title": s["title"], "path": s.get("path", ""), "type": s.get("type") or "Page",
                "variant": variant, "group": seg[0] if seg else "",
                "mode": "", "key": False,
                "purpose": s.get("purpose", ""), "actor": s.get("actor", ""),
                "entry": s.get("entry") or [], "move": s.get("move") or [], "data": s.get("data", ""),
                "req": [B.req_text(r) for r in s.get("req", [])], "policy": list(s.get("policy") or []),
                "elements": elements, "links": links, "common": unnumbered(B, s, roots), "waived": [], "note": "",
                "popups": [{"id": e["sub"], "title": subs.get(e["sub"], {}).get("title") or e["name"], "no": e["no"]}
                           for e in elements if e.get("sub")],
            })
            if isinstance(s.get("seo"), dict):               # 화면설계서의 「검색 · AI 노출」 정의 — SEO · GEO 적용 대상 프로젝트만 (rules/seo-geo.md §3)
                out[-1]["seo"] = dict(s["seo"])
            if template:                                     # 관리자 화면 — 새로 그리지 않고 admin_screen.py 가 와이어를 옮긴다
                out[-1]["template"] = "admin-" + template
                out[-1]["mode"] = "operate"
    return out, meta


def screens_from_list(path):
    """화면 목록(screen-list.json 또는 [{id,title,type,…}])에서 뼈대만 만든다 — 요소는 사람이 채운다.

    팝업 · 레이어처럼 본 화면에 들어가는 화면ID(parent 가 있는 줄, 없으면 「본 화면ID + P1」 꼴)는 따로 세우지 않고
    본 화면의 popups 에 단다 — 시안은 본 화면이나 상태 시안에 그리고 그 조각에 data-screen="화면ID" 를 붙인다.
    """
    data = read_json(path)
    rows = data.get("screens") if isinstance(data, dict) else data
    picked = []
    for r in rows or []:
        sid = r.get("id") or r.get("screen_id") or r.get("화면ID")
        if not sid or str(sid).strip() in ("-", ""):
            continue
        typ = r.get("type") or r.get("screen_type") or r.get("화면타입") or "Page"
        if typ in ("Menu", "Folder", "Group"):
            continue
        picked.append((str(sid).strip(), typ, r))
    ids = {sid for sid, _typ, _r in picked}
    out, inside = [], {}
    for sid, typ, r in picked:
        title = r.get("title") or r.get("name") or r.get("화면명") or ""
        parent = str(r.get("parent") or "").strip()
        if not parent and typ != "Page":
            m = INSIDE_RE.match(sid)
            parent = m.group(1) if m else ""
        if parent and parent in ids and parent != sid:
            inside.setdefault(parent, []).append({"id": sid, "title": title, "no": ""})
            continue
        path_ = r.get("path", "")
        if isinstance(path_, list):
            path_ = " > ".join(str(x) for x in path_)
        out.append({"id": sid, "title": title, "path": path_,
                    "type": typ, "variant": "pc", "group": "", "mode": "", "key": False, "purpose": "", "actor": "",
                    "entry": [], "move": [], "data": "", "req": [], "policy": [], "elements": [], "links": [],
                    "common": {"texts": [], "icons": []}, "waived": [], "note": "", "popups": []})
    for s in out:
        s["popups"] = inside.get(s["id"], [])
    return out


def merge_contract(old, fresh, keep_seo=False):
    """다시 만들 때 — 화면설계서 쪽 값은 새것으로, 시안 쪽 값은 옛것으로. 바뀐 곳을 돌려준다.
    keep_seo: 화면설계서 없이 만든 계약(화면 목록에서 만든 뼈대) — 손으로 적은 「검색 · AI 노출」 정의(seo)를 지킨다."""
    changes = []
    prev = {s["id"]: s for s in old.get("screens", [])}
    for s in fresh:
        o = prev.pop(s["id"], None)
        if not o:
            changes.append("%s %s — 새 화면" % (s["id"], s["title"]))
            continue
        for k in KEEP_SCREEN:
            if k in o:
                s[k] = o[k]
        if keep_seo and "seo" not in s and isinstance(o.get("seo"), dict):
            s["seo"] = o["seo"]
        was = {e["no"]: e for e in o.get("elements", [])}
        now = {e["no"]: e for e in s["elements"]}
        added = [n for n in now if n not in was]
        gone = [n for n in was if n not in now]
        edited = [n for n in now if n in was and (
            (now[n].get("name"), now[n].get("lines")) != (was[n].get("name"), was[n].get("lines"))
            or ("wire" in was[n] and (now[n].get("wire") or []) != (was[n].get("wire") or [])))]     # 와이어 글자는 앞 계약에 그 칸이 있을 때만 견준다

        moved = "common" in o and (o.get("common") or {}) != (s.get("common") or {})
        if added or gone or edited or moved:
            parts = []
            if added:
                parts.append("더한 번호 " + " · ".join(added))
            if gone:
                parts.append("뺀 번호 " + " · ".join(gone))
            if edited:
                parts.append("내용이 바뀐 번호 " + " · ".join(edited))
            if moved:
                parts.append("번호 없는 영역의 글자 · 아이콘")
            changes.append("%s %s — %s" % (s["id"], s["title"], " / ".join(parts)))
    for sid, o in prev.items():
        changes.append("%s %s — 화면설계서에서 빠진 화면(계약에서도 뺌)" % (sid, o.get("title", "")))
    return changes


def line_md(lines):
    return "<br>".join(str(x).replace("|", "\\|") for x in lines if str(x).strip()) or "-"


SEO_LABELS = (("index", "색인"), ("query", "대표 질의"), ("title", "제목"), ("desc", "설명"), ("h1", "큰 제목"), ("answer", "답 문장 자리"),
              ("schema", "구조화 데이터"), ("note", "그 밖"))      # scripts/build_frd.py 의 SEO_LABELS 와 같은 값


def seo_text(seo):
    """화면 계약의 「검색 · AI 노출」 정의 → 한 줄 (화면설계서의 seo 칸 · 없으면 빈 글)."""
    if not isinstance(seo, dict):
        return ""
    out = []
    for key, label in SEO_LABELS:
        v = seo.get(key)
        if isinstance(v, (list, tuple)):
            v = " / ".join(str(x).strip() for x in v if str(x).strip())
        v = str(v if v is not None else "").strip()
        if v:
            out.append("%s: %s" % (label, v))
    return " · ".join(out)


def contract_md(data, s):
    info = [("경로", s.get("path")), ("목적", s.get("purpose")), ("권한", s.get("actor")),
            ("진입", " / ".join(s.get("entry") or [])), ("이동", " / ".join(s.get("move") or [])), ("데이터", s.get("data")),
            ("근거 요구사항", " / ".join(s.get("req") or [])), ("정책 · 공통 기능", " / ".join(s.get("policy") or [])),
            ("검색 · AI 노출", seo_text(s.get("seo"))),
            ("화면 모드", MODE_LABEL.get(s.get("mode"), s.get("mode")) or "(E-1에서 결정)"), ("대표 화면", "예" if s.get("key") else "아니오"),
            ("관리자 템플릿", "%s — 방향 수립 · 시안 비평 대상 제외. scripts/admin_screen.py 가 화면설계서 와이어를 화면 파일로 옮긴다" % s["template"]
             if s.get("template") else "")]
    out = ["# %s %s — 화면 계약" % (s["id"], s["title"]), "",
           "> 출처: %s · 시안은 아래 요소 · 문구 · 상태 · 이동을 빠짐없이 담는다. 배치와 표현은 시안이 정한다." % (data.get("source_label") or data.get("source") or "-"),
           "> 시안에서는 요소마다 `data-sb=\"번호\"`를 붙인다. 뺀 요소는 지우지 말고 `contract.json`의 `waived`에 사유와 함께 적는다.", "",
           "| 항목 | 내용 |", "|---|---|"]
    out += ["| %s | %s |" % (k, str(v).replace("|", "\\|")) for k, v in info if v]
    show_wire = any(e.get("wire") for e in s["elements"])
    out += ["", "## 요소", ""]
    if show_wire:
        out += ["> 「와이어 글자」는 화면설계서 와이어에 그려진 글자 그대로다(문구 · 예시 값) — 시안 문구는 여기서 옮긴다. 여기에 없는 글자를 넣었으면 프롬프트 md 6절 「더한 것」에 적는다.", ""]
    out += ["| 번호 | 종류 | 이름 | 규칙 · 문구 |" + (" 와이어 글자 |" if show_wire else ""), "|---|---|---|---|" + ("---|" if show_wire else "")]

    for e in s["elements"]:
        kind = KIND_LABEL.get(e.get("kind"), e.get("kind") or "요소")
        if e.get("sub"):
            kind += " (%s)" % e["sub"]
        if e.get("in"):
            kind += " · %s 안" % e["in"]
        row = "| %s | %s | %s | %s |" % (e["no"], kind, e.get("name") or "-", line_md(e.get("lines") or []))
        if show_wire:
            row += " %s |" % (" / ".join("「%s」" % str(t).replace("|", "\\|") for t in e.get("wire") or []) or "-")
        out.append(row)

    if not s["elements"]:
        out.append("| - | - | (요소를 적는다) | - |")
    common = s.get("common") or {}
    if common.get("texts") or common.get("icons"):
        out += ["", "## 번호 없는 영역 (와이어 그대로)", "",
                "> 머리 · 바닥처럼 화면설계서가 번호를 달지 않은 영역. 글자는 그대로 옮기고, 더하거나 뺀 것은 프롬프트 md 「화면설계서와 달라진 것」에 적는다.", ""]
        if common.get("texts"):
            out.append("- 글자: " + " / ".join("「%s」" % t for t in common["texts"]))
        if common.get("icons"):
            out.append("- 아이콘: " + " · ".join("`%s`" % t for t in common["icons"]))
    out += ["", "## 화면 사이 이동", "", "| 누르는 곳 | 도착 화면 |", "|---|---|"]
    out += ["| %s | %s |" % (l.get("label") or "-", l["to"]) for l in s["links"]] or ["| - | - |"]
    if s.get("waived"):
        out += ["", "## 시안에서 바꾼 것", "", "| 번호 | 사유 | 확인 |", "|---|---|---|"]
        out += ["| %s | %s | %s |" % (w.get("no", "-"), w.get("reason", "-"), w.get("approved", "-")) for w in s["waived"]]
    if s.get("note"):
        out += ["", "## 메모", "", s["note"]]
    return "\n".join(out) + "\n"


def cmd_init(args):
    ws = Path(args.ws)
    frd = expand(args.frd)
    if frd and args.screens:
        sys.exit("[ERROR] --frd 와 --screens 는 함께 쓰지 않습니다.")
    cp = contract_path(ws)
    old = read_json(cp) if cp.exists() else None
    meta = {}
    if frd:
        screens, meta = screens_from_frd(frd)
        source, label = "frd", "화면설계서 (%s)" % " · ".join(envtools.nfc(Path(p).name) for p in frd)
    elif args.screens:
        screens = screens_from_list(args.screens)
        source, label = "prd", "화면 목록 (%s) — 요소는 PRD에서 직접 적는다" % envtools.nfc(Path(args.screens).name)
    elif old:
        screens, source, label = old.get("screens", []), old.get("source", "brief"), old.get("source_label", "")
    else:
        tpl = read_json(TPL / "contract.json")
        screens, source, label = tpl["screens"], "brief", "요청 · 확인한 내용"
    if args.variant:
        for s in screens:
            s["variant"] = args.variant
    changes = merge_contract(old, screens, keep_seo=not frd) if old and (frd or args.screens) else []
    data = {"form": "design-contract",
            "project": args.name or (old or {}).get("project") or meta.get("project", ""),
            "code": args.code or (old or {}).get("code", ""),
            "source": source, "source_label": label,
            "updated": today(),
            "_안내": "화면설계서에서 온 값(화면 · 요소 · 이동)은 init 을 다시 돌리면 갱신된다. 시안 쪽에서 적는 값은 mode(화면 모드) · key(대표 화면) · "
                     "waived(시안에서 뺀 요소와 사유) · note · history · direction 이고 다시 돌려도 지켜진다. "
                     "요소의 wire 는 화면설계서 와이어에 그려진 글자(문구 · 예시 값) 그대로다 — 시안 문구의 근거. "
                     "화면의 seo 는 「검색 · AI 노출」 정의다(SEO · GEO 적용 대상 프로젝트) — 화면설계서에서 오고, 화면설계서 없이 만든 계약은 손으로 적는다(다시 돌려도 지켜진다). "
                     "history 는 최신 항목을 맨 앞에 적는다(순서가 섞여도 시안 보드의 수정 이력은 날짜순으로 나온다).",
            "direction": (old or {}).get("direction", ""),
            "history": (old or {}).get("history", []),
            "screens": screens}
    for k in KEEP_TOP:
        if old and k in old:
            data[k] = old[k]
    write_json(cp, data)
    view = ws / "contract"
    if view.exists():
        for f in view.glob("*.md"):
            f.unlink()
    view.mkdir(parents=True, exist_ok=True)
    for s in screens:
        envtools.write_text(view / (s["id"] + ".md"), contract_md(data, s))
    for d in ["assets"] + sorted({s.get("variant", "pc") for s in screens}):
        (ws / d).mkdir(parents=True, exist_ok=True)
    if args.prompt:
        dst = Path(args.prompt)
        if dst.exists():
            print("[INFO] 프롬프트 md 기존 파일 유지: %s" % dst)
        else:
            text = (TPL / "디자인시안프롬프트.md").read_text(encoding="utf-8")
            for k, v in (("{{서비스명}}", data["project"] or "{{서비스명}}"), ("{{코드}}", data["code"] or "{{코드}}"),
                         ("{{작성일}}", today()), ("{{화면수}}", str(len(screens)))):
                text = text.replace(k, v)
            dst.parent.mkdir(parents=True, exist_ok=True)
            envtools.write_text(dst, text)
            print("[완료] 프롬프트 md 양식: %s" % dst)
    n_el = sum(len(s["elements"]) for s in screens)
    print("[완료] 화면 계약 %s — 화면 %d · 요소 %d · 이동 %d (출처: %s)" %
          (cp, len(screens), n_el, sum(len(s["links"]) for s in screens), label))
    print("       화면별 보기: %s" % view)
    if changes:
        print("[변경] 화면설계서가 바뀐 화면 — 시안도 이 화면만 다시 본다")
        for c in changes:
            print("  - " + c)
    empty = [s["id"] for s in screens if not s["elements"]]
    if empty:
        print("[안내] 요소가 빈 화면 %d개 — contract.json 에 요소(번호 · 이름 · 규칙)를 적은 뒤 init 을 다시 돌려 보기 파일을 갱신하세요." % len(empty))
    return 0


# ------------------------------------------------------------------ 추적 점검

class _Marks(HTMLParser):
    """시안 HTML에서 표시와 화면 글자를 뽑는다 — data-sb · data-link · data-screen · href · revision · 글자"""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.sb, self.links, self.hrefs, self.screens = [], [], [], []
        self.revision, self.has_title, self._in_title, self.title = "", False, False, ""
        self.text, self._skip = [], 0

    def handle_starttag(self, tag, attrs):
        at = dict(attrs)
        if at.get("data-sb"):
            self.sb += [x for x in re.split(r"[\s,]+", at["data-sb"].strip()) if x]
        if at.get("data-link"):
            self.links.append(at["data-link"].strip())
        if at.get("data-screen"):
            self.screens.append(at["data-screen"].strip())
        if tag == "a" and at.get("href"):
            self.hrefs.append(at["href"])
        if tag == "meta" and (at.get("name") or "").lower() == "revision":
            self.revision = at.get("content") or ""
        if tag == "title":
            self._in_title = True
        if tag in ("script", "style"):
            self._skip += 1

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag in ("script", "style"):
            self._skip -= 1

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        if tag in ("script", "style") and self._skip:
            self._skip -= 1

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        elif not self._skip:
            self.text.append(data)


def marks(path):
    m = _Marks()
    m.feed(Path(path).read_text(encoding="utf-8-sig", errors="replace"))
    m.close()
    return m


def draft_files(ws, s):
    base = Path(ws) / s["variant"]
    return base / (s["id"] + ".html"), base / (s["id"] + ".states.html")


def href_ids(hrefs):
    out = set()
    for h in hrefs:
        name = h.split("#")[0].split("?")[0].replace("\\", "/").rsplit("/", 1)[-1]
        if name.endswith(".html"):
            out.add(re.sub(r"(\.states)?\.html$", "", name))
    return out


def trace(ws, data, require="key"):
    rows = []
    for s in data["screens"]:
        main, states = draft_files(ws, s)
        row = {"id": s["id"], "title": s["title"], "variant": s["variant"], "group": s.get("group", ""), "mode": s.get("mode", ""),
               "key": bool(s.get("key")), "drafted": main.exists(), "states": states.exists(),
               "total": 0, "found": 0, "missing": [], "extra": [], "waived": [], "links_missing": [], "warn": [],
               "common_total": 0, "common_missing": [], "popups": []}
        waived = {str(w.get("no")): w for w in s.get("waived") or []}
        want = [e for e in s["elements"] if e["no"] not in waived]
        row["total"] = len(want)
        row["waived"] = [{"no": k, "reason": w.get("reason", ""), "approved": w.get("approved", "")} for k, w in waived.items()]
        if not row["drafted"]:
            needed = require == "all" or (require == "key" and row["key"])
            row["popups"] = [{"id": p["id"], "title": p.get("title", ""), "no": p.get("no", ""), "found": False, "marked": False}
                             for p in s.get("popups") or []]
            row["status"] = "미제작(범위 안)" if needed else "미제작"
            row["error"] = needed
            rows.append(row)
            continue
        m = marks(main)
        st = marks(states) if row["states"] else None
        in_main, in_any = set(m.sb), set(m.sb) | (set(st.sb) if st else set())
        for e in want:
            page_el = e.get("kind", "el") == "el" and not e.get("in")
            if (e["no"] in in_main) if page_el else (e["no"] in in_any):
                row["found"] += 1
            else:
                where = "본 화면" if page_el else "본 화면 또는 상태 시안"
                row["missing"].append({"no": e["no"], "name": e.get("name", ""), "kind": e.get("kind", "el"), "where": where})
        known = {e["no"] for e in s["elements"]}
        row["extra"] = sorted(in_any - known, key=no_key)
        marked_ids = set(m.screens) | (set(st.screens) if st else set())
        for p in s.get("popups") or []:                      # 본 화면에 들어가는 화면ID — 화면코드 기준 누락 0 을 보려면 이것도 센다
            marked = p["id"] in marked_ids
            drawn = marked or bool(p.get("no") and p["no"] in in_any)
            row["popups"].append({"id": p["id"], "title": p.get("title", ""), "no": p.get("no", ""), "found": drawn, "marked": marked})
            if not drawn and not any(x["no"] == p.get("no") for x in row["missing"]):
                row["missing"].append({"no": p.get("no") or p["id"], "name": "%s %s" % (p["id"], p.get("title", "")), "kind": "popup",
                                       "where": "본 화면 또는 상태 시안", "by": "screen"})
            elif drawn and not marked:
                msg = '팝업 %s — 그 조각에 data-screen="%s" 표시 누락(코딩리스트 · 퍼블리싱 대조가 이 표시로 팝업 화면을 찾는다)' % (p["id"], p["id"])
                if require == "all":
                    row["missing"].append({"no": p.get("no") or p["id"], "name": "%s %s" % (p["id"], p.get("title", "")), "kind": "popup",
                                           "where": "본 화면 또는 상태 시안", "by": "screen"})
                else:
                    row["warn"].append(msg)
        subs = {e.get("sub") for e in s["elements"] if e.get("sub")}
        shown = set(m.links) | href_ids(m.hrefs) | ((set(st.links) | href_ids(st.hrefs)) if st else set())
        for l in s["links"]:
            if l["to"] not in shown and l["to"] not in subs and l["to"] != s["id"]:
                if l["to"] not in [x["to"] for x in row["links_missing"]]:
                    row["links_missing"].append({"to": l["to"], "label": l.get("label", "")})
        shown_text = " ".join(" ".join(m.text).split())
        loose = [x.strip() for t in (s.get("common") or {}).get("texts") or [] for x in t.split("·") if x.strip()]
        row["common_total"] = len(loose)
        row["common_missing"] = [x for x in loose if x not in shown_text]
        if row["common_missing"]:
            row["warn"].append("번호 없는 영역의 글자 중 본 화면에 없는 것: %s — 뺀 것이면 프롬프트 md 「화면설계서와 달라진 것」에 기록" % " · ".join(row["common_missing"]))
        if s["id"] not in m.screens:
            row["warn"].append('본 화면에 data-screen="%s" 표시 누락' % s["id"])
        if not m.revision:
            row["warn"].append('<meta name="revision"> 누락(수정 이력 메타)')
        if st and s["id"] not in st.screens:
            row["warn"].append("상태 시안에 data-screen 표시 누락")
        row["error"] = bool(row["missing"])
        row["status"] = "누락 %d" % len(row["missing"]) if row["missing"] else "일치"
        rows.append(row)
    drafted = [r for r in rows if r["drafted"]]
    summary = {"screens": len(rows), "drafted": len(drafted),
               "elements": sum(r["total"] for r in drafted), "found": sum(r["found"] for r in drafted),
               "missing": sum(len(r["missing"]) for r in drafted), "extra": sum(len(r["extra"]) for r in drafted),
               "links_missing": sum(len(r["links_missing"]) for r in drafted),
               "waived": sum(len(r["waived"]) for r in rows),
               "common": sum(r["common_total"] for r in drafted), "common_missing": sum(len(r["common_missing"]) for r in drafted),
               "not_drafted_in_scope": sum(1 for r in rows if not r["drafted"] and r.get("error")),
               "popups": sum(len(r["popups"]) for r in rows),
               "popups_found": sum(1 for r in rows for p in r["popups"] if p["found"] and (p["marked"] or require != "all")),
               "ok": not any(r.get("error") for r in rows), "require": require, "checked": today()}
    return {"summary": summary, "screens": rows}


def outside_contract(data, screens_path):
    """화면 목록(D-2)에는 있고 계약에는 없는 화면ID.

    채널을 나눠 만든 화면설계서에서 한 채널 입력만 init 에 넣으면 나머지 채널의 화면은 「미제작」으로도 나오지 않는다 — 그것을 드러낸다.
    """
    have = set()
    for s in data.get("screens", []):
        have.add(s["id"])
        have.update(p["id"] for p in s.get("popups") or [])
    out = []
    for s in screens_from_list(screens_path):
        for sid, title in [(s["id"], s.get("title", ""))] + [(p["id"], p.get("title", "")) for p in s.get("popups") or []]:
            if sid not in have:
                out.append({"id": sid, "title": title})
    return out


def add_outside(res, data, screens_path, require):
    if not screens_path:
        return
    res["outside"] = outside_contract(data, screens_path)
    res["summary"]["outside"] = len(res["outside"])
    if res["outside"] and require == "all":
        res["summary"]["ok"] = False



def no_key(no):
    return [int(x) if x.isdigit() else 0 for x in re.split(r"[-.]", str(no))]


def trace_md(res):
    s = res["summary"]
    out = ["| 화면ID | 화면명 | 요소 | 결과 | 누락 번호 | 계약 밖 번호 | 이동 표시 누락 | 합의한 변경 |", "|---|---|---|---|---|---|---|---|"]
    for r in res["screens"]:
        if not r["drafted"]:
            out.append("| %s | %s | - | %s | - | - | - | - |" % (r["id"], r["title"], r["status"]))
            continue
        out.append("| %s | %s | %d/%d | %s | %s | %s | %s | %s |" % (
            r["id"], r["title"], r["found"], r["total"], r["status"],
            " · ".join("%s %s" % (x["no"], x["name"]) for x in r["missing"]) or "-",
            " · ".join(r["extra"]) or "-",
            " · ".join(x["to"] for x in r["links_missing"]) or "-",
            " · ".join("%s(%s)" % (x["no"], x["reason"]) for x in r["waived"]) or "-"))
    out += ["", "- 화면 %d · 시안 %d · 요소 %d/%d · 누락 %d · 계약 밖 %d · 이동 표시 누락 %d · 합의한 변경 %d · 번호 없는 글자 %d/%d (점검일 %s)" % (
        s["screens"], s["drafted"], s["found"], s["elements"], s["missing"], s["extra"], s["links_missing"], s["waived"],
        s["common"] - s["common_missing"], s["common"], s["checked"])]
    if s.get("popups"):
        out += ["- 본 화면에 들어가는 화면ID(팝업 · 레이어) %d개 중 %d개 확인 — %s" % (s["popups"], s["popups_found"], " · ".join(
            "%s(%s)" % (p["id"], "확인" if p["found"] and (p["marked"] or res["summary"]["require"] != "all") else "미확인")
            for r in res["screens"] for p in r["popups"]))]
    if res.get("outside"):
        out += ["- 화면 목록에는 있고 계약에는 없는 화면 %d개 — %s" % (len(res["outside"]), " · ".join("%s %s" % (x["id"], x["title"]) for x in res["outside"]))]

    return "\n".join(out) + "\n"


def print_trace(res):
    s = res["summary"]
    print("[추적 점검] 화면 %d · 시안 %d · 요소 %d/%d · 누락 %d · 계약 밖 %d · 이동 표시 누락 %d · 합의한 변경 %d · 번호 없는 글자 %d/%d%s" % (
        s["screens"], s["drafted"], s["found"], s["elements"], s["missing"], s["extra"], s["links_missing"], s["waived"],
        s["common"] - s["common_missing"], s["common"],
        " · 본 화면에 들어가는 화면ID(팝업 · 레이어) %d/%d" % (s["popups_found"], s["popups"]) if s.get("popups") else ""))
    for r in res["screens"]:
        head = "  %s %s" % (r["id"], r["title"])
        if not r["drafted"]:
            print("%s — %s" % (head, r["status"]))
            continue
        print("%s — %d/%d %s%s" % (head, r["found"], r["total"], r["status"], " (상태 시안 포함)" if r["states"] else ""))
        for x in r["missing"]:
            if x.get("by") == "screen":
                pid = x["name"].split(" ")[0]
                print("      [누락] 팝업 %s — %s의 그 조각에 data-screen=\"%s\" 표시 누락" % (x["name"], x["where"], pid))
                continue
            print("      [누락] %s %s (%s) — %s에 data-sb=\"%s\" 누락" % (x["no"], x["name"], KIND_LABEL.get(x["kind"], x["kind"]), x["where"], x["no"]))
        if r["extra"]:
            print("      [계약 밖] %s — 시안에서 더한 요소면 화면설계서(계약)에 되돌려 반영" % " · ".join(r["extra"]))
        for x in r["links_missing"]:
            print("      [이동] %s(%s)로 가는 표시(data-link 또는 그 시안 파일로 가는 링크) 누락" % (x["to"], x["label"] or "-"))
        for w in r["warn"]:
            print("      [참고] " + w)
    if s["not_drafted_in_scope"]:
        print("  범위 안인데 아직 만들지 않은 화면 %d개" % s["not_drafted_in_scope"])
    if res.get("outside"):
        print("  [범위] 화면 목록에는 있고 계약에는 없는 화면 %d개 — %s" % (len(res["outside"]), " · ".join("%s %s" % (x["id"], x["title"]) for x in res["outside"])))
        print("         init --frd 에 채널별 입력 파일을 전부 넣었는지 확인 · 범위 밖이면 시안 검사 리포트 4절에 기재")

    if not s["ok"] and res.get("outside") and not any(r.get("error") for r in res["screens"]):
        print("  결과: 미통과 — 화면 목록에만 있는 화면을 계약에 넣거나(init --frd 에 그 채널 입력 추가), 범위 밖이면 D-2 화면 목록에서 먼저 제외")
        return
    print("  결과: %s" % ("통과" if s["ok"] else "미통과 — 누락을 채우거나, 시안에서 뺀 것이면 contract.json 의 waived 에 사유를 적는다"))


def cmd_check(args):
    data = load_contract(args.ws)
    res = trace(args.ws, data, args.require)
    add_outside(res, data, args.screens, args.require)
    print_trace(res)
    if args.md:
        Path(args.md).parent.mkdir(parents=True, exist_ok=True)
        envtools.write_text(Path(args.md), trace_md(res))
        print("  표: %s" % args.md)
    if args.json:
        write_json(args.json, res)
        print("  기록: %s" % args.json)
    return 0 if res["summary"]["ok"] else 1


# ------------------------------------------------------------------ 내보내기 · 시안 보드

def file_url(p):
    return envtools.file_url(p)


def run_chrome(chrome, args, timeout=120):
    """헤드리스 Chrome 한 번 실행 — 공용 인자 · 임시 프로필 만들기와 지우기는 envtools 가 맡는다(Windows · macOS 공통). 시간 초과면 None."""
    return envtools.run_chrome(chrome, args, timeout=timeout)


def is_junk(name):
    """숨김 파일(.DS_Store · ._* · 측정용 임시 사본)과 OS 가 끼워 넣는 파일(Thumbs.db · desktop.ini) — 복사 · 집계에서 뺀다. OS 와 무관하게 같은 기준이다."""
    return name.startswith(".") or name.lower() in JUNK_NAMES


def skip_junk(_folder, names):
    """shutil.copytree 의 ignore 함수."""
    return [n for n in names if is_junk(n)]


def has_content(folder):
    """숨김 파일 · OS 부속 파일을 뺀 파일이 하나라도 있는가 (하위 폴더까지 본다)."""
    folder = Path(folder)
    if not folder.is_dir():
        return False
    for p in folder.rglob("*"):
        if p.is_file() and not any(is_junk(part) for part in p.relative_to(folder).parts):
            return True
    return False


MODULE_RE = re.compile(r"<script\b[^>]*\btype\s*=\s*[\"']?module\b", re.I)


def uses_modules(page):
    """모듈 스크립트(<script type="module">)를 쓰는 화면인가 — taste-skill 키트로 만든 화면이 그렇다.
    file:// 로 열면 브라우저가 모듈 스크립트를 막아 스크립트가 꺼진 모습(모션 · 스크롤 연출 · 메뉴 여닫기 미동작)이 나온다."""
    try:
        return bool(MODULE_RE.search(Path(page).read_text(encoding="utf-8-sig", errors="replace")))
    except OSError:
        return False


def page_url(target, page=None):
    """Chrome 에 넘길 주소. page(원래 화면 파일)가 모듈 스크립트를 쓰면 화면 폴더의 위 폴더(작업 폴더 · 산출물 폴더)를 127.0.0.1 로 열어
    http 주소를 주고, 아니면 종전대로 file:// 주소를 준다. target = 실제로 열 파일(화면 · 측정용 사본 · 감싸는 틀)."""
    target = Path(target).resolve()
    page = Path(page).resolve() if page else target
    if uses_modules(page):
        root = page.parent.parent
        try:
            return envtools.serve_folder(root) + urllib.parse.quote(target.relative_to(root).as_posix())
        except (ValueError, OSError):
            pass
    return file_url(target)


def shoot_live(chrome, page, out, variant, first=False):
    """모듈 스크립트를 쓰는 화면의 이미지(2배). 화면 폴더의 위 폴더를 127.0.0.1 로 열어 스크립트가 도는 모습으로, 창 높이를 고정한 채 한 화면씩
    내려가며 찍어 이어 붙인다(scripts/chrome_cdp.py · 높이 LIVE_MAX 까지) — 화면 높이에 맞춘 구역이 창을 늘린 만큼 함께 늘어나지 않는다.
    따라오는 머리는 한 번만 나오고, 아래에 붙어 떠 있는 층은 전체 높이 이미지에서 빠진다(첫 화면 이미지에는 제자리에 찍힌다). 실패하면 False."""
    try:
        import chrome_cdp
    except Exception:
        return False
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.unlink(missing_ok=True)
    try:
        if first:
            chrome_cdp.capture(chrome, page_url(page), out, None, view=variant, layers=False, scale=2)
        else:
            chrome_cdp.capture(chrome, page_url(page), None, out, view=variant, long_max=LIVE_MAX, layers=False, scale=2)
    except Exception as e:
        print("  [안내] %s — 이어 붙이는 캡처 실패(%s) · 한 번 찍기 방식으로 대체" % (Path(page).name, (str(e) or e.__class__.__name__)[:80]))
        return False
    return out.exists()


def page_height(chrome, page, width, fallback):
    """페이지 전체 높이 — 같은 폴더에 임시 사본을 만들어 잰다(상대 경로 자원이 그대로 읽히게)."""
    src = Path(page).read_text(encoding="utf-8-sig", errors="replace")
    probe = ('<script>addEventListener("load",function(){setTimeout(function(){var p=document.createElement("pre");p.id="dt-h";'
             'p.textContent=Math.max(document.documentElement.scrollHeight,document.body.scrollHeight);document.body.appendChild(p)},300)})</script>')
    tmp = Path(page).with_name(MEASURE_PREFIX + Path(page).name)
    envtools.write_text(tmp, re.sub(r"</body>", lambda m: probe + m.group(0), src, count=1, flags=re.I) if re.search(r"</body>", src, re.I) else src + probe)
    try:
        res = run_chrome(chrome, ["--force-device-scale-factor=1", "--window-size=%d,%d" % (width, fallback),
                                  "--virtual-time-budget=%d" % SHOT_WAIT, "--dump-dom", page_url(tmp, page)])
    finally:
        tmp.unlink(missing_ok=True)
    if not res:
        return fallback
    m = re.search(r'<pre id="dt-h">(\d+)</pre>', res.stdout.decode("utf-8", "replace"))
    return max(fallback, min(int(m.group(1)), 20000)) if m else fallback


def shoot(chrome, page, out, variant, first=False):
    """전체 높이 · 2배 이미지(first 면 첫 화면 높이만 — 화면 아래에 붙는 요소가 제자리에 찍힌다). 좁은 폭(모바일)은 창을 그 폭까지 줄일 수 없어(창 최소 너비 약 500) 그 폭의 iframe 에 넣어 두 배로 키워 찍는다."""
    w, h = VIEWPORT[variant]
    page = Path(page)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    if uses_modules(page) and shoot_live(chrome, page, out, variant, first):   # 모듈 스크립트를 쓰는 화면 — 창을 늘려 찍지 않는다
        return True
    target = "--screenshot=" + str(Path(out).resolve())
    if w >= 500:
        full = h if first else page_height(chrome, page, w, h)
        res = run_chrome(chrome, ["--force-device-scale-factor=2", "--window-size=%d,%d" % (w, full), "--virtual-time-budget=%d" % SHOT_WAIT, target, page_url(page)])
        return bool(res) and Path(out).exists()
    src = page.read_text(encoding="utf-8-sig", errors="replace")
    probe = ('<script>addEventListener("load",function(){setTimeout(function(){parent.postMessage({dtH:Math.max('
             'document.documentElement.scrollHeight,document.body.scrollHeight)},"*")},300)})</script>')
    inner = page.with_name(MEASURE_PREFIX + page.name)
    wrap = page.with_name(WRAP_PREFIX + page.name)
    frame = '<!DOCTYPE html><html><body style="margin:0;overflow:hidden"><iframe src="%s" style="width:%dpx;height:%dpx;border:0%s"></iframe>%s</body></html>'
    listen = ('<script>addEventListener("message",function(e){if(e.data&&e.data.dtH){var p=document.createElement("pre");p.id="dt-h";'
              'p.textContent=e.data.dtH;document.body.appendChild(p)}})</script>')
    res = None
    try:
        if first:
            full = h
        else:
            probed = re.sub(r"</body>", lambda m: probe + m.group(0), src, count=1, flags=re.I) if re.search(r"</body>", src, re.I) else src + probe
            envtools.write_text(inner, probed)
            envtools.write_text(wrap, frame % (inner.name, w, h, "", listen))
            res = run_chrome(chrome, ["--force-device-scale-factor=1", "--window-size=%d,%d" % (max(2 * w, 600), 900),
                                      "--virtual-time-budget=%d" % SHOT_WAIT, "--dump-dom", page_url(wrap, page)])
            m = re.search(r'<pre id="dt-h">(\d+)</pre>', res.stdout.decode("utf-8", "replace")) if res else None
            full = max(h, min(int(m.group(1)), 8000)) if m else h
        envtools.write_text(wrap, frame % (page.name, w, full, ";transform:scale(2);transform-origin:0 0", ""))
        res = run_chrome(chrome, ["--force-device-scale-factor=1", "--window-size=%d,%d" % (2 * w, 2 * full),
                                  "--virtual-time-budget=%d" % SHOT_WAIT, target, page_url(wrap, page)])
    finally:
        inner.unlink(missing_ok=True)
        wrap.unlink(missing_ok=True)
    return bool(res) and Path(out).exists()


def history_comment(data, author):
    lines = []
    for h in sorted(data.get("history") or [], key=lambda h: str(h.get("date", "")).replace("-", ""), reverse=True):   # 최신이 위 — 적은 순서가 섞여도 날짜로 맞춘다(같은 날짜는 적은 순서)
        lines.append("  [%s] %s · 수정 페이지: %s · 내역: %s" % (
            str(h.get("date", "")).replace("-", ""), h.get("author") or author or "-", h.get("pages") or "전체", h.get("note") or "-"))
    if not lines:
        lines.append("  [%s] %s · 수정 페이지: 전체 · 내역: 시안 보드 생성" % (today().replace("-", ""), author or "-"))
    return "<!-- ═══ 수정 이력 ═══\n" + "\n".join(lines) + "\n-->"


def board_html(data, res, title, author, date, shots, narrow=None):
    css = (TPL / "board.css").read_text(encoding="utf-8")
    s = res["summary"]
    groups = {}
    for r in res["screens"]:
        groups.setdefault(r.get("group") or "화면", []).append(r)
    cards = []
    for g, rows in groups.items():
        cards.append('<section class="grp"><h2>%s <span class="cnt">%d</span></h2><div class="grid">' % (esc(g), len(rows)))
        for r in rows:
            w, h = VIEWPORT[r["variant"]]
            if r["drafted"]:
                src = "%s/%s.html" % (r["variant"], r["id"])
                chip = '<span class="chip%s">추적 %d/%d</span>' % ("" if not r["missing"] else " bad", r["found"], r["total"])
                extra = ('<span class="chip">계약 밖 %d</span>' % len(r["extra"])) if r["extra"] else ""
                links = '<a href="%s">화면 열기</a>' % esc(src)
                if r["states"]:
                    links += '<a href="%s/%s.states.html">상태 시안</a>' % (r["variant"], esc(r["id"]))
                if shots and r["id"] in shots:
                    links += '<a href="%s">이미지</a>' % esc(shots[r["id"]])
                if narrow and r["id"] in narrow:
                    links += '<a href="%s">이미지(폭 %d)</a>' % (esc(narrow[r["id"]]), VIEWPORT["mobile"][0])
                view = ('<a class="shot %s" href="%s" aria-label="%s 열기"><iframe src="%s" title="%s 미리보기" loading="lazy" tabindex="-1" '
                        'style="width:%dpx;height:%dpx"></iframe></a>') % (r["variant"], esc(src), esc(r["title"]), esc(src), esc(r["title"]), w, h)
            else:
                chip, extra, links = '<span class="chip off">%s</span>' % esc(r["status"]), "", ""
                view = '<div class="shot %s none"><span>시안 미제작</span></div>' % r["variant"]
            tags = "".join('<span class="tag">%s</span>' % esc(t) for t in (
                "대표 화면" if r["key"] else "", MODE_LABEL.get(r.get("mode"), r.get("mode") or ""), "모바일" if r["variant"] == "mobile" else "") if t)
            cards.append('<article class="card">%s<div class="meta"><div class="ttl"><strong>%s</strong>%s</div><div class="sid">%s</div>'
                         '<div class="row">%s%s</div><div class="lnk">%s</div></div></article>' % (
                             view, esc(r["title"]), tags, esc(r["id"]), chip, extra, links))
        cards.append("</div></section>")
    direction = (data.get("direction") or "").strip()
    return """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="revision" content="%(rev)s">
%(hist)s
<meta name="robots" content="noindex, nofollow">
<title>%(title)s</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard-dynamic-subset.min.css">
<style>
%(css)s
</style>
</head>
<body>
<header class="top">
  <h1>%(title)s</h1>
  <p class="sub">%(sub)s</p>
  <dl class="stat">
    <div><dt>화면</dt><dd>%(n)d</dd></div>
    <div><dt>시안</dt><dd>%(d)d</dd></div>
    <div><dt>요소 추적</dt><dd>%(f)d/%(e)d</dd></div>
    <div><dt>누락</dt><dd>%(m)d</dd></div>
    <div><dt>합의한 변경</dt><dd>%(wv)d</dd></div>
  </dl>
  %(dir)s
</header>
<main>
%(cards)s
</main>
<footer class="foot">시안 보드 · 추적 점검일 %(chk)s · 화면 계약의 요소 번호와 시안 요소(data-sb)의 대조 결과 %(ok)s</footer>
<script>
(function(){function fit(){var fs=document.querySelectorAll(".shot iframe");for(var i=0;i<fs.length;i++){var f=fs[i];f.style.transform="scale("+(f.parentElement.clientWidth/parseFloat(f.style.width))+")"}}
addEventListener("resize",fit);fit()})();
</script>
</body>
</html>
""" % {"rev": date.replace("-", ""), "hist": history_comment(data, author), "title": esc(title), "css": css,
       "sub": esc(" · ".join(x for x in (data.get("project"), "출처 " + (data.get("source_label") or data.get("source") or "-"), date) if x)),
       "n": s["screens"], "d": s["drafted"], "f": s["found"], "e": s["elements"], "m": s["missing"], "wv": s["waived"],
       "dir": ('<p class="dir"><b>디자인 방향</b> %s</p>' % esc(direction)) if direction else "",
       "cards": "\n".join(cards), "chk": s["checked"], "ok": "통과" if s["ok"] else "미통과"}


def cmd_export(args):
    ws, out = Path(args.ws), Path(args.output)
    data = load_contract(ws)
    res = trace(ws, data, args.require)
    add_outside(res, data, args.screens, args.require)
    out.mkdir(parents=True, exist_ok=True)
    copied = []
    for name in ("assets",) + VARIANTS:
        src, dst = ws / name, out / name
        if dst.exists():
            shutil.rmtree(dst)
        if has_content(src):                                             # 숨김 파일 · Thumbs.db 만 든 폴더는 복사로 세지 않는다
            shutil.copytree(src, dst, ignore=skip_junk)
            copied.append(name)
    for name in ("DESIGN.md", "contract.json", ASTRYX_NOTE):
        if (ws / name).exists():
            shutil.copy2(ws / name, out / name)
            copied.append(name)
    if (ws / ASTRYX_DIR / "src").is_dir():                                  # Astryx 화면 원본(.tsx · 테마 · package.json) — 받아 온 패키지는 빼고 옮긴다(F · 개발 인계용)
        if (out / ASTRYX_DIR).exists():
            shutil.rmtree(out / ASTRYX_DIR)
        shutil.copytree(ws / ASTRYX_DIR, out / ASTRYX_DIR, ignore=astryx_copy_skip)
        copied.append(ASTRYX_DIR + "(화면 원본)")
    shots, narrow = {}, {}
    if args.shots:
        chrome = find_chrome(required=True)
        ext = args.shot_format
        shutil.rmtree(out / "shots", ignore_errors=True)                 # 앞 실행의 이미지(다른 형식 · 지운 화면)가 남지 않게 다시 채운다
        for r in res["screens"]:
            if not r["drafted"]:
                continue
            main, states = draft_files(ws, r)
            rel = "shots/%s/%s.%s" % (r["variant"], r["id"], ext)
            if shoot(chrome, out / r["variant"] / main.name, out / rel, r["variant"]):
                shots[r["id"]] = rel
            if r["states"]:
                shoot(chrome, out / r["variant"] / states.name, out / ("shots/%s/%s.states.%s" % (r["variant"], r["id"], ext)), r["variant"])
            if r["variant"] == "mobile":                                 # 첫 화면 한 장 — 화면 아래에 붙는 요소(주 동작 버튼 · 탭 바)가 제자리에 보인다
                shoot(chrome, out / "mobile" / main.name, out / ("shots/mobile/%s.first.%s" % (r["id"], ext)), "mobile", first=True)
            if args.narrow and r["variant"] == "pc":                     # 반응형 PC 시안을 좁은 폭으로도 찍는다
                rel = "shots/pc-%d/%s.%s" % (VIEWPORT["mobile"][0], r["id"], ext)
                if shoot(chrome, out / "pc" / main.name, out / rel, "mobile"):
                    narrow[r["id"]] = rel
                shoot(chrome, out / "pc" / main.name, out / ("shots/pc-%d/%s.first.%s" % (VIEWPORT["mobile"][0], r["id"], ext)), "mobile", first=True)
                if r["states"]:
                    shoot(chrome, out / "pc" / states.name, out / ("shots/pc-%d/%s.states.%s" % (VIEWPORT["mobile"][0], r["id"], ext)), "mobile")
    title = args.title or ("%s 디자인 시안" % (data.get("project") or envtools.nfc(out.name)))
    date = args.date or today()
    envtools.write_text(out / "index.html", board_html(data, res, title, args.author, date, shots, narrow))
    write_json(out / "trace.json", res)
    print_trace(res)
    n_img = sum(1 for f in (out / "shots").rglob("*") if f.is_file()) if args.shots else 0
    print("[완료] %s — %s · 시안 보드 index.html · trace.json%s" % (out, " · ".join(copied) or "복사 대상 0건",
                                                           (" · 이미지 %d장(본 화면 %d장 + 상태 시안 · 좁은 폭 · 첫 화면)" % (n_img, len(shots))) if args.shots else ""))
    live = [r["id"] for r in res["screens"] if r["drafted"] and uses_modules(out / r["variant"] / (r["id"] + ".html"))
            and not is_astryx(out / r["variant"] / (r["id"] + ".html"))]   # Astryx 화면은 한 파일에 스크립트가 들어 있어 바로 열어도 돈다
    if live:                                                             # taste-skill 키트 화면 — 파일을 바로 열면 스크립트가 꺼진 모습이다
        print("  [안내] 모듈 스크립트를 쓰는 화면 %d장(%s%s) — 파일을 바로 열면 스크립트가 돌지 않는 모습으로 보인다. 보기: %s scripts/serve.py --dir \"%s\" --port 0 → 출력한 주소의 index.html"
              % (len(live), " · ".join(live[:5]), " …" if len(live) > 5 else "", envtools.python_word(), out))
    return 0 if res["summary"]["ok"] else 1


# ------------------------------------------------------------------ 측정 (화면 깨짐)

MEASURE_JS = r"""
(function(){
  function run(){
    var W = window.innerWidth, MIN = __MIN__, doc = document.documentElement, body = document.body;
    var res = {width: W, doc: Math.max(doc.scrollWidth, body ? body.scrollWidth : 0), over: [], small: []};
    function name(el){
      var s = el.tagName.toLowerCase();
      if (el.id) s += '#' + el.id;
      else if (el.classList && el.classList.length) s += '.' + el.classList[0];
      var sb = el.getAttribute('data-sb');
      if (sb) s += '[data-sb=' + sb + ']';
      return s;
    }
    function label(el){
      return (el.getAttribute('aria-label') || el.textContent || el.value || '').replace(/\s+/g, ' ').trim().slice(0, 24);
    }
    function hidden(el){
      for (var p = el; p && p.nodeType === 1; p = p.parentElement){
        if (p.hidden || p.getAttribute('aria-hidden') === 'true' || p.hasAttribute('inert')) return true;
        var cs = getComputedStyle(p);
        if (cs.display === 'none' || cs.visibility === 'hidden' || cs.visibility === 'collapse') return true;
      }
      return false;
    }
    function clipped(el){
      for (var p = el.parentElement; p && p !== body && p !== doc; p = p.parentElement){
        if (getComputedStyle(p).overflowX !== 'visible') return true;
      }
      return false;
    }
    var all = body ? body.querySelectorAll('*') : [], flagged = [], i, k;
    for (i = 0; i < all.length; i++){
      var el = all[i], r = el.getBoundingClientRect();
      if (r.width < 2 || r.height < 2) continue;
      if (r.right > W + 1 || r.left < -1){
        var inside = false;
        for (k = 0; k < flagged.length; k++) if (flagged[k].contains(el)) { inside = true; break; }
        if (inside || hidden(el) || clipped(el)) continue;
        flagged.push(el);
        res.over.push({el: name(el), text: label(el), left: Math.round(r.left), right: Math.round(r.right)});
      }
    }
    if (MIN && body){
      var hit = body.querySelectorAll('a[href],button,input:not([type=hidden]),select,textarea,summary,[role=button],[role=link],[role=tab],[role=checkbox],[role=radio],[role=switch],[tabindex]:not([tabindex="-1"])');
      for (i = 0; i < hit.length; i++){
        var h = hit[i], t = h;
        if ((h.type === 'checkbox' || h.type === 'radio') && h.labels && h.labels.length) t = h.labels[0];
        var q = t.getBoundingClientRect();
        if (q.width < 2 || q.height < 2 || hidden(t)) continue;
        if (/^(tabpanel|region|group|document|dialog|alertdialog|article|main|status|alert|log)$/.test(h.getAttribute('role') || '')) continue;   // 초점만 받는 영역 — 누르는 곳이 아니다
        if (h.tagName === 'A' && getComputedStyle(h).display === 'inline' && h.parentElement &&
            h.parentElement.textContent.trim().length > h.textContent.trim().length) continue;
        if (q.height < MIN - 0.5 || q.width < 24 || (q.width < MIN - 0.5 && !(h.textContent || '').trim())) res.small.push({el: name(h), text: label(h), w: Math.round(q.width), h: Math.round(q.height)});
      }
    }
    parent.postMessage({dtM: JSON.stringify(res)}, '*');
  }
  addEventListener('load', function(){ setTimeout(run, 300); });
})();
"""


def measure_page(chrome, page, width):
    """한 화면 파일을 그 폭의 iframe 에 넣어 잰다(창은 폭 500 아래로 줄일 수 없다) — 문서 폭 · 화면 밖으로 나간 요소 · 작은 누르는 영역.

    화면 밖 요소는 가로로 넘치는 것만 세고, 가로 스크롤 · 잘라내기를 건 틀(overflow-x) 안의 것과 숨긴 것은 뺀다.
    체크박스 · 라디오는 연결된 라벨의 크기로, 문장 속 링크는 빼고 잰다. 작은 영역 = 높이가 하한(44) 미만 · 폭 24 미만 ·
    글자 없는 버튼(아이콘)의 폭이 하한 미만 — 글자 링크는 낱말 길이만큼 좁아지므로 폭은 24까지 둔다.
    """
    page = Path(page)
    height = VIEWPORT["mobile" if width <= 500 else "pc"][1]
    src = page.read_text(encoding="utf-8-sig", errors="replace")
    probe = "<script>" + MEASURE_JS.replace("__MIN__", str(TOUCH_MIN if width <= 500 else 0)) + "</script>"
    inner = page.with_name(MEASURE_PREFIX + page.name)
    wrap = page.with_name(WRAP_PREFIX + page.name)
    frame = ('<!DOCTYPE html><html><body style="margin:0;overflow:hidden"><iframe src="%s" style="width:%dpx;height:%dpx;border:0"></iframe>'
             '<script>addEventListener("message",function(e){if(e.data&&e.data.dtM){var p=document.createElement("pre");p.id="dt-m";'
             'p.textContent=e.data.dtM;document.body.appendChild(p)}})</script></body></html>')
    res = None
    try:
        envtools.write_text(inner, re.sub(r"</body>", lambda m: probe + m.group(0), src, count=1, flags=re.I) if re.search(r"</body>", src, re.I) else src + probe)
        envtools.write_text(wrap, frame % (inner.name, width, height))
        res = run_chrome(chrome, ["--force-device-scale-factor=1", "--window-size=%d,%d" % (max(width, 600), max(height, 900)),
                                  "--virtual-time-budget=%d" % SHOT_WAIT, "--dump-dom", page_url(wrap, page)])
    finally:
        inner.unlink(missing_ok=True)
        wrap.unlink(missing_ok=True)
    m = re.search(r'<pre id="dt-m">(.*?)</pre>', res.stdout.decode("utf-8", "replace"), re.S) if res else None
    if not m:
        return None
    try:
        return json.loads(html.unescape(m.group(1)))
    except ValueError:
        return None


def cmd_measure(args):
    ws = Path(args.ws)
    data = load_contract(ws)
    try:
        widths = [int(x) for x in re.split(r"[,\s]+", (args.widths or "").strip()) if x]
    except ValueError:
        sys.exit("[ERROR] --widths 값 오류 — 쉼표로 나눈 숫자(예: 1440,768,390)")
    chrome = find_chrome(required=True)
    rows = []
    for s in data["screens"]:
        if args.screen and s["id"] != args.screen:
            continue
        main, states = draft_files(ws, s)
        for page, kind in ((main, "본 화면"), (states, "상태 시안")):
            if not page.exists():
                continue
            for w in widths or [VIEWPORT[s.get("variant") or "pc"][0]]:
                got = measure_page(chrome, page, w)
                row = {"id": s["id"], "title": s.get("title", ""), "file": page.name, "kind": kind, "width": w,
                       "measured": got is not None, "doc": 0, "over": [], "small": []}
                if got:
                    row.update({"doc": int(got.get("doc") or 0), "over": got.get("over") or [], "small": got.get("small") or []})
                row["broken"] = row["doc"] > w + 1 or bool(row["over"])
                rows.append(row)
    if not rows:
        sys.exit("[ERROR] 잴 시안 파일 0개 — {작업 폴더}/{pc|mobile}/{화면ID}.html 확인")
    failed = [r for r in rows if not r["measured"]]
    broken = [r for r in rows if r["broken"]]
    small = sum(len(r["small"]) for r in rows)
    used = sorted({r["width"] for r in rows}, reverse=True)
    print("[측정] 화면 파일 %d개 · 폭 %s — 깨진 곳 %d · %dpx 미만 누르는 영역 %d%s" % (
        len({(r["id"], r["file"]) for r in rows}), " · ".join(str(w) for w in used), len(broken), TOUCH_MIN, small,
        " · 측정 실패 %d" % len(failed) if failed else ""))
    for r in rows:
        if r["measured"] and not r["broken"] and not r["small"]:
            continue
        head = "  %s %s · %s · 폭 %d" % (r["id"], r["title"], r["kind"], r["width"])
        if not r["measured"]:
            print("%s — 측정 실패(Chrome 결과 미수신)" % head)
            continue
        parts = []
        if r["doc"] > r["width"] + 1:
            parts.append("문서 폭 %d(넘침 %d)" % (r["doc"], r["doc"] - r["width"]))
        if r["over"]:
            parts.append("화면 밖으로 나간 요소 %d" % len(r["over"]))
        if r["small"]:
            parts.append("%dpx 미만 %d" % (TOUCH_MIN, len(r["small"])))
        print("%s — %s" % (head, " · ".join(parts)))
        for x in r["over"][:8]:
            print("      [넘침] %s%s — 왼쪽 %d · 오른쪽 %d" % (x.get("el", "-"), " 「%s」" % x["text"] if x.get("text") else "", x.get("left", 0), x.get("right", 0)))
        groups = {}
        for x in r["small"]:
            groups.setdefault((x.get("el", "-"), x.get("w", 0), x.get("h", 0)), []).append(x.get("text", ""))
        for (el, w_, h_), texts in list(groups.items())[:8]:
            print("      [작은 영역] %s%s — %d × %d%s" % (el, " 「%s」" % texts[0] if texts[0] else "", w_, h_, " · %d곳" % len(texts) if len(texts) > 1 else ""))
    if args.json:
        Path(args.json).parent.mkdir(parents=True, exist_ok=True)
        write_json(args.json, {"checked": today(), "touch_min": TOUCH_MIN, "widths": used, "broken": len(broken), "small": small,
                               "failed": len(failed), "pages": rows})
        print("  기록: %s" % args.json)
    ok = not broken and not failed
    print("  결과: %s" % ("통과 — 문서 폭 넘침 · 화면 밖 요소 0건" if ok else "미통과 — 문서 폭 넘침 · 화면 밖 요소가 남은 화면은 내보내기 전에 수정"))
    return 0 if ok else 1



# ------------------------------------------------------------------ 레퍼런스

REF_DIR = "refs"
REF_WAIT = 6000                                              # 외부 사이트는 자원이 늦게 온다 — 시안 캡처(SHOT_WAIT)보다 길게 기다린다
REF_LONG = 3200                                              # 긴 화면 캡처의 창 높이 — 화면 높이에 맞춘 구간(100vh)은 늘어나 보이므로 첫 화면 캡처와 함께 읽는다
REF_ROLE = {"refer": "참고", "anchor": "지정"}
REF_BY = {"user": "사용자 제공", "self": "자체 선정"}
REF_IMG = (".png", ".jpg", ".jpeg", ".webp", ".gif")
REF_SKIP = "로고 · 상표 · 사진 · 일러스트 · 문구 · 고유 그래픽"
SHEET_HTML = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>레퍼런스 대조</title>
<style>
*{box-sizing:border-box}
body{margin:0;padding:32px;background:#f3f3f1;color:#16181d;font:400 15px/1.5 "Pretendard Variable",Pretendard,-apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Segoe UI","Malgun Gothic","Noto Sans KR",sans-serif;word-break:keep-all}
h1{margin:0 0 4px;font-size:22px;font-weight:700}
p{margin:0 0 24px;color:#565c66}
.g{display:grid;gap:24px;align-items:start;margin:0 0 24px}
.g.m{grid-template-columns:repeat(auto-fill,390px)}
figure{margin:0;background:#fff;border:1px solid #dcdcd8}
figcaption{padding:10px 14px;border-bottom:1px solid #dcdcd8;font-weight:700}
figcaption span{margin-left:8px;font-weight:400;color:#565c66}
.v{overflow:hidden;aspect-ratio:1440/900;background:#fff}
.v.mobile{aspect-ratio:390/844}
.v img{display:block;width:100%}
</style>
</head>
<body>
<h1>레퍼런스 대조 — {{TITLE}}</h1>
<p>시안과 레퍼런스의 첫 화면 · 볼 것: 사진의 크기와 질 · 여백 · 글자 위계 · 밀도가 같은 수준인가</p>
{{BODY}}
</body>
</html>
"""


def refs_file(ws):
    return Path(ws) / REF_DIR / "refs.json"


def load_refs(ws):
    p = refs_file(ws)
    data = read_json(p) if p.exists() else {}
    data.setdefault("refs", [])
    return data


def ref_slug(name):
    s = re.sub(r"[^0-9A-Za-z가-힣]+", "-", envtools.nfc(name)).strip("-").lower()
    return s[:40] or "ref"


def ref_add(args):
    """레퍼런스 등록 — 주소는 첫 화면 · 긴 화면을 찍고, 받은 이미지는 복사한다. 작업 폴더 refs/ 에만 둔다(내보내기 대상이 아니다)."""
    ws = Path(args.ws)
    if bool(args.url) == bool(args.image):
        print("[ERROR] --url 과 --image 가운데 하나를 지정", file=sys.stderr)
        return 2
    if args.url and not re.match(r"^https?://", args.url, re.I):
        print("[ERROR] --url 은 http:// · https:// 주소: %s" % args.url, file=sys.stderr)
        return 2
    data = load_refs(ws)
    no = max([int(r.get("no") or 0) for r in data["refs"]] or [0]) + 1
    label = args.name or (re.sub(r"^www\.", "", re.sub(r"^https?://([^/:?#]+).*$", r"\1", args.url, flags=re.I)) if args.url else Path(args.image[0]).stem)
    base = ws / REF_DIR
    folder = base / ("%02d-%s" % (no, ref_slug(label)))
    folder.mkdir(parents=True, exist_ok=True)
    files, warn, notes = [], [], []
    if args.url:
        chrome = find_chrome(required=True)
        w, h = VIEWPORT["pc"]
        info = None
        try:
            import chrome_cdp                                 # 가리는 층(쿠키 안내 · 팝업)을 숨기고 찍는 원격 조종 캡처
            info = chrome_cdp.capture(chrome, args.url, folder / "first.png", folder / "long.png", view=args.view,
                                      long_max=REF_LONG, layers=not args.keep_layers)
        except Exception as e:
            warn.append("원격 조종 캡처 실패(%s)" % (str(e) or e.__class__.__name__))
        if info is None and args.view == "pc":                # 한 번 찍기 방식 — 가리는 층이 그대로 찍히고, 화면 높이에 맞춘 첫 화면은 늘어난다
            for fname, height in (("first.png", h), ("long.png", REF_LONG)):
                run_chrome(chrome, ["--force-device-scale-factor=1", "--window-size=%d,%d" % (w, height), "--virtual-time-budget=%d" % REF_WAIT,
                                    "--screenshot=" + str((folder / fname).resolve()), args.url], timeout=180)
            warn.append("한 번 찍기 방식으로 대체 — 쿠키 안내 · 팝업이 화면을 가렸는지 이미지를 열어 확인")
        elif info is None:
            warn.append("모바일 폭은 원격 조종 캡처만 지원 — 캡처 이미지를 받아 --image 로 등록")
        for fname in ("first.png", "long.png"):
            out = folder / fname
            if out.exists() and out.stat().st_size > 0:
                files.append(out.relative_to(base).as_posix())
                if out.stat().st_size < 30000:
                    warn.append("%s %d KB — 빈 화면 · 접근 차단 화면일 수 있으니 이미지를 열어 확인" % (fname, out.stat().st_size // 1024))
            elif info is not None or args.view == "pc":
                warn.append("%s 캡처 실패 — 캡처 이미지를 받아 --image 로 등록" % fname)
        if info and info.get("hidden"):
            notes.append("가리는 층 %d개 숨김(쿠키 안내 · 팝업 · 떠 있는 버튼) — 디자인의 일부가 사라졌으면 등록 취소 뒤 --keep-layers 로 다시 등록" % info["hidden"])
    else:
        for src in args.image:
            sp = Path(src)
            if not sp.is_file() or sp.suffix.lower() not in REF_IMG:
                warn.append("%s — 이미지 파일(%s)이 아니거나 미발견" % (src, " · ".join(REF_IMG)))
                continue
            dst, n = folder / (ref_slug(sp.stem) + sp.suffix.lower()), 2
            while dst.exists():
                dst, n = folder / ("%s-%d%s" % (ref_slug(sp.stem), n, sp.suffix.lower())), n + 1
            shutil.copy2(sp, dst)
            files.append(dst.relative_to(base).as_posix())
    if not files:
        shutil.rmtree(folder, ignore_errors=True)
        print("[ERROR] 등록한 파일 0건 — %s" % " / ".join(warn), file=sys.stderr)
        return 1
    data["refs"].append({"no": no, "name": envtools.nfc(label), "url": args.url or "", "view": args.view, "role": args.role, "by": args.by,
                         "take": args.take or "", "skip": args.skip or "", "note": args.note or "", "files": files, "date": today()})
    write_json(refs_file(ws), data)
    print("[레퍼런스 %02d] %s — %s · %s · 파일 %d개 → %s" % (no, envtools.nfc(label), REF_ROLE[args.role], REF_BY[args.by], len(files), folder))
    for line in warn:
        print("  주의: " + line)
    for line in notes:
        print("  참고: " + line)
    print("  다음: 캡처를 직접 열어 보고 디자인 시안 프롬프트 md 3절의 실측표 작성 — 캡처는 작업 폴더에만 보관(산출물 · 리포 미수록)")
    return 0


def ref_remove(args):
    """레퍼런스 등록 취소 — 목록에서 빼고 그 레퍼런스의 폴더(refs/ 안쪽)를 지운다. 다시 찍거나 잘못 넣은 것을 뺄 때 쓴다."""
    ws = Path(args.ws)
    data = load_refs(ws)
    hit = [r for r in data["refs"] if int(r.get("no") or 0) == args.no]
    if not hit:
        print("[ERROR] 레퍼런스 %02d 미등록" % args.no, file=sys.stderr)
        return 1
    base = (ws / REF_DIR).resolve()
    for r in hit:
        for f in r.get("files") or []:
            folder = (base / f).resolve().parent
            if folder != base and base in folder.parents:      # refs/ 바깥과 refs/ 자체는 지우지 않는다
                shutil.rmtree(folder, ignore_errors=True)
    data["refs"] = [r for r in data["refs"] if int(r.get("no") or 0) != args.no]
    write_json(refs_file(ws), data)
    print("[레퍼런스 %02d] 등록 취소 — 남은 레퍼런스 %d개" % (args.no, len(data["refs"])))
    return 0


def ref_list(args):
    rows = load_refs(args.ws)["refs"]
    if args.md:
        print("| # | 레퍼런스 | 주소 · 파일 | 구분 | 받은 경로 | 가져올 것 | 가져오지 않을 것 |")
        print("|---|---|---|---|---|---|---|")
        for r in rows:
            print("| %02d | %s | %s | %s | %s | %s | %s |" % (
                int(r.get("no") or 0), r.get("name", ""), r.get("url") or ("받은 이미지 %d장" % len(r.get("files") or [])),
                REF_ROLE.get(r.get("role"), "참고"), REF_BY.get(r.get("by"), "사용자 제공"), r.get("take") or "(기입)", r.get("skip") or REF_SKIP))
        return 0
    print("[레퍼런스] %d건 — %s" % (len(rows), refs_file(args.ws)))
    for r in rows:
        print("  %02d %s — %s · %s · %s" % (int(r.get("no") or 0), r.get("name", ""), REF_ROLE.get(r.get("role"), "참고"),
                                            REF_BY.get(r.get("by"), "사용자 제공"), r.get("url") or ("이미지 %d장" % len(r.get("files") or []))))
        if r.get("take"):
            print("      가져올 것: " + r["take"])
    if not rows:
        print("  0건 — 레퍼런스 문의 먼저(rules/design-track.md §1의 2번)")
    return 0


def ref_sheet(args):
    """시안 첫 화면과 레퍼런스 첫 화면을 나란히 놓은 대조 이미지 — 시안 검사의 첫눈 판정에 쓴다."""
    ws = Path(args.ws)
    base = ws / REF_DIR
    rows = load_refs(ws)["refs"]
    if not rows:
        print("[ERROR] 레퍼런스 0건 — ref add 먼저", file=sys.stderr)
        return 1
    data = load_contract(ws)
    screens = data.get("screens") or []
    if args.screen:
        target = next((s for s in screens if s["id"] == args.screen), None)
        if not target:
            print("[ERROR] 화면 계약에 없는 화면ID: %s" % args.screen, file=sys.stderr)
            return 2
    else:
        target = next((s for s in screens if s.get("key") and draft_files(ws, s)[0].exists()), None)
    chrome = find_chrome(required=True)
    base.mkdir(parents=True, exist_ok=True)
    cells = []                                                           # (꼬리표, 이름, 이미지 경로(refs 기준), 화면 종류)
    if target and draft_files(ws, target)[0].exists():
        main = draft_files(ws, target)[0]
        shot = base / ("_draft-%s.png" % target["id"])
        shot.unlink(missing_ok=True)
        if target["variant"] == "pc":
            w, h = VIEWPORT["pc"]
            run_chrome(chrome, ["--force-device-scale-factor=1", "--window-size=%d,%d" % (w, h), "--virtual-time-budget=%d" % SHOT_WAIT,
                                "--screenshot=" + str(shot.resolve()), page_url(main)])
        else:
            shoot(chrome, main, shot, "mobile")
        if shot.exists():
            cells.append(("시안", ("%s %s" % (target["id"], target.get("title") or "")).strip(), shot.name, target["variant"]))
    drafts = len(cells)
    for r in rows:
        files = r.get("files") or []
        first = next((f for f in files if f.endswith("/first.png")), files[0] if files else "")
        if first:
            cells.append(("%s %02d" % (REF_ROLE.get(r.get("role"), "참고"), int(r.get("no") or 0)), r.get("name", ""), first, r.get("view") or "pc"))

    def fig(c):
        return ('<figure><figcaption>%s<span>%s</span></figcaption><div class="v %s"><img src="%s" alt="%s"></div></figure>'
                % (esc(c[0]), esc(c[1]), "mobile" if c[3] == "mobile" else "pc", esc(c[2]), esc(c[0] + " " + c[1])))

    pc = [c for c in cells if c[3] != "mobile"]
    mo = [c for c in cells if c[3] == "mobile"]
    cols = max(1, min(3, len(pc)))
    body = ""
    if pc:
        body += '<div class="g" style="grid-template-columns:repeat(%d,720px)">%s</div>\n' % (cols, "".join(fig(c) for c in pc))
    if mo:
        body += '<div class="g m">%s</div>\n' % "".join(fig(c) for c in mo)
    row = min(len(mo), 5)
    width = max(cols * 720 + (cols - 1) * 24 if pc else 0, row * 390 + (row - 1) * 24 if mo else 0, 720) + 64
    page = base / "compare.html"
    envtools.write_text(page, SHEET_HTML.replace("{{TITLE}}", esc(data.get("project") or envtools.nfc(ws.name))).replace("{{BODY}}", body))
    out = base / "compare.png"
    out.unlink(missing_ok=True)
    full = page_height(chrome, page, width, 600)
    run_chrome(chrome, ["--force-device-scale-factor=1", "--window-size=%d,%d" % (width, full), "--virtual-time-budget=1000",
                        "--screenshot=" + str(out.resolve()), file_url(page)])
    if not out.exists():
        print("[ERROR] 대조 이미지 생성 실패 — %s 를 브라우저로 직접 열어 확인" % page, file=sys.stderr)
        return 1
    print("[레퍼런스 대조] 시안 %d · 레퍼런스 %d → %s" % (drafts, len(cells) - drafts, out))
    if not drafts:
        print("  주의: 시안 화면 미발견 — 레퍼런스끼리만 놓은 이미지(대표 화면을 만든 뒤 다시 실행)")
    print("  첫눈 판정: 시안이 레퍼런스와 같은 수준으로 보이는가 — 사진의 크기와 질 · 여백 · 글자 위계 · 밀도 (rules/design-track.md §4)")
    return 0


def main():
    ap = argparse.ArgumentParser(description="E 디자인 도구 — 준비 점검 · 화면 계약 · 추적 점검 · 화면 깨짐 측정 · 내보내기 · 레퍼런스 · Astryx(작업 화면)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("skills", help="스킬 6종 설치 여부 · 폴더 · 대체 방법 · Astryx 사용 가능 여부")
    p.add_argument("--json", action="store_true", help="JSON 으로 출력(스킬 폴더 경로를 읽어 쓸 때)")
    p.add_argument("--no-update", action="store_true", help="외부 스킬 최신 판 확인 · 갱신(하루 1회) 건너뛰기")
    p.set_defaults(fn=cmd_skills)
    p = sub.add_parser("init", help="화면 계약 만들기 · 갱신")
    p.add_argument("--ws", required=True, help="디자인 작업 폴더 (스킬이 프로젝트 루트로 보는 곳)")
    p.add_argument("--frd", nargs="+", help="화면설계서 입력 frd-*.json (여러 개 · 와일드카드 가능)")
    p.add_argument("--screens", help="화면 목록 JSON (화면설계서 없이 시작할 때 뼈대만)")
    p.add_argument("--name", help="서비스명")
    p.add_argument("--code", help="프로젝트 코드")
    p.add_argument("--variant", choices=VARIANTS, help="화면 목록 · 양식에서 만들 때의 디바이스(기본 pc)")
    p.add_argument("--prompt", help="디자인 시안 프롬프트 md 를 이 경로에 양식으로 만든다(이미 있으면 그대로 둠)")
    p.set_defaults(fn=cmd_init)
    p = sub.add_parser("check", help="추적 점검 — 계약의 요소 번호 ↔ 시안의 data-sb")
    p.add_argument("--ws", required=True)
    p.add_argument("--require", choices=("key", "all", "none"), default="key", help="시안이 있어야 하는 화면 — key 대표 화면(기본) · all 전부 · none 만든 것만")
    p.add_argument("--md", help="검사 리포트에 붙일 표를 이 경로에 쓴다")
    p.add_argument("--json", help="결과를 이 경로에 JSON 으로 쓴다")
    p.add_argument("--screens", help="D-2 화면 목록(screen-list.json) — 화면 목록에는 있고 계약에는 없는 화면ID 를 알린다(--require all 이면 누락)")
    p.set_defaults(fn=cmd_check)
    p = sub.add_parser("measure", help="화면 깨짐 측정 — 문서 폭 넘침 · 화면 밖으로 나간 요소 · 좁은 폭의 작은 누르는 영역 (Chrome 필요)")
    p.add_argument("--ws", required=True)
    p.add_argument("--widths", help="잴 폭(쉼표로 나눔 · 기본: 화면의 디바이스 폭 pc 1440 · mobile 390) — 반응형 시안은 1440,768,390")
    p.add_argument("--screen", help="이 화면ID 만")
    p.add_argument("--json", help="결과를 이 경로에 JSON 으로 쓴다")
    p.set_defaults(fn=cmd_measure)
    p = sub.add_parser("kit", help="taste-skill 키트(그 스킬의 assets/)를 작업 폴더 assets/ 에 맞춘다 — 없는 파일 복사 · 손대지 않은 옛 판 교체")
    p.add_argument("--ws", required=True)
    p.add_argument("--check", action="store_true", help="대조만 — 없는 파일 · 옛 판 · 손댄 파일 수를 알리고 바꾸지 않는다(차이가 있으면 종료 코드 1)")
    p.add_argument("--force", action="store_true", help="손댄 키트 파일 · 기록 없이 둔 사본도 스킬의 것으로 되돌린다")
    p.set_defaults(fn=cmd_kit)
    p = sub.add_parser("astryx", help="Astryx(작업 화면의 컴포넌트 시스템 · npm 패키지) — 작업 폴더 설치 · 명령 실행 · 시안 파일로 내보내기 · 현황")
    xs = p.add_subparsers(dest="act", required=True)
    x = xs.add_parser("setup", help="작업 폴더 astryx/ 에 판을 고정해 설치 · 테마 시작 파일 · 웹폰트 조각 (Node 22.13 이상 · 인터넷)")
    x.add_argument("--ws", required=True)
    x.add_argument("--version", help="설치할 판(기본: 이미 고정한 판, 처음이면 공개된 최신 판)")
    x.add_argument("--upgrade", action="store_true", help="고정한 판을 공개된 최신 판으로 올린다 — 확정한 화면이 있으면 사용자에게 알린 뒤")
    x.set_defaults(fn=astryx_setup)
    x = xs.add_parser("run", help="작업 폴더의 Astryx CLI 에 명령을 넘긴다 — 예: run --ws … -- build \"주문 내역 목록\"")
    x.add_argument("--ws", required=True)
    x.add_argument("rest", nargs=argparse.REMAINDER, help="-- 뒤에 그 CLI 의 명령(build · template · component · search · docs · theme)")
    x.set_defaults(fn=astryx_run)
    x = xs.add_parser("export", help="화면 원본(astryx/src/pages/{화면ID}.tsx)을 시안 파일({pc|mobile}/{화면ID}.html)로 내보낸다")
    x.add_argument("--ws", required=True)
    x.add_argument("--screen", nargs="+", help="이 화면ID 만(기본: 원본이 있는 화면 전부)")
    x.add_argument("--variant", choices=VARIANTS, default="pc", help="계약에 없는 화면ID 의 디바이스(기본 pc)")
    x.add_argument("--author", default="", help="작성자(수정 이력 메타)")
    x.add_argument("--note", help="수정 이력에 적을 내역(기본: Astryx 원본에서 신규 / 다시 내보내기)")
    x.add_argument("--flat", action="store_true", help="퍼블리싱 폴더용 — {화면ID}.html 을 폴더 바로 아래에 낸다(화면 이름은 publish.json · F 퍼블리싱 방식이 React 일 때)")
    x.set_defaults(fn=astryx_export)
    x = xs.add_parser("status", help="설치한 판 · 화면 원본 · 내보내기가 뒤처진 화면")
    x.add_argument("--ws", required=True)
    x.add_argument("--latest", action="store_true", help="공개된 최신 판도 확인(인터넷)")
    x.add_argument("--flat", action="store_true", help="퍼블리싱 폴더용 — 내보낸 화면을 폴더 바로 아래에서 찾는다")
    x.set_defaults(fn=astryx_status)

    p = sub.add_parser("export", help="산출물 폴더 만들기 — 시안 복사 · 시안 보드 · trace.json")
    p.add_argument("--ws", required=True)
    p.add_argument("--output", required=True, help="산출물 폴더")
    p.add_argument("--require", choices=("key", "all", "none"), default="key")
    p.add_argument("--title", help="시안 보드 제목")
    p.add_argument("--author", default="", help="작성자(수정 이력 메타)")
    p.add_argument("--date", help="작성일자 YYYY-MM-DD (기본 오늘)")
    p.add_argument("--shots", action="store_true", help="발송용 이미지(2배 · 전체 높이)를 shots/ 에 만든다 — Chrome 필요")
    p.add_argument("--shot-format", choices=("png", "jpg", "webp"), default="png", help="발송용 이미지 형식 — png(기본 · 무손실) · jpg · webp(사진이 든 화면은 PNG 가 화면당 수 MB 라 jpg 권장)")
    p.add_argument("--narrow", action="store_true", help="--shots 와 함께 — 반응형 PC 시안을 좁은 폭(390)으로도 찍어 shots/pc-390/ 에 둔다(전체 높이 + 첫 화면 한 장 .first)")
    p.add_argument("--screens", help="D-2 화면 목록(screen-list.json) — check 의 --screens 와 같다")
    p.set_defaults(fn=cmd_export)
    p = sub.add_parser("ref", help="레퍼런스 — 등록(캡처 · 복사) · 목록 · 등록 취소 · 시안과 나란히 대조")
    rs = p.add_subparsers(dest="act", required=True)
    r = rs.add_parser("add", help="레퍼런스 등록 — 주소는 가리는 층을 숨긴 첫 화면 · 긴 화면 캡처(Chrome 필요), 이미지는 복사")
    r.add_argument("--ws", required=True)
    r.add_argument("--url", help="레퍼런스 주소(http · https)")
    r.add_argument("--image", nargs="+", help="받은 캡처 이미지 파일(여러 개 가능)")
    r.add_argument("--name", help="이름(기본: 주소의 호스트 · 이미지 파일 이름)")
    r.add_argument("--view", choices=VARIANTS, default="pc", help="화면 종류(기본 pc · 1440) — mobile 은 폭 390 · 터치 · 2배로 캡처")
    r.add_argument("--keep-layers", action="store_true", help="화면을 가리는 층(쿠키 안내 · 팝업)을 숨기지 않고 캡처")
    r.add_argument("--role", choices=tuple(REF_ROLE), default="refer", help="refer 참고(기본) · anchor 지정(이 제품처럼)")
    r.add_argument("--by", choices=tuple(REF_BY), default="user", help="user 사용자 제공(기본) · self 자체 선정")
    r.add_argument("--take", help="가져올 것(구성 · 사진 · 글자 · 여백 · 색 · 움직임 등)")
    r.add_argument("--skip", help="가져오지 않을 것(기본: 로고 · 상표 · 사진 · 일러스트 · 문구 · 고유 그래픽)")
    r.add_argument("--note", help="사용자가 말한 좋은 점 · 메모")
    r.set_defaults(fn=ref_add)
    r = rs.add_parser("list", help="등록한 레퍼런스 목록")
    r.add_argument("--ws", required=True)
    r.add_argument("--md", action="store_true", help="디자인 시안 프롬프트 md 3절에 붙일 표로 출력")
    r.set_defaults(fn=ref_list)
    r = rs.add_parser("remove", help="레퍼런스 등록 취소 — 목록에서 빼고 그 폴더 삭제")
    r.add_argument("--ws", required=True)
    r.add_argument("--no", type=int, required=True, help="레퍼런스 번호(list 의 번호)")
    r.set_defaults(fn=ref_remove)
    r = rs.add_parser("sheet", help="시안 첫 화면과 레퍼런스 첫 화면을 나란히 놓은 대조 이미지(refs/compare.png) — Chrome 필요")
    r.add_argument("--ws", required=True)
    r.add_argument("--screen", help="대조할 시안의 화면ID(기본: 시안이 있는 대표 화면 가운데 첫 화면)")
    r.set_defaults(fn=ref_sheet)
    args = ap.parse_args()
    sys.exit(args.fn(args))


if __name__ == "__main__":
    main()
