---
name: feature-spec
description: |
  ETRIBE 화면설계 — PC/모바일 B2C 웹사이트의 기획 · 디자인 · 퍼블리싱 · 검수 산출물을 단계별로 생성 · 수정.
  단계(한 흐름 · 단계마다 GATE · 단계 하나만 따로 요청 가능 · rules/project-kickoff.md):
  A 요구사항 정의 → B PRD(서비스 기능 · 정책정의) → C Service Flow → D IA · 화면코드 · 화면설계(D-1 · D-2 · D-3) →
  E 디자인(E-1 방향 수립 · E-2 시안 제작 · E-3 상세 디자인 전체 화면) → F 퍼블리싱(마크업 환경 확인 · 전체 화면 · 코딩리스트) →
  G 검수(G-1 검수 · G-2 테스트케이스 · G-3 테스트 실행 · G-4 SEO · GEO 점검). H 커뮤니케이션(H-1 산출물 관리계획서 · H-2 회의록 · H-3 정기보고 · H-4 WBS · H-5 통합관리대장)은 수시.

  ★ 자연어 요청을 맥락으로 해석한다(rules/routing.md): 해석한 단계와 쓰는 스킬 · 에이전트 제시 → 앞 단계 산출물 확인 → 산출물 형태 확인 → 실행.
  ★ 모든 단계는 시작 전에 산출물 형태를 묻는다(기존 규격 문서 / HTML / 내 양식 · 제작 사이즈 · rules/output-contract.md).
  ★ 프로젝트를 시작할 때 산출물 규정(H-1)을 먼저 안내한다. PRD에는 화면 대응 방식(반응형 / 적응형)을 적는다.

  트리거: "처음부터 진행해줘", "요구사항 정리해줘", "PRD 만들어줘", "플로우 그려줘", "IA 뽑아줘", "화면코드 생성",
        "화면설계서 만들어줘", "디자인 방향 잡아줘", "디자인 시안 추출해줘", "전체 화면 디자인해줘", "퍼블리싱해줘", "코딩리스트 만들어줘",
        "검수해줘", "테스트케이스 만들어줘", "테스트 돌려줘", "SEO 점검해줘", "산출물 규정 정해줘", "회의록 작성해줘", "주간보고 만들어줘",
        "A-02 PRD 만들어줘", "PRD에서 SB", "A-01-003 화면 추가", "Description 수정" 등.

  기능 단위 모드(PRD · SB · 통합 · 부분 수정)와 특수 분기(챗봇 인텐트 워크북 / 어드민 백오피스)는 본문 §1 · §8.
  가이드는 ETRIBE 사내 서버에서 fetch (로컬 저장 X). 사전 설정: ~/.etribe/config.json (ONBOARDING.md 참고).
---

# Feature Spec 스킬

작성 규칙은 `fetch_guide.py`로 가져오고, 이 파일은 흐름과 핵심 제약만 기술한다.

**규칙은 두 곳에 있고 자동으로 선택된다** — `~/.etribe/config.json`에 서버 URL·토큰이 있으면
ETRIBE 사내 서버 최신본을, 없거나 서버에 못 닿으면 리포의 `guides/` 로컬 정본을 쓴다.
**토큰 없이도 같은 단계로 같은 산출물이 나온다.** 어느 쪽을 썼는지는 stderr에 표시된다.

**기본 대상 = PC/모바일 B2C 웹사이트.** 챗봇·어드민은 이 기본 위에 얹는 특수 분기이며
필요할 때만 §8의 참조 문서를 읽는다. 특수 분기 요청이 아니면 §8을 읽지 않는다.

## 0. 요청 해석 — 단계와 스킬을 먼저 제시한다

모든 요청은 먼저 `rules/routing.md`의 표로 해석한다. 사용자가 단계 이름을 정확히 말하지 않아도 맥락으로 단계를 고른다
("화면코드 생성" → D-2 · "디자인 시안 추출해줘" → E-2). 응답은 이 순서로 한다.

1. **해석** — 요청 문장이 어느 단계(A ~ H)인지 고른다. 두 단계 이상에 걸리면 순서를 제시하고,
   어느 단계인지 갈리면 후보를 보여 주고 고르게 한다.
2. **단계와 스킬 제시** — 해석한 단계와 쓰는 스킬 · 에이전트 · 도구를 한두 줄로 알린다
   (예: 「D-2 화면코드 — screen-spec-id 절차로 진행. 필요한 것: IA 엑셀」).
3. **입력 확인** — 그 단계에 필요한 앞 단계 산출물이 있는지 본다(진행 기록 `progress.md` · 받은 파일). 작성자명이 진행 기록에 없으면 이때 함께 확인한다.
4. **형태 확인** — 산출물 형태(문서 형태 · 제작 사이즈)를 확인한다(아래 「★ 공통: 산출물 형태 확인」).
5. **실행** — 그 단계의 규칙 문서를 읽고 진행한다. 묻지 않고 다음 단계로 넘어가지 않는다.

