# G. 검수 — PRD · 화면설계 · Service Flow 검수 · 테스트케이스 생성 · 테스트 실행 및 결과 기입 · SEO · GEO 점검

> 2026-11-30 신설. 사용자 지시로 `qa-master` · `test-runner`를 하네스에 묶었다.
> 2026-12-03 단계 재편으로 이 문서는 **G 검수(G-1 · G-2 · G-3)** 의 규칙이 됐다. 파일 이름은 그대로 둔다.
> 2026-12-04 G 검수에 **G-4 SEO · GEO 점검**을 더했다. G-4의 규칙은 `rules/seo-geo.md`가 정본이고, 이 문서에는 전체 모습과 되돌리기 표의 한 줄만 둔다.
> 단계의 순서와 인계는 `rules/project-kickoff.md`, 형태 · 폴더 · 파일명은 `rules/output-contract.md`가 정본이다.
> G-1의 절차는 `rules/project-kickoff.md` 「G. 검수」가 정본이고, 이 문서는 **G-2 테스트케이스 생성 · G-3 테스트 실행 및 결과 기입**과
> 검수 결과를 앞 단계로 되돌리는 법을 정한다.
> 일하는 방법은 사본으로 들어 있는 `qa-master` 스킬(`.claude/skills/qa-master/`)과 `test-runner` 하네스(`test-runner/`)가
> 정본이고, 여기에는 **이 파이프라인에서 달라지는 것**만 적는다. 사본은 고치지 않는다(`LINKED.md`).

## 전체 모습

```
G-1   PRD · 화면설계 · Service Flow 검수 — qa-master QA 검토(모드 2)  → G-1. 검수/         QA 검토 리포트       지적 「상」 0건이어야 G-1 완료
G-2   테스트케이스 생성 — qa-master 모드 1                           → G-2. 테스트케이스/   TC 엑셀             GATE: TC 확정
G-3   테스트 실행 및 결과 기입 — test-runner                         → G-3. 테스트결과/     결과 엑셀 · 리포트    GATE: 실행 계획 승인
                                                                    (결과는 G-2 TC 엑셀을 복제해 그 안에 적는다)
G-4   SEO · GEO 점검 — scripts/seo_geo.py                            → G-4. SEO-GEO점검/    점검 리포트 · 측정 원본  GATE: 점검 결과 확인
                                                                    (SEO · GEO 적용이 「대상」일 때 — 앞 단계 B · D · E · F가 넣은 것을 잰다 · rules/seo-geo.md)
```

- G의 자리는 A → B → C → D → E → F 다음이다. G-1은 D-3 직후(디자인 전)에 먼저 해도 된다 — 화면설계를 고칠 일이 디자인 전에 드러나므로 권한다.
- G-2는 G-1 뒤에, G-3은 접속할 수 있는 개발 결과물이나 퍼블리싱 화면이 생긴 뒤에 시작한다. 묻지 않고 넘어가지 않는다.
- G-4는 퍼블리싱 화면이 생긴 뒤 G-2 · G-3과 순서에 상관없이 한다. 진행 기록의 SEO · GEO 적용이 「대상 제외」면 건너뛰고(「미정」이면 묻는다), 「대상」이면 PRD · 화면설계 · 디자인 · 퍼블리싱에 반영된 것을 잰다(`rules/seo-geo.md` §0 · §3).
- G-1 ~ G-4 모두 들어갈 때 산출물 형태 확인을 거친다(`rules/output-contract.md` §3).
- G-1 ~ G-4 모두 따로 요청받으면 단독으로 한다(`rules/stage-single.md`).

---

## 1. G-1: PRD · 화면설계 · Service Flow 검수 — qa-master QA 검토(모드 2)

절차의 정본은 `rules/project-kickoff.md` 「G. 검수」의 G-1이다. 여기에는 요점만 적는다.

- 화면설계서와 「PRD 반영」이 끝난 설계 산출물(PRD 원고 · 플로우차트 · 화면설계서)을 qa-master 모드 2의 3중 렌즈(완전성 · 일관성 ·
  테스트 가능성)로 검토한다.
