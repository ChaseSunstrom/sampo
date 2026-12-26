import {modelActivity} from '../hooks/map'
import { expect, mock, test } from 'claude-code/testing'
import type { On } from 'claude-code'

import { BOARD } from '../hooks/board-palette'
import { C, PALETTES, checkCells, histCells, layout, panelAccent, setPalette } from '../hooks/kit'
import type { FmView } from '../types'
import BUSY from './fixtures/board-busy'

// T-3701: the mod in the Board's look (the live page's Board, T-3659): its palette by default, every pane section a
// Board panel drawing its mechanism, the band a line of pills, the chat rows a chip per kind.

test('the default palette is the Board kit\'s, from board-tokens.json; forge keeps the old one', () => {
  setPalette('default')
  expect([C.bg, C.line, C.dim, C.muted, C.on]).toEqual([BOARD.bg, BOARD.line, BOARD.dim, BOARD.muted, BOARD.on])
  expect([C.accent, C.accent2, C.ok, C.err, C.agent, C.warn]).toEqual([BOARD.yellow, BOARD.cyan, BOARD.green, BOARD.red, BOARD.violet, BOARD.orange])
  expect([PALETTES.default.accent, PALETTES.default.ok]).toEqual([BOARD.yellow, BOARD.green])
  setPalette('forge')
  expect([C.accent, C.accent2, C.ok, C.err, C.hot, C.steel]).toEqual([0xffc24d, 0x6e9bff, 0x6fd8a0, 0xff85bc, 0xff6a4a, 0xc8d8ec])
  setPalette('default')
})

function world(on: On, view: FmView = BUSY as unknown as FmView, page?: string) {
  mock.clock(on)
  mock.store(on, page ? { page } : undefined)
  mock.env(on, { FOREMAN_FM: 'fm', HOME: '/home/u' })
  const opened: Record<string, unknown>[] = []
  on('process.run', async ($, e) => ({
    value: { exitCode: 0, stdout: e.argv[1] === 'ui' ? JSON.stringify(view) : 'ok', stderr: '', isStdoutTruncated: false, isStderrTruncated: false },
  }))
  on('ui.panes', async () => ({ value: [] }))
  on('session.id', async () => ({ value: 'sess-1' }))
  on('ui.open', async ($, e) => {
    opened.push(e as unknown as Record<string, unknown>)
    return { value: { isPlaced: true } }
  })
  on('ui.toast', async () => ({ value: undefined }))
  on('ui.blit', async () => ({ value: undefined }))
  on('session.usage', async () => ({ value: { startedAt: 0, context: { window: 1000, percent: 30 }, rateLimits: [], cost: { usd: 1.5 } } }))
  on('agent.list', async () => ({ value: [] }))
  on('command.register', async ($, e) => ({ value: { command: e.name } }))
  on('tool.call', async () => ({ result: {} }))
  on('session.start', async ($, e) => ({ cwd: e.cwd }))
  on('turn.start', async ($, e) => ({ turnId: e.turnId }))
  on('ui.render', async ($, e) => {
    const { Text } = $.ui.resolve(e)
    return <Text>engine</Text>
  })
  return { opened }
}

const decode = (b64: string) => {
  const bin = atob(b64)
  const view = new DataView(new Uint8Array([...bin].map(c => c.charCodeAt(0))).buffer)
  const out: { ch: string; fg: number; bg: number }[] = []
  for (let i = 0; i < bin.length; i += 12)
    out.push({ ch: String.fromCodePoint(view.getUint32(i, true)), fg: view.getUint32(i + 4, true), bg: view.getUint32(i + 8, true) })
  return out
}

const PANE = (bodyColumns: number, bodyRows: number, surface = 'terminal') => ({
  plugin: 'sampo-ui', surface, component: 'Pane', requestId: 'foreman',
  props: { title: 'Sampo', isFocused: true, bodyColumns, placement: 'dock', scroll: { offset: 0, bodyRows }, view: {} },
}) as never
const KEYS = ['task', 'lanes', 'merge', 'activity', 'agents', 'queue', 'cpu', 'checks', 'sessions', 'history', 'today']

