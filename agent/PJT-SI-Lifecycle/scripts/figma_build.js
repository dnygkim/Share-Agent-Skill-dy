// Figma 조립 코드 — use_figma 의 code 에 그대로 넣는다(맨 위 다섯 값만 바꾼다).
// 전송 파일(scripts/flow_to_figma.py · frd_to_figma.py 가 만든 *_payload.svg)을 upload_assets 로 올린 뒤 실행한다.
//   PAGE_ID   대상 페이지 ID (예 '12:34')
//   PAYLOADS  올린 전송 파일의 placedOnNodeId 목록
//   IMAGES    그림 이름 → imageHash (없으면 {})
//   AT        놓을 자리 {x, y} — null 이면 페이지 맨 오른쪽 빈 자리
//   INTO      이어 넣을 섹션 ID — 앞선 실행에서 만든 섹션에 시트를 더할 때 (없으면 null)
// 조립이 끝나면 전송 프레임을 지우고, 만든 레이어 수와 최상위 노드 ID 를 돌려준다.
const PAGE_ID = '__PAGE_ID__';
const PAYLOADS = [];
const IMAGES = {};
const AT = null;
const INTO = null;

const page = await figma.getNodeByIdAsync(PAGE_ID);
if (!page || page.type !== 'PAGE') return { error: '페이지를 찾지 못함', PAGE_ID };
await figma.setCurrentPageAsync(page);
const FAM = 'Noto Sans KR';
await Promise.all(['Regular', 'Medium', 'Bold'].map(style => figma.loadFontAsync({ family: FAM, style })));
const font = w => ({ family: FAM, style: w >= 600 ? 'Bold' : w >= 500 ? 'Medium' : 'Regular' });
const rgb = h => ({ r: parseInt(h.slice(1, 3), 16) / 255, g: parseInt(h.slice(3, 5), 16) / 255, b: parseInt(h.slice(5, 7), 16) / 255 });
const paint = h => { if (!h) return []; const p = { type: 'SOLID', color: rgb(h) }; if (h.length === 9) p.opacity = parseInt(h.slice(7, 9), 16) / 255; return [p]; };
const ALIGN = { I: 'INSIDE', O: 'OUTSIDE', C: 'CENTER' };
const CAP = { A: 'ARROW_EQUILATERAL', L: 'ARROW_LINES', O: 'CIRCLE_FILLED' };
const stat = {}, made = [], notes = [], comps = {};
const comp = async key => { if (!(key in comps)) { try { comps[key] = await figma.importComponentByKeyAsync(key); } catch (e) { comps[key] = null; notes.push('컴포넌트 불러오기 실패 ' + key.slice(0, 8)); } } return comps[key]; };

const deco = (node, n) => {
  if (n.f !== undefined || 'fills' in node) node.fills = paint(n.f);
  if (n.s && n.s[0]) {
    node.strokes = paint(n.s[0]); node.strokeWeight = n.s[1];
    if (n.s[2]) node.strokeAlign = ALIGN[n.s[2]];
    if (n.s[3]) node.dashPattern = n.s[3];
    if (n.sb) { node.strokeTopWeight = n.sb[0]; node.strokeRightWeight = n.sb[1]; node.strokeBottomWeight = n.sb[2]; node.strokeLeftWeight = n.sb[3]; }
  }
  if (n.r && 'topLeftRadius' in node) { const r = Array.isArray(n.r) ? n.r : [n.r, n.r, n.r, n.r]; node.topLeftRadius = r[0]; node.topRightRadius = r[1]; node.bottomRightRadius = r[2]; node.bottomLeftRadius = r[3]; }
  if (n.e) node.effects = [{ type: 'DROP_SHADOW', color: { ...rgb(n.e[3]), a: n.e[3].length === 9 ? parseInt(n.e[3].slice(7, 9), 16) / 255 : 0.1 }, offset: { x: n.e[0], y: n.e[1] }, radius: n.e[2], spread: 0, visible: true, blendMode: 'NORMAL' }];
  if (n.o !== undefined) node.opacity = n.o;
};

