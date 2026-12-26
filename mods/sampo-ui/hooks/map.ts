// T-12888: the pane's map page, after Lot Map (alexeyw/lot-map, MIT): one calm picture of the whole system in place of
// nine busy panels. T-13662 (the design round): the map is a board, not a radial. A hero panel on top holds the task in
// focus: a ring that fills with its steps, its title, and a steps tank. Under it every station is a numbered card (a name,
// its real figure, a tank drawn to the station's level as a share of its own scale with the goal as a tick, and a caption),
// two cards to a row from 70 columns, one under another below that. A pane too small for cards lists the stations as
// name-and-tank rows. A pane too small even for that shows the text rows (mapRows).
//
// One moving layer, timed by the clock and not stepped per frame, so it moves evenly at any frame rate: a packet runs along
// each filled tank (busy ones brighter and faster), a sheen crosses the busy tanks, the hero's comet turns (slower at idle),
// a columns' surface slosh, and a station whose facts changed takes a heartbeat ring from its tank's end. At idle the
// layer steps at IDLE_FPS (6), not 20. Everything is drawn orthogonally (tanks are horizontal, the hero's ring a circle).
import { type Canvas, canvas, narrow, type Picture } from './canvas'
import { C, mix, sparkText } from './kit'
import type { FmView } from '../types'

/** level: the station's figure as a share of its own scale, 0 to 1 (its tank is filled that far); goal: a share the panel
 * aims at, drawn as a tick on the tank. A missing level is an empty tank. */
export type Station = { key: string; name: string; head: string; line: string; color: number; hot: boolean; level?: number; goal?: number }
/** the task in focus: its id, stage and steps; title and criteria (a line each) for the hero's words */
export type Core = { id: string; stage: string; done: number; total: number; title?: string; criteria?: string } | null
export type MapIn = { core: Core; stations: Station[]; working: boolean }

/** The last observations in time order. Only the calls series includes empty minutes. */
export function stationTrend(key: string, history: FmView['station_history'], width: number): string {
  if (!history) return ''
  const name = key === 'merge' ? 'train' : key
  if (name !== 'tests' && name !== 'models' && name !== 'train' && name !== 'you' && name !== 'sessions') return ''
  const samples = history[name]
  if (!Array.isArray(samples) || !samples.length) return ''
  const label = { tests: '24h · pass ✓ fail × unknown ?', models: 'Calls/min', train: 'Waiting to merge', sessions: 'Context %', you: 'Awaiting approval' }[name]
  const room = Math.min(30, width - label.length - 10)
  if (room < 2) return ''
  const values = samples.slice(-room).map(r => r?.[1])
  if (name === 'tests') return label + '  ' + values.map(v => v === 1 ? '✓' : v === 0 ? '×' : '?').join('')
  if (!values.every(v => Number.isFinite(v) && v >= 0)) return ''
  return label + '  ' + sparkText(values, room) + '  ' + values.at(-1)
}

/** Totals include low-volume links omitted from the picture. Older views supplied only the links. */
export function modelActivity(v: Pick<FmView, 'flow_totals' | 'flows'>) {
  const flows = v.flows ?? []
  const totals = v.flow_totals ?? {
    calls: flows.reduce((n, f) => n + f.n, 0), hot: flows.reduce((n, f) => n + f.hot, 0),
    targets: new Set(flows.map(f => f.to)).size, routed: flows.some(f => f.from === 'sessions'),
  }
  const rate = totals.calls / 5
  return { ...totals, perMin: rate < 10 ? Math.round(rate * 10) / 10 : Math.round(rate) }
}

export function fleetContext(fleet: NonNullable<FmView['fleet']>): string {
  const values = fleet.flatMap(s => !s.error && s.session && s.session !== '-' &&
    typeof s.context_pct === 'number' && s.context_pct >= 0 && s.context_pct <= 100 ? [s.context_pct] : [])
  return values.length ? 'context ' + Math.round(values.reduce((n, v) => n + v, 0) / values.length) + '% avg' : ''
}

const FPS = 20 // the moving layer's frames a second at most; the blit sets the real pace
const TAU = Math.PI * 2
/** A text cut to `w` cells: a cut lands on a space that keeps at least half the room, so a word is never cut in the middle */
export const fitText = (s: string, w: number) => {
  if (w <= 0) return '' // no room: a one-cell ellipsis would overflow a zero-width slot
  const t = narrow(s)
  const chars = [...t]
  if (chars.length <= w) return t
  const room = chars.slice(0, Math.max(0, w - 1))
  const sp = room.lastIndexOf(' ')
  return `${(sp >= Math.ceil(room.length / 2) ? room.slice(0, sp) : room).join('')}…`
}
const fit = fitText
/** A text word-wrapped into at most `max` lines of `w` cells: a word longer than a line is cut to fit, and the last line
 * ends with an ellipsis when text is left over (the hero's title). */
