import { atom, read, update } from 'claude-code'
import type { EngineInterface as Engine, Register } from 'claude-code'

import type { Check, Summary } from '../types'
import {
  checkEndings, checkName, checkRevision, checkSelfContained, countOpen, isDeck,
  scopeOf, splitArgs, stageOf, todays, type Finding,
} from './checks'

// dy-harness — 원본 리포 하네스(agent/proposal · test-runner · screen-spec-id) 보조 mod
// ① 산출물 저장 점검(경고만): 파일명 · HTML 수정 이력 · 서술형/ㅁ 어미 · 자기완결
//    Write · Edit 직후 + 셸(빌더 스크립트) 직후 + 턴 끝 보충 점검
// ② 입력창 위 표시 줄: 하네스 · 프로젝트 · 최근 단계 파일 · 미답 질문 · 마지막 점검
// ③ /harness-check: 하네스 일괄 점검 스크립트(scripts/check_all.*) + ① 점검을 한 번에

const rootA = atom({ plugin: 'dy-harness', key: 'root' } as const, null)
const summaryA = atom({ plugin: 'dy-harness', key: 'summary' } as const, null)
const checkA = atom({ plugin: 'dy-harness', key: 'check' } as const, null)
const hiddenA = atom({ plugin: 'dy-harness', key: 'isHidden' } as const, false)

const norm = (p: string) => p.replace(/\\/g, '/').replace(/\/+$/, '')
const MAX_READ = 3 * 1024 * 1024
const SKIP_DIR = /^(old|research|refs|render|toc|submit|evidence|assets|node_modules|__pycache__|\.git)$/

type Result = { rel: string; found: Finding[] }

/** 이미 보고한 파일 상태(수정 시각 + 발견 내용) — 같은 내용을 되풀이해 알리지 않게 */
const reported = new Map<string, string>()
const rootCache = new Map<string, { root: string | null; at: number }>()
const NEG_TTL = 60_000
let isOff = false
let turnStartedAt = 0

/** 경로의 조상 중 하네스 폴더(CLAUDE.md + ORCHESTRATOR.md 또는 RULES.md)를 찾는다 */
async function findRoot($: Engine, path: string): Promise<string | null> {
  const now = await $.clock.now()
  const parts = norm(path).split('/')
  const seen: string[] = []
  let found: string | null = null
  for (let n = parts.length; n > 1 && seen.length < 10; n--) {
    const dir = parts.slice(0, n).join('/')
    const hit = rootCache.get(dir)
    if (hit && (hit.root !== null || now - hit.at < NEG_TTL)) {
      found = hit.root
      break
    }
    seen.push(dir)
    const has = (name: string) => $.fs.exists(dir + '/' + name).catch(() => false)
    if ((await has('CLAUDE.md')) && ((await has('ORCHESTRATOR.md')) || (await has('RULES.md')))) {
      found = dir
      break
    }
  }
  for (const d of seen) rootCache.set(d, { root: found && (d + '/').startsWith(found + '/') ? found : null, at: now })
  return found
}

async function remember($: Engine, path: string | undefined): Promise<string | null> {
  if (!path || !/[\\/]/.test(path)) return null
  const root = await findRoot($, path)
  if (root && (await read($, rootA)) !== root) {
    await update($, rootA, () => root)
    await refresh($)
  }
  return root
}

async function refresh($: Engine): Promise<void> {
  const root = await read($, rootA)
  if (!root) return
  const s = await summarize($, root).catch(() => null)
  await update($, summaryA, () => s)
}

/** _workspace/ 에서 가장 최근에 손댄 프로젝트의 단계 · 미답 질문 */
async function summarize($: Engine, root: string): Promise<Summary> {
  const harness = root.split('/').pop() ?? root
  const dirs = await $.fs.list(root + '/_workspace').catch(() => [])
  let top: { name: string; at: number; stage: string } | null = null
  for (const d of dirs) {
    if (d.kind !== 'dir') continue
    const items = await $.fs.list(root + '/_workspace/' + d.name).catch(() => [])
    const at = items.reduce((m, it) => Math.max(m, it.mtimeMs), 0)
    if (!top || at > top.at) top = { name: d.name, at, stage: stageOf(items) }
  }
  if (!top) return { harness, project: '진행 중 프로젝트 없음', stage: '', pending: 0 }
  const state = await $.fs.read(root + '/_workspace/' + top.name + '/STATE.md').catch(() => '')
  return { harness, project: top.name, stage: top.stage, pending: countOpen(state) }
}

