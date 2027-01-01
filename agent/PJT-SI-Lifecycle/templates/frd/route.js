/* 화면 플로우(선택 사항) — 화면설계서 시트 배치와 시트 사이 연결선. 플로우맵 HTML(flowmap.js)과 Figma 전송(frd_to_figma.py)이 함께 쓴다.

   frdFlow(groups, sheets, owner, opt)
     groups  [{id, title, desc, screens: [화면ID]}]     흐름 묶음. 한 묶음 = 한 줄(opt.cols 를 넘으면 줄을 나눔)
     sheets  {화면ID: {title, h, cvs: [{l, r, kind}], sideLane, outs: [연결]}}     좌표는 모두 시트 기준
             연결 = {to, label, pass, side, cv, x, y, w, h, aL: [x, y], aR: [x, y]}
                    side 1 = 오른쪽 팝업 · 상태 안 · cv = 몇 번째 캔버스 · aL/aR = 왼쪽/오른쪽으로 나갈 때 선이 시작하는 점
     owner   {화면ID: 그 화면이 놓인 시트의 화면ID}     팝업으로 가는 연결은 팝업이 있는 시트로 본다
   결과
     {pos: {화면ID: {x, y, row}}, bands: [묶음 바탕], gap, left, width, height, lost: [도착 화면이 없는 연결],
      edges: [{from, to, label, labels, pass, starts, thin: [점 목록 …], thick: [점 목록 …], tag: {x, y, dir}}]}
     thin  = 시트 안 — 누르는 곳에서 빈 세로줄을 타고 시트 아래 끝까지 (가는 선)
     thick = 시트 밖 — 줄과 줄 사이 통로 → 도착 시트 왼쪽 (굵은 선, 첫 번째 것에 화살표)

   선은 시트를 가리지 않는다. 시트 안에서는 캔버스 가장자리의 빈 세로줄만, 시트 밖에서는 통로만 지나간다. */
