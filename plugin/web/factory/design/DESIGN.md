# DESIGN.md: Sampo Factory

The design system of the Factory UI (`plugin/web/factory/`, T-6407): one direction, its tokens (`tokens.json`, the
source, mirrored in `tokens.css`), its components (`components.css`), its motion (`motion.js`) and a gallery of every
component in both themes (`gallery.html`). Every Factory UI child (shell, views, settings, the live map, the agent
console) builds on these files and reads this one before a change; a component that needs something new adds a token
or a component here, never a private colour. The repo root's DESIGN.md governs the live page and the site; this one
extends the live page's modern glass theme (T-6507) for the Factory. Proved by `plugin/tests/test_factory_design.py`.

The served page (`../index.html`) loads `tokens.css`, `components.css` and `motion.js` flat from `/static/` before
the shell's own `factory.css`, `views.js` and `charts.js`, which paint with `--fx-` tokens only (T-12210:
`test_factory_ui` fails on a colour literal in index.html, factory.css and factory.js (views.js and charts.js are not checked for literals), and checks the computed tokens against `tokens.json` in each scheme).
The hub serves flat names only, so `plugin/web/factory/` holds byte-identical copies of `tokens.css`, `components.css`,
`motion.js` and the two fonts beside `design/`; `test_factory_design.test_the_served_shell_carries_the_same_design_files`
fails when a copy drifts. `../factory.css` lays out what the components leave to a page: the sign-in, the glass rail and
its phone bars, the org tree and the machine rows. `FACTORY_SHOTS=DIR` with `test_factory_ui.Page.test_screens_for_review`
shoots every view. The sign-in and the ten views are committed in `shots/served/` at 1440 and 390, dark and light
(`page-width-scheme.png`); `FACTORY_SERVED_SHOTS=DIR` with `test_factory_ui.Page.test_the_served_pages_reshoot_to_the_committed_sizes`
shoots them all, and without it that test re-shoots four of them and checks each width and height.

![The served page: overview, tasks, lanes, costs and deployments in dark and light at 1440, then at 390](shots/served.png)

## Point of view
It should feel like the sight glass in a furnace door: smoked borosilicate set in iron, the fire's gold showing
through, for the developer who runs Sampo across machines and glances at the Factory between tasks to see what is
burning, what is stuck and what it costs. It must never be mistaken for another SaaS admin kit, for frosted glass over
gradient blobs, or for something goofy.

## Interview
1. Who and when: the developer who runs Sampo, between tasks in the editor, glancing at the Factory on a second screen or a phone; seconds, not minutes, so the answer to "is anything stuck?" is above the fold (assumed)
2. Feels like: the sight glass in a furnace door, from the user's "that beautiful animated modern glass UI, but better" and Sampo's forge (assumed)
3. Never: an indigo SaaS admin kit with one radius and three icon cards; frosted glass over blurred gradient blobs; goofy; invented numbers, from the user's "crafted not goofy, real data only" (assumed)

## Direction
own: Sight glass, audacity bold.
Why it won: it is the only one of the six that carries every term of the request on Sampo's own brand. Glass is a
material here, not a filter: three layers of smoked pane (panel, raised, top) over the night, each blurred and
specular-edged, so depth reads as distance from the fire. The light that follows focus is the forge's gold, already
the brand's light. Purposeful motion has a physical source: panes slide on a damped spring, counters roll like a
gauge, rows stream in under the glass. And the Factory reads the live page's colour tokens (T-6407's Design), which
are the forge's, so the Factory, the live page and the site stay one product.
Runner-up: Eyepiece (look-observatory), rejected because its sparse field of view wastes an operator's dense board
and its cyan starlight leaves the forge brand the live page and the Factory share; its reticle that snaps to focus
lives on as the focus light here.
Taste words: glass, animated, modern, crafted → glass owns colour and shape (layered translucency, blur, a lit edge);
motion owns the signature moves (springs, rolling counters, streaming rows, shared-element sheets); crafted sets the
floors (real data, measured contrast, a frame budget). "Modern" is an empty word and sets no knob.
Rendered: the six directions were rendered as preview pages of the Factory's main screen (queue, machines, jobs, a
counter and a chart) drawn from a recorded live snapshot of this project (`plugin/tests/fixtures/live/snap-5.json`,
2026-11-04, already in the repo; its task titles have since been made up), shot at 1440 and 360 wide, and read side by side before the pick. The preview pages stay out of
the repo (the directions skill). One contact sheet, `shots/directions.png`, shows the six, drawn anew with sample data; the cards are
below.

![The six directions, one Factory screen each](shots/directions.png)

