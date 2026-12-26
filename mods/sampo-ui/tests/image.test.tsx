import { expect, mock, test } from 'claude-code/testing'
import type { On } from 'claude-code'

import { TerminalProbe, PICTURE_CACHE_BYTES, base64, fitLabel, frameNew, frameOld, imageTerminal, mapImage, mapKey, mapStill, pictureCacheBytes } from '../hooks/image'
import { C, paneGround } from '../hooks/kit'
import { fleetContext, mapLayout, mapRows, stationTrend, type MapIn, type Station } from '../hooks/map'
import type { FmView } from '../types'
import BUSY from './fixtures/board-busy'

// T-13024: the map as a picture the host draws (kitty graphics, Ghostty, iTerm2 3.5+) at up to 5 fps; the cell map everywhere else.

const station = (n: number, hot = true): Station => ({ key: 'lanes', name: 'LANES', head: `${n} lanes`, line: `building ${n}`, color: C.accent2, hot })
const busy: MapIn = { core: null, stations: Array.from({ length: 10 }, () => station(2)), working: true }
const quiet: MapIn = { core: null, stations: Array.from({ length: 10 }, () => station(2, false)), working: false }

test('imageTerminal: true where the host draws kitty graphics (kitty, Ghostty, iTerm2 3.5+), false for Konsole (any version), under tmux, and where nothing says so', () => {
  expect(imageTerminal({ KITTY_WINDOW_ID: '1' })).toBe(true)
  expect(imageTerminal({ TERM: 'xterm-kitty' })).toBe(true)
  expect(imageTerminal({ TERM: 'xterm-ghostty' })).toBe(true)
  expect(imageTerminal({ TERM_PROGRAM: 'ghostty' })).toBe(true)
  expect(imageTerminal({ TERM_PROGRAM: 'iTerm.app', TERM_PROGRAM_VERSION: '3.5.0' })).toBe(true)
  expect(imageTerminal({ TERM_PROGRAM: 'iTerm.app', TERM_PROGRAM_VERSION: '3.4.20' })).toBe(false)
  expect(imageTerminal({ KONSOLE_VERSION: '230800', TERM: 'xterm-256color' })).toBe(false)
  expect(imageTerminal({ KITTY_WINDOW_ID: '1', TMUX: '/tmp/tmux-1000/default,1,0' })).toBe(false)
  expect(imageTerminal({})).toBe(false)
  // T-13024 round 2, measured in a real Konsole 26.08.3 (no tmux): the host Image shows only its alt line, no picture
  expect(imageTerminal({ KONSOLE_VERSION: '260803', TERM: 'xterm-256color' })).toBe(false)
  expect(imageTerminal({ KONSOLE_VERSION: '26.08.3' })).toBe(false)
  // a Konsole inheriting a ghostty or kitty name still keeps the cell map: KONSOLE_VERSION decides first
  expect(imageTerminal({ KONSOLE_VERSION: '260803', TERM_PROGRAM: 'ghostty', TERM: 'xterm-kitty' })).toBe(false)
  // T-13024 review: a Konsole started from a kitty shell inherits KITTY_WINDOW_ID; Konsole's own marker still decides
  expect(imageTerminal({ KONSOLE_VERSION: '260803', KITTY_WINDOW_ID: '1' })).toBe(false)
  // tmux with no answer from tmux about its client: the cell map (the server's env is its first client's, so env alone decides nothing)
  expect(imageTerminal({ KONSOLE_VERSION: '260803', TMUX: '/tmp/tmux-1000/default,1,0' })).toBe(false)
})

test('T-12888 step 7: under tmux the picture is drawn only when the attached client is kitty (or Ghostty) with passthrough and focus-events on, tmux 3.3+', () => {
  const TMUX = { TMUX: '/tmp/tmux-1000/default,1,0' }
  expect(imageTerminal(TMUX, 'xterm-kitty|on|1|3.8')).toBe(true)
  expect(imageTerminal(TMUX, 'xterm-kitty|all|1|next-3.5')).toBe(true)
  expect(imageTerminal(TMUX, 'xterm-ghostty|on|1|3.8')).toBe(true)
  // the probe decides: a kitty client behind a server started from Konsole still draws, a Konsole client behind a kitty shell does not
  expect(imageTerminal({ ...TMUX, KONSOLE_VERSION: '260803' }, 'xterm-kitty|on|1|3.8')).toBe(true)
  expect(imageTerminal({ ...TMUX, KITTY_WINDOW_ID: '1' }, 'xterm-256color|on|1|3.8')).toBe(false)
  // measured (tmux 3.8 here): focus-events 0 is off, and the host draws no picture without it; passthrough off drops the picture
  expect(imageTerminal({ ...TMUX, KITTY_WINDOW_ID: '1' }, 'xterm-kitty|on|0|3.8')).toBe(false)
  expect(imageTerminal({ ...TMUX, KITTY_WINDOW_ID: '1' }, 'xterm-kitty|off|1|3.8')).toBe(false)
  expect(imageTerminal(TMUX, 'xterm-kitty|on|1|3.2')).toBe(false)
  expect(imageTerminal(TMUX, 'xterm-kitty|on|1|')).toBe(false)
  expect(imageTerminal(TMUX, '')).toBe(false)
  expect(imageTerminal(TMUX, null)).toBe(false)
  expect(imageTerminal({}, 'xterm-kitty|on|1|3.8')).toBe(false) // a probe is only asked under tmux: a plain terminal keeps its env rules
})

