#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check_all_estimate.py — (견적 트랙 · 분기 = check_all.py) IA · 공수산정 · 기초 PRD 산출물 HTML 일괄 점검. Phase 4(렌더) 뒤 · Phase 5(qa) · 업데이트 프로토콜 5단계에서 한 번에 실행한다.

사용법:
  python scripts/check_all.py <파일.html> [옵션]
  python scripts/check_all.py --latest [옵션]        # output/ 에서 가장 최근에 바뀐 HTML

옵션:
  --allow "고객명,서비스명"     이번 프로젝트의 실제 고객명(check_leak.py --allow)
  --ws <_workspace/slug>        STATE.md 미답 질문 수 보고 · --calc 의 02_spec.json 위치
  --calc                        6표 산정 검산: build_report.py → 03_calc.html [WARN] 0 + check_consistency.py (--ws 필요)
  --old "47.0,6개월"            수정 전 총량 · 개월수 문자열 — 본문에 남아 있으면 실패(정합 규칙 h)
  --verbose                     자식 스크립트 출력 전부

점검:
  [1] 파일명 · 수정 이력   전역 규칙
  [2] 발명 클래스          python scripts/check_classes.py
  [3] 샘플 유출            python scripts/check_leak.py [--allow]
  [4] 스타일 주입          CSS 마커 미치환 · 정의 없는 CSS 변수 · 중괄호 균형 · 물결표(~) 범위 표기
  [5] 옛 수치 잔존         --old 가 있을 때
  [6] 검산                 --calc 가 있을 때 (03_calc.html 은 내부 검산용 · 배포 금지)
  [7] STATE.md             --ws 가 있을 때 OPEN 질문 수(정보)

