#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
eco_names.py — 개념도(eco) 색 그룹 이름 · 옛 이름 호환 (2026-11-30 이름 변경)

지금 이름   core(핵심) · partner(협력) · external(외부) · infra(기반)
색 변수     --eco-black · --eco-dark · --eco-deep

그 전에 만든 spec · 건별 빌더 · HTML은 core · partner 자리에 다른 이름을 썼다. 옛 이름은 특정 사례에서 따온 것이라
코드에 글자로 두지 않고 지문(sha256 앞 12자)으로만 알아본다. 새 산출물에는 지금 이름만 쓴다.

쓰는 곳: build_report.py(spec의 cls · 범례 색) · inline_css.py(도식 CSS를 넣는 HTML)
"""
import hashlib
import re

# 옛 이름의 지문 → 지금 이름
_OLD = {"8b591cc313c0": "core", "059e8a30f4d0": "partner"}


def _now(name):
    return _OLD.get(hashlib.sha256(name.encode("utf-8")).hexdigest()[:12])


def group(cls):
    """위성 cls — 옛 이름이면 지금 이름으로, 아니면 그대로."""
    return " ".join(_now(c) or c for c in str(cls or "").split())


def css(text):
    """옛 색 변수(--옛이름-black 등) → --eco-*. 다른 변수(--brand-dark 등)는 그대로."""
    return re.sub(r"--([a-z]+)-(black|dark|deep)(?![\w-])",
                  lambda m: f"--eco-{m.group(2)}" if _now(m.group(1)) else m.group(0), str(text or ""))


def html(text):
    """HTML 전체 — eco-sat의 옛 클래스와 옛 색 변수를 함께 정리."""
    text = re.sub(r'(class="eco-sat )([^"]*)(")', lambda m: m.group(1) + group(m.group(2)) + m.group(3), text)
    return css(text)
