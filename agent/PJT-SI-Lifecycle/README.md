# PJT-SI-Lifecycle — SI 프로젝트 생명주기(요구사항 → 설계 → 디자인 → 퍼블리싱 → 검수) 산출물 에이전트

> 처음 쓰는 사람은 **[사용 가이드 `GUIDE.md`](GUIDE.md)** 부터 — 단계 구성 · 흐름 도식 · 요청 방법 · 폴더 구조

기능 ID(예 `A-02`)나 신규 서비스명을 말로 요청하면 PC/모바일 B2C 웹사이트의 PRD(명세서 `.md`)와 SB(화면설계서 · 와이어프레임 HTML)를 만드는 에이전트 하네스. 신규 서비스는 A 요구사항 정의 → B PRD(추적형 · HTML 한 파일) → C Service Flow(플로우차트 · Mermaid + Figma) → D IA & 화면코드 & 화면설계(IA → 화면명세서 → 화면설계서 HTML + Figma) → E 디자인(방향 수립 → 시안 제작 → 전체 화면 상세 디자인) → F 퍼블리싱(마크업 환경 확인 → 전체 화면 퍼블리싱 → 코딩리스트) → G 검수(문서 검수 → 테스트케이스 생성 → 테스트 실행 · SEO · GEO 점검)를 한 흐름으로 진행 · H 커뮤니케이션(산출물 관리계획서 · 회의록 · 정기보고 · WBS · 통합관리대장)은 수시 · 프로젝트 시작 때 산출물 규정(H-1)을 먼저 정할지 안내 · 단계 이름을 몰라도 자연어 요청에서 단계와 스킬을 제시한 뒤 진행 · 단계 하나만 따로 요청 가능 · 모든 단계에서 산출물 형태(기존 규격 문서 / HTML / 내 양식 · 제작 사이즈)를 먼저 확인(양식이 없으면 기본 규격 + 샘플 제시), 별도 계정 · 접속 설정 없이 리포만으로 동작

## 한눈에 보기

| <div align="center"><sub>항목</sub></div> | <sub>내용</sub> |
|:---|:---:|
| <sub>목적</sub> | <sub>기능 단위 PRD(명세서)와 SB(화면설계서 · 와이어프레임) 작성 자동화 · 신규 서비스는 요구사항 정의부터 디자인 · 퍼블리싱 · 검수까지 A ~ H 단계 · 착수 PRD = 요구사항 · 정책 · 화면 · 데이터를 이은 추적형 PRD(HTML 한 파일 · 화면 대응 방식 · SEO · GEO 적용 명시) · 플로우차트 = Mermaid + Figma · 화면설계서 = HTML 파일 + Figma 파일(Figma MCP 즉시 생성) · 디자인 = 방향 수립 → 시안 제작 → 전체 화면 상세 디자인 · 퍼블리싱 = 마크업 환경 확인 → 전체 화면 퍼블리싱(HTML · SCSS · JavaScript) → 코딩리스트 · 검수 = 문서 검수 → 테스트케이스 엑셀 → 브라우저 실행 결과를 같은 엑셀에 기입 → SEO · GEO 점검(검색 · AI 답변 노출 12항목 · SEO · GEO 적용 대상일 때) · SEO · GEO = PRD · 설계 · 디자인 · 퍼블리싱 진입 때 적용 대상 여부 먼저 확인 후 단계마다 반영 · 커뮤니케이션 = 산출물 관리계획서 · 회의록 · 정기보고 · WBS · 통합관리대장(수시)</sub> |
| <sub>이럴 때 사용</sub> | <sub>공통 기능(회원가입 · 로그인 등) PRD 작성 · 기존 PRD에서 화면설계서 추출 · 신규 서비스 착수(요구사항 정의 → PRD → Service Flow → IA → 화면코드 → 화면설계 → 디자인 → 퍼블리싱 → 검수) · 어드민(백오피스) 화면설계 · 요구사항 정의서 · 플로우차트 검토 · IA · 화면명세서 · 디자인 시안 · 퍼블리싱 · 코딩리스트 · 테스트케이스 · 테스트 실행 · SEO · GEO 점검 · 산출물 규정 · 회의록 · 주간보고 같은 단계 단독 작업</sub> |
| <sub>넣는 것</sub> | <sub>기능 ID 또는 기능명(`guides/features-list.md` 14분류 91개) · 기존 PRD `.md` 경로 · 신규 서비스명 · (어드민) 시안 이미지 · 설명 또는 세부기능정의 워크북 xlsx</sub> |
| <sub>나오는 것</sub> | <sub>9섹션 PRD `.md`(Mermaid 플로우차트 포함) · 화면별 SB HTML(FRD 시트 · ETRIBE 화면설계 가이드, 화면 1개 = 파일 1개) · (착수) 요구사항 정의서 `.xlsx` · 추적형 PRD `.html` · 플로우차트 `.md` + Figma · IA `.xlsx` · 화면명세서 `.xlsx` · 화면설계서 HTML + Figma · (E 디자인) 디자인 시안 프롬프트 `.md` · 시안 HTML · 시안 보드 · 시안 검사 리포트 `.md` · (F 퍼블리싱) 화면별 퍼블리싱 HTML · SCSS · JavaScript · 코딩리스트 `.html` · (G 검수) QA 검토 리포트 `.md` · 테스트케이스 `.xlsx` · 테스트 실행 결과 `.xlsx` + `.html` · SEO · GEO 점검 리포트 `.md` · (H 커뮤니케이션) 산출물 관리계획서 `.html` · 회의록 `.xlsx` · 주간보고 `.pptx` · WBS `.xlsx` + `.html` · WBS 상세판 `.xlsx` · 통합관리대장 `.xlsx` + `.html`</sub> |
| <sub>저장 위치</sub> | <sub>기본 모드 = 작업 폴더의 `01. 공통 기능/{카테고리}/PRD/` · `SB/` · 착수 = `output/{slug}/` · 어드민 SB = `~/Downloads/SB_어드민/`</sub> |
| <sub>시작 방법</sub> | <sub>설치 = [`ONBOARDING.md`](ONBOARDING.md) · 하네스 폴더에서 Claude Code 실행 → `CLAUDE.md` 자동 로딩 → 자연어 요청 · 업데이트 = [`UPDATE-GUIDE.md`](UPDATE-GUIDE.md)</sub> |
| <sub>연계</sub> | <sub>`.claude/skills/requirements-generator`(사본) = A 요구사항 정의 · `.claude/skills/flowchart-defense`(사본) = C Service Flow 방어설계 점검 · `.claude/skills/ia-builder`(제작 신지은 · 사본) = D-1 IA · `screen-spec-id/`(사본) = D-2 화면코드(화면ID 채번 · 화면명세서 엑셀) · `.claude/skills/qa-master`(사본) = G-1 검수 · G-2 테스트케이스 생성 · `test-runner/`(사본) = G-3 테스트 실행 · `templates/communication/산출물관리계획서.md`(양식) = H-1 산출물 관리계획서 · `.claude/skills/meeting-minutes`(사본) = H-2 회의록 · `.claude/skills/weekly-report`(사본) = H-3 정기보고 · `.claude/skills/wbs-generator`(사본) + `scripts/pm_ledger.py` = H-4 WBS · H-5 통합관리대장 · `scripts/wbs_detail.py` = H-4 WBS 상세판 · 디자인 스킬 6종(외부 연동) = E 디자인 · `scripts/publish_track.py` = F 퍼블리싱(코딩리스트 생성 · 누락 점검) · `scripts/seo_geo.py` = G-4 SEO · GEO 점검(12항목 측정 · 리포트 원고) · 외부 SEO · GEO 스킬(선택 설치) = G-4 보조 · 사본 출처와 갱신은 `LINKED.md` · Figma MCP = C 플로우차트 · D-3 화면설계서의 Figma 파일 생성</sub> |

## 이렇게 요청

단계 이름을 정확히 말하지 않아도 되는 자연어 요청 · 요청 문장에서 해당 단계(A ~ H)와 쓰는 스킬 · 에이전트 · 도구를 먼저 제시한 뒤 진행(해석 기준 정본 `rules/routing.md`)

| <div align="center"><sub>상황</sub></div> | <sub>요청 예시</sub> | <sub>나오는 것</sub> |
|:---|:---:|:---:|
| <sub>**SB만 만들기** · 기존 PRD 보유</sub> | <sub>`A-01 PRD에서 SB 생성` · `A-01 SB 만들어줘`</sub> | <sub>화면별 SB HTML (모바일 또는 PC 한 종류)</sub> |
| <sub>**PRD부터 만들기** · 기능 ID만 보유</sub> | <sub>`A-02 PRD 만들어줘`</sub> | <sub>9섹션 PRD `.md` (Mermaid 플로우차트 포함)</sub> |
| <sub>**PRD + SB 한 번에** (통합)</sub> | <sub>`A-04 기획해줘` · `회원가입 기획해줘`</sub> | <sub>PRD 작성 → SB 진행 확인 → 화면별 SB HTML</sub> |
| <sub>**처음부터 · 프로젝트 착수** · 기능 ID 없는 신규 서비스</sub> | <sub>`테스트커머스 서비스 기획해줘` · `새 프로젝트 시작` · `처음부터 전체 진행해줘`</sub> | <sub>산출물 규정(H-1)을 먼저 정할지 안내 → A부터 순서대로 · 산출물 형태 확인 → A 요구사항 정의서 → B PRD → C 플로우차트 → D IA 엑셀 · 화면명세서 엑셀 · 화면설계서(HTML + Figma) → E 디자인 → F 퍼블리싱 → G 검수</sub> |
| <sub>**A 요구사항 정의**</sub> | <sub>`요구사항 정리해줘` · `이 회의록으로 요구사항 정의서 만들어줘`</sub> | <sub>`requirements-generator` 스킬 · 요구사항 정의서 엑셀</sub> |
| <sub>**B PRD** — 서비스 기능 및 정책정의</sub> | <sub>`PRD 만들어줘` · `정책 정리해줘`</sub> | <sub>`req_to_prd.py` · `build_prd.py` · 추적형 PRD HTML(화면 대응 방식 명시)</sub> |
| <sub>**C Service Flow**</sub> | <sub>`플로우 그려줘` · `서비스 흐름 정리해줘` · `이 흐름도 방어설계 해줘`</sub> | <sub>`flowchart-defense` 스킬 · `flow_to_figma.py` · 플로우차트 `.md` + Figma</sub> |
| <sub>**D-1 IA**</sub> | <sub>`IA 뽑아줘` · `메뉴 구조 잡아줘`</sub> | <sub>`ia-builder` 스킬 · IA 엑셀</sub> |
| <sub>**D-2 화면코드**</sub> | <sub>`화면코드 생성` · `화면ID 채번해줘` · `이 IA로 화면명세서 만들어줘`</sub> | <sub>`screen-spec-id` 하네스 · 화면명세서 엑셀(화면ID 채번 결과)</sub> |
| <sub>**D-3 화면설계**</sub> | <sub>`화면설계서 만들어줘` · `스토리보드 그려줘` · `와이어 잡아줘`</sub> | <sub>`build_frd.py` · `frd_to_figma.py` · 화면설계서 HTML + Figma</sub> |
| <sub>**E-1 디자인 방향 수립**</sub> | <sub>`디자인 방향 잡아줘` · `무드 · 컨셉 제안해줘`</sub> | <sub>`ui-ux-pro-max` · `impeccable` · `taste-skill`(설득 화면) · Astryx(작업 화면의 틀 · 쓸 때) · 디자인 시안 프롬프트 `.md`(설득 화면 = 뽑기 → 첫 화면 미리보기 확정 · 그 밖 = 방향 후보 → 선택)</sub> |
| <sub>**E-2 시안 제작**</sub> | <sub>`디자인 시안 추출해줘` · `메인 시안 만들어줘` · `이 시안 검사해줘`</sub> | <sub>`taste-skill`(설득 화면 · 마감 게이트) · `impeccable`(작업 · 읽기 화면 · 기준 문서) · Astryx(작업 화면 — 참고 / 제작) · `frontend-design`(한 장만 빠르게 — taste-skill 미사용 시) · `hallmark` · `web-design-guidelines` · 대표 화면 시안 HTML · 시안 검사 리포트 · 시안 확정</sub> |
| <sub>**E-3 상세 디자인 제작**(전체 페이지)</sub> | <sub>`전체 화면 디자인해줘` · `상세 디자인 진행해줘`</sub> | <sub>`taste-skill`(설득 화면) · `impeccable` · Astryx(작업 화면 · 쓸 때) · `design_track.py` · 화면코드 기준 전 화면 시안 HTML · 시안 보드(+ Figma)</sub> |
| <sub>**F 퍼블리싱**</sub> | <sub>`퍼블리싱해줘` · `마크업 진행해줘` · `코딩리스트 만들어줘`</sub> | <sub>`publish_track.py` · F-1 마크업 환경 확인 → F-2 전체 화면 퍼블리싱(정적 HTML · SCSS · JavaScript 또는 React) → F-3 코딩리스트 HTML(링크는 새 탭)</sub> |
| <sub>**G-1 검수**</sub> | <sub>`검수해줘` · `이 기획서 QA해줘` · `빠진 것 확인해줘`</sub> | <sub>`qa-master` 스킬(모드 2) · QA 검토 리포트 `.md`</sub> |
| <sub>**G-2 테스트케이스 생성**</sub> | <sub>`테스트케이스 만들어줘` · `TC 뽑아줘`</sub> | <sub>`qa-master` 스킬(모드 1) · 테스트케이스 엑셀</sub> |
| <sub>**G-3 테스트 실행 및 결과 기입**</sub> | <sub>`PC에서 이 TC 돌려줘` · `테스트 결과 기입해줘`</sub> | <sub>`test-runner` 하네스 · 브라우저 실행 → 같은 엑셀에 결과 기입 + HTML 리포트</sub> |
| <sub>**G-4 SEO · GEO 점검**</sub> | <sub>`SEO 점검해줘` · `검색 최적화 확인해줘` · `AI 검색 노출 점검해줘`</sub> | <sub>`seo_geo.py`(퍼블리싱 화면 12항목 측정) · (설치돼 있으면) 외부 SEO · GEO 스킬 · SEO · GEO 점검 리포트 `.md`</sub> |
| <sub>**H-1 산출물 관리계획서**</sub> | <sub>`산출물 규정 정해줘` · `파일명 규칙 알려줘` · `버전 어떻게 올려`</sub> | <sub>`templates/communication/산출물관리계획서.md` 양식 · 산출물 관리계획서 HTML(프로젝트 코드 · 단계코드 · 파일명 · 버전 · 개정이력 · 단계별 산출물 목록과 문서 형태 · 저장 폴더)</sub> |
| <sub>**H-2 회의록**</sub> | <sub>`회의록 작성해줘` · `이 녹취록 회의록으로 정리해줘`</sub> | <sub>`meeting-minutes` 스킬 · 회의록 엑셀(회의 개요 · 회의 내용 · TO-DO · 이슈)</sub> |
| <sub>**H-3 정기보고**</sub> | <sub>`이번 주 주간보고 만들어줘` · `정기보고 작성해줘`</sub> | <sub>`weekly-report` 스킬 · 주간보고 PPT(W1 / W2)</sub> |
| <sub>**H-4 WBS**</sub> | <sub>`WBS 만들어줘` · `작업 일정표 짜줘`</sub> | <sub>`wbs-generator` 스킬 · `pm_ledger.py` · 구글 스프레드시트용 엑셀 + HTML(진척 요약 · 일정표)</sub> |
| <sub>**H-4 WBS 상세판**</sub> | <sub>`WBS 상세 버전 만들어줘` · `화면별 진척표 만들어줘`</sub> | <sub>`wbs_detail.py` · 화면코드 한 줄마다 기획 · 디자인 · 퍼블리싱 · 개발 일정 · 진척 · 담당자를 체크하는 구글 스프레드시트용 엑셀(단위진척 + 단위별 시트)</sub> |
| <sub>**H-5 통합관리대장**</sub> | <sub>`통합관리대장 만들어줘` · `이슈 등록해줘` · `인력 현황 정리해줘`</sub> | <sub>`pm_ledger.py` · 이슈 관리 대장 · WBS · 인력 현황(구글 스프레드시트용 엑셀 + HTML)</sub> |
| <sub>**이어서 · 중간부터** · 진행 중인 프로젝트나 가진 자료</sub> | <sub>`테스트커머스 이어서 진행해줘` · `이 IA로 화면명세서부터 만들어줘`</sub> | <sub>`progress.md` 기준 다음 단계부터 · 받은 자료는 해당 단계 대체</sub> |
| <sub>**어드민 분기** · 관리자(백오피스) 화면</sub> | <sub>`관리자 화면 SB` · `어드민 정의서로 PRD` · `챗봇 SB 만들고 싶어`</sub> | <sub>어드민 SB HTML(템플릿 3종) · 워크북 기반 PRD `.md`</sub> |
| <sub>**부분 수정**</sub> | <sub>`A-01-003 화면 4번 항목 문구 수정` · `A-01-003 화면 추가`</sub> | <sub>기존 PRD · SB 파일 직접 수정</sub> |

- 기능 ID가 언급되면 항상 기본 모드(SB · PRD · 통합) · 프로젝트 착수는 기능 ID 없이 서비스 자체를 처음부터 정의하는 요청 전용
- 어드민 분기는 「어드민」 · 「관리자」 · 「챗봇 SB」 키워드가 명시된 요청에서만 적용
- 자연어 요청의 응답 순서 = 해석한 단계와 쓰는 스킬 · 에이전트를 한두 줄로 제시(예 「D-2 화면코드 — screen-spec-id 절차로 진행. 필요한 것: IA 엑셀」) → 앞 단계 산출물 확인(진행 기록 · 받은 파일) → 산출물 형태 확인 → 그 단계 실행
- 두 단계 이상에 걸리는 요청은 순서 제시 · 어느 단계인지 갈리는 요청은 후보 제시 후 선택
- 단계 하나만 요청하면 그 단계의 산출물 하나 · 다음 단계로 자동 진행 금지(`rules/stage-single.md`) · H 커뮤니케이션(산출물 관리계획서 · 회의록 · 정기보고 · WBS · 통합관리대장)은 순서와 무관하게 요청 시 진행 · 산출물 규정(H-1)은 프로젝트 시작 때 먼저 안내

### 예시 대화

```
사용자: A-02 PRD 만들어줘
Claude: 작성자명을 입력해주세요 (예: 김기획, 박PM 등)
사용자: 김기획
Claude: [A-02 로그인 (이메일/ID)] PRD 작성 전에 프로세스를 알려주세요  A) 단계별 글  B) 이미지 첨부  C) 비슷한 PRD 참고  D) 일반 패턴(자동)  E) 다른 PRD 패턴 차용
사용자: D
Claude: [A-02 플로우 초안] (Mermaid 플로우차트) OK신가요? 수정사항 있으면 말씀해주세요
사용자: OK
Claude: [A-02 PRD 체크리스트 검증] 아래 화면의 정의가 필요한 항목입니다. 한 번에 답변해주세요 (항목별 답변 · 패턴 따라가자 · 스킵)
```

프로젝트 착수 · 형태 질문 예시

```
사용자: 테스트커머스 서비스 기획해줘
Claude: 서비스명 「테스트커머스」로 진행합니다. 프로젝트 코드는 TCM으로 제안드립니다. 이대로 쓸까요?
사용자: 좋아
Claude: 산출물 규정(파일명 · 버전 · 단계코드 · 문서 형태)을 먼저 정할까요? 정하시면 H-1 산출물 관리계획서부터 만들고, 건너뛰면 기본 규정으로 진행합니다
사용자: 기본 규정으로
Claude: (디바이스 · 화면 대응 방식(반응형 / 적응형) → 작성자명 순서로 질문)
사용자: 둘 다 · 반응형 / 김기획
Claude: [산출물 형태 확인] A ~ D 단계의 문서 형태(기존 규격 문서 / HTML / 내 양식)와 제작 사이즈 표입니다. 기본 규격과 샘플을 함께 적었습니다. 쓰시는 양식이 있는 단계는 파일 경로를 알려 주세요
사용자: D-2는 샘플타입1, 나머지는 기본으로
Claude: output/test-commerce/ 폴더와 진행 기록을 만들었습니다. A 요구사항 정의 — 형태: 기존 규격 문서(요구사항 정의서 엑셀) · 받은 자료에서 요구사항부터 정리합니다
        현황 — A 요구사항 진행 · B PRD — · C Flow — · D-1 IA — · D-2 화면코드 — · D-3 화면설계 —   다음: 요구사항 확정
```

자연어 요청 · 단계와 스킬 제시 예시

```
사용자: 화면코드 생성해줘
Claude: D-2 화면코드 — screen-spec-id 절차로 진행합니다. 필요한 것: IA 엑셀 · 진행 기록에 확정된 IA가 있어 그 파일을 씁니다
        [산출물 형태 확인] 화면명세서 — 기존 규격 문서(엑셀) / HTML / 내 양식 중 어느 형태로 만들까요?
사용자: 기본으로
Claude: D-2 화면코드 — 형태: 기존 규격 문서(화면명세서 엑셀) · 채번규칙부터 확인합니다
```

## 진행 단계

### 모든 모드 공통

- 첫 작성 규칙 로드 전 **작성자명** 질문 필수(착수 모드는 서비스명 · 디바이스 다음) · 작업 내내 재사용(재입력 생략) · 작성 규칙 로드 기록(`--author`)에 사용
- SB는 **한 번에 한 종류**(모바일 또는 PC) · 둘 다 필요하면 한쪽 완료 후 별도 요청으로 다른 쪽
- 단계 진입 전 **산출물 형태 확인** 필수 · 확인 항목 = 문서 형태(기존 규격 문서 / HTML / 내 양식) · 제작 사이즈 · 그 밖의 단계별 선택 · 기본 규격 + 샘플 제시 · 답이 없거나 「알아서」면 기존 규격 문서 + 기본 사이즈로 제작 후 진행 기록에 기재 · HTML 선택 시 표 구성 · 항목은 기존 규격과 같은 자기완결 단일 HTML · 양식 파일을 받으면 구조 대응표 승인 후 그 양식으로 제작(`rules/output-contract.md`)
- 승인 게이트(**GATE**)에서는 답을 받기 전 다음 단계 진행 보류

### ① SB만 만들기 (기존 PRD)