// the drawn tree as nodes, and a node's text (Text keys aren't kept in it: the panel's parts sit in keyed Boxes)
type N = { type?: string; props?: Record<string, unknown>; children?: unknown[] }
const nodes = (t: unknown): N[] => (!t || typeof t !== 'object' ? [] : Array.isArray(t) ? t.flatMap(nodes) : [t as N, ...nodes((t as N).children ?? [])])
const textOf = (n: unknown): string =>
  typeof n === 'string' ? n : typeof n === 'number' ? String(n) : !n || typeof n !== 'object' ? '' : Array.isArray(n) ? n.map(textOf).join('') : textOf((n as N).children ?? [])

test('every pane section is a Board panel: its UPPERCASE name, an accent label, a rule, a footer, and no brackets or chip (T-12916)', async ($, on) => {
  world(on, undefined, 'details') // the second page: every section
  await $.session.start({ cwd: '/repo', surface: 'terminal', isInteractive: true })
  const idle = await $.ui.mount(PANE(90, 90))
  expect(nodes(await idle.drawn()).some(n => n.props?.key === 'activity-head')).toBe(false) // no call yet: no tools panel
  await idle.unmount()
  await $.tool.call({ tool: 'Bash', command: 'ls', description: 'list' } as never)
  const ui = await $.ui.mount(PANE(90, 90))
  const all = nodes(await ui.drawn())
  const byKey = (k: string) => all.find(n => n.props?.key === k)
  const drawn = KEYS.filter(k => byKey(`${k}-head`))
  expect(drawn).toEqual(KEYS) // a tall dock and a busy view: every panel
  for (const key of drawn) {
    const chipNode = byKey(`${key}-chip`) // T-12916: no numbered chip (the task row's own id line is not one)
    expect([key, chipNode ? /^\d\d$/.test(textOf(chipNode).trim()) : false]).toEqual([key, false])
    const word = textOf(byKey(`${key}-name`))
    expect([key, word.length > 0, word]).toEqual([key, true, word.toUpperCase()])
    expect([key, textOf(byKey(`${key}-label`)).length > 0]).toEqual([key, true])
    const head = textOf(byKey(`${key}-head`))
    expect([key, head.includes('┌'), head.includes('┐')]).toEqual([key, false, false]) // T-12916: no brackets
    const foot = textOf(byKey(`${key}-foot`))
    expect([key, foot.includes('└'), foot.includes('┘')]).toEqual([key, false, false])
  }
  await ui.unmount()
})

/** a drawn row's columns: its text, its pictures and its fixed boxes */
const cols = (n: unknown): number => {
  if (n === null || n === undefined || typeof n === 'boolean') return 0
  if (Array.isArray(n)) return n.reduce((t: number, x) => t + cols(x), 0)
  if (typeof n !== 'object') return String(n).length
  const { type, props, children } = n as N
  if (type === 'Raster') return Number(props?.columns ?? 0)
  return typeof props?.width === 'number' ? props.width : cols(children ?? [])
}

test('a panel\'s head and foot are as wide as the panel, a caption that fills the room included (T-12916)', async ($, on) => {
  world(on, undefined, 'details')
  await $.session.start({ cwd: '/repo', surface: 'terminal', isInteractive: true })
  await $.tool.call({ tool: 'Bash', command: 'ls', description: 'list' } as never)
  let cut = 0
  const off: unknown[] = []
  for (const width of [90, 60, 44, 34]) {
    const ui = await $.ui.mount(PANE(width, 90))
    const all = nodes(await ui.drawn())
    const byKey = (k: string) => all.find(n => n.props?.key === k)
    for (const key of KEYS) {
      if (!byKey(`${key}-head`) || !byKey(`${key}-foot`)) continue
      if (textOf(byKey(`${key}-foot`)).includes('…')) cut++
      const [head, foot] = [cols(byKey(`${key}-head`)), cols(byKey(`${key}-foot`))]
      if (foot > width || Number(byKey(`${key}-rule`)?.props?.columns ?? 0) > 1 && head !== foot) off.push([width, key, head, foot])
    }
    await ui.unmount()
  }
  expect(off).toEqual([])
  expect(cut).toBeGreaterThan(0) // the case that drew one column too many
})