- 산출물은 `output/{slug}/G-1. 검수/{코드}-DG-QA검토리포트-v0.1-{YYYYMMDD}.md`다. HTML을 고르면 같은 이름의 `.html`(원고 md → `scripts/build_doc.py`).
- 심각도 「상」 지적이 남아 있으면 G-1을 끝내지 않는다. 지적의 처리와 되돌리기는 같은 정본과 아래 §4를 따른다.

---

## 2. G-2: 테스트케이스 생성 — qa-master 모드 1

**설계 산출물을 테스트 베이시스로 삼아 시나리오와 테스트케이스를 엑셀로 만든다.**

- **형태 확인** (진입 때 1회) — 테스트케이스는 **qa-master 양식 고정**이다(시트 3개 · 테스트케이스 19열). G-3이 이 양식을
  읽고 그 안에 결과를 적으므로 「내 양식」을 두지 않는다. 고를 수 있는 것은 문서형 HTML을 엑셀과 함께 만들지, 고객 제출용 사본(`_제출용`)과
  테스트 계획서(모드 3)를 함께 만들지다.
- **입력** — PRD 원고 · 플로우차트 문서 · 화면설계서. 개요 시트 「대상 문서」에 문서명과 버전을 적는다.
- qa-master 모드 1의 1-1 ~ 1-7을 그대로 따른다. 이 파이프라인에서 달라지는 것:

  | qa-master | 이 파이프라인에서 |
  |---|---|
  | 출처 표기 `화면설계서 p.N (화면ID)` | 쪽수 대신 ID로 적는다 — `PRD {기능 행 ID}` · `PRD {정책 ID}` · `PRD {요구 ID}` · `플로우 {FL-ID}` · `화면설계서 {화면ID}` · `PRD {공통 기능 ID}` · `PRD 본문 N절 성공 기준 N` · `PRD 데이터 모델 N-N` · `PRD 프로젝트 스펙 N절 시나리오 N` · `PRD {미결 · 가정 번호}`. 세부 위치는 `화면설계서 {화면ID} {항목번호}` · `플로우 {FL-ID} {노드}`처럼 뒤에 붙여도 되고, 출처가 여럿이면 줄을 바꿔 적는다. 기법으로 보완한 것은 그대로 `AI보완(기법명)` |
  | 대분류 약어(영문 3~4자) | 화면ID의 대분류 코드를 쓴다(예 `OR` · `PD`) — TC ID `TC-OR-001`, 시나리오 ID `TS-OR-001`. 채널(FO · BO)이 같은 대분류 코드를 쓰면 한 일련번호로 채번하고 채널은 중분류 앞머리에 적는다. 엑셀 「대분류」 칸에는 이름(주문)을, ID에는 코드(OR)를 쓰고 개요 시트에 대응표를 둔다 |
  | 화면설계서 PDF를 이미지로 읽는 절차 | 쓰지 않는다. 화면설계서 입력(`frd-*.json`) · HTML · PRD 원고를 글자로 읽는다 |
  | 파일명 `테스트케이스_<…>_v0.1_<날짜>.xlsx` | `output/{slug}/G-2. 테스트케이스/{코드}-TE-테스트케이스-v0.1-{YYYYMMDD}.xlsx` |
  | `[확인 필요]` 목록 | PRD 9절 · 10절(미결 Q · 내부 정의 N · 가정 A)과 G-1 QA 검토 리포트에 대조한다 — 개요 시트에 상태를 「PRD 등록 / G-1 수록 / 신규」로 적고 이미 있는 것은 번호를 단다. 신규는 GATE(TC 확정) 승인 뒤 PRD 9절에 올리고, G-1 리포트가 있으면 다음 차수에 합친다 |
  | 생성 때는 실행결과만 「미실행」으로 채우고 나머지는 비운다 | 비고 칸에는 설계 메모와 확인 항목 번호를 적어도 된다 — G-3은 그 뒤에 이어 적는다 |
  | 기능이 10개를 넘으면 대분류 단위로 범위를 확인한다 | 그대로 따른다. 일괄 진행 지시가 있으면 범위 확인 없이 전 범위를 만들고 결과 보고에 범위를 적는다 |

