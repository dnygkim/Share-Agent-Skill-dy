# 영업 대응 · 사업제안 통합 하네스 (Sales & Proposal)

RFI · RFP를 받은 날부터 **가견적(IA · 공수산정 · 견적 근거 · 기초 PRD)** → **본 사업제안(RFP 분석 · 컨셉 · 제안서 덱 · 제출본)** → 수주 뒤 추가 투입 근거까지, 영업 대응 전 과정을 한 폴더에서 처리하는 에이전트 하네스(2026.12.03 `agent/sales-quotes` 통합)

## 한눈에 보기

| <div align="center"><sub>항목</sub></div> | <sub>내용</sub> |
|:---|:---:|
| <sub>목적</sub> | <sub>가견적과 본 제안을 한 하네스에서 이어서 처리 — 가견적 때 정리한 요건 · 질의 · 공수(`STATE.md`)를 제안서가 그대로 이어받고, 제안 중 바뀐 범위 · 공수는 공수산정안과 제안서에 같이 반영</sub> |
| <sub>트랙 2개</sub> | <sub>**견적 트랙** = IA 정보구조도 · 공수산정 리포트 · 추가 투입공수 근거 · 제출용 공수산정안 · 기초 PRD(RRD) / **제안 트랙** = RFP 분석 보고서 · 컨셉 · 목차 · 제안서 덱 · 변경분 HTML · 제출본 v1.0</sub> |
| <sub>넣는 것</sub> | <sub>견적 · 제안 공통 `input/input-{YYMMDD}_{사업명}/` (RFP · 요건 · 기능목록 · 구성도 · 회의록 · 사이트 주소)</sub> |
| <sub>나오는 것</sub> | <sub>`output/output-…/`의 자기완결 단일 HTML(필요 시 PPT · PDF · Figma) + 사업별 지속 상태 `_workspace/{클라이언트}-{주제}/STATE.md`</sub> |
| <sub>시작 방법</sub> | <sub>`agent/proposal/` 폴더에서 Claude Code 실행 → `CLAUDE.md` 자동 로딩 → 아래 「이렇게 요청」 문장 입력, 트랙은 요청으로 자동 판별(애매하면 한 번만 질문)</sub> |
| <sub>연계</sub> | <sub>견적 트랙 = corpus(KB) 선례 검색 · 환원 / 제안 트랙 = 스킬 4종 · `deck-references` 주간 학습 · im-not-ai 윤문. 공통 = 전역 하우스 스타일</sub> |
| <sub>주의</sub> | <sub>고객 자료 전부 민감자료 — 추적 · 재활용 · 외부 반출 금지(`CLAUDE.md` 「민감자료 정책」)</sub> |

## 이렇게 요청

| <div align="center"><sub>상황</sub></div> | <sub>요청 예시</sub> | <sub>트랙 · 나오는 것</sub> |
|:---|:---:|:---:|
| <sub>RFI · RFP를 받아 가견적부터</sub> | <sub>`input에 파일 넣었어. 공수 HTML 뽑아줘`</sub> | <sub>견적 · 타입 B 공수산정 리포트</sub> |
| <sub>고객 제출용 공수산정안</sub> | <sub>`이 건 공수산정안 제출본으로 만들어줘`</sub> | <sub>견적 · 타입 C(v1.0)</sub> |
| <sub>IA만 필요</sub> | <sub>`이 사이트 IA 정보구조도 만들어줘`</sub> | <sub>견적 · 타입 A</sub> |
| <sub>착수 배포 · 범위 합의용</sub> | <sub>`이 자료로 기초 PRD 만들어줘`</sub> | <sub>견적 · 타입 D 기초 PRD(RRD)</sub> |
| <sub>고객 답변 · 견적서 반영</sub> | <sub>`회의록 반영해서 업데이트해줘`</sub> | <sub>견적 · `STATE.md` 먼저 → 바뀐 부분만 · 버전 +0.1</sub> |
| <sub>가견적 뒤 본 제안 착수</sub> | <sub>`이 RFP로 제안서 만들어줘`</sub> | <sub>제안 · S1부터(같은 사업의 가견적 자산을 입력으로 이어받음)</sub> |
| <sub>분석 보고서만 먼저</sub> | <sub>`RFP 분석 보고서만 뽑아줘`</sub> | <sub>제안 · S1 분석 보고서 HTML</sub> |
| <sub>임원 보고 뒤 피드백</sub> | <sub>`임원 보고 회의록이야, 반영해줘`</sub> | <sub>제안 · 피드백 대장 → 덱 v0.n + 변경분 HTML</sub> |
| <sub>제출 직전</sub> | <sub>`제출용 PDF랑 발표용 뽑아줘`</sub> | <sub>제안 · 제출본 v1.0 · 제출 전 점검표</sub> |
| <sub>계약 뒤 추가 투입</sub> | <sub>`추가 투입공수 산정안이랑 근거 만들어줘`</sub> | <sub>견적 · 타입 B 변형</sub> |
- 트랙별 요청 · 예시 대화 전체 = [`README-estimate.md`](README-estimate.md) · [`README-proposal.md`](README-proposal.md) · 견적 대화 흐름 = `사용자가이드.html`

## 영업 흐름 — 가견적 → 제안

```
RFI · RFP ─▶ [견적] 분석 · IA · 산정 단위 ─[GATE 공수]─▶ 공수산정 리포트 · 제출용 공수산정안 · 기초 PRD
                 │ STATE.md (확정 · 확인 필요 · 전제 · 공수 정본)          │ 고객 질의 회신 → 업데이트
                 ▼                                                         ▼
본 제안 ─▶ [제안] S1 분석 ─▶ S2 컨셉[GATE ①] ─▶ S3 목차[GATE ②] ─▶ S4 추출 ─▶ S5·S6 피드백[GATE ③] ─▶ S7 제출본
                 ▲ 같은 _workspace/{프로젝트} · STATE.md 이어 쓰기         │ 범위 · 공수 변경 → 견적 STATE.md 먼저
                 └─────────────────────────────────────────────────────────┘
```

| <div align="center"><sub>연계 규칙</sub></div> | <sub>내용</sub> |
|:---|:---:|
| <sub>작업 폴더</sub> | <sub>같은 사업 = `_workspace/{클라이언트}-{주제}/` 하나. 트랙별 파일 이름은 겹치지 않음</sub> |
| <sub>지속 상태</sub> | <sub>`STATE.md` — 견적 트랙이 만들고 제안 트랙이 이어 씀(GATE 승인 · 제출 조건 = DEC, 질의 회신 = Q)</sub> |
| <sub>입력 이어받기</sub> | <sub>제안 S1이 가견적의 요건 항목화 · 사이트 IA 실측 · OPEN 질문 · 인테이크 답을 그대로 사용, 같은 질문 반복 금지</sub> |
| <sub>공수 정본</sub> | <sub>투입공수 · 일정 · 인력 = 견적 트랙 `STATE.md` 공수 정본. 제안 중 변경 → 견적 트랙에서 먼저 고친 뒤 덱 반영(3자 일치)</sub> |
- 정본 = [`ORCHESTRATOR.md`](ORCHESTRATOR.md) 「연계」

## 문서 지도

| <div align="center"><sub>파일</sub></div> | <sub>역할</sub> |
|:---|:---:|
| <sub>`CLAUDE.md`</sub> | <sub>동작 규칙 — 트랙 판별 · 연계 · 공통 규칙 · 민감자료 정책 · 두 트랙 규칙 (자동 로딩)</sub> |
| <sub>`ORCHESTRATOR.md`</sub> | <sub>라우터 — 트랙 판별 표 · 프로젝트 폴더 · 가견적 → 제안 연계 · 일괄 점검 분기</sub> |
| <sub>`ORCHESTRATOR-proposal.md`</sub> | <sub>제안 트랙 파이프라인 정본 — S1–S7 · GATE ①②③ · 파일 네이밍 · 차수와 버전</sub> |
| <sub>`ORCHESTRATOR-estimate.md`</sub> | <sub>견적 트랙 파이프라인 정본 — 타입 A–D · Phase 0–7 · 업데이트 프로토콜 · corpus</sub> |
| <sub>`README-proposal.md` · `README-estimate.md`</sub> | <sub>트랙별 상세 개요 · 단계 설명 · 예시 대화(통합 전 README 본문)</sub> |
| <sub>`사용자가이드.html`</sub> | <sub>견적 트랙 대화 흐름 가이드</sub> |

## 폴더 구성

