/* 화면설계서(FRD) 보기 — 이미지 자리 X 표시 · 트리거 연결선 · 화면 맞춤 */
/*link*/
window.frdLink = function (a, b, base, i) {
  /* 트리거 요소 a 에서 대상 b 의 왼쪽 위(주제 알약 높이)까지 직각으로 꺾는 선 */
  var ra = a.getBoundingClientRect(), rb = b.getBoundingClientRect(), from = a.getAttribute('data-from') || 'r';
  var x1 = (from === 'b' ? ra.left + ra.width / 2 : ra.right + 9) - base.left, y1 = (from === 'b' ? ra.bottom + 9 : ra.top + ra.height / 2) - base.top;
  var x2 = rb.left - base.left - 10, y2 = rb.top - base.top + Math.min(32, rb.height / 2), mx = x2 - 72 + (i % 2) * 10, pts;
  if (Math.abs(y1 - y2) < 2 && from !== 'b') pts = [[x1, y2], [x2, y2]];
  else if (from === 'b') pts = y2 > y1 + 20 ? [[x1, y1], [x1, y2], [x2, y2]] : [[x1, y1], [x1, y1 + 24], [mx, y1 + 24], [mx, y2], [x2, y2]];
  else pts = [[x1, y1], [mx, y1], [mx, y2], [x2, y2]];
  var d = 'M' + pts[0][0] + ' ' + pts[0][1];
  for (var k = 1; k < pts.length; k++) {
    var q = pts[k], o = pts[k - 1], n = pts[k + 1];
    if (!n) { d += ' L' + q[0] + ' ' + q[1]; break; }
    var l1 = Math.abs(q[0] - o[0]) + Math.abs(q[1] - o[1]), l2 = Math.abs(n[0] - q[0]) + Math.abs(n[1] - q[1]), r = Math.min(20, l1 / 2, l2 / 2);
    var ax = q[0] - (q[0] - o[0]) / l1 * r, ay = q[1] - (q[1] - o[1]) / l1 * r, bx = q[0] + (n[0] - q[0]) / l2 * r, by = q[1] + (n[1] - q[1]) / l2 * r;
    d += ' L' + ax + ' ' + ay + ' Q' + q[0] + ' ' + q[1] + ' ' + bx + ' ' + by;
  }
  return { pts: pts, d: d, x1: x1, y1: y1, x2: x2, y2: y2 };
};
/*link-end*/
(function () {
  var NS = 'http://www.w3.org/2000/svg';
  function el(n, a) { var e = document.createElementNS(NS, n); for (var k in a) e.setAttribute(k, a[k]); return e; }
  // 이미지 자리 X
  [].forEach.call(document.querySelectorAll('.img'), function (d) {
    var w = d.clientWidth, h = d.clientHeight; if (!w || !h) return;
    var s = el('svg', { viewBox: '0 0 ' + w + ' ' + h });
    s.appendChild(el('path', { d: 'M0 0 L' + w + ' ' + h + ' M' + w + ' 0 L0 ' + h, stroke: '#060606', 'stroke-width': 1, fill: 'none' }));
    d.insertBefore(s, d.firstChild);
  });
  // 트리거 → 팝업 · 상태 연결선: data-go="#대상" (data-from="b" 면 아래에서 출발). 글꼴이 다 온 뒤 잰다
  function links() { [].forEach.call(document.querySelectorAll('.wf'), function (wf) {
    var go = wf.querySelectorAll('[data-go]'); if (!go.length) return;
    var base = wf.getBoundingClientRect(), svg = el('svg', { 'class': 'links', width: 1, height: 1 });
    [].forEach.call(go, function (a, i) {
      var b = wf.querySelector(a.getAttribute('data-go')); if (!b) return;
      var p = window.frdLink(a, b, base, i);
      svg.appendChild(el('path', { d: p.d }));
      svg.appendChild(el('path', { d: 'M' + (p.x2 - 14) + ' ' + (p.y2 - 9) + ' L' + p.x2 + ' ' + p.y2 + ' L' + (p.x2 - 14) + ' ' + (p.y2 + 9) }));
      svg.appendChild(el('circle', { cx: p.x1, cy: p.y1, r: 6 }));
    });
    wf.appendChild(svg);
  }); }
  // 화면 사이 연결 — 누르면 그 시트로 (플로우맵에서는 flowmap.js 가 맡는다)
  if (!window.frdMap) [].forEach.call(document.querySelectorAll('.frd [data-link]'), function (a) {
    a.title = (a.getAttribute('data-label') || a.textContent.trim().replace(/\s+/g, ' ').slice(0, 30)) + ' → ' + a.getAttribute('data-link');
    a.addEventListener('click', function (ev) { ev.stopPropagation(); location.href = a.getAttribute('data-link') + '.html'; });
  });
  // 화면 맞춤
  var frd = document.querySelector('.frd'), fit = document.getElementById('fit');
  function ready() {
    links();
    if (!frd || !fit) return;
    var on = true, set = function () { frd.style.zoom = on ? Math.min(1, window.innerWidth / 3840) : 1; document.body.style.minWidth = on ? '0' : ''; fit.textContent = on ? '100%로 보기' : '화면에 맞추기'; };
    fit.onclick = function () { on = !on; set(); };
    window.addEventListener('resize', set); set();
  }
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(ready); else ready();
})();
