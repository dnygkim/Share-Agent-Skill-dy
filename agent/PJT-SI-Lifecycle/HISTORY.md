# PJT-SI-Lifecycle — 프로젝트 인수인계 문서

> 이 하네스의 구축 맥락 · 주요 결정 · 변경 이력을 모은 문서 — PC나 담당자가 바뀌어도 이 문서로 전체 맥락 파악
> 설치 = `ONBOARDING.md` · 업데이트 = `UPDATE-GUIDE.md` · 사용 = `GUIDE.md` · 소개 · 릴리즈노트 = `README.md`
>
> **마지막 업데이트**: 2026-12-31

---

## 1. 한 줄 요약

말로 요청하면 SI 프로젝트 산출물을 요구사항 정의부터 PRD · Service Flow · IA · 화면코드 · 화면설계 · 디자인 · 퍼블리싱 · 검수까지(A ~ G) 한 흐름으로 만들고, 커뮤니케이션 문서(H)는 수시로 만드는 Claude Code 하네스. 기능 ID 단위의 PRD · SB(기본 모드)와 어드민 · 챗봇 분기도 함께 수록. 작성 규칙 · 양식 · 스크립트 · 스킬 사본이 모두 리포 안에 있어 계정 · 접속 설정 없이 동작.

---

## 2. 구성 — 어디에 무엇이 있나

| 찾는 것 | 있는 곳 |
|---|---|
| 동작 규칙 정본 | `SKILL.md` (기본 = PC/모바일 B2C 화면설계 · 모드 판별 · 작성자명 · 산출물 형태 확인) |
| 진입 안내 · 폴더 표 | `CLAUDE.md` |
| 단계 규칙 | `rules/` — 요청 해석 `routing.md` · 산출물 계약 `output-contract.md` · 착수 A ~ D `project-kickoff.md` · E `design-track.md` · F `publishing.md` · G `qa-track.md` · SEO · GEO `seo-geo.md` · H `communication.md` · 단독 작업 `stage-single.md` · 어드민 · 챗봇 `admin-sb.md` |
| 작성 규칙 | `guides/` (`fetch_guide.py`가 읽는 대상 · 목록 `guides/README.md`) |
| 양식 · 에셋 | `templates/` |
| 생성 · 점검 도구 | `scripts/` (목록 `README.md` 「폴더 구성」 · `GUIDE.md` 4.3) |
| 사본(스킬 7 · 하네스 2) | `.claude/skills/` · `screen-spec-id/` · `test-runner/` (출처 · 기준 커밋 `LINKED.md`) |
| 견본 | `samples/` (색인 `samples/README.md` · 가상 서비스 테스트커머스) |
| mod(선택) | `mods/si-lifecycle/` · 설치 목록 `.claude-plugin/marketplace.json` |

- 위치: 원본 리포(비공개)의 `agent/PJT-SI-Lifecycle/` = 정본 · 공유 리포(공개) `Share-Agent-Skill-dy`의 같은 경로 = 팀 배포용 미러
- 이름 · 위치 변경 경과 = §11(2026-11-30 · 2026-12-01 · 2026-12-03 행)

---

## 3. 작성 규칙의 위치 — 리포 한 곳

- 정본 = `guides/` · `python scripts/fetch_guide.py --mode {모드} --author "{작성자}"`가 모드별로 묶어 출력 · 네트워크 · 계정 설정 불필요
- 경과: 첫 판(2026-05)은 작성 규칙을 사내 서버에 두고 접속 설정을 마친 PC만 받아 쓰는 구조 → 2026-08-03 규칙 정본을 `guides/`에 수록해 서버를 선택 경로로 전환 → 2026-12-17 서버 · 접속 설정 경로 삭제(§14.17)
- 옛 서버 · 배포 · 접속 관리 절차(옛 §2.2 · §2.3 · §3 · §5 · §6 · §7.2 · §8)는 쓰지 않는 경로라 이 문서에서 삭제

---

## 4. 주요 결정사항 (Why)

### 4.1 Static Pretendard 1순위
- **이유**: HTML to Figma 플러그인이 Variable Font의 weight axis를 매핑하지 못해 볼드 해제
- **결정**: `Pretendard, 'Pretendard GOV', 'Pretendard Variable', ...` 순서
- **참고**: 사용자 시스템에 Static Pretendard 설치 필요

### 4.2 Description 인라인 구조 (`<p class="desc-block">` + `<br>` + `<span>`)
- **이유**: HTML to Figma가 `<div>`마다 별도 텍스트 박스로 분할 → 한 항목 = 한 텍스트 박스 유지 목적
- **결정**: 한 번호 항목을 하나의 `<p>` 안에 `<span class="lvl1|lvl2|...">` + `<br>` + `&nbsp;`(들여쓰기) 조합
- **금지**: `<div>` 분리, CSS `::before`, padding 들여쓰기

### 4.3 ETRIBE 로고 base64 손상 검증 (PNG MD5)
- **이유**: 여러 차례 Edit 작업 중 base64 문자열 변형으로 PNG 손상 발생 (디버깅에 시간 소모)
- **결정**: `generate_sb.py`가 PNG MD5 (`51732c22289dc4b1eae17c2fd855ba4a`) 자동 검증
- **위치**: `templates/sb-logo-data-url.txt` (한 번 인코딩한 후 절대 수정 금지)

### 4.4 PRD 모드의 2단계 프리뷰 (Step 0 + Step 2.5)
- **Step 0**: 사용자 프로세스 입력 요청 (A/B/C/D/E 옵션)
- **Step 2.5**: Mermaid 플로우차트 프리뷰 → 사용자 승인 (무조건, D 옵션이어도 적용)
- **이유**: 자동 생성 PRD가 ETRIBE 고유 정책 누락하는 문제 + 플로우 단계에서 수정이 PRD 단계 수정보다 cheap
- **PRD/SB 본문**: 프리뷰 없이 바로 저장 (확정된 Mermaid가 일관성 보장)

### 4.5 SB 양식 v2 — 지금의 종전 2560 시트
- 2560px 고정 폭 + 외곽 프레임(gray-30)
- 8컬럼 × 2행 메타 헤더 테이블
- 우측 Description 패널 640px (섹션 박스 2개: 화면 설명 / Description)
- 하단 ETRIBE 푸터 (full-width, 로고 background-image)
- 폰트 16px+ (메타 헤더, Description 패널)
- 샘플: `samples/b2c/` (모바일 · PC 각 4장 + 긴 화면 1장)
- 2026-12-01부터 화면설계서 기본 양식 = FRD 시트(`guides/frd-writing.md`) · 2560 시트는 선택지 · 어드민 · 챗봇 분기는 2560 시트 사용

### 4.6 이후 결정
- 단계 구성(A ~ H) · 산출물 형태 확인 · 추적형 PRD · FRD 시트 · 디자인 · 퍼블리싱 · 검수 · SEO · GEO · 커뮤니케이션의 결정 = §14 각 절의 「결정」 표

---

## 5. 실행 환경

- 필수 = Claude Code · Git · Python 3.9 이상 · 패키지 `requirements.txt`(openpyxl · python-pptx · python-docx · holidays)
- 선택 = Node.js · Chrome · Figma MCP · 디자인 스킬 6종 · Astryx · SEO · GEO 스킬 · mod(`ONBOARDING.md` 4절)
- 점검 = `python scripts/doctor.py` — Windows · macOS · Linux에서 같은 항목 · 실패 0건이면 준비 완료
- 원칙 = Windows · macOS 동일 동작(스크립트 · 문서에 한쪽 OS 전용 경로 · 명령 금지) · macOS 실제 실행은 미확인

---

## 6. 사본 · 외부 연동 스킬

- 사본 9종(스킬 7 · 하네스 2) = 정본은 원본 리포 · 갱신 `sync-linked.sh` · `.ps1` · 기준 커밋 `LINKED.md` · 사본 직접 수정 금지(이 리포에서 달라지는 것은 `rules/`의 「달라지는 것」 표)
- 외부 연동 스킬(디자인 6종 · 설치한 SEO · GEO 스킬) = 리포 미포함 · 하루 1회 최신 판 확인 · 갱신(`scripts/skills_update.py daily` · 세션 시작 훅 `.claude/settings.json`)
- Astryx = npm 패키지 · 디자인 작업 폴더마다 판 고정 · 자동 갱신 대상 제외
- 공유 리포를 받은 PC = `share/update.sh`가 사본까지 준비(`UPDATE-GUIDE.md`)

---

## 7. 사용 방법 (관리자)

- 시작 = 원본 리포의 하네스 폴더에서 Claude Code 실행 → 말로 요청(`GUIDE.md` 2.2)
- 규칙 · 양식 수정 = 원본 리포에서 수정 · 커밋 → 공유 리포 미러로 팀원 PC에 반영
- 변경 기록 = 이 문서 §11 한 줄 + §14 상세 절 · `README.md` 릴리즈노트 한 줄
- 견본 재생성 확인 = `python scripts/doctor.py`(PRD · 화면설계서 견본 재생성 비교 포함)

---

## 8. 산출물 보관

- 프로젝트 산출물 = `output/{slug}/`(리포 반영 제외) · 기본 모드 산출물 = 작업 폴더의 `01. 공통 기능/` · `90. 어드민/`(리포에 올리지 않기)
- 확정본을 둘 프로젝트 폴더 = 준비 Step 0.5(`scripts/project_folders.py` · GitLab이면 `scripts/issue_board.py`)
- 고객 자료 · 내부 문서 · 접속 정보는 리포 반입 금지 · 견본은 가상 서비스 · 받은 양식은 구조만 반영

---

## 9. 남은 일

- 디자인 방향 확정 뒤: E-3 상세 디자인 · F 전체 화면 견본 · G-3 · G-4 재실행
- 첫 실전에서: 구글 스프레드시트 올리기(H-4 · H-5 · WBS 상세판) · GitLab 실제 적용(프로젝트 폴더 · 이슈 보드)
- macOS 실제 실행 확인(`python scripts/doctor.py --json`으로 Windows 결과와 비교)
- 어드민 확장 기능 ID(`ADM-XX`)의 카테고리 디렉토리 매핑 미정(`SKILL.md` §2 「별도」 표기)
- 상세 = §14 각 절의 「확인하지 못한 것 · 남긴 것」 · 옛 TODO 가운데 서버 쪽 항목(동기화 · 보호 강화 · 사용 통계 · 배포 파일 자동 업데이트)은 서버 경로 삭제와 공유 리포 업데이트로 종료 · PC variant는 2026-05-16 완료

---

## 10. 트러블슈팅 (자주 만난 이슈들)

### 10.1 base64 PNG 손상
**증상**: SB의 ETRIBE 로고 손상(잘리거나 깨진 표시)
**원인**: Edit 툴이나 다른 편집 과정에서 base64 문자열 일부 변형
**해결**: `generate_sb.py`가 PNG MD5 자동 검증. 손상 시 `templates/sb-logo-data-url.txt` 재생성:
```bash
base64 -i templates/etribe-logo.png | tr -d '\n' > templates/sb-logo-data-url.txt
```

### 10.2 Figma에서 Description이 줄별로 나뉘는 현상
**원인**: `<div class="desc-l1">` 등 div 분리 사용했거나 CSS `::before` 사용
**해결**: §4.2 Description 인라인 구조 원칙 준수 (한 항목 = 하나의 `<p class="desc-block">`)

### 10.3 Figma 임포트 시 볼드 해제
**원인**: 시스템에 Static Pretendard 미설치
**해결**: https://github.com/orioncactus/pretendard/releases 에서 Static OTF/TTF 설치 후 Figma 재시작

### 10.4 Python 3.9 호환 오류 (`dict | str`)
**원인**: Python 3.9 PC에서 3.10 이상 전용 표기의 실행 오류
**해결**: 타입 힌트의 `|` 표기 대신 `typing` 모듈 사용 또는 힌트 제거 · `python scripts/doctor.py`가 scripts · 사본 폴더의 3.9 호환 검사

---

## 11. 변경 이력

