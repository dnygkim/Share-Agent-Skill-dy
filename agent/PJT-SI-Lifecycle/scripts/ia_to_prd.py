#!/usr/bin/env python3
"""ia_to_prd.py — 확정한 IA 를 추적형 PRD 의 IA 원고(06_IA.md)와 화면 목록으로 옮긴다.

IA 하나에서 IA 엑셀(ia-builder)과 PRD IA 장이 함께 나온다. D-2에서 채번한 화면 ID 도 여기서 원고에 들어간다.

사용법 (리포 루트 기준):
    # D-1 PRD 반영 — IA 확정 직후. 화면 ID 칸은 「-」
    python scripts/ia_to_prd.py "output/{slug}/_workspace/ia/ia-input.json" \
        --config "output/{slug}/B. PRD/원고/prd.config.json" \
        -o "output/{slug}/B. PRD/원고/06_IA.md" --prd "output/{slug}/B. PRD/원고/01_PRD.md"

    # D-2 PRD 반영 — 채번 승인 직후. 채번 미리보기를 파일로 받아 화면 ID 를 채운다
    python screen-spec-id/scripts/generate_spec.py "$WS/parsed.json" "$WS/config.json" --preview > "$WS/preview.json"
    python scripts/ia_to_prd.py "$WS/parsed.json" --ids "$WS/preview.json" --spec-config "$WS/config.json" \
        --config "output/{slug}/B. PRD/원고/prd.config.json" \
        -o "output/{slug}/B. PRD/원고/06_IA.md" --prd "output/{slug}/B. PRD/원고/01_PRD.md" \
        --screens-out "output/{slug}/_workspace/screen-list.json"
    ($WS = output/{slug}/_workspace/screen-spec)

입력 IA (첫 인자) — 둘 중 하나. 형식은 자동으로 가린다.
    · ia-builder 입력 JSON (sheets 가 목록 · 행에 depth · name · code · 화면타입 열)
    · screen-spec-id/scripts/parse_ia.py 결과 (sheets 가 사전 · 행에 no · path · type) — IA 엑셀을 손으로 고쳤으면 이쪽

만드는 것:
    06_IA.md            채널마다 「## 채널」 + 표(No · 1Depth … · 화면 ID · 화면 유형). 전부 다시 쓴다 — 직접 고치지 않는다
    01_PRD.md 5절        (--prd) 「화면 목록」 표를 IA 와 맞춘다. 「묶음」 칸에 적어 둔 값은 유지
    screen-list.json     (--screens-out) 화면 ID · 화면명 · 화면 유형 · 채널 · 경로 — D-3과 sb_to_prd.py 가 읽는다

표준 라이브러리만 사용 · Python 3.9 호환.
"""
import argparse
import json
import re
import sys
from pathlib import Path

NO_ID_TYPES = {"Menu", "Internal Link", "External Link", "Link"}   # screen-spec-id 와 같은 값
UNDEF = "(코드미정)"
SUFFIX_TYPES = {"Popup", "Layer", "Tab", "Bottom Sheet", "BottomSheet"}
# build_prd.py 의 기본 화면 ID 형식과 같은 값
DEFAULT_SCREEN_PATTERNS = [r"[A-Z]{2}-[A-Z]{2}-[A-Z]{2}-[A-Z0-9]{2}-\d{5}(?:[PLTB]\d{1,2})?", r"[A-Z]\d{5}"]
SHEET_ALIASES = [("front", "FO"), ("fo", "FO"), ("사용자", "FO"), ("프론트", "FO"),
                 ("admin", "BO"), ("bo", "BO"), ("관리자", "BO"), ("백오피스", "BO")]
NOTE = ("<!-- 이 원고는 scripts/ia_to_prd.py 가 IA 에서 만든다. 직접 고치지 않는다 —\n"
        "     메뉴 · 화면이 바뀌면 IA 를 고친 뒤 다시 만든다 (rules/project-kickoff.md D-1 · D-2) -->")
LIST_HEADER = ["화면 ID", "화면", "채널", "묶음"]


def warn(msg):
    print("  [주의] " + msg, file=sys.stderr)


def read_text(path):
    """파일을 글자로 읽는다 — 셸 리디렉션이 붙인 BOM · UTF-16 도 받는다."""
    raw = Path(path).read_bytes()
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return raw.decode("utf-16")
    if raw[:3] == b"\xef\xbb\xbf":
        return raw[3:].decode("utf-8")
    return raw.decode("utf-8")


