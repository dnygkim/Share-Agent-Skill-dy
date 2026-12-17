# samples — 단계별 제작 샘플

단계별 기본 규격으로 실제 만든 결과물 폴더. 산출물 형태를 물을 때 여기 샘플을 함께 제시하고, 새 산출물을 만들 때 패턴으로 참고. 작성 규칙 자체는 `SKILL.md` · `rules/` · `guides/`

## 단계별 샘플

산출물 형태를 물을 때 이 표의 경로를 「샘플」 칸에 그대로 제시 · 규칙 정본 `rules/output-contract.md` §3 · §5 · `pipeline/` · `b2c/` · `admin/`은 이 폴더 기준, 그 밖의 경로는 리포 루트 기준 · 표의 샘플은 「기존 규격 문서」 형태 기준(「HTML」을 고르면 같은 표 구성 · 항목의 문서형 HTML)

| <div align="center"><sub>단계</sub></div> | <sub>기본 규격 샘플</sub> | <sub>다른 선택지 샘플</sub> | <sub>상태</sub> |
|:---|:---:|:---:|:---:|
| <sub>A 요구사항 정의</sub> | <sub>요구사항 정의서 = `.claude/skills/requirements-generator/samples/요구사항정의서_예시.xlsx` · 테스트커머스 정의서 = `pipeline/A_requirements/TCM-AN-요구사항정의서-v0.1-20261130.xlsx` · 확정 요구사항 = `pipeline/A_requirements/requirements.json`</sub> | <sub>—</sub> | <sub>수록 · 가상 서비스 요구사항 11건</sub> |
| <sub>B PRD</sub> | <sub>PRD 견본 = `pipeline/B_prd/TCM-AN-PRD-v0.3-20261204.html` (가상 서비스 · 원고 `pipeline/B_prd/원고/`) · 기준 샘플 원본 = 사내 프로젝트의 PRD 페이지(주소 · 열람 정보는 관리자 보관 · 열람 비밀번호 필요)</sub> | <sub>—</sub> | <sub>수록 · 기준 샘플은 사용자 지정 페이지(2026.11.30) · 고객 프로젝트 문서라 리포에 사본 미보관 · 견본은 같은 규격(추적형 PRD)으로 만든 가상 서비스 · v0.3(2026.12.04) = SEO · GEO 적용 명시판(본문 머리 줄 · 성공 기준 · 프로젝트 스펙 9절 · 정책 `POL-SEO` 4건 · 화면 상세 「검색 · AI 노출」 행 · 미결 Q-006 · Q-007)</sub> |
| <sub>C Service Flow</sub> | <sub>`pipeline/C_service-flow/TCM-AN-플로우차트-v0.2-20261203.md` (플로우 2개 · Mermaid + 방어설계 점검 표 + 화면 연결 표 + 화면 후보 목록)</sub> | <sub>고객 제공 플로우차트 검토 리포트 예시 = `.claude/skills/flowchart-defense/samples/배송일정변경_검토리포트_예시.md`</sub> | <sub>문서 견본 수록 · Figma 생성 확인(2026.12.01 · 플로우차트 템플릿 스타일) · Figma 파일은 리포 미수록</sub> |
| <sub>D-1 IA</sub> | <sub>`.claude/skills/ia-builder/samples/결과_예시.xlsx` (기본형 헤더)</sub> | <sub>플랫폼형 = `.claude/skills/ia-builder/references/`의 실전 예시 엑셀</sub> | <sub>양식 샘플 수록 · 4단계 연결형 헤더(`No.` · `화면타입`)의 입력 견본 = `pipeline/D1_ia/ia-input.json` · 그 입력으로 만든 엑셀 = `pipeline/D1_ia/TCM-DG-IA-v0.3-20261204.xlsx` · v0.3 = 비고에 색인 대상 / 제외 표기(SEO · GEO 적용 대상 견본)</sub> |
| <sub>D-2 화면코드</sub> | <sub>`screen-spec-id/samples/화면명세서-샘플타입2.xlsx`</sub> | <sub>`screen-spec-id/samples/화면명세서-샘플타입1.xlsx`</sub> | <sub>수록 (정본 폴더의 파일 참조 · 사본 미보관) · 테스트커머스 설정 견본 = `pipeline/D2_screen-code/config.json` · 화면 목록 = `pipeline/D2_screen-code/screen-list.json` · 그 설정으로 만든 엑셀 = `pipeline/D2_screen-code/TCM-DG-화면명세서-v0.2-20261203.xlsx`</sub> |
| <sub>D-3 화면설계</sub> | <sub>FRD 시트 = `pipeline/D3_screen-design/pc/index.html`(목록) · `pipeline/D3_screen-design/pc/FO-SB-PW-OR-00002.html` · 화면 플로우맵(선택 사항 적용판) = `pipeline/D3_screen-design/pc/flowmap.html` · 입력 = `pipeline/D3_screen-design/frd-fo.json` · 양식 원본 = Figma 「[기획][ETRIBE] 화면설계 가이드」 `FRD doc. sample` · `요소정의 참고`</sub> | <sub>종전 2560 시트 = `b2c/mobile/A-01-001.html` · `b2c/pc/A-01-001.html` · 어드민 = `admin/` 본문 src</sub> | <sub>수록(FO 7장 · BO 2장 · 하위 번호 4-1 표기 · 화면 플로우 적용판 · v0.4(2026.12.04) = 화면별 「검색 · AI 노출」 정의 추가 — 색인 대상 3 · 제외 6 · `seo_geo.py plan` 실패 0) · Figma 생성 확인(2026.12.01 · 시트 사이 연결 12개) · Figma 파일은 리포 미수록</sub> |
| <sub>E-1 디자인 방향 수립</sub> | <sub>`pipeline/E_design/TCM-DG-디자인시안프롬프트-v0.1-20261203.md` (범위 · 스킬 역할 분담 · 자료 조사의 채택 · 기각 · 레퍼런스 실측 · 방향 후보와 판정 · 새 방향 · 결정과 지적 기록)</sub> | <sub>양식 = `templates/design/디자인시안프롬프트.md`</sub> | <sub>수록(2026.12.03 · 사용자 반려 뒤 레퍼런스 3곳 실측부터 다시 진행 · 새 방향은 사용자 확정 전)</sub> |
| <sub>E-2 시안 제작</sub> | <sub>대표 화면 = `pipeline/E_design/TCM-DG-디자인시안-v0.1-20261203/pc/FO-SB-PW-MA-00001.html` · 상태 시안 = `…/pc/FO-SB-PW-MA-00001.states.html` · 화면 계약 = `…/contract.json`(화면 9 · 요소 86 · 와이어 글자 수록) · 디자인 기준 문서 = `…/DESIGN.md` · 발송용 이미지 = `…/shots/pc/` · `…/shots/pc-390/`(전체 높이 + 좁은 폭 첫 화면 `.first`) · 대표 화면 검사 = `pipeline/E_design/TCM-DG-시안검사리포트-v0.1-20261203.md` (실행한 렌즈 = 첫눈 판정 · 추적 · 화면 깨짐 측정 · 지적 9건 · 추적 표) · 작업 자료(제품 사실 · 화면별 계약 보기 · 자료 조사) = `pipeline/E_design/work/` · 반려본 기록(방향 기록 · 다섯 렌즈 검사 원자료) = `pipeline/E_design/work/rejected-20261203/`</sub> | <sub>화면 계약 양식 = `templates/design/contract.json` · 검사 리포트 양식 = `templates/design/시안검사리포트.md`</sub> | <sub>수록(2026.12.03 · 대표 화면 1장 · PC · 반려 뒤 재제작본(시안용 대체 사진) · 검사는 첫눈 판정 · 추적 · 화면 깨짐 측정까지 · 나머지 렌즈 4종은 방향 확정 뒤)</sub> |
| <sub>E-3 상세 디자인 제작</sub> | <sub>시안 보드 = `pipeline/E_design/TCM-DG-디자인시안-v0.1-20261203/index.html` · 추적 결과 = `…/trace.json`</sub> | <sub>—</sub> | <sub>시안 보드 · 추적 결과만 수록(화면 계약 9장 가운데 대표 화면 1장 제작) · 전체 화면 · 전체 화면 검사 · 모바일 · Figma는 방향 확정 뒤 추가</sub> |
| <sub>F 퍼블리싱</sub> | <sub>코딩리스트 = `pipeline/F_publishing/TCM-IM-퍼블리싱-v0.1-20261203/00_코딩리스트.html` · 퍼블리싱 화면 = `…/FO-SB-PW-MA-00001.html` · 상태 모음 = `…/FO-SB-PW-MA-00001.states.html` · 코딩리스트 원본 = `…/publish.json` · 스타일 · 스크립트 = `…/assets/scss/` · `…/assets/css/` · `…/assets/js/`</sub> | <sub>코딩리스트 스타일 = `templates/publish/list.css`</sub> | <sub>수록(2026.12.03 · 기본안 HTML · SCSS · JavaScript · 디자인 견본이 대표 화면 1장이라 퍼블리싱도 1장 · 나머지 화면은 코딩리스트에 미착수 표시)</sub> |
| <sub>G-1 검수</sub> | <sub>QA 검토 리포트 원고 = `pipeline/G1_review/TCM-DG-QA검토리포트-v0.2-20261203.md` (검토 대상 · 기준 → 검토 범위 → 지적사항 표 39건 → 방어설계 보강 분기 반영 → 확인 필요 15건 → 되돌릴 곳 → 재검토 → 총평)</sub> | <sub>HTML(문서형) = `pipeline/G1_review/TCM-DG-QA검토리포트-v0.2-20261203.html` (같은 원고를 `scripts/build_doc.py`로 생성)</sub> | <sub>수록(2026.12.03 · 견본 PRD · 플로우차트 · 화면설계서 대상 · 지적 상 6 · 중 22 · 하 11 · 「상」 6건을 앞 단계 견본(PRD · 플로우차트 · IA · 화면명세서 · 화면설계서 v0.2)에 반영하고 재검토 — 재검토 지적 3건 · 남은 상 0건 · 중 22 · 하 12는 반영 범위 확인 대기 · Figma와 E · F 견본은 v0.1 화면 기준)</sub> |
| <sub>G-2 테스트케이스 생성</sub> | <sub>견본 = `pipeline/G2_testcase/TCM-TE-테스트케이스-v0.1-20261203.xlsx` (시나리오 26 · TC 250 · 입력 = `…/tc-input.json`) · 양식 예시 = `.claude/skills/qa-master/samples/결과_예시_테스트케이스.xlsx`</sub> | <sub>화면설계서 기반 예시 = `.claude/skills/qa-master/samples/결과_예시_화면설계서_숙소예약.xlsx`</sub> | <sub>수록(2026.12.03 · 견본 PRD · 화면설계서 · 플로우차트 기준 · 실행기 `scripts/tc_from_json.py`) · 양식 고정</sub> |
| <sub>G-3 테스트 실행 및 결과 기입</sub> | <sub>결과 엑셀 = `pipeline/G3_testrun/TCM-TE-테스트실행결과(PC01회차)-v0.1-20261203.xlsx` (G-2 TC 엑셀 복제본의 실행 컬럼 기입본) · HTML 리포트 = 같은 이름 `.html` · 증적 = `…/evidence/20261203-PC-01/` 화면 캡처 18장</sub> | <sub>회차 기록 = `pipeline/G3_testrun/work/test-commerce/` (`tc.json` · `run.json` · 범위와 제외 사유 · 실행 플랜 · 판정 입력) · 안내 = `pipeline/G3_testrun/README.md`</sub> | <sub>수록(2026.12.03 · PC 1회차 · 퍼블리싱 견본 메인 1장 대상 · Pass 2 · Fail 0 · Block 7 · 실행 제외 241 · 퍼블리싱 견본 교체 뒤 재실행 대상)</sub> |
| <sub>G-4 SEO · GEO 점검</sub> | <sub>리포트 원고 = `pipeline/G4_seo-geo/TCM-TE-SEOGEO점검리포트-v0.2-20261204.md` (개정 이력 → 점검 결과 → 지적 사항 12건 → 항목별 측정 → 화면별 머리 정보 → 사람 확인 항목 → 개발 · 운영 인계 → 점검 범위와 한계) · 측정 원본 = `pipeline/G4_seo-geo/seo-geo.json` · 사람 확인 입력 = `pipeline/G4_seo-geo/seo-geo.manual.json`</sub> | <sub>HTML(문서형) = 같은 이름 `.html` (같은 원고를 `scripts/build_doc.py`로 생성) · 안내 = `pipeline/G4_seo-geo/README.md`</sub> | <sub>수록(2026.12.04 · v0.2 재점검판 — 앞 단계 견본(PRD v0.3 · IA v0.3 · 화면설계서 v0.4)에 SEO · GEO 반영 뒤 측정 · 퍼블리싱 견본 메인 1장 대상 · 화면설계서 정의 대조(`--frd`) · 자동 점검 42개 = 통과 11 · 주의 9 · 실패 0 · 대상 외 16 · 인계 6 · 사람 확인 10건 = 충족 3 · 미흡 3 · 미확인 2 · 대상 외 2 · 지적 상 1 · 중 2 · 하 9 · 외부 스킬 미사용 · 퍼블리싱 견본 교체 뒤 재점검 대상)</sub> |
| <sub>H-1 산출물 관리계획서</sub> | <sub>`pipeline/H_communication/TCM-PM-산출물관리계획서-v0.1-20261203.html` (프로젝트 코드 · 단계코드 · 파일명 · 버전 부여 기준 · 개정이력 양식 · 적용 제외 · 단계별 산출물 목록과 문서 형태 · 저장 폴더)</sub> | <sub>양식 = `templates/communication/산출물관리계획서.md`</sub> | <sub>수록(2026.12.03 · 문서형 HTML)</sub> |
| <sub>H-2 회의록</sub> | <sub>`pipeline/H_communication/TCM-PM-회의록(디자인시안리뷰)-v0.1-20261203.xlsx` (`meeting-minutes` 표준 양식 · 회의 개요 · 회의 내용 · TO-DO · 이슈)</sub> | <sub>스킬 결과 예시 = `.claude/skills/meeting-minutes/samples/결과_예시.xlsx`</sub> | <sub>수록(2026.12.03 · 가상 회의)</sub> |
| <sub>H-3 정기보고</sub> | <sub>`pipeline/H_communication/TCM-PM-주간보고서(12월1주차)-v0.1-20261203.pptx` (`weekly-report` W1 양식)</sub> | <sub>W1 · W2 결과 예시 = `.claude/skills/weekly-report/samples/주간보고서_결과예시_W1.pptx` · `주간보고서_결과예시_W2.pptx`</sub> | <sub>수록(2026.12.03 · W1 · 가상 실적)</sub> |
| <sub>H-4 WBS</sub> | <sub>`pipeline/H_communication/TCM-PM-WBS-v0.1-20261203.xlsx` · `.html` (엑셀 = 표지 · 사용안내 · 개정이력 · 요약 · WBS · 공휴일 / HTML = 진척 요약 · 일정표 · 작업 목록 · 계산 기준 · 입력 `wbs.data.json`)</sub> | <sub>양식 = `templates/communication/wbs.json` · 스킬 = `.claude/skills/wbs-generator`</sub> | <sub>수록(2026.12.03 · 작업 50행 · 가상 일정 · 구글 스프레드시트 변환은 미실시)</sub> |
| <sub>H-4 WBS 상세판</sub> | <sub>`pipeline/H_communication/TCM-PM-WBS_상세-v0.1-20261215.xlsx` (시트 = 01.단위진척 · A.사용자(PC) · B.관리자(PC) / 화면코드 한 줄마다 기획 · 디자인 · 퍼블리싱 · 개발 일정 · 진척 · 담당자 · 입력 `wbs-detail.data.json`)</sub> | <sub>양식 = `templates/communication/wbs-detail.json` · 도구 = `scripts/wbs_detail.py`</sub> | <sub>수록(2026.12.15 · 화면 11개 · 가상 일정 · 가상 담당자 · 구글 스프레드시트 변환은 미실시)</sub> |
| <sub>H-5 통합관리대장</sub> | <sub>`pipeline/H_communication/TCM-PM-통합관리대장-v0.1-20261203.xlsx` · `.html` (엑셀 = WBS 양식 + 이슈 관리 대장 · 인력 현황 / HTML = 현황 요약 · WBS · 이슈 관리 대장 · 인력 현황 · 입력 `ledger.data.json`)</sub> | <sub>양식 = `templates/communication/ledger.json`</sub> | <sub>수록(2026.12.03 · 이슈 9건 · 인력 10명 · 가상 자료 · 구글 스프레드시트 변환은 미실시)</sub> |

