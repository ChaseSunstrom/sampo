// T-13024: the Lot Map as one picture the host draws (kitty graphics: kitty, Ghostty, iTerm2 3.5+), anti-aliased, 5 fps
// while anything is busy. The cell map (./map.ts) stays the fallback everywhere else. Both draw from mapLayout, so the
// two stand in the same places. A picture pixel is a third of a cell across and a sixth down, so a cols x rows map is
// (3*cols) x (6*rows) pixels of RGBA. The words are a 3x5 pixel face: it is drawn at pixel size, so it reads at the
// host's scale and needs no font file.
import { C, mix, paneGround } from './kit'
import { fitText, mapLayout, plain, railFill, type MapIn } from './map'

export type MapImage = { width: number; height: number; alt: string; still: string; live: ((t: number) => string) | null }

const PX = 3 // pixels a layout unit takes, both ways (a cell is 3 across and 6 down)
const FPS = 5 // the moving layer's frames a second: each frame is a whole picture the host draws again
const TAU = Math.PI * 2
const smooth = (u: number) => u * u * (3 - 2 * u)
const clamp = (v: number, lo: number, hi: number) => Math.min(hi, Math.max(lo, v))

/** Whether the host here draws kitty graphics: kitty, Ghostty, iTerm2 3.5+. The terminal's own markers
 * (KITTY_WINDOW_ID, KONSOLE_VERSION, TMUX) are read first: the terminal sets them itself, so a shell inherited from
 * another terminal (a Ghostty shell inside Konsole) cannot mislead them; TERM and TERM_PROGRAM come last, as the weak
 * signal. Konsole keeps the cell map (below). tmux: the attached client decides (T-12888 step 7, tmuxPictures): the host's
 * Image draws through Unicode placeholders (inferred from the host's build: its kitty graphics code emits U=1, and it
 * requires kitty 0.28+, the release with placeholders, plus tmux 3.3+, allow-passthrough and focus-events on; not measured
 * in kitty yet). The blank map measured before was under Konsole, not kitty: a raw kitty image through passthrough lands
 * at the outer cursor, which is why placeholders matter. Konsole itself (26.08.3 without tmux: the Image collapses to its one
 * line of alt text, no picture and no cells; Konsole has no Unicode placeholders to anchor one). Konsole therefore
 * returns false before KITTY_WINDOW_ID and TERM are read, so an inherited kitty window id or ghostty or kitty name cannot
 * switch it on. Konsole does answer the kitty graphics query itself (kitten icat --detect-support: 'stream', with and
 * without tmux, 2026-12-12): the protocol works there, the host Image's anchoring does not (T-13198 takes it on). */
export function imageTerminal(env: Record<string, string | undefined>, tmux?: string | null): boolean {
  // T-12888 step 7: under tmux the env is the tmux server's (its first client's), so it says nothing about the terminal the
  // pane is drawn on; the attached client does (tmuxPictures, from one `tmux display -p` probe). Without an answer: the cell map.
  if (env.TMUX) return tmux != null && tmuxPictures(tmux)
  if (env.KONSOLE_VERSION) return false // T-13024 review: before KITTY_WINDOW_ID, which a Konsole started from a kitty shell inherits
  if (env.KITTY_WINDOW_ID) return true
  const term = env.TERM ?? '', program = env.TERM_PROGRAM ?? ''
  if (/kitty|ghostty/.test(term) || program === 'ghostty') return true
  if (program === 'iTerm.app') {
    const [major = 0, minor = 0] = (env.TERM_PROGRAM_VERSION ?? '').split('.').map(Number)
    return major > 3 || (major === 3 && minor >= 5)
  }
  return false
}

/** The probe's format (`tmux display-message -p -t PANE`): the attached client's termname, allow-passthrough, focus-events
 * (1 or on) and tmux's version. True for a kitty or Ghostty client, passthrough on (or all), focus-events on, tmux 3.3+. */
export const TMUX_PROBE = '#{client_termname}|#{allow-passthrough}|#{focus-events}|#{version}'
export function tmuxPictures(probe: string): boolean {
  const [termname = '', passthrough = '', focus = '', version = ''] = probe.trim().split('|')
  const m = /(\d+)\.(\d+)/.exec(version)
  if (!m) return false
  const [major, minor] = [Number(m[1]), Number(m[2])]
  return /kitty|ghostty/.test(termname) && (passthrough === 'on' || passthrough === 'all') && (focus === '1' || focus === 'on')
    && (major > 3 || (major === 3 && minor >= 3))
}

