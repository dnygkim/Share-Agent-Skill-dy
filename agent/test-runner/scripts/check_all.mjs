#!/usr/bin/env node
// check_all.mjs — 회차 마무리 일괄 실행 · 자기검증 (Phase 5 reporter 의 2 ~ 4 를 한 번에)
//   node scripts/check_all.mjs --latest                      # 가장 최근 회차(run.json) 자기검증만
//   node scripts/check_all.mjs --run <run.json>              # 지정 회차 자기검증만
//   node scripts/check_all.mjs --run <run.json> --finish --name "<업무명>-테스트실행결과(PC01회차)-v0.1-YYYYMMDD"
//        [--src <원본.xlsx>] [--embed] [--css <경로>] [--client "…"] [--author "…"] [--doc-name "…"]
//        → 종료 시각 기록 → 결과 엑셀(write_results) → HTML 리포트(build_report) → 자기검증
//   [--secret-file <파일>]  인테이크 ⑥ 비밀번호 문자열(한 줄에 하나) — run.json · HTML · 엑셀 셀에서 잔존 검색, 값은 출력하지 않음
// 자기검증:
//   [1] 범위 대비 결과    scope.tc_ids 중 결과 없는 TC
//   [2] 판정 기록         Block 의 hold_code · Fail 의 실제 결과
//   [3] 증적              Pass · Fail 마다 증적 파일 존재
//   [4] 비밀값            run.json · HTML 의 비밀값 패턴 · --secret-file 문자열
//   [5] 결과 엑셀         기입 수 = results 수 (exceljs 필요)
//   [6] HTML 리포트       파일명 끝맺음 · <head> revision 메타 · 수정 이력
// 종료코드: 하나라도 어긋나면 1. 판정(Pass/Fail/Block) 자체는 범위 밖 — 에이전트가 기대결과와 대조한다.
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { parseArgs, readJson, cellText, headerMap, norm } from './_common.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '..');
const a = parseArgs();
const SECRET_HINT = /(password|passwd|비밀번호|otp)\s*[:=]\s*\S+/i;

function latestRun() {
  const ws = path.join(root, '_workspace');
  let best = null;
  if (!fs.existsSync(ws)) return null;
  for (const slug of fs.readdirSync(ws)) {
    const runs = path.join(ws, slug, 'runs');
    if (!fs.existsSync(runs)) continue;
    for (const id of fs.readdirSync(runs)) {
      const p = path.join(runs, id, 'run.json');
      if (!fs.existsSync(p)) continue;
      const at = fs.statSync(p).mtimeMs;
      if (!best || at > best.at) best = { p, at };
    }
  }
  return best ? best.p : null;
}

const runPath = a.run && a.run !== true ? path.resolve(a.run) : (a.latest ? latestRun() : null);
if (!runPath || !fs.existsSync(runPath)) {
  console.log('사용법: node scripts/check_all.mjs --latest | --run <run.json> [--finish --name "<파일명>" [--src <원본.xlsx>]] [--secret-file <파일>]');
  console.log(runPath ? '파일 없음: ' + runPath : '_workspace/*/runs/*/run.json 없음 또는 --run · --latest 미지정');
  process.exit(2);
}

const node = (script, args) => {
  const r = spawnSync(process.execPath, [path.join(here, script), ...args], { cwd: root, encoding: 'utf8' });
  const out = ((r.stdout || '') + (r.stderr || '')).trim();
  return { ok: r.status === 0, out };
};

let run = readJson(runPath);
const outDir = path.join(root, 'output', run.slug);
const rows = [];
let fail = false;
const row = (label, ok, note) => { rows.push([label, note]); if (!ok) fail = true; };
console.log('== 회차 점검: ' + run.run_id + ' (' + run.slug + ' · ' + run.device + ' · ' + run.engine + ') ==');