window.frdFlow = function (groups, sheets, owner, opt) {
  var o = { cols: 5, left: 200, top: 420, sheetW: 3840, bandPad: 100, headH: 300, headH2: 130, bandBottom: 70,
    corridorPad: 130, corridorStep: 84, entryPad: 150, entryStep: 46, entryY: 340, entryYStep: 96, marginPad: 320, laneStep: 12 };
  var k; for (k in opt || {}) o[k] = opt[k];

  // 1) 연결 모으기 — (출발 시트, 도착 시트)마다 하나
  var edges = [], lost = [], placed = {};
  groups.forEach(function (g) { g.screens.forEach(function (id) { placed[id] = 1; }); });
  groups.forEach(function (g) { g.screens.forEach(function (id) {
    (sheets[id].outs || []).forEach(function (s) {
      var to = owner[s.to];
      if (!to || !placed[to]) { lost.push({ from: id, label: s.label, to: s.to }); return; }
      if (to === id) return;
      var e = edges.filter(function (x) { return x.from === id && x.to === to; })[0];
      if (!e) { e = { from: id, to: to, starts: [], labels: [], pass: [] }; edges.push(e); }
      e.starts.push(s);
      if (s.label && e.labels.indexOf(s.label) < 0) e.labels.push(s.label);
      if (s.pass && e.pass.indexOf(s.pass) < 0) e.pass.push(s.pass);
    });
  }); });

  // 2) 줄 나누기와 통로 · 간격 계산
  var rows = [], rowOf = {};
  groups.forEach(function (g) { for (var i = 0; i < g.screens.length; i += o.cols) rows.push({ g: g, first: i === 0, ids: g.screens.slice(i, i + o.cols) }); });
  rows.forEach(function (r, ri) { r.ids.forEach(function (id) { rowOf[id] = ri; }); });
  var through = {}, far = 0, incoming = {}, maxIn = 0;
  edges.forEach(function (e) {
    var a = rowOf[e.from], b = rowOf[e.to];
    e.far = !(b === a || b === a + 1);
    through[a] = (through[a] || 0) + 1;
    if (e.far) { e.row2 = b > a ? b - 1 : b; through[e.row2] = (through[e.row2] || 0) + 1; far++; }
    incoming[e.to] = (incoming[e.to] || 0) + 1;
  });
  for (k in incoming) maxIn = Math.max(maxIn, incoming[k]);
  var gap = edges.length ? o.entryPad + o.entryStep * maxIn + 170 : 240;
  var left = o.left + (far ? o.marginPad + o.corridorStep * far + 60 : 0);

  // 3) 시트 자리
  var y = o.top, pos = {}, bands = [], rowBottom = [], widest = 0;
  rows.forEach(function (r, ri) {
    var by = y, tall = 0;
    y += r.first ? o.headH : o.headH2;
    r.ids.forEach(function (id, ci) { pos[id] = { x: left + ci * (o.sheetW + gap), y: y, row: ri }; tall = Math.max(tall, sheets[id].h); });
    rowBottom[ri] = y + tall; widest = Math.max(widest, r.ids.length);
    bands.push({ id: r.g.id, title: r.g.title, desc: r.g.desc || '', first: r.first, x: left - o.bandPad, y: by,
      w: r.ids.length * o.sheetW + (r.ids.length - 1) * gap + o.bandPad * 2, h: y + tall + o.bandBottom - by });
    y += tall + o.bandBottom + (through[ri] ? o.corridorPad - o.bandBottom + o.corridorStep * through[ri] + 90 : 190);
  });

  // 4) 길 찾기
  var cN = {}, laneN = {}, inN = {}, mN = 0;
  function corridor(row) { var i = cN[row] = (cN[row] || 0) + 1; return rowBottom[row] + o.corridorPad + (i - 1) * o.corridorStep; }
  edges.forEach(function (e) {
    var A = pos[e.from], B = pos[e.to], SA = sheets[e.from], used = {};
    var j = inN[e.to] = (inN[e.to] || 0) + 1;
    var ex = B.x - o.entryPad - (j - 1) * o.entryStep, ey = B.y + Math.min(o.entryY + (j - 1) * o.entryYStep, sheets[e.to].h - 60);
    var yc = corridor(A.row), bottom = A.y + SA.h;
    var drops = e.starts.map(function (s) {
      var cv = SA.cvs[s.cv] || SA.cvs[0] || { l: 0, r: o.sheetW, kind: 'pc' }, key, x, a;
      if (s.side) key = 'S';
      else key = s.cv + (cv.kind === 'pc' && s.x + s.w / 2 < (cv.l + cv.r) / 2 ? 'L' : 'R');
      if (!(key in used)) { var lk = e.from + '/' + key; used[key] = laneN[lk] = (laneN[lk] || 0) + 1; }
      var i = used[key] - 1;
      if (s.side) { x = SA.sideLane - 9 * i; a = s.aR; }
      else if (key.slice(-1) === 'L') { x = cv.l - 22 - o.laneStep * i; a = s.aL; }
      else { x = cv.kind === 'pc' ? cv.r - 14 - o.laneStep * i : cv.r + 12 + o.laneStep * i; a = s.aR; }
      return { p: [A.x + a[0], A.y + a[1]], lx: A.x + x };
    });
    var lx = drops[0].lx, seen = {};
    e.thin = drops.map(function (d) { return Math.abs(d.p[0] - d.lx) < 1 ? [d.p, [d.lx, bottom]] : [d.p, [d.lx, d.p[1]], [d.lx, bottom]]; });
    var main = [[lx, bottom], [lx, yc]], dir;
    if (!e.far) { main.push([ex, yc]); dir = ex >= lx ? 1 : -1; }
    else { var mx = left - o.marginPad - mN * o.corridorStep; mN++; var y2 = corridor(e.row2); main.push([mx, yc], [mx, y2], [ex, y2]); dir = -1; }
    main.push([ex, ey], [B.x - 6, ey]);
    e.thick = [main]; seen[lx] = 1;
    drops.forEach(function (d) { if (!seen[d.lx]) { seen[d.lx] = 1; e.thick.push([[d.lx, bottom], [d.lx, yc], [lx, yc]]); } });
    e.tag = { x: lx + dir * 60, y: yc, dir: dir };
    e.label = (e.labels.join(' · ') || '이동') + ' → ' + sheets[e.to].title;
    e.starts = e.starts.map(function (s) { return { label: s.label, pass: s.pass || '', side: s.side, x: s.x, y: s.y, w: s.w, h: s.h }; });
    delete e.far; delete e.row2;
  });
  return { pos: pos, bands: bands, gap: gap, left: left, edges: edges, lost: lost,
    width: left + widest * o.sheetW + (widest - 1) * gap + 260, height: y + 200 };
};

