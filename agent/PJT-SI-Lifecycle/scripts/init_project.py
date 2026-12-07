#!/usr/bin/env python3
"""init_project.py — 프로젝트 작업 폴더(A ~ H 단계)와 진행 기록을 만든다.

사용법 (리포 루트 기준):
    python scripts/init_project.py --name "테스트커머스" --slug test-commerce --code TCM \
        --device both --author "김기획" [--seo target|exclude]

만드는 것 (rules/output-contract.md §7 · §8):
    output/{slug}/progress.md        templates/pipeline/progress.md 의 {{…}} 를 채운 진행 기록
    output/{slug}/A. 요구사항정의/ · B. PRD/ · C. Service Flow/ · D-1. IA/ · D-2. 화면코드/ · D-3. 화면설계/
                  E. 디자인/ · F. 퍼블리싱/ · G-1. 검수/ · G-2. 테스트케이스/ · G-3. 테스트결과/ · G-4. SEO-GEO점검/ · H-1. 산출물관리/ · H-2. 회의록/ · H-3. 정기보고/ · H-4. WBS/ · H-5. 통합관리대장/ · _workspace/
    output/{slug}/B. PRD/원고/        추적형 PRD 원고 양식 (templates/prd-trace/docs/ 의 B 단계분)

이미 있는 progress.md · 원고 파일은 덮어쓰지 않는다(작업 보호). 없는 것만 보충한다.
PRD 를 사용자 양식으로 만들기로 했으면 --no-prd-src 로 원고 양식을 깔지 않는다.
표준 라이브러리만 사용 · Python 3.9 호환.
"""
import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path


def write_text(path, text, newline="\n"):
    """UTF-8 · LF 고정 쓰기 — Path.write_text(newline=) 는 Python 3.10 부터라 쓰지 않는다(macOS 기본 Python 3.9 호환)."""
    with open(path, "w", encoding="utf-8", newline=newline) as f:
        return f.write(text)


STAGE_DIRS = ["A. 요구사항정의", "B. PRD", "C. Service Flow", "D-1. IA", "D-2. 화면코드", "D-3. 화면설계",
              "E. 디자인", "F. 퍼블리싱", "G-1. 검수", "G-2. 테스트케이스", "G-3. 테스트결과", "G-4. SEO-GEO점검", "H-1. 산출물관리", "H-2. 회의록", "H-3. 정기보고", "H-4. WBS", "H-5. 통합관리대장", "_workspace"]
