#!/usr/bin/env python3
"""issue_board.py — GitLab 이슈 보드의 단계(보드 · 목록 · 라벨)를 양식대로 만든다. (준비 Step 0.5 · rules/project-kickoff.md)

단계의 정본은 templates/issue-board/default.json 이다(기본 단계). 프로젝트에서 단계를 바꾸면 init 으로 사본을 만들어 고친 뒤 --config 로 준다.
    boards[]   보드 — name · hide_backlog(Open 목록 숨김) · hide_closed(Closed 목록 숨김) · lists[](단계 — label · color · description)
    labels[]   보드 단계는 아니지만 함께 쓰는 라벨
    라벨 이름의 {고객사} 는 --customer 값으로 바뀐다.

사용법 (리포 루트 기준 · macOS 는 python3):
    python scripts/issue_board.py show [--config {파일}] [--customer "{고객사}"]            # 단계 보기
    python scripts/issue_board.py init --out "output/{slug}/issue-board.json" [--customer "{고객사}"]   # 고쳐 쓸 사본
    python scripts/issue_board.py gitlab --remote {저장소 주소} --customer "{고객사}" [--config {파일}]  # 미리보기(읽기만)
    python scripts/issue_board.py gitlab --remote {저장소 주소} --customer "{고객사}" --apply            # 확인 뒤 적용
    python scripts/issue_board.py selftest                                                  # 모의 서버로 동작 점검

규칙
    · 지우지 않는다 — 없는 라벨 · 보드 · 단계만 만든다. 이미 있는 라벨의 색 · 설명, 양식에 없는 단계는 그대로 둔다(삭제 동작 0).
    · 단계가 이미 있는 보드는 빠진 단계만 끝에 더한다. 순서 · 목록 숨김 설정까지 양식에 맞추려면 --align 을 붙인다.
    · 적용은 --apply 를 붙였을 때만 한다. 붙이지 않으면 GitLab 을 읽기만 하고 할 일을 보여 준다.
    · 토큰은 환경 변수(GITLAB_TOKEN · 이름은 --token-env 로 변경)에서만 읽는다. 명령줄 · 주소 · 파일로 받지 않고, 출력 · 기록에 남기지 않는다.
    · GitLab 의 프로젝트(그룹 · 공개 범위 · 구성원 권한)는 사용자가 만든다. 도구는 프로젝트를 만들지 않는다.
표준 라이브러리만 사용 · Python 3.9 호환 · Windows · macOS · Linux 같은 동작.
"""
import argparse
import json
import os
import re
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

HARNESS = Path(__file__).resolve().parent.parent
TPL_DIR = HARNESS / "templates" / "issue-board"
DEFAULT = "default"
PLACEHOLDER = "{고객사}"
TOKEN_ENV = "GITLAB_TOKEN"
COLOR = re.compile(r"^#(?:[0-9A-Fa-f]{3}|[0-9A-Fa-f]{6})$")
CRED_URL = re.compile(r"://[^/@\s]+:[^/@\s]+@")
BAD_LABEL = re.compile(r"[?&,\x00-\x1f]")
SCP_URL = re.compile(r"^(?:[\w.-]+@)?([\w.-]+):(?!/)(.+)$")
LOOPBACK = ("127.0.0.1", "localhost", "::1")


class Stop(Exception):
    pass


def nfc(s):
    return unicodedata.normalize("NFC", str(s))


def die(msg):
    raise Stop(msg)


# ── 양식 ──────────────────────────────────────────────────────────────

def read_label(raw, where):
    if not isinstance(raw, dict):
        die("%s — 단계는 {label · color} 꼴이어야 한다" % where)
    name = nfc(raw.get("label", "")).strip()
    color = str(raw.get("color", "")).strip()
    if not name or BAD_LABEL.search(name):
        die("%s — 라벨 이름으로 쓸 수 없는 값: %r (빈 값 · ? & , 금지)" % (where, raw.get("label")))
    if not COLOR.match(color):
        die("%s — 색은 #RRGGBB 꼴: %s (%s)" % (where, color or "빈 값", name))
    return {"label": name, "color": color, "description": nfc(raw.get("description") or "").strip()}