```
① 작성자명 → ② 모바일 / PC 선택 → ③ 작성 규칙 로드 → ④ 화면 분리 → ⑤ 화면별 본문 작성 → ⑥ SB HTML 생성 → ⑦ 결과 보고
```

| <div align="center"><sub>단계</sub></div> | <sub>하는 일</sub> | <sub>사용자 할 일</sub> | <sub>결과물</sub> |
|:---|:---:|:---:|:---:|
| <sub>①</sub> | <sub>작성자명 질문</sub> | <sub>이름 입력(예 `김기획`)</sub> | <sub>—</sub> |
| <sub>②</sub> | <sub>양식 확인(모바일 / PC)</sub> | <sub>하나 선택 · 기본값 모바일</sub> | <sub>—</sub> |
| <sub>③</sub> | <sub>`fetch_guide.py --mode sb-mobile` 또는 `sb-pc`로 작성 규칙 로드</sub> | <sub>—</sub> | <sub>—</sub> |
| <sub>④</sub> | <sub>PRD 분석 → 화면 분리(1화면 = 1상태 · 화면 ID `A-01-001`부터)</sub> | <sub>—</sub> | <sub>화면 목록</sub> |
| <sub>⑤</sub> | <sub>화면별 와이어프레임(`wire/`) · 설명 작성(번호 1:1 · 하위 번호는 부모 번호-순번 · 팝업과 상태는 같은 시트 오른쪽 · 예외는 빨강 줄)</sub> | <sub>—</sub> | <sub>`frd-*.json` + `wire/`</sub> |
| <sub>⑥</sub> | <sub>`build_frd.py --check` → `build_frd.py` 실행 → (Figma 포함 시) `frd_to_figma.py` 전송 파일을 올려 조립 · 화면 플로우 적용 확인 시 두 스크립트에 `--screen-flow`</sub> | <sub>Figma 파일 · 페이지 주소 전달 · 화면 플로우 적용 여부 답변</sub> | <sub>화면 1개 = HTML 1개 + Figma 시트 1장</sub> |
| <sub>⑦</sub> | <sub>화면 수 · 경로 · 점검 결과 · Figma 위치 보고</sub> | <sub>결과 확인</sub> | <sub>`01. 공통 기능/{카테고리}/SB/{기능ID}/` (PC는 `{기능ID}_PC/`)</sub> |

### ② PRD부터 만들기 (기능 ID)

```
① 작성자명 → ② 프로세스 입력 방식 → ③ 규칙 · 기능 정보 조회 → ④ 플로우차트 승인(GATE) → ⑤ 9섹션 PRD 작성 → ⑥ 누락 항목 일괄 질문(GATE) → ⑦ 저장
```

| <div align="center"><sub>단계</sub></div> | <sub>하는 일</sub> | <sub>사용자 할 일</sub> | <sub>결과물</sub> |
|:---|:---:|:---:|:---:|
| <sub>①</sub> | <sub>작성자명 질문</sub> | <sub>이름 입력</sub> | <sub>—</sub> |
| <sub>②</sub> | <sub>프로세스 입력 방식 질문</sub> | <sub>A 단계별 글 · B 손그림/플로우차트 이미지 첨부 · C 비슷한 PRD 참고 · D 일반 패턴(자동) · E 다른 PRD 패턴 차용 중 선택 · ETRIBE 고유 정책 · 분기 함께 전달</sub> | <sub>—</sub> |
| <sub>③</sub> | <sub>`fetch_guide.py --mode prd` 규칙 로드 · `features-list`에서 기능명 · 카테고리 조회</sub> | <sub>—</sub> | <sub>—</sub> |
| <sub>④ **GATE**</sub> | <sub>Mermaid 플로우차트 초안 제시 (Step 2.5)</sub> | <sub>**플로우 확인 → 승인 또는 수정 요청(반복)** · 승인 전 본문 작성 보류 · D 선택 시에도 적용</sub> | <sub>승인된 플로우차트</sub> |
| <sub>⑤</sub> | <sub>9섹션 PRD 본문 작성 · 승인된 Mermaid 그대로 사용</sub> | <sub>—</sub> | <sub>PRD 초안</sub> |
| <sub>⑥ **GATE**</sub> | <sub>화면 타입 17종 체크리스트로 누락 항목 추출 → 화면별로 묶어 한 번에 질문 (Step 3.5)</sub> | <sub>**항목별 답변 · 「패턴 따라가자」 · 「스킵」 중 선택** · 답 전 저장 보류</sub> | <sub>§5 예외 처리 · §6 화면별 UI 보완</sub> |
| <sub>⑦</sub> | <sub>저장</sub> | <sub>결과 확인</sub> | <sub>`01. 공통 기능/{카테고리}/PRD/{기능ID}_{영문명}.md`</sub> |

- ④ · ⑥ = 품질을 좌우하는 지점 · 플로우 단계 수정이 본문 완성 후 수정보다 저비용, ⑥은 화면 종류별로 흔히 빠뜨리는 항목(빈 상태 · 권한 · 에러 등) 사전 점검
- PRD 9섹션 = 개요 · 선행 조건 · 플로우차트 · 단계별 상세 · 예외 처리 · 화면별 UI 요소 · 데이터 처리 · 연관 기능 · 변경 이력 (`guides/prd-structure.md`)

### ③ PRD + SB 한 번에 (통합)

- `A-04 기획해줘`처럼 기능 ID · 기능명만 말한 요청
- ② PRD부터 만들기 전체 → SB 진행 의사 확인 → ① SB만 만들기의 ②(모바일 / PC)부터 진행
- PRD 단계의 프로세스 입력 · 플로우차트 승인은 그대로 적용 · 작성자명 재질문 생략

### ④ 프로젝트 착수 (신규 서비스)

- 기능 ID 없이 완전히 새로운 서비스를 처음부터 정의하는 요청 전용 · 가진 자료(PRD · IA 등)가 있으면 해당 단계부터 시작
- 준비에서 서비스명 · 프로젝트 코드 확인 직후 **산출물 규정(파일명 · 버전 · 단계코드 · 문서 형태)을 먼저 정할지 한 줄 안내** → 정하면 H-1 산출물 관리계획서 진행 후 A로 · 건너뛰면 `rules/output-contract.md`의 기본 규정으로 진행하고 진행 기록에 기재
- 준비에서 서비스명 · 프로젝트 코드 · 디바이스 · 화면 대응 방식(반응형 / 적응형) · 작성자 · **A ~ D 산출물 형태(문서 형태 · 제작 사이즈)** 확인 → 뒤 단계에서 재사용(같은 질문 반복 생략) · E · F · G · H의 형태는 그 단계 진입 때 확인
- 준비에서 **SEO · GEO 적용 대상 여부**(대상 / 대상 제외 — 사유 / 나중에) 함께 확인 → B PRD · D 설계 · E 디자인 · F 퍼블리싱 진입 때 값이 미정이면 먼저 질문(D · E · F는 답 전 시작 보류 · 개발 단계는 추후 반영) · 대상이면 PRD에 명시(본문 머리 줄 · 성공 기준 · 프로젝트 스펙 9절 · 정책 `POL-SEO`) → D-1 IA 비고의 색인 표기 → D-3 화면별 「검색 · AI 노출」 정의 → E 시안 구조 → F 머리 정보 → G-4 점검 · 대상 제외면 해당 항목과 G-4 생략
- PRD · 플로우차트 · 화면설계서 · 퍼블리싱 = 이 에이전트의 엔진 · IA = `skills/ia-builder`(제작 신지은) · 화면명세서 = `agent/screen-spec-id` · 디자인 = 외부 디자인 스킬 6종 · 검수 = `qa-master` · `test-runner` · `seo_geo.py` · 커뮤니케이션 = `meeting-minutes` · `weekly-report` · `wbs-generator` · 착수 모드 = 이들을 잇는 오케스트레이션 레이어
- 상세 절차 정본 `rules/project-kickoff.md`(A ~ D) · `rules/design-track.md`(E) · `rules/publishing.md`(F) · `rules/qa-track.md`(G) · `rules/seo-geo.md`(SEO · GEO 적용 확인 · 단계별 반영 · G-4) · `rules/communication.md`(H) · 요청 해석 정본 `rules/routing.md` · 산출물 형태 · ID · 폴더 · 진행 기록 정본 `rules/output-contract.md`

```
준비(서비스명 · 코드 → 산출물 규정 안내(정하면 H-1 먼저) → 디바이스 · 화면 대응 방식 → 작성자명 → 산출물 형태 확인 · SEO · GEO 적용 확인 → 폴더 · 진행 기록 → 프로젝트 폴더 구조 · (GitLab이면) 이슈 보드 단계)
→ A 요구사항 정의(requirements-generator · GATE)
→ B PRD — 서비스 기능 및 정책정의(req_to_prd · build_prd · 화면 대응 방식 · SEO · GEO 적용 명시 · GATE)
→ C Service Flow(Mermaid · flowchart-defense 방어설계 점검 · GATE → Figma)
→ D IA & 화면코드 & 화면설계(착수 확인 = SEO · GEO 적용)
     D-1 IA(ia-builder · 색인 대상 / 제외 표기 · GATE) → D-2 화면코드(screen-spec-id · 화면ID 채번 · GATE) → D-3 화면설계(HTML + Figma · 화면별 「검색 · AI 노출」 정의 · seo_geo.py plan)
     → 요약 보고 · 이어서 할 것 확인(E 디자인 / G-1 검수 먼저 / 여기서 멈춤)
→ E 디자인(화면설계 뒤 / PRD 뒤 / 자료 없이 바로 · 착수 확인 = SEO · GEO 적용)
     E-1 디자인 방향 수립(ui-ux-pro-max 자료 조사 · 작업 화면의 틀 = Astryx · 설득 화면 = taste-skill 뽑기 + 첫 화면 미리보기 · 그 밖 = impeccable 방향 후보와 선택 · GATE)
     → E-2 시안 제작(대표 화면 — 설득 = taste-skill + 마감 게이트 · 작업 = impeccable(Astryx 참고) 또는 Astryx 제작 → 다섯 렌즈 검사(SEO · GEO 적용 대상이면 구조 점검 포함) → 반영 → 시안 확정 GATE · 지적 「상」 0건)
     → E-3 상세 디자인 제작(화면코드 기준 전체 화면 · 누락 0 · 전체 화면 검사 · GATE)
→ F 퍼블리싱
     F-1 마크업 환경 확인(SEO · GEO 적용 확인 · 퍼블리싱 방식 확정 — 정적 HTML · SCSS · JavaScript / React · GATE)
     → F-2 퍼블리싱 제작(디자인 전체 화면 · 화면 1개 = 파일 1개 · SEO · GEO 적용 대상이면 화면설계서 정의대로 머리 정보 · 누락 0 · GATE)
     → F-3 코딩리스트(화면코드 ↔ 디자인 화면 ↔ 퍼블리싱 화면 · 링크는 새 탭 · GATE)
→ G 검수
     G-1 PRD · 화면설계 · Service Flow 검수(qa-master 모드 2 · 지적 「상」 0건 · D-3 직후 먼저 진행 가능)
     → G-2 테스트케이스 생성(qa-master 모드 1 · GATE)
     → G-3 테스트 실행 및 결과 기입(test-runner · 실행 계획 GATE · 결과는 TC 엑셀에 기입)
     · G-4 SEO · GEO 점검(seo_geo.py · 12항목 · SEO · GEO 적용 대상일 때 · 퍼블리싱 화면이 생긴 뒤 순서 무관 · 점검 결과 GATE)
H 커뮤니케이션(수시 · 어느 시점이든 요청 시) — H-1 산출물 관리계획서(프로젝트 시작 때 먼저 안내) · H-2 회의록(meeting-minutes) · H-3 정기보고(weekly-report) · H-4 WBS(wbs-generator) · H-5 통합관리대장(이슈 관리 대장 · WBS · 인력 현황)
```

