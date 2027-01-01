# si-lifecycle — PJT-SI-Lifecycle 하네스 보조 mod

Claude Code mod(hooks module). PJT-SI-Lifecycle 리포 안 파일을 다룰 때만 동작. Windows · macOS 동일 동작(셸 · OS 명령 미사용, git만 호출).

## 하는 일

| 기능 | 시점 | 내용 |
|---|---|---|
| ① 저장 직후 점검 · 경고만 | Write · Edit 직후, 스크립트(build_*.py 등) 실행 직후 바뀐 파일 | 산출물(output/ · samples/의 .html · .md) = 파일명 규칙 · HTML `<head>` 수정 이력 · 서술형/ㅁ 어미 후보 / 하네스 파일(scripts · rules · guides · templates · 루트 문서) = Windows · macOS 한쪽 전용 표현 · .ps1 단독 |
| ② 입력창 위 표시 줄 | 항상 · 턴 끝마다 갱신 | 프로젝트 · 현재 단계 · 확인 필요 건수 · 다음 할 일 · 마지막 점검 결과. 진행 중 프로젝트(output/*/progress.md)가 없으면 견본 최근 단계 · 마지막 커밋 |

- 막지 않음: 점검 결과는 도구 결과 뒤 안내(모델에게만) + 알림 한 줄
- 어미 점검 제외: 따옴표 안 문구(UI 문구 · 인용) · 화면 시안 · 퍼블리싱 · 와이어(D-3 · E · F 폴더, pc/ · mobile/ · wire/) · 값 칸 「없음 · 해당 없음」
- 리포 위치: 세션 폴더 · 읽기 · 쓰기 도구 경로 · 셸 명령 속 절대경로의 상위에서 `rules/output-contract.md` + `SKILL.md`를 찾아 인식(세션 폴더 밖 리포도 인식 · 「리포 아님」 판정은 60초만 유지)
- 같은 파일 · 같은 수정 시각은 한 번만 보고

## 설치

- 한 세션만: `claude --plugin-dir <이 폴더>`
- 상시: 리포 marketplace 등록 뒤 `/plugin install si-lifecycle`

## 점검 · 시험

```
claude plugin validate <이 폴더>
claude plugin test <이 폴더>
npx -p typescript@5 tsc -p <이 폴더> --noEmit   # validate의 타입 검사가 메모리 한도로 생략될 때
```
