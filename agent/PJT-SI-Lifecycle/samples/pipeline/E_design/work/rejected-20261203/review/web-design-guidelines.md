# 규칙 검사 원자료 — web-design-guidelines 1.1.0

대상: `pc/FO-SB-PW-MA-00001.html` · `pc/FO-SB-PW-MA-00001.states.html` · `assets/site.css` · `assets/tokens.css` · `assets/site.js`
기준: 스킬에 묶인 규칙 파일(`references/command.md`)의 전 항목. 검사일 2026-12-03

## 1차 — 대표 화면 1차 제작본 (마감 검토와 같은 시점)

```text
## assets/site.css
assets/site.css - .cell transitions box-shadow → transform/opacity only (합성 전용 속성)
assets/site.css - headings lack text-wrap: balance (h2 .shelf__title)
assets/site.css - a, button lack touch-action: manipulation
assets/site.css - -webkit-tap-highlight-color not set
assets/site.css - .wrap gutter ignores env(safe-area-inset-*)
assets/site.css - .hero__slide link has no hover state
assets/site.css - .util a span {display:none} at ≤760px → header links lose accessible name

## pc/FO-SB-PW-MA-00001.html
pc/FO-SB-PW-MA-00001.html - missing <meta name="theme-color">
pc/FO-SB-PW-MA-00001.html - brand name "TEST COMMERCE" lacks translate="no"
```

- 9건 전부 마감 검토 반영 묶음에 포함해 해소

## 2차 — 마감 검토 반영 뒤 (검사 시점)

```text
## assets/site.css
assets/site.css:68 - transition on background-color/color (.util a) → transform/opacity only
assets/site.css:77 - transition on background-color (.tabs a)
assets/site.css:87 - transition on border-color/color (.find)
assets/site.css:112 - transition on background-color (.hero__dot, .hero__toggle)
assets/site.css:126 - transition on background-color/color (.more)
assets/site.css:147 - transition on background-color (.btn)
assets/site.css:83 - .find border 1.68:1 against surface → field boundary below 3:1

## assets/tokens.css
✓ pass

## assets/site.js
✓ pass

## pc/FO-SB-PW-MA-00001.html
✓ pass

## pc/FO-SB-PW-MA-00001.states.html
pc/FO-SB-PW-MA-00001.states.html:20 - no skip link (specimen sheet, single landmark)
```

- 지적 7건(색 전환 6 · 검색 칸 테두리 1) + 판정 제외 1건(상태 시안의 건너뛰기 링크 — 조각을 모아 그린 견본 한 장이라 본 화면의 규칙 대상 밖)
- 검색 칸 테두리는 마감 검토 재캡처 때 먼저 반영(짙은 선 토큰 · 6.74:1), 색 전환 6곳은 검사 반영에서 삭제

## 3차 — 검사 반영 뒤 (고친 곳만 확인)

```text
## assets/site.css
✓ pass (색 전환 0곳 · 전환은 transform 과 메인 비주얼 opacity 뿐 · 검색 칸 테두리 6.74:1)

## assets/site.js
✓ pass (포인터 · 포커스가 머무는 동안 자동 전환 정지 · 한 장이면 전환 없음)
```

## 해당 없음으로 본 규칙

- 폼 규칙 전부(입력 칸 0 — 검색 진입은 상품 목록으로 가는 링크)
- 이미지 크기 · 지연 로딩 · 우선순위(이미지 요소 0 — 사진은 자리 표시)
- 하이드레이션 · 제어 입력 · 큰 목록 가상화 · 레이아웃 읽기(정적 HTML)
- 날짜 · 숫자의 `Intl` 포맷(화면 계약의 예시 값을 그대로 적은 정적 시안)
- 영문 제목 표기(Title Case) · 곧은따옴표 · 줄임표(한국어 문구)
- 다크 모드 항목(밝은 화면만 정의)
