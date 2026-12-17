#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""어드민 SB 빌더 — 템플릿 스타일 + 화면 본문 → SB 일체 생성 (종전 2560 시트 · 어드민 특수 분기).

흐름:
  ① 템플릿 스타일(templates/admin-<template>.html) + 화면 본문(samples/admin/<id>.src.html) 결합
  ② generate_sb.py --variant pc|mobile 로 ETRIBE SB HTML 렌더

사용 (리포 루트 기준 · macOS 는 python3):
  python scripts/build_admin_sb.py 배너목록                     # 레지스트리 키 (기본 템플릿 = common)
  python scripts/build_admin_sb.py --src path.src.html --id ADM-X-001 --title "..." --path "..." [--template krds --variant mobile]

규칙:
  - 템플릿 = 컴포넌트 룩의 단일 출처(templates/admin-<template>.html). 기본 'common'(공통 어드민 · 권장 기본).
    이름은 common · chatbot · krds 또는 admin-common 처럼 접두사를 붙여도 된다.
  - common · chatbot 은 PC 고정. krds 만 --variant mobile 을 쓸 수 있다.
  - 착수 흐름(D-3 화면설계 · E 디자인 · F 퍼블리싱)의 관리자 화면은 이 도구가 아니라 화면설계서 시트(build_frd.py)와
    admin_screen.py 가 같은 템플릿으로 만든다 — rules/admin-sb.md 머리말.
  - 새 화면은 templates/admin-<template>.html 클래스로 본문을 작성해
    samples/admin/<id>.src.html 로 저장 후 SCREENS에 등록하면 키로 호출 가능.
  - 환경변수: ADMIN_OUT(출력 루트, 기본 ~/Downloads/SB_어드민) · ADMIN_AUTHOR(작성자, 기본 '-' = 미지정 표시).
