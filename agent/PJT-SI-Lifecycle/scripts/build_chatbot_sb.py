#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""챗봇 SB 원클릭 빌드: 인텐트 번호 1개 → SB HTML 일체 생성.

  python scripts/build_chatbot_sb.py 7          (리포 루트 기준 · macOS 는 python3)

단계: ① chatbot_to_sb.py (워크북 09계약+10바인딩 → screens.json)
      ② generate_sb.py  (screens.json → 화면별 SB HTML)
      ③ index.html      (라벨 단 iframe 묶음)
출력: ~/Downloads/SB_챗봇/IT### (탐색기 · Finder에서 열람) + {임시 폴더}/sb_view/IT### (미리보기 서버용 미러 — OS의 임시 폴더)
     · CHATBOT_OUT 환경변수로 출력 루트 변경 가능(기본 ~/Downloads/SB_챗봇)
"""
import os, sys, subprocess, shutil, tempfile

# Windows 콘솔(cp949)이 못 쓰는 문자로 죽지 않도록 표준출력만 utf-8로 맞춘다.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

from collections import defaultdict
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
# 스킬 루트는 이 스크립트 위치에서 유도한다 (설치 경로에 의존하지 않음)
SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEN = os.path.join(SKILL, 'scripts', 'generate_sb.py')
XLSX = (os.environ.get('CHATBOT_XLSX') or '').strip().strip('<>').strip()
OUT_ROOT = os.path.expanduser(os.environ.get('CHATBOT_OUT', '~/Downloads/SB_챗봇'))
CIRC = '①②③④⑤⑥⑦⑧⑨⑩'

def build_index(target, outdir):
    """08(모듈순/명/유형)+09(컴포넌트명)+10(바인딩 컴포넌트) → 라벨 iframe 인덱스."""
    wb = openpyxl.load_workbook(XLSX)
    ws8, ws9, ws10 = wb['8_시나리오모듈'], wb['09_컴포넌트스키마'], wb['10_모듈콘텐츠바인딩']
    cname = {}
    for r in range(3, ws9.max_row + 1):
        c = ws9.cell(r, 1).value
        if c:
            cname[c] = ws9.cell(r, 2).value
    binds = defaultdict(list)
    for r in range(3, ws10.max_row + 1):
        code = ws10.cell(r, 1).value
        if code and str(code).startswith('IT'):
            binds[code].append(ws10.cell(r, 5).value)
    mods = []
    for r in range(3, ws8.max_row + 1):
        if ws8.cell(r, 2).value == target:
            mods.append(dict(code=ws8.cell(r, 1).value, step=ws8.cell(r, 4).value,
                             name=ws8.cell(r, 5).value, atype=ws8.cell(r, 7).value))
    mods.sort(key=lambda m: str(m['step']))
    rows = ''
    for i, m in enumerate(mods):
        comps = []
        for c in binds[m['code']]:
            if c and c not in comps:
                comps.append(c)
        clabel = ' + '.join(f'{c} {cname.get(c, "")}' for c in comps)
        rows += (f'  <h2>{CIRC[i]} {m["code"]} — {m["name"]} ({m["atype"]} / {clabel})</h2>\n'
                 f'  <div class="frame-wrap"><iframe src="{m["code"]}.html"></iframe></div>\n')
    doc = ('<!DOCTYPE html><html lang="ko"><head><meta charset="UTF-8">\n'
           f'<title>IT{target:03d} SB</title>\n<style>\n'
           '  body{margin:0;background:#6d7882;font-family:sans-serif;}\n'
           '  h2{color:#fff;margin:18px 0 6px 16px;font-size:15px;font-weight:600;}\n'
           '  .frame-wrap{width:1280px;height:760px;overflow:hidden;margin:0 16px 24px;border:1px solid #33363d;background:#fff;}\n'
           '  iframe{width:2560px;height:1520px;transform:scale(.5);transform-origin:top left;border:0;display:block;}\n'
           '</style></head>\n<body>\n' + rows + '</body></html>\n')
    with open(os.path.join(outdir, 'index.html'), 'w', encoding='utf-8', newline='\n') as f:   # 줄바꿈 LF 고정
        f.write(doc)
    return len(mods)

def require_workbook():
    """인텐트 워크북 경로가 지정됐는지 확인하고, 아니면 방법을 안내하고 멈춘다."""
    if not XLSX:
        sys.exit(
            "[ERROR] 인텐트 워크북 경로 미지정\n"
            "  환경변수 CHATBOT_XLSX 에 워크북(xlsx) 경로 지정 뒤 재실행\n"
            '    PowerShell(Windows) : $env:CHATBOT_XLSX = "C:\\경로\\인텐트정의.xlsx"\n'
            '    bash · zsh(macOS)   : export CHATBOT_XLSX="/경로/인텐트정의.xlsx"\n'
            "  워크북 필수 시트: 8_시나리오모듈 · 09_컴포넌트스키마 · 10_모듈콘텐츠바인딩"
        )
    if not os.path.exists(XLSX):
        sys.exit(f"[ERROR] 인텐트 워크북 미발견: {XLSX}  (CHATBOT_XLSX 로 지정한 경로)")


def main():
    args = [a for a in sys.argv[1:]]
    generic = '--generic' in args
    args = [a for a in args if a != '--generic']
    if any(a in ('-h', '--help') for a in args):         # 워크북 확인보다 먼저 — 도움말은 워크북 없이도 나온다
        print((__doc__ or '').strip())
        return
    if not args:
        sys.exit('사용법: build_chatbot_sb.py <인텐트번호> [--generic]   예) 7 / 7 --generic')
    require_workbook()
    target = int(args[0])
    tag = f'IT{target:03d}'
    out_tag = f'{tag}_GENERIC' if generic else tag   # 제네릭 출력은 별도 폴더(실데이터 SB와 분리)
    out = os.path.join(OUT_ROOT, out_tag)
    mirror = os.path.join(tempfile.gettempdir(), 'sb_view', out_tag)
    os.makedirs(out, exist_ok=True)
    json_path = os.path.join(HERE, '_build', f'{tag}_screens.json')

    # 제네릭 모드 플래그를 변환기 서브프로세스에 환경변수로 전달
    env = dict(os.environ)
    if generic:
        env['CHATBOT_GENERIC'] = '1'
        print('· 제네릭(공통가이드) 모드: 와이어프레임=플레이스홀더, 디스크립션=변수명')

    # ① 변환
    print(f'① 변환  {tag} …')
    subprocess.run([sys.executable, os.path.join(HERE, 'chatbot_to_sb.py'), str(target)],
                   check=True, env=env)
    # ② SB HTML
    print(f'② 생성  → {out}')
    subprocess.run([sys.executable, GEN, '--variant', 'mobile',
                    '--input', json_path, '--output', out], check=True)
    # ③ 인덱스
    n = build_index(target, out)
    print(f'③ 인덱스 index.html ({n} 화면)')
    # 미러(미리보기 서버용)
    if os.path.isdir(mirror):
        shutil.rmtree(mirror)
    shutil.copytree(out, mirror)

    print('\n완료')
    print(f'  · 브라우저로 열기: {os.path.join(out, "index.html")}')
    print(f'  · 미리보기 서버 주소(서버를 따로 띄운 경우): http://127.0.0.1:8765/{out_tag}/index.html · 이 도구는 서버 미기동')

if __name__ == '__main__':
    main()
