# PJT-SI-Lifecycle 업데이트 안내

> 이미 설치한 PC의 업데이트 방법 (2026-12-24 기준)
> 처음 설치 = [`ONBOARDING.md`](ONBOARDING.md) · 바뀐 내용 = [`README.md`](README.md) 「릴리즈노트」

## 1. 자동 업데이트 (권장)

- `ONBOARDING.md` 2.2로 등록한 PC = 매주 월요일 09:00 자동 반영(새 내용이 있을 때만) · 공유 리포는 그 전 금요일 24시에 원본 최신본으로 갱신
- PC가 꺼져 있었으면 켜진 뒤 실행 · 반영 내용은 새로 여는 Claude Code 세션부터 적용
- 실행 기록 = `~/.claude/dykim-share-update.log`
- 등록 해제 = Windows `Unregister-ScheduledTask -TaskName 'dykim-share-update' -Confirm:$false` · Mac은 `share/schedule-weekly-mac.sh` 머리말

## 2. 지금 바로 받기

```bash
cd ~/Documents/Share-Agent-Skill-dy
bash share/update.sh            # 새 내용이 있을 때만 반영
bash share/update.sh --force    # 변경이 없어도 다시 반영
```

- 하는 일 = 원격 최신본으로 리포 갱신 → 스킬 · 공유 규칙 설치 → 하네스용 스킬 사본 다시 준비(이 하네스는 `sync-linked.sh`)
- 열려 있던 세션은 다시 시작해야 새 규칙 적용

## 3. 업데이트 뒤 점검

```bash
cd ~/Documents/Share-Agent-Skill-dy/agent/PJT-SI-Lifecycle
python -m pip install -r requirements.txt   # 패키지 목록이 바뀐 경우
python scripts/doctor.py                    # 실패 0건이면 정상
```

| <div align="center"><sub>대상</sub></div> | <sub>방법</sub> |
|:---|:---:|
| <sub>외부 연동 스킬(디자인 6종 · 설치한 SEO · GEO 스킬)</sub> | <sub>세션 시작 때 하루 1회 자동 확인 · 갱신 · 현황 `python scripts/skills_update.py status` · 바로 갱신 `python scripts/skills_update.py update`</sub> |
| <sub>Astryx</sub> | <sub>자동 갱신 대상 제외 · 디자인 작업 폴더마다 판 고정 · 현황 `python scripts/design_track.py astryx status --ws "{작업 폴더}"`</sub> |
| <sub>`si-lifecycle` mod(설치한 PC)</sub> | <sub>mod가 바뀐 업데이트 뒤 제거 → 다시 설치(`GUIDE.md` 4.4 명령)</sub> |
| <sub>A2UI 입력 폼(웹 화면 연동을 쓰는 경우)</sub> | <sub>폼 템플릿(`templates/a2ui/`)이 바뀐 업데이트 뒤 `python -X utf8 scripts/validate_a2ui.py` → `[PASS]` 확인 · 바뀐 폼 = `README.md` 「릴리즈노트」 · 사용 규칙 `GUIDE.md` 4.5</sub> |

- 무엇이 바뀌었는지 = `README.md` 「릴리즈노트」 · 결정 배경 = `HISTORY.md`

## 4. 원본 리포를 쓰는 관리자

- 받기 = 원본 리포에서 `git pull`
- 스킬 사본이 바뀐 경우 = 하네스 폴더에서 `bash ./sync-linked.sh`(Windows PowerShell `./sync-linked.ps1`) · 기준 커밋 `LINKED.md`
- 사본 폴더(`.claude/skills/` · `screen-spec-id/` · `test-runner/`) 직접 수정 금지 — 원본 스킬 · 하네스를 고친 뒤 동기화

## 5. 예전 방식으로 설치한 PC

- 예전 안내 = 스킬 폴더 `~/.claude/skills/feature-spec`에 받아 쓰던 방식 — 지금은 미사용
- 옮기는 순서 = `ONBOARDING.md` 2절로 새로 설치 → 하네스 폴더에서 시작 → 옛 스킬 폴더 `~/.claude/skills/feature-spec`와 옛 설정 폴더 `~/.etribe/` 삭제(지금 판은 둘 다 미사용)
- 옛 방식으로 만든 산출물(`01. 공통 기능/` 등)은 원래 작업 폴더에 그대로 유지 · 이동 불필요

## 6. 문제 해결

| <div align="center"><sub>증상</sub></div> | <sub>해결</sub> |
|:---|:---:|
| <sub>`update.sh`에서 `fatal:` 오류</sub> | <sub>인터넷 · GitHub 로그인 확인 후 재실행</sub> |
| <sub>리포 폴더 안에서 고친 파일의 원상 복귀</sub> | <sub>업데이트가 리포 내용으로 복원하는 동작 · 수정 제안은 관리자에게 전달</sub> |
| <sub>새 규칙 · 단계 미표시</sub> | <sub>새 세션 열기 · 그래도 같으면 `bash share/update.sh --force`</sub> |
| <sub>자동 업데이트 미실행</sub> | <sub>실행 기록 `~/.claude/dykim-share-update.log` 확인 · 등록 명령 재실행(`ONBOARDING.md` 2.2)</sub> |
| <sub>`ModuleNotFoundError`</sub> | <sub>하네스 폴더에서 `python -m pip install -r requirements.txt`</sub> |
| <sub>스킬 사본 없음(요구사항 · IA · 회의록 등)</sub> | <sub>`bash share/update.sh --force` · 원본 리포는 `bash ./sync-linked.sh`</sub> |
