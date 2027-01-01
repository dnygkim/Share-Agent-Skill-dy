(function () {
'use strict';
var D = document, doc = D.getElementById('doc');
if (!doc) return;
D.body.classList.add('trace');

var TYPE = { req: '요구사항', scr: '화면', sub: '소절', row: '기능 행', blk: '블록', rec: '목록 항목', pol: '정책', cf: '공통 기능',
  term: '용어', ent: '엔티티', ph: 'Phase', item: '01 항목', test: '테스트 시나리오', act: '액션 아이템', loc: '문서 위치' };
var GROUP = { req: '요구사항', scr: '화면', sub: '화면', row: '기능 행', pol: '정책·공통 기능', cf: '정책·공통 기능', term: '정책·공통 기능',
  ent: '엔티티', ph: 'Phase', blk: '이슈·결정', rec: '이슈·결정', item: '이슈·결정', test: '그 밖의 위치', act: '그 밖의 위치', loc: '그 밖의 위치' };
var GORDER = ['요구사항', '화면', '기능 행', '정책·공통 기능', '엔티티', '이슈·결정', '그 밖의 위치'];
var CFG = window.PRD_CFG || {};
var QL = CFG.qLabel || '고객 확인', PL = CFG.proposal || '제안';
var SCR = CFG.scr || '[A-Z]\\d{5}';
var KN = { A: '가정', Q: '미결(' + QL + ')', N: '내부 정의 필요', M: '어긋남', X: '메모' };
var MAINF = { A: ['가정'], S: ['소절'], Q: ['확인할 내용'], N: ['정할 내용'], M: ['내용'] };
var KINDNAME = { '근거': '근거', '언급': '언급', '추정': '추정', '확정': '확정', '데이터': '데이터', '같은 항목': '같은 항목', '하위': '하위 연결' };

var nodes = new Map(), order = [], locSeq = 0;
function txt(el) { return (el && el.textContent || '').replace(/\s+/g, ' ').trim(); }
function cut(s, n) { s = s || ''; return s.length > n ? s.slice(0, n - 1) + '…' : s; }
function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
function cell(el, i) { var c = el.children[i]; return c ? txt(c) : ''; }
function field(el, f) { var s = el.querySelector('[data-f="' + f + '"]'); return s ? txt(s) : ''; }

function addNode(el, id, t) {
  var n = { id: id, t: t, el: el, title: '', parent: null, kids: [], out: new Map(), inn: new Map(), idx: order.length };
  nodes.set(id, n); order.push(n); el.__node = n; return n;
}
function titleOf(n) {
  var el = n.el;
  switch (n.t) {
    case 'req': return cell(el, 4);
    case 'scr': return el.dataset.name || '';
    case 'sub': return txt(el.querySelector('h4'));
    case 'row': return cut(cell(el, 0), 48);
    case 'blk': return cut(txt(el).replace(/^⚠️\s*/, ''), 70);
    case 'rec': return cut((MAINF[el.dataset.k] || []).map(function (f) { return field(el, f); }).join(' · '), 70);
    case 'pol': return cell(el, 1);
    case 'cf': return cut((el.children[1] ? el.children[1].innerHTML.split('<br>')[0] : '').replace(/<[^>]+>/g, ''), 48);
    case 'term': return cell(el, 2);
    case 'ent': case 'ph': return el.dataset.name || '';
    case 'item': case 'test': return cut(cell(el, 1), 60);
    case 'act': return cut(cell(el, 3), 60);
  }
  return '';
}

Array.prototype.forEach.call(doc.querySelectorAll('[data-t]'), function (el) { if (el.id) addNode(el, el.id, el.dataset.t); });
order.forEach(function (n) {
  n.title = titleOf(n);
  var p = n.el.parentElement && n.el.parentElement.closest('[data-t]');
  if (p && p.__node) { n.parent = p.__node; p.__node.kids.push(n); }
});
order.forEach(function (n) { if (n.t === 'rec' && n.el.dataset.k === 'A') n.el.dataset.no = String(parseInt(n.id.slice(2), 10)); });
function screenOf(n) { while (n && n.t !== 'scr') n = n.parent; return n; }
function subOf(n) { while (n && n.t !== 'sub') n = n.parent; return n; }
var screens = order.filter(function (n) { return n.t === 'scr'; });

function link(a, b, kind) {
  if (!a || !b || a === b) return;
  if (!a.out.has(b.id)) a.out.set(b.id, kind);
  if (!b.inn.has(a.id)) b.inn.set(a.id, kind);
}
var RX = new RegExp('(?<![A-Za-z0-9-])(' + (CFG.rx || 'REQ-(?:[A-Z][A-Z0-9]{1,3}-)?\\d{3}|POL-[A-Z]{2,4}-\\d{2}|CF-[A-Z][A-Z0-9]{1,3}-(?:\\d{2}|EX)|[A-Z]\\d{5}(?:~[A-Z]\\d{5})?|[SMQN]-\\d{3}|[DRI]-\\d{2}|P-\\d|ACT-\\d{2}') + ')(?![A-Za-z0-9])', 'g');
var SCRX = new RegExp(SCR, 'g');
var broken = new Map();
function resolve(m) {
  if (m.indexOf('~') > 0) {
    var a = m.slice(0, m.indexOf('~')), b = m.slice(m.indexOf('~') + 1), pre = a.replace(/\d+[A-Z]?\d*$/, '');
    var r = screens.filter(function (s) { var x = s.id; return x.length === a.length && x.indexOf(pre) === 0 && x >= a && x <= b; }).map(function (s) { return s.id; });
    return r.length ? r : null;
  }
  return nodes.has(m) ? [m] : null;
}
function locTitle(el) {
  var art = el.closest('section.sec'); if (!art) return '';
  var hs = art.querySelectorAll('.body h2,.body h3,.body h4'), last = null;
  for (var i = 0; i < hs.length; i++) { if (hs[i].compareDocumentPosition(el) & Node.DOCUMENT_POSITION_FOLLOWING) last = hs[i]; else break; }
  return (art.dataset.title || '') + (last ? ' › ' + txt(last) : '');
}
function ownerOf(el) {
  var o = el.closest('[data-t]');
  if (o && o.__node) return o.__node;
  var b = el.closest('tr,li,p,blockquote,pre,h1,h2,h3,h4,h5,h6');
  if (!b || !doc.contains(b)) return null;
  if (!b.__node) {
    var n = addNode(b, 'L' + (++locSeq), 'loc'); b.classList.add('loc');
    n.title = cut(txt(b), 70); n.lazyPath = true;
  }
  return b.__node;
}
var texts = [], tw = D.createTreeWalker(doc, NodeFilter.SHOW_TEXT, null);
while (tw.nextNode()) {
  var tn = tw.currentNode, pe = tn.parentElement;
  if (!pe || pe.closest('a,script,style,#GUIDE,#list,#check,.sec-head')) continue;
  RX.lastIndex = 0;
  if (RX.test(tn.data)) texts.push(tn);
}
texts.forEach(function (tn) {
  var owner = ownerOf(tn.parentElement), s = tn.data, frag = D.createDocumentFragment(), pos = 0, m, hist = !!tn.parentElement.closest('#history, table.hist');
  RX.lastIndex = 0;
  while ((m = RX.exec(s))) {
    if (m.index > pos) frag.appendChild(D.createTextNode(s.slice(pos, m.index)));
    var ids = resolve(m[0]);
    if (!ids && hist) { frag.appendChild(D.createTextNode(m[0])); pos = m.index + m[0].length; continue; }
    var a = D.createElement('a'); a.className = 'ref id'; a.textContent = m[0]; a.href = '#' + m[0].split('~')[0];
    if (!ids) { a.classList.add('broken'); broken.set(m[0], (broken.get(m[0]) || []).concat([owner])); }
    else { a.dataset.ref = ids[0]; if (ids.length > 1) a.dataset.refs = ids.join(' ');
      ids.forEach(function (id) { var t = nodes.get(id); link(owner, t, t.t === 'req' ? '근거' : '언급'); }); }
    frag.appendChild(a); pos = m.index + m[0].length;
  }
  if (pos < s.length) frag.appendChild(D.createTextNode(s.slice(pos)));
  tn.parentNode.replaceChild(frag, tn);
});
order.forEach(function (n) {
  ['est', 'link'].forEach(function (k) {
    var v = n.el.dataset[k]; if (!v) return;
    v.split(/\s+/).forEach(function (id) { var t = nodes.get(id); if (t) link(n, t, k === 'est' ? '추정' : '확정'); else if (id) broken.set(id, (broken.get(id) || []).concat([n])); });
  });
  if (n.t === 'rec' && n.el.dataset.blk) link(n, nodes.get(n.el.dataset.blk), '같은 항목');
});
var entNames = [];
order.filter(function (n) { return n.t === 'ent'; }).forEach(function (n) {
  var names = (n.el.dataset.name || '').split(/\s·\s|,\s/).map(function (x) { return x.replace(/\(.*?\)/g, '').replace(new RegExp('(?:' + SCR + ').*'), '').trim(); });
  Array.prototype.forEach.call(n.el.querySelectorAll('table'), function (t) {
    var th = t.querySelector('th'); if (!th || txt(th) !== '엔티티') return;
    Array.prototype.forEach.call(t.querySelectorAll('tbody tr'), function (tr) { names.push(cell(tr, 0)); });
  });
  names.forEach(function (x) { if (x && x.length >= 2 && !/묶음|조회|화면|그 밖의|ODS 생성|참조/.test(x)) entNames.push([x, n]); });
});
entNames.sort(function (a, b) { return b[0].length - a[0].length; });
function entMatch(s) {
  var hit = new Set();
  entNames.forEach(function (p) { var i = s.indexOf(p[0]); if (i >= 0) { hit.add(p[1]); s = s.slice(0, i) + ' '.repeat(p[0].length) + s.slice(i + p[0].length); } });
  return hit;
}
screens.forEach(function (s) {
  var tr = s.el.querySelector('tr[data-f="생성·변경 데이터"]');
  if (tr) entMatch(cell(tr, 1)).forEach(function (e) { link(s, e, '데이터'); });
});
Array.prototype.forEach.call(doc.querySelectorAll('section.sec[data-kind="data"] table'), function (t) {
  var hs = Array.prototype.map.call(t.querySelectorAll('th'), txt);
  if (hs[0] !== '엔티티' || hs[2] !== '화면') return;
  Array.prototype.forEach.call(t.querySelectorAll('tbody tr'), function (tr) {
    var es = entMatch(cell(tr, 0));
    (cell(tr, 2).match(SCRX) || []).forEach(function (sid) { (resolve(sid) || []).forEach(function (id) { es.forEach(function (e) { link(e, nodes.get(id), '데이터'); }); }); });
  });
});


function stackTable(t) {
  var ths = Array.prototype.map.call(t.querySelectorAll('thead th'), txt);
  if (ths.length < 2) return;
  t.classList.add('stack');
  Array.prototype.forEach.call(t.querySelectorAll('tbody tr'), function (tr) {
    var col = 0;
    Array.prototype.forEach.call(tr.children, function (td) {
      if (td.tagName === 'TD' && ths[col] !== undefined) td.dataset.label = ths[col];
      col += parseInt(td.getAttribute('colspan') || '1', 10);
    });
  });
}
function wrapTables(root) {
  Array.prototype.forEach.call(root.querySelectorAll('table'), function (t) {
    if (!t.parentElement.classList.contains('tbl')) {
      var w = D.createElement('div'); w.className = 'tbl'; t.parentNode.insertBefore(w, t); w.appendChild(t);
    }
    if (!t.classList.contains('stack')) stackTable(t);
  });
}
var reviews = [];
Array.prototype.forEach.call(doc.querySelectorAll('[data-review]'), function (el) {
  var f = D.createElement('span'); f.className = 'badge b-risk'; f.textContent = '영향 확인 필요'; f.title = el.dataset.review;
  var host = el.tagName === 'TR' ? el.firstElementChild : (el.querySelector('h1,h2,h3,h4') || el);
  host.insertBefore(f, host.firstChild); reviews.push(el);
});
var recsByK = {};
order.forEach(function (n) { if (n.t === 'rec') (recsByK[n.el.dataset.k] = recsByK[n.el.dataset.k] || []).push(n); });
Object.keys(recsByK).forEach(function (k) { recsByK[k].sort(function (a, b) { return parseInt(a.id.slice(2), 10) - parseInt(b.id.slice(2), 10); }); });
var unlisted = {};
order.forEach(function (n) { if (n.t === 'blk' && !n.el.dataset.rec && 'AQNS'.indexOf(n.el.dataset.k) >= 0) (unlisted[n.el.dataset.k] = unlisted[n.el.dataset.k] || []).push(n); });
Array.prototype.forEach.call(doc.querySelectorAll('div.collect'), function (div) {
  var k = div.dataset.k, cols = div.dataset.cols.split('|'), rs = recsByK[k] || [], h = [];
  h.push('<table><thead><tr>' + cols.map(function (c) { return '<th>' + esc(c) + '</th>'; }).join('') + '</tr></thead><tbody>');
  rs.forEach(function (n) {
    h.push('<tr data-sel="' + n.id + '"><td class="num">' + (k === 'A' ? parseInt(n.id.slice(2), 10) : n.id) + '</td>' + cols.slice(1).map(function (c) {
      var s = n.el.querySelector('[data-f="' + c + '"]'); return '<td>' + (s ? s.innerHTML : '') + '</td>'; }).join('') + '</tr>');
  });
  (unlisted[k] || []).forEach(function (n) {
    var sc = screenOf(n), sb = subOf(n);
    h.push('<tr class="unlisted" data-sel="' + n.id + '"><td>목록 외</td><td colspan="' + (cols.length - 1) + '">' + esc((sc ? sc.id + ' ' : '') + (sb ? txt(sb.el.querySelector('h4')) + ' · ' : '') + n.title) + '</td></tr>');
  });
  h.push('</tbody></table>');
  if ((unlisted[k] || []).length) h.push('<p class="src">' + (unlisted[k] || []).length + '건은 화면 상세에 블록만 있고 이 목록에는 없던 항목</p>');
  var v = D.createElement('div'); v.className = 'collect-view'; v.innerHTML = h.join(''); div.appendChild(v);
});
wrapTables(doc);
function toList(segs) {
  var ul = D.createElement('ul'); ul.className = 'cell';
  segs.forEach(function (nodes) {
    var li = D.createElement('li');
    nodes.forEach(function (nd) { li.appendChild(nd); });
    var f = li.firstChild;
    if (f && f.nodeType === 3) f.data = f.data.replace(/^\s*[-·•]\s+/, '');
    ul.appendChild(li);
  });
  return ul;
}
function splitAtBr(el) {
  var segs = [[]];
  Array.prototype.slice.call(el.childNodes).forEach(function (nd) {
    if (nd.nodeName === 'BR') segs.push([]); else segs[segs.length - 1].push(nd);
  });
  return segs.filter(function (g) { return g.some(function (nd) { return nd.nodeType !== 3 || nd.data.trim(); }); });
}
function bulletCells(root) {
  Array.prototype.forEach.call(root.querySelectorAll('td'), function (td) {
    if (td.classList.contains('det') || td.querySelector('ul,ol,table') || !td.querySelector(':scope > br')) return;
    var segs = splitAtBr(td);
    if (segs.length < 2) return;
    var ul = toList(segs);
    td.textContent = ''; td.appendChild(ul);
  });
}
function splitHtml(p, re) {
  var parts = p.innerHTML.split(re).filter(function (x) { return x && x.trim(); });
  if (parts.length < 2) return false;
  var ul = D.createElement('ul'); ul.className = 'cell';
  parts.forEach(function (h) { var li = D.createElement('li'); li.innerHTML = h.trim(); ul.appendChild(li); });
  p.parentNode.replaceChild(ul, p);
  return true;
}
function bulletBlocks(root) {
  Array.prototype.forEach.call(root.querySelectorAll('blockquote.blk'), function (bq) {
    var k = bq.dataset.k, p = bq.querySelector(':scope > p');
    if (!p || bq.querySelectorAll(':scope > p').length !== 1) return;
    if (k === 'N' || k === 'Q') splitHtml(p, new RegExp('\\s\\/\\s(?=(?:<b[^>]*>)?' + PL.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ':)'));
  });
}
bulletCells(doc);
bulletBlocks(doc);
Array.prototype.forEach.call(doc.querySelectorAll('section.sec'), function (sec) {
  var k = 0, items;
  if (sec.dataset.kind === 'screens') items = sec.querySelectorAll('section.scr');
  else items = sec.querySelectorAll(sec.dataset.kind === 'policy' ? '.body h2, .body h3' : '.body h2');
  Array.prototype.forEach.call(items, function (el) {
    if (!el.id) el.id = sec.id + '-h' + (++k);
    el.setAttribute('data-toc', el.tagName === 'SECTION' ? el.id + ' ' + (el.dataset.name || '') : txt(el));
  });
});

function neighbors(n, rollup) {
  var m = new Map();
  function add(id, kind) { if (id !== n.id && !m.has(id)) m.set(id, kind); }
  n.out.forEach(function (k, id) { add(id, k); });
  n.inn.forEach(function (k, id) { add(id, k); });
  if (rollup && (n.t === 'scr' || n.t === 'sub')) {
    var inside = new Set(); (function walk(x) { x.kids.forEach(function (c) { inside.add(c.id); walk(c); }); })(n);
    inside.forEach(function (cid) { var c = nodes.get(cid);
      c.out.forEach(function (k, id) { if (!inside.has(id)) add(id, k === '추정' ? '추정' : '하위'); });
      c.inn.forEach(function (k, id) { if (!inside.has(id)) add(id, '하위'); }); });
  }
  if (n.t === 'row' || n.t === 'blk' || n.t === 'rec' || n.t === 'sub') { var sc = screenOf(n); if (sc) m.delete(sc.id); }
  return m;
}
function groupOf(n) { return GROUP[n.t] || '그 밖의 위치'; }
function countBy(m) { var c = {}; m.forEach(function (k, id) { var g = groupOf(nodes.get(id)); c[g] = (c[g] || 0) + 1; }); return c; }
var ncache = new Map();
function nb(n) { if (!ncache.has(n.id)) ncache.set(n.id, neighbors(n, true)); return ncache.get(n.id); }
var estTotal = 0; order.forEach(function (n) { n.out.forEach(function (k) { if (k === '추정') estTotal++; }); });

var toc = D.querySelector('aside.toc');
var sheet = D.createElement('div'); sheet.className = 'tr-sheet'; sheet.innerHTML = '<span>찾기 · 목차</span><span>열기</span>';
var find = D.createElement('div'); find.className = 'tr-find';
find.innerHTML = '<input type="search" placeholder="ID나 이름으로 찾기' + (CFG.sample ? ' (예: ' + esc(CFG.sample) + ')' : '') + '" autocomplete="off" aria-label="찾기"><div class="tr-res" role="listbox"></div>';
var panel = D.createElement('div'); panel.className = 'tr-panel'; panel.setAttribute('aria-label', '영향 범위');
toc.insertBefore(find, toc.firstChild); toc.insertBefore(sheet, toc.firstChild); toc.appendChild(panel);
var tip = D.createElement('div'); tip.className = 'tr-tip'; D.body.appendChild(tip);
function narrow() { return window.innerWidth <= 1080; }
function wide() { return D.documentElement.clientWidth >= 1728; }
function placePanel() { if (D.body.classList.contains('tr-wide')) D.documentElement.style.setProperty('--ptop', Math.max(0, bar.getBoundingClientRect().bottom) + 'px'); }
function setWide() { var w = wide(); if (w !== D.body.classList.contains('tr-wide')) { D.body.classList.toggle('tr-wide', w); if (cur && D.body.classList.contains('tr-impact')) renderPanel(cur); } placePanel(); }
function keep(el, fn) { var t0 = el ? el.getBoundingClientRect().top : 0; fn(); if (el) window.scrollBy({ top: el.getBoundingClientRect().top - t0, behavior: 'instant' }); }
function anchor() {
  if (cur) { var r = cur.el.getBoundingClientRect(); if (r.height && r.bottom > 0 && r.top < window.innerHeight) return cur.el; }
  var e = D.elementFromPoint(doc.getBoundingClientRect().left + 8, bar.getBoundingClientRect().bottom + 8); return e && doc.contains(e) ? e : null;
}
function setSheet(open, label) {
  toc.classList.toggle('open', open);
  sheet.firstChild.textContent = label || (D.body.classList.contains('tr-impact') && cur ? '영향 범위 · ' + shortId(cur) : '찾기 · 목차');
  sheet.lastChild.textContent = open ? '닫기' : '열기';
}
sheet.addEventListener('click', function () { setSheet(!toc.classList.contains('open')); });

function label(n) {
  if (n.t === 'loc') return n.path = n.path || locTitle(n.el);
  if (n.t === 'row' || n.t === 'blk' || n.t === 'rec' || n.t === 'sub') {
    var s = screenOf(n), b = subOf(n);
    return (s ? s.id + ' ' + s.title : '') + (b && b !== n ? ' › ' + txt(b.el.querySelector('h4')) : '');
  }
  var sec = n.el.closest('section.sec');
  return sec ? sec.dataset.title || '' : '';
}
function shortId(n) { return n.t === 'loc' ? '위치' : (n.t === 'rec' && n.el.dataset.k === 'A' ? '가정 ' + parseInt(n.id.slice(2), 10) : n.id); }
function typeName(n) {
  if (n.t === 'blk' || n.t === 'rec') return (KN[n.el.dataset.k] || TYPE[n.t]) + (n.t === 'rec' ? ' 목록' : '');
  if (n.t === 'scr') return '화면 · ' + n.el.dataset.ch + (n.el.dataset.bd ? ' ' + n.el.dataset.bd : '');
  if (n.t === 'req') return '요구사항 · ' + cell(n.el, 6);
  return TYPE[n.t] || n.t;
}
function itemHTML(id, kind) {
  var n = nodes.get(id), t = (n.t === 'row' || n.t === 'blk' || n.t === 'rec') ? (screenOf(n) ? screenOf(n).id + ' ' : '') + n.title : (n.t === 'loc' ? label(n) + ' · ' + n.title : n.title);
  return '<li><a data-sel="' + id + '" title="' + esc(t) + '"><span class="id">' + esc(shortId(n)) + '</span><span class="t">' + esc(t) + '</span><span class="k' + (kind === '추정' ? ' est' : '') + '">' + esc(KINDNAME[kind] || kind) + '</span></a></li>';
}
function groupsHTML(m, open, cap) {
  var g = {}; m.forEach(function (k, id) { var n = nodes.get(id); (g[groupOf(n)] = g[groupOf(n)] || []).push([id, k]); });
  return GORDER.filter(function (x) { return g[x]; }).map(function (x) {
    var arr = g[x];
    arr.sort(function (a, b) { return (a[1] === '추정') - (b[1] === '추정') || nodes.get(a[0]).idx - nodes.get(b[0]).idx; });
    var more = arr.length > cap ? '<li class="more">외 ' + (arr.length - cap) + '건 · 전체는 목록 장에서 확인</li>' : '';
    return '<details' + (open ? ' open' : '') + '><summary><span>' + x + '</span><b>' + arr.length + '</b></summary><ul>' +
      arr.slice(0, cap).map(function (p) { return itemHTML(p[0], p[1]); }).join('') + more + '</ul></details>';
  }).join('');
}
function renderPanel(n) {
  var m1 = nb(n), s1 = new Set(m1.keys()), m2 = new Map();
  m1.forEach(function (k, id) {
    var x = nodes.get(id); if (x.t === 'loc') return;
    nb(x).forEach(function (k2, id2) { if (id2 !== n.id && !s1.has(id2) && !m2.has(id2) && nodes.get(id2).t !== 'loc') m2.set(id2, k2 === '추정' ? '추정' : (x.t === 'scr' ? '하위' : '언급')); });
  });
  var h = ['<div class="p-top"><span class="p-type">' + esc(typeName(n)) + '</span><button class="tr-btn" data-act="toc">' + (D.body.classList.contains('tr-wide') ? '닫기' : '목차로') + '</button></div>'];
  h.push('<div class="p-id">' + esc(shortId(n)) + '</div><h2>' + esc(n.title || '') + '</h2><div class="p-path">' + esc(label(n)) + '</div>');
  if (n.el.dataset.review) h.push('<div class="p-flag">영향 확인 필요: ' + esc(n.el.dataset.review) + '</div>');
  if (n.t === 'rec') h.push('<dl>' + Array.prototype.map.call(n.el.querySelectorAll('[data-f]'), function (s) { return '<dt>' + esc(s.dataset.f) + '</dt><dd>' + s.innerHTML + '</dd>'; }).join('') + '</dl>');
  if (n.t === 'scr') {
    var subs = n.kids.filter(function (k) { return k.t === 'sub'; }), rows = 0, blks = 0;
    (function walk(x) { x.kids.forEach(function (c) { if (c.t === 'row') rows++; if (c.t === 'blk') blks++; walk(c); }); })(n);
    h.push('<div class="p-path">소절 ' + subs.length + ' · 기능 행 ' + rows + ' · 블록 ' + blks + ' · 아래 연결은 하위 항목의 연결 포함</div>');
  }
  h.push('<div class="p-act"><button class="tr-btn" data-act="go">본문에서 보기</button><button class="tr-btn" data-act="copy">ID 복사</button></div>');
  h.push('<section class="p-sec"><h3><span>직접 연결</span><span>' + m1.size + '</span></h3>' + (m1.size ? groupsHTML(m1, true, 60) : '<p class="more">연결된 항목 0건</p>') + '</section>');
  if (m2.size) h.push('<section class="p-sec"><h3><span>그다음 연결</span><span>' + m2.size + '</span></h3>' + groupsHTML(m2, false, 80) + '</section>');
  panel.innerHTML = h.join(''); panel.scrollTop = 0;
}

var cur = null;
function openTo(n) { var d = n.el.closest('details'); while (d) { d.open = true; d = d.parentElement.closest('details'); } }
function select(id, scroll, at) {
  var n = nodes.get(id); if (!n) return;
  if (cur) cur.el.classList.remove('is-sel');
  cur = n; n.el.classList.add('is-sel');
  Array.prototype.forEach.call(D.querySelectorAll('#list tr.is-sel, #check tr.is-sel'), function (x) { x.classList.remove('is-sel'); });
  Array.prototype.forEach.call(D.querySelectorAll('#list tr[data-sel="' + id + '"], #check tr[data-sel="' + id + '"]'), function (x) { x.classList.add('is-sel'); });
  renderPanel(n); keep(scroll ? null : at || n.el, function () { D.body.classList.add('tr-impact'); }); placePanel();
  if (scroll) { var sec = n.el.closest('section.sec'); if (sec && sec !== curSec) showChapter(sec, false); openTo(n); n.el.scrollIntoView({ block: n.t === 'scr' || n.t === 'ent' || n.t === 'ph' || narrow() ? 'start' : 'center' }); n.el.classList.add('flash'); setTimeout(function () { n.el.classList.remove('flash'); }, 1300); }
  if (narrow()) setSheet(true);
}
doc.addEventListener('click', function (e) {
  var a = e.target.closest('a.ref');
  if (a) { e.preventDefault(); if (a.dataset.ref) select(a.dataset.ref, true); return; }
  if (e.target.closest('a[href]')) return;
  var tr = e.target.closest('tr[data-sel]'); if (tr && tr.dataset.sel) { select(tr.dataset.sel, !e.target.closest('#list,#check'), tr); return; }
  var b = e.target.closest('[data-list]'); if (b) { buildList(b.dataset.list); return; }
  var el = e.target.closest('[data-t], .loc');
  if (el && el.__node) select(el.__node.id, false);
});
toc.addEventListener('click', function (e) {
  var tl = e.target.closest('.toc-l a');
  if (tl) { e.preventDefault(); var te = D.getElementById(tl.getAttribute('href').slice(1)); if (te) { te.scrollIntoView({ block: 'start' }); history.replaceState(null, '', '#' + te.id); } if (narrow()) setSheet(false); return; }
  var a = e.target.closest('a[data-sel]');
  if (a) { e.preventDefault(); select(a.dataset.sel, true); return; }
  var r = e.target.closest('a.ref'); if (r) { e.preventDefault(); if (r.dataset.ref) select(r.dataset.ref, true); return; }
  var b = e.target.closest('[data-act]'); if (!b) return;
  if (b.dataset.act === 'toc') { keep(anchor(), function () { D.body.classList.remove('tr-impact'); }); setSheet(toc.classList.contains('open')); }
  if (b.dataset.act === 'go' && cur) { var gs = cur.el.closest('section.sec'); if (gs && gs !== curSec) showChapter(gs, false); openTo(cur); cur.el.scrollIntoView({ block: narrow() ? 'start' : 'center' }); if (narrow()) setSheet(false); }
  if (b.dataset.act === 'copy' && cur && navigator.clipboard) navigator.clipboard.writeText(cur.id);
});
window.addEventListener('hashchange', function () { var h = decodeURIComponent(location.hash.slice(1)), sh = h && D.getElementById(h);
  if (sh && sh.classList.contains('sec')) showChapter(sh, true); else if (h && nodes.has(h) && (!cur || cur.id !== h)) select(h, true); });

D.addEventListener('mouseover', function (e) {
  var a = e.target.closest && e.target.closest('a.ref');
  if (!a) { tip.classList.remove('on'); return; }
  var n = a.dataset.ref && nodes.get(a.dataset.ref);
  if (!n) tip.innerHTML = '<b>' + esc(a.textContent) + '</b> 없는 ID';
  else { var mm = nb(n), c = countBy(mm);
    tip.innerHTML = '<b>' + esc(shortId(n)) + '</b> ' + esc(cut(n.title, 40)) + '<br>연결 ' + mm.size + (mm.size ? ' · ' + GORDER.filter(function (g) { return c[g]; }).map(function (g) { return g + ' ' + c[g]; }).join(', ') : ''); }
  var r = a.getBoundingClientRect(); tip.style.left = Math.max(8, Math.min(r.left, window.innerWidth - 336)) + 'px'; tip.style.top = (r.bottom + 6) + 'px'; tip.classList.add('on');
});

var listSec = D.getElementById('list'), checkSec = D.getElementById('check');
var LISTS = [['req', '요구사항'], ['scr', '화면'], ['pol', '정책'], ['cf', '공통 기능'], ['ent', '엔티티'], ['rec:Q', QL], ['rec:N', '내부 정의'], ['rec:A', '가정'], ['term', '용어']];
var COLS = ['요구사항', '화면', '기능 행', '정책·공통 기능', '엔티티', '이슈·결정'];
function buildList(key) {
  var body = listSec.querySelector('.body'); listSec.dataset.ok = '1';
  var sel = key.split(':'), arr = order.filter(function (n) { return n.t === sel[0] && (!sel[1] || n.el.dataset.k === sel[1]); });
  var h = ['<div class="tr-sub">' + LISTS.map(function (l) { return '<button data-list="' + l[0] + '" aria-pressed="' + (l[0] === key) + '">' + l[1] + '</button>'; }).join('') + '</div>'];
  h.push('<p class="src">연결 수 = 문서 근거 + 추정. 화면은 하위 소절 · 기능 행의 연결까지 합산. 행을 누르면 오른쪽에 영향 범위 표시</p>');
  h.push('<table><thead><tr><th>ID</th><th>이름</th>' + (sel[0] === 'req' ? '<th>수용 여부</th>' : '') + COLS.map(function (c) { return '<th class="n">' + c.replace('·공통 기능', '') + '</th>'; }).join('') + '<th class="n">추정</th></tr></thead><tbody>');
  arr.forEach(function (n) {
    var m = nb(n), c = countBy(m), est = 0; m.forEach(function (k) { if (k === '추정') est++; });
    h.push('<tr data-sel="' + n.id + '"><td class="nw">' + esc(shortId(n)) + '</td><td>' + esc(cut(n.title, 60)) + '</td>' + (sel[0] === 'req' ? '<td class="nw">' + esc(cell(n.el, 6)) + '</td>' : '') +
      COLS.map(function (g) { return '<td class="n' + (c[g] ? '' : ' z') + '">' + (c[g] || '-') + '</td>'; }).join('') + '<td class="n' + (est ? '' : ' z') + '">' + (est || '-') + '</td></tr>');
  });
  h.push('</tbody></table>');
  body.innerHTML = h.join(''); wrapTables(body);
}

function buildCheck() {
  var body = checkSec.querySelector('.body'); checkSec.dataset.ok = '1';
  var h = ['<p class="src">연결이 빈 곳과 없는 ID 모음. 항목을 누르면 오른쪽에 영향 범위 표시</p>'];
  function table(rows, cols) {
    if (!rows.length) return '<p class="src">해당 0건</p>';
    return '<table><thead><tr>' + cols.map(function (c) { return '<th>' + c + '</th>'; }).join('') + '</tr></thead><tbody>' + rows.join('') + '</tbody></table>';
  }
  h.push('<h3>영향 확인 필요 ' + reviews.length + '</h3>');
  h.push(table(reviews.map(function (el) { var n = el.__node || ownerOf(el); return '<tr data-sel="' + (n ? n.id : '') + '"><td class="nw">' + esc(n ? shortId(n) : '') + '</td><td>' + esc(n ? n.title : '') + '</td><td>' + esc(el.dataset.review) + '</td></tr>'; }), ['ID', '항목', '사유']));
  var reqEmpty = order.filter(function (n) { if (n.t !== 'req' || n.el.dataset.v === 'no') return false; var ok = false; nb(n).forEach(function (k, id) { var t = nodes.get(id).t; if (t !== 'req' && t !== 'act') ok = true; }); return !ok; });
  h.push('<h3>PRD 어디에도 연결되지 않은 요구사항(비수용 제외) ' + reqEmpty.length + '</h3>');
  h.push(table(reqEmpty.map(function (n) { return '<tr data-sel="' + n.id + '"><td class="nw">' + n.id + '</td><td>' + esc(n.title) + '</td><td class="nw">' + esc(cell(n.el, 6)) + '</td></tr>'; }), ['ID', '요구사항', '수용 여부']));
  var scrNoReq = screens.filter(function (s) { return !countBy(nb(s))['요구사항']; });
  h.push('<h3>요구사항 연결이 없는 화면 ' + scrNoReq.length + '</h3>');
  h.push(table(scrNoReq.map(function (n) { return '<tr data-sel="' + n.id + '"><td class="nw">' + n.id + '</td><td>' + esc(n.title) + '</td></tr>'; }), ['화면', '이름']));
  var rowsNo = order.filter(function (n) { if (n.t !== 'row') return false; var c = countBy(nb(n)); return !c['정책·공통 기능']; });
  var byScr = {}; rowsNo.forEach(function (n) { var s = screenOf(n); (byScr[s.id] = byScr[s.id] || []).push(n); });
  h.push('<h3>정책·공통 기능 연결이 없는 기능 행 ' + rowsNo.length + '</h3><p class="src">요구사항은 화면 단위 연결. 아래 행은 정책이 바뀌어도 영향 범위에 미표시 · 정책 연결 추가 여부 검토 대상</p>');
  h.push(table(Object.keys(byScr).map(function (sid) { var s = nodes.get(sid); return '<tr data-sel="' + sid + '"><td class="nw">' + sid + '</td><td>' + esc(s.title) + '</td><td class="n">' + byScr[sid].length + '</td></tr>'; }), ['화면', '이름', '<span class="n">행 수</span>']));
  var estBy = {}, est = 0; order.forEach(function (n) { n.out.forEach(function (k) { if (k === '추정') { est++; var s = screenOf(n); var key = s ? s.id : n.id; estBy[key] = (estBy[key] || 0) + 1; } }); });
  h.push('<h3>추정 연결 ' + est + '</h3><p class="src">기능 행 내용으로 추정해 붙인 정책 연결 · 확인 전</p>');
  h.push(table(Object.keys(estBy).map(function (sid) { var s = nodes.get(sid); return '<tr data-sel="' + sid + '"><td class="nw">' + sid + '</td><td>' + esc(s ? s.title : '') + '</td><td class="n">' + estBy[sid] + '</td></tr>'; }), ['화면', '이름', '추정 수']));
  var br = []; broken.forEach(function (owners, id) { br.push('<tr data-sel="' + (owners[0] ? owners[0].id : '') + '"><td class="nw">' + esc(id) + '</td><td class="n">' + owners.length + '</td><td>' + esc(owners[0] ? label(owners[0]) : '') + '</td></tr>'); });
  h.push('<h3>없는 ID를 가리키는 표기 ' + broken.size + '</h3>');
  h.push(table(br, ['ID', '나온 수', '처음 나온 곳']));
  var ul = Object.keys(unlisted).map(function (k) { return KN[k] + ' ' + unlisted[k].length; });
  h.push('<h3>PRD 본문 모음 목록에 없는 블록</h3><p>' + (ul.length ? esc(ul.join(', ')) + '건 · PRD 본문 9~10절 모아 보기 표 끝에 "목록 외"로 표시' : '해당 0건') + '</p>');
  body.innerHTML = h.join(''); wrapTables(body);
}

var q = find.querySelector('input'), res = find.querySelector('.tr-res'), timer = null, hits = [], hi = 0;
var pool = order.filter(function (n) { return n.t !== 'loc'; });
function search(s) {
  s = s.trim().toLowerCase(); if (!s) { res.classList.remove('on'); return; }
  var a = [];
  pool.forEach(function (n) { var id = n.id.toLowerCase(), t = (n.title || '').toLowerCase(), sc = -1;
    if (id === s) sc = 0; else if (id.indexOf(s) === 0) sc = 1; else if (id.indexOf(s) >= 0) sc = 2; else if (t.indexOf(s) >= 0) sc = 3 + (n.t === 'row' || n.t === 'blk' || n.t === 'rec' ? 1 : 0);
    if (sc >= 0) a.push([sc, n]); });
  if (a.length < 40) pool.forEach(function (n) { if (a.length >= 40) return; if (n.t !== 'row' && n.t !== 'blk' && n.t !== 'pol' && n.t !== 'req') return;
    if (a.some(function (x) { return x[1] === n; })) return; if (txt(n.el).toLowerCase().indexOf(s) >= 0) a.push([6, n]); });
  a.sort(function (x, y) { return x[0] - y[0]; }); hits = a.slice(0, 40).map(function (x) { return x[1]; }); hi = 0;
  res.innerHTML = hits.length ? hits.map(function (n, i) { return '<button data-sel="' + n.id + '" class="' + (i === 0 ? 'on' : '') + '"><span class="id">' + esc(shortId(n)) + '</span><span class="t">' + esc(cut((n.t === 'row' || n.t === 'blk' ? (screenOf(n) ? screenOf(n).id + ' · ' : '') : '') + n.title, 60)) + '</span></button>'; }).join('') : '<button disabled>찾은 항목 0건</button>';
  res.classList.add('on');
}
q.addEventListener('input', function () { clearTimeout(timer); timer = setTimeout(function () { search(q.value); }, 120); });
q.addEventListener('keydown', function (e) {
  if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); if (!hits.length) return; hi = (hi + (e.key === 'ArrowDown' ? 1 : hits.length - 1)) % hits.length;
    Array.prototype.forEach.call(res.children, function (b, i) { b.classList.toggle('on', i === hi); }); }
  if (e.key === 'Enter' && hits[hi]) { select(hits[hi].id, true); res.classList.remove('on'); q.blur(); }
  if (e.key === 'Escape') { res.classList.remove('on'); q.blur(); }
});
res.addEventListener('click', function (e) { var b = e.target.closest('[data-sel]'); if (b) { e.stopPropagation(); select(b.dataset.sel, true); res.classList.remove('on'); } });
D.addEventListener('click', function (e) { if (!e.target.closest('.tr-find')) res.classList.remove('on'); });
D.addEventListener('keydown', function (e) { if (e.key === '/' && D.activeElement !== q && !e.ctrlKey && !e.metaKey && !/INPUT|TEXTAREA/.test(D.activeElement.tagName)) { e.preventDefault(); if (narrow()) setSheet(true); q.focus(); q.select(); } });

