// si-lifecycle — 순수 점검 로직 ($ 없음 · 시험 대상)
// 전역 규칙: 산출물 파일명 · HTML 수정 이력 메타 · 서술형/ㅁ 어미 금지 · Windows/macOS 동일 동작

export type Finding = { kind: '파일명' | '수정 이력' | '어미' | 'OS 전용'; text: string }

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
  const head = html.slice(0, 40000)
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
    let t = ln.replace(/\x60[^\x60]*\x60/g, '').replace(/!?\[([^\]]*)\]\([^)]*\)/g, '$1').replace(/<[^>]+>/g, ' ')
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
const NOMI_IM_OK = /(타임|게임|네임|프레임|프라임|스킴|런타임|리스크임|짐임|체크임|임임)$/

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
  const shown = hits.slice(0, 10).map(text => ({ kind: '어미' as const, text }))
  if (hits.length > 10) shown.push({ kind: '어미', text: '외 ' + (hits.length - 10) + '건' })
  return { count: hits.length, findings: shown }
}

const OS_RULES: readonly [RegExp, string][] = [
  [/(^|[\s"'\x60(=])[A-Za-z]:[\\/]/, '드라이브 문자 절대경로'],
  [/%(LOCALAPPDATA|APPDATA|USERPROFILE|TEMP|HOMEPATH|PROGRAMFILES)%/i, 'cmd 환경변수 표기'],
  [/\$env:[A-Za-z_]/, 'PowerShell 환경변수'],
  [/\b(powershell|pwsh)(\.exe)?\b/i, 'PowerShell 전용 실행'],
  [/\bcmd(\.exe)?\s+\/[ck]\b/i, 'cmd 전용 실행'],
  [/(^|\s)py\s+-3\b/, 'py 런처(Windows 전용)'],
  [/(^|[\s"'\x60(=])\/(Users|home)\/[A-Za-z]/, '사용자 홈 절대경로'],
  [/\bopen\s+-a\b/, 'macOS 전용 open -a'],
  [/\bos\.startfile\b|\bwinreg\b|\bmsvcrt\b|ctypes\.windll/, 'Windows 전용 파이썬 API'],
  [/\[\s*["']python3?["']\s*,/, '하드코딩 python 실행 — sys.executable 권장'],
]
const BOTH_OS = (l: string) => /(windows|윈도우|win32|powershell)/i.test(l) && /(mac|맥|darwin|bash|zsh|\.sh\b)/i.test(l)

/** rel: 리포 기준 경로(슬래시) */
export function checkCrossPlatform(src: string, rel: string): Finding[] {
  const hits: string[] = []
  src.split('\n').forEach((l, i) => {
    if (BOTH_OS(l)) return
    for (const [re, why] of OS_RULES) {
      if (re.test(l)) {
        hits.push('L' + (i + 1) + ' ' + why + ' 「' + l.trim().slice(0, 50) + '」')
        break
      }
    }
  })
  const out = hits.slice(0, 6).map(text => ({ kind: 'OS 전용' as const, text }))
  if (hits.length > 6) out.push({ kind: 'OS 전용', text: '외 ' + (hits.length - 6) + '건' })
  return out
}

/** 화면 시안 · 퍼블리싱 · 와이어처럼 UI 문구가 본문인 파일 → 어미 점검 제외 */
export function isScreen(rel: string): boolean {
  return /(^|\/)(D3_screen-design|D-3\. 화면설계|E_design|E\. 디자인|F_publishing|F\. 퍼블리싱|b2c|admin|pc|mobile|wire)\//.test(rel) ||
    /(flowmap|\.states|\.src)\.html$/i.test(rel)
}

/** 어떤 점검을 거칠 파일인지 */
export function scopeOf(rel: string): 'deliverable' | 'harness' | null {
  if (/(^|\/)(node_modules|__pycache__|\.git|assets|_workspace)\//.test(rel)) return null
  if (/^(output|samples)\//.test(rel)) return /\.(html|md)$/i.test(rel) && !/(^|\/)README\.md$/i.test(rel) ? 'deliverable' : null
  if (/^(HISTORY|THIRD-PARTY-NOTICES)\.md$/i.test(rel)) return null
  if (/^(scripts|rules|guides|templates|screen-spec-id|test-runner)\//.test(rel) || /^[^/]+$/.test(rel))
    return /\.(py|md|js|ts|mjs|json|sh|ps1|cmd|bat|toml|ya?ml)$/i.test(rel) ? 'harness' : null
  return null
}

export type Summary = { project: string; stage: string; pending: number; next: string }

function section(md: string, title: RegExp): string[] {
  const lines = md.split('\n')
  const i = lines.findIndex(l => /^##\s/.test(l) && title.test(l))
  if (i < 0) return []
  const out: string[] = []
  for (const l of lines.slice(i + 1)) {
    if (/^##\s/.test(l)) break
    out.push(l)
  }
  return out
}
const rows = (ls: string[]) =>
  ls.filter(l => /^\|/.test(l) && !/^\|\s*:?-{3,}/.test(l)).map(l => l.split('|').slice(1, -1).map(c => c.trim())).slice(1)

/** output/{slug}/progress.md → 표시 줄 요약 */
export function parseProgress(md: string): Summary {
  const name = md.match(/\|\s*서비스명\s*\|\s*([^|]+?)\s*\|/)?.[1] ?? '프로젝트'
  const st = rows(section(md, /단계 현황/)).filter(r => r.length >= 2)
  const cur = st.find(r => /진행|승인 대기/.test((r[1] ?? '')))
  let stage = ''
  if (cur) stage = (cur[0] ?? '') + ' ' + (cur[1] ?? '')
  else {
    const lastDone = st.map(r => /✓|대체|제외/.test((r[1] ?? ''))).lastIndexOf(true)
    const nxt = st.slice(lastDone + 1).find(r => !/^H-/.test((r[0] ?? '')))
    stage = lastDone < 0 ? '착수 전' : nxt ? '다음 ' + (nxt[0] ?? '') : '전 단계 완료'
  }
  const pending = rows(section(md, /가정/)).filter(r => r.length >= 4 && (r[1] ?? '') && !/(확정|해소|완료|반영|기각)/.test((r[3] ?? ''))).length
  const next = section(md, /다음 할 일/).map(l => l.replace(/^\s*[-*]\s*/, '').trim()).find(Boolean) ?? ''
  return { project: name, stage, pending, next }
}

/** samples/pipeline 폴더 이름 → 단계 표기 (G1_review → G-1) */
export function stageLabel(dir: string): string {
  const m = dir.match(/^([A-H])(\d)?_/)
  return m ? m[1] + (m[2] ? '-' + m[2] : '') : dir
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
