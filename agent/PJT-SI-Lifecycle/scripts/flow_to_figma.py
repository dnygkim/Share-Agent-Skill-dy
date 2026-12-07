#!/usr/bin/env python3
"""플로우차트 문서(md)의 Mermaid → Figma **디자인 파일**용 레이어 — C Service Flow 「Figma 생성」.

    python scripts/flow_to_figma.py "output/{slug}/C. Service Flow/{플로우차트}.md" -o "output/{slug}/_workspace/figma"

FigJam 파일에 만들 때는 이 스크립트가 필요 없다 — Figma MCP의 generate_diagram 이 Mermaid를 바로 받는다.
디자인 파일(figma.com/design/…)에는 FigJam 전용 연결선 · 도형을 넣을 수 없어서, Mermaid를 읽어 자리를 잡고
편집 가능한 프레임 · 글자 · 벡터 선으로 바꿔 보낸다.

만드는 파일(-o 폴더)
    flow_payload.svg   Figma에 올리는 전송 파일(upload_assets). 올린 뒤 scripts/figma_build.js 로 조립한다
    flow_preview.svg   올리기 전에 눈으로 보는 미리보기
    flow_report.json   플로우별 도형 · 연결선 수 — Figma 조립 결과와 대조한다

모양 — 플로우차트 템플릿(기준 스타일)
    시작 남색 · 종료 초록 · 처리 크림+주황 선 · 분기 연자주 · 입력 연파랑 평행사변형 · 데이터 저장소 노랑 원통 ·
    알림 발송 민트 점선 · 검토 라벤더 점선 · 오류 연빨강. 도형 350 × 100(분기 350 × 182), 글자 24, 선 2,
    이음선 회색 · Yes 초록 · No 빨강 · 그 밖의 이름 주황(이름표는 선 가운데). 색은 문서의 Mermaid 색이 아니라
    도형의 종류와 구실로 정한다 — 옛 색으로 쓴 문서도 같은 모양으로 나온다.

자리 잡기
    - Mermaid 문법은 Mermaid 라이브러리가 읽는다(CDN · 인터넷 필요 · 헤드리스 Chrome).
    - 중심 흐름(정상 경로)은 가운데 세로줄, 예외 · 실패 갈래는 그 분기와 같은 줄 오른쪽, 점선(선택) 흐름은 왼쪽.
      되돌아가는 선은 오른쪽에서 위로 올라간다. 선은 직각으로 꺾고 다른 도형을 가로지르지 않게 한다.
    - 갈래 안에 다시 갈래가 있거나 여러 분기가 한 도형을 함께 쓰는 복잡한 플로우는 ELK가 자리를 잡는다.
    - 여러 갈래가 함께 쓰는 종료 도형은 갈래마다 하나씩 복제한다(긴 교차선 방지). 문서의 Mermaid는 그대로 둔다.
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import envtools  # noqa: E402
from figma_kit import FONT, FONT_LINK, preview_svg, run_in_chrome, write_payload  # noqa: E402

MERMAID_JS = "https://cdn.jsdelivr.net/npm/mermaid@11.4.1/dist/mermaid.min.js"
ELK_JS = "https://cdn.jsdelivr.net/npm/elkjs@0.9.3/lib/elk.bundled.js"

# 템플릿 값
INK, TITLE, SUB, PAGE_BG = "#444444", "#3A3D87", "#6C6D8F", "#F4F4F4"
EDGE, YES, NO, INFO, OPT = "#A1A2BB", "#30C687", "#FF6E6E", "#FA9E13", "#888DFF"
DASH = [16, 6]
STYLE = {                       # 구실: (채움, 선, 글자, 글자 굵기)
    "start": ("#3A3D87", None, "#FFFFFF", 700), "end": ("#30C687", None, "#FFFFFF", 700), "exit": ("#6C6D8F", None, "#FFFFFF", 700),
    "process": ("#FCF6EA", "#DB9730", INK, 500), "decision": ("#F5EFF5", "#856285", INK, 500), "input": ("#F0F7FF", "#3A3D87", INK, 500),
    "db": ("#FFFBE4", "#E5C105", INK, 500), "mail": ("#E7FFF5", "#30C687", INK, 500), "review": ("#F6F3FF", "#888DFF", INK, 500),
    "external": ("#F6F3FF", "#888DFF", INK, 500), "error": ("#FFF1F1", "#FF6E6E", INK, 500), "guess": ("#F7F7FA", "#A1A2BB", "#7A7B94", 500),
}
DASHED = {"mail", "review", "guess"}
BLOCK_RE = re.compile(r"^#{2,4}\s+(?P<head>.+?)\s*$(?P<body>.*?)```mermaid\s*\n(?P<code>.*?)```", re.S | re.M)
FLOW_ID_RE = re.compile(r"^(FL-\d+)\s*(.*)$")


def read_doc(path):
    """플로우차트 문서에서 제목 · 버전 · 플로우(Mermaid) · 목록 표의 근거를 읽는다."""
    text = Path(path).read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    m = re.search(r"^#\s+(.+)$", text, re.M)
    title = m.group(1).strip() if m else envtools.nfc(Path(path).stem)
    rev = re.findall(r"^\|\s*(v\d+\.\d+)\s*\|\s*(\d{4}-\d{2}-\d{2})\s*\|", text, re.M)
    version, date = rev[-1] if rev else ("", "")
    meta = {}
    head = None
    for line in text.split("\n"):
        if not line.startswith("|"):
            head = None
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if head is None:
            head = cells
            continue
        if set("".join(cells)) <= set("-: "):
            continue
        if cells and re.match(r"^FL-\d+$", cells[0]):
            row = dict(zip(head, cells))
            meta.setdefault(cells[0], row)
    flows = []
    # 제목과 mermaid 블록을 순서대로 짝짓는다 — 블록 바로 위의 가장 가까운 제목이 그 플로우의 제목이다.
    heads = [(m.start(), m.group(1).strip()) for m in re.finditer(r"^#{2,4}\s+(.+?)\s*$", text, re.M)]
    for i, b in enumerate(re.finditer(r"```mermaid\s*\n(.*?)```", text, re.S)):
        above = [h for pos, h in heads if pos < b.start()]
        name = above[-1] if above else "플로우 %d" % (i + 1)
        fm = FLOW_ID_RE.match(name)
        fid = fm.group(1) if fm else "FL-%02d" % (i + 1)
        label = (fm.group(2) if fm else name).strip()
        flows.append({"id": fid, "name": label, "code": b.group(1).strip() + "\n", "meta": meta.get(fid, {})})
    if not flows:
        sys.exit("[ERROR] 문서에 ```mermaid 블록이 없습니다: %s" % path)
    return {"title": title, "version": version, "date": date, "flows": flows}


PAGE_JS = r"""
const F='Noto Sans KR', SIZE=24, WEIGHT=500, LH=32;
const cv=document.createElement('canvas').getContext('2d');
function tw(s,size,w){ cv.font=`${w} ${size}px "${F}"`; return cv.measureText(s).width; }
function toks(p){ const t=p.split(' ').filter(Boolean), o=[]; for(const x of t){ if((x==='·'||x==='/')&&o.length) o[o.length-1]+=' '+x; else o.push(x); } return o; }
function wrapAt(text,max,size,w){ const out=[]; for(const p of String(text).split('\n')){ let line=''; for(const x of toks(p)){ const t=line?line+' '+x:x; if(!line||tw(t,size,w)<=max) line=t; else { out.push(line); line=x; } } out.push(line); } return out; }
function balance(text,max,size,w){ const n=wrapAt(text,max,size,w).length; let lo=40,hi=max; while(hi-lo>3){ const mid=(lo+hi)/2; if(wrapAt(text,mid,size,w).length<=n) hi=mid; else lo=mid; } const lines=wrapAt(text,hi,size,w); return {lines, w:Math.ceil(Math.max(...lines.map(l=>tw(l,size,w)))), h:lines.length*LH}; }
const ceil2=v=>Math.ceil(v/2)*2;
function sizeOf(type,text){
  if(type==='diamond'){ let best=null; for(const m of [250,215,180,150,125]){ const t=balance(text,m,SIZE,WEIGHT), s=t.w/350+t.h/182; if(!best||s<best.s) best={t,s}; } const k=Math.max(1,best.s/0.9); return {t:best.t,w:ceil2(350*k),h:ceil2(182*k)}; }
  if(type==='circle'||type==='doublecircle'){ const t=balance(text,160,SIZE,WEIGHT); const d=Math.max(190,ceil2(Math.sqrt(t.w*t.w+t.h*t.h)+44)); return {t,w:d,h:d}; }
  if(type==='cylinder'){ const t=balance(text,190,SIZE,WEIGHT); return {t,w:Math.max(231,ceil2(t.w+48)),h:Math.max(140,ceil2(t.h+92)),ty:22}; }
  const room={stadium:270,round:270,lean_right:236,lean_left:236,trapezoid:236,inv_trapezoid:236,subroutine:270,hexagon:250}[type]||300;
  const t=balance(text,room,SIZE,WEIGHT); return {t,w:Math.max(350,ceil2(t.w+350-room)),h:Math.max(100,ceil2(t.h+36))};
}
function styleMap(list){ const o={}; for(const s of (list||[])) for(const part of String(s).split(/[;,](?=\s*[a-z-]+\s*:)/)){ const i=part.indexOf(':'); if(i>0) o[part.slice(0,i).trim()]=part.slice(i+1).trim(); } return o; }
function hex(v){ if(!v) return null; v=v.trim(); if(/^#[0-9a-f]{3}$/i.test(v)) return '#'+[...v.slice(1)].map(c=>c+c).join('').toUpperCase(); if(/^#[0-9a-f]{6}$/i.test(v)) return v.toUpperCase(); return null; }
/* 가운데 세로줄 배치 — 정상 경로는 세로 한 줄, 예외 갈래는 그 분기와 같은 줄의 오른쪽(점선 · 둘째 갈래는 왼쪽)에 나란히.
   갈래 안에 다시 갈래가 있거나 여러 분기가 한 도형을 함께 쓰면 null 을 돌려주고 ELK 배치를 쓴다. */
function spineLayout(order,nodes,edges,main,spine,starts){
  const GX=213, GX2=120, GY=111, GYL=171, LANE=56, JOIN=46;
  if(starts.length>1) return null;
  const row=new Map(main.map((id,i)=>[id,i])), out=id=>edges.filter(e=>e.from===id);
  const placed=new Set(main), rows=main.map(id=>({id,R:[],L:[]})), jobs=[];
  for(const [i,id] of main.entries()){
    let sideN=0;
    for(const e of out(id)){
      if(spine.has(e.i)&&row.get(e.to)===i+1) continue;
      if(row.has(e.to)){ jobs.push({k:row.get(e.to)<=i?'back':'skip',e,i,j:row.get(e.to),chain:[],side:'R'}); continue; }
      const side=(e.dotted&&nodes.get(id).type!=='diamond')?'L':(sideN++%2===0?'R':'L');
      if(rows[i][side].length) return null;
      const chain=[], seen=new Set(); let cur=e.to, end=null;
      while(true){
        if(placed.has(cur)||seen.has(cur)) return null;
        seen.add(cur); chain.push(cur);
        if(edges.filter(x=>x.to===cur).length>1) return null;
        const os=out(cur); if(os.length===0) break; if(os.length>1) return null;
        if(row.has(os[0].to)){ end=os[0]; break; }
        cur=os[0].to;
      }
      if(chain.length>3) return null;
      chain.forEach(c=>placed.add(c)); rows[i][side]=chain;
      jobs.push({k:'side',e,i,chain,end,side});
    }
  }
  if(placed.size!==order.length) return null;
  const W=id=>nodes.get(id).w, H=id=>nodes.get(id).h;
  const half=Math.max(...main.map(W))/2;
  const colW={R:[],L:[]}; for(const r of rows) for(const s of ['R','L']) r[s].forEach((id,k)=>{ colW[s][k]=Math.max(colW[s][k]||0,W(id)); });
  const colC={R:[],L:[]}; for(const s of ['R','L']){ let edge=half; colW[s].forEach((w,k)=>{ const c=edge+(k?GX2:GX)+w/2; colC[s][k]=c; edge=c+w/2; }); }
  const P=new Map(), top=[], cy=[]; let y=0;
  for(const [i,r] of rows.entries()){
    const h=Math.max(H(r.id),...r.R.map(H),...r.L.map(H)); top[i]=y; cy[i]=y+h/2;
    P.set(r.id,{x:-W(r.id)/2,y:cy[i]-H(r.id)/2});
    r.R.forEach((id,k)=>P.set(id,{x:colC.R[k]-W(id)/2,y:cy[i]-H(id)/2}));
    r.L.forEach((id,k)=>P.set(id,{x:-colC.L[k]-W(id)/2,y:cy[i]-H(id)/2}));
    const se=out(r.id).find(x=>spine.has(x.i)); y+=h+(se&&se.label?GYL:GY);
  }
  const at=(id,s)=>{ const a=P.get(id), w=W(id), h=H(id); return s==='N'?[a.x+w/2,a.y]:s==='S'?[a.x+w/2,a.y+h]:s==='E'?[a.x+w,a.y+h/2]:[a.x,a.y+h/2]; };
  const skew=id=>['lean_right','lean_left','trapezoid','inv_trapezoid'].includes(nodes.get(id).type)?21:0;
  const E=id=>{ const q=at(id,'E'); return [q[0]-skew(id),q[1]]; }, Wp=id=>{ const q=at(id,'W'); return [q[0]+skew(id),q[1]]; };
  const pts=new Map(); let lanesL=0;
  const rightOf=(a,b)=>{ let m=half; for(let i=a;i<=b;i++) for(const id of rows[i].R) m=Math.max(m,P.get(id).x+W(id)); return m; };
  const leftOf=(a,b)=>{ let m=-half; for(let i=a;i<=b;i++) for(const id of rows[i].L) m=Math.min(m,P.get(id).x); return m; };
  for(let i=0;i<main.length-1;i++){ const e=out(main[i]).find(x=>spine.has(x.i)&&x.to===main[i+1]); if(!e) return null; pts.set(e.i,[at(main[i],'S'),at(main[i+1],'N')]); }
  const laneUsed=[];
  const lane=(from,a,b)=>{ let x=from+LANE; while(laneUsed.some(u=>Math.abs(u.x-x)<LANE-6&&!(b<u.a||a>u.b))) x+=LANE; laneUsed.push({x,a,b}); return x; };
  const backTo=(sid,sp,i,j)=>{
    const t=main[j], freeRow=rows[j].R.length===0;
    const straight=sp==='N'&&freeRow&&rows.slice(j,i).every(r=>r.R.length===0);
    if(straight){ const s=at(sid,'N'); return [s,[s[0],cy[j]],E(t)]; }
    const s=E(sid), x=lane(rightOf(j,i),j,i);
    if(freeRow) return [s,[x,s[1]],[x,cy[j]],E(t)];
    const gy=top[j]-JOIN, n=at(t,'N'); return [s,[x,s[1]],[x,gy],[n[0],gy],n];
  };
  for(const g of jobs){
    if(g.k==='back'){ pts.set(g.e.i,backTo(main[g.i],'E',g.i,g.j)); continue; }
    if(g.k==='skip'){
      const s=Wp(main[g.i]), x=Math.min(leftOf(g.i,g.j),-half)-LANE-lanesL*LANE, t=main[g.j]; lanesL++;
      if(rows[g.j].L.length){ const gy=top[g.j]-JOIN, n=at(t,'N'); pts.set(g.e.i,[s,[x,s[1]],[x,gy],[n[0],gy],n]); }
      else pts.set(g.e.i,[s,[x,s[1]],[x,cy[g.j]],Wp(t)]);
      continue;
    }
    const ids=[main[g.i],...g.chain];
    for(let k=0;k<g.chain.length;k++){
      const ee=k===0?g.e:out(g.chain[k-1])[0];
      pts.set(ee.i,g.side==='R'?[E(ids[k]),Wp(ids[k+1])]:[Wp(ids[k]),E(ids[k+1])]);
    }
    if(g.end){
      const last=g.chain[g.chain.length-1], j=row.get(g.end.to);
      if(j<=g.i){ if(g.side==='L') return null; pts.set(g.end.i,backTo(last,g.chain.length===1?'N':'E',g.i,j)); }
      else {
        const t=main[j], gy=top[j]-JOIN, n=at(t,'N'), s=at(last,'S');
        if(rows.slice(g.i+1,j).every(r=>r[g.side].length<g.chain.length)) pts.set(g.end.i,[s,[s[0],gy],[n[0],gy],n]);
        else if(g.side==='R'){ const q=E(last), x=lane(rightOf(g.i,j-1),g.i,j); pts.set(g.end.i,[q,[x,q[1]],[x,gy],[n[0],gy],n]); }
        else { const q=Wp(last), x=leftOf(g.i,j-1)-LANE; pts.set(g.end.i,[q,[x,q[1]],[x,gy],[n[0],gy],n]); }
      }
    }
  }
  if(edges.some(e=>!pts.has(e.i))) return null;
  let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;
  const grow=(x,yy)=>{ x0=Math.min(x0,x); y0=Math.min(y0,yy); x1=Math.max(x1,x); y1=Math.max(y1,yy); };
  for(const id of order){ const a=P.get(id); grow(a.x,a.y); grow(a.x+W(id),a.y+H(id)); }
  for(const a of pts.values()) for(const [x,yy] of a) grow(x,yy);
  x0-=10; y0-=10; x1+=10; y1+=10;
  return {w:Math.ceil(x1-x0),h:Math.ceil(y1-y0),cx:-x0,
    at:new Map(order.map(id=>[id,{x:P.get(id).x-x0,y:P.get(id).y-y0}])),
    pts:new Map([...pts].map(([k,a])=>[k,a.map(([x,yy])=>[x-x0,yy-y0])]))};
}
const YES=/^(yes|y|예|네|성공|있음|참|true|통과|완료)$/i;
async function one(f,elk){
  const d=await mermaid.mermaidAPI.getDiagramFromText(f.code), db=d.db;
  const raw=db.getVertices(), V=raw instanceof Map?[...raw.values()]:Object.values(raw);
  const rc=db.getClasses(), C=rc instanceof Map?rc:new Map(Object.entries(rc||{}));
  let dir=(db.getDirection&&db.getDirection())||'TB'; if(dir==='TD') dir='TB';
  const horizontal=dir==='LR'||dir==='RL';
  const nodes=new Map(), order=[];
  for(const v of V){
    const st={}; for(const c of (v.classes||[])) if(C.has(c)) Object.assign(st,styleMap(C.get(c).styles)); Object.assign(st,styleMap(v.styles));
    const text=String(v.text||v.id).replace(/<br\s*\/?>/gi,'\n').replace(/#quot;/g,'"').trim();
    const type=v.type||'square', s=sizeOf(type,text), cl=v.classes||[];
    nodes.set(v.id,{id:v.id,base:v.id,type,text,lines:s.t.lines,tw:s.t.w,th:s.t.h,ty:s.ty||0,w:s.w,h:s.h,fill:hex(st.fill)||'',cl,
      add:cl.includes('add')||/^\[추가\]/.test(text),guess:cl.includes('guess')||/^\[추정\]/.test(text)});
    order.push(v.id);
  }
  const edges=db.getEdges().map((e,i)=>({i,from:e.start,to:e.end,label:String(e.text||'').trim(),dotted:e.stroke==='dotted',thick:e.stroke==='thick',arrow:e.type!=='arrow_open'}));
  const sg=(db.getSubGraphs&&db.getSubGraphs())||[];
  // 되돌아가는 선 — 시작에서 깊이 우선으로 돌며 쌓인 길 위로 향하는 선
  const out=id=>edges.filter(e=>e.from===id);
  const indeg=new Map(order.map(id=>[id,0])); for(const e of edges) indeg.set(e.to,(indeg.get(e.to)||0)+1);
  const starts=order.filter(id=>!indeg.get(id)); if(!starts.length) starts.push(order[0]);
  const state=new Map(); const back=new Set();
  const visit=id=>{ state.set(id,1); for(const e of out(id)){ const s=state.get(e.to); if(s===1) back.add(e.i); else if(!s) visit(e.to); } state.set(id,2); };
  for(const s of starts) if(!state.get(s)) visit(s);
  for(const id of order) if(!state.get(id)) visit(id);
  for(const e of edges) e.back=back.has(e.i);
  // 여러 갈래가 함께 쓰는 종료 도형은 갈래마다 복제
  const sinks=order.filter(id=>!out(id).length && ['stadium','round'].includes(nodes.get(id).type));
  let dup=0;
  for(const id of sinks){ const inn=edges.filter(e=>e.to===id&&!e.back); if(inn.length<2) continue; inn.slice(1).forEach((e,k)=>{ const nid=id+'__'+(k+2); nodes.set(nid,{...nodes.get(id),id:nid,dup:true}); order.push(nid); e.to=nid; dup++; }); }
  // 중심 흐름 고르기
  const fwd=id=>out(id).filter(e=>!e.back);
  const memo=new Map(); const depth=id=>{ if(memo.has(id)) return memo.get(id); memo.set(id,0); let m=0; for(const e of fwd(id)) m=Math.max(m,1+depth(e.to)); memo.set(id,m); return m; };
  const RED=/^#(FCEBEB|FCE8E6|FFCDC2|FFF1F1|FFE3E3|FF6E6E)$/i, GREEN=/^#(EAF3DE|CDF4D3|30C687|E7FFF5|66D575)$/i;
  const red=id=>RED.test(nodes.get(id).fill)||nodes.get(id).cl.includes('error');
  const spine=new Set();
  for(const id of order){
    const os=fwd(id).filter(e=>!e.dotted); if(!os.length) continue;
    if(os.length===1){ spine.add(os[0].i); continue; }
    const ok=os.filter(e=>!red(e.to)); const pool=ok.length?ok:os;
    const yes=pool.find(e=>YES.test(e.label));
    const best=yes||pool.slice().sort((a,b)=>depth(b.to)-depth(a.to))[0];
    spine.add(best.i);
  }
  // 정상 경로(시작에서 중심 흐름만 따라간 길)
  const main=[]; { let cur=starts[0]; const seen=new Set(); while(cur&&!seen.has(cur)){ seen.add(cur); main.push(cur); const e=fwd(cur).find(x=>spine.has(x.i)); cur=e?e.to:null; } }
  const onMain=new Set(main);
  for(const id of order){ const n=nodes.get(id), b=n.type; let r;
    if(n.guess) r='guess';
    else if(b==='stadium'||b==='round') r=(indeg.get(n.base)||0)===0?'start':(out(id).length===0?(GREEN.test(n.fill)||n.cl.includes('finish')||id===main[main.length-1]?'end':'exit'):'process');
    else if(b==='diamond') r='decision';
    else if(b==='circle'||b==='doublecircle') r='external';
    else if(b==='cylinder') r='db';
    else if(n.cl.includes('mail')) r='mail';
    else if(n.cl.includes('review')) r='review';
    else if(red(id)) r='error';
    else if(['lean_right','lean_left','trapezoid','inv_trapezoid'].includes(b)) r='input';
    else r='process';
    n.role=r;
  }
  const sl=(!horizontal&&!sg.length)?spineLayout(order,nodes,edges,main,spine,starts):null;
  if(sl){
    const N=order.map(id=>({...nodes.get(id),...sl.at.get(id),main:onMain.has(id)}));
    const E=edges.map(e=>({from:e.from,to:e.to,label:e.label,lw:e.label?Math.ceil(tw(e.label,24,500)):0,dotted:e.dotted,thick:e.thick,back:e.back,spine:spine.has(e.i),pts:sl.pts.get(e.i)}));
    return {id:f.id,name:f.name,dir,w:sl.w,h:sl.h,axis:sl.cx,nodes:N,edges:E,dup,subgraphs:sg.length,main,straight:true,layout:'spine'};
  }
  const S=horizontal?{o:'EAST',i:'WEST',a:'SOUTH',b:'NORTH'}:{o:'SOUTH',i:'NORTH',a:'EAST',b:'WEST'};
  const pos=(n,side,shift)=>{ const fx=shift==null?0.5:shift; return side==='NORTH'?[n.w*fx,0]:side==='SOUTH'?[n.w*fx,n.h]:side==='EAST'?[n.w,n.h*fx]:[0,n.h*fx]; };
  const ports=new Map(order.map(id=>[id,new Map()]));
  const port=(id,side,tag,shift)=>{ const n=nodes.get(id), key=id+'.'+side[0]+(tag||''); if(!ports.get(id).has(key)){ const [x,y]=pos(n,side,shift); ports.get(id).set(key,{id:key,x,y,width:0,height:0,layoutOptions:{'elk.port.side':side}}); } return key; };
  const isD=id=>nodes.get(id).type==='diamond';
  const ge=[];
  for(const id of order){
    const os=out(id); let side=0, leftUsed=false;
    for(const e of os){
      let sp,tp; const flat=!isD(id)&&!['circle','stadium','round'].includes(nodes.get(id).type);
      if(e.back){ sp=port(id,S.a,'r',flat?0.5:0.5); tp=port(e.to,S.a,'in',['diamond','circle','stadium','round'].includes(nodes.get(e.to).type)?0.5:0.34); }
      else if(spine.has(e.i)){ sp=port(id,S.o); tp=port(e.to,S.i); }
      else if(e.dotted&&!isD(id)){ sp=port(id,S.b); tp=port(e.to,S.i); }
      else { let sd; if(isD(id)&&onMain.has(id)&&!onMain.has(e.to)&&!red(e.to)&&depth(e.to)>=2&&!leftUsed){ sd=S.b; leftUsed=true; } else sd=side++%2===0?S.a:S.b; sp=port(id,sd,isD(id)?'':'o',isD(id)?0.5:0.66); tp=port(e.to,S.i); }
      e.sp=sp; e.tp=tp;
      const mainEdge=onMain.has(id)&&onMain.has(e.to)&&spine.has(e.i);
      ge.push({id:'e'+e.i,sources:[sp],targets:[tp],layoutOptions:{'elk.layered.priority.straightness':mainEdge?'20':spine.has(e.i)?'8':'1','elk.layered.priority.direction':e.back?'0':'10','elk.layered.priority.shortness':mainEdge?'10':'2'}});
    }
  }
  const graph={id:'root',layoutOptions:{'elk.algorithm':'layered','elk.direction':horizontal?'RIGHT':'DOWN','elk.edgeRouting':'ORTHOGONAL','elk.layered.spacing.nodeNodeBetweenLayers':'150','elk.spacing.nodeNode':'160','elk.spacing.edgeNode':'64','elk.spacing.edgeEdge':'48','elk.layered.spacing.edgeNodeBetweenLayers':'56','elk.layered.spacing.edgeEdgeBetweenLayers':'44','elk.layered.nodePlacement.strategy':'NETWORK_SIMPLEX','elk.layered.nodePlacement.favorStraightEdges':'true','elk.layered.considerModelOrder.strategy':'NODES_AND_EDGES','elk.layered.cycleBreaking.strategy':'DEPTH_FIRST','elk.layered.thoroughness':'40','elk.padding':'[top=8,left=8,bottom=8,right=8]'},
    children:order.map(id=>{ const n=nodes.get(id); return {id,width:n.w,height:n.h,ports:[...ports.get(id).values()],layoutOptions:{'elk.portConstraints':'FIXED_POS'}}; }),edges:ge};
  const r=await elk.layout(graph);
  const at=new Map(r.children.map(c=>[c.id,c]));
  const N=order.map(id=>{ const n=nodes.get(id), c=at.get(id); return {...n,x:c.x,y:c.y,main:onMain.has(id)}; });
  const eg=new Map(r.edges.map(e=>[e.id,e]));
  const E=edges.map(e=>{ const s=eg.get('e'+e.i).sections[0]; const pts=[s.startPoint,...(s.bendPoints||[]),s.endPoint].map(p=>[p.x,p.y]); const lw=e.label?Math.ceil(tw(e.label,24,500)):0; return {from:e.from,to:e.to,label:e.label,lw,dotted:e.dotted,thick:e.thick,back:e.back,spine:spine.has(e.i),pts}; });
  // 중심 흐름이 한 줄인지
  const cx=main.map(id=>{ const n=N.find(x=>x.id===id); return Math.round(horizontal?n.y+n.h/2:n.x+n.w/2); });
  return {id:f.id,name:f.name,dir,w:Math.ceil(r.width),h:Math.ceil(r.height),nodes:N,edges:E,dup,subgraphs:sg.length,main,straight:new Set(cx).size===1,cx,layout:'elk'};
}
function done(o){ const p=document.createElement('pre'); p.id='figma-out'; p.textContent=JSON.stringify(o); document.body.appendChild(p); }
(async()=>{ try{
  if(typeof mermaid==='undefined'||typeof ELK==='undefined') throw new Error('Mermaid · ELK 라이브러리를 불러오지 못했습니다(인터넷 연결 확인)');
  mermaid.initialize({startOnLoad:false,securityLevel:'loose'});
  await Promise.all([400,500,700].map(w=>document.fonts.load(`${w} 24px "${F}"`,'가나다 ABC 123 · []')));
  const elk=new ELK(), out=[]; for(const f of FLOWS) out.push(await one(f,elk));
  const meas=MEAS.map(m=>({k:m.k,w:Math.ceil(tw(m.s,m.z,m.b))}));
  done({flows:out,meas,font:[...document.fonts].some(f=>f.family.replace(/["']/g,'')===F&&f.status==='loaded')});
 }catch(e){ done({error:String(e&&e.message||e)}); } })();
"""


def text(x, y, w, h, tx, z, fw=400, c=INK, ta="L", lh=None, ar="W", n=None):
    return {"t": "T", "n": n or tx.split("\n")[0][:40], "x": round(x, 2), "y": round(y, 2), "w": round(w, 2), "h": round(h, 2),
            "tx": tx, "z": z, "fw": fw, "k": c, "ta": ta, "lh": lh or round(z * 1.5), "ar": ar}


def shape(typ, role, w, h, dashed=False):
    """도형 하나의 레이어(글자 제외). 템플릿의 모서리 6 · 선 2 · 점선 16-6."""
    f, st = STYLE[role][0], STYLE[role][1]
    dash = DASH if dashed or role in DASHED else None
    s = [st, 2, "C", dash] if st else ([OPT, 2, "C", DASH] if dashed else None)
    base = {"n": "도형", "x": 0, "y": 0, "w": w, "h": h, "f": f}
    if s:
        base["s"] = s
    if typ in ("stadium", "round"):
        return [dict(base, t="F", r=min(w, h) / 2)]
    if typ == "diamond":
        return [dict(base, t="V", net={"v": [[w / 2, 0, 6, None], [w, h / 2, 6, None], [w / 2, h, 6, None], [0, h / 2, 6, None]],
                                       "g": [[0, 1], [1, 2], [2, 3], [3, 0]], "fill": 1})]
    if typ in ("circle", "doublecircle"):
        return [dict(base, t="E")]
    if typ in ("lean_right", "lean_left", "trapezoid", "inv_trapezoid", "hexagon"):
        k = round(min(43, h * 0.43), 2)
        pts = {"lean_right": [(k, 0), (w, 0), (w - k, h), (0, h)], "lean_left": [(0, 0), (w - k, 0), (w, h), (k, h)],
               "trapezoid": [(k, 0), (w - k, 0), (w, h), (0, h)], "inv_trapezoid": [(0, 0), (w, 0), (w - k, h), (k, h)],
               "hexagon": [(k, 0), (w - k, 0), (w, h / 2), (w - k, h), (k, h), (0, h / 2)]}[typ]
        return [dict(base, t="V", net={"v": [[x, y, 6, None] for x, y in pts], "g": [[i, (i + 1) % len(pts)] for i in range(len(pts))], "fill": 1})]
    if typ == "cylinder":
        e = round(min(29, h * 0.21), 2)
        top, bot, kx, ky = e, h - e, round(w / 2 * 0.5523, 2), round(e * 0.5523, 2)
        body = ("M 0 %g C 0 %g %g 0 %g 0 C %g 0 %g %g %g %g L %g %g C %g %g %g %g %g %g C %g %g 0 %g 0 %g Z"
                % (top, top - ky, w / 2 - kx, w / 2, w / 2 + kx, w, top - ky, w, top, w, bot, w, bot + ky, w / 2 + kx, h, w / 2, h,
                   w / 2 - kx, h, bot + ky, bot))
        lid = "M 0 %g C 0 %g %g %g %g %g C %g %g %g %g %g %g" % (top, top + ky, w / 2 - kx, top + e, w / 2, top + e, w / 2 + kx, top + e, w, top + ky, w, top)
        return [dict(base, t="V", d=body), {"t": "V", "n": "윗면", "x": 0, "y": top, "w": w, "h": e, "s": s, "d": lid, "shift": top}]
    out = [dict(base, t="F", r=6)]
    if typ == "subroutine":
        for x in (14, w - 14):
            out.append({"t": "V", "n": "겹줄", "x": x, "y": 0, "w": 0, "h": h, "s": s, "net": {"v": [[0, 0, 0, None], [0, h, 0, None]], "g": [[0, 1]]}})
    return out


def node_layer(n):
    w, h = n["w"], n["h"]
    _f, _s, color, weight = STYLE[n["role"]]
    kids = shape(n["type"], n["role"], w, h, n.get("add"))
    if n["type"] == "doublecircle":
        kids.append({"t": "E", "n": "겹원", "x": 7, "y": 7, "w": w - 14, "h": h - 14, "s": [STYLE[n["role"]][1], 2, "C", None]})
    kids.append(text((w - n["tw"]) / 2, (h - n["th"]) / 2 + n.get("ty", 0), n["tw"], n["th"], "\n".join(n["lines"]), 24, weight, color, "C", 32, n="Text"))
    return {"t": "F", "n": "%s %s%s" % (n["base"], n["text"].replace("\n", " ")[:36], " (복제)" if n.get("dup") else ""),
            "x": round(n["x"], 2), "y": round(n["y"], 2), "w": w, "h": h, "c": kids}


YES_RE = re.compile(r"^(yes|y|예|네|참|true|성공|통과)$", re.I)
NO_RE = re.compile(r"^(no|n|아니오|아니요|거짓|false|실패)$", re.I)


def edge_color(e):
    if e["label"] and YES_RE.match(e["label"]):
        return YES
    if e["label"] and NO_RE.match(e["label"]):
        return NO
    if e["dotted"]:
        return OPT
    return INFO if e["label"] else EDGE


def trimmed(pts, gap=4):
    """선의 양 끝을 도형에서 4만큼 띄운다(템플릿과 같은 간격)."""
    out = [list(p) for p in pts]
    for i, j in ((0, 1), (-1, -2)):
        dx, dy = out[j][0] - out[i][0], out[j][1] - out[i][1]
        if abs(dx) > abs(dy):
            out[i][0] += gap if dx > 0 else -gap
        else:
            out[i][1] += gap if dy > 0 else -gap
    return out


def edge_layer(e):
    pts = trimmed(e["pts"])
    xs, ys = [q[0] for q in pts], [q[1] for q in pts]
    x0, y0, last = min(xs), min(ys), len(pts) - 1
    v = [[round(px - x0, 2), round(py - y0, 2), 24 if 0 < i < last else 0, "A" if i == last else None] for i, (px, py) in enumerate(pts)]
    return {"t": "V", "n": "Conector %s → %s" % (e["from"], e["to"]), "x": round(x0, 2), "y": round(y0, 2),
            "w": round(max(xs) - x0, 2), "h": round(max(ys) - y0, 2), "s": [edge_color(e), 3 if e["thick"] else 2, "C", DASH if e["dotted"] else None],
            "net": {"v": v, "g": [[i, i + 1] for i in range(last)]}}


def label_layer(e):
    """선 이름표 — 첫 구간(짧으면 가장 긴 구간) 가운데에 놓는 색 칩."""
    pts = e["pts"]
    segs = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    size = lambda s: abs(s[0][0] - s[1][0]) + abs(s[0][1] - s[1][1])
    need = e["lw"] + 24 + 30 if abs(segs[0][0][1] - segs[0][1][1]) < 0.5 else 52 + 30
    a, b = segs[0] if size(segs[0]) >= need else max(segs, key=size)
    w, h = e["lw"] + 24, 52
    return {"t": "F", "n": "이름표 %s" % e["label"], "x": round((a[0] + b[0]) / 2 - w / 2, 2), "y": round((a[1] + b[1]) / 2 - h / 2, 2), "w": w, "h": h,
            "f": edge_color(e), "r": 4, "al": {"d": "H", "g": 0, "p": [10, 12, 10, 12], "a": "CENTER", "c": "CENTER", "hw": 1, "hh": 1},
            "c": [text(12, 10, e["lw"], 32, e["label"], 24, 500, "#FFFFFF", "C", 32, n="Text")]}


def flow_frame(f, meta, x, y, width):
    pad, head = 120, 150
    info = []
    if meta.get("근거 요구사항"):
        info.append("근거 요구사항 " + meta["근거 요구사항"])
    if meta.get("화면 수"):
        info.append("화면 " + meta["화면 수"])
    if meta.get("보강 수"):
        info.append("보강 " + meta["보강 수"])
    ox = max(0, (width - pad * 2 - f["w"]) / 2)
    dia = {"t": "F", "n": "다이어그램", "x": pad + ox, "y": pad + head, "w": f["w"], "h": f["h"], "c":
           [edge_layer(e) for e in f["edges"]] + [node_layer(n) for n in f["nodes"]]
           + [label_layer(e) for e in f["edges"] if e["label"]]}
    return {"t": "F", "n": "%s %s" % (f["id"], f["name"]), "x": x, "y": y, "w": width, "h": pad * 2 + head + f["h"],
            "f": "#FFFFFF", "r": 24, "c": [
                text(pad, pad - 30, width - pad * 2, 60, "%s  %s" % (f["id"], f["name"]), 44, 700, TITLE, "L", 60, n="제목"),
                text(pad, pad + 40, width - pad * 2, 34, " · ".join(info), 24, 400, SUB, "L", 34, n="근거"),
                dia]}


LEGEND = [("stadium", "start", "시작"), ("stadium", "end", "종료(정상)"), ("stadium", "exit", "종료(이탈)"), ("square", "process", "화면 · 처리"),
          ("diamond", "decision", "조건 분기"), ("lean_right", "input", "입력 · 출력"), ("subroutine", "process", "하위 프로세스"),
          ("cylinder", "db", "데이터 저장소"), ("circle", "external", "외부 시스템"), ("square", "mail", "알림 발송"),
          ("square", "error", "오류 · 예외"), ("square", "process+", "[추가] 방어설계 보강"), ("square", "guess", "[추정] 가정한 단계")]
LEGEND_LINES = [("기본 흐름", "", EDGE, None), ("조건 충족", "Yes", YES, None), ("조건 불충족", "No", NO, None), ("그 밖의 조건", "조건", INFO, None),
                ("선택 · 이탈 흐름", "", OPT, DASH)]


def legend(x, y, meas):
    """범례 — 템플릿의 Legend(연보라 바탕 · 보라 선)와 같은 모양. 도형 안에 이름을 적는다."""
    pad, gap = 56, 28
    kids, cx = [], pad
    for name, chip, color, dash in LEGEND_LINES:
        ln = {"t": "V", "n": "Conector " + name, "x": cx, "y": 74, "w": 200, "h": 0, "s": [color, 2, "C", dash],
              "net": {"v": [[0, 0, 0, None], [200, 0, 0, "A"]], "g": [[0, 1]]}}
        kids.append(ln)
        if chip:
            w = meas[chip] + 24
            kids.append({"t": "F", "n": "이름표 " + chip, "x": cx + 100 - w / 2, "y": 48, "w": w, "h": 52, "f": color, "r": 4,
                         "al": {"d": "H", "g": 0, "p": [10, 12, 10, 12], "a": "CENTER", "c": "CENTER", "hw": 1, "hh": 1},
                         "c": [text(12, 10, meas[chip], 32, chip, 24, 500, "#FFFFFF", "C", 32, n="Text")]})
        kids.append(text(cx + 216, 58, meas[name], 32, name, 22, 400, SUB, "L", 32, n="글자"))
        cx += 216 + meas[name] + 52
    w, width = 350, max(cx - 52 + pad, pad * 2 + 350 * 7 + gap * 6)
    for i, (typ, role, name) in enumerate(LEGEND):
        add = role.endswith("+")
        role = role.rstrip("+")
        ww, hh = w, 100
        bx, by = pad + (i % 7) * (w + gap), 140 + (i // 7) * 150
        if typ == "circle":
            bx, ww, hh = bx + (w - 116) / 2, 116, 116
            by -= 8
        if typ == "diamond":
            hh = 124
            by -= 12
        if typ == "cylinder":
            bx, ww, hh = bx + (w - 190) / 2, 190, 112
            by -= 6
        sub_layers = shape(typ, role, ww, hh, add)
        z = 18 if typ == "circle" else 22
        tx = name.replace(" ", "\n") if typ == "circle" else name
        lines = tx.split("\n")
        sub_layers.append(text(0, hh / 2 - 15 * len(lines) + (12 if typ == "cylinder" else 0), ww, 30 * len(lines), tx, z, STYLE[role][3], STYLE[role][2], "C", 30, n="Text"))
        kids.append({"t": "F", "n": "범례 " + name, "x": bx, "y": by, "w": ww, "h": hh, "c": sub_layers})
    return {"t": "F", "n": "Legend", "x": x, "y": y, "w": width, "h": 140 + 2 * 150 + 10, "f": "#F6F7FF", "s": ["#888DFF", 1, "I", None], "r": 24, "c": kids}


def main():
    ap = argparse.ArgumentParser(description="플로우차트 문서의 Mermaid를 Figma 디자인 파일용 레이어로 바꾼다")
    ap.add_argument("doc", help="플로우차트 문서(.md)")
    ap.add_argument("-o", "--out", required=True, help="결과 폴더")
    ap.add_argument("--flow", action="append", help="이 플로우만(예: FL-01 · 여러 번 쓸 수 있음)")
    ap.add_argument("--section", default=None, help="Figma 섹션 이름(기본: 문서 파일 이름)")
    args = ap.parse_args()

    doc = read_doc(args.doc)
    flows = [f for f in doc["flows"] if not args.flow or f["id"] in args.flow]
    if not flows:
        sys.exit("[ERROR] 해당 플로우가 없습니다: %s" % ", ".join(args.flow))
    names = [n for n, _c, _k, _d in LEGEND_LINES]
    meas = [{"k": n, "s": n, "z": 22, "b": 400} for n in names] + [{"k": c, "s": c, "z": 24, "b": 500} for _n, c, _k, _d in LEGEND_LINES if c]
    page = ('<!doctype html><html lang="ko"><head><meta charset="utf-8">%s<script src="%s"></script><script src="%s"></script></head><body>'
            '<p style="font:400 24px %s">가나다</p><script>const FLOWS=%s;const MEAS=%s;</script><script>%s</script></body></html>') % (
        FONT_LINK, MERMAID_JS, ELK_JS, "'" + FONT + "',sans-serif",
        json.dumps([{"id": f["id"], "name": f["name"], "code": f["code"]} for f in flows], ensure_ascii=False).replace("</", "<\\/"),
        json.dumps(meas, ensure_ascii=False), PAGE_JS)
    data = run_in_chrome(page)
    width_of = {m["k"]: m["w"] for m in data["meas"]}

    section = envtools.nfc(args.section or Path(args.doc).stem)     # Figma 섹션 이름 — 파일 이름에서 오면 완성형으로
    metas = {f["id"]: f["meta"] for f in flows}
    gap, x, frames, top = 120, 120, [], 890
    for f in data["flows"]:
        w = max(1400, f["w"] + 240)
        frames.append(flow_frame(f, metas.get(f["id"], {}), x, top, w))
        x += w + gap
    total = max(x - gap + 120, 3100)
    height = top + max(fr["h"] for fr in frames) + 120
    sub = " · ".join(s for s in (doc["version"], doc["date"], "플로우 %d개" % len(frames)) if s)
    inner = total - 240
    header = {"t": "F", "n": "Title", "x": 120, "y": 100, "w": inner, "h": 140, "f": "#888DFF", "r": 24, "c": [
        text(56, 36, inner - 112, 68, doc["title"], 48, 700, "#FFFFFF", "L", 68, n="문서 제목"),
        text(56, 50, inner - 112, 40, sub, 26, 400, "#FFFFFF", "R", 40, n="문서 정보")]}
    tree = [{"t": "SEC", "n": section, "x": 0, "y": 0, "w": total, "h": height, "f": PAGE_BG, "c": [
        header, legend(120, 280, width_of)] + frames}]

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    info = write_payload(out / "flow_payload.svg", section, tree)
    envtools.write_text(out / "flow_preview.svg", preview_svg(tree))
    report = {"section": section, "payload": info, "flows": []}
    for f in data["flows"]:
        dash = sum(1 for n in f["nodes"] if n["add"])
        guess = sum(1 for n in f["nodes"] if n["guess"])
        report["flows"].append({"id": f["id"], "name": f["name"], "nodes": len(f["nodes"]) - f["dup"], "copies": f["dup"],
                                "edges": len(f["edges"]), "labels": sum(1 for e in f["edges"] if e["label"]),
                                "added": dash, "guessed": guess, "straight": f["straight"], "layout": f["layout"], "size": [f["w"], f["h"]],
                                "subgraphs": f["subgraphs"]})
    envtools.write_text(out / "flow_report.json", json.dumps(report, ensure_ascii=False, indent=2) + "\n")

    for r in report["flows"]:
        print("%s %s — 도형 %d(+복제 %d) · 선 %d · 이름 %d · [추가] %d · [추정] %d · 중심 흐름 %s · %s 배치 · %dx%d" % (
            r["id"], r["name"], r["nodes"], r["copies"], r["edges"], r["labels"], r["added"], r["guessed"],
            "한 줄" if r["straight"] else "꺾임", "세로줄" if r["layout"] == "spine" else "ELK", r["size"][0], r["size"][1]))
        if r["subgraphs"]:
            print("  [주의] subgraph %d개 — 묶음 테두리는 그리지 않습니다" % r["subgraphs"])
    print("전송 파일 %s (%s바이트 · 조각 %d) / 미리보기 flow_preview.svg" % (info["file"], format(info["bytes"], ","), info["chunks"]))


if __name__ == "__main__":
    main()