export function wrap(s: string, w: number, max: number): string[] {
  if (max <= 0 || w <= 0) return []
  const lines: string[] = []
  let line = ''
  for (const word of narrow(s).split(/\s+/).filter(Boolean)) {
    const next = line ? `${line} ${word}` : word
    if ([...next].length <= w) line = next
    else {
      if (line) lines.push(line)
      line = fit(word, w)
    }
  }
  if (line) lines.push(line)
  if (lines.length > max) {
    lines.length = max
    lines[max - 1] = fit(`${lines[max - 1]} …`, w)
  }
  return lines
}
const smooth = (u: number) => u * u * (3 - 2 * u)
const clamp01 = (v: number | undefined) => (typeof v === 'number' && Number.isFinite(v) ? Math.min(1, Math.max(0, v)) : 0)
/** Text from the outside (a station's line, a core's stage): narrowed, with control characters dropped, so no escape
 * sequence from it reaches the terminal. */
export const plain = (s: string) => narrow(s).replace(/[\u0000-\u001f\u007f-\u009f]/g, '')

/** A rail's lit length in pixels: its level as a share of the rail's full length L, never past the end, a bad level 0. */
export function railFill(level: number | undefined, L: number) {
  const u = typeof level === 'number' && Number.isFinite(level) ? Math.min(1, Math.max(0, level)) : 0
  return Math.round(u * L)
}

/** Where everything sits (pixels: a cell is one across and two down, so a pixel is about square). The hub is centred on
 * the middle row; the stations are stacked on each side by a fixed pitch (3 to 6 rows) and mirrored, so a row of one side
 * is a row of the other. Each rail runs from the hub's edge out to the pane's edge; its labels sit in the cells above and
 * below it, and the text never reaches the hub. (The kitty picture of the map still draws this radial layout: image.ts.) */
export function mapLayout(cols: number, rows: number, n: number) {
  const cx = Math.floor(cols / 2), cr = Math.floor(rows / 2)
  const cy = cr * 2 + 1 // the hub's centre: the lower pixel of the middle row
  // The comet needs room below the ring even when a wide pane is very short.
  const radiusLimit = Math.min(cy, rows * 2 - cy) - 2
  const R = Math.max(6, Math.min(14, Math.round(cols * 0.125), radiusLimit))
  const left = Math.ceil(n / 2), m = Math.max(left, n - left)
  const pitch = m > 1 ? Math.max(3, Math.min(7, Math.floor((rows - 4) / (m - 1)))) : 0
  const L = Math.min(cx - R - 5, cols - cx - R - 6) // every rail's full length, the same scale for every station: edge to hub
  // the hub's ring reaches this far from the centre on a cell row (0 where the ring does not come to that row)
  const reach = (row: number) => Math.sqrt(Math.max(0, R * R - (row * 2 + 1 - cy) ** 2))
  const nodes: { y: number; row: number; side: -1 | 1; xh: number; xo: number; textW: number; pitch: number }[] = []
  for (let i = 0; i < n; i++) {
    const side: -1 | 1 = i < left ? -1 : 1, mm = side < 0 ? left : n - left, j = side < 0 ? i : i - left
    // Even-sized stacks have an extra station below the hub. Shift the whole stack
    // up if its last caption would spill. Leave one row for the first station name.
    const bottom = rows - (pitch >= 4 ? 3 : 2)
    const start = Math.max(1, Math.min(cr - Math.floor((mm - 1) / 2) * pitch, bottom - (mm - 1) * pitch))
    const row = start + j * pitch
    // a label's words run out as far as the hub lets them on every row they sit on (its name, its figure, its line): a rail
    // far from the hub's middle gets the whole half of the pane, the middle rail stops short of the ring
    const rowsOf = [row - 1, row + 1, ...(pitch >= 4 ? [row + 2] : [])]
    const textW = Math.max(8, Math.floor(Math.min(...rowsOf.map(r => cx - reach(r)))) - 4)
    // a rail meets the hub's ring at xh, and runs out to the pane's edge at xo (2 from the left, cols - 3 from the right)
    nodes.push({ y: row * 2 + 1, row, side, xh: cx + side * (R + 3), xo: side < 0 ? 2 : cols - 3, textW, pitch })
  }
  const fits = cols >= 36 && n > 0 && R <= radiusLimit
    && nodes.every(p => p.row >= 1 && p.row + (pitch >= 4 ? 2 : 1) < rows)
  return { cx, cy, cr, R, L, nodes, fits }
}

