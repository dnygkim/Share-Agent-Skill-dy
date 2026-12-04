#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check_all.py — 영업 대응 · 사업제안 통합 하네스 일괄 점검 분기(2026-12-03 sales-quotes 통합).

트랙을 가려 해당 트랙 스크립트로 인자를 그대로 넘긴다.
  제안 트랙 → scripts/check_all_proposal.py  (파일명 · 수정 이력 · 문체 · 장표 · 변경분)
  견적 트랙 → scripts/check_all_estimate.py  (파일명 · 수정 이력 · 발명 클래스 · 샘플 유출 · 스타일 주입 · 옛 수치 · 검산 · STATE.md)

사용법:
  python scripts/check_all.py <파일.html> [--track proposal|estimate] [각 트랙 옵션]
  python scripts/check_all.py --latest [--track …] [각 트랙 옵션]

자동 판별 순서(--track 이 없을 때):
  1) 트랙 전용 옵션 — 제안: --prev --round --release --client --names / 견적: --allow --calc --old
  2) 대상 HTML — 슬라이드 덱(.slide 섹션 · data-code)이면 제안, 파일명에 공수 · 견적 · IA · PRD · RRD 가 있으면 견적
  3) --ws 폴더 — 01_rfp · 02_concept · 03_structure · 04_content 가 있으면 제안, STATE.md · 02_spec.json · 01_analysis.md 가 있으면 견적
  4) 출력 폴더 이름 — 「[제안]」 이 있으면 제안, 「output-YYMMDD_」 형식이면 견적
  5) 그래도 모르면 제안(문서 점검만 하는 쪽) + 판별 근거 한 줄 출력
종료코드 = 하위 스크립트 종료코드.
"""
import os, pathlib, re, subprocess, sys

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
SKIP_DIRS = {"old", "research", "refs", "render", "toc", "submit", "evidence", "assets"}
P_OPTS = {"--prev", "--round", "--release", "--client", "--names"}
E_OPTS = {"--allow", "--calc", "--old"}
E_NAME = re.compile(r"(공수|견적|IA|PRD|RRD|정보구조)", re.I)
P_WS = ("01_rfp.md", "02_concept.md", "03_structure.md", "04_content.md")
E_WS = ("STATE.md", "02_spec.json", "01_analysis.md", "02a_units.md")


def latest_html():
    best = None
    for f in (ROOT / "output").rglob("*.html"):
        if SKIP_DIRS & set(f.relative_to(ROOT).parts):
            continue
        if best is None or f.stat().st_mtime > best.stat().st_mtime:
            best = f
    return best


def opt_value(argv, name):
    for i, a in enumerate(argv):
        if a == name and i + 1 < len(argv):
            return argv[i + 1]
        if a.startswith(name + "="):
            return a.split("=", 1)[1]
    return None


def is_deck(path):
    try:
        head = path.read_text(encoding="utf-8", errors="replace")[:400000]
    except OSError:
        return False
    return bool(re.search(r'<section[^>]*class="[^"]*\bslide\b', head) or re.search(r'data-code="[A-Z]{1,2}\d', head))


def decide(argv):
    keys = {a.split("=", 1)[0] for a in argv if a.startswith("--")}
    if keys & P_OPTS and not keys & E_OPTS:
        return "proposal", "제안 전용 옵션(" + " · ".join(sorted(keys & P_OPTS)) + ")"
    if keys & E_OPTS and not keys & P_OPTS:
        return "estimate", "견적 전용 옵션(" + " · ".join(sorted(keys & E_OPTS)) + ")"
    files = [a for a in argv if not a.startswith("--") and a.lower().endswith(".html")]
    target = pathlib.Path(files[0]) if files else (latest_html() if "--latest" in keys else None)
    if target is not None and not target.is_absolute() and not target.exists():
        target = ROOT / target
    if target is not None and target.exists():
        if is_deck(target):
            return "proposal", "슬라이드 덱"
        if E_NAME.search(target.stem):
            return "estimate", "파일명(공수 · 견적 · IA · PRD)"
    ws = opt_value(argv, "--ws")
    if ws:
        w = pathlib.Path(ws)
        w = w if w.is_absolute() or w.exists() else ROOT / w
        if any((w / n).exists() for n in P_WS):
            return "proposal", "작업 폴더(제안 단계 파일)"
        if any((w / n).exists() for n in E_WS):
            return "estimate", "작업 폴더(STATE.md · 02_spec)"
    if target is not None:
        parts = " ".join(target.parts)
        if "[제안]" in parts:
            return "proposal", "출력 폴더 「[제안]」"
        if re.search(r"output-\d{6}_", parts):
            return "estimate", "출력 폴더 「output-YYMMDD_」"
    return "proposal", "판별 근거 없음 → 기본값"


def main():
    argv = sys.argv[1:]
    track = opt_value(argv, "--track")
    if track:
        drop, out = False, []
        for a in argv:
            if drop:
                drop = False
                continue
            if a == "--track":
                drop = True
                continue
            if a.startswith("--track="):
                continue
            out.append(a)
        argv, why = out, "--track 지정"
    else:
        track, why = decide(argv)
    if track not in ("proposal", "estimate"):
        print(f"--track 값은 proposal 또는 estimate: {track}", file=sys.stderr)
        return 2
    script = HERE / f"check_all_{track}.py"
    label = "제안 트랙" if track == "proposal" else "견적 트랙"
    print(f"[트랙] {label} — {why} → scripts/{script.name}")
    sys.stdout.flush()
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
    return subprocess.call([sys.executable, str(script), *argv], cwd=str(ROOT), env=env)


if __name__ == "__main__":
    sys.exit(main())