| <div align="center"><sub>단계</sub></div> | <sub>하는 일</sub> | <sub>사용자 할 일</sub> | <sub>결과물</sub> |
|:---|:---:|:---:|:---:|
| <sub>준비</sub> | <sub>서비스명 → 영문 슬러그(예 `테스트커머스` → `test-commerce`) · 프로젝트 코드(파일명 첫 조각) 확인 → **산출물 규정을 먼저 정할지 안내**(정하면 H-1 진행 후 복귀 · 건너뛰면 기본 규정) → 디바이스와 화면 대응 방식(반응형 / 적응형) · 작성자명 질문 → **A ~ D 산출물 형태를 한 표로 질문**(문서 형태 = 기존 규격 문서 / HTML / 내 양식 · 제작 사이즈 · 기본 규격 + 샘플 제시) → **SEO · GEO 적용 대상인지 질문**(대상 / 대상 제외 — 사유 / 나중에) → `init_project.py`로 폴더 · 진행 기록 생성(`--seo`로 값 기입) → **프로젝트 폴더 구조 질문**(구축 프로젝트형 / 기본형 / 내 구조 / 생성 생략 · 만들 위치 = 로컬 PC / GitLab) → `project_folders.py`로 생성 → 위치가 GitLab이면 **이슈 보드 단계 질문**(기본 단계 그대로 / 변경 / 생략) → `issue_board.py`로 미리보기 · 확인 뒤 적용</sub> | <sub>서비스명 · 코드 · 산출물 규정 먼저 정할지 선택 · 디바이스(기본값 둘 다) · 화면 대응 방식 · 작성자명 답변 · **단계별 형태 선택**(`전부 기본으로` · `HTML로` · 양식 파일 경로) · **SEO · GEO 적용 대상 여부**(대상 / 대상 제외 / 나중에) · **프로젝트 폴더 구조와 만들 위치** · (GitLab이면) **이슈 보드 단계**</sub> | <sub>`output/{slug}/` 단계 폴더 + `progress.md` · 프로젝트 폴더(고른 구조 — 로컬 PC · Git 저장소) · GitLab 이슈 보드(보드 · 단계 · 라벨)</sub> |
| <sub>A 요구사항 정의 **GATE**</sub> | <sub>받은 자료 읽기 → `requirements-generator` 스킬로 요구사항 도출(원문 먼저 · 추정 나중 · 출처 필수) → 표로 검토 → ID 채움 → 요구사항 정의서 엑셀 생성</sub> | <sub>빈약한 입력 보완 답변 · **요구사항 확정**(건수 · 채널별 수 · AI추정 비율 확인)</sub> | <sub>`A. 요구사항정의/{코드}-AN-요구사항정의서-v0.1-{YYYYMMDD}.xlsx` · `_workspace/requirements.json`</sub> |
| <sub>B PRD — 서비스 기능 및 정책정의 **GATE**</sub> | <sub>확정 요구사항을 `req_to_prd.py`로 PRD 요구사항 장에 이관 → PRD 본문(10절) · 정책 · 데이터 모델 · 프로젝트 스펙 원고 작성 · **화면 대응 방식 명시**(프로젝트 스펙 — 「반응형」 = 한 화면이 폭에 따라 배치 변경 · 분기점 / 「적응형」 = PC · 모바일 화면 따로 제작 · D-3 · E · F가 이 값 사용) · **SEO · GEO 적용 명시**(값이 미정이면 착수 때 먼저 질문 · 대상이면 본문 머리 줄 · 성공 기준 · 프로젝트 스펙 9절 · 정책 `POL-SEO` 4건 · 대상 제외면 사유 한 줄) → `build_prd.py --check` 점검(SEO · GEO 주의 0건 포함) → 컬러 확인 → HTML 한 파일로 빌드 · 자료에 없는 내용은 가정 · 미결 블록으로 분리</sub> | <sub>SEO · GEO 적용 대상 여부(미정일 때) · 대표 질의 확인 · **PRD 확정** · 확정 전 다음 단계 보류</sub> | <sub>`B. PRD/{코드}-AN-PRD-v0.1-{YYYYMMDD}.html` · 원고 `B. PRD/원고/`</sub> |
| <sub>C Service Flow **GATE**</sub> | <sub>PRD의 기능 묶음 · 사용자 흐름을 플로우 단위로 묶어 Mermaid 플로우차트 작성 → `flowchart-defense` 스킬의 패턴 1~8로 방어설계 점검(빠진 예외 · 실패 · 빈 결과 · 취소 · 막다른 길 보강 · `[추가]` 표기) · 고객이 준 플로우차트는 같은 스킬로 검토 · 보강 · 플로우에 등장하는 화면 후보 목록(화면명 · 화면타입) 확정 · 승인 뒤 받은 Figma 파일 · 페이지에 생성(플로우차트 템플릿 스타일)</sub> | <sub>(고객 제공 플로우차트는) 원본 판독 확인 · **플로우차트 · 보강분 · 화면 후보 일괄 승인**</sub> | <sub>`C. Service Flow/{코드}-AN-플로우차트-v0.1-{YYYYMMDD}.md` + Figma 섹션</sub> |
| <sub>D-1 IA **GATE**</sub> | <sub>`ia-builder` 스킬 호출 · 앞 단계 정보와 화면 후보 전달로 시작 인터뷰 중복 생략 · 골격(v0.1) → 컬럼별 순차 디벨롭 · 기본 규격 = 4단계 연결형 헤더(`No.` · `화면타입`) · **착수 전 SEO · GEO 적용 확인**(미정이면 답 전 시작 보류) · 대상이면 색인 대상 화면이 메인에서 세 번 안에 닿는 메뉴 깊이 + 비고에 `검색: 대상 — 대표 질의` / `검색: 제외 — 사유` 표기 · 확정 뒤 `ia_to_prd.py`로 PRD IA 장 반영</sub> | <sub>SEO · GEO 적용 대상 여부(미정일 때) · **IA 검토 · 확정**</sub> | <sub>`D-1. IA/{코드}-DG-IA-v0.1-{YYYYMMDD}.xlsx`</sub> |
| <sub>D-2 화면코드 **GATE**</sub> | <sub>`agent/screen-spec-id` 절차로 IA 파싱 → 채번규칙 → 공통영역 → 메뉴별 화면ID → 화면명세서 생성 · 양식 선택은 준비 단계 답 사용 · 채번 뒤 `ia_to_prd.py`로 PRD에 화면 ID 반영</sub> | <sub>**채번규칙 · 공통영역 · 메뉴별 코드표 승인**</sub> | <sub>`D-2. 화면코드/{코드}-DG-화면명세서-v0.1-{YYYYMMDD}.xlsx`</sub> |
| <sub>D-3 화면설계</sub> | <sub>화면명세서의 화면 목록 · 화면ID 그대로 FRD 시트 작성 → HTML 생성(`build_frd.py`) → 같은 입력으로 Figma 생성(`frd_to_figma.py`) · 화면 플로우(시트 사이 연결선 + 플로우맵)는 선택 사항 — 적용 확인 때만 생성 · 작성자 · 디바이스 재질문 생략 · SEO · GEO 적용 대상이면 화면별 「검색 · AI 노출」 정의(입력의 `seo` 칸 = 색인 · 대표 질의 · 제목 · 설명 · 큰 제목 · 답 문장 자리 · 구조화 데이터) → 설계 점검 `seo_geo.py plan`(실패 0) · `sb_to_prd.py`로 PRD 화면 상세 초안 반영(「검색 · AI 노출」 행 포함)</sub> | <sub>둘 다 선택 시 한쪽 완료 후 다른 쪽</sub> | <sub>`D-3. 화면설계/{코드}-DG-화면설계서-v0.1-{YYYYMMDD}/pc/{화면ID}.html`(모바일은 `mobile/` · 목록 `index.html`) + Figma 섹션</sub> |
| <sub>요약 보고</sub> | <sub>A ~ D 산출물 · 경로 · 형태 · 남은 가정 정리 → 이어서 할 것 확인(E 디자인 / G-1 검수 먼저 / 여기서 멈춤)</sub> | <sub>결과 확인 · **다음 진행 선택**</sub> | <sub>—</sub> |
| <sub>E-1 디자인 방향 수립 **GATE**</sub> | <sub>**SEO · GEO 적용 확인**(형태 확인 앞 · 미정이면 답 전 시작 보류) → 화면 계약 생성(`design_track.py init` — 화면설계서의 요소 · 문구 · 상태 · 이동 · SEO · GEO 적용 대상이면 화면별 「검색 · AI 노출」 줄) → **레퍼런스 문의**(주소 · 이미지 → `design_track.py ref add` 캡처 · 실측표) → `ui-ux-pro-max` 자료 조사 → `impeccable`로 제품 사실 · 화면 모드 정리 → 방향 정하기(설득 화면이 있으면 `taste-skill` 키트 복사 · 브리프 · 문구 · 화면 계획 · 뽑기 · 첫 화면 미리보기 / 없으면 `impeccable` 방향 후보 도출 · 선택) → 디자인 시안 프롬프트에 기록</sub> | <sub>SEO · GEO 적용 대상 여부(미정일 때) · 형태 · 제작 사이즈(PC 1440 · 모바일 390) · 레퍼런스 1~3개(주소 · 이미지) · 디자인 지정 사항(색 · 서체 · 실제 자료 · 피할 것) · 제작 스킬 배정(설득 화면 taste-skill · 그 밖 impeccable) · **방향 확정**(taste-skill이면 뽑기 결과 · 구역 계획 · 첫 화면 미리보기 확인 뒤 본 제작)</sub> | <sub>`E. 디자인/` 디자인 시안 프롬프트 md</sub> |
| <sub>E-2 시안 제작 **GATE**</sub> | <sub>대표 화면 제작(설득 화면 = `taste-skill` → 스킬의 검사 → 마감 게이트 → `DESIGN.md` 기록 / 작업 · 읽기 화면 = `impeccable` · 요소마다 `data-sb="번호"`) → 추적 점검(`design_track.py check`) → 대표 화면 검사(다섯 렌즈 — 추적 · 디자인 비평 · 기술 감사(`impeccable`) · AI 티(`hallmark audit`) · 규칙 검사(`web-design-guidelines`) · SEO · GEO 적용 대상이면 추적 렌즈에 구조 점검 추가(`seo_geo.py check --stage design` · 실패 = 「상」)) → 지적을 상 · 중 · 하로 다시 매겨 리포트 → 만든 스킬의 방식으로 반영(taste-skill 화면은 게이트 재실행) → 재검사 · 한 장만 빠르게는 `taste-skill`(설득 화면) 또는 `frontend-design`</sub> | <sub>화면설계서와 달라진 것 확인 · 「중 · 하」 반영 범위 · (taste-skill 화면) 게이트 결과 · 면제 · 대체 사진 확인 · **시안 확정**(지적 「상」 0건)</sub> | <sub>대표 화면 시안 HTML · `DESIGN.md` · 시안 검사 리포트 md</sub> |
| <sub>E-3 상세 디자인 제작(전체 페이지) **GATE**</sub> | <sub>화면코드(D-2 화면명세서의 화면 목록) 기준 전 화면 제작 · E-2에서 확정한 방향 · 토큰 · 공통 컴포넌트 그대로 사용(필요한 컴포넌트는 `DESIGN.md`에 먼저 추가) · 화면설계가 있으면 화면설계서 입력에서 계약 추출(`init --frd`) · 요소 번호까지 추적 · 화면설계가 없으면 화면코드의 화면 목록으로 계약 뼈대(`init --screens`) · 화면 단위 추적 → 누락 0 확인(`design_track.py check --require all`) → 전체 화면 검사(추적은 전 화면 · 검출 · 린트 · 규칙 검사 · 감사, 비평은 흐름 묶음의 대표 화면) → 내보내기(`design_track.py export` — 시안 보드 · `trace.json`)</sub> | <sub>「중 · 하」 반영 범위 · **상세 디자인 확정**(누락 0 · 지적 「상」 0건)</sub> | <sub>전 화면 시안 HTML · 시안 보드 · `trace.json` (+ Figma) · 시안 검사 리포트 md</sub> |
| <sub>F-1 마크업 환경 확인 **GATE**</sub> | <sub>**SEO · GEO 적용 확인**(확인 표 첫 행 · 미정이면 답 전 시작 보류) · **퍼블리싱 방식 확정**(정적 HTML · SCSS · JavaScript / React / 그 밖 — 기본값 미지정 · 진행 기록 · PRD · E 착수 확인의 값, 없으면 문의) · 나머지 환경은 기본안 제시 후 확인 · 확인 항목 = 템플릿 엔진 · CSS 방식 · JS 라이브러리 · 지원 브라우저 · 폴더와 파일 이름 규칙 · 접근성 수준 · 화면 대응 방식과 분기점 · 화면 대응 방식(반응형 / 적응형)은 PRD에 적힌 값 사용(PRD에 없으면 B로 되돌려 먼저 기재) · 준비 점검 `publish_track.py env` · 확인한 값은 진행 기록과 코딩리스트 원본(`publish.json`)에 기재</sub> | <sub>SEO · GEO 적용 대상 여부(미정일 때) · **마크업 환경 확정**(`기본안으로` · 항목별 지정)</sub> | <sub>진행 기록의 마크업 환경 항목 · `publish.json`</sub> |
| <sub>F-2 퍼블리싱 제작(전체 화면) **GATE**</sub> | <sub>E-3에서 만든 디자인 전체 화면을 화면코드(화면ID) 단위로 퍼블리싱 · 화면 1개 = 파일 1개(파일 이름 = 화면ID) · 공통(토큰 · 기본 · 컴포넌트)부터 화면코드 순서로 제작 · 디자인은 확정 시안 그대로(빈 곳은 E로 되돌리기) · SEO · GEO 적용 대상이면 색인 대상 화면의 머리 정보(제목 · 설명 · 대표 주소 · 공유 메타) · 구조화 데이터를 화면설계서의 「검색 · AI 노출」 정의대로 작성 · SCSS 컴파일(`publish_track.py sass`) → 자체 점검(SEO · GEO 적용 대상이면 `seo_geo.py check --frd` 포함) → 누락 점검(`publish_track.py check`) · 누락 0이 완료 조건</sub> | <sub>**퍼블리싱 확인**(화면 수 · 자체 점검 결과 · 디자인으로 되돌릴 것)</sub> | <sub>`F. 퍼블리싱/{코드}-IM-퍼블리싱-v0.1-{YYYYMMDD}/{화면ID}.html` · `assets/scss/` · `assets/css/` · `assets/js/`</sub> |
| <sub>F-3 코딩리스트 **GATE**</sub> | <sub>화면코드 ↔ 디자인 화면 ↔ 퍼블리싱 화면을 한 표로 맞춰 보는 코딩리스트 생성(`publish_track.py list`) · 화면마다 IA No · 화면ID · 화면명 · 유형 · 상태(완료 · 작업 중 · 미착수) · 디자인 화면 링크 · 퍼블리싱 화면 링크 · 비고 · 링크 선택 시 그 페이지가 새 탭으로 여는 방식 · 화면코드 · 디자인 · 퍼블리싱 세 가지가 모두 있어야 완료</sub> | <sub>코딩리스트 확인 · **퍼블리싱 확정**(누락 점검 통과)</sub> | <sub>`F. 퍼블리싱/{코드}-IM-퍼블리싱-v0.1-{YYYYMMDD}/00_코딩리스트.html`</sub> |
| <sub>G-1 PRD · 화면설계 · Service Flow 검수</sub> | <sub>`qa-master` QA 검토(모드 2)로 PRD · 화면설계서 · 플로우차트의 누락 · 모순 · 모호 · 테스트 불가 표현 검토 → 지적사항 리포트 → 「상」은 수정 후 재검토 · 확인 필요 항목은 PRD 미결로 이관 · D-3 직후 먼저 진행 가능(권장)</sub> | <sub>「중 · 하」 지적 반영 범위 확인</sub> | <sub>`G-1. 검수/{코드}-DG-QA검토리포트-v0.1-{YYYYMMDD}.md`</sub> |
| <sub>G-2 테스트케이스 생성 **GATE**</sub> | <sub>PRD · 플로우차트 · 화면설계서를 근거로 `qa-master` 모드 1 진행 · 설계 기법별 케이스 도출 · 출처는 PRD 기능 행 ID · 화면ID로 표기 · 양식 고정(시트 3개 · 19열)</sub> | <sub>범위 확인 · **TC 확정** · 제출용 사본 · 테스트 계획서 포함 여부 선택</sub> | <sub>`G-2. 테스트케이스/{코드}-TE-테스트케이스-v0.1-{YYYYMMDD}.xlsx`</sub> |
| <sub>G-3 테스트 실행 및 결과 기입 **GATE**</sub> | <sub>`test-runner` 파이프라인(디바이스 확인 → TC 로드 → 실행 계획 승인 → 브라우저 수행 → 리포트) · G-2 TC 엑셀을 복제해 실행 컬럼에 결과 기입 · TC별 증적 저장</sub> | <sub>접속정보 대화 입력 · **실행 계획 승인** · 수동 개입 단계 처리</sub> | <sub>`G-3. 테스트결과/{코드}-TE-테스트실행결과({디바이스}{NN}회차)-v0.1-{YYYYMMDD}.xlsx` · `.html` · `evidence/`</sub> |
| <sub>G-4 SEO · GEO 점검 **GATE**</sub> | <sub>SEO · GEO 적용이 「대상」일 때 진행(「미정」이면 먼저 질문) · `seo_geo.py check`로 퍼블리싱 화면 측정(자동 점검 42개 · 구매 의도를 뺀 11항목 · `--frd`로 화면설계서 정의와 대조) → 사람 확인 10건은 문서와 화면으로 판단해 `seo-geo.manual.json`에 기입 → `check` 재실행 → `report`(재점검 판은 `--prev`로 앞 판 개정 이력 승계) → 지적은 해당 단계(B · D-1 · D-3 · E · F)로 반영 · 퍼블리싱에서 정할 수 없는 것은 개발 · 운영 인계 항목으로 기록 · 「대상 제외」면 생략 후 진행 기록에 기재</sub> | <sub>SEO · GEO 적용 대상 여부(미정일 때) · 사이트 이름 표기 · 색인 제외 범위 확인 · **점검 결과 확인**(지적 반영 범위)</sub> | <sub>`G-4. SEO-GEO점검/{코드}-TE-SEOGEO점검리포트-v0.1-{YYYYMMDD}.md` · `seo-geo.json` · `seo-geo.manual.json`</sub> |
| <sub>H-1 산출물 관리계획서 (수시 · 프로젝트 시작 때 먼저 안내) **GATE**</sub> | <sub>프로젝트의 산출물 규정을 한 문서로 정의 — 프로젝트 코드 · 단계코드 · 파일명 · 버전 부여 기준 · 개정이력 양식 · 적용 제외 · 단계별 산출물 목록과 문서 형태 · 저장 폴더 · 양식 `templates/communication/산출물관리계획서.md` · 정한 값(코드 · 단계코드 · 파일명 규칙 · 단계별 문서 형태)은 뒤 단계 「산출물 형태 확인」의 기본값 · 건너뛰면 `rules/output-contract.md`의 기본 규정으로 진행 후 진행 기록에 기재</sub> | <sub>산출물 규정을 먼저 정할지 선택 · 항목별 답변 · **규정 확정**</sub> | <sub>`H-1. 산출물관리/{코드}-PM-산출물관리계획서-v0.1-{YYYYMMDD}.html`</sub> |
| <sub>H-2 회의록 (수시)</sub> | <sub>`meeting-minutes` 스킬로 녹취록 · 메모 · 회의자료를 표준 양식 회의록으로 정리(회의 개요 · 회의 내용 · TO-DO · 이슈) · 진행 기록의 서비스명 · 코드 · 작성자 재사용 · 회의에서 나온 결정 · 요구사항 변경은 A · B(PRD 원고의 변경 이력 · 미결)로 반영 · 할 일은 진행 기록 「다음 할 일」로 이관</sub> | <sub>녹취록 · 메모 · 회의자료 전달 · 형태 확인 · 정리 내용 확인</sub> | <sub>`H-2. 회의록/{코드}-PM-회의록({회의명})-v0.1-{YYYYMMDD}.xlsx`</sub> |
| <sub>H-3 정기보고 (수시)</sub> | <sub>`weekly-report` 스킬로 주간보고 PPT 작성(W1 평소 · W2 월말 마지막 주) · 실적 · 계획 초안은 진행 기록 「단계 현황」에서 추출해 제안 · 지난주 보고서를 받으면 일정 · 누적 · 업무구분 승계</sub> | <sub>W1 / W2 선택 · 누적 % 4개(지난주 실적 · 이번주 목표 · 이번주 실적 · 차주 목표) 입력 · 형태 확인 · 초안 확인</sub> | <sub>`H-3. 정기보고/{코드}-PM-주간보고서({N월N주차})-v0.1-{YYYYMMDD}.pptx`</sub> |
| <sub>H-4 WBS (수시)</sub> | <sub>`wbs-generator` 스킬의 양식(표지 · 사용안내 · 개정이력 · 요약 · WBS · 공휴일)으로 작업 계층 L1 ~ L3 · 일정 · 담당 · 진척 정리 · `pm_ledger.py wbs`가 구글 시트 호환 엑셀과 HTML(진척 요약 · 일정표 · 작업 목록 · 계산 기준)을 함께 생성 · L2 · L3 초안은 이 하네스의 단계 · 산출물 이름에서 제안</sub> | <sub>기간(시작일 · 종료일) · 기준일 입력 · 일정 · 담당 확인 **GATE** · 구글 드라이브에 올릴 위치 확인</sub> | <sub>`H-4. WBS/{코드}-PM-WBS-v0.1-{YYYYMMDD}.xlsx` · `.html`</sub> |
| <sub>H-4 WBS 상세판 (수시)</sub> | <sub>D-2 화면 목록(`screen-list.json`)에서 화면코드 한 줄씩 채운 진척 체크표 · 시트 = 「01.단위진척」(단위별 Page 수 · 전체와 공정별 예정 진척율 · 진척율) + 단위(업무 구분 × 채널)마다 한 장 · 공정마다 시작일 · 예정 완료일 · 최종 완료일 · 예정 진척율 · 진척율 · 작업 상태 · 담당자 · 작업 상태를 고르면 진척율 환산 · 묶음별 소계와 합계 · 필터로 담당자별 확인 · H-4 WBS와 함께 생성(화면 목록이 있을 때)</sub> | <sub>공정 · 일정 · 담당 확인 **GATE** · 구글 드라이브에 올릴 위치 확인</sub> | <sub>`H-4. WBS/{코드}-PM-WBS_상세-v0.1-{YYYYMMDD}.xlsx`</sub> |
| <sub>H-5 통합관리대장 (수시)</sub> | <sub>이슈 관리 대장 · WBS · 인력 현황 세 시트를 한 파일로 관리(`pm_ledger.py ledger`) · 우선순위 · 지연 여부 · 인력 상태는 수식 계산 · 구글 스프레드시트에서 상시 갱신하고 공유용 HTML은 기준일 스냅샷 · 이슈 초안은 진행 기록 「가정」과 회의록에서 추출 · 연락처 · 전자우편 미수록</sub> | <sub>대장 내용 확인 **GATE** · 구글 드라이브에 올릴 위치 확인</sub> | <sub>`H-5. 통합관리대장/{코드}-PM-통합관리대장-v0.1-{YYYYMMDD}.xlsx` · `.html`</sub> |

- 모든 단계 = 앞 단계 사용자 확정 후 진행 · 순서 건너뛰기 불가 · 단계 진입 시 확정된 형태 · 사이즈 한 줄 고지
- 한 흐름 = A → B → C → D(D-1 → D-2 → D-3) → E(E-1 → E-2 → E-3) → F(F-1 → F-2 → F-3) → G(G-1 → G-2 → G-3 · G-4는 퍼블리싱 뒤 순서 무관) · H는 수시(어느 시점이든 요청 시 진행)
- D-3 완료 → 요약 보고 → 이어서 할 것 확인(E 디자인 / G-1 검수 먼저 / 여기서 멈춤) · 디자인이 범위 밖인 프로젝트는 E 생략 · 퍼블리싱이 범위 밖이면 F 생략 · G-1은 D-3 직후 먼저 진행 가능(화면설계를 고칠 일이 디자인 전에 드러나므로 권장) · G-3은 접속 가능한 개발 결과물이 있을 때(`rules/qa-track.md`) · G-4는 SEO · GEO 적용이 「대상」이고 퍼블리싱 화면이 있을 때(`rules/seo-geo.md`) · E · F 진입 때도 SEO · GEO 적용 먼저 확인(미정이면 답 전 시작 보류)
- E 디자인 진입 = D-3 뒤(기본) / B 뒤(화면설계 없이) / 자료 없이 바로 · 한 화면의 제작 스킬은 하나(설득 화면 `taste-skill` · 작업 · 읽기 화면 `impeccable` · 관리자 화면 템플릿) · 작업 화면의 틀 · 부품 = Astryx — 퍼블리싱 방식이 React면 제작 · 정적 · 미정이면 참고 · 시안은 화면 계약(화면설계서의 요소 · 문구 · 상태 · 이동)을 유지 · 시안 검사는 독립 단계가 아니라 E-2(대표 화면 검사 → 시안 확정)와 E-3(전체 화면 검사) 안의 절차(`rules/design-track.md`)
- E-3 = 화면코드 · 화면설계 기준 전 화면 · 누락 0이 완료 조건 · 화면설계가 없으면 화면코드를 기준으로 E-2 확정 시안(`DESIGN.md` · 공통 스타일)으로 전 화면 제작(추적은 화면 단위 — 화면ID마다 시안 파일 유무)
- F 퍼블리싱 = E-3 디자인 전체 화면이 대상 · 마크업 환경 확인 뒤 제작 · 화면코드 · 디자인 화면 · 퍼블리싱 화면이 모두 있어야 완료 · 결과는 코딩리스트(`00_코딩리스트.html`)로 제공 · 코딩리스트의 링크는 새 탭으로 연결(`rules/publishing.md`)
- 화면 대응 방식(반응형 / 적응형) = 준비의 디바이스 확인 때 함께 질문 → PRD 프로젝트 스펙에 명시 → D-3 화면설계 · E 디자인 · F 퍼블리싱이 같은 값 사용
- H 커뮤니케이션 = 순서에 묶이지 않는 수시 단계(H-1 산출물 관리계획서 · H-2 회의록 · H-3 정기보고 · H-4 WBS · H-5 통합관리대장) · 진행 기록의 서비스명 · 코드 · 작성자 재질문 생략 · 산출물 규정 문의(「파일명 어떻게 해」 「산출물 규정 알려줘」 「버전 어떻게 올려」)는 H-1로 해석 · H-1에서 정한 값은 뒤 단계 형태 확인의 기본값(`rules/communication.md`)
- 단계 하나만 요청 가능(A ~ H 전부) · 앞 단계 산출물 없이 받은 자료로 그 단계만 수행 후 종료 · 형태 확인은 유지(`rules/stage-single.md` · 요청 해석은 `rules/routing.md`)
- 요구사항 확정 전 PRD 작성 금지 · 출처 없는 요구사항 생성 금지 · 테스트 결과는 G-2 TC 엑셀에 기입(별도 결과 양식 미사용)
- 응답 끝 현황 줄(예 `현황 — A 요구사항 ✓ · B PRD ✓ · C Flow 승인 대기 · D-1 IA — · D-2 화면코드 — · D-3 화면설계 —`) · 진행 기록 `output/{slug}/progress.md`로 세션이 끊겨도 이어서 진행
- 화면 지칭 = D-2 채번 전에는 화면명 · 채번 뒤에는 화면ID · 화면 추가와 이름 변경은 처음 나온 단계부터 수정
- PRD = 살아 있는 문서 · C · D-1 · D-2 · D-3 승인 때마다 결과(플로우 · IA · 화면 ID · 화면 상세)를 원고에 옮겨 재빌드 · HTML 직접 수정 금지
- 기능 묶음이 기존 공통기능(`guides/features-list.md`)과 성격이 겹치면 이름 뒤에 그 기능 ID 병기
- 착수에서는 기능별 9섹션 PRD 미작성 · 화면별 규칙은 PRD 화면 상세 장에 수록 · 9섹션 PRD가 필요하면 PRD 모드로 별도 요청
- 전제 = `openpyxl`(A · D-1 · D-2 · G-2 · H-2 · H-4 · H-5) · `python-pptx`(C 고객 PPT 플로우차트 읽기 · H-3) · `python-docx`(C 검토 리포트) · `holidays`(H-4 · H-5 공휴일) — 한 번에 `python -m pip install -r requirements.txt` · 환경 점검 `python scripts/doctor.py`(macOS는 `python3`) · Node.js + `npm install`(G-3) · 스킬 7종 · 하네스 2종은 리포에 포함 · 디자인 스킬 6종(E)은 외부 연동(`taste-skill`은 Node.js 22 이상 · Chrome 필요) · Astryx(E 작업 화면)는 디자인 작업 폴더에 npm 설치(Node.js 22.13 이상 · 없어도 진행) · SEO · GEO 스킬(G-4)은 선택 설치(없어도 `seo_geo.py`로 진행) · Figma MCP 연결(C · D-3 Figma 파일, 미연결 시 Mermaid 문서 · HTML까지만)

**산출물 형태 확인 (모든 단계)** — A ~ H 모든 단계(하위 단계 포함)의 시작 절차 · 확인 항목 셋: 문서 형태(「기존 규격 문서」 = 그 단계에 미리 정의된 규격 / 「HTML」 = 같은 내용의 HTML / 「내 양식」 = 양식 파일 경로) · 제작 사이즈(그 형태에 사이즈가 있을 때) · 그 밖의 단계별 선택(Mermaid만 · Figma 생성 여부 · 화면 플로우 적용 여부 · 발송용 이미지 등) · 규칙 정본 `rules/output-contract.md`

| <div align="center"><sub>단계</sub></div> | <sub>기존 규격 문서(기본)</sub> | <sub>HTML</sub> | <sub>제작 사이즈</sub> |
|:---|:---:|:---:|:---:|
| <sub>A 요구사항 정의</sub> | <sub>요구사항 정의서 엑셀</sub> | <sub>문서형 HTML</sub> | <sub>문서형(롱스크롤 + A4 인쇄)</sub> |
| <sub>B PRD</sub> | <sub>추적형 PRD HTML(원고 md → 빌드)</sub> | <sub>동일(기본이 HTML)</sub> | <sub>문서형</sub> |
| <sub>C Service Flow</sub> | <sub>플로우차트 md(Mermaid) + Figma(선택)</sub> | <sub>문서형 HTML(Mermaid 포함)</sub> | <sub>문서형 / Figma는 템플릿 크기</sub> |
| <sub>D-1 IA</sub> | <sub>IA 엑셀</sub> | <sub>문서형 HTML</sub> | <sub>문서형</sub> |
| <sub>D-2 화면코드</sub> | <sub>화면명세서 엑셀</sub> | <sub>문서형 HTML</sub> | <sub>문서형</sub> |
| <sub>D-3 화면설계</sub> | <sub>FRD 시트 HTML + Figma</sub> | <sub>동일(기본이 HTML)</sub> | <sub>시트 3840 × 2173(종전 2560 시트는 선택지)</sub> |
| <sub>E-1 디자인 방향 수립</sub> | <sub>디자인 시안 프롬프트 md</sub> | <sub>문서형 HTML</sub> | <sub>문서형</sub> |
| <sub>E-2 시안 제작 · E-3 상세 디자인 제작</sub> | <sub>시안 HTML + 시안 보드(+ Figma)</sub> | <sub>동일</sub> | <sub>PC 1440 · 모바일 390(발송용 이미지 2배)</sub> |
| <sub>F 퍼블리싱</sub> | <sub>퍼블리싱 화면(정적 HTML · SCSS · JavaScript 또는 React — F-1 확정) + 코딩리스트 HTML</sub> | <sub>동일(코딩리스트 · 미리보기 HTML)</sub> | <sub>PRD의 화면 대응 방식(반응형 = 기준 폭과 분기점 / 적응형 = PC · 모바일 화면 따로)</sub> |
| <sub>G-1 검수</sub> | <sub>QA검토리포트 md</sub> | <sub>문서형 HTML</sub> | <sub>문서형</sub> |
| <sub>G-2 테스트케이스 생성</sub> | <sub>테스트케이스 엑셀(양식 고정)</sub> | <sub>문서형 HTML(엑셀과 함께)</sub> | <sub>문서형</sub> |
| <sub>G-3 테스트 실행 및 결과 기입</sub> | <sub>TC 엑셀 사본에 결과 기입 + 결과 HTML</sub> | <sub>동일</sub> | <sub>문서형</sub> |
| <sub>G-4 SEO · GEO 점검</sub> | <sub>SEO · GEO 점검 리포트 md(+ 측정 원본 json)</sub> | <sub>문서형 HTML</sub> | <sub>문서형</sub> |
| <sub>H-1 산출물 관리계획서</sub> | <sub>산출물 관리계획서 HTML(문서형)</sub> | <sub>동일(기본이 HTML)</sub> | <sub>문서형</sub> |
| <sub>H-2 회의록</sub> | <sub>회의록 엑셀(`meeting-minutes` 표준 양식)</sub> | <sub>문서형 HTML</sub> | <sub>문서형</sub> |
| <sub>H-3 정기보고</sub> | <sub>주간보고 PPT(`weekly-report` 양식 · W1 / W2)</sub> | <sub>슬라이드형 HTML</sub> | <sub>PPT 16:9 / 슬라이드형 1280 × 720</sub> |
| <sub>H-4 WBS</sub> | <sub>구글 스프레드시트(구글 시트 호환 엑셀 · `wbs-generator` 양식) + 문서형 HTML — 둘 다 생성</sub> | <sub>기본에 포함</sub> | <sub>엑셀 시트 / 문서형(롱스크롤 + A4 가로 인쇄)</sub> |
| <sub>H-5 통합관리대장</sub> | <sub>구글 스프레드시트(이슈 관리 대장 · WBS · 인력 현황) + 문서형 HTML — 둘 다 생성</sub> | <sub>기본에 포함</sub> | <sub>엑셀 시트 / 문서형(롱스크롤 + A4 가로 인쇄)</sub> |

