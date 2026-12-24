# global-house-style — HTML 하우스 스타일 · 전역 규칙 정본

별도 요청이 없을 때 모든 HTML 산출물(분석서 · 리포트 · PRD · 제안 덱)에 쓰는 하우스 스타일과, 모든 세션에 걸리는 전역 규칙(문체 · 파일명 등)의 Git 정본 사본. 실제 적용 위치는 `~/.claude/`

## 한눈에 보기

| <div align="center"><sub>항목</sub></div> | <sub>내용</sub> |
|:---|:---:|
| <sub>**목적**</sub> | <sub>일반 대화 · 하네스 · 스킬의 HTML 산출물 모양을 하나로 통일(2026.08.27) + 전역 규칙을 여러 PC에서 같게 유지</sub> |
| <sub>**정체**</sub> | <sub>하네스 아님 — `~/.claude/house-style/` · `~/.claude/CLAUDE.md`의 사본을 버전관리하는 폴더. 이 폴더 자체의 실행 기능 부재</sub> |
| <sub>**적용 범위**</sub> | <sub>HTML 산출물 전부(문서형 · 슬라이드형). pptx · xlsx · docx는 각 스킬 규격 사용</sub> |
| <sub>**스타일**</sub> | <sub>warm paper(`#F1EDE5`) + near-black ink 2톤 · Pretendard / Paperlogy · 강조는 색 대신 반전(ink 바탕 + paper 글자) · 어절 단위 줄바꿈 · A4 인쇄 대응</sub> |
| <sub>**컬러 3종**</sub> | <sub>Primary(토프바 · 반전 블록 · 강조선) · Secondary(주의 · 미확정 표시) · Default(바탕 · 선 · 보조 글자) 역할 토큰 — 하네스 · 스킬은 추출 직전 컬러 질문 1회, 기본 렌더는 2톤 그대로</sub> |
| <sub>**설치**</sub> | <sub>원본 리포 `bash install-global.sh` · 공유 리포 `bash share/update.sh` — 아래 「설치」</sub> |
| <sub>**기준본**</sub> | <sub>`A세무법인-업무 AI 플래너_권한정책매트릭스_초안(260810).html` (토프바 + LNB + 표지 + 목차 + 섹션 + footer)</sub> |

## 이렇게 요청

| <div align="center"><sub>상황</sub></div> | <sub>요청 예시</sub> | <sub>나오는 것</sub> |
|:---|:---:|:---:|
| <sub>일반 대화에서 문서형 HTML</sub> | <sub>`이 분석 내용 HTML 리포트로 정리해줘`</sub> | <sub>문서형 골격 하우스 스타일 단일 HTML — 확인 질문 없이 기본 적용</sub> |
| <sub>하네스 · 스킬의 HTML 추출</sub> | <sub>컬러 질문(Primary · Secondary · Default)에 `기본으로` · `네` · `알아서`</sub> | <sub>하우스 스타일 — 무응답 · 일괄 진행이어도 같은 기본 양식</sub> |
| <sub>고객사 CI 컬러 적용</sub> | <sub>`CI 적용해줘` · `Primary #0050AA로 뽑아줘` · `Primary CI, Secondary #F5A200, Default 기본`</sub> | <sub>§2b 오버라이드 — Primary · Secondary 포인트 + Default 바탕 · 선 · 보조 글자색(기본이면 Primary 계열 저채도 중립색)</sub> |
| <sub>수치 · 일정 시각화</sub> | <sub>`그래프로 표현해줘`</sub> | <sub>§23 막대 · 마일스톤(D-day) 그래프 + 같은 수치 표</sub> |
| <sub>출처가 있는 리서치 문서</sub> | <sub>`출처 링크 걸어줘`(리서치 산출물은 기본 적용)</sub> | <sub>§22 `a.ext` — 항목 타이틀 · 구절에 외부링크, hover 반전 · 끝 아이콘</sub> |

## 진행 단계 (HTML 산출물이 만들어지는 순서)

```
① 골격 선택 → ② 정본 CSS 인라인 → ③ 고정 영역 그대로 → ④ 콘텐츠 컴포넌트 선택 → ⑤ 컬러 질문 → ⑥ 수정 이력 기록
```

