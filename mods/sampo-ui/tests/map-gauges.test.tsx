import { expect, test } from 'claude-code/testing'

import { C, mix } from '../hooks/kit'
import { boardPlan, fitText, mapLayout, mapPicture, mapRows, railFill, slotsOf, type Station } from '../hooks/map'

// T-12888 round 2: the map is a gauge board. A rail runs out from the hub to each station, its lit part the station's own
// figure as a share of its scale; labels sit over and under the rail, whole at 200x60 and cut by priority below that.

const decode = (b64: string) => {
  const bin = atob(b64)
  const view = new DataView(new Uint8Array([...bin].map(c => c.charCodeAt(0))).buffer)
  const out: { ch: string; fg: number; bg: number }[] = []
  for (let i = 0; i < bin.length; i += 12)
    out.push({ ch: String.fromCodePoint(view.getUint32(i, true)), fg: view.getUint32(i + 4, true), bg: view.getUint32(i + 8, true) })
  return out
}
/** the picture's words, row by row (the text layer only: a cell's character, half blocks read as a space) */
const rowsOf = (cells: string, cols: number) => {
  const cs = decode(cells)
  return Array.from({ length: cs.length / cols }, (_, r) => cs.slice(r * cols, (r + 1) * cols).map(c => (/[▀▄█▌▐⠀-⣿]/.test(c.ch) ? ' ' : c.ch)).join(''))
}

const STATIONS: Station[] = [
  { key: 'you', name: 'YOU', head: 'nothing waits on you', line: '3000 in the inbox', color: C.accent, hot: false, level: 0 },
  { key: 'lanes', name: 'LANES', head: '104 lanes', line: 'building 37 · waiting 67', color: C.accent2, hot: true, level: 37 / 104 },
  { key: 'merge', name: 'MERGE TRAIN', head: 'build · 67 waiting', line: '6 landed in 24 h · 3 parked', color: C.accent, hot: true, level: 6 / 9 },
  { key: 'cpu', name: 'CPU', head: 'over goal · 53.8%', line: 'peak 8.6 cores in 1 min', color: C.warn, hot: true, level: 0.538, goal: 0.1 },
  { key: 'loop', name: 'THE LOOP', head: 'IDLE', line: 'no task in focus', color: C.edit, hot: false, level: 0 },
  { key: 'library', name: 'LIBRARY', head: '113,087 KEPT · 0 / h', line: 'cards 12001 · ui 12378 · moons 9', color: C.agent, hot: false, level: 0.2 },
  { key: 'models', name: 'MODELS', head: '1.4 CALLS / MIN', line: '7 calls in 5 min · 2 models', color: C.accent2, hot: true, level: 0.23 },
  { key: 'sampo', name: 'SAMPO', head: '242 QUEUED', line: '$ sampo plugin install', color: C.ok, hot: false, level: 12 / 12 },
  { key: 'state', name: 'STATE', head: 'STATE/', line: 'newest cache', color: C.ok, hot: false, level: 0.5 },
  { key: 'sessions', name: 'SESSIONS', head: '2 SESSIONS', line: '2 projects · 1 idle', color: C.edit, hot: false, level: 0.19 },
]
const D = { core: { id: 'T-12968', stage: 'verifying', done: 6, total: 6 }, stations: STATIONS, working: true }

test('T-13238 station map still cells use half blocks and contain no braille dots', () => {
  // Inspect the decoded cells before rowsOf replaces both kinds of glyph with spaces.
  for (const [cols, rows, mode] of [[120, 60, 'board'], [70, 32, 'columns'], [46, 26, 'list']] as const) {
    const plan = boardPlan(cols, rows, STATIONS.length)
    expect(plan.mode).toBe(mode)
    for (const working of [false, true]) {
      const cells = decode(mapPicture(cols, rows, { ...D, working }).cells)
      expect(cells.length).toBe(cols * rows)
      // Compact list tanks use two identical pixel rows, encoded as a solid background.
      const shapes = plan.mode === 'board' ? cells.slice(0, plan.hero * cols) : cells
      if (mode === 'list') expect(shapes.some(c => c.bg !== C.bg)).toBe(true)
      else expect(shapes.some(c => /[▀▄]/.test(c.ch))).toBe(true)
      expect(cells.some(({ ch }) => /[\u2800-\u28ff]/.test(ch))).toBe(false)
    }
  }
})

