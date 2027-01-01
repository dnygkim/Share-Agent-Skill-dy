# PJT-SI-Lifecycle 사용 가이드

> 작업 단계 · 구성 · 사용 방법을 한 문서로 정리한 안내서 (2026-12-31 기준 · A ~ H 단계 구성)
> 규칙의 정본은 `rules/` 문서 · 이 문서는 처음 쓰는 사람을 위한 길잡이 · 설치 = [`ONBOARDING.md`](ONBOARDING.md) · 업데이트 = [`UPDATE-GUIDE.md`](UPDATE-GUIDE.md)

## 1. 한눈에 보기

요구사항 정의부터 검수까지 한 흐름으로 잇고, 커뮤니케이션 문서는 수시로 만드는 구성

```mermaid
flowchart LR
  P([준비]) --> A[A 요구사항 정의]
  A --> B[B PRD<br>서비스 기능 · 정책정의]
  B --> C[C Service Flow]
  C --> D[D IA · 화면코드 · 화면설계]
  D --> E[E 디자인]
  E --> F[F 퍼블리싱]
  F --> G[G 검수]
  H[H 커뮤니케이션<br>수시] -.-> A
  H -.-> D
  H -.-> G
```

| 단계 | 하위 단계 | 쓰는 스킬 · 도구 | 산출물 | 저장 폴더 |
|---|---|---|---|---|
| **A 요구사항 정의** | — | `requirements-generator` | 요구사항 정의서 | `A. 요구사항정의/` |
| **B PRD** | — | `req_to_prd.py` · `build_prd.py` | PRD(HTML) · 화면 대응 방식(반응형 / 적응형) 명시 | `B. PRD/` |
| **C Service Flow** | — | `flowchart-defense` · `flow_to_figma.py` | 플로우차트 | `C. Service Flow/` |
| **D IA & 화면코드 & 화면설계** | D-1 IA · D-2 화면코드 · D-3 화면설계 | `ia-builder` · `screen-spec-id` · `build_frd.py` | IA · 화면명세서 · 화면설계서 | `D-1. IA/` · `D-2. 화면코드/` · `D-3. 화면설계/` |
| **E 디자인** | E-1 디자인 방향 수립 · E-2 시안 제작 · E-3 상세 디자인 제작(전체 페이지) | `ui-ux-pro-max` · `impeccable` · `taste-skill` · `hallmark` · `web-design-guidelines` · Astryx(작업 화면) · `design_track.py` | 디자인 시안 프롬프트 · 시안 · 시안 검사 리포트 | `E. 디자인/` |
| **F 퍼블리싱** | F-1 마크업 환경 확인 · F-2 퍼블리싱 제작 · F-3 코딩리스트 | `publish_track.py` | 퍼블리싱 화면(정적 HTML · SCSS · JavaScript 또는 React) · 코딩리스트 | `F. 퍼블리싱/` |
| **G 검수** | G-1 PRD · 화면설계 · Service Flow 검수 · G-2 테스트케이스 생성 · G-3 테스트 실행 및 결과 기입 · G-4 SEO · GEO 점검 | `qa-master` · `tc_from_json.py` · `test-runner` · `seo_geo.py` | QA검토리포트 · 테스트케이스 · 테스트 실행 결과 · SEO · GEO 점검 리포트 | `G-1. 검수/` · `G-2. 테스트케이스/` · `G-3. 테스트결과/` · `G-4. SEO-GEO점검/` |
| **H 커뮤니케이션** | H-1 산출물 관리계획서 · H-2 회의록 · H-3 정기보고 · H-4 WBS · H-5 통합관리대장 | 양식 · `meeting-minutes` · `weekly-report` · `wbs-generator` · `pm_ledger.py` · `wbs_detail.py` | 산출물 관리 계획서 · 회의록 · 주간보고서 · WBS · 통합관리대장 | `H-1. 산출물관리/` · `H-2. 회의록/` · `H-3. 정기보고/` · `H-4. WBS/` · `H-5. 통합관리대장/` |

- 모든 단계 = GATE: 앞 단계를 사용자가 확정해야 다음 단계 진행
- 어느 단계든 그 단계만 따로 요청 가능
- SEO · GEO 적용 대상 여부(대상 / 대상 제외 / 미정) = B PRD · D 설계 · E 디자인 · F 퍼블리싱 진입 때 먼저 확인 · 대상이면 PRD에 명시하고 단계마다 반영(2.4)
- 견본: `samples/pipeline/`(가상 서비스 테스트커머스 · 단계별 산출물)

## 2. 사용 방법

### 2.1 준비

- 설치 절차(공유 리포 받기 → 반영 → 패키지 · 환경 점검 → 첫 요청) = `ONBOARDING.md` · 계정 · 접속 설정 불필요

