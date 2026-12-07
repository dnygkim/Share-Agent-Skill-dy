import { atom, read, update } from 'claude-code'
import type { EngineInterface as Engine, Register } from 'claude-code'

import type { Check, Summary } from '../types'
import {
  checkCrossPlatform, checkEndings, checkName, checkRevision, parseProgress,
  isScreen, scopeOf, stageLabel, todays, type Finding,
} from './checks'

// PJT-SI-Lifecycle 하네스 보조 mod
// ① 저장 직후 점검(경고만): 파일명 · HTML 수정 이력 · 서술형/ㅁ 어미 · Windows/macOS 동일 동작
// ② 입력창 위 표시 줄: 프로젝트 · 현재 단계 · 확인 필요 건수 · 마지막 점검 결과

const P = 'si-lifecycle'
const rootA = atom({ plugin: 'si-lifecycle', key: 'root' } as const, null)
const summaryA = atom({ plugin: 'si-lifecycle', key: 'summary' } as const, null)
const checkA = atom({ plugin: 'si-lifecycle', key: 'check' } as const, null)
const hiddenA = atom({ plugin: 'si-lifecycle', key: 'isHidden' } as const, false)

const norm = (p: string) => p.replace(/\\/g, '/').replace(/\/+$/, '')
const MAX_READ = 3 * 1024 * 1024
/** 이미 점검한 파일의 수정 시각 — Bash 뒤 재점검에서 같은 파일을 다시 보고하지 않게 */
const inspected = new Map<string, number>()

/** 경로 → 하네스 리포 판정 기억. 「리포 아님」은 60초만 (세션 중 새로 받은 리포 · 만드는 중인 리포 대비) */
const rootCache = new Map<string, { root: string | null; at: number }>()
const NEG_TTL = 60_000