const build = async (n, parent, flow) => {
  let node;
  stat[n.t] = (stat[n.t] || 0) + 1;
  if (n.t === 'SEC') {
    node = figma.createSection(); parent.appendChild(node); node.name = n.n; node.resizeWithoutConstraints(n.w, n.h); node.fills = paint(n.f);
    for (const c of n.c || []) await build(c, node, false);
  } else if (n.t === 'F') {
    node = figma.createFrame(); parent.appendChild(node); node.name = n.n; node.clipsContent = !!n.clip;
    if (n.al) {
      node.layoutMode = n.al.d === 'V' ? 'VERTICAL' : 'HORIZONTAL'; node.itemSpacing = n.al.g || 0;
      const p = n.al.p || [0, 0, 0, 0]; node.paddingTop = p[0]; node.paddingRight = p[1]; node.paddingBottom = p[2]; node.paddingLeft = p[3];
      node.primaryAxisAlignItems = n.al.a || 'MIN'; node.counterAxisAlignItems = n.al.c || 'MIN';
    }
    node.resize(Math.max(n.w, 0.01), Math.max(n.h, 0.01));
    deco(node, n);
    for (const c of n.c || []) await build(c, node, !!n.al);
    if (n.al) { node.layoutSizingHorizontal = n.al.hw ? 'HUG' : 'FIXED'; node.layoutSizingVertical = n.al.hh ? 'HUG' : 'FIXED'; if (n.mh) node.minHeight = n.mh; }
  } else if (n.t === 'T') {
    node = figma.createText(); parent.appendChild(node); node.name = n.n;
    const face = n.ff ? { family: n.ff, style: font(n.fw || 400).style } : font(n.fw || 400);      // ff = 번호 글꼴(Poppins)
    if (n.ff) await figma.loadFontAsync(face);
    node.fontName = face; node.fontSize = n.z; node.characters = n.tx;
    if (n.lh) node.lineHeight = { value: n.lh, unit: 'PIXELS' };
    if (n.ls) node.letterSpacing = { value: n.ls, unit: 'PERCENT' };
    if (n.ps) node.paragraphSpacing = n.ps;
    for (const [a, b] of n.ul || []) { node.setRangeListOptions(a, b, { type: 'UNORDERED' }); node.setRangeIndentation(a, b, 1); }
    node.fills = paint(n.k || '#000000');
    for (const [a, b, st] of n.runs || []) {
      if (b <= a) continue;
      if (st.fw) node.setRangeFontName(a, b, font(st.fw));
      if (st.z) node.setRangeFontSize(a, b, st.z);
      if (st.k) node.setRangeFills(a, b, paint(st.k));
      if (st.u) node.setRangeTextDecoration(a, b, st.u === 2 ? 'STRIKETHROUGH' : 'UNDERLINE');
    }
    node.textAlignHorizontal = n.ta === 'C' ? 'CENTER' : n.ta === 'R' ? 'RIGHT' : 'LEFT';
    if (n.ar === 'H') { node.textAutoResize = 'HEIGHT'; node.resize(Math.max(n.w, 1), Math.max(node.height, 1)); }
    else node.textAutoResize = 'WIDTH_AND_HEIGHT';
  } else if (n.t === 'V') {
    node = figma.createVector(); parent.appendChild(node); node.name = n.n;
    if (n.d) node.vectorPaths = [{ windingRule: 'NONZERO', data: n.d }];
    else await node.setVectorNetworkAsync({ vertices: n.net.v.map(v => ({ x: v[0], y: v[1], cornerRadius: v[2] || 0, strokeCap: CAP[v[3]] || 'NONE', strokeJoin: 'ROUND' })), segments: n.net.g.map(g => ({ start: g[0], end: g[1] })), regions: n.net.fill ? [{ windingRule: 'NONZERO', loops: [n.net.g.map((_, i) => i)] }] : [] });
    deco(node, n);
  } else if (n.t === 'E') {
    node = figma.createEllipse(); parent.appendChild(node); node.name = n.n; node.resize(n.w, n.h); deco(node, n);
  } else if (n.t === 'S') {
    node = figma.createNodeFromSvg(n.svg); parent.appendChild(node); node.name = n.n; node.resize(n.w, n.h);
  } else if (n.t === 'I') {
    node = figma.createRectangle(); parent.appendChild(node); node.name = n.n; node.resize(n.w, n.h);
    node.fills = IMAGES[n.key] ? [{ type: 'IMAGE', imageHash: IMAGES[n.key], scaleMode: 'FIT' }] : paint('#EEEEEE');
  } else if (n.t === 'C') {
    const c = await comp(n.key);
    if (!c) { stat.C--; return n.fb ? build(n.fb, parent, flow) : null; }
    node = c.createInstance(); parent.appendChild(node); node.name = n.n;
    if (n.tx !== undefined) {
      const t = node.findAllWithCriteria({ types: ['TEXT'] })[0];
      if (t) { await figma.loadFontAsync(t.fontName); t.characters = n.tx; }
    }
    if (n.w && Math.abs(node.width - n.w) > 1) node.resize(n.w, n.h);
  }
  if (n.bk && 'insertChild' in parent) parent.insertChild(0, node);
  const loose = !flow || n.ab;
  if (flow && n.ab) node.layoutPositioning = 'ABSOLUTE';
  if (flow && !n.ab && n.fl) node.layoutSizingHorizontal = 'FILL';
  if (flow && !n.ab && n.fv) node.layoutSizingVertical = 'FILL';
  if (loose) {
    let x = n.x || 0, y = n.y || 0;
    if (n.t === 'T' && n.ar !== 'H') { if (n.ta === 'C') x += (n.w - node.width) / 2; else if (n.ta === 'R') x += n.w - node.width; y += (n.h - node.height) / 2; }
    node.x = x; node.y = y;
  }
  return node;
};