/* 번호 알약의 자리 — frd.css 의 .mk[data-no]::before 와 같은 계산. base = 기준 사각형, k = 1 / 화면 확대율 */
window.frdBadge = function (m, base, k) {
  k = k || 1;
  var r = m.getBoundingClientRect(), x = (r.left - base.left) * k, y = (r.top - base.top) * k, W = r.width * k, H = r.height * k;
  var no = m.getAttribute('data-no') || '', at = m.getAttribute('data-at') || 'l';
  var w = parseFloat(getComputedStyle(m, '::before').width) || (no.indexOf('-') > 0 ? 26 + 16 * no.length : 70);
  var q = { l: [x - 24 - w, y - 9], tl: [x - 44, y - 34], tr: [x + W + 44 - w, y - 34], r: [x + W + 24, y - 9], t: [x - 9, y - 68], b: [x + W / 2 - w / 2, y + H + 18] }[at];
  if (!q) { at = 'l'; q = [x - 24 - w, y - 9]; }
  return { x: q[0], y: q[1], w: w, h: 50, at: at };
};

/* 와이어 한 장의 화면 사이 연결(data-link) · 캔버스 자리 · 오른쪽 세로줄 — 좌표는 base 기준 */
window.frdOuts = function (wf, base, k) {
  k = k || 1;
  var R = function (v) { return Math.round(v * 100) / 100; };
  var cvEls = [].slice.call(wf.querySelectorAll('.cv'));
  var cvs = cvEls.map(function (c) { var r = c.getBoundingClientRect(); return { l: R((r.left - base.left) * k), r: R((r.right - base.left) * k), kind: c.classList.contains('mo') ? 'mo' : 'pc' }; });
  var outs = [].map.call(wf.querySelectorAll('[data-link]'), function (a) {
    var r = a.getBoundingClientRect(), pad = a.classList.contains('mk') ? 9 : 0;
    var x = (r.left - base.left) * k - pad, y = (r.top - base.top) * k - pad, w = r.width * k + pad * 2, h = r.height * k + pad * 2, cy = y + h / 2;
    var o = { to: a.getAttribute('data-link'), label: a.getAttribute('data-label') || a.textContent.trim().replace(/\s+/g, ' ').slice(0, 24), pass: a.getAttribute('data-pass') || '',
      side: a.closest('.side') ? 1 : 0, cv: Math.max(0, cvEls.indexOf(a.closest('.cv'))), x: R(x), y: R(y), w: R(w), h: R(h), aL: [R(x), R(cy)], aR: [R(x + w), R(cy)] };
    if (a.classList.contains('mk') && a.hasAttribute('data-no')) {
      var b = window.frdBadge(a, base, k);
      if (b.at === 'l') o.aL = [R(b.x), R(b.y + 25)];
      if (b.at === 'r') o.aR = [R(b.x + b.w), R(b.y + 25)];
    }
    return o;
  });
  var wr = wf.getBoundingClientRect();
  return { outs: outs, cvs: cvs, sideLane: R((wr.right - base.left) * k - 15) };
};

/* 꺾인 점 목록 → 모서리를 둥글린 SVG path */
window.frdPath = function (pts, radius) {
  var d = 'M' + pts[0][0] + ' ' + pts[0][1];
  for (var k = 1; k < pts.length; k++) {
    var q = pts[k], p = pts[k - 1], n = pts[k + 1];
    if (!n) { d += ' L' + q[0] + ' ' + q[1]; break; }
    var l1 = Math.abs(q[0] - p[0]) + Math.abs(q[1] - p[1]), l2 = Math.abs(n[0] - q[0]) + Math.abs(n[1] - q[1]);
    if (!l1 || !l2) continue;
    var r = Math.min(radius, l1 / 2, l2 / 2);
    d += ' L' + (q[0] - (q[0] - p[0]) / l1 * r) + ' ' + (q[1] - (q[1] - p[1]) / l1 * r) + ' Q' + q[0] + ' ' + q[1] + ' ' + (q[0] + (n[0] - q[0]) / l2 * r) + ' ' + (q[1] + (n[1] - q[1]) / l2 * r);
  }
  return d;
};
