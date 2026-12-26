// T-5272: low-level terminal cells used by the station map. The Board itself comes from the shared feed.
import { C, cells, mix } from './kit'

type Pt = readonly [number, number]
type Bez = readonly [Pt, Pt, Pt, Pt]
type Cell = readonly [string, number, number | undefined]

/** A narrow-only copy of s: no marks, controls or format characters, and a wide glyph (2 columns) as one ·, so each
 * character is one cell of the picture. */
export function narrow(s: string): string {
  let out = ''
  for (const ch of s) {
    if (/\p{M}|\p{Cf}|\p{Cc}|\p{Cs}/u.test(ch)) continue // a lone surrogate (Cs) too
    const c = ch.codePointAt(0)!
    const wide = (c >= 0x1100 && c <= 0x115f) || (c >= 0x2e80 && c <= 0xa4cf) || (c >= 0xac00 && c <= 0xd7a3) ||
      (c >= 0xf900 && c <= 0xfaff) || (c >= 0xfe30 && c <= 0xfe4f) || (c >= 0xff00 && c <= 0xff60) ||
      (c >= 0xffe0 && c <= 0xffe6) || c >= 0x1f000
    out += wide ? '·' : ch
  }
  return out
}

const bez = (a: number, b: number, c: number, d: number, t: number) => {
  const u = 1 - t
  return u * u * u * a + 3 * u * u * t * b + 3 * u * t * t * c + t * t * t * d
}
export const along = (P: Bez, u: number): Pt => [bez(P[0][0], P[1][0], P[2][0], P[3][0], u), bez(P[0][1], P[1][1], P[2][1], P[3][1], u)]

export type Canvas = ReturnType<typeof canvas>

type Still = { px: number[]; text: Map<number, Cell>; fc: Int32Array; fa: Float32Array }
// a braille cell's dot bits: [column][row] of its 2×4 dots
const BRAILLE = [[0x01, 0x02, 0x04, 0x40], [0x08, 0x10, 0x20, 0x80]] as const

/** A canvas of `cols`×`rows` cells: `cols` pixels across, 2×`rows` down, on the Board's ground; over the pixels a
 * braille layer twice as fine each way (2×4 dots a cell) for dots and hairlines, so clouds and curves never look
 * blocky; text over both. Coordinates are pixels throughout (fractions reach the finer dots). */
