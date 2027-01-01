# 제안서 초안 하네스 (Proposal)

`input/`에 RFP를 넣고 요청하면 요구사항 요약 → 목차 제안 → 장표 초안 3단계로 제안서 초안을 만드는 에이전트 하네스 · 단계마다 결과 확인 후 다음 단계 · 별도 도구 설치 없이 리포만으로 동작

## 한눈에 보기

| <div align="center"><sub>항목</sub></div> | <sub>내용</sub> |
|:---|:---:|
| <sub>목적</sub> | <sub>RFP를 받은 직후 제안서의 요구사항 · 목차 · 장표 뼈대 마련</sub> |
| <sub>넣는 것</sub> | <sub>`input/`의 RFP · 요건서 · 회의록 등 자료</sub> |
| <sub>나오는 것</sub> | <sub>요구사항 요약표 · 목차안(`.md`) + 장표 초안(`.html`) — 저장 위치 `output/{사업명}/`</sub> |
| <sub>시작 방법</sub> | <sub>이 폴더에서 Claude Code 실행 → `CLAUDE.md` 자동 로딩 → 요청 한 줄</sub> |
| <sub>스타일 · 파일명</sub> | <sub>하우스 스타일 · 컬러 3종 질문 · 파일명 · 거버닝 메시지 = 전역 규칙 적용([`global-house-style/CLAUDE.md`](../../global-house-style/CLAUDE.md)) · 컬러 질문의 Primary 제안값 = 발주처 로고 메인색</sub> |
| <sub>주의</sub> | <sub>`input/` · `output/` 깃 추적 제외 · RFP 내용의 외부 서비스 입력 금지 · 결과물은 제출 전 검토 필수</sub> |

## 진행 단계

| <div align="center"><sub>단계</sub></div> | <sub>하는 일</sub> | <sub>결과물</sub> |
|:---|:---:|:---:|
| <sub>① 자료 읽기 · 요구사항 요약</sub> | <sub>`input/`의 RFP를 읽고 사업 개요 · 요구사항 · 평가 항목을 표 하나로 정리</sub> | <sub>요구사항 요약표(`.md`)</sub> |
| <sub>② 목차 제안</sub> | <sub>장 구성과 장별 핵심 메시지 한 줄</sub> | <sub>목차안(`.md`)</sub> |
| <sub>③ 장표 초안</sub> | <sub>확정 목차를 `template/base_template.html` 골격의 HTML 장표로 작성</sub> | <sub>장표 초안(`.html`)</sub> |

- 단계마다 결과 제시 → 확인 1회 → 확정 후 다음 단계

## 이렇게 요청

| <div align="center"><sub>상황</sub></div> | <sub>요청 예시</sub> | <sub>진행</sub> |
|:---|:---:|:---:|
| <sub>전체 진행</sub> | <sub>`이 RFP로 제안서 만들어줘`</sub> | <sub>① → ② → ③</sub> |
| <sub>요구사항 요약</sub> | <sub>`RFP 요구사항만 정리해줘`</sub> | <sub>① 단독</sub> |
| <sub>목차 제안</sub> | <sub>`제안서 목차만 짜줘`</sub> | <sub>② 단독</sub> |
| <sub>장표 작성</sub> | <sub>`이 목차로 장표 초안 만들어줘`</sub> | <sub>③ 단독</sub> |

- 단계 하나만 요청하면 그 단계만 진행 · 앞 단계 결과가 없으면 `input/` 자료로 대체

## 시작하기

1. `input/`에 RFP · 요건서 등 자료 복사
2. 이 폴더에서 Claude Code 실행(`cd ~/Documents/Share-Agent-Skill-dy/agent/proposal` → `claude`)
3. 「이 RFP로 제안서 만들어줘」 입력

## 폴더 구성

```
agent/proposal/
├── CLAUDE.md               # 동작 규칙(자동 로딩)
├── README.md               # 개요(이 문서)
├── .gitignore              # input · output 추적 제외
├── input/                  # RFP 등 입력 자료
├── output/                 # 산출물 · 사업별 하위 폴더(실행 시 생성)
└── template/
    └── base_template.html  # 장표 골격(1280×720)
```

## 릴리즈노트

| <div align="center"><sub>요약내용</sub><img width="1" height="1"></div> | <sub>업데이트 일자</sub><img width="1" height="1"> | <sub>소유자</sub><img width="45" height="1"> |
|:---|:---:|:---:|
| <sub>최초 등록 — RFP 기반 제안서 초안 하네스</sub> | <sub>2026.07.07</sub> | <sub>김단영</sub> |