- **무엇이 무엇의 근거가 되나**

  | 설계 산출물 | 테스트케이스에서 |
  |---|---|
  | PRD 화면 상세의 기능 행(항목 · 동작 / 규칙) | 정상 케이스의 절차와 기대결과 |
  | 기능 행의 「예외·안내 문구」 칸 | 부정 케이스의 기대결과(문구 그대로) |
  | 정책(값 · 규칙) · 데이터 모델의 상태와 전이 | 결정테이블 · 상태전이 케이스 |
  | 플로우차트의 분기 · 방어설계 보강(`[추가]`) | 시나리오의 대안 흐름 · 예외 흐름 |
  | PRD 성공 기준(본문 6절) · 프로젝트 스펙의 테스트 시나리오 | 우선순위 「상」 시나리오 |

- 기대결과가 설계 문서에 없으면 지어내지 않고 `[확인 필요]`를 병기한다(qa-master 규칙). 그 빈칸은 §4대로 앞 단계에 되돌린다.
  표기는 `[확인 필요] {미정 내용} — {대조 번호}` 꼴로 기대결과 칸에 적는다(대괄호 안에 다른 글자를 넣지 않는다 — G-3이 이 글자로 판정을 보류할 케이스를 가린다 · §3).
  핵심 결과는 판정할 수 있고 부수 사항만 미정이면 기대결과는 문서대로 쓰고 비고 칸에 적는다 — 이 케이스는 G-3 실행 대상이다.
- **GATE — TC 확정** — 대분류별 TC 수 · 적용 기법 · 정상/부정 케이스 수 · `[확인 필요]` 목록을 보고하고 확정받는다.
  정상 / 부정 구분은 양식에 열이 없어 입력 파일의 구분 값(`type`)으로 집계해 개요 시트에 적는다. 부정 = 무효 입력 · 경계 밖 · 예외 흐름 · 빈 결과 · 취소와 중단 · 권한 밖 · 비유효 전이 · 동시 처리.
- **테스트 계획서** (고른 경우) — qa-master 모드 3 →
  `output/{slug}/G-2. 테스트케이스/{코드}-TE-테스트계획서-v0.1-{YYYYMMDD}.md`.
- 스크립트는 `.claude/skills/qa-master/scripts/make_tc_excel.py`의 `build_workbook()`을 쓴다(`openpyxl` 필요).
  스타일 · 드롭다운 코드를 새로 짜지 않는다.
- **입력은 한 파일로 둔다** — 시나리오 · 테스트케이스 · 확인 항목 · 추적 기준을 `output/{slug}/_workspace/tc-input.json`에 적고 실행기로 엑셀을 만든다.
  `python scripts/tc_from_json.py --input "{tc-input.json}" [--output "{엑셀 경로}"]` — 입력 점검(ID 형식 · 중복 · 시나리오 연결 · 출처 · `[확인 필요]` 표기 · 추적 누락) → `build_workbook()` → 만든 엑셀을 다시 읽어 대조 → TC 확정 요약 출력.
  케이스를 고칠 때는 엑셀이 아니라 입력 파일을 고쳐 다시 만든다. 마무리 검증은 `--check`로 한다(파일을 만들지 않고 점검 · 기존 엑셀과 입력 대조).
- 엑셀은 저장 시각이 들어가 같은 입력으로 만들어도 바이트가 달라진다. 같고 다름은 `--check`의 내용 대조로 가린다 — 내용이 같으면 다시 올리지 않는다. 글꼴은 OS마다 달라 줄이 나뉘는 자리가 다를 수 있다(내용과 열 구조가 기준이다).
- PRD `04_PROJECT_SPEC.md` 5절의 테스트 시나리오 번호(1 · 2 · 3)와 qa-master의 시나리오 ID(`TS-OR-001`)는 다른 것이다.
  섞어 쓰지 않는다.

---

## 3. G-3: 테스트 실행 및 결과 기입 — test-runner

**G-2 TC 엑셀을 브라우저에서 수행하고, 결과를 그 엑셀에 적는다.**