DEVICES = {"pc": "PC", "mobile": "모바일 웹", "both": "PC + 모바일 웹"}
# SEO · GEO 적용 대상 — PRD(B)에 적고 설계(D) · 디자인(E) · 퍼블리싱(F)에 들어갈 때 먼저 확인하는 값 (rules/seo-geo.md §3.1)
SEO_SCOPE = {"target": "대상", "exclude": "대상 제외", "unset": "미정 (B PRD · D 설계 · E 디자인 · F 퍼블리싱 착수 때 확인)"}
# PRD 프로젝트 스펙 9절 첫 행에 까는 값 — (내용, 상태). 미정이면 양식의 자리 표시를 그대로 둔다 (build_prd.py 가 점검)
SEO_PRD = {"target": ("대상", "확정"), "exclude": ("대상 제외 — (사유)", "확정"), "unset": ("(대상 / 대상 제외 — 사유)", "미정")}
# B 단계에 까는 원고. 06_IA.md(D-1 뒤) · 01-N_화면상세_{채널}.md(D-3)는 그 단계에서 복사한다
PRD_STAGE1 = ["prd.config.json", "README.md", "01_PRD.md", "03_REQUIREMENTS.md", "05_POLICY.md",
              "02_DATA_MODEL.md", "04_PROJECT_SPEC.md", "99_HISTORY.md"]


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    ap = argparse.ArgumentParser(description="프로젝트 착수 작업 폴더 · 진행 기록 생성")
    ap.add_argument("--name", required=True, help="서비스명(프로젝트명)")
    ap.add_argument("--slug", required=True, help="영문 슬러그 (소문자 · 숫자 · 하이픈)")
    ap.add_argument("--code", required=True, help="프로젝트 코드 (파일명 첫 조각, 예 TCM)")
    ap.add_argument("--device", required=True, choices=sorted(DEVICES), help="pc | mobile | both")
    ap.add_argument("--author", required=True, help="작성자명")
    ap.add_argument("--seo", default="unset", choices=sorted(SEO_SCOPE),
                    help="SEO · GEO 적용 대상 — target(대상) | exclude(대상 제외) | unset(미정 · 기본 — PRD · 설계 · 디자인 · 퍼블리싱 착수 때 확인)")
    ap.add_argument("--date", default=None, help="시작일 YYYY-MM-DD (기본 오늘)")
    ap.add_argument("--root", default=None, help="output 폴더 (기본: 이 하네스의 output/)")
    ap.add_argument("--no-prd-src", action="store_true", help="PRD 원고 양식을 깔지 않음 (PRD 를 사용자 양식으로 만들 때)")
    args = ap.parse_args()

    if not re.match(r"^[a-z0-9]+(-[a-z0-9]+)*$", args.slug):
        sys.exit("[ERROR] --slug 는 소문자 · 숫자 · 하이픈만 (예 test-commerce): " + args.slug)
    if not re.match(r"^[A-Za-z0-9]+$", args.code):
        sys.exit("[ERROR] --code 는 영문 · 숫자만, 하이픈 · 공백 없이 (예 TCM): " + args.code)
    start = args.date or date.today().isoformat()
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", start):
        sys.exit("[ERROR] --date 는 YYYY-MM-DD: " + start)

    harness = Path(__file__).resolve().parent.parent
    template = harness / "templates" / "pipeline" / "progress.md"
    if not template.exists():
        sys.exit("[ERROR] 진행 기록 양식 없음: %s" % template)

    root = Path(args.root) if args.root else harness / "output"
    proj = root / args.slug
    made = []
    for d in STAGE_DIRS:
        p = proj / d
        if not p.exists():
            p.mkdir(parents=True)
            made.append(d)

    values = {
        "서비스명": args.name,
        "코드": args.code,
        "slug": args.slug,
        "디바이스": DEVICES[args.device],
        "작성자": args.author,
        "시작일": start,
        "SEO적용": SEO_SCOPE[args.seo] + ("" if args.seo == "unset" else " (%s 준비 단계 확인)" % start),
        "SEO적용값": SEO_PRD[args.seo][0],
        "SEO적용상태": SEO_PRD[args.seo][1],
        "SEO적용출처": "(확인한 날 · 단계)" if args.seo == "unset" else "착수 확인(%s)" % start,
    }

    def fill(text, as_json=False):
        for key, val in values.items():
            text = text.replace("{{%s}}" % key, json.dumps(val, ensure_ascii=False)[1:-1] if as_json else val)
        left = sorted(set(re.findall(r"\{\{[^}]+\}\}", text)))
        if left:
            sys.exit("[ERROR] 양식에 채우지 못한 자리: %s" % ", ".join(left))
        return text

    progress = proj / "progress.md"
    if progress.exists():
        print("[KEEP] 진행 기록 기존 파일 유지: %s" % progress)
    else:
        write_text(progress, fill(template.read_text(encoding="utf-8")))
        print("[NEW ] %s" % progress)

    if not args.no_prd_src:
        src_tpl = harness / "templates" / "prd-trace" / "docs"
        dst = proj / "B. PRD" / "원고"
        dst.mkdir(parents=True, exist_ok=True)
        new, kept = [], []
        for name in PRD_STAGE1:
            f = src_tpl / name
            if not f.exists():
                sys.exit("[ERROR] PRD 원고 양식 미발견: %s" % f)
            if (dst / name).exists():
                kept.append(name)
                continue
            write_text(dst / name, fill(f.read_text(encoding="utf-8"), as_json=name.endswith(".json")))
            new.append(name)
        print("[%s] PRD 원고 폴더: %s  (새로 %d · 그대로 %d)" % ("NEW " if new else "KEEP", dst, len(new), len(kept)))

    print("프로젝트 폴더: %s" % proj)
    print("새로 만든 폴더: %s" % (", ".join(made) if made else "0개(이미 있음)"))
    ymd = start.replace("-", "")
    print("산출물 파일명 (기존 규격 문서 기준 · v0.1 · 작성일자 %s — 저장하는 날 날짜로 바꿔 쓴다. 문서 형태 · 제작 사이즈는 단계마다 확인)" % ymd)
    for folder, stage, doc, ext in [
        ("A. 요구사항정의", "AN", "요구사항정의서", ".xlsx"),
        ("B. PRD", "AN", "PRD", ".html  (+ 원고/ · 빌드: python scripts/build_prd.py \"…/B. PRD/원고\")"),
        ("C. Service Flow", "AN", "플로우차트", ".md"),
        ("D-1. IA", "DG", "IA", ".xlsx"),
        ("D-2. 화면코드", "DG", "화면명세서", ".xlsx"),
        ("D-3. 화면설계", "DG", "화면설계서", "/{pc|mobile}/{화면ID}.html"),
        ("E. 디자인", "DG", "디자인시안프롬프트", ".md   (E-1)"),
        ("E. 디자인", "DG", "디자인시안", "/index.html · {pc|mobile}/{화면ID}.html   (E-2 · E-3)"),
        ("E. 디자인", "DG", "시안검사리포트", ".md   (E-2 · E-3)"),
        ("F. 퍼블리싱", "IM", "퍼블리싱", "/00_코딩리스트.html · {화면ID}.html · assets/"),
        ("G-1. 검수", "DG", "QA검토리포트", ".md"),
        ("G-2. 테스트케이스", "TE", "테스트케이스", ".xlsx"),
        ("G-3. 테스트결과", "TE", "테스트실행결과(PC01회차)", ".xlsx · .html"),
        ("G-4. SEO-GEO점검", "TE", "SEOGEO점검리포트", ".md  (+ seo-geo.json · seo-geo.manual.json · SEO · GEO 적용 대상일 때)"),
        ("H-1. 산출물관리", "PM", "산출물관리계획서", ".html"),
        ("H-2. 회의록", "PM", "회의록(회의명)", ".xlsx"),
        ("H-3. 정기보고", "PM", "주간보고서(N월N주차)", ".pptx"),
        ("H-4. WBS", "PM", "WBS", ".xlsx · .html"),
        ("H-5. 통합관리대장", "PM", "통합관리대장", ".xlsx · .html"),
    ]:
        print("  %s/%s-%s-%s-v0.1-%s%s" % (folder, args.code, stage, doc, ymd, ext))


if __name__ == "__main__":
    main()
