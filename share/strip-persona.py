#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""share/strip-persona.py — 공유 리포 전용 · 2026-12-09 신설

원본 리포 내용을 공유 리포로 내보낼 때 관리자 개인 판단 기준(단이 · 옛 이름 Dan Jr. · persona.md)을
가리키는 문구를 지운다. share/mirror-from-source.sh 가 임시 폴더에 꺼낸 원본에 대고 부른다.

  python strip-persona.py ROOT [--scope 상대경로] [--no-check]   ROOT 아래 문서를 제자리에서 고친다
  python strip-persona.py --file 파일.md [--no-check]            파일 하나만(마크다운 규칙)

- 지우는 것: 전역 규칙의 페르소나 조항 · 「등급 조회」 줄 · 판단 항목 번호 표기 · 후보 큐 문구 · 옛 이름이 든 줄
- 건드리지 않는 것: share/ · .githooks/ · 외부 스킬 백업 폴더 · 제안 하네스의 다관점 검토(persona-review) ·
  사용자 여정의 페르소나처럼 뜻이 다른 낱말
- 고친 뒤 관련 문구가 남으면 그 줄을 stderr 에 적고 종료 코드 3 (--no-check 면 점검 생략)
- 표준 라이브러리만 · Python 3.8 이상 · Windows / macOS / Linux 공통
"""
import os
import re
import sys

N = r'(?:단이|Dan Jr\.?|단영 2세)'
SKIP_TOP = {'.git', 'share', '.githooks', 'node_modules'}
VENDOR = ('skills/ui-ux-pro-max-skill', 'skills/im-not-ai', 'skills/impeccable', 'skills/toss-design-skill',
          'skills/frontend-design', 'skills/hallmark', 'skills/web-design-guidelines', 'skills/taste-skill',
          'skills/eli5')
MD_EXT = ('.md',)
TEXT_EXT = ('.md', '.html', '.htm', '.txt', '.ts', '.tsx', '.js', '.mjs', '.py', '.sh', '.json', '.css', '.yml', '.yaml')
MAX_BYTES = 5000000

# 1) 줄 안의 조각만 지우거나 바꾸는 규칙 (모든 글 파일)
FRAGMENTS = [
    (r' · ' + N + r' 등급 [A-C] 자동 적용(?=\s*$)', ''),
    (r' 사용자가 고른 판단 · 반복 지적 → ' + N + r' 후보 큐 「대기」\.', ''),
    (r' · ' + N + r' 후보 N건', ''),
    (r' · persona [A-Z]-\d+\)', ')'),
    (r'\(persona [A-Z]-\d+\)', ''),
    (r' = persona [A-Z]-\d+ · [A-Z]-\d+, 반복 아이콘 = [A-Z]-\d+', ''),
    (r' ?\(' + N + r' [A-Z]-\d+(?: · [A-Z]-\d+)*(?: · [A-C])?(?: 적용)?(?: 형식)?\)', ''),
    (r'\(' + N + r' [A-Z]-\d+(?: · [A-Z]-\d+)* 적용,\s*', '('),
    (N + r' [A-Z]-\d+(?: · [A-Z]-\d+)*대로 ', ''),
    (r' · ' + N + r' [A-Z]-\d+\)', ')'),
    (r' · ' + N + r' 등급 조회 대상 제외', ''),
    (r' · ' + N + r' 등급 조회 · ', ' · '),
    (r' · ' + N + r'\(`persona\.md`\)의 인테이크 · GATE 등급 조회', ''),
    (r'공통 = ' + N + r'\(`persona\.md`\) 게이트 등급 · ', '공통 = '),
    (r'(전역 디자인 플레이북) · ' + N + r' persona의 디자인 항목', r'\1'),
    (r'플레이북 · ' + N + r'와', '플레이북과'),
    (r'플레이북 · ' + N + r'를', '플레이북을'),
    (r'\] ' + N + r' · 수정 페이지', '] 담당자 · 수정 페이지'),
    (r'`\.\./\.\./persona(?:/…)?` · ', ''),
    (r' · `\.\./\.\./persona(?:/…)?`', ''),
    (r' ?괄호 안은 ' + N + r' 지침 ID\.', ''),
    (N + r' 지침 ID\(D-xx\) · 검토 심각도\(P0-P2\)와', '검토 심각도(P0-P2) 등 다른 ID와'),
    (r'`persona\.md` · 메모리 · 릴리즈노트에 남은', '메모리 · 릴리즈노트에 남은'),
    (r'작업 중 확인한 ' + N + r' 판단', '작업 중 판단'),
    (N + r' 판단(?:\([A-C]\))?', '작업자 판단'),
    (r'^(#{2,6} [0-9.]+ )' + N + r' 등급과의 관계', r'\1반드시 묻는 항목'),
    (r'`persona\.md`에 이 질문과 같은 상황의 A · B 항목이 생기기 전까지는 \*\*C\(반드시 묻기\)\*\* 로 다룬다 — ', '이 질문은 **반드시 묻는다** — '),
    (r'^(\s*- )건너뛴 질문은 완료 보고에 ID 표기\(예 「' + N + r' 적용: [A-Z]-\d+\([A-C]\)」\) · 처음 쓰는 업무명\([A-Z]-\d+ · [A-C]\)과', r'\1처음 쓰는 업무명과'),
    (r' — Dan Jr\.? 절의 리포 전용 문구\([^)]*\) 유지', ''),
    (N + r' 스킬\(`skills/danjr`\) · 페르소나\(`persona`\)', '개인 전용 스킬 · 판단 기준 파일'),
]
FRAGMENTS = [(re.compile(p), r) for p, r in FRAGMENTS]

# 2) 줄째 지우는 규칙 (마크다운만 · 조각 규칙 다음)
DROP_LINE = re.compile(
    r'persona\.md|candidates\.md|~/\.claude/persona|제2의 나|Dan Jr|단영 2세|'
    + N + r' ?(?:등급|적용:|후보 큐)|^작성자명 등 다른 질문의 등급 조회는 종전대로다')
# 3) 절째 지우는 규칙 (마크다운만) — 제목이 걸리면 같은 수준 이상의 다음 제목 앞까지
DROP_HEAD = re.compile(r'^(#{1,6}) .*' + N + r'.*(?:페르소나|골든셋)')
HEAD = re.compile(r'^(#{1,6}) ')
# 4) 점검 — 고친 뒤에도 남으면 알린다
LEFT = re.compile(
    r'Dan Jr|단영 2세|persona\.md|candidates\.md|~/\.claude/persona|\.\./persona|제2의 나|'
    r'단이 ?(?:등급|후보|적용|판단|지침|페르소나|persona|스킬)|[(·\]] ?단이 [A-Z·]')
FENCE = ('```', '~~~')


def clean(text, markdown):
    out, skip_level, in_code = [], 0, False
    for line in text.splitlines(True):
        body = line.rstrip('\r\n')
        eol = line[len(body):]
        if markdown:
            if body.lstrip().startswith(FENCE):
                in_code = not in_code
            m = None if in_code else HEAD.match(body)
            if m:
                level = len(m.group(1))
                if skip_level and level <= skip_level:
                    skip_level = 0
                if not skip_level and DROP_HEAD.match(body):
                    skip_level = level
            if skip_level:
                continue
        new = body
        for rx, rep in FRAGMENTS:
            new = rx.sub(rep, new)
        if markdown and DROP_LINE.search(new):
            continue
        out.append(new + eol)
    return ''.join(out)


def handle(path, markdown, check, shown):
    try:
        if os.path.islink(path) or os.path.getsize(path) > MAX_BYTES:
            return 0
        with open(path, 'rb') as f:
            raw = f.read()
        text = raw.decode('utf-8')
    except (OSError, UnicodeDecodeError):
        return 0
    new = clean(text, markdown)
    if new != text:
        with open(path, 'wb') as f:
            f.write(new.encode('utf-8'))
    left = 0
    if check:
        for i, line in enumerate(new.splitlines(), 1):
            if LEFT.search(line):
                left += 1
                sys.stderr.write('%s:%d: %s\n' % (shown, i, line.strip()[:140]))
    return left


def main(argv):
    check = '--no-check' not in argv
    argv = [a for a in argv if a != '--no-check']
    if len(argv) >= 2 and argv[0] == '--file':
        left = handle(argv[1], True, check, os.path.basename(argv[1]))
        return 3 if left else 0
    if not argv:
        sys.stderr.write(__doc__)
        return 2
    root = os.path.abspath(argv[0])
    scope = ''
    if '--scope' in argv:
        scope = argv[argv.index('--scope') + 1].strip('/').replace('\\', '/')
    left = 0
    for base, dirs, files in os.walk(root):
        rel = os.path.relpath(base, root).replace('\\', '/')
        rel = '' if rel == '.' else rel
        keep = []
        for d in dirs:
            r = (rel + '/' + d) if rel else d
            if (not rel and d in SKIP_TOP) or r in VENDOR or d == 'node_modules':
                continue
            keep.append(d)
        dirs[:] = keep
        for name in files:
            r = (rel + '/' + name) if rel else name
            if not name.lower().endswith(TEXT_EXT):
                continue
            in_scope = (not scope) or r == scope or r.startswith(scope + '/')
            left += handle(os.path.join(base, name), name.lower().endswith(MD_EXT), check and in_scope, r)
    if left:
        sys.stderr.write('남은 문구 %d줄 — share/strip-persona.py 규칙 확인\n' % left)
        return 3
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
