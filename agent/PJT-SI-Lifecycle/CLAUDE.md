# 화면설계 에이전트 (PRD → SB 화면설계서)

이 폴더는 **PC/모바일 B2C 웹사이트의 PRD(명세서)와 SB(화면설계서·와이어프레임)** 를 생성·수정하는 에이전트 하네스다. 이 폴더에서 Claude Code를 열면 이 파일이 자동 로딩된다. (모든 경로는 이 폴더 기준 상대경로.)

## 정본은 SKILL.md

동작 규칙 전체가 **`SKILL.md`** 에 있다. 요청을 받으면 먼저 `SKILL.md`를 읽고 그 절차를 그대로 따른다. 이 파일은 진입 안내일 뿐 규칙을 중복해서 적지 않는다.

## 요청은 자연어로 받는다 — 단계와 스킬을 먼저 제시한다

사용자가 단계 이름을 정확히 말하지 않아도 맥락으로 단계(A ~ H)를 고른다("화면코드 생성" → D-2 · "디자인 시안 추출해줘" → E-2).
해석 기준의 정본은 `rules/routing.md`이고 요약 표는 `SKILL.md` §0에 있다. 응답은 이 순서로 한다.

1. 해석한 단계와 쓰는 스킬 · 에이전트 · 도구를 한두 줄로 제시한다(「D-2 화면코드 — screen-spec-id 절차로 진행. 필요한 것: IA 엑셀」).
2. 앞 단계 산출물이 있는지 확인한다(진행 기록 · 받은 파일).
3. 산출물 형태(문서 형태 · 제작 사이즈)를 확인한다.
4. 그 단계를 실행한다.

두 단계 이상에 걸리면 순서를 제시하고, 어느 단계인지 갈리면 후보를 보여 주고 고르게 한다.

## 이 에이전트가 하는 일

| 모드 | 입력 | 산출물 |
|---|---|---|
| (0) 프로젝트 착수 | 신규 서비스 전체 정의 ("OO 서비스 기획해줘" · "처음부터 전체 진행") | A 요구사항 정의서 → B 추적형 PRD(HTML) → C 플로우차트(Mermaid + Figma) → D IA · 화면명세서 · 화면설계서(HTML + Figma) → E 디자인 → F 퍼블리싱 → G 검수 (한 흐름 · H 커뮤니케이션은 수시) |
| 단계 단독 작업 | 서비스 · 프로젝트 단위로 한 단계만 ("요구사항 정의서 만들어줘" · "화면코드 생성" · "이 IA로 화면명세서" · "TC 뽑아줘") | 그 단계 산출물 하나 — 단계 해석 `rules/routing.md` · 준비와 저장 `rules/stage-single.md` |
| E 디자인 | 디자인 방향 · 시안 · 상세 디자인이 필요할 때 — 화면설계 뒤 · PRD 뒤 · 자료 없이 바로 ("디자인 시안 만들어줘" · "이 화면설계서로 시안" · "시안 검사해줘" · "전체 화면 디자인해줘") | E-1 디자인 시안 프롬프트(방향) → E-2 대표 화면 시안 · 검사 · 시안 확정 → E-3 전체 화면 시안 HTML · 시안 보드 · `DESIGN.md` (+ Figma) · 시안 검사 리포트 — `rules/design-track.md` |
| F 퍼블리싱 | 디자인 전체 화면을 퍼블리싱할 때 ("퍼블리싱해줘" · "마크업 진행해줘" · "코딩리스트 만들어줘") | F-1 마크업 환경 확인 → F-2 화면별 퍼블리싱(정적 HTML · SCSS · JavaScript 또는 React — F-1에서 확정) → F-3 코딩리스트 HTML — `rules/publishing.md` |
| G 검수 | 문서 검수 · 테스트 설계 · 실행 · 검색 노출 점검 ("검수해줘" · "TC 뽑아줘" · "이 TC 돌려줘" · "SEO 점검해줘") | G-1 QA 검토 리포트 → G-2 테스트케이스 엑셀 → G-3 실행 결과(같은 엑셀에 기입) · HTML 리포트 · G-4 SEO · GEO 점검 리포트 — `rules/qa-track.md` · `rules/seo-geo.md` |
| H 커뮤니케이션 | 산출물 규정 · 회의록 · 정기보고 · WBS · 통합관리대장 — 어느 시점이든 ("산출물 규정 정해줘" · "회의록 작성해줘" · "주간보고서 만들어줘") | H-1 산출물 관리계획서(HTML) · H-2 회의록 엑셀 · H-3 주간보고 PPT · H-4 WBS · H-5 통합관리대장(구글 스프레드시트용 엑셀 + HTML) — `rules/communication.md` |
| (1) PRD | 기능 ID + "PRD만" | 9섹션 PRD `.md` |
| (2) SB | PRD `.md` 경로 | 화면별 SB HTML (FRD 시트 · ETRIBE 화면설계 가이드) + Figma |
| (3) 통합 | 기능 ID/이름만 | PRD → 확인 → SB |
| 부분 수정 | 기존 파일 + "수정/추가" | Edit로 직접 반영 |

**기능 ID가 없는, 완전히 새로운 서비스 요청**은 (0) 프로젝트 착수로 간다 — 아래 첫 번째
단계별 실행 표를 본다. 기능 ID가 있으면 (1)/(2)/(3) 기본 모드다.

**기본 대상은 PC/모바일 B2C 웹사이트다.** 챗봇·어드민은 그 위에 얹는 특수 분기이며, 해당 키워드가 명시된 요청일 때만 `rules/`의 문서를 읽는다 (`SKILL.md` §8).

