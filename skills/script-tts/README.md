# script-tts — 한국어 스크립트 음성 변환 스킬

발표 대본 · 내레이션 · 안내 멘트 같은 한국어 스크립트를 edge-tts 신경망 음성(선희 · 인준 · 현수)으로 읽혀 MP3로 저장하는 스킬. 장표별 파일 분할 · 문장 단위 자막(.srt) · 영문 약어 발음 사전 지원

## 한눈에 보기

| <div align="center"><sub>항목</sub></div> | <sub>내용</sub> |
|:---|:---:|
| <sub>목적</sub> | <sub>대본 텍스트를 녹음 없이 바로 음성 파일로 변환</sub> |
| <sub>이럴 때 사용</sub> | <sub>제안 PT 리허설용 음성 · 영상 내레이션 초안 · 교육 · 안내 멘트 시안</sub> |
| <sub>넣는 것</sub> | <sub>대본 `.txt` · `.md` · `.srt`(그 밖의 형식은 텍스트 추출 후) 또는 채팅에 붙인 대본</sub> |
| <sub>나오는 것</sub> | <sub>MP3 1개 또는 장표별 MP3 여러 개 · (선택) 자막 `.srt`</sub> |
| <sub>부르는 법</sub> | <sub>`스크립트 음성으로 바꿔줘` · `대본 TTS 해줘` · `/script-tts`</sub> |
| <sub>제작</sub> | <sub>김단영(dykim) — 공개 스킬 lidge-jun/cli-jaw-skills `tts`의 엔진 선택(edge-tts) · 한국어 음성 목록 참고, 내용 · 스크립트는 새로 작성</sub> |
| <sub>연계</sub> | <sub>`proposal-slide-builder` · `agent/proposal` 발표 대본 → 리허설 음성</sub> |

## 이렇게 요청

| <div align="center"><sub>상황</sub></div> | <sub>요청 예시</sub> | <sub>나오는 것</sub> |
|:---|:---:|:---:|
| <sub>대본 한 편을 음성으로</sub> | <sub>`이 발표 대본 음성 파일로 만들어줘`</sub> | <sub>`대본.mp3`(선희 · 기본 속도)</sub> |
| <sub>장표별로 나누기</sub> | <sub>`장표별로 음성 나눠줘`</sub> | <sub>`대본_01_표지.mp3` · `대본_02_추진배경.mp3` …</sub> |
| <sub>목소리 · 속도 지정</sub> | <sub>`남자 목소리로 10% 빠르게`</sub> | <sub>인준 음성 · `+10%`</sub> |
| <sub>영상 편집용</sub> | <sub>`자막 파일도 같이 만들어줘`</sub> | <sub>MP3 + 같은 이름 `.srt`</sub> |
| <sub>PPT 노트로</sub> | <sub>`이 PPT 슬라이드 노트 읽어주는 음성 만들어줘`</sub> | <sub>노트 추출 → 슬라이드별 MP3</sub> |

## 진행 단계

```
① 대본 확보 → ② edge-tts 확인 → ③ 미리 보기 · 발음 점검 → ④ 변환 → ⑤ 결과 확인 · 보고
```

| <div align="center"><sub>단계</sub></div> | <sub>하는 일</sub> | <sub>사용자 할 일</sub> | <sub>결과물</sub> |
|:---|:---:|:---:|:---:|
| <sub>① 대본 확보</sub> | <sub>파일 확인 · 붙인 대본은 `.md` 저장 · docx · pdf · pptx는 텍스트 추출</sub> | <sub>대본 전달</sub> | <sub>대본 `.md`</sub> |
| <sub>② 환경 확인</sub> | <sub>`edge-tts` 설치 여부 확인, 없으면 설치</sub> | <sub>—</sub> | <sub>—</sub> |
| <sub>③ 미리 보기</sub> | <sub>`--dry-run`으로 읽을 문장 확인 → 영문 약어 · 기호 표기 점검 → 발음 사전 적용</sub> | <sub>(필요 시) 읽기 방식 확인</sub> | <sub>정리된 낭독 문장</sub> |
| <sub>④ 변환</sub> | <sub>음성 · 속도 · 분할 · 자막 옵션으로 MP3 저장</sub> | <sub>—</sub> | <sub>MP3 · (선택) .srt</sub> |
| <sub>⑤ 보고</sub> | <sub>파일 크기 확인 · 저장 경로 · 음성 · 속도 · 사전 적용 내역 보고</sub> | <sub>들어 보고 수정 요청</sub> | <sub>—</sub> |

