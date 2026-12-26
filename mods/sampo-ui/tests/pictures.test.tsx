import { expect, mock, test } from 'claude-code/testing'
import type { On } from 'claude-code'

import { canvas, narrow } from '../hooks/canvas'
import { C, cells, gridRows, setPalette } from '../hooks/kit'
import type { FmView } from '../types'
import BUSY from './fixtures/board-busy'
import TASK from './fixtures/board-task'
import { mapLayout, mapPicture, type Station } from '../hooks/map'

// T-3701 (rework): the pane's board page, a top bar over the live page Board's nine panels and SESSIONS in a grid, each a picture drawn in
// pixels (half blocks, two a cell; braille for fine dots and hairlines).

const decode = (b64: string) => {
  const bin = atob(b64)
  const view = new DataView(new Uint8Array([...bin].map(c => c.charCodeAt(0))).buffer)
  const out: { ch: string; fg: number; bg: number }[] = []
  for (let i = 0; i < bin.length; i += 12)
    out.push({ ch: String.fromCodePoint(view.getUint32(i, true)), fg: view.getUint32(i + 4, true), bg: view.getUint32(i + 8, true) })
  return out
}
const textOf = (cells: { ch: string }[]) => cells.map(c => c.ch).join('')
test('canvas: two pixels a cell as a half block, words over them, rounded boxes in cells', () => {
  setPalette('default')
  const cv = canvas(3, 2)
  cv.dot(0, 0, 0xff0000)
  cv.dot(0, 1, 0x00ff00)
  cv.write(1, 1, 'ab', 0x123456)
  const drawn = decode(cv.cells())
  expect(drawn[0]).toEqual({ ch: '▀', fg: 0xff0000, bg: 0x00ff00 }) // the top pixel the glyph, the bottom one the ground
  expect(drawn[1]).toEqual({ ch: ' ', fg: C.bg, bg: C.bg }) // the ground
  expect([drawn[4]!.ch, drawn[5]!.ch, drawn[4]!.fg]).toEqual(['a', 'b', 0x123456])
  const box = canvas(4, 3)
  box.box(0, 0, 4, 3, 0xffffff)
  expect(textOf(decode(box.cells()))).toBe('╭──╮│  │╰──╯')
  expect(narrow('a日‮b́')).toBe('a·b') // a wide glyph one cell, no bidi override or mark
})

test('canvas: lines and curves reach both ends; a trapezoid fills between its edges; a glow fades out', () => {
  setPalette('default')
  const cv = canvas(10, 5)
  cv.curve([[0, 0], [5, 0], [5, 9], [9, 9]], 0xff0000)
  cv.trap(2, 6, 1, 8, 4, 5, 0x00ff00, 1, 0x0000ff)
  const px = (x: number, y: number) => { const c = decode(cv.cells())[Math.floor(y / 2) * 10 + x]!; return y % 2 ? (c.ch === '▀' ? c.bg : c.fg) : c.ch === '▀' ? c.fg : c.bg }
  expect(px(0, 0)).toBe(0xff0000)
  expect(px(9, 9)).toBe(0xff0000)
  expect(px(4, 4)).toBe(0x00ff00) // inside the gate
  expect([px(2, 1), px(2, 8), px(6, 4), px(6, 5)]).toEqual([0x0000ff, 0x0000ff, 0x0000ff, 0x0000ff]) // its outline: each side whole
  const g = canvas(9, 5)
  g.glow(4, 5, 4, 0xffffff, 1)
  const cells = decode(g.cells())
  expect(cells[2 * 9 + 4]!.fg).not.toBe(C.bg) // lit at the centre
  expect(cells[0]!.fg).toBe(C.bg) // nothing at a corner
})