- 준비에서 A ~ D를 한 표로 한 번에 질문 가능(「전부 기본으로」 허용) · E · F · G · H는 그 단계 진입 때 질문 · 어느 쪽이든 단계 진입 시 확정된 형태 · 사이즈 한 줄 고지
- 단계 단독 요청도 형태 확인 유지
- HTML 선택 시 표 구성 · 항목은 기존 규격과 동일 · 자기완결 단일 HTML · 전용 생성 도구가 있는 단계(B PRD · D-3 화면설계 · E 디자인)는 그 도구 사용 · 없는 단계는 문서형 HTML로 작성
- 「내 양식」 = 양식 파일 경로 전달 → 구조 대응표 승인 후 그 양식으로 제작
- 답이 없거나 「알아서」면 기존 규격 문서 + 기본 사이즈로 진행 · 진행 기록에 기재

### ⑤ 어드민 분기 (해당 키워드가 있을 때만)

- 기본 대상 = PC/모바일 B2C 웹사이트 · 어드민 · 관리자 요청에서만 `rules/admin-sb.md` 적용
- `SKILL.md` §4 공통 규칙(와이어프레임 골격 · 모달 · Description · screens.json) 상속 · 분기 문서에 다시 적히지 않은 항목은 §4 기준

| <div align="center"><sub>분기</sub></div> | <sub>요청 예시</sub> | <sub>진행</sub> | <sub>결과물</sub> |
|:---|:---:|:---:|:---:|
| <sub>**어드민 SB** (A-1)</sub> | <sub>`어드민 만들어줘` · `관리자 화면 SB`</sub> | <sub>작성자명 → 템플릿 선택 → (KRDS만) PC / Mobile 선택 → 화면 지정(등록 화면은 바로 생성 · 새 화면은 시안 이미지 · 설명 또는 PRD) → 본문 작성 → `build_admin_sb.py`로 SB 생성</sub> | <sub>`~/Downloads/SB_어드민/{화면ID}.html`</sub> |
| <sub>**챗봇 어드민 SB** (A-1.1)</sub> | <sub>`챗봇 SB 만들고 싶어`</sub> | <sub>작성자명 → 기능정의 엑셀(어드민 세부기능정의 워크북) 첨부 → PRD 자동 생성(커버리지 기계 검증) → **GATE PRD 컨펌** → SB 생성(챗봇 어드민 템플릿 · PC)</sub> | <sub>PRD `.md` + SB HTML</sub> |
| <sub>**어드민 워크북 → PRD** (A-2)</sub> | <sub>`어드민 정의서로 PRD`</sub> | <sub>작성자명 → 워크북 경로 · 대상 메뉴 · 기능ID(`ADM-{영문 슬러그}`) 확인 → 워크북 파싱 · 체크리스트 → 9섹션 PRD 일괄 작성 → 커버리지 검증(누락 0까지 반복) → 저장 · ✓/✗ 결과 보고</sub> | <sub>`90. 어드민/PRD/{기능ID}_{영문슬러그}.md`</sub> |

| <div align="center"><sub>템플릿</sub></div> | <sub>Variant</sub> | <sub>특징</sub> |
|:---|:---:|:---:|
| <sub>공통 어드민 `admin-common` (권장 기본)</sub> | <sub>PC 고정</sub> | <sub>2560px 프레임 · 콘텐츠 1440px 중앙 · 무채색 + 상태 컬러 · 팝업 = 별도 SB 페이지</sub> |
| <sub>챗봇 어드민 `admin-chatbot`</sub> | <sub>PC 고정</sub> | <sub>좌측 GNB + 상단 유틸바 + 그린 포인트</sub> |
| <sub>KRDS 기본 `admin-krds`</sub> | <sub>**PC / Mobile**</sub> | <sub>Front 표준 컴포넌트 · PC 2560px / Mobile 390px 범용</sub> |

- 영역 배지(n)에 더해 세부 요소 서브 배지(n-m, 예 필터 4-1~4-8 · 테이블 컬럼 8-1~8-15)까지 1:1 부여 · Description 번호와 일치
- 새 화면 소스로 기존 PRD 사용 여부는 반드시 사용자 확인
- 챗봇 어드민 SB는 PRD 컨펌 전 SB 진행 금지 · 워크북 없이 시안 · 기존 PRD로 바로 SB를 원하면 어드민 SB(A-1) 흐름
- 어드민 워크북 → PRD는 검토 절차(프로세스 입력 · 플로우차트 승인 · 체크리스트 질문) 생략 · 워크북 미정의 항목은 ETRIBE 공통 패턴 자동 적용 후 «(제안)» 표기 · SB는 별도 요청 시 어드민 SB(A-1)로 진행
- 인텐트 워크북 기반 챗봇 SB 자동 생성 · 컴포넌트 카탈로그(구 C-1 · C-2)는 규칙 문서 삭제(2026.08.03, 메모리 아카이브) · 빌더 스크립트만 내부용으로 유지

### ⑥ 부분 수정

- 기존 PRD · SB 파일을 Edit로 직접 수정 · 생성 스크립트 미사용
- SB 수정 시 Description `desc-block` 구조 유지

### 인테이크 질문

| <div align="center"><sub>질문</sub></div> | <sub>답 예시</sub> | <sub>기본값</sub> |
|:---|:---:|:---:|
| <sub>작성자명 (모든 모드 · 착수는 세 번째 질문)</sub> | <sub>`김기획` · `박PM`</sub> | <sub>필수 답변 · 사용 기록용이라 같은 이름으로 일관 입력</sub> |
| <sub>산출물 형태 (모든 모드 · 모든 단계 · 작성 전)</sub> | <sub>`전부 기본으로` · `D-1은 이 파일 양식으로` · `A는 HTML로` · `화면설계서는 HTML만`</sub> | <sub>필수 질문 · 문서 형태(기존 규격 문서 / HTML / 내 양식) + 제작 사이즈 · 답이 없으면 기존 규격 문서 + 기본 사이즈 · 샘플 색인 `samples/README.md`</sub> |
| <sub>모바일 / PC (SB)</sub> | <sub>`A` 모바일 · `B` PC</sub> | <sub>모바일</sub> |
| <sub>프로세스 입력 방식 (PRD)</sub> | <sub>`A`~`E` 중 하나 + ETRIBE 고유 정책 · 분기</sub> | <sub>필수 답변 · D여도 플로우차트 승인 유지</sub> |
| <sub>누락 항목 (PRD 저장 전)</sub> | <sub>항목별 정의 · `패턴 따라가자` · `스킵`</sub> | <sub>비즈니스 결정 항목(필터 종류 · 권한 정책 · 임시저장 등)은 반드시 질문</sub> |
| <sub>서비스명 (착수)</sub> | <sub>`테스트커머스`</sub> | <sub>필수 답변 · 영문 슬러그 미확정 시 영문 표기 추가 질문</sub> |
| <sub>프로젝트 코드 (착수)</sub> | <sub>`TCM` · `SSBP`</sub> | <sub>필수 확인 · 미지정 시 영문 약어 제안 후 확인</sub> |
| <sub>디바이스 (착수)</sub> | <sub>PC · 모바일 웹 · 둘 다</sub> | <sub>둘 다</sub> |
| <sub>화면 대응 방식 (착수 · 디바이스와 함께)</sub> | <sub>`반응형`(한 화면이 폭에 따라 배치 변경 · 분기점) · `적응형`(PC · 모바일 화면 따로 제작)</sub> | <sub>필수 답변 · PRD 프로젝트 스펙에 명시 · D-3 화면설계 · E 디자인 · F 퍼블리싱이 같은 값 사용</sub> |
| <sub>마크업 환경 (F-1)</sub> | <sub>`정적으로` · `React로` · `기본안으로` · 템플릿 엔진 · CSS 방식 · JS 라이브러리 · 지원 브라우저 · 폴더와 파일 이름 규칙 · 접근성 수준 지정</sub> | <sub>퍼블리싱 방식(정적 HTML · SCSS · JavaScript / React)은 기본값 없이 확정 · 그 밖 항목은 기본안 · 확인 전 퍼블리싱 제작 보류</sub> |
| <sub>템플릿 (어드민 SB)</sub> | <sub>공통 어드민 · 챗봇 어드민 · KRDS 기본</sub> | <sub>필수 질문 · 권장 기본 공통 어드민 · 요청에 미리 답이 있으면 그 값</sub> |

## 산출물

| <div align="center"><sub>파일</sub></div> | <sub>형식</sub> | <sub>위치</sub> | <sub>내용</sub> |
|:---|:---:|:---:|:---:|
| <sub>`{기능ID}_{영문명}.md` (예 `A-01_signup.md`)</sub> | <sub>md</sub> | <sub>`01. 공통 기능/{카테고리}/PRD/`</sub> | <sub>9섹션 PRD · Mermaid 플로우차트 포함</sub> |
| <sub>`{화면ID}.html` (예 `A-01-001.html`)</sub> | <sub>html</sub> | <sub>`01. 공통 기능/{카테고리}/SB/{기능ID}/` · PC는 `{기능ID}_PC/`</sub> | <sub>화면 1개 = 파일 1개 · FRD 시트 · 형태에 Figma 포함 시 Figma 시트 함께 생성</sub> |
| <sub>`{코드}-AN-요구사항정의서-v0.1-{YYYYMMDD}.xlsx`</sub> | <sub>xlsx</sub> | <sub>`output/{slug}/A. 요구사항정의/`</sub> | <sub>(A) 표준 17항목 요구사항 정의서 · 출처 열 필수 · AI추정 행 강조</sub> |
| <sub>`{코드}-AN-PRD-v0.1-{YYYYMMDD}.html`</sub> | <sub>html</sub> | <sub>`output/{slug}/B. PRD/`</sub> | <sub>(B) 추적형 PRD · 스타일 · 스크립트 · 글꼴을 담은 단일 HTML · 프로젝트 스펙에 화면 대응 방식(반응형 / 적응형) · SEO · GEO 적용(대상 / 대상 제외 — 대상이면 9절과 정책 `POL-SEO`) 명시 · 원고 md는 `원고/` · 앞 판은 `old/`</sub> |
| <sub>`{코드}-AN-플로우차트-v0.1-{YYYYMMDD}.md` + Figma 파일</sub> | <sub>md · Figma</sub> | <sub>`output/{slug}/C. Service Flow/`</sub> | <sub>(C) 플로우 목록 · 플로우별 Mermaid + 방어설계 점검 표 · 화면 후보 목록 · 승인 뒤 Figma 섹션(템플릿 스타일) · 고객 제공 플로우차트의 검토 리포트는 `검토리포트/`</sub> |
| <sub>`{코드}-DG-IA-v0.1-{YYYYMMDD}.xlsx`</sub> | <sub>xlsx</sub> | <sub>`output/{slug}/D-1. IA/`</sub> | <sub>(D-1) ia-builder 생성 · 4단계 연결형 헤더 · SEO · GEO 적용 대상이면 비고에 색인 대상 / 제외 표기</sub> |
| <sub>`{코드}-DG-화면명세서-v0.1-{YYYYMMDD}.xlsx`</sub> | <sub>xlsx</sub> | <sub>`output/{slug}/D-2. 화면코드/`</sub> | <sub>(D-2) screen-spec-id 생성 · 화면ID 채번</sub> |
| <sub>`{화면ID}.html` + Figma 파일</sub> | <sub>html · Figma</sub> | <sub>`output/{slug}/D-3. 화면설계/{코드}-DG-화면설계서-v0.1-{YYYYMMDD}/pc/` · `mobile/`</sub> | <sub>(D-3) 화면 1개 = 시트 1장 · 목록 `index.html` · Figma 프레임 이름 = 화면ID + 화면명 · SEO · GEO 적용 대상이면 설명 영역에 화면별 「검색 · AI 노출」 블록</sub> |
| <sub>`{코드}-DG-디자인시안프롬프트-v0.1-{YYYYMMDD}.md`</sub> | <sub>md</sub> | <sub>`output/{slug}/E. 디자인/`</sub> | <sub>(E-1) 범위 · 스킬 역할 분담 · 입력 자료와 차용 선 · 디자인 방향(후보와 판정 · 확정한 방향) · 결정 이력</sub> |
| <sub>`index.html`(시안 보드) · `{화면ID}.html` · `{화면ID}.states.html` · `DESIGN.md` · `trace.json` (+ Figma · `shots/`)</sub> | <sub>html · md · json</sub> | <sub>`output/{slug}/E. 디자인/{코드}-DG-디자인시안-v0.1-{YYYYMMDD}/`</sub> | <sub>(E-2 · E-3) 화면 1개 = HTML 1파일 · 상태 시안 · 공통 스타일 `assets/` · 화면 계약 추적 결과 · E-2 = 대표 화면 · E-3 = 화면코드 기준 전 화면</sub> |
| <sub>`{코드}-DG-시안검사리포트-v0.1-{YYYYMMDD}.md`</sub> | <sub>md</sub> | <sub>`output/{slug}/E. 디자인/`</sub> | <sub>(E-2 · E-3) 렌즈별 요약 · 지적사항 표 · 추적 표 · 판정에서 뺀 지적 · 반영 결과 · E-2 = 대표 화면 검사 · E-3 = 전체 화면 검사 · SEO · GEO 적용 대상이면 구조 점검 결과(`seo-geo.design.json`) 수록</sub> |
| <sub>`{화면ID}.html` · `assets/scss/` · `assets/css/` · `assets/js/` · `publish.json`</sub> | <sub>html · scss · css · js · json</sub> | <sub>`output/{slug}/F. 퍼블리싱/{코드}-IM-퍼블리싱-v0.1-{YYYYMMDD}/`</sub> | <sub>(F-2) 화면 1개 = 파일 1개(파일 이름 = 화면ID) · 정적 방식 기준(React 방식 = 화면별 미리보기 `{화면ID}.html` + React 프로젝트 폴더) · E-3 디자인 전체 화면 대상 · `publish.json` = 코딩리스트 원본(화면 목록 · 상태 · 비고 · 마크업 환경)</sub> |
| <sub>`00_코딩리스트.html`</sub> | <sub>html</sub> | <sub>`output/{slug}/F. 퍼블리싱/{코드}-IM-퍼블리싱-v0.1-{YYYYMMDD}/`</sub> | <sub>(F-3) 표지 · 화면 목록(IA No · 화면ID · 화면명 · 유형 · 상태 · 디자인 화면 링크 · 퍼블리싱 화면 링크 · 비고) · 마크업 환경과 폴더 규칙 · 개정 이력 · 링크는 새 탭으로 연결</sub> |
| <sub>`{코드}-DG-QA검토리포트-v0.1-{YYYYMMDD}.md`</sub> | <sub>md</sub> | <sub>`output/{slug}/G-1. 검수/`</sub> | <sub>(G-1) 지적사항 표 · 확인 필요 목록 · 총평</sub> |
| <sub>`{코드}-TE-테스트케이스-v0.1-{YYYYMMDD}.xlsx`</sub> | <sub>xlsx</sub> | <sub>`output/{slug}/G-2. 테스트케이스/`</sub> | <sub>(G-2) 개요 · 테스트 시나리오 · 테스트케이스 19열 · 양식 고정</sub> |
| <sub>`{코드}-TE-테스트실행결과({디바이스}{NN}회차)-v0.1-{YYYYMMDD}.xlsx` · `.html`</sub> | <sub>xlsx · html</sub> | <sub>`output/{slug}/G-3. 테스트결과/`</sub> | <sub>(G-3) G-2 TC 엑셀 복제본의 실행 컬럼에 결과 기입 · HTML 요약 리포트 · `evidence/` 증적</sub> |
| <sub>`{코드}-TE-SEOGEO점검리포트-v0.1-{YYYYMMDD}.md` · `seo-geo.json` · `seo-geo.manual.json`</sub> | <sub>md · json</sub> | <sub>`output/{slug}/G-4. SEO-GEO점검/`</sub> | <sub>(G-4) 12항목 점검 결과 · 지적 사항 · 화면별 머리 정보 · 사람 확인 항목 · 개발 · 운영 인계 · 측정 원본 · 사람 확인 입력 · 재점검은 판을 올리고 앞 판 개정 이력 승계</sub> |
| <sub>`{코드}-PM-산출물관리계획서-v0.1-{YYYYMMDD}.html`</sub> | <sub>html</sub> | <sub>`output/{slug}/H-1. 산출물관리/`</sub> | <sub>(H-1) 프로젝트 산출물 규정 · 프로젝트 코드 · 단계코드 · 파일명 · 버전 부여 기준 · 개정이력 양식 · 적용 제외 · 단계별 산출물 목록과 문서 형태 · 저장 폴더</sub> |
| <sub>`{코드}-PM-회의록({회의명})-v0.1-{YYYYMMDD}.xlsx`</sub> | <sub>xlsx</sub> | <sub>`output/{slug}/H-2. 회의록/`</sub> | <sub>(H-2) `meeting-minutes` 표준 양식 · 회의 개요 · 회의 내용 · TO-DO · 이슈</sub> |
| <sub>`{코드}-PM-주간보고서({N월N주차})-v0.1-{YYYYMMDD}.pptx`</sub> | <sub>pptx</sub> | <sub>`output/{slug}/H-3. 정기보고/`</sub> | <sub>(H-3) `weekly-report` 양식(W1 평소 · W2 월말) · 진척률 6칸 자동 계산</sub> |
| <sub>`{코드}-PM-WBS-v0.1-{YYYYMMDD}.xlsx` · `.html`</sub> | <sub>xlsx · html</sub> | <sub>`output/{slug}/H-4. WBS/`</sub> | <sub>(H-4) `wbs-generator` 양식 · 구글 스프레드시트로 올려 사용(제목 `{코드}-PM-WBS`) · HTML = 기준일 스냅샷</sub> |
| <sub>`{코드}-PM-WBS_상세-v0.1-{YYYYMMDD}.xlsx`</sub> | <sub>xlsx</sub> | <sub>`output/{slug}/H-4. WBS/`</sub> | <sub>(H-4 상세판) 화면코드별 공정 진척 체크표 · 구글 스프레드시트로 올려 사용(제목 `{코드}-PM-WBS_상세`) · HTML 판 없음</sub> |
| <sub>`{코드}-PM-통합관리대장-v0.1-{YYYYMMDD}.xlsx` · `.html`</sub> | <sub>xlsx · html</sub> | <sub>`output/{slug}/H-5. 통합관리대장/`</sub> | <sub>(H-5) 이슈 관리 대장 · WBS · 인력 현황 · 구글 스프레드시트에서 상시 갱신(제목 `{코드}-PM-통합관리대장`)</sub> |
| <sub>`progress.md`</sub> | <sub>md</sub> | <sub>`output/{slug}/`</sub> | <sub>(착수) 진행 기록 · 단계별 형태 · 현황 · 결정 · 가정</sub> |
| <sub>`{화면ID}.html`</sub> | <sub>html</sub> | <sub>`~/Downloads/SB_어드민/` (환경변수 `ADMIN_OUT`으로 변경)</sub> | <sub>(어드민) 템플릿 + 화면 본문 결합 SB · Channel = Admin</sub> |
| <sub>`{기능ID}_{영문슬러그}.md`</sub> | <sub>md</sub> | <sub>`90. 어드민/PRD/`</sub> | <sub>(어드민 워크북) 9섹션 PRD · 중간물 `scripts/_build/{ID}_spec.json` · `{ID}_checklist.md`</sub> |

- 경로 기준 = Claude Code를 연 작업 폴더(이 리포에서 열면 리포 루트 하위)

### 화면설계서 한 장의 구성 (FRD 시트)

Figma 「[기획][ETRIBE] 화면설계 가이드」의 시트 양식 · 작성 규칙 `guides/frd-writing.md` · 견본 `samples/pipeline/D3_screen-design/pc/`

| <div align="center"><sub>영역</sub></div> | <sub>내용</sub> |
|:---|:---:|
| <sub>시트</sub> | <sub>3840 × 2173 · 내용이 길면 아래로 확장 · 화면에서는 창 너비에 맞춰 표시(`100%로 보기` 전환)</sub> |
| <sub>Page Index (2행)</sub> | <sub>Page Name · Route · Local · Channel · Page Code · Author · Date (Ver.)</sub> |
| <sub>++Wireframe (왼쪽 2625)</sub> | <sub>PC Canvas 1920 또는 MO Canvas 360 · 번호(1 · 2 · 3)와 하위 번호(4-1 · 4-2 = 부모 번호-순번) · 영역 · 오른쪽의 팝업 · 레이어 · 상태 조각 · 트리거 연결선</sub> |
| <sub>Desc.Section (오른쪽 1054)</sub> | <sub>REQ. ID(요구사항 · 목적 · 권한 · 진입 · 이동 · 데이터) → Description → 공통정책 및 정의 → 번호별 항목정의(참고 = 파랑 · 예외 = 빨강) → 팝업 구역</sub> |

### 화면 플로우 (선택 사항)

