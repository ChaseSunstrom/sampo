# The Board

The Board is one snapshot of Sampo's state, drawn as panels. You see it in the Claude Code pane (`/fm`), in
`sampo smith tui` and with `sampo panels live`. In a browser the [Factory](factory.md) shows the same work;
`sampo watch --web` prints its address. The Board's own web page is retired. Its code is still in `plugin/web/live`,
and the parts below that speak of a page, a tab or settings describe that code.

The panels are drawn with the [panel kit](panels.md).

## Modern panel index

These keys identify the images in `board.kit`. A dash or an empty explanation means the reading was
unavailable. The layout can hide panels. Changing themes reuses the same input.

| Key | Panel | Kit kind | Snapshot fields |
|---|---|---|---|
| lanes | Lanes | cluster | `board.lanes` |
| train | Train | funnel | `board.train`, `board.trains` |
| cpu | CPU | load | `board.cpu` |
| loop | Loop | brief | `board.loop`, `board.loops` |
| library | Library | globe | `board.library` |
| models | Models | arch | `models` |
| sampo | Sampo | terminal | `board.commands` |
| state | State | filetree | `board.state` |
| tests | Tests | tiles | `board.tests` |
| bigs | Bigs | lanes | `board.bigs`, `board.bigs_more` |
| asks | Asks | river | `board.asks` |
| sessions | Agents | arch | `board.sessions` |
| ship | Ship and CI | lanes | `board.ship`, `board.ships` |
| usage | Usage | tanks | `board.usage` |
| guard | Guard | gate | `board.guard` |
| gpu | GPU | tanks | `gpu`, `models` |
| bench | Benchmarks | tanks | `stats.bench` |
| closed | Closed today | river | `closed_today`, `stats.closed_today` |
| moons | Moons funnel | funnel | `stats.moons` |
| jobs | Jobs | conveyor | `jobs`, `board.recent_jobs`, `board.recent_more`, `at`, `projects`, `project` |
| network | Network | arch | `flows`, `focus`, `jobs` |
| projects | Projects | cluster | `machine.projects` |
| events | Events | river | `events` |
| totals | Live totals | terminal | `stats.cards`, `stats.spend`, `models`, `lanes`, `jobs`, `queue` |
| queue | Queue | terminal | `queue` |

**Jobs** shows five belts, running jobs first. The first line gives progress and elapsed versus typical
seconds when known. The second gives the project, reason and latest available log line. Recently ended
jobs carry their result. In All, only visible projects' registered running jobs appear. The project
registry provides name, reason and start time. Machine processes and recent results stay out of All.

**Bigs** shows up to twelve trees, open ones first. Each lane gives the current wave and the completed
fraction. Marks represent up to forty children in snapshot order. Hollow marks indicate open work.
The count after a plus sign gives the number of additional children.

**GPU** shows utilization and the share of memory occupied by models. **Benchmarks** pairs accuracy
and coverage when results exist. **Closed today** runs from oldest to newest among the latest eight
closures, with UTC times. **Moons funnel** lists kept, rejected and waiting counts in that order.
The result box shows candidates, or the hourly pace and kept count against the target when available.

## How each view draws

- **All** (every project at once): one kit picture per panel, requested for all projects together. A sensitive project shows by name only and receives no kit payload. Hiding a project chip drops the kit pictures, and the panels draw on canvas instead.
- **Network**: one full-width kit picture of the network topology, with its calls listed as text beneath it. With a chip hidden in All, it draws on the canvas network painter instead.
- **Forge look** (in settings): the forge scene on the `#scene` canvas and the network on the canvas painter, with no kit pictures. The panels below carry the same figures as text.

## Detailed canvas panels

The fifteen canvas panels below are available on the legacy surface.