| 날짜 | 내용 |
|------|------|
| 2027-01-01 | 다른 하네스 참조 정리 — 사본 `test-runner/` 다시 동기화(기준 커밋 `2c0a203` · 완료 보고의 내부망 URL 절차를 하네스 안에 직접 기재 · 리포트 폴더 대신 한 파일로 묶은 리포트만 별도 폴더에서 공유) · `rules/qa-track.md` · `LINKED.md`에서 이 리포에 없는 하네스 경로 삭제 · G-3 견본 HTML의 스타일 주석을 정본 문구로 통일(화면 동일) |
| 2026-12-31 | ★ 예외 점검 · 확인 질문 양식 · 옛 표현 점검 추가 — 화면마다 예외 10항목 기록(`guides/exception-check.md` · 입력 `edge` 칸 → PRD 「예외 점검」 행) · 미결 블록에 「답 전」 · 「기한」 추가(본문 9-1 표 9칸) · `build_prd.py`에 `--find` · `--also` · `retired_terms` · 정책과 다른 수치의 확인 후보 표시. 예전 원고는 그대로 빌드. 상세 §14.18 |
| 2026-12-24 | ★ A2UI 입력 폼 템플릿 추가(웹 화면 연동용) · 문서 반영 — 단계마다 묻는 질문을 웹 화면의 입력 폼으로 받는 선언형 계약 `templates/a2ui/`(질문 유형 10종 스키마 `question-types.schema.json` · 폼 색인 `catalog.json` · 단계 · 분기별 폼 14종 `forms/` · 연동 개발 안내 `README.md`)와 검증 도구 `scripts/validate_a2ui.py`(표준 라이브러리) 추가(커밋 8a64f0c). 터미널 대화의 질문은 기존 `rules/*.md` 그대로 · 웹 화면 쪽 정본은 폼 JSON · 「기본으로」로 정할 수 없는 질문은 `allowAutoDefault: false` · 민감 입력은 `secret: true`(파일 기록 금지). 같은 날 문서 반영 — `GUIDE.md` 4.5 A2UI 입력 폼 신설 · 준비 · 구조 · 도구 표 · `README.md` 폴더 구성 · 용어 · 자주 묻는 질문 · 릴리즈노트 · `CLAUDE.md` 폴더 표 · `UPDATE-GUIDE.md` 점검 표, 문서에 빠져 있던 도구 · 양식(`tc_from_json.py` · `admin_screen.py` · `wirekit.py` · `templates/html/` · 관리자 화면 스타일 3종 · WBS · 대장 입력 양식)과 H-4 · H-5 · `python-docx` 표기 보강. 시험: `validate_a2ui.py` 폼 14종 · 질문 88개 통과 |
| 2026-12-17 | ★ 설치 · 업데이트 안내와 문서 최신화 · 고객사 표기 정리 — 사용자 지시 「온보딩, 가이드 등등 모든 md 최신 기준으로 전체 업데이트」(공유 리포의 설치 안내에 예전 판의 접속 설정 안내가 남아 있다는 지적)와 고객사 표기 삭제 지시. `ONBOARDING.md`를 공유 리포 설치 방식으로 · `UPDATE-GUIDE.md`를 상시 업데이트 절차로 새로 작성 · 이 문서 §1 ~ §13을 지금 구성 기준으로 재작성(절 번호 유지). `fetch_guide.py`는 `guides/`만 읽는 도구로 단순화(서버 · 접속 설정 경로 삭제 · 이전 판 인자는 호환용 · 출력은 규칙 파일 머리 줄 외 동일). 어드민 견본의 화면 코드를 중립 코드 `DEMO`로 바꾸고 파일 9개 이름 변경 · 견본 글자 정리(어드민 SB 결과물은 바꾼 글자 외 동일). 기준 PRD 샘플 페이지의 주소 표기를 일반 표기로. 결정 · 바꾼 것 · 시험은 §14.17 |
| 2026-12-15 | ★ H-4 WBS 상세판(화면별 진척) 추가 — 사용자 지시 「WBS 디테일버전으로 추가해줬으면 좋겠어 … 화면코드 기준으로 기획/디자인/퍼블리싱/개발 진척단계를 담당자별로 체크할 수 있도록 디테일 버전을 별도로 하나 더 생성」. 작업 · 마일스톤을 보는 기존 WBS는 그대로 두고, 화면코드 한 줄마다 공정별 일정 · 진척 · 담당자를 체크하는 구글 스프레드시트용 엑셀을 별도 파일(`WBS_상세`)로 추가. 도구 `scripts/wbs_detail.py`(init · check · build · read · selftest) · 입력 양식 `templates/communication/wbs-detail.json` · 견본 `TCM-PM-WBS_상세-v0.1-20261215.xlsx` · `doctor.py` 입력 점검 항목. 결정 · 시험 · 확인하지 못한 것은 §14.16 |
| 2026-12-15 | ★ 준비 Step 0.5에 GitLab 이슈 보드 단계 질문 추가 — 사용자 지시 「… 깃랩으로 기본 저장공간 셋팅할 경우 이슈칸반보드도 단계를 문의하고 적용될 수 있도록 질문단계에 추가」. 만들 위치가 GitLab일 때 기본 단계 그대로 / 단계 변경 / 생략을 묻고, 미리보기 뒤 확인을 받아 적용(`--apply`). 도구 `scripts/issue_board.py`(show · init · gitlab · selftest) · 단계 정본 `templates/issue-board/default.json` · GitLab 접근 토큰은 환경 변수에서만. 결정 · 시험 · 확인하지 못한 것은 §14.15 |
| 2026-12-09 | ★ 준비에 프로젝트 폴더 구조 생성 단계(Step 0.5) 추가 — 사용자 지시 「프로젝트 시작 시, 폴더구조 생성 단계도 추가 … 2개 구조를 기준으로 문의하고 선택한 폴더구조로 로컬PC 또는 깃랩에 셋팅」. 사용자 제공 샘플 2종(「@ 구축프로젝트 샘플」 · 「@ 폴더구조 샘플」)의 폴더 이름을 구조 정본(`templates/project-folders/build.txt` 55개 · `basic.txt` 11개)으로 옮기고, 착수 때 구조(구축 프로젝트형 / 기본형 / 내 구조 / 생성 생략)와 위치(로컬 PC / GitLab / 둘 다)를 묻는다. 도구 `scripts/project_folders.py`(list · show · create · git — 기존 폴더 · 파일 무변경 · Git 저장소는 `.gitkeep`만 커밋 · 올리기는 `--push`를 붙였을 때만 · 주소의 토큰 거절). 진행 기록 「프로젝트 폴더」 칸 · 확정본을 둘 자리 기본 대응안. 결정 · 시험 · 확인하지 못한 것은 §14.14 |
| 2026-12-09 | ★ E 디자인에 Astryx 추가 — 사용자 지시 「디자인 단계에 위 깃허브도 적용 … 지금 디자인 단계에 어떻게 추가하면 좋을지 검토해서 적용」(meta/astryx)으로, Meta의 컴포넌트 시스템 Astryx를 **작업 화면의 틀 · 부품** 자리에 넣었다. 스킬이 아니라 npm 패키지(React 19 컴포넌트 · 페이지 템플릿 · 테마 · CLI)라 디자인 스킬 6종과 따로 두고, 사용 방식을 퍼블리싱 방식으로 갈랐다 — 퍼블리싱 방식이 React거나 사용자가 지정하면 제작(화면 원본 `.tsx` → 한 파일 HTML · 원본이 F 퍼블리싱의 출발점), 정적 · 미정이면 참고(화면마다 맞는 템플릿 · 부품 문서를 구성의 기준으로 삼고 제작은 impeccable). 같은 날 사용자 정정 「퍼블리싱은 리액트로 작업할 수도 있어. 확정된 언어가 아니야」로 퍼블리싱 방식을 프로젝트마다 확정하는 값으로 뒀다(기본값 미지정 · F-1 확인 표 · `publish_track.py init --method` · `rules/publishing.md` §2.1). 도구 `design_track.py astryx`(setup · run · export · status) · 양식 `templates/design/astryx/` · 규칙 `rules/design-track.md` §0.1 · §0.4 · §1 · §2 · §3 · §4 · §5 · §6 · `guides/design-draft.md` · F-1 마크업 환경 행(React 원본 인계 / 다시 짜기). 스크래치 화면 한 장으로 설치 → 테마 빌드 → 내보내기 → 추적 점검 → 측정 → 시안 보드를 돌려 봤다. 결정 · 확인한 것 · 남긴 것은 §14.13 |
| 2026-12-06 | ★ E 디자인에 taste-skill 추가 — 사용자 지시 「디자인 작업단계에 taste-skill 추가해줘. 적용할 순서나 확인 후 진행 등 최적의 방향으로 적용」. 설득 화면(메인 · 랜딩 · 소개 · 프로모션)의 제작을 taste-skill에 두고, 작업 · 읽기 화면의 제작과 기준 문서 · 검사는 impeccable에 그대로 둔다(한 화면의 제작 스킬은 하나 · 화면 계약의 `mode`로 나눈다 · 디자인 스킬 6종). 순서 = E-1 방향 정하기(키트 복사 → 브리프 → 문구 → 화면 계획 → 뽑기 → 첫 화면 미리보기) → E-2 설득 대표 화면 + 마감 게이트 → `DESIGN.md` → 작업 대표 화면 → 다섯 렌즈 검사 → E-3. 확인 지점 = 형태 확인의 「제작 스킬 배정」 · E-1 GATE의 뽑기 결과 · 구역 계획 · 첫 화면 미리보기 확정 · E-2 GATE의 게이트 결과 · 면제 · 대체 사진(`GATE: PASS`는 시안 확정을 갈음하지 못한다). 도구: `design_track.py kit`(키트 복사 · 판 대조) · 모듈 스크립트 화면의 측정 · 캡처 경로(127.0.0.1) · 발송용 이미지 이어 붙이기 · `skills` 6종 · `skills_update.py` 플러그인 5종. 스크래치 화면 한 장으로 뽑기 → 제작 → 게이트 → 추적 점검 → 측정 → 내보내기를 돌려 봤고, 견본은 다시 만들지 않았다(디자인 방향 답 대기). 결정 · 확인한 것 · 남긴 것은 §14.12 |
| 2026-12-04 | ★ SEO · GEO 단계별 적용 · PRD 명시 — 사용자 지시 2건(「화면설계, 디자인 단계에서도 SEO/GEO 최적화를 고려한 설계가 반영되어야 해 … SEO/GEO 적용대상인지 먼저 문의하고 각 단계 작업을 시작」 · 「SEO, GEO가 적용될 경우 PRD에도 관련 내용이 명시 되어야 해」)으로, 뒤에서 점검해 되돌리던 구조를 앞에서 정해 내려보내는 구조로 바꿨다. 값 「SEO · GEO 적용」(대상 / 대상 제외 / 미정)을 준비 · B · D · E · F 착수 때 먼저 확인하고(D · E · F는 답을 받기 전에 시작하지 않는다 · 개발 단계는 자리만 예약), 대상이면 PRD(본문 머리 줄 · 성공 기준 · 프로젝트 스펙 9절 · 정책 `POL-SEO` · 화면 상세 행) → IA 비고 → 화면설계서 `seo` 칸 → 시안의 구조 → 퍼블리싱 머리 정보로 내려보낸다. 단계마다 확인 수단을 뒀다(`build_prd.py` 기재 점검 · `seo_geo.py plan` · `check --stage design` · `check --frd`). 견본 재생성: PRD v0.3 · IA v0.3 · 화면설계서 v0.4 · G-4 리포트 v0.2(재점검 — 사람 확인 미흡 6 → 3 · 지적 13 → 12건). 결정 · 고친 파일 · 확인하지 못한 것은 §14.11 |
| 2026-12-04 | ★ G-4 SEO · GEO 점검 추가 — 다른 세션이 전달한 조사 자료(「SEO GEO 최적화 스킬.md」 · 검색 · AI 답변 노출 12항목과 공개 스킬 조합)를 G 검수 아래 단계로 옮겼다. 점검 도구 `scripts/seo_geo.py`(check = 자동 점검 42개 + 사람 확인 10건 병합 · report · skills · 표준 라이브러리 · 네트워크 미사용) · 규칙 `rules/seo-geo.md` · 앞 단계 예방 항목(B · D-1 · D-3 · F — PRD 프로젝트 스펙 양식에 9절 「검색 · AI 답변 노출」) · 산출물 `G-4. SEO-GEO점검/` · 견본 `samples/pipeline/G4_seo-geo/`(메인 1장 · 지적 13건) · 외부 SEO · GEO 스킬 7종 등록(선택 설치 — `skills_update.py install`은 사용자 확인 뒤 · 출처 표시가 맞는 폴더만 일일 갱신 · 판 고정 `.pin`) · `doctor.py`에 견본 재현 점검(`sample.seo`). 제3자 스킬은 이 리포와 사용자 설정 어디에도 설치하지 않았다(설치 · 갱신 시험은 임시 폴더). 결정 · 조사 결과 · 한계는 §14.10 |
| 2026-12-03 | ★ 위치 이동 — 독립 폴더(별도 리포 `dnygkim/PJT-SI-Lifecycle`의 작업본)에서 원본 리포 `Dykim-Agents-Skills`의 `agent/PJT-SI-Lifecycle/`로 폴더째 이동(사용자 결정 「원본 리포 폴더에만 저장」 · 이동은 다른 세션이 실행 · 커밋하지 않은 변경 235개 파일 포함 · 옮긴 뒤 작업본 435개 파일을 이동 전 사본과 대조해 일치 확인). 별도 리포는 `fe1566f`에서 보관만 한다. 따라 바뀐 것: `sync-linked.sh` · `sync-linked.ps1`의 기본 원본 경로 = `../..`(이 폴더가 든 원본 리포) · `LINKED.md` 갱신 안내 · `scripts/doctor.py`가 기록된 파일이 아직 없을 때 git 기반 두 점검(작업본 줄바꿈 · 셸 스크립트 실행 권한)을 「통과」가 아니라 「생략」으로 보고한다. 알아 둘 것: 원본 리포는 `agent/*/.claude/skills/`를 추적하지 않는다 — 스킬 사본 7종은 원본 리포를 받은 뒤 `sync-linked`로 다시 채운다(새 위치에서 동기화 실행은 아직 해 보지 않았다) · 세션 시작 훅(`.claude/settings.json`)은 이 폴더에서 연 세션에서만 돈다 · mod 등록 파일(`.claude-plugin/marketplace.json`)이 리포 맨 위가 아니게 됐다 — 설치 안내는 사용자 확인 뒤 정리한다 |
| 2026-12-03 | ★ H-4 WBS · H-5 통합관리대장 후속 정리 — 이슈의 영향도 · 긴급도 값 이름을 「상 · 중 · 하」로(우선순위 = 긴급 · 상 · 중 · 하 · 옛 값 「높음 · 중간 · 낮음」은 `check`가 새 값과 함께 지적하고 `read` · `--force` 생성은 바꿔 적는다) · 상위(L1 · L2) 행과 요약의 상태를 하위 행 상태를 세는 수식으로(전부 완료 = 완료 · 전부 보류 = 보류 · 대기와 보류뿐 = 대기 · 그 밖 = 진행중 — 엑셀과 HTML이 같은 판정 · 입력에 적거나 목록에서 고르면 그 값으로 고정) · 통합관리대장 엑셀 표지에 문서 이름 · 공휴일 고정(입력 `holidays` · `--pin-holidays` — 패키지 판이 달라도 같은 산출물) · 제헌절은 2026년부터 공휴일(2026-01-29 국회 의결 기준 · 원문 대조는 하지 않았다) · 개정 이력을 엑셀 「개정이력」 시트와 HTML이 같은 내용으로(입력 `history` · 시트는 오래된 것부터 · `read`가 되읽고 구분은 추정한다) · 도구 출력과 엑셀에 적는 글자의 ㅁ 어미 정리. 견본 4건 제자리 재생성(작업 50행 · 이슈 9건 · 인력 10명 · 공휴일 7일 · 상위 상태 수식 21행) · 엑셀 수식과 HTML 대조 불일치 0칸(WBS 541칸 · 통합관리대장 684칸 — 자체 계산기 기준) · 변형 시험 80건 · `doctor.py` 실패 0 |
| 2026-12-03 | ★ 순서 9(G-3 테스트 실행) 절차 실증 — 퍼블리싱 견본(메인 1장)을 로컬 서버로 띄워 test-runner Playwright 경로로 PC 1회차 실행(Pass 2 · Fail 0 · Block 7 · 실행 제외 241) · 견본 `samples/pipeline/G3_testrun/`(결과 엑셀 · HTML 리포트 · 증적 18장 · 회차 기록). 규칙 보완(`rules/qa-track.md` §3 · §5 — 로컬 서버 · 실행 제외 사유 · 도착 화면 미제작 · `[확인 필요]` 처리 · Playwright 명령 줄 · 브라우저 준비) · `scripts/serve.py --port 0` · 퍼블리싱 규칙에 파비콘 지정. test-runner 정본 결함 23건(상 1 · 중 10 · 하 12)은 원본 리포 소관으로 §14.7에 기록(사본은 고치지 않았다) |
| 2026-12-03 | ★ E-3 시험 제작에서 나온 규칙 · 도구 결함 15건 반영 — **도구**(`scripts/design_track.py`): `measure` 신설(화면 깨짐 측정 — 시안을 정한 폭으로 열어 문서 폭 넘침 · 화면 밖으로 나간 요소 · 좁은 폭의 작은 누르는 영역을 잰다. 반영 중에 생긴 8px 버튼과 폭 768의 표 넘침이 캡처로는 보이지 않았다) · `check` / `export --screens`(화면 목록 대조 — 한 채널 입력만 넣은 계약에서 나머지 채널이 「미제작」으로도 나오지 않았다) · 화면 계약에 번호 있는 요소의 와이어 글자 수록(검토자 세 곳이 와이어에 있던 문구를 지어낸 문구로 짚었다) · 좁은 폭 첫 화면 이미지(`.first` — 화면 아래에 붙는 요소가 전체 높이 이미지에서는 맨 끝에 찍힌다) · 완료 줄의 이미지 수 = 실제 파일 수 · 수정 이력을 날짜순으로. **규칙**(`rules/design-track.md` · `guides/design-draft.md`): 판정 렌즈가 다 끝난 뒤 반영(끝나지 못한 렌즈는 단일 맥락 판정으로 바꿔 사유 기재) · 계약 고정이라 시안에서 못 고치는 「상」은 따로 세어 확정 보류 사유로 GATE에 · 확정한 규칙을 조정해야 풀리는 지적은 유지로 닫지 않고 조정안으로 GATE에 · 두 평가는 순서가 아니라 맥락 분리 · PRD의 미확정 값은 출처와 미확정임을 기록 · 판정 제외 표에 상태 시안 틀 오탐 · 폼 화면의 좁은 폭 첫 화면 기준 · 원자료의 절대 경로 치환 · 채널 입력은 전부 `init`에. **견본**: 디자인 견본의 화면 계약을 화면설계서 v0.3 · FO + BO 입력으로 갱신(화면 9 · 요소 86)하고 다시 내보냄 — 측정 결과 넘침 0 · 폭 390의 작은 누르는 영역 4곳(리포트 지적 9 · 방향 확정 뒤 반영). **확인**: 시험 제작 작업 폴더(7화면 · 14파일 × 폭 3종) 측정 통과 · 깨뜨린 시험 화면에서 넘침 1 · 작은 영역 2 검출 · `init`을 다시 돌려 변경 0건 |
| 2026-12-03 | ★ H-4 WBS · H-5 통합관리대장 추가 — 사용자 지시 「커뮤니케이션 하위에 WBS 생성 스킬 추가 … HTML, 구글스프레드시트 포맷 2개 … html은 지금 적용중인 기본 스타일로」 「커뮤니케이션 단계 하위에 통합관리대장 추가 … 이슈관리, WBS, 인력현황만 … 구글스프레드시트, HTML 2개」. `scripts/pm_ledger.py`(wbs · ledger · read · check · `--xlsx` · `--html`) + `scripts/pm_ledger_html.py`(HTML 판 · 기준일 스냅샷 · A4 가로 인쇄) + `templates/communication/wbs.json` · `ledger.json`(입력 양식) · `ledger.css` + 사본 `.claude/skills/wbs-generator`(사본 9종). 엑셀은 wbs-generator 양식을 불러 구글 시트 호환으로 다듬고(조건부 서식 · 열 범위 · 끊긴 이름) 통합관리대장은 그 위에 이슈 관리 대장 · 인력 현황 시트를 더한다. HTML 수치는 엑셀 수식과 대조했다(자체 계산기 기준 불일치 0칸 — 실제 엑셀 · 구글 시트 계산값과는 미대조). 산출물 폴더 `H-4. WBS/` · `H-5. 통합관리대장/`(`init_project.py`) · 견본 `samples/pipeline/H_communication/`(작업 50행 · 이슈 9건 · 인력 10명 · 가상 자료). 참고로 받은 통합관리시트는 구조만 따왔다(내용 미반입). 구글 스프레드시트로 올리는 실증은 올릴 위치 확인 뒤 |
| 2026-12-03 | ★ 남은 검증 일괄 실행 — 순서 8(G-2 TC 250건 · `scripts/tc_from_json.py` · 견본 `G2_testcase/` · 규칙 · 도구 결함 20건 반영) · 10 · 18(요청 문장 71개 모의 실행 → 빈 곳 · 모순 37건 · 끊긴 참조 16건 반영) · Windows · macOS 동일 동작(감사 33건 반영 · `scripts/doctor.py` · `envtools.py` · `requirements.txt` — macOS 실제 실행은 미확인) · 관리자 화면에 관리자 템플릿 적용(`admin_screen.py` · `wirekit.py` · `templates/frd/admin-fit.css` · `admin-mix.css` · `templates/publish/admin-page.css`) · `si-lifecycle` mod 수록(`mods/si-lifecycle/` · `.claude-plugin/marketplace.json`). 그 뒤 정리: 화면설계서 견본의 실주소 형태 표기를 가상 주소로 · 화면설계서 판은 한 문서 한 값(`build_frd.py`가 입력 사이 판 불일치를 지적) · 견본의 「없음」 표기 정리(방어설계 점검 값 「해당없음」 → 「미해당」 포함 · 화면 문구 「옵션: 없음」은 서비스 문구라 유지) · 어드민 · 챗봇 도구의 작성자 기본값을 미지정 표시(`-`)로 · PRD와 화면설계서 견본 재빌드(`doctor.py` 통과 19 · 주의 4 · 실패 0). 남은 것 = 14(E-3) · 15(F 전체 화면) — §14.5 · §14.9 |
| 2026-12-03 | ★ 외부 연동 스킬 하루 1회 최신 판 확인 · 갱신 — 사용자 지시 「외부스킬을 적용한건 매일 1회 최신버전 조회 후 업데이트」. `scripts/skills_update.py`(표준 라이브러리) 신설: `status [--refresh]`(설치 판 · 카탈로그 판 · 원본 폴더와 견주기) · `update`(플러그인 4종 = `claude plugin marketplace update` → `claude plugin update` / `web-design-guidelines` = 원본 깃허브 폴더를 받아 내용이 다를 때만 교체) · `daily`(하루 1회 · 실패 시 1시간 뒤 재시도 · 잠금 파일 · 종료 코드 항상 0 · `--background`). 자동 실행 = ① 세션 시작 훅(`.claude/settings.json` 신설 — `startup｜resume` · 뒤에서 실행) ② E 디자인 준비 점검(`design_track.py skills` — `--no-update`로 생략). 미설치 스킬은 자동 설치 대상 제외 · 끄기 `PJT_SKILLS_UPDATE=off` · 기록은 리포 밖 `{Claude 설정 폴더}/pjt-si-lifecycle/`. 2026-12-03 첫 실행: 5종 모두 최신(갱신 0). 반영: `rules/design-track.md` §0.4 · §6 · `LINKED.md` · `README.md` · `GUIDE.md` · `SKILL.md` · `CLAUDE.md` |
| 2026-12-03 | ★ E-1 「레퍼런스 문의」 신설 — 사용자 지시 「디자인 시안 추출단계에서, 레퍼런스 링크나 이미지를 넣어서 최대한 수준이 높아보이게 제작되도록 문의 단계를 추가」. 형태 확인과 한 번에 ① 레퍼런스 1 ~ 3개(주소 · 캡처 이미지 · Figma 주소 + 마음에 드는 점 · 지정 / 참고) ② 실제 자료 ③ 피할 것 문의 → `design_track.py ref add`로 작업 폴더 `refs/`에 캡처 → 프롬프트 md 3.1 레퍼런스 표 · 3.2 실측표(9항목) → 방향 후보 · 대표 화면 · 첫눈 판정(`ref sheet` 대조)의 기준. 답이 「없음」이면 후보 3곳 제안 · 답 없는 실행은 자체 선정 + 방향 확정 때 재문의. 새 도구 `scripts/chrome_cdp.py`(표준 라이브러리 · Chrome 원격 조종 — 쿠키 안내 · 팝업 등 화면을 가리는 층 숨기고 찍기 · 긴 화면은 화면 단위로 찍어 이어 붙이기 · 모바일 폭) · `ref list / remove / sheet`. 캡처는 작업 폴더에만(산출물 · 리포 미수록). 반영: `rules/design-track.md` §1의 2번 · `guides/design-draft.md` §10 · `rules/output-contract.md` · `routing.md` · `stage-single.md` · `SKILL.md` · `README.md` · `GUIDE.md` · 양식 2종 · 견본 프롬프트 md와 검사 리포트 |
| 2026-12-03 | ★ E-2 견본 반려 대응 — 사용자가 메인 시안(「견본 판」)을 디자인으로 볼 수 없는 수준으로 반려. 원인 = 사진 부재를 자리 표시로 둔 것 · 검사 수치(추적 7/7 · 「상」 0)를 확정 근거로 쓴 것 · 무인 실행 방향을 확정처럼 다룬 것. 규칙 보강: 품질 하한(빈 사진 자리 · 자리 표시 글자 · 색 테두리 위계 금지) · 시안용 대체 사진(쓸 수 있는 라이선스 + 출처 기록) · 시안 검사 맨 앞 「첫눈 판정」 · 무인 실행 방향은 미확정 표기(`rules/design-track.md` · `guides/design-draft.md` · 양식 2종). 견본 메인 다시 제작(「사진이 먼저 보이는 모노톤 편집숍」 · 사용자 확정 전) · 1차 기록은 `samples/pipeline/E_design/work/rejected-20261203/`. `export --shot-format jpg` 추가(사진이 든 화면의 PNG 2배는 화면당 5MB대) |
| 2026-12-03 | ★ 단계 구성 재편(A ~ H) — 사용자 지시로 「본선 5단계 + QA 트랙 + 디자인 트랙」을 한 흐름 A 요구사항 정의 → B PRD → C Service Flow → D IA · 화면코드 · 화면설계 → E 디자인(E-1 · E-2 · E-3 상세 디자인 신설) → F 퍼블리싱(신설 · 코딩리스트) → G 검수(G-1 · G-2 · G-3) + H 커뮤니케이션(H-1 산출물 관리계획서 · H-2 회의록 · H-3 정기보고 · 수시)으로 바꿈. 모든 단계에 산출물 형태 확인(기존 규격 문서 / HTML / 내 양식 · 제작 사이즈), 자연어 요청 해석(`rules/routing.md`), PRD의 화면 대응 방식 필수, HTML 기본 스타일(PRD · 코딩리스트 계열), 사용 가이드 `GUIDE.md`. 산출물 폴더 · 견본 폴더 이름 변경. 상세 §14.9 |
| 2026-12-03 | ★ 디자인 트랙 견본 수록 · 보강 — 테스트커머스 메인 한 장을 A → B → C로 끝까지 돌려 `samples/pipeline/D_design/`에 수록(무인 실행 · 방향은 스킬 배정 「견본 판」). 마감 검토 8건 → 검사 다섯 렌즈 23건(상 1 · 중 10 · 하 12) → 반영 18건 → 비평 재확인. 그 과정에서 드러난 것을 보강: 좁은 폭 캡처(iframe 방식) · 발송용 이미지의 첫 장면 · 화면 계약의 번호 없는 영역(`common`)과 추적 점검 참고 알림 · `export --shots --narrow` · 이동 링크 규칙 · 화면 모드 한글 표기 · 문서와 도구 문구의 표현 정리. 상세 §14.8 |
| 2026-12-03 | ★ 디자인 트랙 신설 — 사용자 지시 「화면설계서 또는 PRD 다음 단계, 또는 디자인시안 바로 추출하는 업무 단계를 추가」 「추천 A,B,C 단계별로 적용되도록 하네싱」. 본선 옆에 A 디자인 방향 · B 시안 제작 · C 시안 검사를 두고(단계 번호를 밀지 않음) 디자인 스킬 5종을 역할로 나눠 연동 — ui-ux-pro-max = 자료 조사 · impeccable = 주 제작 · hallmark = AI 티 점검 · web-design-guidelines = 규칙 검사 · frontend-design = 빠른 시안. 진입 3가지(화면설계서 뒤 · PRD 뒤 · 바로 추출). `rules/design-track.md` · `guides/design-draft.md` · `scripts/design_track.py`(스킬 준비 점검 · 화면 계약 · 추적 점검 · 시안 보드 내보내기) · `templates/design/` 신설, 형태 질문 · 단계 단독 작업 · 진행 기록 · 폴더(`D. 디자인시안/`) 반영. 스킬은 사본 없이 외부 연동(§14.8) |
| 2026-12-03 | ★ 이름 변경(2차) — 사용자 지시 「kickoff라는게 너무 시작지점에 포커싱 된 것 같아. 프로젝트 착수부터 종료까지, 하나로 진행한다는 의미를 담아서 cycle 이런 단어」 → 3안(`PJT-SI-Lifecycle` · `PJT-FullCycle` · `PJT-Cycle`) 중 1안 선택 → 이어서 사용자 지시 「이름은 PJT-SI-Lifecycle로 적용할께」로 확정. 에이전트 · GitHub 리포 · 작업 폴더 이름을 `PJT-Kickoff` → `PJT-SI-Lifecycle`로 변경(중간에 `PJT-Lifecycle`을 거침), 문서 제목 · 폴더 구조 표기 · 진행 기록 양식 · PRD 생성 도구 표기 반영, 견본 PRD 다시 빌드. 스킬 식별자(`feature-spec`) · 설치 경로 · 「프로젝트 착수 모드」 명칭 · `rules/project-kickoff.md` 파일명은 그대로 둠 |
| 2026-12-01 | ★ 이름 변경 — 사용자 지시 「agent 이름을 PJT-Kickoff 이걸로 바꿔줘」. 에이전트 · GitHub 리포 · 작업 폴더 이름을 `PJT-Planning-Kickoff-Agent` → `PJT-Kickoff`로 변경. 문서 제목 · 폴더 구조 표기 · 진행 기록 양식 · PRD 생성 도구 표기(`build_prd.py`의 generator) · 원격 주소 반영, 견본 PRD 다시 빌드. 스킬 식별자(`feature-spec`)와 설치 경로(`.claude/skills/feature-spec/`)는 그대로 둠. 아래 이력의 옛 이름은 당시 표기로 남김 |
| 2026-12-01 | ★ 화면 플로우 = 선택 사항 · 2단계 플로우차트와 구분 — 사용자 지시 「flow는 선택사항으로 적용되도록 단계에 적용 · 적용할지 문의하고 적용 확인하면 그때 추출」 「이 플로우차트랑 단계 구분되어야」. 화면설계서 시트 사이 연결선 + 플로우맵을 「화면 플로우」로 이름 짓고 5단계의 선택 작업으로 둠 — 형태 질문에서 적용 여부를 함께 묻고 확인 때만 `--screen-flow`로 생성(`build_frd.py` · `frd_to_figma.py`), 답이 없으면 미적용. 산출물 계약 · 착수 5단계 · 단계 단독 작업 · 진행 기록 양식에 행 추가, 2단계 플로우차트와의 구분 표(`guides/frd-writing.md` §5) |
| 2026-12-01 | ★ 화면설계서 시트 사이 플로우 — 사용자 지시 「설계서 간에도 플로우가 적용되어야」(참고 = product_design_dongh 플로우 맵). 와이어의 `data-link`(누르는 곳 → 도착 화면 · `data-pass` 넘기는 값)와 입력의 `flows`(흐름 묶음)에서 시트 배치와 연결선을 만듦 — 배치 · 길 찾기 `templates/frd/route.js`(HTML · Figma 공용), 플로우맵 `flowmap.html`(`flowmap.js` · `flowmap.css`), Figma 연결선 파일 `frd_99_flow.svg`. 이어진 지시로 선을 그레이톤 · 굵기 6으로 변경(시트 안은 3). 견본 FO 섹션에 연결 12개 적용 |
| 2026-12-01 | ★ 화면설계서 하위 번호 — 사용자 지시 「하위 넘버링은 부모 레이어, 상위 넘버링에서 -1, -2 형태로 증감(4-1 · 4-2 · 4-3)」. 번호를 두 단계(`N` · `N-k`)로 정함 — 영역 안 세부 요소, 그 요소에서 열리는 팝업 · 레이어 · 상태 조각과 그 안의 요소가 하위 번호. 종전 `P1` · `L1` · `S1` · `a` `b` `c` 폐지. `build_frd.py --check`에 형식 · 부모 · 순번 · 영역 안팎 · 1:1 점검 추가, 줄 첫머리 번호(`1.` · `1-1.`) 대신 굵은 소제목. 견본 9장의 와이어 · 항목정의 재작성, `sb_to_prd.py`는 예외 줄만 있는 하위 항목을 부모 항목의 예외로 합침 |
| 2026-12-01 | ★ 화면설계서 FRD 시트 · 플로우차트 템플릿 스타일 · Figma 전송 조립 — 사용자 지정 양식 2종: 화면설계서 = Figma 「[기획][ETRIBE] 화면설계 가이드」 시트(`guides/frd-writing.md` · `build_frd.py` · `templates/frd/`), 플로우차트 = Flowchart Template 스타일(`guides/flowchart-rules.md` §3 · `flow_to_figma.py`). Figma는 사용자가 준 디자인 파일 · 페이지에 전송 파일 업로드 → `figma_build.js` 조립으로 생성(`frd_to_figma.py` · `figma_kit.py` · `figma_upload.sh`). `sb_to_prd.py`가 FRD 입력을 읽음. 단계별 검증 순서 3 · 6 수행(§14.7). 종전 2560 시트는 선택지로 유지 |
| 2026-11-30 | 단계별 검증 시작 — 순서 1 · 2 · 4 · 5의 스크립트 연결을 실제 파일로 확인(§14.7). 작업 PC에 `openpyxl` 설치. 요구사항 정의서 · IA · 화면명세서 엑셀을 견본에 수록, 견본 요구사항 원고를 `requirements.json`에서 다시 생성. `req_to_prd.py` — 상세설명의 라벨 줄(`# ` · `! ` · `> `) 보존 |
| 2026-11-30 | 단계 연결 스크립트 추가 — `scripts/ia_to_prd.py`(IA · 채번 결과 → PRD `06_IA.md` · 본문 5절 화면 목록 · `screen-list.json`) · `scripts/sb_to_prd.py`(화면설계서 Description → PRD 화면 상세 원고 초안). 견본 PRD의 IA 원고를 스크립트 출력으로 교체해 다시 빌드. 4단계 설정 견본 `samples/pipeline/04_screen-spec/`. 6차 예정 항목 중 Description 고정 순서 · 하위 상태 견본 · 판정표 · 상태값 사전은 화면설계서 양식 유지 결정에 따라 보류(§14.6) |
| 2026-11-30 | 2 · 3단계 양식과 견본 — `templates/flow/플로우차트.md`(Mermaid + 방어설계 점검 표 + 화면 연결 표 + 화면 후보 목록) · `samples/pipeline/02_flow/`(플로우 2개 · Mermaid 문법 검증) · `templates/ia/ia-input.json` · `samples/pipeline/03_ia/`(4단계 연결형 헤더 입력) |
| 2026-11-30 | ★ 5단계 본선 + QA 트랙 구성 — 사용자 결정: ① 단계 구성은 5단계 본선 + QA 트랙 ② 요구사항 추출 · 정의 단계 뒤에 PRD 생성 ③ 테스트 실행 결과는 qa-master가 만든 엑셀에 기입 ④ 검증은 전체 구성을 끝낸 뒤 단계별로 순차 진행 ⑤ 단계마다 단독 작업 가능. `requirements-generator` · `qa-master` 스킬과 `test-runner` 하네스를 사본으로 포함(사본 6종). 1단계를 1-A 요구사항 추출 · 정의(요구사항 정의서 엑셀 · GATE) → 1-B PRD 생성으로 나누고, 확정 요구사항(JSON)을 PRD 요구사항 원고로 옮기는 `scripts/req_to_prd.py` 신규(요구 ID 채움 · 출처 · AI추정 표시 유지). 5단계 끝에 검수(qa-master 모드 2)를 두고, QA 트랙 6단계 테스트케이스 설계(qa-master 모드 1 · 양식 고정) · 7단계 테스트 실행(test-runner · 6단계 TC 엑셀 복제본의 실행 컬럼에 결과 기입)을 `rules/qa-track.md`에 정리. 한 단계만 따로 하는 요청의 준비 · 저장 위치는 `rules/stage-single.md`. `init_project.py`가 `06. 테스트케이스` · `07. 테스트결과` 폴더까지 만들고 진행 기록 양식에 1-A · 1-B · 검수 · QA 트랙 줄 추가. 예정했던 7차 「정합 · 밀도 검사」는 새 도구를 만들지 않고 검수로 대체 |
| 2026-11-30 | ★ 2단계 Flow에 방어설계 점검 연결 — 사용자 지시 「flowchart-defense · ia-builder 두 스킬도 에이전트 단계에 묶어야」. `ia-builder`는 3단계 IA 생성에 이미 연결돼 있었고, `flowchart-defense`(흐름도 검토 · 방어설계)를 사본으로 넣어(`.claude/skills/flowchart-defense/`) 2단계에 연결. Mermaid 초안 뒤 패턴 1~8을 순회해 빠진 예외 · 실패 · 빈 결과 · 취소 · 막다른 길을 보강하고(`[추가]` · `[추정]` 표기 · 패턴 근거), 플로우마다 방어설계 점검 표를 붙이며, 확인 항목은 PRD 9절 미결 · 10절 가정으로 옮김. 고객이 준 플로우차트는 새로 그리지 않고 그 스킬의 절차(원본 인벤토리 확정 → 보강 → 검토 리포트)로 처리. `sync-linked` · `LINKED.md`에 사본 1종 추가 |
| 2026-11-30 | ★ 독립 리포 분리 — 사용자 지시로 `Dykim-Agents-Skills`의 `agent/feature-spec-sb`에서 독립 리포 `PJT-Planning-Kickoff-Agent`(비공개)로 옮김. 이후 디벨롭은 이 리포에서 진행하고, 구판(5단계 재편 전)은 원본 리포 `agent/old/feature-spec-sb`에 보관. 3 · 4단계가 쓰는 `ia-builder` 스킬 · `screen-spec-id` 하네스는 사본으로 포함(`.claude/skills/ia-builder/` · `screen-spec-id/` · 정본은 원본 리포 · `LINKED.md` · `sync-linked.sh/.ps1`) — 클론 뒤 `sync-skills` 단계가 없어짐. 리포 바깥을 가리키던 경로(`../screen-spec-id` · `../../skills` · `../../global-house-style`)를 새 구조로 고침. 원본 리포 루트 `.gitignore`가 막던 `output/`을 이 리포 `.gitignore`에 추가 |
| 2026-11-30 | ★ 착수 1단계 PRD = 추적형 PRD(디벨롭 2차) — 사용자 지시 「PRD 샘플은 아래 페이지를 샘플이자 기본으로」(사내 프로젝트 PRD 페이지 · 열람 비밀번호 필요). 그 페이지의 표시 계층(스타일 · 연결 스크립트 · 글꼴)을 `templates/prd-trace/assets/`로 옮기고 프로젝트에 묶인 값을 설정으로 뺌. 원고(md) 세트를 그 표식의 HTML 한 파일로 묶는 `scripts/build_prd.py` 신규(연결 점검 `--check` · 블록 번호 기입 `--assign-ids` · 앞 판 `old/` 이동). 원고 양식 `templates/prd-trace/docs/`, 작성 규칙 `guides/prd-trace-guide.md`, 가상 서비스 견본 `samples/pipeline/01_prd/`. `init_project.py`가 PRD 원고 양식까지 깔도록 확장. `rules/output-contract.md` · `rules/project-kickoff.md`의 1단계를 새 규격으로 교체(착수에서 기능별 9섹션 PRD는 쓰지 않음 · 2~5단계 승인 때 PRD 재빌드), 2단계 Flow의 기본 매체를 Mermaid + Figma(`generate_diagram`)로 변경(절차는 잠정 · 3차에서 실행 확정). 고객 프로젝트 문서인 원본 페이지의 내용 · 사본은 리포에 두지 않음. 상세는 §14.4 |
| 2026-11-30 | ★ 5단계 파이프라인 재편(디벨롭 1차 · 뼈대) — 프로젝트 착수 순서를 「PRD 추출 → Flow 추출 → IA 생성 → 화면명세서 생성 → 화면설계서 작성」으로 변경(종전: 서비스 정의서 → IA → 플로우차트 → SB). 화면명세서 단계는 `agent/screen-spec-id` 절차를 호출해 연결. 모든 단계에 산출물 형태 사전 질문(기본 규격 + 샘플 제시, 양식 파일 수용) 추가, 화면설계서 기본 형태 = HTML 파일 + Figma 파일(Figma MCP). 신설 `rules/output-contract.md` · `scripts/init_project.py` · `templates/pipeline/progress.md` · `THIRD-PARTY-NOTICES.md`, 재작성 `rules/project-kickoff.md`. 결정 · 차수 계획은 §14 |
| 2026-08-03 | ★ (0) 프로젝트 착수 모드 신설 — 기존 파이프라인은 "기능 ID 하나를 골라 PRD·SB를 뽑는" 구조라 신규 서비스를 처음부터 정의하는 흐름(서비스명 확인·IA)이 없었다. 사용자 검증 요청으로 공백 확인 후 구현: 서비스명(프로젝트명) 확인 → 디바이스(PC/모바일 웹) 확인 → 작성자명 → 서비스 정의서(경량 PRD, §3 9섹션과 별개) → **IA 생성**(같은 모노레포의 `skills/ia-builder`를 Skill 도구로 호출, 서비스명·개요·디바이스를 넘겨 ia-builder 자체 인터뷰 중복 질문 방지) → IA 화면을 플로우 단위로 묶어 플로우차트 생성(+필요 시 §3 PRD) → SB 추출(§4 재사용, 화면 분리는 IA 결과 사용). `rules/project-kickoff.md` 신설(P-1), `SKILL.md` §1·§9·frontmatter 갱신. `sync-skills.ps1`/`.sh`의 대상 목록에 `feature-spec-sb` 추가해 ia-builder가 이 폴더에서 자동 로드되게 함. 검증: `build_ia.py`로 가상 서비스("문구사랑") IA 실제 생성 → 그 화면 2개를 screens.json으로 옮겨 모바일·PC SB 추출 → 24항목 검증 통과로 IA→SB 연결 지점 확인 |
| 2026-08-03 | ★ 토큰 프리 전환 — 작성 규칙 정본을 리포 `guides/`에 수록(`features-list`·`prd-structure`·`flowchart-rules`·`sb-writing` 4종). `fetch_guide.py`가 «토큰 있으면 서버 최신본, 없거나 실패 시 로컬 정본»으로 자동 폴백(`--offline` 강제 옵션 추가). 원본 가이드 중 시트 CSS·KRDS 컴포넌트·챗봇 카탈로그처럼 이미 리포에 구현된 것은 옮기지 않아 중복 0. 검증: 설정 파일을 제거한 상태에서 4화면 모바일·PC 추출 192개 검사 전 항목 통과(토큰 있을 때와 동일) |
| 2026-08-03 | ★ 범용 우선 재구성 — SKILL.md의 기본 대상을 **PC/모바일 B2C 웹사이트**로 되돌리고(538줄 → 260줄대), 챗봇(구 §4.2·4.3)·어드민(구 §4.4~4.4.2·5.1) 분기를 `references/chatbot-sb.md`·`references/admin-sb.md`로 분리해 §8에서 링크. 내용은 그대로 보존하고 참조 문서는 §4 공통 규칙을 상속. 함께 고친 회귀 3건: ① 구 §4.4.2 편집 때 유실된 «## 5. 통합 모드» 헤딩 복원(통합 모드 본문이 어드민 템플릿 절에 딸려 있었음) ② 범용 PC 캔버스 — `.sb-page{width:max-content}` 아래에서 `width:100%`는 기준 폭이 없어 캔버스가 쭈그러들던 문제를 `generate_sb.py`가 variant별 고정 치수(mobile 390×844 / pc 1440×1440)를 스타일 블록에 주입하도록 변경(`--canvas-width` 오버라이드, 1724px 초과 시 경고) ③ Windows 콘솔(cp949)에서 `✓` 출력에 UnicodeEncodeError로 죽던 문제 — 전 엔트리 스크립트 표준출력 utf-8 고정. 검증: 모바일·어드민 산출물은 주입된 CSS 한 블록 외 바이트 동일(어드민은 `.admin-canvas` 2560px가 후순위 규칙으로 우선) |
| 2026-07-22 | ADM-MAIN(메인 화면 관리) PRD+SB — 라벨 41 전수 통과. ★ 사용자 확정 규칙 3종 반영(SKILL §4.4.2): ① 넘버 배지 오버레이(absolute, .adm-anchor 래퍼, 인라인/`<br>` 금지) ② 팝업=별도 SB 페이지(-00N 증분, 알럿·토스트만 서브 캔버스) ③ 메타 헤더 풀폭(`sb-style-block` .sb-page max-content + .etribe-meta width:0/min-width:100% — fixed 테이블 인트린식 폭주 방지). 산출: ADM-MAIN-001~003 + ADM-CHAT-001/002 분리 재생성 |
| 2026-07-21 | ★ 공통 어드민 템플릿 추가 (SKILL §4.4.2 + `templates/admin-common.html`) — 프레임 2560px·콘텐츠 1440px 중앙·상 48/하 96, Pretendard, 무채색+상태 컬러. 디자인 시스템 단일 출처 = 워크스페이스 `90. 어드민/DesignSystem/admin-common-design-system.html` (사용자 검토 확정: 체크박스=사각·라디오=점·와이드 테이블 compact). 첫 적용: ADM-CHAT PRD 재생성 + SB(`챗봇대화내역공통`, --template common) — 라벨 30 전수 검증 통과 |
| 2026-07-20 | KRDS 기본 어드민 템플릿 추가 (`templates/admin-krds.html`, 레지스트리 `챗봇대화내역KRDS`) — .adm-* 계약 동일, 룩만 KRDS 토큰 |
| 2026-06-29 | 어드민 세부기능정의 워크북 분기 추가 (SKILL §5.1 + `parse_admin_spec.py`) — 워크북 → 체크리스트 → PRD(§3) → SB(§4.4), 라벨·규칙·예외 커버리지 기계 검증(--verify) |
| 2026-06-29 | §5.1 간소화 — 산출물 PRD만(SB 별도 요청), 프로세스 입력·Mermaid 프리뷰·체크리스트 질문 등 검토 절차 생략, 미정의 항목은 «(제안)» 표기로 자동 보완 |
| 2026-06-28 | 어드민 SB 분기 추가 (SKILL §4.4 + `build_admin_sb.py` + `templates/admin-<고객사>.html`) — PC 고정, 템플릿 선택 → 화면 본문 → PC SB. 첫 화면 주문상세(`samples/admin/`) |
| 2026-06-03 | 가이드 §13 «챗봇 컴포넌트 카탈로그»(KRDS 아키타입 12종 + 데이터 주도 렌더 계약) 서버 승격 |
| 2026-06-03 | 챗봇 SB 분기 추가 (SKILL §4.2 + `build_chatbot_sb.py`/`chatbot_to_sb.py`/`chatbot_components.py`) — 인텐트 워크북(xlsx) → SB 자동 생성 |
| 2026-05-16 | PC variant 추가 (`4b-sb-guide-pc.md`, `sb-pc` mode, `generate_sb --variant pc`) — 콘텐츠 동일, 양식만 분리 |
| 2026-05-10 | IP 보호를 위한 서버 분리 (옵션 D 채택) |
| 2026-05-10 | Vercel + GitHub 인프라 셋업 |
| 2026-05-10 | 클라이언트를 thin client로 전환 (가이드 fetch 기반) |
| 2026-05-10 | PRD 모드에 Step 0(프로세스 입력) + Step 2.5(Mermaid 프리뷰) 단계 추가 |
| 2026-05-10 | SKILL.md 슬림화 (12KB → 4.7KB) |
| 2026-05-10 | 팀원 배포 zip(`~/Downloads/feature-spec.zip`) 생성 |
| 2026-05-10 | 인수인계 문서(이 파일) 작성 |
| 2026-05-09 | feature-spec 스킬 v1 (로컬 가이드 기반) 작성 |
| 2026-04 | SB 양식 v2 (ETRIBE 표준) 설계 및 샘플 작성 (`C-01-001_etribe.html`) |
| 2026-04 | SB 가이드(`1-4. SB-WIREFRAME-GUIDE.md`) v2로 재작성 |
| 2026-04 | A-01(회원가입) PRD → SB 7개 생성 (검증) |

