#!/usr/bin/env bash
# 원본 리포(Dykim-Agents-Skills)의 스킬 7종(requirements-generator · flowchart-defense · ia-builder · qa-master · meeting-minutes · weekly-report · wbs-generator)과
# 하네스 2종(screen-spec-id · test-runner)을 이 리포의 사본으로 다시 가져온다.
# 사용: bash ./sync-linked.sh [원본 리포 경로]      (기본: ../.. = 이 폴더가 든 원본 리포)
# 사본 폴더를 비우고 원본의 추적 파일로 다시 채운다. 사본을 직접 고친 내용은 사라진다 (LINKED.md).
set -euo pipefail
case "${1:-}" in -h|--help) echo "사용: bash ./sync-linked.sh [원본 리포 경로]      (기본: ../.. = 이 폴더가 든 원본 리포)"; exit 0;; esac
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
src="${1:-$here/../..}"
[ -e "$src/.git" ] || { echo "[ERROR] 원본 리포 미발견: $src" >&2; exit 1; }

copy() {   # copy <원본 리포 안 경로> <이 리포 안 경로>
  local from="$1" to="$2" f rel n=0
  rm -rf "${here:?}/$to"
  mkdir -p "$here/$to"
  while IFS= read -r -d '' f; do
    rel="${f#"$from"/}"
    mkdir -p "$here/$to/$(dirname "$rel")"
    cp "$src/$f" "$here/$to/$rel"
    n=$((n + 1))
  done < <(git -C "$src" -c core.quotepath=false ls-files -z -- "$from")
  [ "$n" -gt 0 ] || { echo "[ERROR] 원본에 파일 0건: $from" >&2; exit 1; }
  echo "  $from -> $to ($n개)"
}

copy "skills/requirements-generator" ".claude/skills/requirements-generator"
copy "skills/flowchart-defense" ".claude/skills/flowchart-defense"
copy "skills/ia-builder" ".claude/skills/ia-builder"
copy "skills/qa-master" ".claude/skills/qa-master"
copy "skills/meeting-minutes" ".claude/skills/meeting-minutes"
copy "skills/weekly-report" ".claude/skills/weekly-report"
copy "skills/wbs-generator" ".claude/skills/wbs-generator"
copy "agent/screen-spec-id" "screen-spec-id"
copy "agent/test-runner" "test-runner"

sha="$(git -C "$src" rev-parse --short HEAD)"
day="$(date +%Y-%m-%d)"
tmp="$(mktemp)"
awk -v line="- 기준 커밋: \`$sha\` ($day 동기화)" '/^- 기준 커밋: /{print line; next} {print}' "$here/LINKED.md" > "$tmp"
# mv 대신 내용만 덮어쓴다 — mktemp 파일의 권한(600)이 LINKED.md 로 옮겨 가지 않고, 임시 폴더가 다른 볼륨이어도 같은 결과
cat "$tmp" > "$here/LINKED.md"
rm -f "$tmp"
echo "동기화 완료 — 기준 커밋 $sha"
git -C "$here" status --short -- .claude/skills screen-spec-id test-runner LINKED.md | head -40 || true
