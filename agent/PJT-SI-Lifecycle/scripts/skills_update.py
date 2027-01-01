#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""외부 연동 스킬(E 디자인 6종 · G-4 SEO · GEO 7종)의 최신 판 확인 · 갱신 — 하루 1회. 표준 라이브러리만 쓴다 (Windows · macOS 공통).

    python scripts/skills_update.py status  [--refresh] [--json]
    python scripts/skills_update.py update  [--only 이름 …]
    python scripts/skills_update.py daily   [--force] [--quiet] [--background]
    python scripts/skills_update.py install --only 이름 … [--dest 스킬 폴더]

status  스킬별 설치 판 · 카탈로그에 올라온 판 · 마지막 확인 시각. --refresh 는 카탈로그(마켓)와 원본 폴더를 새로 받아
        갱신 대상인지까지 본다(바꾸지는 않는다).
update  지금 바로 최신 판을 받아 갱신한다.
          플러그인 5종  claude plugin marketplace update {마켓} → claude plugin update {플러그인}@{마켓}
          스킬 폴더     원본 깃허브에서 그 폴더만 받아, 내용이 다를 때만 바꾼다(줄바꿈 차이는 같은 것으로 본다).
                        스킬 폴더에 .pin 파일을 두면 그 스킬은 갱신하지 않는다(판 고정).
daily   오늘 아직 확인하지 않았으면 update 를 돌린다 — 하루 1회. 세션 시작 훅(.claude/settings.json)과
        E 디자인 준비 점검(design_track.py skills)이 부른다. --background 는 따로 떨어진 프로세스로 띄우고 바로 돌아온다.
        실패한 스킬이 있으면 1시간 뒤부터 다시 시도한다. 갱신이 실패해도 종료 코드는 0 — 단계 진행을 막지 않는다.
        끄기: 환경 변수 PJT_SKILLS_UPDATE=off (인터넷이 없는 환경 · 판을 고정해 써야 하는 환경)
install 스킬 폴더로 들이는 스킬(G-4 SEO · GEO 7종 · web-design-guidelines)을 원본 깃허브에서 그 폴더만 받아 새로 설치한다. 이름을 준 것만
        설치하고(--only 필수) 이미 있는 폴더는 건드리지 않는다. 기본 위치 = 이 하네스의 .claude/skills/ (리포 추적 제외).
        제3자 스킬이므로 사용자 확인을 받은 뒤에만 돌린다(rules/seo-geo.md §5).