| # | Panel | What it draws | Where the facts come from |
|---|---|---|---|
| 01 | LANES | a cluster per builder lane: its leased files as nodes, hot ones (written in the last 10 min) lit, the task as a pill | `board.lanes`: briefs with a lane, `lanes._stop`, unexpired leases (`bus._leases`) |
| 02 | MERGE TRAIN | a Sankey: lanes waiting → the gate → foreman/build, packets along the bands | `board.train`: the last day's `lane_builder`, `lane_merge`, `lane_train_red` events |
| 03 | CPU | stacked bars per minute (30 min) by kind, the dashed goal line, the cores busy now | `board.cpu`: a /proc ring read at most every 10 s, other = the machine's busy rest |
| 04 | THE LOOP | the words asked flowing into the brief: criteria (met or not), steps, the choice's confidence, the stage track | `board.loop`: the brief in focus |
| 05 | LIBRARY | a dotted globe (≤ 1500 dots, one colour per grid) over a kept-per-hour histogram | `stats` (cards, moons) and `board.library` (calling cards, `cards_grow`/`moons_grow` kept) |
| 06 | MODELS | agents → Claude, Jeff and Ollama models, each line as thick as its calls; GPU util and VRAM | `models`, `flows`, `jobs`, `gpu` |
| 07 | SAMPO | a terminal typing the real sampo commands run here, the queue as a table with status pills, the depends_on graph | `board.commands` (the hook's tool events), `queue`, `board.deps` |
| 08 | STATE | the state folder's newest entries as a tree, the newest lit, the latest decision as a card | `board.state` |
| 09 | TESTS | a cell per test module: cached, running, failing, idle | `board.tests`: test files, the run cache, the latest `check_run`, live processes |
| 10 | BIG TASKS | each big task as a row: its children done of total, the wave it is in, a dot per child grouped by wave; open ones first, the wave underline marches while one runs | `board.bigs` (T-5027: `bigview` trees, ≤ 12 trees, ≤ 40 children each, `bigs_more` counts the cut) |
| 11 | ASKS | the week's asks as a river, a channel per stage (asked → landed, blocked apart), open ones trailing to now; two columns wide on a desktop | `board.asks`: the last 7 days' tasks (≤ 60), each with its stage and age |
| 12 | SESSIONS | every live session orbiting the machine, a ring gauge of its context each, its task and model as a label | `board.sessions` (≤ 24; a sensitive project's are a count, never a name) |
| 13 | SHIP & CI | the last push's commit feeding a lane per CI job, its steps as a bar; All mode: one row per project's push | `board.ship` (git; `gh` read again after 30 s while running, 5 min once done); All: `ships` |
| 14 | USAGE | the weekly tank with its projection, spend per hour today, the week's curve | `board.usage`: `budget` windows and samples, `live.spend_today` |
| 15 | GUARD | the last hour at the Ward gate: allowed and refused per minute, refusals by rule, the newest ones | `board.guard`: the events log's last 6000 lines (`tool`, `tool_fail`, `guard_block`) |

The snapshot's `board` carries `bigs` (T-5027, drawn by BIG TASKS since T-5029): the big-task tree of `sampo big status --all`
(T-4223), up to 12 trees, open ones first, each with its done/total, wave and up to 40 children (`more` counts the
rest). It reads `bigview.tree_rows` over the cached briefs and is kept 5 s. `bigs_more` is the number of trees cut at the 12-tree cap (also kept 5 s).
Until the server sends `bigs` the panel says the tree isn't read yet; with no big task it says so calmly.

## The kit

The [panel kit guide](panels.md) describes the Board snapshot used by `sampo panels live`, the SVG and terminal renderers,
and the checks for drawings and motion. The detailed canvases use the components below.

Three files under `plugin/web/live/`, no libraries, shared by every panel (and meant for the site demos and SVG card
skills to reuse):

- `board-tokens.json`: the palette, dark and light. `board.css` declares the same values as `--bd-*` custom properties
  (test_board keeps them equal); the canvases read them from there, so chrome and drawing never disagree. The Claude
  Code mod's default palette is generated from its dark scheme (`mods/sampo-ui/tools/board_palette.py`, T-3701), and
  its pane draws the same panel language in the terminal: chips, UPPERCASE names, labels, brackets, footers. Its board
  page ports the first nine of this page's fifteen panels (LANES to TESTS; BIG TASKS, ASKS, SHIP & CI, USAGE and GUARD are the
  web page's alone so far), and its own SESSIONS orbit of every live session, to a pixel canvas of half
  blocks and braille (`mods/sampo-ui/hooks/canvas.ts`), in a grid of 3, 2 or 1 columns by the dock's width with no
  empty slot; the slow parts (library, state, tests, commands) come from the same `board.part_*` functions through
  `cache/board.json`, and its CPU panel draws `board.cpu_part`'s kinds from there too (a refresh reads /proc twice a
  second apart and keeps a row a minute for 30 minutes).
- `board.css`: the grid (1 column under 700 px, 2 under 1200 px, 3 above), the panel chrome: a numbered accent chip,
  the UPPERCASE name and a dim "what", the accent label on the right, the canvas, a footer caption with an optional
  progress bar and a stat. 1 px rules, cyan L-brackets where they cross; no rounded cards, no shadows.
- `board.js`: `SampoBoard.boardModel(snapshot, history)` maps any snapshot (empty, partial or huge) to fifteen bounded
  panels; it is plain data and runs under node (test_board). `SampoBoard.mount(el)` builds the panels and returns
  `{update(model), still(on), show(on)}`. A panel's drawer is `{base(g, d, w, h, T, mem), live(g, d, w, h, t, T, mem)}`:
  `base` paints the still layer into a cached offscreen canvas (redrawn only when the data, size or palette change),
  `live` paints what moves each frame on top.

## Layout

The panels' order, each one's column span (1-3) and height (1-3 rows), which are hidden, the style (`card` or `flat`)
and the motion (`full`, `calm`, `still`) make a layout (T-3739). It lives in Sampo's state as `board-layout.json`: a
global one, and one per project over it; a field neither sets is the built-in's, and a file that won't parse is skipped
and named (`sampo board layout show`). A project's file keeps only the fields that differ from the global layout, so
a later global change still reaches it; a value set on purpose (`sampo board layout set --project`) stays even when it
equals global; a page save keeps those values while the page still sends them, and a value the page changes inherits again when it equals global.

- `sampo board layout show|set|reset [--project]`: `set order=tests,state cpu.hidden=true lanes.span=2 style=flat`, or
  `--layout JSON`; a write takes the state lock and lands atomically.
- The page's **Edit layout** button: drag a panel by its handle to move it, drag its corner to resize (snapped to the
  grid's columns and rows), ‹ › and × in its header, `+ NAME` to restore a hidden one, Reset; the arrow keys on the
  corner grip resize it too. Each change saves through `/api/act` (its nonce and Origin checks), to this project or,
  in All mode, to the global layout.
- The Claude Code pane's board page draws its panels in the layout's order, skips the hidden ones and widens a
  spanning one (`fm ui`'s `board_layout`; SESSIONS stays after STATE); Sampo Code's layout editor (`l`) lists the
  Board's order and hidden panels.

## Cost

One `requestAnimationFrame` loop for all panels. It stops when the tab is hidden, when the Board isn't the view shown,
in Still mode and under reduced motion (each then gets one frame drawn at a fixed instant); an IntersectionObserver
skips panels off screen; canvases are capped at 2× device pixels; particles are capped per panel. On the server, the
`board` field is one part per panel: each soft-fails to `null`, the slow ones are cached (2–30 s; the gate's All-mode hour 5 s, a push's CI 30 s while running), and every string
passes `redact`, the home-folder and private-term redaction and a width cap before it leaves the machine.
