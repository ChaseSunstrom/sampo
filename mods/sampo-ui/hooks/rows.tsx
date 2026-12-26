import { ROW } from './row-faces'
import type { jobLines } from './jobs'
import type { EngineInterface, RenderElement, ResolveInput } from 'claude-code'
import type { FmKit, LiveAgent } from '../types'
import { cellsFor, svgFor } from './board-kit'
import { C, MASCOT_COLORS, cells, crest, isBoard, crestText, TONE_COLOR, activityCells, agentColor, barCells, changedLines, clawd, clean, diffRows, elapsed, fixedInk, ganttCells, glyphCells, hex, spin, textBlocks, miniClawd, mix, outputSummary, progressCells, ruleCells, shortPath, sparkCells, sparkText, stageCells, stageLabels, textBar, textComet, toolFace } from './kit'
import type { DiffRow, LabelRun } from './kit'
import { FRAME_MS, OUT_LINES, TINY_OUT, TREE_MS, cfg, diffCap, took } from './state'
import type { FeedItem, Said, ToolUseRender } from './state'

// T-0130: the transcript's Sampo rows and the small drawings the band and pane share; pure but for the
// atoms they read and the shared timing maps. They take the resolved element table, not $: the engine follows
// $ only into functions declared in the file that uses it.
export type UI = ReturnType<EngineInterface['ui']['resolve']>

// Older desktop hosts have no Svg element. In that case keep the kit's accessible words.
type HostSvg = (p: { key: string; source: string; columns: number; rows: number; alt: string; interactive: boolean }) => RenderElement
export function kitPicture(ui: UI, e: ResolveInput, kit: FmKit | undefined, name: string, key: string,
  width: number, frame: number | null, motion?: Motion, limit?: number) {
  const { Raster, Text } = ui
  const panel = kit?.panels.find(p => p.key === name)
  const label = panel ? [panel.title, panel.what, panel.stat].filter(Boolean).join(' · ') : 'Waiting for Board snapshot'
  const picture = cellsFor(kit, name, width, frame !== null)
  if (e.surface === 'terminal' && picture && (!limit || picture.rows <= limit)) {
    const draw = (t: number) => picture.draw(t * FRAME_MS)
    const { columns, rows } = picture
    if (motion && frame !== null) motion.set(key, {columns, rows, draw})
    return <Raster key={key} columns={columns} rows={rows} cells={draw(frame ?? 0)} />
  }
  const Svg = (ui as UI & { Svg?: HostSvg }).Svg
  const image = e.surface !== 'terminal' && Svg && svgFor(kit, name, frame !== null)
  if (Svg && image) return <Svg key={key} source={image} columns={width} rows={limit ?? picture?.rows ?? 12}
    alt={label} interactive={frame !== null} />
  return <Text key={key} wrap="truncate-end" color={hex(C.muted)}>{label}</Text>
}

/** The same five-row budget in the terminal and on desktop. Preserve the count even when the line clips. */
export function jobBand(ui: UI, e: ResolveInput, jobs: ReturnType<typeof jobLines>, shells: number,
  f: number | null, motion?: Motion) {
  const { Box, Text } = ui
  return jobs.rows.map((row, i) => {
    const key = `fm-band-job-${i}`
    return (
      <Box key={key} flexDirection="row" height={1} gap={1} overflow="hidden">
        {jobs.more > 0 && i === jobs.rows.length - 1 ? <Text color={hex(C.dim)}>+{jobs.more}</Text> : null}
        <Box flexShrink={0}>{meter(ui, e, key + '-bar', 7, row.fraction, row.color, f, motion)}</Box>
        <Text wrap="truncate-end" color={hex(row.color)}>{row.status}</Text>
        <Text wrap="truncate-end">{row.name}</Text>
        <Text wrap="truncate-end" color={hex(C.muted)}>{row.detail}</Text>
        {i === 0 && shells > 0 ? <Text wrap="truncate-end" color={hex(C.dim)}>
          {`waiting on ${shells} background shell${shells === 1 ? '' : 's'}`}</Text> : null}
      </Box>
    )
  })
}

/** A bar: a true-color Raster on the terminal, its text twin elsewhere. `fraction` null draws an activity comet. */
export function meter(
  ui: UI,
  e: ResolveInput,
  key: string,
  width: number,
  fraction: number | null,
  color: number,
  f: number | null,
  motion?: Motion, // T-5546: given, the blit repaints the bar's shimmer, not a redraw
) {
  if (e.surface === 'terminal') {
    const { Raster } = ui
    const draw = (t: number | null) =>
      fraction === null ? activityCells(width, color, t ?? 0) : progressCells(width, fraction, mix(color, C.accent2, 0.6), color, t)
    if (motion && f !== null) motion.set(key, { columns: width, rows: 1, draw })
    return <Raster key={key} columns={width} rows={1} cells={draw(f)} />
  }
  const { Box, Text } = ui
  if (fraction === null) {
    const [a, b, c] = textComet(width, f ?? 0)
    return (
      <Box key={key} flexDirection="row">
        <Text color={hex(C.track)}>{a}</Text>
        <Text color={hex(color)}>{b}</Text>
        <Text color={hex(C.track)}>{c}</Text>
      </Box>
    )
  }
  const [done, rest] = textBar(width, fraction)
  return (
    <Box key={key} flexDirection="row">
      <Text color={hex(color)}>{done}</Text>
      <Text color={hex(C.track)}>{rest}</Text>
    </Box>
  )
}

export type Part = { text: string; color?: number; bold?: boolean }
export const bodyInk = () => fixedInk(0xd0d5dd) // body text that reads, as in the pane

/** T-12891 (the user: "entirely cleanup the entire claude code UI … it looks weird"): a chat row's head is one quiet
 * line: a mark, the label in the row's colour, its subject, then the facts, dim, after a ' · '. No kind chip and no
 * full-width rule (T-1031's section look read as noise), and the head stands still: a running row's spinning one-cell
 * mark and its ticking facts are what say it runs (T-12891 review: the old comet branch was unreachable, every caller
 * stills the heads). A subject too long for the line comes back as `rest`, the body's first line, so nothing is cut. */
export function sectionHead(ui: UI, e: ResolveInput, o: { key: string; color: number; label: string; mark?: string;
  markColor?: number; markKey?: string; subject?: string; meta?: Part[]; width?: number }): { head: RenderElement; rest: string } {
  const { Box, Text } = ui
  const width = Math.max(30, (o.width ?? (e.viewport?.columns ?? 100) - (treeOn(e) ? TREE_INDENT : 0)) - 2) // T-1040: beside the gutter
  const metaLen = (o.meta ?? []).reduce((n, p) => n + p.text.length, 0)
  const room = width - (o.mark ? 2 : 0) - o.label.length - 1 - (metaLen ? metaLen + 3 : 0)
  const fits = !!o.subject && o.subject.length <= room
  const head = (
    <Box key={`${o.key}-head`} flexDirection="row" gap={1} height={1} overflow="hidden">
      {o.mark ? <Box key={o.markKey ?? `${o.key}-mark`} flexShrink={0}><Text weight="bold" color={hex(o.markColor ?? o.color)}>{o.mark}</Text></Box> : null}
      <Box flexShrink={0}><Text weight="bold" color={hex(o.color)}>{o.label}</Text></Box>
      {fits ? <Box flexShrink={0}><Text color={hex(bodyInk())}>{o.subject}</Text></Box> : null}
      {metaLen ? (
        <Box flexShrink={0}>
          <Text><Text color={hex(C.dim)}>· </Text>{(o.meta ?? []).map((p, i) => <Text key={i} weight={p.bold ? 'bold' : 'regular'} color={hex(p.color ?? C.dim)}>{p.text}</Text>)}</Text>
        </Box>
      ) : null}
    </Box>
  )
  return { head, rest: !o.subject || fits ? '' : o.subject }
}