test('the top bar, the NOW row and the callout draw no corner brackets (T-12916)', async ($, on) => {
  world(on)
  await $.session.start({ cwd: '/repo', surface: 'terminal', isInteractive: true })
  const ui = await $.ui.mount(PANE(90, 90))
  const all = nodes(await ui.drawn())
  for (const key of ['head-bar', 'head-now', 'head-callout'])
    expect([key, all.some(n => n.props?.key === key)]).toEqual([key, true])
  const head = textOf(all.find(n => n.props?.key === 'fm-pane-head'))
  expect(['┌', '┐', '└', '┘'].filter(b => head.includes(b))).toEqual([])
  await ui.unmount()
})

test('details keep their headers, captions and the checks when a kit is pending', async ($, on) => {
  world(on, undefined, 'details')
  await $.session.start({ cwd: '/repo', surface: 'terminal', isInteractive: true })
  const ui = await $.ui.mount(PANE(90,90))
  for (const key of ['lanes-graph','merge-flow','cpu-hist'])
    expect([key, !!(await ui.find({type:'Box',key}))]).toEqual([key, true])
  expect(await ui.find({type:'Text',text:'Waiting for Board snapshot'})).toBeDefined()
  for (const key of ['checks-cells','history-spark'])
    expect(await ui.find({type:'Raster',key})).toBeDefined()
  expect(await ui.find({type:'Text',text:/6\.4%/})).toBeDefined()
  expect(await ui.find({type:'Text',text:/bench · slower than usual/})).toBeDefined()
  await ui.unmount()
})

test('the map still reports two router calls in five minutes as 0.4/min (T-12969)', () => {
  const v = { flows: [{ from: 'sessions', to: 'lan', n: 2, hot: 1 }] } as unknown as FmView
  expect(modelActivity(v)).toEqual({calls:2,hot:1,targets:1,routed:true,perMin:0.4})
})

test('the MODELS row reads the router calls: 2 calls in five minutes is 0.4 CALLS / MIN, not 0 (T-12969)', async ($, on) => {
  // Desktop reads the station's words. The Board page uses a separate snapshot.
  world(on, { ...BUSY, flows: [{ from: 'sessions', to: 'lan', n: 2, hot: 1 }] } as unknown as FmView, 'map')
  await $.session.start({ cwd: '/repo', surface: 'terminal', isInteractive: true })
  const desk = await $.ui.mount(PANE(90, 90, 'desktop'))
  const texts = nodes(await desk.drawn()).filter(n => n.type === 'Text').map(textOf)
  const row = texts.findIndex(t => t.includes('MODELS'))
  expect(row).toBeGreaterThanOrEqual(0)
  expect(texts[row]).toContain('0.4 calls / min')
  expect(texts[row + 1]!.trim()).toBe('2 calls in 5 min · 1 target')
  expect(await desk.find({key:'map-pic'})).toBeUndefined()
  await desk.unmount()
})

test('the queue is a table: a header, then each row its id, a status pill and its title', async ($, on) => {
  world(on, undefined, 'details')
  await $.session.start({ cwd: '/repo', surface: 'terminal', isInteractive: true })
  const ui = await $.ui.mount(PANE(90, 90))
  const texts = nodes(await ui.drawn()).filter(n => n.type === 'Text')
  expect(texts.some(n => textOf(n) === 'STATUS')).toBe(true)
  for (const [word, color] of [['building', C.accent2], ['plan    ', C.warn], ['yours   ', C.accent]] as const) {
    const p = texts.find(n => textOf(n) === ` ${word} `)
    expect([word, p?.props?.color]).toEqual([word, `#${color.toString(16).padStart(6, '0')}`])
    expect(p?.props?.backgroundColor).toBeUndefined() // T-12916: a coloured word, no fill
  }
  await ui.unmount()
})