---

## 12. 빠른 참조 (Quick Reference)

### 12.1 자주 쓰는 명령 (하네스 폴더 기준 · macOS · Linux는 `python3`)

```bash
python scripts/doctor.py                                   # 실행 환경 · 견본 재생성 점검
python scripts/fetch_guide.py --mode prd --author "시험"    # 작성 규칙 출력 확인
python scripts/build_prd.py "…/B. PRD/원고"                 # 추적형 PRD 빌드 · 연결 점검
python scripts/build_admin_sb.py 배너목록                    # 어드민 SB 견본 생성 (출력 ~/Downloads/SB_어드민)
python scripts/design_track.py skills                      # 디자인 스킬 준비 점검
python scripts/skills_update.py status                     # 외부 연동 스킬 현황
bash ./sync-linked.sh                                      # 사본 갱신 (원본 리포 · Windows PowerShell ./sync-linked.ps1)
```

### 12.2 자주 보는 파일

| 파일 | 용도 |
|------|------|
| `SKILL.md` | 동작 규칙 정본 |
| `rules/routing.md` | 요청 문장 → 단계 해석 |
| `rules/output-contract.md` | 산출물 형태 확인 · ID · 폴더 · 진행 기록 |
| `rules/project-kickoff.md` | 착수 흐름 · A ~ D 절차 |
| `guides/README.md` | 작성 규칙 목록 · 모드별로 읽는 파일 |
| `samples/README.md` | 단계별 견본 색인 |
| `LINKED.md` | 사본 출처 · 기준 커밋 · 외부 연동 스킬 설치 |

### 12.3 외부 링크

- 공유 리포(공개 · 팀 배포용): https://github.com/dnygkim/Share-Agent-Skill-dy
- Static Pretendard: https://github.com/orioncactus/pretendard/releases
- 외부 연동 스킬 출처 = `LINKED.md` · SEO · GEO 스킬 목록 = `rules/seo-geo.md` §5

---

## 13. 다음 담당자에게

1. 이 문서 §1 ~ §4로 구조와 결정 배경 파악
2. `ONBOARDING.md`로 설치 → `python scripts/doctor.py` 실패 0건 확인
3. `GUIDE.md` → `SKILL.md` → `rules/routing.md` 순서로 읽기
4. 첫 시도 = 견본 흐름 재현(「테스트커머스 쇼핑몰 기획 처음부터 진행해줘」) 또는 분기가 적은 기능(`A-04 로그아웃 PRD 만들어줘`)
5. 규칙 변경 전 = §4 · §14의 결정 배경 확인 · 변경 뒤 = §11 한 줄 + `README.md` 릴리즈노트 한 줄
6. 남은 일 = §9 · §14 각 절의 「확인하지 못한 것 · 남긴 것」

---

## 14. 5단계 파이프라인 재편 로드맵 (2026-11-30~)

사용자 지시(2026-11-30): 큰 흐름 = PRD 추출 → Flow 추출 → IA 생성 → 화면명세서 생성 → 화면설계서 작성. 한 차수씩 디벨롭.
「N단계」는 파이프라인 단계, 「N차」는 디벨롭 차수를 가리킨다.

### 14.1 확정된 결정

| 결정 | 내용 |
|---|---|
| 단계 순서 | PRD → Flow → IA → 화면명세서 → 화면설계서 (종전 착수 모드의 IA → 플로우 순서를 뒤집음) |
| 산출물 형태 | 모든 단계에서 형태를 먼저 질문. 양식이 없으면 미리 정의한 기본 규격으로 제작하고, 단계마다 제작 샘플을 둠 |
| 1단계 PRD | 사용자가 지정한 PRD 페이지를 샘플이자 기본 규격으로(2026-11-30) — 추적형 PRD · HTML 한 파일. 문체만 전역 규칙(명사형 종결)을 따름 |
| 2단계 Flow | Mermaid 플로우차트 기본, Figma 연동 후 Figma로 생성(2026-11-30). `flowchart-defense` 스킬로 방어설계 점검을 거침(같은 날 지시) |
| 단계 구성 | 5단계 본선(PRD → Flow → IA → 화면명세서 → 화면설계서 + 검수) + QA 트랙(6 테스트케이스 설계 · 7 테스트 실행). QA 트랙은 본선 뒤 요청 시 시작 |
| 요구사항 | 요구사항 추출 · 정의 단계(요구사항 정의서) 뒤에 PRD 생성. PRD 확정 뒤에는 PRD 원고에서 고치고 정의서는 확정 시점 판으로 둠 |
| 테스트 결과 | qa-master가 만든 TC 엑셀에 기입(복제본의 실행 컬럼 · 회차마다 새 파일). 결과용 양식을 따로 두지 않음 |
| 단계 단독 작업 | 어느 단계든 따로 요청받으면 그 단계만 수행(`rules/stage-single.md`) |
| 검증 방식 | 전체 구성을 끝낸 뒤 단계별로 순차 검증(§14.5). 구성 중에는 실행 검증을 위해 멈추지 않음 |
| 단계 연동 스킬 | `requirements-generator` = 1단계 · `flowchart-defense` = 2단계 · `ia-builder` = 3단계 · `screen-spec-id` = 4단계 · `qa-master` = 검수 · 6단계 · `test-runner` = 7단계. 모두 사본으로 포함하고 정본은 원본 리포(`LINKED.md`) |
| 화면설계서 | Figma MCP 연동으로 즉시 생성 + HTML 파일 추출 (기본 형태 = 둘 다) |
| 화면설계서 양식 | 2026-12-01 Figma 「[기획][ETRIBE] 화면설계 가이드」의 FRD 시트를 기본 양식으로. 종전 2560 시트는 선택지 |
| 화면설계서 번호 | 2026-12-01 두 단계 — `1` `2` `3`과 하위 번호 `4-1` `4-2`(부모 번호-순번). 팝업 · 상태 조각도 하위 번호 |
| 화면 플로우 | 2026-12-01 화면설계서 시트 사이 연결선 + 플로우맵 = **선택 사항**. 5단계에서 적용 여부를 묻고 확인 때만 생성. 2단계 플로우차트와 이름 · 단계 · 산출물을 구분. 선 = 그레이톤 · 굵기 6 |
| 플로우차트 모양 | 2026-12-01 Figma Community 「Flowchart Template」 스타일 기준(도형 · 색 · 선) |
| Figma 위치 | 사용자가 준 Figma 파일 · 페이지에 섹션으로 생성. 주소는 리포에 적지 않음 |
| 화면명세서 | `agent/screen-spec-id`를 호출해 연결 (채번규칙을 두 곳에 두지 않음). 독립 리포에서는 사본을 넣되 정본은 원본 리포 · 사본 직접 수정 금지(`LINKED.md`) |
| 리포 | 2026-11-30 독립 리포(비공개)로 분리 — 당시 이름 `PJT-Planning-Kickoff-Agent`, 2026-12-01 `PJT-Kickoff`, 2026-12-03 `PJT-SI-Lifecycle`로 이름 변경. 구판은 원본 리포 `agent/old/feature-spec-sb` |
| 질문 방식 | 기존 승인 지점 유지 + 질문마다 기본안 제시 (차용 리포의 「묻지 않고 진행」은 채택하지 않음) |
| 차용 범위 | product_design_dongh(MIT)에서 방법 · 표 구성 · 검사 기준만. 엔진 · 시안 비교 · 디자인 캔버스 · 디자인 토큰 · 4개 언어 · 지도 명세 · WBS 문서 · 번호 마커 자동 배치는 제외. 내역은 `THIRD-PARTY-NOTICES.md` |
| 디자인 트랙 | 2026-12-03 본선 옆에 A 디자인 방향 · B 시안 제작 · C 시안 검사. QA 트랙처럼 요청받을 때 시작하고 번호를 밀지 않음. 주 제작 스킬은 하나(impeccable), 나머지는 자료 조사 · 검사 자리. 스킬 5종은 사본 없이 외부 연동(§14.8). 2026-12-06 설득 화면 제작에 taste-skill을 더해 6종 — 한 화면의 제작 스킬은 하나(설득 화면 taste-skill · 작업 · 읽기 화면 impeccable · §14.12) |

### 14.2 차수별 계획

| 차수 | 범위 | 상태 |
|---|---|---|
| 1차 | 뼈대 — 단계 순서 재배열, 산출물 계약(형태 질문 · 기본 규격 · 샘플 색인 · ID · 폴더 · 파일명 · 진행 기록) | 완료 2026-11-30 |
| 2차 | PRD 추출 — 추적형 PRD(사용자 지정 페이지 규격): 표시 계층 이식 · 원고 양식 · `build_prd.py` · 작성 규칙 · 가상 서비스 견본 `samples/pipeline/01_prd/`. 2단계 Flow 기본 매체 변경은 계약 문서까지 | 완료 2026-11-30 |
| 3차 | Flow 추출 — Mermaid → Figma(`generate_diagram`) 실행 검증과 변환 규칙 확정, 방어설계 점검 표 양식과 `[추가]` · `[추정]` 표기를 `flowchart-rules`의 색 규칙과 함께 쓰는 견본, 고객 제공 플로우차트 처리 실행 검증, 화면 연결 표(출발 · 트리거 · 도착 · 넘기는 값 · 돌아올 때), 동작 결과 4종, 샘플 `samples/pipeline/02_flow/`(Mermaid 문서 + Figma 파일) | 문서 양식(`templates/flow/`) · 견본 문서 완료 2026-11-30(Mermaid 문법 검증) · Figma 실행 검증 대기 |
| 4차 | IA 인계 — 4단계 연결형 헤더를 실제 파일로 검증(`build_ia.py` → `parse_ia.py`), IA 엑셀 → PRD 원고 `06_IA.md` 변환, 샘플 `samples/pipeline/03_ia/` | 입력 양식 · 견본 입력 · `ia_to_prd.py` 완료 2026-11-30 · 실제 엑셀 생성 · 파서 검증 대기 |
| 5차 | 화면명세서 연결 — 파이프라인 경로로 실행 검증, 팝업 · 탭 행을 앞 단계에서 확정, 채번된 화면 ID를 PRD 원고에 반영하는 절차, 샘플 `samples/pipeline/04_screen-spec/` | 화면 ID → PRD 반영(`ia_to_prd.py --ids`) · 설정 견본 · 화면 목록 견본 완료 2026-11-30 · 실제 채번 · 엑셀 생성 검증 대기 |
| 6차 | 화면설계서 보강 — Figma MCP 생성 규칙 확정(screens.json → Figma 프레임), Description ↔ PRD 화면 상세 원고 변환, Description 고정 순서 · 하위 상태 견본 · 판정표 · 상태값 사전, 샘플 HTML + Figma | Description → PRD 화면 상세(`sb_to_prd.py`) 완료 2026-11-30 · Figma 생성 규칙은 실행 검증 때 확정 · Description 고정 순서 등 4개 항목은 보류(§14.6) |
| 7차 | 검수 — 새 검사 도구를 만들지 않고 `qa-master` QA 검토(모드 2)로 대체. 연결 점검은 `build_prd.py --check`, 흐름 예외는 2단계 방어설계가 맡음 | 구성 완료 2026-11-30 · 실행 검증 대기 |
| QA 트랙 | 6단계 테스트케이스 설계(`qa-master` 모드 1) · 7단계 테스트 실행(`test-runner`) 연결 — `rules/qa-track.md` | 구성 완료 2026-11-30 · 실행 검증 대기 |
| 단독 작업 | 단계 단독 작업 규칙 — `rules/stage-single.md` | 구성 완료 2026-11-30 |
| 양식 반영 | 사용자 지정 양식 — 화면설계서 FRD 시트 · 플로우차트 템플릿 스타일 · Figma 전송 조립 · 하위 번호 · 화면 플로우(선택 사항) | 완료 2026-12-01 |

### 14.3 1차에서 확인한 것 · 남긴 것

- `generate_sb.py`는 screens.json의 `id`를 그대로 파일명으로 쓴다. 4단계 화면ID(`FO-SB-PW-BR-00012`)를 넣어도 스크립트 수정이 필요 없다.
- `screen-spec-id`의 `parse_ia.py`는 헤더 셀 `No.`와 `Depth N` · `화면타입` 열을 찾는다. `ia-builder` 기본형(첫 열 `Code`)과 플랫폼형(첫 열 `No`, 유형 열 `Page/UI Type`)은 그대로는 읽히지 않는다 → 3단계 기본 규격을 「4단계 연결형 헤더」로 정했다. 당시에는 작업 PC에 `openpyxl`이 없어 실제 파일로 검증하지 못했고, 같은 날 단계별 검증에서 확인했다(§14.7) — 4차에서 검증.
- Figma MCP에서 편집 가능한 레이어를 만드는 도구는 `use_figma`(Plugin API)다. `send_code_to_figma`는 코드 레이어 임포트라 네이티브 도형이 생기지 않는다. `use_figma` 환경은 Pretendard를 불러오지 못해 Noto Sans KR로 대체한다. `SKILL.md` §4.6은 목표 구성과 확인 항목까지만 적은 잠정 절차이고, 변환 규칙은 6차에서 확정한다.
- 샘플 세트는 가상 서비스 하나(안: 테스트커머스)로 5단계를 잇는 `samples/pipeline/`에 차수마다 추가한다.
- `SKILL.md` §1 · §8과 `CLAUDE.md` 폴더 표가 가리키는 `rules/chatbot-sb.md`는 2026-08-03에 삭제된 파일이다(이번 재편 범위 밖 · 손대지 않음).

### 14.4 2차에서 확인한 것 · 남긴 것

- 원본 페이지는 표지 · 장 탭 · 본문 · 장 목차로 된 단일 HTML이고, 연결(추적)은 **화면에서 계산**한다 — `id`와 `data-t`가 붙은 요소가 노드가 되고, 본문 글자 속 ID 표기를 정규식으로 찾아 연결을 건다. 그래서 빌드는 원고를 그 표식이 붙은 HTML로 바꾸기만 하면 되고, 목록 · 점검 · 영향 범위 판은 표시 계층이 그대로 만든다.
- 표시 계층에서 고친 것은 프로젝트에 묶인 값뿐이다(ID 정규식 · 고객 호칭 · 장 id 판정 · 내부안 라벨 · 화면 문구). 내역은 `templates/prd-trace/README.md`. 원본 페이지가 바뀌면 같은 치환을 다시 해야 한다.
- 빌드 검증: 가상 서비스 견본을 헤드리스 Chrome으로 열어 스크립트 오류 0 · 노드 163 · 연결 215(근거 · 언급 · 데이터 · 추정 · 확정 · 같은 항목) · 모음 목록 · 목록 장 · 점검 장 · 영향 범위 판을 확인했다. 양식 그대로(1단계분) · IA와 화면 상세를 더한 상태 · 오류 상황(없는 ID · 중복 · 화면 ID 형식 · 원본 요구 ID)도 실행해 봤다.
- 화면 ID 정규식은 `screen-spec-id` 기본 채번(`FO-SB-PW-BR-00012` · 접미사)과 채널 글자 + 5자리 두 가지를 기본으로 둔다. 다른 형식은 `prd.config.json`의 `screen_id_patterns`.
- **문체는 원본을 따르지 않았다** — 원본은 「~다」체, 이 하네스는 전역 문체 규칙(명사형 종결)을 따른다. 화면 문구도 명사형으로 바꿨다.
- **아직 없는 것**: IA 엑셀 → `06_IA.md`(4차), 화면설계서 Description → 화면 상세 원고(6차). 그때까지 양식에 직접 옮긴다(→ 같은 날 `ia_to_prd.py` · `sb_to_prd.py`로 해소 · §14.6). 2단계의 Figma 생성 절차는 도구 설명만 보고 적은 잠정안이다(3차에서 실행).
- 원본 페이지에 `[버튼](설명)`이 링크로 잘못 바뀐 곳이 있었다(md 링크 문법과 겹침). 빌드는 주소 형태가 아닌 괄호를 링크로 만들지 않는다.
- 원본 페이지는 고객 프로젝트 문서다. 열람은 사용자 드라이브의 접속 정보로 했고, 내용 · 사본 · 접속 정보는 리포에 두지 않았다.