- **시작 조건** — 접속할 수 있는 테스트 대상(개발 · 검수 환경 URL 또는 F의 퍼블리싱 화면)이 있을 때. D-3이나 G-2 직후에 이어지는 단계가
  아니다. 개발 결과물이나 퍼블리싱 화면이 생긴 뒤 사용자가 요청하면 시작한다. 퍼블리싱 화면은 그 폴더를 로컬 서버로 띄우거나 `file://` 주소로 연다 — 서버 응답이 필요한 케이스(결제 · 저장)는 실행 대상에서 빼고 사유를 적는다.
  - **로컬 서버** — 리포 루트에서 `python scripts/serve.py --dir "{퍼블리싱 폴더}" --port 0`(빈 포트를 골라 주소를 알려 준다 · 같은 PC에서만 열린다 · macOS는 `python3`). 알려 준 주소를 `init_run.mjs --base-url`에 주고, 회차가 끝나면 서버를 멈춘다.
  - **실행에서 빼는 케이스** — 사유는 둘로 적는다: 「대상 화면 미제작」(시작 화면이 아직 없다) · 「서버 응답 필요」(저장 · 결제 · 데이터 조건처럼 화면만으로는 만들 수 없는 상태). 적는 자리는 실행 계획의 범위 파일(`scope.json`의 `excluded[]` — `tc_id` · `reason` 문장)이고 `add_result.mjs --scope-file`로 `run.json`에 넣는다. 실행 계획 GATE에서 사유별 건수를 함께 보고한다. 결과 엑셀에는 「미실행」으로 남는다.
  - 시작 화면은 있는데 **도착 화면이 미제작**이면 빼지 않는다. 누르는 곳의 이동 주소까지 확인하고 Block으로 두며 「퍼블리싱 뒤 재실행 대상」이라고 적는다(보류 코드는 가장 가까운 `ACCESS`).
  - **기대결과 `[확인 필요]` 케이스** — 절차를 수행할 수 있으면 수행하고 본 것을 적은 뒤 Block(`EXPECT`)으로 둔다. 판정만 보류한다(test-runner `references/result-rules.md` 판정 원칙 2와 같다). 절차를 수행할 수 없으면(위 두 사유) 실행에서 빼는 쪽이 먼저이고 사유 끝에 「기대결과 확인 필요」를 덧붙인다.
  - **상태 모음 파일**(`{화면ID}.states.html`)은 판정 근거로 쓰지 않는다. 본 화면에서 절차대로 그 상태를 만들 수 있을 때만 판정한다.
- **형태 확인** (진입 때 1회) — 결과 엑셀 + HTML 리포트 고정이다. 리포트 색만 컬러 질문 단계로 확인한다.
- `test-runner/CLAUDE.md` · `ORCHESTRATOR.md`를 읽고 그 파이프라인(device-checker → tc-loader →
  GATE(실행 계획 승인) → runner → reporter)과 판정 규율 · 증적 · 비밀값 규율을 그대로 따른다. 달라지는 것:

  | test-runner | 이 파이프라인에서 |
  |---|---|
  | 착수 때 `input/{slug}/`에서 TC 엑셀을 찾는다 | **G-2 TC 엑셀**(`output/{slug}/G-2. 테스트케이스/…xlsx`)이 입력이다. 없으면 G-2를 먼저 할지 묻는다 |
  | 업무명을 묻는다(파일명 앞머리) | 프로젝트 코드를 쓴다 — `{코드}-TE-테스트실행결과({디바이스}{NN}회차)-v0.1-{YYYYMMDD}` |
  | `_workspace/{slug}/` · `output/{slug}/` (test-runner 폴더 기준) | `output/{slug}/_workspace/test-run/` · `output/{slug}/G-3. 테스트결과/` — 스크립트 인자(`--out` · `--run` · `--evidence`)로 이 경로를 준다. 회차 기록은 `--ws` 아래에 slug 폴더가 한 번 더 생긴다(`…/test-run/{slug}/runs/{run_id}/`) |
  | TC가 없으면 qa-master 모드 1을 부른다(`../../skills/qa-master`) | 이 리포의 `qa-master` 스킬 = G-2 |
  | 전역 규칙이 없을 때의 대체 경로(`../../global-house-style` · `../proposal`) | 전역 규칙(`~/.claude/…`)을 쓴다. 없으면 원본 리포 `Dykim-Agents-Skills`의 같은 경로. HTML 리포트가 스타일 파일을 찾지 못해 멈추면 `build_report.mjs --css "{house-style.css 경로}"`로 준다 |
  | node 실행 경로 안내 | 이 PC의 node 위치로 부른다(PATH에 없으면 전체 경로). 설치 절차는 `test-runner/scripts/README.md` 그대로 |
  | 완료 보고에 HTML 리포트의 내부망 URL을 함께 준다(`../proposal/CLAUDE.md` 3c) | 산출물 폴더의 파일 경로로 보고한다. 내부망 · 서버에 올리는 일은 사용자가 올릴 곳을 정해 요청했을 때만 한다 |
  | 설치 ① `sync-skills`로 스킬을 test-runner의 `.claude/skills/`에 복사한다 | 하지 않는다 — `qa-master`는 이 리포의 `.claude/skills/`에 이미 있다 |