종료코드: [1]~[6] 중 하나라도 실패 · 경고면 1, 없으면 0. qa 의 의미 판단 항목(공수 타당성 · 요건 커버리지 등)은 대상 아님.
의존성: Python 3 표준 라이브러리.
"""
import argparse, datetime, os, pathlib, re, subprocess, sys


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


def style_checks(html):
    """[4] 스타일 주입 상태. 문제 목록을 돌려준다."""
    bad = []
    left = re.findall(r"/\*__[A-Z_]+__\*/", html)
    if left:
        bad.append("CSS 마커 미치환 " + " · ".join(sorted(set(left))) + " — inline_css.py 미실행")
    css = "\n".join(re.findall(r"<style\b[^>]*>(.*?)</style>", html, re.S | re.I))
    css_nc = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    if css_nc.count("{") != css_nc.count("}"):
        bad.append(f"CSS 중괄호 불균형 — 여는 {css_nc.count('{')} · 닫는 {css_nc.count('}')}")
    body = re.sub(r"<(style|script)\b.*?</\1>", " ", html, flags=re.S | re.I)
    # 기본값이 있는 var(--x, 0) 은 정의가 없어도 정상 → 기본값 없이 쓴 변수만 본다
    used = set(re.findall(r"var\(\s*(--[A-Za-z0-9_-]+)\s*\)", css_nc + body))
    defined = set(re.findall(r"(--[A-Za-z0-9_-]+)\s*:", css_nc + body)) | set(re.findall(r"setProperty\(\s*[\"'](--[A-Za-z0-9_-]+)", html))
    undef = sorted(used - defined)
    if undef:
        bad.append("정의 없는 CSS 변수 " + str(len(undef)) + "개: " + " · ".join(undef[:8]))
    text = re.sub(r"<[^>]+>", " ", re.sub(r"<!--.*?-->", " ", body, flags=re.S))
    tilde = re.findall(r"\d\s*~\s*\d", text)
    if tilde:
        bad.append(f"물결표(~) 범위 표기 {len(tilde)}곳")
    return bad, text


def main():
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("file", nargs="?")
    ap.add_argument("--latest", action="store_true")
    ap.add_argument("--allow")
    ap.add_argument("--ws")
    ap.add_argument("--calc", action="store_true")
    ap.add_argument("--old")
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
    ws = None
    if a.ws:
        ws = pathlib.Path(a.ws)
        if not ws.is_absolute():
            ws = ROOT / ws

    html = path.read_text(encoding="utf-8", errors="replace")
    rows, fail = [], False
    print(f"== 일괄 점검: {path.name} ==")

    def child(label, argv, ok_note="통과"):
        nonlocal fail
        code, out = run(argv)
        ok = code == 0
        last = [ln for ln in out.strip().splitlines() if ln.strip()]
        rows.append((label, ok_note if ok else ("실패 — " + (last[-1].strip()[:90] if last else "출력 없음"))))
        fail |= not ok
        if a.verbose or not ok:
            print("\n".join("    " + ln[:200] for ln in out.strip().splitlines()[-(25 if a.verbose else 6):]))
        return out

    # [1]
    warn = check_name_revision(path)
    rows.append(("[1] 파일명 · 수정 이력", "통과" if not warn else f"경고 {len(warn)}건"))
    fail |= bool(warn)
    for w in warn:
        print("  [경고] " + w)

    # [2] [3]
    child("[2] 발명 클래스", [sys.executable, str(HERE / "check_classes.py"), str(path)])
    child("[3] 샘플 유출", [sys.executable, str(HERE / "check_leak.py"), str(path)] + (["--allow", a.allow] if a.allow else []))

    # [4]
    bad, text = style_checks(html)
    rows.append(("[4] 스타일 주입", "통과" if not bad else f"경고 {len(bad)}건"))
    fail |= bool(bad)
    for b in bad:
        print("  [경고] " + b)

    # [5]
    if a.old:
        left = [(t, text.count(t)) for t in [x.strip() for x in a.old.split(",")] if t and text.count(t)]
        rows.append(("[5] 옛 수치 잔존", "0건" if not left else "잔존 " + " · ".join(f"「{t}」 {n}곳" for t, n in left)))
        fail |= bool(left)
    else:
        rows.append(("[5] 옛 수치 잔존", "생략(--old 없음)"))

    # [6]
    if not a.calc:
        rows.append(("[6] 검산(build_report)", "생략(--calc 없음)"))
    elif ws is None or not (ws / "02_spec.json").exists():
        rows.append(("[6] 검산(build_report)", "실행 불가 — --ws 의 02_spec.json 없음"))
        fail = True
    else:
        calc = ws / "03_calc.html"
        code, out = run([sys.executable, str(HERE / "build_report.py"), str(ws / "02_spec.json"), "-o", str(calc)])
        warns = [ln for ln in out.splitlines() if "[WARN]" in ln]
        if code != 0 or not calc.exists():
            rows.append(("[6] 검산(build_report)", "실행 오류"))
            fail = True
            print("\n".join("    " + ln for ln in out.strip().splitlines()[-12:]))
        else:
            rows.append(("[6] 검산(build_report)", "[WARN] 0건" if not warns else f"[WARN] {len(warns)}건"))
            fail |= bool(warns)
            for w in warns[:12]:
                print("    " + w.strip()[:300])
            child("[6] 검산(check_consistency)", [sys.executable, str(HERE / "check_consistency.py"), str(calc)])

    # [7]
    if ws is not None and (ws / "STATE.md").exists():
        st = (ws / "STATE.md").read_text(encoding="utf-8", errors="replace")
        n_open = len(re.findall(r"^\|\s*Q-\d+\s*\|\s*OPEN\s*\|", st, re.M))
        n_ans = len(re.findall(r"^\|\s*Q-\d+\s*\|\s*ANSWERED\s*\|", st, re.M))
        n_tag = text.count("[확인 필요]")
        rows.append(("[7] STATE.md", f"OPEN {n_open}건 · ANSWERED(미반영) {n_ans}건 · 본문 [확인 필요] {n_tag}곳"))
    else:
        rows.append(("[7] STATE.md", "생략(--ws 없음 또는 STATE.md 없음)"))

    print()
    for k, v in rows:
        print(f"{k:<28} {v}")
    print("결과: " + ("보완 필요" if fail else "통과") + " — 의미 판단 항목은 agents/estimate-qa.md 기준으로 별도 검수")
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
