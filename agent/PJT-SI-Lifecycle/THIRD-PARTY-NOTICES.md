# 차용 출처 (Third-Party Notices)

이 하네스가 다른 공개 저장소에서 가져오거나 참고한 것의 기록. 차용이 늘 때마다 아래 표에 행 추가

## product_design_dongh

- 저장소: https://github.com/dongdongdongdongding/product_design_dongh (v1.3.0 기준 · 2026-11-30 열람)
- 라이선스: MIT · 저작권 표시 아래 전문
- 차용 원칙: 엔진(`engine/` · 빌드 스크립트)은 가져오지 않고 방법 · 표 구성 · 검사 기준만 이 하네스 형식에 맞춰 새로 작성

| <div align="center"><sub>일자</sub></div> | <sub>이 하네스의 파일</sub> | <sub>참고한 원본</sub> | <sub>차용 내용</sub> |
|:---|:---:|:---:|:---:|
| <sub>2026.11.30</sub> | <sub>`templates/pipeline/progress.md` · `rules/output-contract.md` §8 · §9</sub> | <sub>`templates/intake/progress.md` · `skills/screen-spec-kit/SKILL.md`</sub> | <sub>진행 기록 파일로 세션을 잇는 방식 · 단계 현황 표 · 응답 끝 현황 줄 (문구 · 표 구성은 새로 작성)</sub> |
| <sub>2026.11.30</sub> | <sub>`templates/flow/플로우차트.md` 「화면 연결」 표 · `rules/project-kickoff.md` C의 4번</sub> | <sub>`templates/intake/기획분해.md` §8 · `skills/plan-decompose/SKILL.md`</sub> | <sub>화면 연결 표의 열 구성(출발 · 트리거 · 도착 · 넘기는 값 · 돌아올 때) · 가는 길과 돌아오는 길을 함께 본다는 원칙 · 동작마다 결과 네 가지를 떠올리는 점검 관점</sub> |
| <sub>2026.12.01</sub> | <sub>화면 플로우(선택 사항) — `templates/frd/route.js` · `flowmap.js` · `flowmap.css` · `scripts/frd_to_figma.py`의 시트 사이 연결선 · `guides/frd-writing.md` §5</sub> | <sub>`docs/media/flowmap-*.jpg` · `skills/flowmap-artifact/SKILL.md` · `references/project-contract.md`</sub> | <sub>화면을 가리지 않게 화면 사이 통로로만 꺾어 가는 연결선 · 연결선 위 이름표 · 연결을 고르면 출발 · 누르는 곳 · 도착 · 넘기는 값을 보여 주는 정보 구성 · 화면 목록과 전체 보기 조작 (엔진 · 빌드 스크립트 미차용 · 배치와 길 찾기 코드는 새로 작성 · 선 모양은 사용자 지정 그레이톤 · 굵기 6)</sub> |

- 2026.11.30 디벨롭 2차: B PRD의 기본 규격이 아래 「추적형 PRD 표시 계층」으로 정해져, 예정했던 기획 분해표 · 요구 추적표 차용은 진행하지 않음

### MIT License

```
MIT License

Copyright (c) 2026 dongdongdongdongding

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## 추적형 PRD 표시 계층 (사내 자산)

- 출처: 사내 프로젝트의 PRD 페이지 `https://21gram-prd.pages.dev/` (열람 비밀번호 필요 · 2026-11-30 열람)
- 채택 근거: 사용자 지시(2026-11-30) 「PRD 샘플은 아래 페이지를 샘플이자 기본으로」
- 가져온 것: 화면 모양과 동작을 만드는 표시 계층 — 스타일(`base.css` · `trace.css`) · 연결 계산 스크립트(`trace.js`) · 글꼴 블록(`font.css`). 위치 `templates/prd-trace/assets/`
- 따른 것: 장 구성 · 장 이름 · 원고 구성(`01_PRD` · `02_DATA_MODEL` · `04_PROJECT_SPEC` · `05_POLICY` · `README`) · 표 열 · 블록 표기
- 가져오지 않은 것: 본문 전체(요구사항 · 정책 · 화면 상세 · 데이터 모델 · 개정 이력 등 고객 프로젝트 내용). 견본(`samples/pipeline/B_prd/`)은 가상 서비스로 새로 작성
- 고친 곳: 프로젝트에 묶인 값(ID 정규식 · 고객 호칭 · 장 id · 내부안 라벨)을 설정(`window.PRD_CFG`)에서 읽도록 변경, 화면 문구를 명사형 종결로 변경, 스타일은 고객명이 든 라벨 1곳과 색 2곳(변수화)만 변경. 내역은 `templates/prd-trace/README.md`
- 원고(md)를 이 표식의 HTML로 바꾸는 `scripts/build_prd.py`는 이 리포에서 새로 작성

## 플로우차트 스타일 (Figma Community)