| 필요한 것 | 용도 |
|---|---|
| Claude Code에서 이 하네스 폴더 열기 | 스킬(`.claude/skills/`)과 규칙 자동 로드 |
| Python 3.9 이상 · `openpyxl` · `python-pptx` · `python-docx` · `holidays` | 엑셀 · PPT · 워드(Service Flow 검토 리포트) 산출물, 생성 스크립트 — 한 번에 `python -m pip install -r requirements.txt` · 환경 점검 `python scripts/doctor.py`(실패 0건이면 준비 완료) |
| Node.js | F 퍼블리싱의 SCSS 컴파일(`npm install --save-dev sass`) · G-3 테스트 실행 |
| Chrome | 화면 캡처(발송용 이미지) |
| 디자인 스킬 6종 | E 디자인 — 설치 여부 확인 `python scripts/design_track.py skills` · 최신 판 확인 · 갱신은 하루 1회 자동(현황 `python scripts/skills_update.py status`) · 설득 화면 제작 스킬 `taste-skill`은 Node.js 22 이상 · Chrome 필요 · 키트 복사 `python scripts/design_track.py kit --ws "{작업 폴더}"` |
| Astryx | E 디자인의 작업 화면(틀 · 부품) — 스킬이 아닌 npm 패키지 · 디자인 작업 폴더에 판 고정 설치 `python scripts/design_track.py astryx setup --ws "{작업 폴더}"` · Node.js 22.13 이상 · 작업 폴더마다 약 200 MB · 사용 가능 여부는 `python scripts/design_track.py skills` |
| SEO · GEO 스킬 7종(선택) | G-4 SEO · GEO 점검 보조 — 없어도 `seo_geo.py`만으로 진행 · 준비 점검 `python scripts/seo_geo.py skills` · 설치는 사용자 확인 뒤 스킬 폴더 단위(`python scripts/skills_update.py install --only {스킬 이름}`) · 저장소의 플러그인 통째 설치 금지 |
| Figma 연결(선택) | 플로우차트 · 화면설계서 · 시안을 Figma로 옮길 때 |
| `si-lifecycle` mod(선택) | 저장 직후 규칙 점검(경고만) · 입력창 위 단계 표시 줄 — 설치 방법 4.4 |
| A2UI 입력 폼(선택) | 단계 질문을 웹 화면의 입력 폼으로 받는 연동을 만들 때만 — Claude Code 대화 진행에는 불필요 · 리포에 포함 · 별도 설치 불필요 · 설명 4.5 |

- 명령 표기 = `python` · bash 기준(macOS 터미널 · Windows Git Bash) — macOS · Linux에서 `python` 낱말이 없으면 `python3` · Windows에서 스토어 안내로 넘어가면 `py -3` · PowerShell에서는 `export 이름="값"` → `$env:이름 = "값"` · macOS는 가상 환경 권장(`python3 -m venv .venv` → `source .venv/bin/activate`) · macOS 실제 실행은 미확인(2026-12-03 · `scripts/doctor.py`로 확인)

### 2.2 말로 요청하기

단계 이름을 외울 필요 없이 하려는 일을 말하면 되는 방식. 하네스가 단계와 쓰는 스킬을 먼저 제시한 뒤 진행

```mermaid
flowchart TD
  R[자연어 요청<br>예: 화면코드 생성 · 디자인 시안 추출해줘] --> I[해석 제시<br>단계 · 스킬 · 필요한 입력]
  I --> Q{앞 단계 산출물<br>보유 여부}
  Q -- 보유 --> S[산출물 형태 확인<br>기존 규격 문서 / HTML / 내 양식 · 제작 사이즈]
  Q -- 미보유 --> O[받은 자료로 그 단계만<br>또는 앞 단계부터 제안]
  O --> S
  S --> X[단계 실행]
  X --> GATE{GATE<br>사용자 확정}
  GATE -- 확정 --> N[결과 · 저장 위치 · 다음 단계 제안]
  GATE -- 수정 요청 --> X
```

| 이렇게 말하면 | 진행하는 단계 |
|---|---|
| 「처음부터 진행해줘」 「새 서비스 기획 착수」 | 준비 → (산출물 규정 안내) → A부터 순서대로 |
| 「요구사항 정리해줘」 「이 RFP에서 요구사항 뽑아줘」 | A 요구사항 정의 |
| 「PRD 만들어줘」 「기능 · 정책 정리」 | B PRD |
| 「플로우 그려줘」 「서비스 흐름 검토」 | C Service Flow |
| 「IA 뽑아줘」 「메뉴 구조」 | D-1 IA |
| 「화면코드 생성」 「화면ID 채번」 | D-2 화면코드 |
| 「화면설계서 만들어줘」 「스토리보드」 | D-3 화면설계 |
| 「디자인 방향 잡아줘」 | E-1 디자인 방향 수립 |
| 「디자인 시안 추출해줘」 「메인 시안」 | E-2 시안 제작 |
| 「전체 화면 디자인」 「상세 디자인」 | E-3 상세 디자인 제작 |
| 「퍼블리싱 해줘」 「코딩리스트」 | F 퍼블리싱 |
| 「검수해줘」 「빠진 것 확인」 | G-1 검수 |
| 「테스트케이스 만들어줘」 | G-2 테스트케이스 생성 |
| 「테스트 돌려줘」 | G-3 테스트 실행 및 결과 기입 |
| 「SEO 점검해줘」 「검색 최적화 확인」 「AI 검색 노출 점검」 | G-4 SEO · GEO 점검 |
| 「SEO 고려해서 설계해줘」 「PRD에 SEO 넣어줘」 「화면별 메타 정의해줘」 | 그 단계(B · D-3 · E · F)의 SEO · GEO 반영 |
| 「산출물 규정 정해줘」 「파일명 · 버전 어떻게 해」 | H-1 산출물 관리계획서 |
| 「회의록 써줘」 | H-2 회의록 |
| 「주간보고 만들어줘」 | H-3 정기보고 |
| 「WBS 만들어줘」 「작업 일정표 짜줘」 | H-4 WBS |
| 「WBS 상세 버전 만들어줘」 「화면별 진척표 만들어줘」 | H-4 WBS 상세판 |
| 「통합관리대장 만들어줘」 「이슈 등록해줘」 「인력 현황 정리해줘」 | H-5 통합관리대장 |