test('T-12888 gauges: a rail is lit as far as its figure, a share of its own scale, and never past its end', () => {
  const L = 30
  expect([railFill(0, L), railFill(1, L), railFill(0.5, L)]).toEqual([0, L, 15])
  expect([railFill(2, L), railFill(-1, L), railFill(Number.NaN, L), railFill(undefined, L)]).toEqual([L, 0, 0, 0])
  const steps = [0, 0.1, 0.3, 0.6, 0.9, 1].map(u => railFill(u, L))
  expect(steps.every((f, i) => i === 0 || f >= steps[i - 1]!)).toBe(true) // more of the figure, a longer lit rail
})

test('T-12888 gauges: the hub sits on the middle row and the rails are one row apart by a fixed pitch, left and right alike', () => {
  for (const [cols, rows] of [[88, 40], [120, 44], [200, 56]] as const) {
    const { nodes, cr } = mapLayout(cols, rows, 10)
    const left = nodes.filter(p => p.side < 0).map(p => p.row).sort((a, b) => a - b)
    const right = nodes.filter(p => p.side > 0).map(p => p.row).sort((a, b) => a - b)
    expect(left).toEqual(right) // mirrored: the same rows on both sides
    expect(left.every(r => r >= 1 && r <= rows - 3)).toBe(true) // the rail, its name above and its figure and line below, all inside
    const gaps = left.slice(1).map((r, i) => r - left[i]!)
    expect(Math.min(...gaps)).toBeGreaterThanOrEqual(3)
    expect(left.includes(cr) || left.some(r => Math.abs(r - cr) <= 1)).toBe(true) // a station's rail is on the hub's line
  }
})

test('T-12888 gauges: at 200x60 every label is whole, the figure and the line too (88 cells across the pane)', () => {
  const cols = 88, rows = 40
  const lines = rowsOf(mapPicture(cols, rows, D).cells, cols).join('\n')
  for (const s of STATIONS) {
    expect(lines.includes(s.name)).toBe(true)
    expect(lines.includes(s.head)).toBe(true)
    expect(lines.includes(s.line)).toBe(true)
  }
})

test('T-12888 gauges: a narrow pane cuts by priority: the name and the figure stay whole, the line goes first', () => {
  const cols = 60, rows = 13 // a short map: pitch 3, so the secondary line has no row of its own
  const lines = rowsOf(mapPicture(cols, rows, D).cells, cols).join('\n')
  expect(lines.includes('LANES')).toBe(true)
  expect(lines.includes('104 lanes')).toBe(true)
  expect(lines.includes('building 37 · waiting 67')).toBe(false)
  // a cut ends in an ellipsis on a word boundary: the kept part is a whole-word prefix of the line
  for (const s of STATIONS) {
    const out = fitText(s.line, 12)
    if (out === s.line) continue
    expect(out.endsWith('…')).toBe(true)
    expect(s.line.startsWith(out.slice(0, -1))).toBe(true)
    expect(/\s/.test(s.line[out.length - 1]!)).toBe(true)
  }
})