/** `s` cut to `n` columns with an ellipsis when it doesn't fit (BMP text: a column a character). */
export const fit = (s: string, n: number) => (n <= 0 ? '' : s.length <= n ? s : n === 1 ? '…' : `${s.slice(0, n - 1)}…`)

/** T-3701: a Board pill: the word on a dark tint of its colour, a space either side. The other palettes keep coloured
 * words, no block behind them (T-0122). */
export function pill(ui: UI, key: string, word: string, color: number, width = 0) {
  const { Text } = ui
  return <Text key={key} color={hex(color)}>{` ${word.padEnd(width)} `}</Text> // T-12916: a coloured word, no fill
}

/** T-3701: a chip: a bold coloured word. T-12916: the Board's fill is gone, so every palette draws it the same. */
export function chip(ui: UI, key: string, word: string, color: number) {
  const { Text } = ui
  return <Text key={key} weight="bold" color={hex(color)}>{` ${word} `}</Text>
}

/** T-3701: a Board panel's head, exactly `width` columns: the UPPERCASE
 * name, a dim "· what it does", a rule fading out, the accent label. On a narrow pane the what goes first, then the
 * label shortens, then the name. */
export function panelHead(ui: UI, e: ResolveInput, o: { key: string; n: number; name: string; what: string; label: string; color: number; width: number }) {
  const { Box, Raster, Text } = ui
  // T-12916: no brackets and no numbered chip: the head is one row of name, what, a rule and the label
  const fixed = 2 // the space before the rule and the space before the label
  const name = fit(o.name, Math.max(1, o.width - fixed - 1))
  const label = fit(o.label, Math.max(0, o.width - fixed - name.length - 2))
  const room = o.width - fixed - name.length - label.length
  const what = room - 3 - 4 >= o.what.length ? o.what : '' // ' · ' and a rule of 4 at least; whole or none (T-3701)
  const rw = Math.max(1, room - (what ? what.length + 3 : 0))
  return (
    <Box key={`${o.key}-head`} flexDirection="row" height={1} overflow="hidden" flexShrink={0}>
      <Box key={`${o.key}-name`} flexShrink={0}><Text weight="bold" color={hex(C.ink)}>{name}</Text></Box>
      {what ? <Text key={`${o.key}-what`} color={hex(C.dim)}>{` · ${what}`}</Text> : null}
      <Text> </Text>
      {e.surface === 'terminal'
        ? <Raster key={`${o.key}-rule`} columns={rw} rows={1} cells={ruleCells(rw, mix(C.line, o.color, 0.35))} />
        : <Text key={`${o.key}-rule`} color={hex(C.line)}>{'─'.repeat(rw)}</Text>}
      <Text> </Text>
      <Box key={`${o.key}-label`} flexShrink={0}><Text weight="bold" color={hex(o.color)}>{label}</Text></Box>
    </Box>
  )
}

/** T-3701: a Board panel's footer, exactly `width` columns: a dim caption, a small meter when given, the stat in the
 * panel's accent, a space. The caption gives way first. */
export function panelFoot(ui: UI, e: ResolveInput, o: { key: string; caption: string; stat: string; color: number; width: number; frac?: number }) {
  const { Box, Text } = ui
  const stat = fit(o.stat, Math.max(0, o.width - 2)) // T-12916: no brackets, so the stat keeps a space either side
  const mw = o.frac !== undefined && o.width >= 40 ? 6 : 0
  const room = Math.max(0, o.width - stat.length - (mw ? mw + 1 : 0) - 2) // a space before the stat and one after
  return (
    <Box key={`${o.key}-foot`} flexDirection="row" height={1} overflow="hidden" flexShrink={0}>
      <Text key={`${o.key}-caption`} color={hex(C.dim)}>{fit(o.caption, room)}</Text>
      <Box flexShrink={0} width={Math.max(0, room - fit(o.caption, room).length) + 1} />
      {mw ? meter(ui, e, `${o.key}-meter`, mw, o.frac!, o.color, null) : null}
      {mw ? <Text> </Text> : null}
      <Text key={`${o.key}-stat`} weight="bold" color={hex(o.color)}>{stat}</Text>
      <Text> </Text>
    </Box>
  )
}

// T-1040: the chat as a tree. The engine draws each row on its own and owns their order, so every row of a turn draws its
// own piece: the prompt is the root with the rail starting under it; a row hangs on ├─ with the rail beside the rest of
// it; a later block of the same row (a reply's next part, the engine's result block) is rail only; the turn's closing
// line is └─. The rail is a column of │ placed over the gutter (position absolute, top to bottom), so it is exactly as
// tall as the row however its text wraps. No width on a Box around the row: the engine refuses its own rows under one.
export const TREE_INDENT = 3
export const TREE_LINE = mix(C.track, C.muted, 0.35) // the band tree's line colour
const RAIL = Array.from({ length: 400 }, () => '│').join('\n') // ponytail: a row taller than 400 lines loses its rail below that

export const treeOn = (e: { surface?: string }) => cfg.chat !== 'full' && e.surface === 'terminal' // elsewhere the surface lays rows out

export function railBox(ui: UI, key: string, top: number) {
  const { Box, Text } = ui
  return (
    <Box key={key} position="absolute" left={0} top={top} bottom={0} width={1} overflow="hidden">
      <Text color={hex(TREE_LINE)}>{RAIL}</Text>
    </Box>
  )
}

/** One row of a turn's tree. `at`: head (├─, the default), body (rail only: a later part of the row above), tip (└─,
 * the turn's last line). `gap`: a rail line above it in place of the blank line that parts sections. The chat setting
 * full: the row as it is. */
export function branch(ui: UI, e: ResolveInput, key: string, row: RenderElement, o: { at?: 'head' | 'body' | 'tip'; gap?: boolean } = {}): RenderElement {
  if (!treeOn(e)) return row
  const { Box, Text } = ui
  const at = o.at ?? 'head'
  return (
    <Box key={key} flexDirection="column">
      {o.gap ? <Text key={`${key}-gap`} color={hex(TREE_LINE)}>│</Text> : null}
      <Box key={`${key}-row`} flexDirection="row">
        <Box flexShrink={0} width={TREE_INDENT}>{at === 'body' ? null : <Text color={hex(TREE_LINE)}>{at === 'tip' ? '└─ ' : '├─ '}</Text>}</Box>
        <Box flexDirection="column" flexGrow={1} flexShrink={1}>{row}</Box>
        {at === 'tip' ? null : railBox(ui, 'fm-rail', at === 'body' ? 0 : 1)}
      </Box>
    </Box>
  )
}

/** The space above a section row: none in the tree (branch draws a rail line there), a blank line in full */
export const gapTop = (e: { surface?: string }) => (treeOn(e) ? 0 : 1)