"""
import argparse, datetime, glob, json, os, re, subprocess, sys, unicodedata

# Windows 콘솔(cp949)이 못 쓰는 문자로 죽지 않도록 표준출력만 utf-8로 맞춘다.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass


HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
BUILD_DIR = os.path.join(HERE, '_build')

# 설계 완료 어드민 화면 레지스트리 (키 → 메타 + 본문 소스)
# 이 리포에는 메인 관리 화면 견본 9장만 수록한다 (화면 코드 DEMO · 고객사 표기 없는 견본).
SCREENS = {
    # 메인 관리 — IA v0.3 «TO-BE 관리자» 채번 (공통 템플릿, --template common)
    # (구 ADM-MAIN-001~003 체계는 2026-07-22 IA 재구성으로 폐기)
    '배너목록': dict(id='DEMO-AD-MN01-0000', title='메인 관리 > 메인 배너 관리 > 목록',
                 path='Admin > 메인 관리 > 메인 배너 관리', src='samples/admin/DEMO-AD-MN01-0000.src.html'),
    '배너등록': dict(id='DEMO-AD-MN01-1000', title='메인 관리 > 메인 배너 관리 > 등록',
                 path='Admin > 메인 관리 > 메인 배너 관리 > 등록', src='samples/admin/DEMO-AD-MN01-1000.src.html'),
    '배너수정': dict(id='DEMO-AD-MN01-1100', title='메인 관리 > 메인 배너 관리 > 상세/수정',
                 path='Admin > 메인 관리 > 메인 배너 관리 > 상세/수정', src='samples/admin/DEMO-AD-MN01-1100.src.html'),
    '메인도입사례': dict(id='DEMO-AD-MN01-2000', title='메인 관리 > 메인 콘텐츠 관리 > 도입사례 관리',
                 path='Admin > 메인 관리 > 메인 콘텐츠 관리 > 도입사례 관리', src='samples/admin/DEMO-AD-MN01-2000.src.html'),
    '메인인사이트': dict(id='DEMO-AD-MN01-2100', title='메인 관리 > 메인 콘텐츠 관리 > 인사이트 관리',
                 path='Admin > 메인 관리 > 메인 콘텐츠 관리 > 인사이트 관리', src='samples/admin/DEMO-AD-MN01-2100.src.html'),
    '신뢰지표': dict(id='DEMO-AD-MN01-2200', title='메인 관리 > 메인 콘텐츠 관리 > 신뢰 지표 관리',
                 path='Admin > 메인 관리 > 메인 콘텐츠 관리 > 신뢰 지표 관리', src='samples/admin/DEMO-AD-MN01-2200.src.html'),
    '메인팝업목록': dict(id='DEMO-AD-MN02-0000', title='메인 관리 > 메인 팝업 관리 > 목록',
                 path='Admin > 메인 관리 > 메인 팝업 관리', src='samples/admin/DEMO-AD-MN02-0000.src.html'),
    '메인팝업등록': dict(id='DEMO-AD-MN02-1000', title='메인 관리 > 메인 팝업 관리 > 등록',
                 path='Admin > 메인 관리 > 메인 팝업 관리 > 등록', src='samples/admin/DEMO-AD-MN02-1000.src.html'),
    '메인팝업수정': dict(id='DEMO-AD-MN02-2000', title='메인 관리 > 메인 팝업 관리 > 상세/수정',
                 path='Admin > 메인 관리 > 메인 팝업 관리 > 상세/수정', src='samples/admin/DEMO-AD-MN02-2000.src.html'),
}


def template_name(name):
    return re.sub(r'^admin-', '', str(name or 'common').strip()) or 'common'


def template_path(name):
    name = template_name(name)
    p = os.path.join(SKILL, 'templates', f'admin-{name}.html')
    if not os.path.exists(p):
        have = sorted(re.sub(r'^admin-|\.html$', '', os.path.basename(x)) for x in glob.glob(os.path.join(SKILL, 'templates', 'admin-*.html')))
        sys.exit(f"[ERROR] 템플릿 없음: {p}\n  쓸 수 있는 템플릿: {' · '.join(have) or '-'}")
    return p


def build(*, sid, title, path_str, src, template, author, out_root, variant='pc'):
    template = template_name(template)
    if variant == 'mobile' and template != 'krds':
        sys.exit(f"[ERROR] admin-{template} 은 PC 고정입니다. 모바일은 --template krds 만 지원합니다.")
    style = open(template_path(template), encoding='utf-8').read().strip()
    src_abs = src if os.path.isabs(src) else os.path.join(SKILL, src)
    if not os.path.exists(src_abs):
        sys.exit(f"[ERROR] 화면 본문 없음: {src_abs}")
    body = open(src_abs, encoding='utf-8').read().strip()
    full = style + '\n' + body

    os.makedirs(BUILD_DIR, exist_ok=True)
    jp = os.path.join(BUILD_DIR, f'{sid}_screens.json')
    data = dict(feature_id=sid, feature_name=title, author=author,
                ymd=datetime.date.today().strftime('%Y-%m-%d'),
                channel='Admin',
                screens=[dict(id=sid, title=title, path=path_str, body=full)])
    with open(jp, 'w', encoding='utf-8', newline='\n') as f:               # 줄바꿈 LF 고정
        json.dump(data, f, ensure_ascii=False)

    subprocess.run([sys.executable, os.path.join(HERE, 'generate_sb.py'),
                    '--variant', variant, '--input', jp, '--output', out_root], check=True)
    print(f"\n완료: {os.path.join(out_root, sid + '.html')}")
    print(f"  템플릿: admin-{template}  ·  본문: {src}")


def main():
    ap = argparse.ArgumentParser(description="어드민 SB 빌더 (종전 2560 시트)")
    ap.add_argument('screen', nargs='?', help="레지스트리 키 (예: 배너목록)")
    ap.add_argument('--src', help="화면 본문 HTML 경로 (레지스트리 미사용 시)")
    ap.add_argument('--id', help="화면 ID")
    ap.add_argument('--title', help="화면 제목")
    ap.add_argument('--path', default='', help="화면 경로")
    ap.add_argument('--template', default='common', help="템플릿명 common(기본) · chatbot · krds")
    ap.add_argument('--variant', choices=['pc', 'mobile'], default='pc', help="pc(기본) · mobile 은 krds 템플릿만")
    ap.add_argument('--author', default=os.environ.get('ADMIN_AUTHOR', '-'))
    ap.add_argument('--out', default=os.path.expanduser(os.environ.get('ADMIN_OUT', '~/Downloads/SB_어드민')))
    a = ap.parse_args()

    if a.screen:
        nfc = lambda s: unicodedata.normalize('NFC', s)          # macOS 터미널 · 파일 이름에서 온 자모 분리형(NFD) 입력도 같은 키로 찾는다
        table = {nfc(k): v for k, v in SCREENS.items()}
        key = nfc(a.screen)
        if key not in table:
            sys.exit(f"[ERROR] 미등록 화면: {key}\n  등록 화면: {', '.join(SCREENS)}")
        m = table[key]
        build(sid=m['id'], title=m['title'], path_str=m['path'], src=m['src'],
              template=a.template, author=a.author, out_root=a.out, variant=a.variant)
    elif a.src and a.id and a.title:
        build(sid=a.id, title=a.title, path_str=a.path, src=a.src,
              template=a.template, author=a.author, out_root=a.out, variant=a.variant)
    else:
        sys.exit("사용법: build_admin_sb.py <레지스트리키>  |  --src <본문> --id <ID> --title <제목> [--path ..]")


if __name__ == '__main__':
    main()
