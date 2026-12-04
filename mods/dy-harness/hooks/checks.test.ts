import { expect, test } from 'claude-code/testing'

import { checkEndings, checkName, checkRevision, checkSelfContained, countOpen, isDeck, scopeOf, splitArgs, stageOf } from './checks'

test('파일명 규칙', async () => {
  expect(checkName('A자산운용리뉴얼제안-RFP요약-v0.3-20261116')).toEqual([])
  expect(checkName('eMatrix-개선요청서_01_공수입력마감흐름-v0.2-20261001')).toEqual([])
  expect(checkName('03_draft')).toEqual([])
  expect(checkName('홈2.0-추가투입 공수산정 배경-v0.2-20261130')[0]?.text).toMatch(/공백/)
  expect(checkName('A제안-제안서-최종-v0.1-20261203').length).toBeGreaterThan(0)
  expect(checkName('A제안-제안서-v0.1')[0]?.text).toMatch(/끝맺음/)
})

test('수정 이력 메타', async () => {
  const ok = '<head><meta name="viewport"><meta name="revision" content="20261203">\n<!-- ═══ 수정 이력 ═══\n[20261203] 담당자 · 수정 페이지: §1 · 내역: x\n-->'
  expect(checkRevision(ok, ['20261203'])).toEqual([])
  expect(checkRevision(ok, ['20261204']).length).toBe(2)
  expect(checkRevision('<head></head>', ['20261203']).length).toBe(2)
  const titled = '<meta name="revision" content="20261203">\n<!-- ═══ 수정 이력 (메타정보 · 최신이 위) ═══\n형식: [YYYYMMDD] 담당자\n[20261203] 김 · 수정 페이지: A01 · 내역: x\n-->'
  expect(checkRevision(titled, ['20261203'])).toEqual([])
})

test('자기완결', async () => {
  expect(checkSelfContained('<link rel="stylesheet" href="https://cdn.example/x.css"><img src="data:image/png;base64,AA">')).toEqual([])
  expect(checkSelfContained('<link rel="stylesheet" href="../house-style.css">')[0]?.text).toMatch(/로컬 \.css/)
  expect(checkSelfContained('<img src="C:\\Users\\me\\a.png"><a href="file:///x/y.html">a</a>')[0]?.text).toMatch(/절대경로 참조 2건/)
  expect(checkSelfContained('<!-- <link rel="stylesheet" href="a.css"> -->')).toEqual([])
})

test('어미 후보 · 덱 판정', async () => {
  const html = '<style>p{}</style><p>저장 위치 <b>확정</b></p>\n<td>검토 완료됨</td>\n<li>재고 차감을 확인해야 합니다.</li>\n<td>운영 책임</td><!-- 주석입니다 -->'
  const r = checkEndings(html, true)
  expect(r.count).toBe(2)
  expect(r.findings[0]?.text).toMatch(/^L2 ㅁ 어미/)
  expect(r.findings[1]?.text).toMatch(/^L3 서술형/)
  expect(isDeck('<section class="slide a"></section><section class="slide"></section><section class="slide cover"></section>')).toBe(true)
  expect(isDeck('<section class="cover"></section>')).toBe(false)
})

test('점검 범위', async () => {
  expect(scopeOf('output/output-261126_A사/A제안-제안서-v0.1-20261126.html')).toBe('deliverable')
  expect(scopeOf('output/output-261126_A사/old/A제안-제안서-v0.1-20261125.html')).toBe(null)
  expect(scopeOf('output/shop/evidence/20261104-PC-01/TC-1.png')).toBe(null)
  expect(scopeOf('_workspace/a/03_draft.html')).toBe(null)
  expect(scopeOf('scripts/check_all.py')).toBe(null)
})

test('단계 표기 · 미답 질문 · 인자', async () => {
  const f = (name: string) => ({ name, kind: 'file' as const })
  expect(stageOf([f('01_rfp.md'), f('02_concept.md'), f('04_content.md'), { name: 'r2', kind: 'dir' }, f('notes.txt')])).toBe('04_content · 2차')
  expect(stageOf([f('01a_site-ia.md'), f('01_analysis.md'), f('02_spec.json'), f('STATE.md')])).toBe('02_spec')
  expect(stageOf([f('tc.json')])).toBe('단계 파일 없음')
  expect(countOpen('| Q-01 | OPEN | a |\n| Q-02 | ANSWERED | b |\n| Q-03 | OPEN | c |\n')).toBe(2)
  expect(splitArgs('"output/a b.html" --release --client "A사,B"')).toEqual(['output/a b.html', '--release', '--client', 'A사,B'])
})