// ── 마무리 실행 (--finish)
let xlsxPath = null, htmlPath = null;
if (a.finish) {
  if (!a.name || a.name === true) { console.log('--finish 는 --name "<파일명(확장자 제외)>" 필요'); process.exit(2); }
  const src = a.src && a.src !== true ? a.src : run.source_xlsx;
  if (!run.finished) { const r = node('add_result.mjs', ['--run', runPath, '--finish']); if (!r.ok) console.log('  ' + r.out); }
  xlsxPath = path.join(outDir, a.name + '.xlsx');
  htmlPath = path.join(outDir, a.name + '.html');
  const w = node('write_results.mjs', ['--run', runPath, '--src', src, '--out', xlsxPath]);
  row('[0] 결과 엑셀 생성', w.ok, w.ok ? path.basename(xlsxPath) : '실패 — ' + w.out.split('\n').pop());
  const extra = [];
  for (const k of ['css', 'client', 'author', 'doc-name']) if (a[k] && a[k] !== true) extra.push('--' + k, a[k]);
  if (a.embed) extra.push('--embed');
  const b = node('build_report.mjs', ['--run', runPath, '--tc', run.tc_json, '--out', htmlPath, ...extra]);
  row('[0] HTML 리포트 생성', b.ok, b.ok ? path.basename(htmlPath) : '실패 — ' + b.out.split('\n').pop());
  run = readJson(runPath);
}
const newest = (ext) => {
  if (!fs.existsSync(outDir)) return null;
  const list = fs.readdirSync(outDir).filter(f => f.toLowerCase().endsWith(ext) && !f.startsWith('~$'))
    .map(f => ({ f: path.join(outDir, f), at: fs.statSync(path.join(outDir, f)).mtimeMs })).sort((x, y) => y.at - x.at);
  return list.length ? list[0].f : null;
};
xlsxPath = xlsxPath && fs.existsSync(xlsxPath) ? xlsxPath : newest('.xlsx');
htmlPath = htmlPath && fs.existsSync(htmlPath) ? htmlPath : newest('.html');

// ── [1] 범위 대비 결과
const results = Array.isArray(run.results) ? run.results : [];
const done = new Set(results.map(r => r.tc_id));
const scope = (run.scope && Array.isArray(run.scope.tc_ids)) ? run.scope.tc_ids : [];
const missing = scope.filter(id => !done.has(id));
const c = { Pass: 0, Fail: 0, Block: 0 };
for (const r of results) c[r.result] = (c[r.result] || 0) + 1;
row('[1] 범위 대비 결과', scope.length > 0 && missing.length === 0,
  scope.length === 0 ? '범위(scope.tc_ids) 미기록 · 결과 ' + results.length + '건'
    : '범위 ' + scope.length + '건 · 결과 ' + results.length + '건(Pass ' + c.Pass + ' · Fail ' + c.Fail + ' · Block ' + c.Block + ')'
      + (missing.length ? ' · 미수행 ' + missing.length + '건: ' + missing.slice(0, 8).join(', ') + (missing.length > 8 ? ' …' : '') : ''));
if (!run.finished) row('[1] 종료 시각', false, 'finished 미기록 — add_result.mjs --finish');

// ── [2] 판정 기록
const noHold = results.filter(r => r.result === 'Block' && !r.hold_code).map(r => r.tc_id);
const noActual = results.filter(r => r.result === 'Fail' && !String(r.actual || '').trim()).map(r => r.tc_id);
row('[2] 판정 기록', !noHold.length && !noActual.length,
  !noHold.length && !noActual.length ? '통과' : [noHold.length ? 'Block 사유 코드 누락 ' + noHold.slice(0, 6).join(', ') : '', noActual.length ? 'Fail 실제 결과 누락 ' + noActual.slice(0, 6).join(', ') : ''].filter(Boolean).join(' · '));

// ── [3] 증적
const exists = (p) => [p, path.join(outDir, p), path.join(root, p)].some(x => fs.existsSync(x));
const noEv = [], lost = [];
for (const r of results) {
  if (r.result === 'Block') continue;
  const ev = Array.isArray(r.evidence) ? r.evidence : [];
  if (!ev.length) noEv.push(r.tc_id);
  else if (!ev.every(exists)) lost.push(r.tc_id);
}
row('[3] 증적', !noEv.length && !lost.length,
  !noEv.length && !lost.length ? 'Pass · Fail ' + (c.Pass + c.Fail) + '건 전부 증적 확인'
    : [noEv.length ? '증적 미기록 ' + noEv.length + '건: ' + noEv.slice(0, 6).join(', ') : '', lost.length ? '파일 없음 ' + lost.length + '건: ' + lost.slice(0, 6).join(', ') : ''].filter(Boolean).join(' · '));