| 요청 표현 | 단계 | 쓰는 스킬 · 에이전트 · 도구 | 규칙 |
|------|------|------|------|
| "요구사항 정리해줘" | A 요구사항 정의 | `requirements-generator` | `rules/project-kickoff.md` |
| "PRD 만들어줘" · "정책 정리" | B PRD — 서비스 기능 및 정책정의 | `req_to_prd.py` · `build_prd.py` | `rules/project-kickoff.md` |
| "플로우 그려줘" · "서비스 흐름" | C Service Flow | `flowchart-defense` · `flow_to_figma.py` | `rules/project-kickoff.md` |
| "IA 뽑아줘" · "메뉴 구조" | D-1 IA | `ia-builder` | `rules/project-kickoff.md` |
| "화면코드 생성" · "화면ID 채번" | D-2 화면코드 | `screen-spec-id/` | `rules/project-kickoff.md` |
| "화면설계서" · "스토리보드" · "와이어" | D-3 화면설계 | `build_frd.py` · `frd_to_figma.py` | §4 · `rules/project-kickoff.md` |
| "디자인 방향" · "무드" · "컨셉" | E-1 디자인 방향 수립 | `ui-ux-pro-max` · `impeccable` · `taste-skill`(설득 화면) · Astryx(작업 화면의 틀) | `rules/design-track.md` |
| "디자인 시안 추출해줘" · "메인 시안" | E-2 시안 제작 | `taste-skill`(설득 화면) · `impeccable` · Astryx(작업 화면 — 참고 / 제작) · `hallmark` · `web-design-guidelines` | `rules/design-track.md` |
| "전체 화면 디자인" · "상세 디자인" | E-3 상세 디자인 제작(전체 페이지) | `taste-skill`(설득 화면) · `impeccable` · Astryx(작업 화면) · `design_track.py` | `rules/design-track.md` |
| "퍼블리싱" · "마크업" · "코딩리스트" | F 퍼블리싱 (F-1 · F-2 · F-3) | `publish_track.py` | `rules/publishing.md` |
| "검수" · "리뷰" · "빠진 것 확인" | G-1 PRD · 화면설계 · Service Flow 검수 | `qa-master` 모드 2 | `rules/qa-track.md` |
| "테스트케이스" · "TC" | G-2 테스트케이스 생성 | `qa-master` 모드 1 | `rules/qa-track.md` |
| "테스트 돌려줘" · "결과 기입" | G-3 테스트 실행 및 결과 기입 | `test-runner/` | `rules/qa-track.md` |
| "SEO 점검" · "검색 최적화" · "AI 검색 노출" | G-4 SEO · GEO 점검 | `scripts/seo_geo.py` · (설치돼 있으면) 외부 SEO · GEO 스킬 | `rules/seo-geo.md` |
| "SEO 고려해서 설계해줘" · "PRD에 SEO 넣어줘" · "화면별 메타 정의해줘" | 그 단계(B · D-3 · E · F)의 SEO · GEO 반영 | `build_prd.py --check` · `seo_geo.py plan` · `seo_geo.py check --stage design` · `seo_geo.py check --frd` | `rules/seo-geo.md` §3 |
| "산출물 규정 정해줘" · "산출물 관리계획서"(규정을 묻기만 하면 먼저 답한다 — `rules/routing.md` §3) | H-1 산출물 관리계획서 | `templates/communication/산출물관리계획서.md` | `rules/communication.md` |
| "회의록" | H-2 회의록 | `meeting-minutes` | `rules/communication.md` |
| "주간보고" · "정기보고" | H-3 정기보고 | `weekly-report` | `rules/communication.md` |
| "WBS" · "작업분해구조" · "작업 일정표" | H-4 WBS | `wbs-generator` · `scripts/pm_ledger.py` | `rules/communication.md` |
| "WBS 상세 버전" · "화면별 진척표" · "화면코드 기준 WBS" | H-4 WBS 상세판 | `scripts/wbs_detail.py` | `rules/communication.md` §4.3 |
| "통합관리대장" · "이슈 관리 대장" · "인력 현황" | H-5 통합관리대장 | `scripts/pm_ledger.py` | `rules/communication.md` |
| "처음부터" · "착수" · "전체 진행" | A부터 순서대로 | — | §9 · `rules/project-kickoff.md` |

이 표는 요약이고 정본은 `rules/routing.md`다. 기능 ID가 언급된 요청은 아래 §1의 기본 모드로 간다.

## 1. 모드 판별

| 입력 | 모드 |
|------|------|
| 신규 서비스 전체를 처음부터 정의 ("OO 서비스 기획해줘", "새 프로젝트 시작", "처음부터 전체 진행") | (0) 프로젝트 착수 → §9 |
| 서비스 · 프로젝트 단위로 **한 단계만** ("요구사항 정의서 만들어줘", "화면코드 생성", "이 IA로 화면명세서", "TC 뽑아줘", "이 TC 돌려줘", "이 기획서 QA해줘") | 단계 단독 작업 → 단계 해석은 `rules/routing.md`, 준비 · 저장은 `rules/stage-single.md` |
| 디자인 방향 · 디자인 시안 · 상세 디자인 ("디자인 시안 만들어줘", "이 화면설계서로 시안 뽑아줘", "시안 방향 잡아줘", "이 시안 검사해줘", "전체 화면 디자인해줘") | E 디자인 → `rules/design-track.md` |
| 퍼블리싱 · 마크업 · 코딩리스트 ("퍼블리싱해줘", "마크업 진행해줘", "코딩리스트 만들어줘") | F 퍼블리싱 → `rules/publishing.md` |
| 문서 검수 · 테스트 설계 · 실행 ("검수 진행", "테스트케이스 설계부터", "이 TC 돌려줘") | G 검수 → `rules/qa-track.md` |
| 산출물 규정 · 회의록 · 정기보고 · WBS · 통합관리대장 ("산출물 규정 정해줘", "회의록 작성해줘", "주간보고서 만들어줘", "WBS 만들어줘", "통합관리대장 만들어줘") | H 커뮤니케이션 → `rules/communication.md` |
| 기능 ID/이름만 | (3) 통합 |
| 기능 ID + "PRD만"/"명세서만" | (1) PRD |
| `.md` PRD 경로 + "SB" | (2) SB |
| 기존 파일 + "수정/추가" | 부분 수정 (Edit) |

**기능 ID가 언급되면 항상 (3)/(1)/(2) 기본 모드다.** (0) 프로젝트 착수는 기능 ID 없이
서비스 자체를 처음부터 정의하려는 요청일 때만 탄다.
단계 ID(`D-2`처럼 한 자리)는 기능 ID(`D-02`처럼 두 자리)가 아니다 — 판단이 서지 않으면 둘을 보여 주고 묻는다(`rules/routing.md` §3).
기능 ID 없이 한 단계만 요청하면 **단계 단독 작업**이다 — 프로젝트 착수의 준비 절차를 통째로 하지 않고 그 단계만 한다.
단독 요청도 §0의 순서(단계와 스킬 제시 → 입력 확인 → 형태 확인)를 건너뛰지 않는다.

특수 분기 (해당 키워드가 **명시된 경우에만**):

| 입력 | 모드 |
|------|------|
| 챗봇 SB ("챗봇 SB 생성") | §8 → `rules/admin-sb.md` A-1.1 (어드민 워크북 → A-2 PRD → 챗봇 템플릿 SB) |
| 챗봇 인텐트 워크북 · 컴포넌트 카탈로그 ("인텐트 9 챗봇 SB", "컴포넌트 카탈로그 만들어줘") | 절차 문서가 없다 — 도구(`build_chatbot_sb.py` · `chatbot_to_sb.py` · `build_component_guide.py`)만 보관 중이다. 요청받으면 그 사실을 알리고 도구의 `--help`대로 진행할지 묻는다 |
| 어드민/관리자 화면 ("어드민 만들어줘", "관리자 화면 SB") | §8 → `rules/admin-sb.md` A-1 |
| 어드민 세부기능정의 워크북(xlsx) ("어드민 정의서로 PRD") | §8 → `rules/admin-sb.md` A-2 |

## 2. 카테고리 매핑

`A-XX` → `01_auth_account`, `B-XX` → `02_mypage_personalization`,
`C-XX` → `03_content_board`, `ADM-XX` → 별도. 정확한 매핑은 fetch한 features-list 참조.

## ★ 공통: 작성자명 입력 (모든 모드 공통, fetch 전 무조건)

모든 모드(PRD/SB/통합/부분수정) 진입 직후, **첫 `fetch_guide.py` 호출 전에**
사용자에게 작성자명을 묻는다:

```
[Feature Spec 작성 시작]
작성자명을 입력해주세요 (예: 김기획, 박PM 등):
```

- 입력값(`{author}`)은 이번 작업 전체 동안 메모리 변수로 보관 (재입력 X)
- 모든 `fetch_guide.py` 호출 시 `--author "{author}"` 인자 필수
- `feature_id`, `action`(create/edit/view), `project_path`가 정해진 시점 이후의 호출은 메타도 함께 전달