/** 한 파일 점검 → 발견 목록 (대상 아님 = null) */
async function inspect($: Engine, root: string, abs: string, now: number): Promise<Result | null> {
  const rel = norm(abs).slice(root.length + 1)
  if (!scopeOf(rel)) return null
  const st = await $.fs.stat(abs).catch(() => null)
  if (!st || st.kind !== 'file' || st.size > MAX_READ) return null
  const name = rel.split('/').pop() ?? rel
  const base = name.replace(/\.[^.]+$/, '')
  const isHtml = /\.html$/i.test(name)
  const src = await $.fs.read(abs)
  const found: Finding[] = [...checkName(base)]
  if (isHtml) {
    if (/-v\d/.test(base)) found.push(...checkRevision(src, todays(now)))
    found.push(...checkSelfContained(src))
  }
  // 덱 문체 = check_style.pl, 테스트 리포트 본문 = TC 원문 → 어미 점검 제외
  const isTcReport = /(^|\/)test-runner$/.test(root)
  if (!(isHtml && isDeck(src)) && !isTcReport) found.push(...checkEndings(src, isHtml).findings)
  return { rel, found }
}

function describe(results: Result[]): string[] {
  return results.filter(r => r.found.length).slice(0, 6).map(r => {
    const byKind = new Map<string, string[]>()
    for (const f of r.found) byKind.set(f.kind, [...(byKind.get(f.kind) ?? []), f.text])
    return '· ' + r.rel + '\n' + [...byKind].map(([k, v]) => '  - ' + k + ': ' + v.join(' · ')).join('\n')
  })
}

/** 점검 결과 → 표시 줄 · 알림 갱신 + 모델에게 붙일 안내(같은 내용 반복이면 null) */
async function report($: Engine, root: string, results: Result[], now: number): Promise<string | null> {
  if (!results.length) return null
  const bad = results.filter(r => r.found.length)
  const warnings = bad.reduce((n, r) => n + r.found.length, 0)
  const check: Check = { at: now, files: results.length, warnings, first: bad[0]?.rel.split('/').pop() ?? '' }
  await update($, checkA, () => check)
  const fresh = bad.filter(r => {
    const sig = r.found.map(f => f.kind + ':' + f.text).join('|')
    const key = root + '/' + r.rel
    if (reported.get(key) === sig) return false
    reported.set(key, sig)
    return true
  })
  for (const r of results) if (!r.found.length) reported.delete(root + '/' + r.rel)
  if (!fresh.length) return null
  $.ui.toast('산출물 점검: 경고 ' + warnings + '건 · ' + check.first)
  return [
    '[dy-harness 산출물 점검 · 경고만] 파일 ' + fresh.length + '개',
    ...describe(fresh),
    '판단: 규칙 위반이면 고치고(파일명 규칙 · <head> revision 메타와 수정 이력 한 줄 · 명사형 종결 · 자기완결 단일 HTML), 고유명사 · 인용 · 사용자가 확정한 문장 같은 오탐은 그대로 둔다.',
  ].join('\n')
}

/** output/ 아래에서 since 이후 바뀐 점검 대상 파일 */
async function changedSince($: Engine, root: string, since: number): Promise<string[]> {
  const out: string[] = []
  let budget = 300
  const walk = async (dir: string, depth: number): Promise<void> => {
    if (depth > 3 || budget-- <= 0 || out.length >= 30) return
    const items = await $.fs.list(dir).catch(() => [])
    for (const it of items) {
      if (it.kind === 'dir') {
        if (!SKIP_DIR.test(it.name)) await walk(dir + '/' + it.name, depth + 1)
      } else if (it.kind === 'file' && it.mtimeMs >= since && /\.(html|md)$/i.test(it.name)) out.push(dir + '/' + it.name)
    }
  }
  await walk(root + '/output', 0)
  return out
}