/** The board's plan for a pane of `cols` by `rows` cells with n stations. board: the hero's rows, then the cards (cardH rows
 * each, `gap` rows between card rows) two to a row; the last slot says "+N more" when they do not all fit. list: a card of
 * two rows (name and figure, a one-row tank) one under another. text: too small for either (the text rows, mapRows). */
export type Plan = { mode: 'board'; hero: number; top: number; R: number; cardH: number; gap: number; colW: number; shown: number; n: number; focal: number }
  | { mode: 'list'; hero: number; cardH: number; shown: number; n: number }
  | { mode: 'columns'; hero: number; rows: number; pitch: number; w: number; tankH: number; n: number }
  | { mode: 'text' }
/** the list's options in order: [hero rows, card rows]; a hero of six rows has the task's title and its steps tank, a card of
 * three rows is its header and a two-row tank, so a tall narrow pane fills with cards and no blank rows are left under them */
const LIST_OPTIONS: [number, number][] = [[7, 3], [6, 3], [3, 3], [3, 2], [2, 2]]
/** the board's options, in order of preference: [card rows, the least hero rows]; a card of 2 rows is its header and a one-row
 * tank, and a board with no hero (0) leaves the task to the NOW strip above the map */
// [card rows, the least hero rows, the gap between cards]: four-row cards with captions first; a card's top edge is its separator
const BOARD_OPTIONS: [number, number, number][] = [[4, 6, 0], [4, 4, 1], [3, 6, 1], [3, 4, 0], [2, 2, 0]]
export function boardPlan(cols: number, rows: number, n: number): Plan {
  if (cols < 36 || rows < 10 || n < 1) return { mode: 'text' }
  type Board = Extract<Plan, { mode: 'board' }>
  let best: Board | null = null // the board option that shows the most stations; on a tie the earlier one (taller cards, a bigger hero)
  if (cols >= 88) { // two cards a row need forty cells each: a card's figure keeps its words
    // YOU (the first station) is the focal card: two card-rows deep at the top left. The others fill the right column, then
    // the left column under YOU: R rows hold 2R-2 cards beside it.
    const focal = n > 1 ? 1 : 0, colW = Math.floor((cols - 8) / 2)
    const R0 = Math.max(2, Math.ceil((n + 1) / 2))
    for (const [cardH, minHero, gap0] of BOARD_OPTIONS) for (let R = R0; R >= 2; R--) { // the first R that fits is the most cards
      const others = n - focal, capOthers = 2 * R - 2
      const shown = others <= capOthers ? n : focal + capOthers - 1 // a grid short of room keeps one slot for "+N more"
      const rowsOf = (g: number) => R * cardH + (R - 1) * g
      let hero = 0, g = gap0
      if (minHero > 0) {
        hero = rows - 1 - rowsOf(g) // one row between the hero and the cards
        if (hero < minHero) continue
        while (hero > 12 && g < 3 && R > 1) { g++; hero = rows - 1 - rowsOf(g) } // a tall pane: space between cards, not an empty hero
      } else if (rowsOf(g) > rows) continue
      if (!best || shown > best.shown) best = { mode: 'board', hero, top: hero > 0 ? hero + 1 : 0, R, cardH, gap: g, colW, shown, n, focal }
      break
    }
  }
  // a pane under 88 columns with room for two bands of six tanks: each station's tank stands up, its share above it, its name
  // under it, the two bands named (WORK, STORE & SPEND) so each tank keeps its row. The task's title is the hero's rows above.
  if (cols < 88 && cols >= 50 && rows >= 22 && n <= 12) {
    const hero = rows >= 24 ? 4 : 3, pitch = Math.floor((cols - 3) / 6)
    return { mode: 'columns', hero, rows, pitch, w: Math.min(12, pitch - 1), tankH: Math.floor((rows - hero - 8) / 2), n }
  }
  let list: Extract<Plan, { mode: 'list' }> | null = null // the first option that shows every station, else the one that shows most
  for (const [hero, cardH] of LIST_OPTIONS) {
    const cap = Math.floor((rows - hero) / cardH)
    if (cap < 1) continue
    const cand: Extract<Plan, { mode: 'list' }> = { mode: 'list', hero, cardH, shown: n <= cap ? n : Math.max(1, cap - 1), n }
    if (n <= cap) { list = cand; break }
    if (!list || cand.shown > list.shown) list = cand
  }
  if (best && (!list || best.shown >= list.shown)) return best
  return list ?? { mode: 'text' }
}