## 작성 규칙은 어디서 오나

- `fetch_guide.py` = 리포의 `guides/` 정본을 모드별로 묶어 출력 · 네트워크 · 계정 설정 불필요 → 사용자에게 별도 설정 요구 금지
- stderr 표시 = `[INFO] 작성 규칙: {폴더 경로}`
- 사용자 알림은 fetch 출력이 비거나 `[NOT FOUND]`일 때만 · **규칙 창작 금지**

## 단계별 실행 (신규 서비스 정의 — 프로젝트 착수)

사용자가 "OO 서비스 기획해줘"처럼 **기능 ID 없이 새 서비스 자체**를 요청하면 이 순서로
진행한다. 상세 절차는 `rules/project-kickoff.md`(A ~ D) · `rules/design-track.md`(E) · `rules/publishing.md`(F) ·
`rules/qa-track.md` · `rules/seo-geo.md`(G) · `rules/communication.md`(H), 단계별 산출물 형태·ID·폴더·진행 기록은
`rules/output-contract.md`.

```
준비   Step 0   서비스명(프로젝트명)·프로젝트 코드를 묻는다   ← 답 받기 전 다음 단계 금지
                (이어서) 산출물 규정을 먼저 정할지 한 줄로 안내한다  ← 정하면 H-1 산출물 관리계획서부터, 건너뛰면 기본 규정(진행 기록에 적는다)
       Step 0.1 디바이스(PC/모바일 웹/둘 다)와 화면 대응 방식(반응형/적응형)을 확인한다  ← PRD·화면설계·디자인·퍼블리싱에 재사용
       Step 0.2 작성자명을 묻는다
       Step 0.3 A ~ D 산출물 형태를 한 표로 묻는다            ← 문서 형태(기존 규격 문서 / HTML / 내 양식) · 제작 사이즈, 기본 규격 + 샘플 제시, 답 받기 전 금지
                (이어서) SEO · GEO 적용 대상인지 묻는다                ← 대상 / 대상 제외(사유) / 나중에(미정) — 진행 기록과 PRD에 적는다 (rules/seo-geo.md §3.1)
       Step 0.4 init_project.py로 output/{slug}/ 폴더 · progress.md · PRD 원고 양식을 만든다
       Step 0.5 프로젝트 폴더 구조를 묻고 만든다                ← 구조(구축 프로젝트형 / 기본형 / 내 구조 / 생성 생략) · 위치(로컬 PC / GitLab) — project_folders.py · 경로 · 주소를 짐작해 만들지 않는다 · 올리기(push)는 확인 뒤
                 (이어서) 위치가 GitLab이면 이슈 보드 단계를 묻는다       ← 기본 단계 그대로 / 단계 변경 / 생략 — issue_board.py · 미리보기 뒤 확인을 받아 --apply · 토큰은 환경 변수에서만 · 지우는 동작 없음
A      요구사항 정의 — requirements-generator → 요구사항 정의서                             ← 요구사항 확정(GATE)
B      PRD(서비스 기능 및 정책정의) — 원고(md) → build_prd.py → HTML 한 파일 · 화면 대응 방식 · SEO · GEO 적용 명시  ← 점검 통과 뒤 PRD 확정(GATE)
C      Service Flow — 플로우별 Mermaid → 방어설계 점검(flowchart-defense) + 화면 후보 목록 → Figma 파일  ← 일괄 승인(GATE) 뒤 Figma 생성
D      IA & 화면코드 & 화면설계                                                            ← 착수 확인: SEO · GEO 적용(미정이면 답 받기 전 금지)
 D-1   IA — ia-builder 스킬 호출 (화면 후보 전달 · SEO · GEO 적용 대상이면 비고에 색인 대상 / 제외)                                         ← IA 확정(GATE)
 D-2   화면코드 — screen-spec-id/ 절차 (화면ID 채번 → 화면명세서)                            ← 채번규칙·코드표 승인(GATE)
 D-3   화면설계 — SKILL.md §4 재사용, HTML 파일 + Figma 파일(§4.6) · SEO · GEO 적용 대상이면 화면별 「검색 · AI 노출」 정의(seo_geo.py plan)                          ← 끝나면 요약 보고 · 이어서 할 것 확인(E / G-1 먼저 / 멈춤)
E      디자인 (rules/design-track.md · 화면설계 뒤 / PRD 뒤 / 자료 없이 바로)              ← 착수 확인: SEO · GEO 적용(미정이면 답 받기 전 금지)
 E-1   디자인 방향 수립 — 자료 조사(ui-ux-pro-max · 작업 화면의 틀 = Astryx) → 제품 사실 · 화면 모드(impeccable) → 방향 정하기(설득 화면 = taste-skill 뽑기 + 첫 화면 미리보기 · 그 밖 = impeccable 방향 후보 · 선택)           ← 방향 확정(GATE)
 E-2   시안 제작 — 대표 화면(설득 = taste-skill + 마감 게이트 · 작업 · 읽기 = impeccable — 작업 화면은 퍼블리싱 방식에 따라 Astryx 제작(React) 또는 Astryx 참고(정적 · 미정)) → 다섯 렌즈 검사(추적 + hallmark + impeccable + web-design-guidelines · SEO · GEO 적용 대상이면 구조 점검) → 반영  ← 시안 확정(GATE · 지적 「상」 0건)
 E-3   상세 디자인 제작(전체 페이지) — 화면코드 기준 전 화면(화면 모드별 제작 스킬) · 추적 점검(누락 0) · 전체 화면 검사 · 내보내기  ← 상세 디자인 확정(GATE)
F      퍼블리싱 (rules/publishing.md · scripts/publish_track.py)
 F-1   마크업 환경 확인 — SEO · GEO 적용 확인(확인 표 첫 행) · 퍼블리싱 방식(정적 HTML · SCSS · JavaScript / React) 확정 · 나머지 환경 확인                      ← 마크업 환경 확정(GATE)
 F-2   퍼블리싱 제작(전체 화면) — E-3 디자인 화면을 화면ID 단위로 · 화면 하나 = 파일 하나 · SEO · GEO 적용 대상이면 화면설계서 정의대로 머리 정보     ← 퍼블리싱 확인(GATE · 누락 0)
 F-3   코딩리스트 — 화면코드 ↔ 디자인 화면 ↔ 퍼블리싱 화면 · 링크는 새 탭                    ← 퍼블리싱 확정(GATE · 세 가지가 모두 있어야 완료)
G      검수 (rules/qa-track.md)
 G-1   PRD · 화면설계 · Service Flow 검수 — qa-master QA 검토(모드 2)                       ← 지적 「상」 0건 · D-3 직후에 먼저 해도 된다
 G-2   테스트케이스 생성 — qa-master 모드 1                                                 ← TC 확정(GATE)
 G-3   테스트 실행 및 결과 기입 — test-runner (결과는 G-2 TC 엑셀에 기입)                    ← 실행 계획 승인(GATE)
 G-4   SEO · GEO 점검 — scripts/seo_geo.py (검색 · AI 답변 노출 12항목 · rules/seo-geo.md)        ← 점검 결과 확인(GATE · SEO · GEO 적용이 「대상」일 때)
H      커뮤니케이션 (수시 · rules/communication.md)
 H-1   산출물 관리계획서 — 산출물 규정(코드 · 단계코드 · 파일명 · 버전 · 문서 형태 · 폴더)    ← 프로젝트를 시작할 때 먼저 안내
 H-2   회의록 — meeting-minutes                                                             ← 요청받을 때
 H-3   정기보고 — weekly-report                                                             ← 요청받을 때
 H-4   WBS — wbs-generator · scripts/pm_ledger.py (구글 스프레드시트 + HTML)                ← 일정 · 담당 확인(GATE)
 H-4   WBS 상세판 — scripts/wbs_detail.py (구글 스프레드시트 · 화면코드별 공정 진척 체크표)   ← 공정 · 일정 · 담당 확인(GATE) · D-2 화면 목록이 있을 때
 H-5   통합관리대장 — 이슈 관리 대장 · WBS · 인력 현황 (구글 스프레드시트 + HTML)            ← 대장 내용 확인(GATE)
```