| <div align="center"><sub>단계</sub></div> | <sub>하는 일</sub> | <sub>사용자 할 일</sub> | <sub>결과물</sub> |
|:---|:---:|:---:|:---:|
| <sub>① 골격 선택</sub> | <sub>산출물 성격에 맞춰 문서형(롱스크롤 + A4) · 슬라이드형(덱) 중 하나</sub> | <sub>—</sub> | <sub>골격 파일</sub> |
| <sub>② 정본 CSS 인라인</sub> | <sub>`house-style.css` 전문을 `<style>`에 그대로 삽입 — 외부 `.css` 링크 금지(자기완결 단일 파일)</sub> | <sub>—</sub> | <sub>단일 HTML</sub> |
| <sub>③ 고정 영역</sub> | <sub>GNB(토프바) · LNB · 표지 · 목차 · footer 구조와 스타일 그대로 사용</sub> | <sub>—</sub> | <sub>공통 틀</sub> |
| <sub>④ 콘텐츠 선택</sub> | <sub>「콘텐츠 컴포넌트 팔레트」에서 내용 성격에 맞는 것만 골라 조합 — 팔레트 통째 나열 금지, 섹션마다 조합 상이 가능</sub> | <sub>—</sub> | <sub>섹션 본문</sub> |
| <sub>⑤ 컬러 질문</sub> | <sub>하네스 · 스킬 세션은 추출 직전 Primary · Secondary · Default 3색을 한 질문으로 1회 확인 — 색마다 기본 · HEX · CI 중 하나, 무응답은 기본</sub> | <sub>**3색 답변**</sub> | <sub>확정 컬러</sub> |
| <sub>⑥ 수정 이력</sub> | <sub>갱신 · 배포 때마다 `<head>`의 `<meta name="revision">` 날짜 갱신 + 수정 이력 주석 맨 위에 한 줄 추가</sub> | <sub>—</sub> | <sub>메타정보</sub> |

## 컬러 질문 단계 (⑤)

질문 1회 — 「HTML 컬러 3종을 확인합니다 — Primary(토프바 · 반전 블록 · 강조선) · Secondary(주의 · 미확정 표시) · Default(바탕 · 선 · 보조 글자). 각각 HEX · CI · 기본 중 하나로 답해 주세요. 전부 기본이면 「기본으로」」

| <div align="center"><sub>답</sub></div> | <sub>Primary</sub> | <sub>Secondary</sub> | <sub>Default</sub> |
|:---|:---:|:---:|:---:|
| <sub>**기본** (`기본으로` · `네` · `알아서` · 무응답)</sub> | <sub>ink `#14130F`</sub> | <sub>Primary가 기본이면 웜 브라운 `#7A4A2C`, 아니면 Primary와 같은 값</sub> | <sub>Primary가 기본이면 웜 페이퍼 `#F1EDE5` 계열, 아니면 Primary 계열 저채도 중립</sub> |
| <sub>**HEX**</sub> | <sub>그 값</sub> | <sub>그 값</sub> | <sub>그 값이 바탕, 선 · 보조 글자는 같은 계열 파생</sub> |
| <sub>**CI**</sub> | <sub>고객사 로고 · 대표 사이트 실측 메인색</sub> | <sub>브랜드 보조색 실측값</sub> | <sub>사이트 그레이 팔레트, 없으면 Primary 계열 저채도 중립</sub> |

- 토큰: Primary `--primary`(컴포넌트가 읽는 이름 = `--accent`) · Secondary `--secondary`(= `--warn`) · Default `--paper` · `--paper-2` · `--line` · `--line-2` · `--ink-2` · `--ink-3` — 값 넣는 자리는 `house-style.css` §2b 블록 · `base_template_doc.html` 「컬러 3종」
- 반전 블록 · 강조선 · 반전 글자는 토큰 연동 — 선택자별 덮기 불필요(이전 웜 rgba 10곳 덮기는 `--on-primary-rgb` · `--paper-rgb` 두 줄로 대체)
- 색 조건: Primary는 흰 글자 대비 4.5:1 이상의 짙은 색(밝은 브랜드색은 Secondary로) · Secondary는 주의 · 미확정 표시에만 · 본문 `--ink`는 거의 검정 유지
- 하네스 상시 지시 우선 — `agent/proposal`은 고객사 로고 Primary를 질문 안 제안값으로 제시
- 일반 대화는 질문 없이 기본, 사용자가 색을 먼저 지정한 경우에만 같은 표로 해석