- 샘플 = 기본 규격으로 실제 만든 결과물 · 기본 규격을 바꾸면 그 단계 샘플도 함께 재생성
- 단계를 잇는 기준 샘플 = 가상 서비스 하나로 A ~ H 단계를 지나는 세트 `pipeline/`(차수마다 추가) · 실제 고객 자료로 샘플 제작 금지

## 폴더 용도

- 새 화면 작성 시 마크업 · 번호 부여 · Description 작성 수준의 기준선
- PC/모바일 양식 차이 · 긴 화면 · 모달 서브 캔버스 처리의 실물 확인
- 작성 규칙 미포함 · 규칙 확인은 `SKILL.md` · `rules/` · `guides/`

## 들어 있는 것

| <div align="center"><sub>폴더</sub></div> | <sub>형태</sub> | <sub>쓰는 법</sub> |
|:---|:---:|:---:|
| <sub>`pipeline/`</sub> | <sub>**단계를 잇는 견본** · 가상 서비스(테스트커머스) 하나로 단계별 기본 규격 산출물 수록 · `A_requirements/` · `B_prd/` · `C_service-flow/` · `D1_ia/` · `D2_screen-code/` · `D3_screen-design/` · `E_design/` · `F_publishing/` · `G1_review/` · `G2_testcase/` · `G3_testrun/` · `G4_seo-geo/` · `H_communication/`</sub> | <sub>형태 질문 때 제시 · 원고 작성 수준과 표 구성의 기준선 · 차수마다 단계 추가</sub> |
| <sub>`admin/`</sub> | <sub>**화면 본문만** (`*.src.html`) · 시트 골격 · 템플릿 CSS 미포함</sub> | <sub>`build_admin_sb.py`가 템플릿과 결합해 완성 SB 생성 · 새 어드민 화면은 이 마크업을 본떠 작성</sub> |
| <sub>`b2c/`</sub> | <sub>**완성된 화면설계서** (단독 HTML) · 브라우저에서 바로 열람 가능</sub> | <sub>결과물 확인용 · 양식 · 번호 부여 · Description 작성 수준의 기준선</sub> |