화면설계서 시트 사이를 잇는 연결선과 플로우맵 · D-3 화면설계에서 적용 여부 질문 · 적용 확인 때만 생성(`--screen-flow`) · 규칙 `guides/frd-writing.md` §5

| <div align="center"><sub>구분</sub></div> | <sub>C 플로우차트</sub> | <sub>D-3 화면 플로우</sub> |
|:---|:---:|:---:|
| <sub>그리는 것</sub> | <sub>업무 · 사용자 흐름(시작 · 처리 · 분기 · 예외 · 종료)</sub> | <sub>화면에서 화면으로 가는 길(누르는 곳 → 도착 화면)</sub> |
| <sub>근거</sub> | <sub>PRD 요구사항 · 정책 · 방어설계 점검</sub> | <sub>와이어의 `data-link` · C 플로우차트의 「화면 연결」 표</sub> |
| <sub>산출물</sub> | <sub>플로우차트 `.md` + Figma 플로우차트 섹션</sub> | <sub>Figma 화면설계서 섹션의 연결선 · 흐름 묶음 + `flowmap.html`</sub> |
| <sub>필수 여부</sub> | <sub>C Service Flow의 기본 산출물</sub> | <sub>선택 사항 · 질문 후 적용 확인 때만</sub> |

- 연결선 = 그레이톤 · 시트 밖 굵기 6 · 시트 안 굵기 3 · 시작 점과 끝 화살표 · 이름표 「누르는 곳 → 도착 화면」
- 시트를 가리지 않는 길(캔버스 가장자리 세로줄 → 줄 사이 통로 → 도착 시트 왼쪽) · HTML과 Figma가 같은 배치 코드(`templates/frd/route.js`) 사용
- 플로우맵 = 끌어서 이동 · 확대 · 연결선 선택 시 출발 · 누르는 곳 · 도착 · 넘기는 값 표시

### 종전 2560 시트의 구성 (선택지 · 챗봇 / 어드민 분기)

| <div align="center"><sub>영역</sub></div> | <sub>내용</sub> |
|:---|:---:|
| <sub>시트</sub> | <sub>2560px 고정 폭 + 외곽 프레임 · 캔버스가 넓으면 함께 확장</sub> |
| <sub>메타 헤더 (2행)</sub> | <sub>화면/컴포넌트 · 화면경로 · Local(KO) · Channel(기본 Front · 어드민 Admin) · 화면ID · 작성자 · 작성일</sub> |
| <sub>와이어프레임 (좌측)</sub> | <sub>넘버 배지 + 캔버스 · 모달 · 다이얼로그 · 바텀시트는 메인 캔버스 우측 서브 캔버스</sub> |
| <sub>Description (우측 640px)</sub> | <sub>「화면 설명」 · 「Description」 2개 섹션 · 번호 항목은 캔버스 배지와 1:1</sub> |
| <sub>푸터</sub> | <sub>우측 하단 ETRIBE 로고 · 버전 표기 미포함</sub> |

### PC / 모바일 캔버스 (종전 2560 시트)

| <div align="center"><sub>항목</sub></div> | <sub>모바일</sub> | <sub>PC</sub> |
|:---|:---:|:---:|
| <sub>캔버스 폭</sub> | <sub>390px 고정</sub> | <sub>1440px 고정 (`--canvas-width`로 변경)</sub> |
| <sub>캔버스 높이</sub> | <sub>최소 844px · **상한 미설정**</sub> | <sub>최소 1440px · **상한 미설정** (`--canvas-min-height`)</sub> |
| <sub>컴포넌트</sub> | <sub>app-bar · tab-bar · FAB</sub> | <sub>GNB · 테이블 · 숫자 페이지네이션 · LNB</sub> |
| <sub>페이지 타이틀</sub> | <sub>22px</sub> | <sub>28–32px</sub> |
| <sub>입력 · 버튼 높이</sub> | <sub>48px</sub> | <sub>40–48px</sub> |

- 화면 정의 콘텐츠(컴포넌트 목록 · 동작 설명 · 예외 처리)는 두 양식 동일 · 차이는 레이아웃뿐 · PC라는 이유로 화면 병합 · 추가 분리 금지
- 캔버스 치수는 `generate_sb.py --variant`가 스타일 블록에 주입 · 목록 · 상세처럼 긴 화면도 콘텐츠 길이만큼 세로 확장
- 본문 인라인 치수 금지
  - `style="width:100%"` → 시트(`.sb-page`)가 `width:max-content`라 기준 폭 부재 → 캔버스가 콘텐츠 폭으로 축소
  - `style="height:…"` · `max-height` → 긴 화면이 그 높이에서 잘리는 문제(생성 시 경고)
  - 폭은 `--canvas-width`, 높이 하한은 `--canvas-min-height`로 조정 · 폭 1724px 초과 시 시트가 2560px보다 넓어진다는 경고

### Figma 생성

- 화면설계서 · 플로우차트의 기본 형태 = 파일(HTML · Mermaid) + Figma · 사용자가 준 Figma 파일 · 페이지에 섹션으로 생성(`SKILL.md` §4.6)
- 만드는 방법 = 로컬에서 전송 파일(SVG) 생성 → `upload_assets` 업로드 → `figma_build.js`로 편집 가능한 프레임 · 글자 · 벡터 조립 · 내용을 Figma에 다시 타이핑하지 않는 방식
- 화면설계서 번호 = 가이드 라이브러리의 `depth 1 - no.` 인스턴스 · 불러오지 못하는 계정은 같은 모양의 프레임으로 대체
- 하위 번호(4-1 등) = 회색 바탕 · 빨강 글자 알약 프레임(라이브러리 `depth 2 - no.`는 한 글자용 원) · 화면 플로우 적용 시 연결선 파일(`frd_99_flow.svg`)을 맨 나중에 조립
- 글꼴 = Noto Sans KR (Figma MCP 실행 환경에 Pretendard 부재) · FigJam 파일을 받으면 플로우차트는 `generate_diagram` 사용
- MCP 연결이 없으면 HTML · Mermaid 문서까지만 생성 · 종전 2560 시트는 HTML-to-Figma 플러그인 임포트 안내(Description 한 항목 = 하나의 `<p class="desc-block">` · Static Pretendard 우선)

## 준비 (처음 한 번)

- 설치 · 첫 실행 절차 = [`ONBOARDING.md`](ONBOARDING.md) · 업데이트 = [`UPDATE-GUIDE.md`](UPDATE-GUIDE.md)
- 계정 · 접속 설정 불필요 · 기본 모드(SB · PRD · 통합)는 Python만으로 바로 사용

| <div align="center"><sub>준비</sub></div> | <sub>필요한 경우</sub> | <sub>방법</sub> |
|:---|:---:|:---:|
| <sub>Python 3</sub> | <sub>모든 모드</sub> | <sub>기본 스크립트(`fetch_guide.py` · `build_frd.py` · `generate_sb.py` · `build_admin_sb.py` · `init_project.py` · `req_to_prd.py` · `ia_to_prd.py` · `sb_to_prd.py` · `build_prd.py`)는 표준 라이브러리만 사용</sub> |
| <sub>마크업 환경 확인</sub> | <sub>F 퍼블리싱(F-1)</sub> | <sub>퍼블리싱 방식(정적 HTML · SCSS · JavaScript / React / 그 밖 — 기본값 미지정) · 템플릿 엔진 · CSS 방식 · JS 라이브러리 · 지원 브라우저 · 폴더와 파일 이름 규칙 · 접근성 수준 · 화면 대응 방식과 분기점을 F-1에서 확정 · 도구 `scripts/publish_track.py`(표준 라이브러리) · 규칙 `rules/publishing.md`</sub> |
| <sub>Node.js + Sass 컴파일러</sub> | <sub>F-2 SCSS 컴파일(SCSS를 쓰는 구성일 때)</sub> | <sub>`npm install --save-dev sass` · 준비 점검 `python scripts/publish_track.py env` · 설치하지 않기로 하면 CSS 직접 작성(구성 = HTML · CSS · JavaScript로 기록)</sub> |
| <sub>Chrome + 인터넷</sub> | <sub>Figma 전송 파일 생성(`flow_to_figma.py` · `frd_to_figma.py`)</sub> | <sub>헤드리스로 글자 크기와 자리 측정 · 글꼴 · Mermaid · ELK를 CDN에서 로드 · 다른 위치의 Chrome은 환경변수 `CHROME_PATH`</sub> |
| <sub>스킬 7종 · 하네스 2종 사본</sub> | <sub>프로젝트 착수 A · C · D-1 · D-2 · G · H-2 · H-3 · H-4 · H-5</sub> | <sub>리포에 포함(`.claude/skills/` requirements-generator · flowchart-defense · ia-builder · qa-master · meeting-minutes · weekly-report · wbs-generator / `screen-spec-id/` · `test-runner/`) · 별도 설치 불필요 · 원본 갱신 반영은 `./sync-linked.ps1`(또는 `bash ./sync-linked.sh`)</sub> |
| <sub>`openpyxl`</sub> | <sub>엑셀 생성 단계(요구사항 정의서 · IA · 화면명세서 · 테스트케이스 · 회의록 · WBS · WBS 상세판 · 통합관리대장) · 어드민 워크북 → PRD · 챗봇 빌더 스크립트</sub> | <sub>`pip install openpyxl`</sub> |
| <sub>`python-pptx`</sub> | <sub>C Service Flow(고객 PPT 플로우차트 읽기) · H-3 정기보고(주간보고 PPT)</sub> | <sub>`pip install python-pptx`</sub> |
| <sub>`python-docx`</sub> | <sub>C Service Flow 검토 리포트(docx)</sub> | <sub>`pip install python-docx`</sub> |
| <sub>`holidays`</sub> | <sub>H-4 WBS · H-5 통합관리대장(공휴일 계산 · 입력에 `holidays`를 고정해 두면 패키지 없이 같은 결과 · 고정값도 패키지도 없으면 경고 뒤 공휴일 없이 진행)</sub> | <sub>`pip install holidays`</sub> |
| <sub>패키지 한 번에 · 환경 점검</sub> | <sub>모든 모드(Windows · macOS 공통)</sub> | <sub>`python -m pip install -r requirements.txt`(필수 openpyxl · 선택 python-pptx · python-docx · holidays) → `python scripts/doctor.py` — 실패 0건이면 준비 완료(Python · 패키지 · Node · Chrome · 글꼴 · 견본 재생성 점검) · 명령의 `python` 낱말은 macOS · Linux에서 `python3` · Windows에서 스토어 안내로 넘어가면 `py -3` · macOS는 가상 환경 권장(`python3 -m venv .venv` → `source .venv/bin/activate` → 이후 `python` 그대로) · 명령 예시는 bash 기준(macOS 터미널 · Windows Git Bash) · macOS 실제 실행은 미확인(2026.12.03)</sub> |
| <sub>Node.js + `npm install`</sub> | <sub>G-3 테스트 실행</sub> | <sub>`test-runner/scripts`에서 `npm install`(exceljs · playwright) · Playwright 엔진 회차는 `npx playwright install chromium webkit` 추가</sub> |
| <sub>디자인 스킬 6종</sub> | <sub>E 디자인(E-1 · E-2 · E-3)</sub> | <sub>리포 미포함 · Claude Code에 설치(`ui-ux-pro-max` · `impeccable` · `taste-skill` · `hallmark` · `frontend-design` = 플러그인 / `web-design-guidelines` = 스킬 폴더) · 설치 여부와 없을 때의 대체 방법 = `python scripts/design_track.py skills` · 설치 명령 `LINKED.md` · 최신 판 확인 · 갱신 = 하루 1회 자동(`scripts/skills_update.py` — 세션 시작 훅 `.claude/settings.json` · 준비 점검) · hallmark 린트는 Node.js, `taste-skill`의 뽑기 · 검사 · 마감 게이트는 Node.js 22 이상과 Chrome, 발송용 이미지와 레퍼런스 캡처는 Chrome 필요 · `taste-skill` 키트 복사 · 판 맞추기 = `python scripts/design_track.py kit`</sub> |
| <sub>Astryx</sub> | <sub>E 디자인의 작업 화면(틀 · 부품)</sub> | <sub>리포 미포함 · 스킬이 아닌 npm 패키지(meta/astryx · MIT · React 19 컴포넌트 · 페이지 템플릿 · 테마 · CLI) · 프로젝트마다 디자인 작업 폴더에 판 고정 설치(`python scripts/design_track.py astryx setup` · Node.js 22.13 이상 · 약 200 MB) · 자동 갱신 대상 제외 · 사용 가능 여부 = `python scripts/design_track.py skills` · 없으면 미사용으로 진행 · 출처 `LINKED.md`</sub> |
| <sub>SEO · GEO 스킬 7종 (선택)</sub> | <sub>G-4 SEO · GEO 점검(사람 확인의 판단 · 고칠 내용의 초안 보조) · B PRD(대표 질의 정리)</sub> | <sub>리포 미포함 · 없어도 `seo_geo.py`만으로 G-4 진행 · 설치 = 사용자 확인 뒤 스킬 폴더 단위 `python scripts/skills_update.py install --only {스킬 이름}`(이 리포의 `.claude/skills/`에 그 폴더만 수록 · 추적 제외 · LICENSE 사본과 출처 표시 동봉) · 저장소의 플러그인 통째 설치 금지 · 준비 점검 `python scripts/seo_geo.py skills` · 설치한 폴더는 하루 1회 자동 갱신(판 고정 `.pin`) · 목록과 사유 `rules/seo-geo.md` §5 · `LINKED.md`</sub> |
| <sub>`si-lifecycle` mod (선택)</sub> | <sub>저장 직후 규칙 점검(경고만) · 입력창 위 단계 표시 줄</sub> | <sub>리포 폴더에서 `claude plugin install si-lifecycle --marketplace ./`(이 리포에서만 쓰려면 `--scope local` 추가) · 세션 안에서는 `/plugin install si-lifecycle --marketplace ./` · 한 세션만 `claude --plugin-dir mods/si-lifecycle` · Windows · macOS 같은 명령 · 상세 `mods/si-lifecycle/README.md`</sub> |
| <sub>Figma MCP 연결</sub> | <sub>플로우차트 · 화면설계서의 Figma 파일 생성</sub> | <sub>Claude Code에 Figma MCP 서버 연결 · 미연결 시 Mermaid 문서 · HTML까지만 생성</sub> |
| <sub>Static Pretendard (선택)</sub> | <sub>Figma 임포트 시 볼드 유지</sub> | <sub>Static OTF/TTF 설치 후 Figma 재시작 (`HISTORY.md` §10.3)</sub> |

```bash
./sync-linked.ps1        # 또는 bash ./sync-linked.sh — 기본 원본 = 이 폴더가 든 리포(../..) · 다른 경로면 첫 인자로 전달
```

- 사본 9종(스킬 7 · 하네스 2)의 정본 = 원본 리포 · 이 리포에는 사본 수록 · 원본이 바뀌었을 때만 실행 · 기준 커밋은 `LINKED.md`
- 사본 직접 수정 금지 · 수정은 원본 리포에서 진행한 뒤 동기화

### 작성 규칙 출처

- `SKILL.md` = 절차 · `guides/` = 무슨 내용을 채울지 · 규칙의 위치는 `guides/` 한 곳
- `python scripts/fetch_guide.py --mode {모드} --author "{작성자}"` = 모드별 규칙 파일을 묶어 출력 · stderr에 `[INFO] 작성 규칙: {폴더 경로}` 표시
- 규칙 수정 = `guides/` 파일 수정 · 다음 요청부터 반영(모드별 파일 목록 `guides/README.md`)

## 폴더 구성

