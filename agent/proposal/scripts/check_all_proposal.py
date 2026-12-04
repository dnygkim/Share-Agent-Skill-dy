#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check_all_proposal.py — (제안 트랙 · 분기 = check_all.py) 제안 산출물 HTML 일괄 점검. S4 · S6 · S7 에서 따로 돌리던 점검을 한 번에 실행한다.

사용법:
  python scripts/check_all.py <파일.html> [옵션]
  python scripts/check_all.py --latest [옵션]        # output/ 에서 가장 최근에 바뀐 HTML

옵션:
  --prev <직전본.html | auto>   변경분 대조(diff_deck.pl). auto = 같은 output 폴더 old/ 의 같은 문서 최신본
  --ws <_workspace/프로젝트>    04_content.md 문체 점검 추가 · --round 와 함께면 변경분을 r{n}/06_changes.md · .json 으로 저장
  --round <n>                   차수(n차 추출)
  --release                     제출 · 공유 직전 점검(check_slides.py --release)
  --client "고객사,서비스"      --release 때 이번 고객 이름
  --names "고객사,주관사"       조사 점검 대상 이름(check_style.pl --names)
  --verbose                     [주의] 줄까지 전부 출력

점검:
  [1] 파일명 · 수정 이력   전역 규칙 (모든 HTML)
  [2] 문체                 perl scripts/check_style.pl   (덱 · --ws 가 있으면 04_content.md 도)
  [3] 장표                 python scripts/check_slides.py (덱)
  [4] 변경분               perl scripts/diff_deck.pl      (--prev 가 있을 때)