### pipeline/ — 단계를 잇는 견본

가상 서비스 「테스트커머스」(쇼핑몰 FO 8 · 관리자 BO 2 화면)로 A ~ H 단계를 잇는 세트. 실제 고객 자료 미사용

| <div align="center"><sub>경로</sub></div> | <sub>내용</sub> |
|:---|:---:|
| <sub>`pipeline/A_requirements/requirements.json`</sub> | <sub>A에서 확정한 요구사항(가상 자료 11건 · ID 채움 완료) · 정의서 엑셀과 PRD 요구사항 장의 공통 입력</sub> |
| <sub>`pipeline/A_requirements/TCM-AN-요구사항정의서-v0.1-20261130.xlsx`</sub> | <sub>A 기본 규격 견본 · 위 JSON으로 `requirements-generator` 스크립트가 만든 요구사항 정의서 · 11행 · ID는 PRD와 같은 값</sub> |
| <sub>`pipeline/B_prd/TCM-AN-PRD-v0.3-20261204.html`</sub> | <sub>B 기본 규격 견본 · 추적형 PRD 13장(사용법 · 목록 · PRD · 요구사항 · 정책 · IA · FO · BO · 데이터 · 스펙 · 근거 · 점검 · 개정 이력) · 요구사항 11 · 화면 11 · 기능 행 48 · 정책 9(검색 · AI 답변 노출 `POL-SEO` 4건 포함) · D-3까지 반영된 상태 · SEO · GEO 적용 = 대상(프로젝트 스펙 9절 11행)</sub> |
| <sub>`pipeline/B_prd/원고/`</sub> | <sub>위 결과의 입력 · `prd.config.json` + md 원고 9개 · 표 열 · 블록 표기 · ID 표기의 실물 예시</sub> |
| <sub>`pipeline/C_service-flow/TCM-AN-플로우차트-v0.2-20261203.md`</sub> | <sub>C 기본 규격 견본 · 주문 · 결제 / 주문 취소 플로우 · 방어설계 보강(`[추가]` 8곳 · `[추정]` 1곳)과 패턴 점검 표 · 화면 연결 표</sub> |
| <sub>`pipeline/D1_ia/ia-input.json`</sub> | <sub>D-1 기본 규격(4단계 연결형 헤더)의 `ia-builder` 입력 견본 · Front 11행 · Admin 3행 · 화면 행 비고에 `검색: 대상 — 대표 질의` / `검색: 제외 — 사유` 표기(Front 7행 · Admin 2행)</sub> |
| <sub>`pipeline/D1_ia/TCM-DG-IA-v0.3-20261204.xlsx`</sub> | <sub>위 입력으로 `ia-builder` 스크립트가 만든 IA 엑셀 · 표지 · 사용안내 · 개정이력 + Front · Admin 시트 · 첫 열 `No.` · `화면타입` 열(D-2 파서가 그대로 읽는 헤더)</sub> |
| <sub>`pipeline/D2_screen-code/config.json`</sub> | <sub>D-2 `screen-spec-id` 설정 견본 · 시트 2개(FO · BO) · 채널 `PW` · 대분류 코드표 · 대분류 키 = Depth 1</sub> |
| <sub>`pipeline/D2_screen-code/screen-list.json`</sub> | <sub>`ia_to_prd.py`가 만든 화면 목록(화면 ID · 화면명 · 화면 유형 · 채널 · 경로) · 화면 11개 · 화면 ID는 `generate_spec.py --preview` 결과와 같은 값</sub> |
| <sub>`pipeline/D2_screen-code/TCM-DG-화면명세서-v0.2-20261203.xlsx`</sub> | <sub>위 IA 엑셀을 `parse_ia.py`로 읽고 설정 견본으로 `generate_spec.py`가 만든 화면명세서 · 표지 · 개정이력 · 규정 + FO(화면 ID 8) · BO(화면 ID 3)</sub> |
| <sub>`pipeline/D3_screen-design/frd-fo.json` · `frd-bo.json` · `wire/`</sub> | <sub>D-3 화면설계서 입력 · FO 7장(팝업 1 포함) · BO 2장(팝업 1 포함) · 번호(1 · 2 · 3)와 하위 번호(4-1) · 팝업 · 상태 조각 · 화면 사이 연결(`data-link`) · 흐름 묶음(`flows`) · 화면별 「검색 · AI 노출」 정의(`seo` 칸 · FO 7장) · 공통 조각(`_parts.html`)의 실물 예시</sub> |
| <sub>`pipeline/D3_screen-design/pc/`</sub> | <sub>위 입력으로 `build_frd.py --screen-flow`가 만든 FRD 시트 9장 + 목록 `index.html` + 화면 플로우맵 `flowmap.html` · 화면 ID는 D-2 채번 값 · 화면 플로우는 선택 사항(옵션 없이 만들면 시트와 목록만) · 정의가 있는 화면은 설명 영역에 「검색 · AI 노출」 블록</sub> |
| <sub>`pipeline/E_design/TCM-DG-디자인시안프롬프트-v0.1-20261203.md`</sub> | <sub>E-1 견본 · 디자인 방향(레퍼런스 실측 · 후보와 판정 · 새 방향 — 사용자 확정 전) · 스킬 역할 분담 · 자료 조사의 채택 · 기각 · 결정과 지적 기록</sub> |
| <sub>`pipeline/E_design/TCM-DG-디자인시안-v0.1-20261203/`</sub> | <sub>E-2 견본 · 대표 화면 1장(`pc/FO-SB-PW-MA-00001.html`)과 상태 시안 · 시안 보드 `index.html` · 화면 계약 `contract.json`(화면 9 · 요소 86 · 와이어 글자 수록) · `DESIGN.md` · `trace.json` · 공통 스타일 `assets/` · 발송용 이미지 `shots/`(전체 높이 + 좁은 폭 첫 화면)</sub> |
| <sub>`pipeline/E_design/TCM-DG-시안검사리포트-v0.1-20261203.md` · `work/`</sub> | <sub>E-2 대표 화면 검사 리포트(재제작본 · 첫눈 판정 · 추적 · 화면 깨짐 측정) · `work/` = 제품 사실 · 화면별 계약 보기 9개 · 자료 조사 · `work/rejected-20261203/` = 반려본 기록(방향 기록 · 다섯 렌즈 검사 원자료)</sub> |
| <sub>`pipeline/F_publishing/TCM-IM-퍼블리싱-v0.1-20261203/`</sub> | <sub>F 견본 · `00_코딩리스트.html`(화면코드 ↔ 디자인 화면 ↔ 퍼블리싱 화면 · 링크는 새 탭) · 퍼블리싱 화면 `FO-SB-PW-MA-00001.html` · 상태 모음 `FO-SB-PW-MA-00001.states.html` · 코딩리스트 원본 `publish.json` · `assets/scss/` · `assets/css/` · `assets/js/`</sub> |
| <sub>`pipeline/G1_review/TCM-DG-QA검토리포트-v0.2-20261203.md` · `.html`</sub> | <sub>G-1 견본 · QA 검토 리포트 원고와 문서형 HTML(지적 39건 · 「상」 6건을 앞 단계 견본에 되돌린 뒤 재검토)</sub> |
| <sub>`pipeline/G2_testcase/TCM-TE-테스트케이스-v0.1-20261203.xlsx` · `tc-input.json`</sub> | <sub>G-2 견본 · `tc_from_json.py`로 만든 테스트케이스 엑셀(시나리오 26 · TC 250)과 그 입력</sub> |
| <sub>`pipeline/G3_testrun/`</sub> | <sub>G-3 견본 · PC 1회차 결과 엑셀(G-2 엑셀 복제본의 실행 컬럼 기입본) · HTML 리포트 · 증적 `evidence/` 18장 · 회차 기록 `work/` · 안내 `README.md` · 퍼블리싱 견본 교체 뒤 재실행 대상</sub> |
| <sub>`pipeline/G4_seo-geo/`</sub> | <sub>G-4 견본(v0.2 재점검판) · `seo_geo.py`로 퍼블리싱 견본 메인 1장을 화면설계서 정의와 대조해 점검한 SEO · GEO 점검 리포트 원고와 문서형 HTML · 측정 원본 `seo-geo.json` · 사람 확인 입력 `seo-geo.manual.json` · 안내 `README.md` · 퍼블리싱 견본 교체 뒤 재점검 대상</sub> |
| <sub>`pipeline/H_communication/TCM-PM-산출물관리계획서-v0.1-20261203.html`</sub> | <sub>H-1 견본 · 테스트커머스의 산출물 규정(프로젝트 코드 · 단계코드 · 파일명 · 버전 · 개정이력 · 단계별 산출물 목록과 문서 형태 · 저장 폴더)</sub> |
| <sub>`pipeline/H_communication/TCM-PM-회의록(디자인시안리뷰)-v0.1-20261203.xlsx`</sub> | <sub>H-2 견본 · `meeting-minutes` 표준 양식으로 만든 회의록(회의 개요 · 회의 내용 · TO-DO · 이슈)</sub> |
| <sub>`pipeline/H_communication/TCM-PM-주간보고서(12월1주차)-v0.1-20261203.pptx`</sub> | <sub>H-3 견본 · `weekly-report` W1 양식으로 만든 주간보고서</sub> |
| <sub>`pipeline/H_communication/TCM-PM-WBS-v0.1-20261203.xlsx` · `.html` · `wbs.data.json`</sub> | <sub>H-4 견본 · `pm_ledger.py wbs`로 만든 WBS(구글 시트 호환 엑셀 + HTML)와 그 입력</sub> |
| <sub>`pipeline/H_communication/TCM-PM-WBS_상세-v0.1-20261215.xlsx` · `wbs-detail.data.json`</sub> | <sub>H-4 상세판 견본 · `wbs_detail.py build`로 만든 화면별 진척 체크표(구글 시트 호환 엑셀)와 그 입력 — D-2 견본의 화면 목록 11개 기준</sub> |
| <sub>`pipeline/H_communication/TCM-PM-통합관리대장-v0.1-20261203.xlsx` · `.html` · `ledger.data.json`</sub> | <sub>H-5 견본 · `pm_ledger.py ledger`로 만든 통합관리대장(이슈 관리 대장 · WBS · 인력 현황)과 그 입력</sub> |

