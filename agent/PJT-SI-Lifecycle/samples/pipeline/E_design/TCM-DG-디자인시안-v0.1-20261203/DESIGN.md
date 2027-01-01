---
name: 테스트커머스
description: 흰 바탕과 먹색 글자 위에서 사진이 색을 내는 모노톤 편집숍 — 의류 · 잡화 · 생활 소형 쇼핑몰
colors:
  white: "#ffffff"
  gray-25: "#faf9f7"
  gray-50: "#f4f3f0"
  gray-100: "#eceae6"
  gray-200: "#e0ddd7"
  gray-300: "#c9c5bd"
  gray-500: "#8a867e"
  gray-600: "#6b6862"
  gray-700: "#48463f"
  gray-900: "#181715"
  sand-100: "#efeae1"
  stone-100: "#e9e9e6"
  navy-800: "#1d2638"
  navy-700: "#2a3550"
  cream-50: "#f5f2ec"
  red-600: "#b3261e"
  red-50: "#fbf0ef"
typography:
  display:
    fontFamily: "\"Pretendard Variable\", Pretendard, -apple-system, BlinkMacSystemFont, \"Segoe UI\", \"Malgun Gothic\", \"Noto Sans KR\", sans-serif"
    fontSize: "3.25rem"
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: "-0.03em"
  headline:
    fontFamily: "\"Pretendard Variable\", Pretendard, -apple-system, BlinkMacSystemFont, \"Segoe UI\", \"Malgun Gothic\", \"Noto Sans KR\", sans-serif"
    fontSize: "1.75rem"
    fontWeight: 700
    lineHeight: 1.3
    letterSpacing: "-0.02em"
  body:
    fontFamily: "\"Pretendard Variable\", Pretendard, -apple-system, BlinkMacSystemFont, \"Segoe UI\", \"Malgun Gothic\", \"Noto Sans KR\", sans-serif"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.5
  body-strong:
    fontFamily: "\"Pretendard Variable\", Pretendard, -apple-system, BlinkMacSystemFont, \"Segoe UI\", \"Malgun Gothic\", \"Noto Sans KR\", sans-serif"
    fontSize: "1rem"
    fontWeight: 500
    lineHeight: 1.45
  price:
    fontFamily: "\"Pretendard Variable\", Pretendard, -apple-system, BlinkMacSystemFont, \"Segoe UI\", \"Malgun Gothic\", \"Noto Sans KR\", sans-serif"
    fontSize: "1.0625rem"
    fontWeight: 700
    lineHeight: 1.5
    letterSpacing: "-0.01em"
  label:
    fontFamily: "\"Pretendard Variable\", Pretendard, -apple-system, BlinkMacSystemFont, \"Segoe UI\", \"Malgun Gothic\", \"Noto Sans KR\", sans-serif"
    fontSize: "0.8125rem"
    fontWeight: 400
    lineHeight: 1.5
rounded:
  sm: "2px"
spacing:
  "1": "4px"
  "2": "8px"
  "3": "12px"
  "4": "16px"
  "5": "24px"
  "6": "32px"
  "7": "48px"
  "8": "64px"
  "9": "96px"
  "10": "128px"
---

# 테스트커머스 디자인 기준

> 대표 화면(메인) 시안에서 정한 기준 — E-3 전체 화면이 따르는 문서
> 2026-12-03 사용자 반려(색 받침 견본 판)로 방향 교체 · 지금 방향은 사용자 확정 전

## 1. 방향

- 한 줄: 사진이 먼저 보이는 모노톤 편집숍
- 화면의 색은 사진이 담당 — 바탕 흰색 · 글자 먹색 · 구분은 1px 옅은 선과 여백
- 위계는 글자 크기와 굵기 네 단계(700 · 600 · 500 · 400)와 여백으로 구성
- 강조는 반전(먹색 바탕 + 흰 글자) 하나 — 「품절」 꼬리표 · 버튼의 올림 상태

## 2. 색

| 역할 | 토큰 | 값 | 쓰는 곳 |
|---|---|---|---|
| 바탕 | `--color-bg` | #ffffff | 화면 전체 |
| 가라앉은 바탕 | `--color-bg-sunk` | #faf9f7 | 바닥 |
| 채움 | `--color-fill` | #f4f3f0 | 사진 받침 · 상태 시안 판 |
| 선 | `--color-line` | #eceae6 | 머리 · 바닥 경계 |
| 글자 | `--color-text` | #181715 | 본문 · 제목 · 가격 |
| 보조 글자 | `--color-text-sub` | #6b6862 | 카테고리 · 안내 · 바닥(흰 바탕 대비 5.4:1) |
| 메인 비주얼 글 판 | `--sand-100` · `--stone-100` · `--navy-800` | 장마다 하나 | 그 장의 사진에서 고른 낮은 채도 |
| 위험 | `--color-danger` · `--color-danger-soft` | #b3261e · #fbf0ef | 공통 오류 띠의 아이콘과 바탕 |