## Knobs
Revised 2026-12-09 after the user's review of the first gallery: the glass stays; the type got bigger and easier to read, the palette gained an accent per area, the page lost most of its prose for stats, charts and rings, and the motion gained a live layer. The numbers below are the floors the test enforces, not a claim beyond them.
- Type: Inter (Variable, 400 to 620) for everything read, titles and every number, bundled in `fonts/` (OFL), with tabular figures; Martian Mono for ids in table cells. Bodoni Moda was dropped after the review: its hairlines vanished at tile size ("918" read as "9 18", "747" as "7 17"). Titles and the lit numerals are Inter at 620 with tight tracking, so every figure stays one legible shape on dark glass. Base 16 px, the reading size; the scale is a major third (1.25): 12 (the floor), 14, 16, 20, 25, 31.25, 39, 49 px. Text leads at 1.5, headings at 1.15. Kickers are sentence-case Inter 600 at 14 px, not capitals in mono. The font costs about 350 KB once (the variable WOFF2).
- Colour (dark first; light in brackets). Every text pair is measured over the ground and over the blur budget's worst backdrop, and the test fails under its floor: text 7:1, muted text, accent, status and area text 4.5:1, focus and borders 3:1.
  - `ground` #060819 (#EEF0F6): the night the forge burns in (a pale dawn sky by day).
  - `text` #F2F3FC (#10133A); `text-muted` #A7AED6 (#444B70), secondary text, 4.5:1 or more on every glass.
  - `accent` #F0CD94 (#2448B8): pale brass; the one primary action, the selection, the links. `on-accent` sits on it at 4.5:1 or more. Its hue is kept 30° from the status hues (OKLCH).
  - `focus` = accent, a 2 px ring offset 2 px; `border` #5C6390 (#7C819F) for controls, 3:1 on the ground.
  - `light` #FFC24D (#D98B2B): the forge's gold, the light that follows focus; decoration, never a status.
  - `ember` #FF6A4A (both themes): one live point at a time, a chart's newest day; never text.
  - Areas, one accent each, used the same wherever the part appears (a stat icon, its chart and line, its table tints, its sheet's edge): tasks #9DB7FF (#2F56C9), lanes #4FE0D0 (#00776E), trains #C8A2FF (#6B3FD6), costs #FFB067 (#A94A08), deployments #6FD5FF (#0B6E96), machines #D3D9EC (#4A5470). Each is 4.5:1 or more as text on both glass layers. Status colours never appear as an area: success, warning and error are for state only, and every state carries its word too.
  - Status: `error` #FF85BC (#B0186E), `warning` #C8DC5A (#5F6A0A), `success` #6FD8A0 (#1F7A45).
  - `bronze` #D4AE66 (#7A5A26): engraved rules and the kicker of a neutral panel.
  - `chart-1` accent, `chart-2` #6E9BFF (#7A5A26): series colours, 3:1 or more on glass.
- Glass: `glass-1` rgba(11,16,48,.72) (white .82) for panels and stat tiles; `glass-2` .82 (.88) for sheets, the command bar and popovers; `glass-3` .9 (.94) for toasts and menus; each with `backdrop-filter: blur() saturate(160%)` at 14, 20 and 28 px (on a phone the panels and stat tiles drop their blur, the GPU budget; the rail, sheets and toasts keep 8 px), a 1 px `glass-edge` and a specular `glass-top` inset line. The budget: every pair above is measured over the ground and over a backdrop holding 35% of the brightest (dark) or darkest (light) ink the page draws; `solid-1..3` are the same panes opaque, the fallback.
- Density: unit 4 px; rows 36 px (32 dense); one primary fact per row, its secondary facts muted and right-aligned; stat tiles and panels 16 to 24 px inside, 16 px between them; touch targets 44 px on a phone. Prose is capped: a sentence is a label or a chip, and detail sits behind a disclosure ("How it was recorded") or in a sheet.
- Shape: radius per element class, not one radius: cells 0, controls 10, toasts 14, panels 18, sheets 22, chips and icons full round. Depth by three shadows (`shadow-1..3`) paired with the three glass layers: the higher the pane, the lighter its tint (dark) and the longer its shadow.
- Motion, all transform and opacity (the compositor): enter 240 ms, exit 160 ms, move 300 ms, a number's ticker 600 ms, a bar or meter filling 700 ms, a live point's ring 1.8 s per beat, a skeleton's sheen 1.4 s, a hover lift of 3 px (`--fx-lift-y`) in 150 ms; 500 ms is the ceiling for anything interactive. Easings: `ease-out` cubic-bezier(.2,.8,.2,1) for arrivals, `ease-in` for exits, `ease-inout` for a sweep across (a chart's line drawn in, the sheen), and one damped spring (stiffness 260, damping 26: 1.4% overshoot, settled in 500 ms) for panes, sheets and toasts, written as a CSS `linear()` and run by `motion.js`. The focus light is the one repaint (see Allowed exceptions). Under reduced motion nothing travels or loops: counters land at once, bars stand at their value, the pulses and the sheen stop, hover lifts are off, sheets and toasts fade in 150 ms or less, the light stays still on the focused pane.

## Tokens

Written by `fm design extract .` from the CSS custom properties set in :root, html, :host and @theme (dark: a .dark, [data-theme] or prefers-color-scheme: dark block, or light-dark()) and tailwind.config colours. Rerun it after a token change; it rewrites this section only.