```
PJT-SI-Lifecycle/
├── README.md                    이 문서
├── CLAUDE.md                    진입 안내 (폴더를 열면 자동 로딩)
├── SKILL.md                     동작 규칙 정본 (기본 = PC/모바일 B2C 화면설계)
├── ONBOARDING.md                설치 · 시작 안내 (공유 리포 받기 → 반영 → 패키지 · 환경 점검 → 첫 요청)
├── HISTORY.md                   구축 맥락 · 결정사항 · 트러블슈팅 (인수인계용)
├── GUIDE.md                     사용 가이드 · 단계 구성(A ~ H) · 흐름 도식 · 요청 방법 · 폴더 구조
├── UPDATE-GUIDE.md              기존 설치 PC 업데이트 절차 (자동 · 수동 · 업데이트 뒤 점검 · 예전 방식 설치 PC 정리)
├── THIRD-PARTY-NOTICES.md       차용 출처 · 라이선스 고지
├── LINKED.md                    포함한 사본(스킬 7종 · 하네스 2종)의 출처 · 기준 커밋 · 갱신 방법 · 외부 연동 스킬(디자인 6종)의 출처 · 설치
├── sync-linked.sh · .ps1        원본 리포에서 사본 갱신
├── .claude-plugin/marketplace.json  mod 설치 목록 (si-lifecycle 등록 · claude plugin install 이 읽는 파일)
├── mods/si-lifecycle/           Claude Code mod — 저장 직후 규칙 점검(경고만) · 입력창 위 단계 표시 줄 (선택)
├── .claude/settings.json        세션 시작 훅 — 외부 연동 스킬(디자인 6종) 최신 판 확인 · 갱신(하루 1회 · 뒤에서 실행)
├── requirements.txt             Python 패키지 목록(openpyxl · python-pptx · holidays 등) — python -m pip install -r requirements.txt
├── .gitignore                   착수 산출물 output/ · 빌더 중간물 scripts/_build/ 제외
├── .claude/skills/requirements-generator/  (사본) 요구사항 정의서 생성 스킬 · A 요구사항 정의
├── .claude/skills/flowchart-defense/  (사본) 흐름도 검토 · 방어설계 스킬 · C Service Flow
├── .claude/skills/ia-builder/   (사본) IA 생성 스킬 · D-1 IA에서 자동 로드
├── .claude/skills/qa-master/    (사본) 테스트케이스 생성 · QA 검토 스킬 · G-1 검수 · G-2 테스트케이스 생성
├── .claude/skills/meeting-minutes/  (사본) 회의록 작성 스킬 · H-2 회의록
├── .claude/skills/weekly-report/  (사본) 주간보고 PPT 작성 스킬 · H-3 정기보고
├── .claude/skills/wbs-generator/  (사본) WBS 엑셀 생성 스킬 · H-4 WBS · H-5 통합관리대장
├── screen-spec-id/              (사본) 화면ID 채번 · 화면명세서 생성 하네스 · D-2 화면코드
├── test-runner/                 (사본) 테스트케이스 브라우저 실행 하네스 · G-3 테스트 실행
├── guides/                      작성 규칙 정본 (fetch_guide.py가 읽는 대상 · guides/README.md)
│   ├── features-list.md         기능 ID ↔ 기능명 · 카테고리 (14분류 91개)
│   ├── prd-structure.md         PRD 9섹션 + 화면 타입 17종 체크리스트
│   ├── prd-trace-guide.md       추적형 PRD(B PRD 기본 규격) · 장 구성 · 원고별 표 열 · ID와 연결 · 빌드와 점검
│   ├── exception-check.md       화면마다 돌리는 예외 점검 10항목 · 바뀐 결정의 옛 표현 찾기
│   ├── flowchart-rules.md       Mermaid 도형 · 색 클래스(플로우차트 템플릿 기준) · 작성 원칙
│   ├── frd-writing.md           화면설계서 기본 양식(FRD 시트) · 번호 규칙(N · N-k) · 설명 · 와이어 키트 · 화면 플로우(선택) · 만들기와 확인
│   ├── sb-writing.md            화면 분리 · Description에 쓰는 것(공통) · 종전 2560 시트 호환
│   └── design-draft.md          디자인 시안 쓰는 법(E 디자인) · 표시(data-sb) · 상태 시안 · 토큰 · 한글 보정 · 스킬 사이 판정
├── rules/                       분기 · 계약 규칙
│   ├── output-contract.md       산출물 계약 (단계별 형태 확인 = 문서 형태 · 제작 사이즈 · 기본 규격 · 샘플 · ID · 폴더 · 진행 기록 · 모든 모드 공통)
│   ├── admin-sb.md              어드민 분기 (A-1 템플릿 SB · A-1.1 챗봇 어드민 · A-1.2 공통 어드민 규격 · A-2 워크북 → PRD)
│   ├── routing.md               자연어 요청 해석 (요청 문장 → 단계 A ~ H → 쓰는 스킬 · 에이전트 · 도구 → 필요한 입력)
│   ├── project-kickoff.md       프로젝트 착수 분기 (P-1 신규 서비스 A ~ D · 요구사항 정의 · PRD · Service Flow · IA & 화면코드 & 화면설계 · 단계별 스킬 · 하네스 연동)
│   ├── design-track.md          E 디자인 (E-1 디자인 방향 수립 · E-2 시안 제작 · E-3 상세 디자인 제작 · 디자인 스킬 6종 역할 분담)
│   ├── publishing.md            F 퍼블리싱 (F-1 마크업 환경 확인 · F-2 퍼블리싱 제작 · F-3 코딩리스트)
│   ├── qa-track.md              G 검수 (G-1 PRD · 화면설계 · Service Flow 검수 · G-2 테스트케이스 생성 · G-3 테스트 실행 및 결과 기입)
│   ├── seo-geo.md               SEO · GEO 적용 (단계 착수 전 적용 확인 · B PRD · D 설계 · E 디자인 · F 퍼블리싱 단계별 반영 · G-4 점검 12항목 · 점검 절차 · 외부 스킬 · 개발 · 운영 인계)
│   ├── communication.md         H 커뮤니케이션 (H-1 산출물 관리계획서 · H-2 회의록 · H-3 정기보고 · H-4 WBS · 상세판 · H-5 통합관리대장 · 수시)
│   └── stage-single.md          단계 단독 작업 (한 단계만 따로 요청받았을 때의 준비 · 저장 위치)
├── scripts/
│   ├── fetch_guide.py           작성 규칙 로드 (guides/ 정본을 모드별로 묶어 출력)
│   ├── build_frd.py             화면설계서 입력(frd-*.json · wire/) → FRD 시트 HTML + 목록 · 작성 규칙 점검(--check) · 화면 플로우맵(--screen-flow)
│   ├── frd_to_figma.py          화면설계서 입력 → Figma 전송 파일(시트마다 하나 · --screen-flow 면 시트 사이 연결선 파일 추가)
│   ├── flow_to_figma.py         플로우차트 문서(Mermaid) → Figma 전송 파일 (플로우차트 템플릿 스타일)
│   ├── figma_kit.py             Figma 전송 도우미(헤드리스 측정 · 전송 파일 · 미리보기)
│   ├── figma_build.js           Figma 조립 코드 (use_figma에 넣어 실행)
│   ├── figma_upload.sh          전송 파일 올리기 (upload_assets의 submitUrl)
│   ├── generate_sb.py           (종전 2560 시트) screens.json → 화면별 SB HTML (variant별 캔버스 주입 · 로고 검증)
│   ├── init_project.py          프로젝트 착수 작업 폴더 · 진행 기록 · PRD 원고 양식 생성 (output/{slug}/) · --seo = SEO · GEO 적용 값(target · exclude · unset)을 진행 기록과 PRD 원고에 기입
│   ├── project_folders.py       프로젝트 폴더 구조 생성 (준비 Step 0.5) · list · show · create(로컬 PC) · git(Git 저장소 — 커밋까지 · 올리기는 --push)
│   ├── issue_board.py           GitLab 이슈 보드 단계 생성 (준비 Step 0.5) · show · init(고쳐 쓸 사본) · gitlab(미리보기 — 적용은 --apply) · selftest
│   ├── req_to_prd.py            확정 요구사항(JSON) → PRD 요구사항 원고 · 요구 ID 채움
│   ├── ia_to_prd.py             확정 IA(+ D-2 채번 결과) → PRD IA 원고 · 본문 화면 목록 · 화면 목록(screen-list.json)
│   ├── sb_to_prd.py             화면설계서 입력(frd-*.json · 종전 screens.json) → PRD 화면 상세 원고 초안 · --seo = 이미 있는 화면의 「검색 · AI 노출」 행만 갱신
│   ├── build_prd.py             추적형 PRD 원고(md) → 단일 HTML · 연결 점검(--check · SEO · GEO 적용 기재 · 예외 점검 · 정책과 다른 수치 포함) · 옛 표현 찾기(--find) · 블록 번호 기입(--assign-ids)
│   ├── build_doc.py             md 원고 → 문서형 HTML (전용 도구가 없는 단계의 HTML 형태 · 장 헤드라인 · 큰 숫자 줄 · Mermaid · 원고 점검 --check)
│   ├── design_track.py          E 디자인 도구 · skills(스킬 준비 점검 · 최신 판 확인) · kit(taste-skill 키트 복사 · 판 대조) · astryx(작업 화면 컴포넌트 시스템 — setup 작업 폴더 설치 · run 명령 실행 · export 시안 파일로 내보내기 · status 현황) · init(화면 계약) · check(요소 번호 ↔ 시안 추적 · 전 화면 누락 점검 · 화면 목록 대조) · measure(화면 깨짐 측정 — 문서 폭 넘침 · 화면 밖 요소 · 작은 누르는 영역) · export(시안 보드 · trace.json · 발송용 이미지 PNG / JPG / WebP) · ref(레퍼런스 캡처 · 목록 · 등록 취소 · 대조)
│   ├── chrome_cdp.py            레퍼런스 주소 캡처(Chrome 원격 조종 · 화면을 가리는 층 숨김 · 긴 화면 이어 붙이기 · 모바일 폭) — design_track.py ref add 가 호출 · 모듈 스크립트 화면(taste-skill 키트)의 발송용 이미지 캡처(export --shots)
│   ├── skills_update.py         외부 연동 스킬(디자인 6종 · SEO · GEO 7종 선택 설치) 최신 판 확인 · 갱신 — status · update · install(스킬 폴더 단위 · 사용자 확인 뒤) · daily(하루 1회 · 세션 시작 훅과 준비 점검이 호출)
│   ├── pm_ledger.py             H-4 WBS · H-5 통합관리대장 — 구글 시트 호환 엑셀 생성(wbs · ledger) · 입력 점검(check) · 엑셀에서 입력 되읽기(read) · 공휴일 고정(--pin-holidays)
│   ├── pm_ledger_html.py        WBS · 통합관리대장 HTML 판(진척 요약 · 일정표 · 이슈 대장 · 인력 현황) — pm_ledger.py --html 이 호출
│   ├── wbs_detail.py            H-4 WBS 상세판 — 화면코드별 공정 진척 체크표(구글 시트 호환 엑셀) · 화면 목록에서 입력 생성(init) · 입력 점검(check) · 엑셀 생성(build) · 엑셀에서 입력 되읽기(read) · selftest
│   ├── doctor.py                실행 환경 · 견본 재생성 점검(Windows · macOS · Linux 에서 같은 항목) · envtools.py = OS 차이를 감싼 공통 도구 · 측정 · 캡처용 127.0.0.1 임시 서버
│   ├── publish_track.py         F 퍼블리싱 도구 · env(Node · Sass 준비 점검) · init(화면코드 → 코딩리스트 원본 publish.json) · sass(SCSS → CSS) · check(화면코드 ↔ 디자인 ↔ 퍼블리싱 대조) · list(00_코딩리스트.html)
│   ├── seo_geo.py               SEO · GEO 도구 · plan(D-3 화면설계서 입력의 「검색 · AI 노출」 정의 점검) · check --stage design(E 시안 구조 점검 → seo-geo.design.json) · check(퍼블리싱 화면 12항목 측정 + 사람 확인 병합 → seo-geo.json · seo-geo.manual.json · --frd = 화면설계서 정의 대조) · report(리포트 원고 md · --prev = 앞 판 개정 이력 승계) · skills(외부 SEO · GEO 스킬 준비 점검)
│   ├── tc_from_json.py          G-2 테스트케이스 입력(JSON) → 테스트케이스 엑셀(qa-master 양식 고정) · 입력 점검 · 만든 엑셀 되읽기 대조 · 추적 커버리지 요약
│   ├── validate_a2ui.py         A2UI 입력 폼 점검 — templates/a2ui/ 의 스키마 · 색인(catalog.json) · 폼 전체(forms/*.json)의 필수 키 · 질문 유형 · 선택지 · 조건부 표시 대상 · 색인 누락 · 불일치(표준 라이브러리)
│   ├── admin_screen.py          관리자 화면 — 화면설계서의 관리자 템플릿 와이어 → E-3 디자인 · F-2 퍼블리싱 화면 파일(--design · --publish)
│   ├── wirekit.py               관리자 화면에 와이어 키트 부품을 섞어 쓸 때의 도우미 — build_frd.py(섞어 쓴 부품 안내 줄) · admin_screen.py(키트 스타일 · 아이콘 동봉)가 사용
│   ├── build_admin_sb.py        어드민 템플릿 + 화면 본문 → 어드민 SB
│   ├── parse_admin_spec.py      어드민 세부기능정의 워크북 파서 + 커버리지 검증
│   ├── build_chatbot_sb.py      (내부용) 인텐트 워크북 → 챗봇 SB 일체 생성
│   ├── chatbot_to_sb.py         (내부용) 인텐트 워크북 → screens.json
│   ├── chatbot_components.py    (내부용) KRDS 아키타입 12종 렌더러
│   ├── build_component_guide.py (내부용) 챗봇 컴포넌트 카탈로그 HTML
│   └── serve.py                 (내부용) 산출물 폴더 로컬 미리보기 서버 — 챗봇 SB 출력 · 퍼블리싱 화면(G-3 테스트 대상) · taste-skill 키트 시안(모듈 스크립트 화면) 보기 · `--port 0` = 빈 포트
├── templates/                   출력에 실제로 삽입 · 복사되는 것
│   ├── frd/                     화면설계서 FRD 시트 · frd.css(시트) · wire.css(와이어 키트) · icons.svg · frd.js · screens.json(입력 양식) · route.js(시트 배치 · 연결선 길 찾기) · flowmap.js · flowmap.css(화면 플로우맵) · admin-fit.css(시트 안 관리자 템플릿 보정 스타일) · admin-mix.css(관리자 화면에 키트 부품을 섞을 때의 정리 스타일)
│   ├── sb-style-block.html      (종전 2560 시트) SB 인라인 <style> 전체 (시트 골격 · 메타 헤더 · 캔버스 · 푸터)
│   ├── sb-logo-data-url.txt     ETRIBE 로고 base64 (생성 시 MD5 검증 · 수정 금지)
│   ├── etribe-logo.png          로고 원본
│   ├── admin-common.html        공통 어드민 템플릿 (권장 기본)
│   ├── admin-chatbot.html       챗봇 어드민 템플릿
│   ├── admin-krds.html          KRDS 기본 어드민 템플릿
│   ├── Commom-sb-styleguide.md  공통 화면설계 구성요소 가이드 (KRDS → 모노톤 변환 기준)
│   ├── pipeline/progress.md     진행 기록 양식 (init_project.py가 채워서 복사)
│   ├── project-folders/         프로젝트 폴더 구조 정본 · build.txt(구축 프로젝트형) · basic.txt(기본형) — 한 줄 = 폴더 경로 하나
│   ├── issue-board/default.json GitLab 이슈 보드 기본 단계 정본 · 보드 2개(Development · 담당자별) · 단계 8개 · 추가 라벨 1개
│   ├── flow/플로우차트.md        C 플로우차트 문서 양식 (Mermaid · 방어설계 점검 표 · 화면 연결 표 · 화면 후보 목록)
│   ├── ia/ia-input.json         D-1 IA 입력 양식 (4단계 연결형 헤더 · ia-builder 입력 JSON)
│   ├── design/                  E 디자인 양식 · contract.json(화면 계약) · 디자인시안프롬프트.md · 시안검사리포트.md · board.css(시안 보드) · astryx/(Astryx 테마 시작 파일 · 웹폰트 조각 · 화면 예시)
│   ├── publish/                 F 퍼블리싱 양식 · list.css(코딩리스트 스타일) · admin-page.css(관리자 화면을 한 장 페이지로 낼 때의 페이지 틀 스타일 — admin_screen.py)
│   ├── html/문서형.html          문서형 HTML 골격 (전용 도구가 없는 단계의 HTML 형태 · build_doc.py가 사용)
│   ├── communication/산출물관리계획서.md  H-1 산출물 관리계획서 양식
│   ├── communication/wbs.json · ledger.json  H-4 WBS · H-5 통합관리대장 입력 양식 · ledger.css = 두 문서 HTML 판 전용 스타일
│   ├── communication/wbs-detail.json      H-4 WBS 상세판(화면별 진척) 입력 양식
│   ├── a2ui/                    A2UI 입력 폼 (웹 화면 연동용 · 출력 미포함) · question-types.schema.json(질문 유형 10종 · 조건부 표시 · 버튼 동작) · catalog.json(폼 색인) · forms/(단계 · 분기별 폼 14종) · README.md(연동 개발 안내) — GUIDE.md 4.5
│   └── prd-trace/               추적형 PRD 양식 · docs/ = 원고 양식 · assets/ = 표시 계층(스타일 · 연결 스크립트 · 글꼴)
├── reference/                   기존 산출물 레퍼런스 (생성물 미포함)
│   └── admin-common-design-system.html  공통 어드민 디자인 시스템 사본
└── samples/                     단계별 제작 샘플 (색인 samples/README.md 「단계별 샘플」)
    ├── pipeline/                단계를 잇는 견본 (가상 서비스 테스트커머스) · A_requirements = 요구사항 정의서 · B_prd = 추적형 PRD 원고 + 결과 HTML · C_service-flow = 플로우차트 문서 · D1_ia = IA · D2_screen-code = 화면명세서 · D3_screen-design = 화면설계서(FRD 시트 HTML + 입력) · E_design = 디자인(디자인 시안 프롬프트 · 시안 · 시안 검사 리포트) · F_publishing = 퍼블리싱(화면 HTML · SCSS · JavaScript · 코딩리스트) · G1_review = QA 검토 리포트 · G2_testcase = 테스트케이스 · G3_testrun = 테스트 실행 결과(엑셀 기입본 · HTML 리포트 · 증적) · G4_seo-geo = SEO · GEO 점검 리포트(원고 · HTML · 측정 원본 · 사람 확인 입력) · H_communication = 산출물 관리계획서 · 회의록 · 주간보고 · WBS · 통합관리대장
    ├── admin/                   어드민 화면 본문 src 12장 (메인 관리 견본 · 화면 코드 DEMO)
    └── b2c/                     범용 B2C 완성 예시 · mobile 4 · pc 4 · long-page 1 + 입력 json
```

### 폴더 역할 구분

이름이 비슷해 헷갈리기 쉬운 폴더의 경계

| <div align="center"><sub>폴더</sub></div> | <sub>담는 것</sub> | <sub>판단 기준</sub> |
|:---|:---:|:---:|
| <sub>`samples/`</sub> | <sub>기본 규격으로 만든 **단계별 샘플**</sub> | <sub>형태 질문 때 제시 · `admin/` = 본문 src · `b2c/` = 완성 결과물 · 새 산출물의 패턴 참고</sub> |
| <sub>`reference/`</sub> | <sub>**기존 산출물 레퍼런스** (디자인 시스템 등)</sub> | <sub>사람이 열어 보는 참고물 · 생성물 미포함</sub> |
| <sub>`templates/`</sub> | <sub>출력에 **실제로 삽입 · 복사되는** 골격 · 에셋</sub> | <sub>생성물의 일부 (스타일 블록 · 로고 · 어드민 템플릿 · 진행 기록 양식) · 예외 `a2ui/` = 웹 화면 연동용 입력 폼 계약(출력 미포함)</sub> |
| <sub>`rules/`</sub> | <sub>분기 · 계약 **규칙 문서** (`*.md`)</sub> | <sub>`output-contract.md` = 모든 모드 공통 · `routing.md` = 자연어 요청 해석 · 어드민 · 프로젝트 착수 · 디자인 · 퍼블리싱 · 검수 · 커뮤니케이션 문서는 해당 요청일 때만 읽는 지시문</sub> |
| <sub>`guides/`</sub> | <sub>**작성 규칙 정본** (`*.md`)</sub> | <sub>모든 요청의 기본 규칙 · `fetch_guide.py`의 읽기 대상</sub> |

- 새 어드민 화면 패턴 = `samples/admin/DEMO-AD-MN01-0000.src.html` · 범용 B2C 화면 패턴 = `samples/b2c/` 완성 예시

## 용어

| <div align="center"><sub>용어</sub></div> | <sub>뜻</sub> |
|:---|:---:|
| <sub>**PRD**</sub> | <sub>기능 하나를 상세 정의하는 명세서 `.md` · 9섹션</sub> |
| <sub>**SB**</sub> | <sub>화면설계서(스토리보드) · 와이어프레임 + Description HTML</sub> |
| <sub>**추적형 PRD (B PRD)**</sub> | <sub>요구사항 · 정책 · 화면 · 기능 행 · 데이터가 서로 어디에 걸리는지 이어 둔 단일 기준 문서 · HTML 한 파일 · 항목 선택 시 영향 범위 표시 · 프로젝트 스펙에 화면 대응 방식 명시 · 기능 하나를 다루는 9섹션 PRD와 다른 문서(`guides/prd-trace-guide.md`)</sub> |
| <sub>**원고**</sub> | <sub>추적형 PRD의 md 원고 세트(`B. PRD/원고/`) · `build_prd.py`가 HTML 한 파일로 묶는 입력 · PRD 수정은 원고에서</sub> |
| <sub>**산출물 형태 · 기본 규격**</sub> | <sub>단계 산출물의 문서 형태(기존 규격 문서 / HTML / 내 양식)와 제작 사이즈 · 모든 단계 진입 전 확인 · 양식이 없을 때 쓰는 미리 정의된 규격이 기본 규격(`rules/output-contract.md` §2)</sub> |
| <sub>**요구사항 정의서**</sub> | <sub>A 요구사항 정의의 산출물 · 회의록 · RFP에서 뽑은 요구사항을 출처와 함께 정리한 엑셀 · 확정 뒤 PRD 요구사항 장으로 이관</sub> |
| <sub>**Service Flow · 화면코드**</sub> | <sub>단계 이름 · C Service Flow의 산출물 = 플로우차트 · D-2 화면코드의 산출물 = 화면명세서(화면ID 채번 결과)</sub> |
| <sub>**E 디자인**</sub> | <sub>E-1 디자인 방향 수립 · E-2 시안 제작(대표 화면 검사 → 시안 확정) · E-3 상세 디자인 제작(화면코드 기준 전체 화면 · 누락 0 · 전체 화면 검사) · 화면설계 뒤 · PRD 뒤 · 자료 없이 바로 진입 · 디자인 스킬 6종을 역할로 나눠 사용(설득 화면 `taste-skill` · 작업 · 읽기 화면 `impeccable`) · 작업 화면의 틀 · 부품 = Astryx(`rules/design-track.md`)</sub> |
| <sub>**F 퍼블리싱 · 코딩리스트**</sub> | <sub>E-3 디자인 전체 화면을 화면ID 단위로 퍼블리싱하는 단계(F-1 마크업 환경 확인 · F-2 퍼블리싱 제작 · F-3 코딩리스트) · 코딩리스트 = 화면코드 ↔ 디자인 화면 ↔ 퍼블리싱 화면을 한 표로 맞춰 보는 `00_코딩리스트.html` · 링크는 새 탭으로 연결(`rules/publishing.md`)</sub> |
| <sub>**화면 대응 방식**</sub> | <sub>「반응형」(한 화면이 폭에 따라 배치 변경 · 분기점) 또는 「적응형」(PC · 모바일 화면 따로 제작) · PRD 프로젝트 스펙에 명시 · D-3 화면설계 · E 디자인 · F 퍼블리싱이 같은 값 사용</sub> |
| <sub>**G 검수**</sub> | <sub>G-1 문서 검수(`qa-master`의 QA 검토로 PRD · 화면설계서 · 플로우차트의 누락 · 모순 · 모호 · 테스트 불가 표현 점검 · D-3 직후 먼저 진행 가능) · G-2 테스트케이스 생성 · G-3 테스트 실행 및 결과 기입(결과는 G-2 TC 엑셀에 기입)(`rules/qa-track.md`) · G-4 SEO · GEO 점검(검색 · AI 답변 노출 12항목 · SEO · GEO 적용 대상일 때)(`rules/seo-geo.md`)</sub> |
| <sub>**SEO · GEO**</sub> | <sub>SEO = 검색 결과 노출 최적화 · GEO = AI 답변(생성형 검색) 노출 최적화 · 적용 대상 여부(대상 / 대상 제외 / 미정)를 준비 단계와 B PRD · D 설계 · E 디자인 · F 퍼블리싱 진입 때 먼저 확인 · 대상이면 PRD에 명시하고 단계마다 반영(`rules/seo-geo.md` §3) · G-4에서 12항목으로 점검 · 결과는 자동 점검(도구 측정) · 사람 확인(문서 · 화면 판단) · 개발 · 운영 인계(퍼블리싱에서 정할 수 없는 것) 세 갈래로 기록</sub> |
| <sub>**H 커뮤니케이션**</sub> | <sub>순서에 묶이지 않는 수시 단계 · H-1 산출물 관리계획서(프로젝트 시작 때 먼저 안내) · H-2 회의록(`meeting-minutes`) · H-3 정기보고(`weekly-report`) · H-4 WBS(`wbs-generator` · 화면별 진척 상세판) · H-5 통합관리대장(이슈 관리 대장 · WBS · 인력 현황)(`rules/communication.md`)</sub> |
| <sub>**A2UI 입력 폼**</sub> | <sub>단계마다 묻는 질문을 웹 화면의 입력 폼으로 받을 때의 선언형 계약(`templates/a2ui/` · 질문 유형 10종 · 단계별 폼 14종) · Claude Code 대화 진행에는 불필요 · 터미널 대화의 질문은 기존 `rules/*.md` 그대로(`GUIDE.md` 4.5)</sub> |
| <sub>**산출물 관리계획서**</sub> | <sub>H-1의 산출물 · 프로젝트의 산출물 규정(프로젝트 코드 · 단계코드 · 파일명 · 버전 부여 기준 · 개정이력 양식 · 적용 제외 · 단계별 산출물 목록과 문서 형태 · 저장 폴더)을 정한 문서 · 정한 값은 뒤 단계 형태 확인의 기본값</sub> |
| <sub>**자연어 요청 해석**</sub> | <sub>요청 문장 → 해당 단계(A ~ H) → 쓰는 스킬 · 에이전트 · 도구 → 필요한 입력 순서의 해석 · 단계와 스킬을 먼저 제시한 뒤 진행(`rules/routing.md`)</sub> |
| <sub>**화면 계약**</sub> | <sub>시안이 담아야 하는 화면별 요소 번호 · 이름 · 규칙 · 상태 · 이동(`contract.json`) · 화면설계서 입력에서 추출 · 시안 요소의 `data-sb="번호"`와 1:1 대조(추적 점검)</sub> |
| <sub>**시안 보드 · 상태 시안**</sub> | <sub>시안 보드 = 시안 폴더의 목록 화면(`index.html` — 화면별 미리보기 · 추적 결과) · 상태 시안 = 팝업 · 빈 결과 · 오류 같은 조각을 모아 그린 파일(`{화면ID}.states.html`)</sub> |
| <sub>**단계 단독 작업**</sub> | <sub>A ~ H 전체를 타지 않고 한 단계만 수행하는 요청 · 받은 자료가 그 단계의 입력(`rules/stage-single.md`)</sub> |
| <sub>**방어설계 점검**</sub> | <sub>C Service Flow에서 플로우의 빠진 예외 · 실패 · 빈 결과 · 취소 · 수정 · 막다른 길을 `flowchart-defense` 스킬의 패턴 1~8로 찾아 보강하는 절차 · PRD 근거 흐름 · 보강(`[추가]`) · 추정(`[추정]`) 구분</sub> |
| <sub>**화면 후보**</sub> | <sub>B PRD 본문 5절에 적고 C 플로우에서 확정하는 화면 목록(화면명 · 화면타입) · IA의 화면 행 재료</sub> |
| <sub>**프로젝트 코드**</sub> | <sub>착수 모드 산출물 파일명의 첫 조각(예 `TCM`) · `프로젝트코드-단계코드-문서명-버전-작성일자`</sub> |
| <sub>**진행 기록**</sub> | <sub>`output/{slug}/progress.md` · 단계별 형태 · 현황 · 결정 · 가정 기록 · 세션이 끊겨도 이어서 진행하는 기준</sub> |
| <sub>**기능 ID · 카테고리**</sub> | <sub>`A-XX` → `01_auth_account` · `B-XX` → `02_mypage_personalization` · `C-XX` → `03_content_board` 등 · `ADM-XX` 별도 · 정확한 매핑은 `guides/features-list.md`</sub> |
| <sub>**화면 ID**</sub> | <sub>기능 ID + 일련번호 3자리 (예 `A-01-001`) · 착수 모드는 D-2 화면코드에서 채번한 화면ID (예 `FO-SB-PW-BR-00012`)</sub> |
| <sub>**variant**</sub> | <sub>SB 양식 종류 · 모바일(`mobile`) 또는 PC(`pc`)</sub> |
| <sub>**Description**</sub> | <sub>SB 우측 패널의 번호별 설명 · 캔버스 넘버 배지와 1:1</sub> |
| <sub>**FRD 시트**</sub> | <sub>화면설계서의 기본 양식 · Figma 「[기획][ETRIBE] 화면설계 가이드」의 시트(Page Index · 와이어프레임 · REQ. ID · Description)</sub> |
| <sub>**하위 번호**</sub> | <sub>화면설계서 번호의 2단계 · 부모 번호-순번(`4-1` · `4-2`) · 영역 안 세부 요소, 그 요소에서 열리는 팝업 · 상태 조각, 조각 안의 요소</sub> |
| <sub>**화면 플로우**</sub> | <sub>화면설계서 시트 사이 연결선 + 플로우맵 · D-3 화면설계의 선택 사항(적용 확인 때만) · C 플로우차트와 다른 산출물</sub> |
| <sub>**화면설계서 입력**</sub> | <sub>`frd-{채널}.json`(설명) + `wire/`(와이어 조각) · HTML · Figma · PRD 화면 상세가 모두 여기서 생성 · 종전 2560 시트는 `screens.json` → `generate_sb.py`</sub> |
| <sub>**slug**</sub> | <sub>착수 모드 산출물 폴더명 · 영문 · 숫자 · 하이픈 (예 `test-commerce`)</sub> |