## 산출물 골격 2종

| <div align="center"><sub>골격</sub></div> | <sub>파일</sub> | <sub>쓰는 곳</sub> |
|:---|:---:|:---:|
| <sub>문서형 (롱스크롤 + A4 인쇄)</sub> | <sub>`base_template_doc.html`</sub> | <sub>일반 대화 리포트 · `agent/proposal` 견적 트랙 공수산정 · 기초 PRD · `agent/proposal` 제안 트랙 S1 분석 보고서(문서형 기반 `../agent/proposal/template/rfp_report_template.html`)</sub> |
| <sub>슬라이드형 (덱)</sub> | <sub>`../agent/proposal/template/base_template.html`</sub> | <sub>`agent/proposal` · `skills/proposal-slide-builder`</sub> |

- 슬라이드형은 정본의 §1 서체 · §2 토큰만 복제(`../agent/proposal/template/slide-tokens.css`)하고 슬라이드 전용 규칙은 자기 `<style>`에 보관
- **값을 바꿀 곳은 언제나 정본 `house-style.css` 하나** — 앵커 `scroll-margin-top` · LNB sticky 위치도 정본이 처리, 산출물에서 덧대기 금지

## house-style.css 구성

| <div align="center"><sub>§</sub></div> | <sub>내용</sub> | <sub>비고</sub> |
|:---|:---:|:---:|
| <sub>1 · 2 · 2b</sub> | <sub>서체 · 토큰(컬러 3종 Primary · Secondary · Default) · 컬러 오버라이드</sub> | <sub>기본이 아닌 답일 때만 §2b로</sub> |
| <sub>3 ~ 9</sub> | <sub>리셋 · 본문 · 토프바 · LNB 레이아웃 · 표지 · 목차 · 섹션 · 콘셉트 문장 — 표지 · 목차 · 섹션 첫머리는 매거진 타이틀(강조선 · 번호 머리글 · 큰 제목 · 오른쪽 단 거버닝 + 근거 불릿)</sub> | <sub>고정 영역</sub> |
| <sub>10 ~ 17</sub> | <sub>표 · 진단 박스 · 루프 / 플로우 도식 · 계층 트리(IA) · 모듈 · 노트 · 등급 목록 · 마무리 · mermaid</sub> | <sub>콘텐츠 팔레트</sub> |
| <sub>18 · 19</sub> | <sub>반응형 · A4 인쇄</sub> | <sub>공통</sub> |
| <sub>20 · 21</sub> | <sub>요약 스탯(큰 숫자 · 헤어라인 열) · 간트 / 타임라인</sub> | <sub>수치 리포트 확장</sub> |
| <sub>22</sub> | <sub>출처 · 고유명사 외부링크 `a.ext`</sub> | <sub>리서치 · 분석 문서</sub> |
| <sub>23</sub> | <sub>막대 · 마일스톤 그래프(`.hbars` · `.cols` · `.ms` · 간트 마감 표시)</sub> | <sub>리서치 · 분석 문서</sub> |

## 전역 규칙 (CLAUDE.md)

`CLAUDE.md` = `~/.claude/CLAUDE.md` 사본. 별도 요청이 없으면 모든 세션에 적용

