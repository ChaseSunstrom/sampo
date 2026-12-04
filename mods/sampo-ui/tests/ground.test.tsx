import { expect, mock, test } from 'claude-code/testing'
import type { On } from 'claude-code'

import { BOARD } from '../hooks/board-palette'
import { setPalette } from '../hooks/kit'
import type { FmView } from '../types'
import BUSY from './fixtures/board-busy'

// T-1217: Claude Code paints the docked pane's ground itself, so a Raster chart whose cells carry the terminal-default
// sentinel (bg 0x01000000) showed as a darker patch on it. The pane is one surface: it opens with an explicit
// backgroundColor in every palette, and no Raster cell inside it (drawn or blitted) carries the sentinel. The chat
// rows and the band, outside the pane, keep the terminal default.
const DEFAULT_BG = 0x01000000
const HOST_GROUND = 0x262626 // what Claude Code paints a docked pane when the mod names none
const hexOf = (c: number) => `#${c.toString(16).padStart(6, '0')}`

type Opts = Record<string, unknown>
const PALETTES: { name: string; options: Opts; ground: number }[] = [
  { name: 'default (the Board)', options: {}, ground: BOARD.bg },
  { name: 'forge', options: { look: 'forge' }, ground: HOST_GROUND },
  { name: 'cb', options: { palette: 'cb' }, ground: HOST_GROUND },
  { name: 'riso', options: { palette: 'riso' }, ground: HOST_GROUND },
]

function world(on: On, page: string) {
  const clock = mock.clock(on)
  mock.store(on, { page })
  mock.env(on, { FOREMAN_FM: 'fm', HOME: '/home/u' })
  const opened: Record<string, unknown>[] = []
  const blits: { key: string; requestId: string; cells: string }[] = []
  on('process.run', async (_$, e) => ({
    value: { exitCode: 0, stdout: e.argv[1] === 'ui' ? JSON.stringify(BUSY as unknown as FmView) : 'ok', stderr: '', isStdoutTruncated: false, isStderrTruncated: false },
  }))
  on('ui.panes', async () => ({ value: [] }))
  on('session.id', async () => ({ value: 'sess-1' }))
  on('ui.open', async (_$, e) => {
    opened.push(e as unknown as Record<string, unknown>)
    return { value: { isPlaced: true } }
  })
  on('ui.toast', async () => ({ value: undefined }))
  on('ui.blit', async (_$, e) => {
    const b = e as unknown as { key: string; requestId: string; cells: string }
    blits.push({ key: b.key, requestId: b.requestId, cells: b.cells })
    return { value: {} }
  })
  on('session.usage', async () => ({ value: { startedAt: 0, context: { window: 1000, percent: 30 }, rateLimits: [], cost: { usd: 1.5 } } }))
  on('agent.list', async () => ({ value: [] }))
  on('command.register', async (_$, e) => ({ value: { command: e.name } }))
  on('tool.call', async () => ({ result: {} }))
  on('session.start', async (_$, e) => ({ cwd: e.cwd }))
  on('turn.start', async (_$, e) => ({ turnId: e.turnId }))
  on('turn.complete', async () => ({ text: '' }))
  on('ui.render', async ($, e) => {
    const { Text } = $.ui.resolve(e)
    return <Text>engine</Text>
  })
  return { clock, opened, blits }
}

const decode = (b64: string) => {
  const bin = atob(b64)
  const view = new DataView(new Uint8Array([...bin].map(c => c.charCodeAt(0))).buffer)
  const out: number[] = [] // the bg of each cell
  for (let i = 0; i < bin.length; i += 12) out.push(view.getUint32(i + 8, true))
  return out
}

const PANE = {
  plugin: 'sampo-ui', surface: 'terminal', component: 'Pane', requestId: 'foreman',
  props: { title: 'Sampo', isFocused: true, bodyColumns: 120, placement: 'dock', scroll: { offset: 0, bodyRows: 90 }, view: {} },
} as never
const BAND = {
  plugin: 'sampo-ui', surface: 'terminal', component: 'AbovePrompt', requestId: 'band-1',
  props: { hasSurvey: false, isWorking: true, maxRows: 14, bodyColumns: 140, scroll: { offset: 0, bodyRows: 14 }, view: {} },
} as never

for (const { name, options, ground } of PALETTES)
  for (const page of ['board', 'details']) {
    test(`pane is one surface in the ${name} palette, ${page} page: no Raster cell keeps the terminal default (T-1217)`, { timeoutMs: 60000, options }, async ($, on) => {
      const { clock, opened, blits } = world(on, page)
      await $.session.start({ cwd: '/repo', surface: 'terminal', isInteractive: true })
      await $.turn.start({ text: 'go', turnId: 't1' }) // live work: the pane registers what moves
      await $.tool.call({ tool: 'Bash', command: 'make build', description: 'build' })
      await clock.advance(100)
      // openPane names the ground in every palette, not only the Board's
      await $.command.run({ command: 'fm', args: '', origin: { kind: 'composer' }, presentation: { isFullscreen: false, columns: 200 } })
      expect(opened.some(o => o.backgroundColor === hexOf(ground))).toBe(true)

      const ui = await $.ui.mount(PANE)
      await clock.advance(500)
      const rasters = await ui.findAll({ type: 'Raster' })
      expect(rasters.length).toBeGreaterThan(0)
      const cellsIn = rasters.flatMap(r => decode(String(r.props.cells)))
      expect(cellsIn.filter(bg => bg === DEFAULT_BG).length).toBe(0) // no patch of the terminal's own background
      expect(cellsIn.some(bg => bg === ground)).toBe(true) // the charts carry the pane's ground
      // what moves is blitted into the pane: its cells carry the ground too
      const moved = blits.filter(b => b.requestId === 'foreman')
      expect(moved.length).toBeGreaterThan(0)
      expect(moved.flatMap(b => decode(b.cells)).filter(bg => bg === DEFAULT_BG).length).toBe(0)
      await ui.unmount()

      // outside the pane (the band) the charts keep the terminal default, and the pane's ground does not leak into it
      const band = await $.ui.mount(BAND)
      const outside = (await band.findAll({ type: 'Raster' })).flatMap(r => decode(String(r.props.cells)))
      expect(outside.some(bg => bg === DEFAULT_BG)).toBe(true)
      await band.unmount()
      setPalette('default')
    })
  }

test('the pane ground does not leak: a band drawn while the pane draws keeps the terminal default (T-1217)', { timeoutMs: 60000 }, async ($, on) => {
  const { clock } = world(on, 'details')
  await $.session.start({ cwd: '/repo', surface: 'terminal', isInteractive: true })
  await $.turn.start({ text: 'go', turnId: 't1' })
  await clock.advance(100)
  const [pane, band] = await Promise.all([$.ui.mount(PANE), $.ui.mount(BAND)]) // the draws interleave at their awaits
  const inBand = (await band.findAll({ type: 'Raster' })).flatMap(r => decode(String(r.props.cells)))
  const inPane = (await pane.findAll({ type: 'Raster' })).flatMap(r => decode(String(r.props.cells)))
  expect(inBand.some(bg => bg === DEFAULT_BG)).toBe(true)
  expect(inPane.filter(bg => bg === DEFAULT_BG).length).toBe(0)
  await pane.unmount()
  await band.unmount()
})