해석 기준 전체 = `rules/routing.md`

### 2.3 모든 단계의 산출물 형태 확인

단계를 시작할 때마다 세 가지 확인 — 답이 없으면 기존 규격 문서 + 기본 사이즈로 진행

| 확인 항목 | 선택지 |
|---|---|
| 문서 형태 | 기존 규격 문서(엑셀 · md · PPT · FRD 시트 등 미리 정의된 규격) / HTML / 내 양식(양식 파일) |
| 제작 사이즈 | 문서형(롱스크롤 + A4 인쇄) · 슬라이드형 1280 × 720 · FRD 시트 3840 × 2173 · 시안 PC 1440 / 모바일 390 · PPT 16:9 |
| 단계별 선택 | Figma 생성 여부 · 화면 플로우 적용 여부 · 발송용 이미지 · 마크업 환경 등 |

- 프로젝트 시작 때 H-1 산출물 관리계획서로 규정을 정해 두면 그 값이 단계별 기본값
- HTML로 만들 때는 스타일을 먼저 확인 — 기본 스타일 = PRD · 코딩리스트와 같은 흑백 문서 스타일(골격 `templates/html/문서형.html` · 도구 `scripts/build_doc.py`), 색 · 양식 지정 가능
- 화면설계 · 디자인 · 퍼블리싱의 제작 사이즈는 PRD의 화면 대응 방식(반응형 / 적응형) 기준
- 기준 표 = `rules/output-contract.md` §3

### 2.4 SEO · GEO 적용 확인 — 단계 시작 전

검색 결과 · AI 답변을 거쳐 들어오는 공개 화면이 있는 서비스인지 먼저 확인한 뒤 단계 시작 · 값 = 대상 / 대상 제외(사유) / 미정

| 확인 시점 | 값이 미정일 때 | 대상일 때 그 단계에서 반영하는 것 | 확인 수단 |
|---|---|---|---|
| 준비 | 「나중에」 가능(미정으로 기록) | 진행 기록 · PRD 원고에 값 기입 | `init_project.py --seo` |
| B PRD | 먼저 질문 · 「나중에」면 PRD에 「미정(Q-번호)」 | 본문 머리 줄 · 성공 기준 · 프로젝트 스펙 9절(색인 범위 · 대표 질의 · 제목과 설명 규칙 · 구조화 데이터 범위 · 표기 정본 · AI 크롤러 정책 · 측정 지표) · 정책 `POL-SEO` | `build_prd.py --check`(SEO · GEO 주의 0건) |
| D 설계 | 답 전 시작 보류 | D-1 IA 비고의 색인 대상 / 제외 표기 · D-3 화면별 「검색 · AI 노출」 정의(색인 · 대표 질의 · 제목 · 설명 · 큰 제목 · 답 문장 자리 · 구조화 데이터) | `seo_geo.py plan`(실패 0) |
| E 디자인 | 답 전 시작 보류 | 큰 제목 하나와 제목 위계 · 첫 화면에 글자로 놓이는 답 문장 · 이미지에 넣지 않는 글자 | `seo_geo.py check --stage design`(실패 = 지적 「상」) |
| F 퍼블리싱 | 답 전 시작 보류 | 머리 정보(제목 · 설명 · 대표 주소 · 공유 메타) · 구조화 데이터 — 화면설계서 정의 그대로 | `seo_geo.py check --frd`(자체 점검) |
| 개발 | (추후 반영 — 단계 추가 때 첫 절차) | 대표 주소 · robots.txt · sitemap.xml · 응답 코드 · 실제 값 연결 — G-4 리포트의 개발 · 운영 인계 표 | — |
| G-4 점검 | 먼저 질문 | 12항목 측정 + 사람 확인 → 리포트 | `seo_geo.py check` · `report` |

- 한 번 정한 값은 재질문 생략 — 단계 진입 때 값과 그 단계의 반영 항목을 한 줄로 안내
- 「기본으로」 · 「알아서」는 이 값의 답으로 미인정 · 일괄 진행 지시면 가정 값(로그인 없이 볼 수 있는 화면이 있으면 대상 · 사내 시스템과 관리자 전용이면 대상 제외)으로 진행한 뒤 확인 요청
- 대상 제외 = 단계별 반영과 G-4 생략 · PRD에는 사유만 기재
- 정본 = `rules/seo-geo.md` §3