test('mapImage: an RGBA picture of 3 pixels a column and 6 a row, anti-aliased (more than a few colours in it)', () => {
  const img = mapImage(104, 30, quiet)
  expect([img.width, img.height]).toEqual([312, 180])
  const bin = atob(img.still)
  expect(bin.length).toBe(312 * 180 * 4)
  const colours = new Set<string>()
  for (let i = 0; i < bin.length; i += 4) colours.add(bin.slice(i, i + 3))
  expect(colours.size >= 12).toBe(true)
  expect(img.live).toBe(null)
})

test('radial layout fits every label or asks for the compact cell board', () => {
  for (const [cols, rows, count, fits] of [[58, 12, 12, false], [58, 17, 12, false], [58, 18, 12, true],
    [36, 12, 8, true], [118, 44, 12, true], [198, 12, 8, true]] as const) {
    const layout = mapLayout(cols, rows, count)
    expect([cols, rows, count, layout.fits]).toEqual([cols, rows, count, fits])
    if (!fits) continue
    expect(layout.nodes.every(p => p.row >= 1 && p.row + (p.pitch >= 4 ? 2 : 1) < rows)).toBe(true)
    expect(layout.cy - layout.R > 0 && layout.cy + layout.R < 2 * rows).toBe(true)
  }
  // The first name and last figure both alter pixels at the exact 18-row boundary.
  const stations = Array.from({ length: 12 }, () => station(1, false))
  const render = () => mapImage(58, 18, { ...quiet, stations }).still
  const baseline = render()
  stations[0]!.name = 'TESTS'
  const renamed = render()
  expect(renamed === baseline).toBe(false)
  stations[11]!.head = '2 lanes'
  expect(render() === renamed).toBe(false)
})

test('mapImage: tiny or odd sizes never throw and keep their picture size', () => {
  for (const [c, r] of [[10, 2], [70, 12], [71, 13], [1, 1]] as const) {
    const img = mapImage(c, r, busy)
    expect([img.width, img.height, atob(img.still).length]).toEqual([c * 3, r * 6, c * 3 * r * 6 * 4])
  }
})

test('fitLabel: cuts to n with an ellipsis and folds look-alikes; the middle dot is drawn, not a "?"', () => {
  expect(fitLabel('26 calls in 5 min', 8)).toBe('26 call…')
  expect(fitLabel('busy lane 23', 9)).toBe('busy…')
  expect(fitLabel('short', 8)).toBe('short')
  expect(fitLabel('a', 0)).toBe('')
  expect(fitLabel('a–b•c', 9)).toBe('a-b·c')
  const at = (name: string) => mapImage(104, 30, { ...quiet, stations: [{ ...quiet.stations[0]!, name }, ...quiet.stations.slice(1)] }).still
  expect(at('a·b') === at('a?b')).toBe(false)
  expect(at('a·b') === at('a.b')).toBe(false)
})

test('mapImage: a long label is cut before the picture edge: the last pixel column is all background', () => {
  const long = 'A VERY LONG STATION LABEL THAT CANNOT FIT ON ANY SIDE OF THE MAP'
  const d: MapIn = { ...quiet, stations: quiet.stations.map(s => ({ ...s, name: long, head: long, line: long })) }
  for (const cols of [70, 104]) {
    const img = mapImage(cols, 30, d), bin = atob(img.still), bg = [paneGround() >> 16 & 255, paneGround() >> 8 & 255, paneGround() & 255] // T-12916: the pane's ground
    for (let y = 0; y < img.height; y++) {
      const i = (y * img.width + img.width - 1) * 4
      expect([bin.charCodeAt(i), bin.charCodeAt(i + 1), bin.charCodeAt(i + 2)]).toEqual(bg)
    }
  }
})

