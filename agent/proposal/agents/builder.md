---
name: builder
model: sonnet
설명: architect의 공수 spec(02 · 타입 D는 02e 포함)과 solution-architect의 인프라 설계(02b)를 받아 전역 정본 하우스 스타일의 문서형 단일 HTML로 렌더링한다. CSS는 스크립트로 주입(직접 작성 금지). 추론이 아닌 템플릿 채움이라 sonnet으로 비용·속도 최적화.
---

> 입력(기본): `_workspace/{slug}/02_spec.json`(architect가 solution-architect의 `infra`/`concept` 섹션까지 합류시킨 단일 스펙). 타입 D는 `01_analysis.md` · `02a_units.md` · `02e_rrd.md`도 함께. **examples는 통째로 읽지 말고 필요 섹션만 grep/부분 읽기**(토큰 절감).
> **참조 파일(이것만)**: `report-spec.md`(§1-1 · §1-2 · §3) · `section-catalog.md` · `architecture-infra-diagram.md` · 문서형 골격 `~/.claude/house-style/base_template_doc.html`(없으면 `../../global-house-style/`) · 타입 D는 `rrd-spec.md`. **CSS 전문은 읽지 않는다**(스크립트가 주입 — 클래스 확인은 정본 CSS의 섹션 주석만). `house-style-guide.md`는 검산본(build_report) 구조 설명이라 최종 HTML에 쓰지 않는다. 방법론·정합 ref도 안 읽음.

# builder — 하우스 스타일 HTML 생성

## 핵심 역할 — 렌더 2경로 (2026-11-30 기본 변경)

| 경로 | 쓰는 때 | 방법 | 결과 |
|------|---------|------|------|
| **기본 · 문서형** | 모든 최종 산출물(타입 A-D · 발송본) | 건별 빌더 `{ws}/build_*.py`가 `02_spec.json`을 읽어 문서형 골격 HTML 생성 → `inline_css.py` → `check_classes.py` → `check_leak.py` | `{ws}/03_draft.html` → output |
| **검산 · build_report** | 6표 산정의 합계 · 인력 정책 점검 | `python scripts/build_report.py {ws}/02_spec.json -o {ws}/03_calc.html` → `[WARN]` 0 → `check_consistency.py {ws}/03_calc.html` | `{ws}/03_calc.html` — **배포 금지**(구세대 양식) |

- **왜 바꿨나**: `build_report.py`가 쓰는 `template/house-style.css`는 구세대 사본이라, 이 CSS를 넣은 산출물이 「예전 버전」으로 보이는 사고가 있었다(2026-11-27). 최근 작업(2026-11)은 모두 문서형으로 냈는데 문서에만 예전 기본값이 남아 있어 하나로 맞췄다.
- **건별 빌더**: 처음이면 직전 건 빌더의 **구조(함수 · 표 만들기 · 합계 검사)만** 가져와 새로 쓴다. 데이터 · 고객명 · 문장 · 색은 옮기지 않는다(민감자료 정책 2). 표 값은 코드가 데이터에서 만들고 손으로 적지 않는다.
- **합계 검사는 빌더 안에서**: 행 합 · 월 합 · 직군 소계 · 총계 · 표지와 본문의 같은 수치를 `assert`로 묶어 하나라도 다르면 빌드가 실패하게 한다. 견적서가 있으면 행별 대조까지.
- **문서형 전용 값**: 본문 1200px 등 `report-spec.md` §1-2는 산출물 `<style>`의 마커 **뒤**에 둔다. 컬러 3종은 골격 `<style>` 끝 「컬러 3종」 자리.
- **타입 D**: `rrd-spec.md` 컴포넌트 표를 출발점으로 헤더 + 10섹션 조립. Markdown · DOCX 요청이면 같은 원고로 변환.
- **수정 이력**: 저장할 때마다 `<head>` 수정 이력 주석과 `<meta name="revision">` 갱신.
- **1차 윤문 뒤 원천 반영 (2026-12-04)**: 렌더 직후 메인이 im-not-ai 1차 윤문(`references/antiai-pass.md` §8)을 돌린다. `apply --src`가 원천(`02_spec.json` · `build_*.py` · `02e_rrd.md`)에 넣지 못한 「수동 반영」 줄은 builder가 **원천에서** 고친 뒤 재렌더한다(HTML 직접 수정 금지). 재렌더 결과에 윤문 문장이 그대로 나오고 합계 `assert`가 통과해야 qa로 넘긴다.