test('the fine layer: braille dots two across and four down a cell, coloured by the brightest; text over them', () => {
  setPalette('default')
  const cv = canvas(2, 1)
  cv.fdot(0, 0, 0xff0000, 0.4) // the cell's top-left dot …
  cv.fdot(0.5, 1.5, 0x00ff00, 1) // … and its bottom-right one, brighter
  const [a, b] = decode(cv.cells())
  expect(a!.ch).toBe(String.fromCharCode(0x2800 + 0x01 + 0x80))
  expect(a!.fg).toBe(0x00ff00)
  expect(b).toEqual({ ch: ' ', fg: C.bg, bg: C.bg })
  cv.write(0, 0, 'x', 0x123456)
  expect(decode(cv.cells())[0]!.ch).toBe('x')
})

function world(on: On, view: unknown, store?: Record<string, unknown>) {
  mock.clock(on)
  mock.store(on, store ?? { page: 'board' }) // T-12888: the map is the first page now; these tests are the board's
  mock.env(on, { FOREMAN_FM: 'fm', HOME: '/home/u' })
  on('process.run', async ($, e) => {
    const at = e.argv.indexOf('--kit')
    const cols = at < 0 ? 0 : Number(e.argv[at + 1])
    const panels = ['lanes', 'train', 'cpu', 'loop'].map((key,i) => ({key,n:i+1,title:key,kind:'load',accent:i,what:key,stat:'ok',foot:'snapshot'}))
    const frames = e.argv.includes('--kit-have') ? undefined :
      Object.fromEntries(panels.map(p => [p.key,[cells(Array.from({length:cols}, () => [' ',C.ink,C.bg] as const))]]))
    const kit = cols ? {cols,digest:'test',panels,frames} : undefined
    return { value: { exitCode: 0, stdout: e.argv[1] === 'ui' ? JSON.stringify({...view as FmView,kit}) : 'ok',
      stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
  })
  on('ui.panes', async () => ({ value: [{id:'foreman',isShown:true}] as never }))
  on('session.id', async () => ({ value: 'sess-1' }))
  on('ui.open', async () => ({ value: { isPlaced: true } }))
  on('ui.toast', async () => ({ value: undefined }))
  on('ui.blit', async () => ({ value: undefined }))
  on('session.usage', async () => ({ value: { startedAt: 0, context: { window: 1000, percent: 30 }, rateLimits: [], cost: { usd: 1.5 } } }))
  on('agent.list', async () => ({ value: [] }))
  on('command.register', async ($, e) => ({ value: { command: e.name } }))
  on('tool.call', async () => ({ result: {} }))
  on('session.start', async ($, e) => ({ cwd: e.cwd }))
  on('ui.render', async ($, e) => {
    const { Text } = $.ui.resolve(e)
    return <Text>engine</Text>
  })
}
const PANE = (bodyColumns: number, bodyRows: number, surface = 'terminal', offset = 0) => ({
  plugin: 'sampo-ui', surface, component: 'Pane', requestId: 'foreman',
  props: { title: 'Sampo', isFocused: true, bodyColumns, placement: 'dock', scroll: { offset, bodyRows }, view: {} },
}) as never
type Mounted = { findAll: (q: { type: string }) => Promise<{ key?: unknown; props: Record<string, unknown> }[]> }
const pics = async (ui: Mounted) => (await ui.findAll({ type: 'Raster' })).map(r => String(r.key)).filter(k => /^panel-.*-pic$/.test(k))
const width = async (ui: Mounted, k: string) => Number((await ui.findAll({ type: 'Raster' })).find(r => r.key === `panel-${k}-pic`)!.props.columns)

test('the grid never leaves a slot empty: 9, 10 and 11 panels in 1, 2 and 3 columns, every row the full width', () => {
  for (const n of [9, 10, 11])
    for (const cols of [1, 2, 3]) {
      const rows = gridRows(n, cols, 100, 2)
      expect([n, cols, rows.flat().length]).toEqual([n, cols, n])
      for (const [i, r] of rows.entries()) {
        expect([n, cols, i, r.reduce((t, w) => t + w, 0) + (r.length - 1) * 2]).toEqual([n, cols, i, 100]) // full width
        expect([n, cols, i, i < rows.length - 1 ? r.length === cols : r.length >= 1 && r.length <= cols]).toEqual([n, cols, i, true])
      }
    }
  expect(gridRows(10, 3, 100, 2).at(-1)).toEqual([100]) // one left over spans the row
  expect(gridRows(11, 3, 100, 2).at(-1)).toEqual([49, 49]) // two split it
})

test('Board starts with words, then mounts its feed in the chosen layout and keeps a digest-only refresh', async ($, on) => {
  world(on, { ...BUSY, board_layout: {order:['cpu','train'],hidden:['loop'],span:{cpu:2}} })
  await $.session.start({ cwd: '/repo', surface: 'terminal', isInteractive: true })
  const ui = await $.ui.mount(PANE(120,90))
  expect(await ui.find({key:'kit-wait'})).toBeDefined()
  expect(await ui.find({key:'kit-loading'})).toBeDefined()
  await ui.press({key:'refresh'})
  for (const k of ['cpu', 'train','lanes']) {
    expect(await ui.find({key:'panel-' + k + '-head'})).toBeDefined()
    expect(await ui.find({key:'panel-' + k + '-foot'})).toBeDefined()
  }
  expect(await pics(ui)).toEqual(['panel-cpu-pic','panel-train-pic','panel-lanes-pic'])
  expect(await width(ui,'cpu')).toBe(58)
  expect(await ui.find({key:'kit-loading'})).toBeUndefined()
  await ui.press({key:'refresh'})
  expect((await pics(ui)).length).toBe(3)
  await ui.press({key:'fm-page'})
  expect(await ui.find({key:'queue-head'})).toBeDefined()
  await ui.press({key:'fm-page'})
  expect(await ui.find({key:'map-pic'})).toBeDefined()
  await ui.unmount()
})

test('T-3739: a span packs a row by columns and shares its width by span; none keeps the old grid', () => {
  expect(gridRows(4, 3, 100, 2, [2, 1, 1, 1])).toEqual([[66, 32], [49, 49]]) // 2+1 fills a row; 1+1 split the last
  expect(gridRows(3, 3, 100, 2, [3, 5, 1])).toEqual([[100], [100], [100]]) // 3 is a row; 5 is held to the columns
  expect(gridRows(10, 3, 100, 2, Array(10).fill(1))).toEqual(gridRows(10, 3, 100, 2))
})

test('the top bar: SAMPO, the project and the counts; the task as the NOW strip; a callout with key caps when you are needed', async ($, on) => {
  world(on, BUSY)
  await $.session.start({ cwd: '/repo', surface: 'terminal', isInteractive: true })
  const ui = await $.ui.mount(PANE(104, 60))
  for (const k of ['head-bar', 'head-now', 'now-title', 'head-callout', 'callout-keys']) expect([k, !!(await ui.find({ key: k }))]).toEqual([k, true])
  for (const t of [/SAMPO/, /demo-1a2b3c/, / queued/, /T-0009 plan awaits your yes/]) expect([String(t), !!(await ui.find({ type: 'Text', text: t }))]).toEqual([String(t), true])
  expect([!!(await ui.find({ key: 'att-approve-T-0009' })), !!(await ui.find({ key: 'review-T-0009' }))]).toEqual([true, true]) // [a] approve, [s] show
  for (const k of ['fm-page', 'next', 'drive']) expect([k, !!(await ui.find({ key: k }))]).toEqual([k, true]) // the footer's key caps
  await ui.unmount()
})

test('the top bar with nothing needing you: the NOW strip, no callout', async ($, on) => {
  world(on, { ...TASK, queue: (TASK.queue as { waits?: string | null }[]).filter(q => !q.waits), checks: null, signals: [], approvals: [] })
  await $.session.start({ cwd: '/repo', surface: 'terminal', isInteractive: true })
  const quiet = await $.ui.mount(PANE(104, 60))
  expect([await quiet.find({ key: 'head-callout' }), !!(await quiet.find({ key: 'head-now' }))]).toEqual([undefined, true]) // nothing needs you: no callout
  await quiet.unmount()
})

test('without kit data desktop still has an empty-state line and its controls', async ($, on) => {
  world(on, TASK)
  await $.session.start({ cwd: '/repo', surface: 'terminal', isInteractive: true })
  const desk = await $.ui.mount(PANE(120, 90, 'desktop'))
  expect((await pics(desk)).length).toBe(0)
  expect(await desk.find({key:'kit-wait'})).toBeDefined()
  expect(await desk.find({key:'kit-loading'})).toBeUndefined()
  expect(await desk.find({key:'fm-page'})).toBeDefined()
  await desk.unmount()
})

// T-12888: the map page (after Lot Map): the first page, one calm picture in place of the nine panels
test('T-12888: the map is the first page: one picture, every panel a station on it with its facts', { timeoutMs: 30000 }, async ($, on) => {
  world(on, BUSY, {}) // nothing stored: the default page
  await $.session.start({ cwd: '/repo', surface: 'terminal', isInteractive: true })
  const ui = await $.ui.mount(PANE(120, 60))
  const map = await ui.find({ key: 'map-pic' })
  expect([!!map, (await pics(ui)).length]).toEqual([true, 0])
  const cells = textOf(decode(String((map as unknown as { props: { cells: string } }).props.cells)))
  for (const name of ['YOU', 'LANES', 'MERGE TRAIN', 'CPU', 'LIBRARY', 'MODELS', 'SAMPO', 'STATE', 'SESSIONS', 'TESTS']) expect([name, cells.includes(name)]).toEqual([name, true])
  await ui.unmount()
})

test('T-12888: the map draws a fixed number of things: more work changes its words, never its shape', () => {
  const station = (n: number): Station => ({ key: 'lanes', name: 'LANES', head: `${n} lanes`, line: `building ${n}`, color: C.accent2, hot: true })
  const few = { core: null, stations: Array.from({ length: 10 }, () => station(2)), working: true }
  const many = { core: null, stations: Array.from({ length: 10 }, () => station(200)), working: true }
  expect(mapLayout(104, 30, 10).nodes.length).toBe(10)
  // the shape takes only the station count: the same places for 2 lanes and 200, so the words are all that change
  const shape = (cells: string) => decode(cells).map(c => (/[⠀-⣿]/.test(c.ch) ? 'b' : c.ch === ' ' || c.ch === '▀' ? '.' : 't')).join('')
  const sameText = (x: string, y: string) => {
    const [sx, sy] = [shape(x), shape(y)]
    return sx.length === sy.length && [...sx].every((c, i) => c === sy[i] || c === 't' || sy[i] === 't') // only words differ
  }
  expect(sameText(mapPicture(104, 30, few).cells, mapPicture(104, 30, many).cells)).toBe(true)
  // tiny or odd sizes never throw or write past the picture
  for (const [c, r, n] of [[10, 2, 10], [70, 12, 1], [70, 12, 0], [71, 13, 7]] as const) expect(() => mapPicture(c, r, { ...few, stations: few.stations.slice(0, n) })).not.toThrow()
  const a = mapPicture(104, 30, few), b = mapPicture(104, 30, many)
  expect([a.cells.length > 0, b.cells.length > 0, !!a.live, !!b.live]).toEqual([true, true, true, true])
  // the moving layer is timed by the clock: two moments a frame apart differ, the same moment is the same frame
  expect(a.live!(1.0) === a.live!(1.0)).toBe(true)
  expect(a.live!(1.0) === a.live!(1.5)).toBe(false)
  // T-13662: nothing busy still moves, slowly: the comet, and the rails with a figure (the host's picture stays still at idle)
  const idle = mapPicture(104, 30, { core: null, stations: few.stations.map(s => ({ ...s, hot: false })), working: false })
  expect([!!idle.live, idle.live!(1.0) === idle.live!(1.5)]).toEqual([true, false])
})