/** Where each station's card (or row) sits: its header row, its tank's first pixel row and height, and the tank's span across
 * the card. `more` is the slot that says how many stations are not shown. */
type Slot = { x: number; w: number; row: number; h: number; cap: number; tank: number; tankH: number; tankX: number; tankW: number }
/** where the board's card j sits, counting the cards after YOU: the right column from the top down, then the left column under YOU */
export function boardPos(plan: Extract<Plan, { mode: 'board' }>, j: number): { x: number; row: number } {
  const step = plan.cardH + plan.gap
  if (!plan.focal) return { x: j % 2 ? plan.colW + 6 : 2, row: plan.top + Math.floor(j / 2) * step }
  if (j < plan.R) return { x: plan.colW + 6, row: plan.top + j * step }
  return { x: 2, row: plan.top + 2 * plan.cardH + 2 * plan.gap + (j - plan.R) * step }
}
export function slotsOf(cols: number, plan: Plan): { cards: Slot[]; more: Slot | null } {
  if (plan.mode === 'text' || plan.mode === 'columns') return { cards: [], more: null }
  const at = (k: number): Slot => {
    if (plan.mode === 'board') {
      if (plan.focal && k === 0) { // YOU: two card-rows deep, so its tank is taller and its caption sits on its foot
        const h = 2 * plan.cardH + plan.gap, row = plan.top
        return { x: 2, w: plan.colW, row, h, cap: h - 2, tank: (row + 1) * 2, tankH: (h - 4) * 2, tankX: 3, tankW: plan.colW - 2 }
      }
      const p = boardPos(plan, plan.focal ? k - 1 : k)
      return { x: p.x, w: plan.colW, row: p.row, h: plan.cardH, cap: plan.cardH >= 4 ? 3 : 0, tank: (p.row + 1) * 2, tankH: plan.cardH === 2 ? 2 : 4, tankX: p.x + 1, tankW: plan.colW - 2 }
    }
    const row = plan.hero + plan.cardH * k
    return { x: 2, w: cols - 4, row, h: plan.cardH, cap: 0, tank: (row + 1) * 2, tankH: plan.cardH === 2 ? 2 : 4, tankX: 2, tankW: cols - 4 }
  }
  const cards = Array.from({ length: plan.shown }, (_, k) => at(k))
  return { cards, more: plan.shown < plan.n ? at(plan.shown) : null }
}

type Still = ReturnType<Canvas['copy']>
const stills = new Map<string, { still: Still; cells: string }>()
const frames = new Map<string, { k: number; cells: string }>()
const IDLE_FPS = 6 // T-13662: the map's frame rate with no work running: slow enough to cost little, fast enough to read as alive
const lastSig = new Map<string, string>() // each station's facts at the last draw, to see a fresh report
const changedAt = new Map<string, number>() // seconds (wall clock) when a station's facts last changed

/** The map as a picture: its still cells, and (while anything is busy, or at idle at IDLE_FPS) its frame at time t. */
export function mapPicture(cols: number, rows: number, d: MapIn): Picture {
  const key = `${cols}x${rows} ${JSON.stringify(d)} ${C.bg} ${C.accent} ${C.ink} ${C.dim} ${C.muted} ${C.ok} ${C.track}`
  const plan = boardPlan(cols, rows, d.stations.length)
  let got = stills.get(key)
  if (!got) {
    const cv = canvas(cols, rows)
    if (plan.mode !== 'text') drawStill(cv, cols, plan, d)
    if (stills.size >= 8) stills.clear(), frames.clear() // ponytail: a full clear; one map shows at a time
    stills.set(key, (got = { still: cv.copy(), cells: cv.cells() }))
  }
  // T-13662: a station whose facts changed since the last draw takes a heartbeat (a ring out from its tank's end, 1.5 s)
  const nowS = Date.now() / 1000
  for (const s of d.stations) {
    const sig = `${s.head}|${s.line}|${s.level ?? ''}`, prev = lastSig.get(s.key)
    if (prev !== undefined && prev !== sig) changedAt.set(s.key, nowS)
    lastSig.set(s.key, sig)
  }
  // T-13662: at idle the map still moves, slowly (IDLE_FPS): the comet dims, packets run in every filled tank
  const rate = d.working ? FPS : IDLE_FPS
  const base = got.still
  return {
    cells: got.cells,
    live: plan.mode === 'text' ? null : (t: number) => {
      const k = Math.floor(t * rate), was = frames.get(key)
      if (was && was.k === k) return was.cells
      const cv = canvas(cols, rows, base)
      drawMoving(cv, cols, plan, d, k / rate)
      const cells = cv.cells()
      frames.set(key, { k, cells })
      return cells
    },
  }
}

