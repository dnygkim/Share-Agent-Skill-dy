# 플로우차트(Mermaid) 작성 규칙

> 원본 가이드의 플로우차트 규칙을 이 리포에서 오프라인으로 쓸 수 있게 정리한 것이다.
> 서버 토큰이 있으면 `fetch_guide.py`가 서버 최신본을 우선 사용한다.

`SKILL.md` §3 PRD 모드 **Step 2.5(Mermaid 프리뷰)** 에서 이 규칙으로 작성한 뒤 사용자 승인을 받는다.
승인된 Mermaid는 PRD §3 본문에 **그대로** 들어간다 — 본문 작성 때 다시 그리지 않는다.

방향은 `flowchart TD`(위→아래)를 기본으로 한다.

---

## 1. 도형 — 기본 6가지 + 보조 2가지

| 도형 | Mermaid | 용도 | 예시 |
|---|---|---|---|
| 시작/종료 | `([텍스트])` | 플로우의 시작과 끝 | "로그인 페이지 진입", "완료" |
| 처리/작업 | `[텍스트]` | 일반 처리 단계 | "ID/PW 입력", "토큰 발급" |
| 조건 분기 | `{텍스트}` | Yes/No 판단 | "입력값 유효?", "인증 성공?" |
| 서브 프로세스 | `[[텍스트]]` | 별도로 분리되는 하위 프로세스 | "본인인증 프로세스" |
| 데이터 입출력 | `[/텍스트/]` | 사용자 입력 또는 API 응답 | "사용자 정보 입력", "API 응답" |
| 외부 시스템 | `((텍스트))` | 외부 API·시스템 호출 | "PG사 결제 요청", "카카오 OAuth" |
| (보조) 데이터 저장소 | `[(텍스트)]` | DB · 저장소에 읽고 쓰는 것을 따로 보여 줄 때 | "주문 DB", "회원 DB" |
| (보조) 알림 발송 | `[텍스트]` + `class N mail` | 메일 · 문자 · 푸시 발송 | "주문 완료 알림톡" |

## 2. 화살표

| 화살표 | Mermaid | 용도 |
|---|---|---|
| 실선 | `-->` | 일반 흐름 |
| 점선 | `-.->` | 비동기·선택적 흐름 |
| 라벨 | `-->|Yes|` · `-->|No|` | 조건 분기 결과 (**필수 표기**) |

## 3. 색상 — 플로우차트 템플릿 기준

> 2026-12-01 사용자 지시 「Flowchart는 아래 스타일을 기준으로 추출」 — Figma Community 「Flowchart Template」(muak.design)의
> Light 스타일 값이다. Mermaid 미리보기와 Figma 결과가 같은 색으로 나온다.

| 구실 | 클래스 | 채움 | 선 | 비고 |
|---|---|---|---|---|
| 시작 | `start` | `#3A3D87` | 없음 | 흰 글자 굵게 |
| 종료(정상) | `finish` | `#30C687` | 없음 | 흰 글자 굵게 · 그 플로우의 목적을 이룬 끝 |
| 종료(이탈) | `exit` | `#6C6D8F` | 없음 | 흰 글자 굵게 · 취소 · 불가 · 이동으로 끝남 |
| 화면 · 처리 (하위 프로세스 포함) | `step` | `#FCF6EA` | `#DB9730` | |
| 조건 분기 | `decision` | `#F5EFF5` | `#856285` | |
| 입력 · 출력 | `io` | `#F0F7FF` | `#3A3D87` | |
| 데이터 저장소 | `db` | `#FFFBE4` | `#E5C105` | |
| 외부 시스템 | `ext` | `#F6F3FF` | `#888DFF` | |
| 알림 발송 | `mail` | `#E7FFF5` | `#30C687` 점선 | |
| 오류 · 예외 | `error` | `#FFF1F1` | `#FF6E6E` | |
| 방어설계 보강 `[추가]` | `add` | (구실 색 그대로) | 점선 | 구실 클래스와 함께 붙인다 |
| 가정 `[추정]` | `guess` | `#F7F7FA` | `#A1A2BB` 점선 | |

- 선 — 기본 `#A1A2BB`, `Yes` `#30C687`, `No` `#FF6E6E`, 그 밖의 조건 이름 `#FA9E13`, 점선(선택 · 이탈) `#888DFF`.
  Mermaid에서는 기본 선 색으로 두고, Figma로 보낼 때 선 이름을 보고 칠한다(이름표는 선 가운데 색 칩).
- 아래 묶음을 Mermaid 끝에 붙이고 `class 노드,노드 클래스`로 칠한다. 쓰지 않는 줄은 지워도 된다.

```
  classDef start fill:#3A3D87,stroke:#3A3D87,color:#FFFFFF
  classDef finish fill:#30C687,stroke:#30C687,color:#FFFFFF
  classDef exit fill:#6C6D8F,stroke:#6C6D8F,color:#FFFFFF
  classDef step fill:#FCF6EA,stroke:#DB9730,color:#444444
  classDef decision fill:#F5EFF5,stroke:#856285,color:#444444
  classDef io fill:#F0F7FF,stroke:#3A3D87,color:#444444
  classDef db fill:#FFFBE4,stroke:#E5C105,color:#444444
  classDef ext fill:#F6F3FF,stroke:#888DFF,color:#444444
  classDef mail fill:#E7FFF5,stroke:#30C687,color:#444444,stroke-dasharray:16 6
  classDef error fill:#FFF1F1,stroke:#FF6E6E,color:#444444
  classDef add stroke-dasharray:16 6,stroke-width:2px
  classDef guess fill:#F7F7FA,stroke:#A1A2BB,color:#7A7B94,stroke-dasharray:16 6
```

## 4. 작성 원칙 7가지

1. **흐름 방향 통일** — 위→아래 또는 왼쪽→오른쪽. 한 플로우 안에서 방향을 섞지 않는다.
2. **1도형 1동작** — 한 도형에 동작 하나만. (O: "입력" → "검증" / X: "입력 후 검증")
3. **분기 라벨 필수** — 마름모에서 나가는 모든 화살표에 Yes/No 또는 조건값을 표기한다.
4. **열린 끝 금지** — 모든 경로는 반드시 종료 도형으로 끝난다. 화살표만 남는 상태는 안 된다.
5. **교차 금지** — 화살표가 다른 도형을 가로지르지 않게 우회시킨다.
6. **서브 프로세스 분리** — 서브 프로세스로 표시한 단위는 별도 플로우차트로 분리한다.
7. **외부 연동 구분** — PG사·OAuth·외부 API 호출은 외부 시스템 도형으로 명확히 구분한다.

## 5. 프리뷰 형식

작성한 Mermaid를 아래 형식으로 보여주고 승인을 받는다. 승인 전에는 PRD 본문 작성으로 넘어가지 않는다.

```
[{기능ID} 플로우 초안]

```mermaid
flowchart TD
  ...
```

OK신가요? 수정사항 있으면 말씀해주세요.
```

수정 요청이 오면 **Mermaid만 고쳐서 다시 보여준다**(반복). 본문을 먼저 쓰지 않는다.