### 14.5 단계별 순차 검증 계획

사용자 결정(2026-11-30): 전체 구성을 끝낸 뒤 단계별로 순차 검증한다. 아래 순서로 실제 실행해 보고, 실행하면서 고친 규칙과 만든 산출물을 `samples/pipeline/`에 견본으로 남긴다.

| 순서 | 단계 | 검증할 것 | 필요한 것 | 상태 |
|---|---|---|---|---|
| 1 | 1-A 요구사항 추출 · 정의 | 가상 자료로 요구사항 도출 → ID 채움 → 요구사항 정의서 엑셀 생성 · AI추정 강조 | `openpyxl` | 스크립트 연결 확인 2026-11-30(§14.7) · 스킬의 대화 절차(자료 → 도출 → 확정)는 사용자와 함께 확인 |
| 2 | 1-B PRD 생성 | 확정 요구사항 → 요구사항 장 → 나머지 원고 → 점검 → 빌드 | — | 견본 빌드 · 헤드리스 확인 완료 |
| 3 | 2 Flow 추출 | 플로우차트 문서 견본 · 방어설계 점검 표 · Figma `generate_diagram` 실제 생성 | Figma MCP | 완료 2026-12-01(§14.7) — 디자인 파일은 전송 · 조립, FigJam 파일이면 `generate_diagram` |
| 4 | 3 IA 생성 | 4단계 연결형 헤더로 IA 생성 → `parse_ia.py`가 읽는지 · IA → PRD `06_IA.md` | `openpyxl` | 스크립트 연결 확인 2026-11-30(§14.7) · 스킬의 대화 절차(트리 미리보기 → 골격 → 디벨롭)는 사용자와 함께 확인 |
| 5 | 4 화면명세서 생성 | 채번 · 화면명세서 생성 → 화면 ID를 PRD 원고에 반영 | `openpyxl` | 스크립트 연결 확인 2026-11-30(§14.7) · 승인 절차(채번규칙 · 공통영역 · 코드표)는 사용자와 함께 확인 |
| 6 | 5 화면설계서 작성 | 화면설계서 HTML · Figma 생성(`use_figma`) · PRD 화면 상세 반영 | Figma MCP | 완료 2026-12-01(§14.7) — FRD 시트 9장 HTML · Figma 섹션 2개(화면 플로우 적용판) · `sb_to_prd.py` 시험 |
| 7 | 검수 | `qa-master` 모드 2로 견본 PRD · 화면설계서 검토 → 리포트 | — | 리포트 수록 2026-12-03(§14.7) — 지적 39건(상 6 · 중 22 · 하 11) · 형태 HTML 문서형 · 「상」 6건 되돌리기 → 재검토 완료 2026-12-03(리포트 v0.2 · 남은 상 0건) · 중 · 하 반영 범위는 사용자 확인 대기 |
| 8 | 6 테스트케이스 설계 | TC 엑셀 생성 · 출처 표기(PRD 행 ID) · 대분류 코드 | `openpyxl` | 완료 2026-12-03(§14.7) — TC 250건 · 시나리오 26 · 실행기 `scripts/tc_from_json.py` · 견본 `G2_testcase/` |
| 9 | 7 테스트 실행 | `load_tc` → 실행 → `write_results`(6단계 엑셀 복제본에 기입) → 리포트 · 경로 인자(`--ws` · `--out`) | Node.js · `npm install` · 접속 가능한 테스트 대상 | 절차 실증 2026-12-03(§14.7) — PC 1회차 · 퍼블리싱 견본 메인 1장 대상 · Pass 2 · Fail 0 · Block 7 · 실행 제외 241 · 견본 `G3_testrun/` · 퍼블리싱 견본을 다시 만든 뒤 재실행 |
| 10 | 단계 단독 작업 | 단계별 단독 요청 1건씩 — 준비 최소화 · 저장 위치 | 위와 같음 | 모의 실행 2026-12-03(§14.7 · 순서 18과 함께 요청 문장 71개) · 실제 실행은 단계별 견본으로 갈음 |
| 11 | 디자인 A 디자인 방향 | 자료 조사 → 제품 사실 → 방향 후보와 선택 → 디자인 시안 프롬프트 · 사용자가 방향을 고르는 화면 | 디자인 스킬(ui-ux-pro-max · impeccable) | 견본 수록(2026-12-03 · 무인 실행 1회 · §14.8) · 2026-12-03 사용자가 메인 시안 반려 → 레퍼런스 실측부터 다시 진행 · 새 방향은 사용자 확정 전 |
| 12 | 디자인 B 시안 제작 | 화면 계약 → 대표 화면 → 추적 점검 → 내보내기(시안 보드) · 나머지 화면 넓히기 · Figma 옮기기 | impeccable · Chrome · (Figma MCP) | 견본 수록(2026-12-03 · 대표 화면 1장 · 마감 검토 · 기준 문서 · 내보내기 · §14.8) · 2026-12-03 반려 → 메인 재제작(시안용 대체 사진 11장) · 전체 화면 · Figma는 방향 확정 뒤 |
| 13 | 디자인 C 시안 검사 | 다섯 렌즈 → 리포트 → 반영 → 재검사 | hallmark · impeccable · web-design-guidelines · Node.js | 견본 수록(2026-12-03 · 다섯 렌즈 · 반영 1회 · 재확인 1회 · §14.8) · 2026-12-03 재제작본은 첫눈 판정 · 추적만(상 0 · 중 5 · 하 3 → 화면 깨짐 측정 추가 뒤 중 6) · 나머지 렌즈 4종은 방향 확정 뒤 |

- **2026-12-03 단계 이름 대응**(위 표는 당시 표기 그대로): 1-A = A · 1-B = B · 2 = C · 3 = D-1 · 4 = D-2 · 5 = D-3 · 검수 = G-1 · 6 = G-2 · 7 = G-3 · 디자인 A = E-1 · 디자인 B · C = E-2(시안 제작 + 시안 검사). 새로 생긴 단계의 검증은 §14.9의 순서 14 ~ 18
- 실행하지 않은 것(2026-11-30 기준): Figma 생성 두 곳 · 검수 · 6단계 테스트케이스 엑셀 · 7단계 테스트 실행. 엑셀 단계 가운데 요구사항 정의서 · IA · 화면명세서는 확인했다(§14.7).
- 2026-12-01 기준 남은 것: 검수 · 6단계 테스트케이스 엑셀 · 7단계 테스트 실행 · 단계 단독 작업(순서 7~10).
- 단계 사이 연결 스크립트: 요구사항 → PRD(`req_to_prd.py`) · IA · 채번 결과 → PRD(`ia_to_prd.py`) · 화면설계서 → PRD(`sb_to_prd.py`). 가상 자료로 시험했고(§14.6), 실제 단계 산출물로는 위 순서 2 · 4 · 5 · 6에서 확인한다.
- 만들지 않는 것: PRD 확정 뒤 요구사항 변경분을 정의서로 되돌리는 변환 — 정의서는 확정 시점 판으로 둔다는 결정(§14.1)에 따라 두지 않는다. 정의서를 다시 내야 하면 PRD 요구사항 장을 기준으로 JSON을 고쳐 다시 만든다.

### 14.6 4~6차에서 확인한 것 · 남긴 것

- **한 원천에서 두 산출물** — 요구사항(JSON → 정의서 엑셀 + PRD 요구사항 장)과 같은 방식으로 IA도 잇는다. ia-builder 입력 JSON(또는 IA 엑셀을 읽은 `parsed.json`)에서 IA 엑셀과 PRD `06_IA.md`가 함께 나온다. `06_IA.md`는 스크립트가 전부 다시 쓰므로 직접 고치지 않는다.
- **채번 결과는 `generate_spec.py --preview` 출력으로 받는다** — 화면명세서 엑셀을 다시 읽지 않는다. IA 번호(`No.`)로 행을 잇고 이름이 다르면 경고한다. 셸 리디렉션이 붙인 BOM · UTF-16도 읽는다.
- **화면 목록(`screen-list.json`)이 4 → 5단계의 인계물이다** — 화면 ID · 화면명 · 화면 유형 · 채널 · 경로 · 소속 Page · 채널별 ID. 5단계 screens.json의 `id`와 `sb_to_prd.py`가 이것을 읽는다.
- **화면설계서 → PRD는 초안까지만 자동이다.** Description에 없는 것(근거 요구사항 · 사용자·권한 · 생성·변경 데이터 · 정책 ID · 미결 블록)은 사람이 채운다. 채운 내용을 지키려고 이미 있는 화면은 건드리지 않게 했다(`--replace`로 지정한 화면만 다시 씀).
- **진입 · 이동은 2단계 「화면 연결」 표에서 온다** — 그래서 화면 연결 표의 화면 이름은 IA의 화면명과 같아야 한다(끝의 `(Popup)` 같은 유형 표기는 떼고 맞춘다).
- **서브 캔버스 화면**(Popup · Layer · Bottom Sheet)은 Description 섹션 제목에 화면 ID를 적는 종전 규칙을 그대로 쓰고, PRD로 옮길 때 그 섹션을 따로 화면으로 나눈다.
- **화면설계서 양식은 손대지 않았다.** 6차에 적어 둔 Description 고정 순서 · 하위 상태 견본 · 판정표 · 상태값 사전은 화면설계서 작성 규칙을 바꾸는 일이라 보류했다(사용자 확인 2026-11-30: 화면설계서 추출 양식은 그대로 유지). 필요하면 단계별 검증 뒤에 따로 정한다.
- 2026-12-01 사용자 지시로 화면설계서의 기본 양식을 FRD 시트로 바꿨다(§14.1 · §14.7 순서 6). 위에서 보류한 네 항목은 FRD 시트 기준으로 다시 본다.
- **시험한 것**: `ia_to_prd.py` — 채번 전 · 후, 입력 형식 두 가지, UTF-16 채번 파일, 시트 이름 불일치, 본문 5절 갱신(견본과 동일). `sb_to_prd.py` — 기존 회원가입 견본(4화면), 서브 캔버스가 있는 가상 화면, 다시 실행(변화 없음), `--replace`, 모바일 화면설계서만 있을 때 PRD 화면 ID로 옮겨 적기, 옮긴 원고의 `build_prd.py --check`.
- **시험하지 못한 것**: Figma 생성 두 곳(§14.5의 순서 3 · 6). 실제 `parse_ia.py` · `generate_spec.py` 출력은 같은 날 단계별 검증에서 확인했다(§14.7).

### 14.7 단계별 검증 기록

검증은 §14.5의 순서대로 한다. 스크립트가 서로 물리는지(기계 연결)는 가상 서비스 테스트커머스로 먼저 확인하고, 스킬의 대화 절차와 산출물 품질은 사용자와 함께 본다.

| 순서 | 날짜 | 한 것 | 결과 | 남은 것 |
|---|---|---|---|---|
| 1 · 1-A | 2026-11-30 | 가상 요구사항 11건(`samples/pipeline/01_prd/requirements.json`) → `req_to_prd.py --assign-ids` → `build_requirements_xlsx.py` → `req_to_prd.py -o` | ID 11건 채움(`REQ-COM` 2 · `REQ-FO` 6 · `REQ-BO` 3) · 정의서 엑셀이 넘긴 ID를 그대로 사용 · 헤더 2줄 · 틀 고정 · AI추정 행은 출처 칸 강조 · PRD 요구사항 원고 생성 | 자료에서 요구사항을 도출하는 대화 절차(Step 0~6) · AI추정 비율 경고 상황 |
| 2 · 1-B | 2026-11-30 | 다시 만든 요구사항 원고로 견본 PRD 빌드 → 헤드리스 Chrome 확인 | 스크립트 오류 0 · 노드 163 · 연결 215 · 없는 ID 0 · `SFR-001` 같은 RFP 매핑 표기가 ID로 잘못 잡히지 않음 | 실제 자료로 본문 10절 · 정책 · 데이터 모델을 쓰는 절차 |
| 4 · 3단계 | 2026-11-30 | `ia-input.json`(4단계 연결형 헤더) → `build_ia.py` → `parse_ia.py` | IA 엑셀 생성(표지 · 사용안내 · 개정이력 + Front · Admin) · 파서가 헤더 행 · `Depth1~3` · `화면타입` · 번호를 그대로 읽음(13행) | 트리 미리보기 → 골격 → 컬럼별 디벨롭 대화 절차 · 플랫폼형 / 내 양식일 때의 4단계용 사본 |
| 5 · 4단계 | 2026-11-30 | `generate_spec.py --preview` → 화면명세서 엑셀 → `ia_to_prd.py --ids` | 화면 ID 10개 채번(Menu 3행은 `-`) · 팝업은 소속 Page 번호 + `P1` · 화면명세서 엑셀 생성 · PRD `06_IA.md` · 본문 5절 · 화면 목록이 견본과 동일 | 채번규칙 · 공통영역 · 코드표 승인 절차 · `PW` + `MW` 두 채널 · 출력 양식 타입 1 |
| 3 · 2단계 | 2026-12-01 | 견본 플로우차트 문서 → `flow_to_figma.py` → 전송 파일 업로드 → `figma_build.js` 조립(사용자가 지정한 Figma 디자인 파일 · 페이지) | 플로우 2개가 편집 가능한 도형 · 글자 · 연결선으로 생성 · 사용자 지시로 모양을 플로우차트 템플릿 기준으로 변경(`guides/flowchart-rules.md` §3) · 디자인 파일에서는 FigJam 커넥터를 만들 수 없어 벡터 연결선 사용 | FigJam 파일을 받았을 때의 `generate_diagram` 경로 · 고객 제공 플로우차트 검토 절차 |
| 6 · 5단계 | 2026-12-01 | FRD 시트 입력(FO 7장 · BO 2장) → `build_frd.py`(HTML) → `frd_to_figma.py` → 업로드 · 조립 → `sb_to_prd.py`(PRD 화면 상세 초안) | 사용자 지시로 양식을 FRD 시트로 변경 · 시트 9장이 HTML과 Figma에 같은 구성으로 생성(레이어 수 = 전송 파일 수치) · 같은 날 지시로 하위 번호를 부모 번호-순번(4-1)으로 변경 · 화면 플로우(시트 사이 연결 12개 · 그레이톤 · 굵기 6)를 선택 사항으로 추가하고 견본은 적용판으로 수록 | 모바일(MO Canvas) 시트 실물 · 실제 프로젝트 자료로 쓰는 절차 · 가이드 파일의 표지 · 개정이력 · 간지 |
| 7 · 검수(G-1) | 2026-12-03 | 형태 확인(HTML 문서형 · 기본 스타일) → 앞 단계 점검(`build_prd.py --check` · `build_frd.py --check`) → 견본 PRD 원고 8종 · 플로우차트 · 화면설계서 9장(항목정의 74행)을 3중 렌즈로 검토 → 원고 md → `build_doc.py` → 헤드리스 Chrome 확인 | 지적 39건(상 6 · 중 22 · 하 11) · 확인 필요 15건 · 방어설계 보강 노드 9개 가운데 반영 6 · 일부 1 · 미반영 2 · 「상」 = 결제 취소 실패 처리 · 승인 뒤 재고 차감 실패 · 배송완료 전이 · 관리자 주문 상세 · 상품 등록 항목 · 성공 기준과 갱신 주기 충돌 · E 시안 검사가 되돌린 항목 4건과 겹침 · 전용 도구가 없던 HTML 형태를 `scripts/build_doc.py`로 추가(플로우차트 견본으로 Mermaid 표시 확인) | 「상」 6건 되돌리기(PRD · 플로우차트 · IA · 화면설계서 수정 → 그 항목 재검토) · 중 · 하 반영 범위 확인 · 워드 변환 선택지 |
| 7 · 검수 재검토 | 2026-12-03 | 사용자 선택 「상 6건만 견본에 반영 → 그 항목 재검토」 → IA 입력에 관리자 주문 상세(Popup) 추가 → `build_ia.py` · `parse_ia.py` · `generate_spec.py`(채번) → `ia_to_prd.py` → PRD 원고 7종 · 플로우차트 표 · 화면설계서 입력(JSON 2 · 와이어 4) 수정 → `build_prd.py` · `build_frd.py` 점검과 재생성 → 바뀐 시트 화면 확인 → 리포트 v0.2(「재검토」 장) | 상 6건 해소 · 재검토에서 상 1건(옵션값별 재고와 재고 정책 불일치) 발견 → 같은 차수에 반영 · 중 1건(QA-09) 함께 해소 · 화면 10 → 11개(`BO-SB-PW-OR-00001P1`) · 항목정의 74 → 84행 · 미결 · 내부 정의 · 가정 · 개발 확인 7건 등록 · 남은 지적 중 22 · 하 12 · 견본 파일은 v0.2로 교체(PRD · 플로우차트 · IA · 화면명세서 · 리포트) | 중 · 하 반영 범위 확인 · 화면설계서 Figma 갱신 · E 디자인 · F 퍼블리싱 견본의 바뀐 화면 반영 |
| 8 · G-2 | 2026-12-03 | 견본 PRD · 화면설계서 · 플로우차트 → `tc-input.json` → `tc_from_json.py`(생성 + 다시 읽기 대조) → `load_tc.mjs`로 불러오기 확인 | 시나리오 26 · TC 250(정상 127 · 부정 123) · 추적 누락 0(요구사항 11/11 · 화면 11/11 · 화면설계서 항목 84/84 · 플로우 노드 41/41) · [확인 필요] 47건 · 기대결과 병기 59건(실행 보류 대상) | 엑셀 프로그램 화면 확인 · macOS 실행 |
| 9 · G-3 | 2026-12-03 | 퍼블리싱 견본(메인 1장)을 로컬 서버로 띄움 → `load_tc`(시나리오 26 · TC 250) → `init_run` → 실행 계획(대상 9 · 제외 241) → Playwright 플랜 9개(설치된 Chrome · 창 없이 · 외부 주소 차단) → 화면 캡처 18장을 보고 판정 → `write_results` · `build_report` → 리포트 화면 확인(폭 1440 · 390) | Pass 2 · Fail 0 · Block 7(도착 화면 미제작 4 · 기대결과 미정 3) · 실행 제외 241(대상 화면 미제작 232 · 서버 응답 필요 9) · 결과 엑셀에서 바뀐 칸 = 9행 × 6열과 개요 8행 · 규칙 문서의 명령 꼴 그대로 전 단계 종료 코드 0 · 규칙에 답이 없던 3곳(로컬 서버 · `[확인 필요]` 처리 · 제외 사유 자리) 보완 · 견본 `samples/pipeline/G3_testrun/`(51개 파일) | Playwright 내장 브라우저 경로(내려받지 않고 사본 `pw_run.mjs`에 설치된 Chrome 지정 3줄을 더한 작업용 사본으로 실행 — 리포의 사본은 그대로) · 창을 띄우는 실행 · claude-in-chrome 엔진 · 모바일 회차 · 재실행 회차 · 실제 Fail이 있는 회차 · 엑셀 프로그램 화면 확인 · macOS 실행 · test-runner 정본 결함 23건(아래 표 · 원본 리포) |
| 10 · 18 요청 해석 | 2026-12-03 | 요청 문장 71개(`rules/routing.md` §2 표 20행 × 2 + 갈리는 요청 31)를 규칙 문서만 따라 모의 실행 | 통과 32 · 빈 곳 23 · 모순 16 → 빈 곳 · 모순 37건(상 2 · 중 15 · 하 20)과 끊긴 참조 16건 문서 반영 | 챗봇 분기 복원 / 폐지 결정(M-01 · G-01) · 스킬의 실제 실행 |
| 11 ~ 13 디자인 | 2026-12-03 | 사용자가 메인 시안(「견본 판」)을 반려 → 규칙 수정(품질 하한 · 첫눈 판정 · 시안용 대체 사진 · 레퍼런스 문의) → 레퍼런스 3곳 캡처 · 실측 → 메인 재제작 → 첫눈 판정 · 추적 | 새 방향 「사진이 먼저 보이는 모노톤 편집숍」(사용자 확정 전) · 추적 7/7 · 지적 상 0 · 중 5 · 하 3(같은 날 화면 깨짐 측정으로 중 1건 추가) · 반려본은 `E_design/work/rejected-20261203/` | 방향 확정 · 판정 렌즈 4종 · E-3 전체 화면 · F 견본 재제작 |
| 19 · H-4 · H-5 | 2026-12-03 | `wbs.data.json` · `ledger.data.json` → `pm_ledger.py wbs / ledger --xlsx --html` → 엑셀 수식과 HTML 수치 대조 → 13개 폭 화면 확인 → 입력 양식(`wbs.json` · `ledger.json`)을 채운 사본으로 `check` 시험 | 작업 50행 · 이슈 9건 · 인력 10명 · 구글 시트 호환 처리(조건부 서식 3건 · 열 범위 4곳 · 끊긴 이름 2건) · 수치 불일치 0칸 · 가로 넘침 0건 · 같은 날 후속 정리(값 이름 · 상위 상태 수식 · 공휴일 고정 · 개정 이력 시트) 뒤 다시 대조해 불일치 0칸(WBS 541칸 · 통합관리대장 684칸) · 양식의 `_안내` 키는 도구가 읽지 않고 통과 | 구글 스프레드시트로 올리기 · 실제 엑셀 · 구글 시트 계산값 대조 · macOS 실행 |