/** A tank: a well (its track), a lit top edge, the level filled from the left with its own light on top (the meniscus),
 * quarter notches on the floor, and the goal as a tick that stands out of the well. h is in pixels (4: a two-row tank). */
function tank(cv: Canvas, x: number, y: number, w: number, h: number, level: number | undefined, color: number, hot: boolean, goal?: number) {
  if (w <= 0 || h <= 0) return
  const f = Math.round(clamp01(level) * w), inset = h >= 4 ? 1 : 0
  cv.rect(x, y, w, h, mix(C.bg, C.muted, 0.2)) // the well
  if (h >= 4) cv.rect(x, y, w, 1, mix(C.bg, C.ink, 0.22)) // its lit top edge (a solid pixel row: no dotted line)
  if (f > 0) {
    cv.rect(x, y + inset, f, h - 2 * inset, mix(C.bg, color, hot ? 0.85 : 0.5)) // the liquid in its station's colour: a dim one for an idle station
    if (h >= 4) cv.rect(x, y + inset, f, 1, mix(color, C.white, hot ? 0.35 : 0.2)) // the meniscus: the level's own light
  }
  if (typeof goal === 'number' && Number.isFinite(goal)) {
    const gx = x + Math.round(clamp01(goal) * w)
    cv.rect(gx, y - 1, 1, h + 2, C.ink) // the goal stands out of the well
  }
}

/** the hero's ring: centre (px) and radius, from the map's height (the ring is as tall as the hero's rows) */
function heroRing(hero: number) {
  const R = Math.max(3, Math.min(hero - 1, 14))
  return { R, cx: 2 + R, cy: hero } // hero rows are 2 px each: the middle of the hero is px hero
}

