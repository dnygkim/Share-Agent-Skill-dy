export type Summary = { harness: string; project: string; stage: string; pending: number }
export type Check = { at: number; files: number; warnings: number; first: string }

declare module 'claude-code' {
  interface PluginState {
    'dy-harness': {
      root: string | null
      summary: Summary | null
      check: Check | null
      isHidden: boolean
    }
  }
}