- **결과는 G-2 TC 엑셀에 적는다.** `write_results.mjs`가 G-2 엑셀을 복제해 「테스트케이스」 시트의 실행 컬럼
  (실행결과 · 실제 결과 · 재현 절차 · 발견 환경 · 상태 · 결함 ID · 비고)을 채우고 개요 시트에 회차 행을 더한다.
  회차마다 새 파일이고 G-2 원본은 그대로 둔다. 결과용 양식을 따로 만들지 않는다.

  ```bash
  # test-runner/ 폴더에서 실행한다 · bash 기준(macOS 터미널 · Windows Git Bash)
  TC="../output/{slug}/G-2. 테스트케이스/{TC 엑셀}.xlsx"
  WS="../output/{slug}/_workspace/test-run"          # 회차 기록 · tc.json
  OUT="../output/{slug}/G-3. 테스트결과"              # 결과 엑셀 · HTML 리포트 · evidence/

  node scripts/load_tc.mjs "$TC" --out "$WS/{slug}/tc.json"
  node scripts/init_run.mjs --slug {slug} --ws "$WS" --device PC --engine claude-in-chrome … \
       --source-xlsx "$TC" --tc-json "$WS/{slug}/tc.json"
  RUN="$WS/{slug}/runs/{run_id}"                      # init_run 이 알려 준 회차 폴더
  # 실행 계획 승인 뒤 범위와 제외 사유: add_result.mjs --run "$RUN/run.json" --scope-file "$RUN/scope.json"
  # TC 마다: add_result.mjs --run "$RUN/run.json" … · 증적은 "$OUT/evidence/{run_id}/{TC ID}.png"
  # Playwright 엔진 회차(--engine playwright)는 시나리오마다 플랜을 써서 돌리고, 화면 캡처를 직접 본 뒤 판정을 적는다
  #   node scripts/pw_run.mjs --check                 # 브라우저 준비 확인(§5)
  #   node scripts/pw_run.mjs --plan "$RUN/plan_{시나리오ID}.json" --out "$RUN/pw_{시나리오ID}.json" \
  #        --evidence "$OUT/evidence/{run_id}"
  #   node scripts/add_result.mjs --run "$RUN/run.json" --file "$RUN/results/{TC ID}.json"
  # 다 적은 뒤: add_result.mjs --run "$RUN/run.json" --finish
  node scripts/write_results.mjs --run "$RUN/run.json" --src "$TC" \
       --out "$OUT/{코드}-TE-테스트실행결과(PC01회차)-v0.1-{YYYYMMDD}.xlsx"
  node scripts/build_report.mjs --run "$RUN/run.json" --tc "$WS/{slug}/tc.json" \
       --out "$OUT/{코드}-TE-테스트실행결과(PC01회차)-v0.1-{YYYYMMDD}.html"
  ```

  회차 기록 위치는 `init_run.mjs --ws`로, 결과 · 증적 위치는 각 스크립트의 `--out` · 증적 경로로 준다.
  test-runner의 `input/` · `_workspace/` · `output/` 폴더는 이 파이프라인에서 쓰지 않는다.
  한 TC에 화면 캡처가 여러 장이면 `{TC ID}_{구분}.png`로 더한다(창 폭 `_w390` · 위치 `_top`). 창 폭마다 따로 봐야 하는 케이스는 플랜을 폭별로 나눈다(`plan_{시나리오ID}_{순번}-w{폭}.json`) — `pw_run.mjs`에는 실행 중에 창 크기를 바꾸는 액션이 없다.