- **고친 것**: `req_to_prd.py`가 상세설명의 라벨 줄(`# ` · `! ` · `> `)을 항목(`- `)으로 바꿔 버리던 것 — 그대로 두게 했다. 확정 전 JSON에서 다시 만들어도 라벨이 지워지지 않는다.
- **환경**: 작업 PC에 `openpyxl` 3.1.5를 사용자 영역에 설치했다(2026-11-30). 다른 PC에서는 `README.md` 「준비」 표대로 설치한다.
- **2026-12-03 순서 7에서 고친 것 · 더한 것**: G-1 규칙에 「들어가기 전 점검」과 리포트 추가 장(검토 범위 · 방어설계 보강 분기 반영 · 되돌릴 곳) · `scripts/build_doc.py`(md 원고 → 문서형 HTML) · 견본 `samples/pipeline/G1_review/`. 견본 PRD 화면 상세는 화면설계서 반영 전 상태라 그 차이를 지적 1건(QA-07)으로 기록
- **2026-12-03 순서 7 재검토에서 고친 것 · 더한 것**: G-1 규칙에 「재검토」 절차(리포트 버전 올림 · 「재검토」 장 · 재검토 지적 번호 `R-01` · 고치는 순서 = IA → 화면코드 → PRD → 플로우차트 → 화면설계서) · `build_doc.py`가 「개정 이력」 표의 행을 HTML 수정 이력 주석으로 옮기도록 수정. 화면설계서 번호는 요소가 늘면 뒤 번호가 밀리는 구조(주문 관리 3-1 → 3-2 · 상품 등록 3-3 ~ 3-5 → 3-5 ~ 3-8)라 Figma와 뒤 단계 시안의 번호도 갱신 대상
- **2026-12-03 순서 9에서 고친 것 · 더한 것**: G-3 규칙(`rules/qa-track.md` §3 · §5)에 로컬 서버로 띄우는 법(`serve.py --port 0`) · 실행에서 빼는 케이스의 사유 분류와 적는 자리(`scope.json`) · 도착 화면 미제작 = Block · `[확인 필요]` 케이스 = 수행 뒤 판정 보류 · 상태 모음 파일은 판정 근거 제외 · Playwright 경로의 명령 줄 · 화면 캡처와 플랜 이름 · 브라우저 준비 · test-runner 문서의 내부망 URL · `sync-skills` 대응. `scripts/serve.py`에 빈 포트 자동 선택(`--port 0`). 퍼블리싱 규칙에 파비콘 지정(없으면 화면마다 404 콘솔 오류가 실행 기록에 섞인다). 견본 `samples/pipeline/G3_testrun/`. 퍼블리싱 견본을 다시 만들 때 함께 볼 것: 파비콘 미지정 · 메인 비주얼과 상품 카드 링크에 상품 식별값 없음 · 폭 761 부근 메인 비주얼 아래 여백. G-2 견본 개요의 「실행 보류 대상」 표기는 다음에 다시 만들 때 「판정 보류 대상」으로 맞춘다.
- **원본 리포에서 고칠 것 — test-runner 정본(순서 9에서 확인 · 사본은 고치지 않았다 · 줄 번호는 2026-12-03 사본 기준 · 반영 여부는 사용자 확인 대기)**

  | ID | 위치(`test-runner/` 아래) | 문제 | 제안 | 심각도 |
  |---|---|---|---|---|
  | G3-01 | `scripts/pw_run.mjs:71-73` | 설치된 Chrome 지정(`channel`) 미지원 · 내장 브라우저가 없으면 안내 없는 예외 종료 · 실패마다 빈 임시 폴더 2개 잔존 | 플랜의 `channel` · `launch_args` 수용 + 실행 실패 때 설치 안내 | 상 |
  | G3-02 | `scripts/pw_run.mjs:20-28` · `agents/device-checker.md:10` | `--check`가 브라우저 버전 미출력 · 전부 미설치여도 종료 코드 0 | 실행 가능 여부와 버전 출력 · 쓸 브라우저 0개면 종료 코드 1 | 중 |
  | G3-03 | `scripts/pw_run.mjs:92 · 106 · 119-120` | 창 크기 변경 · 요청 차단 · 값 읽기 · 뒤로 가기 · 전체 화면 캡처 · 응답 상태 수집 액션 부재 · `expect_visible` 즉시 판정 | 액션 추가 · goto 응답 상태 기록 | 중 |
  | G3-04 | `references/run-schema.md:90` ↔ `scripts/pw_run.mjs:134 · 149` | 문서 「마지막 스텝에 screenshot이 없으면 자동 저장」과 코드 불일치(중간 캡처만 한 TC는 `{TC ID}.png` 누락) · 실패 TC가 있어도 종료 코드 0 | 판정 기준 = `{tc_id}` 이름 저장 여부 · 종료 코드 의미 문서화 | 중 |
  | G3-05 | `scripts/init_run.mjs:24-27` | 회차 번호 = 폴더 수 + 1 — 앞 회차 폴더 삭제 시 같은 회차 번호 재발급 + 기존 `run.json` 초기화 | 번호 = 기존 최댓값 + 1 · `run.json` 존재 시 중단 | 중 |
  | G3-06 | `scripts/write_results.mjs:45-48` ↔ `scripts/README.md:78` · `agents/reporter.md:11` | 「원본 서식 · 드롭다운 유지」와 불일치(드롭다운 범위 중복 · 폭 9인 열의 폭 항목 누락 · 필터 범위 이름 2 → 1 · 빈 문자열 기입) — 셀 값 · 서식 · 틀 고정은 유지 | 빈 값 기입 생략 · 저장 전 유효성 범위 정리 · 기입 뒤 원본 대조 | 중 |
  | G3-07 | `scripts/write_results.mjs:61-70` | 실행 제외 사유 엑셀 미기입(제외 행은 「미실행」으로만 표시) | 제외 행 비고에 「실행 제외: {사유}」 + 개요 시트에 사유별 건수 | 중 |
  | G3-08 | `scripts/load_tc.mjs:91` · `scripts/build_report.mjs:274-275` | 절대 경로 인자면 `tc.json`의 `source`와 HTML 출처 표에 사용자 폴더 경로 수록 · Windows에서 `run.json` 경로 역슬래시 | 산출물 폴더 기준 상대 경로 + `/` 정규화 | 중 |
  | G3-09 | `scripts/build_report.mjs:212 · 100 · 38` | 제외 목록을 1절 표 한 칸에 나열(241건 6,112자 · 폭 390에서 1절 높이 10,344px) · 사유별 건수 부재 · 6절 미실행 행에 사유 미표시 | 1절은 사유별 건수 · 목록은 접이식 표 · 6절에 사유 표시 | 중 |
  | G3-10 | `references/result-rules.md:33` · `scripts/add_result.mjs:17` | 보류 코드 8종에 「대상 화면 미제작(404)」 부재(`ACCESS` = 권한 · IP · 점검) | `ACCESS` 정의 확대 또는 `NOTREADY` 신설 | 중 |
  | G3-11 | `CLAUDE.md:20 · 51 · 55` · `scripts/README.md:29-35 · 43-46 · 50-70 · 82` · `agents/tc-loader.md:24` · `agents/device-checker.md:7` · `agents/runner.md:10` · `ORCHESTRATOR.md:38` · `scripts/pw_run.mjs:41-50` | macOS에서 문서 그대로 실행 불가(node 경로 고정 · PowerShell 전용 예시 · 「이 PC는 Python 미설치」 · 모니터 조회와 창 캡처가 Windows 전용) | bash 블록 병기 · PC 전용 메모 분리 · macOS 대체 수단 병기 · 창 없는 실행은 창 배치 규칙 제외 명시 | 중 |
  | G3-12 | `scripts/build_report.mjs:19-20` | 스타일 대체 경로가 이 리포 배치에서는 리포 밖 · 전역 스타일이 없는 PC는 `--css` 없이 종료 코드 1 | 오류 문구에 `--css` 안내 | 하 |
  | G3-13 | `scripts/build_report.mjs:45` | 5절 대상이 `MANUAL · NATIVE · UNSURE · EXPECT`뿐(`ACCESS` 미표시) | 「수동 확인」과 「조건 준비 뒤 재실행」 두 목록 | 하 |
  | G3-14 | `scripts/build_report.mjs:76` | 증적 이미지는 Fail 항목에만 표시 · `--embed`는 링크가 `data:` 주소라 Chrome에서 열람 불가 | Block 증적은 접이식 이미지 · `--embed`는 이미지 삽입 | 하 |
  | G3-15 | `scripts/build_report.mjs:76 · 92 · 233 · 241 · 250 · 283` | 고정 문구의 서술형 · ㅁ 어미 · 4절 TC ID 칸 3줄 줄바꿈 · 콘솔 오류 같은 줄 반복 | 명사형 문구 · TC ID 칸 줄바꿈 금지 · 중복 제거 | 하 |
  | G3-16 | `scripts/init_run.mjs:59` | `evidence_dir=output/{slug}/…` 고정 출력(`--ws` · 결과 폴더와 무관) · `run.json=` 줄 역슬래시 | 인자로 받거나 줄 삭제 · `/` 통일 | 하 |
  | G3-17 | `agents/tc-loader.md:9` ↔ `scripts/load_tc.mjs:76 · 98` | 문서는 `[확인 필요]` TC 경고 출력, 코드는 플래그만(59건인데 「경고 0건」) | 요약 줄에 「기대결과 [확인 필요] N건」 | 하 |
  | G3-18 | `scripts/add_result.mjs:33-34` · `scripts/_common.mjs:15` | `--started` · `--finished` 플래그 부재 · `tc.json`에 없는 TC ID 수용 · `--`로 시작하는 값 소실 | 두 플래그 추가 · `--tc-json` 대조 옵션 | 하 |
  | G3-19 | `references/run-schema.md:41` ↔ `ORCHESTRATOR.md:59` | `scope.excluded` 예시가 `NATIVE`인데 다른 문서는 Block(`NATIVE`)로 기록 · `reason` 값의 꼴 미정 | 「excluded = 범위에서 뺀 TC · reason = 문장」 · 예시 교체 | 하 |
  | G3-20 | `ORCHESTRATOR.md:57 · 60` | 「TC마다 즉시 저장」과 Playwright 경로(플랜 종료 뒤 기록)의 차이 미기재 | 한 줄 추가 | 하 |
  | G3-21 | `ORCHESTRATOR.md:71 · 74` | 한 TC 여러 장 증적과 분할 플랜의 이름 규칙 부재 | `{TC ID}_{구분}.png` · `plan_{시나리오ID}_{순번}-{구분}.json` | 하 |
  | G3-22 | `CLAUDE.md:5 · 25 · 59` · `agents/tc-loader.md:30` · `agents/reporter.md:18 · 24` · `README.md:14 · 101` | 이 리포에 없는 경로 참조 | 이 리포 쪽 대응표(`rules/qa-track.md` §3)에 두 줄 추가로 갈음(2026-12-03 반영) · 정본 수정 불필요 | 하 |
  | G3-23 | `scripts/init_run.mjs:6` · `references/run-schema.md:35` | 예시 값에 실제 이름으로 보이는 표기 | 가상 이름으로 교체 | 하 |

- **2026-12-03 순서 19 후속에서 정한 것**: 상위 행의 상태는 그 행의 진척률이 아니라 하위 행의 상태로 판정한다(말단이 전부 대기인데 진척률이 0보다 큰 경우 등 네 경우에서 종전과 다르다 — 견본 21행은 종전 값과 같다) · 보류는 전부 보류일 때만 보류, 대기와 보류뿐이면 대기, 완료와 보류가 섞이면 진행중 · 통합관리대장 표지의 문서 이름 자리는 프로젝트명 위 칸(B4) · 지적을 넘기고 만들 때(`--force`)도 옛 값 이름은 새 값으로 바꿔 적는다 · `read`는 공휴일 시트가 지금 계산값과 같으면 `holidays`를 적지 않는다(고정은 `--pin-holidays`) · 옛 판 `holidays` 패키지에서는 제헌절 당일(7/17)만 보충하고 대체 휴일은 보충하지 않는다(고정값 권장) · 엑셀 「개정이력」 시트에는 구분 열을 더하지 않았다(스킬 양식 유지 — 되읽을 때 구분을 추정). 엑셀 「사용안내」 시트의 스킬 원문(합니다체)은 그대로 두고 끝에 판정 규칙 한 줄만 더했다.
- **원본 리포에서 고칠 것 — `wbs-generator` 스킬(사본은 고치지 않았다)**: 「제헌절 제외」 규칙이 `README.md` 110행 · `SKILL.md` 48행 · `scripts/build_wbs.py` 69행에 남아 있다. 이 도구는 항상 공휴일 목록을 넘겨 영향이 없지만, 스킬을 단독으로 실행하면 2026년 이후에도 제헌절을 뺀다. 반영 여부는 사용자 확인 대기.
- **견본에 남긴 것**: `samples/pipeline/01_prd/`(요구사항 JSON · 정의서 엑셀) · `03_ia/`(IA 엑셀) · `04_screen-spec/`(화면명세서 엑셀). 견본 PRD의 요구사항 · IA 원고는 이제 스크립트 출력이다.
- **다음 순서**: 7의 중 · 하 반영 범위 확인 → 8(테스트케이스) → 9(테스트 실행) → 10(단계 단독 작업). 순서 3 · 6은 2026-12-01에, 7의 리포트와 「상」 재검토는 2026-12-03에 마쳤다. Figma 산출물은 사용자가 준 파일 · 페이지에 만들고, 다시 만들 때는 내가 만든 섹션의 자식 수를 확인한 뒤 교체한다.

### 14.8 디자인 트랙 (2026-12-03)

사용자 지시 「화면설계서 또는 PRD 다음 단계, 또는 디자인시안 바로 추출하는 업무 단계를 추가」에 따라 본선 옆에 디자인 트랙을 더했다. 스킬 5종은 사용자가 보여 준 목록(ui-ux-pro-max · frontend-design · hallmark · impeccable · web-design-guidelines)이다.

- **단계** — A 디자인 방향 → B 시안 제작 → C 시안 검사. 사용자에게 「재료 → 제작 → 검사」로 제안했고 「추천 A,B,C 단계별로 적용」 지시를 받았다. 정하지 않고 넘어간 셋(주 제작 스킬 · 새 스킬 설치 범위 · 번호)은 추천안으로 정했다 — 주 제작 = impeccable, 세 스킬(frontend-design · hallmark · web-design-guidelines) 설치, 번호를 밀지 않는 별도 트랙.
- **주 제작은 하나** — impeccable · hallmark · frontend-design은 목표가 같고 방법이 달라 한 화면에 함께 쓰면 규칙이 부딪힌다(머리 라벨 · 낱말 수 · 스탬프 · 토큰 파일 형식). 만드는 일은 impeccable에 두고 hallmark는 `audit`(고치지 않는 리포트), frontend-design은 한 장짜리 빠른 시안에만 쓴다.
- **화면 계약** — 화면설계서 입력(frd-*.json)에서 화면별 요소 번호 · 이름 · 규칙 · 상태 · 이동을 뽑은 `contract.json`. 시안은 요소에 `data-sb="번호"`를 붙이고 `design_track.py check`가 맞춰 본다. 화면설계서 번호 체계(N · N-k)를 그대로 물려받아 PRD → 화면설계서 → 시안이 한 번호로 이어진다. 화면설계서 없이 시작하면(PRD 뒤 · 바로 추출) 계약을 직접 쓴다.
- **스킬은 사본을 두지 않는다** — 다섯 스킬 모두 갱신이 잦고(impeccable은 하루에도 판이 오른다) 분량이 커서 사본이 금방 낡는다. 설치된 스킬을 부르고, 없을 때의 대체 방법을 `design_track.py skills`가 알려 준다. 원본 리포를 쓰는 환경은 다섯 스킬이 매일 자동으로 갱신된다(같은 날 사용자 지시 「신규로 설치하는 Skill, 일별 조회해서 업데이트한 내역 원본과 로컬에 항상 자동 업데이트」로 세 스킬을 원본 리포의 외부 스킬 동기화에 등록).
- **스킬 원본을 읽고 고친 것** — 처음 제안 때 소개 글을 근거로 적은 두 가지가 원본과 달랐다. hallmark 2.0.0의 명령은 `audit` · `redesign` 둘이고 레퍼런스 분석 명령은 없다(실제 브랜드를 지목한 요청만 브랜드 확인 절차를 탄다). web-design-guidelines 1.1.0은 규칙을 실행 때 내려받지 않고 스킬 안에 고정해 둔다.
- **우선순위** — 사용자 지정 → 사용자의 디자인 기준 문서 → 화면 계약 → 확정한 방향 → 스킬 기본값. 스킬의 금지 목록을 이유로 사용자 지정이나 화면 계약을 바꾸지 않는다. 한글 서비스에 맞지 않는 영문 기준(낱말 수 · 대문자 라벨 · 기본 서체 지적)과 다른 제작 스킬 전용 항목은 판정에서 빼고 리포트에 남긴다(`guides/design-draft.md` §5 · §7).
- **만들지 않은 것** — 시안을 Figma로 옮기는 전용 변환기(Figma MCP의 코드 → 디자인 절차를 쓴다) · 방향 후보를 그리는 자체 화면(스킬의 방향 선택 화면을 쓴다) · 디자인 품질 점검 스크립트(스킬의 렌즈가 본다 — 하네스 스크립트는 추적만 본다).
- **확인하지 못한 것** — 사용자가 방향을 직접 고르는 흐름 · 전체 화면으로 넓히기 · 모바일 시안 · Figma로 옮기기 · PRD 뒤 진입과 바로 추출 진입. §14.5의 순서 11~13에서 확인한다.
- **견본 제작(2026-12-03)** — 테스트커머스 화면설계서 견본의 메인 한 장을 A → B → C로 끝까지 돌려 `samples/pipeline/D_design/`에 수록했다. 사용자가 방향을 고르지 않는 무인 실행이라 스킬이 배정한 후보(견본 판)로 갔다. 순서는 자료 조사 → 제품 사실 → 방향 배정 → 대표 화면 → 마감 검토(지적 8건) → 반영 → 판정(해결 7 · 일부 1 · 새 불일치 2) → 검사 다섯 렌즈(지적 23건 = 상 1 · 중 10 · 하 12, 판정 제외 10건) → 반영 1회(18건) → 재검사와 비평 재확인(비평 지적 8건 중 해결 4 · 일부 3 · 미해결 1, 반영 중 생긴 새 문제 3건은 수정) → 디자인 기준 문서 갱신 → 내보내기였다. 검사 시점 점수는 비평 휴리스틱 24/32, 기술 감사 17/20이다.
- **견본 제작에서 드러나 고친 것(하네스)**
  - 좁은 폭 이미지 — 헤드리스 Chrome은 창을 약 500px 아래로 줄이지 못해 390 캡처가 약 490px 배치로 찍혔다(마감 검토가 증거 무효로 돌려보냈다). 그 폭의 iframe에 넣어 두 배로 키워 찍도록 `design_track.py`의 `shoot`을 바꿨다.
  - 발송용 이미지의 첫 장면 — 캡처 대기(6초)가 자동 전환 주기(5초)보다 길어 둘째 장이 찍혔다. 대기를 3초로 줄였다.
  - 번호 없는 영역 — 화면 계약에는 번호 있는 요소만 들어가 머리 · 바닥의 글자(가게 이름 표기 · 바닥 문구)가 빠져 있었고, 마감 검토가 그 글자의 출처를 물었다. 와이어 공통 조각과 같은 class의 영역에서 번호 없는 글자 · 아이콘을 뽑아 계약의 `common`에 싣고, 추적 점검이 본 화면에 그 글자가 있는지 참고로 알린다(「번호 없는 글자 5/5」). 처음에는 번호 밖 글자를 전부 뽑아 표의 예시 값까지 들어갔고, 공통 조각 기준으로 좁혔다.
  - 이동 링크 — 미제작 화면으로 가는 링크를 `#`로 두면 스킬의 첫 화면 점검이 「어디로도 가지 않는 링크」로 막는다. 도착 화면의 시안 파일 이름으로 건다(`guides/design-draft.md` §2).
  - 반응형 PC 시안의 좁은 폭 이미지(`export --shots --narrow`) · 화면 모드 한글 표기(시안 보드 · 계약 보기).
  - 표현 정리 — 디자인 트랙 문서 · 양식 · 도구 출력 문구에서 용언의 ㅁ 명사형을 다른 명사로 바꿨다(「이동 표시 없음」 → 「이동 표시 누락」 · 「막힘」 → 「걸림돌」 · 「넘침」 → 「가로 스크롤」). 견본 산출물은 넘기기 전에 ㅁ으로 끝나는 어절을 뽑아 하나씩 판정했다.
- **견본에서 본 스킬 사이 충돌** — 마감 검토(impeccable)가 요구한 「라벨마다 카테고리 색 점」을 AI 티 점검(hallmark)은 「색 점 접두」로 짚었다. 색 점이 카테고리 색인(정보)이고 확정 방향의 장치라 판정에서 빼고, 대신 카테고리 이름을 글자로 함께 적었다 — 우선순위(확정한 방향 > 스킬 기본값)가 실제로 쓰인 사례다. 반대로 비평과 AI 티 점검이 함께 짚은 「받침 색 면적」은 방향을 지키는 범위(받침 여백 축소)에서 반영했다.
- **검사가 화면설계서의 빈 곳을 찾았다** — 비평의 최우선 지적은 시안이 아니라 화면설계서의 빈 곳이었다(바닥의 사업자 정보 표시 · 바닥 세 항목의 도착 화면 · 오류 뒤 상태 · 메인 비주얼의 문구 등록 · 상품의 카테고리 값). 시안은 자리만 표시하고 검사 리포트 6절 「되돌릴 것」에 적었다. 화면설계서 견본(`05_screen-design/`)은 고치지 않았다 — 되돌리는 흐름은 순서 13을 사용자와 확인할 때 본다.
- **견본의 한계** — 상품 사진 · 메인 비주얼 이미지가 없어 사진 자리가 전부 자리 표시다. 방향은 사용자 확정 전이다. hallmark의 렌더 점검은 puppeteer가 없어 돌리지 않았다. 반영 뒤 고친 새 문제 3건은 판정 렌즈를 다시 돌리지 않고 캡처 · 검출기로 확인했다(반영 1회 + 확인 1회 규칙).

### 14.9 단계 구성 재편 — A ~ H (2026-12-03)

사용자 지시가 같은 날 이어졌다 — 「각 단계의 Depth를 이렇게 묶어줘」(A ~ F) → 「기존 스킬 활용 및 하네싱 추가해. G. 커뮤니케이션」 → 「모든 단계는 산출물의 형태, 기존 정의된 문서 규격인지 HTML로 생성할건지, 제작 사이즈 등 확인단계가 추가되어야해」 → 「E 디자인 제작 다음 단계에 퍼블리싱 단계를 추가해줘 … 코딩리스트 … PRD에 반응형인지, 적응형인지 명시」 → 「모든 단계는 자연어로 문의, 필요한 단계와 스킬 또는 에이전트를 제시하고 진행」 → 「커뮤니케이션 하위 맨 첫번째 순서로, 산출물 관리계획서 정의 단계 추가 … 프로젝트 시작할 때 … 너가 먼저 안내」 → 「GUIDE … README에 작업단계와 구성, 사용방법 등을 도식을 포함해서 작성」 → 「HTML 하우스 스타일은 기본 스타일 먼저 문의하고 … PRD, 코딩리스트와 최대한 비슷한 형태로」.

| 새 단계 | 옛 표기 | 규칙 정본 |
|---|---|---|
| A 요구사항 정의 | 1-A | `rules/project-kickoff.md` A |
| B PRD — 서비스 기능 및 정책정의 | 1-B | `rules/project-kickoff.md` B |
| C Service Flow | 2 Flow 추출 | `rules/project-kickoff.md` C |
| D-1 IA · D-2 화면코드 · D-3 화면설계 | 3 · 4 · 5 | `rules/project-kickoff.md` D |
| E-1 디자인 방향 수립 · E-2 시안 제작 · E-3 상세 디자인 제작 | 디자인 트랙 A · B · (신설) — C 시안 검사는 E-2 · E-3 안의 절차 | `rules/design-track.md` |
| F 퍼블리싱(F-1 · F-2 · F-3) | (신설) | `rules/publishing.md` |
| G-1 검수 · G-2 테스트케이스 생성 · G-3 테스트 실행 및 결과 기입 | 검수 · QA 트랙 6 · 7 | `rules/project-kickoff.md` G · `rules/qa-track.md` |
| H-1 산출물 관리계획서 · H-2 회의록 · H-3 정기보고 · H-4 WBS · H-5 통합관리대장(2026-12-03 추가) | (신설) | `rules/communication.md` |

- **트랙 구분을 없앴다.** A → G가 한 흐름이고 H는 수시다. D-3 뒤에 요약 보고를 하고 이어서 할 것(E 디자인 / G-1 검수 먼저 / 멈춤)을 확인한다. 검수를 화면설계 직후에 먼저 할 수 있게 둔 것은 내가 정한 것이다(사용자 구성은 검수가 F 뒤).
- **내가 정해 보고한 것** — 옛 디자인 C(시안 검사)를 독립 단계로 두지 않고 E-2(대표 화면) · E-3(전체 화면) 안의 절차로 넣었다. 산출물 폴더를 단계 글자로 바꿨다(`A. 요구사항정의/` … `H-3. 정기보고/`). 견본 폴더도 같다(`A_requirements` … `H_communication`). 규칙 파일 이름(`project-kickoff.md` · `qa-track.md` · `design-track.md`)은 인용이 많아 그대로 두고 내용만 바꿨다. F의 하위 단계 이름(F-1 마크업 환경 확인 · F-2 퍼블리싱 제작 · F-3 코딩리스트)과 단계코드 `IM`도 내가 정했다.
- **E-3 상세 디자인 제작** — 화면코드(D-2 화면명세서의 화면 목록)가 기준이고 누락 0이 완료 조건이다(`design_track.py check --require all`). 화면설계가 있으면 요소 번호까지 추적하고, 없으면 화면코드 목록으로 계약 뼈대를 만들어 E-2에서 확정한 시안으로 전 화면을 만든다.
- **F 퍼블리싱** — 기본안 HTML · SCSS · JavaScript를 먼저 보여 주고 마크업 환경을 확인한 뒤 만든다. `scripts/publish_track.py`(env · init · sass · check · list)와 코딩리스트 양식(`templates/publish/list.css`)을 새로 만들었다. 코딩리스트는 사용자가 준 화면 목록 샘플의 구성(표지 · 장 탭 · 요약 수치 · 메뉴별 표 · 폴더 규칙 · 개정 이력)을 따르고 디자인 · 퍼블리싱 링크가 새 탭으로 열린다. 샘플은 고객 프로젝트의 파일이라 내용 · 문구는 옮기지 않았다.
- **PRD의 화면 대응 방식** — 프로젝트 스펙 원고에 「화면 대응 방식」 행을 필수로 두고 `build_prd.py`가 없으면 주의로 알린다. D-3 · E · F의 제작 사이즈가 이 값을 쓴다.
- **산출물 형태 확인** — 모든 단계가 시작할 때 문서 형태(기존 규격 문서 / HTML / 내 양식) · 제작 사이즈 · 단계별 선택을 확인한다(`rules/output-contract.md` §3). HTML은 만들기 전에 스타일을 먼저 묻고, 기본 스타일은 PRD · 코딩리스트와 같은 계열이다(골격 `templates/html/문서형.html` · 스타일 `templates/prd-trace/assets/base.css`).
- **자연어 요청 해석** — `rules/routing.md`. 해석한 단계와 쓰는 스킬 · 에이전트를 먼저 제시하고 입력 확인 → 형태 확인 → 실행 순서로 간다.
- **H 커뮤니케이션** — `meeting-minutes` · `weekly-report`를 사본으로 더했다(사본 8종). H-1 산출물 관리계획서는 사용자가 준 계획서의 장 구성(개요 · 개정이력 · 문서번호와 파일명)에 「단계별 산출물」 · 「보관과 공유」를 더한 양식이고, 프로젝트를 시작할 때 먼저 안내한다.
- **견본** — `F_publishing/`(메인 1장 퍼블리싱 · SCSS 부분 파일 · 코딩리스트 — 디자인 화면과 캡처 동일) · `H_communication/`(산출물 관리계획서 HTML · 회의록 엑셀 · 주간보고 PPT). E-3은 견본이 없다(디자인 견본이 대표 화면 1장).
- **알아 둘 것** — `weekly-report` 스크립트는 진척률에 `-`를 넣으면 멈춘다(스킬 문서는 허용한다고 적혀 있다). 해당 없는 구분은 입력에서 뺀다 — 사본은 고치지 않았고 원본 리포에서 고칠 일이다. SCSS 컴파일에는 Sass가 필요하다(견본은 `npm install sass`로 받은 것을 썼고 리포에는 넣지 않았다). 작업은 문서 묶음 둘을 하위 에이전트에 나눠 맡기고 규칙 · 도구 · 견본은 직접 했다.

**검증 순서(이어서)**