/** The shell's environment lasts a session. A tmux client can reattach or change its options
 * during that session. Share one bounded probe across overlapping renders, including failures. */
export class TerminalProbe {
  private env?: Record<string, string | undefined>
  private checked?: { at: number; ready: Promise<boolean> }

  async pictures(now: number, environment: () => Promise<Record<string, string | undefined>>,
                 probe: (pane?: string) => Promise<string | null>): Promise<boolean> {
    if (!this.checked || now < this.checked.at || now - this.checked.at >= 30000) {
      // Cache only a successful environment read. A transient host failure uses the
      // cell board and shares the same retry interval as a failed tmux probe.
      const read = async () => {
        const env = this.env ??= await environment()
        return imageTerminal(env, env.TMUX ? await probe(env.TMUX_PANE) : null)
      }
      this.checked = { at: now, ready: read().catch(() => false) }
    }
    return this.checked.ready
  }
}

/** An RGB picture, float channels, blended in place. */
class Pic {
  readonly px: Float32Array
  /** When set, each pixel a blend writes is recorded once: its mask (one byte a pixel) and the list of them. A frame's
   * patch touches only these. */
  dirty: { mask: Uint8Array; list: number[] } | null = null
  constructor(readonly w: number, readonly h: number, px?: Float32Array) {
    this.px = px ?? new Float32Array(w * h * 3)
  }
  clear(c: number) {
    for (let i = 0; i < this.px.length; i += 3) this.px[i] = c >> 16 & 255, this.px[i + 1] = c >> 8 & 255, this.px[i + 2] = c & 255
  }
  copy() { return new Pic(this.w, this.h, this.px.slice()) }
  blend(x: number, y: number, c: number, a: number) {
    if (x < 0 || y < 0 || x >= this.w || y >= this.h || a <= 0) return
    const i = (y * this.w + x) * 3, px = this.px
    if (this.dirty && !this.dirty.mask[i / 3]) this.dirty.mask[i / 3] = 1, this.dirty.list.push(i / 3)
    px[i] = px[i]! + ((c >> 16 & 255) - px[i]!) * a
    px[i + 1] = px[i + 1]! + ((c >> 8 & 255) - px[i + 1]!) * a
    px[i + 2] = px[i + 2]! + ((c & 255) - px[i + 2]!) * a
  }
  /** A disc of radius r, its edge anti-aliased over one pixel. */
  disc(cx: number, cy: number, r: number, c: number, a: number) {
    const x0 = Math.max(0, Math.floor(cx - r - 1)), x1 = Math.min(this.w - 1, Math.ceil(cx + r + 1))
    const y0 = Math.max(0, Math.floor(cy - r - 1)), y1 = Math.min(this.h - 1, Math.ceil(cy + r + 1))
    for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
      const cov = clamp(r + 0.5 - Math.hypot(x + 0.5 - cx, y + 0.5 - cy), 0, 1)
      if (cov > 0) this.blend(x, y, c, a * cov)
    }
  }
  /** A line of width w between two points, its edges anti-aliased. */
  seg(x0: number, y0: number, x1: number, y1: number, w: number, c: number, a: number) {
    const pad = w / 2 + 1
    const bx0 = Math.max(0, Math.floor(Math.min(x0, x1) - pad)), bx1 = Math.min(this.w - 1, Math.ceil(Math.max(x0, x1) + pad))
    const by0 = Math.max(0, Math.floor(Math.min(y0, y1) - pad)), by1 = Math.min(this.h - 1, Math.ceil(Math.max(y0, y1) + pad))
    const dx = x1 - x0, dy = y1 - y0, len2 = dx * dx + dy * dy || 1
    for (let y = by0; y <= by1; y++) for (let x = bx0; x <= bx1; x++) {
      const t = clamp(((x + 0.5 - x0) * dx + (y + 0.5 - y0) * dy) / len2, 0, 1)
      const cov = clamp(w / 2 + 0.5 - Math.hypot(x + 0.5 - (x0 + t * dx), y + 0.5 - (y0 + t * dy)), 0, 1)
      if (cov > 0) this.blend(x, y, c, a * cov)
    }
  }
  /** Words in the 3x5 face: a glyph is three columns and five rows, a space between letters. */
  word(x: number, y: number, s: string, c: number) {
    let cx = x
    for (const raw of s.toUpperCase()) {
      const ch = FOLD[raw] ?? raw
      const rows = (FACE[ch] ?? FACE['?']!).split('|')
      rows.forEach((row, ry) => { for (let rx = 0; rx < 3; rx++) if (row[rx] === '#') this.blend(cx + rx, y + ry, c, 1) })
      cx += 4
    }
  }
  /** The picture as RGBA bytes, opaque. */
  rgba(): Uint8Array {
    const out = new Uint8Array(this.w * this.h * 4)
    for (let i = 0, j = 0; i < this.px.length; i += 3, j += 4) {
      out[j] = Math.round(this.px[i]!), out[j + 1] = Math.round(this.px[i + 1]!), out[j + 2] = Math.round(this.px[i + 2]!), out[j + 3] = 255
    }
    return out
  }
}

