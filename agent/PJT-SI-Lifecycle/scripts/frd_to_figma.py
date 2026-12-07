#!/usr/bin/env python3
"""화면설계서(FRD 시트) 입력 → Figma 레이어 — D-3 화면설계 「Figma 생성」. build_frd.py 와 같은 입력을 쓴다.

    python scripts/frd_to_figma.py --input "output/{slug}/_workspace/frd-fo.json" -o "output/{slug}/_workspace/figma" \\
        --section "{코드}-DG-화면설계서-v0.1-{YYYYMMDD}_FO_PC" [--screen-flow]

만드는 파일(-o 폴더)
    frd_00_section.svg · frd_01_{화면ID}.svg …   전송 파일(시트마다 하나). upload_assets 로 올린 뒤 scripts/figma_build.js 로 조립
    frd_99_flow.svg                              (--screen-flow) 화면 플로우 — 흐름 묶음 제목 · 바탕 + 누르는 곳에서 다음 시트까지 연결선(맨 나중에 조립)
    frd_report.json                              시트별 프레임 이름 · 자리 · 항목 수 · 번호 수 · 연결 — Figma 조립 결과와 대조
    frd_preview_01.svg · frd_preview_flow.svg    올리기 전에 눈으로 보는 미리보기(첫 시트 · 전체 배치와 연결선)

시트 배치 — 기본은 입력 순서대로 한 줄에 --cols(기본 4)장씩.
--screen-flow (화면 플로우 · 선택 사항 — D-3에서 묻고 사용자가 적용을 확인했을 때만) 를 주면 흐름 묶음(입력의 flows)마다 한 줄로
놓고 시트 사이 연결을 그린다. C Service Flow의 플로우차트(scripts/flow_to_figma.py)와는 다른 것이다. 연결은 와이어의 data-link(도착 화면 ID)에서 나오고, 선(그레이톤 · 시트 밖 6 · 시트 안 3)은 시트를 가리지 않게
캔버스 가장자리의 빈 세로줄 → 줄 사이 통로 → 도착 시트 왼쪽으로만 꺾어 간다. 배치와 길 찾기는 HTML 플로우맵과 같은 코드
(templates/frd/route.js)를 쓴다.

Figma 구조 — ETRIBE 화면설계 가이드 「FRD doc. sample」과 같은 레이어 이름 · 자동 레이아웃
    {화면ID} {화면명}
      └ +화면설계
          ├ Page Index            (+ Top Row · + Bottom Row → Cell → Content)
          ├ ++Wireframe           (PC Canvas 1920 / MO Canvas 360 · 팝업 · 영역 · 번호 · 연결선)
          └ Desc.Section          (+ REQ / Common · + Detail Text · 고정타이틀 · 공통정책 및 정의 · 항목정의)
    번호(1, 2 …)는 가이드 라이브러리의 「depth 1 - no.」 인스턴스로 넣고, 라이브러리를 못 불러오면 같은 모양의 프레임으로 넣는다.
    하위 번호(4-1, 4-2 …)는 같은 색(회색 바탕 · 빨강 글자)의 알약 프레임으로 넣는다 — 라이브러리의 「depth 2 - no.」는 글자 한 자짜리 원(50)이라
    「4-1」이 들어가지 않는다.
    글꼴은 Noto Sans KR(Figma MCP 실행 환경에 Pretendard가 없다).
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import envtools                                              # noqa: E402
import build_frd                                             # noqa: E402
from build_frd import (TPL, assets, desc_html, flow_groups, header_cells, info_lines, item_groups, load_screens,  # noqa: E402
                       no_width, parse_line, spans, sub_numbers)
from figma_kit import FONT_LINK, count_layers, preview_svg, run_in_chrome, write_payload  # noqa: E402

KEY_NO1 = "9344598658aa31eee97d6d6fb48d4a77b92525aa"     # 가이드 라이브러리 depth 1 - no.
LINE, LINE2, LAB, LAB2, MARK = "#616161", "#7F7F7F", "#E5E5E5", "#F1F1F1", "#9747FF"
FLOW = "#7F7F7F"                        # 시트 사이 연결선 · 이름표 — 그레이톤(보라는 시트 안의 번호 · 영역 · 연결선 전용)
FLOW_W, FLOW_IN = 6, 3                  # 시트 밖 굵기 · 시트 안 굵기
REF, WARN = "#2843CA", "#DF2F41"
W_IN, W_WF, W_DS = 3679, 2625, 1054

EXTRACT_JS = r"""
const R=v=>Math.round(v*100)/100;
function hex(c){ const m=String(c).match(/rgba?\(([^)]+)\)/); if(!m) return null; const p=m[1].split(/[\s,\/]+/).filter(Boolean).map(parseFloat); const a=p.length>3?p[3]:1; if(a===0) return null; return '#'+p.slice(0,3).map(v=>Math.round(v).toString(16).padStart(2,'0')).join('')+(a<1?Math.round(a*255).toString(16).padStart(2,'0'):''); }
const SIDES=['Top','Right','Bottom','Left'];
const bw=cs=>SIDES.map(s=>cs['border'+s+'Style']==='none'?0:parseFloat(cs['border'+s+'Width'])||0);
const pads=cs=>SIDES.map(s=>parseFloat(cs['padding'+s])||0);
function boxed(cs){ return !!hex(cs.backgroundColor)||bw(cs).some(v=>v>0)||pads(cs).some(v=>v>0); }
const INLINE=new Set(['SPAN','B','STRONG','I','EM','S','U','SMALL','A']);
function inlineOnly(el){ let has=false; for(const c of el.childNodes){ if(c.nodeType===3){ if(c.textContent.trim()) has=true; continue; } if(c.nodeType!==1||c.tagName==='BR') continue; const cs=getComputedStyle(c); if(!INLINE.has(c.tagName)||cs.display!=='inline'||boxed(cs)||c.classList.contains('mk')) return false; if(c.textContent.trim()){ if(!inlineOnly(c)) return false; has=true; } } return has; }
const NAMES=[['gnb','GNB'],['foot','푸터'],['lnb','LNB'],['abar','상단 바'],['btn','버튼'],['srch','검색'],['in','입력'],['qty','수량'],['img','이미지'],['card','상품 카드'],['tb','표'],['tr','행'],['td','칸'],['box','상자'],['dlg','팝업'],['toast','안내'],['state','상태'],['sj','주제 번호'],['pop','팝업 묶음'],['chip','칩'],['tag','표시'],['chk','체크'],['rdo','라디오'],['tabs','탭'],['pg','쪽 번호'],['fld','입력 묶음'],['menu','메뉴']];
function nameOf(el){ if(el.tagName==='B'&&el.parentElement&&el.parentElement.classList.contains('sj')) return '번호 '+el.textContent.trim();
  if(el.classList.contains('sj')) return '주제 '+[...el.children].map(c=>c.textContent.trim()).join(' ');
  for(const [c,n] of NAMES) if(el.classList.contains(c)){ const t=(c==='btn'||c==='chip'||c==='tag')?' '+el.textContent.trim().replace(/\s+/g,' ').slice(0,20):''; return n+t; } return '영역'; }
