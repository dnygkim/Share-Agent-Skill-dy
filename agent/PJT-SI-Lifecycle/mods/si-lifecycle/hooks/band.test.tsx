import { expect, test } from 'claude-code/testing'

const PROGRESS = '| 서비스명 | 시험커머스 |\n\n## 단계 현황\n\n| 단계 | 상태 | 파일 | 건수 | 승인일 |\n|---|---|---|---|---|\n| A 요구사항 정의 | ✓ | | | |\n| B PRD | 승인 대기 | | | |\n\n## 가정 (확인 필요)\n\n| # | 항목 | 기본안 | 상태 |\n|---|---|---|---|\n| 1 | 결제 | 카드 | 확인 필요 |\n\n## 다음 할 일\n\n- PRD 승인 받기\n'

const BAND = {
  plugin: 'si-lifecycle',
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

test('세션 폴더가 하네스 리포면 표시 줄에 단계 · 확인 필요가 보임', async ($, on) => {
  on('clock.now', () => ({ value: 1_000_000 }))
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('session.cwd', () => ({ value: '/repo' }))
  const n = (p: string) => p.replace(/\\/g, '/')
  on('fs.exists', (_, e) => ({ value: /\/repo\/(rules\/output-contract\.md|SKILL\.md)$/.test(n(e.path)) }))
  on('fs.list', (_, e) => ({ value: /\/repo\/output$/.test(n(e.path)) ? [{ name: 'demo', kind: 'dir', size: 0, mtimeMs: 1, isLink: false }] : [] }))
  on('fs.stat', () => ({ value: { kind: 'file', size: 10, mtimeMs: 1, isLink: false, version: 1 } }))
  on('fs.read', () => ({ value: PROGRESS }))

  await $.session.start({ cwd: '/repo', surface: 'terminal', isInteractive: true })

  const ui = await $.ui.mount({ ...BAND, surface: 'terminal' })
  const row = await ui.find({ type: 'Text', text: /SI-Lifecycle/ })
  expect(row?.text).toMatch(/시험커머스 · B PRD 승인 대기 · 확인 필요 1 · PRD 승인 받기/)
  await ui.unmount()
})

test('하네스 리포 밖이면 표시 줄 없음', async ($, on) => {
  on('clock.now', () => ({ value: 1_000_000 }))
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('session.cwd', () => ({ value: '/elsewhere' }))
  on('fs.exists', () => ({ value: false }))
  on('ui.render', ($, e) => {
    const { Text } = $.ui.resolve(e)
    return <Text>engine</Text>
  })

  await $.session.start({ cwd: '/elsewhere', surface: 'terminal', isInteractive: true })

  const ui = await $.ui.mount({ ...BAND, surface: 'terminal' })
  expect(await ui.find({ type: 'Text', text: /SI-Lifecycle/ })).toBe(undefined)
  await ui.unmount()
})

test('세션 중에 생긴 리포도 60초 뒤 다시 찾음', async ($, on) => {
  let now = 1_000_000
  let isRepo = false
  const n = (p: string) => p.replace(/\\/g, '/')
  on('clock.now', () => ({ value: now }))
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('session.cwd', () => ({ value: '/work' }))
  on('fs.exists', (_, e) => ({ value: isRepo && /\/repo\/(rules\/output-contract\.md|SKILL\.md)$/.test(n(e.path)) }))
  on('fs.list', (_, e) => ({ value: /\/repo\/output$/.test(n(e.path)) ? [{ name: 'demo', kind: 'dir', size: 0, mtimeMs: 1, isLink: false }] : [] }))
  on('fs.stat', () => ({ value: { kind: 'file', size: 10, mtimeMs: 1, isLink: false, version: 1 } }))
  on('fs.read', () => ({ value: PROGRESS }))
  on('tool.call', () => ({ result: {} }))

  await $.session.start({ cwd: '/work', surface: 'terminal', isInteractive: true })
  await $.tool.call({ tool: 'Read', file_path: '/repo/SKILL.md' })
  let ui = await $.ui.mount({ ...BAND, surface: 'terminal' })
  expect(await ui.find({ type: 'Text', text: /SI-Lifecycle/ })).toBe(undefined)
  await ui.unmount()

  isRepo = true
  now += 61_000
  await $.tool.call({ tool: 'Read', file_path: '/repo/SKILL.md' })
  ui = await $.ui.mount({ ...BAND, surface: 'terminal' })
  expect((await ui.find({ type: 'Text', text: /SI-Lifecycle/ }))?.text).toMatch(/시험커머스/)
  await ui.unmount()
})