// The 3x5 face: five rows of three, '#' ink, '|' between rows. Lower case is drawn as capitals; anything else as '?'.
const FACE: Record<string, string> = {
  A: '###|#.#|###|#.#|#.#', B: '##.|#.#|##.|#.#|##.', C: '###|#..|#..|#..|###', D: '##.|#.#|#.#|#.#|##.',
  E: '###|#..|##.|#..|###', F: '###|#..|##.|#..|#..', G: '###|#..|#.#|#.#|###', H: '#.#|#.#|###|#.#|#.#',
  I: '###|.#.|.#.|.#.|###', J: '..#|..#|..#|#.#|###', K: '#.#|#.#|##.|#.#|#.#', L: '#..|#..|#..|#..|###',
  M: '#.#|###|###|#.#|#.#', N: '##.|#.#|#.#|#.#|#.#', O: '###|#.#|#.#|#.#|###', P: '###|#.#|###|#..|#..',
  Q: '###|#.#|#.#|###|..#', R: '###|#.#|##.|#.#|#.#', S: '###|#..|###|..#|###', T: '###|.#.|.#.|.#.|.#.',
  U: '#.#|#.#|#.#|#.#|###', V: '#.#|#.#|#.#|#.#|.#.', W: '#.#|#.#|###|###|#.#', X: '#.#|#.#|.#.|#.#|#.#',
  Y: '#.#|#.#|.#.|.#.|.#.', Z: '###|..#|.#.|#..|###',
  '0': '###|#.#|#.#|#.#|###', '1': '.#.|##.|.#.|.#.|###', '2': '###|..#|###|#..|###', '3': '###|..#|###|..#|###',
  '4': '#.#|#.#|###|..#|..#', '5': '###|#..|###|..#|###', '6': '###|#..|###|#.#|###', '7': '###|..#|..#|..#|..#',
  '8': '###|#.#|###|#.#|###', '9': '###|#.#|###|..#|###',
  ' ': '...|...|...|...|...', '.': '...|...|...|...|.#.', ',': '...|...|...|.#.|#..', ':': '...|.#.|...|.#.|...',
  '-': '...|...|###|...|...', '+': '...|.#.|###|.#.|...', '/': '..#|..#|.#.|#..|#..', '%': '#.#|..#|.#.|#..|#.#',
  '(': '.#.|#..|#..|#..|.#.', ')': '.#.|..#|..#|..#|.#.', '!': '.#.|.#.|.#.|...|.#.', '?': '###|..#|.#.|...|.#.',
  '*': '...|#.#|.#.|#.#|...', '>': '#..|.#.|..#|.#.|#..', '<': '..#|.#.|#..|.#.|..#', '#': '#.#|###|#.#|###|#.#',
  '_': '...|...|...|...|###',
  '·': '...|...|.#.|...|...', '…': '...|...|...|...|#.#', '→': '...|.#.|###|.#.|...', '—': '...|...|###|...|...',
  '=': '...|###|...|###|...', '$': '.##|##.|.#.|.##|##.', '@': '###|#.#|###|#..|###', '&': '##.|##.|.#.|#.#|###',
  '[': '##.|#..|#..|#..|##.', ']': '.##|..#|..#|..#|.##', "'": '.#.|.#.|...|...|...', '"': '#.#|#.#|...|...|...',
  '^': '.#.|#.#|...|...|...', ';': '...|.#.|...|.#.|#..', '|': '.#.|.#.|.#.|.#.|.#.', '~': '...|.##|##.|...|...',
}
/** What a label may hold: every character of s has a glyph in the face (a few look-alikes are folded), so a "?" is only
 * ever drawn for a character the face cannot show. */