## 3. 단계별 흐름

### 3.1 설계 단계 (A ~ D)

```mermaid
flowchart LR
  subgraph A [A 요구사항 정의]
    A1[자료 읽기] --> A2[요구사항 도출 · ID] --> A3[요구사항 정의서]
  end
  subgraph B [B PRD]
    B1[요구사항 이관] --> B2[본문 · 정책 · 데이터 모델<br>화면 대응 방식 · SEO · GEO 적용 명시] --> B3[PRD HTML]
  end
  subgraph C [C Service Flow]
    C1[Mermaid 플로우] --> C2[방어설계 점검] --> C3[플로우차트 · 화면 후보]
  end
  subgraph D [D IA · 화면코드 · 화면설계]
    D1[D-1 IA<br>색인 대상 · 제외 표기] --> D2[D-2 화면코드<br>화면ID 채번] --> D3[D-3 화면설계<br>FRD 시트 · 검색 · AI 노출 정의]
  end
  A3 --> B1
  B3 --> C1
  C3 --> D1
  D1 -. PRD IA 장 반영 .-> B3
  D2 -. 화면 ID 반영 .-> B3
  D3 -. 화면 상세 반영 .-> B3
```

- PRD는 계속 갱신되는 문서 — D-1 · D-2 · D-3이 끝날 때마다 연결 스크립트로 다시 반영
- 확인 질문은 「확인할 내용 · 제안 · 답 전 처리 · 답 기한」 표로 제시 — 답은 「제안대로」 또는 「제안대로, Q-003만 …」 · 번호는 단계가 바뀌어도 이어서 사용
- D-3에서 화면마다 예외 점검 10항목 확인(`guides/exception-check.md`) — 해당 항목만 적고 답을 모르는 항목은 확인 질문으로 등록
- 확정 뒤 정책 · 문구 · 이름이 바뀌면 옛 표현이 남은 줄을 찾아 함께 수정
- D-3이 끝나면 요약 보고 뒤 이어서 할 것 확인: E 디자인 / G-1 검수 먼저 / 여기서 중단
- SEO · GEO 적용 대상이면: PRD 명시(본문 머리 줄 · 성공 기준 · 프로젝트 스펙 9절 · 정책 `POL-SEO`) → D-1 IA 비고의 색인 표기 → D-3 화면별 「검색 · AI 노출」 정의 → 설계 점검 `seo_geo.py plan` · 값이 미정이면 D 진입 때 먼저 질문(2.4)

### 3.2 디자인 → 퍼블리싱 (E ~ F)

```mermaid
flowchart LR
  K[화면 계약<br>화면코드 · 화면설계의 요소 번호] --> E1
  subgraph E [E 디자인]
    E1[E-1 디자인 방향 수립<br>레퍼런스 문의 → 후보 → 선택] --> E2[E-2 시안 제작<br>대표 화면 · 시안 검사]
    E2 --> E3[E-3 상세 디자인 제작<br>전체 화면 · 누락 0]
  end
  subgraph F [F 퍼블리싱]
    F1[F-1 마크업 환경 확인<br>퍼블리싱 방식 확정 · 정적 또는 React] --> F2[F-2 퍼블리싱 제작<br>화면ID.html]
    F2 --> F3[F-3 코딩리스트<br>화면코드 = 디자인 = 퍼블리싱]
  end
  E3 --> F1
  PRD[PRD의 화면 대응 방식 · SEO · GEO 적용] -.-> E1
  PRD -.-> F1
```

- E-3의 기준 = 화면코드: 화면설계가 있으면 요소 번호까지 추적, 없으면 화면코드 목록 + 확정한 시안으로 전체 화면 생성
- 시안 검사(추적 · 디자인 비평 · 기술 감사 · AI 티 · 규칙 검사) = E-2 · E-3 안의 절차 · 렌즈보다 먼저 첫눈 판정(실제 서비스 화면으로 보이는가 · 레퍼런스와 나란히 대조)
- E에 들어갈 때 형태와 함께 레퍼런스 문의: 레퍼런스 1~3개(주소 · 이미지) · 실제 자료 · 피할 것 → 캡처(`design_track.py ref add`) · 실측표 → 방향 후보 · 대표 화면 · 첫눈 판정의 기준. 없으면 후보 3곳 제안 뒤 선택
- 코딩리스트 = 화면마다 화면ID · 상태 · 디자인 화면 링크 · 퍼블리싱 화면 링크, 링크는 새 탭에서 열리는 방식
- 디자인 · 퍼블리싱에서 더하거나 뺀 것, 검사에서 찾은 빈 곳은 화면설계서 · PRD에 다시 반영
- E · F 진입 때 SEO · GEO 적용 먼저 확인(미정이면 답 전 시작 보류) · 대상이면 E = 큰 제목 하나 · 글자로 놓이는 답 문장 · 구조 점검(`seo_geo.py check --stage design` · 실패 = 지적 「상」) / F = 화면설계서의 「검색 · AI 노출」 정의대로 머리 정보 · 구조화 데이터 · 자체 점검(`seo_geo.py check --frd`)