```
agent/proposal/
├── CLAUDE.md · ORCHESTRATOR.md · README.md      # 통합 규칙 · 라우터 · 개요(이 문서)
├── ORCHESTRATOR-proposal.md · README-proposal.md # 제안 트랙 정본 · 상세
├── ORCHESTRATOR-estimate.md · README-estimate.md # 견적 트랙 정본 · 상세
├── 사용자가이드.html                              # 견적 트랙 대화 흐름
├── agents/
│   ├── (제안) rfp-analyst · ux-strategist · concept-planner · structure-validator · reference-collector
│   │         slide-builder · feedback-integrator · release-packager · qa
│   └── (견적) analyst · site-analyst · architect · solution-architect · persona-review · builder
│             feedback-curator · estimate-qa
├── references/                                   # 두 트랙 기준 문서(목록 = 트랙별 README 「폴더 구성」)
├── deck-references/                              # (제안) 매주 토 09:30 클라우드 예약 학습
├── template/
│   ├── (제안) base_template.html(1280×720) · deck_1600_* · slide-tokens.css · rfp_report_template
│   └── (견적) estimate_base_template.html(검산본 레거시) · house-style.css · diagrams.css · 로고 png
├── scripts/
│   ├── check_all.py                              # 일괄 점검 분기(--track · 자동 판별)
│   ├── (제안) check_all_proposal · check_style.pl · check_slides · diff_deck.pl · deck_edit 외
│   └── (견적) check_all_estimate · build_report · inline_css · check_classes · check_consistency · check_leak · corpus 외
├── examples/INDEX.md                             # 두 트랙 샘플 인덱스(실물은 대부분 로컬 전용)
├── .env.example                                  # (견적) corpus 연결 — .env 는 깃 제외
├── .claude/skills/                               # sync-skills · mods 설치 생성물 (깃 제외)
└── input/ · _workspace/ · output/                # 프로젝트별 (깃 제외)
```

## 준비 (처음 한 번)

- 제안 트랙 = [`README-proposal.md`](README-proposal.md) 「준비」(sync-skills · perl · Python · im-not-ai 플러그인)
- 견적 트랙 = [`README-estimate.md`](README-estimate.md) 「준비」(Python 3 · corpus `.env` · 커밋 차단 훅)
- 리포 루트에서 `./sync-skills.ps1`(Windows) 또는 `bash ./sync-skills.sh` — 스킬 4종과 `mods/dy-harness`를 이 폴더 `.claude/skills/`에 설치

## 릴리즈노트