const FOLD: Record<string, string> = { '–': '-', '‑': '-', '•': '·', '∙': '·', '⋅': '·', '‘': "'", '’': "'", '“': '"', '”': '"', '×': 'X', '✓': '+', '↑': '^' }
/** A label cut to at most n characters: the last one an ellipsis when it was cut (a clipped word reads as a cut one). */
export function fitLabel(s: string, n: number): string {
  const t = [...s].map(ch => FOLD[ch] ?? ch).join('')
  if (![...t].some(ch => drawnWidth(ch) > 1)) return fitText(t, n) // T-13891: all one cell wide, the usual cut
  // T-13891: a wide glyph (CJK, emoji) takes two cells, so the cut is by the cells drawn, not by characters
  if (n <= 0) return ''
  const chars = [...t]
  if (chars.reduce((a, ch) => a + drawnWidth(ch), 0) <= n) return t
  let out = '', w = 0
  for (const ch of chars) {
    if (w + drawnWidth(ch) > n - 1) break
    out += ch
    w += drawnWidth(ch)
  }
  return `${out}…`
}

/** T-13891: the cells a character takes on the pane: 2 for the East Asian wide and fullwidth blocks and the emoji planes, else 1. */
function drawnWidth(ch: string): number {
  const cp = ch.codePointAt(0) ?? 0
  return (cp >= 0x1100 && cp <= 0x115f) || (cp >= 0x2e80 && cp <= 0xa4cf) || (cp >= 0xac00 && cp <= 0xd7a3)
    || (cp >= 0xf900 && cp <= 0xfaff) || (cp >= 0xfe30 && cp <= 0xfe4f) || (cp >= 0xff00 && cp <= 0xff60)
    || (cp >= 0xffe0 && cp <= 0xffe6) || (cp >= 0x1f300 && cp <= 0x1faff) ? 2 : 1
}

const B64 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
/** The base64 characters of 3-byte group g (chars 4g..4g+3 of out): '=' pads a short last group. */
function b64Group(bytes: Uint8Array, g: number, out: Uint8Array) {
  const i = g * 3, left = bytes.length - i
  const n = (bytes[i]! << 16) | ((bytes[i + 1] ?? 0) << 8) | (bytes[i + 2] ?? 0)
  const o = g * 4
  out[o] = B64.charCodeAt(n >> 18)
  out[o + 1] = B64.charCodeAt((n >> 12) & 63)
  out[o + 2] = left > 1 ? B64.charCodeAt((n >> 6) & 63) : 61
  out[o + 3] = left > 2 ? B64.charCodeAt(n & 63) : 61
}
/** The base64 characters (one byte each) of the bytes. */
function b64Chars(bytes: Uint8Array): Uint8Array {
  const out = new Uint8Array(Math.ceil(bytes.length / 3) * 4)
  for (let g = 0; g * 3 < bytes.length; g++) b64Group(bytes, g, out)
  return out
}
/** The string pass runs 8 KB of characters at a time. apply takes the typed array as its arguments directly: the spread
 * form builds an 8192-entry array per chunk, about 7x the cost on a 118x32 map (T-13243). */
const CHUNK = 8192
function charPiece(chars: Uint8Array, c: number): string {
  return String.fromCharCode.apply(null, chars.subarray(c * CHUNK, (c + 1) * CHUNK) as unknown as number[])
}
/** The characters as a string, one chunk after another. */
function charString(chars: Uint8Array): string {
  let s = ''
  for (let c = 0; c * CHUNK < chars.length; c++) s += charPiece(chars, c)
  return s
}
/** Base64 of the bytes, by hand: the plugin has no Node Buffer and no certain btoa. */
export function base64(bytes: Uint8Array): string {
  return charString(b64Chars(bytes))
}

/** A still, kept whole: its float Pic (the source a frame draws on), its RGBA bytes, their base64 characters and the
 * string of each CHUNK of those characters, so a frame rebuilds only what the moving layer touched (frameNew). */
export type Still = { pic: Pic; still: string; rgba: Uint8Array; chars: Uint8Array; pieces: string[] }
const stills = new Map<string, Still>()
const frames = new Map<string, { k: number; still: string }>()
/** The most the picture caches hold, in bytes (a float RGB source plus the base64 strings): one big map is ~2.8 MB, so
 * this keeps a resize's old and new map and nothing more, however many sizes a session passes through. */