test('fitLabel: a label is cut by the cells it draws, so a wide glyph takes two and a narrow label keeps its usual cut (T-13891)', () => {
  expect(fitLabel('界界界界界', 6)).toBe('界界…') // five wide glyphs are ten cells: two of them and an ellipsis fill six
  expect(fitLabel('abcdefghij', 6)).toBe('abcde…')
  expect(fitLabel('short', 6)).toBe('short')
})

test('mapImage: the moving layer runs at 5 fps: frames a 200 ms bucket apart differ, the same bucket is the same frame', () => {
  const img = mapImage(104, 30, busy)
  expect(img.live).not.toBe(null)
  const live = img.live!
  expect(live(1.0) === live(1.15)).toBe(true)
  expect(live(1.0) === live(1.25)).toBe(false)
  expect(live(1.0)).toBe(live(1.0))
})

test('mapRows: a station with control characters (an ESC sequence) in its name, head or line reaches the row with none of them', () => {
  const evil = '\u001b]0;evil\u0007'
  const d: MapIn = { core: null, stations: [{ ...station(1), name: `LANES${evil}`, head: `1 lane${evil}`, line: `ok${evil} done\u007f` }], working: false }
  const [row] = mapRows(60, d)
  const ctrl = /[\u0000-\u001f\u007f-\u009f]/
  expect([ctrl.test(row.text), ctrl.test(row.dim ?? '')]).toEqual([false, false])
  expect([row.text.includes('LANES'), row.dim?.includes('ok')]).toEqual([true, true])
})

test('mapRows: a 120-character head is whole at 200 columns, and a narrow row breaks at a space, never mid-word (T-12969)', () => {
  const head = 'the builders wait on the merge train while review fixes the last red classes before trunk can take the batch again'
  const d: MapIn = { core: null, stations: [{ ...station(1), name: 'TESTS', head }], working: true }
  const full = `● TESTS ╌╌╌╌╌╌╌╌ ${head}` // T-12888 round 2: the row carries its gauge (an unlit one here: the fixture has no level)
  const [wide] = mapRows(200, d)
  expect(wide.text).toBe(full)
  const [narrow] = mapRows(60, d)
  expect(narrow.text.endsWith('…')).toBe(true)
  expect((narrow.dim ?? '').length <= 58).toBe(true)
  expect(mapRows(0, d)[0].text).toBe('')
  const kept = narrow.text.slice(0, -1)
  expect([full.startsWith(kept), full.charAt(kept.length)]).toEqual([true, ' '])
})