def read_json(path):
    try:
        return json.loads(read_text(path))
    except (OSError, ValueError) as e:
        sys.exit("[오류] JSON 을 읽지 못함: %s — %s" % (path, e))


def cell(s):
    return str(s if s is not None else "").replace("\r\n", "\n").replace("\n", " ").replace("|", "\\|").strip()


def norm_no(v):
    """IA 번호를 글자로 — 엑셀이 숫자로 바꾼 1.0 은 1 로."""
    if isinstance(v, float) and v == int(v):
        v = int(v)
    return str(v if v is not None else "").strip()


# ───────────────────────── IA 읽기 ─────────────────────────

def type_key(data, sheet):
    """ia-builder 입력에서 화면타입을 담은 열의 키."""
    for src in (sheet.get("layout"), data.get("layout")):
        for it in src or []:
            if isinstance(it, dict) and re.search(r"화면\s*(타입|유형)|UI\s*Type", str(it.get("label", "")), re.I):
                return it.get("key", "ui_type")
    return "ui_type"


def load_ia(data):
    """[{name, title, rows:[{no, depth, name, path, type}]}] — 입력 형식 두 가지를 같은 모양으로."""
    sheets = data.get("sheets")
    out = []
    if isinstance(sheets, dict):                      # parse_ia.py 결과
        for name, sh in sheets.items():
            rows = []
            for r in sh.get("rows") or []:
                path = [str(x).strip() for x in (r.get("path") or []) if str(x).strip()]
                if not path:
                    continue
                rows.append({"no": norm_no(r.get("no")), "depth": r.get("depth"), "name": str(r.get("name") or path[-1]),
                             "path": path, "type": (r.get("type") or "").strip()})
            out.append({"name": name, "title": name, "rows": rows})
    elif isinstance(sheets, list):                    # ia-builder 입력
        for sh in sheets:
            key, cur, rows = type_key(data, sh), {}, []
            for r in sh.get("rows") or []:
                name = str(r.get("name") or "").strip()
                if not name:
                    continue
                try:
                    d = int(r.get("depth"))
                except (TypeError, ValueError):
                    sys.exit("[오류] 시트 「%s」 「%s」 행의 depth 가 숫자가 아님" % (sh.get("sheet_name"), name))
                for k in [k for k in cur if k >= d]:
                    del cur[k]
                cur[d] = name
                rows.append({"no": norm_no(r.get("code")), "depth": d, "name": name,
                             "path": [cur[k] for k in sorted(cur)], "type": str(r.get(key) or "").strip()})
            out.append({"name": str(sh.get("sheet_name") or ""), "title": str(sh.get("title") or sh.get("sheet_name") or ""),
                        "rows": rows})
    else:
        sys.exit("[오류] IA 형식을 알 수 없음 — ia-builder 입력 JSON 이나 parse_ia.py 결과를 넘길 것")
    out = [s for s in out if s["rows"]]
    if not out:
        sys.exit("[오류] IA 에 행이 없음")
    return out


def has_child(rows, i):
    p = rows[i]["path"]
    return i + 1 < len(rows) and len(rows[i + 1]["path"]) > len(p) and rows[i + 1]["path"][:len(p)] == p


# ───────────────────────── 채번 결과 · 채널 ─────────────────────────

def load_ids(preview):
    """{화면명세서 시트: {IA 번호: 채번 항목}}"""
    if isinstance(preview, dict):
        entries = list(preview.get("common") or []) + list(preview.get("menu") or []) + list(preview.get("entries") or [])
    else:
        entries = list(preview or [])
    by = {}
    for e in entries:
        if isinstance(e, dict) and isinstance(e.get("ids"), dict):
            by.setdefault(str(e.get("sheet") or ""), {})[norm_no(e.get("no"))] = e
    if not by:
        sys.exit("[오류] 채번 결과에 항목이 없음 — generate_spec.py --preview 출력을 파일로 넘길 것")
    return by


def spec_sheet(spec_cfg, ia_name):
    for sh in (spec_cfg or {}).get("sheets") or []:
        if sh.get("ia_sheet") == ia_name:
            return sh
    return None


def guess_code(name, prd_cfg):
    low = name.lower()
    chans = prd_cfg.get("channels") or []
    for c in chans:
        if c.get("code") and (c["code"].lower() in low or (c.get("name") and c["name"] in name)):
            return c["code"]
    codes = {c.get("code") for c in chans}
    for word, code in SHEET_ALIASES:
        if word in low and (not codes or code in codes):
            return code
    return ""