/** T-1031: a body line under a section head: a quiet guide, then the text */
export function bodyLine(ui: UI, key: string, text: string, color: number = C.muted, guide = '│') {
  const { Text } = ui
  return (
    <Text key={key} wrap="truncate-end">
      <Text color={hex(C.track)}>{`  ${guide} `}</Text>
      <Text color={hex(color)}>{text}</Text>
    </Text>
  )
}

/** A sparkline: a Raster on the terminal, block characters elsewhere. */
export function spark(ui: UI, e: ResolveInput, key: string, values: readonly number[], width: number) {
  if (e.surface === 'terminal') {
    const { Raster } = ui
    return <Raster key={key} columns={width} rows={1} cells={sparkCells(values, width)} />
  }
  const { Text } = ui
  return <Text color={hex(C.accent2)}>{sparkText(values, width)}</Text>
}

// T-0909: the pane's charts. On the terminal a Raster (and, while `motion` is given, a closure that redraws it for the
// 20 fps blit); elsewhere their text twins.
export type Motion = Map<string, { columns: number; rows: number; draw: (f: number) => string; last?: string }>

/** T-5546: a glyph that changes with time (a spinner, the pane's mark). On the terminal, while something blits (`motion`
 * given and a time `f`), a one-cell Raster the blit clock repaints, so the pane never redraws for it; elsewhere, and
 * still, a Text of `pick(f)`. `pick` takes the time in frames (fractional). */
export function moveGlyph(ui: UI, e: ResolveInput, key: string, motion: Motion | undefined, pick: (t: number) => string, f: number | null,
  fg: number, opts: { bg?: number; bold?: boolean } = {}) {
  const { Box, Raster, Text } = ui
  if (e.surface === 'terminal' && motion && f !== null) {
    motion.set(key, { columns: 1, rows: 1, draw: t => glyphCells(pick(t), fg, opts.bg) })
    return <Box key={key} flexShrink={0}><Raster key={`${key}-r`} columns={1} rows={1} cells={glyphCells(pick(f), fg, opts.bg)} /></Box>
  }
  return <Text key={key} weight={opts.bold ? 'bold' : 'regular'} color={hex(fg)} backgroundColor={opts.bg === undefined ? undefined : hex(opts.bg)}>{pick(f ?? 0)}</Text>
}

/** The stage rail with each stage's short name under its node. */
export function rail(ui: UI, e: ResolveInput, stages: readonly string[], current: number, width: number, f: number | null, motion?: Motion) {
  const { Box, Text } = ui
  if (e.surface !== 'terminal')
    return (
      <Text key="stage-text" wrap="wrap">
        {stages.map((s, i) => `${i < current ? '●' : i === current ? '◉' : '○'} ${s}`).join('  ')}
      </Text>
    )
  const { Raster } = ui
  if (f !== null) motion?.set('stage-rail', { columns: width, rows: 1, draw: t => stageCells(stages.length, current, width, t) })
  const color: Record<LabelRun['kind'], number> = { gap: C.dim, done: mix(C.steel, C.dim, 0.35), current: C.hot, todo: C.dim } // T-2876: heat
  return (
    <Box key="stage" flexDirection="column">
      <Raster key="stage-rail" columns={width} rows={1} cells={stageCells(stages.length, current, width, f)} />
      <Text key="stage-labels" wrap="truncate-end">
        {stageLabels(stages, current, width).map((r, i) => (
          <Text key={`sl-${i}`} color={hex(color[r.kind])} weight={r.kind === 'current' ? 'bold' : 'regular'}>
            {r.text}
          </Text>
        ))}
      </Text>
    </Box>
  )
}

/** The band's rail in small: a node every other column, no labels; nothing off the terminal (the band names the stage). */
export function miniRail(ui: UI, e: ResolveInput, n: number, current: number, f: number | null, motion?: Motion) {
  if (e.surface !== 'terminal' || current < 0) return null
  const { Raster } = ui
  if (motion && f !== null) motion.set('fm-band-rail', { columns: n * 2 - 1, rows: 1, draw: t => stageCells(n, current, n * 2 - 1, t) })
  return <Raster key="fm-band-rail" columns={n * 2 - 1} rows={1} cells={stageCells(n, current, n * 2 - 1, f)} />
}

/** Column bars, `rows` tall (Raster), or a sparkline elsewhere. */
export function bars(ui: UI, e: ResolveInput, key: string, values: readonly number[], rows: number, from: number, to: number, bw = 1) {
  if (e.surface !== 'terminal') {
    const { Text } = ui
    return <Text key={key} color={hex(to)}>{sparkText(values, values.length)}</Text>
  }
  const { Raster } = ui
  return <Raster key={key} columns={values.length * (bw + 1) - 1} rows={rows} cells={barCells(values, rows, from, to, bw)} />
}

/** The mascot: Claude Code's own Claude, dancing while work runs, with a mini Claude per running subagent. */
export function mascotTree(ui: UI, e: ResolveInput, state: 'work' | 'idle' | 'happy', n: number, subs: LiveAgent[], motion?: Motion) {
  if (cfg.mascot === 'off' || cfg.mascot === 'sampo') return null
  const color = MASCOT_COLORS[cfg.mascot] ?? MASCOT_COLORS.blue!
  const { Box, Raster, Text } = ui
  if (e.surface !== 'terminal')
    return <Text color={hex(color)}>{state === 'work' ? (n % 2 ? '(•̀ᴗ•́)و' : '(•̀ᴗ•́)ง') : state === 'happy' ? '\\(^ᴗ^)/' : '(•ᴗ•)'}</Text>
  const running = subs.filter(s => !s.done)
  if (motion) { // T-5546: while work runs the dance is one Raster the blit repaints (the minis and the Claude), not a redraw
    const build = (k: number) => textBlocks([
      ...running.slice(0, 4).map((s, i) => ({ rows: miniClawd(Math.floor(k / 4) + i), color: agentColor(s.id) })),
      { rows: clawd(state, k), color },
    ], 1)
    const g = build(n)
    motion.set('fm-mascot', { columns: g.columns, rows: g.rows, draw: t => build(Math.floor(t)).cells })
    return (
      <Box key="fm-mascot-box" flexDirection="row" alignItems="flex-end" gap={1} flexShrink={0}>
        {running.length > 4 && <Text color={hex(C.dim)}>+{running.length - 4}</Text>}
        <Raster key="fm-mascot" columns={g.columns} rows={g.rows} cells={g.cells} />
      </Box>
    )
  }
  return (
    <Box key="fm-mascot" flexDirection="row" alignItems="flex-end" gap={1} flexShrink={0}>
      {running.length > 4 && <Text color={hex(C.dim)}>+{running.length - 4}</Text>}
      {running.slice(0, 4).map((s, i) => (
        <Box key={`mini-${s.id}`} flexDirection="column">
          {miniClawd(Math.floor(n / 4) + i).map((row, j) => (
            <Text key={`mini-${s.id}-${j}`} color={hex(agentColor(s.id))}>
              {row}
            </Text>
          ))}
        </Box>
      ))}
      <Box flexDirection="column">
        {clawd(state, n).map((row, j) => (
          <Text key={`clawd-${j}`} color={hex(color)}>
            {row}
          </Text>
        ))}
      </Box>
    </Box>
  )
}

/** T-3113: the crest across the pane's top (mascot 'sampo'): its rows (0 when not drawn) and the element. A terminal
 * gets the Raster, any other surface one line of text. */