## 자주 묻는 질문

| <div align="center"><sub>질문</sub></div> | <sub>답</sub> |
|:---|:---:|
| <sub>쓰는 양식이 따로 없는 경우</sub> | <sub>형태 질문에 `기본으로` 답변 → 단계별 기본 규격으로 제작 · 기본 규격 샘플은 `samples/README.md` 「단계별 샘플」</sub> |
| <sub>기존 규격 대신 HTML로 받고 싶은 경우</sub> | <sub>형태 질문에 `HTML로` 답변 → 표 구성 · 항목은 기존 규격과 같은 자기완결 단일 HTML · 제작 사이즈(문서형 = 롱스크롤 + A4 인쇄 · 슬라이드형 = 1280 × 720) 함께 확인</sub> |
| <sub>회사 · 고객 양식으로 받고 싶은 경우</sub> | <sub>형태 질문에 양식 파일 경로 전달 → 구조 대응표 확인 후 그 양식으로 제작 · 다음 단계가 읽는 항목(ID · 화면명 · 화면타입)은 부록 표 유지 제안</sub> |
| <sub>Figma MCP가 연결돼 있지 않은 경우</sub> | <sub>플로우차트는 Mermaid 문서까지 · 화면설계서는 HTML까지만 생성 · 완료 보고에 Figma 미생성 표기</sub> |
| <sub>착수 PRD를 고치고 싶은 경우</sub> | <sub>HTML 직접 수정 금지 · `B. PRD/원고/`의 md 수정 후 `python scripts/build_prd.py "…/B. PRD/원고"` 재빌드 · 빌드 출력의 점검 수치(없는 ID · 연결 없는 요구사항) 확인</sub> |
| <sub>한 단계만 필요한 경우</sub> | <sub>그 단계만 요청(`요구사항 정의서 만들어줘` · `TC 뽑아줘`) → 준비 절차 최소화 후 그 단계만 수행 · 진행 중인 프로젝트가 있으면 그 폴더에 저장, 없으면 `output/_single/`</sub> |
| <sub>단계 이름을 모르는 경우</sub> | <sub>하려는 일을 그대로 요청(`화면코드 생성` · `디자인 시안 추출해줘`) → 해석한 단계와 쓰는 스킬 · 에이전트 제시 → 입력 확인 → 형태 확인 → 실행 · 어느 단계인지 갈리면 후보 제시(`rules/routing.md`)</sub> |
| <sub>파일명 · 버전 규칙을 프로젝트에 맞게 정하고 싶은 경우</sub> | <sub>`산출물 규정 정해줘` 요청 또는 프로젝트 시작 때의 안내에 응답 → H-1 산출물 관리계획서 작성 · 건너뛰면 `rules/output-contract.md`의 기본 규정 적용</sub> |
| <sub>퍼블리싱 결과를 한눈에 보고 싶은 경우</sub> | <sub>`00_코딩리스트.html` 열람 · 화면ID별 디자인 화면 · 퍼블리싱 화면 링크는 새 탭으로 연결 · 견본 `samples/pipeline/F_publishing/`</sub> |
| <sub>테스트 결과가 적히는 곳</sub> | <sub>G-2 TC 엑셀(qa-master 양식)의 복제본 · 「테스트케이스」 시트 실행 컬럼 · 회차마다 새 파일 · 원본 TC 엑셀 보존</sub> |
| <sub>착수 PRD 샘플 위치</sub> | <sub>견본 = `samples/pipeline/B_prd/`(가상 서비스 · 원고 + 결과 HTML) · 기준 샘플 원본 = 사내 프로젝트의 PRD 페이지(주소 · 열람 정보는 관리자 보관 · 열람 비밀번호 필요)</sub> |
| <sub>설치 · 업데이트 방법</sub> | <sub>처음 설치 = `ONBOARDING.md` · 업데이트 = `UPDATE-GUIDE.md`(주 1회 자동 · `bash share/update.sh` 수동)</sub> |
| <sub>계정 · 접속 설정 필요 여부</sub> | <sub>불필요 · 작성 규칙 · 양식 · 스크립트 · 스킬 사본 모두 리포 안에 포함</sub> |
| <sub>웹 화면에서 단계 질문을 입력 폼으로 받고 싶은 경우</sub> | <sub>`templates/a2ui/`의 폼 JSON이 정본(질문 유형 10종만 구현하면 단계별 폼 14종 표시) · 연동 개발 안내 `templates/a2ui/README.md` · 사용 시점과 규칙 `GUIDE.md` 4.5 · 폼을 고치거나 업데이트를 받은 뒤 `python -X utf8 scripts/validate_a2ui.py`로 `[PASS]` 확인</sub> |
| <sub>`[ERROR] 작성 규칙 파일 부재` 표시</sub> | <sub>`guides/` 폴더 누락 · 공유 리포는 `bash share/update.sh --force` · 원본 리포는 `git status`로 확인</sub> |
| <sub>PC · 모바일 둘 다 필요</sub> | <sub>한쪽 완료 후 별도 요청으로 다른 쪽 · 화면 분리 결과와 콘텐츠는 두 양식 동일</sub> |
| <sub>긴 화면 잘림 여부</sub> | <sub>잘림 미발생 · 캔버스 높이는 하한만 지정 · 예시 `samples/b2c/long-page/`</sub> |
| <sub>모달 · 다이얼로그 파일 분리 여부</sub> | <sub>별도 파일 금지 · 메인 캔버스 우측 서브 캔버스(예시 `samples/b2c/*/A-01-003.html`) · 공통 어드민 템플릿만 팝업 = 별도 SB 페이지(알럿 · 토스트는 서브 캔버스)</sub> |
| <sub>「패턴 따라가자」의 의미</sub> | <sub>ETRIBE 공통 패턴 자동 적용 · 목록 정렬 고정 우선 → 작성일 DESC · 페이지네이션 10건/페이지 · 모달 닫기 X 버튼 + 배경 클릭 + ESC · 상태/에러 G-01 매핑</sub> |
| <sub>Figma 임포트 후 볼드가 풀리는 현상</sub> | <sub>Static Pretendard 미설치가 원인 · Static OTF/TTF 설치 후 Figma 재시작 (`HISTORY.md` §10.3)</sub> |
| <sub>Figma에서 Description 줄별 분리</sub> | <sub>`<div>` 분리 · CSS `::before` 사용이 원인 · 한 항목 = 하나의 `<p class="desc-block">` 규칙 확인</sub> |
| <sub>SB 로고 손상</sub> | <sub>base64 문자열 손상 · `generate_sb.py`의 PNG MD5 자동 검증 · 손상 시 `templates/sb-logo-data-url.txt` 재생성 (`HISTORY.md` §10.1)</sub> |
| <sub>기능 ID 목록 위치</sub> | <sub>`guides/features-list.md` · 인증/계정 · 마이페이지 · 콘텐츠/게시판 등 13분류 69개 + 어드민 확장 22개</sub> |

## 주의

- 작성 규칙의 위치 = `guides/` 한 곳 · 규칙 수정은 원본 리포에서 진행 후 공유 리포 업데이트로 반영
- 공유 리포를 받은 PC에서 리포 폴더 안 파일 직접 수정 금지 — 업데이트 때 리포 내용으로 복원(`UPDATE-GUIDE.md`)
- `samples/admin/`에는 메인 관리 화면 견본만 수록(화면 코드 `DEMO`) · 고객사 표기 · 타 고객 샘플 미수록
- 기본 모드 산출물 폴더(`01. 공통 기능/` · `90. 어드민/`)는 `.gitignore` 미등록 · 고객 자료가 담기면 커밋 전 확인
- 착수 산출물 폴더 `output/`은 `.gitignore` 등록 · 고객 자료가 담기는 폴더라 리포 반영 금지

## 릴리즈노트