- B 시점의 PRD는 IA · 화면 상세 장이 없는 10장 구성 · 견본은 뒤 단계 결과까지 반영한 모습
- 기준 샘플 원본(사용자 지정 페이지)과 장 구성 · 표 구성 · 화면 모양 동일 · 내용은 가상 서비스로 신규 작성
- G 검수 견본 = G-1 ~ G-4 수록 · G-3 · G-4는 퍼블리싱 견본 교체 뒤 재실행 대상
- SEO · GEO 적용 견본(2026.12.04) = B PRD v0.3 · D-1 IA v0.3 · D-3 화면설계서 v0.4 · G-4 리포트 v0.2가 한 줄로 이어지는 세트 · E 디자인 · F 퍼블리싱 견본은 화면별 정의 추가 전 판(화면설계서 v0.3 기준) 제작분 — 디자인 방향 확정 뒤 재제작 때 반영 · G-1 · G-2 · G-3 견본도 SEO · GEO 반영 전 판 기준(정책 `POL-SEO` 검수 · 테스트케이스 미포함)

### admin/ — 어드민 화면 본문 12장

- 메인 관리 화면 견본만 수록 · 화면 코드 `DEMO` · 고객사 표기 없음
- 새 어드민 화면 패턴 = `DEMO-AD-MN01-0000.src.html` (영역마다 `.adm-num` 배지 1:1)