종료코드: [1] 경고 · [2] 위반 · [3] 보완필요가 하나라도 있으면 1, 없으면 0. [주의]는 개수만 세고 영향 없음.
의존성: Python 3 표준 라이브러리 + perl 5(Windows 는 Git 에 든 perl 을 자동으로 찾는다).
"""
import argparse, datetime, os, pathlib, re, shutil, subprocess, sys


# ── 공통 ────────────────────────────────────────────────
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
SKIP_DIRS = {"old", "research", "refs", "render", "toc", "submit", "evidence", "assets"}
ENV = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")


def run(argv, cwd=ROOT):
    """자식 스크립트 실행 → (종료코드, 출력). 실행 파일이 없으면 (None, 사유)."""
    try:
        p = subprocess.run(argv, cwd=str(cwd), env=ENV, capture_output=True)
    except OSError as e:
        return None, str(e)
    out = (p.stdout + p.stderr).decode("utf-8", errors="replace")
    return p.returncode, out


def latest_html():
    """output/ 에서 가장 최근에 바뀐 HTML (보관 · 수집 · 증적 폴더 제외)."""
    best = None
    for f in (ROOT / "output").rglob("*.html"):
        if SKIP_DIRS & set(f.relative_to(ROOT).parts):
            continue
        if best is None or f.stat().st_mtime > best.stat().st_mtime:
            best = f
    return best


def check_name_revision(path):
    """전역 규칙: 파일명 끝맺음 · <head> revision 메타 · 수정 이력 맨 위 줄. 경고 목록을 돌려준다."""
    warn = []
    stem = path.stem
    m = re.match(r"^(.+)-v(\d+)\.(\d+)-(\d{8})$", stem)
    if not m:
        warn.append("파일명: 「…-v0.1-YYYYMMDD」 끝맺음 아님")
    if re.search(r"\s", stem):
        warn.append("파일명: 공백 포함")
    if re.search(r"(최종|수정본|진짜|final|copy|복사본)", stem, re.I):
        warn.append("파일명: 「최종 · 수정본」류 접미사")
    head = path.read_text(encoding="utf-8", errors="replace")[:200000]
    saved = datetime.date.fromtimestamp(path.stat().st_mtime).strftime("%Y%m%d")
    rev = re.search(r"<meta\s+name=[\"']revision[\"']\s+content=[\"'](\d{8})[\"']", head, re.I)
    if not rev:
        warn.append("수정 이력: <meta name=\"revision\"> 없음")
    elif rev.group(1) != saved:
        warn.append(f"수정 이력: revision {rev.group(1)} ≠ 파일 저장일 {saved}")
    block = re.search(r"═══\s*수정 이력[^═\n]*═══(.*?)-->", head, re.S)
    if not block:
        warn.append("수정 이력: <head> 「═══ 수정 이력 ═══」 주석 블록 없음")
    else:
        first = re.search(r"\[(\d{8})\]", block.group(1))
        if not first:
            warn.append("수정 이력: 블록에 [YYYYMMDD] 줄 없음")
        elif rev and first.group(1) != rev.group(1):
            warn.append(f"수정 이력: 맨 위 줄 {first.group(1)} ≠ revision {rev.group(1)}")
    return warn


def px(p):
    """perl 에 넘길 경로 — 하네스 폴더 안이면 상대 경로, 항상 슬래시(Git perl 이 드라이브 문자 역슬래시 경로를 못 읽음)."""
    p = pathlib.Path(p)
    try:
        return p.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return p.resolve().as_posix()


def find_perl():
    p = shutil.which("perl")
    if p:
        return p
    git = shutil.which("git")
    if git:  # Git for Windows: <Git>/cmd/git.exe → <Git>/usr/bin/perl.exe
        cand = pathlib.Path(git).resolve().parent.parent / "usr" / "bin" / "perl.exe"
        if cand.exists():
            return str(cand)
    return None


def is_deck(path):
    text = path.read_text(encoding="utf-8", errors="replace")
    return len(re.findall(r"<section\b[^>]*class=[\"'][^\"']*\bslide\b", text)) >= 3


def auto_prev(path):
    """같은 output 폴더 old/ 에서 같은 문서(업무명-문서명)의 최신본."""
    head = re.sub(r"-v\d+\.\d+-\d{8}$", "", path.stem)
    old = path.parent / "old"
    if not old.is_dir():
        return None
    cands = []
    for f in old.glob("*.html"):
        m = re.match(r"^(.+)-v(\d+)\.(\d+)-(\d{8})$", f.stem)
        if m and m.group(1) == head and f.stat().st_mtime < path.stat().st_mtime:
            cands.append(((int(m.group(2)), int(m.group(3)), m.group(4), f.stat().st_mtime), f))
    return max(cands)[1] if cands else None


def style_summary(out):
    v = re.search(r"\[위반\]\s*(\d+)건", out)
    c = re.search(r"\[주의\]\s*(\d+)건", out)
    return (int(v.group(1)) if v else None, int(c.group(1)) if c else 0)


def section(lines, start):
    """출력에서 start 로 시작하는 줄부터 다음 빈 줄까지."""
    got, on = [], False
    for ln in lines:
        if ln.startswith(start):
            on = True
        elif on and not ln.strip():
            break
        if on:
            got.append(ln)
    return got


def main():
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("file", nargs="?")
    ap.add_argument("--latest", action="store_true")
    ap.add_argument("--prev")
    ap.add_argument("--ws")
    ap.add_argument("--round", type=int)
    ap.add_argument("--release", action="store_true")
    ap.add_argument("--client")
    ap.add_argument("--names")
    ap.add_argument("--verbose", action="store_true")
    ap.add_argument("-h", "--help", action="store_true")
    a = ap.parse_args()
    if a.help or (not a.file and not a.latest):
        print(__doc__.strip())
        return 0 if a.help else 2

    path = pathlib.Path(a.file) if a.file else latest_html()
    if path is None:
        print("output/ 에 HTML 없음")
        return 2
    if not path.is_absolute():
        path = (pathlib.Path.cwd() / path) if (pathlib.Path.cwd() / path).exists() else (ROOT / path)
    if not path.exists():
        print(f"파일 없음: {path}")
        return 2

    perl = find_perl()
    deck = is_deck(path)
    rows, fail = [], False
    print(f"== 일괄 점검: {path.name} ==")
    print(f"   종류: {'덱(장표)' if deck else '문서형'}" + (" · 제출 직전 점검(--release)" if a.release else ""))

    # [1] 파일명 · 수정 이력
    warn = check_name_revision(path)
    rows.append(("[1] 파일명 · 수정 이력", "통과" if not warn else f"경고 {len(warn)}건"))
    fail |= bool(warn)
    for w in warn:
        print("  [경고] " + w)

    # [2] 문체
    targets = [path] if deck else []
    ws = None
    if a.ws:
        ws = pathlib.Path(a.ws)
        if not ws.is_absolute():
            ws = ROOT / ws
        if (ws / "04_content.md").exists():
            targets.append(ws / "04_content.md")
    if not targets:
        rows.append(("[2] 문체(check_style)", "대상 아님(덱 · 04_content.md 없음)"))
    elif not perl:
        rows.append(("[2] 문체(check_style)", "실행 불가 — perl 없음"))
        fail = True
    for t in targets if perl else []:
        argv = [perl, "scripts/check_style.pl", px(t)] + (["--names", a.names] if a.names else [])
        code, out = run(argv)
        viol, caut = style_summary(out)
        if viol is None:
            rows.append((f"[2] 문체 · {'덱' if t is path else t.name}", "실행 오류"))
            fail = True
            print(out.strip()[-800:])
            continue
        rows.append((f"[2] 문체 · {'덱' if t is path else t.name}", f"위반 {viol}건 · 주의 {caut}건"))
        fail |= viol > 0
        lines = out.splitlines()
        if viol:
            print("\n".join(section(lines, "[위반]")))
        if a.verbose and caut:
            print("\n".join(section(lines, "[주의]")))

    # [3] 장표
    if deck:
        argv = [sys.executable, str(HERE / "check_slides.py"), str(path)]
        if a.release:
            argv.append("--release")
        if a.client:
            argv += ["--client", a.client]
        code, out = run(argv)
        res = re.search(r"== 결과:\s*(.+?)\s*==", out)
        rows.append(("[3] 장표(check_slides)", res.group(1) if res else "실행 오류"))
        fail |= code != 0
        for ln in out.splitlines():
            if ln.startswith("  [") and (a.verbose or code != 0 or "[주의" in ln):
                print(ln[:400])
    else:
        rows.append(("[3] 장표(check_slides)", "대상 아님(덱 아님)"))

    # [4] 변경분
    prev = None
    if a.prev:
        prev = auto_prev(path) if a.prev == "auto" else pathlib.Path(a.prev)
        if prev is not None and not prev.is_absolute():
            prev = (pathlib.Path.cwd() / prev) if (pathlib.Path.cwd() / prev).exists() else (ROOT / prev)
    if not a.prev:
        rows.append(("[4] 변경분(diff_deck)", "생략(--prev 없음)"))
    elif prev is None or not prev.exists():
        rows.append(("[4] 변경분(diff_deck)", "직전본 못 찾음"))
    elif not perl:
        rows.append(("[4] 변경분(diff_deck)", "실행 불가 — perl 없음"))
        fail = True
    elif not deck:
        rows.append(("[4] 변경분(diff_deck)", "대상 아님(덱 아님)"))
    else:
        argv = [perl, "scripts/diff_deck.pl", px(prev), px(path)]
        saved = ""
        if ws and a.round:
            rdir = ws / f"r{a.round}"
            rdir.mkdir(parents=True, exist_ok=True)
            argv += ["--md", px(rdir / "06_changes.md"), "--json", px(rdir / "06_changes.json")]
            saved = f" → {rdir.relative_to(ROOT).as_posix()}/06_changes.md · .json"
        code, out = run(argv)
        if saved:
            md = (ws / f"r{a.round}" / "06_changes.md")
            out = md.read_text(encoding="utf-8", errors="replace") if md.exists() else out
        kinds = re.search(r"^- 유형별:\s*(.+)$", out, re.M)
        total = re.search(r"^- 변경 장표\s*(.+)$", out, re.M)
        rows.append(("[4] 변경분(diff_deck)", (("변경 장표 " + total.group(1)) if total else "실행 오류") + saved))
        fail |= code != 0
        print(f"  직전본: {prev.parent.name}/{prev.name}")
        if kinds:
            print("  유형별: " + kinds.group(1))

    print()
    for k, v in rows:
        print(f"{k:<28} {v}")
    print("결과: " + ("보완 필요" if fail else "통과"))
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
