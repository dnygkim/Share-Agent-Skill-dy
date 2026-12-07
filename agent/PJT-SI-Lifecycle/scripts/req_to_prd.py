#!/usr/bin/env python3
"""req_to_prd.py — 확정한 요구사항(JSON)을 추적형 PRD 의 요구사항 원고로 옮긴다.

A → B 의 순서: 요구사항 정의(requirements-generator) → 확정 → PRD 생성.
확정한 요구사항 JSON 하나에서 요구사항 정의서(엑셀)와 PRD 요구사항 장이 함께 나온다.

사용법 (리포 루트 기준):
    # ① ID 채우기 — 비어 있는 요구사항 ID 를 REQ-{채널 코드}-{3자리} 로 채워 JSON 에 적는다
    python scripts/req_to_prd.py "output/{slug}/_workspace/requirements.json" --assign-ids \
        --config "output/{slug}/B. PRD/원고/prd.config.json"
    # ② 요구사항 정의서(엑셀) — requirements-generator 스킬의 스크립트가 위 ID 를 그대로 쓴다
    python .claude/skills/requirements-generator/scripts/build_requirements_xlsx.py \
        "output/{slug}/_workspace/requirements.json" "output/{slug}/A. 요구사항정의/{코드}-AN-요구사항정의서-v0.1-{YYYYMMDD}.xlsx" "{서비스명}"
    # ③ PRD 요구사항 원고
    python scripts/req_to_prd.py "output/{slug}/_workspace/requirements.json" \
        -o "output/{slug}/B. PRD/원고/03_REQUIREMENTS.md"

입력 JSON 은 requirements-generator 의 형식 그대로다 (.claude/skills/requirements-generator/references/template-spec.md §5).
이 파이프라인에서는 「대분류」에 채널(쇼핑몰 · 관리자 · 공통 …)을, 「중분류」에 기능 영역을 적는다.

옮기는 대응 (정의서 → PRD 요구사항 표):
    요구사항ID → ID · 대분류 → 채널 · 중분류 → 대분류 · 요구사항명(1Depth > 2Depth) → 요구사항
    상세설명 → 상세 내용(줄마다 항목 · 「# 」「! 」「> 」로 시작하는 줄은 라벨 · 참조로 그대로)
    수용여부 → 수용 여부 · 담당자 → 확인 주체 · 처리방안 → 협의 상태
    출처 · RFP 매핑 ID · 질의 번호 · 유형 · 우선순위 · 난이도 → 상세 내용 끝의 참조 줄
    출처가 「AI추정(확인필요)」인 행 → 상세 내용 맨 앞에 경고 라벨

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


DEFAULT_PREFIX = {"공통": "COM"}
HEADER = "| ID | 채널 | 대분류 | 요구사항 | 상세 내용 | 수용 여부 | 확인 주체 | 협의 상태 |\n|---|---|---|---|---|---|---|---|"
NOTE = ("<!-- 이 원고는 scripts/req_to_prd.py 가 확정 요구사항(JSON)에서 만든다. PRD 확정 전에는 JSON 을 고쳐 다시 만들고,\n"
        "     PRD 확정 뒤에는 이 원고를 직접 고친다(요구사항 정의서는 확정 시점 판으로 둔다) — rules/project-kickoff.md B.\n"
        "     「상세 내용」 칸: <br> 로 줄을 나눈다 — 「- 」 항목 · 「# 」 날짜·결정 라벨 · 「! 」 전제조건·경고 라벨 · 「> 」 참조 -->")


def cell(s):
    """표 한 칸에 넣을 글 — 줄바꿈은 <br>, 세로선은 이스케이프."""
    s = str(s or "").replace("\r\n", "\n").replace("\r", "\n").strip()
    return s.replace("|", "\\|").replace("\n", "<br>")


def prefix_map(cfg):
    m = dict(DEFAULT_PREFIX)
    for c in cfg.get("channels") or []:
        if c.get("name") and c.get("code"):
            m[c["name"]] = c["code"]
    m.update(cfg.get("requirement_channels") or {})
    return m


def derive_prefix(channel, pmap):
    channel = str(channel or "").strip()
    if channel in pmap:
        return pmap[channel]
    m = re.search(r"\(([A-Za-z][A-Za-z0-9]{1,3})\)\s*$", channel)        # 「쇼핑몰(FO)」 처럼 괄호 안 코드
    if m:
        return m.group(1).upper()
    if re.match(r"^[A-Za-z][A-Za-z0-9]{1,3}$", channel):                 # 채널 칸에 코드를 그대로 적은 경우
        return channel.upper()
    return ""


def assign_ids(reqs, pmap):
    counters, used, missing, assigned = {}, set(), [], []
    for r in reqs:
        rid = str(r.get("요구사항ID") or "").strip()
        if rid:
            used.add(rid)
            m = re.match(r"^REQ-([A-Za-z0-9]+)-(\d+)$", rid)
            if m:
                counters[m.group(1)] = max(counters.get(m.group(1), 0), int(m.group(2)))
    for i, r in enumerate(reqs, 1):
        if str(r.get("요구사항ID") or "").strip():
            continue
        pre = derive_prefix(r.get("대분류"), pmap)
        if not pre:
            missing.append("%d번째 행: 대분류(채널) 「%s」의 코드를 모름" % (i, r.get("대분류", "")))
            continue
        while True:
            counters[pre] = counters.get(pre, 0) + 1
            rid = "REQ-%s-%03d" % (pre, counters[pre])
            if rid not in used:
                break
        r["요구사항ID"] = rid
        used.add(rid)
        assigned.append(rid)
    return assigned, missing


def detail(r):
    out = []
    src = str(r.get("출처") or "").strip()
    if src.startswith("AI추정"):
        out.append("! AI추정(확인필요)")
    for line in str(r.get("상세설명") or "").replace("\r", "").split("\n"):
        line = line.strip()
        if re.match(r"^[#!>]\s+\S", line):      # 라벨 · 참조 줄은 그대로 — 「# 」 날짜·결정 · 「! 」 전제조건·경고 · 「> 」 참조
            out.append(line)
            continue
        line = re.sub(r"^\s*[-·•]\s*", "", line)
        if line:
            out.append("- " + line)
    ref = []
    if src:
        ref.append("출처: " + src)
    if str(r.get("rfp_id") or "").strip():
        ref.append("RFP 매핑 " + str(r["rfp_id"]).strip())
    if str(r.get("q_n") or "").strip():
        ref.append("질의 " + str(r["q_n"]).strip())
    if ref:
        out.append("> " + " · ".join(ref))
    attr = [(k, str(r.get(k) or "").strip()) for k in ("유형", "우선순위", "난이도")]
    attr = ["%s %s" % (k, v) for k, v in attr if v]
    if attr:
        out.append("> " + " · ".join(attr))
    return "<br>".join(x.replace("|", "\\|") for x in out)


def keep_history(path):
    """이미 있는 원고의 「요구사항 버전 이력」 절은 그대로 둔다."""
    if not path.exists():
        return None
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    i = text.find("\n## 요구사항 버전 이력")
    return text[i + 1:].rstrip("\n") if i >= 0 else None


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="확정 요구사항(JSON) → PRD 요구사항 원고")
    ap.add_argument("src", help="요구사항 JSON (requirements-generator 형식)")
    ap.add_argument("-o", "--out", default=None, help="PRD 요구사항 원고 경로 (03_REQUIREMENTS.md)")
    ap.add_argument("--config", default=None, help="prd.config.json — 채널 이름 → 코드 대응을 읽는다")
    ap.add_argument("--assign-ids", action="store_true", help="비어 있는 요구사항 ID 를 채워 JSON 에 적는다")
    ap.add_argument("--version", default="v0.1", help="버전 이력 첫 행의 버전 (새 원고일 때)")
    ap.add_argument("--date", default=None, help="버전 이력 첫 행의 날짜 YYYY-MM-DD (기본 오늘)")
    args = ap.parse_args()
    if not args.out and not args.assign_ids:
        sys.exit("[ERROR] 할 일이 없음 — -o <원고 경로> 또는 --assign-ids 를 준다")

    src = Path(args.src)
    try:
        data = json.loads(src.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        sys.exit("[ERROR] 요구사항 JSON 을 읽지 못함: %s" % e)
    reqs = data.get("requirements")
    if not isinstance(reqs, list) or not reqs:
        sys.exit("[ERROR] JSON 에 requirements 목록이 없음")
    cfg = {}
    if args.config:
        try:
            cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            sys.exit("[ERROR] 설정 파일을 읽지 못함: %s" % e)
    pmap = prefix_map(cfg)

    if args.assign_ids:
        assigned, missing = assign_ids(reqs, pmap)
        if missing:
            print("[ERROR] 채널 코드를 정하지 못한 행 %d건 — prd.config.json 의 channels 또는 requirement_channels 에 대응 기재 필요" % len(missing))
            for m in missing[:20]:
                print("  " + m)
            sys.exit(1)
        write_text(src, json.dumps(data, ensure_ascii=False, indent=2) + "\n")
        print("ID 채움 %d건%s" % (len(assigned), (": " + ", ".join(assigned[:12]) + (" …" if len(assigned) > 12 else "")) if assigned else ""))

    ids = [str(r.get("요구사항ID") or "").strip() for r in reqs]
    blank = [i + 1 for i, x in enumerate(ids) if not x]
    dup = sorted({x for x in ids if x and ids.count(x) > 1})
    nosrc = [ids[i] or "%d번째 행" % (i + 1) for i, r in enumerate(reqs) if not str(r.get("출처") or "").strip()]
    if dup:
        sys.exit("[ERROR] 요구사항 ID 중복: " + ", ".join(dup))
    if nosrc:
        print("[주의] 출처가 빈 요구사항 %d건 — 근거를 못 대는 요구사항은 넣지 않는다: %s" % (len(nosrc), ", ".join(nosrc[:10])))

    if args.out:
        if blank:
            sys.exit("[ERROR] 요구사항 ID 가 빈 행 %d건(%s번째) — --assign-ids 로 먼저 채운다" % (len(blank), ", ".join(map(str, blank[:10]))))
        out = Path(args.out)
        total = len(reqs)
        rejected = sum(1 for r in reqs if re.search("비수용|미수용|제외|불수용", str(r.get("수용여부") or "")))
        guessed = sum(1 for r in reqs if str(r.get("출처") or "").strip().startswith("AI추정"))
        rows = []
        for r in reqs:
            name = cell(r.get("요구사항명_1depth"))
            if str(r.get("요구사항명_2depth") or "").strip():
                name += " > " + cell(r.get("요구사항명_2depth"))
            rows.append("| %s | %s | %s | %s | %s | %s | %s | %s |" % (
                cell(r.get("요구사항ID")), cell(r.get("대분류")) or "공통", cell(r.get("중분류")), name, detail(r),
                cell(r.get("수용여부")) or "미정", cell(r.get("담당자")) or "-", cell(r.get("처리방안"))))
        project = str(data.get("project") or cfg.get("project") or "").strip()
        intro = "%s요구사항 %d건(비수용 %d건 제외 시 %d건). 이 장이 요구사항 기준이고, 요구사항 정의서는 확정 시점 판으로 보관" % (
            (project + " ") if project else "", total, rejected, total - rejected)
        if guessed:
            intro += ". AI추정(확인필요) %d건은 확인 뒤 출처 갱신 대상" % guessed
        history = keep_history(out) or ("## 요구사항 버전 이력\n\n| 버전 | 일자 | 변경 내용 |\n|---|---|---|\n| %s | %s | 요구사항 정의서 확정본 %d건 이관 |"
                                        % (args.version, args.date or date.today().isoformat(), total))
        out.parent.mkdir(parents=True, exist_ok=True)
        write_text(out, "\n".join([NOTE, intro, "", "## 요구사항 목록", "", HEADER] + rows + ["", history, ""]))
        print("[완료] %s — 요구사항 %d건(비수용 %d · AI추정 %d)" % (out, total, rejected, guessed))
        if total and guessed * 100 // total >= 30:
            print("[주의] AI추정 비율 %d%% — 입력 자료 보강 권장 (requirements-generator Step 6)" % (guessed * 100 // total))


if __name__ == "__main__":
    main()
