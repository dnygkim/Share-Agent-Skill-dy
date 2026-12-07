#!/usr/bin/env bash
# 전송 파일을 Figma upload_assets 의 submitUrl 로 올리고 placedOnNodeId 를 모아 보여 준다.
#   사용: bash scripts/figma_upload.sh <submitUrl 이 한 줄에 하나씩 든 파일> <전송 파일…>
#   결과: 파일마다 「placedOnNodeId  파일 이름」 한 줄 → figma_build.js 의 PAYLOADS 에 넣는다
set -u
usage='사용: bash scripts/figma_upload.sh <submitUrl 이 한 줄에 하나씩 든 파일> <전송 파일…>'
case "${1:-}" in -h|--help) echo "$usage"; exit 0;; esac
[ $# -ge 2 ] || { echo "[ERROR] 인자 부족 — $usage" >&2; exit 2; }
[ -f "$1" ] || { echo "[ERROR] 주소 파일 미발견: $1" >&2; exit 2; }
urls="$1"; shift
i=0
while { IFS= read -r url || [ -n "$url" ]; } && [ $# -gt 0 ]; do
  url="${url%$'\r'}"
  [ -z "$url" ] && continue
  f="$1"; shift; i=$((i + 1))
  res=$(curl -sS -X POST -F "file=@${f};type=image/svg+xml" "$url")
  id=$(printf '%s' "$res" | sed -n 's/.*"placedOnNodeId":"\([^"]*\)".*/\1/p')
  if [ -n "$id" ]; then printf '%s\t%s\n' "$id" "$(basename "$f")"; else printf 'FAIL\t%s\t%s\n' "$(basename "$f")" "$res"; fi
done < "$urls"
[ $# -gt 0 ] && echo "남은 파일 $#개 — submitUrl 부족"
exit 0