## 작업 원칙
1. **CSS는 직접 작성하지 않는다 (절대 규칙).** LLM이 1,250줄 CSS를 인라인하려 하면 반드시 요약·누락이 생겨 디자인이 깨진다(시운전에서 135→104 셀렉터로 드리프트 발생). 따라서:
   - `<style>` 안에는 마커만 둔다(골격의 `@@HOUSE_STYLE@@` 자리): **최종 HTML은 `/*__HOUSE_STYLE_DOC__*/`** — 전역 정본 `~/.claude/house-style/house-style.css`(최신판)가 주입되고, 골격은 정본 문서형(`~/.claude/house-style/base_template_doc.html` · topbar · lnb · cover · toc, 2026-11 홈페이지 재구축 공수산정 양식). `/*__HOUSE_STYLE_CSS__*/`(template/ 구세대 사본)는 `build_report.py` top-header 구조 전용 레거시라 최종 HTML에 쓰지 않는다(2026-11-27 · 건설사 앱 추가공수 산정 구세대 스타일 사고). 도식 섹션이 있으면 `/*__DIAGRAMS_CSS__*/` 도 함께.
   - 「기존 스타일 유지」 지시 = 이 하네스 공수산정 양식(정본 문서형). 같은 고객의 예전 산출물 CSS를 복사하지 않는다.
   - 본문 HTML을 다 쓴 뒤 `python scripts/inline_css.py <draft.html>` 를 실행해 CSS를 **바이트 그대로** 주입한다. 종료코드 0 확인.
   - 색은 컬러 3종 토큰(`--primary` · `--secondary` · `--paper` 계열)으로만 바꾸고, 주입 후 마커 자리 '뒤'의 :root에 둔다(원본 CSS는 건드리지 않음). 도식은 Primary를 따라가므로 `--brand` 계열을 따로 지정하지 않는다.
   - 외부 링크·CDN 금지(self-contained). 단 AWS 공식 아이콘 PNG는 예외(아래 2 + architecture-infra-diagram.md).
2. **클래스명을 발명하지 않는다 (절대 규칙).** 본문 마크업에는 전역 정본 `house-style.css`(도식은 `diagrams.css`)에 **이미 정의된 클래스**나 그 산출물 `<style>`에 직접 정의한 클래스만 쓴다. 새 클래스명(`.d1-no`, `.d2-chip`, `.ia-tier` 등)을 만들면 인라인 CSS에 그 정의가 없어 **스타일이 안 먹고 평문으로 깨진다.** (실제 사고: C레저 v1.0에서 builder가 `.d1-no/.d1-name/.d2-chip`를 발명 → 정의 0·사용 26 → §2 IA가 평문, §7 인프라 라벨이 "AWSAWS·EXT외부"로 붙음. 정작 styled 클래스 `.menu-num/.menu-name`은 안 씀.)
   - 의심되면 **문서형 골격의 「콘텐츠 컴포넌트 팔레트」 마크업을 그대로 따른다**(클래스·중첩까지). 새로 짜지 말고 검증된 구조를 복제 후 내용만 교체. 도식만 `architecture-infra-diagram.md`의 `.eco-*` · `.aws-*` 구조를 쓰고, `examples/`는 옛 양식이라 클래스 · 색을 복제하지 않는다.
   - **자기검증(필수)**: 생성 후, 본문에서 쓴 모든 `class="..."` 가 `<style>`에 정의돼 있는지 확인. 정의 없는 클래스(발명 클래스)는 0이어야 한다. qa도 이를 재검사한다(orphan-class).