def load_config(path, customer=None):
    f = Path(os.path.expanduser(path)) if path else TPL_DIR / (DEFAULT + ".json")
    if not f.is_file():
        die("이슈 보드 양식 미발견: %s" % f)
    try:
        raw = json.loads(f.read_text(encoding="utf-8-sig"))
    except ValueError as e:
        die("이슈 보드 양식을 읽지 못함(JSON 형식 확인): %s — %s" % (f.name, e))
    if customer is not None:
        c = nfc(customer).strip()
        if not c or BAD_LABEL.search(c):
            die("고객사 이름으로 쓸 수 없는 값: %r" % customer)
        raw = json.loads(json.dumps(raw, ensure_ascii=False).replace(PLACEHOLDER, c))
    boards, seen = [], set()
    for b in raw.get("boards") or []:
        name = nfc(b.get("name", "")).strip()
        if not name or name in seen:
            die("%s — 보드 이름이 비었거나 겹침: %r" % (f.name, b.get("name")))
        seen.add(name)
        lists = [read_label(x, "%s 보드 「%s」" % (f.name, name)) for x in b.get("lists") or []]
        names = [x["label"] for x in lists]
        if not lists or len(set(names)) != len(names):
            die("%s — 보드 「%s」의 단계가 없거나 같은 라벨이 두 번 있다" % (f.name, name))
        boards.append({"name": name, "hide_backlog": bool(b.get("hide_backlog")),
                       "hide_closed": bool(b.get("hide_closed")), "lists": lists})
    if not boards:
        die("%s — 보드가 하나도 없다" % f.name)
    extra = [read_label(x, "%s 추가 라벨" % f.name) for x in raw.get("labels") or []]
    colors = {}
    for x in [y for b in boards for y in b["lists"]] + extra:
        if colors.setdefault(x["label"], x["color"]).lower() != x["color"].lower():
            die("%s — 같은 라벨에 색이 두 가지: %s" % (f.name, x["label"]))
    return {"key": f.stem, "file": f, "name": nfc(raw.get("name") or f.stem), "desc": nfc(raw.get("desc") or ""),
            "source": nfc(raw.get("source") or ""), "boards": boards, "labels": extra, "raw": raw}


def all_labels(cfg):
    out, seen = [], set()
    for x in [y for b in cfg["boards"] for y in b["lists"]] + cfg["labels"]:
        if x["label"] not in seen:
            seen.add(x["label"])
            out.append(x)
    return out


def needs_customer(cfg):
    return any(PLACEHOLDER in x["label"] for x in all_labels(cfg))


def head_line(cfg):
    return "%s (%s) · 보드 %d개 · 단계 %d개 · 추가 라벨 %d개" % (
        cfg["name"], cfg["key"], len(cfg["boards"]), sum(len(b["lists"]) for b in cfg["boards"]), len(cfg["labels"]))


def hide_text(b):
    parts = [t for t, on in (("Open 목록 숨김", b["hide_backlog"]), ("Closed 목록 숨김", b["hide_closed"])) if on]
    return " · ".join(parts) if parts else "Open · Closed 목록 표시"


def cmd_show(args):
    cfg = load_config(args.config, args.customer)
    if args.json:
        print(json.dumps({"key": cfg["key"], "name": cfg["name"], "desc": cfg["desc"], "source": cfg["source"],
                          "boards": cfg["boards"], "labels": cfg["labels"]}, ensure_ascii=False, indent=2))
        return
    print(head_line(cfg))
    if cfg["desc"]:
        print("    " + cfg["desc"])
    for b in cfg["boards"]:
        print("보드 「%s」 — %s" % (b["name"], hide_text(b)))
        print("    " + " → ".join(x["label"] for x in b["lists"]))
    if cfg["labels"]:
        print("추가 라벨(보드 단계 아님): " + " · ".join(x["label"] for x in cfg["labels"]))
    if needs_customer(cfg):
        print("%s 는 --customer 값으로 바뀐다" % PLACEHOLDER)