function textRuns(root,nodes){
  let tx=''; const runs=[];
  const deco=e=>{ let u=0; for(let p=e;p&&p.classList&&!p.classList.contains('wf');p=p.parentElement){ const d=getComputedStyle(p).textDecorationLine; if(d.includes('underline')) u=1; if(d.includes('line-through')) u=2; if(u) break; } return u; };
  const push=(s,e)=>{ s=s.replace(/[\t\n\r ]+/g,' '); if(tx===''||/[\n ]$/.test(tx)) s=s.replace(/^ /,''); if(!s) return; const cs=getComputedStyle(e), a=tx.length; tx+=s; runs.push([a,tx.length,{fw:+cs.fontWeight>=600?700:+cs.fontWeight>=500?500:400,z:parseFloat(cs.fontSize),k:hex(cs.color)||'#000000',u:deco(e)}]); };
  const walk=n=>{ if(n.nodeType===3) push(n.textContent,n.parentElement); else if(n.nodeType===1){ if(n.tagName==='BR') tx=tx.replace(/ $/,'')+'\n'; else for(const c of n.childNodes) walk(c); } };
  for(const n of nodes) walk(n);
  const trimmed=tx.replace(/\s+$/,''); const L=trimmed.length;
  return {tx:trimmed,runs:runs.map(r=>[r[0],Math.min(r[1],L),r[2]]).filter(r=>r[1]>r[0])};
}
function textNode(el,nodes,P){
  const {tx,runs}=textRuns(el,nodes); if(!tx) return null;
  const rg=document.createRange(); rg.setStartBefore(nodes[0]); rg.setEndAfter(nodes[nodes.length-1]);
  const rects=[...rg.getClientRects()].filter(r=>r.width>0.4&&r.height>0.4); if(!rects.length) return null;
  const cs=getComputedStyle(el), lh=parseFloat(cs.lineHeight)||parseFloat(cs.fontSize)*1.45;
  const tops=[]; for(const r of rects){ const c=r.top+r.height/2; if(!tops.some(t=>Math.abs(t-c)<lh*0.5)) tops.push(c); } tops.sort((a,b)=>a-b);
  const x0=Math.min(...rects.map(r=>r.left)), x1=Math.max(...rects.map(r=>r.right));
  const hard=tx.split('\n').length, wrapped=tops.length>hard, ta={center:'C',right:'R',end:'R'}[cs.textAlign]||'L';
  const base=runs[0][2];
  const n={t:'T',n:tx.split('\n')[0].slice(0,24),x:R(x0-P.left),y:R(tops[0]-lh/2-P.top),w:R(x1-x0),h:R(tops.length*lh),tx,z:base.z,fw:base.fw,k:base.k,lh:R(lh),ta,ar:wrapped?'H':'W'};
  if(cs.fontFamily.split(',')[0].replace(/["']/g,'').trim()==='Poppins') n.ff='Poppins';
  if(wrapped){ const r=el.getBoundingClientRect(), p=pads(cs), b=bw(cs); n.x=R(r.left+p[3]+b[3]-P.left); n.w=R(r.width-p[1]-p[3]-b[1]-b[3]); }
  const ex=runs.filter(r=>JSON.stringify(r[2])!==JSON.stringify({...base})||r[2].u).map(r=>{ const o={}; if(r[2].fw!==base.fw) o.fw=r[2].fw; if(r[2].z!==base.z) o.z=r[2].z; if(r[2].k!==base.k) o.k=r[2].k; if(r[2].u) o.u=r[2].u; return [r[0],r[1],o]; }).filter(r=>Object.keys(r[2]).length);
  if(ex.length) n.runs=ex;
  return n;
}
function svgNode(el,P){
  const r=el.getBoundingClientRect(), cs=getComputedStyle(el), color=hex(cs.color)||'#060606'; const use=el.querySelector('use'); let inner=el.innerHTML, vb=el.getAttribute('viewBox')||'0 0 24 24', name='아이콘';
  if(use){ const s=document.querySelector(use.getAttribute('href')); if(!s) return null; inner=s.innerHTML; vb=s.getAttribute('viewBox')||vb; name='icon/'+use.getAttribute('href').slice(3); }
  return {t:'S',n:name,x:R(r.left-P.left),y:R(r.top-P.top),w:R(r.width),h:R(r.height),svg:'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="'+vb+'" fill="none">'+inner.replace(/currentColor/g,color).replace(/\s*xmlns="[^"]*"/g,'')+'</svg>'};
}
function inferAL(n,kids,cs){
  if(!kids.length) return; const T=1.3; const eq=a=>!a.length||Math.max(...a)-Math.min(...a)<=T;
  const asc=(a,f)=>a.every((v,i)=>!i||f(v)>=f(a[i-1])-0.01);
  const W=n.w,H=n.h;
  const tryDir=d=>{
    const p=d==='V'?'y':'x',s=d==='V'?'h':'w',q=d==='V'?'x':'y',z=d==='V'?'w':'h',A=d==='V'?H:W,B=d==='V'?W:H;
    if(!asc(kids,k=>k[p])) return null; const gaps=[]; for(let i=1;i<kids.length;i++){ const g=kids[i][p]-(kids[i-1][p]+kids[i-1][s]); if(g<-T) return null; gaps.push(g); }
    const between=kids.length>1&&cs.justifyContent==='space-between'&&cs.display.includes('flex');
    if(!between&&!eq(gaps)) return null;
    const first=kids[0][p], last=A-(kids[kids.length-1][p]+kids[kids.length-1][s]); if(first<-T||last<-T) return null;
    let c,pa=0,pb=0; const near=kids.map(k=>k[q]), far=kids.map(k=>B-(k[q]+k[z])), mid=kids.map(k=>k[q]+k[z]/2);
    if(mid.every(m=>Math.abs(m-B/2)<=T)&&!(eq(near)&&near[0]<=T&&kids.length>1&&d==='V')) c='CENTER'; else if(eq(near)&&near[0]>=-T){ c='MIN'; pa=Math.max(0,near[0]); } else if(eq(far)&&far[0]>=-T){ c='MAX'; pb=Math.max(0,far[0]); } else if(eq(mid)){ const m=mid[0]; c='CENTER'; if(m<B/2) pb=B-2*m; else pa=2*m-B; } else return null;
    let a='MIN',P0=Math.max(0,first),P1=Math.max(0,last);
    if(between) a='SPACE_BETWEEN'; else if(kids.length===1&&Math.abs(first-last)<=T){ a='CENTER'; P0=P1=0; } else if(cs.justifyContent==='flex-end'&&cs.display.includes('flex')&&d==='H') a='MAX'; else if(cs.justifyContent==='center'&&cs.display.includes('flex')&&Math.abs(first-last)<=T){ a='CENTER'; P0=P1=0; }
    const g=between||!gaps.length?0:R(gaps.reduce((x,y)=>x+y,0)/gaps.length);
    const pad=d==='V'?[P0,pb,P1,pa]:[pa,P1,pb,P0];
    return {d,g,p:pad.map(R),a,c};
  };
  const dirs=kids.length===1?['H']:(cs.display.includes('flex')&&cs.flexDirection==='row'?['H','V']:['V','H']);
  for(const d of dirs){ const al=tryDir(d); if(al){ n.al=al; if(d==='V'&&al.c==='MIN') for(const k of kids) if(k.t==='F'&&Math.abs(k.w-(W-al.p[3]-al.p[1]))<=T&&k.w>0) k.fl=1; return; } }
}
function layer(el,P){
  const cs=getComputedStyle(el); if(cs.display==='none'||cs.visibility==='hidden') return [];
  if(el.tagName.toLowerCase()==='svg'){ const s=svgNode(el,P); return s?[s]:[]; }
  const r=el.getBoundingClientRect(); if(r.width<0.5&&r.height<0.5) return [];
  if(el.classList.contains('main')||el.classList.contains('side')) return [...el.children].flatMap(c=>layer(c,P));
  const own=inlineOnly(el), box=boxed(cs);
  if(own&&!box){ const t=textNode(el,[...el.childNodes],P); if(t&&cs.position==='absolute') t.ab=1; return t?[t]:[]; }
  const n={t:'F',n:nameOf(el),x:R(r.left-P.left),y:R(r.top-P.top),w:R(r.width),h:R(r.height)};
  if(el.classList.contains('pc')&&el.classList.contains('cv')) n.n='PC Canvas 1920'; if(el.classList.contains('mo')&&el.classList.contains('cv')) n.n='MO Canvas 360';
  if(el.classList.contains('pop')){ const b=el.querySelector('.sj b'), s=el.querySelector('.sj span'); n.n=((b?b.textContent.trim()+' ':'')+(s?s.textContent.trim():'')).trim()||'조각'; }
  const bg=hex(cs.backgroundColor); if(bg) n.f=bg;
  const b=bw(cs); if(b.some(v=>v>0)){ const i=b.findIndex(v=>v>0), st=cs['border'+SIDES[i]+'Style']; n.s=[hex(cs['border'+SIDES[i]+'Color'])||'#000000',Math.max(...b),'I',st==='dashed'?[6,4]:null]; if(!b.every(v=>v===b[0])) n.sb=b; }
  const rad=['borderTopLeftRadius','borderTopRightRadius','borderBottomRightRadius','borderBottomLeftRadius'].map(k=>{ const v=cs[k]; const x=parseFloat(v)||0; return v.includes('%')?Math.min(r.width,r.height)*x/100:Math.min(x,Math.min(r.width,r.height)/2); });
  if(rad.some(v=>v>0)) n.r=rad.every(v=>v===rad[0])?R(rad[0]):rad.map(R);
  if(cs.position==='absolute') n.ab=1;
  const kids=[];
  if(el.classList.contains('img')){ const w=r.width,h=r.height; n.clip=1; kids.push({t:'V',n:'선',x:0,y:0,w:R(w),h:R(h),s:['#060606',1,'C',null],net:{v:[[0,0,0,null],[R(w),R(h),0,null]],g:[[0,1]]}},{t:'V',n:'선',x:0,y:0,w:R(w),h:R(h),s:['#060606',1,'C',null],net:{v:[[R(w),0,0,null],[0,R(h),0,null]],g:[[0,1]]}}); n.c=kids; return [n]; }
  if(own){ const t=textNode(el,[...el.childNodes],r); if(t) kids.push(t); }
  else { let buf=[]; const flush=()=>{ if(buf.some(x=>x.textContent.trim())){ const t=textNode(el,buf,r); if(t) kids.push(t); } buf=[]; };
    for(const c of el.childNodes){ if(c.nodeType===3){ buf.push(c); continue; } if(c.nodeType!==1) continue; if(c.tagName==='BR'){ buf.push(c); continue; } const ccs=getComputedStyle(c); if(INLINE.has(c.tagName)&&ccs.display==='inline'&&!boxed(ccs)&&!c.classList.contains('mk')&&inlineOnly(c)&&buf.some(x=>x.textContent.trim())){ buf.push(c); continue; } flush(); kids.push(...layer(c,r)); }
    flush(); }
  const flow=kids.filter(k=>!k.ab);
  inferAL(n,flow,cs);
  if(kids.length) n.c=kids;
  return [n];
}
function sheet(wf){
  const P=wf.getBoundingClientRect(); const base=[...wf.children].flatMap(c=>layer(c,P));
  const areas=[],nums=[],links=[];
  for(const m of wf.querySelectorAll('.mk')){ const r=m.getBoundingClientRect(), x=r.left-P.left,y=r.top-P.top,no=m.getAttribute('data-no'),kind=m.getAttribute('data-area')||'';
    if(kind!=='none') areas.push({t:'F',n:'영역 '+(no||''),x:R(x-9),y:R(y-9),w:R(r.width+18),h:R(r.height+18),f:kind==='fill'?'#c546001a':undefined,s:['#9747FF',3,'I',kind==='dash'?[8,8]:null],r:6});
    if(no){ const b=window.frdBadge(m,P,1); nums.push({no,x:R(b.x),y:R(b.y),w:R(b.w),d:no.includes('-')?2:1}); } }
  [...wf.querySelectorAll('[data-go]')].forEach((a,i)=>{ const b=wf.querySelector(a.getAttribute('data-go')); if(b) links.push(window.frdLink(a,b,P,i).pts.map(p=>p.map(R))); });
  const o=window.frdOuts(wf,P,1), ds=wf.nextElementSibling;
  return {w:R(P.width),h:R(Math.max(P.height,ds?ds.getBoundingClientRect().height:0)),base,areas,nums,links,outs:o.outs,cvs:o.cvs,sideLane:o.sideLane};
}
function done(o){ const p=document.createElement('pre'); p.id='figma-out'; p.textContent=JSON.stringify(o); document.body.appendChild(p); }
(async()=>{ try{ await Promise.all([400,500,700].map(w=>document.fonts.load(w+' 18px "Noto Sans KR"','가나다 ABC 123')).concat([document.fonts.load('700 30px Poppins','0123456789-')])); await document.fonts.ready; done({sheets:[...document.querySelectorAll('.wf')].map(sheet),font:[...document.fonts].some(f=>f.family.replace(/["']/g,'')==='Noto Sans KR'&&f.status==='loaded')}); }catch(e){ done({error:String(e&&e.stack||e)}); } })();
"""


def measure(screens, extra_css=""):
    css, icons, js = assets()
    css += extra_css                                         # 관리자 템플릿을 쓴 입력이면 그 스타일까지 실어서 잰다
    link = re.search(r"/\*link\*/(.*?)/\*link-end\*/", js, re.S).group(1) + "\n" + (TPL / "route.js").read_text(encoding="utf-8")
    # 와이어 옆에 설명도 함께 놓고 잰다 — 설명이 와이어보다 길면 시트가 그만큼 늘어난다(줄 간격은 Figma 글상자 값에 맞춘다)
    body = "".join('<div style="display:grid;grid-template-columns:%dpx %dpx;align-items:start;width:%dpx"><section class="wf">%s</section>%s</div>'
                   % (W_WF, W_DS, W_WF + W_DS, s["wire"], desc_html(s)) for s in screens)
    page = ('<!doctype html><html lang="ko"><head><meta charset="utf-8">%s<style>%s</style><style>'
            ":root{--font:'Noto Sans KR',sans-serif;--font-head:'Noto Sans KR',sans-serif;--font-no:Poppins,sans-serif}body{font-family:'Noto Sans KR',sans-serif}"
            ".ln.ul{margin-bottom:10px}.ln.ul+.ln:not(.ul){margin-top:0}.ds-com p{line-height:26px}"
            "</style></head><body>%s%s<script>%s</script><script>%s</script></body></html>") % (FONT_LINK, css, icons, body, link, EXTRACT_JS)
    return run_in_chrome(page, width=3000, height=2400, budget=25000)["sheets"]


# ------------------------------------------------------------------ 시트 틀

def T(tx, w, **kw):
    n = {"t": "T", "n": (tx.split("\n")[0] or "글자")[:30], "x": 0, "y": 0, "w": w, "h": 31, "tx": tx, "z": 24, "fw": 400,
         "k": "#000000", "ta": "L", "ar": "H", "fl": 1}
    n.update(kw)
    return n


def F(name, w, h, kids, **kw):
    n = {"t": "F", "n": name, "x": 0, "y": 0, "w": w, "h": h, "c": kids}
    n.update(kw)
    return n


def AL(d, g=0, p=(0, 0, 0, 0), a="MIN", c="MIN", hw=0, hh=0):
    return {"d": d, "g": g, "p": list(p), "a": a, "c": c, "hw": hw, "hh": hh}


def page_index(data, s):
    widths = (225, 2400, 200, 200, 300, 130, 224)
    rows = []
    for ri, (name, cells) in enumerate(zip(("+ Top Row", "+ Bottom Row"), header_cells(data, s))):
        kids = []
        for w, (tx, lab) in zip(widths, cells):
            content = F("Content", w, 51, [T(tx or "-", w - 24, fw=700 if lab else 400, lh=31, ls=-3, n=tx or "-")],
                        al=AL("H", 0, (10, 12, 10, 12), hh=1), fl=1)
            kids.append(F("Cell", w, 80, [content], al=AL("V", 0, (0, 0, 0, 0), "CENTER"), fv=1,
                          f=LAB if lab else None, s=[LINE if lab else LINE2, 1, "C", None], sb=[0, 0.45, 1.5 if ri == 0 else 0, 0.45]))
        rows.append(F(name, W_IN, 80, kids, al=AL("H"), fl=1))
    return F("Page Index", W_IN, 160, rows, al=AL("V", hh=1), f="#FFFFFF", s=[LINE, 1.5, "O", None])


def rich(lines, w, first_bold=None, **kw):
    """여러 줄을 글상자 하나로 — 굵기 · 색 · 점 목록을 구간으로 표시한다."""
    tx, runs, ul = "", [], []
    rows = ([{"k": "b", "t": first_bold}] if first_bold else []) + [parse_line(x) for x in lines]
    for i, ln in enumerate(rows):
        start = len(tx)
        for part, bold in spans(ln["t"]):
            a = len(tx)
            tx += part
            if bold or ln["k"] == "b":
                runs.append([a, len(tx), {"fw": 700}])
        if ln["k"] in ("ref", "warn") and len(tx) > start:
            runs.append([start, len(tx), {"k": REF if ln["k"] == "ref" else WARN}])
        if i < len(rows) - 1:
            tx += "\n"
        if ln["k"] in ("ul", "ref") and len(tx) > start:
            ul.append([start, len(tx)])
    n = T(tx, w, ls=-3, ps=10, n="text", **kw)
    if runs:
        n["runs"] = runs
    if ul:
        n["ul"] = ul
    return n


def title_bar(tx):
    return F("고정타이틀", W_DS, 49, [T(tx, 1030, fw=700, ar="W", fl=0)], al=AL("V", 0, (12, 0, 12, 10), "CENTER", hh=1), f=LAB2,
             s=[LINE, 1, "C", None], sb=[1, 0, 1, 0], fl=1)


def common_block(lines, title=None):
    body = rich(lines, 1034, first_bold=title)
    body["lh"] = 26
    return F("공통정책 및 정의", W_DS, 100, [F("Desc. Frame", W_DS, 100, [body], al=AL("V", 10, (16, 10, 16, 10), "CENTER", hh=1), f="#FFFFFF", fl=1)],
             al=AL("H", hh=1), s=[LINE, 1, "O", None], fl=1)


def item_block(it, wide=54):
    """항목정의 한 행 — wide = 번호 칸 너비(가이드 값 54, 번호가 길면 넓힌다)"""
    no = F("No. Frame", wide, 60, [T(str(it.get("no", "")), wide, fw=700, k="#060606", ta="C", lh=29)], al=AL("V", 15, (10, 0, 10, 0), "MIN", "CENTER"),
           f=LAB2, s=[LINE, 1, "I", None], sb=[0, 0.45, 0, 0], fv=1)
    body = rich(it.get("lines", []), W_DS - wide - 20, first_bold=it.get("title", ""), lh=29)
    return F("항목정의 %s" % it.get("no", ""), W_DS, 60, [no, F("Desc. Frame", W_DS - wide, 60, [body], al=AL("V", 10, (10, 10, 10, 10), "CENTER", hh=1), f="#FFFFFF")],
             al=AL("H", hh=1), s=[LINE, 1, "O", None], fl=1)


def desc_section(s, height):
    wide, sub_no = no_width(s["items"]), sub_numbers(s)
    detail = [F("+ Title", W_DS, 207, [
        F("+ REQ / Common", W_DS, 63, [T("REQ. ID", 1034, fw=700, ar="W", fl=0, x=10, y=16, lh=31)], f=LAB, s=[LINE, 1, "C", None], sb=[0, 0, 1, 0], fl=1),
        F("+ Detail Text", W_DS, 144, [T("\n".join(info_lines(s) or ["-"]), 1032, lh=31, n="text")],
          al=AL("V", 10, (10, 12, 10, 10), "CENTER", hh=1), f="#FFFFFF", fl=1)], al=AL("V", hh=1), fl=1)]
    for sub, items in item_groups(s):
        if sub is None:
            detail.append(title_bar("Description"))
            if s["policy"]:
                detail.append(F("디스크립션", W_DS, 100, [common_block(s["policy"], "공통정책 및 정의")], al=AL("V", -1, hh=1), fl=1))
            if build_frd.seo_lines(s):                       # SEO · GEO 적용 대상 프로젝트 — 화면별 검색 · AI 노출 정의
                detail.append(F("디스크립션", W_DS, 100, [common_block(build_frd.seo_lines(s), "검색 · AI 노출")], al=AL("V", -1, hh=1), fl=1))
        elif items:
            detail.append(title_bar("%s%s — %s %s" % (sub_no[sub["id"]] + " · " if sub_no.get(sub["id"]) else "", str(sub.get("type", "Popup")).upper(),
                                                       sub["id"], sub["title"])))
            lines = info_lines(sub, with_req=False) + list(sub.get("policy", []))
            if lines:
                detail.append(F("디스크립션", W_DS, 100, [common_block(lines)], al=AL("V", -1, hh=1), fl=1))
        else:
            continue
        detail += [item_block(it, wide) for it in items]
    inner = F("(3840) FRD > Desc.Section", W_DS, 900, [F("+ Detail Description", W_DS, 900, detail, al=AL("V", -1, hh=1), fl=1)], al=AL("V", hh=1), fl=1)
    return F("Desc.Section", W_DS, height + 1, [inner], al=AL("V", 10, (1, 0, 1, 0), hh=1), mh=height + 1, s=[LINE, 1.5, "O", None], sb=[0, 1.5, 0, 1.5])


def badge(n):
    if n.get("d") == 2:                                     # 하위 번호(4-1 …) — 회색 알약에 빨강 글자, 너비는 글자 수에 맞춤
        w = max(50, n.get("w") or 50)
        return {"t": "F", "n": "depth 2 - no. " + n["no"], "x": n["x"], "y": n["y"], "w": w, "h": 50, "f": "#A1A1A1", "r": 25, "c": [
            {"t": "T", "n": "text", "x": 0, "y": 0, "w": w, "h": 50, "tx": n["no"], "z": 28, "fw": 700, "ff": "Poppins", "k": "#C72124", "ta": "C", "lh": 50, "ar": "W"}]}
    fb = {"t": "F", "n": "depth 1 - no.", "x": n["x"], "y": n["y"], "w": 70, "h": 50, "f": MARK, "r": 25, "c": [
        {"t": "T", "n": "text", "x": 0, "y": 0, "w": 70, "h": 50, "tx": n["no"], "z": 32, "fw": 700, "ff": "Poppins", "k": "#FFFFFF", "ta": "C", "lh": 50, "ar": "W"}]}
    return {"t": "C", "n": "depth 1 - no. " + n["no"], "key": KEY_NO1, "x": n["x"], "y": n["y"], "w": 70, "h": 50, "tx": n["no"], "fb": fb}


def link(pts):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    x0, y0, last = min(xs), min(ys), len(pts) - 1
    v = [[round(x - x0, 2), round(y - y0, 2), 20 if 0 < i < last else 0, "O" if i == 0 else "L" if i == last else None] for i, (x, y) in enumerate(pts)]
    return {"t": "V", "n": "연결선", "x": x0, "y": y0, "w": max(xs) - x0, "h": max(ys) - y0, "s": [MARK, 3, "C", None],
            "net": {"v": v, "g": [[i, i + 1] for i in range(last)]}}


def clean(n):
    """None 값 칸을 지워 전송 파일을 줄인다."""
    out = {k: v for k, v in n.items() if v is not None}
    if "c" in out and isinstance(out["c"], list):
        out["c"] = [clean(c) for c in out["c"]]
    return out


def sheet_tree(data, s, m, x, y):
    height = max(1852, int(round(m["h"])))
    wire = F("++Wireframe ", W_WF, height, m["base"] + m["areas"] + [link(p) for p in m["links"]] + [badge(n) for n in m["nums"]], x=1, y=161, ab=1)
    inner = F("+화면설계", W_IN, 160 + height + 1, [page_index(data, s), wire, desc_section(s, height)],
              al=AL("V", 0, (0, 0, 0, 0), "MIN", "MAX", hh=1), s=[LINE, 1.5, "O", None], sb=[0, 0, 1.5, 1.5])
    return clean(F("%s %s" % (s["id"], s["title"]), 3840, 320 + height + 1, [inner], x=x, y=y, al=AL("V", 10, (80, 80, 80, 80), hh=1), f="#FFFFFF",
                   s=["#3D3D3D", 1, "I", None]))


FLOW_JS = r"""
const cv=document.createElement('canvas').getContext('2d');
function done(o){ const p=document.createElement('pre'); p.id='figma-out'; p.textContent=JSON.stringify(o); document.body.appendChild(p); }
(async()=>{ try{ await document.fonts.load('700 34px "Noto Sans KR"','가나다 ABC 123'); cv.font='700 34px "Noto Sans KR"';
  const F=window.frdFlow(DATA.groups,DATA.sheets,DATA.owner,DATA.opt); F.edges.forEach(e=>{ e.lw=Math.ceil(cv.measureText(e.label).width); }); F.font=[...document.fonts].some(f=>f.family.replace(/["']/g,'')==='Noto Sans KR'&&f.status==='loaded'); done(F); }catch(e){ done({error:String(e&&e.stack||e)}); } })();
"""
WF_X, WF_Y = 81, 241                    # 시트 안에서 와이어(++Wireframe)가 시작하는 자리


def flow_layout(groups, sheets, owner, cols):
    """시트 자리 · 묶음 바탕 · 시트 사이 연결선 — templates/frd/route.js 의 frdFlow 를 그대로 돌린다."""
    data = {"groups": [{"id": x["id"], "title": x["title"], "desc": x["desc"], "screens": [s["id"] for s in x["screens"]]} for x in groups],
            "sheets": sheets, "owner": owner, "opt": {"cols": cols}}
    page = ('<!doctype html><html lang="ko"><head><meta charset="utf-8">%s</head><body><p style="font:700 34px \'Noto Sans KR\',sans-serif">가나다</p>'
            "<script>%s</script><script>const DATA=%s;</script><script>%s</script></body></html>") % (
        FONT_LINK, (TPL / "route.js").read_text(encoding="utf-8"), json.dumps(data, ensure_ascii=False).replace("</", "<\\/"), FLOW_JS)
    return run_in_chrome(page, budget=12000)


def grid_layout(screens, sheets, cols, gap=240, left=200, top=420):
    """플로우 없이 — 입력 순서대로 한 줄에 cols 장씩 늘어놓는다."""
    pos, y = {}, top
    for i in range(0, len(screens), cols):
        row = screens[i:i + cols]
        for ci, s in enumerate(row):
            pos[s["id"]] = {"x": left + ci * (3840 + gap), "y": y}
        y += max(sheets[s["id"]]["h"] for s in row) + gap
    n = min(cols, len(screens))
    return {"pos": pos, "bands": [], "edges": [], "lost": [], "width": left + n * 3840 + (n - 1) * gap + 200, "height": y - gap + 200}


def poly(pts, name, weight, radius, start=None, end=None):
    xs, ys = [q[0] for q in pts], [q[1] for q in pts]
    x0, y0, last = min(xs), min(ys), len(pts) - 1
    v = [[round(x - x0, 2), round(y - y0, 2), radius if 0 < i < last else 0, start if i == 0 else end if i == last else None] for i, (x, y) in enumerate(pts)]
    return {"t": "V", "n": name, "x": round(x0, 2), "y": round(y0, 2), "w": round(max(xs) - x0, 2), "h": round(max(ys) - y0, 2),
            "s": [FLOW, weight, "C", None], "net": {"v": v, "g": [[i, i + 1] for i in range(last)]}}


def shifted(m):
    """와이어 기준으로 잰 연결 · 캔버스 자리를 시트 기준으로 옮긴다."""
    outs = []
    for o in m["outs"]:
        q = dict(o, x=round(o["x"] + WF_X, 2), y=round(o["y"] + WF_Y, 2))
        q["aL"] = [round(o["aL"][0] + WF_X, 2), round(o["aL"][1] + WF_Y, 2)]
        q["aR"] = [round(o["aR"][0] + WF_X, 2), round(o["aR"][1] + WF_Y, 2)]
        outs.append(q)
    return outs, [dict(c, l=c["l"] + WF_X, r=c["r"] + WF_X) for c in m["cvs"]], m["sideLane"] + WF_X


def main():
    ap = argparse.ArgumentParser(description="화면설계서(FRD) 입력을 Figma 레이어로 바꾼다")
    ap.add_argument("--input", required=True, help="screens.json (form: frd)")
    ap.add_argument("-o", "--out", required=True, help="결과 폴더")
    ap.add_argument("--section", required=True, help="Figma 섹션 이름(화면설계서 폴더 이름)")
    ap.add_argument("--only", action="append", help="이 화면ID 만")
    ap.add_argument("--screen-flow", dest="flow", action="store_true",
                    help="화면 플로우 적용(선택 사항 · 사용자가 확인했을 때만) — 흐름 묶음별 배치 + 시트 사이 연결선(frd_99_flow.svg)")
    ap.add_argument("--cols", type=int, help="한 줄에 놓을 시트 수(기본 4 · --screen-flow 면 5 — 흐름 묶음이 더 길면 줄을 나눈다)")
    args = ap.parse_args()
    args.section = envtools.nfc(args.section)                           # 폴더 이름에서 옮겨 온 섹션 이름 — 완성형으로

    data = load_screens(args.input)
    screens = [s for s in data["screens"] if not args.only or s["id"] in args.only]
    if not screens:
        sys.exit("[ERROR] 해당 화면이 없습니다: %s" % ", ".join(args.only))
    groups = flow_groups(data, screens) if args.flow else []
    if args.flow:
        screens = [s for x in groups for s in x["screens"]]              # 흐름 순서로
    by = dict(zip([s["id"] for s in screens], measure(screens, build_frd.admin_css([build_frd.admin_template(data)]))))
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("frd_*"):
        old.unlink()

    owner, sheets = {}, {}
    for s in screens:
        owner[s["id"]] = s["id"]
        for x in s["subs"]:
            owner[x["id"]] = s["id"]                                     # 팝업으로 가는 연결은 그 팝업이 있는 시트로
        outs, cvs, lane = shifted(by[s["id"]])
        sheets[s["id"]] = {"title": s["title"], "h": 320 + max(1852, int(round(by[s["id"]]["h"]))) + 1, "cvs": cvs, "sideLane": lane, "outs": outs}
    lay = flow_layout(groups, sheets, owner, args.cols or 5) if args.flow else grid_layout(screens, sheets, args.cols or 4)
    pos, edges = lay["pos"], lay["edges"]

    sub = " · ".join(str(v) for v in (data.get("project"), data.get("channel"), "%s (%s)" % (data.get("date", ""), data.get("version", "")),
                                      "화면 %d장" % len(screens), "화면 사이 연결 %d개" % len(edges) if edges else "") if v)
    section = {"t": "SEC", "n": args.section, "x": 0, "y": 0, "w": lay["width"], "h": lay["height"], "f": "#E9E9E9", "c": [
        {"t": "T", "n": "문서 제목", "x": 200, "y": 110, "w": 4000, "h": 130, "tx": args.section, "z": 88, "fw": 700, "k": "#14130F", "lh": 130, "ar": "W"},
        {"t": "T", "n": "문서 정보", "x": 200, "y": 250, "w": 4000, "h": 70, "tx": sub, "z": 44, "fw": 400, "k": "#6B6B66", "lh": 70, "ar": "W"}]}
    report = {"section": args.section, "files": [], "sheets": [], "flow": {}}
    report["files"].append(write_payload(out / "frd_00_section.svg", args.section, [section]))
    all_trees = []
    for no, s in enumerate(screens, 1):
        m = by[s["id"]]
        tree = sheet_tree(data, s, m, pos[s["id"]]["x"], pos[s["id"]]["y"])
        all_trees.append(tree)
        info = write_payload(out / ("frd_%02d_%s.svg" % (no, s["id"])), s["id"], [tree], into=True)
        report["files"].append(info)
        layers = count_layers([tree])
        report["sheets"].append({"id": s["id"], "name": tree["n"], "x": pos[s["id"]]["x"], "y": pos[s["id"]]["y"], "items": len(s["items"]),
                                 "badges": len(m["nums"]), "sub_badges": sum(1 for n in m["nums"] if n.get("d") == 2), "areas": len(m["areas"]),
                                 "links": len(m["links"]), "height": tree["h"], "layers": layers})
        print("%s — 항목 %d · 번호 %d(하위 %d) · 영역 %d · 시트 안 연결 %d · 레이어 %d · %s바이트" % (
            tree["n"], len(s["items"]), len(m["nums"]), sum(1 for n in m["nums"] if n.get("d") == 2), len(m["areas"]), len(m["links"]),
            sum(layers.values()), format(info["bytes"], ",")))

    flow = []
    for b in lay["bands"]:
        flow.append({"t": "F", "n": "흐름 %s %s" % (b["id"], b["title"]), "x": b["x"], "y": b["y"], "w": b["w"], "h": b["h"], "f": "#F5F2FC", "r": 48, "bk": 1})
        if b["first"]:
            flow.append({"t": "T", "n": "흐름 제목 %s" % b["id"], "x": b["x"] + 80, "y": b["y"] + 40, "w": 2400, "h": 90, "tx": "%s  %s" % (b["id"], b["title"]),
                         "z": 64, "fw": 700, "k": "#3A3D87", "lh": 90, "ar": "W"})
            if b["desc"]:
                flow.append({"t": "T", "n": "흐름 설명 %s" % b["id"], "x": b["x"] + 80, "y": b["y"] + 126, "w": 2400, "h": 52, "tx": b["desc"], "z": 36, "fw": 400,
                             "k": "#6C6D8F", "lh": 52, "ar": "W"})
    for e in edges:
        name = "플로우 %s → %s" % (sheets[e["from"]]["title"], sheets[e["to"]]["title"])
        for pts in e["thin"]:
            flow.append(poly(pts, name + " (시트 안)", FLOW_IN, 16, start="O"))
        for i, pts in enumerate(e["thick"]):
            flow.append(poly(pts, name if i == 0 else name + " (갈래)", FLOW_W, 36, end="L" if i == 0 else None))
        cw, ch = e["lw"] + 64, 64
        x = e["tag"]["x"] if e["tag"]["dir"] > 0 else e["tag"]["x"] - cw
        flow.append({"t": "F", "n": "이름표 " + e["label"], "x": round(x, 2), "y": round(e["tag"]["y"] - ch / 2, 2), "w": cw, "h": ch, "f": FLOW, "r": 32,
                     "al": {"d": "H", "g": 0, "p": [8, 32, 8, 32], "a": "CENTER", "c": "CENTER", "hw": 1, "hh": 1},
                     "c": [{"t": "T", "n": "Text", "x": 32, "y": 8, "w": e["lw"], "h": 48, "tx": e["label"], "z": 34, "fw": 700, "k": "#FFFFFF", "ta": "C", "lh": 48, "ar": "W"}]})
    flow = [clean(n) for n in flow]
    if args.flow:
        info = write_payload(out / "frd_99_flow.svg", "flow", flow, into=True)
        report["files"].append(info)
        report["flow"] = {"groups": len(groups), "edges": len(edges), "layers": count_layers(flow),
                          "list": [{"from": e["from"], "to": e["to"], "label": e["label"], "starts": len(e["starts"]), "pass": e["pass"]} for e in edges]}
        print("흐름 묶음 %d개 · 시트 사이 연결 %d개(누르는 곳 %d) · 레이어 %d" % (len(groups), len(edges), sum(len(e["starts"]) for e in edges), sum(count_layers(flow).values())))
        for l in lay["lost"]:
            print("  [주의] %s 「%s」 — 도착 %s 이 이 입력에 없어 선을 그리지 않았습니다" % (l["from"], l["label"], l["to"]))
    else:
        print("화면 플로우 미적용 — 시트만 배치(시트 사이 연결선은 --screen-flow 를 줄 때만)")
    envtools.write_text(out / "frd_report.json", json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    envtools.write_text(out / "frd_preview_01.svg", preview_svg([dict(all_trees[0], x=0, y=0)], pad=0))
    back = [n for n in flow if n.get("bk")]
    front = [n for n in flow if not n.get("bk")]
    boxes = []                                                           # 미리보기에는 시트 틀과 와이어만(머리 표 · 설명은 Figma 자동 레이아웃이 놓는다)
    for tr in all_trees:
        wire = next(c for c in tr["c"][0]["c"] if c["n"].startswith("++Wireframe"))
        boxes.append({"t": "F", "n": tr["n"], "x": tr["x"], "y": tr["y"], "w": tr["w"], "h": tr["h"], "f": "#FFFFFF", "s": ["#3D3D3D", 2, "I", None], "c": [
            dict(wire, x=WF_X, y=WF_Y), {"t": "F", "n": "Desc.Section", "x": WF_X + W_WF, "y": WF_Y, "w": W_DS, "h": tr["h"] - WF_Y - 80, "f": "#F6F6F6", "s": [LINE, 1.5, "I", None]},
            {"t": "T", "n": "name", "x": 100, "y": 96, "w": 3000, "h": 120, "tx": tr["n"], "z": 72, "fw": 700, "k": "#14130F", "lh": 120, "ar": "W"}]})
    envtools.write_text(out / "frd_preview_flow.svg", preview_svg([dict(section)] + back + boxes + front, pad=0))
    print("전송 파일 %d개 → %s (미리보기 frd_preview_flow.svg)" % (len(report["files"]), out))


if __name__ == "__main__":
    main()