let left = AT ? AT.x : 0, top = AT ? AT.y : 0;
if (!AT) { for (const c of page.children) if (!PAYLOADS.includes(c.id)) left = Math.max(left, c.x + c.width + 400); }
const results = [];
let host = INTO ? await figma.getNodeByIdAsync(INTO) : null;
for (const id of PAYLOADS) {
  const root = await figma.getNodeByIdAsync(id);
  if (!root || root.parent?.id !== PAGE_ID) { results.push({ id, error: '전송 프레임 없음' }); continue; }
  const b64 = root.findAllWithCriteria({ types: ['TEXT'] }).filter(t => /^c\d{4}$/.test(t.name)).sort((a, b) => (a.name < b.name ? -1 : 1)).map(t => t.characters).join('');
  const bytes = figma.base64Decode(b64);
  let s = ''; for (let i = 0; i < bytes.length; i++) { const v = bytes[i]; s += v < 128 ? String.fromCharCode(v) : '%' + v.toString(16).padStart(2, '0'); }
  const data = JSON.parse(s.indexOf('%') < 0 ? s : decodeURIComponent(Array.from(bytes, v => '%' + v.toString(16).padStart(2, '0')).join('')));
  const before = { ...stat };
  for (const n of data.tree) { const inSec = data.into && host; const node = await build(inSec ? n : { ...n, x: (n.x || 0) + left, y: (n.y || 0) + top }, inSec ? host : page, false); if (n.t === 'SEC') host = node; made.push({ id: node.id, name: node.name, type: node.type, w: Math.round(node.width), h: Math.round(node.height), x: node.x, y: node.y }); }
  const count = {}; for (const k of Object.keys(stat)) count[k] = stat[k] - (before[k] || 0);
  results.push({ name: data.name, count });
  root.remove();
}
if (host && host.type === 'SECTION') { let w = 0, h = 0; for (const c of host.children) { w = Math.max(w, c.x + c.width); h = Math.max(h, c.y + c.height); } host.resizeWithoutConstraints(Math.max(w + 200, 400), Math.max(h + 200, 400)); }
return { section: host ? host.id : null, createdNodeIds: made.map(m => m.id), made, results, notes, pageChildren: page.children.length };
