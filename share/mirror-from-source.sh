#!/usr/bin/env bash
# mirror-from-source.sh — 관리자(김단영) PC 전용
# 원본 리포 dykim-claude-agents-skills 의 origin/main 에서 공유 대상 경로를 이 공유용 리포에 반영한다.
#   bash share/mirror-from-source.sh [원본 클론 경로]      기본값 ~/Documents/Claude/dykim-claude-agents-skills
#   bash share/mirror-from-source.sh --no-push             반영·커밋만 하고 푸시하지 않는다 (확인용)
#   bash share/mirror-from-source.sh --only <폴더>         그 폴더만 원본 최신본으로 반영 (부분 반영)
#
# - 원본에 푸시된 내용(origin/main)만 옮긴다. 원본 작업 폴더의 미커밋 변경은 나가지 않는다.
# - 제외: 개인 전용(단이 · 페르소나 · 단이bot · 메모리 · PC 동기화 스크립트 · 인수인계 파일)
#   + 원본 리포 맨 위 .share-exclude 에 적힌 경로(원본 리포 전용으로 둘 경로, 2026-11-25) — 이름을 이 공개 스크립트에 적지 않고
#     원본 리포가 정한다. 그 파일 자체도 옮기지 않는다. 그 파일이 없으면 반영하지 않는다.
# - 공유 리포 고유 파일(README.md · SECURITY.md · share/ · 원본 리포 목록이 지정한 경로)은 원본에 없어도 지우지 않는다.
# - 원본에서 지운 파일은 공유 리포에서도 지운다.
# - 슬랙 채널 게시는 하지 않는다 — 매일 09:10 share/notify-slack.sh --daily 가 전일분을 한 건으로 묶어 게시(2026-11-19 변경)
# - 부분 반영(--only, 2026-11-19 신설): 외부 스킬 원본 깃허브 일일 동기화(~/.claude/tools/uiux-upstream-sync.sh)가
#   skills/ui-ux-pro-max-skill 만 그날 바로 반영할 때 쓴다(2026-11-20부터 im-not-ai 주간 동기화도 skills/im-not-ai 로).
#   나머지 폴더는 주간 전체 미러 몫.
# - 심볼릭 링크(2026-11-20): Windows 에서도 원본 트리의 링크를 링크로 유지(아래 2b)
#   커밋 = 「mirror(<폴더 이름>): 원본 <sha> 반영」 + 본문 「원본 커밋: <전체 sha>」(notify-slack.sh 가 중복 게시를 막는 데 사용).
#   README 자동 영역의 「현재 반영본」은 마지막 전체 미러 기준을 유지하고 릴리즈노트만 새로 모은다.
# - 민감정보 가드(2026-11-25): 커밋 직전에 스테이징된 변경 전체를 원본 리포의 검사기(.githooks/guard.py)로 공개 수준 검사한다
#   — 토큰 · 개인키 · 비밀값 · 연락처 · 고객/사업/사람 이름 · 내부 링크 · 로컬 경로 · 내용을 검사할 수 없는 새 바이너리.
#   하나라도 걸리면 반영하지 않고 끝낸다(exit 1 · 공유 리포는 직전 상태로 되돌림). 검사기 · 파이썬 · 거부 목록을 못 찾아도 같다.
#   거부 목록은 원본 리포에만 있다(이 공개 리포에는 두지 않는다). 훅(.githooks)도 켜서 커밋 · 푸시 때 한 번씩 더 검사한다.
set -euo pipefail

orig_args=("$@")
no_push=0
only=""
args=()
while [ $# -gt 0 ]; do
  case "$1" in
    --no-push) no_push=1 ;;
    --only) only="${2%/}"; shift ;;
    *) args+=("$1") ;;
  esac
  shift
done

share="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
default_src="$HOME/Documents/Claude/dykim-claude-agents-skills"
[ -d "$default_src/.git" ] || default_src="$HOME/Documents/Claude/Dykim-Agents-Skills"
src="${args[0]:-$default_src}"
[ -d "$src/.git" ] || { echo "원본 클론이 없습니다: $src" >&2; exit 1; }