export const PICTURE_CACHE_BYTES = 8 * 1024 * 1024
/** The bytes the stills and frames caches hold now. */
export function pictureCacheBytes(): number {
  let n = 0
  for (const s of stills.values()) n += s.pic.px.byteLength + 2 * s.still.length + s.rgba.byteLength + s.chars.byteLength // the pieces hold the still's string again
  for (const f of frames.values()) n += f.still.length
  return n
}
/** Drop the oldest maps (never `keep`, the one in use) until the caches fit PICTURE_CACHE_BYTES. */
function trimPictures(keep: string) {
  for (const k of stills.keys()) {
    if (pictureCacheBytes() <= PICTURE_CACHE_BYTES) return
    if (k !== keep) stills.delete(k), frames.delete(k)
  }
}
// T-13024 review: one entry, the last picture handed out: a render of the same map returns the same MapImage (and so
// the same source strings by reference), not a new object and closures every redraw
let lastImg: { key: string; img: MapImage } | null = null

/** The map as an RGBA picture (base64, as the host's Image takes it): its still, and while anything is busy its frame at
 * time t in seconds, 5 a second. The same inputs give the same strings, so a frame is drawn once. */
/** The cache key of a map render: its size, its data and the palette. */
export function mapKey(cols: number, rows: number, d: MapIn): string {
  return `${cols}x${rows} ${JSON.stringify(d)} ${C.bg} ${paneGround()} ${C.accent} ${C.ink} ${C.dim} ${C.muted} ${C.ok} ${C.track} ${C.accent2}`
}
/** The still of a map render, built once per key and kept (its bytes too, for frameNew). */
export function mapStill(key: string, cols: number, rows: number, d: MapIn): Still {
  let got = stills.get(key)
  if (!got) {
    const pic = new Pic(cols * PX, rows * PX * 2)
    pic.clear(paneGround()) // T-12916: the map sits on the pane's ground, the host's in every palette
    drawStill(pic, cols, rows, d)
    const rgba = pic.rgba(), chars = b64Chars(rgba)
    const pieces: string[] = []
    for (let c = 0; c * CHUNK < chars.length; c++) pieces.push(charPiece(chars, c))
    stills.set(key, (got = { pic, still: pieces.join(''), rgba, chars, pieces }))
    trimPictures(key) // by bytes, oldest first: the cache never holds more than PICTURE_CACHE_BYTES of maps
  }
  return got
}

/** A frame at t the old way, kept as the reference frameNew is tested against: a float copy of the still's Pic, the
 * moving layer drawn on it, the whole RGBA rounded, the whole base64 built. */
export function frameOld(st: Still, cols: number, rows: number, d: MapIn, t: number): string {
  const pic = st.pic.copy()
  drawMoving(pic, cols, rows, d, t)
  return base64(pic.rgba())
}

/** A frame at t from the still's bytes: the moving layer is drawn on a float copy of the still's Pic with the pixels it
 * writes marked (Pic.dirty); only those pixels get new RGBA bytes, only the base64 groups holding them are re-encoded,
 * and the rest is the still's own bytes. The same string as frameOld, at a fraction of its work. */
export function frameNew(st: Still, cols: number, rows: number, d: MapIn, t: number): string {
  const pic = st.pic.copy()
  const dirty = { mask: new Uint8Array(pic.w * pic.h), list: [] as number[] }
  pic.dirty = dirty
  drawMoving(pic, cols, rows, d, t)
  const touched = dirty.list
  const rgba = st.rgba.slice(), chars = st.chars.slice(), px = pic.px
  for (const p of touched) { // the touched pixels' bytes, rounded as Pic.rgba() rounds them
    const i = p * 3, j = p * 4
    rgba[j] = Math.round(px[i]!), rgba[j + 1] = Math.round(px[i + 1]!), rgba[j + 2] = Math.round(px[i + 2]!), rgba[j + 3] = 255
  }
  const dirtyChunk = new Uint8Array(st.pieces.length) // the string pieces holding a re-encoded group
  const doneGroup = new Uint8Array(Math.ceil(rgba.length / 3)) // a 3-byte group re-encoded once, though pixels share it
  for (const p of touched) { // bytes 4p..4p+3 sit in groups floor(4p/3) .. floor((4p+3)/3)
    for (let g = Math.floor(p * 4 / 3), g1 = Math.floor((p * 4 + 3) / 3); g <= g1; g++) {
      if (doneGroup[g]) continue
      doneGroup[g] = 1
      b64Group(rgba, g, chars)
      dirtyChunk[Math.floor(g * 4 / CHUNK)] = 1
    }
  }
  const pieces = st.pieces.slice()
  for (let c = 0; c < pieces.length; c++) if (dirtyChunk[c]) pieces[c] = charPiece(chars, c)
  return pieces.join('')
}