test('T-13662 tanks: a busier figure fills more of its tank (the same station, two levels)', () => {
  const cols = 88, rows = 40
  const litAt = (level: number) => {
    const d = { ...D, stations: STATIONS.map(s => (s.key === 'lanes' ? { ...s, level } : s)) }
    const cs = decode(mapPicture(cols, rows, d).cells)
    const tank = slotsOf(cols, boardPlan(cols, rows, STATIONS.length)).cards[1]! // the lanes card: the second station
    const top = tank.tank / 2 // a two-row tank: its fill is in both of its cell rows
    const lit = mix(C.bg, C.accent2, 0.85) // the hot tank's fill colour
    let n = 0
    for (const r of [top, top + 1]) for (let x = tank.tankX; x < tank.tankX + tank.tankW; x++) {
      const c = cs[r * cols + x]!
      if (c.fg === lit || c.bg === lit) n++
    }
    return n
  }
  expect(litAt(0.9)).toBeGreaterThan(litAt(0.2))
  expect(litAt(0)).toBeLessThan(litAt(0.2))
})

test('T-13662 tanks: a goal is a tick that stands out of its tank, where the station has one', () => {
  const cols = 88, rows = 40
  const cpu = slotsOf(cols, boardPlan(cols, rows, STATIONS.length)).cards[3]! // the CPU card: the fourth station, goal 10%
  const x = cpu.tankX + Math.round(0.1 * cpu.tankW)
  const cs = decode(mapPicture(cols, rows, D).cells)
  const top = cpu.tank / 2 - 1 // the tick starts a pixel above the well: its cell row is the one above the tank's first
  const col = [top, top + 1, top + 2].map(r => cs[r * cols + x]!)
  expect(col.some(c => c.fg === C.ink || c.bg === C.ink)).toBe(true)
})

test('T-12888 gauges: a narrow row carries its gauge, the same share of its figure as the rail', () => {
  const rows = mapRows(60, { core: null, working: false, stations: [{ ...STATIONS[1]!, level: 0.5 }, { ...STATIONS[1]!, level: 0 }] })
  expect(rows[0]!.text.includes('━━━━╌╌╌╌')).toBe(true)
  expect(rows[1]!.text.includes('╌╌╌╌╌╌╌╌')).toBe(true)
})

test('T-14624 columns: at 80x24 YOU is the focal station (lit, brightest name, its head printed); the others print their share; all twelve names are whole', () => {
  const TWELVE: Station[] = [...STATIONS,
    { key: 'tests', name: 'TESTS', head: '3 of 4 green', line: 'last run 2 min ago', color: C.ok, hot: false, level: 0.75 },
    { key: 'spend', name: 'SPEND', head: '$2.40 today', line: 'all-in $4.20', color: C.accent2, hot: false, level: 0.16 }]
  expect(boardPlan(80, 24, TWELVE.length).mode).toBe('columns')
  const pic = mapPicture(80, 24, { ...D, stations: TWELVE }).cells
  const cells = decode(pic), text = rowsOf(pic, 80)
  const at = (word: string) => {
    const r = text.findIndex(line => line.includes(word))
    return r < 0 ? null : cells[r * 80 + text[r]!.indexOf(word)]!
  }
  expect(at('YOU')!.fg).toBe(mix(C.accent, C.white, 0.3)) // the focal station's name: the brightest tint of its colour
  expect(at('LANES')!.fg).toBe(C.accent2) // a hot station keeps its colour, not the focal tint
  expect(text.some(line => line.includes('nothing'))).toBe(true) // YOU prints its head
  expect(text.some(line => line.includes('36%'))).toBe(true) // LANES prints its share (37 of 104)
  expect(text.some(line => line.includes('104 lanes'))).toBe(false)
  for (const name of ['YOU', 'LANES', 'MERGE', 'CPU', 'LOOP', 'LIBRARY', 'MODELS', 'QUEUE', 'STATE', 'SESSION', 'TESTS', 'SPEND'])
    expect([name, text.some(line => line.includes(name))]).toEqual([name, true])
})

test('T-13892 a heartbeat ring is placed by the frame time, not the clock: a young ring draws, an old one does not', () => {
  // the clock cannot be stubbed here, so the change is made now: the ring's age is measured from the frame times passed in
  mapPicture(120, 60, { ...D, working: true }) // the baseline the change is measured against
  const changed = { ...D, working: true, stations: STATIONS.map(s => (s.key === 'lanes' ? { ...s, head: '105 lanes' } : s)) }
  const pic = mapPicture(120, 60, changed)
  const now = Date.now() / 1000
  expect(pic.live!(now + 0.5)).not.toEqual(pic.live!(now + 100))
})

