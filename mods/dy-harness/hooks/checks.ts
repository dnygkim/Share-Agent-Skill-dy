// dy-harness — 순수 점검 로직 ($ 없음 · 시험 대상)
// 기준: 전역 규칙(산출물 파일명 · HTML 수정 이력 메타 · 서술형/ㅁ 어미 금지 · 자기완결 단일 HTML)
// 파일명 · 수정 이력 · 어미 판정은 PJT-SI-Lifecycle 의 si-lifecycle mod 와 같은 기준을 쓴다

export type Finding = { kind: '파일명' | '수정 이력' | '어미' | '자기완결'; text: string }

const STAGE_CODES = /^(PM|AN|DG|IM|TE|DE|ET)$/

/** 확장자 뺀 파일 이름. 버전 조각(-v숫자)이 있는 이름만 산출물 파일명으로 본다 */
export function checkName(base: string): Finding[] {
  if (!/-v\d/.test(base)) return []
  const out: Finding[] = []
  const add = (text: string) => out.push({ kind: '파일명', text })
  if (/\s/.test(base)) add('공백 포함')
  if (/(최종|수정본|진짜|final|copy|복사본)/i.test(base)) add('「최종 · 수정본」류 접미사')
  const m = base.match(/^(.+)-v(\d+)\.(\d+)-(\d{8})$/)
  if (!m) {
    add('「…-v0.1-YYYYMMDD」 끝맺음 아님')
    return out
  }
  const parts = (m[1] ?? '').split('-')
  if (parts.length > 3) add('하이픈 조각 과다 — 하이픈은 조각 구분 전용')
  if (parts.length === 3 && !STAGE_CODES.test(parts[1] ?? '')) add('단계코드 「' + (parts[1] ?? '') + '」 — PM · AN · DG · IM · TE · DE · ET 중 하나')
  if (parts.length < 2) add('조각 부족 — 프로젝트코드-단계코드-문서명 또는 업무명-문서명')
  const doc = parts[parts.length - 1] ?? ''
  if (doc.split('_').length > 3) add('문서명 밑줄 뎁스 3단 이상 — 최대 2단')
  const d = m[4] ?? ''
  const mo = Number(d.slice(4, 6))
  const da = Number(d.slice(6, 8))
  if (mo < 1 || mo > 12 || da < 1 || da > 31) add('작성일자 ' + d + ' 날짜 아님')
  return out
}

