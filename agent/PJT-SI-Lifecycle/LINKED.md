# 포함한 사본 — 출처와 갱신

단계가 쓰는 스킬 7종 · 하네스 2종을 이 리포에 사본으로 포함. 정본은 원본 리포 `Dykim-Agents-Skills`

| 이 리포의 경로 | 원본 리포의 경로 | 쓰는 단계 |
|---|---|---|
| `.claude/skills/requirements-generator/` | `skills/requirements-generator/` | A 요구사항 정의 — 요구사항 추출 · 정의(요구사항 정의서 엑셀) |
| `.claude/skills/flowchart-defense/` | `skills/flowchart-defense/` | C Service Flow — 흐름도 방어설계 점검 · 고객 제공 플로우차트 검토 (스킬로 자동 로드) |
| `.claude/skills/ia-builder/` | `skills/ia-builder/` | D-1 IA 생성 (Claude Code가 이 폴더에서 스킬로 자동 로드) |
| `screen-spec-id/` | `agent/screen-spec-id/` | D-2 화면코드 — 화면ID 채번 · 화면명세서 생성 |
| `.claude/skills/qa-master/` | `skills/qa-master/` | G-1 검수(QA 검토 — PRD · 화면설계 · Service Flow) · G-2 테스트케이스 생성 |
| `test-runner/` | `agent/test-runner/` | G-3 테스트 실행 및 결과 기입 — G-2 TC 엑셀에 결과 기입 |
| `.claude/skills/meeting-minutes/` | `skills/meeting-minutes/` | H-2 회의록 — 녹취록 · 메모 · 회의자료 → 회의록 엑셀(표준 양식) |
| `.claude/skills/weekly-report/` | `skills/weekly-report/` | H-3 정기보고 — 주간보고 PPT(W1 / W2 양식) |
| `.claude/skills/wbs-generator/` | `skills/wbs-generator/` | H-4 WBS — 작업 분해 구조 엑셀(표지 · 사용안내 · 개정이력 · 요약 · WBS · 공휴일) · `scripts/pm_ledger.py`가 이 양식을 불러 구글 시트 호환으로 다듬고 HTML 판 추가 · H-5 통합관리대장의 WBS 시트도 같은 양식 |

- 기준 커밋: `0cee409` (2026-12-03 동기화)
- 2026-12-03 사본 9종 전부 기준 커밋의 추적 파일과 내용 일치 확인(줄바꿈 차이 제외)
- 갱신: 이 폴더가 든 원본 리포(`../..` — 2026-12-03 원본 리포의 `agent/PJT-SI-Lifecycle/`로 이동)를 기준으로 `./sync-linked.ps1` 또는 `bash ./sync-linked.sh` 실행 · 원본 경로가 다르면 첫 인자로 전달
- 원본 리포는 `agent/*/.claude/skills/`를 추적하지 않음 — 스킬 사본 7종(`.claude/skills/`)은 원본 리포를 새로 받은 뒤 위 동기화로 다시 채우기(`scripts/pm_ledger.py`는 `wbs-generator` 사본이 있어야 엑셀 생성 가능)
- 사본 직접 수정 금지 · 고칠 것은 원본 리포에서 수정한 뒤 동기화 — 직접 고친 내용은 다음 동기화 때 사라짐
- 사본 안의 문서가 가리키는 원본 리포 경로(`../../skills/…` · `../proposal/…` 등)는 이 리포에 없는 경로 · 이 리포에서의 대응은 `rules/project-kickoff.md` · `rules/qa-track.md` · `rules/communication.md`의 「달라지는 것」 항목이 기준
- 동기화는 사본 폴더를 비우고 원본의 추적 파일로 다시 채우는 방식 · 끝나면 위 「기준 커밋」 줄이 갱신됨

## 외부 연동 스킬 — 사본 미수록 (E 디자인)

E 디자인(`rules/design-track.md`)이 쓰는 디자인 스킬 6종. 리포에 사본을 두지 않고 Claude Code에 플러그인 · 스킬로 설치해 사용 — 갱신이 잦고 분량이 커서 사본이 금방 낡기 때문

