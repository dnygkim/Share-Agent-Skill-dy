# templates/prd-trace — 추적형 PRD 양식

프로젝트 착수 B PRD 단계의 기본 규격인 추적형 PRD를 만드는 양식 폴더. `docs/`의 원고 양식을 채우면 `scripts/build_prd.py`가 `assets/`의 표시 계층과 묶어 HTML 한 파일로 생성. 작성 규칙 정본은 `guides/prd-trace-guide.md`

> **출처** 사내 프로젝트의 PRD 페이지 `https://21gram-prd.pages.dev/` (열람 비밀번호 필요 · 2026.11.30 열람) · 사용자 지시 「PRD 샘플은 아래 페이지를 샘플이자 기본으로」로 채택
> 화면 모양과 동작을 만드는 표시 계층만 수록 · 원본 페이지의 본문(고객 프로젝트 내용)은 미수록

## 들어 있는 것

| <div align="center"><sub>경로</sub></div> | <sub>내용</sub> | <sub>쓰는 때</sub> |
|:---|:---:|:---:|
| <sub>`docs/prd.config.json`</sub> | <sub>표지 · 버전 · 채널 · 라벨 설정 양식</sub> | <sub>B PRD · `init_project.py`가 서비스명 · 코드 · 작성자를 채워 복사</sub> |
| <sub>`docs/README.md` · `01_PRD.md` · `03_REQUIREMENTS.md` · `05_POLICY.md` · `02_DATA_MODEL.md` · `04_PROJECT_SPEC.md` · `99_HISTORY.md`</sub> | <sub>B PRD 원고 양식 7종 · 표 열과 작성 안내 주석 포함</sub> | <sub>B PRD · `init_project.py`가 `output/{slug}/B. PRD/원고/`에 복사</sub> |
| <sub>`docs/06_IA.md`</sub> | <sub>IA 장 원고 양식</sub> | <sub>D-1 IA 확정 뒤 원고 폴더에 직접 복사</sub> |
| <sub>`docs/01-1_화면상세_FO.md`</sub> | <sub>화면 상세 장 원고 양식(채널마다 1개)</sub> | <sub>D-3 화면설계 · 채널 코드로 이름을 바꿔 복사하고 `prd.config.json`의 `channels`에 등록</sub> |
| <sub>`assets/base.css` · `trace.css`</sub> | <sub>표지 · 장 탭 · 표 · 영향 범위 판 스타일</sub> | <sub>빌드 때 결과 HTML에 포함</sub> |
| <sub>`assets/trace.js`</sub> | <sub>연결 계산 · 찾기 · 목록 장 · 점검 장 · 영향 범위 판 스크립트</sub> | <sub>빌드 때 결과 HTML에 포함</sub> |
| <sub>`assets/font.css`</sub> | <sub>Pretendard Variable 글꼴 블록(OFL 1.1 · `THIRD-PARTY-NOTICES.md`)</sub> | <sub>빌드 때 포함 · `--no-font`로 제외</sub> |

## 쓰는 법

```bash
python scripts/init_project.py --name "테스트커머스" --slug test-commerce --code TCM --device both --author "김기획"
python scripts/build_prd.py "output/test-commerce/B. PRD/원고" --check     # 점검만
python scripts/build_prd.py "output/test-commerce/B. PRD/원고"             # HTML 생성
```

- 양식의 `<!-- … -->` 안내 주석은 결과에 미출력 · 지우지 않아도 무방
- 양식을 채우지 않은 상태로도 빌드 가능 · 장 구성과 화면 모양 미리 보기 용도
- 견본(가상 서비스) = `samples/pipeline/B_prd/`

## 표시 계층에서 고친 곳

원본 페이지의 스타일 · 스크립트를 그대로 옮기고 프로젝트에 묶인 값만 변경. 원본 페이지가 바뀌어 다시 옮길 때 같은 치환 필요

