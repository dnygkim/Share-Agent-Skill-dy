import { expect, test } from 'claude-code/testing'

const BAND = {
  plugin: 'dy-harness',
  component: 'AbovePrompt',
  props: {
    hasSurvey: false,
    isCollapsed: false,
    isWorking: false,
    maxRows: 10,
    bodyColumns: 120,
    scroll: { offset: 0, bodyRows: 10 },
    view: {},
  },
} as const

const n = (p: string) => p.replace(/\\/g, '/')
const file = (name: string, mtimeMs = 5) => ({ name, kind: 'file' as const, size: 10, mtimeMs, isLink: false })
const dir = (name: string) => ({ name, kind: 'dir' as const, size: 0, mtimeMs: 0, isLink: false })

test('하네스 폴더면 표시 줄에 프로젝트 · 단계 · 미답 질문이 보임', async ($, on) => {
  on('clock.now', () => ({ value: 1_000_000 }))
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('command.register', () => ({ value: { command: 'harness-check' } }))
  on('fs.exists', (_, e) => ({ value: /\/repo\/agent\/proposal\/(CLAUDE|ORCHESTRATOR)\.md$/.test(n(e.path)) }))
  on('fs.list', (_, e) => {
    const p = n(e.path)
    if (/\/_workspace$/.test(p)) return { value: [dir('A사-홈페이지재구축')] }
    if (/\/_workspace\/A사-홈페이지재구축$/.test(p)) return { value: [file('01_analysis.md'), file('02_spec.json'), file('STATE.md')] }
    return { value: [] }
  })
  on('fs.read', () => ({ value: '| Q-01 | OPEN | a |\n| Q-02 | 반영완료 | b |\n' }))

  await $.session.start({ cwd: '/repo/agent/proposal', surface: 'terminal', isInteractive: true })

  const ui = await $.ui.mount({ ...BAND, surface: 'terminal' })
  const row = await ui.find({ type: 'Text', text: /proposal/ })
  expect(row?.text).toMatch(/proposal · A사-홈페이지재구축 · 02_spec · 미답 질문 1/)
  await ui.unmount()
})

test('하네스 폴더 밖 · 비대화형 실행이면 표시 줄 없음', async ($, on) => {
  on('clock.now', () => ({ value: 1_000_000 }))
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('command.register', () => ({ value: { command: 'harness-check' } }))
  on('fs.exists', () => ({ value: false }))
  on('ui.render', ($, e) => {
    const { Text } = $.ui.resolve(e)
    return <Text>engine</Text>
  })

  await $.session.start({ cwd: '/elsewhere', surface: 'terminal', isInteractive: true })
  const ui = await $.ui.mount({ ...BAND, surface: 'terminal' })
  expect(await ui.find({ type: 'Text', text: /미답|단계/ })).toBe(undefined)
  expect((await ui.find({ type: 'Text', text: /engine/ }))?.text).toBe('engine')
  await ui.unmount()
})

test('Write 직후 산출물 점검 결과가 모델 안내로 붙음', async ($, on) => {
  on('clock.now', () => ({ value: Date.UTC(2026, 11, 3, 3) }))
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('command.register', () => ({ value: { command: 'harness-check' } }))
  on('fs.exists', (_, e) => ({ value: /\/h\/(CLAUDE|ORCHESTRATOR)\.md$/.test(n(e.path)) }))
  on('fs.list', () => ({ value: [] }))
  on('fs.stat', () => ({ value: { kind: 'file', size: 100, mtimeMs: 9, isLink: false, version: 1 } }))
  on('fs.read', () => ({ value: '<head><meta name="revision" content="20261101"></head><p>공수를 산정합니다.</p>' }))
  on('tool.call', () => ({ result: {} }))

  await $.session.start({ cwd: '/h', surface: 'terminal', isInteractive: true })
  const ran = await $.tool.call({ tool: 'Write', file_path: '/h/output/output-261203_A/A-투입공수산정-v0.1-20261203.html', content: 'x' })
  const note = (ran.context ?? []).join('\n')
  expect(note).toMatch(/dy-harness 산출물 점검/)
  expect(note).toMatch(/수정 이력: revision 20261101/)
  expect(note).toMatch(/어미: L1 서술형/)

  const again = await $.tool.call({ tool: 'Write', file_path: '/h/output/output-261203_A/A-투입공수산정-v0.1-20261203.html', content: 'x' })
  expect((again.context ?? []).length).toBe(0)

  const skip = await $.tool.call({ tool: 'Write', file_path: '/h/_workspace/a/03_draft.html', content: 'x' })
  expect((skip.context ?? []).length).toBe(0)
})

test('/harness-check 가 일괄 점검 스크립트 결과와 산출물 점검을 함께 보고', async ($, on) => {
  const now = Date.UTC(2026, 11, 3, 3)
  let argv: readonly string[] = []
  on('clock.now', () => ({ value: now }))
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('session.cwd', () => ({ value: '/h' }))
  on('command.register', () => ({ value: { command: 'harness-check' } }))
  on('fs.exists', (_, e) => ({ value: /\/h\/(CLAUDE\.md|ORCHESTRATOR\.md|scripts\/check_all\.py)$/.test(n(e.path)) }))
  on('fs.list', (_, e) => ({ value: /\/h\/output$/.test(n(e.path)) ? [file('A-투입공수산정-v0.1-20261203.html', now - 1000)] : [] }))
  on('fs.stat', () => ({ value: { kind: 'file', size: 100, mtimeMs: now - 1000, isLink: false, version: 1 } }))
  on('fs.read', () => ({ value: '<head><meta name="revision" content="20261203">\n<!-- ═══ 수정 이력 ═══\n[20261203] 김 · 수정 페이지: §1 · 내역: x\n--></head><p>공수 산정 근거</p>' }))
  on('process.run', (_, e) => {
    argv = e.argv
    return { value: { exitCode: 0, stdout: '결과: 통과', stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
  })

  await $.session.start({ cwd: '/h', surface: 'terminal', isInteractive: true })
  const ran = await $.command.run({
    command: 'harness-check',
    args: '',
    origin: { kind: 'composer' },
    presentation: { isFullscreen: false, columns: 120 },
  })
  expect(argv.join(' ')).toMatch(/scripts\/check_all\.py --latest$/)
  expect(ran.text).toMatch(/결과: 통과/)
  expect(ran.text).toMatch(/최근 24시간\): 파일 1개 · 경고 0건/)
})