var bar = D.querySelector('.bar'), tabsEl = D.querySelector('.bar .tabs');
var secs = [].slice.call(doc.querySelectorAll(':scope > section.sec'));
var tabs = [].slice.call(D.querySelectorAll('.bar .tab'));
var tocH = toc.querySelector('.toc-h'), tocL = toc.querySelector('.toc-l');
var curSec = null, tocItems = [], tocLinks = [];
function fade() {
  var max = tabsEl.scrollWidth - tabsEl.clientWidth;
  tabsEl.classList.toggle('fade-l', tabsEl.scrollLeft > 2);
  tabsEl.classList.toggle('fade-r', tabsEl.scrollLeft < max - 2);
}
function showTab(a) {
  if (!a) return;
  var l = a.getBoundingClientRect().left - tabsEl.getBoundingClientRect().left + tabsEl.scrollLeft, r = l + a.offsetWidth, pad = 64;
  if (l < tabsEl.scrollLeft + pad) tabsEl.scrollTo({ left: Math.max(l - pad, 0), behavior: 'smooth' });
  else if (r > tabsEl.scrollLeft + tabsEl.clientWidth - pad) tabsEl.scrollTo({ left: r - tabsEl.clientWidth + pad, behavior: 'smooth' });
}
function buildToc(sec) {
  tocH.textContent = sec.dataset.n + ' ' + sec.dataset.title;
  tocL.innerHTML = ''; tocLinks = [];
  tocItems = [].slice.call(sec.querySelectorAll('[data-toc]'));
  tocItems.forEach(function (it) {
    var li = D.createElement('li'), a = D.createElement('a');
    a.href = '#' + it.id; a.textContent = it.getAttribute('data-toc'); li.appendChild(a); tocL.appendChild(li); tocLinks.push(a);
  });
}
function spy() {
  var vh = window.innerHeight, head = bar.offsetHeight;
  var left = D.documentElement.scrollHeight - vh - window.scrollY;
  var base = head + (vh - head) * 0.4, end = vh - 48;
  var line = left >= vh ? base : base + (end - base) * (1 - Math.max(left, 0) / vh);
  var k = tocItems.length ? 0 : -1;
  tocItems.forEach(function (it, i) { if (it.getBoundingClientRect().top <= line) k = i; });
  tocLinks.forEach(function (a, i) { a.setAttribute('aria-current', i === k ? 'true' : 'false'); });
}
function showChapter(sec, toTop) {
  if (!sec) return;
  if (curSec !== sec) {
    secs.forEach(function (x) { x.hidden = x !== sec; });
    curSec = sec;
    var on = null;
    tabs.forEach(function (a) { var m = a.getAttribute('href') === '#' + sec.id; a.setAttribute('aria-current', m ? 'true' : 'false'); if (m) on = a; });
    showTab(on); buildToc(sec);
    if (sec === listSec && !listSec.dataset.ok) buildList('req');
    if (sec === checkSec && !checkSec.dataset.ok) buildCheck();
  }
  if (toTop) window.scrollTo({ top: sec.getBoundingClientRect().top + window.scrollY - bar.offsetHeight, behavior: 'instant' });
  spy();
}
bar.addEventListener('click', function (e) {
  var a = e.target.closest('.tab'); if (!a) return;
  e.preventDefault();
  var s = D.getElementById(a.getAttribute('href').slice(1));
  showChapter(s, true); history.replaceState(null, '', '#' + s.id);
});
var ticking = false;
function onScroll() { if (!ticking) { ticking = true; requestAnimationFrame(function () { ticking = false; spy(); fade(); placePanel(); }); } }
window.addEventListener('scroll', onScroll, { passive: true });
window.addEventListener('resize', function () { setWide(); onScroll(); });
tabsEl.addEventListener('scroll', fade, { passive: true });

var h0 = decodeURIComponent(location.hash.slice(1)), s0 = h0 && D.getElementById(h0);
if (s0 && s0.classList.contains('sec')) showChapter(s0, true);
else if (h0 && nodes.has(h0)) { showChapter(nodes.get(h0).el.closest('section.sec') || secs[0], false); setTimeout(function () { select(h0, true); }, 0); }
else showChapter(secs[0], false);
setWide();
fade();
window.__trace = { nodes: nodes, broken: broken, est: estTotal };
})();