| 순서 | 단계 | 검증할 것 | 상태 |
|---|---|---|---|
| 14 | E-3 상세 디자인 제작 | 화면코드 기준 전체 화면 · 누락 0 · 화면설계 없는 경우 | 방향 확정 뒤 진행 — 2026-12-03 반려 전 방향으로 한 시험 제작(전체 화면 · 반영 1회)은 중단 · 견본 미수록 · 그 과정의 규칙 · 도구 결함 15건은 반영(2026-12-03 · §11) |
| 15 | F 퍼블리싱 | 마크업 환경 확인 흐름 · 전체 화면 · 코딩리스트 | 견본 수록(메인 1장) · 사용자와 함께 확인 대기 · 견본은 반려 전 시안 기준 — 방향 확정 뒤 재제작 |
| 16 | H-1 산출물 관리계획서 | 시작 때 안내 → 규정 확정 → 뒤 단계 기본값 | 견본 수록 · 사용자와 함께 확인 대기 |
| 17 | H-2 회의록 · H-3 정기보고 | 스킬 절차 + 되돌리기 · 진행 기록에서 초안 | 견본 수록(스크립트 생성) · 대화 절차는 대기 |
| 18 | 자연어 요청 해석 · 형태 확인 | 단계 이름 없는 요청 · 갈리는 요청 · HTML 스타일 확인 | 모의 실행 2026-12-03(§14.7) — 요청 문장 71개 · 빈 곳 · 모순 37건과 끊긴 참조 16건 반영 · 실제 대화 절차는 대기 |
| 19 | H-4 WBS · H-5 통합관리대장 | 입력 양식 → 엑셀 + HTML 생성 · 수치 대조 · 구글 스프레드시트로 올리기 | 견본 수록 2026-12-03(엑셀 + HTML 4건 · 입력 점검 통과 · §14.7) · 구글 스프레드시트 실증은 올릴 위치 확인 뒤 |

### 14.10 G-4 SEO · GEO 점검 (2026-12-04)

다른 세션이 사용자 요청이라며 조사 자료 한 건(「SEO GEO 최적화 스킬.md」)을 넘겼다 — 검색 · AI 답변 노출 12항목과 그 항목을 맡는 공개 스킬 조합(aaron-he-zhu/aaron-marketing-skills + coreyhaines31/marketingskills)을 정리한 자료다. 「이 세션 작업에 반영」이라는 요청이어서 이 파이프라인의 단계로 옮겼다. 전달 메시지는 사용자 본인의 입력이 아니므로 하네스 폴더 안의 되돌릴 수 있는 수정과 읽기 전용 조사까지만 했고, 제3자 스킬의 설치는 사용자 확인 사항으로 남겼다.

**내가 정한 것**

- **위치** — G 검수 아래 「G-4 SEO · GEO 점검」. 퍼블리싱 화면이 생긴 뒤 G-2 · G-3과 순서에 상관없이 한다. 검색 · AI 답변으로 들어오는 공개 화면이 없는 서비스는 건너뛰고 진행 기록 「결정」에 적는다.
- **뒤에서 고치지 않게 앞 단계에 예방 항목을 뒀다** — B(프로젝트 스펙 9절 「검색 · AI 답변 노출」) · D-1(메뉴 깊이 · 색인 제외 메뉴) · D-3(답 문장의 자리 · 자주 묻는 질문 영역 · 경로 표시) · F(머리 정보 · 구조화 데이터). G-4의 지적은 그 내용이 처음 정해지는 단계로 되돌린다.
- **자체 도구로 끝난다** — `scripts/seo_geo.py`가 퍼블리싱 폴더의 정적 파일을 읽어 자동 점검 42개를 재고, 기계로 잴 수 없는 10건은 사람 확인 입력(`seo-geo.manual.json`)으로 받아 한 리포트로 합친다. 외부 스킬이 없어도 같은 결과가 나온다. 주소에는 접속하지 않는다.
- **판정** — 자동 점검 = 통과 / 주의 / 실패 / 대상 외 / 인계, 사람 확인 = 충족 / 미흡 / 미확인 / 대상 외. 종료 코드는 실패 판정(자동 실패 + 미흡 「상」)이 있을 때만 1이다. 작업본을 가리는 `noindex`는 실패가 아니라 주의(상)로 뒀다 — 작업본 보호를 막지 않으면서 오픈 전에 빠지지 않게 하려는 것이다.
- **이름** — 문서명 `SEOGEO점검리포트` · 단계코드 `TE` · 폴더 `G-4. SEO-GEO점검/` · 지적 `SG-NN` · 점검 `{항목}-{순번}` · 사람 확인 `{항목}-M{순번}`.
- **조사 자료에 더한 것** — 네이버 서치어드바이저(국내 서비스 기준).

**외부 스킬 — 조사 자료와 달라진 점**

저장소 두 곳을 임시 폴더에 받아 읽기만 했다(aaron 20.2.0 · corey 2.14.30 · 스크립트 · 훅 · 설치 명령은 실행하지 않았다).

- **플러그인 통째 설치를 권하지 않는다** — 조사 자료의 설치 명령은 플러그인 단위다. aaron 쪽은 스킬 120개 · 명령 8개와 함께 훅 7개 이벤트가 모든 프로젝트에 걸리고(명령에 `memory/` 꼴 경로가 있으면 거부하는 훅 포함 — 코드로 읽은 것이고 실행해 보지는 않았다), corey 쪽은 스킬 53개가 한꺼번에 들어와 제안서 · 카피 같은 다른 작업에서도 발동한다. 그래서 **스킬 폴더 단위로 7종만** 등록했다.
- **등록 7종** — aaron `technical-seo-checker`(1 · 2) · `on-page-seo-checker`(1 · 3 · 6) · `site-structure-optimizer`(3) · `serp-markup-builder`(4) · `geo-content-optimizer`(6 · 11) / corey `customer-research`(5) · `analytics`(12).
- **등록하지 않은 것** — 7(aaron `entity-registry` — 프로젝트의 `memory/`를 차지하는 계층 소속) · 8(aaron `content-writer` — 일반 글쓰기에도 발동) · 9(corey `link-building` — 유료 게재 구매처 안내 · aaron `offsite-signal-analyzer` — 백링크 자료 연결 필요) · 10(전용 스킬이 없다). 이 네 항목은 자동 점검 + 사람 확인 + 운영 인계로 다룬다. 두 저장소가 겹치는 일(`seo-audit` · `schema` · `ai-seo`)은 aaron 쪽만 쓴다.
- **설치 · 갱신** — `skills_update.py install --only 이름`(사용자 확인 뒤)이 원본 깃허브에서 그 폴더만 받아 이 하네스의 `.claude/skills/`(원본 리포의 추적 제외 경로)에 두고 LICENSE 사본과 출처 표시(`.source.json`)를 남긴다. 일일 갱신은 출처 표시가 맞는 폴더만 다룬다 — `analytics`처럼 흔한 이름의 다른 스킬 폴더를 덮어쓰지 않게 한 것이다. 판을 고정하려면 `.pin` 파일을 둔다(조사 자료는 판 고정을 권했고, 상시 지시는 「외부스킬을 적용한건 매일 1회 최신버전 조회 후 업데이트 해」라 기본은 일일 갱신이다).
- **금지로 적은 것** — 조사 자료가 피하라고 한 것(aaron의 parasite 방식 · 원격 지시 파일 · `curl … | bash` 설치)과 읽으면서 본 것(유료 링크 구매처 안내 · 대가성 리뷰 · 색인 요청 자동 전송 · 공개 전 주소를 제3자 수집 서비스에 넘기기). `rules/seo-geo.md` §7.

**견본** — `samples/pipeline/G4_seo-geo/`. 퍼블리싱 견본(메인 1장)을 점검했다: 자동 점검 통과 13 · 주의 7 · 실패 0 · 대상 외 16 · 인계 6, 사람 확인 미흡 6 · 미확인 2 · 대상 외 2, 지적 13건(상 1 · 중 6 · 하 6). 앞 단계 견본(PRD · IA · 화면설계)은 G-4를 더하기 전에 쓴 것이라 예방 항목이 없고, 그 결과가 미흡 6건이다 — 견본 보강은 디자인 방향이 확정돼 E-3 · F 견본을 다시 만들 때 함께 한다. (같은 날 §14.11에서 PRD · IA · 화면설계서 견본을 먼저 보강하고 다시 쟀다 — 지금 수록된 견본은 v0.2다. E · F 견본은 그대로다.)

**확인하지 못한 것**

- Python 3.9 · macOS에서의 실제 실행(문법 검사와 `doctor.py`의 3.9 호환 점검까지만).
- 외부 스킬을 실제로 불러 쓴 동작 — 이 리포와 사용자 설정에 설치한 것이 없다(설치 · 갱신 · 판 고정은 임시 폴더에서 2종으로 시험).
- aaron 플러그인 훅의 실제 동작 · G-4 요청 문장의 대화 절차.
- 도구의 한계 — 색인 대상은 추정이다(관리자 화면과 `--exclude`만 뺀다) · 화면 유형은 화면 이름으로 추정한다 · 실제 속도 · 응답 코드 · 색인 상태 · AI 답변 언급은 범위 밖이다(`rules/seo-geo.md` §4.3).
- 구글의 FAQ 리치 결과 종료(2026-05-07)는 웹 검색 요약으로 확인한 것이다. 표시 정책은 바뀌므로 점검 때 다시 본다.

**검증 순서(이어서)**

| 순서 | 단계 | 검증할 것 | 상태 |
|---|---|---|---|
| 20 | G-4 SEO · GEO 점검 | 대상 여부 · 형태 확인 → 자동 점검 → 사람 확인 → 리포트 → 되돌리기 · 외부 스킬을 쓴 경우 | 견본 수록 2026-12-04(메인 1장 · 도구 실행 · 사람 확인 기입 · HTML 렌더링 확인) · 대화 절차와 외부 스킬 사용은 대기 · 퍼블리싱 견본을 다시 만든 뒤 재점검 · 같은 날 앞 단계 견본 보강 뒤 재점검(v0.2 · §14.11) |

### 14.11 SEO · GEO 단계별 적용 · PRD 명시 (2026-12-04)

G-4를 더한 날 사용자가 방향을 바로잡았다 — 「검수아래에 SEO/GEO 검증도 맞지만 이전에 화면설계, 디자인 단계에서도 SEO/GEO 최적화를 고려한 설계가 반영되어야 해. 설계, 디자인, 퍼블리싱, 개발(추후에 반영) 단계에서 SEO/GEO 적용대상인지 먼저 문의하고 각 단계 작업을 시작할 수 있도록 에이전트 수정해」 · 「SEO, GEO가 적용될 경우 PRD에도 관련 내용이 명시 되어야 해」. §14.10의 「앞 단계 예방 항목」은 규칙 몇 줄뿐이어서, 앞 단계가 그 값을 실제로 받아 일하는 구조가 아니었다. 뒤에서 점검해 되돌리는 구조를 앞에서 정해 내려보내는 구조로 바꿨다. G-4는 그대로 둔다 — 앞 단계가 정한 값을 퍼블리싱 화면이 지켰는지 재는 자리가 된다.

**구조**

- **값 하나** — 「SEO · GEO 적용」 = 대상 / 대상 제외(사유) / 미정. 진행 기록 「기본 정보」와 PRD 프로젝트 스펙 9절 첫 행에 같은 값을 둔다.
- **단계에 들어가기 전에 먼저 확인한다** — 준비 Step 0.3(「나중에」를 받는다) → B PRD 착수(미정이면 먼저 묻고, 「나중에」면 「미정(Q-번호)」으로 적는다) → D 설계 · E 디자인 · F 퍼블리싱 착수(미정이면 답을 받기 전에 시작하지 않는다) → G-4(값을 읽고 미정이면 묻는다). 한 번 정한 값은 다시 묻지 않고, 값과 그 단계에서 반영할 것을 한 줄로 보인다. 단계 단독 작업(`rules/stage-single.md`)과 요청 해석(`rules/routing.md`)에서도 같다.
- **대상이면 PRD에 적는다** — 본문 머리 줄 · 성공 기준 · 프로젝트 스펙 9절 · 정책 `POL-SEO-01~04` · 화면 상세의 「검색 · AI 노출」 행. `build_prd.py`가 빠진 것을 주의로 내고, 그 주의가 남으면 PRD를 확정하지 않는다(값을 「미정(Q-번호)」으로 올린 때만 예외).
- **단계별 반영과 확인 수단** — D-1 IA 비고의 색인 표기 → D-3 화면설계서 입력의 `seo` 칸과 시트의 「검색 · AI 노출」 블록(`seo_geo.py plan`) → E 화면 계약의 「검색 · AI 노출」 줄과 시안의 구조 기준(`seo_geo.py check --stage design`) → F 머리 정보 · 구조화 데이터(`seo_geo.py check --frd`) → G-4.
- **개발 단계는 자리만 정했다** — 하네스 범위 밖이라 `rules/seo-geo.md` §3.6에 「단계를 더할 때 착수 확인을 그 단계의 첫 절차로 둔다」와 개발이 맡을 것의 표만 뒀다.

**내가 정한 것** (사용자 확인 전)

- 값을 셋으로 두고 「미정」인 채 지나갈 수 있는 단계를 준비 · B로 한정했다. D · E · F는 미정인 채 시작하지 않는다 — 지시의 「먼저 문의하고 각 단계 작업을 시작」을 그대로 옮긴 것이다.
- 「기본으로」 · 「전부 기본」은 이 값의 답으로 받지 않는다(반드시 묻는 항목 · `rules/output-contract.md` §3.4). 일괄 진행 지시 · 대화 없는 실행일 때만 가정으로 진행한다 — 로그인 없이 볼 수 있는 화면이 있으면 「대상(가정)」, 사내 시스템 · 관리자 전용이면 「대상 제외(가정)」.
- PRD 프로젝트 스펙 9절에서 비워 둘 수 없는 행 다섯 개(색인 대상 화면 범위 · 색인에서 뺄 화면 범위 · 대표 질의와 구매 단계 · 제목 · 설명 작성 규칙 · 구조화 데이터 범위)와 정책 네 건(색인 범위 · 제목 · 설명 · 큰 제목 · 답 문장 · 구조화 데이터).
- 요구사항은 PRD에서 지어 더하지 않는다 — 요구사항 정의서에 해당 요구가 없으면 정책의 근거 칸에 「착수 확인(날짜)」을 적는다.
- IA 비고의 고정 표기(`검색: 대상 — 대표 질의` / `검색: 제외 — 사유`)와 화면설계서 입력의 `seo` 칸 여덟 개(`index` · `query` · `title` · `desc` · `h1` · `answer` · `schema` · `note`). 관리자 화면과 팝업에는 정의하지 않는다(관리자 화면은 정의가 없어도 색인 제외로 본다).
- 시안 검사는 「다섯 렌즈」를 그대로 두고 SEO · GEO 구조 점검을 1번 렌즈(추적)에 더했다. 구조 점검의 실패는 지적 「상」이다.
- 재점검 리포트는 판을 올리고 앞 판의 개정 이력을 이어 받는다(`seo_geo.py report --prev` · `--change`).
- 답 문장이 필요 없는 화면의 `answer` 값은 「대상 외 — 사유」로 적는다(점검 판정의 「대상 외」와 같은 낱말 · 「해당 없음」은 쓰지 않는다). `build_prd.py`의 SEO · GEO 주의 문구는 명사형으로 끝맺는다(행 부재 · 미확정 · 사유 미기재 · 정책 부재 · 행 0건 · 값 불일치).

**고친 것**

| 갈래 | 파일 |
|---|---|
| 규칙 | `rules/seo-geo.md`(§3 단계별 적용 — 착수 확인 · B · D · E · F · 개발 · 한눈에 표) · `output-contract.md` · `project-kickoff.md` · `design-track.md` · `publishing.md` · `stage-single.md` · `routing.md` · `qa-track.md` |
| 안내서 | `guides/prd-trace-guide.md` · `frd-writing.md`(§3.1 검색 · AI 노출) · `design-draft.md` |
| 양식 | `templates/prd-trace/docs/`(`01_PRD.md` · `04_PROJECT_SPEC.md` · `05_POLICY.md`) · `pipeline/progress.md` · `frd/screens.json` · `frd/frd.css` · `ia/ia-input.json` · `design/contract.json` · `design/디자인시안프롬프트.md` · `design/시안검사리포트.md` · `communication/산출물관리계획서.md` |
| 도구 | `init_project.py`(`--seo target|exclude|unset` — 진행 기록과 PRD 원고에 값을 깐다) · `build_prd.py`(SEO · GEO 적용 기재 점검) · `sb_to_prd.py`(화면 상세의 「검색 · AI 노출」 행 · `--seo`) · `build_frd.py`(시트 설명 영역의 「검색 · AI 노출」 블록) · `frd_to_figma.py`(같은 블록의 전송 항목) · `design_track.py`(화면 계약에 「검색 · AI 노출」 줄을 싣고, 화면설계서 없이 다시 만들 때 지우지 않는다) · `seo_geo.py`(`plan` · `check --stage design` 10개 점검 · `check --frd` 색인 제외 반영과 제목 · 설명 · 큰 제목 대조 · `report --prev`) · `doctor.py`(G-4 견본 재현에 화면설계서 입력을 함께 넘긴다) |
| 안내 문서 | `CLAUDE.md` · `SKILL.md` · `README.md` · `GUIDE.md` · `samples/README.md` |

**견본** — 앞 단계 견본을 SEO · GEO 적용 대상 프로젝트로 맞춰 다시 만들었다: D-1 IA v0.3(비고의 색인 표기 Front 7행 · Admin 2행) · D-3 화면설계서 v0.4(FO 화면 7장의 정의 — 색인 대상 3 · 제외 6(관리자 화면 2 포함) · `plan` 실패 0) · B PRD v0.3(프로젝트 스펙 9절 11행 · 정책 `POL-SEO` 4건 · 미결 Q-006 · Q-007 · `--check`의 SEO · GEO 주의 0) · G-4 리포트 v0.2(재점검 — 자동 점검 통과 11 · 주의 9 · 실패 0 · 대상 외 16 · 인계 6, 사람 확인 충족 3 · 미흡 3 · 미확인 2 · 대상 외 2, 지적 12건 = 상 1 · 중 2 · 하 9). 앞 판과 견주면 사람 확인 미흡이 6건에서 3건으로 줄었고, 퍼블리싱 화면의 제목 · 설명 · 큰 제목이 화면설계서 정의와 다르다는 주의가 새로 잡혔다 — 퍼블리싱 견본이 그 정의를 쓰기 전에 만든 것이라서다.

**확인하지 못한 것 · 남긴 것**

- 착수 확인의 실제 대화 절차(준비 · B · D · E · F에서 묻고 멈추는 흐름)는 규칙 · 양식 · 도구까지만 고쳤고 프로젝트 한 건으로 돌려 보지 않았다.
- `frd_to_figma.py`의 「검색 · AI 노출」 블록이 Figma에 그려지는 모습 · macOS에서의 실행.
- E 디자인 · F 퍼블리싱 견본은 정의를 쓰기 전 판(화면설계서 v0.3 기준)이다 — 디자인 방향이 확정돼 다시 만들 때 반영한다. G-1 · G-2 · G-3 견본도 앞 판 기준이라 정책 `POL-SEO`에 대한 검수 지적 · 테스트케이스가 없다.
- IA 엑셀의 「개정이력」 시트는 `ia-builder` 도구가 한 줄만 쓴다(v0.3 최초 작성).
- 견본 PRD의 미결 Q-006(사업자 정보 6종 값) · Q-007(AI 크롤러 수집 허용 여부)은 가상 서비스라 정하지 않은 값이다.

**검증 순서(이어서)**

| 순서 | 단계 | 검증할 것 | 상태 |
|---|---|---|---|
| 21 | SEO · GEO 단계별 적용 | 준비 · B · D · E · F 착수 확인 → PRD 명시 → IA · 화면설계 · 시안 · 퍼블리싱 반영 → G-4 재점검 | 규칙 · 양식 · 도구 반영과 견본 재생성 2026-12-04(PRD v0.3 · IA v0.3 · 화면설계서 v0.4 · G-4 v0.2) · 착수 확인의 대화 절차와 E · F 견본 반영은 대기 |

### 14.12 E 디자인에 taste-skill 추가 (2026-12-06)

사용자 지시 「디자인 작업단계에 taste-skill 추가해줘. 적용할 순서나 확인 후 진행 등 최적의 방향으로 적용」에 따라 설득 화면 제작 스킬을 더했다(디자인 스킬 6종). §14.8에서 「주 제작은 하나(impeccable)」로 둔 것을 「한 화면의 제작 스킬은 하나」로 고쳐, 화면의 성격에 따라 제작 스킬을 나눈다. 받은 판은 2.5.1(플러그인 `taste-skill@taste-skill` · MIT)이고, 스킬의 문서와 스크립트를 읽고 스크래치 화면 한 장으로 돌려 본 뒤 순서를 정했다.

**구조**

- **화면 모드로 나눈다** — 설득 화면(메인 · 랜딩 · 소개 · 브랜드 · 프로모션) = taste-skill · 작업 · 읽기 화면(목록 · 폼 · 상세) = impeccable · 관리자 화면 = 템플릿. 화면 계약의 `mode`로 읽고 칸을 따로 두지 않는다. 제품 사실 · 화면 모드 · 기준 문서(`DESIGN.md`) · 시안 검사의 렌즈는 프로젝트 전체에서 impeccable이 맡는다.
- **나눈 근거** — taste-skill은 첫 화면 · 사진 · 구역 리듬 · 모션을 키트와 브라우저 검사로 끝까지 밀고, 화면 길이와 구역 높이를 검사로 묶는다. 그 틀은 목록 · 폼 · 긴 상세 화면에 맞지 않는다. 견본 메인 시안이 반려된 자리(§11 2026-12-03 「E-2 견본 반려 대응」)도 설득 화면이었다.
- **순서** — E-1의 5번을 「방향 정하기」로 바꿔 두 갈래로 뒀다. 설득 화면이 있으면 키트 복사 → 브리프와 게이트 걸기 → 문구 → 화면 계획 → 뽑기 → 첫 화면 미리보기, 없으면 종전의 방향 라운드다. E-2는 설득 대표 화면(taste-skill + 마감 게이트) → `DESIGN.md` 기록 → 작업 대표 화면(impeccable · 같은 `tokens.css`) → 다섯 렌즈 검사 순이다. E-3은 팔레트 · 서체 · 머리 · 바닥 · 버튼을 다시 뽑지 않고 화면별 첫 화면과 구역만 뽑으며, 화면마다 게이트를 돌린다.
- **확인 후 진행 지점** — ① E 착수의 형태 확인에 「제작 스킬 배정」 한 줄(기본 배정을 보이고 답을 받는다) ② E-1 GATE에서 뽑기 결과 · 구역 계획 · 첫 화면 미리보기를 확정받은 뒤 나머지 구역을 만든다(다시 뽑기 · 둘째 팔레트 · 브랜드 색 · impeccable 전환을 고를 수 있다) ③ E-2 GATE에 게이트 결과 줄 · 면제 · 열린 실패 · 대체 사진을 함께 보인다 ④ 스킬 갱신으로 키트 판이 바뀌면 알리고 맞춘 뒤 게이트를 다시 돌린다.
- **배정이 달라지는 경우** — taste-skill을 쓸 수 없는 환경(미설치 · Node.js 22 미만 · Chrome 미설치) · 설득 화면이 없는 범위 · 레퍼런스를 「지정」으로 받은 프로젝트 · 화면 모드 「작품」은 impeccable로 간다. 사용자가 스킬을 지정하면 그 스킬을 따른다(`rules/design-track.md` §0.1의 표).

**내가 정한 것** (사용자 확인 전)

- 전 화면을 taste-skill로 바꾸지 않고 설득 화면에만 썼다.
- 레퍼런스 「지정」이면 설득 화면도 impeccable로 만든다 — taste-skill은 구성을 스크립트가 뽑아 정하므로 지정한 구성을 그대로 따르지 못한다. 「참고」면 taste-skill 그대로 가고 뽑기 결과를 실측표 · 대조 이미지로 판정한다.
- 대화 없는 실행은 뽑기의 첫 값으로 대표 화면까지 만든다. 확정이 아니므로 E-3으로 넓히지 않는다(impeccable 경로의 무인 규칙과 같게 뒀다).
- `GATE: PASS`는 시안 확정을 갈음하지 못한다. 게이트는 그 스킬의 기준을 지켰다는 뜻이고, 다섯 렌즈 검사와 사용자 확정은 그대로 거친다. 스킬이 뽑은 값(팔레트 · 서체 · 첫 화면)을 다른 렌즈가 취향 문제로 짚으면 판정에서 뺀다.
- 게이트를 감싸는 하네스 명령을 만들지 않았다 — 스킬의 명령을 작업 폴더에서 그대로 실행한다. 스킬 저장소의 설치 스크립트와 세션 종료 훅 방식은 쓰지 않고 플러그인 설치만 쓴다(플러그인에는 훅이 들어 있지 않아 게이트를 규칙대로 직접 돌린다).
- 키트(스킬의 `assets/` · 파일 1,594개 · 약 39 MB)는 리포에 싣지 않고 프로젝트의 디자인 작업 폴더와 내보낸 시안 폴더에만 둔다. 키트 파일은 고치지 않는다(게이트가 수정본을 면제 없이 막는다). 프로젝트 스타일은 키트 밖 파일(`tokens.css` · `site.css`)에 쓴다.
- 발송용 이미지는 모듈 스크립트를 쓰는 화면만 화면 단위로 찍어 이어 붙인다(그 밖의 화면은 종전 방식). 모듈 스크립트 화면의 측정 · 캡처는 127.0.0.1 임시 서버로 연다.
- 퍼블리싱 F-1의 확인 표에 「taste-skill 키트」 행을 더했다 — 기본안은 키트 반입(고치지 않고 벤더 폴더에 두기 · 라이선스 고지 동봉), 다른 선택은 다시 짜기다.
- 원본 리포의 외부 스킬 동기화에는 키트를 뺀 범위(지침 · 참고 문서 · 스크립트 — 40개 파일 · 약 2 MB)로 등록했다. 키트까지 넣으면 리포 이력이 두 배 가까이 커진다.