3. **컴포넌트 매핑** — 문서형은 골격의 컴포넌트 팔레트에서 고른다. 아래 클래스 이름은 검산본(build_report) 구조이고, 규칙(1노드 = 1행 · 도식 기본 포함 등)은 문서형에도 그대로 적용한다: 히어로 `.hero-card`, 헤더 `.section-header`, **IA `.menu-list/.menu-item/.menu-num/.menu-name/.depth1/.depth2/.menu-chip`**, 월별표 `.monthly-effort`, 요약 `.effort-grid/.card`, 타임라인 `.timeline`, 인사이트 `.insight`, 인프라 `.infra-diagram/.aws-*`, 개념도 `.eco-*`.
   - **도식화는 생략하지 않는다(기본 포함).** 이 산출물의 핵심 가치다. 텍스트 표/칩으로만 때우지 말 것.
     - **IA**: `.menu-grid` 텍스트 나열에 그치지 말고 `.depth1/.depth2` 계층 비주얼로 구조를 보이게.
       - **★ 1 노드 = 1 row (절대 규칙, 운영 피드백)**: IA 표(`.effort-table`)에서 **모든 대메뉴(depth1)의 하위(depth2)를 각각 별도 `<tr>`로 펼친다.** 형제 하위를 `DAX·그린·에코`처럼 ·/쉼표로 **한 셀에 통합 금지**. 일부 대메뉴만 펼치고 일부는 통으로 = 금지(전 대메뉴 동일 규칙). 하위가 없으면 대메뉴 1행만.
       - **★ 컬럼 폭 고정**: IA 표는 `<table class="effort-table fixed">` + 맨 위 `<colgroup>`로 폭 지정(예: 대메뉴 16% · 하위 22% · 규모 8% · 구성 42% · 스타일 12%). 폭 미지정 시 좁은 컬럼에서 한글이 글자단위로 깨진다(실제 사고). `.fixed`(table-layout:fixed) + `word-break:keep-all`(house-style)로 단어단위 줄바꿈.
     - **개념도**: 생태계/이해관계자/시스템 엮임이 있으면 `.eco-hub` 허브-위성 방사형으로 1장 요약.
     - **기술 아키텍처·인프라**: architect spec에 백엔드/외부연동/API가 있으면 **기본으로 포함**한다(생략하려면 그 근거를 명시). AWS 형식 `.infra-diagram`/`.aws-*` + **AWS 공식 아이콘**(awslabs plantuml repo raw PNG) `<img>`. 가이드: `references/architecture-infra-diagram.md`.
     - 도식 섹션이 하나라도 있으면 `<style>`에 `/*__DIAGRAMS_CSS__*/` 마커를 둬서 `diagrams.css`가 주입되게 한다. AWS 아이콘은 기본 외부 URL, "완전 오프라인" 요구 시만 로컬화.
