# Share-Agent-Skill(dy)

<!-- SYNC-STATUS:START — share/build-release-notes.sh 가 미러할 때마다 다시 만든다. 이 사이는 직접 고치지 않는다 -->
| <div align="center"><sub>배치</sub></div> | <sub>시점</sub> | <sub>하는 일</sub> |
|:---|:---:|:---|
| <sub>원본 일일 커밋</sub> | <sub>매일 00:00</sub> | <sub>관리자 PC의 그날 작업분을 원본 리포에 커밋 · 푸시</sub> |
| <sub>공유 리포 반영</sub> | <sub>매주 금 24:00 (토 00:10)</sub> | <sub>원본 최신본을 이 리포에 1:1 반영 · 커밋 · 푸시 — 바뀐 게 없으면 건너뜀</sub> |
| <sub>슬랙 알림</sub> | <sub>매일 09:10</sub> | <sub>전일 업데이트 내역을 슬랙 릴리즈노트 채널에 한 건으로 묶어 게시 — 업데이트 없는 날은 생략 · 같은 채널에서 봇 멘션으로 문의 · 기능 추가 검토 요청</sub> |
| <sub>내 PC 업데이트</sub> | <sub>매주 월 09:00</sub> | <sub>이 리포를 받아 내 Claude Code에 반영 — 아래 「처음 설치」 3)을 등록한 PC만</sub> |

**현재 반영본** — 원본 `4acc4f0`(2026.12.25 커밋) · 하네스 5종 · 스킬 25종 · 릴리즈노트 256건(최신 2026.12.26)
<!-- SYNC-STATUS:END -->

김단영(dykim)의 Claude Code **스킬**과 **에이전트 하네스**를 받아 쓰는 공유용 리포. 원본 리포 `dykim-claude-agents-skills`에서 개인 전용 · 원본 리포 전용 항목만 뺀 나머지를 1:1로 담고, 매주 원본 최신본으로 갱신

- **받기 전용** — 여기서 고친 내용은 다음 업데이트 때 원본 내용으로 복귀. 고칠 점은 관리자에게 전달
- **빠진 것**: 단이bot(`agent/danibot`) · 개인 전용 스킬 · 판단 기준 파일 · 개인 메모리 · PC 동기화 스크립트 · 민감정보 가드 거부 목록 · 구판 하네스

## 한눈에 보기

| <div align="center"><sub>구분</sub></div> | <sub>무엇</sub> | <sub>쓰는 법</sub> | <sub>예</sub> |
|:---|:---:|:---:|:---:|
| <sub>**스킬** `skills/`</sub> | <sub>한 가지 일을 끝내는 단독 도구</sub> | <sub>`share/update.sh`가 `~/.claude/skills/`에 설치 → 어느 폴더에서든 요청 한 줄</sub> | <sub>`회의록 작성해줘` · `이 프로젝트 WBS 짜줘`</sub> |
| <sub>**하네스** `agent/`</sub> | <sub>여러 단계 · 승인 게이트(GATE)를 거치는 업무 파이프라인</sub> | <sub>이 리포의 `agent/<이름>/` 폴더에서 Claude Code 실행 → 요청</sub> | <sub>`이 RFP로 제안서 만들어줘` · `테스트커머스 서비스 기획해줘`</sub> |
| <sub>**공유 규칙** `global-house-style/`</sub> | <sub>전역 규칙 10종 — 한국어 답변 · 완료 보고 전 검증 · HTML 하우스 스타일 · 거버닝 메시지 문체 · 산출물 파일명 · 자동화 창 위치 · HTML 수정 이력 · 디자인 작업 기록 · 드라이브 색인 · 브라우저 · 하위 에이전트 분담 (목록은 아래 「공통 반영 사항」)</sub> | <sub>`share/update.sh`가 `~/.claude/house-style/`에 설치 → `~/.claude/CLAUDE.md`에서 불러오기</sub> | <sub>모든 HTML 산출물의 기본 스타일</sub> |

- 하네스 · 스킬마다 폴더 안 `README.md`가 사용 설명서 — 한눈에 보기 → 이렇게 요청 → 진행 단계 → 산출물 → 준비 · 설치 → 릴리즈노트 순
- 아래 「들어 있는 것」 표의 「이렇게 요청」 문장을 그대로 입력하면 바로 시작

## 처음 설치 (1회)