| 스킬 | 원본 깃허브 | 라이선스 | 설치 | 쓰는 단계 |
|---|---|---|---|---|
| `ui-ux-pro-max` | nextlevelbuilder/ui-ux-pro-max-skill | MIT | `claude plugin marketplace add nextlevelbuilder/ui-ux-pro-max-skill` → `claude plugin install ui-ux-pro-max@ui-ux-pro-max-skill` | E-1 자료 조사 |
| `impeccable` | pbakaus/impeccable | Apache-2.0 | `claude plugin marketplace add pbakaus/impeccable` → `claude plugin install impeccable@impeccable` | E-1 · E-2 · E-3 제작(작업 · 읽기 화면) · 기준 문서 · 검사 |
| `taste-skill` | Leonxlnx/taste-skill | MIT | `claude plugin marketplace add Leonxlnx/taste-skill` → `claude plugin install taste-skill@taste-skill` | E-1 · E-2 · E-3 설득 화면 제작 · 마감 게이트 |
| `hallmark` | Nutlope/hallmark | MIT | `claude plugin marketplace add Nutlope/hallmark` → `claude plugin install hallmark@hallmark` | E-2 · E-3 AI 티 점검 |
| `web-design-guidelines` | vercel-labs/agent-skills (`skills/web-design-guidelines`) | MIT | 그 폴더를 `~/.claude/skills/web-design-guidelines/`에 복사(또는 `npx skills add https://github.com/vercel-labs/agent-skills --skill web-design-guidelines`) | E-2 · E-3 규칙 검사 |
| `frontend-design` | anthropics/claude-plugins-official (`plugins/frontend-design`) | Apache-2.0 | `claude plugin install frontend-design@claude-plugins-official` | E-2 빠른 시안 · 대체 제작 |

- 설치 여부 · 스킬 폴더 · 없을 때의 대체 방법: `python scripts/design_track.py skills`
- 규칙 문서에 적은 스킬의 명령 이름은 2026-12-03 판 기준(ui-ux-pro-max 2.15.0 · impeccable 4.13.1 · hallmark 2.0.0 · web-design-guidelines 1.1.0 · frontend-design 1.1.1 · taste-skill은 2026-12-06 판 2.5.1) · 스킬이 바뀌면 그 시점의 스킬 `SKILL.md`가 정본
- **최신 판 확인 · 갱신 = 하루 1회 자동**(`scripts/skills_update.py daily`) — 이 폴더에서 연 세션의 시작 훅(`.claude/settings.json` · 뒤에서 실행)과 E 디자인 준비 점검(`design_track.py skills`)이 호출 · 그날 이미 했으면 생략
  - 플러그인 5종: `claude plugin marketplace update {마켓}` → `claude plugin update {플러그인}@{마켓}` · 적용은 다음 세션부터
  - `web-design-guidelines`: 원본 깃허브의 `skills/web-design-guidelines` 폴더를 받아 내용이 다를 때만 교체(줄바꿈 차이는 같은 내용으로 판정 · 다른 폴더에 연결된 스킬 폴더는 미교체)
  - 미설치 스킬은 자동 설치 대상 제외(설치 명령만 안내) · 실패는 단계를 막지 않고 1시간 뒤부터 재시도
- `taste-skill`: Node.js 22 이상 · Chrome 필요 · 키트(그 스킬의 `assets/` · 2.5.1 기준 파일 1,594개 · 약 39 MB)를 디자인 작업 폴더에 복사해 사용 — `python scripts/design_track.py kit --ws "{작업 폴더}"` · 사본 위치는 작업 폴더와 내보낸 시안 폴더(`output/`)뿐 · 리포 미수록
  - 키트 파일 무수정 사용(그 스킬의 마감 게이트가 수정본 · 옛 판 사본을 면제 없이 차단) · 스킬 갱신 뒤 `kit --check`로 판 대조 → `kit`으로 갱신
  - 플러그인 설치만 사용 — 원본 저장소의 설치 스크립트와 세션 종료 훅 방식은 미사용 · 마감 게이트는 규칙대로 직접 실행(`rules/design-track.md` §2)
  - 스크립트의 인터넷 사용(2.5.1에서 확인한 것): 아이콘 세트 내려받기 · 대체 사진 검색과 내려받기 · 화면의 웹폰트 — 사진 검색어에 고객사 · 프로젝트 이름 사용 금지