// ── [4] 비밀값
const secrets = a['secret-file'] && a['secret-file'] !== true && fs.existsSync(a['secret-file'])
  ? fs.readFileSync(a['secret-file'], 'utf8').split(/\r?\n/).map(s => s.trim()).filter(s => s.length >= 4) : [];
const texts = [['run.json', fs.readFileSync(runPath, 'utf8')]];
if (htmlPath) texts.push([path.basename(htmlPath), fs.readFileSync(htmlPath, 'utf8').replace(/data:[a-z0-9.\/+-]+;base64,[A-Za-z0-9+\/=]+/gi, '')]);
const hits = [];
for (const [name, t] of texts) {
  if (SECRET_HINT.test(t)) hits.push(name + ' 비밀값 패턴');
  if (secrets.some(s => t.includes(s))) hits.push(name + ' 지정 문자열');
}

// ── [5] 결과 엑셀
if (!xlsxPath) row('[5] 결과 엑셀', false, 'output/' + run.slug + '/ 에 xlsx 없음 — --finish 로 생성');
else {
  let ExcelJS = null;
  try { ExcelJS = (await import('exceljs')).default; } catch { /* 미설치 */ }
  if (!ExcelJS) rows.push(['[5] 결과 엑셀', '생략 — exceljs 미설치(scripts/ 에서 npm install)']);
  else {
    const wb = new ExcelJS.Workbook();
    await wb.xlsx.readFile(xlsxPath);
    const ws = wb.worksheets.find(w => norm(w.name).includes('테스트케이스'));
    const hm = ws ? headerMap(ws) : {};
    const col = hm[norm('실행결과')];
    let written = 0, secretCell = false;
    if (ws && col) {
      for (let r = 2; r <= ws.rowCount; r++) {
        if (['Pass', 'Fail', 'Block'].includes(cellText(ws.getRow(r).getCell(col)))) written++;
        if (secrets.length) ws.getRow(r).eachCell(cell => { const t = cellText(cell); if (secrets.some(s => t.includes(s))) secretCell = true; });
      }
    }
    if (secretCell) hits.push(path.basename(xlsxPath) + ' 지정 문자열');
    row('[5] 결과 엑셀', !!col && written === results.length,
      !col ? '「실행결과」 열 없음' : '기입 ' + written + '건 · results ' + results.length + '건 — ' + path.basename(xlsxPath));
  }
}
row('[4] 비밀값', !hits.length, hits.length ? '잔존: ' + hits.join(' · ') : '0건' + (secrets.length ? '' : ' (패턴만 검사 · --secret-file 없음)'));

// ── [6] HTML 리포트
if (!htmlPath) row('[6] HTML 리포트', false, 'output/' + run.slug + '/ 에 html 없음 — --finish 로 생성');
else {
  const head = fs.readFileSync(htmlPath, 'utf8').slice(0, 200000);
  const warn = [];
  if (!/-v\d+\.\d+-\d{8}$/.test(path.basename(htmlPath, '.html'))) warn.push('파일명 「…-v0.1-YYYYMMDD」 끝맺음 아님');
  if (!/<meta\s+name=["']revision["']\s+content=["']\d{8}["']/i.test(head)) warn.push('revision 메타 없음');
  if (!/═══\s*수정 이력[^═\n]*═══[\s\S]*?\[\d{8}\]/.test(head)) warn.push('수정 이력 줄 없음');
  row('[6] HTML 리포트', !warn.length, warn.length ? warn.join(' · ') : '통과 — ' + path.basename(htmlPath));
}

rows.sort((x, y) => x[0].localeCompare(y[0]));
console.log('');
for (const [k, v] of rows) console.log(k.padEnd(22) + ' ' + v);
console.log('결과: ' + (fail ? '보완 필요' : '통과'));
process.exit(fail ? 1 : 0);