export function crestTree(ui: UI, e: ResolveInput, width: number, height: number, state: 'work' | 'idle' | 'happy', n: number, subs: LiveAgent[], motion?: Motion) {
  if (cfg.mascot !== 'sampo' || height < 28) return { rows: 0, el: null } // a short dock keeps every row for the work
  if (isBoard() && height < 80) height = 0 // T-3701: the Board's look has a slim top bar: the compact crest, 3 rows
  const running = subs.filter(s => !s.done)
  const { Raster, Text } = ui
  if (e.surface !== 'terminal')
    return { rows: 1, el: <Text key="fm-crest" color={hex(C.accent)} wrap="truncate-end">{crestText(state, running.length, n)}</Text> }
  const ids = running.map(s => s.id)
  const g = crest(width, state, n, ids, cfg.motion !== 'full', height)
  if (motion && state === 'work' && cfg.motion === 'full') // T-5546: the runes run on the blit clock, the ring and hammers with them
    motion.set('fm-crest', { columns: g.cols, rows: g.rows, draw: t => cells(crest(width, state, Math.floor(t), ids, false, height).grid) })
  return { rows: g.rows, el: <Raster key="fm-crest" columns={g.cols} rows={g.rows} cells={cells(g.grid)} /> }
}

/** T-1031: a diff as Sampo text: a line of context dim, a ┄ break between hunks, the line number dim, the +/- sign
 * in ok/err, the text in the softer add/del colours (T-0143), and in a changed line only the words that differ washed
 * in the sign's colour, never the whole width ('the green/red are weird in contrast'). */
export function diffLines(ui: UI, e: ResolveInput, rows: readonly DiffRow[], key: string) {
  const { Text } = ui
  const width = String(Math.max(0, ...rows.map(r => ('n' in r ? r.n : 0)))).length
  const BG = fixedInk(0x181a21)
  return rows.map((r, i) => {
    if (r.kind === 'hunk') return <Text key={`${key}-${i}`} color={hex(C.track)}>{`  ┆ ${'┄'.repeat(width)}`}</Text>
    const gutter = [
      <Text key="g" color={hex(C.track)}>{'  │ '}</Text>,
      <Text key="n" color={hex(C.dim)}>{`${String(r.n).padStart(width)} `}</Text>,
    ]
    if (r.kind === 'ctx')
      return <Text key={`${key}-${i}`} wrap="truncate-end">{gutter}<Text color={hex(C.dim)}>{'  '}</Text><Text color={hex(C.dim)}>{r.text}</Text></Text>
    const add = r.kind === '+'
    const tone = add ? C.add : C.del
    const [p, q] = r.mid ?? [0, 0]
    return (
      <Text key={`${key}-${i}`} wrap="truncate-end">
        {gutter}
        <Text color={hex(add ? C.ok : C.err)}>{`${r.kind} `}</Text>
        {r.mid
          ? [
              ...(p ? [<Text key="a" color={hex(tone)}>{r.text.slice(0, p)}</Text>] : []),
              <Text key="b" color={hex(mix(tone, C.white, 0.35))} backgroundColor={hex(mix(add ? C.ok : C.err, BG, 0.7))}>{r.text.slice(p, q)}</Text>,
              ...(q < r.text.length ? [<Text key="c" color={hex(tone)}>{r.text.slice(q)}</Text>] : []),
            ]
          : <Text color={hex(tone)}>{r.text}</Text>}
      </Text>
    )
  })
}

/** The first `max` changed lines of a diff's rows, with the context and breaks around them, and how many changed
 * lines were left out. */
export function takeChanges(rows: readonly DiffRow[], max: number): { rows: DiffRow[]; left: number } {
  const changes = rows.filter(r => r.kind === '+' || r.kind === '-').length
  if (max <= 0) return { rows: [], left: changes } // no context line without its change (review)
  let n = 0
  let end = rows.length
  for (let i = 0; i < rows.length; i++) {
    if (rows[i]!.kind !== '+' && rows[i]!.kind !== '-') continue
    if (n === max) { end = i; break }
    n++
  }
  const out = rows.slice(0, end)
  while (out.length && out.at(-1)!.kind === 'hunk') out.pop()
  return { rows: out, left: changes - n }
}

/** T-12891: a row draws in full under ctrl+o (isExpanded), in "chat full" and off the terminal (no tree); in the tree
 * it is one quiet line with its details folded. */
export const fullRow = (e: ToolUseRender) => (!!e.props.isExpanded && !unfolded.has(callKey(e.props))) || !treeOn(e)

/** T-12891: the calls of a group the mod opened itself (T-0137: a shell command gets its own row). The engine hands such
 * a group's rows isExpanded too, which is not ctrl+o: those rows stay quiet until a group arrives expanded (ctrl+o). */
export const unfolded = new Set<string>()
/** T-12891 review: the key is the call's own id when the engine gives one, so two runs of the same command are two
 * calls — ctrl+o on one leaves the other quiet — and a lone row under ctrl+o is never mistaken for a mod-opened one.
 * Without an id a bounded fingerprint stands in (tool, length, FNV-1a), so a group holding a huge Write never keys
 * the set by megabytes of content (the old key was the whole input JSON, kept for the session's life). */
export const callKey = (c: { tool?: unknown; input?: unknown; tool_use_id?: unknown }) => {
  const tool = String(c.tool ?? '')
  if (typeof c.tool_use_id === 'string' && c.tool_use_id) return `${tool}#${c.tool_use_id}`
  const s = JSON.stringify(c.input ?? null)
  let h = 0x811c9dc5
  for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193) }
  return `${tool}~${s.length}~${(h >>> 0).toString(36)}`
}
export function markUnfolded(calls: readonly { tool?: unknown; input?: unknown; tool_use_id?: unknown }[], on: boolean) {
  for (const c of calls) {
    const k = callKey(c)
    if (!on) unfolded.delete(k)
    else {
      unfolded.delete(k) // newest last, so the oldest go first
      unfolded.add(k)
    }
  }
  for (const k of unfolded) {
    if (unfolded.size <= 500) break
    unfolded.delete(k)
  }
}

export const more = (n: number, what: string) => `… ${n} more ${what}${n === 1 ? '' : 's'}`

/** T-0137/T-0143: a finished shell command as a Sampo row that reads like the running one: its mark, `❯ Ran` and the
 * description (or the command's first line), time and lines; the command under it, dim, whole up to three lines and
 * never silently cut (a chained or multi-line command must not read as a plain one: the T-0095 review's HIGH
 * finding); then the output (failures first when it failed, else the tail), the files it changed, a commit, a
 * timeout. The engine's result block under it is blanked (ToolResult), so nothing draws twice. */