| <div align="center"><sub>요약내용</sub><img width="1" height="1"></div> | <sub>업데이트 일자</sub><img width="1" height="1"> | <sub>소유자</sub><img width="45" height="1"> |
|:---|:---:|:---:|
| <sub>보안 점검 반영 — 1600 덱 템플릿(`deck_1600_template.html`) 메시지 수신을 덱 안 iframe이 보낸 이동 키 8종으로 한정(다른 창이 보낸 메시지로 장이 넘어가던 문제 차단 · CodeQL js/missing-origin-check), 헤드리스 크롬으로 키보드 · iframe 이동 유지 확인, 사내 GitLab 주소를 자리 표시로 일반화(`README` · `README-estimate` · `.env.example`)</sub> | <sub>2026.12.24</sub> | <sub>김단영</sub> |
| <sub>제안서 5차 학습 — 협력사 선정 제안서 작업 중 판(69장)의 `<head>` 수정 이력 298줄 · 쪽 렌더 · 장별 텍스트 분석. 협력사 선정형 골격(`skeleton-bid` §5-8 · 선정 기준 축이 장을 이끄는 구조) · 장표 유형 14행 · 학습 범위 · 점검 14항목(`slide-quality-bar`), 강조 구절 · 부정 대비 → 범위(⑧) · 라벨 · 태그 · 영문 층위 · 사례 장 명사구(`writing-style`), A4 비율 골격 · 협력사 도식 · 틀 15종 · 구획 수단 하나 · 명도 단계 등급 · 같은 장 반복 수정 수렴 방향 · 직각 3D 명도형 관찰(`slide-layout-guide` §1 · §2-10 · §4 · §5-2), `check_slides.py --release`에 임시 수치 · CSS로 숨긴 문장 · 삭제 기록 스타일 블록 점검, `check_style.pl` [주의]에 결론 상투 동사 · 「~을 기반으로」 추가. 확인 대기 4건(결론 바 합니다체 · 영문 라벨 · 출처 각주 · 직각 3D 명도형)</sub> | <sub>2026.12.18</sub> | <sub>김단영</sub> |
| <sub>발표본 확인 대기 3건 결정 반영 — 3D 인물 그림 · 생성형 인물 사진 간지 = 제출본 · 발표본 모두 허용(`slide-quality-bar.md` §2 아이콘 · 사진 줄), 헤드라인 = 명사형 유지(`writing-style.md` §3-3), 밝은 3D 아이콘형 = 하우스 기본 덱 선택지 추가(`slide-layout-guide.md` §4-4 · `slide-builder` 0-1 · `design-system` · `deck-dark-style-guide` 골격 선택지 연결)</sub> | <sub>2026.12.09</sub> | <sub>김단영</sub> |
| <sub>발표본(PT) 학습 — 구축 제안 PT 발표본 56장(이미지 PDF)을 쪽 이미지로 판독해 제출 요약서 52장과 쪽마다 대조. `skeleton-bid.md` §5-7 요약서 → 발표 재구성 골격(장 간지 · 과제 간지 · 과제 아이콘 체계 · 빼는 것 · 더하는 것), `writing-style.md` §3-3 발표 문장 변환 10유형, `slide-layout-guide.md` §2-9 표 → 도식 38종, `slide-quality-bar.md` §0 · §1 · §5(재구성형 발표본 점검 3줄) · `release-packager` 발표용 파생본 분기, `deck-references` R-0035 새 줄 49개(원문 겹침 0)</sub> | <sub>2026.12.08</sub> | <sub>김단영</sub> |
| <sub>다크 일러스트형 덱 양식 추가 — 발표용 사전제언 덱(33장)을 쪽 이미지 · CSS · 스크립트까지 실측해 골격 `template/deck_1600_dark_template.html`(1600×900 · 어두운 한 톤 바탕 · 포인트 1색 7토큰 · 흰 모형풍 그림 자리 · 화면 틀 칸 상태 4종 · 발표자 노트/타이머 · 견본 D01–D11)과 스타일 기록 `references/deck-dark-style-guide.md`(판형 · 색 · 크기 · 그림 · 도식 문법 · 기존 규칙과 다른 곳 · 점검표) 신설. `deck-references` R-0026 새 줄 41개. `CLAUDE.md` · `slide-builder` · `design-system` 골격 선택지에 연결(기본 골격은 그대로)</sub> | <sub>2026.12.03</sub> | <sub>김단영</sub> |
| <sub>**★ 영업 대응 · 사업제안 통합** — `agent/sales-quotes`(Sales & Quotes)를 이 폴더의 **견적 트랙**으로 통합, 제안서 작성 7단계는 **제안 트랙**. 통상 흐름 = 가견적 먼저 → 본 제안. 라우터 `ORCHESTRATOR.md`(트랙 판별 · 가견적 → 제안 연계 · 같은 `_workspace/{프로젝트}` · `STATE.md` 이어 쓰기 · 공수 정본 = 견적 트랙) 신설, 트랙 문서 = `ORCHESTRATOR-proposal.md` · `ORCHESTRATOR-estimate.md` · `README-proposal.md` · `README-estimate.md`, `CLAUDE.md` 하나로 합침(공통 규칙 · 민감자료 정책 공통화 · 두 트랙 동작 규칙 원문 유지), 이름이 겹친 파일 정리(`agents/estimate-qa.md` · `template/estimate_base_template.html` · examples 인덱스 합침), 일괄 점검 분기 `scripts/check_all.py`(`--track` · 자동 판별 → `check_all_proposal.py` · `check_all_estimate.py`), 두 하네스의 input · output · _workspace 프로젝트 폴더 전부 이 폴더로 이동(내용 변경 없음)</sub> | <sub>2026.12.03</sub> | <sub>김단영</sub> |
| <sub>일괄 점검 스크립트 `scripts/check_all.py`(통합 뒤 `scripts/check_all_proposal.py`) 신설 — 파일명 · 수정 이력 · 문체(check_style) · 장표(check_slides) · 변경분(diff_deck)을 한 번에 실행(`--latest` · `--prev auto` · `--ws` · `--round` · `--release`), 마지막 줄 「결과: 통과 / 보완 필요」. `ORCHESTRATOR.md`(통합 뒤 `ORCHESTRATOR-proposal.md`) S4 · S6 · S7과 도구 표 반영, Windows는 Git에 든 perl 자동 탐색. 리포 `mods/dy-harness`(산출물 저장 점검 · 단계 표시 줄 · `/harness-check`) 설치 대상에 포함</sub> | <sub>2026.12.03</sub> | <sub>김단영</sub> |
| <sub>제안서 3차 학습 — B자산운용 홈페이지 재구축 최종본 묶음(제안서 150장 · 요약서 52장 · 인력 프로필 26쪽 · 디자인 컨셉 3종)과 작업본 3판을 장표 코드로 대조. 과제가 장을 끌고 가는 구축형 골격 · 컨소시엄 합본 · 제출 묶음(`skeleton-bid` §5-4–5-6), 사람이 고친 헤드라인 7유형 · 두 절 헤드라인(`writing-style` §3-1 · §3-2), 구축형 도식 27종 · 초안에서 사람이 바꾼 배치(`slide-layout-guide` §2-8 · §5-1), 장표 유형 12종 합격선 · 제출 전 점검(`slide-quality-bar`), RFP 작성 지침 대조표(`release-packager` STEP 1-1), 이전 덱 복제 금지 · PDF에서 깨지는 배경 시험 표(`deck-production-playbook` §1-1 · §7). `check_slides.py` 절 번호 · 숨은 잔재(`--release`) · PDF 배경, `check_style.pl` 조사 · 절대 약속 추가, 락업 골격 구축형 견본 K01–K08, `deck-references` 새 줄 89개. 주간 학습에 원문 겹침 검사 추가(`deckref_tool.py check · overlap` — 덱 문장을 그대로 옮긴 새 줄과 원문을 찾지 못한 덱의 새 줄 차단), 기존 줄 약 100곳을 같은 구조의 다른 말로 교체</sub> | <sub>2026.11.30</sub> | <sub>김단영</sub> |
| <sub>S1 분석 보고서 매거진 타이틀 — PART 구분 면(Primary 짙은 단계 ↔ 밝은 단계 빛 번짐 · PART마다 위치 다르게 · 내용 위아래 가운데 · 큰 로마 숫자), 번호 = PART-섹션 계층(1-1 · 3-1, 머리글 · LNB · 목차 · 본문 참조 §1-4 · 출처 표 일치), 거버닝 근거 불릿(`ul.sub`), 목차 PART 행 강조색 머리글. 골격 「문서 전용」 블록 · `rfp-report-format` §3 · §4 · `rfp-insight-lenses` 넣는 곳 번호 반영</sub> | <sub>2026.11.26</sub> | <sub>김단영</sub> |
| <sub>S1 중점 과제 표기 변경 — 분석 보고서 · `01_rfp.md`에서 `KT-1` 같은 코드 대신 「과제1 - 과제명」. 골격(목차 · LNB · PART Ⅲ 제목 · §5 표 견본 신설) · `rfp-report-format` §3 · §4 검수 · `rfp-analyst` 원칙 반영</sub> | <sub>2026.11.26</sub> | <sub>김단영</sub> |
| <sub>S1 분석 시각 확장 — 내부 제안 준비 브리핑 2건(손해보험사 마케팅 플랫폼 운영 · 앱 · 웹 UX전담반 도급)의 사고 틀을 인사이트 렌즈 12로 정리(`references/rfp-insight-lenses.md`): 사업의 본질 · 관문 판정(참가 자격 해석 시나리오 · 계약 상대방 기준 실적) · RFP 문장 ↔ 속뜻 · 점수가 갈리는 곳(가격 순위 ↔ 비가격 배점 환산 · 고정 조건 밖 차별화) · 경쟁 구도 · 이해상충 · 문서 간 불일치 · 일정 역산 · 통보일 시나리오 · 약속의 계약화 · 운영 실무 리스크 · 가격의 숨은 비용 · 현황 관찰 → 할 일 · 결정 · 질의 · 예상 질문. 보고서 양식 · 구성은 그대로, 결과는 기존 섹션 안에 · `01_rfp.md` 머리 블록 추가(사업의 본질 · 관문 판정 · 고객의 속뜻 · 차별화가 생기는 곳 · 오늘 정할 것 · 렌즈 점검). `rfp-analyst` · `ORCHESTRATOR` · `rfp-report-format` §3 · §4 · `concept-planner` 반영</sub> | <sub>2026.11.25</sub> | <sub>김단영</sub> |
| <sub>제안서 레퍼런스 주간 학습 신설 — 드라이브 `! 사업제안&견적`(제외 `00. 공수 및 영업대응, 기타`)의 제안서를 매주 토 09:30 클라우드 예약 작업(Opus 5.5 · Google Drive 커넥터, 노트북 · Orca 무관)이 읽어 문장 표현 · 도식 · 인포그래픽 · 디자인 요소를 `deck-references/`(expressions · diagrams · infographics · design-elements · sources)에 쌓음. 절차 정본 `deck-references/ROUTINE.md`, 도구 `scripts/deckref_tool.py`(드라이브 읽기 결과 정리 · 학습 상태 · 공개 금지 패턴 점검 · 커밋 · 공유 반영), 학습 상태 `_state.json`은 공유 미러 제외. 작업 시작(Phase 0) · S2 컨셉 · S3 도식 후보 · S4 레이아웃 · qa 쏠림 점검에 연결, 형식 예시 4건 수동 학습</sub> | <sub>2026.11.20</sub> | <sub>김단영</sub> |
| <sub>im-not-ai 1차 윤문 단계 신설 — 분석을 거쳐 쓴 제안서 문구(S4 초안 · S6 반영 장표)에 외부 스킬 im-not-ai(`humanize-korean`)를 먼저 걸어 AI 티를 걷고, 그 위에 하우스 문체(`writing-style.md` · `check_style.pl`)를 2차로 거는 순서로 변경. 절차 · 제안서 보존 지침 블록 · 어긋날 때 처리 · 폴백(`references/antiai-pass.md`), 장표 문구 추출 · 줄마다 검증 반영 스크립트(`scripts/antiai_units.py` — 04_content.md · 덱 HTML 둘 다, 표식 · 수치 · 영문 · ㅁ 어미 · 확정 문장 자동 원문 유지, 전 · 후 표 생성) 추가, slide-builder · qa · ORCHESTRATOR · CLAUDE.md · writing-style 연결</sub> | <sub>2026.11.20</sub> | <sub>김단영</sub> |
| <sub>용어의 표현 · 장표 도식 지침 신설 — A자산운용 ETF 플랫폼 제안서 im-not-ai 윤문 시험 47줄로 문체 지침에 「용어의 표현」 절 추가(문장 서술어는 쉬운 동사 · 항목 끝은 한자어 명사 · 본문 연결어미 뒤 쉼표 삭제, 전 · 후 표 10줄 · 어미 변환 20줄), `check_style.pl`에 ㅁ 어미(만듦 · 다시 씀 · 찾기 어려움)와 「표현」 [주의] 추가. ETF 플랫폼 취합본 91장 · 사용자 수정 이력 121건에서 장표 도식 · 레이아웃 지침(`references/slide-layout-guide.md` — 내용 성격별 도식 33종 · 장표 골격 · 화면 예시 · 면/선/색 · 피드백 교정표) 신설, 강조선 금지 · 강조 면 블랙 · 청록 AI 한정을 디자인 시스템 · 품질 기준에 반영, 로고 락업형 1600×900 골격(`template/deck_1600_lockup_template.html`) 추가, 덱 도구가 락업형 헤더를 읽도록 보강</sub> | <sub>2026.11.20</sub> | <sub>김단영</sub> |
| <sub>제안서 학습 시각 확인 — 최종 PDF 13건(2025.06–2026.11)을 쪽 이미지로 그려 시각 합격선 보강: 스톡 사진 표지 · 간지 · 맺음, 인물 일러스트 · 아바타 잔존, 영문 슬로건 사진 장 · 인증서 월, 사례 1건 1쪽 목업 나열, 팔레트 사례 · 디자인 시안 장 색 예외(`slide-quality-bar.md` §2 · §3). 견적 PDF 숨은 비율 셀 · Figma PDF 뷰어 점검 추가(§5), A건설 쪽수 136쪽 정정(§0), 쪽 이미지 렌더링 방법(§6)</sub> | <sub>2026.11.17</sub> | <sub>김단영</sub> |
| <sub>제안서 2차 학습 — 드라이브 `! 사업제안&견적` 31건 · 문서 1,182건(작업본 · 회의록 · 사용자 작성 md · 견적 · 공수산정서 포함) 전수 읽기. 역할 · 장 순서 판정(강제 목차 = RFP 순서, 그 밖 스토리 순서 + 조견표)과 변형 골격 3종(현 수행사 재입찰 · 운영 AX 배치 · 협력사 참여형, `skeleton-bid.md` §0 · §5), 대표 컨셉 2층 · 수위 · 맺음 점층 · 발표 대본(`writing-style.md` §6 · §8), AI 초안 채택 기준 · RFP 문체 조항 · 「자사」 · 관찰 원문 승계 · 구조 원인 · 약속 범위 한정, 새 덱 유형 3종 · 시기별 말투 변화 · 견적서 점검표 · 3자 일치 · B손보 용어 사례 정정 · A정유 기준 범위 한정(`slide-quality-bar.md`), S1 RFP 문체 조항 · 핵심 용어표(`rfp-analyst.md`), 견적형 단가 근거 · 환산 일수(`section-prompts.md`), `check_style.pl` 작업 흔적 · 미완결 조사 · 부사 끝 · 수치 주장 · RFP 감점 표현 점검 추가</sub> | <sub>2026.11.16</sub> | <sub>김단영</sub> |
| <sub>README 전면 개편 — 목적 · 넣는 것 · 산출물 형태 · 요청 예시 · 진행 단계 순으로 재구성, 릴리즈노트 맨 아래로 이동</sub> | <sub>2026.11.13</sub> | <sub>김단영</sub> |
| <sub>장표 품질 기준 신설 — 드라이브 `! 사업제안&견적` 최종 제출본 12건(A손보 2027 · A정유를 기준으로 B손보 · A지주 그룹 플랫폼 · B공제 · A여행사 · A건설 · A공제 · A항공 · A전자 온라인몰 · C그룹 IT사)을 장표 단위로 읽고 `references/slide-quality-bar.md`로 정리: ① 덱 유형별 골격 · 분량(경쟁입찰 운영 · 구축 / 평가 목차 지정형 / 제언서 RFI 응답형 · 피치형 / 견적형 / 발표 요약본) ② 장표 한 장의 해부(헤더 · 태그라인 · 거버닝 · 리드 · 근거 캡션 · 결론 바 · ※ 단서 · 그룹마다 강조 1개) ③ 장표 유형 30여 종의 레이아웃 · 반드시 들어갈 내용 · 불합격 예 ④ 잘 쓴 문장 · 버릴 문장 ⑤ 완성도 점검표(수치 일치 · 콜아웃 번호 · 명칭 통일 · 스토리 회수). `writing-style.md` §5에 반례 5종(「~을 통한 ~ 확보」 · 최상급 · 인칭 · 반복 · 띄어쓰기), `check_style.pl` [주의] 확장, slide-builder 자기검증 · qa 체크리스트 · `CLAUDE.md` 3-1 · `ORCHESTRATOR.md` S4 · `skeleton-bid.md` §3 연결. 드라이브 폴더 번호 변경에 맞춰 기준 덱 경로를 이름 기준으로</sub> | <sub>2026.11.13</sub> | <sub>김단영</sub> |
| <sub>S1 분석 보고서 양식 표준화 + 고객사 CI 기본 적용 — A자산운용 ETF 플랫폼 v0.3 보고서를 기준본으로 골격(`template/rfp_report_template.html`)과 작성 규칙(`references/rfp-report-format.md`) 신설: PART Ⅰ RFP 분석 · Ⅱ 현황 · 시장 · Ⅲ 중점 과제 심층 · Ⅳ 제안 전략 · 실행 초안, LNB 2단 · 기본 그래프(D-day · 작업 간트 · 배점 · 시장 추이 · 로드맵 · 지면 배분)와 같은 수치 표. HTML 산출물(보고서 · 덱 · 변경분)은 고객사 로고 Primary 컬러를 기본 적용 — 대표 사이트 · 로고 확인 → 미확인 · 후보 복수면 먼저 질문 → Primary 실측 → 추출 전 한 줄 확인. `CLAUDE.md` ③ · `ORCHESTRATOR.md` · `rfp-analyst` · `design-system.md` · `slide-tokens.css` · `qa` 반영</sub> | <sub>2026.11.11</sub> | <sub>김단영</sub> |
| <sub>작업단계 7단계 재편 + README 전면 보강 — ① RFP 분석 · 리서치(제안 키워드 · 방향성) ② 컨셉 · 스토리텔링 ③ 목차(페이지별 삽입내용) ④ 초안 · 1차 추출 ⑤ 피드백 반영 ⑥ 2차 추출 + 변경분 HTML ⑦ 최종본. 컨셉 승인 후 목차로 넘어가는 경쟁입찰형 골격을 기본으로(`references/skeleton-bid.md`), 견적형은 유지. 에이전트 4종 신설(`concept-planner` · `reference-collector` · `feedback-integrator` · `release-packager`), 문체 공통지침(`references/writing-style.md` · 기준 덱 = A손보 2027 발표본), 문체 점검 · 변경분 비교 스크립트(`check_style.pl` · `diff_deck.pl`), 차수 폴더(`r{n}/`)와 버전 연결, 산출물 파일명을 전역 규칙으로 통일. README는 처음 쓰는 사람 기준으로 배경 · 활용 목적 · 용어 · 단계별 설명 · 예시 대화 · 자주 묻는 질문 추가. 문체: 거버닝 메시지는 명사구가 기본이고 약속형(~하겠습니다)은 일부 허용하는 예외로 확정, 기준 덱(A손보) 예문은 지침에 그대로 유지</sub> | <sub>2026.11.10</sub> | <sub>김단영</sub> |
| <sub>HTML 문서 외부링크 규칙 추가(`CLAUDE.md` 5a) — 출처뿐 아니라 본문 고유명사(사이트 · 서비스 · 기관 · 도구)도 `a.ext`로 연결, 아이콘은 텍스트 우측 끝 블랙 라인(정본 §22), URL 열림 검증 · 링크 전후 화면 텍스트 동일 검수. `rfp-analyst` · `qa` 에이전트 반영 (A자산운용 ETF 플랫폼 RFP 분석 보고서에 적용)</sub> | <sub>2026.11.10</sub> | <sub>김단영</sub> |
| <sub>HTML 최종본 모드 추가 — 착수 시 실제 제작 포맷(HTML 제출본 vs PPT/Figma)·작업 사이즈(장표 규격) 확인, 1600×900 골격(`template/deck_1600_template.html`), 덱 제작 플레이북(`references/deck-production-playbook.md`), 덱 편집·피그마 벡터 취합·렌더·목차 스크립트 5종, check_slides 덱 점검 확장 (A정유 제안 실전 반영)</sub> | <sub>2026.09.11</sub> | <sub>김단영</sub> |
| <sub>input 폴더 깃 추적 제외 (기업 민감정보 보호)</sub> | <sub>2026.07.15</sub> | <sub>김단영</sub> |
| <sub>최초 등록 — 제안서 작성 파이프라인 (모노레포 재배치)</sub> | <sub>2026.07.07</sub> | <sub>김단영</sub> |