- **접속정보**(URL · 테스트 계정 · 비밀번호)는 대화로만 받고 어디에도 적지 않는다. `progress.md`에는 URL만 적는다.
- 회차 = 디바이스 1개. PC와 모바일을 다 하면 회차를 나눈다. 「Fail만 다시」는 test-runner의 재실행 회차다.
- HTML 리포트의 스타일(하우스 스타일 · 컬러 질문)은 test-runner 인테이크 그대로다.
- **완료 보고** — test-runner 형식(결과 집계 · Fail 목록과 증적 경로 · 수동 확인 목록 · 산출물 경로)에 §4의 분류를 더한다.

---

## 4. 앞 단계로 되돌리기

G 검수에서 나온 것은 설계 산출물(A ~ D)로 되돌아간다. 뒤에서만 고치지 않는다.

| 나온 것 | 어디로 |
|---|---|
| G-1 검수 지적(상 · 중) | 해당 원고 · 플로우차트 · 화면설계서를 고친다 → PRD 재빌드. E 디자인 · F 퍼블리싱을 이미 진행했으면 바뀐 화면의 시안 · 퍼블리싱 화면도 함께 고친다 |
| G-2에서 TC를 만들다 나온 `[확인 필요]`(기대결과가 문서에 없는 항목) | PRD 9절 미결로 올리거나 화면 상세의 「예외·안내 문구」를 보완한다 |
| 테스트 Fail — 구현이 설계와 다르다 | 결함 목록으로 보고한다(개발 수정 대상). 설계 문서는 그대로 둔다 |
| 테스트 Fail — 설계 문서가 틀렸거나 빠졌다 | PRD 원고 · 화면설계서를 고친다 → PRD 재빌드 → 해당 TC 수정(G-2 엑셀 버전 올림) → 재실행 회차 |
| Block — 기대결과 미정 | PRD 미결로 올리고, 결론이 난 뒤 TC를 보완한다 |
| G-4 SEO · GEO 지적 | 그 내용이 처음 정해지는 단계로 되돌린다 — 머리 정보 · 링크 · 구조화 데이터는 F, 화면 구조(큰 제목 · 답 문장 · 자주 묻는 질문 영역)와 화면별 정의(색인 · 제목 · 설명 · 구조화 데이터 타입)는 D-3 → E → F, 시안에서 생긴 구조 결함(이미지 속 글자 · 제목 위계)은 E → F, 메뉴 깊이 · 색인 범위는 D-1, 적용 값 · 대표 질의 · 표기 정본 · 측정 지표 · 정책 `POL-SEO`는 B. 퍼블리싱에서 정할 수 없는 것(도메인이 들어가는 대표 주소 · robots.txt · 사이트맵 · 분석 태그 · 리뷰 운영)은 리포트의 개발 · 운영 인계 항목으로 남긴다(`rules/seo-geo.md` §6) |

구현 결함인지 설계 결함인지 분명하지 않으면 임의로 정하지 않고 보고에서 묻는다.

## 5. 전제 조건

- G-2 — `openpyxl`(TC 엑셀 생성) · 실행기 `scripts/tc_from_json.py`.
- G-3 — Node.js, `test-runner/scripts`에서 `npm install`(exceljs · playwright). Playwright 엔진 회차는 내장 브라우저 설치가 더 필요하다
  (`npx playwright install chromium` — 수백 MB를 외부에서 내려받는다 · 준비 확인은 `node scripts/pw_run.mjs --check`). `pw_run.mjs`는 PC에 설치된 Chrome을 쓰지 못한다.
  내려받을 수 없는 환경이면 claude-in-chrome 엔진 회차로 돌린다(Chrome 연결 필요).
- G-4 — 추가 설치 없음(`scripts/seo_geo.py`는 표준 라이브러리만 쓴다). 외부 SEO · GEO 스킬은 선택 설치다(`rules/seo-geo.md` §5).
- `qa-master` 스킬과 `test-runner` 하네스는 사본이다. 정본은 원본 리포이고 갱신은 `sync-linked`로 한다(`LINKED.md`).
- 사본의 스크립트를 다른 도구에서 불러 쓸 때는 사본 폴더에 `__pycache__`가 생기지 않게 한다(`sys.dont_write_bytecode = True`).