호출 템플릿:
```bash
python scripts/fetch_guide.py \
  --mode {prd|sb|sb-mobile|sb-pc|all|feature-list|feature-asset} \
  --author "{author}" \
  --feature-id "{기능ID}" \           # 알려진 경우
  --action "{create|edit|view}" \    # 알려진 경우
  --project-path "{상대경로}"          # 알려진 경우
```

`--author` 없이 호출 금지. 작성자명 미입력 상태로 진행 불가.

토큰 설정이 없어도 그대로 호출한다 — 로컬 정본으로 자동 전환된다.
서버를 건너뛰고 로컬만 쓰려면 `--offline`을 붙인다.
**토큰이 없다는 이유로 규칙을 지어내지 말 것.** fetch 출력이 비어 있으면 사용자에게 알린다.

## ★ 공통: 산출물 형태 확인 (모든 모드 · 모든 단계 공통, 작성 전 무조건)

작성자명을 받은 뒤, **그 단계의 산출물을 만들기 전에** 형태를 확인한다. 프로젝트 착수의 모든 단계(A ~ H, 하위 단계 포함)와
단계 단독 요청도 같다. 규칙 정본은 `rules/output-contract.md` — 여기서는 요점만 적는다.

묻는 것은 세 가지다.

1. **문서 형태** — 「기존 규격 문서」(그 단계에 미리 정해 둔 규격: 엑셀 · md · pptx · FRD 시트 등) /
   「HTML」(같은 내용을 HTML로 만든다) / 「내 양식」(양식 파일 경로)
2. **제작 사이즈** — 그 형태에 사이즈가 있을 때 묻는다(문서형 HTML = 롱스크롤 + A4 인쇄 / 슬라이드형 = 1280 × 720 /
   화면설계서 FRD 시트 = 3840 × 2173 / 디자인 시안 = PC 1440 · 모바일 390 / 정기보고 PPT = 16:9)
3. **그 밖의 단계별 선택** — Mermaid만 · Figma 생성 여부 · 화면 플로우 적용 여부 · 발송용 이미지 등

- 기본 규격과 샘플 경로(`samples/README.md` 「단계별 샘플」)를 함께 보여 주고 묻는다.
- 답이 없거나 "기본으로"·"네"·"알아서"면 기존 규격 문서 + 기본 사이즈로 만들고 진행 기록에 적는다.
- HTML을 고르면 표 구성 · 항목은 기존 규격과 같게, 자기완결 단일 HTML로 만든다. 전용 생성 도구가 있는 단계
  (B PRD · D-3 화면설계 · E 디자인 · F 퍼블리싱 · H-4 WBS · H-5 통합관리대장)는 그 도구를 쓰고, 없는 단계는 문서형 HTML로 작성한다.
- 양식 파일을 받으면 구조를 읽고 대응표를 승인받은 뒤 그 양식으로 만든다.
- 한 번에 묻는다 — 통합 모드는 PRD·화면설계서 두 줄을 한 표로, 프로젝트 착수는 준비에서 A ~ D를 한 표로 묻는다
  ("전부 기본으로" 허용). E · F · G · H는 그 단계에 들어갈 때 묻는다. 어느 쪽이든 단계에 들어갈 때 확정된 형태 · 사이즈를 한 줄로 알린다.
- H-1 산출물 관리계획서에서 정한 값(코드 · 단계코드 · 파일명 규칙 · 단계별 문서 형태)이 있으면 그 값이 형태 확인의 기본값이다.
- 단계 단독 요청도 형태 확인을 건너뛰지 않는다. 부분 수정은 묻지 않고 기존 파일의 형태를 따른다.
- 프로젝트 착수의 B PRD는 아래 9섹션 PRD가 아니라 **추적형 PRD**(HTML 한 파일)가 기본 규격이다
  (`guides/prd-trace-guide.md`). 9섹션 PRD는 기능 하나를 다루는 PRD 모드의 규격이다.

단계별 기본값(요약 — 정본은 `rules/output-contract.md`):

| 단계 | 기존 규격 문서(기본) | HTML을 고르면 | 제작 사이즈 |
|------|------|------|------|
| A 요구사항 정의 | 요구사항 정의서 엑셀 | 문서형 HTML | 문서형(롱스크롤 + A4 인쇄) |
| B PRD | 추적형 PRD HTML(원고 md → 빌드) | 같다(기본이 HTML) | 문서형 |
| C Service Flow | 플로우차트 md(Mermaid) + Figma | 문서형 HTML(Mermaid 포함) | 문서형 / Figma는 템플릿 크기 |
| D-1 IA · D-2 화면코드 | IA 엑셀 · 화면명세서 엑셀 | 문서형 HTML | 문서형 |
| D-3 화면설계 | FRD 시트 HTML + Figma | 같다(기본이 HTML) | 시트 3840 × 2173(종전 2560 시트는 선택지) |
| E-1 디자인 방향 수립 | 디자인 시안 프롬프트 md | 문서형 HTML | 문서형 |
| E-2 시안 제작 · E-3 상세 디자인 제작 | 시안 HTML + 시안 보드(+ Figma) | 같다 | PC 1440 · 모바일 390(발송용 이미지 2배) |
| F 퍼블리싱 | 퍼블리싱 화면(정적 HTML · SCSS · JavaScript 또는 React — F-1에서 확정) + 코딩리스트 HTML | 같다(코딩리스트 · 미리보기가 HTML) | PRD의 화면 대응 방식(반응형: 기준 폭과 분기점 / 적응형: PC · 모바일 화면 따로) |
| G-1 검수 | QA검토리포트 md | 문서형 HTML | 문서형 |
| G-2 테스트케이스 생성 | 테스트케이스 엑셀(양식 고정) | 문서형 HTML(엑셀과 함께) | 문서형 |
| G-3 테스트 실행 및 결과 기입 | TC 엑셀 사본에 결과 기입 + 결과 HTML | 같다 | 문서형 |
| G-4 SEO · GEO 점검 | SEO · GEO 점검 리포트 md(+ 측정 원본 json) | 문서형 HTML | 문서형 |
| H-1 산출물 관리계획서 | 산출물 관리계획서 HTML(문서형) | 같다(기본이 HTML) | 문서형 |
| H-2 회의록 | 회의록 엑셀(`meeting-minutes` 표준 양식) | 문서형 HTML | 문서형 |
| H-3 정기보고 | 주간보고 PPT(`weekly-report` 양식 · W1 / W2) | 슬라이드형 HTML | PPT 16:9 / 슬라이드형 1280 × 720 |
| H-4 WBS | 구글 스프레드시트 + 문서형 HTML — 둘 다(`wbs-generator` 양식) | 기본에 포함 | 스프레드시트 / 문서형 |
| H-5 통합관리대장 | 구글 스프레드시트 + 문서형 HTML — 둘 다(이슈 관리 대장 · WBS · 인력 현황) | 기본에 포함 | 스프레드시트 / 문서형 |