## 외부 연동 패키지 — 사본 미수록 (E 디자인의 작업 화면)

| 패키지 | 원본 깃허브 | 라이선스 | 설치 | 쓰는 단계 |
|---|---|---|---|---|
| Astryx (`@astryxdesign/core` · `@astryxdesign/cli`) | meta/astryx | MIT | `python scripts/design_track.py astryx setup --ws "{작업 폴더}"` — 디자인 작업 폴더의 `astryx/`에 npm 설치 | E-1 자료 조사(작업 화면의 틀) · E-2 · E-3 작업 화면(참고 / 제작) |

- 스킬이 아닌 npm 패키지(React 19 컴포넌트 · 페이지 템플릿 · 테마 · CLI) · Node.js 22.13 이상 · 2026-12-09 기준 0.7.21(베타)
- 판 고정: 프로젝트마다 처음 설치한 판을 작업 폴더 `package.json`에 고정 · 하루 1회 자동 갱신 대상 제외 · 올리기 = `astryx setup --upgrade`(확정한 화면이 있으면 사용자에게 알린 뒤)
- 사본 위치: 작업 폴더의 `astryx/node_modules/`(약 200 MB)뿐 · 리포 미수록 · 산출물 폴더에는 화면 원본 · 테마 · `package.json`만 수록
- 한 파일 내보내기(`experimental export`)는 그 도구의 실험 기능 — 패치 판에서 변경 가능 · 그래서 판 고정
- 그 저장소의 Claude Code 플러그인(안내 한 장짜리 스킬)은 미설치 — 명령은 `design_track.py astryx run`이 작업 폴더의 판으로 호출
- CLI의 인터넷 사용(0.7.21 설치본에서 확인한 것): 누락 신고 공개 전송(`gap-report --confirm-public` — 하네스 도구가 차단) · 공개 글 읽기(`blog`) · 주소로 받는 공유 테마 · 화면이 쓴 바깥 주소 이미지 받기 · 설치(npm 저장소)
  - 지금 확인 `python scripts/skills_update.py status --refresh`(바꾸지 않고 견주기) · 지금 갱신 `python scripts/skills_update.py update` · 끄기 환경 변수 `PJT_SKILLS_UPDATE=off`
  - 확인 기록: `{Claude 설정 폴더}/pjt-si-lifecycle/skills-update.json` · `skills-update.log`(리포 밖)
  - 받아 오는 곳 정본 = `scripts/skills_update.py`의 `SOURCES` · 대상 스킬 정본 = `scripts/design_track.py`의 `SKILLS`(디자인) · `scripts/seo_geo.py`의 `SKILLS`(SEO · GEO) — 외부 연동 스킬을 더하면 정본과 이 문서의 표에 같은 날 등록
- 원본 리포 `Dykim-Agents-Skills`를 쓰는 환경: 원본 깃허브의 변경을 매일 확인해 원본 리포 `skills/` 백업과 그 PC 설치본에 반영하는 동기화(`upstream-skills/sync.sh` · ui-ux-pro-max는 `share/uiux-upstream-sync.sh`)가 따로 실행 — 위 자동 갱신과 겹쳐도 결과 동일
- 스킬 문서 · 스크립트의 내용은 이 리포에 미수록 — 이 리포의 규칙은 스킬 사이 역할 분담과 이 파이프라인에서 달라지는 것만 기술

## 외부 연동 스킬 — 사본 미수록 (G-4 SEO · GEO · 선택 설치)

G-4 SEO · GEO 점검(`rules/seo-geo.md` §5)이 보조로 쓰는 스킬 7종. 없어도 `scripts/seo_geo.py`만으로 G-4 진행 — 사람 확인의 판단과 고칠 내용의 초안을 돕는 용도. 리포에 사본 미수록

