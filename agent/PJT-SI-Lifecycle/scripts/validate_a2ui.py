#!/usr/bin/env python3
"""Validate templates/a2ui/catalog.json and forms/*.json against question-types.schema.json.
Python 3.9+ standard-library only (no external jsonschema dependency required)."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
A2UI_DIR = ROOT / "templates" / "a2ui"
SCHEMA_PATH = A2UI_DIR / "question-types.schema.json"
CATALOG_PATH = A2UI_DIR / "catalog.json"
FORMS_DIR = A2UI_DIR / "forms"

ALLOWED_QUESTION_TYPES = {
    "single_select",
    "multi_select",
    "text",
    "select_or_text",
    "toggle",
    "number_group",
    "date_range",
    "url_list",
    "file_upload",
    "editable_table",
}
ALLOWED_GATE_TYPES = {"input", "gate", "disambig"}
ALLOWED_EDITORS = {"readonly", "text", "select", "checkbox", "number", "date"}
ALLOWED_ACTION_KINDS = {"primary", "secondary", "ghost", "danger"}
ALLOWED_BEHAVIORS = {"submit", "approve_gate", "request_revision", "apply_defaults", "skip", "cancel"}


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def validate_form(path: Path) -> list[str]:
    errs: list[str] = []
    try:
        doc = load_json(path)
    except Exception as exc:
        return [f"{path.name}: JSON 파싱 실패 — {exc}"]

    if not isinstance(doc, dict):
        return [f"{path.name}: 최상위 객체가 dict가 아닙니다."]

    for req_key in ("schemaVersion", "formId", "stage", "title", "gateType", "sourceRules", "questions", "actions"):
        if req_key not in doc:
            errs.append(f"{path.name}: 필수 키 누락 `{req_key}`")

    if doc.get("schemaVersion") != "0.1.0":
        errs.append(f"{path.name}: schemaVersion은 `0.1.0`이어야 합니다.")

    if doc.get("gateType") not in ALLOWED_GATE_TYPES:
        errs.append(f"{path.name}: 잘못된 gateType `{doc.get('gateType')}`")

    section_ids = {s.get("id") for s in doc.get("sections", []) if isinstance(s, dict) and s.get("id")}
    questions = doc.get("questions", [])
    if not isinstance(questions, list) or not questions:
        errs.append(f"{path.name}: questions는 1개 이상이어야 합니다.")
        return errs

    q_ids: set[str] = set()
    for idx, q in enumerate(questions):
        if not isinstance(q, dict):
            errs.append(f"{path.name}: questions[{idx}]가 객체가 아닙니다.")
            continue
        qid = q.get("id")
        if not qid or not isinstance(qid, str):
            errs.append(f"{path.name}: questions[{idx}]에 id 누락")
        elif qid in q_ids:
            errs.append(f"{path.name}: 중복 질문 id `{qid}`")
        else:
            q_ids.add(qid)

        qtype = q.get("type")
        if qtype not in ALLOWED_QUESTION_TYPES:
            errs.append(f"{path.name}: `{qid}`의 잘못된 질문 유형 `{qtype}`")

        if not q.get("label"):
            errs.append(f"{path.name}: `{qid}`에 label 누락")

        if q.get("section") and section_ids and q["section"] not in section_ids:
            errs.append(f"{path.name}: `{qid}`가 존재하지 않는 section `{q['section']}` 참조")

        if qtype in {"single_select", "multi_select", "select_or_text"}:
            opts = q.get("options")
            if not isinstance(opts, list) or not opts:
                errs.append(f"{path.name}: `{qid}`({qtype})는 options 1개 이상 필수")
            else:
                seen_vals: set[str] = set()
                for opt in opts:
                    val = opt.get("value") if isinstance(opt, dict) else None
                    lbl = opt.get("label") if isinstance(opt, dict) else None
                    if not val or not lbl:
                        errs.append(f"{path.name}: `{qid}` option에 value/label 누락")
                    elif val in seen_vals:
                        errs.append(f"{path.name}: `{qid}` 중복 option value `{val}`")
                    else:
                        seen_vals.add(val)

        if qtype == "editable_table":
            cols = q.get("columns")
            if not isinstance(cols, list) or not cols:
                errs.append(f"{path.name}: `{qid}`(editable_table)는 columns 1개 이상 필수")
            else:
                for c in cols:
                    if c.get("editor") not in ALLOWED_EDITORS:
                        errs.append(f"{path.name}: `{qid}` 열 `{c.get('key')}`의 잘못된 editor `{c.get('editor')}`")

        if qtype == "number_group":
            fields = q.get("fields")
            if not isinstance(fields, list) or not fields:
                errs.append(f"{path.name}: `{qid}`(number_group)는 fields 1개 이상 필수")

        if q.get("allowAutoDefault") is False and q.get("default") not in (None, "", []):
            errs.append(f"{path.name}: `{qid}`는 allowAutoDefault=false인데 default 값이 설정됨")

    # Second pass: verify visibleWhen references existing question ids
    for q in questions:
        cond = q.get("visibleWhen")
        if isinstance(cond, dict) and cond.get("field") not in q_ids:
            errs.append(f"{path.name}: `{q.get('id')}` visibleWhen이 없는 필드 `{cond.get('field')}` 참조")
    for sec in doc.get("sections", []):
        cond = sec.get("visibleWhen")
        if isinstance(cond, dict) and cond.get("field") not in q_ids:
            errs.append(f"{path.name}: section `{sec.get('id')}` visibleWhen이 없는 필드 `{cond.get('field')}` 참조")

    actions = doc.get("actions", [])
    if not isinstance(actions, list) or not actions:
        errs.append(f"{path.name}: actions는 1개 이상 필수")
    else:
        for act in actions:
            if act.get("kind") not in ALLOWED_ACTION_KINDS:
                errs.append(f"{path.name}: action `{act.get('id')}`의 잘못된 kind `{act.get('kind')}`")
            beh = act.get("behavior", "submit")
            if beh not in ALLOWED_BEHAVIORS:
                errs.append(f"{path.name}: action `{act.get('id')}`의 잘못된 behavior `{beh}`")

    return errs


def main() -> int:
    errors: list[str] = []

    if not SCHEMA_PATH.exists():
        errors.append("question-types.schema.json 없음")
    else:
        try:
            load_json(SCHEMA_PATH)
        except Exception as exc:
            errors.append(f"question-types.schema.json 파싱 실패: {exc}")

    if not CATALOG_PATH.exists():
        errors.append("catalog.json 없음")
        catalog_forms = []
    else:
        cat = load_json(CATALOG_PATH)
        catalog_forms = cat.get("forms", [])

    disk_files = sorted(p.name for p in FORMS_DIR.glob("*.json")) if FORMS_DIR.exists() else []
    catalog_files: set[str] = set()
    seen_form_ids: set[str] = set()
    total_questions = 0
    type_counts: dict[str, int] = {}

    for entry in catalog_forms:
        rel = entry.get("path", "")
        target = A2UI_DIR / rel
        catalog_files.add(target.name)
        if not target.exists():
            errors.append(f"catalog.json이 가리키는 파일 없음: {rel}")
            continue
        doc = load_json(target)
        fid = doc.get("formId")
        if fid != entry.get("formId"):
            errors.append(f"catalog.json formId 불일치: {entry.get('formId')} != {fid}")
        if fid in seen_form_ids:
            errors.append(f"중복 formId: {fid}")
        seen_form_ids.add(fid)

    for fname in disk_files:
        if fname not in catalog_files:
            errors.append(f"catalog.json에 미등록된 폼 파일: forms/{fname}")
        fpath = FORMS_DIR / fname
        errors.extend(validate_form(fpath))
        try:
            doc = load_json(fpath)
            for q in doc.get("questions", []):
                total_questions += 1
                t = q.get("type", "unknown")
                type_counts[t] = type_counts.get(t, 0) + 1
        except Exception:
            pass

    if errors:
        print(f"[FAIL] A2UI 템플릿 검증 오류 {len(errors)}건:")
        for e in errors:
            print(f"  - {e}")
        return 1

    print(f"[PASS] A2UI 스키마 · 카탈로그 · 폼 템플릿 검증 통과")
    print(f"  - 폼 템플릿: {len(disk_files)}개")
    print(f"  - 총 질문 항목: {total_questions}개")
    print("  - 유형별 분포: " + ", ".join(f"{k}={v}" for k, v in sorted(type_counts.items())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