function drawStill(cv: Canvas, cols: number, plan: Plan, d: MapIn) {
  if (plan.mode === 'columns') return drawColumns(cv, cols, plan, d)
  const { cards, more } = slotsOf(cols, plan)
  const core = d.core
  if (plan.mode === 'board' && plan.hero > 0) {
    const { R, cx, cy } = heroRing(plan.hero)
    // the ring: a track, its done steps lit from the top, clockwise; anti-aliased (each point shares its light between the
    // four pixels round it) and two bands thick, the hero's weight beside the thin tanks
    const frac = core && core.total ? core.done / core.total : 0
    const lit = core && core.total && core.done >= core.total ? C.ok : C.accent
    const n = Math.ceil(TAU * R * 6)
    for (const RR of [R, R - 1]) for (let k = 0; k < n; k++) {
      const u = k / n, a = -Math.PI / 2 + u * TAU, col = u < frac ? lit : mix(C.bg, C.muted, 0.55)
      const x = cx + RR * Math.cos(a), y = cy + RR * Math.sin(a), xi = Math.floor(x), yi = Math.floor(y), fx = x - xi, fy = y - yi
      const w = RR === R ? 1 : 0.7
      cv.dot(xi, yi, col, w * (1 - fx) * (1 - fy))
      cv.dot(xi + 1, yi, col, w * fx * (1 - fy))
      cv.dot(xi, yi + 1, col, w * (1 - fx) * fy)
      cv.dot(xi + 1, yi + 1, col, w * fx * fy)
    }
    const mid = Math.floor(plan.hero / 2), w = Math.max(4, 2 * R - 2)
    const centre = (row: number, s: string, color: number) => {
      const t = fit(s, w)
      cv.write(Math.round(cx - [...t].length / 2), row, t, color)
    }
    if (core) {
      // T-13720: a word the ring has no room for is left out, never cut, since the words beside the ring say it whole
      const beside = cols - (cx + R + 3) - 2 >= 8
      const whole = (...forms: string[]) => forms.find(s => [...s].length <= w) ?? (beside ? '' : forms[0]!)
      centre(mid - 1, whole(core.id), C.accent)
      centre(mid, whole(core.stage), C.ink)
      if (core.total) centre(mid + 1, whole(`${core.done}/${core.total} steps`, `${core.done}/${core.total}`), C.dim)
    } else {
      centre(mid - 1, 'SAMPO', C.muted)
      centre(mid, d.working ? 'working' : 'idle', C.dim)
    }
    // the hero's words, to the ring's right: the task's id and stage, its title (two lines), its steps as a tank with the
    // figure, its criteria; or, with no task in focus, what the pane is waiting on
    const hx = cx + R + 3, hw = cols - hx - 2
    if (core && hw >= 8) {
      const titles = wrap(core.title ?? '', hw, plan.hero >= 11 ? 3 : plan.hero >= 9 ? 2 : 1)
      const hasCrit = !!core.criteria && plan.hero >= 9
      const need = 1 + titles.length + 1 + 2 + (hasCrit ? 1 : 0)
      let r = Math.max(0, Math.floor((plan.hero - need) / 2))
      cv.write(hx, r, fit(core.id, hw), C.accent)
      cv.write(hx + core.id.length + 2, r, fit(core.stage, Math.max(0, hw - core.id.length - 2)), C.ink)
      r++
      for (const s of titles) cv.write(hx, r++, s, C.white)
      r++
      const fig = core.total ? `${core.done}/${core.total} steps` : ''
      const tw = Math.max(4, hw - fig.length - 2)
      tank(cv, hx, r * 2, tw, 4, core.total ? core.done / core.total : 0, core.total && core.done >= core.total ? C.ok : C.accent, true)
      if (fig) cv.write(hx + hw - fig.length, r, fig, C.dim)
      r += 2
      if (hasCrit && r < plan.hero) cv.write(hx, r, fit(core.criteria ?? '', hw), C.muted)
    } else if (hw >= 8) {
      cv.write(hx, Math.floor(plan.hero / 2), fit(d.working ? 'no task in focus · working' : 'no task in focus · idle', hw), C.dim)
    }
  } else if (plan.mode === 'list') {
    // list: the task in focus (its id and stage; with six rows its title and its steps as a tank), then the stations
    if (core) {
      cv.write(2, 0, core.id, C.accent)
      cv.write(2 + core.id.length + 2, 0, fit(core.stage, Math.max(0, cols - core.id.length - 6)), C.ink)
      const fig = core.total ? `${core.done}/${core.total} steps` : ''
      const done = core.total ? core.done / core.total : 0, lit = core.total && core.done >= core.total ? C.ok : C.accent
      if (plan.hero >= 6) { // the title takes the rows above a blank one and the two-row steps tank
        wrap(core.title ?? '', cols - 4, plan.hero - 4).forEach((s, i) => cv.write(2, 1 + i, s, C.white))
        tank(cv, 2, (plan.hero - 2) * 2, Math.max(4, cols - 4 - fig.length - 2), 4, done, lit, true)
        if (fig) cv.write(cols - 2 - fig.length, plan.hero - 2, fig, C.dim)
      } else {
        tank(cv, 2, 2, Math.max(4, cols - 4 - fig.length - 2), 2, done, lit, true)
        if (fig) cv.write(cols - 2 - fig.length, 1, fig, C.dim)
      }
    } else {
      cv.write(2, 0, d.working ? 'SAMPO working' : 'SAMPO idle', C.muted)
    }
  }
  d.stations.slice(0, cards.length).forEach((st, i) => {
    const s = cards[i]!
    const num = String(i + 1).padStart(2, '0'), name = plain(st.name), head = plain(st.head)
    // the type scale, by colour tier (the canvas has no weight): the task's title above is the top tier (white), the
    // label in its station's colour, the figure white and
    // right-aligned, the caption dim; YOU (the focal card) is the one lit panel and the brightest name and figure
    const focalCard = plan.mode === 'board' && plan.focal > 0 && i === 0
    if (plan.mode === 'board') {
      // a card: a filled panel a shade off the ground; the focal card lit in its colour, the others quieter
      cv.rect(s.x, s.row * 2, s.w, s.h * 2, focalCard ? mix(C.bg, st.color, 0.09) : mix(C.bg, C.ink, 0.025))
    }
    cv.write(s.x + 1, s.row, num, C.dim)
    cv.write(s.x + 4, s.row, name, focalCard ? mix(st.color, C.white, 0.3) : st.hot ? st.color : C.muted)
    const figW = Math.max(0, s.w - 4 - [...name].length - 2), fig = fit(head, figW)
    cv.write(s.x + s.w - 1 - [...fig].length, s.row, fig, focalCard ? C.white : mix(C.ink, C.white, 0.5))
    tank(cv, s.tankX, s.tank, s.tankW, s.tankH, st.level, st.color, st.hot, st.goal)
    if (plan.mode === 'board' && s.cap > 0) { // the caption, and the tank's share of its own scale as a real figure at its right
      const pct = typeof st.level === 'number' && Number.isFinite(st.level) ? `${Math.round(clamp01(st.level) * 100)}%` : ''
      cv.write(s.x + s.w - 1 - pct.length, s.row + s.cap, pct, st.hot ? st.color : C.muted)
      cv.write(s.x + 1, s.row + s.cap, fit(plain(st.line), s.w - 3 - pct.length), C.dim)
    }
  })
  if (plan.mode === 'board' && plan.focal && d.stations.length - 1 < 2 * plan.R - 2) { // an empty cell says what a tank is
    const p = boardPos(plan, d.stations.length - 1)
    cv.write(p.x + 2, p.row + 1, 'tank: share of its own scale', C.dim)
    cv.write(p.x + 2, p.row + 2, 'bright tank: busy now', C.dim)
  }
  if (more) cv.write(more.x + 1, more.row, `+${plan.n - plan.shown} more`, C.dim)
}

