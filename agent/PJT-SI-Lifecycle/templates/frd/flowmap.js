/* 화면 플로우맵(선택 사항 · build_frd.py --screen-flow) — 시트를 흐름 묶음별로 늘어놓고 화면 사이 연결(data-link)을 그린다.
   배치 · 길 찾기는 route.js(frdFlow), 시트 안의 번호 · 연결선은 frd.js 가 그린다. */
(function () {
  var D = window.FRD, NS = 'http://www.w3.org/2000/svg';
  var view = document.getElementById('view'), stage = document.getElementById('stage'), svg = document.getElementById('flows');
  var list = document.getElementById('list'), info = document.getElementById('info');
  var S = { k: 1, x: 0, y: 0 }, F = null, els = {}, picked = {}, dragged = false;

  function sv(n, a, p) { var e = document.createElementNS(NS, n); for (var k in a) e.setAttribute(k, a[k]); if (p) p.appendChild(e); return e; }
  function ht(tag, cls, text, p) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; if (p) p.appendChild(e); return e; }
  function name(id) { return id + ' ' + D.info[id].title; }

  // ── 보기 ──────────────────────────────────────────────────────────
  function apply() {
    stage.style.transform = 'translate(' + S.x + 'px,' + S.y + 'px) scale(' + S.k + ')'; document.getElementById('zoom').textContent = Math.round(S.k * 100) + '%';
    svg.style.setProperty('--thick', Math.max(6, 2.2 / S.k)); svg.style.setProperty('--thin', Math.max(3, 1.1 / S.k));   // 멀리서 봐도 선이 보이게
  }
  function fit(b) {
    var w = view.clientWidth, h = view.clientHeight, pad = 48;
    S.k = Math.max(0.02, Math.min((w - pad * 2) / b.w, (h - pad * 2) / b.h, 1));
    S.x = (w - b.w * S.k) / 2 - b.x * S.k; S.y = (h - b.h * S.k) / 2 - b.y * S.k; apply();
  }
  function all() { fit({ x: 0, y: 0, w: F.width, h: F.height }); }
  function boxOf(id) { var p = F.pos[id]; return { x: p.x - 140, y: p.y - 200, w: 3840 + 280, h: els[id].offsetHeight + 400 }; }
  function zoomBy(f, cx, cy) {
    var k = Math.max(0.02, Math.min(2, S.k * f));
    cx = cx == null ? view.clientWidth / 2 : cx; cy = cy == null ? view.clientHeight / 2 : cy;
    S.x = cx - (cx - S.x) * k / S.k; S.y = cy - (cy - S.y) * k / S.k; S.k = k; apply();
  }

  // ── 그리기 ────────────────────────────────────────────────────────
  function drawEdge(e, i) {
    var g = sv('g', { 'class': 'edge', 'data-i': i }, svg);
    sv('title', {}, g).textContent = e.label;
    e.thick.forEach(function (pts) { sv('path', { 'class': 'hit', d: window.frdPath(pts, 36) }, g); });
    e.thin.forEach(function (pts) { sv('path', { 'class': 'hit', d: window.frdPath(pts, 16) }, g); sv('path', { 'class': 'thin', d: window.frdPath(pts, 16) }, g); });
    e.thick.forEach(function (pts) { sv('path', { 'class': 'thick', d: window.frdPath(pts, 36) }, g); });
    e.thin.forEach(function (pts) { sv('circle', { 'class': 'dot', cx: pts[0][0], cy: pts[0][1], r: 7 }, g); });
    var end = e.thick[0][e.thick[0].length - 1];
    sv('path', { 'class': 'head', d: 'M' + (end[0] - 24) + ' ' + (end[1] - 18) + ' L' + end[0] + ' ' + end[1] + ' L' + (end[0] - 24) + ' ' + (end[1] + 18) }, g);
    var tag = sv('g', { 'class': 'tag' }, g), rect = sv('rect', { rx: 32, height: 64 }, tag), text = sv('text', { 'dominant-baseline': 'central' }, tag);
    text.textContent = e.label;
    var w = text.getComputedTextLength() + 64, x = e.tag.dir > 0 ? e.tag.x : e.tag.x - w;
    rect.setAttribute('x', x); rect.setAttribute('y', e.tag.y - 32); rect.setAttribute('width', w);
    text.setAttribute('x', x + 32); text.setAttribute('y', e.tag.y);
    g.addEventListener('click', function (ev) { ev.stopPropagation(); if (!dragged) pickEdge(i); });
  }

  function build() {
    var sheets = {};
    [].forEach.call(stage.querySelectorAll('.fm-sheet'), function (a) {
      var id = a.getAttribute('data-id'), frd = a.querySelector('.frd'), o = window.frdOuts(a.querySelector('.wf'), frd.getBoundingClientRect(), 1);
      els[id] = a; sheets[id] = { title: D.info[id].title, h: frd.offsetHeight, cvs: o.cvs, sideLane: o.sideLane, outs: o.outs };
    });
    F = window.frdFlow(D.groups, sheets, D.owner, {});
    stage.style.width = F.width + 'px'; stage.style.height = F.height + 'px';
    svg.setAttribute('width', F.width); svg.setAttribute('height', F.height);
    F.bands.forEach(function (b) {
      var d = ht('div', 'fm-band');
      d.style.cssText = 'left:' + b.x + 'px;top:' + b.y + 'px;width:' + b.w + 'px;height:' + b.h + 'px';
      if (b.first) { ht('b', '', b.id + '  ' + b.title, d); if (b.desc) ht('span', '', b.desc, d); }
      stage.insertBefore(d, stage.firstChild);
    });
    Object.keys(F.pos).forEach(function (id) {
      els[id].style.left = F.pos[id].x + 'px'; els[id].style.top = F.pos[id].y + 'px';
      var n = ht('div', 'fm-name', name(id), stage); n.style.left = F.pos[id].x + 'px'; n.style.top = (F.pos[id].y - 96) + 'px';
    });
    F.edges.forEach(drawEdge);
    D.groups.forEach(function (g) {
      ht('h2', '', g.id + '  ' + g.title, list);
      g.screens.forEach(function (id) {
        var b = ht('button', '', D.info[id].title, list); b.type = 'button'; b.setAttribute('data-id', id); ht('small', '', id, b);
        b.addEventListener('click', function () { pickSheet(id, true); });
      });
    });
    document.getElementById('count').textContent = '화면 ' + Object.keys(F.pos).length + ' · 연결 ' + F.edges.length + ' · 흐름 묶음 ' + D.groups.length;
    all();
    var want = decodeURIComponent(location.hash.slice(1));
    if (F.pos[want]) pickSheet(want, true); else home();
  }

  // ── 고르기 · 정보 ─────────────────────────────────────────────────
  function mark() {
    svg.classList.toggle('dim', picked.edge != null);
    [].forEach.call(svg.querySelectorAll('.hot'), function (n) { n.parentNode.removeChild(n); });
    [].forEach.call(svg.querySelectorAll('.edge'), function (g) { g.classList.toggle('on', +g.getAttribute('data-i') === picked.edge); });
    Object.keys(els).forEach(function (id) { els[id].classList.toggle('on', id === picked.sheet); });
    [].forEach.call(list.querySelectorAll('button'), function (b) { b.classList.toggle('on', b.getAttribute('data-id') === picked.sheet); });
    info.textContent = '';
  }
  function acts(items) {
    var d = ht('div', 'acts', null, info);
    items.forEach(function (it) {
      var b = ht(it.href ? 'a' : 'button', it.main ? 'main' : '', it.text, d);
      if (it.href) b.href = it.href; else { b.type = 'button'; b.addEventListener('click', it.run); }
    });
  }
  function edgeList(title, idx) {
    if (!idx.length) return;
    ht('h3', '', title + ' ' + idx.length, info);
    var ul = ht('ul', '', null, info);
    idx.forEach(function (i) {
      var e = F.edges[i], b = ht('button', '', e.labels.join(' · ') || '이동', ht('li', '', null, ul)); b.type = 'button';
      ht('small', '', D.info[e.from].title + ' → ' + D.info[e.to].title, b);
      b.addEventListener('click', function () { pickEdge(i); });
    });
  }
  function home() {
    picked = {}; mark();
    ht('p', 'eye', '화면 플로우맵', info); ht('h2', '', D.project, info);
    ht('p', '', '화면설계서 시트를 흐름 묶음별로 늘어놓고, 누르는 곳에서 다음 화면까지를 선으로 이은 지도', info);
    var dl = ht('dl', '', null, info);
    [['화면', Object.keys(F.pos).length + '장'], ['연결', F.edges.length + '개'], ['흐름 묶음', D.groups.length + '개']].forEach(function (r) { ht('dt', '', r[0], dl); ht('dd', '', r[1], dl); });
    ht('h3', '', '보는 법', info);
    ['굵은 선 = 화면에서 화면으로 가는 길, 이름표 = 누르는 곳 → 도착 화면', '가는 선 = 시트 안에서 누르는 곳까지', '연결선이나 누르는 곳을 선택하면 출발 · 도착 · 넘기는 값 표시', '화면을 두 번 누르면 그 시트 파일 열기'].forEach(function (t) { ht('p', '', '· ' + t, info); });
    if (F.lost.length) {
      ht('h3', '', '도착 화면이 이 문서에 없는 연결 ' + F.lost.length, info);
      F.lost.forEach(function (l) { ht('p', '', D.info[l.from].title + ' 「' + l.label + '」 → ' + l.to, info); });
    }
  }
  function pickSheet(id, move) {
    picked = { sheet: id }; mark();
    var m = D.info[id];
    ht('p', 'eye', m.channel + ' · ' + m.path, info); ht('h2', '', name(id), info);
    if (m.purpose) ht('p', '', m.purpose, info);
    acts([{ text: '시트 열기', href: id + '.html', main: 1 }, { text: '이 화면으로', run: function () { fit(boxOf(id)); } }]);
    var out = [], inn = [];
    F.edges.forEach(function (e, i) { if (e.from === id) out.push(i); if (e.to === id) inn.push(i); });
    edgeList('나가는 연결', out); edgeList('들어오는 연결', inn);
    if (m.subs.length) { ht('h3', '', '함께 있는 화면 ' + m.subs.length, info); m.subs.forEach(function (t) { ht('p', '', t, info); }); }
    if (move) fit(boxOf(id));
  }
  function pickEdge(i) {
    var e = F.edges[i], a = F.pos[e.from], g = svg.querySelector('.edge[data-i="' + i + '"]');
    picked = { edge: i }; mark();
    e.starts.forEach(function (s) { sv('rect', { 'class': 'hot', x: a.x + s.x - 8, y: a.y + s.y - 8, width: s.w + 16, height: s.h + 16, rx: 10 }, g); });
    ht('p', 'eye', '연결', info); ht('h2', '', D.info[e.from].title + ' → ' + D.info[e.to].title, info);
    var dl = ht('dl', '', null, info);
    [['출발', name(e.from)], ['누르는 곳', e.starts.map(function (s) { return '「' + s.label + '」' + (s.side ? ' (팝업 · 상태 안)' : ''); }).join(', ')],
      ['도착', name(e.to)], ['넘기는 값', e.pass.join(', ') || '-']].forEach(function (r) { ht('dt', '', r[0], dl); ht('dd', '', r[1], dl); });
    acts([{ text: '출발 화면 보기', main: 1, run: function () { fit(boxOf(e.from)); } }, { text: '도착 화면 보기', run: function () { fit(boxOf(e.to)); } }]);
    var back = [];
    F.edges.forEach(function (x, j) { if (x.from === e.to && x.to === e.from) back.push(j); });
    edgeList('돌아오는 연결', back);
  }

  // ── 조작 ──────────────────────────────────────────────────────────
  stage.addEventListener('click', function (ev) {
    if (dragged) return;
    var sheet = ev.target.closest('.fm-sheet'), a = ev.target.closest('.ds a[href$=".html"]'), link = ev.target.closest('[data-link]');
    if (a) { ev.preventDefault(); var to = a.getAttribute('href').replace(/\.html$/, ''); if (F.pos[to]) pickSheet(to, true); return; }
    if (!sheet) return;
    ev.stopPropagation();
    var id = sheet.getAttribute('data-id'), i = -1;
    if (link) F.edges.forEach(function (e, j) { if (e.from === id && e.to === D.owner[link.getAttribute('data-link')]) i = j; });
    if (i >= 0) pickEdge(i); else pickSheet(id, false);
  });
  stage.addEventListener('dblclick', function (ev) { var s = ev.target.closest('.fm-sheet'); if (s) window.open(s.getAttribute('data-id') + '.html', '_blank'); });
  view.addEventListener('click', function () { if (!dragged) home(); });
  view.addEventListener('wheel', function (ev) {
    ev.preventDefault();
    var r = view.getBoundingClientRect();
    if (ev.ctrlKey || ev.metaKey) zoomBy(Math.exp(-ev.deltaY * 0.0024), ev.clientX - r.left, ev.clientY - r.top);
    else { S.x -= ev.deltaX; S.y -= ev.deltaY; apply(); }
  }, { passive: false });
  view.addEventListener('pointerdown', function (ev) {
    if (ev.button) return;
    var x0 = ev.clientX, y0 = ev.clientY, sx = S.x, sy = S.y;
    dragged = false;
    function move(e) {
      if (!dragged && Math.abs(e.clientX - x0) + Math.abs(e.clientY - y0) < 5) return;
      dragged = true; view.classList.add('drag'); S.x = sx + e.clientX - x0; S.y = sy + e.clientY - y0; apply();
    }
    function up() { window.removeEventListener('pointermove', move); window.removeEventListener('pointerup', up); view.classList.remove('drag'); }
    window.addEventListener('pointermove', move); window.addEventListener('pointerup', up);
  });
  document.addEventListener('keydown', function (ev) {
    if (ev.ctrlKey || ev.metaKey || ev.altKey || /INPUT|TEXTAREA/.test(ev.target.tagName)) return;
    if (ev.key === '1') all();
    else if (ev.key === '2') { var id = picked.sheet || (picked.edge != null ? F.edges[picked.edge].from : null); if (id) fit(boxOf(id)); }
    else if (ev.key === 'Escape') home();
    else if (ev.key === '+' || ev.key === '=') zoomBy(1.25);
    else if (ev.key === '-') zoomBy(0.8);
  });
  document.getElementById('all').addEventListener('click', all);
  document.getElementById('in').addEventListener('click', function () { zoomBy(1.25); });
  document.getElementById('out').addEventListener('click', function () { zoomBy(0.8); });
  document.getElementById('lines').addEventListener('click', function () {
    var on = this.getAttribute('aria-pressed') !== 'true';
    this.setAttribute('aria-pressed', on); document.body.classList.toggle('nolines', !on);
  });

  if (document.fonts && document.fonts.ready) document.fonts.ready.then(build); else build();
})();