export function shellRow(ui: UI, e: ToolUseRender) {
  const { Box, Text } = ui
  type Out = {
    stdout?: unknown
    stderr?: unknown
    interrupted?: boolean
    backgroundTaskId?: unknown
    timedOutAfterMs?: unknown
    gitOperation?: { commit?: { sha?: unknown; branch?: unknown } }
    bashEditDiff?: { hunks?: unknown; skippedLarge?: unknown; restricted?: unknown } // Claude Code's own, untyped
  }
  const o = (e.props.output && typeof e.props.output === 'object' ? e.props.output : {}) as Out
  const input = (e.props.input ?? {}) as { command?: unknown; description?: unknown }
  const lines = String(input.command ?? '').split('\n').map(clean)
  const desc = typeof input.description === 'string' ? clean(input.description).trim() : ''
  // T-1040: one line of the command, cut at the edge, and a count of the rest: what ran stays in view (a description
  // must not stand in for a chained command: the T-0095 review), in a line, not a block. T-12891: that is every row's
  // shape in the tree now; ctrl+o (isExpanded) and "chat full" show up to three lines whole.
  const full = fullRow(e)
  const cap = full ? 3 : 1
  const shown = desc ? lines.slice(0, cap) : lines.slice(1, 1 + (full ? 2 : 1)) // without a description the first line is the title
  const unseen = lines.length - (desc ? 0 : 1) - shown.length
  const bad = !!e.props.isErrored // the exit status decides, not words in the output
  const all = typeof e.props.output === 'string' ? outputSummary(e.props.output, '', OUT_LINES, bad) : outputSummary(o.stdout, o.stderr, OUT_LINES, bad)
  // T-12891: a pass folds its output (ctrl+o shows it); a failure keeps its failing lines in view
  const s = !full && !bad && all.total > TINY_OUT ? { ...all, lines: [], more: 0 } : all
  const ms = took.get(e.props.tool_use_id)
  const bg = typeof o.backgroundTaskId === 'string'
  const stopped = e.props.isInterrupted || o.interrupted
  const state = stopped ? 'stopped' : bg ? 'background' : bad ? 'error' : 'ok'
  const mark = ROW.marks[state]
  const meta = [ms !== undefined ? elapsed(ms) : '', bg ? 'in the background' : s.total ? `${s.total} line${s.total === 1 ? '' : 's'}` : ''].filter(Boolean)
  const files = Array.isArray(o.bashEditDiff?.hunks) ? (o.bashEditDiff.hunks as { path?: unknown; hunks?: unknown }[]) : []
  const unshown = [o.bashEditDiff?.skippedLarge, o.bashEditDiff?.restricted].reduce<number>((n, x) => n + (Array.isArray(x) ? x.length : 0), 0)
  let budget = full ? diffCap(treeOn(e)) : 0 // T-12891: a file's +N −M only; ctrl+o shows its changed lines
  const commit = o.gitOperation?.commit
  const color = bad ? C.err : stopped ? C.warn : C.accent2
  const { head, rest } = sectionHead(ui, e, {
    key: 'fm-shell', color, mark, markColor: state === 'error' ? C.err : state === 'ok' ? C.steel : state === 'background' ? C.accent2 : C.warn,
    label: `${ROW.tools.Bash.icon} ${state === 'ok' ? ROW.tools.Bash.done : ROW.outcomes[state]}`, subject: desc || lines[0] || '',
    meta: meta.length ? [{ text: meta.join(' · ') }] : [],
  })
  return (
    <Box flexDirection="column" width="100%" marginTop={gapTop(e)} key="fm-shell">
      {head}
      {rest ? <Text key="fm-shell-title" wrap={treeOn(e) ? 'truncate-end' : 'wrap'} color={hex(bodyInk())}>{`  ${rest}`}</Text> : null}
      {shown.map((line, i) => (
        <Box flexDirection="row" key={`fm-shell-cmd-${i}`}>
          <Text color={hex(C.track)}>{'  ┆ '}</Text>
          <Text wrap={cap === 1 ? 'truncate-end' : 'wrap'} color={hex(mix(C.accent, C.dim, 0.6))}>
            {line}
          </Text>
        </Box>
      ))}
      {unseen > 0 && <Text color={hex(C.dim)}>{`  ┆ ${more(unseen, 'command line')}`}</Text>}
      {s.lines.map((l, i) => (
        <Text key={`o-${i}`} color={hex(l.tone === 'plain' ? C.muted : TONE_COLOR[l.tone])} wrap="truncate-end">
          <Text color={hex(C.track)}>{'  │ '}</Text>
          {l.text}
        </Text>
      ))}
      {s.more > 0 && (
        <Text color={hex(C.dim)}>
          {`  └ ${more(s.more, 'line')}`}
          {s.failures ? ' (showing the failures)' : ''}
        </Text>
      )}
      {files.map((f, i) => {
        const rows = diffRows(f.hunks)
        const add = rows.filter(l => l.kind === '+').length
        const del = rows.filter(l => l.kind === '-').length
        const take = takeChanges(rows, Math.max(0, budget))
        budget -= add + del - take.left
        return (
          <Box flexDirection="column" key={`fm-shell-file-${i}`}>
            <Text wrap="truncate-start">
              <Text color={hex(C.edit)}>{`  ${ROW.tools.Edit.icon} `}</Text>
              <Text color={hex(bodyInk())}>{shortPath(clean(String(f.path ?? '')))}</Text>
              <Text color={hex(C.ok)}>{` +${add}`}</Text>
              {del > 0 && <Text color={hex(C.err)}>{` −${del}`}</Text>}
            </Text>
            {diffLines(ui, e, take.rows, `fm-shell-diff-${i}`)}
            {full && take.left > 0 && <Text color={hex(C.dim)}>{`  └ ${more(take.left, 'changed line')}`}</Text>}
          </Box>
        )
      })}
      {unshown > 0 && <Text color={hex(C.dim)}>{`  ${ROW.tools.Edit.icon} ${more(unshown, 'file')} changed (too large or private to show)`}</Text>}
      {typeof commit?.sha === 'string' && (
        <Text>
          <Text color={hex(C.accent2)}>{'  ⎇ '}</Text>
          <Text color={hex(C.muted)}>committed </Text>
          <Text color={hex(C.accent)}>{commit.sha.slice(0, 7)}</Text>
          {typeof commit.branch === 'string' && <Text color={hex(C.muted)}>{` on ${clean(commit.branch)}`}</Text>}
        </Text>
      )}
      {typeof o.timedOutAfterMs === 'number' && (
        <Text color={hex(C.warn)}>{`  ${ROW.marks.background} timed out after ${elapsed(o.timedOutAfterMs)} · moved to the background`}</Text>
      )}
    </Box>
  )
}

/** T-0141: the changed lines a finished Edit or Write shows, or null when its result has no patch to show */
export function editChanges(tool: string, output: unknown) {
  const o = output as { type?: unknown; content?: unknown; structuredPatch?: unknown; userModified?: unknown } | null
  if ((tool !== 'Edit' && tool !== 'Write') || !o || typeof o !== 'object' || !Array.isArray(o.structuredPatch)) return null
  const created = o.type === 'create' && typeof o.content === 'string'
  const hunks = created
    ? [{ oldStart: 1, newStart: 1, lines: String(o.content).replace(/\n$/, '').split('\n').map(l => `+${l}`) }]
    : o.structuredPatch
  const changed = changedLines(hunks)
  return changed.length ? { changed, rows: diffRows(hunks), created, userModified: o.userModified === true } : null
}

/** T-0141: a finished Edit or Write as a Sampo row: its head (the path, +added −removed), then the diff (diffLines).
 * Null without a patch to show: the engine's row then says what happened. */
