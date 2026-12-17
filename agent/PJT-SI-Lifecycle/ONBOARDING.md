# PJT-SI-Lifecycle 설치 · 시작 안내

> 처음 쓰는 사람을 위한 설치부터 첫 요청까지의 절차 (2026-12-17 기준)
> 단계 구성 · 흐름 · 요청 방법 = [`GUIDE.md`](GUIDE.md) · 업데이트 = [`UPDATE-GUIDE.md`](UPDATE-GUIDE.md) · 전체 소개 = [`README.md`](README.md)

- 계정 · 접속 정보 설정 불필요 — 작성 규칙(`guides/`) · 양식 · 생성 스크립트 · 스킬 사본이 모두 리포 안에 포함
- 설치 소요 시간 약 10분(선택 도구 제외)

## 1. 준비물

| <div align="center"><sub>준비물</sub></div> | <sub>내용</sub> |
|:---|:---:|
| <sub>Claude Code</sub> | <sub>터미널(CLI) · 데스크톱 앱 · IDE 확장 중 하나 · Claude Code를 쓸 수 있는 계정으로 로그인</sub> |
| <sub>Git</sub> | <sub>macOS = 기본 포함(없으면 `xcode-select --install`) · Windows = [Git for Windows](https://git-scm.com/download/win)(Git Bash 포함)</sub> |
| <sub>Python 3.9 이상</sub> | <sub>생성 · 점검 스크립트 실행 · macOS · Linux는 `python3` · Windows는 [python.org](https://www.python.org/downloads/) 설치본</sub> |

- 명령 예시 = bash 기준(macOS 터미널 · Windows Git Bash) · Windows PowerShell의 `bash`는 WSL일 수 있어 사용 금지
- 명령의 `python` 낱말 = macOS · Linux에서 `python3` · Windows에서 스토어 안내로 넘어가면 `py -3`

## 2. 설치 (처음 한 번)

### 2.1 리포 받기 · 내 Claude Code에 반영

```bash
# 1) 받기 — 처음 한 번 GitHub 로그인 창 표시
cd ~/Documents
git clone https://github.com/dnygkim/Share-Agent-Skill-dy.git
cd Share-Agent-Skill-dy

# 2) 반영 — 스킬 · 공유 규칙 · 하네스용 스킬 사본
bash share/update.sh
```

- `update.sh`가 이 하네스의 스킬 사본 7종(`agent/PJT-SI-Lifecycle/.claude/skills/`)까지 함께 준비
- 원본 리포를 쓰는 관리자 = 원본 리포의 같은 폴더(`agent/PJT-SI-Lifecycle/`)에서 시작 · 스킬 사본은 `bash ./sync-linked.sh`(Windows PowerShell `./sync-linked.ps1`)로 준비

### 2.2 주 1회 자동 업데이트 등록 (권장)

```powershell
# Windows (PowerShell)
powershell -ExecutionPolicy Bypass -File share\schedule-weekly-windows.ps1
```

```bash
# Mac (터미널)
bash share/schedule-weekly-mac.sh
```

- 등록 후 매주 월요일 09:00에 새 내용이 있을 때만 받아서 반영 · 업데이트 방법 전체는 `UPDATE-GUIDE.md`

### 2.3 Python 패키지 · 환경 점검

```bash
cd ~/Documents/Share-Agent-Skill-dy/agent/PJT-SI-Lifecycle
python -m pip install -r requirements.txt
python scripts/doctor.py
```

- 패키지 4종 = `openpyxl`(엑셀 산출물) · `python-pptx`(주간보고 PPT) · `python-docx`(Service Flow 검토 리포트) · `holidays`(WBS 공휴일 · 없어도 실행)
- macOS에서 `externally-managed-environment` 오류 = 가상 환경 안에서 설치(`python3 -m venv .venv` → `source .venv/bin/activate` → `python -m pip install -r requirements.txt`)
- `doctor.py` 결과 = 항목마다 한 줄([통과] · [주의] · [실패] · [생략]) · 실패 0건이면 준비 완료 · 주의는 선택 도구 미설치처럼 진행 가능한 항목
- `doctor.py` 옵션 = `--offline`(인터넷이 필요한 점검 생략) · `--no-chrome`(Chrome 점검 생략) · `--no-samples`(견본 재생성 점검 생략)

## 3. 시작하기

```bash
cd ~/Documents/Share-Agent-Skill-dy/agent/PJT-SI-Lifecycle
claude
```

- 데스크톱 앱 · IDE에서는 이 하네스 폴더를 작업 폴더로 선택 · 다른 폴더에서 열면 하네스 규칙(`CLAUDE.md`) 미로딩
- 처음 열 때 폴더 신뢰 확인이 뜨면 허용 · 세션 시작 때 외부 연동 스킬의 최신 판 확인이 뒤에서 하루 1회 실행(`.claude/settings.json`)

### 3.1 첫 요청 예시

| <div align="center"><sub>하려는 일</sub></div> | <sub>요청 예시</sub> |
|:---|:---:|
| <sub>신규 서비스를 처음부터</sub> | <sub>`테스트커머스 서비스 기획해줘` · `새 프로젝트 시작`</sub> |
| <sub>한 단계만</sub> | <sub>`이 회의록으로 요구사항 정의서 만들어줘` · `화면코드 생성` · `TC 뽑아줘`</sub> |
| <sub>기능 하나의 PRD · SB</sub> | <sub>`A-02 PRD 만들어줘` · `A-04 기획해줘` · `A-01 PRD에서 SB 생성`</sub> |
| <sub>어드민 · 챗봇 화면</sub> | <sub>`관리자 화면 SB` · `어드민 정의서로 PRD` · `챗봇 SB 만들고 싶어`</sub> |
| <sub>수시 문서</sub> | <sub>`산출물 규정 정해줘` · `회의록 작성해줘` · `이번 주 주간보고 만들어줘` · `WBS 만들어줘`</sub> |
| <sub>이어서</sub> | <sub>`테스트커머스 이어서 진행해줘` · `어디까지 했지`</sub> |

- 응답 순서 = 해석한 단계와 쓰는 스킬 · 도구 제시 → 앞 단계 산출물 확인 → 산출물 형태 확인 → 실행 · 단계마다 결과 확인 후 확정(GATE)
- 기능 ID 요청(기본 모드)은 작성자명부터 확인
- 단계 전체 표 · 흐름 도식 = `GUIDE.md` · 요청 예시 전체 = `README.md` 「이렇게 요청」 · 견본 = `samples/README.md`

### 3.2 산출물 저장 위치

| <div align="center"><sub>모드</sub></div> | <sub>저장 위치</sub> |
|:---|:---:|
| <sub>프로젝트 착수 · 단계 단독 작업</sub> | <sub>`output/{slug}/` · 진행 중인 프로젝트가 없는 단독 작업은 `output/_single/` · 리포 반영 제외 폴더</sub> |
| <sub>기능 단위(기본 모드)</sub> | <sub>작업 폴더의 `01. 공통 기능/{카테고리}/PRD/` · `SB/`</sub> |
| <sub>어드민 SB</sub> | <sub>`~/Downloads/SB_어드민/` + 작업 폴더의 `90. 어드민/SB/`</sub> |

## 4. 선택 도구 — 필요한 단계에서만

| <div align="center"><sub>도구</sub></div> | <sub>쓰는 단계</sub> | <sub>준비</sub> |
|:---|:---:|:---:|
| <sub>Node.js</sub> | <sub>F 퍼블리싱 SCSS 컴파일 · G-3 테스트 실행</sub> | <sub>SCSS = `npm install --save-dev sass` · 테스트 실행 = `test-runner/scripts`에서 `npm install` · `npx playwright install chromium webkit`</sub> |
| <sub>Chrome</sub> | <sub>Figma 전송 파일의 글자 측정 · 화면 캡처(발송용 이미지 · 레퍼런스)</sub> | <sub>다른 위치의 설치본은 환경 변수 `CHROME_PATH`</sub> |
| <sub>Figma MCP</sub> | <sub>C 플로우차트 · D-3 화면설계서의 Figma 파일 생성</sub> | <sub>Claude Code에 Figma MCP 서버 연결 · 미연결이면 Mermaid 문서 · HTML까지만 생성</sub> |
| <sub>디자인 스킬 6종</sub> | <sub>E 디자인</sub> | <sub>설치 명령 `LINKED.md` · 설치 여부와 없을 때의 대체 방법 `python scripts/design_track.py skills` · 최신 판 확인 · 갱신은 하루 1회 자동</sub> |
| <sub>Astryx</sub> | <sub>E 디자인의 작업 화면(틀 · 부품)</sub> | <sub>npm 패키지 · 디자인 작업 폴더마다 `python scripts/design_track.py astryx setup --ws "{작업 폴더}"` · Node.js 22.13 이상</sub> |
| <sub>SEO · GEO 스킬 7종</sub> | <sub>G-4 SEO · GEO 점검 보조</sub> | <sub>없어도 진행 · 설치는 확인 뒤 `python scripts/skills_update.py install --only {스킬 이름}` · 목록 `rules/seo-geo.md` §5</sub> |
| <sub>`si-lifecycle` mod</sub> | <sub>저장 직후 규칙 점검(경고만) · 입력창 위 단계 표시 줄</sub> | <sub>하네스 폴더에서 `claude plugin install si-lifecycle --marketplace ./` · 범위별 명령 `GUIDE.md` 4.4</sub> |
| <sub>Static Pretendard</sub> | <sub>종전 2560 시트의 Figma 임포트 때 볼드 유지</sub> | <sub>Static OTF/TTF 설치 후 Figma 재시작</sub> |

## 5. 문제 해결

| <div align="center"><sub>증상</sub></div> | <sub>해결</sub> |
|:---|:---:|
| <sub>`python` 명령 없음</sub> | <sub>macOS · Linux = `python3` · Windows = python.org 설치(설치 화면의 「Add python.exe to PATH」 선택) · 스토어 안내로 넘어가면 `py -3`</sub> |
| <sub>`externally-managed-environment`</sub> | <sub>가상 환경 안에서 설치(2.3)</sub> |
| <sub>`ModuleNotFoundError`(openpyxl 등)</sub> | <sub>하네스 폴더에서 `python -m pip install -r requirements.txt` 재실행</sub> |
| <sub>`share/update.sh` 없음</sub> | <sub>리포 맨 위 폴더(`Share-Agent-Skill-dy`)에서 실행</sub> |
| <sub>Windows에서 `bash` 실행 시 WSL 안내</sub> | <sub>Git Bash에서 실행</sub> |
| <sub>요청에 반응 없음 · 단계 해석 없이 일반 답변</sub> | <sub>하네스 폴더(`agent/PJT-SI-Lifecycle`)에서 세션을 열었는지 확인</sub> |
| <sub>스킬 사본(요구사항 · IA · 회의록 등) 없음</sub> | <sub>`bash share/update.sh --force`로 다시 준비 · 원본 리포는 `bash ./sync-linked.sh`</sub> |
| <sub>`[ERROR] 작성 규칙 파일 부재`</sub> | <sub>`guides/` 폴더 누락 · `bash share/update.sh --force`</sub> |
| <sub>`doctor.py`의 [실패]</sub> | <sub>그 줄의 근거대로 조치 후 재실행</sub> |
| <sub>Figma 임포트 후 볼드 해제</sub> | <sub>Static Pretendard 설치 후 Figma 재시작(`HISTORY.md` §10.3)</sub> |

- 그 밖의 질문 = `README.md` 「자주 묻는 질문」

## 6. 주의

- 리포 폴더 안의 파일 직접 수정 금지 — 업데이트 때 리포 내용으로 복원 · 새로 만든 산출물 폴더(`output/` · `01. 공통 기능/` · `90. 어드민/`)는 유지 · `screen-spec-id/` · `test-runner/` 안에 새로 만든 파일은 업데이트 때 삭제
- 고객 자료(RFP · 회의록 · 산출물)는 `output/`에 보관 — 리포 반영 제외 폴더 · 기본 모드 산출물 폴더(`01. 공통 기능/` · `90. 어드민/`)도 리포에 올리지 않기
- 규칙 · 양식 개선 제안은 관리자에게 전달 — 정본 수정은 원본 리포에서 진행