| <div align="center"><sub>파일</sub></div> | <sub>내용</sub> |
|:---|:---:|
| <sub>`DEMO-AD-MN01-0000` ~ `DEMO-AD-MN02-2000` (9장)</sub> | <sub>메인 관리 화면(배너 목록 · 등록 · 수정 / 메인 콘텐츠 3종 / 메인 팝업 목록 · 등록 · 수정) · `build_admin_sb.py` 레지스트리 등록 화면 · 공통 어드민 템플릿(`--template common`) 기준</sub> |
| <sub>`ADM-MAIN-001` ~ `ADM-MAIN-003` (3장)</sub> | <sub>2026.07.22 IA 재구성 전 구 채번 체계 화면 · 레지스트리 미등록</sub> |

### b2c/ — 범용 B2C 예시 (종전 2560 시트)

회원가입 4단계(약관 동의 → 본인 인증 → 정보 입력 → 완료)를 모바일 · PC 양쪽으로 추출한 예시. 같은 `A-01_screens.json` 하나로 두 벌을 만들어 내용 동일 · 양식만 차이, PC/모바일 차이 비교용 쌍

| <div align="center"><sub>경로</sub></div> | <sub>내용</sub> |
|:---|:---:|
| <sub>`b2c/A-01_screens.json`</sub> | <sub>입력 원본 · 아래 결과를 언제든 재생성 가능</sub> |
| <sub>`b2c/mobile/`</sub> | <sub>모바일 4장 (캔버스 390px)</sub> |
| <sub>`b2c/pc/`</sub> | <sub>PC 4장 (캔버스 1440px)</sub> |
| <sub>`b2c/long-page/`</sub> | <sub>공지 80행짜리 긴 화면 1장(`C-01-001`) · **캔버스 세로 상한 미설정** 확인용</sub> |