| <div align="center"><sub>규칙</sub></div> | <sub>요지</sub> |
|:---|:---:|
| <sub>언어 · 메모리 갱신 · 완료 보고 전 검증 · 환경 기본값</sub> | <sub>완료 보고 · 진행 상황까지 한국어(코드 · 명령어 · 식별자만 원문), 「작업완료」 때 메모리 갱신 4단계, 시각 작업은 영향받은 화면을 렌더링해 확인한 뒤 완료 보고, 커밋은 이번 세션 변경분만</sub> |
| <sub>HTML 산출물 하우스 스타일</sub> | <sub>위 골격 · 토큰 기본 적용, 콘텐츠 컴포넌트는 내용에 맞춰 선택, 하네스 · 스킬은 추출 직전 컬러 질문(Primary · Secondary · Default), 클라이언트 CI는 옵트인(CI를 얹으면 콘텐츠 영역도 CI 톤)</sub> |
| <sub>거버닝 메시지 문체</sub> | <sub>장표 · 섹션 헤드라인 = 20~30자 짧은 상태 묘사, 수치는 본문으로, 본문은 명사형 종결(ㅁ 어미 금지) · 어절 단위 줄바꿈 · 출처 외부링크</sub> |
| <sub>산출물 파일명</sub> | <sub>공식 `프로젝트코드-단계코드-문서명-버전-작성일자` · 업무 `업무명-문서명-버전-작성일자`, 버전 v0.1~v0.8 작성 · v0.9 PM 검토 · v1.0 고객 확정</sub> |
| <sub>자동화 창은 서브모니터로</sub> | <sub>브라우저 · 앱 자동화 창은 주 모니터를 가리지 않게 서브모니터 새 창에서 진행</sub> |
| <sub>HTML 수정 이력 메타정보</sub> | <sub>HTML 갱신 · 배포 때마다 `<head>`에 수정 페이지 · 내역 한 줄 기록</sub> |
| <sub>디자인 작업 = 같이 성장</sub> | <sub>화면 시안 · 대시보드 · 디자인 시스템 · Figma · HTML 목업 작업은 착수 때 디자인 플레이북 · 프로젝트 디자인 md 먼저, 지적 · 결정 · 확정값은 작업 중 기록</sub> |
| <sub>구글 드라이브 찾기 = 색인 먼저</sub> | <sub>드라이브 파일 · 폴더 위치 질문은 이름 색인 도구로 전체 경로 제시 — 도구 없는 환경(다른 PC · 클라우드 세션)은 커넥터 검색</sub> |
| <sub>브라우저 = ego lite 기본</sub> | <sub>브라우저 작업은 ego lite 새 스페이스에서 진행 · 끝나면 작업 탭 정리, 예비 도구 = Handlus · claude-in-chrome(설치 안 됨 · 실행 실패 · 사용자 지목 때)</sub> |
| <sub>하위 에이전트 자동 분담</sub> | <sub>서로 기다리지 않는 작업 4건 이상 · 여러 파일 조사 · 중요한 산출물의 독립 검토는 하위 에이전트 2~5개에 나눠 동시 진행, 승인 질문 · 푸시 · 삭제는 메인 세션이 직접</sub> |

## 설치

| <div align="center"><sub>리포</sub></div> | <sub>명령</sub> | <sub>하는 일</sub> |
|:---|:---:|:---:|
| <sub>원본 `dykim-claude-agents-skills`</sub> | <sub>`bash install-global.sh`</sub> | <sub>`house-style.css` · `base_template_doc.html` → `~/.claude/house-style/`, `CLAUDE.md` → `~/.claude/CLAUDE.md`(내용이 다르면 `.bak-날짜시각` 백업 후 교체), 스킬 · 메모리도 함께</sub> |
| <sub>공유 `Share-Agent-Skill-dy`</sub> | <sub>`bash share/update.sh`</sub> | <sub>같은 두 파일 + `CLAUDE.md` → `~/.claude/house-style/global-rules.md`, 기존 `~/.claude/CLAUDE.md` 끝에 불러오기 한 줄만 추가</sub> |

- Windows는 Git Bash에서 실행
- 손 설치: `house-style.css` · `base_template_doc.html`을 `~/.claude/house-style/`에 복사 → `CLAUDE.md` 내용을 `~/.claude/CLAUDE.md`에 반영(파일이 없으면 복사, 있으면 병합 — 전역 파일에 다른 개인 규칙 공존 가능)
- 설치 후에는 어느 프로젝트 폴더에서 Claude Code를 열어도 적용, 새로 여는 세션부터 반영

## 동기화 규칙

- `~/.claude/house-style/*` · `~/.claude/CLAUDE.md`를 고치면 **이 폴더에도 같은 내용 반영 후 커밋** — 로컬만 고치면 백업이 낡은 상태로 남음
- 산출물이 어긋나면 산출물이 아니라 정본(`house-style.css`)을 수정

## 하네스 · 스킬과의 관계

2026.08.27부터 하네스 · 스킬이 모두 이 정본을 공유. 하네스별 자체 팔레트(제안서 CI 5색 · PRD `--brand` 그라데이션 대시보드)는 은퇴