| 스킬 | 원본 깃허브 (폴더) | 라이선스 | 맡는 항목 | 쓰는 단계 |
|---|---|---|---|---|
| `technical-seo-checker` | aaron-he-zhu/aaron-marketing-skills (`seo-geo/tune/technical-seo-checker`) | Apache-2.0 | 1 크롤링 · 색인 · 2 속도 · 모바일 | G-4(운영 · 스테이징 주소가 생긴 뒤) |
| `on-page-seo-checker` | 같은 저장소 (`seo-geo/tune/on-page-seo-checker`) | Apache-2.0 | 1 · 3 · 6의 화면 단위 판단 | G-4 |
| `site-structure-optimizer` | 같은 저장소 (`seo-geo/tune/site-structure-optimizer`) | Apache-2.0 | 3 내부 링크 | G-4 · D-1 되돌리기 |
| `serp-markup-builder` | 같은 저장소 (`seo-geo/implement/serp-markup-builder`) | Apache-2.0 | 4 FAQ · 구조화 데이터 | G-4 · F 되돌리기 |
| `geo-content-optimizer` | 같은 저장소 (`seo-geo/implement/geo-content-optimizer`) | Apache-2.0 | 6 답 먼저 구조 · 11 AI 답변 노출 | G-4 · D-3 되돌리기 |
| `customer-research` | coreyhaines31/marketingskills (`skills/customer-research`) | MIT | 5 구매 의도 | B PRD(대표 질의 정리) · G-4 |
| `analytics` | 같은 저장소 (`skills/analytics`) | MIT | 12 측정 | G-4(추적 계획 초안 · 개발 · 운영 인계 자료) |

- 준비 점검: `python scripts/seo_geo.py skills`(네트워크 미사용 · 상태 = 설치 / 확인 필요 / 미설치)
- **설치 = 사용자 확인 뒤 · 스킬 폴더 단위**: `python scripts/skills_update.py install --only {스킬 이름} …` — 원본 깃허브에서 그 폴더만 받아 이 리포의 `.claude/skills/{스킬 이름}/`에 수록(원본 리포의 추적 제외 경로) · 저장소 맨 위 LICENSE · NOTICE 사본과 출처 표시 `.source.json`(저장소 · 브랜치 · 폴더 · 받은 시각) 동봉 · 같은 이름의 폴더가 이미 있으면 생략 · 다른 위치는 `--dest {스킬 폴더}`
- **저장소의 플러그인 통째 설치 금지** — 한 묶음에 다른 분야 스킬 수십 ~ 백여 개와 명령 동반 · aaron 쪽 플러그인은 전 프로젝트에 적용되는 훅 동반 · 저장소가 안내하는 `npx skills add`는 설치 통계 전송과 설치 범위 미확인으로 미사용
- **최신 판 확인 · 갱신 = 위 디자인 스킬과 같은 하루 1회 자동**(`scripts/skills_update.py daily`) — `install`로 받은 폴더(출처 표시가 맞는 폴더)만 내용이 다를 때 교체 · 이름만 같은 다른 스킬 폴더와 플러그인 안의 같은 이름 스킬은 대상 제외 · 미설치 스킬은 대상 제외 · 판 고정 = 스킬 폴더에 `.pin` 파일
- 확인한 판(2026-12-04 사전 조사): aaron-marketing-skills 20.2.0 · marketingskills 2.14.30(`customer-research` 2.0.9) · 그 뒤 판은 갱신 때 바뀐 내용 확인 대상
- 등록 제외와 사유: 7 브랜드 정보 일관성 = aaron `entity-registry`(프로젝트 `memory/` 폴더를 차지하는 계층 소속) · 8 콘텐츠 갱신 = aaron `content-writer`(일반 글쓰기 요청에도 발동) · 9 링크 · 언급 = coreyhaines `link-building`(유료 게재 구매처 안내 포함) · aaron `offsite-signal-analyzer`(백링크 자료 연결 필요) · 10 리뷰 = 전용 스킬 부재 · coreyhaines `seo-audit` · `schema` · `ai-seo` = aaron 쪽과 중복 — 네 항목은 `seo_geo.py`의 자동 점검 + 사람 확인 + 운영 인계로 처리
- 대상 스킬 정본 = `scripts/seo_geo.py`의 `SKILLS` · 스킬 문서 · 스크립트의 내용은 이 리포에 미수록 · 스킬 문서의 지시 가운데 `rules/seo-geo.md` §7의 금지 사항과 부딪히는 것은 미적용