for (const page of ['map', 'board']) test(`the pane's top bar on the ${page} page: no filled mark, no corner brackets, no key cap tint (T-12916)`, async ($, on) => {
  world(on, undefined, page)
  await $.session.start({ cwd: '/repo', surface: 'terminal', isInteractive: true })
  const ui = await $.ui.mount(PANE(104, 60))
  const all = nodes(await ui.drawn())
  const head = all.find(n => n.props?.key === 'fm-pane-head')
  expect([textOf(head).includes('SAMPO'), textOf(head).includes('NOW')]).toEqual([true, true])
  expect(nodes(head).some(n => n.props?.key === 'callout-keys')).toBe(true) // the callout and its key caps are in it
  expect(/[┌┐└┘]/.test(textOf(head))).toBe(false)
  expect(JSON.stringify(head)).not.toContain('backgroundColor')
  const caps = (await ui.findAll({ type: 'Text' })).filter(n => /^ [a-z] $/.test(n.text ?? ''))
  expect(caps.length).toBeGreaterThan(0)
  expect(caps.filter(n => n.props.backgroundColor)).toEqual([])
  await ui.unmount()
})

test('the pane opens on the host ground in the Board palette, not on the Board\'s near-black (T-12916)', async ($, on) => {
  const { opened } = world(on)
  await $.session.start({ cwd: '/repo', surface: 'terminal', isInteractive: true })
  await $.command.run({ command: 'fm', args: '', origin: { kind: 'composer' }, presentation: { isFullscreen: false, columns: 200 } })
  expect(opened.some(o => o.backgroundColor === '#262626')).toBe(true)
  expect(opened.some(o => o.backgroundColor === `#${BOARD.bg.toString(16).padStart(6, '0')}`)).toBe(false)
})

const BAND = (bodyColumns: number) => ({
  plugin: 'sampo-ui', surface: 'terminal', component: 'AbovePrompt',
  props: { hasSurvey: false, isWorking: false, maxRows: 14, bodyColumns, scroll: { offset: 0, bodyRows: 14 }, view: {} },
}) as never

test('the band is one dense line of coloured words: the name, the counts, today\'s meter, what is next; no fill, no border (T-12916)', async ($, on) => {
  world(on)
  await $.session.start({ cwd: '/repo', surface: 'terminal', isInteractive: true })
  const ui = await $.ui.mount(BAND(140))
  const all = nodes(await ui.drawn())
  const texts = all.filter(n => n.type === 'Text')
  for (const s of [' SAMPO ', ' ✓ 4 done ', ' 2 building ', ' 2 to merge ', ' 1 to close ', ' 12 queued ', ' 5 inbox ']) {
    const word = texts.find(n => textOf(n) === s)
    expect([s, !!word?.props?.color, word?.props?.backgroundColor]).toEqual([s, true, undefined])
  }
  expect(all.filter(n => n.props?.borderStyle || n.props?.borderColor)).toEqual([])
  expect(texts.some(n => textOf(n) === 'next T-0010 Redact tokens in the log' || /^next T-00/.test(textOf(n)))).toBe(true)
  expect((await ui.findAll({ type: 'Raster' })).some(r => r.key === 'fm-band-queue')).toBe(true)
  await ui.unmount()
})

const tool = (tool: string, input: object, running: boolean) => ({
  plugin: 'sampo-ui', surface: 'terminal', component: 'ToolUse', requestId: `tu-${tool}`,
  props: { tool_use_id: `tu-${tool}`, tool, input, isRunning: running, isErrored: false, isInterrupted: false, output: 'ok' },
}) as never