**스킬 원본을 읽고 확인한 것** (2.5.1)

- 실행 절차 — 키트 복사 → 브리프와 게이트 걸기 → 문구 → 화면 계획 → 뽑기 → 제작 → 검사 → 게이트(3회까지) → 보고. 한 폴더에 열린 빌드는 하나이고, 빠른 실행(`--quick`)은 회차로 세지 않는다.
- 면제 — `.taste-skill/waivers.json`에 검사 이름 · 대상 · 사유(12자 이상)로 적고 5건이 한도다. 키트 수정(`kit-edited`)과 검사 회피(`checker-gaming`)는 면제할 수 없다.
- 인터넷 사용 — 아이콘 명령이 공개 아이콘 묶음을 내려받고, 사진 명령이 공개 사진 저장소를 검색해 내려받으며, 화면이 웹폰트를 부른다. 원격 분석 호출은 찾지 못했다. 링크 검사는 디스크의 파일만 본다.
- 사진 — 키트의 사진 목록은 413장이고 Unsplash 라이선스 274 · CC0 53 · 저작자 표시 조건이 붙는 CC 계열 84 · 퍼블릭 도메인 표시 2다. 시안에는 스킬이 만드는 출처 줄을 그대로 두고 오픈 전에 실제 사진으로 바꾼다.
- 첫 화면 제목 줄 수 검사(`hero-lines`) — 화면의 제목 그대로가 아니라 그 첫 화면 종류의 최대 글자 수까지 늘린 제목으로 잰다.

**스크래치 시험** (가상 게스트하우스 메인 한 장 · 납품 대상 외)

- `pc/{화면ID}.html`과 한 단계 위 `assets/`(키트) 구조에서 게이트가 돈다(`--root .` · 1회 약 100초). 화면 계약 표시(`data-screen` · `data-sb` · `data-link`)는 검사에 걸리지 않았고, 추적 점검 · 측정 · 시안 보드 내보내기 · 레퍼런스 대조가 그 화면에서 돌았다.
- 게이트는 1회차 실패 2건(꾸며 쓴 전화번호 `placeholder` · `hero-lines`) → 전화번호 수정과 `hero-lines` 면제 1건 → 통과였다. `hero-lines`는 확정 문구가 화면에서 2줄이라 면제했다(46자로 늘린 제목은 1440에서 4줄 · 허용 2줄). 다음 서체 조합으로 바꿔 푸는 길은 시험하지 않았다.
- 미제작 화면으로 가는 링크는 실패가 아니라 주의로 나온다.
- 하네스 쪽에서 드러나 고친 것 — 발송용 이미지가 첫 화면만 길게 늘어난 그림으로 찍히던 것(화면 높이를 고정해 화면 단위로 찍어 이어 붙이기) · 파일을 바로 열면 모듈 스크립트가 막혀 측정 · 캡처가 키트 없는 화면을 보던 것(127.0.0.1 경로) · 스킬 갱신 뒤 옛 키트 사본이 게이트에 걸리는 것(`kit` 명령으로 판 대조 · 교체).

**고친 것**

| 갈래 | 파일 |
|---|---|
| 규칙 | `rules/design-track.md`(§0.1 역할 분담과 배정 표 · §0.4 준비 점검과 키트 · §1 방향 정하기 · §2 만드는 순서와 「달라지는 것」 표 · §3 · §4 · §5 · §6) · `output-contract.md`(형태 질문 · 답 해석) · `publishing.md`(F-1 키트 행 · F-2 · 되돌리기 · 전제 조건) · `routing.md` · `stage-single.md` · `project-kickoff.md` |
| 안내서 | `guides/design-draft.md` |
| 양식 | `templates/design/디자인시안프롬프트.md` · `시안검사리포트.md` · `templates/pipeline/progress.md` |
| 도구 | `design_track.py`(`skills` 6종과 Node.js 판 표시 · `kit` · 모듈 스크립트 화면의 주소 전환 · 발송용 이미지 이어 붙이기) · `chrome_cdp.py`(저장 형식 · 배율 · 층 숨기기 선택) · `envtools.py`(127.0.0.1 임시 서버) · `serve.py`(파일 형식 고정) · `skills_update.py`(플러그인 5종) |
| 안내 문서 | `CLAUDE.md` · `SKILL.md` · `README.md` · `GUIDE.md` · `LINKED.md` · `THIRD-PARTY-NOTICES.md` |

**확인하지 못한 것 · 남긴 것**

- 프로젝트 한 건(견본)으로 taste-skill 경로를 끝까지 돌리지 않았다 — 스크래치 화면 한 장까지다. 견본 메인의 재제작은 디자인 방향 답을 받은 뒤 이 경로의 첫 실전으로 한다.
- 설득 화면(taste-skill)과 작업 화면(impeccable)이 같은 `tokens.css`를 쓰는 혼합 제작 · E-3에서 화면마다 게이트를 돌리는 흐름 · 키트 반입 방식의 퍼블리싱은 규칙만 썼다.
- 견본처럼 리포에 싣는 산출물에 키트 사본(약 39 MB)을 어떻게 둘지 정하지 않았다.
- `hero-lines`를 다음 서체 조합으로 푸는 길 · 모바일(390) 전용 시안의 게이트 · macOS에서의 실행.
- taste-skill 2.5.1 기준으로 썼다 — 갱신이 잦은 스킬이라 명령 · 검사 이름이 바뀌면 그 시점의 스킬 문서가 정본이다.

**검증 순서(이어서)**

| 순서 | 단계 | 검증할 것 | 상태 |
|---|---|---|---|
| 22 | E 디자인 — taste-skill 경로 | 제작 스킬 배정 확인 → 키트 복사 → 뽑기 · 첫 화면 미리보기 확정 → 설득 대표 화면 + 게이트 → `DESIGN.md` → 작업 대표 화면 → 다섯 렌즈 → E-3 → 키트 반입 퍼블리싱 | 규칙 · 양식 · 도구 반영과 스크래치 화면 시험 2026-12-06 · 견본 재제작(방향 답 뒤)에서 첫 실전 |

### 14.13 E 디자인에 Astryx 추가 (2026-12-09)

사용자 지시: 「https://github.com/meta/astryx — 디자인 단계에 위 깃허브도 적용해줘. 지금 디자인 단계에 어떻게 추가하면 좋을지 검토해서 적용해줘」

**검토한 것**

- Astryx는 Meta가 공개한 디자인 시스템이다(MIT · 2026-12-09 기준 npm 0.7.21 · 베타). React 19 + StyleX 컴포넌트 178종 · 페이지 템플릿 58종 · 테마 · CLI(`@astryxdesign/cli`)로 이뤄져 있고, 템플릿은 표 · 필터 · 폼 · 단계 · 결제 · 로그인 · 설정 · 대시보드 · 상세처럼 **작업 화면**이 대부분이다.
- 디자인 스킬 6종과 성격이 다르다 — Claude가 따르는 지침 묶음이 아니라 화면이 가져다 쓰는 코드 패키지다. 그 저장소의 Claude Code 플러그인은 「`astryx` 명령을 써라」는 안내 한 장이다.
- 이 파이프라인의 빈 자리와 맞는 곳은 작업 화면이다 — 설득 화면은 taste-skill이 키트와 게이트를 갖고 있고, 작업 화면은 impeccable이 기준과 검사는 갖고 있으나 출발할 틀 · 부품이 없어 화면마다 새로 짰다.
- 걸리는 곳은 F 퍼블리싱이다 — F의 기본은 정적 HTML · SCSS · JavaScript인데, Astryx로 만든 화면은 React 컴포넌트의 빌드 결과라 마크업을 옮겨 쓸 수 없다.

**확정한 결정**

| 결정 | 내용 | 근거 |
|---|---|---|
| 자리 | 작업 화면의 틀 · 부품(설득 화면 · 읽기 화면 · 관리자 템플릿 화면 · 방향 결정 · 검사에는 쓰지 않는다) | 템플릿 구성 · 「한 화면의 주 제작은 하나」 유지 |
| 분류 | 디자인 스킬 6종에 넣지 않고 따로 둔다(외부 연동 패키지) | 스킬이 아닌 npm 패키지 · 설치 · 갱신 방식이 다르다 |
| 사용 방식 | 퍼블리싱 방식에 따라 — 제작(React · 사용자 지정) / 참고(정적 · 미정) / 미사용(쓸 수 없을 때) · 아래 「같은 날 정정」 반영 | 퍼블리싱 방식은 프로젝트마다 확정하는 값 · 화면 원본은 React 퍼블리싱의 출발점 |
| 설치 | 프로젝트마다 디자인 작업 폴더 `astryx/`에 npm 설치 · 판 고정 · 자동 갱신 대상 제외 | 베타 · 한 파일 내보내기가 실험 기능 · 테마 빌드가 프로젝트 설치를 요구 |
| 질문 | 질문 횟수를 늘리지 않는다 — E 착수 형태 확인의 「제작 스킬」 줄에 사용 방식을 함께 보이고, 퍼블리싱 방식 값이 없으면 같은 확인에서 묻는다 | 착수 확인 1회 원칙 |
| 플러그인 | 그 저장소의 Claude Code 플러그인은 설치하지 않는다 | 안내 한 장 · 마켓 등록이 저장소 전체(약 1.4 GB)를 받는다 · 명령은 하네스 도구가 작업 폴더의 판으로 부른다 |
| 공개 전송 | 누락 신고의 공개 전송(`gap-report --confirm-public`)은 하네스 도구가 막는다 | 바깥으로 나가는 것은 사용자가 정한다 |
| F 인계 | 퍼블리싱 방식이 React면 원본 이어 쓰기 · 정적이면 다시 짜기(F-1 확인 표) | 내보낸 HTML의 마크업은 빌드 결과 |

**고친 것**

- 도구 `scripts/design_track.py`: `astryx setup`(작업 폴더 설치 · 판 고정 · 테마 시작 파일에 tokens.css의 강조색 반영 · 그 판의 안내 파일 받기 · `astryx.json`) · `astryx run`(그 CLI에 명령 전달 — Node 경로 지정) · `astryx export`(테마 빌드 → 한 파일 내보내기 → `lang="ko"` · `<body data-screen>` · 수정 이력 메타(이어 쓰기) · 웹폰트 조각) · `astryx status`(판 · 뒤처진 화면) · `skills` 출력과 JSON에 Astryx 사용 가능 여부 · `export`가 화면 원본을 시안 폴더로 복사(받아 온 패키지 제외) · Astryx 화면은 「파일을 바로 열면 스크립트가 돌지 않는」 안내에서 제외
- 양식 `templates/design/astryx/`: `projectTheme.ts`(테마 시작 파일) · `head.html`(웹폰트 조각) · `page.example.tsx`(화면 원본의 꼴)
- 규칙 · 가이드: `rules/design-track.md`(§0.1 역할 분담 · Astryx의 사용 방식 표 · §0.3 · §0.4 · §1의 3번 · §2 「Astryx를 쓰는 작업 화면」 · §3 · §4 · §5 · §6) · `guides/design-draft.md`(§1 · §4 · §7 · §8) · `rules/output-contract.md` · `rules/publishing.md` · `rules/routing.md` · `rules/stage-single.md` · `rules/project-kickoff.md`
- 양식 · 안내: `templates/design/디자인시안프롬프트.md` · `templates/design/시안검사리포트.md` · `CLAUDE.md` · `SKILL.md` · `README.md` · `GUIDE.md` · `LINKED.md` · `THIRD-PARTY-NOTICES.md`
- 고치지 않은 것: `scripts/skills_update.py`(스킬 목록에 넣지 않았으므로 그대로) · 견본(`samples/`)

**확인한 것 (스크래치 화면 1장 — 주문 내역 · Windows · Node 24 · Astryx 0.7.21)**

- 빈 작업 폴더에서 `astryx setup` → 설치(약 70초 · 약 200 MB) · 테마 시작 파일에 tokens.css의 강조색 반영
- `astryx export` → 테마 빌드 → 한 파일 HTML(약 1.7 MB) · `lang="ko"` · `<body data-screen>` · 수정 이력 3줄 이어 쓰기(같은 줄 중복 0건) · 웹폰트 링크
- 컴포넌트에 붙인 `data-sb` · `data-link`가 내보낸 마크업에 실려 추적 점검 6/6 통과 · `measure` 3개 폭 넘침 0(390 폭에서 44px 미만 3곳 보고 — 기본 크기 버튼 32px)
- `export --shots --narrow` → 시안 보드 · 이미지 3장 · 시안 폴더에 화면 원본 복사(`node_modules` 제외)
- 다시 내보내기(후처리한 파일 위에 덮어쓰기) 정상 · `astryx status`의 뒤처진 화면 판정
- StyleX를 쓰는 페이지 템플릿(`shell-top-nav`)도 내보내기 통과(그 도구가 내보낼 때 함께 빌드한다)
- 그 CLI의 `build`는 낱말 일치 검색이라 한글 검색어에는 맞는 템플릿 0건 → 규칙에 「영어 낱말로」 기재

**같은 날 정정 — 퍼블리싱 방식은 정해진 값이 아니다**

사용자 지시: 「퍼블리싱은 리액트로 작업할 수도 있어. 확정된 언어가 아니야」 — 위 결정의 「사용 방식」 · 「F 인계」 행은 F 퍼블리싱이 정적 HTML이라는 전제에서 「기본은 참고」로 정한 것이었다. 전제가 틀렸으므로 다음처럼 고쳤다.

- **퍼블리싱 방식**(정적 HTML · SCSS · JavaScript / React / 그 밖)을 프로젝트마다 확정하는 값으로 뒀다 — 정해진 기본이 없다. 진행 기록 · PRD 프로젝트 스펙에 있으면 그 값, 없으면 E 착수 확인(작업 화면이 있고 Astryx를 쓸 수 있을 때)이나 F-1에서 묻는다. 짐작해 정적으로 두지 않는다.
- Astryx의 사용 방식은 그 값을 따른다 — React면 제작(화면 원본이 F의 출발점) · 정적이면 참고 · 미정이면 참고로 시작해 값이 정해질 때 다시 정한다.
- F-1 확인 표의 「마크업 구성」 행을 「퍼블리싱 방식」 행으로 바꾸고(기본안 없이 확정) React 구성 행을 더했다. `rules/publishing.md` §2.1 「React로 만들 때」 신설 — 화면별 미리보기 `{화면ID}.html`(빌드 결과)를 코딩리스트 · 누락 점검 · 검수가 읽는 파일로 둔다.
- 도구: `publish_track.py init --method static|react`(코딩리스트의 마크업 환경 첫 줄 = 퍼블리싱 방식 · 주지 않으면 「미확인」 · React면 SCSS 폴더를 만들지 않는다 · 방식 값이 생기기 전의 원본은 구성이 HTML이면 정적으로 읽는다) · `design_track.py astryx export --flat` · `status --flat`(퍼블리싱 폴더에 `{화면ID}.html` 미리보기).
- 안내 문서의 「기본안 HTML · SCSS · JavaScript」 표현을 「퍼블리싱 방식 확정(정적 / React)」으로 고쳤다(CLAUDE · SKILL · README · GUIDE · output-contract · project-kickoff · stage-single).
- 시험: 퍼블리싱 폴더에서 `init`(방식 없이 → 「미확인」 안내) → `init --method react` → `astryx setup --version 0.7.21` → 화면 원본 복사 → `astryx export --flat` → `publish_track.py check` 통과 → 코딩리스트 생성.
- 남긴 것: React 방식의 F는 Astryx 화면 1장의 미리보기까지만 돌려 봤다 — Astryx가 아닌 화면의 React 퍼블리싱 · 개발팀 구성(번들러 · 라우팅)에서의 미리보기 만들기 · SEO · GEO 머리 정보 · G-3 · G-4 연결은 규칙만 썼다.

**확인하지 못한 것 · 남긴 것**

- 프로젝트 한 건으로 끝까지 돌리지 않았다 — 스크래치 화면 한 장까지다. 참고 경로(템플릿을 기준으로 impeccable 제작)는 규칙만 썼다.
- 설득 화면(taste-skill 키트)과 Astryx 작업 화면이 한 서비스로 보이게 맞추는 일(머리 · 바닥 · 버튼)은 규칙만 썼다.
- 후처리한 파일을 그 도구의 `experimental import`로 되돌리는 것은 확인하지 못했다(작업 폴더 밖 경로로 거절 — 원본은 `astryx/src/`에 있으므로 쓰지 않는 경로).
- F의 React 방식(Astryx 원본 이어 쓰기)은 화면 1장의 미리보기까지만 돌려 봤다 — 개발 쪽 빌드 설정(StyleX 플러그인 · 번들러)은 F-1에서 개발팀 기준으로 정한다.
- macOS에서의 실행은 확인하지 못했다(경로 · 명령은 OS 공통으로 썼다).
- 0.7.21 기준으로 썼다 — 베타라 명령 · 내보낸 파일의 꼴이 바뀌면 그 판의 안내(`astryx/AGENTS.md`)가 정본이고 `astryx_finish`를 함께 본다.

**검증 순서(이어서)**

| 순서 | 단계 | 검증할 것 | 상태 |
|---|---|---|---|
| 23 | E 디자인 — Astryx 경로 | 사용 방식 확인(참고 / 제작) → 설치 → 화면별 템플릿 찾기 → (제작) 화면 원본 → 내보내기 → 추적 · 측정 → 다섯 렌즈 → 설득 화면과 나란히 대조 → F-1 인계 방식 결정 | 규칙 · 양식 · 도구 반영과 스크래치 화면 시험 2026-12-09 · 작업 화면이 있는 프로젝트에서 첫 실전 |

### 14.14 준비 Step 0.5 — 프로젝트 폴더 구조 만들기 (2026-12-09)

사용자 지시 「프로젝트 시작 시, 폴더구조 생성 단계도 추가해줘. 폴더구조는 아래 2개 구조를 기준으로 문의하고 선택한 폴더구조로 로컬PC 또는 깃랩에 셋팅될 수 있도록 제시해주면 돼」(샘플 폴더 2곳 지정).

**결정**

| 결정 | 내용 | 근거 |
|---|---|---|
| 자리 | 준비의 마지막 — Step 0.4(작업 폴더 · 진행 기록) 뒤 Step 0.5 | 폴더 이름에 서비스명이 필요하고, 고른 값을 진행 기록에 적어야 한다(진행 기록은 0.4에서 생긴다). 기존 단계 번호를 바꾸지 않는다 |
| 두 폴더의 구분 | 작업 폴더(`output/{slug}/` · 하네스가 단계 산출물을 만드는 곳)와 프로젝트 폴더(프로젝트의 문서 전체)를 따로 둔다 | 스크립트 · 규칙 · 견본이 모두 작업 폴더의 단계 폴더 이름(A ~ H)에 걸려 있다. 프로젝트 폴더 구조는 프로젝트마다 고르는 값이라 거기에 산출 경로를 걸지 않았다 |
| 구조 정본 | `templates/project-folders/*.txt` — 한 줄 = 폴더 경로 하나 · 머리 주석에 이름 · 설명 · 출처 | 샘플의 폴더 이름만 옮겼다(샘플 안의 파일은 싣지 않았다). 파일을 더 두면 보기가 늘어난다 |
| 보기 | 구축 프로젝트형 · 기본형 + 내 구조(`--from`) · 생성 생략 | 지시는 2종 기준이다. 내 구조 · 생성 생략은 하네스가 더한 보기다(고객 지정 구조가 있는 프로젝트 · 폴더가 이미 있는 프로젝트) |
| 기본값 | 미지정 — 구조 · 위치는 묻고 정한다. 답이 없으면 만들지 않고 「미정」으로 적는다 | 경로 · 저장소 주소를 짐작해 만들면 엉뚱한 곳에 폴더가 생긴다. 뒤 단계를 막는 값은 아니다 |
| GitLab | 저장소 주소를 받아 커밋까지 · 올리기는 확인 뒤 `--push` · 프로젝트 생성(그룹 · 공개 범위 · 권한)은 사용자가 GitLab에서 | 올리기는 바깥으로 나가는 동작이다. 프로젝트의 공개 범위 · 권한은 도구가 정할 값이 아니다 |
| 빈 폴더 | 맨 끝 폴더마다 `.gitkeep` · 그 파일만 커밋(`commit --only`) | git은 빈 폴더를 저장하지 않는다. 받아 둔 저장소에 다른 변경이 있어도 섞이지 않는다 |
| 인증 | 주소의 토큰 · 비밀번호 거절 · 로그인은 사용자의 git 설정 | 토큰이 저장소 설정 파일 · 진행 기록에 남지 않게 한다 |
| 확정본을 둘 자리 | 구조별 기본 대응안을 표로 두고(Step 0.5) 옮기는 일은 사람이 한다 | 대응은 프로젝트마다 다르다. 자동으로 옮기는 기능은 두지 않았다 |

**고친 파일**

- 새로 만든 것: `scripts/project_folders.py` · `templates/project-folders/build.txt` · `basic.txt`
- 규칙 · 양식: `rules/project-kickoff.md`(머리 · 전체 흐름 · Step 0.5) · `rules/output-contract.md` §7 · §8 · `rules/routing.md` §1 · `templates/pipeline/progress.md`(「프로젝트 폴더」 칸)
- 안내: `CLAUDE.md` · `SKILL.md` · `README.md`(준비 행 · 폴더 구조 · 릴리즈노트) · `GUIDE.md`

**시험 (2026-12-09 · Windows)**

- 로컬: 구축 프로젝트형 55개 · 기본형 11개 생성 → 샘플 폴더의 구조와 대조해 일치 · 다시 돌리면 새로 0 · `--dry-run`은 만들지 않는다 · 내 구조(`--from`) 11개
- Git: 새 저장소 → 커밋(`.gitkeep` 9개) → `--push` 없이는 올리지 않고 명령 안내 → `--push`로 로컬 원격 저장소에 반영 · 받아 둔 저장소에 다른 스테이징이 있을 때 그 변경은 커밋 밖 · 다시 돌리면 「변경 0건」
- 거절: 없는 구조 이름 · 폴더 이름에 구분자 · 주소에 토큰

**확인하지 못한 것 · 남긴 것**

- 실제 GitLab 서버로 올리는 것은 돌리지 않았다 — 원격은 로컬 저장소로 시험했다(인증 · 보호 브랜치 · 서버의 기본 브랜치 설정은 그 서버에서 처음 확인한다).
- macOS에서의 실행은 확인하지 못했다(표준 라이브러리 · OS 공통 경로로 썼다).
- 확정본을 프로젝트 폴더로 옮기는 일은 자동이 아니다 — 기본 대응안 가운데 요구사항 정의서 · PRD · 플로우차트 · 검수 산출물의 자리는 하네스가 정한 안이라 프로젝트에서 확인한다.
- 기본형의 `03. Business`에는 대응하는 하네스 산출물을 두지 않았다.

**검증 순서(이어서)**

| 순서 | 단계 | 검증할 것 | 상태 |
|---|---|---|---|
| 24 | 준비 Step 0.5 — 프로젝트 폴더 구조 | 구조 · 위치 질문 → 로컬 생성 → GitLab 저장소 커밋 → 확인 뒤 올리기 → 진행 기록 기입 → 단계 확정 때 「둘 자리」 안내 | 규칙 · 도구 반영과 로컬 · 로컬 원격 시험 2026-12-09 · 실제 GitLab 저장소에서 첫 실전 |

### 14.15 준비 Step 0.5 — GitLab 이슈 보드 단계 (2026-12-15)

사용자 지시 「프로젝트 폴더 또는 깃랩 환경 확인할 때, 깃랩으로 기본 저장공간 셋팅할 경우 이슈칸반보드도 단계를 문의하고 적용될 수 있도록 질문단계에 추가해줘 … 현재 이슈보드에 셋팅해둔게 기본 값이고, 단계를 변경 또는 그대로 적용할 수 있도록」(기본값으로 삼을 사내 프로젝트 기획 저장소의 이슈 보드 지정).

**결정**