A → B → C → D → E → F → G가 한 흐름이고 H는 어느 시점이든 요청받을 때 한다. 모든 단계는 앞 단계를 사용자가 확정해야
다음으로 간다. D-3이 끝나면 요약 보고를 하고 이어서 할 것(E 디자인 / G-1 검수 먼저 / 여기서 멈춤)을 확인한다 —
묻지 않고 E · F · G를 시작하지 않는다. 디자인이 범위 밖이면 E를, 퍼블리싱이 범위 밖이면 F를 건너뛴다.

B PRD의 작성 규칙은 `guides/prd-trace-guide.md`다(§3의 9섹션 PRD가 아니다). C · D-1 · D-2 · D-3이
승인될 때마다 그 결과를 PRD 원고에 옮기고 다시 빌드한다 — 묻지 않고 하고 보고에 한 줄 적는다.

**B PRD · D 설계 · E 디자인 · F 퍼블리싱은 SEO · GEO 적용 대상인지 먼저 확인하고 시작한다**(2026-12-04 사용자 지시 · 개발 단계는 추후 반영).
값은 하나다 — 「SEO · GEO 적용」 = 대상 / 대상 제외(사유) / 미정. 준비 Step 0.3에서 묻고 진행 기록과 PRD 프로젝트 스펙 9절에 적는다.
값이 있으면 단계에 들어갈 때 값과 그 단계에서 반영할 것을 한 줄로 보이고, 「미정」이면 묻는다 — D · E · F는 답을 받기 전에 시작하지 않는다
(B는 「나중에」를 받아 PRD에 「미정」으로 적는다). 「기본으로」 · 「알아서」는 이 값의 답이 아니다.
**대상이면 PRD에 반드시 적는다** — 본문 머리 줄 · 성공 기준 · 프로젝트 스펙 9절 · 정책 `POL-SEO`(`build_prd.py`가 점검한다). 이어서 D-1 IA 비고의 색인 표기 →
D-3 화면별 「검색 · AI 노출」 정의(`seo_geo.py plan`) → E 시안의 구조(`seo_geo.py check --stage design`) → F 머리 정보 · 마크업(`seo_geo.py check --frd`) →
G-4 점검으로 이어 간다. 대상 제외면 이 항목과 G-4를 건너뛴다. 정본은 `rules/seo-geo.md` §3이다.

한 단계만 따로 요청받으면("요구사항 정의서만" · "화면코드 생성" · "TC만" · "이 TC 돌려줘" · "회의록 작성해줘") 준비 절차를
통째로 하지 않고 그 단계만 한다 — 단계 해석은 `rules/routing.md`, 준비와 저장 위치는 `rules/stage-single.md`.