PRD 모드 질문:

```
[{기능ID} 산출물 형태 확인]
PRD — 기본 규격: Markdown 9섹션 PRD (Mermaid 플로우차트 포함)
  1) 기존 규격 문서 (기본)   2) HTML (같은 9섹션을 문서형 HTML로 · 롱스크롤 + A4 인쇄)   3) 내 양식 (양식 파일 경로)
쓰시는 PRD 양식이 있으면 파일 경로를 알려주세요. 없으면 기본 규격으로 만듭니다.
```

SB 모드 질문 (§4.0의 variant 질문과 한 메시지로 묻는다):

```
[{기능ID} 산출물 형태 확인]
화면설계서 — 기본 규격: FRD 시트(ETRIBE 화면설계 가이드) · HTML 파일 + Figma(만들 파일 · 페이지 주소를 알려 주세요)
  샘플: samples/pipeline/D3_screen-design/pc/FO-SB-PW-OR-00002.html
  1) HTML + Figma (기본)   2) HTML만   3) Figma만   4) 종전 2560 시트   5) 내 양식 (참고 화면설계서 경로)
  제작 사이즈: 시트 3840 × 2173 (4번을 고르면 2560 시트)
화면 플로우 (선택 사항) — 화면설계서 시트 사이를 잇는 연결선 + 플로우맵. 플로우차트(업무 · 사용자 흐름)와는 다른 것입니다.
  적용할까요?   a) 적용 안 함 (기본)   b) 적용
```

화면 플로우는 **적용을 확인받았을 때만** 만든다(`guides/frd-writing.md` §5). 답이 없으면 만들지 않고 보고에 「화면 플로우 미적용」을 적는다.

답 받기 전 작성 금지. 답 해석은 `rules/output-contract.md` §3.3.

## 3. PRD 모드

```
Step 0   작성자명 입력 요청 (★ 공통: 모든 모드 공통)
Step 0.1 사용자에게 프로세스 입력 요청  ← 작성자명 받은 직후
Step 0.2 산출물 형태 확인 (★ 공통: 산출물 형태 확인)  ← Step 0.1과 한 메시지로 물어도 된다
Step 1   python scripts/fetch_guide.py \
            --mode prd --author "{author}" \
            --feature-id "{기능ID}" --action create
Step 2   features-list에서 기능 정보 lookup (영문명, 카테고리)
Step 2.5★ Mermaid 플로우차트 작성 → 사용자 프리뷰 → 승인까지 반복
Step 3   9섹션 PRD 작성 (가이드 따름, Step 2.5의 Mermaid 그대로 사용)
Step 3.5★ 화면별 체크리스트 검증 → 누락 항목 일괄 질문 → 답변 반영
Step 4   Write로 저장: 01. 공통 기능/{카테고리}/PRD/{기능ID}_{영문명}.md
```

### Step 0: 프로세스 입력 요청 형식

```
[{기능ID} {기능명}]
features 설명: "{features-list 설명문}"

PRD 작성 전에 프로세스를 알려주세요:
  A) 단계별 글/bullet
  B) 손그림/플로우차트 이미지 첨부
  C) 비슷한 PRD 참고 (경로 또는 ID)
  D) 일반 패턴으로 (자동)
  E) 다른 PRD 패턴 차용

ETRIBE 고유 정책/분기 있으면 알려주세요.
```

응답 받기 전 Step 1 진행 금지. D 응답이어도 Step 2.5는 수행.

### Step 2.5: Mermaid 프리뷰 (무조건)

가이드의 6도형/색상 규칙으로 Mermaid 작성 후:

```
[{기능ID} 플로우 초안]
```mermaid
...
```
OK신가요? 수정사항 있으면 말씀해주세요.
```

승인 전 Step 3 금지. 수정 요청 시 Mermaid만 수정 후 재프리뷰 (반복).

### Step 3.5: 화면별 체크리스트 검증 (무조건)

PRD 본문(§6 화면별 UI 요소) 작성을 완료한 직후, 저장(Step 4) 전에 무조건 수행한다.

1. §6의 각 화면을 가이드 §4의 **17개 타입** 중 하나(또는 복수)로 분류
2. 분류된 타입의 필수 체크 항목 중 §5(예외 처리) 또는 §6(UI 요소)에 정의 안 된 항목 추출
3. 화면별로 묶어서 사용자에게 **한 번에** 질문 (한 항목씩 따로 묻지 않음)
4. 답변 받기 전 Step 4 금지
5. 답변을 §5/§6에 반영 후 저장

질문 출력 형식:

```
[{기능ID} PRD 체크리스트 검증]
아래 화면의 정의가 필요한 항목입니다. 한 번에 답변해주세요.

[{화면명1} — {분류된 타입}]
□ {누락 항목 1}
□ {누락 항목 2}

[{화면명2} — {분류된 타입}]
□ {누락 항목 3}

답변 방식:
- 항목별로 정의해주시거나
- "패턴 따라가자" (ETRIBE 공통 패턴 자동 적용)
- "스킵" (선택 항목으로 표시)
```

ETRIBE 공통 패턴(자동 적용 가능):
- 목록형 정렬: 고정 우선 → 작성일 DESC
- 목록형 페이지네이션: 10건/페이지
- 모달 닫기: X 버튼 + 배경 클릭 + ESC
- 상태/에러: G-01 매핑

비즈니스 결정 항목(필터 종류, 권한 정책, 임시저장 등)은 반드시 사용자에게 질문.

## 4. SB 모드 — PC / 모바일 B2C 웹사이트 (기본)

**기본 양식은 FRD 시트다**(2026-12-01 사용자 지시 — Figma 「[기획][ETRIBE] 화면설계 가이드」). 3840 × 2173 시트 한 장에
Page Index · 와이어프레임 · REQ. ID · Description(번호별 항목정의)을 담는다. 작성 규칙은 `guides/frd-writing.md`,
입력 양식은 `templates/frd/screens.json`이다. 화면 분리와 「쓰지 말아야 할 것」은 `guides/sb-writing.md` §1 · §2 그대로다.

- **§4.0(variant)과 §4.6(Figma)은 공통**, §4.1~§4.5의 2560 시트 골격은 「종전 2560 시트」를 고른 경우와 챗봇 · 어드민
  특수 분기(§8)에서만 쓴다. 이미 2560으로 만든 프로젝트를 이어서 하면 그 양식을 따른다.

### 4.0 Variant 결정 (Step 0)

PRD 분석 전 사용자에게 **모바일 / PC 중 하나**를 확인:

```
[{기능ID} SB 생성]
어느 양식이 필요하세요?
  A) 모바일 (--variant mobile)
  B) PC (--variant pc)

기본값은 모바일입니다.
```

**★ 한 번에 하나의 variant만 생성한다.** 두 variant 모두 필요한 경우, 한쪽 완료 후 별도 SB 모드 요청으로 다른 쪽 생성. 한 번에 둘 다 만들면 오류율이 높아 분리한다.