| 결정 | 내용 | 근거 |
|---|---|---|
| 자리 | Step 0.5의 위치 질문 뒤 — 만들 위치가 GitLab · 둘 다일 때만 이어서 질문 | 이슈 보드는 GitLab 프로젝트에 붙는다. 로컬 PC만 고른 프로젝트에는 물을 대상이 없다. 단계 번호를 늘리지 않았다 |
| 기본 단계 | 지정받은 저장소의 설정 그대로 — 보드 「Development」(유형:요청 → 유형:협의 → 유형:결정 → 유형:리스크 → 완료) · 보드 「담당자별」(대상:기획 → 대상:개발 → 대상:{고객사}) · Open · Closed 목록 숨김 · 추가 라벨 「상태:개발 검토 중」 | 2026-12-15 그 저장소의 보드 · 라벨을 읽어 옮겼다(색 · 설명 포함). 고객사 이름이 든 라벨 하나만 `{고객사}` 자리로 바꿨다 |
| 단계 정본 | `templates/issue-board/default.json` — 보드 · 단계(라벨 이름 · 색 · 설명) · 목록 숨김 설정 · 추가 라벨 | GitLab의 보드 단계는 라벨이다(단계 하나 = 라벨 하나 = 목록 하나). 색 · 설명까지 한 파일에 둔다 |
| 보기 | 기본 단계 그대로 / 단계 변경 / 이슈 보드 생략 | 지시는 「변경 또는 그대로」다. 생략은 하네스가 더한 보기다(이슈를 다른 도구로 관리하는 프로젝트) |
| 기본값의 뜻 | 기본 단계가 있어도 묻고 정한다 — 답이 없으면 만들지 않고 「미정」 | 보드 · 라벨 생성은 팀이 함께 보는 곳을 바꾸는 바깥 동작이다 |
| 단계 변경 | 프로젝트 사본(`output/{slug}/issue-board.json`)을 만들어 고치고 `--config`로 적용 · 기본 양식은 고치지 않음 | 한 프로젝트의 변경이 다음 프로젝트의 기본값을 바꾸지 않게 한다 |
| 적용 | 미리보기(읽기만) → 사용자 확인 → `--apply` | 폴더 구조의 `--push`와 같은 순서다 |
| 지우지 않기 | 없는 라벨 · 보드 · 단계만 생성. 있는 라벨의 색 · 설명, 양식에 없는 단계는 그대로. 단계가 있는 보드의 순서 · 목록 숨김 설정은 `--align`일 때만 맞춤 | 이미 쓰는 보드를 도구가 다시 배치하면 팀의 화면이 바뀐다. 손대지 않은 보드(단계 0개)와 새 보드만 양식대로 전부 맞춘다 |
| 인증 | 개인 액세스 토큰을 환경 변수 `GITLAB_TOKEN`에서만 읽음 · 주소 · 명령줄 · 파일 · 진행 기록 기재 금지 · http 주소(내 PC 제외)와 다른 곳으로 넘기는 응답에는 토큰을 보내지 않음 | 토큰이 기록 · 셸 이력에 남지 않게 한다. 토큰이 없으면 양식만 보여 주고 GitLab 화면에서 직접 만들게 한다 |
| 프로젝트 생성 | 하지 않음 — 그룹 · 공개 범위 · 구성원 권한은 사용자가 GitLab에서 | 폴더 구조와 같은 선이다 |

**고친 파일**

- 새로 만든 것: `scripts/issue_board.py`(show · init · gitlab · selftest) · `templates/issue-board/default.json`
- 규칙 · 양식: `rules/project-kickoff.md`(머리 · 전체 흐름 · Step 0.5 질문과 「이슈 보드 단계」 항목 · 기록) · `rules/output-contract.md` §7 · §8 · `rules/routing.md` §1 · `templates/pipeline/progress.md`(「이슈 보드」 칸)
- 안내: `CLAUDE.md` · `SKILL.md` · `README.md`(준비 행 · 폴더 구조 · 릴리즈노트) · `GUIDE.md`

**시험 (2026-12-15 · Windows)**

- 양식 대조: 기본값으로 지정받은 저장소의 보드 · 라벨 응답(읽기)을 도구의 계획 계산에 넣어 「양식과 같음 · 바꿀 것 0건」 확인
- 모의 서버(`selftest` 13항목): 미리보기는 쓰기 0건 → 적용(라벨 9 · 보드 2 · 단계 순서 · 목록 숨김 설정) → 다시 적용하면 0건 → 단계가 있는 보드는 빠진 단계만 끝에 추가 → `--align`이면 순서까지 맞춤
- 거절: 토큰 없이 `--apply` · 틀린 토큰 · 고객사 미지정 · 주소의 토큰 · http 주소 / 해석: ssh 주소 · 보드 화면 주소

**확인하지 못한 것 · 남긴 것**

- 실제 GitLab 서버에 쓰는 동작(라벨 · 보드 · 목록 생성 · 순서 변경)은 돌리지 않았다 — 모의 서버로 시험했다. 읽는 쪽 응답 형식만 실제 서버 값으로 맞춰 봤다. 첫 실전에서 권한(라벨 · 보드 생성에 필요한 구성원 권한)과 목록 숨김 설정의 반영 여부를 확인한다(반영되지 않으면 도구가 주의 줄을 낸다).
- 보드를 여러 개 두는 기능 · 목록 숨김 설정은 GitLab 판 · 요금제에 따라 다를 수 있다 — 지정받은 저장소에서는 둘 다 쓰고 있다.
- 사내 인증서를 쓰는 서버 · 주소 아래 경로에 설치된 서버는 `--api-url`로 API 주소를 준다(시험하지 않았다).
- macOS에서의 실행은 확인하지 못했다(표준 라이브러리만 썼다).
- 추가 라벨 「상태:개발 검토 중」은 보드 단계가 아니지만 그 저장소에서 함께 쓰는 라벨이라 기본값에 넣었다 — 프로젝트에서 빼려면 사본에서 지운다.

**검증 순서(이어서)**

| 순서 | 단계 | 검증할 것 | 상태 |
|---|---|---|---|
| 25 | 준비 Step 0.5 — GitLab 이슈 보드 단계 | 위치가 GitLab일 때 단계 질문 → (변경이면) 사본 수정 · 재확인 → 미리보기 → 확인 뒤 적용 → 진행 기록 기입 | 규칙 · 도구 반영과 모의 서버 시험 2026-12-15 · 실제 GitLab 프로젝트에서 첫 실전 |

### 14.16 H-4 WBS 상세판 — 화면별 진척 체크표 (2026-12-15)

사용자 지시 「WBS 디테일버전으로 추가해줬으면 좋겠어. TASK별 마일스톤은 기존 샘플처럼 생성하되, 화면코드 기준으로 기획/디자인/퍼블리싱/개발 진척단계를 담당자별로 체크할 수 있도록 디테일 버전을 별도로 하나 더 생성해. 샘플 문서의 00.WBS변경내역, WBS <- 이 시트를 제외하고 나머지 시트의 구조를 파악해서 기존 샘플문서 양식 그대로 복사 생성해서 추가해봐」(과거 프로젝트의 WBS 엑셀 한 건 지정 — 고객 자료라 구조만 옮기고 내용은 옮기지 않았다).

**결정**

| 결정 | 내용 | 근거 |
|---|---|---|
| 자리 | H-4 안의 별도 파일 — 단계 번호를 늘리지 않고 `rules/communication.md` §4.3 | 지시는 「별도로 하나 더」다. 작업 · 마일스톤을 보는 WBS와 같은 폴더(`H-4. WBS/`)에 두고 문서명으로 구분한다(`WBS_상세`) |
| 도구 | `scripts/wbs_detail.py` 신설(init · check · build · read · selftest) — `pm_ledger.py`에 넣지 않음 | 시트 구성 · 입력 · 수식이 전혀 다르다. `wbs-generator` 양식을 쓰지 않아 스킬 사본 없이도 돈다 |
| 시트 | 「01.단위진척」 + 단위마다 한 장(`A.{단위명}` …) | 받은 견본에서 지시가 제외한 두 시트(변경 내역 · WBS)를 뺀 구성이다. 견본의 채널별 시트 8장은 열 구성이 같아 한 양식으로 본떴다 |
| 단위 | 업무 구분(사용자 · 관리자) × 채널 — D-2 화면 목록의 화면ID 조각에서 나눔 | 견본도 채널별로 시트를 나눴다. 시트 이름은 견본의 줄임 표기 대신 풀어 썼다 |
| 열 | 앞쪽 14열(NO · 상태 · WBS 변경 이력 · 화면ID · 구분 · 0뎁스 · 경로 5칸 · Page · 구분 · Description) + 공정마다 7칸 + 비고 | 견본 그대로. 견본의 프로젝트 전용 범례 열은 빼고 비고 한 열을 뒀다 |
| 공정 | 기본 기획 · 디자인 · 퍼블리싱 · 개발 · 입력으로 더하고 빼기(최대 8개 · 단위별 지정 가능) | 지시의 네 공정이 기본이다. 견본에는 스크립트 공정이 하나 더 있고 관리자 시트는 공정이 적다 |
| 진척율 | 작업 상태 목록 → 수식 환산(예정 0 · 진행중 0.5 · 내부검수 0.6 · 고객검토 0.7 · 수정반영 0.9 · 완료 1) | 견본의 수식과 값 그대로 |
| 예정 진척율 | 시작일 ~ 예정 완료일의 평일 수 비례 · 시작일이 없으면 예정 완료일 10일 전부터 하루 10 %p | 견본은 시트마다 식이 달랐다(직접 입력 · 10일 규칙). 시작일이 있는 화면은 기간에 맞추고 없으면 견본 규칙을 쓴다 |
| 집계 | 묶음(기본 1뎁스) 소계 · 합계 = 화면 전체 평균 · 「01.단위진척」은 각 시트의 합계 행 참조 | 견본의 합계는 소계의 평균이라 묶음 크기가 다르면 치우친다. 화면 수가 같은 무게를 갖게 했다 |
| 기준일 | 「01.단위진척」 한 칸 — 단위 시트가 그 칸을 따름 | 견본은 시트마다 기준일을 따로 적어 시트끼리 날짜가 어긋날 수 있었다 |
| 머리 · 필터 | 머리 4 ~ 5행만 합치고 6행을 필터 행으로 · 틀 고정은 화면ID 열까지 | 구글 시트는 세로로 합친 칸이 필터 범위에 들면 정렬 · 필터가 막힌다 |
| 형태 | 구글 스프레드시트용 엑셀 하나 — HTML 판 없음 | 담당자가 상시 고치는 체크표다. 공유용 스냅샷은 H-4 WBS의 HTML과 H-3 정기보고가 맡는다 |
| 언제 | H-4 요청 때 D-2 화면 목록이 있으면 함께 · 없으면 WBS만 만들고 안내 | 화면코드가 정해져야 줄을 채울 수 있다 |
| 일정 · 담당자 | 받은 값만 — 빈 칸은 공정별 개수로 알림 | 다른 단계와 같은 선이다(지어 넣지 않는다) |
| 담당자별 집계 시트 | 두지 않음 — 필터로 확인 | 견본에 없는 시트다. 필요하면 다음에 더한다 |

**고친 파일**

- 새로 만든 것: `scripts/wbs_detail.py` · `templates/communication/wbs-detail.json` · 견본 `samples/pipeline/H_communication/wbs-detail.data.json` · `TCM-PM-WBS_상세-v0.1-20261215.xlsx`
- 규칙 · 양식: `rules/communication.md`(머리 흐름 · §0.1 · §0.2 · 새 §4.3) · `rules/routing.md` §1 · `rules/output-contract.md`(산출물 표 · 전용 도구 · 폴더 구조 · 진행 기록) · `templates/pipeline/progress.md`(상세판 두 줄)
- 안내: `CLAUDE.md` · `SKILL.md` · `README.md`(H 표 · 단계 표 · 산출물 표 · 폴더 구조 · 릴리즈노트) · `GUIDE.md` · `samples/README.md`
- 점검: `scripts/doctor.py`(견본 입력 점검 한 항목)

**시험 (2026-12-15 · Windows)**

- `selftest` 19항목 통과 — 입력 점검 · 계산(엑셀 ROUND와 같은 반올림) · 생성 · 되읽기 왕복 · 해당 없는 공정 · 단위별 공정 구성
- 견본: D-2 견본의 화면 목록 11개(사용자 8 · 관리자 3)로 `init` → 가상 일정 · 가상 담당자 기입 → `build`
- 엑셀에서 열어 다시 계산: 수식 오류 0건 · 「01.단위진척」과 단위 시트의 수치가 도구 계산과 같음(전체 예정 31.6 % · 진척 21.7 %) · 필터 · 목록 · 조건부 서식 동작
- 받은 견본의 같은 시트와 나란히 그려 대조: 제목 줄 · 진척율 두 칸 · 머리 색 · 공정 머리 · 글자색 · 소계 · 합계 줄의 구성 확인

**확인하지 못한 것 · 남긴 것**

- 구글 스프레드시트로 올려 변환한 결과(수식 · 필터 · 조건부 서식 · 목록)는 확인하지 못했다 — 올릴 위치를 받은 뒤 첫 실전에서 확인한다. 쓰는 함수는 NETWORKDAYS · IFERROR · AVERAGE · ROUND와 시트 간 참조뿐이다.
- 예정 진척율의 평일 계산은 공휴일을 빼지 않는다(H-4 WBS의 공휴일 시트와 이어지지 않는다).
- H-4 WBS의 L3 진척률과 상세판의 수치는 자동으로 이어지지 않는다 — 옮겨 적는다.
- 견본의 매크로(xlsm)와 숨은 시트는 옮기지 않았다.
- macOS에서의 실행은 확인하지 못했다(표준 라이브러리 + openpyxl).

**검증 순서(이어서)**

| 순서 | 단계 | 검증할 것 | 상태 |
|---|---|---|---|
| 26 | H-4 WBS 상세판 | D-2 화면 목록 → 입력 생성 → 공정 · 일정 · 담당 확인 → 엑셀 생성 → 구글 스프레드시트 변환 → 담당자 갱신 → 되읽기 | 도구 · 규칙 반영과 엑셀 재계산 대조 2026-12-15 · 구글 스프레드시트 변환은 첫 실전 |

### 14.17 설치 · 업데이트 안내와 문서 최신화 · 고객사 표기 정리 (2026-12-17)

사용자 지시 「온보딩, 가이드 등등 모든 md 최신 기준으로 전체 업데이트」(공유 리포의 설치 안내에 예전 판의 접속 설정 안내가 그대로 남아 있다는 지적)와 고객사 표기 삭제 지시. 같은 날 「원본리포, 공유용리포 모두 커밋까지 완료」.

**결정**

| 결정 | 내용 | 근거 |
|---|---|---|
| 작성 규칙 경로 | `fetch_guide.py`를 `guides/`만 읽는 도구로 단순화 · 서버 · 접속 설정 경로 삭제 · 이전 판 인자(`--feature-id` · `--action` · `--project-path` · `--offline`)는 받기만 하는 호환용으로 유지 | 2026-08-03부터 규칙 정본은 리포 · 서버는 선택 경로 · 문서에 남은 설정 안내 탓에 처음 쓰는 사람의 불필요한 설정 · 인자 삭제 시 옛 호출과 다른 문서 예시의 오류 중단 |
| 설치 안내 | `ONBOARDING.md`를 공유 리포 설치 방식으로 새로 작성 — 받기 → `share/update.sh` → 패키지 · `doctor.py` → 하네스 폴더에서 시작 → 첫 요청 · 저장 위치 · 선택 도구 · 문제 해결 · 주의 | 예전 안내는 스킬 폴더에 받아 쓰는 방식이라 지금 구조(하네스 폴더에서 시작 · 스킬 사본 · 외부 연동 스킬)와 맞지 않았다 |
| 업데이트 안내 | `UPDATE-GUIDE.md`를 상시 절차로 교체 — 자동 · 수동 업데이트 · 업데이트 뒤 점검 · 원본 리포 관리자 · 예전 방식 설치 PC 정리 · 문제 해결 | 예전 문서는 특정 시기의 기능 추가 안내였다 |
| 인수인계 문서 | 이 문서 §1 ~ §13을 지금 구성 기준으로 재작성 · 절 번호 유지(다른 문서의 §10.1 · §10.3 참조) · §11 변경 이력과 §14 기록은 유지 | 옛 §2 · §3 · §5 ~ §8 · §12 · §13은 쓰지 않는 서버 · 배포 경로의 설명 · 변경 이력은 이력이라 보존 |
| 고객사 표기 | 어드민 견본의 화면 코드를 중립 코드 `DEMO`로 · 파일 9개 이름 변경 · 견본 안 고객사 이름 · 문구 · 주소(예시 주소 `www.example.com`으로) 정리 · 빌더 레지스트리 · 규칙 · 안내 문서 갱신 | 공개 리포에 고객사 이름을 남기지 않는 목적 · 파일 이름과 화면 코드에도 고객사 약칭이 있어 글자만 고치면 잔존 · 견본 파일 이름 변경은 사용자 지시에 따른 예외 |
| PRD 견본 주소 | 기준 PRD 샘플 페이지의 주소 표기를 「사내 프로젝트의 PRD 페이지(주소 · 열람 정보는 관리자 보관)」로 | 주소에 고객사 이름이 들어 있고, 이 폴더는 공개 리포로 미러된다 |

**바꾼 것**

- 새로 작성: `ONBOARDING.md` · `UPDATE-GUIDE.md` · 이 문서 §1 ~ §13(§11에 2026-12-15 두 행 · 이 행 추가 · 옛 행의 고객사 표기 정리)
- 도구: `scripts/fetch_guide.py`(`guides/`만 읽기 · 같은 모드 · 같은 출력 형식) · `scripts/build_admin_sb.py`(레지스트리 화면 코드 · 주석)
- 견본: `samples/admin/` 12개 파일(이름 변경 9 · 글자 정리 12 · 고객사 도메인 주소 7곳 교체)
- 안내: `SKILL.md`(머리 · 작성자명 절차 · 보안 · 끝 절) · `CLAUDE.md`(작성 규칙 절 · 폴더 표 — 없는 `rules/chatbot-sb.md` 줄 삭제 · `README.md` · `GUIDE.md` · `requirements.txt` 줄 추가) · `README.md`(머리 · 준비 표 · 작성 규칙 출처 · 폴더 구성 — 사본 9종 · `wbs-generator` 줄 · 자주 묻는 질문 · 주의 · 릴리즈노트) · `GUIDE.md`(기준일 · 준비 · 구조 · 처음 써 보기 번호) · `guides/README.md`(제목 · 쓰는 법 · 「여기 없는 것」 표) · `guides/` 규칙 4종 머리 줄 · `guides/sb-writing.md`(없는 문서 참조) · `rules/admin-sb.md`(작성자 기본값 표기 · 견본 경로 · 규칙 읽기 명령) · `samples/README.md` · `THIRD-PARTY-NOTICES.md` · `templates/prd-trace/README.md` · `guides/prd-trace-guide.md`

**시험 (2026-12-17 · Windows)**

- `fetch_guide.py` 모드 7종 × 출력 형식 2종을 바꾸기 전후로 비교 — 차이는 규칙 파일 머리 줄(이번에 바꾼 줄)뿐 · 이전 판 인자를 붙인 호출도 같은 출력 · `--author` 없는 호출은 종전처럼 거절
- 어드민 견본 9화면을 바꾸기 전후로 생성해 비교 — 바꾼 글자 외 동일 · 결과물에 고객사 표기 0건
- 하네스 폴더 전체 검색 — 고객사 표기 0건 · 서버 접속 설정 안내는 §11 · §14의 이력 기록에만 잔존
- `doctor.py` — 통과 22 · 주의 3 · 실패 0(주의 = 선택 패키지 · Sass 미설치 · 셸 스크립트 실행 권한 — 이번 변경과 무관) · PRD · 화면설계서 견본 재생성 바이트 동일

**확인하지 못한 것 · 남긴 것**

- macOS에서 설치 · 시작 절차 실제 실행 미확인(공유 리포 안내와 같은 명령)
- 예전 방식으로 설치한 PC의 정리(옛 스킬 폴더 · 설정 폴더 삭제) = 각 PC에서 `UPDATE-GUIDE.md` 5절대로 진행

### 14.18 예외 점검 · 확인 질문 양식 · 옛 표현 점검 (2026-12-31)

다른 구축 프로젝트의 기획 · 개발 질의응답을 살펴본 결과, 개발 단계에서 되묻는 일의 상당수가 화면 안의 예외(동시 수정 · 자정과 기한 · 옛 데이터 등), 답하기 어려운 질문 모양, 바뀐 결정의 옛 문장 잔존에서 발생. 적용 후보 8건 중 앞의 3건을 사용자 지시(「진행」)로 반영.

**결정**

| 결정 | 내용 | 근거 |
|---|---|---|
| 예외 점검의 자리 | C의 방어설계 패턴 1 ~ 8은 그대로 두고 D-3에 화면 단위 점검 신설 · C에서는 `동시` · `시간` · `다른 경로`만 한 번 확인 | 방어설계는 흐름의 분기를 보는 도구 · 스킬 사본이라 이 리포에서 고치지 않는 원칙 |
| 적는 양 | 해당 항목만 적고 「미해당: 나머지」로 마감 · 팝업 · 레이어 · 바텀시트는 본 화면에서 함께 확인 | 화면마다 10칸을 채우는 부담과 형식적인 기입 방지 |
| 시트 표시 | 화면설계서 시트에는 표시 제외 · PRD 화면 상세에만 표시 | 시트에는 규칙 본문(`* ` 줄)이 이미 있고, 이 칸은 점검 기록 |
| 확인 질문 | 기존 「제안」 · 「근거」를 유지하고 「답 전」 · 「기한」만 추가 · 별도 「지금」 칸은 두지 않고 확인할 내용의 앞 구절로 처리 | 예전 원고와의 호환 · 표 칸 수 최소화 |
| 점검의 세기 | 새 점검은 모두 `[주의]` 또는 참고 수치 · 오류 처리 제외 | 예전 PRD가 갑자기 빌드되지 않는 일 방지 · 완료 기준은 D-3 GATE 규칙이 담당 |
| 옛 표현 찾기 | 글자가 같은 곳만 탐색 · 옛말은 사람이 지정 · 개정 이력 제외 | 뜻이 같은 다른 문장까지 자동으로 고르면 잘못 짚는 줄이 많아 G-1의 사람 확인으로 분담 |

**바꾼 것**

- 새 문서: `guides/exception-check.md`
- 도구: `scripts/build_prd.py`(블록 라벨 · 모음 표 칸 · 예외 점검 · 정책과 다른 수치 · 옛 표현) · `scripts/sb_to_prd.py`(`edge` 이관 · `--edge`) · `scripts/build_frd.py`(`edge` 칸의 꼴 점검)
- 규칙: `rules/project-kickoff.md`(B 점검 · GATE · C 방어설계 · D-3 · G-1) · `guides/prd-trace-guide.md`(§4.1 · §4.9 · §6 · §6.1 신설 · §8) · `guides/frd-writing.md`(§6 · §8)
- 양식: `templates/prd-trace/docs/01_PRD.md`(9-1 표) · `01-1_화면상세_FO.md` · `templates/prd-trace/assets/trace.css`(모음 표 번호 줄바꿈 방지) · `templates/frd/screens.json`
- 안내: `CLAUDE.md` · `README.md` · `GUIDE.md` · `guides/README.md`
- 견본: PRD HTML만 새 도구로 재생성(원고 · 보이는 내용 동일)

**시험 (2026-12-31 · Windows)**

- 견본 PRD를 바꾸기 전후로 빌드해 비교 — 새로 생긴 숨은 칸과 번호 줄바꿈 방지 스타일 외 동일 · 화면설계서 → PRD 이관 결과 동일
- 견본 사본에 일부러 넣은 잘못(항목 이름 오타 · 판정 누락 · 번호 없는 「확인 필요」 · 정책과 다른 수치 · 모음 표에 빠진 칸)이 모두 점검에 표시
- 옛 표현 찾기 — PRD 원고와 화면설계서 입력에서 남은 줄 표시 확인 · 줄바꿈이 CRLF인 원고에서도 이관 뒤 형식 유지
- 9-1 표와 「예외 점검」 행을 화면으로 확인

**확인하지 못한 것 · 남긴 것**

- 견본 PRD · 화면설계서에는 예외 점검이 비어 있다 — 점검하면 「0 / 9」로 표시. 채운 예는 `guides/exception-check.md` §2
- 실제 프로젝트에서의 사용 · macOS 실행 미확인(표준 라이브러리만 사용)
- A2UI 폼과 테스트케이스 생성(G-2)에는 아직 잇지 않은 상태
- 남은 후보 5건은 사용자 지시 뒤 진행
- D-3 GATE 「예외 점검 빈 화면 0」과 안내의 「예전 PRD는 다음에 고치는 화면부터」 사이의 우선순위 — 사용자 결정 대기

**검토 반영 (2027-01-01 · 사용자 지시 「반영」)**

- 예외 점검 항목 이름 변경 — 「값 없음」 → 「빈 값」 · 「겹침」 → 「상태 중복」(스크립트 3개 · `guides/exception-check.md` · `README.md` 동시 변경 · 옛 이름은 점검에서 없는 항목 이름으로 표시)
- `sb_to_prd.py --edge` — 「검색 · AI 노출」 행이 이미 있는 화면에서도 「예외 점검」을 그 앞에 배치(새 화면과 같은 순서)
- `build_prd.py` 점검 — PRD 원고를 손으로 고친 「예외 점검」 행의 없는 판정 · 항목 이름 · 두 번 판정한 항목 · 양식 자리 표시를 `[주의]`로 표시
- `build_frd.py --check` — `edge` 설명이 양식 자리 표시(`(규칙 한 줄 또는 정책 ID)` 꼴) 그대로인 칸 표시
- 문구 정리 — 경고 · 안내의 ㅁ 어미(「보이지 않음」 → 「미표시」 · 「파일 없음」 → 「파일 부재」 · 「보임 · 눌림」 → 「노출 · 클릭 가능 여부」 등)
- 검토에서 짚은 「답 전」 · 「기한」 칸 누락(데이터 모델 · 프로젝트 스펙에 적은 블록)은 시험 결과 해당 없음 — 블록은 화면 상세에서만 모이는 설계(§6 · 기존 동작)
- 시험: 견본 PRD 점검 · 재생성 바이트 동일 · 견본 사본에 넣은 예외 점검 행 7종(오타 · 두 번 판정 · 자리 표시 · 판정 이름 · 옛 이름 · 정상 2종) 판정 일치 · `--edge` 행 순서와 재실행 무변경 · 화면설계서 점검 정상 견본 지적 0건 · 생성 결과 수정 전과 동일 · `doctor.py` 실패 0