/** 경로의 조상 중 하네스 리포(rules/output-contract.md + SKILL.md)를 찾는다 */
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
    const ok = (await $.fs.exists(dir + '/rules/output-contract.md').catch(() => false)) &&
      (await $.fs.exists(dir + '/SKILL.md').catch(() => false))
    if (ok) {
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

async function summarize($: Engine, root: string): Promise<Summary | null> {
  const out = await $.fs.list(root + '/output').catch(() => [])
  let best: { path: string; at: number } | null = null
  for (const d of out) {
    if (d.kind !== 'dir') continue
    const p = root + '/output/' + d.name + '/progress.md'
    const st = await $.fs.stat(p).catch(() => null)
    if (st && (!best || st.mtimeMs > best.at)) best = { path: p, at: st.mtimeMs }
  }
  if (best) return parseProgress(await $.fs.read(best.path))

  // 진행 중인 프로젝트가 없으면 하네스 견본(samples/pipeline)의 최근 단계
  const dirs = await $.fs.list(root + '/samples/pipeline').catch(() => [])
  let top: { dir: string; at: number; ver: string } | null = null
  for (const d of dirs) {
    if (d.kind !== 'dir') continue
    const files = await $.fs.list(root + '/samples/pipeline/' + d.name).catch(() => [])
    let at = 0
    let ver = ''
    for (const f of files) {
      at = Math.max(at, f.mtimeMs)
      const v = f.name.match(/-v(\d+\.\d+)-\d{8}/)?.[1]
      if (v && (!ver || Number(v) > Number(ver))) ver = v
    }
    if (!top || at > top.at) top = { dir: d.name, at, ver }
  }
  const git = await $.process.run(['git', '-C', root, 'log', '-1', '--format=%h'], { timeoutMs: 5000 }).catch(() => null)
  const head = git && git.exitCode === 0 ? git.stdout.trim() : ''
  return {
    project: '하네스 견본',
    stage: top ? '최근 ' + stageLabel(top.dir) + (top.ver ? ' v' + top.ver : '') : '견본 없음',
    pending: 0,
    next: head ? '커밋 ' + head : '',
  }
}

/** 한 파일 점검 → 발견 목록 */
async function inspect($: Engine, root: string, abs: string, now: number): Promise<{ rel: string; found: Finding[] } | null> {
  const rel = norm(abs).slice(root.length + 1)
  const scope = scopeOf(rel)
  if (!scope) return null
  const st = await $.fs.stat(abs).catch(() => null)
  if (!st || st.kind !== 'file' || st.size > MAX_READ) return null
  const found: Finding[] = []
  const name = rel.split('/').pop() ?? rel
  if (scope === 'deliverable') {
    const src = await $.fs.read(abs)
    const isHtml = /\.html$/i.test(name)
    const base = name.replace(/\.[^.]+$/, '')
    found.push(...checkName(base))
    if (isHtml && /-v\d/.test(base)) found.push(...checkRevision(src, todays(now)))
    if (!isScreen(rel)) found.push(...checkEndings(src, isHtml).findings)
  } else {
    if (/\.ps1$/i.test(name)) {
      const sh = abs.replace(/\.ps1$/i, '.sh')
      if (!(await $.fs.exists(sh).catch(() => true))) found.push({ kind: 'OS 전용', text: '.ps1만 있고 같은 이름 .sh 없음 — macOS 실행 수단 부재' })
    } else if (!/\.(sh|cmd|bat)$/i.test(name)) {
      found.push(...checkCrossPlatform(await $.fs.read(abs), rel))
    }
  }
  return { rel, found }
}

/** 점검 결과 → 모델에게 붙일 안내 + 표시 줄 · 알림 갱신 */
async function report($: Engine, results: { rel: string; found: Finding[] }[], now: number): Promise<string | null> {
  const bad = results.filter(r => r.found.length)
  const warnings = bad.reduce((n, r) => n + r.found.length, 0)
  const check: Check = { at: now, files: results.length, warnings, first: bad[0]?.rel.split('/').pop() ?? '' }
  await update($, checkA, () => check)
  if (!bad.length) return null
  $.ui.toast('SI 점검: 경고 ' + warnings + '건 · ' + check.first)
  const body = bad.slice(0, 6).map(r => {
    const byKind = new Map<string, string[]>()
    for (const f of r.found) byKind.set(f.kind, [...(byKind.get(f.kind) ?? []), f.text])
    return '· ' + r.rel + '\n' + [...byKind].map(([k, v]) => '  - ' + k + ': ' + v.join(' · ')).join('\n')
  })
  return [
    '[si-lifecycle 저장 점검 · 경고만] 파일 ' + bad.length + '개 · 경고 ' + warnings + '건',
    ...body,
    '판단: 규칙 위반이면 고치고(산출물 = 명사형 종결 · ㅁ 어미 금지 · 파일명 규칙 · <head> 수정 이력, 하네스 = Windows · macOS 동일 동작), 고유명사 · 인용 · 예시 같은 오탐은 무시.',
  ].join('\n')
}


export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    const ran = await next(e)
    await remember($, await $.session.cwd().catch(() => undefined))
    await refresh($)
    return ran
  })

  on('turn.complete', async ($, e, next) => {
    await refresh($).catch(() => undefined)
    return next(e)
  })

  // 경로가 보이는 읽기 도구로 리포 위치를 익힌다
  {
    on('tool.call', { tool: ['Read', 'Glob', 'Grep'] }, async ($, e, next) => {
      const p = (e as { file_path?: string; path?: string }).file_path ?? (e as { path?: string }).path
      await remember($, p).catch(() => null)
      return next(e)
    }).catch(($, e, next) => next(e))
  }

  // ① Write · Edit 직후 그 파일 점검
  {
    on('tool.call', { tool: ['Write', 'Edit'] }, async ($, e, next) => {
      const ran = await next(e)
      if (ran.deny !== undefined || ran.isError) return ran
      const path = (e as { file_path: string }).file_path
      const root = await remember($, path).catch(() => null)
      if (!root) return ran
      const now = await $.clock.now()
      const r = await inspect($, root, path, now).catch(() => null)
      if (!r) return ran
      const note = await report($, [r], now)
      return note ? { ...ran, context: [...(ran.context ?? []), note] } : ran
    }).catch(($, e, next) => (next.called ? next(e) : next(e)))
  }

  // ① 스크립트(build_*.py 등)가 만든 파일: Bash 뒤 바뀐 파일만 점검
  on('tool.call', { tool: 'Bash' }, async ($, e, next) => {
    const cmd = e.command
    if ((await read($, rootA)) === null) {
      const paths = cmd.match(/[A-Za-z]:[\\/][^\s'"\x60;|&)]+|(?<![\w.])\/[^\s'"\x60;|&)]+/g) ?? []
      for (const p of paths.slice(0, 3)) if (await remember($, p).catch(() => null)) break
    }
    const root = await read($, rootA)
    const relevant = root !== null && (cmd.includes(root.split('/').pop() ?? '\u0000') || /\bpython3?\b|\bpy\b|\.py\b|scripts\//.test(cmd))
    const started = await $.clock.now()
    const ran = await next(e)
    if (!relevant || !root || ran.deny !== undefined) return ran
    const changed: string[] = []
    let budget = 400
    const walk = async (dir: string, depth: number): Promise<void> => {
      if (depth > 5 || budget-- <= 0 || changed.length >= 30) return
      const items = await $.fs.list(dir).catch(() => [])
      for (const it of items) {
        if (it.kind === 'dir') {
          if (!/^(node_modules|__pycache__|\.git|assets|_workspace)$/.test(it.name)) await walk(dir + '/' + it.name, depth + 1)
        } else if (it.kind === 'file' && it.mtimeMs >= started - 2000) changed.push(dir + '/' + it.name)
      }
    }
    for (const top of ['output', 'samples', 'scripts', 'rules', 'guides', 'templates']) await walk(root + '/' + top, 0)
    const rootFiles = await $.fs.list(root).catch(() => [])
    for (const f of rootFiles) if (f.kind === 'file' && f.mtimeMs >= started - 2000) changed.push(root + '/' + f.name)
    if (!changed.length) return ran
    const now = await $.clock.now()
    const results = (await Promise.all(changed.map(p => inspect($, root, p, now).catch(() => null)))).filter(
      (r): r is { rel: string; found: Finding[] } => r !== null,
    )
    if (!results.length) return ran
    const note = await report($, results, now)
    return note ? { ...ran, context: [...(ran.context ?? []), note] } : ran
  }).catch(($, e, next) => next(e))

  // ② 입력창 위 표시 줄
  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    if (e.props.hasSurvey || (await read($, hiddenA))) return next(e)
    const root = await read($, rootA)
    const s = await read($, summaryA)
    if (!root || !s) return next(e)
    const c = await read($, checkA)
    const { Box, Button, Text } = $.ui.resolve(e)
    const parts = ['SI-Lifecycle', s.project, s.stage]
    if (s.pending) parts.push('확인 필요 ' + s.pending)
    if (s.next) parts.push(s.next.length > 40 ? s.next.slice(0, 40) + '…' : s.next)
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