async function inspectAll($: Engine, root: string, paths: string[], now: number): Promise<Result[]> {
  const got = await Promise.all(paths.map(p => inspect($, root, p, now).catch(() => null)))
  return got.filter((r): r is Result => r !== null)
}

/** 하네스 일괄 점검 스크립트 실행 (scripts/check_all.py 또는 .mjs) */
async function runBatch($: Engine, root: string, args: string[]): Promise<string> {
  const run = (argv: string[]) => $.process.run(argv, { cwd: root, timeoutMs: 300_000 })
  const show = (r: { exitCode: number; stdout: string; stderr: string }) =>
    (r.stdout + (r.stderr.trim() ? '\n' + r.stderr : '')).trim().slice(0, 12000) + '\n(종료코드 ' + r.exitCode + ')'
  if (await $.fs.exists(root + '/scripts/check_all.py').catch(() => false)) {
    for (const py of ['python', 'python3']) {
      const r = await run([py, 'scripts/check_all.py', ...args]).catch(() => null)
      if (r) return show(r)
    }
    return 'python 실행 불가 — PATH 에 python 또는 python3 필요'
  }
  if (await $.fs.exists(root + '/scripts/check_all.mjs').catch(() => false)) {
    const r = await run(['node', 'scripts/check_all.mjs', ...args]).catch(() => null)
    return r ? show(r) : 'node 실행 불가 — PATH 에 node 필요'
  }
  return ''
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    const ran = await next(e)
    isOff = !e.isInteractive
    if (isOff) return ran
    await $.command.register({
      name: 'harness-check',
      description: '하네스 산출물 일괄 점검 — 점검 스크립트 + 파일명 · 수정 이력 · 어미',
      argumentHint: '[파일] [--release 등 스크립트 옵션]',
      aliases: ['deck-check', 'quote-check'],
    })
    await remember($, e.cwd).catch(() => null)
    await refresh($).catch(() => undefined)
    return ran
  })

  on('turn.start', async ($, e, next) => {
    if (!isOff && e.agentId === undefined) turnStartedAt = await $.clock.now()
    return next(e)
  })

  // 턴 끝 보충 점검: 훅이 못 본 경로로 바뀐 산출물 + 표시 줄 갱신
  on('turn.complete', async ($, e, next) => {
    if (isOff || e.agentId !== undefined) return next(e)
    const root = await read($, rootA)
    if (root && turnStartedAt > 0) {
      const now = await $.clock.now()
      const paths = await changedSince($, root, turnStartedAt - 2000).catch(() => [])
      await report($, root, await inspectAll($, root, paths, now), now).catch(() => null)
    }
    await refresh($).catch(() => undefined)
    return next(e)
  })

  // 경로가 보이는 읽기 도구로 하네스 폴더 위치를 익힌다
  on('tool.call', { tool: ['Read', 'Glob', 'Grep'] }, async ($, e, next) => {
    if (!isOff) {
      const p = (e as { file_path?: string; path?: string }).file_path ?? (e as { path?: string }).path
      await remember($, p).catch(() => null)
    }
    return next(e)
  }).catch(($, e, next) => next(e))

  // ① Write · Edit 직후 그 파일 점검
  on('tool.call', { tool: ['Write', 'Edit'] }, async ($, e, next) => {
    const ran = await next(e)
    if (isOff || ran.deny !== undefined || ran.isError) return ran
    const path = (e as { file_path: string }).file_path
    const root = await remember($, path).catch(() => null)
    if (!root) return ran
    const now = await $.clock.now()
    const r = await inspect($, root, path, now).catch(() => null)
    if (!r) return ran
    const note = await report($, root, [r], now)
    return note ? { ...ran, context: [...(ran.context ?? []), note] } : ran
  }).catch(($, e, next) => next(e))

  // ① 빌더 스크립트(build_*.py · inline_css.py 등)가 만든 파일: 셸 실행 뒤 바뀐 산출물만 점검
  on('tool.call', { tool: ['Bash', 'PowerShell'] }, async ($, e, next) => {
    if (isOff) return next(e)
    const cmd = (e as { command?: string }).command ?? ''
    if ((await read($, rootA)) === null) {
      const paths = cmd.match(/[A-Za-z]:[\\/][^\s'"\x60;|&)]+|(?<![\w.])\/[^\s'"\x60;|&)]+/g) ?? []
      for (const p of paths.slice(0, 3)) if (await remember($, p).catch(() => null)) break
    }
    const root = await read($, rootA)
    const relevant = root !== null && /\b(python3?|py|perl|node)\b|\.(py|pl|mjs|sh)\b|scripts[\\/]|output[\\/]/.test(cmd)
    const started = await $.clock.now()
    const ran = await next(e)
    if (!relevant || !root || ran.deny !== undefined) return ran
    const paths = await changedSince($, root, started - 2000).catch(() => [])
    if (!paths.length) return ran
    const now = await $.clock.now()
    const note = await report($, root, await inspectAll($, root, paths, now), now)
    return note ? { ...ran, context: [...(ran.context ?? []), note] } : ran
  }).catch(($, e, next) => next(e))

  // ③ /harness-check [파일] [옵션] (별칭 /deck-check · /quote-check)
  on('command.run', { command: 'harness-check' }, async ($, e) => {
    const cwd = await $.session.cwd()
    const root = (await read($, rootA)) ?? (await remember($, cwd + '/.'))
    if (!root) return { text: '하네스 폴더 밖 — agent/proposal · test-runner · screen-spec-id 안에서 실행하거나 그 폴더의 파일을 먼저 읽은 뒤 실행' }
    const args = splitArgs(e.args)
    const now = await $.clock.now()
    const lines: string[] = ['하네스: ' + (root.split('/').pop() ?? root)]
    const batch = await runBatch($, root, args.length ? args : ['--latest'])
    lines.push(batch ? '── 일괄 점검 스크립트\n' + batch : '── 일괄 점검 스크립트 없음(scripts/check_all.*)')
    const named = args.filter(a => /\.(html|md)$/i.test(a)).map(a => (/^([A-Za-z]:|\/)/.test(a) ? norm(a) : root + '/' + norm(a)))
    const paths = named.length ? named : await changedSince($, root, now - 24 * 3600e3)
    const results = await inspectAll($, root, paths, now)
    const bad = results.filter(r => r.found.length)
    const warnings = bad.reduce((n, r) => n + r.found.length, 0)
    await update($, checkA, () => ({ at: now, files: results.length, warnings, first: bad[0]?.rel.split('/').pop() ?? '' }))
    lines.push('── 산출물 규칙 점검(' + (named.length ? '지정 파일' : '최근 24시간') + '): 파일 ' + results.length + '개 · 경고 ' + warnings + '건')
    lines.push(...describe(results))
    return { text: lines.join('\n') }
  })

  // ② 입력창 위 표시 줄
  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    if (isOff || e.props.hasSurvey || (await read($, hiddenA))) return next(e)
    const root = await read($, rootA)
    const s = await read($, summaryA)
    if (!root || !s) return next(e)
    const c = await read($, checkA)
    const { Box, Button, Text } = $.ui.resolve(e)
    const parts = [s.harness, s.project.length > 30 ? s.project.slice(0, 30) + '…' : s.project]
    if (s.stage) parts.push(s.stage)
    if (s.pending) parts.push('미답 질문 ' + s.pending)
    const status = c === null ? '' : c.warnings ? '점검 경고 ' + c.warnings + '건 · ' + c.first : '점검 통과'
    return (
      <Box>
        <Text dimColor>{parts.join(' · ')}{status ? ' │ ' : ' '}</Text>
        {status ? <Text bold={c !== null && c.warnings > 0} dimColor={c !== null && c.warnings === 0}>{status} </Text> : null}
        <Button key="hide" label="숨기기" onPress={() => update($, hiddenA, () => true)} />
      </Box>
    )
  })
}