**모든 단계는 산출물 형태 확인을 거친다.** 묻는 것은 문서 형태(기존 규격 문서 / HTML / 내 양식) · 제작 사이즈 ·
그 밖의 단계별 선택이다. 준비에서 A ~ D를 한 표로 묻고, E · F · G · H는 그 단계에 들어갈 때 묻는다. 단계 단독 요청도
건너뛰지 않는다. 답이 없거나 "알아서"면 기존 규격 문서 + 기본 사이즈로 진행하고 진행 기록에 적는다.

| 기존 규격 문서(기본) | 단계 | 제작 사이즈 |
|---|---|---|
| 엑셀 | A 요구사항 정의서 · D-1 IA · D-2 화면명세서 · G-2 테스트케이스 · H-2 회의록 | HTML을 고르면 문서형(롱스크롤 + A4 인쇄) |
| HTML | B 추적형 PRD · D-3 화면설계서(FRD 시트 + Figma) · E-2 · E-3 시안 · F 퍼블리싱 + 코딩리스트 · G-3 결과 리포트 · H-1 산출물 관리계획서 | 문서형 / FRD 시트 3840 × 2173 / 시안 PC 1440 · 모바일 390 / 퍼블리싱은 PRD의 화면 대응 방식 |
| md | C 플로우차트(Mermaid + Figma) · E-1 디자인 시안 프롬프트 · G-1 QA검토리포트 · G-4 SEO · GEO 점검 리포트 | HTML을 고르면 문서형 |
| pptx | H-3 주간보고 | PPT 16:9 / 슬라이드형 HTML 1280 × 720 |
| 구글 스프레드시트 + HTML | H-4 WBS · H-5 통합관리대장 | 구글 시트 호환 엑셀 + 문서형 HTML(기준일 스냅샷 · A4 가로 인쇄) — 형태를 고르지 않고 둘 다 만든다 |

단계에 들어갈 때마다 확정된 형태 · 사이즈를 한 줄로 알리고 시작한다. 단계가 끝나면 `progress.md`를
갱신하고 응답 끝에 현황 줄을 붙인다. `output/{slug}/progress.md`가 이미 있으면 먼저 읽고
이어서 한다.

단계가 쓰는 스킬 7종(`.claude/skills/` — requirements-generator · flowchart-defense · ia-builder · qa-master ·
meeting-minutes · weekly-report)과 하네스 2종(`screen-spec-id/` · `test-runner/`)은 이 리포에 사본으로 들어 있다.
사본을 직접 고치지 않는다 — 출처와 갱신 방법은 `LINKED.md`.

E 디자인이 쓰는 디자인 스킬 6종(ui-ux-pro-max · impeccable · taste-skill · hallmark · web-design-guidelines · frontend-design)은 사본이 아니라
**외부 연동**이다 — Claude Code에 플러그인 · 스킬로 설치해 쓴다. 설치 여부 · 스킬 폴더 · 없을 때의 대체 방법은
`python scripts/design_track.py skills`로 본다(`LINKED.md` 「외부 연동 스킬」). 최신 판 확인 · 갱신은 하루 1회 자동이다 — 세션 시작 훅
(`.claude/settings.json`)과 준비 점검이 `scripts/skills_update.py daily`를 부른다. 「갱신」이 나오면 사용자에게 알린다(플러그인은 다음 세션부터 적용).

작업 화면의 컴포넌트 시스템 **Astryx**(meta/astryx)는 스킬이 아니라 npm 패키지다 — 프로젝트마다 디자인 작업 폴더의 `astryx/`에 판을 고정해 설치하고
(`python scripts/design_track.py astryx setup` · Node.js 22.13 이상), 자동 갱신 대상이 아니다. 판을 올리는 것은 `astryx setup --upgrade`이고 확정한 화면이 있으면 사용자에게 알린 뒤에만 한다.

## 단계별 실행 (SB 만들기 — 기존 기능 ID)

사용자가 "A-01 SB 만들어줘" 또는 "A-02 기획해줘"라고 하면 이 순서로 진행한다.
각 단계는 앞 단계가 끝나야 시작한다.

```
Step 0   작성자명을 묻는다               ← 답 받기 전 다음 단계 금지
Step 0.5 모바일 / PC + 산출물 형태 확인    ← 한 메시지로. variant는 한 번에 하나만, 둘 다면 순차로
         + 화면 플로우(선택 사항) 적용 여부 ← 같은 메시지에서 묻는다. 적용을 확인받았을 때만 만든다
Step 1   fetch_guide.py --mode sb-mobile|sb-pc --author "{작성자}"
Step 2   PRD를 읽고 화면을 나눈다          ← 분리 원칙은 가이드 sb-writing
Step 3   화면별 와이어 · 설명 작성          ← guides/frd-writing.md (번호 1:1 · 하위 번호 4-1 · 예외는 「* 」 줄)
Step 4   frd-*.json 작성 (templates/frd/screens.json 양식)
Step 5   build_frd.py --check → build_frd.py --input … --output …   (화면 플로우 적용 시 --screen-flow)
Step 6   형태에 Figma가 포함되면 Figma 생성 ← SKILL.md §4.6 (MCP 연결이 없으면 HTML까지만)
Step 7   생성 결과를 사용자에게 보고        ← 화면 수·경로·Figma 위치·점검 결과
```

**PRD부터 만드는 경우**는 위 앞에 이 단계가 붙는다.

```
Step 0   작성자명을 묻는다
Step 0.1 프로세스를 어떻게 알려줄지 묻는다 (A~E)   ← 답 받기 전 금지
Step 0.2 산출물 형태를 확인한다 (기본 9섹션 PRD / 내 양식)   ← 0.1과 한 메시지로 물어도 된다
Step 1   fetch_guide.py --mode prd --author "{작성자}"
Step 2   features-list에서 기능명·카테고리 조회
Step 2.5 Mermaid 플로우차트를 보여주고 승인받는다   ← 승인 전 본문 작성 금지, 반복 가능
Step 3   9섹션 PRD 작성
Step 3.5 화면 타입 17종 체크리스트로 누락 항목을 한 번에 질문   ← 답 받기 전 저장 금지
Step 4   저장
```

