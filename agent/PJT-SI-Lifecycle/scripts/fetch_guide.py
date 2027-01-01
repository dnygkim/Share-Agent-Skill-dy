#!/usr/bin/env python3
"""
작성 규칙(guides/) 읽기 — 기능 단위 모드(PRD · SB · 통합 · 부분 수정)가 쓰는 규칙을 모드별로 묶어 출력한다.

규칙 정본은 리포의 guides/ 폴더 한 곳이다. 네트워크 · 계정 설정 없이 동작하고,
출력은 stdout 으로만 내보낸다(파일을 쓰지 않는다). Claude 는 이 출력을 읽어 작업에 쓴다.

사용 예 (하네스 폴더 기준 · macOS · Linux 는 python3):
  python scripts/fetch_guide.py --mode prd --author "김기획"
  python scripts/fetch_guide.py --mode sb-pc --author "김기획" --feature-id A-02 --action create
  python scripts/fetch_guide.py --mode all --author "김기획" --format json

--author 는 작성자 확인용이다(작업 시작 때 확인한 작성자명 · 미확인 상태의 진행 방지).
--feature-id · --action · --project-path · --offline 은 이전 판 호출과의 호환용으로 받기만 한다.
Python 3.9 호환 · 표준 라이브러리만 사용.
"""
import argparse
import json
import sys
from pathlib import Path

GUIDE_DIR = Path(__file__).resolve().parent.parent / "guides"

# 모드 → 읽는 규칙 파일
GUIDES = {
    "prd": ["prd-structure.md", "flowchart-rules.md", "features-list.md"],
    "sb": ["sb-writing.md", "frd-writing.md", "features-list.md"],
    "sb-mobile": ["sb-writing.md", "frd-writing.md", "features-list.md"],
    "sb-pc": ["sb-writing.md", "frd-writing.md", "features-list.md"],
    "feature-list": ["features-list.md"],
    "feature-asset": ["features-list.md"],
    "all": ["prd-structure.md", "flowchart-rules.md", "sb-writing.md",
            "features-list.md"],
}


def load_guides(mode):
    """guides/ 에서 그 모드의 규칙 파일을 읽는다. 하나도 없으면 종료."""
    out = {}
    for name in GUIDES.get(mode, GUIDES["all"]):
        p = GUIDE_DIR / name
        out[name] = p.read_text(encoding="utf-8") if p.exists() else None
    if not any(out.values()):
        sys.exit(
            f"[ERROR] 작성 규칙 파일 부재: {GUIDE_DIR}\n"
            "  리포의 guides/ 폴더 확인 필요"
        )
    return {"guides": out}


def main():
    for stream in (sys.stdout, sys.stderr):                  # Windows 콘솔(cp949)에서도 규칙의 한글 · 기호가 깨지지 않게 UTF-8 로 맞춘다
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description="작성 규칙(guides/) 읽기")
    ap.add_argument("--mode", required=True,
                    choices=["prd", "sb", "sb-mobile", "sb-pc", "all",
                             "feature-list", "feature-asset"],
                    help="필요한 규칙 묶음. sb=sb-mobile 별칭")
    ap.add_argument("--author", required=True,
                    help="작성자명 (작업 시작 때 확인한 값 · 미확인 상태의 진행 방지)")
    ap.add_argument("--feature-id", default="",
                    help="기능 ID (예: A-02) — 이전 판 호환용 · 출력 무관")
    ap.add_argument("--action", default="",
                    choices=["", "create", "edit", "view"],
                    help="작업 종류 — 이전 판 호환용 · 출력 무관")
    ap.add_argument("--project-path", default="",
                    help="작업 폴더 상대 경로 — 이전 판 호환용 · 출력 무관")
    ap.add_argument("--format", default="text",
                    choices=["text", "json"],
                    help="출력 형식 (기본: text)")
    ap.add_argument("--offline", action="store_true",
                    help="이전 판 호환용 · 출력 무관(항상 guides/ 사용)")
    args = ap.parse_args()

    payload = load_guides(args.mode)
    print(f"[INFO] 작성 규칙: {GUIDE_DIR}", file=sys.stderr)

    if args.format == "json":
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return

    # text 형식: 규칙 파일마다 구분선과 함께 출력
    for fname, content in payload["guides"].items():
        print("=" * 80)
        print(f"=== {fname}")
        print("=" * 80)
        print("[NOT FOUND]" if content is None else content)
        print()


if __name__ == "__main__":
    main()