/** The map as an RGBA picture (base64, as the host's Image takes it): its still, and while anything is busy its frame at
 * time t in seconds, 5 a second. The same inputs give the same strings, so a frame is drawn once. */
export function mapImage(cols: number, rows: number, d: MapIn): MapImage {
  const width = cols * PX, height = rows * PX * 2
  const busy = d.stations.filter(s => s.hot).length
  const alt = plain(`Lot Map: ${d.core ? `${d.core.id} ${d.core.stage}, ${d.core.done} of ${d.core.total} steps, ` : ''}${d.stations.length} stations, ${busy} busy`).slice(0, 240)
  const key = mapKey(cols, rows, d)
  if (lastImg && lastImg.key === key) return lastImg.img // the same map render: the same object, no new closures
  const got = mapStill(key, cols, rows, d)
  const still = got.still
  const res: MapImage = !(d.working || d.stations.some(s => s.hot))
    ? { width, height, alt, still, live: null }
    : {
      width, height, alt, still,
      live: (t: number) => {
        const k = Math.floor(t * FPS), was = frames.get(key)
        if (was && was.k === k) return was.still
        // ponytail: each new frame is a full RGBA source (118x32 map: 354x192 px, ~363 KB base64) the host re-reads
        // when it changes; the pane redraws at the picture's own 5 fps only while the layer moves (picClock in
        // register.tsx), and a frame of the same 200 ms bucket (and an idle map) hands the host the same string, so a
        // busy map costs that per new frame. Ceiling: the bytes, not the frame count. Upgrade path: send only the
        // moving layer as a host Image with a stable id, once the host's cost is measured.
        const out = frameNew(got, cols, rows, d, k / FPS)
        frames.set(key, { k, still: out })
        trimPictures(key)
        return out
      },
    }
  lastImg = { key, img: res }
  return res
}