```
Step 0   작성자명 입력 요청 (★ 공통)
Step 0.5 Variant(§4.0) + 산출물 형태(★ 공통: 산출물 형태 확인) 확인  ← 한 메시지로 묻는다
Step 1   python scripts/fetch_guide.py \
           --mode sb-mobile (or sb-pc) --author "{author}" \
           --feature-id "{기능ID}" --action {create|edit} \
           --project-path "01. 공통 기능/{카테고리}/SB/{기능ID}"
Step 2   PRD 분석 → 화면 분리 (가이드의 화면 분리 원칙 적용 — variant 무관)
Step 3   화면별 와이어(wire/{화면ID}.html)와 설명을 쓴다 — guides/frd-writing.md §2 ~ §4
         - 번호(data-no)와 항목정의(items) 1:1, 팝업 · 상태 조각은 같은 시트 오른쪽
         - 번호는 두 단계 — 1 · 2 · 3 과 하위 번호 4-1 · 4-2(부모 번호-순번). P1 · S1 · a · b 같은 번호는 쓰지 않는다
         - 화면 플로우를 적용하기로 했으면 화면을 옮기는 요소에 data-link, 입력에 flows (같은 가이드 §5)
         - SEO · GEO 적용 대상 프로젝트면 화면마다 입력의 seo 칸에 「검색 · AI 노출」을 정의한다 (같은 가이드 §3.1 · python scripts/seo_geo.py plan 실패 0)
Step 4   {작업 폴더}/frd-{기능ID}.json 작성 (templates/frd/screens.json 양식)
Step 5   python scripts/build_frd.py --input {작업 폴더}/frd-{기능ID}.json --check      ← 지적 0
         python scripts/build_frd.py --input {작업 폴더}/frd-{기능ID}.json \
           --output "01. 공통 기능/{카테고리}/SB/{기능ID}{_PC?}"
         (화면 플로우 적용 시 두 명령 끝에 --screen-flow → flowmap.html 이 함께 나온다)
Step 6   형태에 Figma가 포함되면 §4.6으로 Figma에 생성 → 위치(파일 · 페이지 · 섹션) 보고
```

「종전 2560 시트」를 골랐으면 Step 3~5를 §4.2 골격의 body HTML 작성 → screens.json(§4.5) →
`generate_sb.py --variant {mobile|pc} --input … --output …`로 한다(캔버스 치수는 스타일 블록이 자동 적용 · body에서 재정의 금지).

### 4.1 PC/모바일 차이 (절대 어기지 말 것) — 치수 표는 종전 2560 시트

**화면 정의 콘텐츠는 두 variant가 동일해야 한다.** 같은 컴포넌트 목록, 같은 동작 설명, 같은 예외 처리. 다른 것은 **양식(레이아웃)만**:

| 항목 | 모바일 | PC |
|------|--------|-----|
| `.wf-canvas` 폭 | **390px 고정** | **1440px 고정** (`--canvas-width`로 변경 가능) |
| `.wf-canvas` 높이 | **min-height 844px · 상한 없음** | **min-height 1440px · 상한 없음** (`--canvas-min-height`로 하한 변경) |
| KRDS 컴포넌트 | app-bar, tab-bar, FAB 등 | GNB, 테이블, 숫자 페이지네이션, LNB 등 |
| 페이지 타이틀 | 22px | 28–32px |
| 입력/버튼 | 48px | 40–48px |

**★ 캔버스 치수는 `generate_sb.py --variant`가 스타일 블록에 주입한다.**
**높이는 하한(min-height)만 두고 상한이 없다** — 화면이 길어지면 콘텐츠 길이만큼 세로로
제약 없이 늘어난다. 목록·상세처럼 긴 화면도 잘리지 않는다.

body에서 `.wf-canvas`에 인라인 치수를 주지 말 것:
- `style="width:100%"` — 시트(`.sb-page`)가 `width:max-content`라 백분율 폭은 기준이 없어
  캔버스가 콘텐츠 폭으로 쭈그러든다. 다른 폭은 `--canvas-width 1920` 처럼 CLI로 지정
  (1724px 초과 시 시트가 2560px보다 넓어짐).
- `style="height:…"` / `max-height` — 긴 화면이 그 높이에서 잘린다. 하한을 바꾸려면
  `--canvas-min-height 900` 을 쓴다. 인라인 높이가 있으면 생성 시 경고가 나온다.

**금지**: PC 양식이라고 컴포넌트 목록을 누락하거나 화면을 분리/병합 추가로 하지 말 것. 화면 분리 원칙은 variant 무관.

### 4.2 와이어프레임 골격 (필수 중첩) — 종전 2560 시트

생략하면 캔버스가 왼쪽에 붙고 넘버 배지가 캔버스 뒤로 숨어 사라진다.

```html
<div class="wf-panel">              <!-- 가운데 정렬 + 여백 -->
  <div class="wf-canvas-wrap">      <!-- 배지 + 캔버스 가로 배치 -->
    <div class="num-strip"></div>   <!-- 28px: num-badge가 그려질 캔버스 바깥 공간 -->
    <div class="wf-canvas">...</div><!-- 실제 화면 -->
  </div>
</div>
<div class="desc-panel">...</div>
```

`generate_sb.py`가 검증한다 — 맨 `.wf-canvas`는 자동 래핑하고, `.wf-panel`만 있고
`.wf-canvas-wrap`/`.num-strip`이 빠진 애매한 경우는 에러로 막는다.

### 4.3 모달/다이얼로그 처리 규칙 (절대 어기지 말 것) — 마크업은 종전 2560 시트

모달·다이얼로그·바텀시트 등 오버레이 UI는 **별도 HTML 파일로 분리하지 않는다**.
해당 화면의 메인 캔버스(`.wf-canvas`) **우측에 서브 캔버스(`.wf-sub-canvas`)로 붙인다**.

구조:
```
.wf-canvas-wrap
  ├─ .num-strip
  ├─ .wf-canvas (메인)
  ├─ .wf-sub-connector (점선 + 트리거 라벨)
  └─ .wf-sub-canvas (모달/다이얼로그)
```

- 트리거 요소(예: 삭제 버튼)의 Y 좌표에 맞춰 `padding-top` / `margin-top` 정렬
- `.wf-sub-connector-line` 점선 + `.wf-sub-connector-label`로 트리거 동작 표시
- 서브 캔버스의 번호(⑧ 등)는 메인 캔버스 번호 이어서 부여
- desc-panel에 DIALOG 섹션 별도 추가하여 서브 캔버스 요소 설명

**★ 딤(Dim) 배경**: 모달/로딩 백드롭은 `position:absolute; inset:0;`로 `.wf-canvas` 전체를 덮음. `height:600px` 같은 고정값 금지 (특히 PC에서 1440px 캔버스의 1/3만 덮이는 문제 발생).