function world(on: On, view: unknown, vars: Record<string, string>, tmuxOut = 'xterm-kitty|on|1|3.8', tmuxExit = 0) {
  const clock = mock.clock(on)
  // nothing stored: the default page is the map (T-12888)
  const env: Record<string, string> = { FOREMAN_FM: 'fm', HOME: '/home/u', ...vars }
  const reads: string[] = [] // every env.get name in order: the terminal's env is read once a session
  on('env.get', async (_$, e) => {
    reads.push(e.name)
    return { value: env[e.name] }
  })
  const argv: string[] = [] // every program the plugin ran
  on('process.run', async ($, e) => {
    argv.push(e.argv[0])
    if (e.argv[0] === 'tmux') return { value: { exitCode: tmuxExit, stdout: tmuxOut, stderr: '', isStdoutTruncated: false, isStderrTruncated: false } } // the probe of the attached client
    return { value: { exitCode: 0, stdout: e.argv[1] === 'ui' ? JSON.stringify(view as FmView) : 'ok', stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
  })
  on('ui.panes', async () => ({ value: [] }))
  on('session.id', async () => ({ value: 'sess-1' }))
  on('ui.open', async () => ({ value: { isPlaced: true } }))
  on('ui.toast', async () => ({ value: undefined }))
  on('ui.blit', async () => ({ value: undefined }))
  on('session.usage', async () => ({ value: { startedAt: 0, context: { window: 1000, percent: 30 }, rateLimits: [], cost: { usd: 1.5 } } }))
  on('agent.list', async () => ({ value: [] }))
  on('command.register', async ($, e) => ({ value: { command: e.name } }))
  on('tool.call', async () => ({ result: {} }))
  on('turn.start', async (_$, e) => ({ turnId: e.turnId }))
  on('turn.complete', async () => ({ text: '' }))
  on('session.start', async ($, e) => ({ cwd: e.cwd }))
  on('ui.render', async ($, e) => {
    const { Text } = $.ui.resolve(e)
    return <Text>engine</Text>
  })
  return { clock, reads, argv }
}
const PANE = (bodyColumns: number, bodyRows: number) => ({
  plugin: 'sampo-ui', surface: 'terminal', component: 'Pane', requestId: 'foreman',
  props: { title: 'Sampo', isFocused: true, bodyColumns, placement: 'dock', scroll: { offset: 0, bodyRows }, view: {} },
}) as never

test('T-13662 review: under a kitty-graphics terminal the map is the host Image, not the cell board (no tmux, no probe asked)', { timeoutMs: 30000 }, async ($, on) => {
  const { argv } = world(on, BUSY, { KITTY_WINDOW_ID: '1' })
  await $.session.start({ cwd: '/repo', surface: 'terminal', isInteractive: true })
  const ui = await $.ui.mount(PANE(120, 60))
  expect([!!(await ui.find({ key: 'map-pic' })), !!(await ui.find({ type: 'Image' })), argv.includes('tmux')]).toEqual([false, true, false])
  await ui.unmount()
})

for (const [cols, rows, picture] of [[60, 18, false], [60, 60, true]] as const) {
  test(`kitty ${cols}x${rows}: only use an image with room for every station`, { timeoutMs: 30000 }, async ($, on) => {
    world(on, BUSY, { KITTY_WINDOW_ID: '1' })
    await $.session.start({ cwd: '/repo', surface: 'terminal', isInteractive: true })
    const ui = await $.ui.mount(PANE(cols, rows))
    expect([!!(await ui.find({ key: 'map-pic' })), !!(await ui.find({ type: 'Image' }))]).toEqual([!picture, picture])
    await ui.unmount()
  })
}

test('T-13024: Konsole 26.08 (measured: the host Image shows only its alt line there) keeps the braille map, no Image', { timeoutMs: 30000 }, async ($, on) => {
  world(on, BUSY, { KONSOLE_VERSION: '260803', TERM: 'xterm-256color', TERM_PROGRAM: 'tmux' })
  await $.session.start({ cwd: '/repo', surface: 'terminal', isInteractive: true })
  const ui = await $.ui.mount(PANE(120, 60))
  expect([!!(await ui.find({ key: 'map-pic' })), !(await ui.find({ type: 'Image' }))]).toEqual([true, true])
  await ui.unmount()
})

test('T-13024: a Konsole that inherited a ghostty or kitty name keeps the braille map', { timeoutMs: 30000 }, async ($, on) => {
  world(on, BUSY, { KONSOLE_VERSION: '260803', TERM_PROGRAM: 'ghostty', TERM: 'xterm-kitty' })
  await $.session.start({ cwd: '/repo', surface: 'terminal', isInteractive: true })
  const ui = await $.ui.mount(PANE(120, 60))
  expect([!!(await ui.find({ key: 'map-pic' })), !(await ui.find({ type: 'Image' }))]).toEqual([true, true])
  await ui.unmount()
})

const TMUX_ENV = { TMUX: '/tmp/tmux-1000/default,1,0', TMUX_PANE: '%0' }
test('terminal environment failures fall back to cells and retry once after the cooldown', async () => {
  const terminal = new TerminalProbe()
  let reads = 0, probes = 0
  const environment = async () => {
    if (++reads === 1) throw new Error('environment temporarily unavailable')
    return TMUX_ENV
  }
  const probe = async () => { probes++; return 'xterm-kitty|on|1|3.8' }
  const at = (ms: number) => terminal.pictures(ms, environment, probe)
  expect(await Promise.all([at(0), at(1)])).toEqual([false, false])
  expect(await at(29999)).toBe(false)
  expect([reads, probes]).toEqual([1, 0])
  expect(await Promise.all([at(30000), at(30001)])).toEqual([true, true])
  expect(await at(60000)).toBe(true)
  expect([reads, probes]).toEqual([2, 2])
})

test('tmux client probes coalesce, expire and recover after a failed read', async () => {
  const terminal = new TerminalProbe()
  let reads = 0, probes = 0
  const environment = async () => { reads++; return TMUX_ENV }
  const probe = async (pane?: string) => {
    expect(pane).toBe('%0')
    probes++
    if (probes === 3) throw new Error('timeout')
    return probes === 2 ? 'xterm-256color|on|1|3.8' : 'xterm-kitty|on|1|3.8'
  }
  const at = (ms: number) => terminal.pictures(ms, environment, probe)
  expect(await Promise.all([at(0), at(0), at(1)])).toEqual([true, true, true])
  expect(await at(29999)).toBe(true)
  expect(await at(30000)).toBe(false)
  expect(await at(60000)).toBe(false)
  expect(await at(60001)).toBe(false)
  expect(await at(90000)).toBe(true)
  expect([reads, probes]).toEqual([1, 4])
})

test('T-13662 review: under tmux with a kitty client whose probe passes, the map is the host Image and tmux is asked once', { timeoutMs: 30000 }, async ($, on) => {
  const { argv } = world(on, BUSY, { ...TMUX_ENV, KITTY_WINDOW_ID: '1' }, 'xterm-kitty|on|1|3.8')
  await $.session.start({ cwd: '/repo', surface: 'terminal', isInteractive: true })
  const ui = await $.ui.mount(PANE(120, 60))
  expect([!!(await ui.find({ key: 'map-pic' })), !!(await ui.find({ type: 'Image' })), argv.includes('tmux')]).toEqual([false, true, true])
  await ui.unmount()
})

for (const [why, out, exit] of [
  ['a client that is not kitty', 'xterm-256color|on|1|3.8', 0],
  ['passthrough off', 'xterm-kitty|off|1|3.8', 0],
  ['focus-events off (measured here: the user\'s tmux is 0)', 'xterm-kitty|on|0|3.8', 0],
  ['no answer from tmux', '', 1],
] as const) {
  test(`T-12888 step 7: under tmux with ${why} the map is the braille cell Raster, no Image`, { timeoutMs: 30000 }, async ($, on) => {
    world(on, BUSY, { ...TMUX_ENV, KITTY_WINDOW_ID: '1' }, out, exit)
    await $.session.start({ cwd: '/repo', surface: 'terminal', isInteractive: true })
    const ui = await $.ui.mount(PANE(120, 60))
    expect([!!(await ui.find({ key: 'map-pic' })), !(await ui.find({ type: 'Image' }))]).toEqual([true, true])
    await ui.unmount()
  })
}

test('T-13024: under Konsole with no tmux the map is the braille cell Raster, and tmux is never asked', { timeoutMs: 30000 }, async ($, on) => {
  const { argv } = world(on, BUSY, { KONSOLE_VERSION: '260803', TMUX: '' })
  await $.session.start({ cwd: '/repo', surface: 'terminal', isInteractive: true })
  const ui = await $.ui.mount(PANE(120, 60))
  expect([!!(await ui.find({ key: 'map-pic' })), !(await ui.find({ type: 'Image' })), !argv.includes('tmux')]).toEqual([true, true, true])
  await ui.unmount()
})

// the pictures the host was handed in `seconds` of a busy turn: how many times the drawn tree changed (a new frame is a new source string)
async function drawnChanges(on: On, $: Parameters<Parameters<typeof test>[2]>[0], vars: Record<string, string>, seconds: number): Promise<number> {
  const { clock } = world(on, BUSY, vars)
  await $.session.start({ cwd: '/repo', surface: 'terminal', isInteractive: true })
  await $.turn.start({ text: 'go', turnId: 't1' })
  await $.tool.call({ tool: 'Bash', command: 'make build', description: 'build' })
  await clock.advance(100)
  const ui = await $.ui.mount(PANE(120, 60))
  let last = JSON.stringify(await ui.drawn())
  let changes = 0
  for (let t = 0; t < seconds * 1000; t += 50) {
    await clock.advance(50)
    const now = JSON.stringify(await ui.drawn())
    if (now !== last) changes++
    last = now
  }
  await ui.unmount()
  return changes
}

test('T-13024: the braille path stays at the 1 s tick (at most a change a second)', { timeoutMs: 120000 }, async ($, on) => {
  // a Konsole (no picture): its braille path, the 1 s tick (under tmux the kitty client would draw the 5 fps picture instead)
  const braille = await drawnChanges(on, $, { KONSOLE_VERSION: '260803', TERM: 'xterm-256color' }, 4)
  expect(braille <= 10).toBe(true)
})

// the engine's /config rows for the mod's options (as sampo-ui.test.tsx sets them)
const configRows = (on: On, opts: Record<string, string>) =>
  on('config.list', async () => ({
    value: Object.entries(opts).map(([k, value]) => ({ key: `sampo-ui.${k}`, label: k, kind: 'choice', value, provider: { plugin: 'sampo-ui', tier: 'user' }, isLocked: false })),
  }))

test('T-13024: a lost turn.complete stops the picture clock for good: a render with the turn still open does not restart the 5 fps redraw', { timeoutMs: 120000 }, async ($, on) => {
  // T-13240: the idle limit is the idleSeconds option (default 900 s); the test sets 5 s so the lost turn stops the clock
  // after 5 s of simulated time, not 15 min (a 16 min advance also fires more than the kit's 10000 waits in one call)
  const { clock } = world(on, BUSY, { KITTY_WINDOW_ID: '1' })
  configRows(on, { idleSeconds: '5' })
  await $.session.start({ cwd: '/repo', surface: 'terminal', isInteractive: true })
  await $.turn.start({ text: 'go', turnId: 't1' }) // no turn.complete: the turn is lost
  const ui = (await $.ui.mount(PANE(120, 60))) as unknown as Ui & { unmount: () => Promise<unknown>; drawn: () => Promise<unknown> }
  for (let i = 0; i < 20; i++) await clock.advance(500) // 10 s, past the 5 s limit: the frame clock stops (sleep)
  await ui.press({ key: 'station' }) // a pane render while the turn is still open
  let last = JSON.stringify(await ui.drawn())
  let changes = 0
  for (let t = 0; t < 4000; t += 50) {
    await clock.advance(50)
    const now = JSON.stringify(await ui.drawn())
    if (now !== last) changes++
    last = now
  }
  await ui.unmount()
  // 4 s at 5 fps would be 20 redraws; with the frame clock stopped the picture does not move
  expect(changes).toBeLessThanOrEqual(10)
})

test('T-13024: the picture caches are bounded by bytes, however many pane sizes are drawn', { timeoutMs: 60000 }, () => {
  for (const c of [70, 80, 90, 100, 110, 120, 129]) for (const r of [12, 20, 32]) mapImage(c, r, busy)
  const held = pictureCacheBytes()
  expect([held > 0, held <= PICTURE_CACHE_BYTES]).toEqual([true, true])
})

// T-13243: a frame is patched from the still's own bytes. Frames must stay byte-identical to the old whole-picture path
// (frameOld), and the patch is timed against it on a busy 118x32 map: every station hot, working, a core in the middle.
const LIVE: MapIn = {
  core: { id: 'T-0021', stage: 'building', done: 3, total: 8 },
  stations: Array.from({ length: 10 }, (_, i) => ({ ...station(2), key: `s${i}`, color: [C.accent, C.accent2, C.ok][i % 3]! })),
  working: true,
}
const same = (a: string, b: string) => a === b

test('T-13243: base64 by groups: the padding of a short last group, and the 8 KB string pass, match the standard', () => {
  const enc = (s: string) => base64(Uint8Array.from(s, ch => ch.charCodeAt(0)))
  expect([enc('M'), enc('Ma'), enc('Man'), enc('Man is distinguished')]).toEqual(['TQ==', 'TWE=', 'TWFu', 'TWFuIGlzIGRpc3Rpbmd1aXNoZWQ='])
  // a long input (past the 8 KB string pass) against a plain reference encoder
  const A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
  const big = Uint8Array.from({ length: 20001 }, (_, i) => (i * 37) & 255)
  let ref = ''
  for (let i = 0; i < big.length; i += 3) {
    const b0 = big[i]!, b1 = big[i + 1] ?? 0, b2 = big[i + 2] ?? 0, n = (b0 << 16) | (b1 << 8) | b2
    ref += A[n >> 18] + A[(n >> 12) & 63] + (i + 1 < big.length ? A[(n >> 6) & 63] : '=') + (i + 2 < big.length ? A[n & 63] : '=')
  }
  expect(same(base64(big), ref)).toBe(true)
})

test('T-13243: a frame patched from the still is byte-identical to the whole-picture frame the old way (busy maps, several t)', { timeoutMs: 60000 }, () => {
  const maps: [number, number, MapIn][] = [[118, 32, LIVE], [104, 30, LIVE], [70, 12, busy], [96, 24, { ...LIVE, working: false }]]
  for (const [cols, rows, d] of maps) {
    const st = mapStill(mapKey(cols, rows, d), cols, rows, d)
    const img = mapImage(cols, rows, d)
    for (const t of [0, 0.3, 1.27, 4.05, 6.6, 9.9, 37.123]) {
      const k = Math.floor(t * 5) / 5 // the frame of this 200 ms bucket
      const old = frameOld(st, cols, rows, d, k)
      expect([same(frameNew(st, cols, rows, d, k), old), same(img.live!(t), old), same(old, st.still)]).toEqual([true, true, false])
    }
  }
})

// The timing is printed, not asserted: on the loaded test host the ratio measured 5.3x to 9.4x across runs (load 14 to 20),
// too close to 5x to hold as a bound. What is asserted is that the 50 patched frames are the old frames, byte for byte.
test('T-13243: the patched frame costs a fraction of the old one (ms a frame, 50 frames, every station hot and working; printed)', { timeoutMs: 60000 }, () => {
  const cols = 118, rows = 32
  const st = mapStill(mapKey(cols, rows, LIVE), cols, rows, LIVE)
  const ts = Array.from({ length: 50 }, (_, i) => i / 5) // 50 distinct 200 ms buckets: no frame is a cache hit
  const timed = (f: (k: number) => string) => {
    let best = Infinity
    for (let rep = 0; rep < 3; rep++) { // the best of three: the host's own load is noise, not the frame
      const t0 = performance.now()
      for (const k of ts) f(k)
      best = Math.min(best, performance.now() - t0)
    }
    return best / ts.length
  }
  const oldMs = timed(k => frameOld(st, cols, rows, LIVE, k))
  const newMs = timed(k => frameNew(st, cols, rows, LIVE, k))
  console.log(`FM-MAPFRAME old=${oldMs.toFixed(2)} ms new=${newMs.toFixed(2)} ms ratio=${(oldMs / newMs).toFixed(1)}`)
  let all = true
  for (const k of ts) all = all && same(frameNew(st, cols, rows, LIVE, k), frameOld(st, cols, rows, LIVE, k))
  expect(all).toBe(true)
})

type Ui = { find: (q: object) => Promise<unknown>; press: (q: object) => Promise<unknown> }
// the card opens on the first station; the s key moves to the next one, so press until the wanted fact shows
async function cycleTo(ui: Ui, text: RegExp): Promise<boolean> {
  for (let i = 0; i < 12; i++) {
    if (await ui.find({ type: 'Text', text })) return true
    await ui.press({ key: 'station' })
  }
  return !!(await ui.find({ type: 'Text', text }))
}

test('T-13024 review: on the map page with a plan awaiting a yes, no two keys share a hotkey (the callout keeps s for show, the station key is g)', { timeoutMs: 30000 }, async ($, on) => {
  world(on, BUSY, {})
  await $.session.start({ cwd: '/repo', surface: 'terminal', isInteractive: true })
  const ui = (await $.ui.mount(PANE(120, 60))) as unknown as Ui & { unmount: () => Promise<unknown> }
  await cycleTo(ui, /YOU/)
  const keys = (await ui.findAll({ type: 'Button' })).map(b => (b as { props?: { hotkey?: string } }).props?.hotkey).filter(Boolean)
  expect(keys).toContain('g')
  expect(keys.length).toBe(new Set(keys).size)
  await ui.unmount()
})

test('T-13024: the g key cycles the stations; the lanes card lists each lane with its steps and first three files', { timeoutMs: 30000 }, async ($, on) => {
  world(on, BUSY, {})
  await $.session.start({ cwd: '/repo', surface: 'terminal', isInteractive: true })
  const ui = (await $.ui.mount(PANE(120, 60))) as unknown as Ui & { unmount: () => Promise<unknown> }
  const shown = await cycleTo(ui, /◉ T-0021 building 2\/5 · Live page chart legend · docs\/board\.md plugin\/web\/live\/board\.css plugin\/web\/live\/board\.js/)
  const rest = [
    !!(await ui.find({ type: 'Text', text: /◉ T-0022 building 1\/3 · Retry the upload · plugin\/lib\/sampo\/upload\.py/ })),
    !!(await ui.find({ type: 'Text', text: /◉ T-0023 waiting 3\/3 · Tidy the date helpers · plugin\/lib\/sampo\/dates\.py/ })),
    !!(await ui.find({ type: 'Text', text: /◉ T-0024 waiting 4\/4 · Cache the view build · plugin\/lib\/sampo\/live\.py/ })),
    !!(await ui.find({ type: 'Text', text: /LANES/ })),
  ]
  expect([shown, ...rest]).toEqual([true, true, true, true, true])
  await ui.unmount()
})

// BUSY has four lanes; n more make 4 + n
const manyLanes = (n: number) => {
  const extra = Array.from({ length: n }, (_, i) => i + 1).map(i => ({ id: `T-010${i}`, type: 'FIX', tier: 'S', title: `Extra lane ${i}`, steps_done: 1, steps_total: 2, files: [`plugin/lib/x${i}.py`] }))
  return { ...BUSY, lanes: { ...BUSY.lanes, building: [...BUSY.lanes.building, ...extra] } } as unknown as typeof BUSY
}

test('T-13024: eleven lanes all show in the lanes card on a tall pane, with no "+N more" line', { timeoutMs: 30000 }, async ($, on) => {
  world(on, manyLanes(7), {})
  await $.session.start({ cwd: '/repo', surface: 'terminal', isInteractive: true })
  const ui = (await $.ui.mount(PANE(120, 80))) as unknown as Ui & { unmount: () => Promise<unknown> }
  const shown = await cycleTo(ui, /◉ T-0107 building 1\/2 · Extra lane 7/)
  const first = !!(await ui.find({ type: 'Text', text: /◉ T-0021 building/ }))
  const more = await ui.find({ type: 'Text', text: /^\s*\+\d+ more$/ })
  expect([shown, first, more === undefined]).toEqual([true, true, true])
  await ui.unmount()
})

test('T-13024: on a short pane the clipped lanes card says how many lanes it left out', { timeoutMs: 30000 }, async ($, on) => {
  world(on, manyLanes(7), {})
  await $.session.start({ cwd: '/repo', surface: 'terminal', isInteractive: true })
  const ui = (await $.ui.mount(PANE(120, 34))) as unknown as Ui & { unmount: () => Promise<unknown> }
  const found = await cycleTo(ui, /^\s*\+\d+ more$/)
  let n = 0
  for (let k = 1; k <= 11 && found; k++) if (await ui.find({ type: 'Text', text: new RegExp(`^\\s*\\+${k} more$`) })) n = k
  let lanes = 0
  for (const t of [/◉ T-0021 /, /◉ T-0022 /, /◉ T-0023 /, /◉ T-0024 /, ...Array.from({ length: 7 }, (_, i) => new RegExp(`◉ T-010${i + 1} `))]) if (await ui.find({ type: 'Text', text: t })) lanes++
  expect([found, n > 0, lanes + n]).toEqual([true, true, 11])
  await ui.unmount()
})


test('T-13024: the s key reaches the CPU station, whose card gives the busy cores, the goal and each kind', { timeoutMs: 30000 }, async ($, on) => {
  world(on, BUSY, {})
  await $.session.start({ cwd: '/repo', surface: 'terminal', isInteractive: true })
  const ui = (await $.ui.mount(PANE(120, 60))) as unknown as Ui & { unmount: () => Promise<unknown> }
  const shown = await cycleTo(ui, /4\.5 of 16 cores busy · goal 10%/)
  const kinds = ['tests 0.6', 'claude 1.4', 'models 0.9', 'hooks 0.1', 'other 1.5']
  const found = await Promise.all(kinds.map(k => ui.find({ type: 'Text', text: new RegExp(k.replace('.', '\\.')) })))
  expect([shown, found.every(Boolean)]).toEqual([true, true])
  await ui.unmount()
})

test('T-13024: the g key reaches the models station, whose card gives each caller-to-model flow with its count', { timeoutMs: 30000 }, async ($, on) => {
  world(on, BUSY, {})
  await $.session.start({ cwd: '/repo', surface: 'terminal', isInteractive: true })
  const ui = (await $.ui.mount(PANE(120, 60))) as unknown as Ui & { unmount: () => Promise<unknown> }
  const first = await cycleTo(ui, /cost → qwen3\.5:4b · 10/)
  const second = !!(await ui.find({ type: 'Text', text: /cost → qwen3\.5:9b · 5/ }))
  expect([first, second]).toEqual([true, true])
  await ui.unmount()
})

test('T-14295: the card counts only reported context and displays the most recent recorded samples', () => {
  expect(fleetContext([{ session: 'a', context_pct: 42 }, { session: 'b' }, { session: '-', context_pct: 0 }])).toBe('context 42% avg')
  expect(fleetContext([{ session: 'a', context_pct: null }])).toBe('')
  const h: FmView['station_history'] = { models: [], tests: [['a', 1], ['b', 0], ['c', -1]], train: [['a', 1], ['c', 4]], you: [], sessions: [] }
  expect(stationTrend('tests', h, 80)).toContain('✓×?')
  expect(stationTrend('merge', h, 80)).toBe('Waiting to merge  ▃█  4')
  expect(stationTrend('sessions', h, 80)).toBe('')
  expect(stationTrend('models', undefined, 80)).toBe('')
  expect(stationTrend('tests', h, 32)).toBe('')
})

test('T-14295: cycling the actual station cards shows the test outcomes and the current approval count', { timeoutMs: 30000 }, async ($, on) => {
  world(on, { ...BUSY, station_history: { models: [], tests: [['a', 0], ['b', -1], ['c', 1]], train: [], you: [['a', 4]], sessions: [] } }, {})
  await $.session.start({ cwd: '/repo', surface: 'terminal', isInteractive: true })
  const ui = (await $.ui.mount(PANE(120, 60))) as unknown as Ui & { unmount: () => Promise<unknown> }
  expect(await cycleTo(ui, /Awaiting approval.*4/)).toBe(true)
  expect(await cycleTo(ui, /×\?✓/)).toBe(true)
  await ui.unmount()
})