export function canvas(cols: number, rows: number, from?: Still) {
  const W = Math.max(1, cols), H = Math.max(1, rows) * 2, FW = W * 2, FH = H * 2
  const px = from ? from.px.slice() : new Array<number>(W * H).fill(C.bg)
  const text = from ? new Map(from.text) : new Map<number, Cell>()
  const fc = from ? from.fc.slice() : new Int32Array(FW * FH).fill(-1) // a fine dot's colour (-1: none) …
  const fa = from ? from.fa.slice() : new Float32Array(FW * FH) // … and its strength: the brightest dot of a cell colours it
  const fdot = (x: number, y: number, color: number, a = 1) => {
    const X = Math.floor(x * 2), Y = Math.floor(y * 2)
    if (X < 0 || Y < 0 || X >= FW || Y >= FH) return
    const i = Y * FW + X
    if (a >= fa[i]!) fc[i] = color, fa[i] = a
  }
  const at = (x: number, y: number) => {
    const X = Math.round(x), Y = Math.round(y)
    return X < 0 || Y < 0 || X >= W || Y >= H ? -1 : Y * W + X
  }
  const put = (i: number, color: number, a: number) => {
    if (i >= 0) px[i] = a >= 1 ? color : mix(px[i]!, color, a)
  }
  /** pixels along a path, each once (so a translucent stroke never darkens where its steps overlap); a wide one
   * centred on the path */
  const stroke = (pts: Pt[], color: number, a: number, width: number) => {
    const seen = new Set<number>(), off = Math.floor((width - 1) / 2)
    for (let k = 0; k < pts.length; k++) {
      const [x0, y0] = pts[k]!, [x1, y1] = pts[Math.min(pts.length - 1, k + 1)]!
      const n = Math.max(1, Math.ceil(Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0))))
      for (let s = 0; s <= n; s++)
        for (let w = 0; w < width; w++) {
          const i = at(x0 + ((x1 - x0) * s) / n, y0 + ((y1 - y0) * s) / n + w - off)
          if (i >= 0 && !seen.has(i)) seen.add(i), put(i, color, a)
        }
    }
  }
  const api = {
    cols: W, rows: H / 2,
    dot: (x: number, y: number, color: number, a = 1) => put(at(x, y), color, a),
    rect: (x: number, y: number, w: number, h: number, color: number, a = 1) => {
      for (let j = Math.round(y); j < Math.round(y + h); j++) for (let i = Math.round(x); i < Math.round(x + w); i++) put(at(i, j), color, a)
    },
    line: (x0: number, y0: number, x1: number, y1: number, color: number, a = 1, width = 1) => stroke([[x0, y0], [x1, y1]], color, a, width),
    /** a dashed line: `on` pixels drawn, then as many skipped */
    dashed: (x0: number, y0: number, x1: number, y1: number, color: number, a = 1, on = 1) => {
      const n = Math.max(1, Math.ceil(Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0))))
      for (let s = 0; s <= n; s++) if (s % (2 * on) < on) put(at(x0 + ((x1 - x0) * s) / n, y0 + ((y1 - y0) * s) / n), color, a)
    },
    curve: (P: Bez, color: number, a = 1, width = 1) => {
      const n = Math.max(8, Math.ceil(Math.hypot(P[3][0] - P[0][0], P[3][1] - P[0][1]) * 1.5))
      stroke(Array.from({ length: n + 1 }, (_, k) => along(P, k / n)), color, a, width)
    },
    /** a trapezoid from x0 (top t0, bottom b0) to x1 (t1, b1): a column of pixels per x, `fill` inside, its outline
     * (each column's ends, the two sides whole) in `edge`; crisp half blocks, no braille over the fill */
    trap: (x0: number, x1: number, t0: number, b0: number, t1: number, b1: number, fill: number, a: number, edge: number) => {
      const X0 = Math.round(x0), X1 = Math.round(x1)
      for (let x = X0; x <= X1; x++) {
        const u = X1 > X0 ? (x - X0) / (X1 - X0) : 0
        const t = Math.round(t0 + (t1 - t0) * u), b = Math.round(b0 + (b1 - b0) * u)
        for (let y = t; y <= b; y++) put(at(x, y), x === X0 || x === X1 || y === t || y === b ? edge : fill, x === X0 || x === X1 || y === t || y === b ? 1 : a)
      }
    },
    /** a soft light: alpha falling off with the square of the distance */
    glow: (x: number, y: number, r: number, color: number, a: number) => {
      for (let j = Math.floor(y - r); j <= Math.ceil(y + r); j++)
        for (let i = Math.floor(x - r); i <= Math.ceil(x + r); i++) {
          const d = Math.hypot(i - x, j - y) / r
          if (d < 1) put(at(i, j), color, a * (1 - d) * (1 - d))
        }
    },
    /** words as cells over the picture (cell column, cell row); `bg` left out: the pixels under them */
    write: (col: number, row: number, s: string, fg: number, bg?: number) => {
      let c = Math.round(col)
      const r = Math.round(row)
      if (r < 0 || r >= H / 2) return
      for (const ch of narrow(s)) {
        if (c >= 0 && c < W) text.set(r * W + c, [ch, fg, bg])
        c++
      }
    },
    /** a rounded box of cells (╭─╮ │ ╰─╯), its inside filled with `fill` when given */
    box: (col: number, row: number, w: number, h: number, color: number, fill?: number) => {
      if (w < 2 || h < 2) return
      if (fill !== undefined) api.rect(col + 1, (row + 1) * 2, w - 2, (h - 2) * 2, fill) // the inside in pixels: drawable over
      for (let j = 0; j < h; j++)
        for (let i = 0; i < w; i++) {
          if (!(j === 0 || j === h - 1 || i === 0 || i === w - 1)) continue
          const ch = j === 0 ? (i === 0 ? '╭' : i === w - 1 ? '╮' : '─') : j === h - 1 ? (i === 0 ? '╰' : i === w - 1 ? '╯' : '─') : '│'
          api.write(col + i, row + j, ch, color, fill)
        }
    },
    // the fine layer: a braille dot, a hairline, a curve (pixel coordinates, fractions welcome)
    fdot,
    fline: (x0: number, y0: number, x1: number, y1: number, color: number, a = 1) => {
      const n = Math.max(1, Math.ceil(Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0)) * 2))
      for (let s = 0; s <= n; s++) fdot(x0 + ((x1 - x0) * s) / n, y0 + ((y1 - y0) * s) / n, color, a)
    },
    fcurve: (P: Bez, color: number, a = 1) => {
      const n = Math.max(8, Math.ceil(Math.hypot(P[3][0] - P[0][0], P[3][1] - P[0][1]) * 3))
      for (let k = 0; k <= n; k++) fdot(...along(P, k / n), color, a)
    },
    /** a dashed hairline: `on` fine dots drawn, then as many skipped */
    fdashed: (x0: number, y0: number, x1: number, y1: number, color: number, a = 1, on = 2) => {
      const n = Math.max(1, Math.ceil(Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0)) * 2))
      for (let s = 0; s <= n; s++) if (s % (2 * on) < on) fdot(x0 + ((x1 - x0) * s) / n, y0 + ((y1 - y0) * s) / n, color, a)
    },
    /** a packet riding a hairline: a bright 2×2 of fine dots */
    packet: (x: number, y: number, color: number) => {
      for (const dx of [-0.25, 0.25]) for (const dy of [-0.25, 0.25]) fdot(x + dx, y + dy, mix(color, C.white, 0.45), 1.01) // lit: brighter than its line, so a cell it shares is its colour
    },
    /** the still layer, so a live one can start from it */
    copy: (): Still => ({ px, text, fc, fa }),
    /** Raster cells: the word written there; else its braille dots, coloured by the brightest, over its pixels'
     * average; else its two pixels as ▀ */
    cells: () => {
      const out: (readonly [string, number, number])[] = []
      for (let r = 0; r < H / 2; r++)
        for (let c = 0; c < W; c++) {
          const top = px[2 * r * W + c]!, bot = px[(2 * r + 1) * W + c]!
          const t = text.get(r * W + c)
          if (t) {
            out.push([t[0], t[1], t[2] ?? C.bg])
            continue
          }
          let bits = 0, best = -1, color = 0
          for (let dx = 0; dx < 2; dx++)
            for (let dy = 0; dy < 4; dy++) {
              const i = (4 * r + dy) * FW + 2 * c + dx
              if (fc[i]! < 0) continue
              bits |= BRAILLE[dx]![dy]!
              if (fa[i]! > best) best = fa[i]!, color = fc[i]!
            }
          if (bits) {
            const bg = top === bot ? top : mix(top, bot, 0.5)
            out.push([String.fromCharCode(0x2800 + bits), mix(bg, color, Math.max(0.3, Math.min(1, best))), bg])
          } else out.push(top === bot ? [' ', top, top] : ['▀', top, bot])
        }
      return cells(out)
    },
  }
  return api
}

/** A hero's picture: its still cells, and (while something in it moves) the cells at time t in seconds. */
export type Picture = { cells: string; live: ((t: number) => string) | null }