# 원본에서 빼는 경로 (공유 대상 아님)
EXCLUDE=(
  agent/danibot          # 단이bot
  skills/danjr           # Dan Jr. 판정 스킬
  persona                # Dan Jr. 페르소나
  memory                 # 개인 메모리
  .claude                # PC 간 인수인계(HANDOFF.md)
  CLAUDE.md              # 원본 리포 작업 규칙(인수인계·메모리 안내)
  README.md              # 원본 README — 공유 리포는 자체 README 사용
  install-global.sh      # 원본 PC 동기화용 — 공유 리포는 share/update.sh 사용
  push-memory.sh         # 메모리 올리기
  guard-private          # 민감정보 가드 거부 목록 — 비공개(.share-exclude 에도 있으나 여기서 한 번 더 막는다)
)
# 공유 리포에만 있는 파일 (미러가 지우지 않음)
OWN_RE='^(README\.md|SECURITY\.md|share/)'   # SECURITY.md = 보안 정책 · 취약점 제보 안내(2026-12-24)

# 1) 공유 리포를 원격 최신으로 맞춘다 (다른 PC에서 먼저 미러했어도 충돌 없이)
self="$share/share/mirror-from-source.sh"
self_before="$(cksum < "$self" 2>/dev/null || true)"
if git -C "$share" remote get-url origin >/dev/null 2>&1; then
  git -C "$share" fetch -q origin
  if git -C "$share" rev-parse -q --verify origin/main >/dev/null; then
    git -C "$share" reset -q --hard origin/main
  fi
fi
# 1a) 방금 받은 내용으로 이 스크립트가 바뀌었으면 새 판으로 다시 실행한다 — 옛 판이 민감정보 가드 없이 끝까지 도는 일 방지(2026-11-25)
if [ -z "${MIRROR_REEXEC:-}" ] && [ -n "$self_before" ] && [ "$self_before" != "$(cksum < "$self" 2>/dev/null || true)" ]; then
  echo "미러 스크립트가 갱신됨 — 새 판으로 다시 실행"
  MIRROR_REEXEC=1 exec bash "$self" ${orig_args[@]+"${orig_args[@]}"}
fi