def channel_label(code, sheet, prd_cfg):
    """(채널 코드, 채널 이름, 제목) — 제목은 06_IA.md 의 「## …」"""
    for c in prd_cfg.get("channels") or []:
        if code and c.get("code") == code and c.get("name"):
            return code, c["name"], "%s(%s)" % (c["name"], code)
    name = sheet["name"] or sheet["title"]
    return code, name, ("%s(%s)" % (name, code) if code and code.lower() not in name.lower() else name)


# ───────────────────────── 원고 만들기 ─────────────────────────

def build_rows(sheet, ids, pick, default_type):
    """IA 시트 하나 → 표 행. 아래에 화면이 달린 Menu 행은 하위 행의 경로로 드러나므로 뺀다."""
    rows, out, missing, renamed = sheet["rows"], [], [], []
    for i, r in enumerate(rows):
        typ = r["type"] or default_type
        if typ == "Menu" and has_child(rows, i):
            continue
        sid, all_ids = "", {}
        if typ not in NO_ID_TYPES and ids is not None:
            e = ids.get(r["no"])
            if e is None:
                missing.append("%s %s" % (r["no"], r["name"]))
            else:
                if str(e.get("name") or "").strip() != r["name"]:
                    renamed.append("%s: IA 「%s」 · 채번 결과 「%s」" % (r["no"], r["name"], e.get("name")))
                all_ids = {k: v for k, v in e["ids"].items() if v not in ("-", UNDEF, "", None)}
                sid = all_ids.get(pick) or (next(iter(all_ids.values())) if all_ids and pick is None else "")
        out.append({"no": r["no"], "path": r["path"], "name": r["name"], "type": typ, "id": sid, "ids": all_ids,
                    "screen": typ not in NO_ID_TYPES})
    return out, missing, renamed


def screen_label(row, dup):
    path = row["path"]
    if row["type"] in SUFFIX_TYPES and len(path) > 1:
        return "%s > %s(%s)" % (path[-2], row["name"], row["type"])
    if row["name"] in dup and len(path) > 1:
        return "%s > %s" % (path[-2], row["name"])
    return row["name"]