### 3.3 검수 (G)

```mermaid
flowchart LR
  IN[PRD · 플로우차트 · 화면설계서] --> G1[G-1 검수<br>누락 · 모순 · 모호 검토]
  G1 --> R[QA검토리포트<br>상 · 중 · 하]
  R -. 지적 반영 .-> IN
  IN --> G2[G-2 테스트케이스 생성]
  G2 --> G3[G-3 테스트 실행<br>퍼블리싱 · 개발 결과물]
  G3 --> OUT[TC 엑셀 사본에 결과 기입 · 증적]
  PUB[퍼블리싱 화면] --> G4[G-4 SEO · GEO 점검<br>12항목 측정 + 사람 확인]
  G4 --> R4[SEO · GEO 점검 리포트<br>지적 · 개발 · 운영 인계]
  R4 -. 지적 반영 .-> PUB
  SD[화면설계서의<br>검색 · AI 노출 정의] -. 대조 .-> G4
```

- G-4: SEO · GEO 적용이 「대상」일 때 진행(미정이면 먼저 질문 · 대상 제외면 생략) · 퍼블리싱 화면을 `seo_geo.py`로 측정(자동 점검 · `--frd`로 화면설계서 정의와 대조) → 사람 확인 항목 판단 → 지적은 해당 단계로 반영 · 퍼블리싱에서 정할 수 없는 것은 개발 · 운영 인계 항목으로 기록
- G-4 재점검: 판을 올리고 앞 판의 개정 이력 승계(`seo_geo.py report --version v0.2 --prev {앞 판 원고}`)
- G-4의 12항목: 크롤링 · 색인 / 속도 · 모바일 / 내부 링크 / FAQ · 구조화 데이터 / 구매 의도 / 답 먼저 구조 / 브랜드 정보 일관성 / 콘텐츠 갱신 / 링크 · 언급 / 리뷰 / AI 답변 노출 / 측정

### 3.4 커뮤니케이션 (H · 수시)

```mermaid
flowchart LR
  S([프로젝트 시작]) --> H1[H-1 산출물 관리계획서<br>파일명 · 버전 · 단계코드 · 문서 형태]
  H1 -. 단계별 기본값 .-> ALL[A ~ G 단계]
  M[회의 녹취 · 메모] --> H2[H-2 회의록]
  H2 -. 결정 · 변경 되돌리기 .-> ALL
  PG[진행 기록] --> H3[H-3 정기보고<br>주간 W1 · 월말 W2]
  ALL --> PG
```

- H-1: 프로젝트를 시작할 때 하네스가 먼저 안내 — 건너뛰면 기본 규정으로 진행
- H-2: 회의에서 나온 결정 · 요구사항 변경을 해당 단계 산출물로 되돌리는 표 제안
- H-3: 진행 기록에서 실적 · 계획 초안을 뽑아 제안, 진척률 수치는 사용자 입력
- H-4: 기간 · 작업 목록 확인 → 일정 · 담당 확인 뒤 구글 스프레드시트용 엑셀 + HTML 생성 · 진척 갱신은 말단 작업의 진척률 · 상태만 수정
- H-4 상세판: D-2 화면 목록 확인 → 공정 · 일정 · 담당 확인 뒤 구글 스프레드시트용 엑셀 생성(화면코드 한 줄마다 기획 · 디자인 · 퍼블리싱 · 개발) · 진척 갱신은 작업 상태 목록 선택 · 담당자별 확인은 6행 필터
- H-5: 이슈 관리 대장 · WBS · 인력 현황을 한 파일로 관리 · 구글 스프레드시트에서 상시 갱신 · 공유용 HTML은 기준일 스냅샷 · 구글 드라이브에 올릴 위치는 요청 때 확인

## 4. 구성

### 4.1 리포 구조

```
PJT-SI-Lifecycle/
├── GUIDE.md                 이 문서
├── README.md                소개 · 단계 표 · 산출물 · 릴리즈노트
├── SKILL.md · CLAUDE.md     하네스 진입점 · 작업 규칙
├── ONBOARDING.md · UPDATE-GUIDE.md   설치 · 업데이트 안내
├── HISTORY.md · LINKED.md   결정 배경 · 사본 출처와 갱신 방법
├── rules/                   단계 규칙 (정본)
│   ├── routing.md           자연어 요청 해석
│   ├── project-kickoff.md   전체 흐름 · A ~ D 절차 · G-1 검수
│   ├── output-contract.md   산출물 형태 확인 · ID · 폴더 · 진행 기록
│   ├── design-track.md      E 디자인
│   ├── publishing.md        F 퍼블리싱
│   ├── qa-track.md          G 검수 (G-2 · G-3)
│   ├── seo-geo.md           G-4 SEO · GEO 점검
│   ├── communication.md     H 커뮤니케이션
│   ├── admin-sb.md          어드민 · 챗봇 분기 (해당 요청일 때만)
│   └── stage-single.md      단계 단독 요청
├── guides/                  작성 규칙 정본 (PRD · 화면설계서 · 플로우차트 · 디자인 시안 · fetch_guide.py가 읽는 대상)
├── templates/               양식 (PRD 원고 · FRD 시트 · 디자인 · 퍼블리싱 · 커뮤니케이션 · 진행 기록 · 프로젝트 폴더 구조 · 이슈 보드 · 문서형 HTML)
│   └── a2ui/                A2UI 입력 폼 — 웹 화면 연동용 질문 유형 10종 · 단계별 폼 14종 (4.5)
├── scripts/                 생성 · 점검 도구
├── samples/pipeline/        단계별 견본 (A_requirements ~ H_communication)
├── mods/si-lifecycle/       Claude Code mod (저장 직후 규칙 점검 · 단계 표시 줄) · 설치 목록 .claude-plugin/marketplace.json
├── .claude/skills/          포함한 스킬 사본 7종
├── screen-spec-id/ · test-runner/   포함한 하네스 사본 2종
└── output/                  프로젝트 산출물 (리포 반영 제외)
```