| <div align="center"><sub>대상</sub></div> | <sub>골격</sub> | <sub>스타일 규약 위치</sub> |
|:---|:---:|:---:|
| <sub>일반 대화</sub> | <sub>문서형</sub> | <sub>`~/.claude/CLAUDE.md`</sub> |
| <sub>`agent/proposal` 견적 트랙</sub> | <sub>문서형</sub> | <sub>`agent/proposal/agents/builder.md` 「렌더 2경로」 · `references/report-spec.md` §1-2 · 타입 D는 `references/rrd-spec.md`</sub> |
| <sub>`agent/proposal`</sub> | <sub>슬라이드형 + 문서형(S1 보고서)</sub> | <sub>`agent/proposal/references/design-system.md` §2 · `CLAUDE.md` ③ — 고객사 로고 Primary 컬러 기본 적용(이 하네스의 상시 지시)</sub> |
| <sub>`skills/proposal-slide-builder`</sub> | <sub>슬라이드형</sub> | <sub>`SKILL.md` 3 · `references/design-system.md` §2</sub> |

- **HTML이 아닌 산출물은 대상 외** — pptx(`deckslide-design-guideline` · `weekly-report`) · xlsx(`wbs-generator` · `requirements-generator` · `meeting-minutes` · `ia-builder`) · docx는 각자 규격
- 코드 스니펫 · 웹앱 UI 프로토타입 · 랜딩페이지 · 포스터처럼 문서가 아닌 산출물은 강제하지 않고 방향 확인

## 구성

```
global-house-style/
├── CLAUDE.md               전역 규칙 — ~/.claude/CLAUDE.md 와 같은 내용
├── house-style.css         스타일 정본 (§1~19 공통 · §20~23 확장: 요약 스탯 · 간트 · 외부링크 · 그래프)
├── base_template_doc.html  문서형 골격 + 「콘텐츠 컴포넌트 팔레트」 견본
└── README.md               이 문서
```

## 릴리즈노트