test('a tool row is one quiet line: its label a bold word in its kind colour, no chip block behind it (T-12891)', async ($, on) => {
  // T-12891: 'the entire claude code UI … looks weird': the kind chip (a solid block per row) made every row shout; the
  // label's own colour already names the kind, so the block goes and the row reads as text.
  world(on)
  await $.session.start({ cwd: '/repo', surface: 'terminal', isInteractive: true })
  await $.turn.start({ text: 'go', turnId: 't1' })
  for (const [name, input, running, word] of [
    ['Bash', { command: 'make', description: 'build it' }, true, 'build it'],
    ['Edit', { file_path: '/repo/a.py', old_string: 'a', new_string: 'b' }, true, 'a.py'],
    ['Read', { file_path: '/repo/a.py' }, false, 'a.py'],
  ] as const) {
    const ui = await $.ui.mount(tool(name, input, running))
    const drawn = await ui.drawn()
    expect([name, JSON.stringify(drawn).includes('backgroundColor')]).toEqual([name, false])
    expect([name, JSON.stringify(drawn).includes(word)]).toEqual([name, true]) // the label keeps its words
    await ui.unmount()
  }
})

test('the other palettes keep coloured words: no chip block behind a tool row or a pill', { options: { look: 'forge' } }, async ($, on) => {
  world(on)
  await $.session.start({ cwd: '/repo', surface: 'terminal', isInteractive: true })
  await $.turn.start({ text: 'go', turnId: 't1' })
  const row = await $.ui.mount(tool('Bash', { command: 'make' }, true))
  expect(JSON.stringify(await row.drawn())).not.toContain('backgroundColor')
  await row.unmount()
  const band = await $.ui.mount(BAND(140))
  expect(JSON.stringify(await band.drawn())).not.toContain('backgroundColor')
  await band.unmount()
  setPalette('default')
})

test('kit: a whole panel (a chart) gets all its rows or none, never squashed; its rows go to the others', () => {
  const parts = (whole: boolean) => [
    { key: 'task', want: 10, cap: 10, min: 4, spare: true },
    { key: 'queue', want: 6, cap: 6 },
    { key: 'today', want: 6, cap: 6, min: 6, whole },
  ]
  expect(layout(18, parts(false)).rows.today).toBeLessThan(6) // squashed
  const L = layout(18, parts(true))
  expect(L.rows.today).toBe(0)
  expect(L.rows.task! + L.rows.queue!).toBe(18 - 4 - 2) // head and controls, two titles: every other row placed
  expect(layout(40, parts(true)).rows.today).toBeGreaterThanOrEqual(6)
})

test('kit: stacked columns put each series in its colour from the bottom, the goal dashed across', () => {
  const drawn = decode(histCells([{ color: 0xaa0000, values: [8, 8] }, { color: 0x00aa00, values: [8, 0] }], 3, 2, 16, 4, 1))
  const at = (row: number, col: number) => drawn[row * 3 + col]! // row 0 is the top
  expect([at(0, 0).ch, at(0, 0).fg]).toEqual(['█', 0x00aa00]) // the second series on top of the first
  expect([at(1, 0).ch, at(1, 0).bg]).toEqual(['╌', 0xaa0000]) // the goal (bottom row) dashed over the bar
  expect(at(0, 1).ch).toBe(' ') // the gap column
  expect([at(0, 2).ch, at(1, 2).ch]).toEqual([' ', '╌']) // 8 of 16: the bottom row only, the goal over it
  const plain = decode(histCells([{ color: 0x123456, values: [1, 2, 4] }], 3, 1, 4, null, 0))
  expect(plain.map(c => c.ch).join('')).toBe('▂▄█')
})

test('kit: a cell per gate, failing ones lit, wrapped to the width', () => {
  setPalette('default')
  const g = checkCells([{ exit: 0 }, { exit: 1 }, { exit: 0 }, { exit: 0 }], 8)
  expect([g.columns, g.rows]).toEqual([8, 2])
  const drawn = decode(g.cells)
  expect(drawn.slice(3, 5).every(c => c.fg === C.err)).toBe(true)
  expect(drawn[0]!.fg).not.toBe(C.err)
  expect([panelAccent(1), panelAccent(6)]).toEqual([C.accent2, C.accent2])
})
