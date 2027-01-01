# ux-journey-insight — 이용 흐름 정리 스킬 (제안 2단계)

서비스 설명이나 RFP 정리 결과를 넣으면 「단계 · 사용자 행동 · 불편」 3열 표가 나오는 제안 2단계 스킬

## 이렇게 요청

| <div align="center"><sub>상황</sub></div> | <sub>요청 예시</sub> |
|:---|:---:|
| <sub>RFP 정리 직후</sub> | <sub>`이 서비스 이용 흐름 정리해줘`</sub> |
| <sub>불편 사항만 필요</sub> | <sub>`사용자 불편 표로 정리해줘`</sub> |

## 하는 일

- 대상 서비스와 주 사용자 확인
- 이용 흐름 단계 구분
- 단계별 사용자 행동 · 불편 정리
- 결과 제시 후 확인 1회

## 산출물

| <div align="center"><sub>열</sub></div> | <sub>내용</sub> |
|:---|:---:|
| <sub>단계</sub> | <sub>이용 흐름의 단계명</sub> |
| <sub>사용자 행동</sub> | <sub>그 단계에서 사용자가 하는 일</sub> |
| <sub>불편</sub> | <sub>그 단계에서 겪는 불편</sub> |

- 기본 = 대화 응답의 마크다운 표 하나 · 파일 요청 시 `.md` 저장
- 다음 단계 = [`proposal-structure-validation`](../proposal-structure-validation/README.md)(제안 3단계)

## 설치

- 공유 리포 `share/update.sh`가 `~/.claude/skills/`에 자동 설치
- 설치 뒤 어느 폴더에서든 요청 한 줄 · 슬래시 명령 `/ux-journey-insight`

## 릴리즈노트

| <div align="center"><sub>요약내용</sub><img width="1" height="1"></div> | <sub>업데이트 일자</sub><img width="1" height="1"> | <sub>소유자</sub><img width="45" height="1"> |
|:---|:---:|:---:|
| <sub>최초 등록 — 모노레포 재구성, 개별 사용 지원</sub> | <sub>2026.07.07</sub> | <sub>김단영</sub> |