# 2) 원본 origin/main 을 임시 폴더로 꺼낸다
git -C "$src" fetch -q origin main
src_sha="$(git -C "$src" rev-parse --short origin/main)"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
git -C "$src" archive origin/main | tar -x -C "$tmp"
src_readme="$(mktemp)"
trap 'rm -rf "$tmp" "$src_readme"' EXIT
cp "$tmp/README.md" "$src_readme" 2>/dev/null || : > "$src_readme"   # 릴리즈노트 생성용 (README 자체는 제외 대상)
# 2a) 원본 리포가 정한 추가 제외 경로 (.share-exclude · 2026-11-25) — 한 줄에 리포 기준 상대 경로 하나, # 뒤는 주석
#     경로 뒤 표시 keep = 공유 리포 고유 경로, 그 밖의 표시는 오류로 보고 중단한다.
#     목록이 없거나 직전 실행 때 고유 경로였던 항목이 빠지면 반영하지 않는다(제외 누락 · 고유 파일 덮어쓰기 방지).
[ -f "$tmp/.share-exclude" ] || { echo "중단: 원본 리포에 .share-exclude 가 없음 — 공유 제외 경로를 알 수 없어 반영하지 않음" >&2; exit 1; }
KEEP=()
while IFS= read -r line || [ -n "$line" ]; do
  line="${line%%#*}"; line="$(printf '%s' "$line" | tr -d '\r')"
  p=""; flag=""; read -r p flag _ <<< "$line" || true
  p="$(printf '%s' "$p" | sed 's#/*$##')"
  case "$p" in ""|/*|*..*) continue ;; esac
  EXCLUDE+=("$p")
  case "$flag" in
    "") ;;
    keep) KEEP+=("$p") ;;
    *) echo "중단: 원본 리포 .share-exclude 에 알 수 없는 표시 「$flag」($p) — 반영하지 않음" >&2; exit 1 ;;
  esac
done < "$tmp/.share-exclude"
# 2a-1) 직전 실행 때 고유 경로였던 항목이 목록에서 빠졌으면 중단 — 표시가 지워지면 원본 판이 그대로 옮겨지거나 공유 리포 판이 지워진다
#       목록 사본은 이 PC 상태 폴더에만 둔다(공개 리포에 경로 이름을 적지 않는다). 의도한 변경이면 사본을 지우고 다시 실행.
keep_state="${SHARE_KEEP_STATE_FILE:-$HOME/.claude/state/share-keep-last}"
keep_now="$(printf '%s\n' ${KEEP[@]+"${KEEP[@]}"})"
if [ -f "$keep_state" ]; then
  lost=""
  while IFS= read -r k || [ -n "$k" ]; do
    k="${k%$'\r'}"; [ -n "$k" ] || continue
    grep -qxF -- "$k" <<< "$keep_now" || lost="${lost:+$lost · }$k"
  done < "$keep_state"
  if [ -n "$lost" ]; then
    echo "중단: 직전 실행 때 공유 리포 고유 경로였던 항목이 원본 리포 .share-exclude 에서 빠짐($lost) — 의도한 변경이면 $keep_state 를 지운 뒤 다시 실행" >&2
    printf '=== %s 공유 리포 미러 중단 — 고유 경로 목록 축소 (원본 %s)\n' "$(date '+%Y-%m-%d %H:%M')" "$src_sha" >> "$HOME/.claude/guard-blocked.log" 2>/dev/null || true
    exit 1
  fi
fi
mkdir -p "$(dirname "$keep_state")" && printf '%s\n' "$keep_now" > "$keep_state"
EXCLUDE+=(.share-exclude)
for p in "${EXCLUDE[@]}"; do rm -rf "${tmp:?}/$p"; done
# 미러가 지우지 않는 경로 = 공유 리포 고유 파일 + keep 경로
PROTECT_RE="$OWN_RE"
for p in ${KEEP[@]+"${KEEP[@]}"}; do
  PROTECT_RE="$PROTECT_RE|^$(printf '%s' "$p" | sed 's#[][\.*^$+?(){}|]#\\&#g')(/|\$)"
done
SHARE_KEEP="$(printf '%s\n' ${KEEP[@]+"${KEEP[@]}"})"; export SHARE_KEEP   # build-release-notes.sh 가 읽는다

# 2c) 민감정보 가드 준비 (2026-11-25) — 검사기는 원본 origin/main 것을 쓴다(부분 반영 때도 항상 최신).
guard_py="$tmp/.githooks/guard.py"
guard_bin=""
for c in python3 python; do
  p="$(command -v "$c" 2>/dev/null)" || continue
  case "$p" in *WindowsApps*) continue ;; esac
  if "$p" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' 2>/dev/null; then guard_bin="$p"; break; fi
done
[ -n "$guard_bin" ] || guard_bin="$HOME/AppData/Local/Programs/Python/Python314/python.exe"
export GUARD_SOURCE="$src"                              # 훅(pre-commit · pre-push)이 거부 목록을 찾는 곳
git -C "$share" config core.hooksPath .githooks
guard_abort() {   # 스테이징 · 복사해 둔 것을 버리고 직전 커밋 상태로 (다음 실행에 남은 파일이 섞여 들어가지 않게)
  echo "$1" >&2
  git -C "$share" reset -q --hard HEAD
  git -C "$share" clean -fdq
  printf '=== %s 공유 리포 미러 중단 — %s (원본 %s)\n' "$(date '+%Y-%m-%d %H:%M')" "$1" "$src_sha" >> "$HOME/.claude/guard-blocked.log" 2>/dev/null || true
  exit 1
}
guard_check() {   # git add 뒤 · git commit 앞에서 부른다
  [ -f "$guard_py" ] || guard_abort "중단: 원본 리포에 민감정보 가드(.githooks/guard.py)가 없음 — 공유 리포에 반영하지 않음"
  [ -x "$guard_bin" ] || guard_abort "중단: 파이썬 3.8 이상을 찾지 못해 민감정보 검사 불가 — 공유 리포에 반영하지 않음"
  "$guard_bin" -X utf8 -I "$guard_py" staged --repo "$share" --level public --source "$src" --require-denylist \
    || guard_abort "중단: 민감정보 가드 차단 — 공유 리포에 반영하지 않음. 원본 리포에서 해당 내용을 지우거나 일반화한 뒤 다시 실행"
}

# 2b) 심볼릭 링크 복원 준비 (2026-11-20 · 외부 스킬 im-not-ai 의 codex/skills/humanize-korean/references 등)
#     Windows(core.symlinks=false)에선 tar · cp 가 링크를 대상 폴더 사본으로 풀어 공유 리포에 엉뚱한 폴더가 생긴다.
#     원본 트리의 링크(모드 120000)를 「링크 대상 경로를 담은 작은 파일 + 인덱스 모드 120000」으로 되돌린다(git 의 Windows 체크아웃과 같은 모양).
#     리눅스(클라우드)는 tar · cp 가 링크를 그대로 두므로 건너뛴다.
#     실행 권한(100755)도 같은 이유로 Windows(core.filemode=false)에선 새 파일이 100644 로 들어가므로 인덱스에서 되돌린다.
links="$(mktemp)"; execs="$(mktemp)"
trap 'rm -rf "$tmp" "$src_readme" "$links" "$execs"' EXIT
list_mode() {  # $1 = 모드 → 「sha<TAB>경로」 (공유 제외 경로 빼고)
  git -C "$src" -c core.quotepath=off ls-tree -r origin/main ${only:+-- "$only"} \
    | awk -F'\t' -v m="$1" '{ split($1, a, " "); if (a[1] == m) print a[3] "\t" $2 }' \
    | while IFS="$(printf '\t')" read -r sha path; do
        skip=0; for p in "${EXCLUDE[@]}"; do case "$path" in "$p"|"$p"/*) skip=1 ;; esac; done
        [ "$skip" -eq 1 ] || printf '%s\t%s\n' "$sha" "$path"
      done
}
[ "$(git -C "$share" config --bool core.symlinks 2>/dev/null || echo true)" = true ] || list_mode 120000 > "$links"
[ "$(git -C "$share" config --bool core.filemode 2>/dev/null || echo true)" = true ] || list_mode 100755 > "$execs"
# 복사 전: 임시 폴더의 링크 사본 폴더를 「링크 대상 경로 파일」로 바꿔 둔다 — 공유 리포에 이미 있는 같은 모양 파일과
# 충돌 없이 덮어쓰이고, 원본에서 지운 파일 판정(-e)도 그대로 맞는다. 예전 미러가 남긴 사본 폴더가 공유 리포에 있으면 지운다.
while IFS="$(printf '\t')" read -r sha path; do
  [ -n "$path" ] || continue
  rm -rf "${tmp:?}/$path"; mkdir -p "$(dirname "$tmp/$path")"
  git -C "$src" cat-file blob "$sha" > "$tmp/$path"
  if [ -d "$share/$path" ] && [ ! -L "$share/$path" ]; then rm -rf "${share:?}/$path"; fi
done < "$links"
fix_links_index() {  # git add 직후: 인덱스 모드를 링크(120000) · 실행 권한(100755)으로
  while IFS="$(printf '\t')" read -r sha path; do
    [ -n "$path" ] || continue
    [ "$(git -C "$share" hash-object -w -- "$path")" = "$sha" ] || { echo "링크 복원 실패: $path" >&2; exit 1; }
    git -C "$share" update-index --add --cacheinfo "120000,$sha,$path"
  done < "$links"
  while IFS="$(printf '\t')" read -r sha path; do
    [ -n "$path" ] || continue
    [ "$(git -C "$share" -c core.quotepath=off ls-files -s -- "$path" | awk '{ print $1 }')" = 100644 ] || continue
    git -C "$share" update-index --chmod=+x -- "$path"
  done < "$execs"
  # 원본이 100644 인데 공유 인덱스에 100755 로 남은 파일(공유 고유 파일 제외)을 100644 로 되돌린다
  if [ "$(git -C "$share" config --bool core.filemode 2>/dev/null || echo true)" != true ]; then
    git -C "$share" -c core.quotepath=off ls-files -s ${only:+-- "$only"} \
      | awk -F'\t' '{ split($1, a, " "); if (a[1] == "100755") print $2 }' \
      | { grep -vE "$PROTECT_RE" || true; } \
      | while IFS= read -r path; do
          [ -n "$path" ] || continue
          if ! awk -F'\t' -v p="$path" '$2 == p { found=1; exit } END { exit !found }' "$execs"; then
            git -C "$share" update-index --chmod=-x -- "$path"
          fi
        done
  fi
}

# 3) 전역 규칙에서 단이(옛 이름 Dan Jr.) 페르소나 조항을 뺀다 (하우스 스타일 · 문체 · 파일명 · 창 위치 · 수정 이력 규칙은 유지)
#    2026-12-09: 12/3 이름 변경 뒤 제목이 「단이」로 바뀌어 조항이 그대로 나가던 것을 고침 — 두 이름 모두 지우고,
#    다른 조항에 붙은 등급 줄 · 등급 꼬리말 · 후보 큐 문구 · 판단 항목 번호도 함께 지운다. 남은 흔적은 아래 점검이 알린다.
rules="$tmp/global-house-style/CLAUDE.md"
if [ -f "$rules" ]; then
  awk '
    /^# 전역 규칙 — (단이|Dan Jr\.)/ { skip=1; next }
    /^# / { skip=0 }
    skip { next }
    /^- (단이|Dan Jr\.) 등급:/ { next }
    { print }
  ' "$rules" \
    | sed -E \
        -e 's/ · (단이|Dan Jr\.) 등급 [A-C] 자동 적용$//' \
        -e 's/ 사용자가 고른 판단 · 반복 지적 → (단이|Dan Jr\.) 후보 큐 「대기」\.//' \
        -e 's/ · (단이|Dan Jr\.) 후보 N건//' \
        -e 's/ · persona [A-Z]-[0-9]+\)/)/g' \
        -e 's/\(persona [A-Z]-[0-9]+\)//g' \
        -e 's#(dykim-claude-agents-skills|Dykim-Agents-Skills)/agent/#Share-Agent-Skill-dy/agent/#g' > "$rules.tmp"
  mv "$rules.tmp" "$rules"
  left="$(grep -nE '단이 ?(등급|후보|페르소나)|Dan Jr|단영 2세|persona|제2의 나' "$rules" | cut -c1-120 || true)"
  if [ -n "$left" ]; then
    echo "주의: 전역 규칙에 페르소나 관련 문구가 남음 — share/mirror-from-source.sh 3) 조건 확인" >&2
    printf '%s\n' "$left" >&2
    printf '=== %s 공유 리포 미러 주의 — global-house-style/CLAUDE.md 에 페르소나 관련 문구 남음 (원본 %s)\n' "$(date '+%Y-%m-%d %H:%M')" "$src_sha" >> "$HOME/.claude/guard-blocked.log" 2>/dev/null || true
  fi
fi

# 3b) 하네스 · 스킬 문서에 남은 관리자 개인 판단 기준(단이 · persona.md) 문구를 지운다 (2026-12-09 · share/strip-persona.py)
#     릴리즈노트 원천(원본 루트 README 사본)도 같은 규칙으로 고친다. 고친 뒤에도 반영 범위 안에 남으면 반영하지 않는다.
strip_py="$share/share/strip-persona.py"
strip_persona() {   # $@ = strip-persona.py 인자
  { [ -f "$strip_py" ] && [ -x "$guard_bin" ]; } || guard_abort "중단: share/strip-persona.py 또는 파이썬을 찾지 못함 — 공유 리포에 반영하지 않음"
  "$guard_bin" -X utf8 -I "$strip_py" "$@" || guard_abort "중단: 개인 판단 기준 문구가 남음 — share/strip-persona.py 규칙을 고친 뒤 다시 실행"
}
strip_persona "$tmp" ${only:+--scope "$only"}
strip_persona --file "$src_readme" --no-check

# 4) 원본에 없는 파일은 공유 리포에서도 지운다 (공유 리포 고유 파일 제외)
cd "$share"
if [ -n "$only" ]; then
  # 부분 반영: 그 폴더 안에서만 지우고 덮어쓴다
  case "$only" in /*|*..*) echo "--only 는 리포 안 상대 경로만: $only" >&2; exit 2 ;; esac
  for p in "${EXCLUDE[@]}"; do
    case "$only" in "$p"|"$p"/*) echo "--only 대상이 공유 제외 경로입니다: $only" >&2; exit 2 ;; esac
  done
  git -c core.quotepath=off ls-files -- "$only" | { grep -vE "$PROTECT_RE" || true; } | while IFS= read -r f; do
    if [ ! -e "$tmp/$f" ]; then git rm -q -f -- "$f"; fi
  done
  if [ -d "$tmp/$only" ]; then mkdir -p "$share/$only"; cp -R "$tmp/$only/." "$share/$only/"; fi
  # 「현재 반영본」은 마지막 전체 미러 기준 유지, 릴리즈노트 · 목록만 다시 모은다
  only_full="$(git -C "$src" log -1 --format=%H origin/main -- "$only")"
  only_sha="$(git -C "$src" rev-parse --short "$only_full")"
  last_full="$(git log --format=%s | sed -n 's/^mirror: 원본 \([0-9a-f]*\) 반영$/\1/p' | awk 'NR==1')"   # head 는 SIGPIPE → pipefail 로 중단될 수 있어 awk
  if [ -n "$last_full" ] && git -C "$src" cat-file -e "$last_full^{commit}" 2>/dev/null; then
    git -C "$src" show "$last_full:README.md" > "$src_readme" 2>/dev/null || : > "$src_readme"
    strip_persona --file "$src_readme" --no-check
    last_date="$(git -C "$src" log -1 --format=%cd --date=format:%Y.%m.%d "$last_full")"
    bash "$share/share/build-release-notes.sh" "$src_readme" "$last_full" "$last_date"
  fi
  git add -A -- "$only" README.md
  fix_links_index
  if git diff --cached --quiet; then
    echo "변경 없음 ($only · 원본 $only_sha)"
    exit 0
  fi
  guard_check
  git commit -q -F - <<EOF
mirror($(basename "$only")): 원본 $only_sha 반영

원본 커밋: $only_full
범위: $only (부분 반영 — 나머지 폴더는 주간 전체 미러)
EOF
  echo "반영 -> $(git log -1 --format='%h %s')"
  git diff --stat HEAD~1 HEAD 2>/dev/null | tail -1 || true
  if [ "$no_push" -eq 0 ]; then
    git push -q origin HEAD:main
    echo "푸시 완료"
    echo "슬랙: 다음 09:10 하루치 묶음 게시 예정"
  fi
  exit 0
fi
git -c core.quotepath=off ls-files | { grep -vE "$PROTECT_RE" || true; } | while IFS= read -r f; do
  if [ ! -e "$tmp/$f" ]; then
    git rm -q -f -- "$f"
  fi
done

# 5) 덮어쓰기 + 커밋
cp -R "$tmp/." "$share/"
src_date="$(git -C "$src" log -1 --format=%cd --date=format:%Y.%m.%d origin/main)"
bash "$share/share/build-release-notes.sh" "$src_readme" "$src_sha" "$src_date"
git add -A
fix_links_index
if git diff --cached --quiet; then
  echo "변경 없음 (원본 $src_sha)"
  echo "슬랙: 새 반영 없음 — 게시 대상 아님"
  exit 0
fi
guard_check
git commit -q -m "mirror: 원본 $src_sha 반영"
echo "반영 -> $(git log -1 --format='%h %s')"
git diff --stat HEAD~1 HEAD 2>/dev/null | tail -1 || true

if [ "$no_push" -eq 0 ]; then
  git push -q origin HEAD:main
  echo "푸시 완료"
  # 슬랙 채널 게시는 바로 하지 않고 매일 09:10 하루치 묶음으로 (작업 스케줄러 dykim-share-slack-daily)
  echo "슬랙: 다음 09:10 하루치 묶음 게시 예정"
fi
