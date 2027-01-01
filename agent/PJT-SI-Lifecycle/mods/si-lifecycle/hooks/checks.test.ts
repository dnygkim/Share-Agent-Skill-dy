import { expect, test } from 'claude-code/testing'

import { checkCrossPlatform, checkEndings, checkName, checkRevision, isScreen, parseProgress, scopeOf, stageLabel } from './checks'

test('파일명 규칙', async () => {
  expect(checkName('TCM-DG-QA검토리포트-v0.2-20261203')).toEqual([])
  expect(checkName('eMatrix-개선요청서_01_공수입력마감흐름-v0.2-20261001')).toEqual([])
  expect(checkName('index')).toEqual([])
  expect(checkName('TCM-XX-화면설계서-v0.1-20261203')[0]?.text).toMatch(/단계코드/)
  expect(checkName('TCM-DG-화면설계서-최종-v0.1-20261203').length).toBeGreaterThan(0)
  expect(checkName('TCM-DG-화면설계서-v0.1')[0]?.text).toMatch(/끝맺음/)
})

test('수정 이력 메타', async () => {
  const ok = '<head><meta name="viewport"><meta name="revision" content="20261203">\n<!-- ═══ 수정 이력 ═══\n[20261203] 담당자 · 수정 페이지: §1 · 내역: x\n-->'
  expect(checkRevision(ok, ['20261203'])).toEqual([])
  expect(checkRevision(ok, ['20261204']).length).toBe(2)
  expect(checkRevision('<head></head>', ['20261203']).length).toBe(2)
  const deck = '<meta name="revision" content="20261203">\n<!-- ═══ 수정 이력 (최신이 위) ═══\n[20261203] 담당자 · 수정 페이지: B01 · 내역: x\n-->'
  expect(checkRevision(deck, ['20261203'])).toEqual([])
})

test('어미 후보', async () => {
  const md = '# 검토 범위\n\n- 결제 취소 실패 처리 누락\n- 재고 차감을 확인해야 합니다.\n| 항목 | 비고 |\n|---|---|\n| 배송 | 확인 필요함 |\n| 상품 | 포함 |\n\n\x60\x60\x60\nconst a = "합니다"\n\x60\x60\x60\n'
  const r = checkEndings(md, false)
  expect(r.count).toBe(2)
  expect(r.findings[0]?.text).toMatch(/^L4 서술형/)
  expect(r.findings[1]?.text).toMatch(/^L7 ㅁ 어미/)
  const html = '<style>p{}</style><p>저장 위치 <b>확정</b></p>\n<td>검토 완료됨</td><!-- 주석입니다 -->'
  expect(checkEndings(html, true).count).toBe(1)
})

test('OS 전용 표현', async () => {
  expect(checkCrossPlatform('python scripts/build_doc.py --check', 'rules/a.md')).toEqual([])
  expect(checkCrossPlatform('경로: C:\\Users\\me\\x', 'rules/a.md').length).toBe(1)
  expect(checkCrossPlatform('Windows는 sync-linked.ps1 · macOS는 sync-linked.sh', 'README.md')).toEqual([])
  expect(checkCrossPlatform('subprocess.run(["python", "x.py"])', 'scripts/a.py').length).toBe(1)
})

test('점검 범위', async () => {
  expect(scopeOf('samples/pipeline/G1_review/a.html')).toBe('deliverable')
  expect(scopeOf('samples/pipeline/E_design/assets/a.html')).toBe(null)
  expect(scopeOf('scripts/build_doc.py')).toBe('harness')
  expect(scopeOf('HISTORY.md')).toBe(null)
  expect(stageLabel('G1_review')).toBe('G-1')
  expect(stageLabel('B_prd')).toBe('B')
})

test('진행 기록 요약', async () => {
  const md = '| 서비스명 | 테스트커머스 |\n\n## 단계 현황\n\n| 단계 | 상태 | 파일 | 건수 | 승인일 |\n|---|---|---|---|---|\n| A 요구사항 정의 | ✓ | | | |\n| B PRD | 승인 대기 | | | |\n| C Service Flow | — | | | |\n\n## 가정 (확인 필요)\n\n| # | 항목 | 기본안 | 상태 |\n|---|---|---|---|\n| 1 | 결제 수단 | 카드 | 확인 필요 |\n| 2 | 배송 | 택배 | 확정 |\n\n## 다음 할 일\n\n- PRD 승인 받기\n'
  expect(parseProgress(md)).toEqual({ project: '테스트커머스', stage: 'B PRD 승인 대기', pending: 1, next: 'PRD 승인 받기' })
})

test('UI 문구 · 화면 시안 제외', async () => {
  expect(checkEndings('- 0건: 「조회된 내용이 없습니다」\n- 토스트 "잠시 후 다시 시도해 주세요"\n| 옵션 | 없음 |\n- 변동 없음\n', false).count).toBe(1)
  expect(isScreen('samples/pipeline/D3_screen-design/pc/FO-SB-PW-OR-00001.html')).toBe(true)
  expect(isScreen('output/tcm/E. 디자인/pc/FO-01.html')).toBe(true)
  expect(isScreen('samples/pipeline/G1_review/TCM-DG-QA검토리포트-v0.2-20261203.html')).toBe(false)
})
