# PJT-SI-Lifecycle · A2UI 질문 유형 스키마 및 단계별 입력 폼 템플릿 (v0.1.0)

> 프론트엔드(Onground)와 헤드리스 워커(`herdr` · `Claude Code`) 사이의 선언형 입력 폼 계약을 정의합니다.
> 터미널 CLI 모드에서는 기존 `rules/*.md` 텍스트 질의를 유지하며, A2UI(웹) 모드에서 이 폴더의 JSON 템플릿을 정본으로 참조합니다.

---

## 1. 폴더 구성

```text
templates/a2ui/
├── README.md                     # 이 문서 (개발자 연동 가이드)
├── question-types.schema.json    # JSON Schema (Draft 2020-12) — 질문 유형 10종·조건부 표시·액션 계약
├── catalog.json                  # 단계별 폼 템플릿 인덱스 (총 14종)
└── forms/                        # 단계·분기별 입력 폼 JSON 템플릿
    ├── 00_kickoff.json           # 준비 Step 0 ~ 0.3 (서비스·디바이스·SEO/GEO·A~D 형태 계약)
    ├── 00_project_folders.json   # 준비 Step 0.5 (프로젝트 폴더 구조 · GitLab 이슈 보드)
    ├── 00_disambig.json          # rules/routing.md §3 갈리는 요청 후보 선택
    ├── A_requirements.json       # A 요구사항 정의 (입력 · SEO 요구 추가 · 확정 GATE)
    ├── B_prd.json                # B 추적형 PRD (SEO/GEO · 화면 대응 · 컬러 3종 · 확정 GATE)
    ├── C_service_flow.json       # C Service Flow · 방어설계 (보강 패턴 · Figma · 승인 GATE)
    ├── D1_ia.json                # D-1 IA 메뉴구조 (SEO/GEO 착수 확인 · IA 확정 GATE)
    ├── D2_screen_code.json       # D-2 화면코드 채번 (열 매핑 · 채번규칙/공통영역/코드표 GATE)
    ├── D3_screen_design.json     # D-3 화면설계 FRD (시트 규격 · 화면 플로우 · 다음 단계 선택)
    ├── E_design.json             # E 디자인 E-1~E-3 (스킬·퍼블리싱 방식 · 레퍼런스 · 방향/시안 GATE)
    ├── F_publishing.json         # F 퍼블리싱 F-1~F-3 (SEO/GEO · 퍼블리싱 방식 필수 · 환경/코딩리스트 GATE)
    ├── G_qa_seo.json             # G 검수 G-1~G-4 (QA 형태 · TC 추가 산출물 · 테스트 실행 접속정보 · SEO/GEO)
    ├── H_communication.json      # H 커뮤니케이션 H-1~H-5 (산출물 규정 · 회의록 · 주간보고 · WBS · 대장)
    └── feature_admin.json        # 기능 ID 모드(Step 0.1~3.5) · 어드민/챗봇 특수 분기
```

---

## 2. 표준 질문 유형 10종 (`QuestionType`)

프론트엔드 개발자는 아래 **10개 입력 컴포넌트**만 구현하면 모든 단계의 폼 JSON을 추가 코드 배포 없이 렌더링할 수 있습니다.

| 유형 (`type`) | UI 권장 (`uiHint`) | 용도 및 예시 | `dataModel` 반환값 타입 |
|---|---|---|---|
| `single_select` | `chips` / `radio` / `cards` / `dropdown` | 단일 선택 (디바이스, W1/W2, 다음 단계 선택, 모호한 요청 후보) | `string` (또는 `{ value, extra }` when `extraInput`) |
| `multi_select` | `chips` / `stack` | 다중 선택 (추가 산출물, 방어설계 패턴, 되돌리기 대상, 시안 지적 반영) | `string[]` |
| `text` | `inline` / `stack` | 직접 입력 (서비스명, 프로젝트 코드, 작성자명, 계정/비밀번호 `secret: true`) | `string` |
| `select_or_text` | `chips` / `radio` | 선택지 + 직접입력 병행 (화면 대응 방식+분기점, SEO·GEO 제외 사유, 내 양식 경로) | `{ value: string, customText?: string }` |
| `toggle` | `switch` | 예/아니오 · 적용/미적용 스위치 (화면 플로우 적용, GitLab push 확인, 관리자 화면 여부) | `boolean` |
| `number_group` | `inline` | 복수 수치 입력 (H-3 주간보고 진척률 누적 % 4칸) | `Record<string, number>` |
| `date_range` | `inline` | 기간·기준일 입력 (H-4 WBS 시작일 · 종료일 · 기준일) | `{ startDate?, endDate?, baseDate? }` |
| `url_list` | `stack` | URL + 메모 목록 (E-1 레퍼런스 1~3개, 구분 `지정/참고`) | `Array<{ url: string, mode?: string, note?: string }>` |
| `file_upload` | `stack` | 파일 첨부 + 로컬 경로 직접 입력 (`allowPathText: true`) | `Array<{ name: string, path: string }>` |
| `editable_table` | `stack` | 표 확인 · 인라인 수정 · 행 체크 (Step 0.3 형태 계약 표, A 요구사항 표, H-1 규정 표) | `Array<Record<string, any>>` |

---

## 3. 프론트엔드 구현 핵심 규칙 4가지

1. **`allowAutoDefault: false` 강제 준수**:
   - `SEO · GEO 적용`, `화면 대응 방식`, `F-1 퍼블리싱 방식` 등 규칙상 **「기본으로/알아서」가 금지된 질문**은 `allowAutoDefault: false`로 표기됩니다.
   - 상단·하단에 `기본값 일괄 적용`(`behavior: "apply_defaults"`) 버튼이 있더라도 **`allowAutoDefault === false`인 필드는 절대 자동 채움하지 않고** 사용자 입력을 요구해야 합니다.
2. **조건부 노출 (`visibleWhen`)**:
   - `{ "field": "publish_mode", "equals": "react" }` 또는 `{ "field": "h_substage", "in": ["H-4", "H-5"] }` 조건을 평가해 해당할 때만 질문/구역을 표시하고 검증(`required`)합니다.
3. **선택지 부속 입력 (`option.extraInput`)**:
   - 예: `SEO · GEO 적용`에서 `대상 제외`를 선택하면 바로 아래 `제외 사유` 입력칸이 펼쳐집니다.
4. **민감 정보 비저장 (`secret: true`)**:
   - 예: `G-3 테스트 실행`의 테스트 계정 비밀번호. 화면에서는 `type="password"`로 마스킹하고, 백엔드·에이전트는 파일(`progress.md` 등)에 기록하지 않습니다.

---

## 4. 클라이언트 → 에이전트 제출 페이로드 규약 (`userAction`)

```json
{
  "type": "userAction",
  "formId": "kickoff_init",
  "stage": "Step 0~0.3",
  "actionId": "submit_kickoff",
  "behavior": "submit",
  "values": {
    "service_name": "테스트커머스 쇼핑몰",
    "project_code": "TCM",
    "author": "김기획",
    "device": "both",
    "responsive_mode": { "value": "responsive", "customText": "1080 · 760" },
    "seo_geo": { "value": "target" },
    "screen_flow": false
  }
}
```

---

## 5. 스키마 · 템플릿 정합성 자동 검증

```bash
python -X utf8 scripts/validate_a2ui.py
```

- 모든 `forms/*.json`의 필수 키, 질문 유형(`QuestionType` 10종), 선택지 필수 여부, `visibleWhen` 대상 필드 존재 여부, `catalog.json` 누락·불일치를 한 번에 검증합니다.