/** todays: 오늘로 인정할 YYYYMMDD 목록(현지 · UTC 차이 흡수) */
export function checkRevision(html: string, todays: readonly string[]): Finding[] {
  const out: Finding[] = []
  const add = (text: string) => out.push({ kind: '수정 이력', text })
  const head = html.slice(0, 200000)
  const rev = head.match(/<meta\s+name=["']revision["']\s+content=["'](\d{8})["']/i)
  if (!rev) add('<meta name="revision"> 없음')
  else if (!todays.includes(rev[1] ?? '')) add('revision ' + (rev[1] ?? '') + ' — 오늘 날짜 아님')
  const block = head.match(/═══\s*수정 이력[^═\n]*═══([\s\S]*?)-->/)
  if (!block) add('<head> 「═══ 수정 이력 ═══」 주석 블록 없음')
  else {
    const first = (block[1] ?? '').match(/\[(\d{8})\]/)
    if (!first) add('수정 이력 블록에 [YYYYMMDD] 줄 없음')
    else if (!todays.includes(first[1] ?? '')) add('수정 이력 맨 위 줄 ' + (first[1] ?? '') + ' — 오늘 줄 미추가')
  }
  return out
}

/** 자기완결 단일 HTML: 로컬 .css 링크 · 로컬 절대경로 참조 */
export function checkSelfContained(html: string): Finding[] {
  const out: Finding[] = []
  const add = (text: string) => out.push({ kind: '자기완결', text })
  const body = html.replace(/<!--[\s\S]*?-->/g, '')
  const links = body.match(/<link\b[^>]*>/gi) ?? []
  for (const l of links) {
    if (!/rel=["']?stylesheet/i.test(l)) continue
    const href = l.match(/href=["']([^"']+)["']/i)?.[1] ?? ''
    if (href && !/^(https?:)?\/\//i.test(href) && !/^data:/i.test(href)) add('로컬 .css 링크 「' + href.slice(0, 50) + '」 — <style> 인라인 대상')
  }
  const abs = body.match(/(?:src|href)=["'](?:file:\/\/|[A-Za-z]:[\\/]|\/(?:Users|home)\/)[^"']*["']/gi) ?? []
  if (abs.length) add('로컬 절대경로 참조 ' + abs.length + '건 「' + (abs[0] ?? '').slice(0, 50) + '」')
  return out
}

/** 슬라이드 덱(<section class="slide">) — 문체는 하네스의 check_style.pl 담당 */
export function isDeck(html: string): boolean {
  return (html.match(/<section\b[^>]*class=["'][^"']*\bslide\b/gi) ?? []).length >= 3
}

export type Line = { line: number; text: string }

const blank = (s: string) => s.replace(/[^\n]/g, '')
const INLINE = /^(a|b|strong|em|i|u|span|mark|small|sup|sub|abbr|s|del|ins|kbd|q)$/i

function decode(s: string): string {
  return s
    .replace(/&nbsp;/g, ' ').replace(/&middot;/g, '·').replace(/&lt;/g, '<').replace(/&gt;/g, '>')
    .replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&amp;/g, '&')
}

/** 본문 글 조각을 줄 번호와 함께. 코드 · 스타일 · 스크립트 · 주석 · Mermaid는 뺀다 */
export function textSegments(src: string, isHtml: boolean): Line[] {
  let s = src
  const out: Line[] = []
  if (isHtml) {
    s = s.replace(/<(style|script|pre|code|svg|textarea)\b[\s\S]*?<\/\1>/gi, blank)
      .replace(/<!--[\s\S]*?-->/g, blank)
      .replace(/<(div|pre)\b[^>]*class=["'][^"']*mermaid[^"']*["'][^>]*>[\s\S]*?<\/\1>/gi, blank)
      .replace(/<\/?([a-zA-Z][\w-]*)\b[^>]*>/g, (_t, name: string) => (INLINE.test(name) ? '' : '\u0001'))
    s.split('\n').forEach((ln, i) => {
      for (const seg of ln.split('\u0001')) {
        const t = decode(seg).trim()
        if (t) out.push({ line: i + 1, text: t })
      }
    })
    return out
  }
  s = s.replace(/^(\x60{3}|~{3})[\s\S]*?^\1.*$/gm, blank).replace(/<!--[\s\S]*?-->/g, blank)
  s.split('\n').forEach((ln, i) => {
    const t = ln.replace(/\x60[^\x60]*\x60/g, '').replace(/!?\[([^\]]*)\]\([^)]*\)/g, '$1').replace(/<[^>]+>/g, ' ')
    if (/^\s*\|?\s*:?-{3,}/.test(t)) return
    const cells = t.includes('|') ? t.split('|') : [t]
    for (const c of cells) {
      const v = decode(c).replace(/^\s*(#{1,6}|[-*+]|>|\d+[.)])\s+/, '').replace(/[*_~]{1,3}/g, '').trim()
      if (v) out.push({ line: i + 1, text: v })
    }
  })
  return out
}

const VALUE_OK = /^(없음|해당\s?없음|있음)$/
const NARR = /(니다|십시오|하세요|주세요|해요|에요|예요|[가-힣]다)$/
const NARR_OK = /(마다|보다|바다|판다|소다|다다)$/
const NOMI_SIMPLE = /([가-힣])(함|됨|둠|씀|짐|줌|봄|따름|다름|모름)$/
const NOMI_SIMPLE_OK = /(포함|함께|보관함|수신함|발신함|우편함|사물함|이름|기름|여름|무름)$/
const NOMI_EUM = /(있|없|않|했|였|었|았|겠|됐|받|같|맞|많|높|낮|좋|적|작|늦|넓|좁|짧|싫|옳|쉽)음$/
const NOMI_IM = /[가-힣]임$/
const NOMI_IM_OK = /(타임|게임|네임|프레임|프라임|스킴|런타임|책임|위임|선임|담임|취임|부임|재임|일임|모임|클레임|패러다임)$/

/** 서술형 · ㅁ 명사화 어미 후보 */
export function checkEndings(src: string, isHtml: boolean): { count: number; findings: Finding[] } {
  const hits: string[] = []
  for (const { line, text } of textSegments(src, isHtml)) {
    // 따옴표 안 = UI 문구 · 인용 → 제외 (닫히지 않은 여는 따옴표 뒤도 제외)
    const unq = text
      .replace(/「[^」]*」|『[^』]*』|"[^"]*"|“[^”]*”|‘[^’]*’/g, ' ')
      .replace(/[「『"“‘][^」』"”’]*$/, ' ')
    const tail = unq.replace(/[\s.。!?…)\]」』"'”’:;,·]+$/u, '')
    if (VALUE_OK.test(tail)) continue
    if (tail.length < 2 || !/[가-힣]$/.test(tail)) continue
    let why = ''
    if (NARR.test(tail) && !NARR_OK.test(tail)) why = '서술형'
    else if ((NOMI_SIMPLE.test(tail) && !NOMI_SIMPLE_OK.test(tail)) || NOMI_EUM.test(tail) || (NOMI_IM.test(tail) && !NOMI_IM_OK.test(tail))) why = 'ㅁ 어미'
    if (!why) continue
    hits.push('L' + line + ' ' + why + ' 「…' + tail.slice(-16) + '」')
  }
  const shown = hits.slice(0, 8).map(text => ({ kind: '어미' as const, text }))
  if (hits.length > 8) shown.push({ kind: '어미', text: '외 ' + (hits.length - 8) + '건' })
  return { count: hits.length, findings: shown }
}

/** 점검 대상: output/ 아래 .html · .md (보관 · 수집 · 증적 · 제출 폴더 제외). rel = 하네스 폴더 기준 경로(슬래시) */
export function scopeOf(rel: string): 'deliverable' | null {
  if (!/^output\//.test(rel)) return null
  if (/(^|\/)(old|research|refs|render|toc|submit|evidence|assets|node_modules)\//.test(rel)) return null
  if (/(^|\/)README\.md$/i.test(rel)) return null
  return /\.(html|md)$/i.test(rel) ? 'deliverable' : null
}

export type Entry = { name: string; kind: 'file' | 'dir' | 'other' }

/** _workspace/{프로젝트}/ 안의 단계 파일 이름(NN_이름) → 가장 뒤 단계 표기. r{n}/ 폴더가 있으면 차수 병기 */
export function stageOf(entries: readonly Entry[]): string {
  let best = ''
  let bestKey = ''
  let round = 0
  for (const it of entries) {
    if (it.kind === 'dir') {
      const r = it.name.match(/^r(\d+)$/)
      if (r) round = Math.max(round, Number(r[1]))
      continue
    }
    const m = it.name.match(/^(\d{2})([a-z]?)_([^.]+)\.(md|json|html)$/)
    if (!m) continue
    const key = (m[1] ?? '') + (m[2] ?? '')
    if (key > bestKey) {
      bestKey = key
      best = key + '_' + (m[3] ?? '')
    }
  }
  if (!best && !round) return '단계 파일 없음'
  return (best || '단계 파일 없음') + (round > 0 ? ' · ' + round + '차' : '')
}

/** STATE.md [확인 필요] 레지스터의 OPEN 건수 */
export function countOpen(stateMd: string): number {
  return (stateMd.match(/^\|\s*Q-\d+\s*\|\s*OPEN\s*\|/gm) ?? []).length
}

/** 명령 인자 나누기 — 따옴표 묶음 유지 */
export function splitArgs(s: string): string[] {
  const out: string[] = []
  const re = /"([^"]*)"|'([^']*)'|(\S+)/g
  let m: RegExpExecArray | null
  while ((m = re.exec(s)) !== null) out.push(m[1] ?? m[2] ?? m[3] ?? '')
  return out
}

export function ymd(ms: number, utc: boolean): string {
  const d = new Date(ms)
  const y = utc ? d.getUTCFullYear() : d.getFullYear()
  const mo = (utc ? d.getUTCMonth() : d.getMonth()) + 1
  const da = utc ? d.getUTCDate() : d.getDate()
  return String(y) + String(mo).padStart(2, '0') + String(da).padStart(2, '0')
}
/** 한국 시간 기준 오늘 + 현지 · UTC (맥 · 윈도우 · 시간대 차이 흡수) */
export function todays(ms: number): string[] {
  return [...new Set([ymd(ms + 9 * 3600e3, true), ymd(ms, false), ymd(ms, true)])]
}