test('T-13662 board: every card carries its name and its whole figure on its header row, and its caption under its tank', () => {
  const cols = 88, rows = 40
  const plan = boardPlan(cols, rows, STATIONS.length)
  const { cards } = slotsOf(cols, plan)
  const text = rowsOf(mapPicture(cols, rows, D).cells, cols)
  expect(cards.length).toBe(STATIONS.length) // all ten stations on a tall pane, none left to "+N more"
  STATIONS.forEach((s, i) => {
    const card = cards[i]!
    const head = text[card.row]!
    expect([s.key, head.includes(s.name), head.includes(s.head)]).toEqual([s.key, true, true])
    if (plan.mode === 'board' && card.cap > 0) expect([s.key, text[card.row + card.cap]!.includes(s.line)]).toEqual([s.key, true])
  })
})

test('T-14625 type scale: the task title is the top text tier (white), brighter than any card figure', () => {
  const cols = 88, rows = 40
  const pic = mapPicture(cols, rows, { ...D, core: { ...D.core, title: 'Zeta quarry' } })
  const cells = decode(pic.cells)
  const text = rowsOf(pic.cells, cols)
  const r = text.findIndex(line => line.includes('Zeta'))
  expect(r).toBeGreaterThanOrEqual(0)
  expect(cells[r * cols + text[r]!.indexOf('Zeta')]!.fg).toBe(C.white) // the card figures are mix(ink, white, 0.5)
})

test('T-14625 type scale: on the wide board the focal figure, the other figures, the labels and the captions are four tiers', () => {
  const cols = 200, rows = 60
  expect(boardPlan(cols, rows, STATIONS.length).mode).toBe('board')
  const pic = mapPicture(cols, rows, D).cells
  const cells = decode(pic), text = rowsOf(pic, cols)
  const luma = (word: string) => {
    const r = text.findIndex(line => line.includes(word))
    expect([word, r >= 0]).toEqual([word, true])
    const fg = cells[r * cols + text[r]!.indexOf(word)]!.fg
    return 0.299 * ((fg >> 16) & 255) + 0.587 * ((fg >> 8) & 255) + 0.114 * (fg & 255)
  }
  const focal = luma('nothing waits on you'), figure = luma('113,087 KEPT'), label = luma('LIBRARY'), caption = luma('3000 in the inbox')
  expect(focal).toBeGreaterThan(figure) // the one main figure is the brightest text on the cards
  expect(figure).toBeGreaterThan(label + 40)
  expect(figure).toBeGreaterThan(caption + 40)
  expect(Math.abs(label - caption)).toBeGreaterThan(8) // a name and its fine print are not one weight
})

test('T-13891: at each size the pane is used at, no caption, label or figure on the station map is cut', { timeoutMs: 60000 }, () => {
  // the map's own cells inside an 80x24, 120x40, 200x60 and 41-column pane, and every height a dock gives the wide ones
  const sizes: [number, number][] = [[78, 16], [39, 30]]
  for (const cols of [118, 198]) for (let rows = 20; rows <= 56; rows += 2) sizes.push([cols, rows])
  const cut: string[] = []
  let rings = 0
  for (const [cols, rows] of sizes) {
    const drawn = rowsOf(mapPicture(cols, rows, { ...D, core: { ...D.core, id: 'T-0007', stage: 'executing', done: 11, total: 13, title: 'Login times out' } }).cells, cols)
    if (drawn.some(r => /^ {3,}11\/13( steps)? {3,}/.test(r))) rings++
    for (const r of drawn) if (r.includes('…')) cut.push(`${cols}x${rows}: ${r.trim()}`)
  }
  expect(cut).toEqual([])
  expect(rings > 0).toBe(true) // the ring's own figure is drawn, not only dropped
})