def cmd_init(args):
    cfg = load_config(args.config, args.customer)
    out = Path(os.path.expanduser(args.out))
    if out.exists():
        die("이미 있는 파일은 덮어쓰지 않는다: %s — 그 파일을 고쳐 --config 로 지정" % out)
    if not out.parent.is_dir():
        die("사본을 둘 폴더 미발견: %s" % out.parent)
    out.write_text(json.dumps(cfg["raw"], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("이슈 보드 사본: %s" % out)
    print("    보드 · 단계(이름 · 순서 · 색)를 고친 뒤 show --config \"%s\" 로 확인" % out)


# ── GitLab ────────────────────────────────────────────────────────────

def parse_remote(remote, api_url=None):
    r = (remote or "").strip()
    if not r:
        die("저장소 주소가 필요하다 (--remote)")
    if CRED_URL.search(r) or (api_url and CRED_URL.search(api_url)):
        die("주소에 토큰 · 비밀번호가 들어 있다 — 빼고 다시 실행(토큰은 환경 변수로)")
    m = None if "://" in r else SCP_URL.match(r)
    if m:
        host, port, path, scheme = m.group(1), None, m.group(2), "ssh"
    else:
        u = urllib.parse.urlsplit(r)
        if u.scheme not in ("https", "http", "ssh") or not u.hostname:
            die("저장소 주소를 읽지 못함: %s (https · ssh 주소)" % r)
        host, port, path, scheme = u.hostname, u.port, urllib.parse.unquote(u.path), u.scheme
    path = path.split("/-/")[0].strip("/")
    if path.endswith(".git"):
        path = path[:-4]
    if "/" not in path:
        die("저장소 주소에서 그룹 · 프로젝트 경로를 찾지 못함: %s" % r)
    if scheme == "http" and host not in LOOPBACK:
        die("http 주소로는 토큰을 보내지 않는다 — https 주소 사용")
    if scheme == "ssh":
        base = "https://" + host
    else:
        base = "%s://%s%s" % (scheme, "[%s]" % host if ":" in host else host, ":%d" % port if port else "")
    api = (api_url or base + "/api/v4").rstrip("/")
    a = urllib.parse.urlsplit(api)
    if a.scheme != "https" and not (a.scheme == "http" and a.hostname in LOOPBACK):
        die("API 주소는 https 여야 한다: %s" % api)
    return base, api, nfc(path)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class Api:
    def __init__(self, api, token):
        self.api, self.token = api, token
        self.opener = urllib.request.build_opener(NoRedirect)

    def call(self, method, path, data=None, query=None):
        url = self.api + path + ("?" + urllib.parse.urlencode(query) if query else "")
        body = json.dumps(data).encode("utf-8") if data is not None else None
        req = urllib.request.Request(url, data=body, method=method)
        req.add_header("PRIVATE-TOKEN", self.token)
        req.add_header("Accept", "application/json")
        if body is not None:
            req.add_header("Content-Type", "application/json")
        try:
            with self.opener.open(req, timeout=30) as r:
                raw = r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace")[:300]
            try:
                j = json.loads(detail)
                detail = json.dumps(j.get("message") or j.get("error") or j, ensure_ascii=False)
            except ValueError:
                detail = " ".join(detail.split())[:120]
            hint = {301: "주소가 다른 곳으로 넘어감 — --api-url 로 API 주소 지정", 302: "주소가 다른 곳으로 넘어감 — --api-url 로 API 주소 지정",
                    401: "토큰 확인(만료 · api 권한)", 403: "권한 부족 — 프로젝트 구성원 권한 확인",
                    404: "프로젝트 미발견 — 주소와 토큰의 접근 범위 확인"}.get(e.code, "")
            die("GitLab 응답 %d (%s %s) %s%s" % (e.code, method, path, detail, " — " + hint if hint else ""))
        except urllib.error.URLError as e:
            die("GitLab 연결 실패 — %s" % e.reason)
        try:
            return json.loads(raw) if raw.strip() else None
        except ValueError:
            die("GitLab 응답을 읽지 못함 (%s %s) — API 주소 확인(--api-url)" % (method, path))

    def pages(self, path, query=None):
        out, page = [], 1
        while True:
            q = dict(query or {})
            q.update(per_page=100, page=page)
            got = self.call("GET", path, query=q) or []
            if not isinstance(got, list):
                die("GitLab 응답 형식이 다름 (GET %s)" % path)
            out.extend(got)
            if len(got) < 100:
                return out
            page += 1


def label_lists(board):
    rows = [x for x in board.get("lists") or [] if x.get("label")]
    return sorted(rows, key=lambda x: x.get("position") if x.get("position") is not None else 0)


def survey(api, path):
    proj = api.call("GET", "/projects/" + urllib.parse.quote(path, safe=""))
    pid = proj["id"]
    labels = api.pages("/projects/%d/labels" % pid, {"include_ancestor_groups": "true"})
    boards = api.pages("/projects/%d/boards" % pid)
    for b in boards:
        if "lists" not in b:
            b["lists"] = api.pages("/projects/%d/boards/%d/lists" % (pid, b["id"]))
    return proj, labels, boards


def make_plan(cfg, labels, boards, align):
    have = {nfc(x["name"]): x for x in labels}
    plan = {"labels_new": [x for x in all_labels(cfg) if x["label"] not in have],
            "labels_old": [x for x in all_labels(cfg) if x["label"] in have],
            "labels_color": [x["label"] for x in all_labels(cfg) if x["label"] in have
                             and str(have[x["label"]].get("color", "")).lower() != x["color"].lower()],
            "boards": []}
    cur_boards = {nfc(b["name"]): b for b in boards}
    for b in cfg["boards"]:
        want = [x["label"] for x in b["lists"]]
        cur = cur_boards.get(b["name"])
        if cur is None:
            plan["boards"].append({"cfg": b, "cur": None, "add": want, "extra": [], "order": False, "settings": True,
                                   "full": True})
            continue
        names = [nfc(x["label"]["name"]) for x in label_lists(cur)]
        add = [n for n in want if n not in names]
        after = [n for n in names + add if n in want]
        hb, hc = cur.get("hide_backlog_list"), cur.get("hide_closed_list")
        s_diff = (hb is not None and bool(hb) != b["hide_backlog"]) or (hc is not None and bool(hc) != b["hide_closed"])
        if hb is None and hc is None:
            s_diff = b["hide_backlog"] or b["hide_closed"]
        plan["boards"].append({"cfg": b, "cur": cur, "add": add, "extra": [n for n in names if n not in want],
                               "order": after != want or bool([n for n in names if n not in want] and add),
                               "settings": s_diff, "full": bool(align or not names)})
    return plan


def plan_lines(plan):
    out = ["라벨: 새로 %d · 기존 %d%s" % (len(plan["labels_new"]), len(plan["labels_old"]),
           " (색이 다른 기존 라벨 %d — 그대로 둠: %s)" % (len(plan["labels_color"]), " · ".join(plan["labels_color"]))
           if plan["labels_color"] else "")]
    if plan["labels_new"]:
        out.append("    새 라벨: " + " · ".join(x["label"] for x in plan["labels_new"]))
    for p in plan["boards"]:
        b = p["cfg"]
        flow = " → ".join(x["label"] for x in b["lists"])
        if p["cur"] is None:
            out.append("보드 「%s」: 새로 만들기 — %s · %s" % (b["name"], flow, hide_text(b)))
            continue
        todo = []
        if p["add"]:
            todo.append("단계 추가 %d(%s)" % (len(p["add"]), " · ".join(p["add"])))
        if p["order"]:
            todo.append("순서 맞춤" if p["full"] else "순서 다름 — 그대로 둠(맞추려면 --align)")
        if p["settings"]:
            todo.append("목록 숨김 설정 맞춤(%s)" % hide_text(b) if p["full"] else "목록 숨김 설정 다름 — 그대로 둠(맞추려면 --align)")
        if p["extra"]:
            todo.append("양식에 없는 단계 %d — 그대로 둠(%s)" % (len(p["extra"]), " · ".join(p["extra"])))
        out.append("보드 「%s」: 이미 있음 — %s" % (b["name"], " · ".join(todo) if todo else "양식과 같음"))
    return out


def change_count(plan):
    n = len(plan["labels_new"])
    for p in plan["boards"]:
        n += (1 if p["cur"] is None else 0) + len(p["add"])
        if p["cur"] is not None and p["full"]:
            n += (1 if p["order"] else 0) + (1 if p["settings"] else 0)
    return n


def apply_plan(api, pid, cfg, plan, labels):
    ids = {nfc(x["name"]): x["id"] for x in labels}
    notes = []
    for x in plan["labels_new"]:
        data = {"name": x["label"], "color": x["color"]}
        if x["description"]:
            data["description"] = x["description"]
        ids[x["label"]] = api.call("POST", "/projects/%d/labels" % pid, data)["id"]
    for p in plan["boards"]:
        b, cur = p["cfg"], p["cur"]
        if cur is None:
            cur = api.call("POST", "/projects/%d/boards" % pid, {"name": b["name"]})
        bid = cur["id"]
        base = "/projects/%d/boards/%d" % (pid, bid)
        if p["full"] and p["settings"]:
            got = api.call("PUT", base, {"hide_backlog_list": b["hide_backlog"], "hide_closed_list": b["hide_closed"]}) or {}
            if bool(got.get("hide_backlog_list")) != b["hide_backlog"] or bool(got.get("hide_closed_list")) != b["hide_closed"]:
                notes.append("보드 「%s」: 목록 숨김 설정이 반영되지 않음 — 이 GitLab 판에서 지원하지 않는 설정일 수 있다(화면에서 확인)" % b["name"])
        for name in p["add"]:
            api.call("POST", base + "/lists", {"label_id": ids[name]})
        if p["full"]:
            want = [x["label"] for x in b["lists"]]
            rows = label_lists({"lists": api.pages(base + "/lists")})
            if [nfc(x["label"]["name"]) for x in rows][:len(want)] != want:
                for i, name in enumerate(want):
                    rows = label_lists({"lists": api.pages(base + "/lists")})
                    row = [x for x in rows if nfc(x["label"]["name"]) == name][0]
                    if rows.index(row) != i:
                        api.call("PUT", base + "/lists/%d" % row["id"], {"position": i})
    return notes


def run_gitlab(cfg, remote, token, apply=False, align=False, api_url=None, out=print):
    """GitLab 을 읽어 할 일을 보이고(apply 면 적용) 결과를 돌려준다."""
    if needs_customer(cfg):
        die("라벨 이름에 %s 가 남아 있다 — --customer \"고객사 이름\" 을 붙여 다시 실행" % PLACEHOLDER)
    base, api_base, path = parse_remote(remote, api_url)
    head = "" if apply else "[미리보기] "
    if not token:
        if apply:
            die("토큰 미설정 — 환경 변수 %s 에 GitLab 개인 액세스 토큰(api 권한)을 넣은 뒤 다시 실행. "
                "토큰을 쓰지 않으려면 show 의 단계를 GitLab 화면(이슈 → 보드)에서 직접 만든다" % TOKEN_ENV)
        out("%sGitLab 프로젝트: %s (%s) — 토큰 미설정이라 GitLab 의 지금 상태는 읽지 않았다" % (head, path, base))
        out("양식: " + head_line(cfg))
        for b in cfg["boards"]:
            out("보드 「%s」: %s · %s" % (b["name"], " → ".join(x["label"] for x in b["lists"]), hide_text(b)))
        out("적용: 환경 변수 %s 에 토큰(api 권한)을 넣고 --apply, 또는 GitLab 화면(이슈 → 보드)에서 직접" % TOKEN_ENV)
        return {"read": False, "changes": None}
    api = Api(api_base, token)
    proj, labels, boards = survey(api, path)
    plan = make_plan(cfg, labels, boards, align)
    n = change_count(plan)
    out("%sGitLab 프로젝트: %s (%s)" % (head, proj.get("path_with_namespace") or path, base))
    out("양식: " + head_line(cfg))
    for line in plan_lines(plan):
        out(line)
    if not apply:
        out("적용: 아직 적용하지 않았다 — 바꿀 것 %d건 · 확인 뒤 --apply 를 붙여 다시 실행" % n if n else "적용: 바꿀 것 0건(양식과 같음)")
        return {"read": True, "changes": n, "applied": False}
    notes = apply_plan(api, proj["id"], cfg, plan, labels) if n else []
    for line in notes:
        out("주의: " + line)
    out("적용: 완료 — %d건" % n if n else "적용: 바꿀 것 0건(양식과 같음)")
    out("진행 기록 「이슈 보드」에 적을 값: %s · %s · 보드 %s" % (
        cfg["name"], proj.get("path_with_namespace") or path, " · ".join(b["name"] for b in cfg["boards"])))
    return {"read": True, "changes": n, "applied": True, "notes": notes}


def cmd_gitlab(args):
    cfg = load_config(args.config, args.customer)
    run_gitlab(cfg, args.remote, os.environ.get(args.token_env or TOKEN_ENV, "").strip(),
               apply=args.apply, align=args.align, api_url=args.api_url)


# ── 점검 (모의 서버) ──────────────────────────────────────────────────

def cmd_selftest(_args):
    import threading
    from http.server import BaseHTTPRequestHandler, HTTPServer

    state = {"labels": [], "boards": [], "seq": 100, "writes": 0}

    def nid():
        state["seq"] += 1
        return state["seq"]

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def send(self, code, obj):
            raw = json.dumps(obj).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def handle_any(self):
            if self.headers.get("PRIVATE-TOKEN") != "t-selftest":
                return self.send(401, {"message": "401 Unauthorized"})
            u = urllib.parse.urlsplit(self.path)
            parts = [urllib.parse.unquote(x) for x in u.path.split("/") if x][2:]
            n = int(self.headers.get("Content-Length") or 0)
            data = json.loads(self.rfile.read(n).decode("utf-8")) if n else {}
            m = self.command
            if m != "GET":
                state["writes"] += 1
            if parts[:1] != ["projects"] or len(parts) < 2 or parts[1] not in ("grp/app", "7"):
                return self.send(404, {"message": "404 Project Not Found"})
            rest = parts[2:]
            if not rest:
                return self.send(200, {"id": 7, "path_with_namespace": "grp/app"})
            if rest == ["labels"]:
                if m == "GET":
                    return self.send(200, state["labels"])
                row = {"id": nid(), "name": data["name"], "color": data["color"], "description": data.get("description")}
                state["labels"].append(row)
                return self.send(201, row)
            if rest[0] == "boards":
                if len(rest) == 1:
                    if m == "GET":
                        return self.send(200, state["boards"])
                    row = {"id": nid(), "name": data["name"], "hide_backlog_list": False, "hide_closed_list": False, "lists": []}
                    state["boards"].append(row)
                    return self.send(201, row)
                board = [b for b in state["boards"] if b["id"] == int(rest[1])][0]
                if len(rest) == 2:
                    board.update({k: v for k, v in data.items() if k in ("hide_backlog_list", "hide_closed_list")})
                    return self.send(200, board)
                if len(rest) == 3:
                    if m == "GET":
                        return self.send(200, board["lists"])
                    lab = [x for x in state["labels"] if x["id"] == data["label_id"]][0]
                    row = {"id": nid(), "label": lab, "position": len(board["lists"])}
                    board["lists"].append(row)
                    return self.send(201, row)
                row = [x for x in board["lists"] if x["id"] == int(rest[3])][0]
                board["lists"].remove(row)
                board["lists"].insert(data["position"], row)
                for i, x in enumerate(board["lists"]):
                    x["position"] = i
                return self.send(200, row)
            return self.send(404, {"message": "404 Not Found"})

        do_GET = do_POST = do_PUT = handle_any

    srv = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    remote = "http://127.0.0.1:%d/grp/app.git" % srv.server_address[1]
    quiet = lambda *_a: None
    ok, rows = True, []

    def check(name, cond):
        nonlocal ok
        ok = ok and bool(cond)
        rows.append("%s %s" % ("통과" if cond else "실패", name))

    def names(board_name):
        b = [x for x in state["boards"] if x["name"] == board_name][0]
        return [x["label"]["name"] for x in b["lists"]]

    def stops(fn):
        try:
            fn()
        except Stop:
            return True
        return False

    try:
        cfg = load_config(None, "고객사A")
        want = [[x["label"] for x in b["lists"]] for b in cfg["boards"]]
        total = len(all_labels(cfg)) + len(cfg["boards"]) + sum(len(w) for w in want)
        r = run_gitlab(cfg, remote, "t-selftest", out=quiet)
        check("미리보기는 읽기만(쓰기 0건 · 바꿀 것 %d건)" % total, r["changes"] == total and state["writes"] == 0)
        r = run_gitlab(cfg, remote, "t-selftest", apply=True, out=quiet)
        check("적용 — 라벨 %d · 보드 %d · 단계 순서 일치" % (len(all_labels(cfg)), len(cfg["boards"])),
              len(state["labels"]) == len(all_labels(cfg)) and [names(b["name"]) for b in cfg["boards"]] == want)
        check("목록 숨김 설정 반영", all(b["hide_backlog_list"] and b["hide_closed_list"] for b in state["boards"]))
        w = state["writes"]
        r = run_gitlab(cfg, remote, "t-selftest", apply=True, out=quiet)
        check("다시 적용하면 바꿀 것 0건", r["changes"] == 0 and state["writes"] == w)
        first = state["boards"][0]
        first["lists"].reverse()
        first["lists"] = [x for x in first["lists"] if x["label"]["name"] != want[0][1]]
        for i, x in enumerate(first["lists"]):
            x["position"] = i
        before = names(first["name"])
        r = run_gitlab(cfg, remote, "t-selftest", apply=True, out=quiet)
        check("단계가 있는 보드는 빠진 단계만 끝에 추가(순서 유지)", names(first["name"]) == before + [want[0][1]])
        r = run_gitlab(cfg, remote, "t-selftest", apply=True, align=True, out=quiet)
        check("--align 이면 순서까지 양식대로", names(first["name"]) == want[0])
        check("토큰 없이 미리보기는 서버를 읽지 않음", run_gitlab(cfg, remote, "", out=quiet)["read"] is False)
        check("토큰 없이 --apply 는 거절", stops(lambda: run_gitlab(cfg, remote, "", apply=True, out=quiet)))
        check("틀린 토큰은 거절", stops(lambda: run_gitlab(cfg, remote, "wrong", out=quiet)))
        check("고객사 미지정이면 거절", stops(lambda: run_gitlab(load_config(None), remote, "t-selftest", out=quiet)))
        check("주소의 토큰 거절", stops(lambda: parse_remote("https://user:secret@gitlab.example.com/grp/app.git")))
        check("http 주소 거절(내 PC 제외)", stops(lambda: parse_remote("http://gitlab.example.com/grp/app.git")))
        check("ssh 주소 · 보드 주소 해석",
              parse_remote("git@gitlab.example.com:grp/sub/app.git")[1:] == ("https://gitlab.example.com/api/v4", "grp/sub/app")
              and parse_remote("https://gitlab.example.com/grp/app/-/boards#/")[2] == "grp/app")
    finally:
        srv.shutdown()
    for line in rows:
        print(line)
    print("selftest: %s (%d항목)" % ("통과" if ok else "실패", len(rows)))
    if not ok:
        sys.exit(1)


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="GitLab 이슈 보드 단계 만들기 (보드 · 목록 · 라벨)")
    sub = ap.add_subparsers(dest="cmd")
    sub.required = True

    def common(p):
        p.add_argument("--config", help="단계 양식 파일 (기본 templates/issue-board/default.json · 프로젝트 사본은 init 으로)")
        p.add_argument("--customer", help="라벨 이름의 {고객사} 자리에 넣을 이름")

    p = sub.add_parser("show", help="단계 보기")
    common(p)
    p.add_argument("--json", action="store_true")
    p.set_defaults(fn=cmd_show)
    p = sub.add_parser("init", help="고쳐 쓸 사본 만들기")
    common(p)
    p.add_argument("--out", required=True, help="사본 파일 경로 (예 output/{slug}/issue-board.json)")
    p.set_defaults(fn=cmd_init)
    p = sub.add_parser("gitlab", help="GitLab 프로젝트에 맞추기 — 미리보기 · 적용은 --apply")
    common(p)
    p.add_argument("--remote", required=True, help="저장소 주소 (https · ssh — 토큰 · 비밀번호를 넣지 않는다)")
    p.add_argument("--api-url", help="GitLab API 주소 (기본 https://{호스트}/api/v4)")
    p.add_argument("--token-env", help="토큰을 읽을 환경 변수 이름 (기본 %s)" % TOKEN_ENV)
    p.add_argument("--align", action="store_true", help="단계가 이미 있는 보드도 순서 · 목록 숨김 설정을 양식에 맞춘다")
    p.add_argument("--apply", action="store_true", help="GitLab 에 적용한다 (사용자 확인을 받은 뒤에만)")
    p.set_defaults(fn=cmd_gitlab)
    p = sub.add_parser("selftest", help="모의 서버로 동작 점검")
    p.set_defaults(fn=cmd_selftest)
    args = ap.parse_args()
    try:
        args.fn(args)
    except Stop as e:
        sys.exit("[ERROR] %s" % e)


if __name__ == "__main__":
    main()