- 출처: Figma Community 「Flowchart Template」 · 제작 muak.design (2026-12-01 사용자 지정 · 사용자 계정에 복제된 파일을 열람)
- 라이선스: Figma Community 무료 파일의 기본 라이선스 CC BY 4.0
- 따른 것: 도형별 색 · 선 굵기 · 점선 · 모서리 · 글자 크기 · 이음선 색(기본 · Yes · No · info)과 도형 크기 값. 위치 `guides/flowchart-rules.md` §3 · `scripts/flow_to_figma.py`
- 가져오지 않은 것: 컴포넌트 · 아이콘 · 문구. 종료(이탈) · 오류 · 하위 프로세스 · 외부 시스템 · `[추정]`은 같은 계열로 이 리포에서 더한 값

## 화면설계서 시트 양식 (사내 자산)

- 출처: Figma 「[기획][ETRIBE] 화면설계 가이드」 — `FRD doc. sample` · `요소정의 참고` (2026-12-01 사용자 지정)
- 따른 것: 시트 구성 · 치수 · 색 · 글자 크기 · 번호와 도형 모양. 와이어 키트(`templates/frd/wire.css`)는 같은 파일 컴포넌트의 톤을 따라 새로 작성
- 가져오지 않은 것: 작성 샘플 페이지와 고객 화면. Figma 조립 때 번호 컴포넌트(`depth 1 - no.`)만 라이브러리에서 불러옴 · 하위 번호(`4-1`)는 `depth 2 - no.`와 같은 색의 프레임으로 새로 작성

## 디자인 스킬 6종 (외부 연동 · 리포 미포함)

- E 디자인(`rules/design-track.md` · 2026-12-03 · taste-skill 2026-12-06 추가)이 설치된 스킬을 불러 쓰는 방식 · 스킬의 파일은 이 리포에 미포함
- ui-ux-pro-max — nextlevelbuilder/ui-ux-pro-max-skill (MIT) · impeccable — pbakaus/impeccable (Apache-2.0) · taste-skill — Leonxlnx/taste-skill (MIT · Copyright (c) 2026 Leonxlnx) · hallmark — Nutlope/hallmark (MIT) · web-design-guidelines — vercel-labs/agent-skills (MIT) · frontend-design — anthropics/claude-plugins-official (Apache-2.0)
- 가져온 것: 0건 — 이 리포의 규칙은 스킬의 명령 이름과 산출물 이름(`PRODUCT.md` · `DESIGN.md` 등)만 가리키고 스킬 문서의 문장 · 규칙 목록 · 스크립트는 미수록
- 이 리포에서 새로 쓴 것: 스킬 사이 역할 분담 · 화면 계약과 추적 점검(`scripts/design_track.py`) · 시안 표시 규칙 · 한글 서비스 보정 · 스킬 사이 지적의 판정(`guides/design-draft.md`) · taste-skill 키트 복사 · 판 맞추기(`design_track.py kit`) · 모듈 스크립트 화면의 측정 · 캡처 경로
- 견본(`samples/pipeline/E_design/`)의 시안은 설치된 스킬로 이 리포에서 만든 결과물 · 스킬의 테마 · 사진 자료 미사용
- taste-skill 키트(그 스킬의 `assets/`): 리포 미수록 — 프로젝트의 디자인 작업 폴더와 내보낸 시안 폴더(`output/`)에만 사본 · 파일 무수정 사용 · 다른 곳으로 옮겨 쓸 때(퍼블리싱 반입 등) MIT 고지(저작권 표시 · 허가 문구) 동봉
- taste-skill 키트의 대체 사진(사진 목록 413장 · 2.5.1 기준): Unsplash 라이선스 274 · CC0 53 · CC BY-SA 59 · CC BY 25 · 퍼블릭 도메인 표시 2 — 사진별 출처 · 저작자 · 라이선스는 키트의 `assets/photos/photos.json` · 시안에는 스킬이 만드는 출처 줄 유지 · 오픈 전 실제 사진으로 교체 · 저작자 표시 조건 회피가 필요한 프로젝트는 Unsplash · CC0 사진만 선택
- taste-skill의 아이콘: 스킬의 아이콘 명령이 공개 아이콘 세트(Lucide ISC · Simple Icons CC0 · SVG Logos CC0 · VSCode Icons MIT 등)에서 받아 작업 폴더에 저장 — 세트별 출처 · 라이선스는 키트의 아이콘 목록 · 브랜드 로고 아이콘의 상표권은 별도

## Astryx (외부 연동 · 리포 미포함)