### 4.2 프로젝트 산출물 폴더

```
output/{slug}/
├── progress.md              진행 기록 — 형태 · 단계 현황 · 결정 · 다음 할 일
├── A. 요구사항정의/
├── B. PRD/
├── C. Service Flow/
├── D-1. IA/ · D-2. 화면코드/ · D-3. 화면설계/
├── E. 디자인/
├── F. 퍼블리싱/
├── G-1. 검수/ · G-2. 테스트케이스/ · G-3. 테스트결과/ · G-4. SEO-GEO점검/
├── H-1. 산출물관리/ · H-2. 회의록/ · H-3. 정기보고/ · H-4. WBS/ · H-5. 통합관리대장/
└── _workspace/              작업 중간물
```

- 파일명: `프로젝트코드-단계코드-문서명-버전-작성일자` — 예: `TCM-DG-화면설계서-v0.1-20261201`
- 단계코드: `PM` 사업관리 · `AN` 분석 · `DG` 설계 · `IM` 구현 · `TE` 테스트 · `DE` 오픈·이관 · `ET` 기타

### 4.3 주요 도구

| 도구 | 하는 일 |
|---|---|
| `scripts/init_project.py` | 작업 폴더(A ~ H 단계 폴더)와 진행 기록 생성 · SEO · GEO 적용 값 기입(`--seo`) |
| `scripts/project_folders.py` | 프로젝트 폴더 구조 생성(준비 Step 0.5) — 구조 보기 `list` · `show` · 로컬 PC `create` · Git 저장소(GitLab) `git`(커밋까지 · 올리기는 확인 뒤 `--push`) |
| `scripts/issue_board.py` | GitLab 이슈 보드 단계 생성(준비 Step 0.5 · 위치가 GitLab일 때) — 단계 보기 `show` · 고쳐 쓸 사본 `init` · GitLab 맞추기 `gitlab`(미리보기 · 적용은 확인 뒤 `--apply`) · 점검 `selftest` |
| `scripts/build_prd.py` | PRD 원고(md) → 단일 HTML · 연결 점검 · 화면 대응 방식과 SEO · GEO 적용 기재 점검 · 화면별 예외 점검의 빈 곳 · 정책과 수치가 다른 곳 · 옛 표현 찾기(`--find "옛말=새말"`) |
| `scripts/req_to_prd.py` · `ia_to_prd.py` · `sb_to_prd.py` | 요구사항 · IA · 화면설계서를 PRD 원고에 반영 |
| `scripts/build_frd.py` · `frd_to_figma.py` | 화면설계서(FRD 시트) HTML · Figma |
| `scripts/flow_to_figma.py` | 플로우차트 Figma |
| `scripts/design_track.py` | 디자인 스킬 점검 · taste-skill 키트 복사 · 판 맞추기(`kit`) · Astryx 설치 · 명령 실행 · 시안 파일로 내보내기 · 현황(`astryx setup` · `run` · `export` · `status`) · 화면 계약 · 추적 점검 · 화면 깨짐 측정(`measure`) · 시안 보드 내보내기(발송용 이미지 `--shots` · 사진이 든 화면은 `--shot-format jpg`) · 레퍼런스 캡처 · 등록 취소 · 대조(`ref add` · `ref remove` · `ref sheet`) |
| `scripts/chrome_cdp.py` | 레퍼런스 주소 캡처 — 쿠키 안내 · 팝업처럼 화면을 가리는 층을 숨긴 첫 화면 · 긴 화면(`ref add --url`이 호출 · 모바일 폭 `--view mobile`) · 모듈 스크립트 화면(taste-skill 키트)의 발송용 이미지 캡처(`export --shots`가 호출) |
| `scripts/skills_update.py` | 외부 연동 스킬(디자인 6종 · 설치한 SEO · GEO 스킬)의 최신 판 확인 · 갱신 — 하루 1회 자동(세션 시작 훅 · 디자인 준비 점검) · 직접 실행 `status --refresh` · `update` · SEO · GEO 스킬 설치 `install --only {스킬 이름}`(사용자 확인 뒤) |
| `scripts/publish_track.py` | 마크업 환경 점검 · SCSS 컴파일 · 누락 점검 · 코딩리스트 |
| `scripts/admin_screen.py` | 관리자 화면 — 화면설계서의 관리자 템플릿 와이어를 E-3 디자인 · F-2 퍼블리싱 화면 파일로 이관(`--design` · `--publish`) |
| `scripts/tc_from_json.py` | G-2 테스트케이스 입력(JSON) → 테스트케이스 엑셀(qa-master 양식 고정) · 입력 점검 · 만든 엑셀 되읽기 대조 · 추적 커버리지 요약 |
| `scripts/seo_geo.py` | SEO · GEO — 설계 점검(`plan` · D-3 화면설계서 입력의 「검색 · AI 노출」 정의) · 시안 구조 점검(`check --stage design` · E) · 퍼블리싱 화면의 12항목 측정과 사람 확인 병합(`check` · `--frd` = 화면설계서 정의 대조 · F 자체 점검과 G-4) · 리포트 원고(`report` · `--prev` = 앞 판 개정 이력 승계) · 외부 SEO · GEO 스킬 준비 점검(`skills`) |
| `scripts/build_doc.py` | md 원고 → 문서형 HTML(전용 도구가 없는 단계에서 HTML을 고른 경우 · Mermaid 포함) |
| `scripts/pm_ledger.py` | WBS · 통합관리대장 — 구글 시트 호환 엑셀 + HTML 생성(`wbs` · `ledger`) · 입력 점검(`check`) · 엑셀에서 입력 되읽기(`read`) · 공휴일 고정(`--pin-holidays`) |
| `scripts/wbs_detail.py` | WBS 상세판(화면별 진척) — 화면 목록에서 입력 생성(`init`) · 입력 점검(`check`) · 구글 시트 호환 엑셀 생성(`build`) · 엑셀에서 입력 되읽기(`read`) · 점검 `selftest` |
| `scripts/doctor.py` | 실행 환경 점검(Windows · macOS 공통) — Python · 패키지 · Chrome · 글꼴 · 견본 재생성 비교 |
| `scripts/validate_a2ui.py` | A2UI 입력 폼 점검 — 스키마 · 색인(`catalog.json`) · 폼 전체(`forms/*.json`)의 필수 키 · 질문 유형 · 선택지 · 조건부 표시 대상 · 색인 누락 · 불일치(4.5) |

