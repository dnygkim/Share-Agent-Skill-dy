# mods — Claude Code mod 모음

하네스 작업을 돕는 Claude Code mod(hooks module 플러그인) 정본 폴더. mod = Claude Code의 화면 · 동작을 바꾸는 플러그인(저장 점검 · 입력창 위 표시 줄 · 슬래시 명령 등). 스킬(`skills/`)이 「무엇을 어떻게 만들지」라면 mod는 「만드는 동안 무엇을 자동으로 확인하고 보여 줄지」

## 들어 있는 것

| <div align="center"><sub>mod</sub></div> | <sub>대상</sub> | <sub>하는 일</sub> |
|:---|:---:|:---:|
| <sub>[`dy-harness`](dy-harness/README.md)</sub> | <sub>`agent/proposal`(제안 · 가견적 통합) · `test-runner` · `screen-spec-id`</sub> | <sub>산출물 저장 점검(파일명 · 수정 이력 · 어미 · 자기완결 · 경고만) · 입력창 위 단계 표시 줄 · `/harness-check`(하네스 일괄 점검 스크립트 실행)</sub> |

## 설치

```bash
bash mods/install.sh            # 하네스 폴더에만 (그 폴더에서 연 세션에서만 동작)
bash mods/install.sh --global   # 이 PC 모든 세션 (하네스 폴더 설치본은 겹치지 않게 삭제)
bash mods/install.sh --remove   # 제거 (--global 과 함께 쓰면 전역 설치본 제거)
```

- `sync-skills.sh` · `.ps1` 실행 때 하네스 폴더 설치본도 함께 갱신, 전역 설치본이 있으면 하네스 폴더 설치 생략(이중 로드 방지)
- 전역 설치본은 `install-global.sh` 실행 때 함께 갱신 — 처음 한 번만 `--global`로 설치
- 비대화형 실행(`claude -p` · 예약 작업 · 봇)에서는 mod가 스스로 꺼지는 구조
- 처음 불러올 때 Claude Code가 플러그인 사용 여부를 묻는 경우 있음

## 하네스 일괄 점검 스크립트 (mod 없이도 실행)

| <div align="center"><sub>하네스</sub></div> | <sub>명령</sub> | <sub>묶은 점검</sub> |
|:---|:---:|:---:|
| <sub>proposal · 제안 트랙</sub> | <sub>`python scripts/check_all.py <덱> [--track proposal] [--prev auto] [--ws …] [--round n] [--release --client "…"]`</sub> | <sub>파일명 · 수정 이력 · 문체(check_style) · 장표(check_slides) · 변경분(diff_deck)</sub> |
| <sub>proposal · 가견적 트랙</sub> | <sub>`python scripts/check_all.py <html> [--track estimate] [--allow "…"] [--ws …] [--calc] [--old "…"]`</sub> | <sub>파일명 · 수정 이력 · 발명 클래스 · 샘플 유출 · 스타일 주입 · 옛 수치 잔존 · 검산</sub> |
| <sub>test-runner</sub> | <sub>`node scripts/check_all.mjs --latest` · `--run <run.json> --finish --name "<파일명>"`</sub> | <sub>결과 엑셀 · HTML 리포트 생성 + 자기검증 6항목</sub> |

- 모두 `--latest`(가장 최근 산출물 · 회차) 지원, 마지막 줄 「결과: 통과 / 보완 필요」 · 종료코드 0 / 1
- proposal `check_all.py` = 트랙 분기(`--track` 생략 시 자동 판별) → `check_all_proposal.py` · `check_all_estimate.py`
- Code Mode 세션에서는 한 스크립트 안에서 이 명령 하나만 실행하면 점검 전체가 끝나는 구조

## 새 mod 추가

- `mods/<이름>/`에 `.claude-plugin/plugin.json` + `hooks/hooks.json` + 훅 모듈 + `README.md`
- `claude plugin validate` · `claude plugin test` 통과 뒤 위 표에 행 추가
- 시험 자료에 고객 · 사업 이름, PC 경로 사용 금지(민감정보 가드)

## 릴리즈노트

| <div align="center"><sub>요약내용</sub><img width="1" height="1"></div> | <sub>업데이트 일자</sub><img width="1" height="1"> | <sub>소유자</sub><img width="45" height="1"> |
|:---|:---:|:---:|
| <sub>최초 등록 — `dy-harness` mod(산출물 저장 점검 · 단계 표시 줄 · `/harness-check`) · 설치 스크립트 `install.sh` · 하네스 일괄 점검 스크립트(proposal `check_all.py` 제안 · 가견적 트랙, test-runner `check_all.mjs`) 안내</sub> | <sub>2026.12.03</sub> | <sub>김단영</sub> |
