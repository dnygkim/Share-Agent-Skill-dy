#!/usr/bin/env python3
"""project_folders.py — 프로젝트 폴더 구조를 로컬 PC 또는 Git 저장소(GitLab 등)에 만든다. (준비 Step 0.5 · rules/project-kickoff.md)

구조는 templates/project-folders/*.txt 가 정본이다(한 줄 = 폴더 경로 하나 · 머리 주석 「# 이름:」 「# 설명:」 「# 출처:」).
    build   구축 프로젝트형 — 사업 단계별 폴더 + 문서 폴더마다 99. History
    basic   기본형 — Resource · Work · Business · Output · Backup
파일을 더 두면 그 파일 이름(확장자 제외)이 구조 이름이 된다. 이미 있는 폴더를 기준으로 삼으려면 --from 을 쓴다.

사용법 (리포 루트 기준 · macOS 는 python3):
    python scripts/project_folders.py list                                   # 고를 수 있는 구조
    python scripts/project_folders.py show --type build                      # 구조 전체 보기
    python scripts/project_folders.py create --type build --dest "{상위 폴더}" --name "{프로젝트 폴더 이름}" [--dry-run]
    python scripts/project_folders.py create --from "{기준 폴더}" --dest "{상위 폴더}" --name "{프로젝트 폴더 이름}"
    python scripts/project_folders.py git --type basic --dir "{저장소 폴더}" [--remote {저장소 주소}] [--branch main] [--push]

규칙
    · 이미 있는 폴더 · 파일은 건드리지 않는다. 없는 폴더만 만든다(삭제 동작 0).
    · git 은 빈 폴더를 저장하지 않는다 — git 명령은 맨 끝 폴더마다 .gitkeep 을 두고 그 파일만 커밋한다(다른 변경은 커밋에 넣지 않는다).
    · 올리기(push)는 --push 를 붙였을 때만 한다. 붙이지 않으면 커밋까지만 하고 올리는 명령을 보여 준다.
    · 저장소 주소에 토큰 · 비밀번호를 넣지 않는다(넣은 주소는 받지 않는다). 로그인은 사용자의 git 설정(자격 증명 관리자 · SSH 키)을 쓴다.
표준 라이브러리만 사용 · Python 3.9 호환 · Windows · macOS · Linux 같은 동작.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

HARNESS = Path(__file__).resolve().parent.parent
TPL_DIR = HARNESS / "templates" / "project-folders"
KEEP = ".gitkeep"
SKIP_NAMES = {"node_modules", "__pycache__"}
BAD_CHARS = re.compile(r'[<>:"|?*\x00-\x1f]')
CRED_URL = re.compile(r"://[^/@\s]+:[^/@\s]+@")


def nfc(s):
    return unicodedata.normalize("NFC", str(s))


def die(msg):
    sys.exit("[ERROR] " + msg)


def check_paths(paths, where):
    """구조의 경로를 점검해 정리한 목록을 돌려준다 — 상위 폴더도 채워 넣는다."""
    out, seen = [], set()
    for raw in paths:
        p = nfc(raw).replace("\\", "/").strip().strip("/")
        if not p:
            continue
        parts = p.split("/")
        for part in parts:
            if part in ("", ".", "..") or BAD_CHARS.search(part) or part != part.strip() or part.endswith("."):
                die("%s — 폴더 이름으로 쓸 수 없는 경로: %s" % (where, raw))
        for i in range(1, len(parts) + 1):
            q = "/".join(parts[:i])
            if q not in seen:
                seen.add(q)
                out.append(q)
    if not out:
        die("%s — 폴더가 하나도 없다" % where)
    return sorted(out)


def load_template(path):
    meta, paths = {"이름": path.stem, "설명": "", "출처": ""}, []
    for line in path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if not s:
            continue
        if s.startswith("#"):
            m = re.match(r"#\s*(이름|설명|출처)\s*:\s*(.*)$", s)
            if m:
                meta[m.group(1)] = m.group(2).strip()
            continue
        paths.append(s)
    return {"key": path.stem, "name": meta["이름"], "desc": meta["설명"], "source": meta["출처"],
            "paths": check_paths(paths, path.name)}


def load_all():
    if not TPL_DIR.is_dir():
        die("구조 양식 폴더 미발견: %s" % TPL_DIR)
    items = [load_template(f) for f in sorted(TPL_DIR.glob("*.txt"))]
    if not items:
        die("구조 양식 0개: %s" % TPL_DIR)
    return items


def from_folder(src):
    base = Path(os.path.expanduser(src))
    if not base.is_dir():
        die("기준 폴더 미발견: %s" % src)
    paths = []
    for cur, dirs, _files in os.walk(str(base)):
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d not in SKIP_NAMES)
        for d in dirs:
            paths.append(Path(cur, d).relative_to(base).as_posix())
    return {"key": "from", "name": "내 구조", "desc": "기준 폴더 %s 의 폴더만 옮긴 구조(파일 제외)" % nfc(base.name),
            "source": "", "paths": check_paths(paths, "기준 폴더")}


def pick(args):
    if getattr(args, "src", None):
        return from_folder(args.src)
    if not getattr(args, "type", None):
        die("--type(구조 이름) 또는 --from(기준 폴더) 가운데 하나가 필요하다 — 구조 이름은 list 로 확인")
    for item in load_all():
        if item["key"] == args.type:
            return item
    die("없는 구조 이름: %s — list 로 확인" % args.type)


def leaves(paths):
    s = set(paths)
    return [p for p in paths if not any(q.startswith(p + "/") for q in s)]


def tops(paths):
    return [p for p in paths if "/" not in p]


def tree_lines(paths, depth=0):
    out = []
    for p in paths:
        n = p.count("/")
        if depth and n >= depth:
            continue
        out.append("%s%s/" % ("    " * n, p.rsplit("/", 1)[-1]))
    return out


def make(target, st, keep=False, dry=False):
    """폴더를 만들고 (새로 만든 수, 이미 있던 수, 둔 .gitkeep 경로들)을 돌려준다."""
    new, old, kept = 0, 0, []
    for p in st["paths"]:
        d = target / p
        if d.is_dir():
            old += 1
        elif d.exists():
            die("같은 이름의 파일이 있어 폴더를 만들 수 없다: %s" % d)
        else:
            new += 1
            if not dry:
                d.mkdir(parents=True, exist_ok=True)
    if keep:
        for p in leaves(st["paths"]):
            d = target / p
            k = d / KEEP
            if k.exists():
                kept.append(p + "/" + KEEP)
            elif dry or not any(d.iterdir()):
                kept.append(p + "/" + KEEP)
                if not dry:
                    k.write_bytes(b"")
    return new, old, kept


def cmd_list(args):
    items = load_all()
    if args.json:
        print(json.dumps([{"key": it["key"], "name": it["name"], "desc": it["desc"], "source": it["source"],
                           "folders": len(it["paths"]), "top": tops(it["paths"])} for it in items],
                         ensure_ascii=False, indent=2))
        return
    for it in items:
        print("%s — %s · 폴더 %d개" % (it["key"], it["name"], len(it["paths"])))
        if it["desc"]:
            print("    " + it["desc"])
        print("    맨 위 폴더: " + " · ".join(tops(it["paths"])))
    print("내 구조 — 이미 있는 폴더를 기준으로: create --from \"{기준 폴더}\"")


def cmd_show(args):
    st = pick(args)
    print("%s (%s) · 폴더 %d개" % (st["name"], st["key"], len(st["paths"])))
    for line in tree_lines(st["paths"], args.depth):
        print(line)


def target_of(dest, name):
    base = Path(os.path.expanduser(dest))
    if name:
        n = nfc(name).strip()
        if not n or "/" in n or "\\" in n or n in (".", "..") or BAD_CHARS.search(n) or n.endswith("."):
            die("프로젝트 폴더 이름으로 쓸 수 없는 값: %s" % name)
        return base / n
    return base


def cmd_create(args):
    st = pick(args)
    base = Path(os.path.expanduser(args.dest))
    if not base.is_dir() and not args.dry_run:
        if not args.name:
            die("만들 위치 미발견: %s" % args.dest)
        if not base.parent.is_dir():
            die("만들 위치(상위 폴더) 미발견: %s" % args.dest)
    target = target_of(args.dest, args.name)
    if not args.dry_run:
        target.mkdir(parents=True, exist_ok=True)
    new, old, kept = make(target, st, keep=args.keep, dry=args.dry_run)
    head = "[미리보기] " if args.dry_run else ""
    print("%s프로젝트 폴더: %s" % (head, target))
    print("%s구조: %s (%s) · 폴더 %d개 — 새로 %d · 기존 %d%s" % (
        head, st["name"], st["key"], len(st["paths"]), new, old, " · .gitkeep %d" % len(kept) if args.keep else ""))
    print("맨 위 폴더: " + " · ".join(tops(st["paths"])))


def git(cwd, *argv, check=True):
    exe = shutil.which("git")
    if not exe:
        die("git 미설치 — git 을 설치한 뒤 다시 실행")
    r = subprocess.run([exe, "-c", "core.quotepath=false"] + list(argv), cwd=str(cwd), capture_output=True)
    out = (r.stdout + r.stderr).decode("utf-8", "replace").strip()
    if check and r.returncode != 0:
        die("git %s 실패\n%s" % (" ".join(argv[:2]), out))
    return r.returncode, out


def cmd_git(args):
    st = pick(args)
    if args.remote and CRED_URL.search(args.remote):
        die("저장소 주소에 토큰 · 비밀번호가 들어 있다 — 빼고 다시 실행(로그인은 git 자격 증명 관리자 · SSH 키 사용)")
    repo = Path(os.path.expanduser(args.dir))
    if not repo.exists():
        if not repo.parent.is_dir():
            die("저장소 폴더의 상위 폴더 미발견: %s" % args.dir)
        repo.mkdir()
    fresh = not (repo / ".git").exists()
    if fresh:
        git(repo, "init")
        git(repo, "symbolic-ref", "HEAD", "refs/heads/" + args.branch)
        branch = args.branch
    else:
        _rc, branch = git(repo, "rev-parse", "--abbrev-ref", "HEAD", check=False)
        if _rc != 0 or branch == "HEAD":
            _rc, ref = git(repo, "symbolic-ref", "--short", "HEAD")
            branch = ref
    new, old, kept = make(repo, st, keep=True)
    print("저장소 폴더: %s (%s · 브랜치 %s)" % (repo, "새로 만든 저장소" if fresh else "이미 있는 저장소", branch))
    print("구조: %s (%s) · 폴더 %d개 — 새로 %d · 기존 %d · .gitkeep %d" % (
        st["name"], st["key"], len(st["paths"]), new, old, len(kept)))
    for i in range(0, len(kept), 50):
        git(repo, "add", "--", *kept[i:i + 50])
    _rc, names = git(repo, "diff", "--cached", "--name-only", "--", *tops(st["paths"]), check=False)
    keep_set = set(kept)
    staged = [n for n in names.splitlines() if n in keep_set]
    if staged:
        msg = args.message or "프로젝트 폴더 구조 생성 — %s · 폴더 %d개" % (st["name"], len(st["paths"]))
        git(repo, "commit", "-m", msg, "--only", "--", *staged)
        _rc, sha = git(repo, "rev-parse", "--short", "HEAD")
        print("커밋: %s — %s (파일 %d개 · .gitkeep 만)" % (sha, msg, len(staged)))
    else:
        print("커밋: 변경 0건(저장소에 이미 있는 구조)")
    rc, url = git(repo, "remote", "get-url", "origin", check=False)
    if rc != 0:
        url = ""
    if args.remote:
        if not url:
            git(repo, "remote", "add", "origin", args.remote)
            url = args.remote
        elif url.rstrip("/") != args.remote.rstrip("/"):
            die("이 저장소의 origin 이 다른 주소다: %s — 주소를 확인한 뒤 다시 실행" % url)
    if not url:
        print("올리기: 저장소 주소 미지정 — 주소를 받으면 --remote {주소} --push 로 다시 실행")
        return
    if not args.push:
        print("올리기: 아직 올리지 않았다 — 확인 뒤 --push 를 붙여 다시 실행하거나 아래 명령 실행")
        print("    git -C \"%s\" push -u origin %s" % (repo, branch))
        return
    rc, out = git(repo, "push", "-u", "origin", branch, check=False)
    if rc != 0:
        print(out)
        die("올리기 실패 — 저장소에 이미 다른 커밋이 있으면 먼저 받아 둔 폴더(clone)를 --dir 로 지정해 다시 실행 · 권한 · 로그인은 git 설정 확인")
    print("올리기: 완료 — %s (브랜치 %s)" % (url, branch))


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="프로젝트 폴더 구조 생성 (로컬 PC · Git 저장소)")
    sub = ap.add_subparsers(dest="cmd")
    sub.required = True

    def common(p):
        p.add_argument("--type", help="구조 이름 (list 로 확인 · 예 build · basic)")
        p.add_argument("--from", dest="src", help="기준으로 삼을 폴더 — 그 폴더의 하위 폴더 구조만 옮긴다(파일 제외)")

    p = sub.add_parser("list", help="고를 수 있는 구조")
    p.add_argument("--json", action="store_true")
    p.set_defaults(fn=cmd_list)
    p = sub.add_parser("show", help="구조 전체 보기")
    common(p)
    p.add_argument("--depth", type=int, default=0, help="보일 깊이 (기본 전체)")
    p.set_defaults(fn=cmd_show)
    p = sub.add_parser("create", help="로컬 폴더에 만들기")
    common(p)
    p.add_argument("--dest", required=True, help="만들 위치(상위 폴더)")
    p.add_argument("--name", help="프로젝트 폴더 이름 (없으면 --dest 바로 아래에 만든다)")
    p.add_argument("--keep", action="store_true", help="맨 끝 빈 폴더에 .gitkeep 을 둔다 (나중에 git 에 올릴 때)")
    p.add_argument("--dry-run", action="store_true", help="만들지 않고 결과만 보기")
    p.set_defaults(fn=cmd_create)
    p = sub.add_parser("git", help="Git 저장소(GitLab 등)에 만들기 — 커밋까지 · 올리기는 --push")
    common(p)
    p.add_argument("--dir", required=True, help="저장소 폴더 (없으면 새로 만든다 · 이미 받아 둔 저장소면 그 폴더)")
    p.add_argument("--remote", help="저장소 주소 (https · ssh — 토큰 · 비밀번호를 넣지 않는다)")
    p.add_argument("--branch", default="main", help="새 저장소의 브랜치 이름 (기본 main · 이미 있는 저장소는 지금 브랜치)")
    p.add_argument("--message", help="커밋 메시지 (기본: 프로젝트 폴더 구조 생성 — {구조} · 폴더 N개)")
    p.add_argument("--push", action="store_true", help="원격 저장소에 올린다 (사용자 확인을 받은 뒤에만)")
    p.set_defaults(fn=cmd_git)
    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
