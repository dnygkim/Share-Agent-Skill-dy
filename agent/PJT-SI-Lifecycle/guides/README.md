# guides — 작성 규칙 정본

에이전트가 PRD와 SB를 무슨 내용으로 채울지 정하는 작성 규칙 4종과, 이 리포에서 만든 규칙 3종(추적형 PRD · 화면설계서 FRD 시트 · 디자인 시안)

## 폴더 용도

- PRD · SB 작성 규칙의 정본 · 규칙의 위치는 이 폴더 한 곳 · `scripts/fetch_guide.py`의 읽기 대상
- 역할 분담 = 절차는 `SKILL.md` · 채울 내용은 이 폴더
- 네트워크 · 계정 설정 없이 리포만으로 동작

## 들어 있는 것

| <div align="center"><sub>파일</sub></div> | <sub>내용</sub> | <sub>쓰는 단계</sub> |
|:---|:---:|:---:|
| <sub>`features-list.md`</sub> | <sub>기능 ID ↔ 기능명 · 설명 · 우선순위 · 카테고리 디렉토리 (14분류 91개 · 사용자 기능 13분류 69개 + 어드민 확장 22개)</sub> | <sub>기능 ID 요청 시 맨 먼저 조회</sub> |
| <sub>`prd-structure.md`</sub> | <sub>PRD 9섹션 구조 · 섹션별 작성 규칙 · 화면 타입 17종 체크리스트</sub> | <sub>`SKILL.md` §3 Step 3 · 3.5</sub> |
| <sub>`flowchart-rules.md`</sub> | <sub>Mermaid 도형(기본 6 + 보조 2) · 화살표 · 색 클래스(플로우차트 템플릿 기준) · 작성 원칙 7가지</sub> | <sub>`SKILL.md` §3 Step 2.5 · 착수 C Service Flow</sub> |
| <sub>`sb-writing.md`</sub> | <sub>화면 분리 원칙 · Description에 쓰는 것과 쓰지 않는 것(공통) · 종전 2560 시트의 HTML-to-Figma 호환</sub> | <sub>`SKILL.md` §4 Step 2~3</sub> |
| <sub>`frd-writing.md`</sub> | <sub>화면설계서 기본 양식(FRD 시트 · ETRIBE 화면설계 가이드) · 시트 구성 · 번호 규칙(N · N-k) · 설명 · 와이어 키트 · 화면 플로우(선택 사항) · 입력 파일 · 만들기와 확인</sub> | <sub>`SKILL.md` §4 Step 3~6 · 착수 D-3 화면설계</sub> |
| <sub>`prd-trace-guide.md`</sub> | <sub>추적형 PRD(착수 B PRD 단계의 기본 규격) · 장 구성 · 원고별 표 열 · ID와 연결 · 미결 / 내부 정의 / 가정 블록 · 빌드와 점검</sub> | <sub>`rules/project-kickoff.md` B · 뒤 단계의 PRD 반영</sub> |
| <sub>`exception-check.md`</sub> | <sub>화면마다 돌리는 예외 점검 10항목 · 적는 법(적용 / 확인 필요 / 미해당) · 바뀐 결정의 옛 표현 찾기(`--find` · `retired_terms`) · 같은 규칙을 여러 곳에 적은 때</sub> | <sub>착수 C · D-3 · G-1</sub> |
| <sub>`design-draft.md`</sub> | <sub>디자인 시안 쓰는 법(E 디자인) · 시안 파일 구성 · 화면 계약을 옮기는 표시(`data-screen` · `data-sb` · `data-link`) · 상태 시안 · 화면설계서에서 지키는 것과 시안이 정하는 것 · 토큰 · 한글 서비스 보정 · 하한 · 스킬 사이 지적의 판정</sub> | <sub>`rules/design-track.md` E-2 · E-3</sub> |

- `prd-trace-guide.md`(2026.11.30) · `frd-writing.md`(2026.12.01) · `design-draft.md`(2026.12.03) · `exception-check.md`(2026.12.31) = 이 리포에서 만든 규칙 · `fetch_guide.py` 묶음 밖이라 해당 단계 규칙 문서가 직접 지정

### 여기 없는 것 (이미 리포에 구현)

SB 시트 레이아웃 · CSS 토큰 · 메타 헤더 구조 · KRDS 컴포넌트 카탈로그는 생성기 · 양식에 이미 구현돼 있어 미수록 · 규칙 위치가 한 곳이라 수정도 한 곳

| <div align="center"><sub>항목</sub></div> | <sub>이 리포에서의 위치</sub> |
|:---|:---:|
| <sub>시트 레이아웃 · 메타 헤더 · 캔버스 치수 · 푸터 CSS</sub> | <sub>`templates/sb-style-block.html` (생성기가 자동 적용)</sub> |
| <sub>KRDS 컴포넌트 · 색상 · 타이포</sub> | <sub>`templates/Commom-sb-styleguide.md`</sub> |
| <sub>챗봇 컴포넌트 카탈로그</sub> | <sub>`scripts/chatbot_components.py` (챗봇 SB 절차 = `rules/admin-sb.md` A-1.1)</sub> |
| <sub>생성 프로세스</sub> | <sub>`SKILL.md` §4</sub> |

## 쓰는 법

### 규칙을 가져오는 방법

- `python scripts/fetch_guide.py --mode {모드} --author "{작성자}"` → 이 폴더의 파일을 모드별로 묶어 출력(stdout)
- stderr에 `[INFO] 작성 규칙: {폴더 경로}` 표시 · 파일을 쓰지 않는 도구
- `--feature-id` · `--action` · `--project-path` · `--offline` = 이전 판 호출 호환용(출력 무관)

### 모드별로 읽는 파일

| <div align="center"><sub>`--mode`</sub></div> | <sub>읽는 파일</sub> |
|:---|:---:|
| <sub>`prd`</sub> | <sub>`prd-structure.md` · `flowchart-rules.md` · `features-list.md`</sub> |
| <sub>`sb` · `sb-mobile` · `sb-pc`</sub> | <sub>`sb-writing.md` · `frd-writing.md` · `features-list.md`</sub> |
| <sub>`feature-list` · `feature-asset`</sub> | <sub>`features-list.md`</sub> |
| <sub>`all`</sub> | <sub>4종 전부</sub> |

### 고칠 때

- 이 폴더 수정 = 다음 요청부터 바로 반영(규칙 위치가 한 곳이라 동기화 대상 부재)
- 받는 PC는 리포 업데이트로 반영(`UPDATE-GUIDE.md`)