참고: `samples/pipeline/D3_screen-design/pc/FO-SB-PW-MY-00001.html` (주문 취소 확인 창을 시트 오른쪽에 둔 예)

### 4.4 Description 작성 규칙 (HTML-to-Figma 호환 — 절대 어기지 말 것) — 종전 2560 시트

각 번호 항목 = 단 하나의 `<p class="desc-block">`. 줄바꿈 `<br>`, 들여쓰기 `&nbsp;`, 스타일 차이 `<span class="lvl1|lvl2|lvl3|lvl4|note|reason">` inline.

```html
<li>
  <p class="desc-block"><span class="lvl1">1. ...</span><br><span class="lvl2">&nbsp;&nbsp;&nbsp;• ...</span><br><span class="lvl3">&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;1) ...</span><br><span class="lvl4">&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;- ...</span><br><span class="note">&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;* ...</span></p>
</li>
```

**금지**: `<div>` 분리, CSS `::before`, padding/margin 들여쓰기.

### 4.5 screens.json 형식 — 종전 2560 시트

```json
{
  "feature_id": "A-02", "feature_name": "...", "author": "-", "ymd": "2026-05",
  "screens": [
    {"id":"A-02-001","title":"...","path":"...","body":"<div class=\"wf-panel\">...</div><div class=\"desc-panel\">...</div>"}
  ]
}
```

`channel`(기본 `Front`)을 넣으면 메타 헤더 Channel 칸에 반영된다.

### 4.6 Figma 즉시 생성 (형태에 Figma가 포함된 경우)

화면설계서의 기본 형태는 **HTML 파일 + Figma**다(`rules/output-contract.md` §2). HTML을 만든 직후 같은 입력으로
Figma에 만든다. 내용을 Figma에 다시 타이핑하지 않는다 — 로컬에서 만든 전송 파일을 올리고 조립 코드만 실행한다.

1. **연결 확인** — Figma MCP 도구(`upload_assets` · `use_figma` · `create_session`)가 있는지 본다. 없으면 HTML까지만
   만들고 「Figma 미생성 — Figma MCP 연결 없음」을 보고한다.
2. **쓰기 전 읽기** — Figma MCP 서버 지침이 요구하는 스킬(`figma-use` · `figma-generate-design`)을 먼저 읽는다.
3. **위치** — 사용자가 준 Figma 주소가 정본이다.
   - 디자인 파일(`/design/…`) · 페이지 주소를 받으면 그 페이지에 **섹션**을 만든다. 다른 페이지와 남이 만든 레이어는
     건드리지 않는다. 공유용 파일이면 넣을 내용이 공개돼도 되는지 한 번 확인한다.
   - 주소가 없으면 어느 파일 · 페이지에 만들지 묻는다. 새 파일을 만들어야 하고 플랜이 여럿이면 어느 플랜인지 묻는다.
   - 같은 프로젝트의 파일이 `progress.md`에 있으면 그 파일에 이어 쓴다.
4. **전송 파일** — `python scripts/frd_to_figma.py --input … -o {작업 폴더}/figma --section "{화면설계서 이름}_{채널}_{PC|MO}"`
   (시트마다 하나 + 섹션 하나. C 플로우차트는 `scripts/flow_to_figma.py`).
   화면 플로우를 적용하기로 했으면 `--screen-flow`를 붙인다 — 시트가 흐름 묶음별 줄로 놓이고 연결선 파일 `frd_99_flow.svg`가 더해진다.
5. **올리기** — `upload_assets`(`currentPageId` = 대상 페이지, `count` = 파일 수)로 받은 submitUrl을 한 줄에 하나씩
   파일에 적고 `bash scripts/figma_upload.sh {주소 파일} {전송 파일…}` → `placedOnNodeId` 목록.
6. **조립** — `use_figma`에 `scripts/figma_build.js`를 넣고 맨 위 값(`PAGE_ID` · `PAYLOADS` · `AT` · `INTO`)만 바꿔
   실행한다. 섹션 + 시트 4~5장까지 한 번에 된다. 나머지는 앞 실행의 섹션 ID를 `INTO`에 넣어 잇는다.
   `frd_99_flow.svg`(화면 플로우)는 시트를 모두 조립한 뒤 **맨 나중에** 넣는다.
7. **확인** — `results`의 레이어 수 = `frd_report.json`(`flow_report.json`)의 레이어 수, 시트 프레임 수 = HTML 시트 수,
   프레임 이름 = `{화면ID} {화면명}`, 번호 수 = `badges`. 채널마다 한 장 이상 스크린샷으로 본 뒤 보고한다.
   화면 플로우를 넣었으면 섹션 전체 스크린샷으로 연결선 수(`flow.edges`)와 선이 시트를 가리지 않는지도 본다.
8. **다시 만들 때** — 내가 만든 섹션만 지우고 다시 조립한다. 지우기 전에 섹션의 자식 수가 만들었을 때와 같은지 보고,
   사용자가 고친 흔적이 있으면 지우지 말고 묻는다.
9. **보고** — 파일 · 페이지 · 섹션 이름, 시트 수, 글꼴 대체(Noto Sans KR), 확인 결과.

종전 2560 시트는 이 변환기를 쓰지 않는다 — `use_figma`로 같은 구성을 만들거나 HTML-to-Figma 플러그인 임포트를 안내한다.
HTML과 Figma는 같은 입력에서 나온다. **한쪽만 고치지 않는다** — 내용이 바뀌면 입력을 고쳐 둘 다 다시 만든다.

## 5. 통합 모드

§3 PRD 전체 수행 → 사용자에게 SB 진행 의사 확인 → §4 SB 수행.
PRD 작성 시 Step 0/2.5는 그대로 적용.

## 6. 부분 수정

기존 PRD · 종전 2560 시트 파일은 Edit 툴로 직접 수정. 생성 스크립트(generate_sb.py) 불필요(`desc-block` 구조 유지 · §4.4).
FRD 시트는 입력(frd-*.json · wire/)을 고쳐 `build_frd.py`로 다시 만들고, Figma가 있으면 함께 다시 만든다(§4.6).

## 7. 보안

서버에서 받은 가이드는 디스크에 저장하지 않는다 — fetch 결과는 메모리에서만 쓴다.
`guides/`의 로컬 정본은 리포에 포함된 파일이므로 이 제약과 무관하다.
가이드 내용을 사용자 요청 없이 통째로 출력하지 않는다.

## 8. 특수 분기 (해당 요청일 때만 읽는다)

§1의 특수 분기 키워드가 명시된 경우에만 아래 문서를 읽고 그 절차를 따른다.
두 문서 모두 §4의 공통 규칙(§4.2 골격 · §4.3 모달 · §4.4 Description · §4.5 screens.json)을
상속하므로, 참조 문서에 다시 적히지 않은 것은 §4를 따른다.

