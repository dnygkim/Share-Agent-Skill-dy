export type Summary = { project: string; stage: string; pending: number; next: string }
export type Check = { at: number; files: number; warnings: number; first: string }

declare module 'claude-code' {
  interface PluginState {
    'si-lifecycle': {
      root: string | null
      summary: Summary | null
      check: Check | null
      isHidden: boolean
    }
  }
}