function drawStill(pic: Pic, cols: number, rows: number, d: MapIn) {
  const { cx, cy, R: r, L, nodes } = mapLayout(cols, rows, d.stations.length)
  const X = cx * PX, Y = cy * PX, R = r * PX
  const core = d.core
  const frac = core && core.total ? core.done / core.total : 0
  const lit = core && core.total && core.done >= core.total ? C.ok : C.accent
  const n = Math.ceil(TAU * R)
  for (let k = 0; k < n; k++) { // the ring: a track, its done steps lit from the top, clockwise
    const u = k / n, a = -Math.PI / 2 + u * TAU
    for (const r of [R, R + 1]) pic.disc(X + r * Math.cos(a), Y + r * Math.sin(a), 0.75, u < frac ? lit : mix(C.bg, C.muted, 0.8), u < frac ? 1 : 0.8)
  }
  const cw = Math.max(4, Math.floor(r * 1.4)) * PX // the words in the core fit the ring's width
  const centre = (lines: [string, number][]) => {
    lines.forEach(([s, color], k) => {
      const t = fitLabel(plain(s), Math.max(0, Math.floor((cw + 1) / 4)))
      const x = Math.round(X - (t.length * 4 - 1) / 2), top = Math.round(Y + (k - (lines.length - 1) / 2) * 6 - 2.5)
      pic.word(x, top, t, color)
    })
  }
  if (core) centre([[core.id, C.accent], [core.stage, C.ink], ...(core.total ? [[`${core.done}/${core.total} steps`, C.dim] as [string, number]] : [])])
  else centre([['SAMPO', C.muted], [d.working ? 'working' : 'idle', C.dim]])
  // each station's words sit on a panel, as the cell map's do: a tile a shade off the ground with a lit top edge
  nodes.forEach(p => {
    const rows = p.pitch >= 4 ? 4 : 3, w = (p.textW + 3) * PX, x0 = p.side < 0 ? 0 : pic.w - w - PX // the edge column stays ground
    for (let yy = (p.row - 1) * 6; yy < (p.row - 1 + rows) * 6; yy++) pic.seg(x0, yy, x0 + w, yy, 1, mix(C.bg, C.ink, yy === (p.row - 1) * 6 ? 0.12 : 0.045), 1)
  })
  // each station: its rail (the full scale a thin line, the figure a thicker one over it, the goal a tick), its hub node,
  // and its words over (the name), under (the figure, then the line) the rail, as the cell map sets them
  d.stations.forEach((s, i) => {
    const p = nodes[i]!
    const ny = p.y * PX, xh = p.xh * PX, xo = p.xo * PX
    const track = mix(C.bg, C.muted, 0.35) // colour means live work: an idle rail is neutral, a busy one its station's colour
    pic.seg(xo, ny, xh, ny, 1, track, 1)
    for (const q of [0.25, 0.5, 0.75]) pic.disc(xh + p.side * q * L * PX, ny - 3, 0.9, track, 1) // quarter marks, a scale
    const f = railFill(s.level, L) * PX
    if (f > 0) pic.seg(xh, ny, xh + p.side * f, ny, 3, s.hot ? mix(C.bg, s.color, 0.8) : mix(C.bg, C.muted, 0.7), 1)
    if (typeof s.goal === 'number' && Number.isFinite(s.goal)) {
      const gx = (p.xh + p.side * Math.round(clamp(s.goal, 0, 1) * L)) * PX
      pic.seg(gx, ny - 4, gx, ny + 4, 1.2, C.ink, 1)
    }
    if (s.hot) pic.disc(xh, ny, 4.5, s.color, 0.18)
    pic.disc(xh, ny, 2.2, s.hot ? s.color : mix(C.bg, s.color, 0.55), 1)
    const lines: [string, number, number][] = [[s.name, s.hot ? s.color : C.muted, -1], [s.head, C.ink, 1]]
    if (p.pitch >= 4) lines.push([s.line, C.dim, 2])
    lines.forEach(([text, color, off]) => {
      // as many letters as the label's width allows: cut with an ellipsis, never run off the edge or into the hub
      const t = fitLabel(plain(text), Math.max(0, Math.floor((p.textW * PX + 1) / 4)))
      if (!t) return
      const x = p.side < 0 ? 2 * PX : Math.round((cols - 2) * PX - (t.length * 4 - 1))
      pic.word(x, (p.row + off) * 6 + 1, t, color)
    })
  })
}

function drawMoving(pic: Pic, cols: number, rows: number, d: MapIn, t: number) {
  const { cx, cy, R: r, L, nodes } = mapLayout(cols, rows, d.stations.length)
  const X = cx * PX, Y = cy * PX, R = r * PX
  if (d.working) { // the comet: a bright head and a fading tail, a turn every 6 s
    const head = -Math.PI / 2 + (t / 6) * TAU
    for (let k = 0; k < 14; k++) {
      const a = head - k * 0.045
      for (const r of [R, R + 1]) pic.disc(X + r * Math.cos(a), Y + r * Math.sin(a), 1.1, mix(C.accent, C.white, 0.35), clamp(1.02 - k * 0.06, 0, 1))
    }
  }
  d.stations.forEach((s, i) => {
    if (!s.hot) return
    const p = nodes[i]!, ph = (i * 0.37) % 1
    const ny = p.y * PX, xh = p.xh * PX
    pic.disc(xh, ny, 4.5, s.color, 0.12 + 0.12 * (0.5 + 0.5 * Math.sin((t / 2.4 + ph) * TAU))) // the node breathes
    // a packet runs out along the lit part of the rail, eased, with a short tail; none on a rail with no figure to run on
    const f = railFill(s.level, L) * PX
    if (f < PX) return
    const u = ((t / 2.2 + ph) % 1 + 1) % 1
    for (let k = 3; k >= 1; k--) {
      const v = smooth(Math.max(0, u - k * 0.035))
      pic.disc(xh + p.side * v * f, ny, 1.6, s.color, 0.9 - k * 0.2)
    }
    const hx = xh + p.side * smooth(u) * f
    pic.disc(hx, ny, 3.5, s.color, 0.35)
    pic.disc(hx, ny, 2, s.color, 1)
    pic.disc(hx, ny, 0.9, C.white, 0.8)
  })
}