멈춰야 하는 지점(Step 0 / 0.1 / 0.2 / 0.5 / 2.5 / 3.5)에서 사용자 답을 받지 않고 진행하지 않는다.

## 지켜야 할 것

- 모든 모드는 **작성자명을 먼저 묻는다**. `fetch_guide.py` 호출 전 필수이며 `--author` 없이 호출하지 않는다.
- 모든 모드 · 모든 단계는 **산출물 형태를 먼저 묻는다** — 문서 형태(기존 규격 문서 / HTML / 내 양식)와 제작 사이즈. 기본 규격과 샘플을 함께 보여 주고, 양식이 없으면 기본 규격으로 만든다. HTML을 고르면 표 구성 · 항목은 기존 규격과 같게, 자기완결 단일 HTML로 만든다(`rules/output-contract.md`).
- 요청은 **단계와 스킬을 먼저 제시하고** 진행한다 — 해석 → 단계와 스킬 제시 → 입력 확인 → 형태 확인 → 실행(`rules/routing.md`).
- 프로젝트를 시작할 때 **산출물 규정을 먼저 정할지 안내한다**(H-1 산출물 관리계획서). 사용자가 건너뛰면 `rules/output-contract.md`의 기본 규정으로 진행하고 진행 기록에 적는다.
- PRD 모드는 **프로세스 입력 요청(Step 0.1)** 과 **Mermaid 플로우차트 승인(Step 2.5)** 을 건너뛰지 않는다.
- SB는 한 번에 **한 variant만** 만든다 (모바일 또는 PC). 둘 다 필요하면 순차로.
- 화면설계서의 기본 양식은 **FRD 시트**(Figma 「[기획][ETRIBE] 화면설계 가이드」 — 2026-12-01 사용자 지정)다. 시트 구성 · 설명 계층 · 번호는 `guides/frd-writing.md`. 종전 2560 시트는 선택지로만 쓴다.
- 화면설계서의 번호는 **두 단계**다 — `1` `2` `3`과 하위 번호 `4-1` `4-2`(부모 번호-순번 · 2026-12-01 사용자 지시). 영역 안 세부 요소, 그 요소에서 열리는 팝업 · 상태 조각과 그 안의 요소가 하위 번호다. `P1` · `S1` · `a` `b`는 쓰지 않는다(`guides/frd-writing.md` §2).
- **화면 플로우는 선택 사항**이다(2026-12-01 사용자 지시) — 화면설계서 시트 사이를 잇는 연결선 + 플로우맵. 화면설계서 형태를 물을 때 적용 여부를 함께 묻고 **적용을 확인받았을 때만** `--screen-flow`로 만든다. C 플로우차트(업무 · 사용자 흐름)와 이름 · 단계 · 산출물을 섞지 않는다(`guides/frd-writing.md` §5).
- 화면설계서의 기본 형태는 **HTML 파일 + Figma**다. 둘은 같은 입력(frd-*.json · wire/)에서 만들고 한쪽만 고치지 않는다(`SKILL.md` §4.6). Figma는 사용자가 준 파일 · 페이지에 만들고, 남이 만든 레이어는 건드리지 않는다.
- 화면설계서는 화면마다 **예외 점검 10항목**(`edge` 칸)을 적고, 확인 질문은 **제안 · 답 전 처리 · 답 기한**까지 적는다(`guides/exception-check.md` · `guides/prd-trace-guide.md` §6.1). 확정한 내용을 바꾸면 `build_prd.py --find "옛말=새말"`로 옛 표현이 남은 곳을 찾는다.
- 프로젝트 착수의 PRD는 **추적형 PRD**다. HTML을 직접 고치지 않고 원고(md)를 고쳐 `build_prd.py`로 다시 만든다. 사용자에게 보이기 전에 `--check`로 오류 0 · 없는 ID 0을 확인하고, 자료에 없는 내용은 지어내지 않고 가정 · 미결 블록으로 적는다(`guides/prd-trace-guide.md`). PRD 프로젝트 스펙에는 **화면 대응 방식(반응형 / 적응형)** 을 반드시 적는다 — D-3 화면설계 · E 디자인 · F 퍼블리싱이 이 값을 쓴다.
- 플로우차트의 기본 형태는 **Mermaid 문서 + Figma**다. Mermaid로 승인받은 뒤 Figma로 만들고, 고칠 때는 둘을 함께 고친다(`rules/project-kickoff.md` C Service Flow). 모양은 플로우차트 템플릿(2026-12-01 사용자 지정 · `guides/flowchart-rules.md` §3) 기준이다.
- C Service Flow의 플로우는 **방어설계 점검**을 거친다 — `flowchart-defense` 스킬의 패턴 1~8로 빠진 예외 · 실패 · 빈 결과 · 취소 · 막다른 길을 찾는다. PRD에 근거가 있는 흐름 · 보강(`[추가]`) · 추정(`[추정]`)을 섞지 않고 보강마다 패턴 번호를 근거로 단다. 고객이 준 플로우차트는 새로 그리지 않고 그 스킬의 절차(원본 인벤토리 확정 → 보강 → 검토 리포트)로 처리한다.
- 프로젝트 착수는 **A 요구사항 정의가 먼저**다. 요구사항이 확정되기 전에 PRD를 쓰지 않고, 출처 없는 요구사항을 만들지 않는다(`requirements-generator` 스킬 · `rules/project-kickoff.md` A).
- **테스트 실행 결과는 G-2 TC 엑셀(qa-master 양식)에 적는다.** 결과용 양식을 따로 만들지 않고 TC 엑셀 양식을 바꾸지 않는다(`rules/qa-track.md`).
- **E 디자인은 묻지 않고 시작하지 않는다** — D-3 뒤의 확인에서 고르거나 따로 요청받았을 때 시작한다. 한 화면을 만드는 스킬은 하나다 — 설득 화면(메인 · 랜딩 · 소개 · 프로모션)은 taste-skill, 작업 · 읽기 화면은 impeccable, 관리자 화면은 템플릿(taste-skill을 쓸 수 없으면 전 화면 impeccable · 사용자가 다른 스킬을 지정하면 그 스킬). 작업 화면의 틀 · 부품은 Astryx를 쓴다 — 퍼블리싱 방식이 React면 Astryx로 만들어 원본에서 내보내고(내보낸 HTML은 손으로 고치지 않는다), 정적 · 미정이면 참고로 쓴다(제작은 impeccable). 퍼블리싱 방식이 적혀 있지 않으면 짐작하지 않고 E 착수 확인에서 함께 묻는다(쓸 수 없으면 쓰지 않는다). 나머지는 자료 조사(ui-ux-pro-max)와 검사(hallmark · web-design-guidelines) 자리에서만 쓴다. taste-skill로 방향을 정하면 뽑기 결과와 첫 화면 미리보기를 확정받기 전에 대표 화면의 나머지를 만들지 않는다. 그 스킬의 키트 파일은 고치지 않고, 마감 게이트는 손으로 돌리며, `GATE: PASS`는 사용자 확정을 대신하지 못한다. 시안은 **화면 계약**(`contract.json` — 화면설계서의 요소 · 문구 · 상태 · 이동)을 지키고, 빼거나 더한 것은 `waived`와 화면설계서로 되돌린다. E-2에서 대표 화면을 검사해 시안을 확정하기 전에 E-3(전 화면)을 만들지 않는다. E-3은 화면코드(D-2 화면명세서의 화면 목록) 기준으로 빠진 화면 없이 만든다 — 화면설계가 없으면 화면코드를 기준으로 확정한 시안으로 전 화면을 만든다. 스킬의 명령은 디자인 작업 폴더(`output/{slug}/_workspace/design/`)에서 실행한다 — 리포 루트에 `PRODUCT.md` · `DESIGN.md` · `.impeccable/` · `.taste-skill/`을 만들지 않는다(`rules/design-track.md` · `guides/design-draft.md`).
- **F 퍼블리싱은 마크업 환경을 확인한 뒤에 만든다** — 퍼블리싱 방식(정적 HTML · SCSS · JavaScript / React / 그 밖)은 프로젝트마다 정하는 값이고 정해진 기본이 없다 — 진행 기록 · PRD에 있거나 E 착수 때 확인한 값을 쓰고, 없으면 F-1에서 묻는다(짐작해 정적으로 시작하지 않는다). E-3의 디자인 전체 화면을 화면ID 단위로 만들고(화면 하나 = 파일 하나), 화면코드 · 디자인 화면 · 퍼블리싱 화면을 맞춘 코딩리스트(`00_코딩리스트.html` — 링크는 새 탭으로 열린다)를 함께 낸다(`rules/publishing.md`).
- **H 커뮤니케이션은 수시 단계다** — H-1 산출물 관리계획서 · H-2 회의록(`meeting-minutes`) · H-3 정기보고(`weekly-report`) · H-4 WBS(`wbs-generator` · `scripts/pm_ledger.py` · 화면코드별 공정 진척을 보는 상세판 `scripts/wbs_detail.py`) · H-5 통합관리대장(이슈 관리 대장 · WBS · 인력 현황). 진행 기록의 서비스명 · 코드 · 작성자를 다시 묻지 않고, 회의에서 나온 결정 · 요구사항 변경은 A · B로 되돌린다(`rules/communication.md`).
- 사본(`.claude/skills/` 7종 · `screen-spec-id/` · `test-runner/`)은 직접 고치지 않는다. 이 리포에서 달라지는 것은 `rules/`의 「달라지는 것」 표에 적는다(`LINKED.md`).
- (종전 2560 시트) 캔버스 치수는 `generate_sb.py --variant`가 주입한다. **높이는 하한만 있고 상한이 없어 긴 화면은 그만큼 늘어난다.**
  본문에 `width:100%`(폭 쭈그러듦)나 `height:…`/`max-height`(긴 화면 잘림) 같은 인라인 치수를 쓰지 않는다.