준비물: Git · Claude Code · Python 3(하네스 스크립트용). Windows는 [Git for Windows](https://git-scm.com/download/win)에 포함된 **Git Bash**에서 실행(PowerShell의 `bash`는 WSL일 수 있어 사용 금지)

```bash
# 1) 받기 — 처음 한 번 GitHub 로그인 창 표시
cd ~/Documents
git clone https://github.com/dnygkim/Share-Agent-Skill-dy.git
cd Share-Agent-Skill-dy

# 2) 내 Claude Code 에 반영 — 스킬 · 공유 규칙 · 하네스용 스킬 사본
bash share/update.sh
```

```powershell
# 3) 주 1회 자동 업데이트 등록 — Windows (PowerShell)
powershell -ExecutionPolicy Bypass -File share\schedule-weekly-windows.ps1
```

```bash
# 3) 주 1회 자동 업데이트 등록 — Mac (터미널)
bash share/schedule-weekly-mac.sh
```

- 등록 후 **매주 월요일 09:00**에 새 내용이 있을 때만 받아서 반영(이 리포는 그 전 금요일 24시에 원본 최신본으로 갱신)
- PC가 꺼져 있었으면 켜진 뒤 실행, 반영 내용은 새로 여는 Claude Code 세션부터 적용
- 실행 기록 `~/.claude/dykim-share-update.log`

## 바로 써 보기

```
① 스킬 — 아무 폴더에서 Claude Code 실행 후 요청
   회의록 작성해줘              → 녹취록 · 메모를 붙이면 표준 회의록 엑셀
   이 프로젝트 WBS 짜줘          → WBS 엑셀(작업 계층 · 일정 · 진척률 · 간트)

② 제안 하네스 — 하네스 폴더에서 Claude Code 실행 후 요청
   cd ~/Documents/Share-Agent-Skill-dy/agent/proposal
   claude
   이 RFP로 제안서 만들어줘      → 인테이크 질문(하나씩) → GATE 승인 → 단계별 산출물

③ SI 프로젝트 하네스 — 요구사항부터 검수까지
   cd ~/Documents/Share-Agent-Skill-dy/agent/PJT-SI-Lifecycle
   claude
   테스트커머스 서비스 기획해줘  → 산출물 규정 안내 → A 요구사항 → B PRD → … → G 검수
   이 IA로 화면명세서부터 만들어줘 → 중간 단계부터 · 단계 하나만 요청도 가능
```

- 하네스 입력 자료는 `agent/<이름>/input/{프로젝트}/`, 산출물은 `agent/<이름>/output/{프로젝트}/` — 둘 다 Git 업로드 제외
- 하네스는 폴더를 열면 그 폴더의 `CLAUDE.md`가 자동 로딩되어 동작, 단계마다 사용자 승인(GATE) 대기

## 들어 있는 것

<!-- CONTENTS:START — share/build-release-notes.sh 가 미러할 때마다 다시 만든다. 이 사이는 직접 고치지 않는다 -->
| <div align="center"><sub>에이전트(하네스)</sub></div> | <sub>역할</sub> | <sub>이렇게 요청</sub> |
|:---|:---|:---|
| <sub>[`agent/proposal/`](agent/proposal/)</sub> | <sub>영업 대응 · 사업제안 통합 하네스(2026.12.03 견적 트랙 통합 — 가견적 → 제안 연계 · 라우터 `ORCHESTRATOR.md`) · 제안 트랙 = 제안서 작성 7단계 파이프라인 (RFP 분석 · 리서치 → 컨셉 · 스토리 GATE → 목차 GATE → 1차 추출 → 피드백 대장 GATE → n차 추출 + 변경분 HTML → 최종본) · 매주 드라이브 제안서를 학습한 레퍼런스(`deck-references/` — 문장 · 도식 · 인포그래픽 · 디자인 요소)를 작업 시작 때 참고</sub> | <sub>`이 RFP로 제안서 만들어줘` · `표지만 만들어줘`</sub> |
| <sub>[`agent/screen-spec-id/`](agent/screen-spec-id/)</sub> | <sub>메뉴구조도(IA) 엑셀 → 화면ID 채번 → 화면명세서 v0.x 자동 생성</sub> | <sub>`이 IA로 화면명세서 만들어줘`</sub> |
| <sub>[`agent/PJT-SI-Lifecycle/`](agent/PJT-SI-Lifecycle/)</sub> | <sub>SI 프로젝트 산출물 하네스 — A 요구사항 정의 → B PRD → C Service Flow → D IA · 화면코드 · 화면설계 → E 디자인 → F 퍼블리싱 → G 검수(문서 검수 · 테스트케이스 · 테스트 실행 · SEO · GEO 점검) 한 흐름 · H 커뮤니케이션(산출물 규정 · 회의록 · 정기보고 · WBS · 통합관리대장)은 수시 · 단계 하나만 요청 가능 · 기능 ID 단위 PRD · SB 작성 모드 포함 · 가상 서비스 견본 전 단계 수록 · 웹 화면 연동용 단계별 입력 폼(A2UI) 템플릿 포함</sub> | <sub>`테스트커머스 서비스 기획해줘` · `A-02 PRD 만들어줘` · `이 IA로 화면명세서부터 만들어줘`</sub> |
| <sub>[`agent/test-runner/`](agent/test-runner/)</sub> | <sub>qa-master TC 엑셀을 브라우저(claude-in-chrome · Playwright)에서 직접 수행 → Pass/Fail/Block·전수 증적 기입 → 회차별 결과 엑셀 + HTML 리포트. qa-master(설계)의 짝(실행)</sub> | <sub>`PC에서 이 TC 돌려줘` · `어제 Fail 난 것만 다시 확인해줘`</sub> |
| <sub>[`agent/worker/`](agent/worker/)</sub> | <sub>단순작업 위임 로컬 서브에이전트(`~/.claude/agents/worker.md`)의 백업</sub> | <sub>요청 불필요 — 단순 작업이면 자동 위임</sub> |

하네스 = 해당 폴더에서 Claude Code 실행 → 요청 한 줄. 단계 · 산출물 상세는 각 폴더 `README.md`

| <div align="center"><sub>스킬</sub></div> | <sub>용도</sub> | <sub>이렇게 요청</sub> | <sub>제작</sub> |
|:---|:---|:---|:---:|
| <sub>[`rfp-analysis-research`](skills/rfp-analysis-research/README.md)</sub> | <sub>제안 1단계 — RFP/RFI 파싱 → 요구사항 구조화 + 산업·경쟁사·기술 리서치</sub> | <sub>`이 RFP 분석하고 경쟁사 리서치해줘`</sub> | <sub>dykim</sub> |
| <sub>[`ux-journey-insight`](skills/ux-journey-insight/README.md)</sub> | <sub>제안 2단계 — 사용자 여정맵 + 개선 포인트·UI/UX 전략 도출</sub> | <sub>`이 서비스 사용자 여정맵 그려줘`</sub> | <sub>dykim</sub> |
| <sub>[`proposal-structure-validation`](skills/proposal-structure-validation/README.md)</sub> | <sub>제안 3단계 — RFP·UX 종합 → 제안서 목차 구성 + 최종 자기검증</sub> | <sub>`제안서 목차 구성하고 검증해줘`</sub> | <sub>dykim</sub> |
| <sub>[`proposal-slide-builder`](skills/proposal-slide-builder/README.md)</sub> | <sub>제안 4단계 — 본문 슬라이드 생성 (콘텐츠 초안 → HTML → PPT/Figma)</sub> | <sub>`SECTION 3 작성해줘` · `제안서를 PPT로 만들어줘`</sub> | <sub>dykim</sub> |
| <sub>[`deckslide-design-guideline`](skills/deckslide-design-guideline/README.md)</sub> | <sub>PPT 장표 규격·레이아웃·디자인 스타일 표준 적용 (블랙 헤더 + 라운드 카드 + 포인트 컬러, pptxgenjs)</sub> | <sub>`PPT 디자인 지침 적용해줘` · `장표 디자인 통일해줘`</sub> | <sub>dykim</sub> |
| <sub>[`handoff`](skills/handoff/README.md)</sub> | <sub>`/clear` 전에 현재 세션 맥락을 `.claude/HANDOFF.md` 로 저장 → 다음 세션이 이어받기 (SessionStart 훅과 함께 사용)</sub> | <sub>`/handoff` · `핸드오프 저장해줘`</sub> | <sub>dykim</sub> |
| <sub>[`Slack-Bot`](skills/Slack-Bot/README.md)</sub> | <sub>슬랙 봇 만들기 — 채널 자동 게시(Incoming Webhook) · @멘션 질문에 정해 둔 자료로 스레드 답변(Socket Mode + Claude) · 스레드 맥락 · 다른 사람에게 멘션 전달, 6단계 진행 · 비밀값 저장 · 자동 시작 등록 (호출 이름 `slack-bot`)</sub> | <sub>`슬랙 봇 만들어줘` · `봇 멘션하면 답하게 해줘`</sub> | <sub>dykim</sub> |
| <sub>[`script-tts`](skills/script-tts/README.md)</sub> | <sub>한국어 스크립트(발표 대본 · 내레이션) → MP3 음성 변환 — edge-tts 음성 3종 · 장표별 분할 · 문장 단위 자막(.srt) · 영문 약어 발음 사전, 플러그인 매니페스트 포함</sub> | <sub>`스크립트 음성으로 바꿔줘` · `장표별로 음성 나눠줘`</sub> | <sub>dykim</sub> |
| <sub>[`dev-reading`](skills/dev-reading/README.md)</sub> | <sub>개발자료(API 명세·DB 스키마/ERD·기술문서)를 비개발 기획자 눈높이로 해설 + 확인·질문 포인트 도출</sub> | <sub>`이 API 명세 풀어줘` · `ERD 해석해줘`</sub> | <sub>신지은</sub> |
| <sub>[`flowchart-defense`](skills/flowchart-defense/README.md)</sub> | <sub>고객 전달 플로우차트 검토 → 누락된 예외·빈결과·취소·막다른 길 방어설계 보강</sub> | <sub>`이 챗봇 흐름도 검토해줘`</sub> | <sub>신지은</sub> |
| <sub>[`ia-builder`](skills/ia-builder/README.md)</sub> | <sub>서비스 메뉴·뎁스 구조(사이트맵/IA)·기능정의서 엑셀 생성</sub> | <sub>`IA 만들어줘` · `사이트맵 만들어줘`</sub> | <sub>신지은</sub> |
| <sub>[`meeting-minutes`](skills/meeting-minutes/README.md)</sub> | <sub>녹취록·메모·회의자료 → 표준 엑셀 회의록(개요/내용/TO-DO/이슈)</sub> | <sub>`이 녹취록 회의록으로 정리해줘`</sub> | <sub>신지은</sub> |
| <sub>[`qa-master`](skills/qa-master/README.md)</sub> | <sub>ISTQB(CTFL·CTAL·CTEL) 기반 테스트케이스·시나리오 엑셀 생성 + 기획서 QA 검토 + 테스트 계획 수립</sub> | <sub>`테스트케이스 만들어줘` · `이 기획서 QA해줘`</sub> | <sub>신지은</sub> |
| <sub>[`requirements-generator`](skills/requirements-generator/README.md)</sub> | <sub>회의록·RFP·IA 엑셀 → 요구사항 정의서(.xlsx) 생성</sub> | <sub>`이 회의록으로 요구사항 정의서 뽑아줘`</sub> | <sub>신지은</sub> |
| <sub>[`wbs-generator`](skills/wbs-generator/README.md)</sub> | <sub>WBS 엑셀 생성 (L1~L3 작업 계층·일정·담당자·진척률·간트)</sub> | <sub>`이 프로젝트 WBS 짜줘`</sub> | <sub>신지은</sub> |
| <sub>[`weekly-report`](skills/weekly-report/README.md)</sub> | <sub>주간업무 보고서(PPT) 자동 작성 (W1/W2 선택, 진척률 6칸 자동 계산)</sub> | <sub>`이번주 주간보고 작성해줘`</sub> | <sub>신지은</sub> |
| <sub>[`eli5`](skills/eli5/README.md)</sub> | <sub>어떤 주제든 그림 위주·적은 텍스트의 HTML 아티팩트로 쉽게 설명 (`/eli5 <주제>`)</sub> | <sub>`/eli5 DNS가 뭐야`</sub> | <sub>외부 백업</sub> |
| <sub>[`ui-ux-pro-max-skill`](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>UI 디자인 시스템 추천 — 제품 유형별 패턴 · 스타일 · 컬러 · 서체 · 안티패턴 → 스택별 UI 구현 → 납품 전 UX 점검, 스타일 80 · 컬러 194 · 서체 조합 74 · UX 지침 141 검색 DB(Python 3) · 디자인 스킬 6종 동봉</sub> | <sub>`내 SaaS 제품 랜딩 페이지 만들어줘` · `헬스케어 대시보드 디자인 시스템 추천해줘`</sub> | <sub>외부 백업</sub> |
| <sub>[`im-not-ai`](skills/im-not-ai/README.md)</sub> | <sub>AI가 쓴 한글 윤문 — 번역투 · AI 티 10대 카테고리 86개 패턴 + 걸리는 낱말 197개 탐지 → 사실 · 수치는 그대로 두고 문체만 교정, AI 티 측정(`/humanize-scan`) · 재윤문(`/humanize-redo`) 포함</sub> | <sub>`이 글 AI 티 없애줘` · `/humanize`</sub> | <sub>외부 백업</sub> |
| <sub>[`impeccable`](skills/impeccable/README.md)</sub> | <sub>프론트엔드 디자인 판단 — 방향 수립 · 점검(audit) · 비평(critique) · 다듬기(polish) 등 명령 24개 · 에이전트 5종 (Claude Code 플러그인 백업 · Apache-2.0)</sub> | <sub>`/impeccable critique` · `이 화면 디자인 점검해줘`</sub> | <sub>외부 백업</sub> |
| <sub>[`taste-skill`](skills/taste-skill/README.md)</sub> | <sub>웹사이트 · 랜딩 · 포트폴리오 · 업무용 대시보드 제작 · 비평 — 브리프 → 첫 문장 · 문구 → 스타일 뽑기 → 화면 제작 → 로컬 브라우저 검사, 기존 2.5 키트 절차(마감 게이트) 유지 · 문구 전용 스킬 `taste-copywriting` 동봉 (플러그인 백업 · MIT · Node.js 22 이상 · Chrome · Edge · Chromium · 키트 `assets/` 약 109 MB 포함)</sub> | <sub>`회사 소개 메인 화면 만들어줘`</sub> | <sub>외부 백업</sub> |
| <sub>[`hallmark`](skills/hallmark/README.md)</sub> | <sub>생성형 티가 나는 UI 방지 — 기존 화면 점검(`audit`) · 재설계(`redesign`) · 정적/렌더 린트 (플러그인 백업 · MIT)</sub> | <sub>`/hallmark audit`</sub> | <sub>외부 백업</sub> |
| <sub>[`frontend-design`](skills/frontend-design/README.md)</sub> | <sub>색 · 서체 · 레이아웃 방향을 먼저 세우고 화면을 만드는 디자인 지침 (Anthropic 공식 플러그인 백업 · Apache-2.0)</sub> | <sub>`랜딩 페이지 만들어줘`</sub> | <sub>외부 백업</sub> |
| <sub>[`web-design-guidelines`](skills/web-design-guidelines/SKILL.md)</sub> | <sub>UI 코드를 웹 인터페이스 지침(접근성 · 포커스 · 폼 · 모션 · 타이포 · 성능)과 대조해 `파일:줄`로 지적 (Vercel 스킬 백업 · MIT)</sub> | <sub>`이 UI 접근성 점검해줘`</sub> | <sub>외부 백업</sub> |
| <sub>[`toss-design-skill`](skills/toss-design-skill/README.md)</sub> | <sub>toss.tech 디자인 아티클 143편 근거의 화면 조립 순서 · UX 라이팅 · 퍼널 · 접근성 · 시각 스타일 판단 기준 (비공식 · MIT)</sub> | <sub>`이 가입 화면 문구 고쳐줘` · `결제 퍼널 이탈 줄일 방법 알려줘`</sub> | <sub>외부 백업</sub> |

스킬 = `share/update.sh` 가 `~/.claude/skills/` 에 설치 → 어느 폴더에서든 요청 한 줄. 사용법은 각 스킬 폴더 `README.md`, 제작자 · 설치 상세는 [`skills/README.md`](skills/README.md). 신지은 제작 스킬 출처 [jieun994/zinis_claude_skills](https://github.com/jieun994/zinis_claude_skills) · `skills/ui-ux-pro-max-skill/` · `skills/im-not-ai/`은 외부 스킬(MIT) 리포 백업으로 자동 설치 대상 제외(폴더 맨 위 `SKILL.md` 없음) — 원본 깃허브 변경을 자동으로 따라가며(ui-ux 매일 · im-not-ai 매주), 그 폴더에서 Claude Code 실행 또는 폴더 README 「설치」의 플러그인 설치로 사용 · 디자인 스킬 백업 `skills/impeccable/` · `skills/taste-skill/` · `skills/hallmark/` · `skills/frontend-design/`도 플러그인 백업이라 자동 설치 대상 제외(매일 원본 깃허브 변경 반영 · Claude Code 플러그인으로 설치), `skills/web-design-guidelines/` · `skills/toss-design-skill/`은 일반 스킬처럼 자동 설치
<!-- CONTENTS:END -->

## SI 프로젝트 하네스 준비 (`agent/PJT-SI-Lifecycle`)

A ~ H 단계 대부분은 추가 설치 없이 동작. 아래 단계만 도구 연결 · 설치 필요. 처음 쓰는 사람은 폴더 안 [`GUIDE.md`](agent/PJT-SI-Lifecycle/GUIDE.md)부터

| <div align="center"><sub>단계</sub></div> | <sub>필요한 것</sub> | <sub>없을 때</sub> |
|:---|:---|:---|
| <sub>A · B · D-1 · D-2 · G-1 · G-2 · H</sub> | <sub>Python 3 · 하네스용 스킬 사본(`share/update.sh`가 자동 준비)</sub> | <sub>—</sub> |
| <sub>C 플로우차트 · D-3 화면설계서의 Figma 파일</sub> | <sub>Claude Code에 Figma MCP 연결</sub> | <sub>Mermaid · HTML 산출물만 생성</sub> |
| <sub>E 디자인</sub> | <sub>디자인 스킬 6종 — ui-ux-pro-max(이 리포 `skills/ui-ux-pro-max-skill` 안내) · impeccable · taste-skill(Node.js 22 이상 · Chrome) · hallmark · frontend-design · web-design-guidelines. 설치 상태 확인 = 하네스 폴더에서 `python scripts/design_track.py skills`</sub> | <sub>설치된 스킬로 대체 진행 · 빠진 검사는 리포트에 표시</sub> |
| <sub>G-3 테스트 실행</sub> | <sub>Node.js · Playwright(`test-runner/README.md`)</sub> | <sub>테스트 실행 생략</sub> |
| <sub>G-4 SEO · GEO 점검</sub> | <sub>(선택) 외부 SEO · GEO 스킬 7종 — 목록 `python scripts/seo_geo.py skills`</sub> | <sub>하네스 자체 점검(12항목)으로 진행</sub> |

- 견본 `samples/pipeline/` = 가상 서비스 「테스트커머스」로 A ~ H 전 단계를 돌린 결과물(실제 고객 자료 없음)
- 단계별 입력 폼(A2UI) 템플릿 `templates/a2ui/` = 단계 질문을 웹 화면 입력 폼으로 받는 연동 개발용 계약(질문 유형 10종 · 폼 14종) — Claude Code 대화 진행에는 불필요, 사용법은 `GUIDE.md` §4.5
- 하네스용 스킬 사본(`.claude/skills/` 7종 · `screen-spec-id/` · `test-runner/`) 출처와 갱신은 [`LINKED.md`](agent/PJT-SI-Lifecycle/LINKED.md)

## 업무 흐름으로 잇기

하네스 · 스킬은 단독으로도 쓰지만, 앞 단계 산출물을 다음 단계 입력으로 넘기면 한 업무 흐름으로 연결

```
제안      rfp-analysis-research → ux-journey-insight → proposal-structure-validation → proposal-slide-builder
          └ agent/proposal 제안 트랙이 이 스킬들을 단계별 자동 호출 · 공수 · 가견적은 같은 하네스의 견적 트랙

SI 구축   agent/PJT-SI-Lifecycle
          A 요구사항 → B PRD → C 플로우 → D IA · 화면코드 · 화면설계 → E 디자인 → F 퍼블리싱 → G 검수
          └ requirements-generator · flowchart-defense · ia-builder · screen-spec-id · qa-master · test-runner를 단계별 호출
          └ H 커뮤니케이션(산출물 규정 · 회의록 · 정기보고 · WBS · 통합관리대장)은 수시

단독 조합  ia-builder (IA) → agent/screen-spec-id (화면ID · 화면명세서) → requirements-generator · wbs-generator
          └ 조합 예시, 순서 강제 없음

QA        qa-master (TC 엑셀 설계) → agent/test-runner (브라우저 수행 · 결과 · 증적 기입)
```

## 업데이트가 내 PC에서 하는 일

| <div align="center"><sub>대상</sub></div> | <sub>동작</sub> |
|:---|:---:|
| <sub>`~/.claude/skills/<스킬>`</sub> | <sub>이 리포의 스킬 설치 · 교체. 리포에서 빠진 스킬은 이 리포가 설치했던 것만 삭제. 원래 있던 같은 이름 스킬은 처음 한 번 `~/.claude/skills-backup-날짜시각/`으로 이동</sub> |
| <sub>`~/.claude/house-style/`</sub> | <sub>HTML 산출물 기본 스타일(`house-style.css` · `base_template_doc.html`)과 공유 규칙(`global-rules.md`) 교체</sub> |
| <sub>`~/.claude/design/`</sub> | <sub>디자인 작업 기준(`design-playbook.md`) 교체 — 내 PC 사본과 내용이 다르면 `.bak` 백업 뒤 교체</sub> |
| <sub>`~/.claude/CLAUDE.md`</sub> | <sub>기존 내용 유지, 맨 끝에 공유 규칙 불러오기 한 줄(`@~/.claude/house-style/global-rules.md`)만 1회 추가. 공유 규칙을 끄려면 이 줄 삭제</sub> |
| <sub>`agent/*/.claude/`</sub> | <sub>하네스가 쓰는 스킬 사본 재생성(`sync-skills.sh` · PJT-SI-Lifecycle은 폴더 안 `sync-linked.sh`) + 하네스 mod(`mods/dy-harness` — 산출물 저장 점검 · 단계 표시 줄) 설치본 갱신</sub> |

- 지금 바로 받기 `bash share/update.sh` · 변경이 없어도 다시 반영 `bash share/update.sh --force`
- 받기 · 되돌리기 중에는 이 리포 안의 git 훅을 끈 채 실행(2026.12.24 보안 점검) — 리포 쪽 스크립트가 받는 순간 실행되는 경로 차단
- 자동 업데이트 해제: Windows `Unregister-ScheduledTask -TaskName 'dykim-share-update' -Confirm:$false` · Mac은 `share/schedule-weekly-mac.sh` 머리말 참고

## 알아 둘 점

- `agent/*/input/` · `output/`에 넣은 고객 자료는 Git 업로드 제외(`.gitignore`)
- `agent/*/examples/`의 완성본은 형식 참고용 — 고객명 · 수치 · 문장을 다른 문서에 재사용 금지
- `agent/proposal/deck-references/`는 관리자 클라우드 예약 작업이 매주 토요일 드라이브 제안서를 학습해 갱신하는 사례 모음(문장 · 도식 · 인포그래픽 · 디자인 요소) — 고객 고유명사 · 수치는 자리 표시로만 남고 학습 상태 파일은 공유 제외. 받는 PC는 읽기만 하면 되고, proposal 하네스가 작업 시작 때 자동으로 참고
- 업데이트 소식은 슬랙 릴리즈노트 채널에 **매일 09:10 전일분을 한 건으로** 게시(2026.12.18 채널 이전) — 항목별 변경 요약 불릿 · 업데이트 없는 날은 생략. 같은 채널에서 봇(dan-i-bot)을 멘션하면 사용법 문의 답변 · 기능 추가 검토 요청 접수(진행 표시 👀 확인 → ⏳ 진행 중 → ✅ 완료)
- **보안**: 이 리포의 모든 브랜치 · 태그 변경은 관리자만 가능, Dependabot · CodeQL · 비밀값 검사 상시 동작. 보안 문제는 공개 이슈 대신 비공개 제보로 — 방법은 [`SECURITY.md`](SECURITY.md)

<!-- RELEASE-NOTES:START — share/build-release-notes.sh 가 미러할 때마다 다시 만든다. 이 사이는 직접 고치지 않는다 -->
## 릴리즈노트

원본 각 폴더 README 의 릴리즈노트를 일자별로 모은 기록 (총 256건 · 최신 2026.12.26). 상세는 항목 이름을 눌러 해당 README 에서 확인

### 공통 반영 사항

모든 하네스 · 스킬에 공통으로 걸리는 전역 규칙. 정본 [`global-house-style/CLAUDE.md`](global-house-style/CLAUDE.md) → `share/update.sh` 가 `~/.claude/house-style/global-rules.md` 로 설치 → `~/.claude/CLAUDE.md` 에서 불러오기. 규칙 변경 이력은 아래 표의 「공통」 구분

| <div align="center"><sub>#</sub></div> | <sub>전역 규칙</sub> |
|:---:|:---|
| <sub>1</sub> | <sub>언어 · 메모리 갱신 · 완료 보고 전 검증 · 환경 기본값</sub> |
| <sub>2</sub> | <sub>HTML 산출물 하우스 스타일</sub> |
| <sub>3</sub> | <sub>거버닝 메시지 문체 (장표·섹션 헤드라인)</sub> |
| <sub>4</sub> | <sub>산출물 파일명</sub> |
| <sub>5</sub> | <sub>자동화 창은 서브모니터로</sub> |
| <sub>6</sub> | <sub>HTML 산출물 수정 이력 메타정보</sub> |
| <sub>7</sub> | <sub>디자인 작업 = 같이 성장</sub> |
| <sub>8</sub> | <sub>구글 드라이브 파일 · 폴더 찾기 = 색인 먼저</sub> |
| <sub>9</sub> | <sub>브라우저 = ego lite 기본</sub> |
| <sub>10</sub> | <sub>하위 에이전트 자동 분담</sub> |

### 일자별 업데이트 항목

| <sub>일자</sub> | <sub>공통</sub> | <sub>하네스</sub> | <sub>스킬</sub> |
|:---:|:---|:---|:---|
| <sub>2026.12.26</sub> |  |  | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> |
| <sub>2026.12.25</sub> |  |  | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> |
| <sub>2026.12.24</sub> | <sub>[global-house-style](global-house-style/README.md)</sub> | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md) · [proposal](agent/proposal/README.md)</sub> | <sub>[Slack-Bot](skills/Slack-Bot/README.md) · [ia-builder](skills/ia-builder/README.md) · [ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> |
| <sub>2026.12.23</sub> |  |  | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> |
| <sub>2026.12.22</sub> |  |  | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> |
| <sub>2026.12.21</sub> |  |  | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> |
| <sub>2026.12.20</sub> |  |  | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> |
| <sub>2026.12.19</sub> |  |  | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> |
| <sub>2026.12.18</sub> |  | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>[im-not-ai](skills/im-not-ai/README.md) · [ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> |
| <sub>2026.12.17</sub> |  | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> |
| <sub>2026.12.16</sub> |  |  | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> |
| <sub>2026.12.15</sub> |  | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> |
| <sub>2026.12.13</sub> |  |  | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> |
| <sub>2026.12.12</sub> |  |  | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> |
| <sub>2026.12.11</sub> |  |  | <sub>[im-not-ai](skills/im-not-ai/README.md)</sub> |
| <sub>2026.12.10</sub> |  |  | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> |
| <sub>2026.12.09</sub> |  | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md) · [proposal](agent/proposal/README.md)</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> |
| <sub>2026.12.08</sub> |  | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> |
| <sub>2026.12.07</sub> |  |  | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> |
| <sub>2026.12.06</sub> |  | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> |
| <sub>2026.12.05</sub> |  |  | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> |
| <sub>2026.12.04</sub> |  | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> |
| <sub>2026.12.03</sub> |  | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md) · [proposal](agent/proposal/README.md) · [test-runner](agent/test-runner/README.md)</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> |
| <sub>2026.12.02</sub> |  |  | <sub>[script-tts](skills/script-tts/README.md) · [ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> |
| <sub>2026.12.01</sub> |  | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> |
| <sub>2026.11.30</sub> |  | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md) · [proposal](agent/proposal/README.md)</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> |
| <sub>2026.11.29</sub> |  |  | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> |
| <sub>2026.11.27</sub> |  | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>[im-not-ai](skills/im-not-ai/README.md) · [ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> |
| <sub>2026.11.26</sub> | <sub>[global-house-style](global-house-style/README.md)</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> |
| <sub>2026.11.25</sub> |  | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> |
| <sub>2026.11.24</sub> |  |  | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> |
| <sub>2026.11.23</sub> |  |  | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> |
| <sub>2026.11.22</sub> |  |  | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> |
| <sub>2026.11.21</sub> |  |  | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> |
| <sub>2026.11.20</sub> |  | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>[im-not-ai](skills/im-not-ai/README.md)</sub> |
| <sub>2026.11.19</sub> |  | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> |
| <sub>2026.11.17</sub> |  | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>[Slack-Bot](skills/Slack-Bot/README.md)</sub> |
| <sub>2026.11.16</sub> | <sub>[global-house-style](global-house-style/README.md)</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>[Slack-Bot](skills/Slack-Bot/README.md)</sub> |
| <sub>2026.11.13</sub> | <sub>[global-house-style](global-house-style/README.md)</sub> | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md) · [proposal](agent/proposal/README.md) · [screen-spec-id](agent/screen-spec-id/README.md) · [test-runner](agent/test-runner/README.md) · [worker](agent/worker/README.md)</sub> | <sub>[Slack-Bot](skills/Slack-Bot/README.md) · [deckslide-design-guideline](skills/deckslide-design-guideline/README.md) · [dev-reading](skills/dev-reading/README.md) · [eli5](skills/eli5/README.md) · [flowchart-defense](skills/flowchart-defense/README.md) · [handoff](skills/handoff/README.md) · [ia-builder](skills/ia-builder/README.md) · [meeting-minutes](skills/meeting-minutes/README.md) · [proposal-slide-builder](skills/proposal-slide-builder/README.md) · [proposal-structure-validation](skills/proposal-structure-validation/README.md) · [qa-master](skills/qa-master/README.md) · [requirements-generator](skills/requirements-generator/README.md) · [rfp-analysis-research](skills/rfp-analysis-research/README.md) · [ux-journey-insight](skills/ux-journey-insight/README.md) · [wbs-generator](skills/wbs-generator/README.md) · [weekly-report](skills/weekly-report/README.md)</sub> |
| <sub>2026.11.11</sub> | <sub>[global-house-style](global-house-style/README.md)</sub> | <sub>[proposal](agent/proposal/README.md)</sub> |  |
| <sub>2026.11.10</sub> | <sub>[global-house-style](global-house-style/README.md)</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>[rfp-analysis-research](skills/rfp-analysis-research/README.md)</sub> |
| <sub>2026.11.06</sub> | <sub>[global-house-style](global-house-style/README.md)</sub> |  |  |
| <sub>2026.11.04</sub> |  | <sub>[test-runner](agent/test-runner/README.md)</sub> | <sub>[qa-master](skills/qa-master/README.md)</sub> |
| <sub>2026.10.19</sub> | <sub>[global-house-style](global-house-style/README.md)</sub> |  | <sub>[rfp-analysis-research](skills/rfp-analysis-research/README.md)</sub> |
| <sub>2026.10.09</sub> | <sub>[global-house-style](global-house-style/README.md)</sub> |  | <sub>[handoff](skills/handoff/README.md)</sub> |
| <sub>2026.09.11</sub> |  | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>[proposal-slide-builder](skills/proposal-slide-builder/README.md)</sub> |
| <sub>2026.09.03</sub> |  | <sub>[proposal](agent/proposal/README.md)</sub> |  |
| <sub>2026.09.02</sub> |  |  | <sub>[eli5](skills/eli5/README.md)</sub> |
| <sub>2026.08.27</sub> | <sub>[global-house-style](global-house-style/README.md)</sub> |  |  |
| <sub>2026.08.20</sub> | <sub>[global-house-style](global-house-style/README.md)</sub> | <sub>[proposal](agent/proposal/README.md)</sub> |  |
| <sub>2026.08.19</sub> |  | <sub>[proposal](agent/proposal/README.md)</sub> |  |
| <sub>2026.08.04</sub> |  |  | <sub>[ia-builder](skills/ia-builder/README.md)</sub> |
| <sub>2026.08.03</sub> |  | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> |  |
| <sub>2026.07.21</sub> |  |  | <sub>[dev-reading](skills/dev-reading/README.md) · [flowchart-defense](skills/flowchart-defense/README.md) · [ia-builder](skills/ia-builder/README.md) · [meeting-minutes](skills/meeting-minutes/README.md) · [requirements-generator](skills/requirements-generator/README.md) · [wbs-generator](skills/wbs-generator/README.md) · [weekly-report](skills/weekly-report/README.md)</sub> |
| <sub>2026.07.20</sub> |  | <sub>[screen-spec-id](agent/screen-spec-id/README.md)</sub> |  |
| <sub>2026.07.16</sub> |  |  | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> |
| <sub>2026.07.15</sub> |  | <sub>[proposal](agent/proposal/README.md) · [worker](agent/worker/README.md)</sub> |  |
| <sub>2026.07.13</sub> |  | <sub>[screen-spec-id](agent/screen-spec-id/README.md)</sub> | <sub>[deckslide-design-guideline](skills/deckslide-design-guideline/README.md)</sub> |
| <sub>2026.07.07</sub> |  | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>[proposal-slide-builder](skills/proposal-slide-builder/README.md) · [proposal-structure-validation](skills/proposal-structure-validation/README.md) · [rfp-analysis-research](skills/rfp-analysis-research/README.md) · [ux-journey-insight](skills/ux-journey-insight/README.md)</sub> |
| <sub>2026.06.14</sub> |  | <sub>[proposal](agent/proposal/README.md)</sub> |  |
| <sub>2026.06.13</sub> |  | <sub>[proposal](agent/proposal/README.md)</sub> |  |
| <sub>2026.06.12</sub> |  | <sub>[proposal](agent/proposal/README.md)</sub> |  |
| <sub>2026.06.11</sub> |  | <sub>[proposal](agent/proposal/README.md)</sub> |  |

### 상세 내역 (월별)

<details open>
<summary><b>2026.12</b> · 66건</summary>

| <sub>일자</sub> | <sub>구분</sub> | <sub>항목</sub> | <div align="center"><sub>내용</sub></div> | <sub>소유자</sub> |
|:---:|:---:|:---:|:---|:---:|
| <sub>2026.12.26</sub> | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>원본 깃허브 업데이트 반영 — v2.15.0 · 커밋 7건(990fab9까지): uipro update 시 설치된 어시스턴트만 갱신 · Windsurf · OpenCode 전역 설치 경로를 실제 읽는 위치로 수정 · 검색 정확도 개선: 약식 hex 색상 매칭 · 쇼핑몰 쿼리 분류 수정 · 한국어 README 번역 갱신</sub> | <sub>김단영</sub> |
| <sub>2026.12.25</sub> | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>원본 깃허브 업데이트 반영 — v2.15.0 · 커밋 6건(5d580c3까지): React 가이드의 RSC 보안 기준 버전 상향 · 디자인 시스템에서 중국어 글꼴 지정을 지역 기본값보다 우선 적용 · 로고 생성 시 --industry 옵션과 브랜드 고유 글자 사용 수정</sub> | <sub>김단영</sub> |
| <sub>2026.12.24</sub> | <sub>공통</sub> | <sub>[global-house-style](global-house-style/README.md)</sub> | <sub>README 전역 규칙 표 최신화 — 6종 → 11종, `CLAUDE.md`에 먼저 들어간 규칙 5종 반영: 언어 · 메모리 갱신 · 완료 보고 전 검증 · 환경 기본값(2026.12.03) · 디자인 작업 = 같이 성장(2026.11.25) · 구글 드라이브 찾기 = 색인 먼저(2026.12.03) · 브라우저 = ego lite 기본(2026.12.09) · 하위 에이전트 자동 분담(2026.12.23), 단이 절 사용자 호칭(2026.12.10) 반영</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>**A2UI 입력 폼 템플릿 추가(웹 화면 연동용)** — 단계마다 묻는 질문을 웹 화면의 입력 폼으로 받는 선언형 계약 `templates/a2ui/` 신설(질문 유형 10종 스키마 `question-types.schema.json` · 폼 색인 `catalog.json` · 단계 · 분기별 폼 14종 `forms/` = 준비 Step 0 ~ 0.3 · Step 0.5 · 갈리는 요청의 후보 선택 · A ~ H · 기능 ID / 어드민 분기 · 연동 개발 안내 `README.md`) · 「기본으로」로 정할 수 없는 질문(SEO · GEO 적용 · 화면 대응 방식 · 퍼블리싱 방식 등)은 자동 기입 금지 표기(`allowAutoDefault: false`) · 테스트 계정 비밀번호 같은 민감 입력은 파일 기록 금지 표기(`secret: true`) · 터미널 대화의 질문은 기존 `rules/*.md` 그대로 · 검증 도구 `scripts/validate_a2ui.py`(표준 라이브러리 · 필수 키 · 질문 유형 · 선택지 · 조건부 표시 대상 · 색인 누락 · 불일치 점검) · 문서 반영 = `GUIDE.md`(준비 · 4.1 구조 · 4.3 도구 · 4.5 A2UI 입력 폼 신설) · `README.md`(폴더 구성 · 용어 · 자주 묻는 질문) · `CLAUDE.md` 폴더 표 · `UPDATE-GUIDE.md` 점검 표 · 함께 정리 = 문서에 빠져 있던 도구 · 양식(`tc_from_json.py` · `admin_screen.py` · `wirekit.py` · `templates/html/` · 관리자 화면 스타일 3종 · WBS · 대장 입력 양식)과 H-4 WBS · H-5 통합관리대장 · `python-docx` 표기 보강 · 시험: 폼 14종 · 질문 88개 검증 통과</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>보안 점검 반영 — 어드민 템플릿 주석(`admin-common` · `admin-krds`) · 이력(`HISTORY.md`)의 고객사 영문 표기를 일반 명칭으로 교체</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>보안 점검 반영 — 1600 덱 템플릿(`deck_1600_template.html`) 메시지 수신을 덱 안 iframe이 보낸 이동 키 8종으로 한정(다른 창이 보낸 메시지로 장이 넘어가던 문제 차단 · CodeQL js/missing-origin-check), 헤드리스 크롬으로 키보드 · iframe 이동 유지 확인, 사내 GitLab 주소를 자리 표시로 일반화(`README` · `README-estimate` · `.env.example`)</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[Slack-Bot](skills/Slack-Bot/README.md)</sub> | <sub>보안 점검 반영 — 소켓 연결에 TLS 1.2 미만 차단 설정 추가(`scripts/slack_mention_bot.py` · CodeQL py/insecure-protocol)</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[ia-builder](skills/ia-builder/README.md)</sub> | <sub>보안 점검 반영 — 결과 예시 엑셀(`samples/결과_예시.xlsx`)의 숨은 외부 연결(다른 PC 파일 경로) · 작성 위치 경로 · 프린터 설정 제거, 시트 · 서식 · 셀 값 동일 · 엑셀 열기 확인</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>원본 깃허브 업데이트 반영 — v2.15.0 · 커밋 3건(813772f까지): CIP 프레젠테이션에 JPEG · WebP 목업 포함 · 검색 시 필수 데이터 파일이 없으면 오류로 중단 · MCP 사전 승인 범위를 번들 서버로 한정</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>사용 가이드 `사용가이드.html` v2.15.0 기준 최신화 — 검색 DB 수치(스타일 80 · 컬러 194 · 서체 조합 74 · 제품 유형 194 · UX 지침 141 · 스택 23 · 추론 규칙 194) · 컬러 토큰 16종 · 추천 예시 재실행 결과 · 스택 감지 불가 시 질문 · 0건 재시도 문구 반영</sub> | <sub>김단영</sub> |
| <sub>2026.12.23</sub> | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>원본 깃허브 업데이트 반영 — v2.15.0 · 커밋 5건(8b5fb8c까지): 갤러리 상태 변경 시 선택 불가 유형·복잡도 필터 해제 · 갤러리 구현 체크리스트에 단계별 체크박스 표시 · 디자인 시스템 검사에서 HTML 속성 경계 내 인라인 스타일 확인</sub> | <sub>김단영</sub> |
| <sub>2026.12.22</sub> | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>원본 깃허브 업데이트 반영 — v2.15.0 · 커밋 2건(1752d28까지): 로고 생성에 WorldRouter 선택 제공자 추가 · 디자인 시스템 BM25 재학습 시 상태 초기화 수정 · 평균 문서 길이 0일 때 오류 방지 처리 개선</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>원본 깃허브 업데이트 반영 — v2.15.0 · 커밋 2건(80b938e까지): 알려진 스택의 컴포넌트 버그 작업 시 Query Contract 순서 명확화 수정 · 한글 등 비ASCII 프로젝트·페이지 이름이 저장 slug에서 구분되도록 수정</sub> | <sub>김단영</sub> |
| <sub>2026.12.21</sub> | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>원본 깃허브 업데이트 반영 — v2.15.0 · 커밋 6건(52f80ca까지): 슬라이드 목표 추론이 --context 검색 전체에 적용되도록 수정 · 슬라이드 차트 막대에서 소수 · 퍼센트 값 지원 · 값이 0이거나 비어 있는 토큰 참조 해석 오류 수정</sub> | <sub>김단영</sub> |
| <sub>2026.12.20</sub> | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>원본 깃허브 업데이트 반영 — v2.15.0 · 커밋 5건(c0bde09까지): 브랜드 에셋 검증에서 .mp4 파일명 허용 및 올바른 파일명 제안 · 디자인 토큰 검증에서 여러 줄 블록 주석 건너뛰기 수정 · 저장한 덱에서 design-tokens.css 상대 경로 연결 수정</sub> | <sub>김단영</sub> |
| <sub>2026.12.19</sub> | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>원본 깃허브 업데이트 반영 — v2.15.0 · 커밋 3건(0e3b53b까지): 디자인 시스템 토큰 검증기에 단일 폰트 패밀리 · 따옴표 누락 경고 추가 · 문자 참조(&#9670; 등)를 16진수 색상으로 잘못 읽던 오류 수정 · components.json의 tsx 설정이 꺼진 경우 .jsx 컴포넌트 탐색 개선</sub> | <sub>김단영</sub> |
| <sub>2026.12.18</sub> | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>제안서 5차 학습 — 협력사 선정 제안서 작업 중 판(69장)의 `<head>` 수정 이력 298줄 · 쪽 렌더 · 장별 텍스트 분석. 협력사 선정형 골격(`skeleton-bid` §5-8 · 선정 기준 축이 장을 이끄는 구조) · 장표 유형 14행 · 학습 범위 · 점검 14항목(`slide-quality-bar`), 강조 구절 · 부정 대비 → 범위(⑧) · 라벨 · 태그 · 영문 층위 · 사례 장 명사구(`writing-style`), A4 비율 골격 · 협력사 도식 · 틀 15종 · 구획 수단 하나 · 명도 단계 등급 · 같은 장 반복 수정 수렴 방향 · 직각 3D 명도형 관찰(`slide-layout-guide` §1 · §2-10 · §4 · §5-2), `check_slides.py --release`에 임시 수치 · CSS로 숨긴 문장 · 삭제 기록 스타일 블록 점검, `check_style.pl` [주의]에 결론 상투 동사 · 「~을 기반으로」 추가. 확인 대기 4건(결론 바 합니다체 · 영문 라벨 · 출처 각주 · 직각 3D 명도형)</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[im-not-ai](skills/im-not-ai/README.md)</sub> | <sub>원본 깃허브 업데이트 반영 — v2.5.4 · 커밋 1건(2b38e63까지): 필자가 직접 쓴 연결어미 쉼표를 지우지 않도록 수정 · 주입된 쉼표만 골라 제거하도록 쉼표 제거 스크립트 개선 · 진단 규칙 · 빠른 규칙 문서에 쉼표 판정 기준 반영</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>원본 깃허브 업데이트 반영 — v2.15.0 · 커밋 2건(0c17f2c까지): 디자인 로고 제공처 MartLLM 주소 수정 · 동기화 시 브랜드명과 코랄·퍼플·민트 팔레트 유지 수정</sub> | <sub>김단영</sub> |
| <sub>2026.12.17</sub> | <sub>하네스</sub> | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>**설치 · 업데이트 안내와 문서 최신화 · 고객사 표기 정리** — 설치 안내(`ONBOARDING.md`)를 지금 설치 방식으로 새로 작성(공유 리포 받기 → `share/update.sh` → 패키지 · 환경 점검 → 하네스 폴더에서 시작 → 첫 요청 · 선택 도구 · 문제 해결) · 업데이트 안내(`UPDATE-GUIDE.md`)를 자동 · 수동 업데이트 · 업데이트 뒤 점검 · 예전 방식 설치 PC 정리로 교체 · 사내 서버 · 접속 설정 안내 삭제(작성 규칙 = `guides/` 한 곳 · `fetch_guide.py`는 `guides/`만 읽는 도구로 단순화 · 출력은 규칙 파일 머리 줄 외 동일 · 이전 판 인자는 호환용으로 유지) · `SKILL.md` · `CLAUDE.md` · `README.md` · `GUIDE.md` · `HISTORY.md` · `guides/` 안내 문구를 지금 구성 기준으로 정리(사본 9종 표기 · 없는 규칙 문서 참조 정리 · 어드민 작성자 기본값 표기) · 고객사 표기 삭제(어드민 견본 화면 코드를 중립 코드 `DEMO`로 · 파일 9개 이름 변경 · 견본 글자 · 주소 정리 · 어드민 SB 결과물은 바꾼 글자 외 동일) · 기준 PRD 샘플 페이지의 주소 표기를 일반 표기로</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>원본 깃허브 업데이트 반영 — v2.15.0 · 커밋 4건(b8120d2까지): init --force 시 사용자 스킬 폴더 덮어쓰기 방지 수정 · 브라질 포르투갈어 검색 별칭 추가 · 브랜드 에셋 검증 시 경로 구분자 처리 수정</sub> | <sub>김단영</sub> |
| <sub>2026.12.16</sub> | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>원본 깃허브 업데이트 반영 — v2.15.0 · 커밋 5건(4c3e245까지): 디자인 시스템 --persist 시 긴 프로젝트·페이지 이름 저장 수정 · 미리보기에서 밑줄·공백이 섞인 로케일 태그 정규화 · 여러 플랫폼 공존 시 CLI가 all 설치를 제안하도록 수정</sub> | <sub>김단영</sub> |
| <sub>2026.12.15</sub> | <sub>하네스</sub> | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>**H-4 WBS 상세판(화면별 진척) 추가** — 작업 · 마일스톤을 보는 기존 WBS는 그대로 두고, 화면코드 기준으로 기획 · 디자인 · 퍼블리싱 · 개발 진척을 담당자별로 체크하는 상세판을 별도 파일로 추가 · 받은 WBS 견본의 단위진척 · 채널별 시트 구성 반영(시트 = 「01.단위진척」 + 단위마다 한 장 · 공정마다 7칸 · 작업 상태 → 진척율 환산 · 예정 진척율 수식 · 묶음별 소계 · 합계 · 변경 이력 색 표시) · `wbs_detail.py`(init · check · build · read · selftest) 신설 · 입력은 D-2 화면 목록에서 생성 · 입력 양식 `templates/communication/wbs-detail.json` · 형태 = 구글 스프레드시트용 엑셀(HTML 판 없음) · 견본 `samples/pipeline/H_communication/TCM-PM-WBS_상세-v0.1-20261215.xlsx` · 시험: 자체 점검 19항목 통과 · 엑셀 재계산 값과 도구 계산 일치(구글 스프레드시트 변환 · macOS 미확인)</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>**준비 Step 0.5에 GitLab 이슈 보드 단계 질문 추가** — 프로젝트 폴더를 GitLab에 만들 때 이슈 보드(칸반)의 단계도 질문: 기본 단계 그대로 / 단계 변경 / 생략 · 기본 단계 = 보드 「Development」(유형:요청 → 유형:협의 → 유형:결정 → 유형:리스크 → 완료) + 보드 「담당자별」(대상:기획 → 대상:개발 → 대상:{고객사}) + 추가 라벨 1개 · `issue_board.py`(show · init · gitlab · selftest) 신설 · 단계 정본 `templates/issue-board/default.json` · 단계 변경은 프로젝트 사본(`output/{slug}/issue-board.json`)을 고쳐 적용 · 미리보기(읽기만) → 확인 뒤 `--apply` · 없는 라벨 · 보드 · 단계만 생성(삭제 동작 없음 · 단계가 있는 보드의 순서 · 설정은 `--align`일 때만 맞춤) · 토큰은 환경 변수 `GITLAB_TOKEN`에서만 읽고 주소 · 명령줄 · 진행 기록 기재 금지 · 진행 기록에 「이슈 보드」 칸 추가 · 시험: 모의 서버 13항목 통과(실제 GitLab 적용 미확인)</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>원본 깃허브 업데이트 반영 — v2.15.0 · 커밋 3건(2fb3173까지): 디자인 시스템 검색 시 파일 저장 옵션은 persist·preview 지정 필수로 수정 · three.js 참고 문서 링크 최신화 · Spectrum 2 출처 URL 수정</sub> | <sub>김단영</sub> |
| <sub>2026.12.13</sub> | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>원본 깃허브 업데이트 반영 — v2.15.0 · 커밋 2건(dc79809까지): RTL 옵션 사용 시 검색 결과가 사라지던 문제 수정 · 디자인 감사 포커스 검사에서 포커스 불가 요소 제외</sub> | <sub>김단영</sub> |
| <sub>2026.12.12</sub> | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>원본 깃허브 업데이트 반영 — v2.15.0 · 커밋 2건(d638695까지): CLI 전역 AutoClaw 설치 경로 감지 수정 · 브랜드 에셋 검증 시 최소 크기 확인 추가</sub> | <sub>김단영</sub> |
| <sub>2026.12.11</sub> | <sub>스킬</sub> | <sub>[im-not-ai](skills/im-not-ai/README.md)</sub> | <sub>원본 깃허브 업데이트 반영 — v2.4.8 → v2.5.4 · 커밋 56건(06e8c3d까지): 어색한 낱말 사전 115개에서 197개로 확대, 영어 직역 표현과 바퀴 비유 탐지 추가 · 단언형 문장 헤딩 패턴(C-13) 신설, 피동 · 쉼표 카운터와 각주 오탐 수정 · 짧은 글의 변경률 경고 임계 완화, 서법 복원을 finalize보다 우선하도록 규정</sub> | <sub>김단영</sub> |
| <sub>2026.12.10</sub> | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>원본 깃허브 업데이트 반영 — v2.15.0 · 커밋 2건(95b29e8까지): 디자인 시스템 모드에서 무시되는 검색 옵션 안내 추가 · Jetpack Compose 참고 링크 두 곳 수정</sub> | <sub>김단영</sub> |
| <sub>2026.12.09</sub> | <sub>하네스</sub> | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>**준비에 프로젝트 폴더 구조 생성 단계 추가** — 프로젝트 시작 때 프로젝트 폴더(받은 자료 · 계약 · 보고 · 확정 산출물을 두는 곳)의 구조를 질문: 구축 프로젝트형(단계별 폴더 55개 · 문서 폴더마다 99. History) / 기본형(Resource · Work · Business · Output · Backup · 폴더 11개) / 내 구조(기준 폴더의 구조 복제) / 생성 생략 · 만들 위치 = 로컬 PC / GitLab / 둘 다 · `project_folders.py`(list · show · create · git) 신설 · 구조 정본 `templates/project-folders/`(파일 추가로 구조 확장) · Git 저장소는 맨 끝 폴더에 `.gitkeep`을 두고 그 파일만 커밋 · 올리기(push)는 확인 뒤 `--push` · 저장소 주소의 토큰 · 비밀번호 거절 · 기존 폴더 · 파일 무변경(없는 폴더만 생성) · 확정본을 둘 자리 기본 대응안(`rules/project-kickoff.md` Step 0.5) · 진행 기록에 「프로젝트 폴더」 칸 추가</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>**E 디자인에 Astryx 추가** — 작업 화면(목록 · 폼 · 설정 · 대시보드)의 틀 · 부품에 Meta의 컴포넌트 시스템 Astryx(meta/astryx · MIT · npm 패키지) 등록 · 사용 방식 2가지(퍼블리싱 방식에 따라 결정 · 퍼블리싱 방식 = 정적 HTML · SCSS · JavaScript / React 가운데 프로젝트마다 확정 · 기본값 미지정 · 값이 없으면 E 착수 확인에서 문의): 제작(React · 사용자 지정 — 화면 원본 `.tsx` → 한 파일 HTML · 원본이 F 퍼블리싱의 출발점) / 참고(정적 · 미정 — 화면마다 맞는 페이지 템플릿과 부품 문서를 구성의 기준으로 · 제작은 `impeccable`) · 디자인 스킬 6종과 별개(스킬 아님 · 작업 폴더마다 판 고정 설치 · 자동 갱신 제외) · `design_track.py astryx`(setup · run · export · status) 신설 · 내보낸 화면에 `lang` · `data-screen` · 수정 이력 메타 · 웹폰트 자동 반영 · 추적 점검 · 화면 깨짐 측정 · 시안 보드 그대로 사용 · F-1 확인 표에 「퍼블리싱 방식」 행 신설(기본안 없이 확정) · React 방식의 퍼블리싱 구성 추가(`rules/publishing.md` §2.1 · `publish_track.py init --method` · `design_track.py astryx export --flat`) · 양식 `templates/design/astryx/` · 시험: 주문 내역 화면 1장 설치 → 내보내기 → 추적 6/6 → 측정 → 시안 보드(Windows · macOS 미확인)</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>발표본 확인 대기 3건 결정 반영 — 3D 인물 그림 · 생성형 인물 사진 간지 = 제출본 · 발표본 모두 허용(`slide-quality-bar.md` §2 아이콘 · 사진 줄), 헤드라인 = 명사형 유지(`writing-style.md` §3-3), 밝은 3D 아이콘형 = 하우스 기본 덱 선택지 추가(`slide-layout-guide.md` §4-4 · `slide-builder` 0-1 · `design-system` · `deck-dark-style-guide` 골격 선택지 연결)</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>원본 깃허브 업데이트 반영 — v2.15.0 · 커밋 3건(9ea32ac까지): 슬라이드 도메인 키워드를 단어 단위로 일치시키도록 수정 · 「다크 모드 없이」 요청을 다크 모드 요청으로 오인하는 문제 수정 · 제거 시 사용자가 만든 같은 이름 스킬 폴더를 보존하도록 개선</sub> | <sub>김단영</sub> |
| <sub>2026.12.08</sub> | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>발표본(PT) 학습 — 구축 제안 PT 발표본 56장(이미지 PDF)을 쪽 이미지로 판독해 제출 요약서 52장과 쪽마다 대조. `skeleton-bid.md` §5-7 요약서 → 발표 재구성 골격(장 간지 · 과제 간지 · 과제 아이콘 체계 · 빼는 것 · 더하는 것), `writing-style.md` §3-3 발표 문장 변환 10유형, `slide-layout-guide.md` §2-9 표 → 도식 38종, `slide-quality-bar.md` §0 · §1 · §5(재구성형 발표본 점검 3줄) · `release-packager` 발표용 파생본 분기, `deck-references` R-0035 새 줄 49개(원문 겹침 0)</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>원본 깃허브 업데이트 반영 — v2.15.0 · 커밋 3건(a3cceff까지): 디자인 시스템 스크립트의 파이썬 3.9 호환성 수정 · 스킬 참조 문서에 목차와 SKILL.md 직접 링크 추가 · 검색 실행 조건을 명시해 스킬 호출 기준 개선</sub> | <sub>김단영</sub> |
| <sub>2026.12.07</sub> | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>원본 깃허브 업데이트 반영 — v2.15.0 · 커밋 3건(ad81b31까지): 다크 모드 스타터의 카드·보조 버튼 색상 해석 오류 수정 · Windows에서 shadcn_add가 npx를 PATH로 찾도록 수정 · UTF-8이 아닌 출력 환경에서 shadcn_add 중단 문제 수정</sub> | <sub>김단영</sub> |
| <sub>2026.12.06</sub> | <sub>하네스</sub> | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>**E 디자인에 taste-skill 추가** — 설득 화면(메인 · 랜딩 · 소개 · 프로모션) 제작 스킬로 `taste-skill` 등록(디자인 스킬 5종 → 6종) · 한 화면의 제작 스킬은 하나: 설득 화면 `taste-skill` · 작업 · 읽기 화면 `impeccable` · 관리자 화면 템플릿(화면 계약의 `mode`로 판별 · 미설치 · Node.js 22 미만 · Chrome 미설치 · 레퍼런스 지정이면 전 화면 `impeccable`) · 순서: E-1 방향 정하기(키트 복사 → 브리프 → 문구 → 화면 계획 → 뽑기 → 첫 화면 미리보기) → E-2 설득 대표 화면 + 마감 게이트 → `DESIGN.md` → 작업 대표 화면 → 다섯 렌즈 검사 → E-3 화면별 첫 화면 · 구역만 새로 뽑아 전 화면 제작 · 확인 후 진행 지점: E 착수 형태 확인의 「제작 스킬 배정」 한 줄 · E-1 GATE에서 뽑기 결과 · 구역 계획 · 첫 화면 미리보기 확정 뒤 본 제작(다시 뽑기 · 둘째 팔레트 · 브랜드 색 · `impeccable` 전환 선택) · E-2 GATE에 게이트 결과 · 면제 · 대체 사진 보고(`GATE: PASS`는 시안 확정의 대체 불가) · 무인 실행은 대표 화면까지 · 도구: `design_track.py kit`(키트 복사 · 판 대조 · 수정본 되돌리기) · 모듈 스크립트 화면의 측정 · 캡처를 127.0.0.1 경로로 전환 · 발송용 이미지 이어 붙이기 · `skills`(6종 · Node.js 판 표시) · `skills_update.py`(플러그인 5종) · 퍼블리싱 F-1에 키트 반입 / 다시 짜기 확인 행 · 키트(파일 1,594개 · 약 39 MB)는 리포 미수록</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>원본 깃허브 업데이트 반영 — v2.15.0 · 커밋 2건(10c9400까지): 미리보기 글꼴 이름에 허용 문자만 쓰도록 검증 강화 · 터키어 README에 UI 방향 미리보기 안내 반영</sub> | <sub>김단영</sub> |
| <sub>2026.12.05</sub> | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>원본 깃허브 업데이트 반영 — v2.15.0 · 커밋 3건(d13dcbe까지): 디자인 시스템 생성 시 라이트 모드 명시 요청 반영 수정 · 검색에 번체 중국어 별칭과 CJK 타이포그래피 처리 추가 · 아랍어 README 번역 추가 · 한국어 README 번역 갱신</sub> | <sub>김단영</sub> |
| <sub>2026.12.04</sub> | <sub>하네스</sub> | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>**SEO · GEO 단계별 적용 · PRD 명시** — SEO · GEO를 G-4 점검에 더해 앞 단계부터 반영하는 구조로 변경 · 값 「SEO · GEO 적용」(대상 / 대상 제외 — 사유 / 미정) 신설 · 준비 단계와 B PRD · D 설계 · E 디자인 · F 퍼블리싱 진입 때 먼저 확인(D · E · F는 답 전 시작 보류 · 개발 단계는 추후 반영 예약) · 대상이면 PRD에 명시(본문 머리 줄 · 성공 기준 · 프로젝트 스펙 9절 필수 5행 · 정책 `POL-SEO-01~04` · 화면 상세 「검색 · AI 노출」 행) + `build_prd.py` 기재 점검(주의가 남으면 PRD 확정 보류) · D-1 IA 비고의 색인 표기 · D-3 화면설계서 입력 `seo` 칸과 시트의 「검색 · AI 노출」 블록 · 설계 점검 `seo_geo.py plan` · E 시안 구조 점검 `seo_geo.py check --stage design`(실패 = 「상」) · F 자체 점검과 G-4의 화면설계서 대조 `check --frd` · 재점검 리포트의 개정 이력 승계 `report --prev` · `init_project.py --seo` · `sb_to_prd.py --seo` · 정본 `rules/seo-geo.md` §3 · 견본 갱신(PRD v0.3 · IA v0.3 · 화면설계서 v0.4 · G-4 리포트 v0.2 — 사람 확인 미흡 6 → 3 · 지적 13 → 12건)</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>**G-4 SEO · GEO 점검 추가** — G 검수 아래 검색 · AI 답변 노출 12항목 점검 신설(검색 유입 대상 서비스일 때 · 퍼블리싱 화면이 생긴 뒤) · `scripts/seo_geo.py`(check = 자동 점검 42개 + 사람 확인 10건 병합 · report = 리포트 원고 · skills = 외부 스킬 준비 점검 · 네트워크 미사용) · 규칙 `rules/seo-geo.md`(단계별 예방 항목 B · D-1 · D-3 · F · 지적 되돌리기 · 개발 · 운영 인계 · 금지 사항) · PRD 프로젝트 스펙 양식에 「검색 · AI 답변 노출」 절 추가 · 외부 SEO · GEO 스킬 7종 등록(선택 설치 · 스킬 폴더 단위 `skills_update.py install` · 플러그인 통째 설치 금지 · 판 고정 `.pin`) · 산출물 폴더 `G-4. SEO-GEO점검/` · 견본 `samples/pipeline/G4_seo-geo/`(메인 1장 대상 · 지적 13건) · `doctor.py` 견본 재현 점검 추가</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>원본 깃허브 업데이트 반영 — v2.15.0 · 커밋 4건(0cc7527까지): 미리보기 UI 방향 분리 옵션(--ui-direction) 추가 · 사내 대시보드 디자인 시스템에 앱 셸 패턴 적용, 블러 스타일 제외 · 갤러리 시대 필터 크기 축소 개선 · 한국어 README 번역 갱신</sub> | <sub>김단영</sub> |
| <sub>2026.12.03</sub> | <sub>하네스</sub> | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>**G-3 테스트 실행 실증 · 시안 화면 깨짐 측정 추가** — G-3 PC 1회차 실증(퍼블리싱 견본 메인 1장 대상 · test-runner Playwright 경로 · Pass 2 · Fail 0 · Block 7 · 실행 제외 241) · 견본 `samples/pipeline/G3_testrun/`(결과 엑셀 · HTML 리포트 · 증적 18장 · 회차 기록) · G-3 규칙 보완(로컬 서버 `scripts/serve.py --port 0` · 실행 제외 사유와 기록 자리 · 도착 화면 미제작 = Block · `[확인 필요]` = 수행 뒤 판정 보류 · Playwright 명령 줄) · `design_track.py`에 화면 깨짐 측정(`measure` — 문서 폭 넘침 · 화면 밖 요소 · 작은 누르는 영역) · 화면 목록 대조(`--screens`) · 화면 계약에 와이어 글자 수록 · 좁은 폭 첫 화면 이미지 · 디자인 견본 계약 갱신(화면 9 · 요소 86) · test-runner 정본 결함 23건은 원본 리포 반영 대기</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>**H-4 WBS · H-5 통합관리대장 추가** — 커뮤니케이션 단계에 WBS와 통합관리대장(이슈 관리 대장 · WBS · 인력 현황) 추가 · 형태 = 구글 스프레드시트용 엑셀 + 문서형 HTML 동시 생성 · `scripts/pm_ledger.py`(wbs · ledger · read · check) · `pm_ledger_html.py`(기준일 스냅샷) · 입력 양식 `templates/communication/wbs.json` · `ledger.json` · 사본 `wbs-generator` 추가(스킬 7종) · 산출물 폴더 `H-4. WBS/` · `H-5. 통합관리대장/` · 견본 `samples/pipeline/H_communication/` · 후속 정리(이슈 값 이름 상 · 중 · 하 · 상위 행 상태 수식 · 공휴일 고정 `--pin-holidays` · 제헌절 2026년부터 포함 · 엑셀 「개정이력」 시트와 HTML 개정 이력 일치)</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>**외부 연동 디자인 스킬 하루 1회 갱신** — `scripts/skills_update.py`(status · update · daily) · 세션 시작 훅(`.claude/settings.json`)과 디자인 준비 점검에서 그날 첫 실행 때 최신 판 확인 · 갱신 · 실패해도 단계 진행 · 미설치 스킬 자동 설치 제외 · 끄기 `PJT_SKILLS_UPDATE=off`</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>**E-1 레퍼런스 문의 · 시안 품질 하한 보강** — 시안 제작 전 레퍼런스 1 ~ 3개(주소 · 이미지) · 실제 자료 · 피할 것 문의 → 캡처와 9항목 실측표(`design_track.py ref` · `scripts/chrome_cdp.py`) → 방향 후보 · 첫눈 판정의 기준 · 품질 하한에 빈 사진 자리 · 자리 표시 글자 금지와 시안용 대체 사진(CC0 · 출처 기록) 추가 · 답 없이 고른 방향은 「사용자 확정 전」 표기 · 견본 메인 시안 재제작(반려본은 `E_design/work/rejected-20261203/` 보관)</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>**남은 단계 검증 · Windows · macOS 동일 동작** — G-2 테스트케이스 견본(TC 250건 · `scripts/tc_from_json.py`) · 자연어 요청 해석 모의 검증(요청 문장 71개 · 빈 곳과 모순 37건 반영) · 실행 환경 점검 `scripts/doctor.py` · `requirements.txt` · 관리자 화면에 관리자 템플릿 적용(`admin_screen.py` · `wirekit.py`) · `si-lifecycle` mod 수록(`mods/si-lifecycle/` · 저장 직후 규칙 점검 · 단계 표시 줄) · 견본의 실주소 표기 · 「없음」 표기 정리 · macOS 실제 실행은 미확인</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>**G-1 재검토 검증 · 「상」 되돌리기** — 검수 「상」 6건을 앞 단계 견본에 반영하고 그 항목만 재검토 · 견본 v0.2 교체(PRD · 플로우차트 · IA · 화면명세서 · 화면설계서 · QA 검토 리포트) · 관리자 주문 상세 창 추가(화면 11개) · 재검토에서 나온 지적 3건(상 1건은 같은 차수에 반영) · G-1 규칙에 재검토 절차 추가(고치는 순서 · 리포트 버전 올림 · 「재검토」 장 · 지적 번호 `R-01`) · `scripts/build_doc.py`가 개정 이력 표를 HTML 수정 이력 주석으로 반영</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>**G-1 검수 검증 · 문서형 HTML 도구 추가** — 견본 PRD · 플로우차트 · 화면설계서를 `qa-master` QA 검토(모드 2)로 검수한 리포트 수록(`samples/pipeline/G1_review/` · 지적 39건 = 상 6 · 중 22 · 하 11 · 확인 필요 15건 · 형태 = HTML 문서형 + 원고 md) · 전용 도구가 없는 단계의 HTML 형태를 만드는 `scripts/build_doc.py` 신규(md 원고 → 문서형 HTML · 장 헤드라인 · 큰 숫자 줄 · Mermaid · 문서 ID 줄바꿈 방지 · `--check`) · G-1 규칙 보강(들어가기 전 점검 = `build_prd.py --check` · `build_frd.py --check` · PRD 반영 여부 / 리포트에 검토 범위 · 방어설계 보강 분기 반영 표 · 되돌릴 곳 추가 / E 디자인 시안 검사의 되돌릴 것과 대조)</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>**단계 구성 재편(A ~ H)** — A 요구사항 정의 · B PRD(서비스 기능 및 정책정의 · 화면 대응 방식 반응형 / 적응형 명시) · C Service Flow · D IA & 화면코드 & 화면설계(D-1 · D-2 · D-3) · E 디자인(E-1 디자인 방향 수립 · E-2 시안 제작 · E-3 상세 디자인 제작 신설 — 화면코드 기준 전체 화면 · 누락 0) · F 퍼블리싱 신설(F-1 마크업 환경 확인 · F-2 전체 화면 퍼블리싱 — 기본안 HTML · SCSS · JavaScript · F-3 코딩리스트 — 화면코드 ↔ 디자인 화면 ↔ 퍼블리싱 화면 · 링크는 새 탭) · G 검수(G-1 문서 검수 · G-2 테스트케이스 생성 · G-3 테스트 실행 및 결과 기입) · H 커뮤니케이션 신설(H-1 산출물 관리계획서 — 프로젝트 시작 때 먼저 안내 · H-2 회의록 `meeting-minutes` · H-3 정기보고 `weekly-report` · 수시) · 트랙 구분 폐지(A → G 한 흐름) · 자연어 요청 해석 추가(요청 문장 → 단계와 스킬 · 에이전트 제시 → 입력 확인 → 형태 확인 → 실행 · `rules/routing.md`) · 모든 단계에 산출물 형태 확인(기존 규격 문서 / HTML / 내 양식 · 제작 사이즈) 추가 · 산출물 폴더와 견본 폴더 이름 변경(`B. PRD/` · `samples/pipeline/B_prd/` 등) · 규칙 `rules/publishing.md` · `rules/communication.md` · 도구 `scripts/publish_track.py` 신규 · HTML 산출물은 스타일을 먼저 확인(기본 스타일 = PRD · 코딩리스트 계열 · 골격 `templates/html/문서형.html`) · 사용 가이드 `GUIDE.md` 신설(단계 구성 · 흐름 도식 · 요청 방법)</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>**디자인 트랙 견본 수록 · 보강** — 테스트커머스 메인 한 장을 A → B → C로 끝까지 진행한 견본 수록(`samples/pipeline/D_design/` · 디자인 시안 프롬프트 · 시안 보드 · 대표 화면 · 상태 시안 · `DESIGN.md` · 발송용 이미지 · 시안 검사 리포트 · 검사 원자료) · 견본 제작에서 드러난 것 보강: 화면 계약에 번호 없는 영역(머리 · 바닥의 글자 · 아이콘) 수록과 추적 점검 참고 알림 · 좁은 폭(390) 이미지 캡처 방식 수정 · `export --shots --narrow` · 이동 링크 규칙 · 화면 모드 한글 표기 · 문서 · 양식 · 도구 문구 표현 정리(「이동 표시 누락」 등)</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>**디자인 트랙 신설** — 본선 옆에 A 디자인 방향 · B 시안 제작 · C 시안 검사 추가(단계 번호 유지 · 요청 시 시작 · 화면설계서 뒤 / PRD 뒤 / 자료 없이 바로) · 디자인 스킬 5종 역할 분담: `ui-ux-pro-max` 자료 조사 · `impeccable` 주 제작 · `hallmark` AI 티 점검 · `web-design-guidelines` 규칙 검사 · `frontend-design` 빠른 시안 · 화면 계약(`contract.json`)으로 화면설계서 번호와 시안 요소(`data-sb`)를 대조하는 추적 점검 · 시안 보드 · `scripts/design_track.py` · `rules/design-track.md` · `guides/design-draft.md` · `templates/design/` 신규 · 스킬은 사본 없이 외부 연동(원본 리포 환경은 매일 자동 갱신)</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>**이름 변경(2차)** — 착수에 한정되지 않고 착수부터 종료까지 한 흐름으로 진행한다는 뜻을 담아 에이전트 · 리포 · 작업 폴더 이름을 `PJT-Kickoff` → `PJT-SI-Lifecycle`로 변경(같은 날 `PJT-Lifecycle`로 바꾼 뒤 사용자 지시 「이름은 PJT-SI-Lifecycle로 적용할께」로 확정) · 문서 · 생성 도구 표기 · 원격 주소 반영 · 스킬 식별자(`feature-spec`)와 설치 경로는 유지</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>다크 일러스트형 덱 양식 추가 — 발표용 사전제언 덱(33장)을 쪽 이미지 · CSS · 스크립트까지 실측해 골격 `template/deck_1600_dark_template.html`(1600×900 · 어두운 한 톤 바탕 · 포인트 1색 7토큰 · 흰 모형풍 그림 자리 · 화면 틀 칸 상태 4종 · 발표자 노트/타이머 · 견본 D01–D11)과 스타일 기록 `references/deck-dark-style-guide.md`(판형 · 색 · 크기 · 그림 · 도식 문법 · 기존 규칙과 다른 곳 · 점검표) 신설. `deck-references` R-0026 새 줄 41개. `CLAUDE.md` · `slide-builder` · `design-system` 골격 선택지에 연결(기본 골격은 그대로)</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**★ 영업 대응 · 사업제안 통합** — `agent/sales-quotes`(Sales & Quotes)를 이 폴더의 **견적 트랙**으로 통합, 제안서 작성 7단계는 **제안 트랙**. 통상 흐름 = 가견적 먼저 → 본 제안. 라우터 `ORCHESTRATOR.md`(트랙 판별 · 가견적 → 제안 연계 · 같은 `_workspace/{프로젝트}` · `STATE.md` 이어 쓰기 · 공수 정본 = 견적 트랙) 신설, 트랙 문서 = `ORCHESTRATOR-proposal.md` · `ORCHESTRATOR-estimate.md` · `README-proposal.md` · `README-estimate.md`, `CLAUDE.md` 하나로 합침(공통 규칙 · 민감자료 정책 공통화 · 두 트랙 동작 규칙 원문 유지), 이름이 겹친 파일 정리(`agents/estimate-qa.md` · `template/estimate_base_template.html` · examples 인덱스 합침), 일괄 점검 분기 `scripts/check_all.py`(`--track` · 자동 판별 → `check_all_proposal.py` · `check_all_estimate.py`), 두 하네스의 input · output · _workspace 프로젝트 폴더 전부 이 폴더로 이동(내용 변경 없음)</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>일괄 점검 스크립트 `scripts/check_all.py`(통합 뒤 `scripts/check_all_proposal.py`) 신설 — 파일명 · 수정 이력 · 문체(check_style) · 장표(check_slides) · 변경분(diff_deck)을 한 번에 실행(`--latest` · `--prev auto` · `--ws` · `--round` · `--release`), 마지막 줄 「결과: 통과 / 보완 필요」. `ORCHESTRATOR.md`(통합 뒤 `ORCHESTRATOR-proposal.md`) S4 · S6 · S7과 도구 표 반영, Windows는 Git에 든 perl 자동 탐색. 리포 `mods/dy-harness`(산출물 저장 점검 · 단계 표시 줄 · `/harness-check`) 설치 대상에 포함</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**★ `agent/proposal`로 통합** — 이 하네스는 `agent/proposal`의 견적 트랙이 됨. 규칙 · 학습 내용 · 산출물 그대로, 파일 이름만 정리(`ORCHESTRATOR-estimate.md` · `README-estimate.md` · `agents/estimate-qa.md` · `template/estimate_base_template.html` · `scripts/check_all_estimate.py`), `CLAUDE.md`는 통합 `CLAUDE.md`의 「견적 트랙」 · 「공통 규칙」 · 「민감자료 정책」으로, examples 인덱스는 통합 `examples/INDEX.md`로. 가견적 → 제안 연계(같은 `_workspace/{프로젝트}` · `STATE.md` 이어 쓰기 · 공수 정본 = 견적 트랙) 신설</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>일괄 점검 `scripts/check_all.py`(통합 뒤 `scripts/check_all_estimate.py`) 신설 — 파일명 · 수정 이력 · 발명 클래스 · 샘플 유출 · 스타일 주입(마커 미치환 · 정의 없는 CSS 변수 · 중괄호 균형 · 물결표) · 옛 수치 잔존(`--old`) · 검산(`--calc`) · `STATE.md` 미답 질문 수를 한 번에 실행. `ORCHESTRATOR.md` 렌더 2경로 · 업데이트 프로토콜 5단계 · `agents/qa.md`(통합 뒤 `ORCHESTRATOR-estimate.md` · `agents/estimate-qa.md`) 반영. 리포 `mods/dy-harness`(산출물 저장 점검 · 단계 표시 줄 · `/harness-check`) 설치 대상에 포함</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[test-runner](agent/test-runner/README.md)</sub> | <sub>회차 마무리 일괄 스크립트 `scripts/check_all.mjs` 신설 — `--finish`로 종료 시각 기록 → 결과 엑셀 → HTML 리포트를 이어서 실행하고 자기검증 6항목(범위 대비 결과 · 판정 기록 · 증적 · 비밀값 · 엑셀 기입 수 · 리포트 메타)을 한 표로 출력, `--latest`로 수행 도중 점검. `ORCHESTRATOR.md` Phase 5 · `agents/reporter.md` · `scripts/README.md` 반영. 리포 `mods/dy-harness` 설치 대상에 포함</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>원본 깃허브 업데이트 반영 — v2.15.0 · 커밋 3건(eceaaca까지): 설치 CLI 재시도·부분 실패·버전 업데이트·타임아웃 처리 강화 · 검색에 중국어·일본어 제품 검색 별칭 추가 · 터키어 README 번역 추가 · 한국어 README 번역 갱신</sub> | <sub>김단영</sub> |
| <sub>2026.12.02</sub> | <sub>스킬</sub> | <sub>[script-tts](skills/script-tts/README.md)</sub> | <sub>최초 등록 — 한국어 스크립트 → MP3 변환 스킬 신설, edge-tts 음성 3종(선희 · 인준 · 현수) · 마크다운 정리 · 장표별 분할 · 문장 단위 자막 · 영문 약어 발음 사전 · 미리 보기, 플러그인 매니페스트 포함</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>원본 깃허브 업데이트 반영 — v2.15.0 · 커밋 4건(ec59711까지): 디자인 시스템 페이지 유형 키워드를 단어 단위로 매칭하도록 수정 · var로 시작하는 하드코딩 폰트 이름 오탐 수정 · 검색 CLI의 호환되지 않는 옵션 조합 검증 추가</sub> | <sub>김단영</sub> |
| <sub>2026.12.01</sub> | <sub>하네스</sub> | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>**이름 변경** — 에이전트 · 리포 · 작업 폴더 이름을 `PJT-Planning-Kickoff-Agent` → `PJT-Kickoff`로 변경 · 문서 · 생성 도구 표기 · 원격 주소 반영 · 스킬 식별자(`feature-spec`)와 설치 경로는 유지</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>**화면설계서 하위 번호 · 화면 플로우(선택 사항)** — 사용자 지시 반영: 하위 번호 = 부모 번호-순번(`4-1` · `4-2` · 팝업 · 상태 조각 포함 · `P1` · `S1` 폐지) · 화면설계서 시트 사이 연결선과 화면 플로우맵(`flowmap.html`) 추가 — 5단계에서 적용 여부 질문 후 확인 때만 생성(`--screen-flow`) · 2단계 플로우차트와 단계 · 이름 · 산출물 구분 · 연결선 = 그레이톤 · 굵기 6 · 점검 규칙 보강(번호 형식 · 순번 · 영역 안팎 · 1:1) · 견본 9장 재작성</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>**화면설계서 FRD 시트 · 플로우차트 템플릿 스타일 · Figma 생성** — 사용자 지정 양식 2종 반영: 화면설계서 = Figma 「[기획][ETRIBE] 화면설계 가이드」 시트(`guides/frd-writing.md` · `build_frd.py` · 와이어 키트) · 플로우차트 = Flowchart Template 스타일(`guides/flowchart-rules.md` §3 · `flow_to_figma.py`) · 받은 Figma 디자인 파일 · 페이지에 전송 · 조립으로 즉시 생성(`frd_to_figma.py` · `figma_build.js`) · 테스트커머스 화면설계서 9장 견본 · 단계별 검증 순서 3 · 6 완료 · 종전 2560 시트는 선택지로 유지</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>원본 깃허브 업데이트 반영 — v2.15.0 · 커밋 2건(b9f48bb까지): 파싱 불가한 HEX 색상의 ANSI 견본이 빈 값 반환하도록 수정 · 우크라이나어 README 추가 · 한국어 README 번역 갱신</sub> | <sub>김단영</sub> |

</details>

<details>
<summary><b>2026.11</b> · 78건</summary>

| <sub>일자</sub> | <sub>구분</sub> | <sub>항목</sub> | <div align="center"><sub>내용</sub></div> | <sub>소유자</sub> |
|:---:|:---:|:---:|:---|:---:|
| <sub>2026.11.30</sub> | <sub>하네스</sub> | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>**단계 연결 스크립트 · 2~4단계 양식과 견본** — `ia_to_prd.py`(IA · 채번 결과 → PRD IA 장 · 본문 화면 목록 · 화면 목록) · `sb_to_prd.py`(화면설계서 Description → PRD 화면 상세 초안) · 2단계 플로우차트 문서 양식(`templates/flow/`)과 견본 · 화면 연결 표 · 3단계 IA 입력 양식(`templates/ia/`)과 견본 · 4단계 설정 · 화면 목록 견본</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>**5단계 본선 + QA 트랙 구성** — `requirements-generator` · `qa-master` · `test-runner` 사본 포함 · 1단계 = 요구사항 추출 · 정의(요구사항 정의서) → PRD 생성(`req_to_prd.py`로 요구사항 장 이관) · 5단계 끝 검수(QA 검토) · QA 트랙 6단계 테스트케이스 설계 · 7단계 테스트 실행(결과는 6단계 TC 엑셀에 기입) · 단계 단독 작업 규칙(`rules/stage-single.md`) · 검수 · QA 트랙 규칙(`rules/qa-track.md`)</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>**2단계 Flow에 방어설계 점검 연결** — `flowchart-defense` 스킬을 사본으로 포함(`.claude/skills/flowchart-defense/`) · Mermaid 초안 뒤 패턴 1~8 순회 점검 · 보강은 `[추가]` · 추정은 `[추정]` 표기와 패턴 근거 · 플로우별 방어설계 점검 표 · 확인 항목은 PRD 미결 · 가정으로 이관 · 고객 제공 플로우차트는 같은 스킬로 검토 · 보강 · 3단계 `ia-builder`와 함께 단계 연동 스킬 2종 구성</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>**독립 리포 분리** — `Dykim-Agents-Skills`의 `agent/feature-spec-sb`에서 `PJT-Planning-Kickoff-Agent`(비공개)로 이전 · `ia-builder` · `screen-spec-id` 사본 포함(`LINKED.md` · `sync-linked`) · 클론 뒤 동기화 단계 삭제 · `output/` 추적 제외 · 구판은 원본 리포 `agent/old/feature-spec-sb` 보관</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>**착수 1단계 PRD = 추적형 PRD (디벨롭 2차)** — 사용자가 지정한 PRD 페이지를 샘플이자 기본 규격으로 채택 · 원고 md 세트 → `build_prd.py` → 단일 HTML(요구사항 · 정책 · 화면 · 기능 행 · 데이터 연결, 영향 범위 판, 목록 · 점검 장) · 연결 점검(`--check`) · 원고 양식 `templates/prd-trace/` · 작성 규칙 `guides/prd-trace-guide.md` · 가상 서비스 견본 `samples/pipeline/01_prd/` · 2~5단계 승인 때 PRD 재빌드 · 2단계 Flow 기본 매체 = Mermaid + Figma</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>**5단계 파이프라인 재편 (디벨롭 1차 · 뼈대)** — 프로젝트 착수 순서를 PRD 추출 → Flow 추출 → IA 생성 → 화면명세서 생성(`screen-spec-id` 연결) → 화면설계서 작성으로 변경 · 모든 단계에 산출물 형태 사전 질문(기본 규격 + 샘플 제시 · 양식 파일 수용) 추가 · 화면설계서 기본 형태 = HTML 파일 + Figma 파일(Figma MCP) · 산출물 계약 `rules/output-contract.md`(ID · 폴더 · 파일명 · 진행 기록) · `scripts/init_project.py` · `templates/pipeline/progress.md` 신설 · 차용 출처 `THIRD-PARTY-NOTICES.md`</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>제안서 3차 학습 — B자산운용 홈페이지 재구축 최종본 묶음(제안서 150장 · 요약서 52장 · 인력 프로필 26쪽 · 디자인 컨셉 3종)과 작업본 3판을 장표 코드로 대조. 과제가 장을 끌고 가는 구축형 골격 · 컨소시엄 합본 · 제출 묶음(`skeleton-bid` §5-4–5-6), 사람이 고친 헤드라인 7유형 · 두 절 헤드라인(`writing-style` §3-1 · §3-2), 구축형 도식 27종 · 초안에서 사람이 바꾼 배치(`slide-layout-guide` §2-8 · §5-1), 장표 유형 12종 합격선 · 제출 전 점검(`slide-quality-bar`), RFP 작성 지침 대조표(`release-packager` STEP 1-1), 이전 덱 복제 금지 · PDF에서 깨지는 배경 시험 표(`deck-production-playbook` §1-1 · §7). `check_slides.py` 절 번호 · 숨은 잔재(`--release`) · PDF 배경, `check_style.pl` 조사 · 절대 약속 추가, 락업 골격 구축형 견본 K01–K08, `deck-references` 새 줄 89개. 주간 학습에 원문 겹침 검사 추가(`deckref_tool.py check · overlap` — 덱 문장을 그대로 옮긴 새 줄과 원문을 찾지 못한 덱의 새 줄 차단), 기존 줄 약 100곳을 같은 구조의 다른 말로 교체</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>문서형 도식 색 수정 — `diagrams.css`에 색 기본값을 넣어 문서형에서도 연결선 · 협력 원 표시, 강조색은 컬러 3종의 Primary를 따라감(검산본 모양 변화 없음) / 스타일 기준 지시 통일 — examples · `--brand` 기준 문장을 전역 정본 문서형 · 컬러 3종 기준으로 정리 / 타입 D 인테이크에 정본 입력 파일 · AS-IS 실측 가능 여부 추가</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>개념도 코드 이름 일반화 — 색 그룹 `core` · `partner` · `external` · `infra`, 색 변수 `--eco-black` · `--eco-dark` · `--eco-deep`. 옛 이름을 쓴 spec · 빌더 · HTML은 `eco_names.py`가 자동 변환(모양 변화 없음)</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**★ `agent/prd` 통합** — 타입 D 기초 PRD(RRD) · `STATE.md` 업데이트 절차 · 산정 단위 확인(`02a_units.md`) 편입, `references/rrd-spec.md` · `state-template.md` 신설 / 최근 작업 기준 현재 양식 `report-spec.md` §1-2 신설 / 렌더 기본 = 전역 정본 문서형, `build_report.py`는 검산 전용 / 입출력 폴더 `input-{YYMMDD}_{사업명}` · 파일명 `업무명-문서명-버전-작성일자`로 통일</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>`report-spec.md` 작성 표기 범위 확대 — 회사명 표기(개인명 미표기)를 타입 C 한정에서 고객 · 주관사 발송본 전체로, 소스 author meta는 유지</sub> | <sub>—</sub> |
|  | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>원본 깃허브 업데이트 반영 — v2.15.0 · 커밋 1건(8dcc92c까지): MiniMax Code 플랫폼 추가(uipro init --ai minimax) · MiniMax Code 전역 설치 경로(~/.minimax/skills/) 지원 · 한국어 README 번역 갱신</sub> | <sub>김단영</sub> |
| <sub>2026.11.29</sub> | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>원본 깃허브 업데이트 반영 — v2.15.0 · 커밋 2건(968fb31까지): 앰비언트 프리셋의 모션 수동 전환 스위치 연결 수정 · 디자인 시스템 생성 시 AMOLED 명시 질의 인식 수정</sub> | <sub>김단영</sub> |
| <sub>2026.11.27</sub> | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>`inline_css.py`에 정본 마커 `/*__HOUSE_STYLE_DOC__*/` 추가 — 로컬 설치 정본 `~/.claude/house-style/house-style.css`(→ 리포 `global-house-style`) 주입, 수기 렌더 골격 = 정본 문서형(topbar · lnb · cover · toc). `template/house-style.css` 마커는 build_report.py 레거시 전용으로 유지</sub> | <sub>—</sub> |
|  | <sub>스킬</sub> | <sub>[im-not-ai](skills/im-not-ai/README.md)</sub> | <sub>원본 깃허브 업데이트 반영 — v2.4.7 → v2.4.8 · 커밋 4건(e9793d7까지): 명사 연쇄와 긴 관형절을 만드는 F-5·E-5 처방 수정 · F-5 '-적' 탈락을 굳은 두 낱말 합성어로만 한정 · C-8 해체 예시 하나에 대조 표지를 남기도록 플레이북 정리</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>원본 깃허브 업데이트 반영 — v2.15.0 · 커밋 6건(11ca2b3까지): 모션 스킬에 상시 · 연속 장식 효과 프리셋 추가 · 로고 · CIP · 아이콘 생성기의 .env 파일 UTF-8 읽기 수정 · Tailwind 설정 파일(.cts/.mts) 보호 처리와 다크모드 질의 인식 수정</sub> | <sub>김단영</sub> |
| <sub>2026.11.26</sub> | <sub>공통</sub> | <sub>[global-house-style](global-house-style/README.md)</sub> | <sub>매거진 타이틀 — 토프바 · LNB · 맨위로 버튼은 그대로, 표지(머리글 줄 · 큰 제목 · 도입문 · 칸 나눈 정보 줄) · 목차(큰 제목 · 번호 열 · 헤어라인 행) · 섹션 첫머리(강조선 · Primary 번호 머리글 · 큰 제목 · 오른쪽 단 거버닝) · 소제목 헤어라인 · 요약 스탯 큰 숫자 신설. 거버닝 근거는 「·」로 잇지 않고 불릿(`ul.sub`), 장(PART)으로 나눈 문서는 계층 번호(1-1 · §1-4) · 참조 줄바꿈 방지(`span.nw`) 추가</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>S1 분석 보고서 매거진 타이틀 — PART 구분 면(Primary 짙은 단계 ↔ 밝은 단계 빛 번짐 · PART마다 위치 다르게 · 내용 위아래 가운데 · 큰 로마 숫자), 번호 = PART-섹션 계층(1-1 · 3-1, 머리글 · LNB · 목차 · 본문 참조 §1-4 · 출처 표 일치), 거버닝 근거 불릿(`ul.sub`), 목차 PART 행 강조색 머리글. 골격 「문서 전용」 블록 · `rfp-report-format` §3 · §4 · `rfp-insight-lenses` 넣는 곳 번호 반영</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>S1 중점 과제 표기 변경 — 분석 보고서 · `01_rfp.md`에서 `KT-1` 같은 코드 대신 「과제1 - 과제명」. 골격(목차 · LNB · PART Ⅲ 제목 · §5 표 견본 신설) · `rfp-report-format` §3 · §4 검수 · `rfp-analyst` 원칙 반영</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>원본 깃허브 업데이트 반영 — v2.15.0 · 커밋 4건(0170613까지): PySide6 / Qt(qfluentwidgets) 스택 지원 추가 · ui-styling이 src/ 및 사용자 지정 별칭의 shadcn 컴포넌트 탐색 수정 · cip search.py의 --cip-brief가 비UTF-8 출력에서 중단되는 문제 수정 · 한국어 README 번역 갱신</sub> | <sub>김단영</sub> |
| <sub>2026.11.25</sub> | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>S1 분석 시각 확장 — 내부 제안 준비 브리핑 2건(손해보험사 마케팅 플랫폼 운영 · 앱 · 웹 UX전담반 도급)의 사고 틀을 인사이트 렌즈 12로 정리(`references/rfp-insight-lenses.md`): 사업의 본질 · 관문 판정(참가 자격 해석 시나리오 · 계약 상대방 기준 실적) · RFP 문장 ↔ 속뜻 · 점수가 갈리는 곳(가격 순위 ↔ 비가격 배점 환산 · 고정 조건 밖 차별화) · 경쟁 구도 · 이해상충 · 문서 간 불일치 · 일정 역산 · 통보일 시나리오 · 약속의 계약화 · 운영 실무 리스크 · 가격의 숨은 비용 · 현황 관찰 → 할 일 · 결정 · 질의 · 예상 질문. 보고서 양식 · 구성은 그대로, 결과는 기존 섹션 안에 · `01_rfp.md` 머리 블록 추가(사업의 본질 · 관문 판정 · 고객의 속뜻 · 차별화가 생기는 곳 · 오늘 정할 것 · 렌즈 점검). `rfp-analyst` · `ORCHESTRATOR` · `rfp-report-format` §3 · §4 · `concept-planner` 반영</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>원본 깃허브 업데이트 반영 — v2.15.0 · 커밋 2건(8db3633까지): Antigravity 워크스페이스 안내(AGENTS.md)와 전역 설치 문서 추가 · 검색에서 정확한 헥스 색상 팔레트 조회 지원 · 한국어 README 번역 갱신</sub> | <sub>김단영</sub> |
| <sub>2026.11.24</sub> | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>원본 깃허브 업데이트 반영 — v2.15.0 · 커밋 4건(a4fc248까지): GitHub Copilot 워크스페이스 지침 및 전역 설치 문서 추가 · 로고 생성 스크립트의 비UTF-8 출력 충돌 수정 · 동의어 치환 불필요 시 건너뛰도록 검색 성능 개선 · 한국어 README 번역 갱신</sub> | <sub>김단영</sub> |
| <sub>2026.11.23</sub> | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>원본 깃허브 업데이트 반영 — v2.15.0 · 커밋 2건(7e935ad까지): GitHub CLI(gh skill install)로 스킬을 설치하는 방법 추가 · 아랍어 등 RTL 문자가 섞인 쿼리의 미리보기 방향 추론 수정 · 미리보기 언어 · 방향 지정 옵션(--lang, --direction) 안내 추가 · 한국어 README 번역 갱신</sub> | <sub>김단영</sub> |
| <sub>2026.11.22</sub> | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>원본 깃허브 업데이트 반영 — v2.15.0 · 커밋 1건(6ec2bb5까지): 아랍어 검색어 동의어 정규화 추가 · HTML 미리보기의 오른쪽→왼쪽(RTL) 문자 안전 렌더링 지원</sub> | <sub>김단영</sub> |
| <sub>2026.11.21</sub> | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>원본 깃허브 업데이트 반영 — v2.15.0 · 커밋 1건(f76d165까지): 폼 오류 처리 UX 가이드라인 11개 추가 · 해결된 오류 지우기 · 입력값 유지 규칙 추가 · 저장하지 않은 변경 경고 · 실행 취소 규칙 추가 · 한국어 README 번역 갱신</sub> | <sub>김단영</sub> |
| <sub>2026.11.20</sub> | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>제안서 레퍼런스 주간 학습 신설 — 드라이브 `! 사업제안&견적`(제외 `00. 공수 및 영업대응, 기타`)의 제안서를 매주 토 09:30 클라우드 예약 작업(Opus 5.5 · Google Drive 커넥터, 노트북 · Orca 무관)이 읽어 문장 표현 · 도식 · 인포그래픽 · 디자인 요소를 `deck-references/`(expressions · diagrams · infographics · design-elements · sources)에 쌓음. 절차 정본 `deck-references/ROUTINE.md`, 도구 `scripts/deckref_tool.py`(드라이브 읽기 결과 정리 · 학습 상태 · 공개 금지 패턴 점검 · 커밋 · 공유 반영), 학습 상태 `_state.json`은 공유 미러 제외. 작업 시작(Phase 0) · S2 컨셉 · S3 도식 후보 · S4 레이아웃 · qa 쏠림 점검에 연결, 형식 예시 4건 수동 학습</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>im-not-ai 1차 윤문 단계 신설 — 분석을 거쳐 쓴 제안서 문구(S4 초안 · S6 반영 장표)에 외부 스킬 im-not-ai(`humanize-korean`)를 먼저 걸어 AI 티를 걷고, 그 위에 하우스 문체(`writing-style.md` · `check_style.pl`)를 2차로 거는 순서로 변경. 절차 · 제안서 보존 지침 블록 · 어긋날 때 처리 · 폴백(`references/antiai-pass.md`), 장표 문구 추출 · 줄마다 검증 반영 스크립트(`scripts/antiai_units.py` — 04_content.md · 덱 HTML 둘 다, 표식 · 수치 · 영문 · ㅁ 어미 · 확정 문장 자동 원문 유지, 전 · 후 표 생성) 추가, slide-builder · qa · ORCHESTRATOR · CLAUDE.md · writing-style 연결</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>용어의 표현 · 장표 도식 지침 신설 — A자산운용 ETF 플랫폼 제안서 im-not-ai 윤문 시험 47줄로 문체 지침에 「용어의 표현」 절 추가(문장 서술어는 쉬운 동사 · 항목 끝은 한자어 명사 · 본문 연결어미 뒤 쉼표 삭제, 전 · 후 표 10줄 · 어미 변환 20줄), `check_style.pl`에 ㅁ 어미(만듦 · 다시 씀 · 찾기 어려움)와 「표현」 [주의] 추가. ETF 플랫폼 취합본 91장 · 사용자 수정 이력 121건에서 장표 도식 · 레이아웃 지침(`references/slide-layout-guide.md` — 내용 성격별 도식 33종 · 장표 골격 · 화면 예시 · 면/선/색 · 피드백 교정표) 신설, 강조선 금지 · 강조 면 블랙 · 청록 AI 한정을 디자인 시스템 · 품질 기준에 반영, 로고 락업형 1600×900 골격(`template/deck_1600_lockup_template.html`) 추가, 덱 도구가 락업형 헤더를 읽도록 보강</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[im-not-ai](skills/im-not-ai/README.md)</sub> | <sub>백업 등록 — 원본 깃허브 epoko77-ai/im-not-ai v2.4.7(MIT) 1:1 백업, 매주 금 23:00 원본 확인 후 자동 반영</sub> | <sub>김단영</sub> |
| <sub>2026.11.19</sub> | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>이름 변경 — `harness_st-etribe` → **Sales & Quotes**(폴더 `agent/sales-quotes/`), 사용자 가이드 · 연계 하네스(prd · proposal) · 민감자료 정책 경로 갱신</sub> | <sub>—</sub> |
|  | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>원본 깃허브 업데이트 반영 — v2.11.0 → v2.15.0 · 커밋 102건(2de1134까지): ZCode·Kimi Code·Amazon Q·OpenClaw·AutoClaw 설치 대상과 에이전트 공용 플러그인 마켓플레이스 추가 · 디자인 시스템의 정적 미리보기 페이지와 디자인 토큰(DTCG·CSS) 내보내기 지원 · RTL 호환성 수준과 `--rtl` 필터, 웹 지도·IME 안전 Enter UX 가이드라인 추가 · 한국어 README 번역 갱신</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>사용 가이드 가독성 조정 — 본문 최대 폭 930 → 1130px(레이아웃 1400px), 글자 크기 전체 한 단계 확대(본문 17px · 표 16px · 제목 +2px)</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>사용 가이드 `사용가이드.html` 추가 — 처음 쓰는 사람용 설치 · 한 번에 입력할 정보(핵심 5 · 선택 4) · 요청 템플릿 · 단계별 진행 · 상황별 요청 예시 · 막힐 때, 하우스 스타일 · Primary 보라</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>스킬로 재분류 — `agent/`에서 `skills/` 아래로 이동, 원본 · 공유 리포 스킬 목록 「외부 스킬 백업」 등록, 자동 설치 · 하네스 사본 대상 제외 유지</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>위치 이동 — 리포 루트에서 `agent/` 아래로, 원본 · 공유 리포 하네스 목록 등록</sub> | <sub>김단영</sub> |
| <sub>2026.11.17</sub> | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>제안서 학습 시각 확인 — 최종 PDF 13건(2025.06–2026.11)을 쪽 이미지로 그려 시각 합격선 보강: 스톡 사진 표지 · 간지 · 맺음, 인물 일러스트 · 아바타 잔존, 영문 슬로건 사진 장 · 인증서 월, 사례 1건 1쪽 목업 나열, 팔레트 사례 · 디자인 시안 장 색 예외(`slide-quality-bar.md` §2 · §3). 견적 PDF 숨은 비율 셀 · Figma PDF 뷰어 점검 추가(§5), A건설 쪽수 136쪽 정정(§0), 쪽 이미지 렌더링 방법(§6)</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>공수 방법론 §12 산정 함정 12 추가 — 견적 PDF 숨은 비율 셀(EQ 엑셀 상세내역 상단 흰 글자 · 인쇄 영역 안)을 인쇄 영역 밖으로 옮기고 `pdftotext`로 0 확인</sub> | <sub>—</sub> |
|  | <sub>스킬</sub> | <sub>[Slack-Bot](skills/Slack-Bot/README.md)</sub> | <sub>진행 표시 추가 — 멘션을 받으면 그 글에 ⏳(내용 확인 중), 답글을 단 뒤 ✅(답변 완료)로 교체, 답변 · 게시 실패면 ⚠️. 이모지 · 켜고 끄기를 `config.json`에서 지정, `reactions:write` 권한이 없으면 표시만 생략하고 답변 유지, `--check` 권한 표시 · `--sim` 반응 출력, 매니페스트에 `reactions:write` 추가</sub> | <sub>김단영</sub> |
| <sub>2026.11.16</sub> | <sub>공통</sub> | <sub>[global-house-style](global-house-style/README.md)</sub> | <sub>컬러 질문 단계 신설 — 하네스 · 스킬 추출 직전 Primary · Secondary · Default 3색을 한 질문으로 확인(기존 「기본 스타일로 추출할까요?」 대체), 답 해석 표 · 색 조건을 전역 규칙에 추가. `house-style.css` §2에 역할 토큰 `--primary` · `--secondary` · `--on-primary-rgb` · `--paper-rgb` 추가, 반전 블록 · 강조선을 `--accent`로 연결해 토큰만 바꾸면 따라오는 구조(웜 rgba 10곳 덮기 대체 · 기본 렌더 동일), `base_template_doc.html`에 「컬러 3종」 자리 추가</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>제안서 2차 학습 — 드라이브 `! 사업제안&견적` 31건 · 문서 1,182건(작업본 · 회의록 · 사용자 작성 md · 견적 · 공수산정서 포함) 전수 읽기. 역할 · 장 순서 판정(강제 목차 = RFP 순서, 그 밖 스토리 순서 + 조견표)과 변형 골격 3종(현 수행사 재입찰 · 운영 AX 배치 · 협력사 참여형, `skeleton-bid.md` §0 · §5), 대표 컨셉 2층 · 수위 · 맺음 점층 · 발표 대본(`writing-style.md` §6 · §8), AI 초안 채택 기준 · RFP 문체 조항 · 「자사」 · 관찰 원문 승계 · 구조 원인 · 약속 범위 한정, 새 덱 유형 3종 · 시기별 말투 변화 · 견적서 점검표 · 3자 일치 · B손보 용어 사례 정정 · A정유 기준 범위 한정(`slide-quality-bar.md`), S1 RFP 문체 조항 · 핵심 용어표(`rfp-analyst.md`), 견적형 단가 근거 · 환산 일수(`section-prompts.md`), `check_style.pl` 작업 흔적 · 미완결 조사 · 부사 끝 · 수치 주장 · RFP 감점 표현 점검 추가</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>공수 방법론 §12 산정 함정 4건 추가 — 1 M/M 환산 20.8일 고정 · 정본 → 제출 견적 압축 시 항목별 브리지 기록 · 고객본은 월별 × 등급 표만 · AI 공수표는 총괄 = 상세 = 월별표 검증 전 정본 제외, §13에 제안서 인력 장 = 제출 견적 = 정본 3자 일치 점검</sub> | <sub>—</sub> |
|  | <sub>스킬</sub> | <sub>[Slack-Bot](skills/Slack-Bot/README.md)</sub> | <sub>스레드 맥락 · 멘션 전달 추가 — 스레드 안 멘션이면 앞선 대화를 보고 답변(오답 정정 포함), 「@이름 에게 알려 줘」 · 「이 분한테 답변 드려」로 대상을 멘션해 답변(스레드 참여자 · @멘션만 · 3명까지 · 채널 전체 호출 제거), 질문자 권한(관리자 · 팀원) 전달, 다른 사람 멘션을 지워 전달 대상이 사라지던 문제 수정, `--check` 권한 표시 · `--sim` 시험 명령, 매니페스트에 `channels:history` · `users:read` 추가</sub> | <sub>김단영</sub> |
| <sub>2026.11.13</sub> | <sub>공통</sub> | <sub>[global-house-style](global-house-style/README.md)</sub> | <sub>README 전면 개편 — 목적 · 넣는 것 · 산출물 형태 · 요청 예시 · 진행 단계 순으로 재구성, 릴리즈노트 맨 아래로 이동</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>README 전면 개편 — 목적 · 넣는 것 · 산출물 형태 · 요청 예시 · 진행 단계 순으로 재구성, 릴리즈노트 맨 아래로 이동</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>README 전면 개편 — 목적 · 넣는 것 · 산출물 형태 · 요청 예시 · 진행 단계 순으로 재구성, 릴리즈노트 맨 아래로 이동</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>장표 품질 기준 신설 — 드라이브 `! 사업제안&견적` 최종 제출본 12건(A손보 2027 · A정유를 기준으로 B손보 · A지주 그룹 플랫폼 · B공제 · A여행사 · A건설 · A공제 · A항공 · A전자 온라인몰 · C그룹 IT사)을 장표 단위로 읽고 `references/slide-quality-bar.md`로 정리: ① 덱 유형별 골격 · 분량(경쟁입찰 운영 · 구축 / 평가 목차 지정형 / 제언서 RFI 응답형 · 피치형 / 견적형 / 발표 요약본) ② 장표 한 장의 해부(헤더 · 태그라인 · 거버닝 · 리드 · 근거 캡션 · 결론 바 · ※ 단서 · 그룹마다 강조 1개) ③ 장표 유형 30여 종의 레이아웃 · 반드시 들어갈 내용 · 불합격 예 ④ 잘 쓴 문장 · 버릴 문장 ⑤ 완성도 점검표(수치 일치 · 콜아웃 번호 · 명칭 통일 · 스토리 회수). `writing-style.md` §5에 반례 5종(「~을 통한 ~ 확보」 · 최상급 · 인칭 · 반복 · 띄어쓰기), `check_style.pl` [주의] 확장, slide-builder 자기검증 · qa 체크리스트 · `CLAUDE.md` 3-1 · `ORCHESTRATOR.md` S4 · `skeleton-bid.md` §3 연결. 드라이브 폴더 번호 변경에 맞춰 기준 덱 경로를 이름 기준으로</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>README 전면 개편 — 목적 · 넣는 것 · 산출물 형태 · 요청 예시 · 진행 단계 순으로 재구성, 변경 이력 맨 아래로 이동</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[screen-spec-id](agent/screen-spec-id/README.md)</sub> | <sub>README 전면 개편 — 목적 · 넣는 것 · 산출물 형태 · 요청 예시 · 진행 단계 순으로 재구성, 릴리즈노트 맨 아래로 이동</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[test-runner](agent/test-runner/README.md)</sub> | <sub>README 전면 개편 — 목적 · 넣는 것 · 산출물 형태 · 요청 예시 · 진행 단계 순으로 재구성, 릴리즈노트 맨 아래로 이동</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[worker](agent/worker/README.md)</sub> | <sub>README 전면 개편 — 목적 · 넣는 것 · 산출물 형태 · 요청 예시 · 진행 단계 순으로 재구성, 릴리즈노트 맨 아래로 이동</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[Slack-Bot](skills/Slack-Bot/README.md)</sub> | <sub>README 전면 개편 — 목적 · 넣는 것 · 산출물 형태 · 요청 예시 · 진행 단계 순으로 재구성, 릴리즈노트 맨 아래로 이동</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[Slack-Bot](skills/Slack-Bot/README.md)</sub> | <sub>최초 등록 — 슬랙 워크스페이스에 내 봇을 만드는 스킬. 알림형(Incoming Webhook 채널 자동 게시) · 대화형(Socket Mode + @멘션 질문에 Claude가 정해 둔 자료로 스레드 답변) 6단계 진행 절차, 매니페스트 템플릿 2종, 비밀값 저장 · 웹후크 게시 · 멘션 응답 봇 · 자동 시작 등록 스크립트 4종. 2026.11.13 공유 리포 업데이트 안내 봇을 만든 실제 절차를 범용화</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[deckslide-design-guideline](skills/deckslide-design-guideline/README.md)</sub> | <sub>README 전면 개편 — 목적 · 넣는 것 · 산출물 형태 · 요청 예시 · 진행 단계 순으로 재구성, 릴리즈노트 맨 아래로 이동</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[dev-reading](skills/dev-reading/README.md)</sub> | <sub>README 전면 개편 — 목적 · 넣는 것 · 산출물 형태 · 요청 예시 · 진행 단계 순으로 재구성, 릴리즈노트 맨 아래로 이동</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[eli5](skills/eli5/README.md)</sub> | <sub>README 전면 개편 — 목적 · 넣는 것 · 산출물 형태 · 요청 예시 · 진행 단계 순으로 재구성, 릴리즈노트 맨 아래로 이동</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[flowchart-defense](skills/flowchart-defense/README.md)</sub> | <sub>README 전면 개편 — 목적 · 넣는 것 · 산출물 형태 · 요청 예시 · 진행 단계 순으로 재구성, 릴리즈노트 맨 아래로 이동</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[handoff](skills/handoff/README.md)</sub> | <sub>README 전면 개편 — 목적 · 넣는 것 · 산출물 형태 · 요청 예시 · 진행 단계 순으로 재구성, 릴리즈노트 맨 아래로 이동</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[ia-builder](skills/ia-builder/README.md)</sub> | <sub>README 전면 개편 — 목적 · 넣는 것 · 산출물 형태 · 요청 예시 · 진행 단계 순으로 재구성, 릴리즈노트 맨 아래로 이동</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[meeting-minutes](skills/meeting-minutes/README.md)</sub> | <sub>README 전면 개편 — 목적 · 넣는 것 · 산출물 형태 · 요청 예시 · 진행 단계 순으로 재구성, 릴리즈노트 맨 아래로 이동</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[proposal-slide-builder](skills/proposal-slide-builder/README.md)</sub> | <sub>README 전면 개편 — 목적 · 넣는 것 · 산출물 형태 · 요청 예시 · 진행 단계 순으로 재구성, 릴리즈노트 맨 아래로 이동</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[proposal-structure-validation](skills/proposal-structure-validation/README.md)</sub> | <sub>README 전면 개편 — 목적 · 넣는 것 · 산출물 형태 · 요청 예시 · 진행 단계 순으로 재구성, 릴리즈노트 맨 아래로 이동</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[qa-master](skills/qa-master/README.md)</sub> | <sub>README 전면 개편 — 목적 · 넣는 것 · 산출물 형태 · 요청 예시 · 진행 단계 순으로 재구성, 릴리즈노트 맨 아래로 이동</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[requirements-generator](skills/requirements-generator/README.md)</sub> | <sub>README 전면 개편 — 목적 · 넣는 것 · 산출물 형태 · 요청 예시 · 진행 단계 순으로 재구성, 릴리즈노트 맨 아래로 이동</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[rfp-analysis-research](skills/rfp-analysis-research/README.md)</sub> | <sub>README 전면 개편 — 목적 · 넣는 것 · 산출물 형태 · 요청 예시 · 진행 단계 순으로 재구성, 릴리즈노트 맨 아래로 이동</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[ux-journey-insight](skills/ux-journey-insight/README.md)</sub> | <sub>README 전면 개편 — 목적 · 넣는 것 · 산출물 형태 · 요청 예시 · 진행 단계 순으로 재구성, 릴리즈노트 맨 아래로 이동</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[wbs-generator](skills/wbs-generator/README.md)</sub> | <sub>README 전면 개편 — 목적 · 넣는 것 · 산출물 형태 · 요청 예시 · 진행 단계 순으로 재구성, 릴리즈노트 맨 아래로 이동</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[weekly-report](skills/weekly-report/README.md)</sub> | <sub>README 전면 개편 — 목적 · 넣는 것 · 산출물 형태 · 요청 예시 · 진행 단계 순으로 재구성, 릴리즈노트 맨 아래로 이동</sub> | <sub>김단영</sub> |
| <sub>2026.11.11</sub> | <sub>공통</sub> | <sub>[global-house-style](global-house-style/README.md)</sub> | <sub>막대 · 마일스톤 그래프 컴포넌트 추가(`house-style.css` §23) — 수치 비교 `.hbars` · 시점 추이 `.cols` · 발주 일정 D-day `.ms` · 간트 마감 표시 `.gbar.mk`. 계열 하나 · 강조 막대만 `.key`(CI 문서는 포인트 색) · 같은 수치는 표로도 남김 · 인쇄 시 막대 색 유지. `base_template_doc.html` 팔레트에 견본 추가 — 2026.11.11 「그래프로 표현」 지시, A자산운용 ETF 플랫폼 RFP 분석 v0.3에 첫 적용</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>S1 분석 보고서 양식 표준화 + 고객사 CI 기본 적용 — A자산운용 ETF 플랫폼 v0.3 보고서를 기준본으로 골격(`template/rfp_report_template.html`)과 작성 규칙(`references/rfp-report-format.md`) 신설: PART Ⅰ RFP 분석 · Ⅱ 현황 · 시장 · Ⅲ 중점 과제 심층 · Ⅳ 제안 전략 · 실행 초안, LNB 2단 · 기본 그래프(D-day · 작업 간트 · 배점 · 시장 추이 · 로드맵 · 지면 배분)와 같은 수치 표. HTML 산출물(보고서 · 덱 · 변경분)은 고객사 로고 Primary 컬러를 기본 적용 — 대표 사이트 · 로고 확인 → 미확인 · 후보 복수면 먼저 질문 → Primary 실측 → 추출 전 한 줄 확인. `CLAUDE.md` ③ · `ORCHESTRATOR.md` · `rfp-analyst` · `design-system.md` · `slide-tokens.css` · `qa` 반영</sub> | <sub>김단영</sub> |
| <sub>2026.11.10</sub> | <sub>공통</sub> | <sub>[global-house-style](global-house-style/README.md)</sub> | <sub>외부링크 아이콘을 블랙 라인(투명도 제거)으로 변경하고, 본문 고유명사(사이트 · 서비스 · 기관 · 도구)도 같은 `a.ext`로 연결하는 규칙을 `house-style.css` §22에 명시 — 2026.11.10 지시, `~/.claude/house-style/` 사본과 동일 유지</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>작업단계 7단계 재편 + README 전면 보강 — ① RFP 분석 · 리서치(제안 키워드 · 방향성) ② 컨셉 · 스토리텔링 ③ 목차(페이지별 삽입내용) ④ 초안 · 1차 추출 ⑤ 피드백 반영 ⑥ 2차 추출 + 변경분 HTML ⑦ 최종본. 컨셉 승인 후 목차로 넘어가는 경쟁입찰형 골격을 기본으로(`references/skeleton-bid.md`), 견적형은 유지. 에이전트 4종 신설(`concept-planner` · `reference-collector` · `feedback-integrator` · `release-packager`), 문체 공통지침(`references/writing-style.md` · 기준 덱 = A손보 2027 발표본), 문체 점검 · 변경분 비교 스크립트(`check_style.pl` · `diff_deck.pl`), 차수 폴더(`r{n}/`)와 버전 연결, 산출물 파일명을 전역 규칙으로 통일. README는 처음 쓰는 사람 기준으로 배경 · 활용 목적 · 용어 · 단계별 설명 · 예시 대화 · 자주 묻는 질문 추가. 문체: 거버닝 메시지는 명사구가 기본이고 약속형(~하겠습니다)은 일부 허용하는 예외로 확정, 기준 덱(A손보) 예문은 지침에 그대로 유지</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>HTML 문서 외부링크 규칙 추가(`CLAUDE.md` 5a) — 출처뿐 아니라 본문 고유명사(사이트 · 서비스 · 기관 · 도구)도 `a.ext`로 연결, 아이콘은 텍스트 우측 끝 블랙 라인(정본 §22), URL 열림 검증 · 링크 전후 화면 텍스트 동일 검수. `rfp-analyst` · `qa` 에이전트 반영 (A자산운용 ETF 플랫폼 RFP 분석 보고서에 적용)</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[rfp-analysis-research](skills/rfp-analysis-research/README.md)</sub> | <sub>본문 고유명사(사이트 · 서비스 · 기관 · 도구) 링크 규칙 추가 — 섹션당 첫 등장 `a.ext` 연결, 아이콘은 우측 끝 블랙 라인(정본 §22). `SKILL.md` [HTML 산출 시 출처 링크] 절 보강</sub> | <sub>김단영</sub> |
| <sub>2026.11.06</sub> | <sub>공통</sub> | <sub>[global-house-style](global-house-style/README.md)</sub> | <sub>전역 규칙 3종 동기화 — 산출물 파일명 원문 대조 보강(단계코드 · 문서번호 · 확정본 보존 · 개정이력 · 적용 제외)·자동화 창은 서브모니터로·HTML 산출물 수정 이력 메타정보(모두 2026.10.28 지시). Windows PC `~/.claude/CLAUDE.md` 기준 반영</sub> | <sub>김단영</sub> |
| <sub>2026.11.04</sub> | <sub>하네스</sub> | <sub>[test-runner](agent/test-runner/README.md)</sub> | <sub>README 전면 보강 — 처음 쓰는 사람 기준 단계별 동작 설명(사전 준비 → 인테이크 8문항 → device-checker · tc-loader · GATE · runner · reporter → 산출물), 보류 사유 코드 · 예시 대화 · 자주 묻는 질문 추가, 명사형 종결 · 리포 README 표 표기 규칙 적용, scripts/README 설치 명령 보정(PATH 선행)</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[test-runner](agent/test-runner/README.md)</sub> | <sub>최초 등록 — qa-master TC 엑셀을 브라우저(claude-in-chrome · Playwright)에서 직접 수행하고 Pass/Fail/Block·전수 증적을 기입하는 실행 하네스. 회차(디바이스 1개)별 결과 엑셀 사본 + 하우스 스타일 HTML 리포트. Node 스크립트 7종</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[qa-master](skills/qa-master/README.md)</sub> | <sub>최초 등록 — 신지은 스킬 이관 (jieun994/zinis_claude_skills, v0.1.0)</sub> | <sub>신지은</sub> |

</details>

<details>
<summary><b>2026.10</b> · 4건</summary>

| <sub>일자</sub> | <sub>구분</sub> | <sub>항목</sub> | <div align="center"><sub>내용</sub></div> | <sub>소유자</sub> |
|:---:|:---:|:---:|:---|:---:|
| <sub>2026.10.19</sub> | <sub>공통</sub> | <sub>[global-house-style](global-house-style/README.md)</sub> | <sub>출처 외부링크 규칙 추가 — 리서치·분석 문서는 출처 URL을 항목 타이틀(1건)·해당 구절(2건 이상)에 직접 연결. `house-style.css` §22 `a.ext`(옅은 밑줄 · 끝 외부링크 아이콘 · hover 반전 · 인쇄 시 아이콘 숨김) · `.src-tag`, `base_template_doc.html` 팔레트 · 출처 표 예시, 전역 규칙 「출처 외부링크」 절 — A손보 RFP 분석 보고서에서 확정</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[rfp-analysis-research](skills/rfp-analysis-research/README.md)</sub> | <sub>HTML 산출 시 출처 링크 규칙 추가 — 출처 URL을 [S번호]·출처 표에만 두지 않고 본문 항목 타이틀·구절에 `a.ext`로 연결, 스타일은 하우스 스타일 정본 §22</sub> | <sub>김단영</sub> |
| <sub>2026.10.09</sub> | <sub>공통</sub> | <sub>[global-house-style](global-house-style/README.md)</sub> | <sub>전역 규칙 3종 동기화 — 거버닝 메시지 문체(2026.09.11)·어절 단위 줄바꿈(2026.09.17)·산출물 파일명 두 트랙(2026.10.01). `house-style.css` §3 `word-break:keep-all`·제목 `text-wrap:balance` 반영 — 8/27 이후 `~/.claude/` 에만 있던 변경분</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[handoff](skills/handoff/README.md)</sub> | <sub>최초 등록 — `/clear` 전 세션 맥락을 `.claude/HANDOFF.md` 로 저장하는 개인 스킬을 리포 정본으로 등록. 같은 파일을 PC 간 인수인계(Mac → Windows)에도 사용</sub> | <sub>김단영</sub> |

</details>

<details>
<summary><b>2026.09</b> · 4건</summary>

| <sub>일자</sub> | <sub>구분</sub> | <sub>항목</sub> | <div align="center"><sub>내용</sub></div> | <sub>소유자</sub> |
|:---:|:---:|:---:|:---|:---:|
| <sub>2026.09.11</sub> | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>HTML 최종본 모드 추가 — 착수 시 실제 제작 포맷(HTML 제출본 vs PPT/Figma)·작업 사이즈(장표 규격) 확인, 1600×900 골격(`template/deck_1600_template.html`), 덱 제작 플레이북(`references/deck-production-playbook.md`), 덱 편집·피그마 벡터 취합·렌더·목차 스크립트 5종, check_slides 덱 점검 확장 (A정유 제안 실전 반영)</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[proposal-slide-builder](skills/proposal-slide-builder/README.md)</sub> | <sub>STEP 0 에 실제 제작 포맷 확인(HTML 최종본 vs PPT/Figma 제출본)·작업 사이즈(장표 규격) 확인 단계 추가 — HTML 최종본이면 제출 규격 덱 + 제안서 하네스 취합 루틴(deck-production-playbook) 연계. design-system §3 크기 착수 시 확인·§5 1600×900 덱 안내 (A정유 제안 실전 반영)</sub> | <sub>김단영</sub> |
| <sub>2026.09.03</sub> | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**★ 민감자료 정책 명문화**(CLAUDE.md): 추적 금지·재활용 금지·외부 반출 금지 3원칙 + `examples/*.html` git 미추적(.gitignore) + `scripts/check_leak.py`(샘플 고객 토큰 잔존 0건, qa 게이트) + 부모 저장소 `.githooks/pre-commit`(input/output/_workspace/examples 스테이징 차단)</sub> | <sub>—</sub> |
| <sub>2026.09.02</sub> | <sub>스킬</sub> | <sub>[eli5](skills/eli5/README.md)</sub> | <sub>최초 등록 — [anthropics/claude-plugins-community](https://github.com/anthropics/claude-plugins-community/blob/main/eli5/skills/eli5/SKILL.md) 백업</sub> | <sub>김단영</sub> |

</details>

<details>
<summary><b>2026.08</b> · 13건</summary>

| <sub>일자</sub> | <sub>구분</sub> | <sub>항목</sub> | <div align="center"><sub>내용</sub></div> | <sub>소유자</sub> |
|:---:|:---:|:---:|:---|:---:|
| <sub>2026.08.27</sub> | <sub>공통</sub> | <sub>[global-house-style](global-house-style/README.md)</sub> | <sub>확인 생략 시 폴백 명문화 — 스타일 확인 질문 없이 진행되면(무응답·일괄 진행·비대화형) 하네스/스킬에 정의된 기본 양식으로 작성, 임의 스타일·보류 금지</sub> | <sub>김단영</sub> |
|  | <sub>공통</sub> | <sub>[global-house-style](global-house-style/README.md)</sub> | <sub>HTML 기본 스타일 전면 통일 — `agent/proposal`(슬라이드형)·`agent/prd`(문서형)·`proposal-slide-builder` 가 이 정본을 공유. 자체 팔레트(CI 5색·`--brand` 대시보드) 은퇴 · CI 옵트인 · 하네스는 추출 전 기본 스타일 확인</sub> | <sub>김단영</sub> |
|  | <sub>공통</sub> | <sub>[global-house-style](global-house-style/README.md)</sub> | <sub>LNB 상단 정렬(`margin-top:0`)·앵커 목적지 보정(`[id]{scroll-margin-top}`)·목차 `#s0` 목적지 신설 — A협회 RFI 분석서에서 손으로 덧댄 보정을 정본으로 흡수</sub> | <sub>김단영</sub> |
| <sub>2026.08.20</sub> | <sub>공통</sub> | <sub>[global-house-style](global-house-style/README.md)</sub> | <sub>최초 등록 — `~/.claude/house-style/` + `~/.claude/CLAUDE.md`의 Git 백업/정본</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>(통합 전 prd) 인테이크에 스타일 확인 단계 신설 — HTML 산출 시 컬러를 임의 고정하지 않고 매 프로젝트 확인 후 적용</sub> | <sub>—</sub> |
| <sub>2026.08.19</sub> | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**★ 하우스 스타일 전면 개정 — warm paper × near-black 에디토리얼**: `house-style.css` 재작성(팔레트 cream/ink · radius 0-2px · 그라디언트·박스섀도 제거 · Paperlogy+Pretendard 웹폰트 · 간트/WBS `--ph-*` 저채도 9색 램프 · `@page A4` 인쇄 규칙 신설). **클래스명 100% 유지**(check_classes·build_report 호환), 구 `--brand` 계열은 별칭으로 잔존(diagrams.css·spec palette 주입용). 부수: `diagrams.css` `.pub/.designv` 를 토큰 참조로(구 파스텔이 house-style을 덮고 있었음) · `build_report.py` 구 파스텔 role 배경 매핑 + insight 제목 데코 이모지 제거 · `base_template.html` 주석/이모지 정리 · house-style-guide·report-spec §4 개정</sub> | <sub>—</sub> |
| <sub>2026.08.04</sub> | <sub>스킬</sub> | <sub>[ia-builder](skills/ia-builder/README.md)</sub> | <sub>기본형 결과 예시(samples/결과_예시.xlsx) 업데이트</sub> | <sub>김단영</sub> |
| <sub>2026.08.03</sub> | <sub>하네스</sub> | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>**(0) 프로젝트 착수 모드 신설** — 서비스명(프로젝트명)·디바이스(PC/모바일 웹) 확인 → 서비스 정의서(경량 PRD) → IA 생성(`ia-builder` 스킬 호출) → 화면별 플로우차트 → SB 추출까지 잇는 신규 파이프라인. `rules/project-kickoff.md` 신설, `sync-skills`에 이 폴더 추가(ia-builder 자동 로드). IA↔SB 연결 지점 실행 검증 완료</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>**토큰 프리 전환** — 작성 규칙 정본을 `guides/` 4종(features-list·prd-structure·flowchart-rules·sb-writing)으로 수록. `fetch_guide.py`가 «토큰 있으면 서버 최신본, 없으면 로컬 정본»으로 자동 폴백(`--offline` 옵션). 이미 리포에 구현된 시트 CSS·KRDS 컴포넌트·챗봇 카탈로그는 중복 수록하지 않음. CLAUDE.md·README에 단계별 사용법 명시. 검증: 설정 파일 제거 상태에서 SB 8장 192개 검사 + 어드민 9장 전부 통과</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>하네스 실동작 테스트 후 수정 — ① PC 캔버스 세로 Flexible 명시(`height:auto` + `--canvas-min-height`, 인라인 높이 고정 시 경고) ② 챗봇·어드민 워크북 경로 하드코딩 제거(원제작자 macOS 경로·고객 파일명 삭제, 미지정 시 설정 방법 안내) ③ `build_chatbot_sb.py`의 스킬 경로를 스크립트 위치 기준으로 변경</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>`templates/Commom-sb-styleguide.md` 신규 — KRDS v1.0.0 Figma 공통 컴포넌트 12종 + 디자인 스타일 토큰을 **모노톤(블랙·무채색)** 화면설계 구성요소 가이드로 변환. 토큰(램프/타이포/간격/라운드)·컴포넌트별 Variant·치수·모노톤 색상 매트릭스·SB 표기 규칙·KRDS 원본 컬러 대조표 수록</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>폴더 정리 — `references/`를 `rules/`로 옮겨 `reference/`와의 이름 중복 해소. reference=기존 산출물 레퍼런스 · samples=화면설계 HTML · templates=출력 에셋(로고 원본 이동)으로 역할 분리</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[PJT-SI-Lifecycle](agent/PJT-SI-Lifecycle/README.md)</sub> | <sub>최초 등록 — 범용 PC/MO B2C 화면설계를 기본으로 재구성(챗봇·어드민 규칙 분리) + 회귀 3건 수정</sub> | <sub>김단영</sub> |

</details>

<details>
<summary><b>2026.07</b> · 21건</summary>

| <sub>일자</sub> | <sub>구분</sub> | <sub>항목</sub> | <div align="center"><sub>내용</sub></div> | <sub>소유자</sub> |
|:---:|:---:|:---:|:---|:---:|
| <sub>2026.07.21</sub> | <sub>스킬</sub> | <sub>[dev-reading](skills/dev-reading/README.md)</sub> | <sub>최초 등록 — 신지은 스킬 이관 (jieun994/zinis_claude_skills)</sub> | <sub>신지은</sub> |
|  | <sub>스킬</sub> | <sub>[flowchart-defense](skills/flowchart-defense/README.md)</sub> | <sub>최초 등록 — 신지은 스킬 이관 (jieun994/zinis_claude_skills)</sub> | <sub>신지은</sub> |
|  | <sub>스킬</sub> | <sub>[ia-builder](skills/ia-builder/README.md)</sub> | <sub>플랫폼형 실전 예시 레퍼런스 등록·README 전면 개편</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[ia-builder](skills/ia-builder/README.md)</sub> | <sub>헤더 양식 가변 지원(layout·labels·depth_min·roles_style) + 골격→컬럼 순차 디벨롭 워크플로</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[ia-builder](skills/ia-builder/README.md)</sub> | <sub>최초 등록 — 신지은 스킬 이관 (jieun994/zinis_claude_skills)</sub> | <sub>신지은</sub> |
|  | <sub>스킬</sub> | <sub>[meeting-minutes](skills/meeting-minutes/README.md)</sub> | <sub>최초 등록 — 신지은 스킬 이관 (jieun994/zinis_claude_skills)</sub> | <sub>신지은</sub> |
|  | <sub>스킬</sub> | <sub>[requirements-generator](skills/requirements-generator/README.md)</sub> | <sub>최초 등록 — 신지은 스킬 이관 (jieun994/zinis_claude_skills)</sub> | <sub>신지은</sub> |
|  | <sub>스킬</sub> | <sub>[wbs-generator](skills/wbs-generator/README.md)</sub> | <sub>최초 등록 — 신지은 스킬 이관 (jieun994/zinis_claude_skills)</sub> | <sub>신지은</sub> |
|  | <sub>스킬</sub> | <sub>[weekly-report](skills/weekly-report/README.md)</sub> | <sub>최초 등록 — 신지은 스킬 이관 (jieun994/zinis_claude_skills)</sub> | <sub>신지은</sub> |
| <sub>2026.07.20</sub> | <sub>하네스</sub> | <sub>[screen-spec-id](agent/screen-spec-id/README.md)</sub> | <sub>v0.3 출력 양식 선택 게이트 도입 + samples 양식 2종 추가</sub> | <sub>김단영</sub> |
| <sub>2026.07.16</sub> | <sub>스킬</sub> | <sub>[ui-ux-pro-max-skill](skills/ui-ux-pro-max-skill/README.md)</sub> | <sub>백업 등록 — v2.11.0, README 한국어 번역 (외부 스킬 백업)</sub> | <sub>김단영</sub> |
| <sub>2026.07.15</sub> | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>input 폴더 깃 추적 제외 (기업 민감정보 보호)</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[worker](agent/worker/README.md)</sub> | <sub>최초 등록 — 로컬 서브에이전트 worker 백업</sub> | <sub>김단영</sub> |
| <sub>2026.07.13</sub> | <sub>하네스</sub> | <sub>[screen-spec-id](agent/screen-spec-id/README.md)</sub> | <sub>최초 등록 — IA→화면ID 채번→화면명세서 자동생성</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[deckslide-design-guideline](skills/deckslide-design-guideline/README.md)</sub> | <sub>최초 등록 — PPT 장표 디자인 지침 스킬</sub> | <sub>김단영</sub> |
| <sub>2026.07.07</sub> | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>최초 등록 — 제안서 작성 파이프라인 (모노레포 재배치)</sub> | <sub>김단영</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>(통합 전 prd) 최초 등록 — 공수산정 + 기초 PRD(RRD) 빌더 하네스</sub> | <sub>—</sub> |
|  | <sub>스킬</sub> | <sub>[proposal-slide-builder](skills/proposal-slide-builder/README.md)</sub> | <sub>최초 등록 — 모노레포 재구성, 개별 사용 지원</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[proposal-structure-validation](skills/proposal-structure-validation/README.md)</sub> | <sub>최초 등록 — 모노레포 재구성, 개별 사용 지원</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[rfp-analysis-research](skills/rfp-analysis-research/README.md)</sub> | <sub>최초 등록 — 모노레포 재구성, 개별 사용 지원</sub> | <sub>김단영</sub> |
|  | <sub>스킬</sub> | <sub>[ux-journey-insight](skills/ux-journey-insight/README.md)</sub> | <sub>최초 등록 — 모노레포 재구성, 개별 사용 지원</sub> | <sub>김단영</sub> |

</details>

<details>
<summary><b>2026.06</b> · 70건</summary>

| <sub>일자</sub> | <sub>구분</sub> | <sub>항목</sub> | <div align="center"><sub>내용</sub></div> | <sub>소유자</sub> |
|:---:|:---:|:---:|:---|:---:|
| <sub>2026.06.14</sub> | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>갭 #2(우산 시스템 비기능 전이): RFP가 우리 대상+외부/현행 시스템을 한 우산(무장애/레거시/기간계) 아래 묶으면 → 정체·경계·HA등급 상속·전환경계·I/F무단절 4종을 확인질문 표준 포함. playbook 공통·analyst</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>A정유 전체테스트 발견 갭 반영: ① 외부사 시스템(VAN·PG·기간계)=연계 I/F만, 시스템 전환개발 금지(architect·analyst·qa(p)⑥) ② corpus.py search 자유어 쿼리+태그 부분매칭(exact→substring, positional/--q)</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>피드백 정정: 자동반영·멀티유저 prefs 제거 → feedback-curator는 "오너용 수정 제안 리포트"만 생성(corpus.py propose→feedback/proposals.md 검토큐). 에이전트 수정은 오너 단독·승인 후 /harness</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>수정 피드백 루프: feedback-curator(opus·on-demand) — 확정된 대화 수정을 취향(user)/공통개선(global) 분류해 corpus.py pref로 기록(prefs/{user}·feedback/agent-improvements). 취향=다음부터 자동, 공통=/harness 반영. 사용자가이드에 흐름 추가</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>최종 HTML 자동 버전관리: corpus.py put-html(생성/수정시 버전 커밋·태그 이동)·get(최신/특정버전 받아보기). save의 index를 update-or-append로(재작업 중복 방지). 다중 사용자 대응</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>기획 과소 가드: 기획 베이스=페이지수+난이도, 디자인 고도화 시 기획 동반 상승. build_report [WARN](agent/proposal/기획 실무<디자인×0.5 / 기획1명vs디자인+퍼블4명+). 방법론§9·architect</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>커밋/푸시 포인트 정리: corpus.py save가 섹션 원자별 1커밋(kb(type):id\|…)+kb(report)+태그 kb/{id}, snapshot/feedback 메시지 검색형 통일. ORCHESTRATOR "커밋/푸시 포인트" 정책+리치 05_meta 스키마. 옛 meta.md 구조 잔재 제거(CLAUDE·ORCHESTRATOR)</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>corpus KB 재설계(사내 kb 규약 채택, 우리 산출물 정렬): 섹션 원자 9종(overview·direction·ia·approach·infra·estimates·scope·questions·decisions)+케이스별 종합 cases/(범위→확인→공수 밴드)+patterns 14. corpus.py search 강화(밴드 카드+사슬 ref). 7폴더 9건 적재</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>버전 변천 학습 반영(A상조081·B여행사078 23판 분석): ⑤표현절제(과장네이밍 금지) ⑥불확실시나리오 본산정 분리 ①수치변동 1:1사유+확정도(탐색/제안/확정) ④범위경계 in/out표+기존소스인계 확인. architect·builder·analyst·qa(s)·report-spec§8</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>corpus 참조 가시화·흔적 강제: Phase1.5 corpus 상태 한줄 보고(연결/0건/미연결사유) + analyst "참조 선례" 절·architect measure_note 선례 인용 필수 + 독립성 규칙에서 "corpus=허용된 참조(인용 대상)" 분리 + corpus.py 미연결 사유 명확화</sub> | <sub>—</sub> |
| <sub>2026.06.13</sub> | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>2차 비용 최적화(같은 결과·최소 비용): persona-review=methodology §13·§1.5만 / architect·analyst corpus-kb=검색부분만 / 02_spec.md=짧은요약·02b.md=기본생략 / 중간 스냅샷→GATE+최종 save만</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>콘텐츠 발전도 검토 추가 + 파이프라인 비용 최적화: 발전도(RFP 나열↔고도화)를 3c persona-review estimate에 흡수(신규 opus 0) + qa(r) 얕음 1차탐지 / 3b·5b 조건부화 → 평시 opus 5→3회</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>인테이크 재정의: 고정 필수 5(디자인·개발방법·인프라구축실작업·상주비상주·기간, RFP 무관 항상) + 동적 RFP 질문 ⑥(2-4개 적극 도출). ORCHESTRATOR·CLAUDE·사용자가이드</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>인테이크 질문 ⑥ 가드: 확인 질문은 RFP 내부 미상·모호 항목만, RFP 없는 기능(챗봇·AI) "필요하세요?" 타진 금지. ORCHESTRATOR⑥·CLAUDE§2·playbook</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>섹션 도입 prose 가독성 규칙: 짧은 리드(1-2문장)+구조화(불릿/표), 런온 한 문단 금지. 유지/변경/신규·스펙 나열은 delta 표/불릿으로. builder§9·architect·report-spec§8</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**★ 프로젝트 케이스 매트릭스 + 2축 delta(케이스 커버리지 점검)**: `references/project-cases.md` 신설(A.IA확인불가 / B.프론트만 / C.어드민자료 / D.어드민만[프론트X] / E.리뉴얼 / F.디자인만변경[개발0] / G.화면유지+백엔드신규[개발=신규] / H.신규구축). analyst 착수 시 케이스 판별→01 명시. **delta를 표현(화면)/구현(기능) 2축으로** 분리(F·G 오판 차단). architect/qa(q)/방법론§1.5/report-spec(D) 반영</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**★★ IA delta → 작업 도출 → 공수 추론 사슬(핵심 구조)**: 방법론 §1.5 신설 — 현행 IA를 RFP 대비 유지/변경/신규 분류 → 프론트 변경의 관리자 파생 작업 → 그 분류에서 공수 도출(영역 desc에 "현행X→분류→작업→공수" 근거). analyst(IA delta 태깅·관리자 파생)·architect(공수 delta 도출·"IA 변경 분석" 섹션)·qa(q)·persona-review·report-spec</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**★ RFP 충실성·범위 정확성 강화(실테스트 5결함 교정)**: ① RFP 없는 기능(챗봇) 추가 금지·현행은 "유지"로만 ② 요건 비약 금지(GEO/SEO=콘텐츠·구조 최적화 SW지 색인엔진 인프라 아님) ③ 인프라 구축은 공수 작업 아님(제시만, 영역별 제외) ④ 관리자 IA 기본 골격(로그인·운영자관리·권한·보안/감사) 필수 ⑤ 역할 매트릭스 투입인력 세분(빈 cells 금지). analyst/architect/solution-architect/qa(p)/방법론§11/report-spec</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**★ persona-review 에이전트 신규(멀티 페르소나 검토) + 2지점 삽입**: PM·아키텍트·개발·디자인/퍼블·고객 다관점으로 ① GATE 전(공수·인사이트, `02c`) ② qa 후 최종 전(콘텐츠, `04b`) 검토 → P0면 반려. qa(규칙·정합)와 분리된 '판단·설득력·고객 수용성' 검증</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**IA Front/Admin 분리 표시 + admin 조건부**: admin이 존재하는 사이트면 `Front IA 정보구조도`/`Admin IA 정보구조도` 2섹션 분리(통합+구분행은 폴백). **admin 없는 사이트(정적·소개형)는 Front만** — 억지 유추 금지. 관리자 누락 가드 제거(admin 강제 안 함). analyst·architect·site-ia·report-spec 반영</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**★ TO-BE 인프라 = AS-IS delta(베스트안)**: 일반 모범 구성도 금지 → AS-IS 각 요소를 유지/변경/신규/제거로 분류·근거(RFP·현행) 표기, 현행 필수요소(이중화·환경분리·연계·IDC) 근거없이 제거 금지. 마이그레이션을 delta 표로. solution-architect·infra-diagram 가이드·qa (o)</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**★ 고객 제공 구성도는 원본 그대로(figure kind)**: AS-IS 인프라가 고객 제공 도식이면 `infra`(aws 그리드)로 다시 그리지 말고 **원본 이미지를 `figure`로 임베드**(로컬→base64 인라인, self-contained). solution-architect 지침 + AS-IS/TO-BE 가드 figure 인식</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**★ 자료 > 유추 원칙 + 입력 자료 출처 인벤토리(하네스 진화)**: analyst에 "입력 자료 출처 인벤토리" 절 신설(영역×출처 매핑: 자료제공/부분/없음), report-spec 입력계약 "자료 우선" 행, ORCHESTRATOR Phase1 인벤토리, qa (n) 제공자료 반영 점검(자료를 유추로 표기 시 FAIL), 관리자=유추 편향→케이스 분기</sub> | <sub>—</sub> |
| <sub>2026.06.12</sub> | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**★ diagrams.css 미닫힌 `}` 수정(도식 깨짐 진짜 원인)** + `inline_css.py` 중괄호 균형 가드</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>레이아웃 구조 고정(base_template `.layout/.sidebar`) + builder 인라인 override 금지 + `.pub/.designv` house-style로 이전</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**산정 독립성**: 세션/메모리의 다른 프로젝트·수작업 수치 비교·앵커 금지, 참고원은 corpus KB뿐</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**IA 표 룰(운영 피드백)**: 1노드=1row(·/쉼표 통합 금지·전 대메뉴 동일) + `.effort-table fixed`+colgroup+word-break:keep-all</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**★ 스크립트 결정적 렌더 `build_report.py`(Phase 1-4)**: 구조화 JSON→HTML(레이아웃·IA표 1노드=1행·월별표 합계계산·영역별·간트·핵심요약·CSS·팔레트). 정합·구조·스타일을 코드가 보장</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>렌더 기본경로를 스크립트로 채택(architect→`02_spec.json`→build_report, LLM builder=폴백) + 중간물 **프로젝트별 `_workspace/{slug}/`**</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**build_report 4 렌더러 추가(역할매트릭스·WBS·개념도·인프라)** → 공수 6표 전부 + 도식 2종 결정적 렌더. css_block에 diagrams.css 인라인</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**★ 투입 연속성 가드 `build_report.compute_monthly`**: 톱니(중간월 0.5)·장기 반투입(0.5 2개월+ 연속) 자동 `[WARN]` + member `parttime:true` 예외</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>목차(사이드바) 제목 끝 괄호 부연 자동 제거(`nav_label`) + architect title 규칙(부연은 area로)</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**KB 중간물 스냅샷**: `corpus.py snapshot`(단계/게이트마다 `_workspace/{slug}`→`deliverables/{id}/workspace/` 커밋, index 불변→검색 노이즈0) + `save --ws` + 안정 id 규칙(id=slug={고객}-{주제})·corpus 디렉토리 구조 문서화</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**파일 네이밍 표준 전면 통일**: `_workspace/{slug}/NN[x]_{artifact}`(bare 금지) — 01a_site-ia·01_analysis·02_spec·02b_solution·03_draft·04_qa·05_meta. 레거시명 전부 정리, ORCHESTRATOR에 정본 표 신설, 6에이전트+CLAUDE.md 정렬</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**사용자가이드.html**(Claude Code 대화 흐름 형식: 실제 사용 시나리오 + 안내 캡션) 추가</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**투입 연속성 자동 가드**: `build_report.check_sawtooth`(톱니·0.5 2개월+ 연속 → [WARN]) + 방법론§9·architect·qa(l). 정당 파트타임은 member `parttime:true` 예외</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**인테이크 항목 추가: 수행형태(상주/비상주)·예상 인프라 포함**. 비상주→퍼블·개발 -최대30%(AI활용, 기획/디자인 제외), 상주→감면없음+상주 인력 장기0.5 금지(parttime 예외 불가). 미응답 시 상주 가정</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**QA 인력 = 기획자 겸임(표준)**: QA 전담 직군 금지, 기획 1명 막달(통합테스트·UAT·오픈)까지 유지. build_report 가드(QA 전담 직군·기획 막달0 → [WARN])</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**테스트 구간 인력 감쇠(§9)**: 막달은 신규 제작 없음 → 디자인·퍼블 2명+ 투입 시 1명만 잔류(PM·기획·개발은 풀 가능, 디자인 위주면 개발도 감원). build_report 가드(막달 디자인/퍼블 2명+ → [WARN])</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**IA 압축 자동 가드**: build_report가 children 없는 대메뉴 desc에 ·가 2개+면 [WARN](agent/proposal/하위를 한 셀에 압축). architect IA는 하위를 반드시 `children[]`로 분해 명시</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**root 오염 정리**: `.playwright-mcp/`·루트 캡처 이미지(`/*.png\|jpg\|jpeg`) `.gitignore` 차단 + site-analyst §9 캡처를 `_workspace/{slug}/` 저장 지침. 기존 루트 캡처는 `input/`로 이동</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**사용자가이드.html 보강**: 인테이크 질문(디자인·일정·상주/비상주·인프라 포함) 대화 추가, 비상주 -감면·인프라 포함 흐름 반영</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**관리자 IA 유추 강제**: IA group `admin:true` 플래그 + build_report 구분행("관리자 영역·유추·추정") + 누락 가드([WARN]). analyst 관리자 유추 필수 격상(표준 어드민 세트), architect IA=사용자+관리자 둘 다</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>목차 '공수 산정 —' 묶음 접두 자동 제거(nav_label) + 하위표 title 표이름만·번호 8-1~8-6</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**인테이크 순차 질문화**: 작성 시작 시 필요 항목을 한꺼번에 안 묻고 **하나씩** 질문→답→진행(디자인→일정→상주/비상주→인프라→TO-BE→누락). 한꺼번에 답하면 수용</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**AS-IS 인프라 이미지 판독 + TO-BE 제안**: `extract_assets.py`(docx/pptx 임베드 이미지 추출) + analyst 판독 지침 + solution-architect AS-IS(Read 판독)→TO-BE 2섹션+마이그레이션. A정유 RFP 구성도 2종 판독 실증</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>IA 표 공수 컬럼 조건부: effort가 하나도 없으면(메뉴구조도) "공수(M/M)" 컬럼 자동 생략(3컬럼)</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**서술형 섹션 6종 전용 템플릿 + 번호 자동화**: build_report에 overview(메뉴칩)·modules(menu-list)·narrative(다크 final-report)·questions(확인질문)·coverage(요건표)·insight 렌더러 추가(cards=기존 summary 재사용). `no` 미지정 시 순번 자동. 기존 산출물 8종 클래스 패턴 실증→전용화. 신규 6종 렌더·발명클래스0·Playwright 런타임(menu-grid/list·final-report 다크·effort-grid·insight·번호 1-5) GREEN</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>측정 철학 정정: IA=페이지(기능) 단위, "스타일 N"은 한 페이지 내 표시 변형일 때만(상품 56개=상품상세 1페이지·스타일은 디자인 산정에)</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**RFP 커버리지 + 확인 질문 + 인프라 AS-IS 동반**: analyst RFP 요건 전수 항목화 → architect 요건 커버리지 대조표(반영/부분/제외+사유/미확인) + "확인 필요 질문" 항상 마지막 섹션(추정·데이터갭 중립 질문) / 인프라 제안(TO-BE)은 AS-IS와 쌍. build_report 가드(확인질문 누락·TO-BE 단독 → [WARN]), qa (l)+(m) 점검</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**출력 위치 가드 + 전체경로 강제**: build_report `-o`가 `_workspace/`·`output/` 밖(temp·홈)이면 [WARN]. ORCHESTRATOR 명령 예시를 전체경로(`_workspace/{slug}/...`)로, temp/cwd 금지 규칙. qa (l)을 'build_report 모든 WARN 0'으로 일반화(IA압축·관리자누락·인력정책·출력위치 무시 금지)</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>IA 표 공수 컬럼 조건부 생략(effort 전무 시) + 관리자 출처 라벨 `admin_label`(자료 기반/유추)</sub> | <sub>—</sub> |
| <sub>2026.06.11</sub> | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>초기 구성(에이전트4·레퍼런스5·템플릿3)</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>도식화 범위 추가(개념도+AWS 인프라)</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>`effort-estimation-methodology.md` 추가(레퍼런스6) + architect 연결</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>시운전(A대학 사업) 4단계 완주 + qa가 phantom +4.0(29.0/33.0 불일치) 적발</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>CSS 스크립트 주입(`scripts/inline_css.py`) + base_template 마커화 + builder.md "CSS 직접작성 금지·도식 기본포함"</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>`report-spec.md` 추가(생성 규칙 정본: 입력계약·6표·정합 a-h·4변형) + consistency-checklist를 a-h로 교체 + architect 자기검증</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>워크스페이스 루트 `CLAUDE.md`에 하네스 트리거 규칙 등록(요건문서→파이프라인, 콜드메뉴 금지)</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**배포 패키징**: 루트 `CLAUDE.md`(현관문) + `input/`·`output/`·`.gitignore` + 상대경로 이식성 확인</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>`examples/` few-shot 라이브러리 추가(과거 완성본 4종 + INDEX)</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**corpus 집단기억** 추가(`corpus/`·`scripts/corpus.py`·`.env`) — 산출물 누적, 유사 선례 검색-증강, qa PASS 시 자동 push</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>GitLab 배포: 사내 GitLab 프로젝트. **브랜치 2개 — `etribe`(도구 코드, clone 대상) / `corpus`(데이터, orphan)**. main은 protected(미사용)</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>builder "클래스 발명 금지" 규칙 + `scripts/check_classes.py` orphan-class 가드(qa (i))</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**corpus를 별도 `corpus` 브랜치로 분리**(etribe=코드/corpus=데이터). corpus.py가 gitignored `.corpus/`에 클론·commit·push</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**IA 추출 고도화**: `scripts/ia_extract.py`(메가패널 정본·탭/그룹/외부 type·page/view 이중카운트·footer·로그인·경계bleed 섹션비율 dedup) + `ia-extraction-upgrade.md`(오류7·규칙·스키마) + site-ia-extraction/analyst/methodology/report-spec 연결</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>KB 방법론 이식(독립): playbook 2종(요건누락·공수5축검증) + corpus 피드백 루프(`corpus.py feedback`, 실제공수→과소산정 경고) + frontmatter 스키마·confidence/데이터갭</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>인테이크(정성 신호: 기획염려·디자인레벨→공수 가중) + 모델 티어링(builder·qa→sonnet) + solution-architect 분리해 architect와 병렬</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>analyst 분리(site-analyst sonnet, 사이트 IA 병렬) + 에이전트별 ref 화이트리스트</sub> | <sub>—</sub> |
|  | <sub>하네스</sub> | <sub>[proposal](agent/proposal/README.md)</sub> | <sub>**v1.1 시운전(C레저) GREEN** + 잠복결함 수정: `check_consistency.py`를 특정 프로젝트 수치 하드코딩→**실제 표 파싱 범용**으로 재작성 · `check_classes.py` `<script>`제외(JS 거짓양성) · base_template `.hero-grid` · diagrams.css `.pub/.designv` 보강</sub> | <sub>—</sub> |

</details>

<!-- RELEASE-NOTES:END -->
