#!/usr/bin/env bash
# update.sh — 받는 사람 PC용 (설치 + 주간 업데이트 공용)
# 공유 리포의 최신본을 받아 이 PC의 Claude Code 에 반영한다.
#   macOS / Linux:  bash share/update.sh
#   Windows:        Git Bash 에서  bash share/update.sh
#   bash share/update.sh --force     변경이 없어도 다시 반영
#
# 반영하는 것
# - skills/<이름>/          → ~/.claude/skills/<이름>/      (이 리포가 설치한 스킬만 교체 · 삭제)
#                             맨 위에 SKILL.md 가 없는 폴더(외부 리포 백업 ui-ux-pro-max-skill)는 설치하지 않는다
# - global-house-style/     → ~/.claude/house-style/        (house-style.css · base_template_doc.html · global-rules.md)
#                             → ~/.claude/design/             (design-playbook.md · 변경 시 .bak 백업)
# - ~/.claude/CLAUDE.md     → 맨 끝에 「@~/.claude/house-style/global-rules.md」 한 줄만 추가 (기존 내용은 그대로)
# - agent/<이름>/.claude/skills/ → sync-skills.sh 로 다시 생성 (하네스용)
#
# 이 PC에 원래 있던 같은 이름의 스킬은 처음 한 번 ~/.claude/skills-backup-날짜시각/ 으로 옮겨 둔다.
# 이 리포 폴더 안의 파일을 직접 고치지 않는다 — 업데이트 때 원격 내용으로 되돌아간다.
set -euo pipefail

force=0
[ "${1:-}" = "--force" ] && force=1

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
dest="${CLAUDE_HOME:-$HOME/.claude}"
stamp="$dest/.dykim-share-installed"
manifest="$dest/skills/.dykim-share-manifest"
# 이 리포에 대한 git 호출은 훅 없이 실행 — 받기 · 되돌리기 중 리포 쪽 훅이 돌지 않게(2026-12-24 보안 점검)
gitr() { git -c core.hooksPath=/dev/null -C "$repo" "$@"; }

# 1) 받기
gitr fetch -q origin main
cur="$(gitr rev-parse HEAD)"
new="$(gitr rev-parse origin/main)"
if [ "$cur" = "$new" ] && [ -f "$stamp" ] && [ "$(cat "$stamp")" = "$new" ] && [ "$force" -eq 0 ]; then
  echo "$(date '+%F %T') 변경 없음 ($(gitr rev-parse --short HEAD))"
  exit 0
fi
gitr reset -q --hard origin/main

mkdir -p "$dest/skills" "$dest/house-style" "$dest/design"

# 2) 스킬
old_list=""
[ -f "$manifest" ] && old_list="$(cat "$manifest")"
is_ours() { printf '%s\n' "$old_list" | grep -qxF -- "$1"; }
backup=""
new_list=""
for d in "$repo"/skills/*/; do
  [ -d "$d" ] || continue
  [ -f "$d/SKILL.md" ] || continue   # 외부 리포 백업(SKILL.md 가 안쪽에 있음)은 설치 대상 아님
  name="$(basename "$d")"
  if [ -e "$dest/skills/$name" ] && ! is_ours "$name"; then
    # 이 리포가 설치한 적 없는 같은 이름 스킬 → 지우지 않고 보관
    if [ -z "$backup" ]; then backup="$dest/skills-backup-$(date +%Y%m%d-%H%M%S)"; mkdir -p "$backup"; fi
    mv "$dest/skills/$name" "$backup/"
  fi
  rm -rf "${dest:?}/skills/$name"
  cp -R "$d" "$dest/skills/$name"
  new_list="$new_list$name
"
done
# 리포에서 빠진 스킬은 이 PC에서도 뺀다 (이 리포가 설치했던 것만)
printf '%s\n' "$old_list" | while IFS= read -r name; do
  [ -n "$name" ] || continue
  printf '%s' "$new_list" | grep -qxF -- "$name" || rm -rf "${dest:?}/skills/$name"
done
printf '%s' "$new_list" > "$manifest"
n="$(printf '%s' "$new_list" | grep -c . || true)"
echo "skills ($n) -> $dest/skills/"
[ -n "$backup" ] && echo "원래 있던 같은 이름 스킬 보관 -> $backup"

# 3) 하우스 스타일 + 전역 규칙 + 디자인 플레이북
cp "$repo/global-house-style/house-style.css" "$repo/global-house-style/base_template_doc.html" "$dest/house-style/"
cp "$repo/global-house-style/CLAUDE.md" "$dest/house-style/global-rules.md"
if [ -f "$repo/global-house-style/design-playbook.md" ]; then
  if [ -f "$dest/design/design-playbook.md" ] && ! cmp -s "$repo/global-house-style/design-playbook.md" "$dest/design/design-playbook.md"; then
    cp "$dest/design/design-playbook.md" "$dest/design/design-playbook.md.bak-$(date +%Y%m%d-%H%M%S)"
  fi
  cp "$repo/global-house-style/design-playbook.md" "$dest/design/"
  echo "design-playbook -> $dest/design/"
fi
line='@~/.claude/house-style/global-rules.md'
touch "$dest/CLAUDE.md"
if ! grep -qxF "$line" "$dest/CLAUDE.md"; then
  printf '\n# 공유 규칙 (Share-Agent-Skill-dy · share/update.sh 가 추가)\n%s\n' "$line" >> "$dest/CLAUDE.md"
  echo "CLAUDE.md 에 공유 규칙 불러오기 한 줄 추가"
fi
echo "house-style -> $dest/house-style/"

# 4) 하네스용 스킬 사본
bash "$repo/sync-skills.sh" >/dev/null && echo "agent/*/.claude/skills 재생성"
# PJT-SI-Lifecycle 하네스는 자기 사본 도구(sync-linked.sh)로 .claude/skills 7종 준비 — 추적 파일(LINKED.md · 사본 폴더)은 리포 상태로 되돌려 다음 업데이트를 막지 않게 함
if [ -f "$repo/agent/PJT-SI-Lifecycle/sync-linked.sh" ]; then
  bash "$repo/agent/PJT-SI-Lifecycle/sync-linked.sh" "$repo" >/dev/null && echo "agent/PJT-SI-Lifecycle/.claude/skills 재생성"
  gitr checkout -- agent/PJT-SI-Lifecycle 2>/dev/null || true
  gitr clean -fdq -- agent/PJT-SI-Lifecycle/screen-spec-id agent/PJT-SI-Lifecycle/test-runner 2>/dev/null || true
fi

printf '%s' "$new" > "$stamp"
echo "$(date '+%F %T') 반영 완료 ($(gitr log -1 --format='%h %ad' --date=short))"