def ia_md(chans, numbered):
    total = sum(c["count"] for c in chans)
    part = "(%s)" % " · ".join("%s %d" % (c["label"], c["count"]) for c in chans) if len(chans) > 1 else ""
    tail = "화면 ID를 누르면 화면 상세로 이동" if numbered else "화면 ID는 화면명세서(D-2 화면코드) 채번 뒤 기입"
    L = [NOTE, "화면 %d개%s의 메뉴 구조. %s" % (total, part, tail), "",
         "- No는 메뉴 순서(IA 번호). 화면 ID는 화면명세서 채번값이라 메뉴 순서와 다를 수 있는 값",
         "- 화면 유형: Page(일반 화면) · Tab(화면 안 탭) · Popup(화면 위 창) · Layer(화면 일부를 덮는 층) · Bottom Sheet(아래에서 올라오는 창)"]
    for c in chans:
        depth = max(len(r["path"]) for r in c["rows"])
        head = ["No"] + ["%dDepth" % (i + 1) for i in range(depth)] + ["화면 ID", "화면 유형"]
        L += ["", "## " + c["title"], "", "| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
        for r in c["rows"]:
            cols = [cell(r["no"])] + [cell(x) for x in r["path"]] + [""] * (depth - len(r["path"]))
            cols += [r["id"] or "-", cell(r["type"])]
            L.append(re.sub(r"\|  (?=\|)", "| ", "| " + " | ".join(cols) + " |"))
    return "\n".join(L) + "\n"


def write_text(path, text):
    """있던 파일의 줄바꿈 방식을 따른다."""
    p = Path(path)
    crlf = p.exists() and b"\r\n" in p.read_bytes()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes((text.replace("\n", "\r\n") if crlf else text).encode("utf-8"))


def split_row(line):
    s = line.strip()
    s = s[1:] if s.startswith("|") else s
    s = s[:-1] if s.endswith("|") and not s.endswith("\\|") else s
    return [c.strip() for c in re.split(r"(?<!\\)\|", s)]


def update_prd_list(prd_path, screens):
    """01_PRD.md 「화면 목록」 절의 첫 표를 IA 와 맞춘다. 「묶음」 칸은 화면 ID · 화면 이름으로 찾아 유지."""
    p = Path(prd_path)
    if not p.exists():
        warn("PRD 본문 원고가 없어 화면 목록을 고치지 않음: %s" % prd_path)
        return
    raw = p.read_bytes()
    crlf = b"\r\n" in raw
    lines = raw.decode("utf-8").replace("\r\n", "\n").split("\n")
    h = next((i for i, x in enumerate(lines) if re.match(r"^##\s+(?:\d+\.\s*)?화면 목록\s*$", x)), None)
    if h is None:
        warn("PRD 본문에 「## N. 화면 목록」 절이 없어 고치지 않음")
        return
    end = next((i for i in range(h + 1, len(lines)) if re.match(r"^##\s", lines[i])), len(lines))
    a = next((i for i in range(h + 1, end) if lines[i].lstrip().startswith("|")), None)
    if a is None or split_row(lines[a]) != LIST_HEADER:
        warn("「화면 목록」 표의 열이 %s 가 아니라 고치지 않음" % " · ".join(LIST_HEADER))
        return
    b = a
    while b + 1 < end and lines[b + 1].lstrip().startswith("|"):
        b += 1
    keep, old = {}, []
    for ln in lines[a + 2:b + 1]:
        c = split_row(ln) + [""] * 4
        old.append(c[1])
        if c[3] and c[3] != "-":
            if c[0] and c[0] != "-":
                keep[c[0]] = c[3]
            keep.setdefault(c[1], c[3])
    new = ["| " + " | ".join(LIST_HEADER) + " |", "|---|---|---|---|"]
    labels = set()
    for s in screens:
        labels.add(s["label"])
        new.append("| %s | %s | %s | %s |" % (s["id"] or "-", cell(s["label"]), cell(s["channel"] or s["sheet"]),
                                              keep.get(s["id"]) or keep.get(s["label"]) or keep.get(s["name"]) or "-"))
    dropped = [x for x in old if x and x not in labels and not x.startswith("(")]
    lines[a:b + 1] = new
    text = "\n".join(lines)
    p.write_bytes((text.replace("\n", "\r\n") if crlf else text).encode("utf-8"))
    print("  화면 목록 %d행 → %s" % (len(screens), p.name))
    if dropped:
        warn("IA 에 없어 화면 목록에서 빠진 행: %s" % " · ".join(dropped))


def main():
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except Exception:
            pass
    ap = argparse.ArgumentParser(description="IA → 추적형 PRD 원고(06_IA.md) · 화면 목록")
    ap.add_argument("ia", help="ia-builder 입력 JSON 또는 parse_ia.py 결과")
    ap.add_argument("-o", "--out", help="만들 06_IA.md 경로")
    ap.add_argument("--ids", help="채번 결과 — generate_spec.py --preview 출력을 받은 파일")
    ap.add_argument("--spec-config", help="화면명세서 config.json (IA 시트 ↔ 명세서 시트 · 업무구분 · 채널)")
    ap.add_argument("--config", help="prd.config.json (채널 이름 · 화면 ID 형식)")
    ap.add_argument("--channel", help="화면 ID 가 채널마다 있을 때 PRD 에 적을 채널 코드 (기본: 첫 채널)")
    ap.add_argument("--sheet-channel", action="append", default=[], metavar="시트=코드",
                    help="IA 시트의 PRD 채널 코드를 직접 지정 (여러 번 가능)")
    ap.add_argument("--prd", help="화면 목록 절을 맞출 01_PRD.md")
    ap.add_argument("--screens-out", help="화면 목록 JSON 을 쓸 경로")
    args = ap.parse_args()
    if not (args.out or args.prd or args.screens_out):
        ap.error("-o · --prd · --screens-out 중 하나는 필요")

    sheets = load_ia(read_json(args.ia))
    prd_cfg = read_json(args.config) if args.config else {}
    spec_cfg = read_json(args.spec_config) if args.spec_config else {}
    ids_by = load_ids(read_json(args.ids)) if args.ids else None
    manual = dict(x.split("=", 1) for x in args.sheet_channel if "=" in x)

    chans, screens, bad_fmt = [], [], []
    pats = [re.compile("^(?:%s)$" % p) for p in (prd_cfg.get("screen_id_patterns") or DEFAULT_SCREEN_PATTERNS)]
    for n, sh in enumerate(sheets):
        sc = spec_sheet(spec_cfg, sh["name"])
        if spec_cfg and sc is None:
            warn("화면명세서 config 에 IA 시트 「%s」 가 없음 (ia_sheet 확인)" % sh["name"])
        ids = None
        if ids_by is not None:
            ids = ids_by.get(sc["out_sheet"] if sc else sh["name"])
            if ids is None and not spec_cfg and len(ids_by) == len(sheets):
                ids = list(ids_by.values())[n]            # 시트 이름이 달라도 수가 같으면 순서로 잇는다
                warn("시트 「%s」 를 채번 결과의 %d번째 시트와 순서로 연결 — --spec-config 를 넘기면 이름으로 연결" % (sh["name"], n + 1))
            if ids is None:
                warn("채번 결과에 시트 「%s」 가 없음 — 화면 ID 를 「-」 로 둠" % sh["name"])
                ids = {}
        pick = args.channel or ((sc.get("channels") or [{}])[0].get("code") if sc else None)
        rows, missing, renamed = build_rows(sh, ids, pick, (sc or {}).get("default_type", "Page"))
        if not rows:
            continue
        if missing:
            warn("시트 「%s」 채번 결과에 없는 화면 %d개: %s" % (sh["name"], len(missing), " · ".join(missing[:8])))
        if renamed:
            warn("시트 「%s」 이름이 다른 행 %d개(IA 가 채번 뒤 바뀌었거나 미리보기 파일의 글자가 깨짐): %s"
                 % (sh["name"], len(renamed), " / ".join(renamed[:5])))
        code = manual.get(sh["name"]) or (sc or {}).get("biz") or ""
        if not code:
            first = next((r["id"] for r in rows if r["id"]), "")
            code = first.split("-")[0] if "-" in first else guess_code(sh["name"] + " " + sh["title"], prd_cfg)
        code, label, title = channel_label(code, sh, prd_cfg)
        scr = [r for r in rows if r["screen"]]
        names = [r["name"] for r in scr if r["type"] not in SUFFIX_TYPES]
        dup = {x for x in names if names.count(x) > 1}
        page_ids = {r["id"] for r in scr if r["id"] and r["type"] not in SUFFIX_TYPES}
        for r in scr:
            parent = ""
            if r["type"] in SUFFIX_TYPES and r["id"]:
                base = re.sub(r"[A-Z]\d{1,2}$", "", r["id"])
                parent = base if base in page_ids else ""
            if r["id"] and not any(p.match(r["id"]) for p in pats):
                bad_fmt.append(r["id"])
            screens.append({"id": r["id"], "name": r["name"], "label": screen_label(r, dup), "type": r["type"],
                            "channel": code, "sheet": sh["name"], "no": r["no"], "path": r["path"],
                            "parent": parent, "ids": r["ids"]})
        chans.append({"title": title, "label": label, "rows": rows, "count": len(scr)})
    if not chans:
        sys.exit("[오류] 옮길 행이 없음")

    numbered = any(s["id"] for s in screens)
    seen, dup_ids = set(), []
    for s in screens:
        if s["id"]:
            if s["id"] in seen:
                dup_ids.append(s["id"])
            seen.add(s["id"])
    if dup_ids:
        sys.exit("[오류] 화면 ID 중복: %s" % " · ".join(sorted(set(dup_ids))))
    if bad_fmt:
        warn("PRD 의 화면 ID 형식과 다른 ID %d개(예 %s) — prd.config.json 의 screen_id_patterns 에 형식을 추가할 것"
             % (len(bad_fmt), bad_fmt[0]))

    print("IA → PRD: 시트 %d개 · 화면 %d개 · 화면 ID %d개" % (len(chans), len(screens), sum(1 for s in screens if s["id"])))
    if args.out:
        write_text(args.out, ia_md(chans, numbered))
        print("  IA 원고 → %s" % args.out)
    if args.prd:
        update_prd_list(args.prd, screens)
    if args.screens_out:
        write_text(args.screens_out, json.dumps({"source": Path(args.ia).as_posix(), "numbered": numbered, "screens": screens},
                                                ensure_ascii=False, indent=2) + "\n")
        print("  화면 목록 → %s" % args.screens_out)
    if ids_by is not None and not numbered:
        warn("채번 결과를 넘겼지만 화면 ID 가 하나도 붙지 않음 — 시트 이름 · IA 번호를 확인할 것")


if __name__ == "__main__":
    main()
