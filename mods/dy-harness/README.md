# dy-harness — 원본 리포 하네스 보조 mod

Claude Code mod(hooks module 플러그인). `agent/proposal`(제안 · 가견적 통합) · `agent/test-runner` · `agent/screen-spec-id`처럼 `CLAUDE.md` + `ORCHESTRATOR.md`(또는 `RULES.md`)가 있는 하네스 폴더에서만 동작. 셸 · OS 전용 명령 없이 파일 읽기와 `python` · `node` 호출만 사용 — Windows · macOS 동일 동작

## 하는 일

| 기능 | 시점 | 내용 |
|---|---|---|
| ① 산출물 저장 점검 · 경고만 | Write · Edit 직후, 셸(빌더 스크립트) 실행 직후, 턴 끝 보충 | `output/` 아래 `.html` · `.md` = 파일명 규칙 · `<head>` revision 메타와 수정 이력 · 서술형/ㅁ 어미 후보 · 자기완결(로컬 .css 링크 · 로컬 절대경로) |
| ② 입력창 위 표시 줄 | 항상 · 턴 끝마다 갱신 | 하네스 · 최근 프로젝트(`_workspace/`) · 최근 단계 파일 · `STATE.md` 미답 질문 수 · 마지막 점검 결과 |
| ③ `/harness-check [파일] [옵션]` | 직접 실행 (별칭 `/deck-check` · `/quote-check`) | 하네스의 일괄 점검 스크립트(`scripts/check_all.py` 또는 `.mjs`)와 ① 점검을 한 번에 실행. 인자 없이 실행 = 가장 최근 산출물 |

- 차단 없이 알리기만: 점검 결과는 도구 결과 뒤 안내(모델 전달) + 알림 한 줄 + 표시 줄
- 같은 파일 · 같은 경고는 한 번만 안내, 고치면 표시 줄이 「점검 통과」로 전환
- 어미 점검 제외: 슬라이드 덱(문체는 `check_style.pl` 담당) · test-runner 리포트(TC 원문) · 따옴표 안 문구 · 값 칸 「없음 · 해당 없음」
- 점검 제외 폴더: `old` · `research` · `refs` · `render` · `toc` · `submit` · `evidence`
- 비대화형 실행(`claude -p` · 예약 작업 · 봇)에서는 전부 꺼지는 구조
- 파일명 · 수정 이력 · 어미 판정 기준 = 전역 규칙(`global-house-style/CLAUDE.md`)

## 설치

- 하네스 폴더에만: `bash mods/install.sh` → `agent/<이름>/.claude/skills/dy-harness/` (그 폴더에서 연 세션에서만 동작 · `sync-skills` 실행 때도 함께 복사)
- 이 PC 모든 세션: `bash mods/install.sh --global` → `~/.claude/skills/dy-harness/` (하네스 폴더 설치본은 겹치지 않게 삭제 · 이후 `install-global.sh` 실행 때 함께 갱신)
- 전역 설치본이 있으면 하네스 폴더 설치는 생략 — 같은 mod의 이중 로드 방지
- 한 세션만: `claude --plugin-dir mods/dy-harness`
- 제거: `bash mods/install.sh --remove [--global]`

## 점검 · 시험

```
claude plugin validate mods/dy-harness
claude plugin test mods/dy-harness        # 시험 10건
```

## 파일

| 파일 | 내용 |
|---|---|
| `hooks/register.tsx` | 훅 본체 — 저장 점검 · 표시 줄 · 명령 |
| `hooks/checks.ts` | 순수 점검 로직(파일명 · 수정 이력 · 어미 · 자기완결 · 단계 표기) |
| `hooks/*.test.ts(x)` | 시험 |
| `types/index.d.ts` | 상태 값 계약 |