## 산출물

| <div align="center"><sub>파일</sub></div> | <sub>내용</sub> |
|:---|:---:|
| <sub>`<대본이름>.mp3`</sub> | <sub>대본 전체 음성(24kHz 모노) — 1분 분량 약 350KB</sub> |
| <sub>`<대본이름>_NN_<제목>.mp3`</sub> | <sub>`--split` — 구분선(`---`) · 제목(`#`)마다 1개</sub> |
| <sub>`<같은 이름>.srt`</sub> | <sub>`--srt` — 문장 단위 시작 · 끝 시각 자막</sub> |

- 납품 · 작업 산출물이면 전역 규칙 파일명(업무 `업무명-문서명-버전-작성일자.mp3`) 적용, 업무명은 처음 한 번 확인
- 읽지 않는 것: 마크다운 제목(장표 이름) · `[클릭]` 같은 대괄호 진행 신호 · URL · 코드 블록 — 각각 `--read-headings` · `--keep-brackets`로 읽게 전환

## 준비 · 설치

```bash
# 1) 엔진 설치 (1회 · 파이썬 3.9 이상)
python -m pip install edge-tts          # macOS는 python3

# 2) 스킬 설치 — 리포 루트에서
bash install-global.sh                  # 전체 일괄
cp -r skills/script-tts ~/.claude/skills/script-tts   # 이 스킬만
```

- **플러그인으로 바로 사용**: 폴더 안 `.claude-plugin/plugin.json` 포함 → `~/.claude/skills/script-tts/`에 두면 다음 Claude Code 세션부터 플러그인 `script-tts@skills-dir`로 자동 인식(마켓플레이스 등록 · 설치 명령 불필요), `/script-tts`로 호출
- **단독 실행**: `python scripts/script_tts.py 대본.md --voice 인준 --rate +10% --split --srt --dict references/pronunciation.tsv`
- **의존성**: `edge-tts`만 필요 · ffmpeg 불필요 · 인터넷 연결 필수(Microsoft 음성 서버 사용)

## 폴더 구성

```
script-tts/
├─ .claude-plugin/plugin.json   플러그인 매니페스트
├─ SKILL.md                     동작 정의 · 트리거
├─ README.md                    사용 설명서
├─ scripts/script_tts.py        변환 스크립트(정리 · 분할 · 사전 · 자막)
└─ references/pronunciation.tsv 영문 약어 기본 발음 사전
```

## 주의 · 자주 묻는 질문

- **외부 납품용 음성**: edge-tts는 공식 유료 API가 아닌 경로라 예고 없이 막힐 수 있고 상업적 이용 조건 미명시 — 고객 납품 · 외부 공개용은 정식 유료 TTS 서비스 검토
- **대본 보안**: 변환 때 대본 문장이 Microsoft 서버로 전송 — 고객명 · 개인정보가 든 대본은 변환 전 확인
- **약어를 이상하게 읽음**: `--dry-run`으로 확인 후 발음 사전에 `원문<TAB>읽기` 한 줄 추가
- **사내망에서 연결 오류**: 방화벽이 음성 서버를 막는 경우 — 다른 네트워크에서 실행

## 릴리즈노트

| <div align="center"><sub>요약내용</sub><img width="1" height="1"></div> | <sub>업데이트 일자</sub><img width="1" height="1"> | <sub>소유자</sub><img width="45" height="1"> |
|:---|:---:|:---:|
| <sub>최초 등록 — 한국어 스크립트 → MP3 변환 스킬 신설, edge-tts 음성 3종(선희 · 인준 · 현수) · 마크다운 정리 · 장표별 분할 · 문장 단위 자막 · 영문 약어 발음 사전 · 미리 보기, 플러그인 매니페스트 포함</sub> | <sub>2026.12.02</sub> | <sub>김단영</sub> |