| <div align="center"><sub>요약내용</sub><img width="1" height="1"></div> | <sub>업데이트 일자</sub><img width="1" height="1"> | <sub>소유자</sub><img width="45" height="1"> |
|:---|:---:|:---:|
| <sub>README 전역 규칙 표 최신화 — 6종 → 11종, `CLAUDE.md`에 먼저 들어간 규칙 5종 반영: 언어 · 메모리 갱신 · 완료 보고 전 검증 · 환경 기본값(2026.12.03) · 디자인 작업 = 같이 성장(2026.11.25) · 구글 드라이브 찾기 = 색인 먼저(2026.12.03) · 브라우저 = ego lite 기본(2026.12.09) · 하위 에이전트 자동 분담(2026.12.23), 단이 절 사용자 호칭(2026.12.10) 반영</sub> | <sub>2026.12.24</sub> | <sub>김단영</sub> |
| <sub>매거진 타이틀 — 토프바 · LNB · 맨위로 버튼은 그대로, 표지(머리글 줄 · 큰 제목 · 도입문 · 칸 나눈 정보 줄) · 목차(큰 제목 · 번호 열 · 헤어라인 행) · 섹션 첫머리(강조선 · Primary 번호 머리글 · 큰 제목 · 오른쪽 단 거버닝) · 소제목 헤어라인 · 요약 스탯 큰 숫자 신설. 거버닝 근거는 「·」로 잇지 않고 불릿(`ul.sub`), 장(PART)으로 나눈 문서는 계층 번호(1-1 · §1-4) · 참조 줄바꿈 방지(`span.nw`) 추가</sub> | <sub>2026.11.26</sub> | <sub>김단영</sub> |
| <sub>컬러 질문 단계 신설 — 하네스 · 스킬 추출 직전 Primary · Secondary · Default 3색을 한 질문으로 확인(기존 「기본 스타일로 추출할까요?」 대체), 답 해석 표 · 색 조건을 전역 규칙에 추가. `house-style.css` §2에 역할 토큰 `--primary` · `--secondary` · `--on-primary-rgb` · `--paper-rgb` 추가, 반전 블록 · 강조선을 `--accent`로 연결해 토큰만 바꾸면 따라오는 구조(웜 rgba 10곳 덮기 대체 · 기본 렌더 동일), `base_template_doc.html`에 「컬러 3종」 자리 추가</sub> | <sub>2026.11.16</sub> | <sub>김단영</sub> |
| <sub>README 전면 개편 — 목적 · 넣는 것 · 산출물 형태 · 요청 예시 · 진행 단계 순으로 재구성, 릴리즈노트 맨 아래로 이동</sub> | <sub>2026.11.13</sub> | <sub>김단영</sub> |
| <sub>막대 · 마일스톤 그래프 컴포넌트 추가(`house-style.css` §23) — 수치 비교 `.hbars` · 시점 추이 `.cols` · 발주 일정 D-day `.ms` · 간트 마감 표시 `.gbar.mk`. 계열 하나 · 강조 막대만 `.key`(CI 문서는 포인트 색) · 같은 수치는 표로도 남김 · 인쇄 시 막대 색 유지. `base_template_doc.html` 팔레트에 견본 추가 — 2026.11.11 「그래프로 표현」 지시, A자산운용 ETF 플랫폼 RFP 분석 v0.3에 첫 적용</sub> | <sub>2026.11.11</sub> | <sub>김단영</sub> |
| <sub>외부링크 아이콘을 블랙 라인(투명도 제거)으로 변경하고, 본문 고유명사(사이트 · 서비스 · 기관 · 도구)도 같은 `a.ext`로 연결하는 규칙을 `house-style.css` §22에 명시 — 2026.11.10 지시, `~/.claude/house-style/` 사본과 동일 유지</sub> | <sub>2026.11.10</sub> | <sub>김단영</sub> |
| <sub>전역 규칙 3종 동기화 — 산출물 파일명 원문 대조 보강(단계코드 · 문서번호 · 확정본 보존 · 개정이력 · 적용 제외)·자동화 창은 서브모니터로·HTML 산출물 수정 이력 메타정보(모두 2026.10.28 지시). Windows PC `~/.claude/CLAUDE.md` 기준 반영</sub> | <sub>2026.11.06</sub> | <sub>김단영</sub> |
| <sub>출처 외부링크 규칙 추가 — 리서치·분석 문서는 출처 URL을 항목 타이틀(1건)·해당 구절(2건 이상)에 직접 연결. `house-style.css` §22 `a.ext`(옅은 밑줄 · 끝 외부링크 아이콘 · hover 반전 · 인쇄 시 아이콘 숨김) · `.src-tag`, `base_template_doc.html` 팔레트 · 출처 표 예시, 전역 규칙 「출처 외부링크」 절 — A손보 RFP 분석 보고서에서 확정</sub> | <sub>2026.10.19</sub> | <sub>김단영</sub> |
| <sub>전역 규칙 3종 동기화 — 거버닝 메시지 문체(2026.09.11)·어절 단위 줄바꿈(2026.09.17)·산출물 파일명 두 트랙(2026.10.01). `house-style.css` §3 `word-break:keep-all`·제목 `text-wrap:balance` 반영 — 8/27 이후 `~/.claude/` 에만 있던 변경분</sub> | <sub>2026.10.09</sub> | <sub>김단영</sub> |
| <sub>확인 생략 시 폴백 명문화 — 스타일 확인 질문 없이 진행되면(무응답·일괄 진행·비대화형) 하네스/스킬에 정의된 기본 양식으로 작성, 임의 스타일·보류 금지</sub> | <sub>2026.08.27</sub> | <sub>김단영</sub> |
| <sub>HTML 기본 스타일 전면 통일 — `agent/proposal`(슬라이드형)·`agent/prd`(문서형)·`proposal-slide-builder` 가 이 정본을 공유. 자체 팔레트(CI 5색·`--brand` 대시보드) 은퇴 · CI 옵트인 · 하네스는 추출 전 기본 스타일 확인</sub> | <sub>2026.08.27</sub> | <sub>김단영</sub> |
| <sub>LNB 상단 정렬(`margin-top:0`)·앵커 목적지 보정(`[id]{scroll-margin-top}`)·목차 `#s0` 목적지 신설 — A협회 RFI 분석서에서 손으로 덧댄 보정을 정본으로 흡수</sub> | <sub>2026.08.27</sub> | <sub>김단영</sub> |
| <sub>최초 등록 — `~/.claude/house-style/` + `~/.claude/CLAUDE.md`의 Git 백업/정본</sub> | <sub>2026.08.20</sub> | <sub>김단영</sub> |