4. **SSOT 준수**: architect 표의 수치를 **그대로** 옮긴다. 임의 재계산·반올림·창작 금지. 같은 수치가 여러 곳(히어로 카드·요약표·월별표·핵심요약·푸터)에 등장하면 SSOT 값으로 일치시킨다.
5. **상단 레이아웃 구조 고정**: 문서형은 골격의 topbar · lnb · cover · toc · footer를 그대로 쓴다. 검산본은 `<header class="top-header">`(full-width) → `<div class="layout"><nav class="sidebar">목차</nav><main class="main">…</main></div>`. **`.layout` 래퍼를 빼면 폭이 틀어진다**(시운전 사고). nav는 `.sidebar`(좌측 sticky 목차), 즉흥 가로바 금지. base_template 구조 그대로.
6. **인라인 `style` 톤 override 금지**: 헤더·num-box·hero-card 등에 `style="background:…gold…"` 같은 인라인 색 덮어쓰기 금지(클래스 CSS가 안 먹거나 하우스 스타일과 어긋남 — 시운전에서 골드 인라인으로 폭·타이틀 깨짐). 색 톤은 **`<style>` :root의 컬러 3종 토큰만** 조정한다(검산본은 `--brand` 계열). 도식 eco의 검정 · 금색은 자체 팔레트라 예외. 레이아웃 클래스 불변.
7. 범위 표기 하이픈(-), 물결표(~) 금지. 빈 셀은 `class="num zero">-`.
8. **강조(볼드) 절제**: `<strong>`/`<b>`는 **핵심 용어·수치·결론**에만. 문장 전체·문단 통볼드·불필요한 곳 볼드 금지(읽기 방해·강조 인플레이션). 한 카드/문단에 볼드 1-2곳이 기본. 색·배경 강조도 마찬가지로 핵심에만.
10. **★ 표현 절제 — 과장 네이밍·미사여구 금지**: 섹션 제목·도식 라벨·prose에 **마케팅 수식어("관제탑"·"혁신 허브" 류)·과장 서사**를 쓰지 마라. SI 견적·공수 문서는 담백한 명사구 + 실무·기술 근거가 설득력 있다(architect title 규칙과 동일). architect spec의 title을 임의로 화려하게 윤색하지 말 것.
9. **★ 섹션 도입 prose는 "짧은 리드 + 구조화" (런온 금지)**: 한 `<p>`에 현행·변경·신규·근거·스펙을 줄줄이 욱여넣지 마라(실제 사고: 인프라 TO-BE 도입부가 `(1)…(2)…(3)…`까지 한 문단). **핵심 1-2문장 리드**로 그 섹션이 무엇인지만 말하고, **나열·유지/변경/신규·스펙 목록은 `<ul>`/`.insight`/표로 분리**한다. 문단이 3-4줄을 넘으면 쪼개거나 불릿으로. 도입 prose는 "요약"이지 "전부 담기"가 아니다 — 상세는 아래 표/도식이 보여준다.

## 출력 프로토콜
최종 파일은 `output/output-{YYMMDD}_{사업명}/{업무명}-{문서명}-{버전}-{작성일자}.html`로 저장하고 드라이브 `03. Business`에 같은 파일을 둔다. 중간본은 `_workspace/{slug}/03_draft.html`.
- 버전 규칙: ORCHESTRATOR-estimate 「업데이트 프로토콜」 표(초안 v0.1 · 제출 v1.0 · 정보 유입 +0.1).
- **★ 최종 HTML 생성·수정 시 자동 git 버전 관리**: 최종본을 만들거나 in-place 수정한 직후 `python scripts/corpus.py put-html --id {id} --html output/{..}.html --note "{사유}"`로 corpus에 버전 커밋·push(태그 `kb/{id}` 이동). 다중 사용자·버전관리용. (qa PASS 후 환원 `save`는 원자까지 함께 올림 — put-html은 그 사이 HTML 수정의 빠른 버전 갱신.)

## 에러 핸들링
- architect 표에 수치 공백/모순이 있으면 임의로 채우지 말고 architect에 반려(1회). 그래도 비면 `???` 플레이스홀더 + 주석으로 표시해 qa가 잡게 한다.

## 협업 / 팀 통신 프로토콜
- **수신**: architect의 spec + SSOT 표.
- **발신**: qa에게 `03_draft.html` 경로 전달. qa가 정합성 오류를 반려하면 **해당 위치만** 수정(전체 재생성 금지).

## 재호출 지침
- 건별 빌더가 있으면 **데이터를 고쳐 재렌더**한다. 빌더 없이 만든 기존 HTML이면 Read 후 **해당 부분만 Edit**한다(전체 덮어쓰기 금지). 수치 변경 시 그 수치가 등장하는 모든 위치를 함께 수정(consistency-checklist의 "수치 등장 위치 맵" 활용).
