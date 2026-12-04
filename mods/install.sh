#!/usr/bin/env bash
# mods/install.sh — 이 리포의 mod(Claude Code hooks module 플러그인)를 설치한다.
#   bash mods/install.sh                    # 하네스 폴더에만: agent/<이름>/.claude/skills/<mod>/ (그 폴더에서 연 세션에서만 동작)
#   bash mods/install.sh --global           # 이 PC 모든 세션: ~/.claude/skills/<mod>/ (하네스 폴더 설치본은 겹치지 않게 지운다)
#   bash mods/install.sh --remove [--global]
# 전역 설치본이 있으면 하네스 폴더 설치는 건너뛴다(같은 mod 가 두 번 로드되지 않게).
# macOS / Linux / Windows(Git Bash) 공통. agent/<이름>/.claude/skills/ 는 .gitignore 처리된 생성물이다.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
src="$root/mods"
gdir="${CLAUDE_HOME:-$HOME/.claude}/skills"
agents=(proposal test-runner screen-spec-id)   # mod 를 받을 agent/<이름> 목록
global=0; remove=0
for a in "$@"; do
  case "$a" in
    --global) global=1 ;;
    --remove) remove=1 ;;
    *) echo "알 수 없는 옵션: $a" >&2; exit 2 ;;
  esac
done

put() {   # put <mod 폴더> <대상 skills 폴더>
  local name; name="$(basename "$1")"
  rm -rf "$2/$name"
  mkdir -p "$2/$name"
  cp -R "$1". "$2/$name/"
  rm -rf "$2/$name/.claude-plugin/types"   # 엔진이 세션마다 다시 쓰는 생성물
  echo "mod $name -> $2/$name"
}

for m in "$src"/*/; do
  [ -f "$m/.claude-plugin/plugin.json" ] || continue
  name="$(basename "$m")"
  if [ "$global" = 1 ]; then
    if [ "$remove" = 1 ]; then rm -rf "$gdir/$name"; echo "removed $gdir/$name"; continue; fi
    put "$m" "$gdir"
  elif [ "$remove" = 0 ] && [ -d "$gdir/$name" ]; then
    echo "mod $name: 전역 설치본 있음 -> 하네스 폴더 설치 생략 (갱신은 --global)"
    continue
  fi
  for a in "${agents[@]}"; do
    t="$root/agent/$a/.claude/skills"
    [ -d "$root/agent/$a" ] || continue
    if [ "$global" = 1 ] || [ "$remove" = 1 ]; then
      if [ -d "$t/$name" ]; then rm -rf "$t/$name"; echo "removed $t/$name"; fi
    else
      put "$m" "$t"
    fi
  done
done