### 4.4 mod — 저장 직후 점검과 단계 표시 줄 (선택)

| 방법 | 명령 (리포 폴더에서 실행 · Windows · macOS 동일) | 범위 |
|---|---|---|
| 상시 설치 | `claude plugin install si-lifecycle --marketplace ./` | 이 PC 모든 세션(리포 밖에서는 동작 정지) |
| 이 리포만 | `claude plugin install si-lifecycle --marketplace ./ --scope local` | 이 리포 폴더에서 연 세션 |
| 세션 안에서 설치 | `/plugin install si-lifecycle --marketplace ./` | 상시 설치와 동일 |
| 한 세션만 | `claude --plugin-dir mods/si-lifecycle` | 그 세션 |
| 제거 | `claude plugin uninstall si-lifecycle@pjt-si-lifecycle` | — |

- 하는 일: 산출물(`output/` · `samples/`의 `.html` · `.md`) 저장 직후 파일명 · HTML 수정 이력 · 서술형 / ㅁ 어미 후보 점검, 하네스 파일의 Windows · macOS 한쪽 전용 표현 점검 — 경고만 · 저장 차단 0건
- 표시 줄: 프로젝트 · 현재 단계 · 확인 필요 건수 · 다음 할 일 · 마지막 점검 결과
- 규칙 정본 = `rules/output-contract.md`와 문체 규칙 · mod는 보조(오탐 가능 — 고유명사 · 인용은 판단 뒤 유지)
- 미설치 상태에서도 하네스 동작 동일

### 4.5 A2UI 입력 폼 — 웹 화면 연동 (선택)

단계마다 묻는 질문(서비스명 · 산출물 형태 · SEO · GEO 적용 · GATE 확정 등)을 웹 화면의 입력 폼으로 받을 때 쓰는 선언형 계약 · 위치 `templates/a2ui/` · 연동 개발 안내 = `templates/a2ui/README.md`

| 상황 | 쓰는 것 |
|---|---|
| Claude Code(터미널 · 데스크톱 앱 · IDE)에서 대화로 진행 | 불필요 — 질문은 지금처럼 `rules/*.md` 기준 대화 |
| 웹 화면에서 단계 질문을 폼으로 받는 연동 제작 | `templates/a2ui/`의 JSON이 정본 — 질문 유형 10종만 구현하면 단계별 폼 14종을 코드 추가 배포 없이 표시 |
| 폼 JSON을 추가 · 수정한 뒤 · 업데이트 받은 뒤 | `python -X utf8 scripts/validate_a2ui.py` → `[PASS]` 확인 |