| <div align="center"><sub>파일</sub></div> | <sub>고친 곳</sub> | <sub>바꾼 내용</sub> |
|:---|:---:|:---:|
| <sub>`trace.js`</sub> | <sub>ID 정규식</sub> | <sub>고정 정규식 → `window.PRD_CFG.rx`(빌드가 요구 · 정책 · 공통 기능 · 화면 ID 형식으로 조립) · 기본값은 일반형</sub> |
| <sub>`trace.js`</sub> | <sub>화면 범위 표기(`A~B`) 풀이</sub> | <sub>6자리 고정 → 길이와 앞부분이 같은 화면 ID 범위 · 특정 화면 ID 예외 처리 삭제</sub> |
| <sub>`trace.js`</sub> | <sub>고객 호칭 · 내부안 라벨</sub> | <sub>「미결({고객명} 확인)」 · 「{회사명} 안」 → `PRD_CFG.qLabel`(기본 고객 확인) · `PRD_CFG.proposal`(기본 제안)</sub> |
| <sub>`trace.js`</sub> | <sub>장 판정</sub> | <sub>장 id(`D011`~`D013` · `D05` · `D02`) 직접 비교 → `data-kind`(`screens` · `policy` · `data`) · 화면 상세 장 수 제한 해소</sub> |
| <sub>`trace.js`</sub> | <sub>블록 종류</sub> | <sub>특정 판 번호에 묶인 블록 종류의 라벨 · 분리 규칙 삭제</sub> |
| <sub>`trace.js`</sub> | <sub>찾기 칸 예시 ID · 화면 문구 13곳</sub> | <sub>예시 → `PRD_CFG.sample` · 문구는 명사형 종결로 변경(전역 문체 규칙)</sub> |
| <sub>`trace.css`</sub> | <sub>모음 목록 라벨 1곳 · 색 2곳</sub> | <sub>고객명이 든 라벨 → 「고객 확인」 · 미결 라벨 색 → `var(--warn)`</sub> |
| <sub>`base.css` · `font.css`</sub> | <sub>—</sub> | <sub>변경 0건(원문 그대로)</sub> |

- `build_prd.py`가 넣는 설정 = `<script>window.PRD_CFG = {rx, scr, qLabel, proposal, sample}</script>` · 스크립트 바로 앞
- 색 변경 = `prd.config.json`의 `colors.primary`(→ `--black` · 표지와 영향 범위 판) · `colors.secondary`(→ `--warn` · 미결 라벨)

## 빌드가 붙이는 표식

표시 계층이 읽는 것 · 원고 양식의 열 이름 · 제목 형식이 이 표식으로 변환

| <div align="center"><sub>표식</sub></div> | <sub>대상</sub> | <sub>원고에서</sub> |
|:---|:---:|:---:|
| <sub>`tr[data-t=req]`</sub> | <sub>요구사항</sub> | <sub>요구사항 목록 표의 행</sub> |
| <sub>`section.scr[data-t=scr]` · `section.sub[data-t=sub]`</sub> | <sub>화면 · 소절</sub> | <sub>`### {화면ID} {화면명}` · `#### N. 소절`</sub> |
| <sub>`tr[data-t=row]` (`data-est` · `data-link`)</sub> | <sub>기능 행(추정 · 확정 연결)</sub> | <sub>「규칙」 열이 있는 표의 행 · `추정 정책` · `확정 정책` 열</sub> |
| <sub>`blockquote.blk[data-k]` + `div.rec`</sub> | <sub>미결(Q) · 내부 정의(N) · 가정(A) 블록과 모음 항목</sub> | <sub>`> 미결:` · `> 내부 정의 필요:` · `> ⚠️ 가정:`</sub> |
| <sub>`div.collect[data-k][data-cols]`</sub> | <sub>본문 9~10절 모음 표</sub> | <sub>`<!-- collect:Q -->` 지시문(+ 바로 아래 표)</sub> |
| <sub>`tr[data-t=pol]` · `cf` · `term`</sub> | <sub>정책 · 공통 기능 · 용어</sub> | <sub>정책 원고 표의 첫 칸 ID · 셋째 열 「용어」</sub> |
| <sub>`section.node[data-t=ent]`</sub> | <sub>엔티티</sub> | <sub>「엔티티」 절 아래 `###`</sub> |
| <sub>`tr[data-t=item]` · `test`</sub> | <sub>확인 항목 · 테스트 시나리오</sub> | <sub>본문 표 첫 칸 `I-01` · 「테스트」 절 표의 번호</sub> |