function drawMoving(cv: Canvas, cols: number, plan: Plan, d: MapIn, t: number) {
  if (plan.mode === 'columns') return sloshColumns(cv, plan, d, t)
  const { cards } = slotsOf(cols, plan)
  if (plan.mode === 'board' && plan.hero > 0) {
    // the hero's comet: a bright head and a fading tail, a turn every 6 s; at idle a dimmer, slower one (it still moves)
    const { R, cx, cy } = heroRing(plan.hero)
    const idle = d.working ? 1 : 0.4
    const head = -Math.PI / 2 + (t / (d.working ? 6 : 14)) * TAU
    for (let k = 0; k < 14; k++) {
      const a = head - k * 0.045
      cv.dot(cx + R * Math.cos(a), cy + R * Math.sin(a), mix(C.accent, C.white, 0.35), idle * Math.max(0.15, 1 - k * 0.065))
    }
  }
  d.stations.slice(0, cards.length).forEach((s, i) => { // T-13892: the frame's own time t, never the clock: a cached frame is the same frame
    const sl = cards[i]!, ph = (i * 0.37) % 1
    const fw = Math.round(clamp01(s.level) * sl.tankW)
    if (fw >= 3) { // a packet runs along the filled part: lit for a busy station, dimmer and slower at idle, a tail behind it
      const u = ((t / (s.hot ? 2.2 : 3.4) + ph) % 1 + 1) % 1, a = s.hot ? 1 : 0.5
      const px = sl.tankX + Math.floor(smooth(u) * (fw - 2))
      for (let k = 2; k >= 1; k--) cv.rect(Math.max(sl.tankX, px - k * 2), sl.tank, 2, sl.tankH, mix(s.color, C.white, 0.2), a * (0.6 - k * 0.2)) // a tail stays inside its tank
      cv.rect(px, sl.tank, 2, sl.tankH, mix(s.color, C.white, 0.5 * a), 1)
    }
    if (s.hot && sl.tankW > 0) { // a sheen crosses a busy tank: the glass of it, never more than a shade
      const sx = sl.tankX + Math.floor(((t / 4 + ph) % 1) * sl.tankW)
      cv.rect(sx, sl.tank, 3, sl.tankH, C.white, 0.08)
    }
    // a heartbeat: when this station's facts changed in the last 1.5 s, a ring opens out from its tank's end and fades
    const age = t - (changedAt.get(s.key) ?? -Infinity)
    if (age >= 0 && age < 1.5) {
      const r = 1 + 6 * smooth(age / 1.5), g = 1 - age / 1.5
      const hx = sl.tankX + fw, hy = sl.tank + sl.tankH / 2
      for (let k = 0; k < 12; k++) {
        const a = (k / 12) * TAU
        cv.dot(hx + Math.cos(a) * r, hy + Math.sin(a) * r, mix(s.color, C.white, 0.3), 0.9 * g)
      }
    }
  })
}

// the columns' names: whole words (seven cells at most, so each fits its tank's column), in two bands of six
const SHORT: Record<string, string> = { you: 'YOU', lanes: 'LANES', merge: 'MERGE', cpu: 'CPU', models: 'MODELS', sampo: 'QUEUE', library: 'LIBRARY',
  state: 'STATE', sessions: 'SESSION', tests: 'TESTS', spend: 'SPEND', loop: 'LOOP' }
const BANDS = ['WORK', 'STORE & SPEND'] // the row labels: the first six stations are the work, the rest the store and the spend
/** where a station's tank stands: its column, its band's label and figure rows, its pixel top and height (a text row is two
 * pixel rows), and its name row */
function colGeom(plan: Extract<Plan, { mode: 'columns' }>, i: number) {
  const b = Math.floor(i / 6), c = i % 6, Y = plan.hero + b * (plan.tankH + 4)
  return { b, x: 2 + c * plan.pitch, labelRow: Y, figRow: Y + 1, top: (Y + 2) * 2, H: plan.tankH * 2, nameRow: Y + 2 + plan.tankH }
}

/** The narrow pane as columns: the task in focus on top (its id and stage, its steps, its title), then one tank a station
 * standing up: its share of its own scale above, its scale ticks on its edge, its goal as a tick, its name under it. */