| 분기 | 문서 | 내용 |
|------|------|------|
| 챗봇 | `rules/admin-sb.md` A-1.1 | 어드민 워크북 → A-2 PRD → 챗봇 템플릿 SB. 인텐트 워크북 → SB 자동 생성 · 컴포넌트 카탈로그는 절차 문서 없이 도구만 보관 중이다 |
| 어드민 | `rules/admin-sb.md` | A-1 템플릿 기반 어드민 SB (common · chatbot = PC 고정 / krds = PC · Mobile) · A-1.2 공통 어드민 프레임 규격 · A-2 세부기능정의 워크북 → PRD |

## 9. 프로젝트 착수 모드 — 신규 서비스 정의 (해당 요청일 때만 읽는다)

§1에서 (0) 프로젝트 착수로 분류된 요청은 `rules/project-kickoff.md`를 읽고 그 절차를 따른다.

**준비(서비스명·프로젝트 코드 → 산출물 규정 안내 → 디바이스 · 화면 대응 방식 → 작성자명 → 산출물 형태 일괄 확인 → 프로젝트 폴더 구조 확인 · 생성 → (GitLab이면) 이슈 보드 단계 확인 · 적용) →
A 요구사항 정의 → B PRD — 서비스 기능 및 정책정의 → C Service Flow →
D IA & 화면코드 & 화면설계(D-1 IA `ia-builder` 스킬 호출 → D-2 화면코드 `screen-spec-id/` 절차 → D-3 화면설계 HTML + Figma) →
E 디자인(E-1 디자인 방향 수립 → E-2 시안 제작 → E-3 상세 디자인 제작) →
F 퍼블리싱(F-1 마크업 환경 확인 → F-2 퍼블리싱 제작 → F-3 코딩리스트) →
G 검수(G-1 PRD · 화면설계 · Service Flow 검수 → G-2 테스트케이스 생성 → G-3 테스트 실행 및 결과 기입 · G-4 SEO · GEO 점검)** 순으로 진행하는
한 흐름이다. **H 커뮤니케이션(H-1 산출물 관리계획서 · H-2 회의록 · H-3 정기보고 · H-4 WBS · H-5 통합관리대장)** 은 순서에 묶이지 않고 요청받을 때 한다.
모든 단계는 앞 단계를 사용자가 확정해야 다음 단계로 간다(GATE). 단계별 산출물 형태·ID·폴더·진행 기록은 `rules/output-contract.md`.

- **프로젝트를 시작할 때 산출물 규정을 먼저 안내한다** — 서비스명 · 프로젝트 코드를 확인한 직후에 「산출물 규정(파일명 · 버전 ·
  단계코드 · 문서 형태)을 먼저 정할지」를 한 줄로 안내한다. 정하겠다고 하면 H-1 산출물 관리계획서를 진행한 뒤 A로 간다.
  건너뛰면 `rules/output-contract.md`의 기본 규정으로 진행하고 진행 기록에 적는다. H-1에서 정한 값(코드 · 단계코드 ·
  파일명 규칙 · 단계별 문서 형태)은 뒤 단계 형태 확인의 기본값이 된다(`rules/communication.md` §1).
- **A는 요구사항 추출 · 정의다** — `requirements-generator` 스킬로 요구사항 정의서를 만들어 확정받은 뒤
  B PRD로 간다. 확정한 요구사항은 `scripts/req_to_prd.py`가 PRD 원고로 옮긴다.
- **B PRD는 추적형 PRD다** — 원고(md) 세트를 `scripts/build_prd.py`로 묶은 HTML 한 파일.
  §3의 9섹션 PRD를 쓰지 않는다. 작성 규칙은 `guides/prd-trace-guide.md`, 원고 양식은
  `templates/prd-trace/docs/`. C · D-1 · D-2 · D-3이 승인될 때마다 그 결과를 원고에 옮겨 다시 빌드한다 — IA와 화면 ID는
  `scripts/ia_to_prd.py`가, 화면 상세 초안은 `scripts/sb_to_prd.py`가 옮긴다.
- **PRD에는 화면 대응 방식을 반드시 적는다** — 「반응형」(한 화면이 폭에 따라 배치를 바꾼다 · 분기점) 또는
  「적응형」(PC · 모바일 화면을 따로 만든다). 준비의 디바이스 확인에서 함께 묻고 PRD 프로젝트 스펙에 적는다.
  D-3 화면설계 · E 디자인 · F 퍼블리싱이 이 값을 쓴다.
- **SEO · GEO 적용 대상인지 먼저 확인하고, 대상이면 PRD에 반드시 적는다**(2026-12-04 사용자 지시) — 값은 「대상 / 대상 제외(사유) / 미정」 하나다.
  준비의 형태 확인에서 함께 묻고, B PRD · D 설계 · E 디자인 · F 퍼블리싱에 들어갈 때 값이 「미정」이면 먼저 묻는다(D · E · F는 답을 받기 전에
  시작하지 않는다 · 개발 단계는 추후 반영). 「기본으로」 · 「알아서」는 이 값의 답이 아니다. 대상이면 PRD의 본문 머리 줄 · 성공 기준 · 프로젝트 스펙 9절 ·
  정책 `POL-SEO`에 적고(`build_prd.py`가 점검한다 — 주의가 남으면 PRD를 확정하지 않는다), D-1 IA 비고의 색인 표기 → D-3 화면별 「검색 · AI 노출」
  정의(`seo_geo.py plan`) → E 시안의 구조 점검(`seo_geo.py check --stage design`) → F 머리 정보 · 마크업(`seo_geo.py check --frd`) → G-4 점검으로
  이어 간다. 대상 제외면 이 항목과 G-4를 건너뛰고 PRD에는 사유만 적는다. 정본은 `rules/seo-geo.md` §3.
- **C Service Flow는 Mermaid로 그리고 `flowchart-defense` 스킬로 방어설계를 점검한 뒤 승인받아 Figma로 만든다**
  (디자인 파일 = `flow_to_figma.py` 전송 · 조립 / FigJam = `generate_diagram`). 모양은 플로우차트 템플릿 기준
  (`guides/flowchart-rules.md` §3). 고객이 준 플로우차트는 새로 그리지 않고 그 스킬로 검토 · 보강한다.
  단계 이름은 Service Flow이고 산출물은 플로우차트다.
- D-3 화면설계는 §4를 그대로 재사용하고, D-1 IA · D-2 화면코드는 다른 스킬·하네스를 오케스트레이션한다.
  D-2는 단계 이름이 화면코드이고 산출물은 화면명세서(화면ID 채번 결과)다.
- **D-3이 끝나면 요약 보고를 하고 이어서 할 것을 확인한다** — E 디자인으로 / G-1 검수 먼저 / 여기서 멈춤.
  묻지 않고 E · F · G로 넘어가지 않는다. 디자인이 범위 밖인 프로젝트는 E를, 퍼블리싱이 범위 밖이면 F를 건너뛴다.