| 파일 | 담는 것 |
|---|---|
| `question-types.schema.json` | 폼 · 질문 · 버튼 규격(JSON Schema 2020-12) — 질문 유형 10종 · 조건부 표시 · 선택지 부속 입력 · 버튼 동작 |
| `catalog.json` | 폼 14종 색인(폼 ID · 단계 · 파일 경로) · 질문 유형 설명 |
| `forms/00_kickoff.json` · `forms/00_project_folders.json` | 준비 Step 0 ~ 0.3(서비스 · 디바이스 · 화면 대응 방식 · SEO · GEO · A ~ D 형태) · Step 0.5(프로젝트 폴더 구조 · GitLab 이슈 보드) |
| `forms/00_disambig.json` | 요청 해석이 여러 단계로 갈릴 때의 후보 선택(`rules/routing.md`) |
| `forms/A_requirements.json` ~ `forms/H_communication.json` | 단계별 입력과 GATE — A · B · C · D-1 · D-2 · D-3 · E · F · G · H 각 1종 |
| `forms/feature_admin.json` | 기능 ID 모드(PRD · SB) · 어드민 / 챗봇 분기 |

- 질문 유형 10종: 단일 선택 `single_select` · 다중 선택 `multi_select` · 직접 입력 `text` · 선택 + 직접 입력 `select_or_text` · 예 / 아니오 `toggle` · 복수 수치 `number_group` · 기간 · 기준일 `date_range` · 주소 목록 `url_list` · 파일 첨부 · 경로 `file_upload` · 표 확인 · 편집 `editable_table`
- 폼 종류(`gateType`) = 입력 `input` · 확정 `gate` · 후보 선택 `disambig` · 버튼 동작(`behavior`) = 제출 · GATE 확정 · 수정 요청 · 기본값 일괄 적용 · 건너뛰기 · 취소
- 자동 기입 금지(`allowAutoDefault: false`) = 「기본으로 · 알아서」로 정할 수 없는 질문(SEO · GEO 적용 · 화면 대응 방식 · 퍼블리싱 방식 · 작성자명 · GATE 판정 · 진척률 등) — 「기본값 일괄 적용」 버튼의 자동 기입 대상 제외 · 사용자 입력 필수 · SEO · GEO는 2.4와 같은 규칙
- 조건부 표시(`visibleWhen`) = 조건이 맞을 때만 질문 표시 · 필수 검사 · 선택지 부속 입력(`extraInput`) = 고르면 펼쳐지는 칸(예: SEO · GEO 「대상 제외」 → 제외 사유)
- 민감 입력(`secret: true`) = 화면 마스킹 · 진행 기록(`progress.md`) 등 파일 기록 금지(예: G-3 테스트 계정 비밀번호)
- 제출 = `userAction` 한 건(폼 ID · 단계 · 버튼 동작 · 입력값) · 형식 예시 `templates/a2ui/README.md` §4
- 폼마다 근거 규칙 문서(`sourceRules`) 기재 — 규칙 문서의 질문을 바꾸면 그 규칙을 근거로 둔 폼도 함께 점검 대상
- 검증 항목 = 필수 키 · 질문 유형 · 선택지 · 조건부 표시 대상 질문 · `catalog.json` 누락 · 불일치 · 표준 라이브러리만 사용(2026-12-24 · 폼 14종 · 질문 88개 통과)
- 웹 화면 · 헤드리스 실행 쪽 구현은 이 하네스에 미포함 — 이 폴더는 계약(JSON)과 검증 도구만

## 5. 처음 써 보기

1. Claude Code로 이 폴더를 열고 「테스트커머스 쇼핑몰 기획 처음부터 진행해줘」처럼 요청
2. 준비 질문에 답변 — 서비스명 · 프로젝트 코드 · 디바이스와 화면 대응 방식 · 작성자
3. 산출물 규정을 먼저 정할지 선택(H-1) — 건너뛰면 기본 규정
4. A ~ D 산출물 형태를 한 표로 확인 — 「전부 기본으로」 가능 · 이어서 SEO · GEO 적용 대상 여부 답변(대상 / 대상 제외 / 나중에)
5. 프로젝트 폴더 구조 선택 — 구축 프로젝트형 / 기본형 / 내 구조 / 생성 생략 · 만들 위치(로컬 PC / GitLab) · GitLab이면 이슈 보드 단계 선택(기본 단계 그대로 / 변경 / 생략)
6. 단계마다 결과를 보고 확정(GATE) → 다음 단계 제안을 고르는 방식으로 진행
7. 도중에 회의록 · 주간보고 · WBS · 통합관리대장이 필요하면 말로 요청(H-2 ~ H-5)
8. 끊겼다가 이어 할 때는 「어디까지 했지」 — 진행 기록을 읽어 이어서 진행

견본으로 먼저 살펴볼 것: `samples/pipeline/E_design/…/index.html`(시안 보드) · `samples/pipeline/F_publishing/…/00_코딩리스트.html`(코딩리스트) · `samples/pipeline/H_communication/`(산출물 관리계획서 · 회의록 · 주간보고 · WBS · WBS 상세판 · 통합관리대장)
