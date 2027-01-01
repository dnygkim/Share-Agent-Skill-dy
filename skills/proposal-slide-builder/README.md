# proposal-slide-builder — 슬라이드 초안 스킬 (제안 4단계)

확정 목차를 넣으면 장별 슬라이드 초안이 HTML 한 파일로 나오는 제안 4단계 스킬

## 이렇게 요청

| <div align="center"><sub>상황</sub></div> | <sub>요청 예시</sub> |
|:---|:---:|
| <sub>목차 확정 직후</sub> | <sub>`이 목차로 슬라이드 만들어줘`</sub> |
| <sub>장표 초안 필요</sub> | <sub>`제안서 장표 초안 뽑아줘`</sub> |

## 하는 일

- 확정 목차(장 · 절 · 핵심 메시지) 확인
- 전역 규칙의 슬라이드형 골격으로 장별 슬라이드 작성
- 슬라이드 제목 = 장별 핵심 메시지
- 결과 제시 후 확인 1회

## 산출물

| <div align="center"><sub>항목</sub></div> | <sub>내용</sub> |
|:---|:---:|
| <sub>파일</sub> | <sub>슬라이드 초안 `.html` 한 파일</sub> |
| <sub>규격</sub> | <sub>1280×720</sub> |
| <sub>골격 · 스타일</sub> | <sub>전역 규칙의 슬라이드형 골격([`agent/proposal/template/base_template.html`](../../agent/proposal/template/base_template.html)) · 하우스 스타일</sub> |
| <sub>저장 위치</sub> | <sub>지정 경로 · 없으면 현재 작업 폴더</sub> |

- 앞 단계 = [`proposal-structure-validation`](../proposal-structure-validation/README.md)(제안 3단계)

## 설치

- 공유 리포 `share/update.sh`가 `~/.claude/skills/`에 자동 설치
- 설치 뒤 어느 폴더에서든 요청 한 줄 · 슬래시 명령 `/proposal-slide-builder`

## 릴리즈노트

| <div align="center"><sub>요약내용</sub><img width="1" height="1"></div> | <sub>업데이트 일자</sub><img width="1" height="1"> | <sub>소유자</sub><img width="45" height="1"> |
|:---|:---:|:---:|
| <sub>최초 등록 — 모노레포 재구성, 개별 사용 지원</sub> | <sub>2026.07.07</sub> | <sub>김단영</sub> |