- `A-01-003`(정보 입력)에 이탈 확인 모달 포함 · 모달을 별도 파일로 빼지 않고 메인 캔버스 우측 서브 캔버스로 붙이는 방식(`SKILL.md` §4.3)의 실물 예시

## 쓰는 법

### 재생성

리포 루트 기준 명령

```bash
python scripts/generate_sb.py --variant mobile --input samples/b2c/A-01_screens.json --output <출력폴더>
python scripts/generate_sb.py --variant pc     --input samples/b2c/A-01_screens.json --output <출력폴더>
python scripts/build_admin_sb.py 배너목록 --template common
python scripts/build_prd.py "samples/pipeline/B_prd/원고" --date 2026-12-04    # 추적형 PRD 견본 (--check 는 점검만 · SEO · GEO 적용 기재 점검 포함)
python scripts/seo_geo.py plan --frd "samples/pipeline/D3_screen-design/frd-fo.json" "samples/pipeline/D3_screen-design/frd-bo.json"    # 화면설계서 견본의 「검색 · AI 노출」 정의 점검
python scripts/build_frd.py --input samples/pipeline/D3_screen-design/frd-fo.json samples/pipeline/D3_screen-design/frd-bo.json --output samples/pipeline/D3_screen-design/pc --screen-flow    # 견본은 화면 플로우 적용판
python scripts/flow_to_figma.py "samples/pipeline/C_service-flow/TCM-AN-플로우차트-v0.2-20261203.md" -o <작업폴더>      # Figma 전송 파일
python scripts/frd_to_figma.py --input samples/pipeline/D3_screen-design/frd-fo.json -o <작업폴더> --section "TCM-DG-화면설계서-v0.1-20261201_FO_PC" --screen-flow
python scripts/seo_geo.py check --ws "samples/pipeline/F_publishing/TCM-IM-퍼블리싱-v0.1-20261203" --out <작업폴더> --brand "테스트커머스" --prd "samples/pipeline/B_prd/원고" --frd "samples/pipeline/D3_screen-design/frd-*.json" --manual "samples/pipeline/G4_seo-geo/seo-geo.manual.json" --date 2026-12-04    # SEO · GEO 점검 견본의 측정 원본
```

- `build_admin_sb.py` = 레지스트리 키로 호출 · 키 9종 `배너목록` · `배너등록` · `배너수정` · `메인도입사례` · `메인인사이트` · `신뢰지표` · `메인팝업목록` · `메인팝업등록` · `메인팝업수정`
- 어드민 출력 위치 = `~/Downloads/SB_어드민/{화면ID}.html` (환경변수 `ADMIN_OUT`으로 변경)
- `--template` 생략 시 스크립트 기본값에 해당하는 템플릿 파일이 없어 중단 · `common` · `chatbot` · `krds` 중 명시

### 검증 상태

- `b2c/` 예시 = 화면당 24개 항목(시트 골격 · 메타 헤더 값 · 캔버스 치수 · 로고 무결성 · 배지와 Description 번호 1:1 · HTML-to-Figma 규칙) 검사 전 항목 통과 상태