export function editRow(ui: UI, e: ToolUseRender) {
  const c = editChanges(e.props.tool, e.props.output)
  if (!c) return null
  const { changed, created } = c
  const add = changed.filter(l => l.sign === '+').length
  const del = changed.length - add
  const full = fullRow(e) // T-12891: in the tree the path and +N −M only; ctrl+o shows the changed lines
  const take = takeChanges(c.rows, full ? diffCap(treeOn(e)) : 0)
  const face = toolFace(e.props.tool, e.props.input, cfg.root)
  const { Box, Text } = ui
  const { head, rest } = sectionHead(ui, e, {
    key: 'fm-edit', color: face.color, mark: ROW.marks.ok, markColor: C.steel,
    label: `${face.icon} ${e.props.tool === 'Write' ? ROW.tools.Write.done : ROW.tools.Edit.done}`,
    subject: face.target,
    meta: [{ text: `+${add}`, color: C.ok }, ...(del ? [{ text: ` −${del}`, color: C.err }] : []),
      ...(created ? [{ text: ' · new file' }] : []), ...(c.userModified ? [{ text: ' · you changed it' }] : [])],
  })
  return (
    <Box flexDirection="column" width="100%" marginTop={gapTop(e)} key="fm-edit">
      {head}
      {rest ? <Text key="fm-edit-path" wrap="truncate-start" color={hex(bodyInk())}>{`  ${rest}`}</Text> : null}
      {diffLines(ui, e, take.rows, 'd')}
      {full && take.left > 0 && <Text color={hex(C.dim)}>{`  └ ${more(take.left, 'changed line')}`}</Text>}
    </Box>
  )
}

export type AgentOut = { status?: unknown; agentType?: unknown; content?: unknown; totalToolUseCount?: unknown; totalDurationMs?: unknown; totalTokens?: unknown }
export const agentOut = (tool: string, output: unknown) =>
  (tool === 'Agent' || tool === 'Task') && output && typeof output === 'object' &&
  ['completed', 'async_launched'].includes(String((output as AgentOut).status))
    ? (output as AgentOut)
    : null

/** T-0148: a subagent call as a Sampo row: its type and task, tools · time · tokens, the first line of its report
 * (the engine drew the name on a highlighted block); a background launch says so. Null for anything else. */