| Token | Kind | Light | Dark | Source |
|---|---|---|---|---|
| `--fx-ground` | colour | `#EEF0F6` #EEF0F6 | `#060819` #060819 | tokens.css:68 |
| `--fx-ground-2` | colour | `#E2E6F1` #E2E6F1 | `#0B1030` #0B1030 | tokens.css:69 |
| `--fx-text` | colour | `#10133A` #10133A | `#F2F3FC` #F2F3FC | tokens.css:70 |
| `--fx-text-muted` | colour | `#444B70` #444B70 | `#A7AED6` #A7AED6 | tokens.css:71 |
| `--fx-border` | colour | `#7C819F` #7C819F | `#5C6390` #5C6390 | tokens.css:72 |
| `--fx-accent` | colour | `#2448B8` #2448B8 | `#F0CD94` #F0CD94 | tokens.css:74 |
| `--fx-on-accent` | colour | `#EEF0F6` #EEF0F6 | `#060819` #060819 | tokens.css:75 |
| `--fx-focus` | colour | `#2448B8` #2448B8 | `#F0CD94` #F0CD94 | tokens.css:76 |
| `--fx-bronze` | colour | `#7A5A26` #7A5A26 | `#D4AE66` #D4AE66 | tokens.css:77 |
| `--fx-light` | colour | `#D98B2B` #D98B2B | `#FFC24D` #FFC24D | tokens.css:78 |
| `--fx-ember` | colour | `#FF6A4A` #FF6A4A |  | tokens.css:79 |
| `--fx-error` | colour | `#B0186E` #B0186E | `#FF85BC` #FF85BC | tokens.css:80 |
| `--fx-warning` | colour | `#5F6A0A` #5F6A0A | `#C8DC5A` #C8DC5A | tokens.css:81 |
| `--fx-success` | colour | `#1F7A45` #1F7A45 | `#6FD8A0` #6FD8A0 | tokens.css:82 |
| `--fx-area-tasks` | colour | `#2F56C9` #2F56C9 | `#9DB7FF` #9DB7FF | tokens.css:83 |
| `--fx-area-lanes` | colour | `#00776E` #00776E | `#4FE0D0` #4FE0D0 | tokens.css:84 |
| `--fx-area-trains` | colour | `#6B3FD6` #6B3FD6 | `#C8A2FF` #C8A2FF | tokens.css:85 |
| `--fx-area-costs` | colour | `#A94A08` #A94A08 | `#FFB067` #FFB067 | tokens.css:86 |
| `--fx-area-deploy` | colour | `#0B6E96` #0B6E96 | `#6FD5FF` #6FD5FF | tokens.css:87 |
| `--fx-area-machines` | colour | `#4A5470` #4A5470 | `#D3D9EC` #D3D9EC | tokens.css:88 |
| `--fx-chart-1` | colour | `#2448B8` #2448B8 | `#F0CD94` #F0CD94 | tokens.css:89 |
| `--fx-chart-2` | colour | `#7A5A26` #7A5A26 | `#6E9BFF` #6E9BFF | tokens.css:90 |
| `--fx-solid-1` | colour | `#FCFCFD` #FCFCFD | `#0A0E2A` #0A0E2A | tokens.css:96 |
| `--fx-solid-2` | colour | `#FDFDFE` #FDFDFE | `#0E1336` #0E1336 | tokens.css:97 |
| `--fx-solid-3` | colour | `#FEFEFE` #FEFEFE | `#141C45` #141C45 | tokens.css:98 |
| `--fx-font-display` | font | `Inter,'Helvetica Neue',Arial,sans-serif` |  | tokens.css:10 |
| `--fx-font-text` | font | `Inter,'Helvetica Neue',Arial,sans-serif` |  | tokens.css:11 |
| `--fx-font-mono` | font | `'Martian Mono',Menlo,Consolas,monospace` |  | tokens.css:12 |
| `--fx-size-xs` | length | `12px` |  | tokens.css:13 |
| `--fx-size-sm` | length | `14px` |  | tokens.css:14 |
| `--fx-size-md` | length | `16px` |  | tokens.css:15 |
| `--fx-size-lg` | length | `20px` |  | tokens.css:16 |
| `--fx-size-xl` | length | `25px` |  | tokens.css:17 |
| `--fx-size-2xl` | length | `31.25px` |  | tokens.css:18 |
| `--fx-size-3xl` | length | `39px` |  | tokens.css:19 |
| `--fx-size-4xl` | length | `49px` |  | tokens.css:20 |
| `--fx-space-1` | length | `4px` |  | tokens.css:23 |
| `--fx-space-2` | length | `8px` |  | tokens.css:24 |
| `--fx-space-3` | length | `12px` |  | tokens.css:25 |
| `--fx-space-4` | length | `16px` |  | tokens.css:26 |
| `--fx-space-5` | length | `24px` |  | tokens.css:27 |
| `--fx-space-6` | length | `32px` |  | tokens.css:28 |
| `--fx-space-7` | length | `48px` |  | tokens.css:29 |
| `--fx-space-row` | length | `36px` |  | tokens.css:30 |
| `--fx-space-row-dense` | length | `32px` |  | tokens.css:31 |
| `--fx-space-tap` | length | `44px` |  | tokens.css:32 |
| `--fx-radius-control` | length | `10px` |  | tokens.css:34 |
| `--fx-radius-toast` | length | `14px` |  | tokens.css:35 |
| `--fx-radius-panel` | length | `18px` |  | tokens.css:36 |
| `--fx-radius-sheet` | length | `22px` |  | tokens.css:37 |
| `--fx-radius-chip` | length | `999px` |  | tokens.css:38 |
| `--fx-blur-1` | length | `14px` |  | tokens.css:39 |
| `--fx-blur-2` | length | `20px` |  | tokens.css:40 |
| `--fx-blur-3` | length | `28px` |  | tokens.css:41 |
| `--fx-blur-phone` | length | `8px` |  | tokens.css:42 |
| `--fx-saturate-glass` | length | `160%` |  | tokens.css:43 |
| `--fx-light-size` | length | `260px` |  | tokens.css:44 |
| `--fx-duration-tap` | duration | `90ms` |  | tokens.css:46 |
| `--fx-duration-small` | duration | `150ms` |  | tokens.css:47 |
| `--fx-duration-enter` | duration | `240ms` |  | tokens.css:48 |
| `--fx-duration-exit` | duration | `160ms` |  | tokens.css:49 |
| `--fx-duration-move` | duration | `300ms` |  | tokens.css:50 |
| `--fx-duration-stage` | duration | `500ms` |  | tokens.css:51 |
| `--fx-duration-spring` | duration | `500ms` |  | tokens.css:52 |
| `--fx-duration-count` | duration | `600ms` |  | tokens.css:53 |
| `--fx-duration-stream` | duration | `240ms` |  | tokens.css:54 |
| `--fx-duration-grow` | duration | `700ms` |  | tokens.css:55 |
| `--fx-duration-pulse` | duration | `1800ms` |  | tokens.css:56 |
| `--fx-duration-shimmer` | duration | `1400ms` |  | tokens.css:57 |
| `--fx-shadow-1` | shadow | `0 1px 2px rgba(18,22,58,.08),0 8px 24px rgba(18,22,58,.1)` | `0 1px 2px rgba(0,0,0,.4),0 8px 24px rgba(0,0,0,.28)` | tokens.css:99 |
| `--fx-shadow-2` | shadow | `0 2px 4px rgba(18,22,58,.08),0 16px 40px rgba(18,22,58,.14)` | `0 2px 4px rgba(0,0,0,.4),0 16px 40px rgba(0,0,0,.36)` | tokens.css:100 |
| `--fx-shadow-3` | shadow | `0 4px 8px rgba(18,22,58,.1),0 28px 64px rgba(18,22,58,.2)` | `0 4px 8px rgba(0,0,0,.45),0 28px 64px rgba(0,0,0,.5)` | tokens.css:101 |
| `--fx-leading-tight` | number | `1.15` |  | tokens.css:21 |
| `--fx-leading-text` | number | `1.5` |  | tokens.css:22 |
| `--fx-radius-cell` | number | `0` |  | tokens.css:33 |
| `--fx-z-base` | number | `0` |  | tokens.css:62 |
| `--fx-z-raised` | number | `10` |  | tokens.css:63 |
| `--fx-z-nav` | number | `20` |  | tokens.css:64 |
| `--fx-z-sheet` | number | `40` |  | tokens.css:65 |
| `--fx-z-cmd` | number | `50` |  | tokens.css:66 |
| `--fx-z-toast` | number | `60` |  | tokens.css:67 |
| `--fx-lift-y` | other | `-3px` |  | tokens.css:45 |
| `--fx-ease-out` | other | `cubic-bezier(.2,.8,.2,1)` |  | tokens.css:58 |
| `--fx-ease-in` | other | `cubic-bezier(.4,0,1,1)` |  | tokens.css:59 |
| `--fx-ease-inout` | other | `cubic-bezier(.65,0,.35,1)` |  | tokens.css:60 |
| `--fx-ease-spring` | other | `linear(0,.047,.157,.293,.434,.564,.678,.772,.846,.903,.944,.973,.992,1.004,1.01,1.013,1.014,1.013,1.011,1.009,1.007,1.006,1.004,1.003,1)` |  | tokens.css:61 |
| `--fx-hair` | other | `rgba(18,22,58,.12)` | `rgba(238,240,250,.12)` | tokens.css:73 |
| `--fx-glass-1` | other | `rgba(255,255,255,.82)` | `rgba(11,16,48,.72)` | tokens.css:91 |
| `--fx-glass-2` | other | `rgba(255,255,255,.88)` | `rgba(16,22,60,.82)` | tokens.css:92 |
| `--fx-glass-3` | other | `rgba(255,255,255,.94)` | `rgba(22,30,74,.9)` | tokens.css:93 |
| `--fx-glass-edge` | other | `rgba(18,22,58,.1)` | `rgba(255,255,255,.09)` | tokens.css:94 |
| `--fx-glass-top` | other | `rgba(255,255,255,.95)` | `rgba(255,255,255,.18)` | tokens.css:95 |
| `--fx-scrim` | other | `rgba(18,22,58,.28)` | `rgba(4,5,15,.55)` | tokens.css:102 |
| `--fx-ambient` | other | `rgba(36,72,184,.07)` | `rgba(255,106,74,.12)` | tokens.css:103 |
| `--fx-ambient-2` | other | `rgba(217,139,43,.06)` | `rgba(255,194,77,.06)` | tokens.css:104 |