| <div align="center"><sub>요약내용</sub><img width="1" height="1"></div> | <sub>업데이트 일자</sub><img width="1" height="1"> | <sub>소유자</sub><img width="45" height="1"> |
|:---|:---:|:---:|
| <sub>**예외 점검 · 확인 질문 양식 · 옛 표현 점검 추가** — 화면마다 예외 10항목(실패 · 빈 값 · 동시 · 시간 · 개수 · 옛 데이터 · 권한 · 상태 중복 · 좁은 폭 · 다른 경로)을 적용 / 확인 필요 / 미해당으로 기록(`guides/exception-check.md` · 화면설계서 입력 `edge` 칸 → PRD 「예외 점검」 행 · 해당 항목만 적고 「미해당: 나머지」로 마감) · 확인 질문에 답 전 처리 · 답 기한 칸 추가와 「제안대로, Q-003만 …」 답변 방식 · 결정이 바뀐 뒤 옛 표현이 남은 줄 찾기(`build_prd.py --find "옛말=새말"` · `--also` · `retired_terms`) · 정책과 수치가 다른 곳을 확인 후보로 표시 · 예전 PRD 원고는 고치지 않아도 그대로 빌드</sub> | <sub>2026.12.31</sub> | <sub>김단영</sub> |
| <sub>**A2UI 입력 폼 템플릿 추가(웹 화면 연동용)** — 단계마다 묻는 질문을 웹 화면의 입력 폼으로 받는 선언형 계약 `templates/a2ui/` 신설(질문 유형 10종 스키마 `question-types.schema.json` · 폼 색인 `catalog.json` · 단계 · 분기별 폼 14종 `forms/` = 준비 Step 0 ~ 0.3 · Step 0.5 · 갈리는 요청의 후보 선택 · A ~ H · 기능 ID / 어드민 분기 · 연동 개발 안내 `README.md`) · 「기본으로」로 정할 수 없는 질문(SEO · GEO 적용 · 화면 대응 방식 · 퍼블리싱 방식 등)은 자동 기입 금지 표기(`allowAutoDefault: false`) · 테스트 계정 비밀번호 같은 민감 입력은 파일 기록 금지 표기(`secret: true`) · 터미널 대화의 질문은 기존 `rules/*.md` 그대로 · 검증 도구 `scripts/validate_a2ui.py`(표준 라이브러리 · 필수 키 · 질문 유형 · 선택지 · 조건부 표시 대상 · 색인 누락 · 불일치 점검) · 문서 반영 = `GUIDE.md`(준비 · 4.1 구조 · 4.3 도구 · 4.5 A2UI 입력 폼 신설) · `README.md`(폴더 구성 · 용어 · 자주 묻는 질문) · `CLAUDE.md` 폴더 표 · `UPDATE-GUIDE.md` 점검 표 · 함께 정리 = 문서에 빠져 있던 도구 · 양식(`tc_from_json.py` · `admin_screen.py` · `wirekit.py` · `templates/html/` · 관리자 화면 스타일 3종 · WBS · 대장 입력 양식)과 H-4 WBS · H-5 통합관리대장 · `python-docx` 표기 보강 · 시험: 폼 14종 · 질문 88개 검증 통과</sub> | <sub>2026.12.24</sub> | <sub>김단영</sub> |
| <sub>보안 점검 반영 — 어드민 템플릿 주석(`admin-common` · `admin-krds`) · 이력(`HISTORY.md`)의 고객사 영문 표기를 일반 명칭으로 교체</sub> | <sub>2026.12.24</sub> | <sub>김단영</sub> |
| <sub>**설치 · 업데이트 안내와 문서 최신화 · 고객사 표기 정리** — 설치 안내(`ONBOARDING.md`)를 지금 설치 방식으로 새로 작성(공유 리포 받기 → `share/update.sh` → 패키지 · 환경 점검 → 하네스 폴더에서 시작 → 첫 요청 · 선택 도구 · 문제 해결) · 업데이트 안내(`UPDATE-GUIDE.md`)를 자동 · 수동 업데이트 · 업데이트 뒤 점검 · 예전 방식 설치 PC 정리로 교체 · 사내 서버 · 접속 설정 안내 삭제(작성 규칙 = `guides/` 한 곳 · `fetch_guide.py`는 `guides/`만 읽는 도구로 단순화 · 출력은 규칙 파일 머리 줄 외 동일 · 이전 판 인자는 호환용으로 유지) · `SKILL.md` · `CLAUDE.md` · `README.md` · `GUIDE.md` · `HISTORY.md` · `guides/` 안내 문구를 지금 구성 기준으로 정리(사본 9종 표기 · 없는 규칙 문서 참조 정리 · 어드민 작성자 기본값 표기) · 고객사 표기 삭제(어드민 견본 화면 코드를 중립 코드 `DEMO`로 · 파일 9개 이름 변경 · 견본 글자 · 주소 정리 · 어드민 SB 결과물은 바꾼 글자 외 동일) · 기준 PRD 샘플 페이지의 주소 표기를 일반 표기로</sub> | <sub>2026.12.17</sub> | <sub>김단영</sub> |
| <sub>**H-4 WBS 상세판(화면별 진척) 추가** — 작업 · 마일스톤을 보는 기존 WBS는 그대로 두고, 화면코드 기준으로 기획 · 디자인 · 퍼블리싱 · 개발 진척을 담당자별로 체크하는 상세판을 별도 파일로 추가 · 받은 WBS 견본의 단위진척 · 채널별 시트 구성 반영(시트 = 「01.단위진척」 + 단위마다 한 장 · 공정마다 7칸 · 작업 상태 → 진척율 환산 · 예정 진척율 수식 · 묶음별 소계 · 합계 · 변경 이력 색 표시) · `wbs_detail.py`(init · check · build · read · selftest) 신설 · 입력은 D-2 화면 목록에서 생성 · 입력 양식 `templates/communication/wbs-detail.json` · 형태 = 구글 스프레드시트용 엑셀(HTML 판 없음) · 견본 `samples/pipeline/H_communication/TCM-PM-WBS_상세-v0.1-20261215.xlsx` · 시험: 자체 점검 19항목 통과 · 엑셀 재계산 값과 도구 계산 일치(구글 스프레드시트 변환 · macOS 미확인)</sub> | <sub>2026.12.15</sub> | <sub>김단영</sub> |
| <sub>**준비 Step 0.5에 GitLab 이슈 보드 단계 질문 추가** — 프로젝트 폴더를 GitLab에 만들 때 이슈 보드(칸반)의 단계도 질문: 기본 단계 그대로 / 단계 변경 / 생략 · 기본 단계 = 보드 「Development」(유형:요청 → 유형:협의 → 유형:결정 → 유형:리스크 → 완료) + 보드 「담당자별」(대상:기획 → 대상:개발 → 대상:{고객사}) + 추가 라벨 1개 · `issue_board.py`(show · init · gitlab · selftest) 신설 · 단계 정본 `templates/issue-board/default.json` · 단계 변경은 프로젝트 사본(`output/{slug}/issue-board.json`)을 고쳐 적용 · 미리보기(읽기만) → 확인 뒤 `--apply` · 없는 라벨 · 보드 · 단계만 생성(삭제 동작 없음 · 단계가 있는 보드의 순서 · 설정은 `--align`일 때만 맞춤) · 토큰은 환경 변수 `GITLAB_TOKEN`에서만 읽고 주소 · 명령줄 · 진행 기록 기재 금지 · 진행 기록에 「이슈 보드」 칸 추가 · 시험: 모의 서버 13항목 통과(실제 GitLab 적용 미확인)</sub> | <sub>2026.12.15</sub> | <sub>김단영</sub> |
| <sub>**준비에 프로젝트 폴더 구조 생성 단계 추가** — 프로젝트 시작 때 프로젝트 폴더(받은 자료 · 계약 · 보고 · 확정 산출물을 두는 곳)의 구조를 질문: 구축 프로젝트형(단계별 폴더 55개 · 문서 폴더마다 99. History) / 기본형(Resource · Work · Business · Output · Backup · 폴더 11개) / 내 구조(기준 폴더의 구조 복제) / 생성 생략 · 만들 위치 = 로컬 PC / GitLab / 둘 다 · `project_folders.py`(list · show · create · git) 신설 · 구조 정본 `templates/project-folders/`(파일 추가로 구조 확장) · Git 저장소는 맨 끝 폴더에 `.gitkeep`을 두고 그 파일만 커밋 · 올리기(push)는 확인 뒤 `--push` · 저장소 주소의 토큰 · 비밀번호 거절 · 기존 폴더 · 파일 무변경(없는 폴더만 생성) · 확정본을 둘 자리 기본 대응안(`rules/project-kickoff.md` Step 0.5) · 진행 기록에 「프로젝트 폴더」 칸 추가</sub> | <sub>2026.12.09</sub> | <sub>김단영</sub> |
| <sub>**E 디자인에 Astryx 추가** — 작업 화면(목록 · 폼 · 설정 · 대시보드)의 틀 · 부품에 Meta의 컴포넌트 시스템 Astryx(meta/astryx · MIT · npm 패키지) 등록 · 사용 방식 2가지(퍼블리싱 방식에 따라 결정 · 퍼블리싱 방식 = 정적 HTML · SCSS · JavaScript / React 가운데 프로젝트마다 확정 · 기본값 미지정 · 값이 없으면 E 착수 확인에서 문의): 제작(React · 사용자 지정 — 화면 원본 `.tsx` → 한 파일 HTML · 원본이 F 퍼블리싱의 출발점) / 참고(정적 · 미정 — 화면마다 맞는 페이지 템플릿과 부품 문서를 구성의 기준으로 · 제작은 `impeccable`) · 디자인 스킬 6종과 별개(스킬 아님 · 작업 폴더마다 판 고정 설치 · 자동 갱신 제외) · `design_track.py astryx`(setup · run · export · status) 신설 · 내보낸 화면에 `lang` · `data-screen` · 수정 이력 메타 · 웹폰트 자동 반영 · 추적 점검 · 화면 깨짐 측정 · 시안 보드 그대로 사용 · F-1 확인 표에 「퍼블리싱 방식」 행 신설(기본안 없이 확정) · React 방식의 퍼블리싱 구성 추가(`rules/publishing.md` §2.1 · `publish_track.py init --method` · `design_track.py astryx export --flat`) · 양식 `templates/design/astryx/` · 시험: 주문 내역 화면 1장 설치 → 내보내기 → 추적 6/6 → 측정 → 시안 보드(Windows · macOS 미확인)</sub> | <sub>2026.12.09</sub> | <sub>김단영</sub> |
| <sub>**E 디자인에 taste-skill 추가** — 설득 화면(메인 · 랜딩 · 소개 · 프로모션) 제작 스킬로 `taste-skill` 등록(디자인 스킬 5종 → 6종) · 한 화면의 제작 스킬은 하나: 설득 화면 `taste-skill` · 작업 · 읽기 화면 `impeccable` · 관리자 화면 템플릿(화면 계약의 `mode`로 판별 · 미설치 · Node.js 22 미만 · Chrome 미설치 · 레퍼런스 지정이면 전 화면 `impeccable`) · 순서: E-1 방향 정하기(키트 복사 → 브리프 → 문구 → 화면 계획 → 뽑기 → 첫 화면 미리보기) → E-2 설득 대표 화면 + 마감 게이트 → `DESIGN.md` → 작업 대표 화면 → 다섯 렌즈 검사 → E-3 화면별 첫 화면 · 구역만 새로 뽑아 전 화면 제작 · 확인 후 진행 지점: E 착수 형태 확인의 「제작 스킬 배정」 한 줄 · E-1 GATE에서 뽑기 결과 · 구역 계획 · 첫 화면 미리보기 확정 뒤 본 제작(다시 뽑기 · 둘째 팔레트 · 브랜드 색 · `impeccable` 전환 선택) · E-2 GATE에 게이트 결과 · 면제 · 대체 사진 보고(`GATE: PASS`는 시안 확정의 대체 불가) · 무인 실행은 대표 화면까지 · 도구: `design_track.py kit`(키트 복사 · 판 대조 · 수정본 되돌리기) · 모듈 스크립트 화면의 측정 · 캡처를 127.0.0.1 경로로 전환 · 발송용 이미지 이어 붙이기 · `skills`(6종 · Node.js 판 표시) · `skills_update.py`(플러그인 5종) · 퍼블리싱 F-1에 키트 반입 / 다시 짜기 확인 행 · 키트(파일 1,594개 · 약 39 MB)는 리포 미수록</sub> | <sub>2026.12.06</sub> | <sub>김단영</sub> |
| <sub>**SEO · GEO 단계별 적용 · PRD 명시** — SEO · GEO를 G-4 점검에 더해 앞 단계부터 반영하는 구조로 변경 · 값 「SEO · GEO 적용」(대상 / 대상 제외 — 사유 / 미정) 신설 · 준비 단계와 B PRD · D 설계 · E 디자인 · F 퍼블리싱 진입 때 먼저 확인(D · E · F는 답 전 시작 보류 · 개발 단계는 추후 반영 예약) · 대상이면 PRD에 명시(본문 머리 줄 · 성공 기준 · 프로젝트 스펙 9절 필수 5행 · 정책 `POL-SEO-01~04` · 화면 상세 「검색 · AI 노출」 행) + `build_prd.py` 기재 점검(주의가 남으면 PRD 확정 보류) · D-1 IA 비고의 색인 표기 · D-3 화면설계서 입력 `seo` 칸과 시트의 「검색 · AI 노출」 블록 · 설계 점검 `seo_geo.py plan` · E 시안 구조 점검 `seo_geo.py check --stage design`(실패 = 「상」) · F 자체 점검과 G-4의 화면설계서 대조 `check --frd` · 재점검 리포트의 개정 이력 승계 `report --prev` · `init_project.py --seo` · `sb_to_prd.py --seo` · 정본 `rules/seo-geo.md` §3 · 견본 갱신(PRD v0.3 · IA v0.3 · 화면설계서 v0.4 · G-4 리포트 v0.2 — 사람 확인 미흡 6 → 3 · 지적 13 → 12건)</sub> | <sub>2026.12.04</sub> | <sub>김단영</sub> |
| <sub>**G-4 SEO · GEO 점검 추가** — G 검수 아래 검색 · AI 답변 노출 12항목 점검 신설(검색 유입 대상 서비스일 때 · 퍼블리싱 화면이 생긴 뒤) · `scripts/seo_geo.py`(check = 자동 점검 42개 + 사람 확인 10건 병합 · report = 리포트 원고 · skills = 외부 스킬 준비 점검 · 네트워크 미사용) · 규칙 `rules/seo-geo.md`(단계별 예방 항목 B · D-1 · D-3 · F · 지적 되돌리기 · 개발 · 운영 인계 · 금지 사항) · PRD 프로젝트 스펙 양식에 「검색 · AI 답변 노출」 절 추가 · 외부 SEO · GEO 스킬 7종 등록(선택 설치 · 스킬 폴더 단위 `skills_update.py install` · 플러그인 통째 설치 금지 · 판 고정 `.pin`) · 산출물 폴더 `G-4. SEO-GEO점검/` · 견본 `samples/pipeline/G4_seo-geo/`(메인 1장 대상 · 지적 13건) · `doctor.py` 견본 재현 점검 추가</sub> | <sub>2026.12.04</sub> | <sub>김단영</sub> |
| <sub>**G-3 테스트 실행 실증 · 시안 화면 깨짐 측정 추가** — G-3 PC 1회차 실증(퍼블리싱 견본 메인 1장 대상 · test-runner Playwright 경로 · Pass 2 · Fail 0 · Block 7 · 실행 제외 241) · 견본 `samples/pipeline/G3_testrun/`(결과 엑셀 · HTML 리포트 · 증적 18장 · 회차 기록) · G-3 규칙 보완(로컬 서버 `scripts/serve.py --port 0` · 실행 제외 사유와 기록 자리 · 도착 화면 미제작 = Block · `[확인 필요]` = 수행 뒤 판정 보류 · Playwright 명령 줄) · `design_track.py`에 화면 깨짐 측정(`measure` — 문서 폭 넘침 · 화면 밖 요소 · 작은 누르는 영역) · 화면 목록 대조(`--screens`) · 화면 계약에 와이어 글자 수록 · 좁은 폭 첫 화면 이미지 · 디자인 견본 계약 갱신(화면 9 · 요소 86) · test-runner 정본 결함 23건은 원본 리포 반영 대기</sub> | <sub>2026.12.03</sub> | <sub>김단영</sub> |
| <sub>**H-4 WBS · H-5 통합관리대장 추가** — 커뮤니케이션 단계에 WBS와 통합관리대장(이슈 관리 대장 · WBS · 인력 현황) 추가 · 형태 = 구글 스프레드시트용 엑셀 + 문서형 HTML 동시 생성 · `scripts/pm_ledger.py`(wbs · ledger · read · check) · `pm_ledger_html.py`(기준일 스냅샷) · 입력 양식 `templates/communication/wbs.json` · `ledger.json` · 사본 `wbs-generator` 추가(스킬 7종) · 산출물 폴더 `H-4. WBS/` · `H-5. 통합관리대장/` · 견본 `samples/pipeline/H_communication/` · 후속 정리(이슈 값 이름 상 · 중 · 하 · 상위 행 상태 수식 · 공휴일 고정 `--pin-holidays` · 제헌절 2026년부터 포함 · 엑셀 「개정이력」 시트와 HTML 개정 이력 일치)</sub> | <sub>2026.12.03</sub> | <sub>김단영</sub> |
| <sub>**외부 연동 디자인 스킬 하루 1회 갱신** — `scripts/skills_update.py`(status · update · daily) · 세션 시작 훅(`.claude/settings.json`)과 디자인 준비 점검에서 그날 첫 실행 때 최신 판 확인 · 갱신 · 실패해도 단계 진행 · 미설치 스킬 자동 설치 제외 · 끄기 `PJT_SKILLS_UPDATE=off`</sub> | <sub>2026.12.03</sub> | <sub>김단영</sub> |
| <sub>**E-1 레퍼런스 문의 · 시안 품질 하한 보강** — 시안 제작 전 레퍼런스 1 ~ 3개(주소 · 이미지) · 실제 자료 · 피할 것 문의 → 캡처와 9항목 실측표(`design_track.py ref` · `scripts/chrome_cdp.py`) → 방향 후보 · 첫눈 판정의 기준 · 품질 하한에 빈 사진 자리 · 자리 표시 글자 금지와 시안용 대체 사진(CC0 · 출처 기록) 추가 · 답 없이 고른 방향은 「사용자 확정 전」 표기 · 견본 메인 시안 재제작(반려본은 `E_design/work/rejected-20261203/` 보관)</sub> | <sub>2026.12.03</sub> | <sub>김단영</sub> |
| <sub>**남은 단계 검증 · Windows · macOS 동일 동작** — G-2 테스트케이스 견본(TC 250건 · `scripts/tc_from_json.py`) · 자연어 요청 해석 모의 검증(요청 문장 71개 · 빈 곳과 모순 37건 반영) · 실행 환경 점검 `scripts/doctor.py` · `requirements.txt` · 관리자 화면에 관리자 템플릿 적용(`admin_screen.py` · `wirekit.py`) · `si-lifecycle` mod 수록(`mods/si-lifecycle/` · 저장 직후 규칙 점검 · 단계 표시 줄) · 견본의 실주소 표기 · 「없음」 표기 정리 · macOS 실제 실행은 미확인</sub> | <sub>2026.12.03</sub> | <sub>김단영</sub> |
| <sub>**G-1 재검토 검증 · 「상」 되돌리기** — 검수 「상」 6건을 앞 단계 견본에 반영하고 그 항목만 재검토 · 견본 v0.2 교체(PRD · 플로우차트 · IA · 화면명세서 · 화면설계서 · QA 검토 리포트) · 관리자 주문 상세 창 추가(화면 11개) · 재검토에서 나온 지적 3건(상 1건은 같은 차수에 반영) · G-1 규칙에 재검토 절차 추가(고치는 순서 · 리포트 버전 올림 · 「재검토」 장 · 지적 번호 `R-01`) · `scripts/build_doc.py`가 개정 이력 표를 HTML 수정 이력 주석으로 반영</sub> | <sub>2026.12.03</sub> | <sub>김단영</sub> |
| <sub>**G-1 검수 검증 · 문서형 HTML 도구 추가** — 견본 PRD · 플로우차트 · 화면설계서를 `qa-master` QA 검토(모드 2)로 검수한 리포트 수록(`samples/pipeline/G1_review/` · 지적 39건 = 상 6 · 중 22 · 하 11 · 확인 필요 15건 · 형태 = HTML 문서형 + 원고 md) · 전용 도구가 없는 단계의 HTML 형태를 만드는 `scripts/build_doc.py` 신규(md 원고 → 문서형 HTML · 장 헤드라인 · 큰 숫자 줄 · Mermaid · 문서 ID 줄바꿈 방지 · `--check`) · G-1 규칙 보강(들어가기 전 점검 = `build_prd.py --check` · `build_frd.py --check` · PRD 반영 여부 / 리포트에 검토 범위 · 방어설계 보강 분기 반영 표 · 되돌릴 곳 추가 / E 디자인 시안 검사의 되돌릴 것과 대조)</sub> | <sub>2026.12.03</sub> | <sub>김단영</sub> |
| <sub>**단계 구성 재편(A ~ H)** — A 요구사항 정의 · B PRD(서비스 기능 및 정책정의 · 화면 대응 방식 반응형 / 적응형 명시) · C Service Flow · D IA & 화면코드 & 화면설계(D-1 · D-2 · D-3) · E 디자인(E-1 디자인 방향 수립 · E-2 시안 제작 · E-3 상세 디자인 제작 신설 — 화면코드 기준 전체 화면 · 누락 0) · F 퍼블리싱 신설(F-1 마크업 환경 확인 · F-2 전체 화면 퍼블리싱 — 기본안 HTML · SCSS · JavaScript · F-3 코딩리스트 — 화면코드 ↔ 디자인 화면 ↔ 퍼블리싱 화면 · 링크는 새 탭) · G 검수(G-1 문서 검수 · G-2 테스트케이스 생성 · G-3 테스트 실행 및 결과 기입) · H 커뮤니케이션 신설(H-1 산출물 관리계획서 — 프로젝트 시작 때 먼저 안내 · H-2 회의록 `meeting-minutes` · H-3 정기보고 `weekly-report` · 수시) · 트랙 구분 폐지(A → G 한 흐름) · 자연어 요청 해석 추가(요청 문장 → 단계와 스킬 · 에이전트 제시 → 입력 확인 → 형태 확인 → 실행 · `rules/routing.md`) · 모든 단계에 산출물 형태 확인(기존 규격 문서 / HTML / 내 양식 · 제작 사이즈) 추가 · 산출물 폴더와 견본 폴더 이름 변경(`B. PRD/` · `samples/pipeline/B_prd/` 등) · 규칙 `rules/publishing.md` · `rules/communication.md` · 도구 `scripts/publish_track.py` 신규 · HTML 산출물은 스타일을 먼저 확인(기본 스타일 = PRD · 코딩리스트 계열 · 골격 `templates/html/문서형.html`) · 사용 가이드 `GUIDE.md` 신설(단계 구성 · 흐름 도식 · 요청 방법)</sub> | <sub>2026.12.03</sub> | <sub>김단영</sub> |
| <sub>**디자인 트랙 견본 수록 · 보강** — 테스트커머스 메인 한 장을 A → B → C로 끝까지 진행한 견본 수록(`samples/pipeline/D_design/` · 디자인 시안 프롬프트 · 시안 보드 · 대표 화면 · 상태 시안 · `DESIGN.md` · 발송용 이미지 · 시안 검사 리포트 · 검사 원자료) · 견본 제작에서 드러난 것 보강: 화면 계약에 번호 없는 영역(머리 · 바닥의 글자 · 아이콘) 수록과 추적 점검 참고 알림 · 좁은 폭(390) 이미지 캡처 방식 수정 · `export --shots --narrow` · 이동 링크 규칙 · 화면 모드 한글 표기 · 문서 · 양식 · 도구 문구 표현 정리(「이동 표시 누락」 등)</sub> | <sub>2026.12.03</sub> | <sub>김단영</sub> |
| <sub>**디자인 트랙 신설** — 본선 옆에 A 디자인 방향 · B 시안 제작 · C 시안 검사 추가(단계 번호 유지 · 요청 시 시작 · 화면설계서 뒤 / PRD 뒤 / 자료 없이 바로) · 디자인 스킬 5종 역할 분담: `ui-ux-pro-max` 자료 조사 · `impeccable` 주 제작 · `hallmark` AI 티 점검 · `web-design-guidelines` 규칙 검사 · `frontend-design` 빠른 시안 · 화면 계약(`contract.json`)으로 화면설계서 번호와 시안 요소(`data-sb`)를 대조하는 추적 점검 · 시안 보드 · `scripts/design_track.py` · `rules/design-track.md` · `guides/design-draft.md` · `templates/design/` 신규 · 스킬은 사본 없이 외부 연동(원본 리포 환경은 매일 자동 갱신)</sub> | <sub>2026.12.03</sub> | <sub>김단영</sub> |
| <sub>**이름 변경(2차)** — 착수에 한정되지 않고 착수부터 종료까지 한 흐름으로 진행한다는 뜻을 담아 에이전트 · 리포 · 작업 폴더 이름을 `PJT-Kickoff` → `PJT-SI-Lifecycle`로 변경(같은 날 `PJT-Lifecycle`로 바꾼 뒤 사용자 지시 「이름은 PJT-SI-Lifecycle로 적용할께」로 확정) · 문서 · 생성 도구 표기 · 원격 주소 반영 · 스킬 식별자(`feature-spec`)와 설치 경로는 유지</sub> | <sub>2026.12.03</sub> | <sub>김단영</sub> |
| <sub>**이름 변경** — 에이전트 · 리포 · 작업 폴더 이름을 `PJT-Planning-Kickoff-Agent` → `PJT-Kickoff`로 변경 · 문서 · 생성 도구 표기 · 원격 주소 반영 · 스킬 식별자(`feature-spec`)와 설치 경로는 유지</sub> | <sub>2026.12.01</sub> | <sub>김단영</sub> |
| <sub>**화면설계서 하위 번호 · 화면 플로우(선택 사항)** — 사용자 지시 반영: 하위 번호 = 부모 번호-순번(`4-1` · `4-2` · 팝업 · 상태 조각 포함 · `P1` · `S1` 폐지) · 화면설계서 시트 사이 연결선과 화면 플로우맵(`flowmap.html`) 추가 — 5단계에서 적용 여부 질문 후 확인 때만 생성(`--screen-flow`) · 2단계 플로우차트와 단계 · 이름 · 산출물 구분 · 연결선 = 그레이톤 · 굵기 6 · 점검 규칙 보강(번호 형식 · 순번 · 영역 안팎 · 1:1) · 견본 9장 재작성</sub> | <sub>2026.12.01</sub> | <sub>김단영</sub> |
| <sub>**화면설계서 FRD 시트 · 플로우차트 템플릿 스타일 · Figma 생성** — 사용자 지정 양식 2종 반영: 화면설계서 = Figma 「[기획][ETRIBE] 화면설계 가이드」 시트(`guides/frd-writing.md` · `build_frd.py` · 와이어 키트) · 플로우차트 = Flowchart Template 스타일(`guides/flowchart-rules.md` §3 · `flow_to_figma.py`) · 받은 Figma 디자인 파일 · 페이지에 전송 · 조립으로 즉시 생성(`frd_to_figma.py` · `figma_build.js`) · 테스트커머스 화면설계서 9장 견본 · 단계별 검증 순서 3 · 6 완료 · 종전 2560 시트는 선택지로 유지</sub> | <sub>2026.12.01</sub> | <sub>김단영</sub> |
| <sub>**단계 연결 스크립트 · 2~4단계 양식과 견본** — `ia_to_prd.py`(IA · 채번 결과 → PRD IA 장 · 본문 화면 목록 · 화면 목록) · `sb_to_prd.py`(화면설계서 Description → PRD 화면 상세 초안) · 2단계 플로우차트 문서 양식(`templates/flow/`)과 견본 · 화면 연결 표 · 3단계 IA 입력 양식(`templates/ia/`)과 견본 · 4단계 설정 · 화면 목록 견본</sub> | <sub>2026.11.30</sub> | <sub>김단영</sub> |
| <sub>**5단계 본선 + QA 트랙 구성** — `requirements-generator` · `qa-master` · `test-runner` 사본 포함 · 1단계 = 요구사항 추출 · 정의(요구사항 정의서) → PRD 생성(`req_to_prd.py`로 요구사항 장 이관) · 5단계 끝 검수(QA 검토) · QA 트랙 6단계 테스트케이스 설계 · 7단계 테스트 실행(결과는 6단계 TC 엑셀에 기입) · 단계 단독 작업 규칙(`rules/stage-single.md`) · 검수 · QA 트랙 규칙(`rules/qa-track.md`)</sub> | <sub>2026.11.30</sub> | <sub>김단영</sub> |
| <sub>**2단계 Flow에 방어설계 점검 연결** — `flowchart-defense` 스킬을 사본으로 포함(`.claude/skills/flowchart-defense/`) · Mermaid 초안 뒤 패턴 1~8 순회 점검 · 보강은 `[추가]` · 추정은 `[추정]` 표기와 패턴 근거 · 플로우별 방어설계 점검 표 · 확인 항목은 PRD 미결 · 가정으로 이관 · 고객 제공 플로우차트는 같은 스킬로 검토 · 보강 · 3단계 `ia-builder`와 함께 단계 연동 스킬 2종 구성</sub> | <sub>2026.11.30</sub> | <sub>김단영</sub> |
| <sub>**독립 리포 분리** — `Dykim-Agents-Skills`의 `agent/feature-spec-sb`에서 `PJT-Planning-Kickoff-Agent`(비공개)로 이전 · `ia-builder` · `screen-spec-id` 사본 포함(`LINKED.md` · `sync-linked`) · 클론 뒤 동기화 단계 삭제 · `output/` 추적 제외 · 구판은 원본 리포 `agent/old/feature-spec-sb` 보관</sub> | <sub>2026.11.30</sub> | <sub>김단영</sub> |
| <sub>**착수 1단계 PRD = 추적형 PRD (디벨롭 2차)** — 사용자가 지정한 PRD 페이지를 샘플이자 기본 규격으로 채택 · 원고 md 세트 → `build_prd.py` → 단일 HTML(요구사항 · 정책 · 화면 · 기능 행 · 데이터 연결, 영향 범위 판, 목록 · 점검 장) · 연결 점검(`--check`) · 원고 양식 `templates/prd-trace/` · 작성 규칙 `guides/prd-trace-guide.md` · 가상 서비스 견본 `samples/pipeline/01_prd/` · 2~5단계 승인 때 PRD 재빌드 · 2단계 Flow 기본 매체 = Mermaid + Figma</sub> | <sub>2026.11.30</sub> | <sub>김단영</sub> |
| <sub>**5단계 파이프라인 재편 (디벨롭 1차 · 뼈대)** — 프로젝트 착수 순서를 PRD 추출 → Flow 추출 → IA 생성 → 화면명세서 생성(`screen-spec-id` 연결) → 화면설계서 작성으로 변경 · 모든 단계에 산출물 형태 사전 질문(기본 규격 + 샘플 제시 · 양식 파일 수용) 추가 · 화면설계서 기본 형태 = HTML 파일 + Figma 파일(Figma MCP) · 산출물 계약 `rules/output-contract.md`(ID · 폴더 · 파일명 · 진행 기록) · `scripts/init_project.py` · `templates/pipeline/progress.md` 신설 · 차용 출처 `THIRD-PARTY-NOTICES.md`</sub> | <sub>2026.11.30</sub> | <sub>김단영</sub> |
| <sub>README 전면 개편 — 목적 · 넣는 것 · 산출물 형태 · 요청 예시 · 진행 단계 순으로 재구성, 릴리즈노트 맨 아래로 이동</sub> | <sub>2026.11.13</sub> | <sub>김단영</sub> |
| <sub>**(0) 프로젝트 착수 모드 신설** — 서비스명(프로젝트명)·디바이스(PC/모바일 웹) 확인 → 서비스 정의서(경량 PRD) → IA 생성(`ia-builder` 스킬 호출) → 화면별 플로우차트 → SB 추출까지 잇는 신규 파이프라인. `rules/project-kickoff.md` 신설, `sync-skills`에 이 폴더 추가(ia-builder 자동 로드). IA↔SB 연결 지점 실행 검증 완료</sub> | <sub>2026.08.03</sub> | <sub>김단영</sub> |
| <sub>**토큰 프리 전환** — 작성 규칙 정본을 `guides/` 4종(features-list·prd-structure·flowchart-rules·sb-writing)으로 수록. `fetch_guide.py`가 «토큰 있으면 서버 최신본, 없으면 로컬 정본»으로 자동 폴백(`--offline` 옵션). 이미 리포에 구현된 시트 CSS·KRDS 컴포넌트·챗봇 카탈로그는 중복 수록하지 않음. CLAUDE.md·README에 단계별 사용법 명시. 검증: 설정 파일 제거 상태에서 SB 8장 192개 검사 + 어드민 9장 전부 통과</sub> | <sub>2026.08.03</sub> | <sub>김단영</sub> |
| <sub>하네스 실동작 테스트 후 수정 — ① PC 캔버스 세로 Flexible 명시(`height:auto` + `--canvas-min-height`, 인라인 높이 고정 시 경고) ② 챗봇·어드민 워크북 경로 하드코딩 제거(원제작자 macOS 경로·고객 파일명 삭제, 미지정 시 설정 방법 안내) ③ `build_chatbot_sb.py`의 스킬 경로를 스크립트 위치 기준으로 변경</sub> | <sub>2026.08.03</sub> | <sub>김단영</sub> |
| <sub>`templates/Commom-sb-styleguide.md` 신규 — KRDS v1.0.0 Figma 공통 컴포넌트 12종 + 디자인 스타일 토큰을 **모노톤(블랙·무채색)** 화면설계 구성요소 가이드로 변환. 토큰(램프/타이포/간격/라운드)·컴포넌트별 Variant·치수·모노톤 색상 매트릭스·SB 표기 규칙·KRDS 원본 컬러 대조표 수록</sub> | <sub>2026.08.03</sub> | <sub>김단영</sub> |
| <sub>폴더 정리 — `references/`를 `rules/`로 옮겨 `reference/`와의 이름 중복 해소. reference=기존 산출물 레퍼런스 · samples=화면설계 HTML · templates=출력 에셋(로고 원본 이동)으로 역할 분리</sub> | <sub>2026.08.03</sub> | <sub>김단영</sub> |
| <sub>최초 등록 — 범용 PC/MO B2C 화면설계를 기본으로 재구성(챗봇·어드민 규칙 분리) + 회귀 3건 수정</sub> | <sub>2026.08.03</sub> | <sub>김단영</sub> |