- (종전 2560 시트) Description은 한 항목 = 하나의 `<p class="desc-block">`. `<div>` 분리·CSS `::before` 금지 (HTML-to-Figma 호환).

## 폴더

```
PJT-SI-Lifecycle/
├── SKILL.md            # 동작 규칙 정본 (기본 = PC/모바일 B2C 화면설계)
├── CLAUDE.md           # 이 파일 (진입 안내)
├── README.md           # 소개 · 요청 예시 · 산출물 · 폴더 구성 · 자주 묻는 질문 · 릴리즈노트
├── GUIDE.md            # 사용 가이드 — 단계 구성(A ~ H) · 흐름 도식 · 요청 방법 · 구조
├── ONBOARDING.md       # 설치 · 시작 안내 (공유 리포 받기 → 반영 → 패키지 · 환경 점검 → 첫 요청)
├── HISTORY.md          # 구축 맥락·결정사항·트러블슈팅 (인수인계용)
├── UPDATE-GUIDE.md     # 기존 설치 PC 업데이트 절차 (자동 · 수동 · 점검 · 예전 방식 설치 PC 정리)
├── requirements.txt    # Python 패키지 목록 · .claude/settings.json = 세션 시작 훅(외부 연동 스킬 하루 1회 갱신) · sync-linked.sh/.ps1 = 사본 갱신
├── THIRD-PARTY-NOTICES.md  # 차용 출처·라이선스 고지
├── LINKED.md           # 포함한 사본(스킬 7종·하네스 2종)의 출처·기준 커밋·갱신 방법 (sync-linked.sh/.ps1) · 외부 연동 스킬(디자인 6종)의 출처·설치
├── .claude/skills/requirements-generator/  # (사본) 요구사항 정의서 생성 스킬 — A 요구사항 정의
├── .claude/skills/flowchart-defense/  # (사본) 흐름도 검토·방어설계 스킬 — C Service Flow
├── .claude/skills/ia-builder/  # (사본) IA 생성 스킬 — D-1 IA
├── .claude/skills/qa-master/  # (사본) 테스트케이스 생성·QA 검토 스킬 — G-1 검수·G-2 테스트케이스 생성
├── .claude/skills/meeting-minutes/  # (사본) 회의록 작성 스킬 — H-2 회의록
├── .claude/skills/weekly-report/  # (사본) 주간보고 PPT 작성 스킬 — H-3 정기보고
├── .claude/skills/wbs-generator/  # (사본) WBS 엑셀 생성 스킬 — H-4 WBS · H-5 통합관리대장
├── mods/si-lifecycle/            # Claude Code mod(선택) — 저장 직후 규칙 점검(경고만) · 입력창 위 단계 표시 줄 · 설치 목록 .claude-plugin/marketplace.json
├── screen-spec-id/     # (사본) 화면ID 채번·화면명세서 생성 — D-2 화면코드
├── test-runner/        # (사본) 테스트케이스 브라우저 실행 하네스 — G-3 테스트 실행
├── guides/             # 작성 규칙 정본 (fetch_guide.py가 읽는 대상 · guides/README.md)
│   ├── features-list.md    기능 ID ↔ 기능명·카테고리
│   ├── prd-structure.md    PRD 9섹션 + 화면 타입 17종 체크리스트
│   ├── prd-trace-guide.md  추적형 PRD(B PRD) — 장 구성·원고별 표 열·ID와 연결·빌드와 점검
│   ├── exception-check.md  화면마다 돌리는 예외 점검 10항목·바뀐 결정의 옛 표현 찾기 (C · D-3 · G-1)
│   ├── flowchart-rules.md  Mermaid 작성 규칙·색 클래스(플로우차트 템플릿 기준)
│   ├── frd-writing.md      화면설계서 기본 양식(FRD 시트)·번호 규칙(N · N-k)·설명·와이어 키트·화면 플로우(선택)·만들기와 확인
│   ├── sb-writing.md       화면 분리·Description에 쓰는 것(공통)·종전 2560 시트 호환
│   └── design-draft.md     디자인 시안 쓰는 법 — 파일 구성·표시(data-sb)·상태 시안·토큰·한글 보정·스킬 사이 판정 (E 디자인)
├── rules/              # 분기·계약 규칙
│   ├── output-contract.md  # 산출물 계약 — 단계별 형태 확인(문서 형태·제작 사이즈)·기본 규격·샘플·ID·폴더·진행 기록 (모든 모드)
│   ├── routing.md          # 자연어 요청 해석 — 요청 문장 → 단계(A ~ H) → 쓰는 스킬·에이전트·도구 → 필요한 입력
│   ├── admin-sb.md         # A-1 어드민 SB(템플릿) · A-2 세부기능정의 워크북 → PRD
│   ├── project-kickoff.md  # P-1 신규 서비스 A ~ D(요구사항 정의→PRD→Service Flow→IA·화면코드·화면설계)
│   ├── design-track.md     # E 디자인 — E-1 디자인 방향 수립 · E-2 시안 제작 · E-3 상세 디자인 제작 (디자인 스킬 6종 역할 분담 · 작업 화면의 Astryx)
│   ├── publishing.md       # F 퍼블리싱 — F-1 마크업 환경 확인 · F-2 퍼블리싱 제작 · F-3 코딩리스트
│   ├── qa-track.md         # G 검수 — G-1 PRD · 화면설계 · Service Flow 검수 · G-2 테스트케이스 생성 · G-3 테스트 실행 및 결과 기입
│   ├── seo-geo.md          # SEO · GEO 적용 — 단계 착수 전 적용 확인 · 단계별 반영(B PRD · D 설계 · E 디자인 · F 퍼블리싱 · 개발은 추후) · G-4 점검 12항목 · 점검 도구 · 외부 SEO · GEO 스킬 역할 분담
│   ├── communication.md    # H 커뮤니케이션 — H-1 산출물 관리계획서 · H-2 회의록 · H-3 정기보고 · H-4 WBS · H-5 통합관리대장 (수시)
│   └── stage-single.md     # 단계 단독 작업 — 한 단계만 따로 요청받았을 때
├── scripts/            # fetch_guide · generate_sb · init_project(착수 폴더·진행 기록·PRD 원고 · --seo 로 SEO · GEO 적용 값 기입) · project_folders(프로젝트 폴더 구조 — 로컬 PC · Git 저장소에 생성) · issue_board(GitLab 이슈 보드 단계 — 보드 · 목록 · 라벨 생성 · 미리보기 뒤 --apply) · req_to_prd(확정 요구사항 → PRD 요구사항 원고) · ia_to_prd(IA · 채번 결과 → PRD IA 원고 · 화면 목록) · sb_to_prd(화면설계서 → PRD 화면 상세 초안 · --seo 로 「검색 · AI 노출」 행만 갱신) · build_prd(추적형 PRD 빌드·점검 — SEO · GEO 적용 기재 점검 포함) · build_frd(화면설계서 FRD 시트 HTML) · flow_to_figma/frd_to_figma(Figma 전송 파일) · figma_build.js(조립 코드) · figma_upload.sh · design_track(E 디자인 — 스킬 준비 점검 · 화면 계약 · 추적 점검 · 시안 보드 내보내기 · 레퍼런스 캡처) · chrome_cdp(레퍼런스 주소 캡처) · skills_update(외부 연동 스킬 최신 판 확인 · 갱신 — 하루 1회) · pm_ledger · pm_ledger_html(H-4 WBS · H-5 통합관리대장 — 구글 시트 호환 엑셀 · HTML) · wbs_detail(H-4 WBS 상세판 — 화면코드별 공정 진척 체크표 · 구글 시트 호환 엑셀) · seo_geo(SEO · GEO — D-3 설계 점검 plan · E 시안 구조 점검 check --stage design · F 자체 점검과 G-4 점검 check(12항목 측정 · --frd 화면설계서 대조) · 리포트 원고 · 외부 스킬 준비 점검) · doctor(실행 환경 점검 — Windows · macOS 공통) · publish_track(F 퍼블리싱 — 화면 대조 · 코딩리스트) · admin_screen(관리자 화면 와이어 → E · F 화면 파일) · tc_from_json(G-2 테스트케이스 입력 → 엑셀) · build_doc(md 원고 → 문서형 HTML) · validate_a2ui(A2UI 입력 폼 템플릿 점검) · 챗봇/어드민 빌더
├── templates/          # 출력에 삽입·복사되는 것 — 시트 골격 · 로고(png/base64) · 어드민 템플릿 3종 · pipeline/progress.md · prd-trace/(PRD 원고 양식 · 표시 계층) · flow/(플로우차트 문서 양식) · ia/(IA 입력 양식) · frd/(화면설계서 시트·와이어 키트·입력 양식) · design/(E 디자인 — 화면 계약 양식 · 디자인 시안 프롬프트 · 시안 검사 리포트 · 시안 보드 스타일) · communication/(H-1 산출물 관리계획서 양식 · H-4 · H-5 입력 양식 wbs.json · ledger.json · H-4 상세판 입력 양식 wbs-detail.json · 대장 HTML 스타일 ledger.css) · publish/(코딩리스트 · 관리자 화면 페이지 스타일) · html/(문서형 HTML 골격) · project-folders/(프로젝트 폴더 구조 정본) · issue-board/(GitLab 이슈 보드 기본 단계) · a2ui/(웹 화면 연동용 입력 폼 — 질문 유형 스키마 · 폼 색인 · 단계별 폼 14종 · 출력 미포함)
├── reference/          # 기존 산출물 레퍼런스 — 공통 어드민 디자인 시스템 (생성물에 포함 안 됨)
└── samples/            # 단계별 제작 샘플 (색인 = samples/README.md 「단계별 샘플」)
    ├── pipeline/           단계를 잇는 견본 (가상 서비스 · A_requirements 요구사항 정의서 · B_prd PRD · C_service-flow 플로우차트 · D1_ia IA · D2_screen-code 화면명세서 · D3_screen-design 화면설계서 · E_design 디자인 — 방향 · 시안 · 검사 · F_publishing 퍼블리싱 · 코딩리스트 · G1_review QA 검토 리포트 · G2_testcase 테스트케이스 · G3_testrun 테스트 실행 결과 · G4_seo-geo SEO · GEO 점검 리포트 · H_communication 산출물 관리계획서 · 회의록 · 주간보고 · WBS · WBS 상세판 · 통합관리대장)
    ├── admin/              어드민 화면 본문 src 12장 (메인 관리 견본 · 화면 코드 DEMO)
    └── b2c/                범용 B2C 완성 예시 (모바일·PC 각 4장 + 긴 화면 1장)
```

## 폴더에 무엇을 넣나

새 파일을 어디 둘지 헷갈리면 이 기준으로 판단한다.

- `samples/` — 기본 규격으로 만든 **단계별 샘플**. 형태를 물을 때 보여 주고, 새 산출물을 만들 때 패턴으로 본다.
- `reference/` — **기존 산출물 레퍼런스**. 사람이 열어보는 참고물이고 생성물에 들어가지 않는다.
- `templates/` — 출력에 **실제로 삽입·복사되는** 골격·에셋(SB 시트 · 진행 기록 양식 · 예외 `templates/a2ui/` = 웹 화면 연동용 입력 폼 계약 · 출력 미포함).
- `rules/` — 에이전트가 읽고 따르는 **규칙 문서**. `output-contract.md`는 모든 모드가, 나머지는 해당 분기일 때만 읽는다.

`samples/admin/` = 메인 관리 화면 견본만 수록(화면 코드 `DEMO-AD-…` 9장 · 옛 채번 `ADM-MAIN-…` 3장 · 고객사 표기 없음). 패턴 기준 = 어드민 새 화면은 `DEMO-AD-MN01-0000.src.html` · 범용 B2C 화면은 `samples/b2c/`의 완성 예시.