## 변경 이력 (견적 트랙 · 옛 Sales & Quotes)

| <div align="center"><sub>날짜</sub></div> | <sub>변경</sub> | <sub>사유</sub> |
|:---|:---:|:---:|
| <sub>2026.12.03</sub> | <sub>**★ `agent/proposal`로 통합** — 이 하네스는 `agent/proposal`의 견적 트랙이 됨. 규칙 · 학습 내용 · 산출물 그대로, 파일 이름만 정리(`ORCHESTRATOR-estimate.md` · `README-estimate.md` · `agents/estimate-qa.md` · `template/estimate_base_template.html` · `scripts/check_all_estimate.py`), `CLAUDE.md`는 통합 `CLAUDE.md`의 「견적 트랙」 · 「공통 규칙」 · 「민감자료 정책」으로, examples 인덱스는 통합 `examples/INDEX.md`로. 가견적 → 제안 연계(같은 `_workspace/{프로젝트}` · `STATE.md` 이어 쓰기 · 공수 정본 = 견적 트랙) 신설</sub> | <sub>통상 가견적을 먼저 제출하고 본 제안에 착수하는 흐름이라 두 하네스의 연관이 깊음(오너 지시 「하나로 합쳐줘」)</sub> |
| <sub>2026.12.03</sub> | <sub>일괄 점검 `scripts/check_all.py`(통합 뒤 `scripts/check_all_estimate.py`) 신설 — 파일명 · 수정 이력 · 발명 클래스 · 샘플 유출 · 스타일 주입(마커 미치환 · 정의 없는 CSS 변수 · 중괄호 균형 · 물결표) · 옛 수치 잔존(`--old`) · 검산(`--calc`) · `STATE.md` 미답 질문 수를 한 번에 실행. `ORCHESTRATOR.md` 렌더 2경로 · 업데이트 프로토콜 5단계 · `agents/qa.md`(통합 뒤 `ORCHESTRATOR-estimate.md` · `agents/estimate-qa.md`) 반영. 리포 `mods/dy-harness`(산출물 저장 점검 · 단계 표시 줄 · `/harness-check`) 설치 대상에 포함</sub> | <sub>렌더 뒤 · 갱신 뒤 점검 명령을 한 번으로 줄이는 Code Mode · mods 적용(오너 지시)</sub> |
| <sub>2026.11.30</sub> | <sub>문서형 도식 색 수정 — `diagrams.css`에 색 기본값을 넣어 문서형에서도 연결선 · 협력 원 표시, 강조색은 컬러 3종의 Primary를 따라감(검산본 모양 변화 없음) / 스타일 기준 지시 통일 — examples · `--brand` 기준 문장을 전역 정본 문서형 · 컬러 3종 기준으로 정리 / 타입 D 인테이크에 정본 입력 파일 · AS-IS 실측 가능 여부 추가</sub> | <sub>통합 뒤 점검에서 확인 — 정본 CSS에 없는 색 변수 때문에 문서형 도식이 깨지고, 옛 양식을 따르라는 문장이 남아 있던 문제</sub> |
| <sub>2026.11.30</sub> | <sub>개념도 코드 이름 일반화 — 색 그룹 `core` · `partner` · `external` · `infra`, 색 변수 `--eco-black` · `--eco-dark` · `--eco-deep`. 옛 이름을 쓴 spec · 빌더 · HTML은 `eco_names.py`가 자동 변환(모양 변화 없음)</sub> | <sub>특정 사례에서 따온 코드 이름의 일반화(오너 지시)</sub> |
| <sub>2026.11.30</sub> | <sub>**★ `agent/prd` 통합** — 타입 D 기초 PRD(RRD) · `STATE.md` 업데이트 절차 · 산정 단위 확인(`02a_units.md`) 편입, `references/rrd-spec.md` · `state-template.md` 신설 / 최근 작업 기준 현재 양식 `report-spec.md` §1-2 신설 / 렌더 기본 = 전역 정본 문서형, `build_report.py`는 검산 전용 / 입출력 폴더 `input-{YYMMDD}_{사업명}` · 파일명 `업무명-문서명-버전-작성일자`로 통일</sub> | <sub>공수산정 하네스가 둘(prd · sales-quotes)로 나뉘어 규칙이 서로 다르고, 문서의 렌더 기본값 · 파일명이 최근 실제 작업과 어긋나 생긴 혼동 정리(오너 지시)</sub> |
| <sub>2026.11.30</sub> | <sub>`report-spec.md` 작성 표기 범위 확대 — 회사명 표기(개인명 미표기)를 타입 C 한정에서 고객 · 주관사 발송본 전체로, 소스 author meta는 유지</sub> | <sub>발송본 헤더의 개인명 표기 수정 지시(오너 확정)</sub> |
| <sub>2026.11.19</sub> | <sub>이름 변경 — `harness_st-etribe` → **Sales & Quotes**(폴더 `agent/sales-quotes/`), 사용자 가이드 · 연계 하네스(prd · proposal) · 민감자료 정책 경로 갱신</sub> | <sub>하네스 이름을 영업 · 견적 용도로 정리(오너 지시)</sub> |
| <sub>2026.11.27</sub> | <sub>`inline_css.py`에 정본 마커 `/*__HOUSE_STYLE_DOC__*/` 추가 — 로컬 설치 정본 `~/.claude/house-style/house-style.css`(→ 리포 `global-house-style`) 주입, 수기 렌더 골격 = 정본 문서형(topbar · lnb · cover · toc). `template/house-style.css` 마커는 build_report.py 레거시 전용으로 유지</sub> | <sub>건설사 앱 추가공수 산정 근거가 template/ 구세대 사본(11-16 컬러 토큰 · 11-26 매거진 타이틀 미반영)으로 렌더되어 「예전 버전」으로 보인 사고(오너 지적)</sub> |
| <sub>2026.11.17</sub> | <sub>공수 방법론 §12 산정 함정 12 추가 — 견적 PDF 숨은 비율 셀(EQ 엑셀 상세내역 상단 흰 글자 · 인쇄 영역 안)을 인쇄 영역 밖으로 옮기고 `pdftotext`로 0 확인</sub> | <sub>제안 하네스 시각 확인에서 이트라이브 견적 PDF 46건 중 38건의 텍스트 층에 특급 · 고급 이하 제안단가 비율 잔존 확인</sub> |
| <sub>2026.11.16</sub> | <sub>공수 방법론 §12 산정 함정 4건 추가 — 1 M/M 환산 20.8일 고정 · 정본 → 제출 견적 압축 시 항목별 브리지 기록 · 고객본은 월별 × 등급 표만 · AI 공수표는 총괄 = 상세 = 월별표 검증 전 정본 제외, §13에 제안서 인력 장 = 제출 견적 = 정본 3자 일치 점검</sub> | <sub>드라이브 견적 · 공수산정서 전수 학습(제안 하네스 2차 학습)에서 환산 일수 20 · 20.8 · 21 · 22 혼재, 사유 없는 압축(174 → 121 M/M 등), 제안서 ↔ 견적 불일치(A정유) 확인</sub> |
| <sub>2026.11.13</sub> | <sub>README 전면 개편 — 목적 · 넣는 것 · 산출물 형태 · 요청 예시 · 진행 단계 순으로 재구성, 변경 이력 맨 아래로 이동</sub> | <sub>README만 읽고 사용법을 이해하도록(오너 지시)</sub> |
| <sub>2026.09.03</sub> | <sub>**★ 민감자료 정책 명문화**(CLAUDE.md): 추적 금지·재활용 금지·외부 반출 금지 3원칙 + `examples/*.html` git 미추적(.gitignore) + `scripts/check_leak.py`(샘플 고객 토큰 잔존 0건, qa 게이트) + 부모 저장소 `.githooks/pre-commit`(input/output/_workspace/examples 스테이징 차단)</sub> | <sub>하네스를 `dykim-claude-agents-skills/agent/`로 이동하며 과거 고객 완성본이 저장소에 올라간 사고 정정. 기존 자료는 샘플로만 쓰고 다른 문서에 재사용·적용 금지(오너 지시)</sub> |
| <sub>2026.06.11</sub> | <sub>초기 구성(에이전트4·레퍼런스5·템플릿3)</sub> | <sub>신규 구축</sub> |
| <sub>2026.06.11</sub> | <sub>도식화 범위 추가(개념도+AWS 인프라)</sub> | <sub>078 C레저 산출물 참고 요청</sub> |
| <sub>2026.06.11</sub> | <sub>`effort-estimation-methodology.md` 추가(레퍼런스6) + architect 연결</sub> | <sub>공수 산정 판단(측정단위·재스킨·재사용 비대칭·경계·함정13) 미문서화 빈칸 보강</sub> |
| <sub>2026.06.11</sub> | <sub>시운전(A대학 사업) 4단계 완주 + qa가 phantom +4.0(29.0/33.0 불일치) 적발</sub> | <sub>하네스 검증</sub> |
| <sub>2026.06.11</sub> | <sub>CSS 스크립트 주입(`scripts/inline_css.py`) + base_template 마커화 + builder.md "CSS 직접작성 금지·도식 기본포함"</sub> | <sub>빌더가 CSS를 일부만 재작성해 디자인 드리프트(135→104 셀렉터)·도식 생략한 결함 교정</sub> |
| <sub>2026.06.11</sub> | <sub>`report-spec.md` 추가(생성 규칙 정본: 입력계약·6표·정합 a-h·4변형) + consistency-checklist를 a-h로 교체 + architect 자기검증</sub> | <sub>타 세션 실전 명세 흡수</sub> |
| <sub>2026.06.11</sub> | <sub>워크스페이스 루트 `CLAUDE.md`에 하네스 트리거 규칙 등록(요건문서→파이프라인, 콜드메뉴 금지)</sub> | <sub>works 하위 어느 폴더에서 띄워도 자동 인식되게(078에서 미작동 문제 해결)</sub> |
| <sub>2026.06.11</sub> | <sub>**배포 패키징**: 루트 `CLAUDE.md`(현관문) + `input/`·`output/`·`.gitignore` + 상대경로 이식성 확인</sub> | <sub>git 배포 모델 확정(폴더 clone→그 폴더에서 Claude Code 실행)</sub> |
| <sub>2026.06.11</sub> | <sub>`examples/` few-shot 라이브러리 추가(과거 완성본 4종 + INDEX)</sub> | <sub>스타일·도식·산정 보정 참고. 사내 전용(고객 데이터 포함)</sub> |
| <sub>2026.06.11</sub> | <sub>**corpus 집단기억** 추가(`corpus/`·`scripts/corpus.py`·`.env`) — 산출물 누적, 유사 선례 검색-증강, qa PASS 시 자동 push</sub> | <sub>팀이 쓸수록 데이터 축적→유사 건 일관성↑. 구조 B(1 repo), 인증 공용토큰(.env gitignored)</sub> |
| <sub>2026.06.11</sub> | <sub>GitLab 배포: 사내 GitLab 프로젝트. **브랜치 2개 — `etribe`(도구 코드, clone 대상) / `corpus`(데이터, orphan)**. main은 protected(미사용)</sub> | <sub>도구·데이터 분리</sub> |
| <sub>2026.06.11</sub> | <sub>builder "클래스 발명 금지" 규칙 + `scripts/check_classes.py` orphan-class 가드(qa (i))</sub> | <sub>C레저 v1.0이 발명 클래스(.d1-no/.d2-chip 정의0·사용26)로 평문 깨짐 → 재발 차단</sub> |
| <sub>2026.06.11</sub> | <sub>**corpus를 별도 `corpus` 브랜치로 분리**(etribe=코드/corpus=데이터). corpus.py가 gitignored `.corpus/`에 클론·commit·push</sub> | <sub>도구 브랜치가 산출물 커밋으로 더러워지지 않게. 저장→push→검색 end-to-end 검증 완료</sub> |
| <sub>2026.06.11</sub> | <sub>**IA 추출 고도화**: `scripts/ia_extract.py`(메가패널 정본·탭/그룹/외부 type·page/view 이중카운트·footer·로그인·경계bleed 섹션비율 dedup) + `ia-extraction-upgrade.md`(오류7·규칙·스키마) + site-ia-extraction/analyst/methodology/report-spec 연결</sub> | <sub>슬림 nav만 긁어 3뎁스·footer·회원도메인 누락, 분리페이지 합침/탭 쪼갬으로 공수 오차. A정유 검증(page74/view76)</sub> |
| <sub>2026.06.11</sub> | <sub>KB 방법론 이식(독립): playbook 2종(요건누락·공수5축검증) + corpus 피드백 루프(`corpus.py feedback`, 실제공수→과소산정 경고) + frontmatter 스키마·confidence/데이터갭</sub> | <sub>사내 KB·운영하네스 분석 차용. 쓸수록 산정 정확도 누적</sub> |
| <sub>2026.06.11</sub> | <sub>인테이크(정성 신호: 기획염려·디자인레벨→공수 가중) + 모델 티어링(builder·qa→sonnet) + solution-architect 분리해 architect와 병렬</sub> | <sub>UX·비용·속도 동시 개선</sub> |
| <sub>2026.06.11</sub> | <sub>analyst 분리(site-analyst sonnet, 사이트 IA 병렬) + 에이전트별 ref 화이트리스트</sub> | <sub>앞단 병렬·토큰 절감</sub> |
| <sub>2026.06.11</sub> | <sub>**v1.1 시운전(C레저) GREEN** + 잠복결함 수정: `check_consistency.py`를 특정 프로젝트 수치 하드코딩→**실제 표 파싱 범용**으로 재작성 · `check_classes.py` `<script>`제외(JS 거짓양성) · base_template `.hero-grid` · diagrams.css `.pub/.designv` 보강</sub> | <sub>qa 스크립트가 SDN전용 일회용이라 타 프로젝트 검증 불가했던 것 적발·수정. 43.0 정합 PASS·발명클래스 0</sub> |
| <sub>2026.06.12</sub> | <sub>**★ diagrams.css 미닫힌 `}` 수정(도식 깨짐 진짜 원인)** + `inline_css.py` 중괄호 균형 가드</sub> | <sub>078 추출 시 `@media` 닫는 `}` 1개 누락 → 뒤 AWS CSS 전체 파싱 붕괴 → 인프라 평면화(처음부터). Playwright 런타임 검증으로 `.aws-row` block→flex 확인. 클래스명/숫자 체크로는 못 잡던 CSS 파싱 오류라 빌드시 균형 가드 추가</sub> |
| <sub>2026.06.12</sub> | <sub>레이아웃 구조 고정(base_template `.layout/.sidebar`) + builder 인라인 override 금지 + `.pub/.designv` house-style로 이전</sub> | <sub>폭·타이틀이 즉흥 인라인으로 어긋남. A상조 다이렉트 RFP end-to-end 검증 통과</sub> |
| <sub>2026.06.12</sub> | <sub>**산정 독립성**: 세션/메모리의 다른 프로젝트·수작업 수치 비교·앵커 금지, 참고원은 corpus KB뿐</sub> | <sub>추론값+근거코멘트→사용자 확인. 과거 수치 수렴 비교는 순환·편향</sub> |
| <sub>2026.06.12</sub> | <sub>**IA 표 룰(운영 피드백)**: 1노드=1row(·/쉼표 통합 금지·전 대메뉴 동일) + `.effort-table fixed`+colgroup+word-break:keep-all</sub> | <sub>별도 사이트에서 일부 대메뉴만 펼치고 일부 통합·한글 컬럼 글자깨짐</sub> |
| <sub>2026.06.12</sub> | <sub>**★ 스크립트 결정적 렌더 `build_report.py`(Phase 1-4)**: 구조화 JSON→HTML(레이아웃·IA표 1노드=1행·월별표 합계계산·영역별·간트·핵심요약·CSS·팔레트). 정합·구조·스타일을 코드가 보장</sub> | <sub>builder(LLM) 반복 사고(클래스발명·도식깨짐·레이아웃·phantom) 원천 차단. A상조 다이렉트 9섹션 렌더·정합16검사0·런타임 GREEN</sub> |
| <sub>2026.06.12</sub> | <sub>렌더 기본경로를 스크립트로 채택(architect→`02_spec.json`→build_report, LLM builder=폴백) + 중간물 **프로젝트별 `_workspace/{slug}/`**</sub> | <sub>공유 _workspace 교차 덮어쓰기(A정유가 A상조 덮음) 사고 방지 + 결정적 렌더 정규화</sub> |
| <sub>2026.06.12</sub> | <sub>**build_report 4 렌더러 추가(역할매트릭스·WBS·개념도·인프라)** → 공수 6표 전부 + 도식 2종 결정적 렌더. css_block에 diagrams.css 인라인</sub> | <sub>도식까지 스크립트 kind화(손으로 안 그림). Playwright 런타임 GREEN(aws-row flex·eco-sat absolute·wbs phase색). etribe 9b8682a</sub> |
| <sub>2026.06.12</sub> | <sub>**★ 투입 연속성 가드 `build_report.compute_monthly`**: 톱니(중간월 0.5)·장기 반투입(0.5 2개월+ 연속) 자동 `[WARN]` + member `parttime:true` 예외</sub> | <sub>방법론 §9·qa (l)이 이미 전제하던 WARN을 정작 코드가 안 내보내던 빈칸. A정유 런에서 PM·기획·안정화 3행 톱니/장기0.5 적발(qa 1차 미검출) → 가드 구현·재배치(총 47.0 보존, 패턴 현실화)</sub> |
| <sub>2026.06.12</sub> | <sub>목차(사이드바) 제목 끝 괄호 부연 자동 제거(`nav_label`) + architect title 규칙(부연은 area로)</sub> | <sub>목차에 `(SSOT)`·`(주 단위/20주)` 등 군더더기 노출. etribe 8e7e0fc</sub> |
| <sub>2026.06.12</sub> | <sub>**KB 중간물 스냅샷**: `corpus.py snapshot`(단계/게이트마다 `_workspace/{slug}`→`deliverables/{id}/workspace/` 커밋, index 불변→검색 노이즈0) + `save --ws` + 안정 id 규칙(id=slug={고객}-{주제})·corpus 디렉토리 구조 문서화</sub> | <sub>완성본뿐 아니라 작업 과정도 KB에 누적(이력·감사). etribe 346f645</sub> |
| <sub>2026.06.12</sub> | <sub>**파일 네이밍 표준 전면 통일**: `_workspace/{slug}/NN[x]_{artifact}`(bare 금지) — 01a_site-ia·01_analysis·02_spec·02b_solution·03_draft·04_qa·05_meta. 레거시명 전부 정리, ORCHESTRATOR에 정본 표 신설, 6에이전트+CLAUDE.md 정렬</sub> | <sub>산출물명 제각각·slug 누락(교차 덮어쓰기 원인) 해소</sub> |
| <sub>2026.06.12</sub> | <sub>**사용자가이드.html**(Claude Code 대화 흐름 형식: 실제 사용 시나리오 + 안내 캡션) 추가</sub> | <sub>팀 배포용 사용법 가이드</sub> |
| <sub>2026.06.12</sub> | <sub>**투입 연속성 자동 가드**: `build_report.check_sawtooth`(톱니·0.5 2개월+ 연속 → [WARN]) + 방법론§9·architect·qa(l). 정당 파트타임은 member `parttime:true` 예외</sub> | <sub>연속 투입 인력 중간월 0.5 불가 정책 부재 보완</sub> |
| <sub>2026.06.12</sub> | <sub>**인테이크 항목 추가: 수행형태(상주/비상주)·예상 인프라 포함**. 비상주→퍼블·개발 -최대30%(AI활용, 기획/디자인 제외), 상주→감면없음+상주 인력 장기0.5 금지(parttime 예외 불가). 미응답 시 상주 가정</sub> | <sub>최초 사용자 확인 사항·수행형태별 공수 차이 미반영</sub> |
| <sub>2026.06.12</sub> | <sub>**QA 인력 = 기획자 겸임(표준)**: QA 전담 직군 금지, 기획 1명 막달(통합테스트·UAT·오픈)까지 유지. build_report 가드(QA 전담 직군·기획 막달0 → [WARN])</sub> | <sub>"기획자 없이 QA만" 구성 불가 정책 명문화</sub> |
| <sub>2026.06.12</sub> | <sub>**테스트 구간 인력 감쇠(§9)**: 막달은 신규 제작 없음 → 디자인·퍼블 2명+ 투입 시 1명만 잔류(PM·기획·개발은 풀 가능, 디자인 위주면 개발도 감원). build_report 가드(막달 디자인/퍼블 2명+ → [WARN])</sub> | <sub>다인 디자인/퍼블이 끝까지 풀 잔류하는 과다 산정 방지</sub> |
| <sub>2026.06.12</sub> | <sub>**IA 압축 자동 가드**: build_report가 children 없는 대메뉴 desc에 ·가 2개+면 [WARN](하위를 한 셀에 압축). architect IA는 하위를 반드시 `children[]`로 분해 명시</sub> | <sub>2뎁스 메뉴가 개별 행으로 안 펴지고 압축됨. 렌더러·샘플 무관(children 주면 펴짐), IA 데이터 생성 문제</sub> |
| <sub>2026.06.12</sub> | <sub>**root 오염 정리**: `.playwright-mcp/`·루트 캡처 이미지(`/*.png\|jpg\|jpeg`) `.gitignore` 차단 + site-analyst §9 캡처를 `_workspace/{slug}/` 저장 지침. 기존 루트 캡처는 `input/`로 이동</sub> | <sub>playwright 산출·사이트 캡처가 root에 쌓여 git 오염</sub> |
| <sub>2026.06.12</sub> | <sub>**사용자가이드.html 보강**: 인테이크 질문(디자인·일정·상주/비상주·인프라 포함) 대화 추가, 비상주 -감면·인프라 포함 흐름 반영</sub> | <sub>물어봐야 할 항목을 대화 형식으로 보강</sub> |
| <sub>2026.06.12</sub> | <sub>**관리자 IA 유추 강제**: IA group `admin:true` 플래그 + build_report 구분행("관리자 영역·유추·추정") + 누락 가드([WARN]). analyst 관리자 유추 필수 격상(표준 어드민 세트), architect IA=사용자+관리자 둘 다</sub> | <sub>프론트만 조사하고 관리자 IA가 누락/미구분되던 문제(렌더·가드에 admin 개념 부재)</sub> |
| <sub>2026.06.12</sub> | <sub>목차 '공수 산정 —' 묶음 접두 자동 제거(nav_label) + 하위표 title 표이름만·번호 8-1~8-6</sub> | <sub>목차가 "공수 산정 — 영역별 공수"로 장황·08 6번 반복</sub> |
| <sub>2026.06.12</sub> | <sub>**인테이크 순차 질문화**: 작성 시작 시 필요 항목을 한꺼번에 안 묻고 **하나씩** 질문→답→진행(디자인→일정→상주/비상주→인프라→TO-BE→누락). 한꺼번에 답하면 수용</sub> | <sub>한 번에 폭탄 질문 대신 대화형 단계 진행</sub> |
| <sub>2026.06.12</sub> | <sub>**AS-IS 인프라 이미지 판독 + TO-BE 제안**: `extract_assets.py`(docx/pptx 임베드 이미지 추출) + analyst 판독 지침 + solution-architect AS-IS(Read 판독)→TO-BE 2섹션+마이그레이션. A정유 RFP 구성도 2종 판독 실증</sub> | <sub>RFP 인프라 구성도 이미지를 읽어 현행 파악·제안까지 대응</sub> |
| <sub>2026.06.12</sub> | <sub>IA 표 공수 컬럼 조건부: effort가 하나도 없으면(메뉴구조도) "공수(M/M)" 컬럼 자동 생략(3컬럼)</sub> | <sub>IA 정보구조도에 빈 공수 컬럼이 남아 어색했던 시각 문제(A정유 테스트 발견)</sub> |
| <sub>2026.06.12</sub> | <sub>**서술형 섹션 6종 전용 템플릿 + 번호 자동화**: build_report에 overview(메뉴칩)·modules(menu-list)·narrative(다크 final-report)·questions(확인질문)·coverage(요건표)·insight 렌더러 추가(cards=기존 summary 재사용). `no` 미지정 시 순번 자동. 기존 산출물 8종 클래스 패턴 실증→전용화. 신규 6종 렌더·발명클래스0·Playwright 런타임(menu-grid/list·final-report 다크·effort-grid·insight·번호 1-5) GREEN</sub> | <sub>prose 자유HTML이던 서술형 섹션 스타일 드리프트 차단(JSON 주입 100% 재현)</sub> |
| <sub>2026.06.12</sub> | <sub>측정 철학 정정: IA=페이지(기능) 단위, "스타일 N"은 한 페이지 내 표시 변형일 때만(상품 56개=상품상세 1페이지·스타일은 디자인 산정에)</sub> | <sub>IA를 스타일 수로 축약하는 혼동 제거</sub> |
| <sub>2026.06.12</sub> | <sub>**RFP 커버리지 + 확인 질문 + 인프라 AS-IS 동반**: analyst RFP 요건 전수 항목화 → architect 요건 커버리지 대조표(반영/부분/제외+사유/미확인) + "확인 필요 질문" 항상 마지막 섹션(추정·데이터갭 중립 질문) / 인프라 제안(TO-BE)은 AS-IS와 쌍. build_report 가드(확인질문 누락·TO-BE 단독 → [WARN]), qa (l)+(m) 점검</sub> | <sub>RFP 반영 누락 확인·추측분 확인 리스트화·제안 인프라 현행 대비</sub> |
| <sub>2026.06.12</sub> | <sub>**출력 위치 가드 + 전체경로 강제**: build_report `-o`가 `_workspace/`·`output/` 밖(temp·홈)이면 [WARN]. ORCHESTRATOR 명령 예시를 전체경로(`_workspace/{slug}/...`)로, temp/cwd 금지 규칙. qa (l)을 'build_report 모든 WARN 0'으로 일반화(IA압축·관리자누락·인력정책·출력위치 무시 금지)</sub> | <sub>산출물이 temp 등 다른 장소에 흩어져 렌더되던 문제(상대경로+cwd 어긋남)</sub> |
| <sub>2026.06.12</sub> | <sub>IA 표 공수 컬럼 조건부 생략(effort 전무 시) + 관리자 출처 라벨 `admin_label`(자료 기반/유추)</sub> | <sub>IA 빈 공수 컬럼·관리자 자료를 유추로 오표기한 시각/표기 문제</sub> |
| <sub>2026.06.14</sub> | <sub>갭 #2(우산 시스템 비기능 전이): RFP가 우리 대상+외부/현행 시스템을 한 우산(무장애/레거시/기간계) 아래 묶으면 → 정체·경계·HA등급 상속·전환경계·I/F무단절 4종을 확인질문 표준 포함. playbook 공통·analyst</sub> | <sub>실런에서 I/F 규격은 물었으나 "무장애 HA 전이가 홈페이지에 적용되나" 토대질문 누락(Q7 1개뿐)</sub> |
| <sub>2026.06.14</sub> | <sub>A정유 전체테스트 발견 갭 반영: ① 외부사 시스템(VAN·PG·기간계)=연계 I/F만, 시스템 전환개발 금지(architect·analyst·qa(p)⑥) ② corpus.py search 자유어 쿼리+태그 부분매칭(exact→substring, positional/--q)</sub> | <sub>실런에서 VAN 174를 우리 구축으로 오인(112→GATE정정 77) + search 0건으로 index 수동조회</sub> |
| <sub>2026.06.14</sub> | <sub>피드백 정정: 자동반영·멀티유저 prefs 제거 → feedback-curator는 "오너용 수정 제안 리포트"만 생성(corpus.py propose→feedback/proposals.md 검토큐). 에이전트 수정은 오너 단독·승인 후 /harness</sub> | <sub>에이전트 수정은 오너만, 피드백은 이해하기 쉬운 제안용</sub> |
| <sub>2026.06.14</sub> | <sub>수정 피드백 루프: feedback-curator(opus·on-demand) — 확정된 대화 수정을 취향(user)/공통개선(global) 분류해 corpus.py pref로 기록(prefs/{user}·feedback/agent-improvements). 취향=다음부터 자동, 공통=/harness 반영. 사용자가이드에 흐름 추가</sub> | <sub>한 사람 기준 하네스 → 사용자별 취향 반영 + 공통 개선 환류</sub> |
| <sub>2026.06.14</sub> | <sub>최종 HTML 자동 버전관리: corpus.py put-html(생성/수정시 버전 커밋·태그 이동)·get(최신/특정버전 받아보기). save의 index를 update-or-append로(재작업 중복 방지). 다중 사용자 대응</sub> | <sub>최종 HTML 자동 git 관리 + 최신본 조회 + 버전관리 요청</sub> |
| <sub>2026.06.14</sub> | <sub>기획 과소 가드: 기획 베이스=페이지수+난이도, 디자인 고도화 시 기획 동반 상승. build_report [WARN](기획 실무<디자인×0.5 / 기획1명vs디자인+퍼블4명+). 방법론§9·architect</sub> | <sub>테스트결과 기획1 vs 디자인4 불균형 반복(A정유: 기획5.5/1명 vs 디자인12.5/3명+퍼블14/4명)</sub> |
| <sub>2026.06.14</sub> | <sub>커밋/푸시 포인트 정리: corpus.py save가 섹션 원자별 1커밋(kb(type):id\|…)+kb(report)+태그 kb/{id}, snapshot/feedback 메시지 검색형 통일. ORCHESTRATOR "커밋/푸시 포인트" 정책+리치 05_meta 스키마. 옛 meta.md 구조 잔재 제거(CLAUDE·ORCHESTRATOR)</sub> | <sub>한 덩어리 커밋→git log 검색 뭉툭. 원자 단위 커밋+검색형 메시지+태그로 빠른 취득</sub> |
| <sub>2026.06.14</sub> | <sub>corpus KB 재설계(사내 kb 규약 채택, 우리 산출물 정렬): 섹션 원자 9종(overview·direction·ia·approach·infra·estimates·scope·questions·decisions)+케이스별 종합 cases/(범위→확인→공수 밴드)+patterns 14. corpus.py search 강화(밴드 카드+사슬 ref). 7폴더 9건 적재</sub> | <sub>단순 카드+HTML 재분석 구조 → 유형별 범위·확인·공수 인과를 바로 참고</sub> |
| <sub>2026.06.14</sub> | <sub>버전 변천 학습 반영(A상조081·B여행사078 23판 분석): ⑤표현절제(과장네이밍 금지) ⑥불확실시나리오 본산정 분리 ①수치변동 1:1사유+확정도(탐색/제안/확정) ④범위경계 in/out표+기존소스인계 확인. architect·builder·analyst·qa(s)·report-spec§8</sub> | <sub>사용자가 매 버전 적용한 관점을 에이전트에 내재화</sub> |
| <sub>2026.06.14</sub> | <sub>corpus 참조 가시화·흔적 강제: Phase1.5 corpus 상태 한줄 보고(연결/0건/미연결사유) + analyst "참조 선례" 절·architect measure_note 선례 인용 필수 + 독립성 규칙에서 "corpus=허용된 참조(인용 대상)" 분리 + corpus.py 미연결 사유 명확화</sub> | <sub>산출물에 git KB 참조 흔적이 안 보임(테스트폴더 토큰부재로 조용히 skip + 소프트 단계라 흔적 미기록)</sub> |
| <sub>2026.06.13</sub> | <sub>2차 비용 최적화(같은 결과·최소 비용): persona-review=methodology §13·§1.5만 / architect·analyst corpus-kb=검색부분만 / 02_spec.md=짧은요약·02b.md=기본생략 / 중간 스냅샷→GATE+최종 save만</sub> | <sub>per-call 컨텍스트 적재·출력토큰·런타임 git I/O 낭비 제거(최종 산출물 동일)</sub> |
| <sub>2026.06.13</sub> | <sub>콘텐츠 발전도 검토 추가 + 파이프라인 비용 최적화: 발전도(RFP 나열↔고도화)를 3c persona-review estimate에 흡수(신규 opus 0) + qa(r) 얕음 1차탐지 / 3b·5b 조건부화 → 평시 opus 5→3회</sub> | <sub>RFP 충분히 발전 검토 담당 부재 + 최소 비용 요청</sub> |
| <sub>2026.06.13</sub> | <sub>인테이크 재정의: 고정 필수 5(디자인·개발방법·인프라구축실작업·상주비상주·기간, RFP 무관 항상) + 동적 RFP 질문 ⑥(2-4개 적극 도출). ORCHESTRATOR·CLAUDE·사용자가이드</sub> | <sub>개발방법·인프라 실작업 분기가 고정질문에 없거나 모호 / RFP 근거 확인질문은 동적·적극 도출이어야</sub> |
| <sub>2026.06.13</sub> | <sub>인테이크 질문 ⑥ 가드: 확인 질문은 RFP 내부 미상·모호 항목만, RFP 없는 기능(챗봇·AI) "필요하세요?" 타진 금지. ORCHESTRATOR⑥·CLAUDE§2·playbook</sub> | <sub>출력 가드(RFP없는 챗봇 금지)를 인테이크 질문으로 우회 — A정유 테스트에서 챗봇 필요 여부를 사용자에게 물음</sub> |
| <sub>2026.06.13</sub> | <sub>섹션 도입 prose 가독성 규칙: 짧은 리드(1-2문장)+구조화(불릿/표), 런온 한 문단 금지. 유지/변경/신규·스펙 나열은 delta 표/불릿으로. builder§9·architect·report-spec§8</sub> | <sub>섹션 도입부가 현행·변경·신규·스펙을 한 문단에 욱여넣어 가독성 저하</sub> |
| <sub>2026.06.13</sub> | <sub>**★ 프로젝트 케이스 매트릭스 + 2축 delta(케이스 커버리지 점검)**: `references/project-cases.md` 신설(A.IA확인불가 / B.프론트만 / C.어드민자료 / D.어드민만[프론트X] / E.리뉴얼 / F.디자인만변경[개발0] / G.화면유지+백엔드신규[개발=신규] / H.신규구축). analyst 착수 시 케이스 판별→01 명시. **delta를 표현(화면)/구현(기능) 2축으로** 분리(F·G 오판 차단). architect/qa(q)/방법론§1.5/report-spec(D) 반영</sub> | <sub>드라이런으로 D·F·G 갭 발견(화면 유지를 개발 0으로 오판 등) → 보강</sub> |
| <sub>2026.06.13</sub> | <sub>**★★ IA delta → 작업 도출 → 공수 추론 사슬(핵심 구조)**: 방법론 §1.5 신설 — 현행 IA를 RFP 대비 유지/변경/신규 분류 → 프론트 변경의 관리자 파생 작업 → 그 분류에서 공수 도출(영역 desc에 "현행X→분류→작업→공수" 근거). analyst(IA delta 태깅·관리자 파생)·architect(공수 delta 도출·"IA 변경 분석" 섹션)·qa(q)·persona-review·report-spec</sub> | <sub>산출물이 "RFP 포인트→공수 점프"로 빈약 — IA·기능엔 delta 사슬이 없었음(인프라만 delta)</sub> |
| <sub>2026.06.13</sub> | <sub>**★ RFP 충실성·범위 정확성 강화(실테스트 5결함 교정)**: ① RFP 없는 기능(챗봇) 추가 금지·현행은 "유지"로만 ② 요건 비약 금지(GEO/SEO=콘텐츠·구조 최적화 SW지 색인엔진 인프라 아님) ③ 인프라 구축은 공수 작업 아님(제시만, 영역별 제외) ④ 관리자 IA 기본 골격(로그인·운영자관리·권한·보안/감사) 필수 ⑤ 역할 매트릭스 투입인력 세분(빈 cells 금지). analyst/architect/solution-architect/qa(p)/방법론§11/report-spec</sub> | <sub>A정유 실테스트 산출물에서 5결함 발견</sub> |
| <sub>2026.06.13</sub> | <sub>**★ persona-review 에이전트 신규(멀티 페르소나 검토) + 2지점 삽입**: PM·아키텍트·개발·디자인/퍼블·고객 다관점으로 ① GATE 전(공수·인사이트, `02c`) ② qa 후 최종 전(콘텐츠, `04b`) 검토 → P0면 반려. qa(규칙·정합)와 분리된 '판단·설득력·고객 수용성' 검증</sub> | <sub>인사이트·공수·콘텐츠에 다관점 페르소나 검토가 파이프라인에 없었음(전역 review-board는 수동·미연결)</sub> |
| <sub>2026.06.13</sub> | <sub>**IA Front/Admin 분리 표시 + admin 조건부**: admin이 존재하는 사이트면 `Front IA 정보구조도`/`Admin IA 정보구조도` 2섹션 분리(통합+구분행은 폴백). **admin 없는 사이트(정적·소개형)는 Front만** — 억지 유추 금지. 관리자 누락 가드 제거(admin 강제 안 함). analyst·architect·site-ia·report-spec 반영</sub> | <sub>IA에 admin 들어가면 분리 표시 요청 + admin은 항상 있는 게 아님</sub> |
| <sub>2026.06.13</sub> | <sub>**★ TO-BE 인프라 = AS-IS delta(베스트안)**: 일반 모범 구성도 금지 → AS-IS 각 요소를 유지/변경/신규/제거로 분류·근거(RFP·현행) 표기, 현행 필수요소(이중화·환경분리·연계·IDC) 근거없이 제거 금지. 마이그레이션을 delta 표로. solution-architect·infra-diagram 가이드·qa (o)</sub> | <sub>TO-BE가 AS-IS 무시하고 일반 단순 구성도로 가서 현행 연계 4종 등 필수요소 누락</sub> |
| <sub>2026.06.13</sub> | <sub>**★ 고객 제공 구성도는 원본 그대로(figure kind)**: AS-IS 인프라가 고객 제공 도식이면 `infra`(aws 그리드)로 다시 그리지 말고 **원본 이미지를 `figure`로 임베드**(로컬→base64 인라인, self-contained). solution-architect 지침 + AS-IS/TO-BE 가드 figure 인식</sub> | <sub>aws 그리드 템플릿이 온프레미스 토폴로지(L4·서버명·연결선·VM·연계)를 표현 못 해 고객 구성도를 요약·변형한 사고 — 제공 도식 변형 금지</sub> |
| <sub>2026.06.13</sub> | <sub>**★ 자료 > 유추 원칙 + 입력 자료 출처 인벤토리(하네스 진화)**: analyst에 "입력 자료 출처 인벤토리" 절 신설(영역×출처 매핑: 자료제공/부분/없음), report-spec 입력계약 "자료 우선" 행, ORCHESTRATOR Phase1 인벤토리, qa (n) 제공자료 반영 점검(자료를 유추로 표기 시 FAIL), 관리자=유추 편향→케이스 분기</sub> | <sub>**근본 원인: "관리자=유추" 디폴트 편향 + 입력 자료 출처 분류 단계 부재 → 자료(xls ADMIN 79기능) 무시·유추 사고. IA·기능·인프라·연동 전 영역 일반화**</sub> |
| <sub>2026.08.19</sub> | <sub>**★ 하우스 스타일 전면 개정 — warm paper × near-black 에디토리얼**: `house-style.css` 재작성(팔레트 cream/ink · radius 0-2px · 그라디언트·박스섀도 제거 · Paperlogy+Pretendard 웹폰트 · 간트/WBS `--ph-*` 저채도 9색 램프 · `@page A4` 인쇄 규칙 신설). **클래스명 100% 유지**(check_classes·build_report 호환), 구 `--brand` 계열은 별칭으로 잔존(diagrams.css·spec palette 주입용). 부수: `diagrams.css` `.pub/.designv` 를 토큰 참조로(구 파스텔이 house-style을 덮고 있었음) · `build_report.py` 구 파스텔 role 배경 매핑 + insight 제목 데코 이모지 제거 · `base_template.html` 주석/이모지 정리 · house-style-guide·report-spec §4 개정</sub> | <sub>기준 레퍼런스 = A세무법인 업무 AI 플래너 권한정책 매트릭스. 파랑 브랜드+그라디언트 카드 톤이 문서형 산출물에 과했음. E손보 spec 재렌더로 검증(정합 13검사 0실패 · 발명클래스 0)</sub> |
| <sub>2026.08.20</sub> | <sub>(통합 전 prd) 인테이크에 스타일 확인 단계 신설 — HTML 산출 시 컬러를 임의 고정하지 않고 매 프로젝트 확인 후 적용</sub> | <sub>하네스 통합 이력 보존</sub> |
| <sub>2026.07.07</sub> | <sub>(통합 전 prd) 최초 등록 — 공수산정 + 기초 PRD(RRD) 빌더 하네스</sub> | <sub>하네스 통합 이력 보존</sub> |