- **E 디자인**(E-1 디자인 방향 수립 · E-2 시안 제작 · E-3 상세 디자인 제작)은 D-3 뒤(기본) · B 뒤(화면설계 없이) · 자료 없이 바로,
  세 가지로 들어올 수 있다. `rules/design-track.md`를 읽는다. 시안 쓰는 법은 `guides/design-draft.md`.
  - E에 들어갈 때 형태 확인 앞에서 SEO · GEO 적용을 먼저 확인한다(「미정」이면 묻고 답을 받은 뒤 시작한다). 대상이면 큰 제목 하나와 제목 위계 ·
    첫 화면에 글자로 놓이는 답 문장을 시안의 구조 기준으로 삼고, 시안 검사의 추적 렌즈에 구조 점검(`seo_geo.py check --stage design`)을 더한다 — 실패는 지적 「상」이다.
  - E에 들어갈 때 형태와 함께 **레퍼런스**(이 수준 · 이 느낌의 기준이 될 주소 · 이미지 1~3개 · 실제 자료 · 피할 것)를 한 번에 묻는다. 받은 것은
    캡처해(`design_track.py ref add`) 실측표로 적고 방향 후보 · 대표 화면 · 첫눈 판정의 기준으로 쓴다. 없다고 하면 후보를 찾아 고르게 한다.
  - 시안 검사는 독립 단계가 아니다 — E-2에서 대표 화면을 다섯 렌즈로 검사하고 반영해 시안을 확정하고, E-3에서 전체 화면을 검사한다.
  - E-3은 화면코드(D-2 화면명세서의 화면 목록) 기준으로 빠진 화면 없이 전 화면을 만든다(`design_track.py check --require all`).
    화면설계가 있으면 화면 계약을 화면설계서 입력에서 뽑아 요소 번호까지 추적하고(`init --frd`), 없으면 화면코드의 화면 목록으로
    계약 뼈대를 만들어(`init --screens`) E-2에서 확정한 시안(`DESIGN.md` · 공통 스타일)으로 전 화면을 만든다.
- **F 퍼블리싱**은 E-3에서 만든 디자인 전체 화면을 퍼블리싱한다 — `rules/publishing.md`, 도구는 `scripts/publish_track.py`.
  - F-1 마크업 환경 확인: SEO · GEO 적용을 확인 표의 첫 행으로 확인하고(「미정」이면 묻는다), 퍼블리싱 방식(정적 HTML · SCSS · JavaScript / React — 정해진 기본 없이 확정)과
    나머지 환경을 확인해 확인한 값을 진행 기록에 적는다.
    화면 대응 방식은 PRD에 적힌 값을 쓴다. 확인받기 전에 퍼블리싱을 시작하지 않는다.
  - F-2 퍼블리싱 제작: 화면코드(화면ID) 단위로 화면 하나 = 파일 하나(파일 이름 = 화면ID). 빠진 화면이 없어야 끝난다.
    SEO · GEO 적용 대상이면 색인 대상 화면의 머리 정보 · 구조화 데이터를 화면설계서의 「검색 · AI 노출」 정의대로 넣고 `seo_geo.py check --frd`로 미리 본다.
  - F-3 코딩리스트: 화면코드 ↔ 디자인 화면 ↔ 퍼블리싱 화면을 한 표로 맞춘 `00_코딩리스트.html`을 만든다. 링크를 누르면 그 페이지가
    새 탭으로 열린다. 화면코드 · 디자인 · 퍼블리싱 세 가지가 모두 있어야 완료다.
- **G 검수** — G-1은 `qa-master` 스킬의 QA 검토(PRD · 화면설계 · Service Flow)이고 D-3 직후에 먼저 해도 된다(권장 — 화면설계를
  고칠 일이 디자인 전에 드러난다). G-2 테스트케이스 생성 · G-3 테스트 실행 및 결과 기입(결과는 G-2 TC 엑셀에 적는다)은
  `rules/qa-track.md`. G-3은 접속 가능한 개발 결과물이 있을 때 한다.
  G-4 SEO · GEO 점검(검색 · AI 답변 노출 12항목)은 퍼블리싱 화면이 생긴 뒤 하고, SEO · GEO 적용이 「대상 제외」인 프로젝트는 건너뛴다(「미정」이면 묻는다) —
  `rules/seo-geo.md`, 도구는 `scripts/seo_geo.py`.
- **H 커뮤니케이션**은 수시 단계다 — H-1 산출물 관리계획서(양식 `templates/communication/산출물관리계획서.md`),
  H-2 회의록(`meeting-minutes` 스킬), H-3 정기보고(`weekly-report` 스킬), H-4 WBS(`wbs-generator` 스킬 · 화면코드별 공정 진척을 보는 상세판은 `scripts/wbs_detail.py`), H-5 통합관리대장(이슈 관리 대장 · WBS · 인력 현황). 진행 기록의 서비스명 · 코드 · 작성자를 다시 묻지 않는다.
  사용자가 산출물 규정을 물으면("파일명 어떻게 해" · "산출물 규정 알려줘" · "버전 어떻게 올려") H-1로 해석한다.
  회의에서 나온 결정 · 요구사항 변경은 A · B(PRD 원고의 변경 이력 · 미결)로 되돌리고 할 일은 진행 기록 「다음 할 일」에 옮긴다.
  정기보고의 실적 · 계획 초안은 진행 기록 「단계 현황」에서 뽑아 제안한다. `rules/communication.md`.
- **모든 단계는 산출물 형태 확인을 거친다** — 문서 형태(기존 규격 문서 / HTML / 내 양식)와 제작 사이즈
  (위 「★ 공통: 산출물 형태 확인」). 단계에 들어갈 때 확정된 형태 · 사이즈를 한 줄로 알린다.
- **한 단계만 따로 요청받으면** 그 단계만 하고 끝낸다 — 단계 해석은 `rules/routing.md`, 준비와 저장 위치는 `rules/stage-single.md`.

단계가 쓰는 스킬 7종(`.claude/skills/` — requirements-generator · flowchart-defense · ia-builder · qa-master ·
meeting-minutes · weekly-report · wbs-generator)과 하네스 2종(`screen-spec-id/` · `test-runner/`)은 이 리포에 사본으로 들어 있어
따로 설치하지 않는다. 출처와 갱신 방법은 `LINKED.md`. E 디자인의 스킬 6종은 사본이 아니라 외부 연동이다 —
설치 여부와 없을 때의 대체 방법은 `python scripts/design_track.py skills`. 외부 연동 스킬의 최신 판 확인 · 갱신은 하루 1회 자동이다
(`scripts/skills_update.py daily` — 세션 시작 훅 `.claude/settings.json`과 준비 점검이 부른다 · `rules/design-track.md` §0.4).
작업 화면의 컴포넌트 시스템 Astryx는 스킬이 아니라 npm 패키지다 — 디자인 작업 폴더에 판을 고정해 설치한다(`python scripts/design_track.py astryx setup` · Node.js 22.13 이상 · 자동 갱신 대상 제외).

## 트러블슈팅 / 사전설정 / 사용법 안내

→ `ONBOARDING.md` 참고.
