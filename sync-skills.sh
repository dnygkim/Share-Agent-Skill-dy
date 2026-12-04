#!/usr/bin/env bash
# sync-skills.sh
# 정본 skills/ 를 각 에이전트의 .claude/skills/ 로 복사해 자동 로드하도록 한다.
# agent/<이름>/.claude/skills/ 는 .gitignore 처리되어 있으므로(생성물), 클론 후 한 번 실행한다.
#   bash:  ./sync-skills.sh
#
# 새 에이전트가 이 스킬들을 쓰려면 아래 agents 목록에 폴더명을 추가한다.
# 맨 위에 SKILL.md 가 없는 폴더(외부 리포 백업 ui-ux-pro-max-skill)는 복사하지 않는다.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
src="$root/skills"
agents=(proposal feature-spec-sb test-runner)   # 스킬을 받을 agent/<이름> 목록

[ -d "$src" ] || { echo "정본 폴더가 없습니다: $src" >&2; exit 1; }

for a in "${agents[@]}"; do
  [ -d "$root/agent/$a" ] || continue   # 이 리포에 없는 하네스는 건너뜀(공유 리포)
  dst="$root/agent/$a/.claude/skills"
  rm -rf "$dst"
  mkdir -p "$dst"
  for s in "$src/"*; do
    if [ -d "$s" ] && [ ! -f "$s/SKILL.md" ]; then continue; fi
    cp -r "$s" "$dst/"
  done
  echo "Synced skills -> agent/$a/.claude/skills/"
  ls -1 "$dst"
done

# mod(Claude Code hooks module 플러그인)도 하네스 폴더에 다시 설치한다 — 위에서 .claude/skills/ 를 비웠기 때문 (mods/README.md)
if [ -f "$root/mods/install.sh" ]; then bash "$root/mods/install.sh"; fi
