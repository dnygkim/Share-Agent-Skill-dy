#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""관리자 화면에 와이어프레임 키트 부품을 섞어 쓸 때의 도우미.

관리자(백오피스) 화면은 관리자 템플릿 부품(templates/admin-{이름}.html 의 .adm-*)으로 그리는 것이 기본이다.
템플릿에 없는 부품만 와이어프레임 키트(templates/frd/wire.css) 부품을 관리자 캔버스(.admin-canvas) 안에 그대로 섞어 쓴다
(guides/frd-writing.md §4.1 · 2026-12-03 사용자 지시 「관리자 템플릿에 없을 수도 있어. 와이어프레임 생성할 때 사용하는 키트를 적용해도 돼」).

  build_frd.py     화면마다 섞어 쓴 키트 부품을 [안내] 줄로 알린다(점검 지적으로 세지 않는다)
  admin_screen.py  섞어 쓴 화면을 E · F 화면 파일로 옮길 때 그 부품의 키트 스타일 · 아이콘을 함께 싣는다
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WIRE_CSS = ROOT / "templates" / "frd" / "wire.css"
ICONS = ROOT / "templates" / "frd" / "icons.svg"
MIX_CSS = ROOT / "templates" / "frd" / "admin-mix.css"       # 이름이 같은 클래스 정리 — 시트와 E · F 화면이 함께 싣는다

FRAME = {"cv", "pc", "mo", "cx", "adm", "lnb", "abar", "amain"}                       # 캔버스 · 종전 관리자 틀 — 부품으로 세지 않는다
OVERLAP = {"active", "ghost", "gray", "lg", "line", "on", "ph", "red", "sm", "u"}     # 템플릿도 쓰는 이름 — .adm-* 요소에 붙으면 템플릿 쪽
HELPER_SECTIONS = ("와이어프레임 키트", "글자")                                        # wire.css 의 이 구역은 배치 · 글자 보조
# 키트 부품 → 같은 역할의 관리자 템플릿 부품. 여기 있는 부품은 템플릿 부품이 먼저다
SAME_ROLE = {
    "btn": "adm-btn", "lnk": "adm-link", "fld": "adm-field", "in": "adm-input · adm-select · adm-textarea · adm-date",
    "chk": "adm-check", "rdo": "adm-radio", "srch": "adm-search", "tag": "adm-tag", "chip": "adm-chip", "card": "adm-card",
    "tb": "adm-table", "pg": "adm-paging", "tabs": "adm-tabs", "dlg": "adm-modal · adm-alert", "toast": "adm-toast",
    "empty": "adm-empty", "gnb": "adm-topbar · adm-gnb",
}
# 화면 파일에는 시트의 스크립트(frd.js)가 없다 — 이미지 자리의 X 를 배경 그림으로 그린다
IMG_X = ('.img{background-image:url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 100 100\' '
         'preserveAspectRatio=\'none\'%3E%3Cpath d=\'M0 0L100 100M100 0L0 100\' stroke=\'%23060606\' stroke-width=\'1\' fill=\'none\' '
         'vector-effect=\'non-scaling-stroke\'/%3E%3C/svg%3E");background-size:100% 100%;background-repeat:no-repeat}')
OPEN_RE = re.compile(r"<([a-zA-Z][\w-]*)\b[^>]*>")
_cache = {}


def find_class(html, cls, start=0):
    """class 에 cls 가 있는 첫 여는 꼬리표의 위치 — 없으면 -1."""
    m = re.compile(r'<[a-zA-Z][\w-]*\b[^>]*\bclass="(?:[^"]*\s)?%s(?:\s[^"]*)?"[^>]*>' % re.escape(cls)).search(html, start)
    return m.start() if m else -1


def element_at(html, start):
    """start 에서 시작하는 요소 — (요소 전체, 안쪽 내용, 끝 위치). 같은 이름의 꼬리표를 세어 짝을 찾는다."""
    m = OPEN_RE.match(html, start)
    if not m:
        raise ValueError("요소 시작이 아님: %r" % html[start:start + 40])
    depth = 1
    for t in re.compile(r"<(/?)%s\b[^>]*>" % re.escape(m.group(1))).finditer(html, m.end()):
        if t.group(0).endswith("/>"):
            continue
        depth += -1 if t.group(1) else 1
        if depth == 0:
            return html[start:t.end()], html[m.end():t.start()], t.end()
    raise ValueError("닫는 꼬리표 없음: %r" % html[start:start + 60])