- 저장소: https://github.com/meta/astryx (MIT · Copyright (c) Meta Platforms, Inc. and affiliates · 2026-12-09 기준 npm 0.7.21 베타)
- E 디자인의 작업 화면(`rules/design-track.md` §0.1 · 2026-12-09)이 쓰는 컴포넌트 시스템 · npm 패키지(`@astryxdesign/core` · `@astryxdesign/cli`)를 프로젝트의 디자인 작업 폴더에 설치해 사용 · 패키지 파일은 이 리포에 미포함
- 가져온 것: 0건(코드 · 문서 · 템플릿 사본 미수록) — 이 리포의 `templates/design/astryx/`(테마 시작 파일 · 웹폰트 조각 · 화면 예시)는 그 패키지의 공개 API를 부르는 새로 쓴 파일
- 이 리포에서 새로 쓴 것: 사용 방식 구분(참고 / 제작) · 작업 폴더 설치와 판 고정 · 내보낸 화면을 시안 파일 꼴로 맞추기(`scripts/design_track.py astryx`) · F 퍼블리싱 인계 방식
- 프로젝트 산출물에 실리는 것: Astryx로 만든 화면의 내보낸 HTML(그 패키지와 React의 빌드 결과 포함 · 둘 다 MIT) · 화면 원본 — 고객에게 넘길 때 패키지 이름 · 판 · 라이선스 표기

## SEO · GEO 스킬 7종 (외부 연동 · 선택 설치 · 리포 미포함)

- G-4 SEO · GEO 점검(`rules/seo-geo.md` · 2026-12-04)이 설치된 스킬을 보조로 불러 쓰는 방식 · 스킬의 파일은 이 리포에 미포함
- technical-seo-checker · on-page-seo-checker · site-structure-optimizer · serp-markup-builder · geo-content-optimizer — aaron-he-zhu/aaron-marketing-skills (Apache-2.0) · customer-research · analytics — coreyhaines31/marketingskills (MIT)
- 가져온 것: 0건 — 이 리포의 규칙은 스킬 이름과 맡는 항목만 가리키고 스킬 문서의 문장 · 점검 목록 · 스크립트는 미수록
- 이 리포에서 새로 쓴 것: 12항목의 단계 배치 · 자동 점검 42개와 사람 확인 10건(`scripts/seo_geo.py`) · 지적 되돌리기와 개발 · 운영 인계 · 금지 사항(`rules/seo-geo.md`)
- 사용자가 `scripts/skills_update.py install`로 받는 스킬 폴더에는 원본 저장소의 LICENSE · NOTICE 사본과 출처 표시(`.source.json`) 동봉 · 받은 폴더는 리포 추적 제외
- 12항목의 구성과 스킬 조합의 출처 = 사용자 쪽에서 전달된 조사 자료(2026-12-04) · 견본(`samples/pipeline/G4_seo-geo/`)은 `seo_geo.py`만으로 만든 결과물(외부 스킬 미사용)

## 실행 때 불러오는 라이브러리 (리포 미포함)

- Mermaid 11.4.1 (MIT) · elkjs 0.9.3 (EPL-2.0) — `scripts/flow_to_figma.py`가 헤드리스 Chrome에서 CDN으로 불러 문법 해석과 자리 계산에 사용
- Noto Sans KR · Noto Sans · Poppins (SIL OFL 1.1) — Google Fonts · Pretendard — jsDelivr

## Pretendard

- 글꼴: Pretendard Variable — `templates/prd-trace/assets/font.css` (위 페이지에 들어 있던 woff2를 그대로 옮긴 것)
- 저작권 · 라이선스: Copyright (c) 2021 Kil Hyung-jin · SIL Open Font License 1.1 · https://github.com/orioncactus/pretendard/blob/main/LICENSE
- 결과 HTML에 글꼴 포함 · `build_prd.py --no-font`로 제외 가능

## 포함한 사본 (원본 리포 `Dykim-Agents-Skills`)

- `.claude/skills/requirements-generator/` — 요구사항 정의서 생성 스킬 · 원본 경로 `skills/requirements-generator/`
- `.claude/skills/flowchart-defense/` — 흐름도 검토 · 방어설계 스킬 · 원본 경로 `skills/flowchart-defense/`
- `.claude/skills/ia-builder/` — IA(메뉴구조도) 생성 스킬 · 제작 신지은 · 원본 경로 `skills/ia-builder/`
- `screen-spec-id/` — 화면ID 채번 · 화면명세서 생성 하네스 · 원본 경로 `agent/screen-spec-id/`
- `.claude/skills/qa-master/` — ISTQB 기반 테스트케이스 생성 · QA 검토 스킬 · 원본 경로 `skills/qa-master/`
- `test-runner/` — 테스트케이스 브라우저 실행 하네스 · 원본 경로 `agent/test-runner/`
- `.claude/skills/meeting-minutes/` — 회의록 작성 스킬 · 원본 경로 `skills/meeting-minutes/`
- `.claude/skills/weekly-report/` — 주간보고서 작성 스킬 · 원본 경로 `skills/weekly-report/`
- 정본은 원본 리포. 기준 커밋과 갱신 방법은 `LINKED.md`