갱신한 플러그인은 다음 세션부터 적용된다(지금 세션은 이미 읽은 판을 쓴다). 설치되지 않은 스킬은 자동으로 설치하지 않고
설치 명령만 알린다(선택 설치 스킬은 설치돼 있을 때만 다룬다). 확인 기록은 리포가 아니라 사용자 설정 폴더에 둔다:
{Claude 설정 폴더}/pjt-si-lifecycle/skills-update.json · .log
어떤 스킬이 대상인지는 scripts/design_track.py 의 SKILLS(E 디자인)와 scripts/seo_geo.py 의 SKILLS(G-4 SEO · GEO — 받아 오는 곳 포함)가
정본이고, 디자인 스킬의 받아 오는 곳은 이 파일의 SOURCES 다.
"""
import argparse
import datetime
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

sys.path.insert(0, str(Path(__file__).resolve().parent))
import envtools                                              # OS 구분
import design_track as dt                                    # SKILLS · config_dirs · locate_skill · skill_version
try:
    import seo_geo as sg                                     # G-4 SEO · GEO 스킬(선택 설치) — SKILLS 에 받아 오는 곳(repo · branch · path)까지 들어 있다
    EXTRA_SKILLS = list(sg.SKILLS)
except Exception:                                            # 그 도구를 읽지 못해도 디자인 스킬 갱신은 그대로 돈다
    EXTRA_SKILLS = []

# 스킬 이름 → 받아 오는 곳. plugin = Claude Code 플러그인(마켓에서 갱신) · folder = 원본 깃허브의 폴더를 스킬 폴더로 복사한 것.
SOURCES = {
    "ui-ux-pro-max": {"kind": "plugin", "plugin": "ui-ux-pro-max", "market": "ui-ux-pro-max-skill", "repo": "nextlevelbuilder/ui-ux-pro-max-skill"},
    "impeccable": {"kind": "plugin", "plugin": "impeccable", "market": "impeccable", "repo": "pbakaus/impeccable"},
    "taste-skill": {"kind": "plugin", "plugin": "taste-skill", "market": "taste-skill", "repo": "Leonxlnx/taste-skill"},
    "hallmark": {"kind": "plugin", "plugin": "hallmark", "market": "hallmark", "repo": "Nutlope/hallmark"},
    "frontend-design": {"kind": "plugin", "plugin": "frontend-design", "market": "claude-plugins-official", "repo": "anthropics/claude-plugins-official"},
    "web-design-guidelines": {"kind": "folder", "repo": "vercel-labs/agent-skills", "branch": "main", "path": "skills/web-design-guidelines"},
}
# 선택 설치 스킬(optional) — 설치돼 있을 때만 다룬다. 이름이 흔해서(analytics 등) 같은 이름의 다른 스킬 폴더를 바꾸지 않도록, install 이 남긴
# 출처 표시(.source.json)가 맞는 폴더만 갱신한다(marked). 저장소 맨 위의 LICENSE · NOTICE 사본을 스킬 폴더에 함께 둔다(license).
for _s in EXTRA_SKILLS:
    SOURCES[_s["name"]] = {"kind": "folder", "repo": _s["repo"], "branch": _s["branch"], "path": _s["path"],
                           "optional": True, "marked": True, "license": True}
MARK_FILE, PIN_FILE = ".source.json", ".pin"
STATE_DIR = "pjt-si-lifecycle"
STATE_FILE, LOG_FILE, LOCK_FILE = "skills-update.json", "skills-update.log", "skills-update.lock"
CMD_TIMEOUT = 90          # 명령 하나의 한도(초)
BUDGET = 300              # 한 번 갱신 전체의 한도(초) — 넘으면 남은 스킬은 다음으로 미룬다
RETRY_AFTER = 3600        # 실패가 있었을 때 다시 시도하기까지(초)
LOCK_STALE = 900          # 다른 실행이 남긴 잠금을 무시하기까지(초)
MAX_DOWNLOAD = 80 * 1024 * 1024
LABEL = {"installed": "설치", "updated": "갱신", "outdated": "갱신 대상", "current": "최신", "failed": "실패", "missing": "미설치", "skipped": "생략"}
JUNK_NAMES = ("thumbs.db", "desktop.ini")


def all_skills():
    return list(dt.SKILLS) + EXTRA_SKILLS


def names():
    return [s["name"] for s in all_skills()]


def state_dir():
    cfgs = dt.config_dirs()
    return (cfgs[0] if cfgs else Path.home() / ".claude") / STATE_DIR


def load_state():
    try:
        return json.loads((state_dir() / STATE_FILE).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def save_state(data):
    d = state_dir()
    d.mkdir(parents=True, exist_ok=True)
    envtools.write_text(d / STATE_FILE, json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def log(line):
    try:
        d = state_dir()
        d.mkdir(parents=True, exist_ok=True)
        with open(d / LOG_FILE, "a", encoding="utf-8", newline="\n") as f:
            f.write("%s %s\n" % (datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), line))
    except OSError:
        pass


def now():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M")


# ------------------------------------------------------------------ 플러그인

def registry(cfg):
    try:
        return json.loads((cfg / "plugins" / "installed_plugins.json").read_text(encoding="utf-8-sig")).get("plugins") or {}
    except (OSError, ValueError):
        return {}


def plugin_entry(key):
    """(설정 폴더, 설치 기록). 설정 폴더가 여럿이면 먼저 찾은 쪽 — 지금 세션이 쓰는 폴더가 앞이다."""
    for cfg in dt.config_dirs():
        entries = registry(cfg).get(key)
        if isinstance(entries, list) and entries:
            return cfg, entries[0]
    return None, None


def plugin_mark(ent):
    """설치 기록의 판 표기 — 판 번호와 커밋 앞 7자(판 번호가 같아도 내용이 바뀌면 커밋이 달라진다)."""
    if not ent:
        return ""
    ver, sha = str(ent.get("version") or ""), str(ent.get("gitCommitSha") or "")[:7]
    return ver + (" (" + sha + ")" if sha else "")


def catalog_version(cfg, market, plugin):
    """마켓 폴더에 받아 둔 카탈로그의 판. 판 표기가 없으면 빈 문자열."""
    if not cfg:
        return ""
    base = cfg / "plugins" / "marketplaces" / market
    try:
        data = json.loads((base / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return ""
    for p in data.get("plugins") or []:
        if p.get("name") != plugin:
            continue
        if p.get("version"):
            return str(p["version"])
        src = p.get("source")
        if isinstance(src, str):
            try:
                return str(json.loads((base / src / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8-sig")).get("version") or "")
            except (OSError, ValueError):
                return ""
    return ""


def claude_cmd():
    found = shutil.which("claude")
    if found:
        return found
    exe = "claude.exe" if envtools.WIN else "claude"
    for cand in (Path.home() / ".local" / "bin" / exe, Path.home() / ".claude" / "local" / exe):
        if cand.is_file():
            return str(cand)
    return ""


def run(cmd, timeout=CMD_TIMEOUT):
    """(종료 코드, 출력 끝 300자). 실행하지 못하면 127, 시간 초과는 124."""
    kw = {"creationflags": 0x08000000} if envtools.WIN else {}   # Windows: 창을 띄우지 않고 실행(CREATE_NO_WINDOW)
    try:
        r = subprocess.run(cmd, capture_output=True, timeout=timeout, stdin=subprocess.DEVNULL, **kw)
        return r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace").strip()[-300:]
    except subprocess.TimeoutExpired:
        return 124, "시간 초과(%d초)" % timeout
    except OSError as e:
        return 127, str(e)


def install_hint(name):
    for s in all_skills():
        if s["name"] == name:
            return " → ".join(s["install"])
    return ""


def update_plugin(name, src, cli, markets):
    key = "%s@%s" % (src["plugin"], src["market"])
    cfg, ent = plugin_entry(key)
    if not ent:
        return {"name": name, "state": "missing", "before": "", "after": "", "note": "설치: " + install_hint(name)}
    before = plugin_mark(ent)
    if not cli:
        return {"name": name, "state": "failed", "before": before, "after": before,
                "note": "claude 명령 미발견 — 터미널에서 claude plugin marketplace update %s → claude plugin update %s" % (src["market"], key)}
    if src["market"] not in markets:                         # 같은 마켓은 한 번만 새로 받는다
        markets[src["market"]] = run([cli, "plugin", "marketplace", "update", src["market"]])
    mcode, mout = markets[src["market"]]
    code, out = run([cli, "plugin", "update", "-s", str(ent.get("scope") or "user"), key])
    after = plugin_mark(plugin_entry(key)[1])
    if after and after != before:
        return {"name": name, "state": "updated", "before": before, "after": after, "note": "다음 세션부터 적용"}
    if code != 0 or mcode != 0:
        tail = (out if code != 0 else mout).splitlines()[-1:] or [""]
        return {"name": name, "state": "failed", "before": before, "after": before,
                "note": "%s 실패(종료 코드 %d) %s" % ("플러그인 갱신" if code != 0 else "카탈로그 받기", code if code != 0 else mcode, tail[0][:160])}
    return {"name": name, "state": "current", "before": before, "after": before, "note": ""}


# ------------------------------------------------------------------ 스킬 폴더

def tree_hash(folder):
    """폴더 내용의 지문 — 파일 경로와 내용 기준. 글자 파일의 줄바꿈은 LF 로 맞추고, 점으로 시작하는 것과 OS 가 끼워 넣는 파일은 뺀다."""
    folder = Path(folder)
    h = hashlib.sha256()
    files = []
    for p in folder.rglob("*"):
        rel = p.relative_to(folder)
        if p.is_file() and not any(part.startswith(".") for part in rel.parts) and p.name.lower() not in JUNK_NAMES:
            files.append((envtools.nfc(rel.as_posix()), p))
    for rel, p in sorted(files):
        data = p.read_bytes()
        if b"\0" not in data[:8000]:
            data = data.replace(b"\r\n", b"\n")
        h.update(rel.encode("utf-8") + b"\0" + data + b"\0")
    return h.hexdigest()


_ARCHIVES = {}


def fetch_archive(repo, branch):
    """깃허브 리포의 보관 파일(tar.gz). 한 번 실행에서 같은 리포는 한 번만 받는다."""
    key = (repo, branch)
    if key not in _ARCHIVES:
        url = "https://codeload.github.com/%s/tar.gz/refs/heads/%s" % (repo, branch)
        req = urllib.request.Request(url, headers={"User-Agent": "skills-update/1.0"})
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read(MAX_DOWNLOAD + 1)
        if len(data) > MAX_DOWNLOAD:
            raise RuntimeError("받은 파일이 한도(%d MB) 초과" % (MAX_DOWNLOAD // 1024 // 1024))
        _ARCHIVES[key] = data
    return _ARCHIVES[key]


def fetch_folder(repo, branch, path, dest, license=False):
    """깃허브 리포의 한 폴더만 dest 에 받는다(보관 파일을 받아 그 폴더의 일반 파일만 꺼낸다). license=True 면 리포 맨 위의
    LICENSE · NOTICE 파일도 함께 둔다(그 폴더에 같은 이름이 없을 때). 돌려주는 값 = 받은 파일 수(LICENSE · NOTICE 제외)."""
    data = fetch_archive(repo, branch)
    count, notices = 0, []
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
        for m in tar:
            rel = "/".join(m.name.split("/")[1:])                # 첫 조각은 {리포}-{브랜치}
            if license and m.isfile() and "/" not in rel and rel.upper().startswith(("LICENSE", "NOTICE")) and ":" not in rel and "\\" not in rel:
                f = tar.extractfile(m)
                if f is not None:
                    notices.append((rel, f.read()))
                continue
            if not rel.startswith(path + "/") or not m.isfile():  # 폴더 · 링크 · 장치 파일은 받지 않는다
                continue
            sub = rel[len(path) + 1:]
            parts = sub.split("/")
            if not sub or any(p in ("", ".", "..") or ":" in p or "\\" in p for p in parts):
                continue
            out = Path(dest).joinpath(*parts)
            out.parent.mkdir(parents=True, exist_ok=True)
            f = tar.extractfile(m)
            if f is None:
                continue
            out.write_bytes(f.read())
            count += 1
    for fname, body in notices:
        out = Path(dest) / fname
        if count and not out.exists():
            out.write_bytes(body)
    return count


def read_mark(folder):
    """install 이 스킬 폴더에 남긴 출처 표시. 없거나 읽지 못하면 빈 값."""
    try:
        data = json.loads((Path(folder) / MARK_FILE).read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def write_mark(folder, src):
    body = {"repo": src["repo"], "branch": src["branch"], "path": src["path"], "at": now()}
    with open(str(Path(folder) / MARK_FILE), "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(body, ensure_ascii=False) + "\n")


def is_linked(p):
    """심볼릭 링크 · 정션으로 다른 폴더에 이어진 폴더인가 — 그런 폴더는 바꾸지 않는다(이어진 원본을 건드리게 된다)."""
    p = Path(p)
    if p.is_symlink():
        return True
    real = os.path.normcase(os.path.realpath(str(p)))
    return real != os.path.normcase(os.path.join(os.path.realpath(str(p.parent)), p.name))


def update_folder(name, src, apply=True):
    """apply=False 면 받아서 견주기만 한다(다르면 「갱신 대상」)."""
    got = dt.locate_skill(name)
    if not got["installed"]:
        return {"name": name, "state": "missing", "before": "", "after": "", "note": "설치: " + install_hint(name)}
    target = Path(got["dir"])
    before = got["version"]
    if got["how"] == "플러그인":
        return {"name": name, "state": "skipped", "before": before, "after": before, "note": "플러그인으로 설치된 판 — 그 플러그인의 갱신을 따름"}
    if is_linked(target):
        return {"name": name, "state": "skipped", "before": before, "after": before, "note": "다른 폴더에 연결된 스킬 폴더 — 연결된 원본 쪽에서 갱신"}
    if src.get("marked"):
        mark = read_mark(target)
        if mark.get("repo") != src["repo"] or mark.get("path") != src["path"]:
            return {"name": name, "state": "skipped", "before": before, "after": before,
                    "note": "출처 표시(%s) 부재 — 이름이 같은 다른 스킬 폴더일 가능성 · 이 저장소의 판이면 폴더를 치운 뒤 install 로 다시 받기" % MARK_FILE}
    if (target / PIN_FILE).exists():
        return {"name": name, "state": "skipped", "before": before, "after": before, "note": "판 고정(%s) — 갱신 생략" % PIN_FILE}
    tmp = Path(tempfile.mkdtemp(prefix="pjt-skill-"))
    try:
        new = tmp / "new"
        try:
            count = fetch_folder(src["repo"], src["branch"], src["path"], new, license=bool(src.get("license")))
        except Exception as e:
            return {"name": name, "state": "failed", "before": before, "after": before, "note": "원본 받기 실패 — %s" % (str(e) or e.__class__.__name__)[:160]}
        if not count or not (new / "SKILL.md").is_file():
            return {"name": name, "state": "failed", "before": before, "after": before, "note": "원본 리포에 %s 폴더 부재" % src["path"]}
        if tree_hash(new) == tree_hash(target):
            return {"name": name, "state": "current", "before": before, "after": before, "note": "원본과 내용 동일"}
        after = dt.skill_version(new / "SKILL.md", before)
        if not apply:
            return {"name": name, "state": "outdated", "before": before, "after": after, "note": "원본과 내용 다름"}
        old = target.with_name(target.name + ".old-" + datetime.datetime.now().strftime("%H%M%S"))
        try:
            target.rename(old)                                   # 옛 판을 옆으로 치우고 새 판을 들인 뒤 지운다
            shutil.move(str(new), str(target))
            if src.get("marked"):
                write_mark(target, src)
            shutil.rmtree(old, ignore_errors=True)
        except OSError as e:
            if old.exists() and not target.exists():
                old.rename(target)                               # 들이지 못했으면 옛 판을 제자리로
            return {"name": name, "state": "failed", "before": before, "after": before, "note": "폴더 바꾸기 실패 — %s" % str(e)[:160]}
        return {"name": name, "state": "updated", "before": before, "after": after, "note": "원본 %s 의 %s" % (src["repo"], src["path"])}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def install_folder(name, src, dest, explicit=False):
    """스킬 폴더 하나를 dest/{name} 에 새로 받는다. 이미 있는 폴더는 건드리지 않는다."""
    target = Path(dest) / name
    if target.exists():
        return {"name": name, "state": "skipped", "before": "", "after": "", "note": "이미 있는 폴더 — %s (갱신은 update)" % target}
    got = dt.locate_skill(name)
    if not explicit and got["installed"] and got["how"] != "플러그인":
        return {"name": name, "state": "skipped", "before": got["version"], "after": got["version"],
                "note": "같은 이름의 스킬 폴더 보유 — %s (다른 스킬이면 --dest 로 위치 지정)" % got["dir"]}
    tmp = Path(tempfile.mkdtemp(prefix="pjt-skill-"))
    try:
        new = tmp / "new"
        try:
            count = fetch_folder(src["repo"], src["branch"], src["path"], new, license=bool(src.get("license")))
        except Exception as e:
            return {"name": name, "state": "failed", "before": "", "after": "", "note": "원본 받기 실패 — %s" % (str(e) or e.__class__.__name__)[:160]}
        if not count or not (new / "SKILL.md").is_file():
            return {"name": name, "state": "failed", "before": "", "after": "", "note": "원본 리포에 %s 폴더 부재" % src["path"]}
        try:
            write_mark(new, src)
            Path(dest).mkdir(parents=True, exist_ok=True)
            shutil.move(str(new), str(target))
        except OSError as e:
            return {"name": name, "state": "failed", "before": "", "after": "", "note": "폴더 만들기 실패 — %s" % str(e)[:160]}
        return {"name": name, "state": "installed", "before": "", "after": dt.skill_version(target / "SKILL.md", ""),
                "note": "원본 %s 의 %s · 파일 %d개 · 위치 %s" % (src["repo"], src["path"], count, target)}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ------------------------------------------------------------------ 실행

def online(timeout=8):
    """깃허브에 닿는가 — 닿지 않으면 명령마다 시간 초과를 기다리지 않고 바로 실패로 적는다(프록시 설정은 urllib 이 따른다)."""
    req = urllib.request.Request("https://github.com/", method="HEAD", headers={"User-Agent": "skills-update/1.0"})
    try:
        urllib.request.urlopen(req, timeout=timeout).close()
        return True
    except urllib.error.HTTPError:
        return True
    except (OSError, ValueError):
        return False


def do_update(only=None):
    todo = [n for n in names() if not only or n in only]
    cli, markets, results, start = claude_cmd(), {}, [], time.time()
    net = online()
    for n in todo:
        src = SOURCES.get(n)
        if src and src.get("optional") and not only:             # 선택 설치 스킬 — 스킬 폴더로 설치돼 있을 때만 다룬다
            got = dt.locate_skill(n)
            if not got["installed"] or got["how"] == "플러그인":
                continue
        if not src:
            results.append({"name": n, "state": "skipped", "before": "", "after": "", "note": "받아 오는 곳 미등록 — scripts/skills_update.py 의 SOURCES 에 추가"})
        elif not net:
            results.append({"name": n, "state": "failed", "before": "", "after": "", "note": "깃허브 연결 실패 — 인터넷 연결 확인 뒤 재시도"})
        elif time.time() - start > BUDGET:
            results.append({"name": n, "state": "failed", "before": "", "after": "", "note": "전체 한도(%d초) 초과 — 다음 실행으로 미룸" % BUDGET})
        elif src["kind"] == "plugin":
            results.append(update_plugin(n, src, cli, markets))
        else:
            results.append(update_folder(n, src))
        r = results[-1]
        log("%s %s %s → %s %s" % (r["name"], r["state"], r["before"] or "-", r["after"] or "-", r["note"]))
    return results


def tally(results):
    c = {k: sum(1 for r in results if r["state"] == k) for k in LABEL}
    return " · ".join("%s %d" % (LABEL[k], c[k]) for k in ("installed", "updated", "outdated", "current", "failed", "missing", "skipped") if c[k] or k in ("updated", "current"))


def show(results, title):
    print(title)
    for r in results:
        mark = r["before"] if r["after"] in ("", r["before"]) else "%s → %s" % (r["before"] or "-", r["after"])
        print("  %-26s %-6s %s%s" % (r["name"], LABEL[r["state"]], mark, (" — " + r["note"]) if r["note"] else ""))
    print("  결과: " + tally(results))


def spawn_background(force=False):
    """확인을 따로 떨어진 프로세스로 띄우고 바로 돌아온다 — 세션 시작을 붙잡지 않는다. 오늘 이미 했으면 띄우지 않는다."""
    if not force and load_state().get("date") == datetime.date.today().isoformat():
        return False
    cmd = [sys.executable, str(Path(__file__).resolve()), "daily", "--quiet"] + (["--force"] if force else [])
    kw = {"stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    if envtools.WIN:
        kw["creationflags"] = 0x08000000 | 0x00000200            # CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP
    else:
        kw["start_new_session"] = True
    try:
        subprocess.Popen(cmd, **kw)
        return True
    except OSError as e:
        log("background 시작 실패 — %s" % e)
        return False


def daily(force=False, quiet=False):
    """하루 1회 갱신. 돌려주는 값 = 이번에 실제로 돌았으면 결과 목록, 건너뛰었으면 None."""
    if os.environ.get("PJT_SKILLS_UPDATE", "").strip().lower() in ("off", "0", "no", "false"):
        if not quiet:
            print("[외부 스킬] 자동 확인 꺼짐(PJT_SKILLS_UPDATE) — 직접 하려면 python scripts/skills_update.py update")
        return None
    st = load_state()
    today = datetime.date.today().isoformat()
    if not force:
        if st.get("date") == today:
            if not quiet:
                print("[외부 스킬] 오늘 확인 완료(%s) — %s" % (st.get("at", today), st.get("summary", "")))
            return None
        if time.time() - float(st.get("tried") or 0) < RETRY_AFTER:
            if not quiet:
                print("[외부 스킬] 직전 확인(%s)에 실패 항목 — 1시간 뒤 재시도 · 지금 하려면 python scripts/skills_update.py update" % st.get("at", "-"))
            return None
    d = state_dir()
    d.mkdir(parents=True, exist_ok=True)
    lock = d / LOCK_FILE
    try:
        if lock.exists() and time.time() - lock.stat().st_mtime > LOCK_STALE:
            lock.unlink()
        fd = os.open(str(lock), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.close(fd)
    except OSError:
        if not quiet:
            print("[외부 스킬] 다른 실행이 확인 중 — 이번 확인 생략")
        return None
    try:
        if not quiet:
            print("[외부 스킬] 최신 판 확인 · 갱신 중(하루 1회 · 수십 초 소요)")
        results = do_update()
        failed = any(r["state"] == "failed" for r in results)
        data = {"at": now(), "summary": tally(results), "results": results, "tried": time.time()}
        if not failed:
            data["date"] = today
        elif st.get("date"):
            data["date"] = st["date"]
        save_state(data)
        if not quiet:
            show(results, "[외부 스킬 갱신] %s" % data["at"])
        return results
    finally:
        try:
            lock.unlink()
        except OSError:
            pass


def cmd_status(args):
    cli = claude_cmd()
    if args.refresh and cli:
        for market in sorted({s["market"] for s in SOURCES.values() if s["kind"] == "plugin"}):
            run([cli, "plugin", "marketplace", "update", market])
    rows = []
    for n in names():
        src = SOURCES.get(n) or {}
        got = dt.locate_skill(n)
        row = {"name": n, "kind": src.get("kind", ""), "installed": got["installed"], "version": got["version"], "how": got["how"],
               "catalog": "", "check": "", "source": src.get("repo", "")}
        if src.get("kind") == "plugin":
            cfg, ent = plugin_entry("%s@%s" % (src["plugin"], src["market"]))
            row["version"] = plugin_mark(ent) or got["version"]
            row["catalog"] = catalog_version(cfg or (dt.config_dirs() or [None])[0], src["market"], src["plugin"])
            if args.refresh and ent and row["catalog"]:
                row["check"] = "최신" if str(ent.get("version") or "") == row["catalog"] else "갱신 대상"
        elif src.get("kind") == "folder" and args.refresh:
            res = update_folder(n, src, apply=False)
            row["check"] = LABEL[res["state"]] + ((" — " + res["note"]) if res["note"] else "")
        rows.append(row)
    st = load_state()
    if args.json:
        print(json.dumps({"skills": rows, "last": {k: st.get(k) for k in ("date", "at", "summary")}, "claude": cli}, ensure_ascii=False, indent=2))
        return 0
    print("[외부 스킬 현황] 마지막 확인 %s%s" % (st.get("at") or "기록 0건", (" — " + st["summary"]) if st.get("summary") else ""))
    for r in rows:
        ver = r["version"] or "-"
        cat = (" · 카탈로그 " + r["catalog"]) if r["catalog"] else ""
        kind = {"plugin": "플러그인", "folder": "스킬 폴더"}.get(r["kind"], "미등록") + (" · 선택 설치" if (SOURCES.get(r["name"]) or {}).get("optional") else "")
        chk = (" · " + r["check"]) if r["check"] else ""
        print("  %-26s %-6s %s%s%s  (%s · %s)" % (r["name"], "설치" if r["installed"] else "미설치", ver, cat, chk, kind, r["source"] or "-"))
    extra = sorted(set(SOURCES) - set(names()))
    if extra:
        print("  참고: SOURCES 에만 있는 이름 — " + ", ".join(extra))
    if not cli:
        print("  주의: claude 명령 미발견 — 플러그인 갱신 불가(터미널의 PATH 확인)")
    print("  갱신: python scripts/skills_update.py update  ·  하루 1회 자동: 세션 시작 훅 · design_track.py skills")
    print("  설치(스킬 폴더 · 사용자 확인 뒤): python scripts/skills_update.py install --only 이름  ·  판 고정: 스킬 폴더에 %s 파일" % PIN_FILE)
    return 0


def cmd_update(args):
    unknown = [n for n in (args.only or []) if n not in names()]
    if unknown:
        print("[ERROR] 대상 밖 이름: %s — 대상 = %s" % (", ".join(unknown), ", ".join(names())), file=sys.stderr)
        return 2
    results = do_update(args.only)
    if not args.only:
        data = {"at": now(), "summary": tally(results), "results": results, "tried": time.time()}
        if not any(r["state"] == "failed" for r in results):
            data["date"] = datetime.date.today().isoformat()
        save_state(data)
    show(results, "[외부 스킬 갱신] %s" % now())
    return 1 if any(r["state"] == "failed" for r in results) else 0


def cmd_install(args):
    folders = [n for n in names() if (SOURCES.get(n) or {}).get("kind") == "folder"]
    bad = [n for n in args.only if n not in folders]
    if bad:
        print("[ERROR] 스킬 폴더로 들이는 대상 밖 이름: %s — 대상 = %s" % (", ".join(bad), ", ".join(folders)), file=sys.stderr)
        return 2
    dest = Path(args.dest) if args.dest else dt.ROOT / ".claude" / "skills"
    if not online():
        print("[ERROR] 깃허브 연결 실패 — 인터넷 연결 확인 뒤 재시도", file=sys.stderr)
        return 1
    results = []
    for n in args.only:
        results.append(install_folder(n, SOURCES[n], dest, explicit=bool(args.dest)))
        r = results[-1]
        log("install %s %s %s" % (r["name"], r["state"], r["note"]))
    show(results, "[외부 스킬 설치] %s — 위치 %s" % (now(), dest))
    print("  참고: 새 스킬은 다음 세션부터 목록에 표시 · 준비 점검 python scripts/seo_geo.py skills")
    return 1 if any(r["state"] == "failed" for r in results) else 0


def cmd_daily(args):
    try:
        if args.background:
            spawn_background(force=args.force)
        else:
            daily(force=args.force, quiet=args.quiet)
    except Exception as e:                                       # 훅에서 불려도 세션 · 단계 진행을 막지 않는다
        log("daily 예외 — %s" % e)
        if not args.quiet:
            print("[외부 스킬] 확인 중 오류 — %s" % e)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="외부 연동 스킬(E 디자인 6종 · G-4 SEO · GEO 7종)의 최신 판 확인 · 갱신 — 하루 1회")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("status", help="설치 판 · 카탈로그 판 · 마지막 확인 시각")
    p.add_argument("--refresh", action="store_true", help="카탈로그(마켓)를 먼저 새로 받기")
    p.add_argument("--json", action="store_true")
    p.set_defaults(fn=cmd_status)
    p = sub.add_parser("update", help="지금 최신 판으로 갱신")
    p.add_argument("--only", nargs="+", help="이 스킬만(이름)")
    p.set_defaults(fn=cmd_update)
    p = sub.add_parser("daily", help="오늘 아직 안 했으면 갱신(하루 1회)")
    p.add_argument("--force", action="store_true", help="오늘 이미 했어도 다시")
    p.add_argument("--quiet", action="store_true", help="출력 없이")
    p.add_argument("--background", action="store_true", help="따로 떨어진 프로세스로 띄우고 바로 돌아오기(세션 시작 훅용)")
    p.set_defaults(fn=cmd_daily)
    p = sub.add_parser("install", help="스킬 폴더로 들이는 스킬을 새로 설치(이름 지정 필수 · 사용자 확인 뒤)")
    p.add_argument("--only", nargs="+", required=True, help="설치할 스킬 이름")
    p.add_argument("--dest", help="설치할 스킬 폴더 (기본: 이 하네스의 .claude/skills)")
    p.set_defaults(fn=cmd_install)
    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