def rules():
    """wire.css 의 규칙 — [(구역 이름, 선택자들의 첫 클래스 집합, 규칙 글자)]."""
    if "rules" not in _cache:
        out, section = [], ""
        for m in re.finditer(r"/\*(.*?)\*/|([^{}/]+)\{([^{}]*)\}", WIRE_CSS.read_text(encoding="utf-8"), re.S):
            if m.group(1) is not None:
                section = m.group(1).strip().split("\n")[0]
                continue
            bases = set()
            for sel in m.group(2).split(","):
                b = re.match(r"\s*\.([A-Za-z_][\w-]*)", sel)
                if b:
                    bases.add(b.group(1))
            out.append((section, bases, m.group(0).strip()))
        _cache["rules"] = out
    return _cache["rules"]


def kit():
    """{"all": 키트의 모든 클래스, "parts": 부품, "helpers": 배치 · 글자 보조} — 부품 · 보조는 규칙의 첫 클래스 기준."""
    if "kit" not in _cache:
        every, parts, helpers = set(), set(), set()
        for section, bases, text in rules():
            every |= set(re.findall(r"\.([A-Za-z_][\w-]*)", text.split("{", 1)[0]))
            if section.startswith("관리자"):
                continue
            (helpers if section.startswith(HELPER_SECTIONS) else parts).update(bases - FRAME)
        _cache["kit"] = {"all": every, "parts": parts, "helpers": helpers - parts}
    return _cache["kit"]


def canvases(html):
    """html 안의 관리자 캔버스(.admin-canvas) 요소들."""
    out, pos = [], 0
    while True:
        at = find_class(html, "admin-canvas", pos)
        if at < 0:
            return out
        whole, _inner, pos = element_at(html, at)
        out.append(whole)


def _drop(html, cls):
    """class 에 cls 가 있는 요소를 통째로 뺀다."""
    while True:
        at = find_class(html, cls)
        if at < 0:
            return html
        html = html[:at] + html[element_at(html, at)[2]:]


def used(html):
    """관리자 캔버스 안에서 쓰인 키트 클래스 — (부품 목록, 보조 목록). 템플릿 부품에 붙은 같은 이름은 세지 않는다."""
    k, found = kit(), set()
    for cv in canvases(html):
        cv = _drop(cv, "adm-paging")                          # 템플릿의 쪽 번호 한 칸(.pg)은 키트가 아니다
        for m in re.finditer(r'<([a-zA-Z][\w-]*)\b[^>]*?\sclass="([^"]*)"', cv):
            names = m.group(2).split()
            adm = any(n.startswith("adm-") for n in names)
            for n in names:
                if n not in k["all"] or n in FRAME:
                    continue
                if n in OVERLAP and adm:
                    continue
                if n == "ic" and m.group(1).lower() != "svg":  # 템플릿의 글자 아이콘 칸은 span.ic
                    continue
                found.add(n)
    return sorted(found & k["parts"]), sorted(found & k["helpers"])


def notes(html):
    """화면 하나의 안내 줄 — 템플릿에 없어 섞어 쓴 부품 · 템플릿에 같은 역할의 부품이 있는 키트 부품."""
    parts, _helpers = used(html)
    only = [p for p in parts if p not in SAME_ROLE]
    same = [p for p in parts if p in SAME_ROLE]
    out = []
    if only:
        out.append("와이어 키트 부품 혼용: %s — 관리자 템플릿에 없는 부품 · E-3 에서 템플릿 톤으로 다듬을 대상" % " · ".join(only))
    if same:
        out.append("같은 역할의 템플릿 부품이 있는 키트 부품: %s — 템플릿 부품 우선"
                   % " / ".join("%s → %s" % (p, SAME_ROLE[p]) for p in same))
    return out


def css_for(names):
    """names(부품 · 보조 클래스)의 키트 규칙 — 관리자 화면 파일(E · F)의 스타일 머리에 싣는다. 쓰지 않으면 빈 문자열."""
    names = set(names) - FRAME
    if not names:
        return ""
    out = [text for section, bases, text in rules() if bases & names and not section.startswith("관리자")]
    if "img" in names:
        out.append(IMG_X)
    return "\n".join(out)


def sprite(html):
    """html 이 쓰는 키트 아이콘(<use href="#i-…">)만 담은 숨김 svg — 쓰지 않으면 빈 문자열."""
    ids = set(re.findall(r'<use\b[^>]*?href="#([\w-]+)"', html))
    if not ids:
        return ""
    syms = [m.group(0) for m in re.finditer(r'<symbol id="([\w-]+)".*?</symbol>', ICONS.read_text(encoding="utf-8"), re.S)
            if m.group(1) in ids]
    if not syms:
        return ""
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="0" height="0" style="position:absolute" aria-hidden="true"><defs>\n'
            + "\n".join(syms) + "\n</defs></svg>")