- 카테고리 색 · 브랜드 포인트 색 미사용 — 브랜드 색이 정해지면 반전 색(`--color-strong`) 한 곳만 교체
- `--color-text-quiet`(#8a867e)는 흰 바탕 대비 3.5:1 — 장식과 큰 글자 전용

## 3. 서체

- Pretendard 한 가지 — 숫자는 고정 폭 숫자(`tabular-nums`)
- 메인 비주얼 문구 52px / 700 / 자간 -0.03em → 구역 제목 28px / 700 → 상품명 16px / 500 → 가격 17px / 700 → 카테고리 13px / 400
- 본문 자간 0 · 큰 표제만 음수 자간

## 4. 구성 · 여백

- 본문 폭 최대 1320px · 좌우 여백 40px(880px 이하 20px)
- 머리 76px(한 줄: 워드마크 · 카테고리 · 검색 · 내 메뉴) → 메인 비주얼 640px(화면 폭 전체 · 최대 1600px) → 96px → 추천 상품 → 128px → 바닥
- 1440 × 900 첫 화면 = 머리 + 메인 비주얼 + 추천 상품의 제목과 사진 윗부분 — 사진이 화면의 절반 이상을 차지하는 구성
- 추천 상품 격자 4칸(간격 가로 24 · 세로 56) · 700px 이하 2칸

## 5. 컴포넌트

| 컴포넌트 | 규칙 |
|---|---|
| 머리 | 흰 바탕 · 아래 1px 선 · 위에 붙어 따라옴. 검색은 밑줄 한 줄짜리 칸 모양의 링크 |
| 메인 비주얼 | 화면 폭 전체에 글 판(5) + 사진(8) 두 칸 — 글 판의 왼쪽 끝은 본문 폭의 왼쪽 끝과 정렬. 글 판 = 카테고리 → 문구 두 줄 → 보조 문구 → 「보러 가기」. 아래 순서 막대가 5초 동안 차오르고 다 차면 다음 장. 사진이 실패하면 글 판과 받침 색만 남음 |
| 상품 카드 | 1:1 사진 → 카테고리 → 상품명(두 줄까지) → 가격. 가격 줄은 칸마다 같은 높이 |
| 품절 꼬리표 | 상품명 앞 반전 꼬리표 · 사진은 무채색 + 옅게 · 가격은 보조 글자색 |
| 공통 오류 띠 | 옅은 붉은 바탕 전체 + 선 아이콘 + 「다시 시도」 테두리 버튼 — 한쪽 색 띠 미사용 |
| 버튼 | 1px 먹색 테두리 · 올리면 반전 · 높이 44px |

## 6. 사진

- 메인 비주얼: 가로형 3:2 이상 · 권장 1920 × 1280 — 화면에는 886 × 640(1440 기준)으로 잘려 보임, 700px 이하 3:2
- 상품: 1:1 권장 1200 × 1200 — 흰 배경 누끼 사진은 회색 받침과 곱하기 혼합(`card__photo--cut`)
- 초점: `<img style="--focus: 가로% 세로%">`로 잘리는 위치 지정
- 지금 들어 있는 11장은 시안용 대체 사진 — 출처 `assets/img/CREDITS.md`

## 7. 모션

- 메인 비주얼: 0.52초 겹쳐 바뀜 · 사진은 7초 동안 104.5% → 100% · 순서 막대 5초
- 카드: 올리면 사진 104% · 이름 밑줄 / 화살표 4px 이동
- 동작 줄이기 설정: 전환 효과 제거 · 자동 전환은 멈춘 채 시작

## 8. 좁은 폭

- 1100px 이하: 내 메뉴 글자 숨김(아이콘) · 검색 칸 200px
- 880px 이하: 머리 두 줄(워드마크 + 아이콘 / 카테고리) · 누르는 영역 44px
- 700px 이하: 메인 비주얼 사진 위 + 글 판 아래 · 상품 2칸

## 9. 하지 않는 것

- 사진 자리를 빈 칸 · 색 칸으로 두기, 자리 표시 글자(「예시 문구」 · 「상품 사진 1:1」) 노출
- 색 테두리 · 색 받침 · 한쪽 색 띠로 만드는 강조, 카테고리마다 다른 색
- 그라데이션 글자 · 유리 효과 · 그림자로 띄운 카드 · 이모지 아이콘
- 검은 구분선
