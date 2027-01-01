# rfp-analysis-research — RFP 정리 스킬 (제안 1단계)

RFP · RFI 문서를 넣으면 사업 개요 · 요구사항 목록 · 평가 항목 표가 나오는 제안 1단계 스킬

## 이렇게 요청

| <div align="center"><sub>상황</sub></div> | <sub>요청 예시</sub> |
|:---|:---:|
| <sub>RFP를 받은 직후</sub> | <sub>`이 RFP 정리해줘`</sub> |
| <sub>요구사항 목록만 필요</sub> | <sub>`RFP 요구사항 표로 뽑아줘`</sub> |

## 하는 일

- RFP · RFI 문서 전체 확인
- 사업 개요 · 요구사항 목록 · 평가 항목 표 작성
- 근거 = 받은 문서 내용 한정 · 문서에 없는 값은 `[확인 필요]` 표시
- 결과 제시 후 확인 1회

## 산출물

| <div align="center"><sub>표</sub></div> | <sub>열</sub> |
|:---|:---:|
| <sub>사업 개요</sub> | <sub>항목 · 내용</sub> |
| <sub>요구사항 목록</sub> | <sub>번호 · 요구사항</sub> |
| <sub>평가 항목</sub> | <sub>항목 · 배점</sub> |

- 기본 = 대화 응답의 마크다운 표 · 파일 요청 시 `.md` 저장
- 다음 단계 = [`ux-journey-insight`](../ux-journey-insight/README.md)(제안 2단계)

## 설치

- 공유 리포 `share/update.sh`가 `~/.claude/skills/`에 자동 설치
- 설치 뒤 어느 폴더에서든 요청 한 줄 · 슬래시 명령 `/rfp-analysis-research`

## 릴리즈노트

| <div align="center"><sub>요약내용</sub><img width="1" height="1"></div> | <sub>업데이트 일자</sub><img width="1" height="1"> | <sub>소유자</sub><img width="45" height="1"> |
|:---|:---:|:---:|
| <sub>최초 등록 — 모노레포 재구성, 개별 사용 지원</sub> | <sub>2026.07.07</sub> | <sub>김단영</sub> |