## Signature moves
1. The forge light follows focus: a gold rim light runs along the edge of the pane that holds focus (keyboard) or the pointer, and a faint glow sits inside it where the light is; it eases after the pointer and jumps with focus. Under reduced motion it stays where focus is, without the ease.
2. Lit numerals: counters are set in Inter at 620 with tabular figures and roll to each new value on the spring, so a live number reads like a gauge settling, never a flicker; streaming rows slide in under the glass with a short gold wash that fades.

## Banned
- The anti-reference: an indigo SaaS admin kit (Defaults to avoid 1, 3, 4, 13): a centred hero, three icon cards, two equal calls to action, one radius and one shadow everywhere.
- Gradient blobs behind glass (Defaults to avoid 7): glass sits over content and the fire's low glow only.
- Neon on black (Defaults to avoid 11): the accent is pale brass, the light is gold at the edge of a pane, never a glow on everything.
- One family for the reading and the numbers (Defaults to avoid 2): Inter, with Martian Mono for the ids only; a fourth face is refused.
- Pale grey text under 4.5:1 on its glass (Defaults to avoid 6), measured over the blur budget, not over the ground alone.
- Everything fading up on scroll with one delay (Defaults to avoid 12): panes arrive staggered by their place, once.
- Emoji or sparkles as icons (Defaults to avoid 5).
- Placeholder or invented numbers: an empty state says so; the gallery shows sample data and says so.
- Animating layout, blur or shadow: motion moves transform and opacity only (the one exception, the focus light's repaint, is under Allowed exceptions and measured).

## Allowed exceptions
- Frosted glass (Defaults to avoid 7): kept, because the user asked for glass ("that beautiful animated modern glass UI, but better"). It is a material with three measured layers over real content, not a mood over blobs, and it turns opaque (`solid-1..3`) where blur is missing, or the viewer asks for less transparency or more contrast.
- The focus light repaints (signature move 1): it moves a gradient's centre, which is paint, not a compositor move. Kept because a light that follows focus is the request; it repaints one pane, only while a fine pointer moves or focus jumps, and its cost is measured (Frame budget).
- Dark first: the Factory is watched beside an editor all day and the forge is a night scene, so it is designed dark and checked in light; the system's scheme picks, and the viewer can switch (`data-fx-theme` on the root).

## Components
![The gallery: both themes at 1440 and 390 wide, then the command bar, a sheet and a toast open](shots/gallery.png)

Each is a class in `components.css` and carries `data-fx-component` in the gallery; they take colour from tokens only.
- `fx-nav`: a glass rail at the left on a desktop that becomes a bottom bar under 700 px; the current view carries `aria-current="page"` and an accent bar.
- `fx-panel`: a glass-1 pane with a kicker heading, the specular edge and the focus light; the unit every view is built from.
- `fx-card`: a panel holding one number (an `fx-counter`), its unit and a short chart or a delta.
- `fx-counter`: a lit numeral; `fx.counter(el, to)` rolls it; `data-fx-to` holds the value it lands on.
- `fx-table`: dense rows (32 px), mono ids, tabular numbers right-aligned, a sticky head under glass; a row is a button that opens its sheet; new rows stream in with `fx.stream`.
- `fx-chart`: an SVG line and area over a hair grid, its line drawn in once; the values also stand as text (the plot's `aria-label` and a visually hidden caption that lists every day and its value).
- `fx-tank` (not in the gallery, whose snapshot ships no machine data): a capacity gauge (a budget, a machine's load): a glass tube filled to its level, the number beside it.
- `fx-cmd`: the command bar on Ctrl+K or ⌘K: a glass-2 dialog with a field and a list of options filtered as you type, arrow keys and Enter, Escape closes and focus returns.
- `fx-toast`: glass-3 notes in a `role="status"` `aria-live="polite"` region; they spring in, pause on hover and focus, and leave after 5 s.
- `fx-sheet`: a glass-2 side sheet (a bottom sheet on a phone) that opens from the thing it describes as a shared-element transition, holds focus while open, and returns it on close.
- `fx-chip`: a status word on a tinted pill; the colour repeats the word, never replaces it.
- `fx-button`: primary (accent fill, one per view), secondary (glass) and quiet (text); 38 px tall, 44 px on a phone; a hover lifts it 1 px.
- `fx-icon`: a round glyph in its area's gradient, the first thing a stat tile shows; the tile's `fx-card` takes its area's tint at the top corner and lifts 3 px on hover.
- `fx-spark`: a sparkline in the area's colour, drawn in once; the numbers stay on the chart beside it.
- `fx-bars`: one bar per lane run, its height the minutes against the longest, its task id under it; the bars grow from their base once.
- `fx-ring`: a share of a whole with the number in its centre; the arc is static, the number is the thing that moves.
- `fx-timeline`: the ledger as dated points on a line, a point's colour the state of its event; new points stream in at the top.
- `fx-swatch`: an area's chip with its colour value read back from the tokens in the theme on screen, never typed in.
- `fx-skel`: a placeholder shape while the snapshot loads, a sheen crossing it; it stops when the data lands or fails.
- A live status chip (`data-state="live"`) carries one ring that grows from its dot once per beat (1.8 s), fading; under reduced motion it stays a still dot.

## Motion
`motion.js` (no dependencies, inside the strict CSP) exposes `window.fx`:
- `reduced()`: whether the viewer asked for reduced motion (read live, so a change applies at once).
- `spring(el, from, to)`: the damped spring between two states (`y`, `scale`, `opacity`) through the Web Animations API.
- `exit(el, to)`: the way out, on `ease-in` in `--fx-duration-exit`, never sprung; a fade alone under reduced motion.
- `counter(el, to)`: rolls a numeral to `to` on the spring; `data-fx-to` holds where it lands.
- `stream(list, row, keep)`: a row slides in at the top and its gold wash fades, at most one a frame; the list keeps
  `keep` rows (12), and so do the rows waiting, so a hidden tab, which draws no frames, never piles them up.
- `light(root)`: the focus light on every pane in root, following focus and a fine pointer.
- `share(from, to, change)`: a shared-element transition: the View Transitions API where there is one, else the same
  move by hand from the first rect to the last. A second move before the first animates (a double click) skips the
  first quietly: its change is still made, and only the newest move names its ends.
- `toast(text, kind)`: a note that springs in, holds while hovered or while focus is inside it, and leaves 5 s later.
- `draw(svg)`: a chart's line drawn in once, a clip growing from the left on `ease-inout`.
- `meter(ms)`: frame intervals while it runs: frames, median and p95 in ms, long frames over 33 ms.

## Frame budget
What 60 fps means here: a median frame interval within 17 ms (one 60 Hz frame is 16.7) with 95 in 100 frames within
20 ms. It is measured in headless Chromium emulating a phone (390x844 at DPR 3, mobile metrics, touch) with
`fx.meter()`, not on a device: no phone is reachable from the lead machine, so every claim of it says emulated.
Measured 2026-12-07, the lead machine busy with other lanes' tests (load 25 to 35 on 16 CPUs), from a page at rest:
- At phone width while the gallery's demo runs (four counters rolling, eight rows streaming, a toast, a row's sheet
  opening as a view transition and closing), six runs: median 16.7 ms, p95 16.7 to 16.8 ms, 89 to 90 frames in 1.5 s,
  0 or 1 frame over 33 ms. Within the budget every time.
- The same at 4x CPU slowdown (a mid-range phone's main thread): the median held at 16.7 ms in every run, with 46 to 85
  frames in 1.5 s, p95 16.7 to 150 ms and 3 to 10 frames over 33 ms, more as the load rose. A probe of those long
  animation frames found no main-thread work in them (blocking 0 ms, scripts 6 ms at most, style and layout under
  10 ms): they are waits on software raster under the host's load, clustered around the sheet's view transition and
  the end of the streams. T-11214 measures them on a quiet machine or a device before the page changes for them.
- At 1280x900 with the focus light following a pointer across the widest pane (one move a frame, the one repaint in
  the system): median 16.7 ms, p95 16.7 ms, 69 to 70 frames in 1.2 s, one frame over 33 ms.
Re-measured 2026-12-09 after the revision (more stat tiles, rings, bars, a timeline, live pulses and a skeleton sheen), on a host at load 19 to 23 on 16 CPUs with other lanes' trains running. The phone run with the demo missed in two of three runs (run 1: median 16.7 ms, p95 83 ms, 56 frames in 1.5 s; run 2: median 50 ms, p95 150 ms, 28 frames) and held in the third (median 16.7 ms, p95 16.7 ms, 90 frames, no long frame), so the best-of-three passes. At 4x CPU the median held in one run and missed in another (116 ms in the failed run). The pointer-light run held: median 16.7 ms, p95 16.8 ms, 72 frames, one repaint a move. What this shows: under this load the budget was met in one run of three and missed in two, so the page's cost is not proven on a free host; no free host was available to measure. The claim stays "emulated, not a device, not a quiet machine" until T-11214 measures it on one.

Re-measured again later on 2026-12-09 with the panels' blur off on a phone (the rule in `components.css`) and the titles and numerals in Inter: at host load 32 to 43 the phone run met the median and the light met its budget, but the p95 and the 4x frame count missed in every run (run 1: median and p95 16.7 ms, 85 frames, 4x 17 frames; run 2: p95 150 ms; run 3: p95 33 ms, 54 frames). The budget is therefore red on this host now; it is not a pass to claim. T-11214 needs a quiet machine or a device before the page is called 60 fps.

The tests repeat each measure on every run and print it with the load. The phone measure and the light fail when the
median passes 17 ms or the p95 passes 20 ms in all of three runs (the best of three: a burst from another session on
a shared host is not the page's cost). At 4x the median (17.5 ms) and the frames drawn are gated; its p95 and long
frames are printed and recorded here, not gated, for the reason above. When the host's 1- or 5-minute load is over 0.5 per
core both frame tests skip and say the load (a busy host measures its load, not the page; T-11214); a quiet host, or
one with no load average, measures and fails a missed budget.

Not measured is not a pass (T-12432). A skipped frame test says `not measured: load N`, and with `FOREMAN_REQUIRE_FRAME_BUDGET=1`
(a gate on an idle node sets it) a host too busy to measure fails with that line instead of skipping. A budget load cannot
move is gated on every host: the main thread's own CPU time. `Performance.getMetrics` ThreadTime counts the thread's CPU
seconds, not wall time, so a scheduler's waits and raster waits (the long frames of T-11214, blocking 0 ms) do not add to it.
The demo at phone width must use at most 0.125 of one thread (CPU seconds per wall second at 1x): a phone's main thread is
about 4x slower, so that leaves half a frame of headroom at 4x. Measured 2026-12-13 at host load 77 on 16 CPUs, where the
frame intervals were unreadable (p95 283 ms, 16 long frames, 40 frames in 1.5 s): 0.039 of a thread, a third of the budget.
Raster runs off the main thread and is not in this number; the interval tests above are what cover it, on a quiet host.

Where the long frames come from (T-11214, recorded). The suspected sheet view-transition capture is not main-thread work: at
host load 77 the same demo drew 16 frames over 33 ms in 1.5 s (p95 283 ms) while the main thread used 0.039 of a thread
(ThreadTime over the 3.1 s run), and an earlier probe of the long animation frames found blocking 0 ms and scripts under
6 ms. The frames are waits on software raster and the compositor, which the host's load stretches; no change to the page
shortens them, so none is made, and the CPU-share test above is the guard that the page's own cost stays small. A quiet
host, or a device, is where the interval tests read the raster cost itself.

## Directions considered
Six directions in the glass family, drafted with the directions skill against one sentence: "the Sampo Factory: a
self-hosted control room where a developer sees and steers the organisations, machines, agents, lanes, deployments
and costs of their Sampo, live." Each was rendered as a preview page of the Factory's main screen at 1440 and 360 wide before the
pick; the sheet of the six was drawn anew on 2026-12-22 from the cards below, with sample data
(`shots/directions.png`); contrasts are measured on the glass over the ground. The gallery itself is filled from
sample data (`gallery-data.json`): a hub serves it without a sign-in, so it holds no row of a real project.

### 1. Sight glass (own)
- **Feels like:** the sight glass in a furnace door, smoked borosilicate in an iron frame with the fire's gold showing through, for the developer checking what is burning.
- **Palette:** as drafted: night #060819 · smoked glass rgba(11,16,48,.72) · text #EEF0FA · muted #9097BC · brass #F0CD94 · forge gold #FFC24D. The shipped text and muted tones are in `tokens.json` (dark text #F2F3FC, muted #A7AED6, accent #F0CD94), shipped text #F2F3FC on the night is 17.98:1, measured.
- **Type:** as drafted, Bodoni Moda for counters + Archivo + Martian Mono; ratio 1.333. Shipped differently: Bodoni Moda was dropped after the review, so the Type section above and `tokens.json` are the shipped values.
- **Layout:** a dock of glass panes over the night: counters with charts across the top, the queue and lanes as dense tables below, machines beside them; a sheet slides in from a row.
- **Motion:** panes on a damped spring (500 ms), counters roll, rows stream in with a gold wash; under reduced motion values land at once and fades stay.
- **Signature move:** the forge's gold rim light that follows focus along the pane's edge.
- **Audacity:** bold, four knobs off neutral (type, colour, shape, motion).
- **Fits because:** the user's glass, depth and light on the forge brand the Factory already reads. **Risks:** glass over bright content loses contrast; the blur budget and the opaque fallback answer it.

### 2. Instrument lens (bank: Instrument)
- **Feels like:** the smoked lens over a car's instrument cluster, for a glance at a dense readout.
- **Palette:** graphite #121418 · lens rgba(30,33,38,.9) · text #E6E8EA · muted #A3A9AF; colour only for state; #E6E8EA on the lens 13.3:1, measured.
- **Type:** Archivo (grotesk) with tabular figures, body 13 px + Martian Mono; ratio 1.2.
- **Layout:** 28 px rows edge to edge, every number right-aligned, sparklines inline; one lens over the whole board.
- **Motion:** state changes only, 100 ms or less; nothing else moves.
- **Signature move:** every number right-aligned on tabular figures, inline sparklines.
- **Audacity:** safe, two knobs off neutral (density, colour).
- **Fits because:** an operator board is dense. **Risks:** one flat lens has no depth and no motion: it misses "animated glass".

### 3. Pool water (look-lido)
- **Feels like:** looking down through a lido's water at the painted depth numbers on the tiles, for a calm check of the day.
- **Palette:** tile #F0F9FA · water rgba(240,249,250,.72) · text #262D2E · muted #555C5E · deep-end blue #076E87; #262D2E on the water 13.11:1, measured.
- **Type:** Inter Display at 800 (geometric display) for huge numerals + Inter (humanist text); ratio 1.618.
- **Layout:** big painted numerals bleed off each pane's edge; lanes divided by lane-rope rules; a slow caustic shimmer on the tiles behind.
- **Motion:** the water drifts (9 s loop); under reduced motion the tiles are still.
- **Signature move:** depth numbers painted huge, read through the glass.
- **Audacity:** wild, five knobs off neutral.
- **Fits because:** water is glass that moves. **Risks:** huge numerals and a loop cost a dense board scanability and the frame budget; it leaves the brand.

### 4. Eyepiece (look-observatory)
- **Feels like:** a telescope eyepiece, a round field of view with reticle ticks and the observing log beside it, for finding one machine among many.
- **Palette:** blue-black #0C1220 · glass rgba(22,29,43,.8) · text #E9EDF5 · muted #ABB4C8 · starlight #8FD0E1; #E9EDF5 on the glass 14.69:1, measured.
- **Type:** Futura (geometric sans) + Martian Mono for coordinates; ratio 1.25.
- **Layout:** machines as stars in a round field of view with a crosshair; the log runs alongside; wide dark margins.
- **Motion:** the reticle snaps to the focused item (150 ms); a still star field.
- **Signature move:** the reticle that snaps to focus.
- **Audacity:** bold, three knobs off neutral (colour, density, shape).
- **Fits because:** focus as a lens is "light that follows focus". **Risks:** sparse fields waste an operator's board; cyan starlight leaves the forge brand.

### 5. Sea ice (look-glacier)
- **Feels like:** a cut slab of sea ice, stacked frozen layers, the deeper the dimmer, for a long look at trends.
- **Palette:** slate #0F1A17 · ice rgba(23,37,31,.78) · text #E7F0EC · muted #A8BBB3 · frost #E6F3EF; #E7F0EC on the ice 14.01:1, measured.
- **Type:** Archivo at 300 for large readings + Martian Mono; ratio 1.333.
- **Layout:** wide short charts, each pane with two ghost slabs stacked behind it for depth.
- **Motion:** slow 400 ms fades only.
- **Signature move:** depth as stacked slabs behind each pane.
- **Audacity:** bold, three knobs off neutral (colour, type, shape).
- **Fits because:** depth made literal. **Risks:** slow and green-grey: it reads as another product and moves too little for "animated".

### 6. Studio glass (look-broadcast-graphics)
- **Feels like:** the glass of a live broadcast, dark lower-third straps over the picture and a ticker that pauses, for following events as they happen.
- **Palette:** studio white #EDF0F6 · strap glass rgba(22,25,28,.86) · text on strap #F3F7FC · ink #16191C · lime #C8D72A on straps only; #F3F7FC on the strap 11.12:1, measured; lime on the page 1.39:1, so straps only.
- **Type:** Archivo condensed at 700 (condensed grotesk) for straps + Martian Mono for the ticker; ratio 1.5.
- **Layout:** sections are dark straps with a lime tab over a light page; a ticker of events along the bottom.
- **Motion:** straps wipe in (220 ms), the ticker scrolls and pauses on hover and focus.
- **Signature move:** lower-third straps with a lime tab, and the ticker.
- **Audacity:** bold, four knobs off neutral (type, colour, shape, motion).
- **Fits because:** live events as broadcast. **Risks:** lime fails on the page; broadcast is loud for an all-day board, and it leaves the brand.

| # | Ground | Type | Density | Motion | Radius | Audacity |
|---|---|---|---|---|---|---|
| 1 Sight glass | night (dark) | one legible sans (display weight and text) + mono | medium-dense | springs, rolling counters, streaming rows | 0 to 20 by class | bold |
| 2 Instrument lens | graphite (dark) | grotesk, tabular | dense | state only | 2 | safe |
| 3 Pool water | tile white (tinted) | geometric display + humanist | sparse | a drifting loop | 22 and pills | wild |
| 4 Eyepiece | blue-black (dark) | geometric + mono | sparse | a snapping reticle | 10, round field | bold |
| 5 Sea ice | slate (dark) | light grotesk + mono | medium | slow fades | 6 | bold |
| 6 Studio glass | studio white (light) | condensed grotesk + mono | dense | wipes and a ticker | 0 | bold |

Dropped while drafting: **Stained glass** (own: leaded panes per organisation), a costume that turns goofy at
dashboard density; **Night arcade**, the near-black-and-one-glow default the Banned list names.

Recommended and picked (full autonomy, recorded with `sampo decide`): **1. Sight glass**, bold. Runner-up: **4.
Eyepiece**. To switch, name the direction: the tokens are one file.

## Floor looks: design pass

2026-12-22 (T-12280), by the builder of this change, over the 40 shots in `shots/looks` (each look at 1440 and 390 wide,
dark and light). Checked in every shot: overlap, cut text, empty slots, contrast, and whether each mark reads the hub's data.
The shots were taken again on 2026-12-30 (T-15708): the sidebar and the phone's bars had changed on 2026-12-26 and the shots
still showed the old ones. `test_factory_ui.LooksPictures` now compares one shot of each look with the page and fails when
they differ; `FACTORY_LOOK_SHOTS=DIR` with `test_factory_ui.LooksShots` takes all 40 into DIR.

| Look | Verdict | Floor draws | Seen |
|---|---|---|---|
| orrery | pass | stage rings | the beads carry their task only as a tooltip; a phone reads the names in Lanes |
| current | pass | tanks | tanks of one row were off level on a phone when a stage's ids wrapped: fixed |
| signal-board | pass | the plate | the look's own board is on the Overview |
| manifest-plate | pass | the plate | one scale across stages reads at a glance |
| night-floor | pass | rooms and a ledger | five stages wrap to a second row at 1440, nothing is cut |
| flow | pass | tanks | as current |
| metro | pass | rooms and a ledger | wore the Orrery because no mechanism was named for it: fixed |
| glass | pass | stage rings | as orrery |
| braid | pass | tanks | as current |
| pneumatic | pass | tanks | as current |

Found in all ten and fixed: every train said "unknown". A lane carries only its train's id; the state is at the top of the
report, where the Floor did not look.