function drawColumns(cv: Canvas, cols: number, plan: Extract<Plan, { mode: 'columns' }>, d: MapIn) {
  const core = d.core
  if (core) {
    const fig = core.total ? `${core.done}/${core.total} steps` : ''
    cv.write(2, 0, core.id, C.accent)
    const sw = Math.max(0, cols - 4 - core.id.length - 2 - fig.length - 2)
    cv.write(2 + core.id.length + 2, 0, fit(core.stage, sw), C.ink)
    if (fig) cv.write(cols - 2 - fig.length, 0, fig, C.dim)
    wrap(core.title ?? '', cols - 4, Math.max(1, plan.hero - 1)).forEach((s, i) => cv.write(2, 1 + i, s, C.white))
  } else cv.write(2, 0, d.working ? 'SAMPO working' : 'SAMPO idle', C.muted)
  d.stations.slice(0, plan.n).forEach((s, i) => {
    const g = colGeom(plan, i), x = g.x, w = plan.w, H = g.H, bottom = g.top + H, lvl = clamp01(s.level), f = Math.round(lvl * H)
    const col = s.hot ? s.color : C.muted
    // T-14624: YOU (station 0) is the focal station, as on the wide board: a lit panel, the brightest name, a white figure
    const focal = i === 0
    if (i % 6 === 0) cv.write(2, g.labelRow, BANDS[g.b] ?? '', C.muted) // the band's row label (its stations below it)
    if (focal) cv.rect(x - 1, g.figRow * 2, w + 2, (g.nameRow - g.figRow + 1) * 2, mix(C.bg, s.color, 0.09))
    cv.rect(x, g.top, w, H, mix(C.bg, C.muted, 0.2)) // the well, from its top to its floor
    if (f > 0) {
      cv.rect(x, bottom - f, w, f, mix(C.bg, s.color, s.hot ? 0.85 : 0.5)) // the liquid, in its station's colour
      cv.rect(x, bottom - f, w, 1, mix(col, C.white, 0.5)) // the surface: a solid pixel row
    }
    for (const q of [0.25, 0.5, 0.75]) cv.dot(x + w, bottom - Math.round(q * H), mix(C.bg, C.ink, 0.35), 1) // the scale on the gap's edge
    if (typeof s.goal === 'number' && Number.isFinite(s.goal)) {
      const gy = bottom - Math.round(clamp01(s.goal) * H)
      cv.rect(x - 1, gy, w + 2, 1, C.ink) // the goal stands out of the well
    }
    // the share: a four-cell figure field, so the figures line up; YOU prints its head instead (its words, cut to the column)
    if (focal) cv.write(x, g.figRow, fit(plain(s.head), w), C.white)
    else cv.write(x, g.figRow, `${Math.round(lvl * 100)}%`.padStart(4), mix(C.ink, C.white, 0.5))
    cv.write(x, g.nameRow, fit(SHORT[s.key] ?? plain(s.name), w), focal ? mix(s.color, C.white, 0.3) : col) // the name under its tank, whole
  })
}

/** the columns' surfaces slosh: a slow wave along each liquid's top, a little quicker for a busy station */
function sloshColumns(cv: Canvas, plan: Extract<Plan, { mode: 'columns' }>, d: MapIn, t: number) {
  d.stations.slice(0, plan.n).forEach((s, i) => {
    const g = colGeom(plan, i), f = Math.round(clamp01(s.level) * g.H)
    if (f < 2) return
    const y0 = g.top + g.H - f
    for (let j = 0; j < plan.w; j++) {
      const wob = Math.sin(t * (s.hot ? 2.4 : 1.2) + i * 0.9 + j * 1.3) * 0.6
      cv.dot(g.x + j, y0 + Math.round(wob), mix(s.hot ? s.color : C.muted, C.white, 0.6), 0.6)
    }
  })
}

/** The narrow pane's map as text rows, for a pane too small for the board's tanks: a row a station, its node and its facts,
 * the busy ones lit. */
export function mapRows(cols: number, d: MapIn): { text: string; color: number; dim: string }[] {
  // T-12888 round 2: each row keeps its gauge, the same share of its figure as the rail (a solid run lit, a dotted run not)
  const gauge = (s: Station) => {
    const w = 8, f = railFill(s.level, w)
    return '━'.repeat(f) + '╌'.repeat(w - f)
  }
  return d.stations.map(s => ({
    text: fit(`${s.hot ? '●' : '○'} ${plain(s.name)} ${gauge(s)} ${plain(s.head)}`, cols),
    color: s.hot ? s.color : C.muted,
    dim: fitText(plain(s.line), cols - 2),
  }))
}