export function agentRow(ui: UI, e: ToolUseRender) {
  const o = agentOut(e.props.tool, e.props.output)
  if (!o) return null
  const input = (e.props.input ?? {}) as { subagent_type?: unknown; description?: unknown }
  const type = clean(String(input.subagent_type ?? o.agentType ?? 'agent')).replace(/^(?:sampo|foreman):/, '')
  const bg = o.status === 'async_launched'
  const report = Array.isArray(o.content) ? o.content.map(x => String((x as { text?: unknown }).text ?? '')).join('\n') : ''
  const first = clean(report.split('\n').find(l => l.trim()) ?? '').replace(/[*_`#>]/g, '').trim()
  const n = Number(o.totalToolUseCount) || 0
  const meta = bg
    ? 'in the background'
    : [`${n} tool${n === 1 ? '' : 's'}`, elapsed(Number(o.totalDurationMs) || 0), `${Math.round((Number(o.totalTokens) || 0) / 1000)}k tokens`].join(' · ')
  const { Box, Text } = ui
  const { head, rest } = sectionHead(ui, e, {
    key: 'fm-agent', color: C.agent, mark: bg ? ROW.marks.background : ROW.marks.ok, markColor: bg ? C.accent2 : C.steel,
    label: `${ROW.tools.Agent.icon} ${type}`,
    subject: clean(String(input.description ?? '')), meta: [{ text: meta }],
  })
  return (
    <Box flexDirection="column" width="100%" marginTop={gapTop(e)} key="fm-agent">
      {head}
      {rest ? <Text key="fm-agent-desc" wrap="wrap" color={hex(bodyInk())}>{`  ${rest}`}</Text> : null}
      {!bg && first ? bodyLine(ui, 'fm-agent-first', first.slice(0, 200)) : null}
    </Box>
  )
}

// T-1031: tools whose finished rows the engine draws best (a dialog's answers, the todo checklist, a plan)
const ENGINE_ROWS = new Set(['AskUserQuestion', 'TodoWrite', 'ExitPlanMode', 'EnterPlanMode'])

/** The text a tool's result carries: a string, text blocks, or an object's content/text/message, else its plain
 * facts; '' when none. Only its first 4 KB: a row shows a few lines, and this runs on every draw (review). */
export function resultText(output: unknown): string {
  return resultAll(output).slice(0, 4096)
}
function resultAll(output: unknown): string {
  if (typeof output === 'string') return output
  const blocks = (x: unknown) => (Array.isArray(x) ? x.map(b => (typeof b === 'string' ? b : String((b as { text?: unknown })?.text ?? ''))).join('\n') : '')
  if (Array.isArray(output)) return blocks(output)
  if (output && typeof output === 'object') {
    const o = output as { content?: unknown; text?: unknown; message?: unknown; result?: unknown }
    for (const x of [o.content, o.text, o.message, o.result]) {
      const t = typeof x === 'string' ? x : blocks(x)
      if (t.trim()) return t
    }
    // no text: its plain facts, so the row still says what came back (T-1031: the engine drew them in its plain style)
    return Object.entries(output).filter(([, v]) => ['string', 'number', 'boolean'].includes(typeof v))
      .slice(0, 6).map(([k, v]) => `${k}: ${String(v).slice(0, 60)}`).join(' · ')
  }
  return ''
}

/** T-1031: whether toolRow draws this finished call (and its result under it, so the engine's result block blanks) */
export const ownsTool = (tool: string, isErrored: boolean) =>
  !isErrored && !ENGINE_ROWS.has(tool) && !/^(Bash|Edit|MultiEdit|Write|NotebookEdit|Read|Grep|Glob|WebFetch|WebSearch|Agent|Task)$/.test(tool)

/** T-1031: the engine's result block goes under a row toolRow drew, unless the result holds more than text (an image) */
export const ownsResult = (tool: string, isErrored: boolean, output: unknown) =>
  ownsTool(tool, isErrored) && !hasImage(output) && (tool === 'Skill' || shortResult(output) !== null)

/** A result's lines when it is short enough to sit in the row (1-3 lines), else null: a longer or empty one keeps
 * the engine's own block under the row, which the person can expand (review: a 200-line MCP result was cut to 3) */
export function shortResult(output: unknown): string[] | null {
  const all = resultText(output).split('\n').map(l => clean(l).trim()).filter(Boolean) // clean drops newlines: split first
  return all.length >= 1 && all.length <= 3 ? all : null
}

const hasImage = (output: unknown) => {
  const blocks = Array.isArray(output) ? output : output && typeof output === 'object' ? (output as { content?: unknown }).content : null
  return Array.isArray(blocks) && blocks.some(b => !!b && typeof b === 'object' && (b as { type?: unknown }).type === 'image')
}

/** T-1031: any other finished tool ('some things still show as plain like the code review thing'): its section head
 * and the first lines of its result; ReportFindings lists each finding with where it is and what came of it. */
export function toolRow(ui: UI, e: ToolUseRender) {
  if (e.props.isRunning || e.props.isInterrupted || !ownsTool(e.props.tool, !!e.props.isErrored)) return null
  const { Box, Text } = ui
  if (e.props.tool === 'ReportFindings') return findingsRow(ui, e)
  const face = toolFace(e.props.tool, e.props.input, cfg.root)
  const color = face.color === C.dim ? C.accent2 : face.color
  const all = e.props.tool === 'Skill' ? [] : shortResult(e.props.output) ?? [] // a skill's head says it; a long result keeps the engine's block
  const ms = took.get(e.props.tool_use_id)
  const shown = all.slice(0, fullRow(e) ? 3 : 1) // T-12891 review: the engine's block is blank here, so the rest is counted
  const { head, rest } = sectionHead(ui, e, {
    key: 'fm-done', color, mark: ROW.marks.ok, markColor: C.steel, label: `${face.icon} ${face.verb}`, subject: face.target,
    meta: ms !== undefined ? [{ text: elapsed(ms) }] : [],
  })
  return (
    <Box flexDirection="column" width="100%" marginTop={gapTop(e)} key="fm-done">
      {head}
      {rest ? <Text key="fm-done-subject" wrap="wrap" color={hex(bodyInk())}>{`  ${rest}`}</Text> : null}
      {shown.map((l, i) => bodyLine(ui, `fm-done-${i}`, l.slice(0, 240)))}
      {all.length > shown.length && <Text key="fm-done-more" color={hex(C.dim)}>{`  ┆ ${more(all.length - shown.length, 'line')}`}</Text>}
    </Box>
  )
}

type Finding = { file?: unknown; line?: unknown; summary?: unknown; short_summary?: unknown; verdict?: unknown; outcome?: unknown }
const OUTCOME: Record<string, [string, number]> = {
  fixed: ['fixed', C.ok], skipped: ['skipped', C.muted], no_change_needed: ['no change', C.muted],
}

/** T-1031: a review's findings, one line each: what came of it (or how sure it is), where, and the short claim. */
export function findingsRow(ui: UI, e: ToolUseRender) {
  const { Box, Text } = ui
  const input = (e.props.input ?? {}) as { findings?: unknown; level?: unknown }
  const fs = (Array.isArray(input.findings) ? input.findings : []).filter((f): f is Finding => !!f && typeof f === 'object')
  const outcome = (f: Finding) => (Object.hasOwn(OUTCOME, String(f.outcome)) ? OUTCOME[String(f.outcome)] : undefined) // never a prototype key
  const tally = Object.entries(fs.reduce<Record<string, number>>((n, f) => {
    const k = outcome(f)?.[0]
    if (k) n[k] = (n[k] ?? 0) + 1
    return n
  }, {})).map(([k, n]) => `${n} ${k}`).join(' · ')
  const { head } = sectionHead(ui, e, {
    key: 'fm-review', color: C.warn, mark: ROW.marks.ok, markColor: C.steel,
    label: `${ROW.tools.ReportFindings.icon} ${ROW.tools.ReportFindings.verb}`,
    subject: fs.length ? `${fs.length} finding${fs.length === 1 ? '' : 's'}${typeof input.level === 'string' ? ` at ${clean(input.level)}` : ''}` : 'nothing found',
    meta: tally ? [{ text: tally }] : [],
  })
  const W = 9
  return (
    <Box flexDirection="column" width="100%" marginTop={gapTop(e)} key="fm-review">
      {head}
      {fs.slice(0, 8).map((f, i) => {
        const [word, color] = outcome(f) ?? [String(f.verdict ?? 'found').toLowerCase(), f.verdict === 'CONFIRMED' ? C.err : C.warn]
        const where = `${clean(String(f.file ?? ''))}${typeof f.line === 'number' ? `:${f.line}` : ''}`
        return (
          <Text key={`fm-review-${i}`} wrap="truncate-end">
            <Text color={hex(C.track)}>{'  │ '}</Text>
            <Text color={hex(color)}>{word.padEnd(W).slice(0, W)}</Text>
            <Text color={hex(C.accent)}>{`${shortPath(where, 36)}  `}</Text>
            <Text color={hex(bodyInk())}>{clean(String(f.short_summary ?? f.summary ?? ''))}</Text>
          </Text>
        )
      })}
      {fs.length > 8 && <Text color={hex(C.dim)}>{`  └ ${more(fs.length - 8, 'finding')}`}</Text>}
    </Box>
  )
}


// ------------------------------------------------------------ T-1033: the band's live tree

const PAST: Record<string, string> = {
  Running: 'Ran', Editing: 'Edited', Writing: 'Wrote', Reading: 'Read', Searching: 'Searched', Finding: 'Found',
  Fetching: 'Fetched', 'Searching the web': 'Searched the web',
}

export type TreeIn = {
  feed: readonly FeedItem[]
  subs: readonly LiveAgent[]
  task: string // what the session is on: the task and step
  live: boolean
  now: number
  frame: number | null
  motion?: Motion // T-5546: given, the bars and the spinners register here and the blit moves them
  width: number
  rows: number // at most this many rows
  turnMs?: number // how long this turn has run, on the root while it is live
  said?: ReadonlyMap<string, readonly Said[]> // T-1090: what each node last said ('' for this session)
  worktrees?: readonly { agent: string | null; branch: string }[] // T-1090: a builder's worktree, named on its node
}

/** T-1033 ('a tree/graph … each agent's commands/changes under it and yours too, all on the same screen … so the chat
 * doesn't scroll'): this session at the root with its latest calls, then a branch per subagent (running, or done in
 * the last two minutes) with its own; each call marked running, ✓ or ✗ with its time. Within `rows`: the agents keep
 * one call each before the session's older calls go, then the least recent agents fold into a count. */
export function liveTree(ui: UI, e: ResolveInput, t: TreeIn): RenderElement[] {
  const { Box, Text } = ui
  const mine = t.feed.filter(x => x.agent === null && x.icon !== ROW.tools.Agent.icon)
  const agents = t.subs.filter(s => !s.done || t.now - (s.lastAt ?? s.startedAt) < TREE_MS)
    .sort((x, y) => Number(x.done) - Number(y.done) || (y.lastAt ?? y.startedAt) - (x.lastAt ?? x.startedAt))
  const callsOf = (id: string) => t.feed.filter(x => x.agent === id)
  const saidOf = (id: string) => t.said?.get(id) ?? []
  const wt = (id: string) => t.worktrees?.find(w => w.agent === id)?.branch
  let k1 = 3
  let k2 = 2
  let kn = 2 // T-1090: lines of the session's own words, then each agent's: fewer as agents multiply
  let ka = agents.length > 2 ? 1 : 2
  let n = agents.length
  const size = () => 1 + Math.min(kn, saidOf('').length) + Math.min(k1, mine.length)
    + agents.slice(0, n).reduce((s, a) => s + 1 + Math.min(ka, saidOf(a.id).length) + Math.min(k2, callsOf(a.id).length), 0)
    + (n < agents.length ? 1 : 0)
  while (size() > t.rows && k2 > 1) k2--
  while (size() > t.rows && k1 > 1) k1--
  while (size() > t.rows && ka > 1) ka--
  while (size() > t.rows && kn > 1) kn--
  while (size() > t.rows && n > 0) n--
  while (size() > t.rows && k2 > 0) k2--
  while (size() > t.rows && k1 > 0) k1--
  while (size() > t.rows && ka > 0) ka--
  while (size() > t.rows && kn > 0) kn--
  const lines = mix(C.track, C.muted, 0.35)
  // T-1039: each node's time bar in one column on a shared axis, as the pane's Agents graph ('more like a tree similar
  // to the agents in the panel'): from the earliest thing shown (at least a minute back) to now
  const starts = [...mine.slice(-Math.max(1, k1)).map(x => x.at), ...agents.slice(0, n).map(a => a.startedAt)]
  const t0 = Math.min(t.now - 60000, ...starts)
  const span = Math.ceil(Math.max(60000, t.now - t0) / 60000) * 60000
  const gw = Math.max(8, Math.min(30, Math.floor(t.width * 0.22)))
  const RW = 18 // review: every row ends in a cell this wide, so the bars before it share one column
  const right = (text: string) => (
    <Box flexShrink={0} width={RW} flexDirection="row" justifyContent="flex-end"><Text wrap="truncate-end" color={hex(C.muted)}>{text}</Text></Box>
  )
  const { Raster } = ui
  const bar = (key: string, row: { start: number; end: number | null; marks: readonly number[]; color: number }, live: boolean) => {
    if (e.surface !== 'terminal') return null
    const k = `tree-bar-${key}`
    if (t.motion && live && t.frame !== null) t.motion.set(k, { columns: gw, rows: 1, draw: fr => ganttCells(row, t.now - span, span, gw, t.now, fr) })
    return <Box flexShrink={0}><Raster key={k} columns={gw} rows={1} cells={ganttCells(row, t.now - span, span, gw, t.now, live ? t.frame : null)} /></Box>
  }
  // a spinner glyph: a blit-moved one-cell Raster while the band registers them, else its Text at the draw's frame
  const glyph = (key: string, off: number, color: number, bold = false) =>
    moveGlyph(ui, e, key, t.motion, fr => spin(fr + off), t.frame, color, { bold })
  const call = (x: FeedItem, prefix: string, key: string) => {
    const done = x.end !== undefined
    const time = elapsed((x.end ?? t.now) - x.at)
    return (
      <Box key={key} flexDirection="row" gap={1} height={1} overflow="hidden">
        <Box flexShrink={0}><Text color={hex(lines)}>{prefix}</Text></Box>
        <Box flexShrink={0}>
          {!done
            ? t.frame === null ? <Text color={hex(x.color)}>▸</Text> : glyph(`${key}-spin`, x.at, x.color)
            : <Text color={hex(x.ok === false ? C.err : C.steel)}>{x.ok === false ? ROW.marks.error : ROW.marks.ok}</Text>}
        </Box>
        <Box flexShrink={0}><Text weight="bold" color={hex(x.color)}>{`${x.icon} ${done ? PAST[x.verb] ?? x.verb : x.verb}`}</Text></Box>
        <Box flexGrow={1} flexShrink={1}><Text wrap="truncate-end" color={hex(bodyInk())}>{clean(x.target)}</Text></Box>
        {bar(key, { start: x.at, end: x.end ?? null, marks: [], color: x.color }, !done)}
        {right(time)}
      </Box>
    )
  }
  const rest = agents.length - n
  const branches = [...(k1 ? mine.slice(-k1) : []).map(x => ({ kind: 'call' as const, x })), ...agents.slice(0, n).map(a => ({ kind: 'agent' as const, a })),
    ...(rest ? [{ kind: 'more' as const }] : [])]
  const facts = [mine.length ? `${mine.length} call${mine.length === 1 ? '' : 's'}` : '',
    agents.length ? `${agents.length} agent${agents.length === 1 ? '' : 's'}` : ''].filter(Boolean).join(' · ')
  // the root, as the pane's: the session in bold, its task and step (cut, never dropped), every call it made on its bar
  const head = (
    <Box key="tree-root" flexDirection="row" gap={1} height={1} overflow="hidden">
      <Box flexShrink={0}>{t.live && t.frame !== null ? glyph('tree-root-spin', 0, C.accent, true) : <Text weight="bold" color={hex(C.accent)}>●</Text>}</Box>
      <Box flexShrink={0}><Text weight="bold" color={hex(C.accent)}>this session</Text></Box>
      <Box flexGrow={1} flexShrink={1}><Text wrap="truncate-end" color={hex(bodyInk())}>{t.task}</Text></Box>
      {bar('root', { start: Math.min(t.now, ...mine.map(x => x.at)), end: null, marks: mine.map(x => x.at), color: C.accent }, t.live)}
      {right([facts || 'starting', ...(t.live && t.turnMs ? [elapsed(t.turnMs)] : [])].join(' · '))}
    </Box>
  )
  // T-1090: a node's words, under it and over its calls: a quote mark in its colour, the line in light text
  const words = (id: string, k: number, prefix: string, color: number, key: string) =>
    (k ? saidOf(id).slice(-k) : []).map((w, j) => (
      <Box key={`${key}-said-${w.at}`} flexDirection="row" gap={1} height={1} overflow="hidden">
        <Box flexShrink={0}><Text color={hex(lines)}>{prefix}</Text></Box>
        <Box flexShrink={0}>{w.live && t.frame !== null ? glyph(`${key}-said-spin-${w.at}`, 0, color) : <Text color={hex(color)}>›</Text>}</Box>
        <Box flexGrow={1} flexShrink={1}><Text wrap="truncate-end" color={hex(j === k - 1 || w.live ? fixedInk(0xc9d1dc) : C.muted)}>{w.text}</Text></Box>
      </Box>
    ))
  const out: RenderElement[] = [head, ...words('', kn, branches.length ? '│' : ' ', C.accent, 'tree-root')]
  branches.forEach((b, i) => {
    const last = i === branches.length - 1
    const prefix = last ? '└─' : '├─'
    if (b.kind === 'call') return void out.push(call(b.x, prefix, `tree-${b.x.id}`))
    if (b.kind === 'more') return void out.push(
      <Box key="tree-more" flexDirection="row" gap={1} height={1}>
        <Text color={hex(lines)}>{prefix}</Text>
        <Text color={hex(C.muted)}>{`… ${rest} more subagent${rest === 1 ? '' : 's'}`}</Text>
      </Box>,
    )
    const a = b.a
    const color = agentColor(a.id)
    const took = (a.done ? a.lastAt ?? t.now : t.now) - a.startedAt
    const calls = callsOf(a.id)
    out.push(
      <Box key={`tree-agent-${a.id}`} flexDirection="row" gap={1} height={1} overflow="hidden">
        <Box flexShrink={0}><Text color={hex(lines)}>{prefix}</Text></Box>
        <Box flexShrink={0}>{a.done || t.frame === null ? <Text color={hex(color)}>{a.done ? ROW.marks.ok : ROW.tools.Agent.icon}</Text> : glyph(`tree-agent-${a.id}-spin`, a.startedAt, color)}</Box>
        <Box flexShrink={0}><Text weight="bold" color={hex(color)}>{`${ROW.tools.Agent.icon} ${a.type}`}</Text></Box>
        <Box flexGrow={1} flexShrink={1}>
          <Text wrap="truncate-end">
            <Text color={hex(bodyInk())}>{clean(a.description || a.last)}</Text>
            {wt(a.id) ? <Text color={hex(C.accent2)}>{`  ⎇ ${clean(wt(a.id)!)}`}</Text> : null}
          </Text>
        </Box>
        {bar(`agent-${a.id}`, { start: a.startedAt, end: a.done ? a.lastAt ?? t.now : null, marks: a.calls ?? [], color }, !a.done)}
        {right([`${a.tools} call${a.tools === 1 ? '' : 's'}`, ...(took >= 1000 ? [elapsed(took)] : [])].join(' · '))}
      </Box>,
      ...words(a.id, ka, `${last ? ' ' : '│'}  `, color, `tree-agent-${a.id}`),
    )
    const shown = k2 ? calls.slice(-k2) : [] // slice(-0) is the whole list
    shown.forEach((x, j, xs) =>
      out.push(call(x, `${last ? ' ' : '│'}  ${j === xs.length - 1 ? '└─' : '├─'}`, `tree-${a.id}-${x.id}`)))
  })
  return out
}
