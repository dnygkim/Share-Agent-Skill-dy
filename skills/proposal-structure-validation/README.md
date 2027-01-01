# proposal-structure-validation — 제안서 목차 스킬 (제안 3단계)

RFP 정리 · 이용 흐름 결과를 넣으면 제안서 목차(장 · 절)와 장별 핵심 메시지 한 줄이 나오는 제안 3단계 스킬

## 이렇게 요청

| <div align="center"><sub>상황</sub></div> | <sub>요청 예시</sub> |
|:---|:---:|
| <sub>앞 단계 결과 정리 직후</sub> | <sub>`제안서 목차 짜줘`</sub> |
| <sub>RFP가 목차를 지정한 경우</sub> | <sub>`RFP 지정 목차대로 목차 잡아줘`</sub> |

## 하는 일

- 앞 단계 결과 · RFP 확인
- 장 구성 — RFP 지정 목차가 있으면 그 구성
- 장별 절 구성 · 핵심 메시지 한 줄
- 결과 제시 후 확인 1회

## 산출물

| <div align="center"><sub>열</sub></div> | <sub>내용</sub> |
|:---|:---:|
| <sub>장</sub> | <sub>제안서의 큰 단위</sub> |
| <sub>절</sub> | <sub>장 아래 세부 단위</sub> |
| <sub>핵심 메시지</sub> | <sub>장마다 한 줄</sub> |

- 기본 = 대화 응답의 마크다운 표 · 파일 요청 시 `.md` 저장
- 다음 단계 = [`proposal-slide-builder`](../proposal-slide-builder/README.md)(제안 4단계)

## 설치

- 공유 리포 `share/update.sh`가 `~/.claude/skills/`에 자동 설치
- 설치 뒤 어느 폴더에서든 요청 한 줄 · 슬래시 명령 `/proposal-structure-validation`

## 릴리즈노트

| <div align="center"><sub>요약내용</sub><img width="1" height="1"></div> | <sub>업데이트 일자</sub><img width="1" height="1"> | <sub>소유자</sub><img width="45" height="1"> |
|:---|:---:|:---:|
| <sub>최초 등록 — 모노레포 재구성, 개별 사용 지원</sub> | <sub>2026.07.07</sub> | <sub>김단영</sub> |
