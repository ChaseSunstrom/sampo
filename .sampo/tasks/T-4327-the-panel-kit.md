---
id: T-4327
type: FEATURE
tier: HUGE
status: planned
priority: normal
scope: []
depends_on: [T-5147, T-5148, T-5149, T-5150, T-5151, T-5152, T-5153, T-5154, T-5155, T-5156, T-5157, T-5158, T-5159, T-5160, T-5161, T-5162, T-5163]
source: user
created: 2026-11-11T16:55:59Z
updated: 2026-11-26T01:50:48Z
parent: T-4236
batched_in: T-6732
---
# The panel kit
## Raw request
> Milestone m1 of T-4236 (PROGRAMME 5 Surfaces: everything Sampo does is seen, live, and looks crafted): The panel kit. Outcome: every mechanism kind draws in cells and in SVG from one model, with real data and motion
## Interpretation
every mechanism kind draws in cells and in SVG from one model, with real data and motion
This milestone is part of T-4236's Design: its own full plan (Design, Breakdown, Integration) is written when it starts: sampo big plan T-4327.
## Assumptions (confidence)
## Acceptance criteria
- [ ] every surface draws from the panel kit and its screenshots pass the design critique — verify with `sampo critique --help`
- [ ] every mechanism a surface draws (the Board nine, SESSIONS, ASKS, SHIP and CI, USAGE, GUARD and the big-task tree) has a kit kind, each with schema, sample and calling card, drawn dark and light in three styles — verify with `python3 plugin/tests/run.py test_panel_kinds test_panels`
- [ ] every kit kind draws from one spec as SVG and as terminal cells, and the cells come as data (rows of text, fg, bg runs) a TypeScript surface paints, still or as one loop of frames — verify with `python3 plugin/tests/run.py test_panel_cells`
- [ ] every kind that moves moves by one motion model (the kit SMIL subset): the browser plays it, a Python player draws it at any phase for cells, every loop divides the kit loop, and reduced motion or a hidden tab holds the still frame — verify with `python3 plugin/tests/run.py test_panel_motion test_panel_moves`
- [ ] Sampo state (an empty, a typical and a huge snapshot) becomes a kit spec of real data, one panel per mechanism, with no empty slot and no silent cut, drawn by sampo panels live as SVG, page, terminal or cells — verify with `python3 plugin/tests/run.py test_panel_feed test_panels_live`
- [ ] sampo panels qa holds every kind at three sizes, both themes and three styles, in SVG and in cells at 80 and 160 columns and at four phases, to no cut text, overlap, empty slot or weak contrast, and exits 1 naming kind, size, theme, renderer and fault — verify with `python3 plugin/tests/run.py test_panel_qa`
- [ ] surfaces pin a kit version: a drawing that changes without a KIT_VERSION bump and refreshed pins fails, and the kit gap count is the measure kit-gaps — verify with `python3 plugin/tests/run.py test_panel_pins test_measure_kit`
- [ ] docs/panels.md says what the kit is and how a surface mounts it, naming every kind and every sampo panels action — verify with `python3 plugin/tests/run.py test_panel_docs`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the full plan: sampo big plan T-4327, then sampo big check T-4327  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T16:55:59Z created
- 2026-11-19T05:04:24Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-11-19T06:11:12Z big expand: k1=T-5147, k3=T-5148, k13=T-5149, k5=T-5150, k2=T-5151, k15=T-5152, k4=T-5153, k6=T-5154, k14=T-5155, k7=T-5156, k8=T-5157, k9=T-5158, k16=T-5159, k17=T-5160, k11=T-5161, k10=T-5162, k12=T-5163
- 2026-11-19T06:22:40Z expanded by the milestone planner workflow: k1=T-5147 k3=T-5148 k13=T-5149 k5=T-5150 k2=T-5151 k15=T-5152 k4=T-5153 k6=T-5154 k14=T-5155 k7=T-5156 k8=T-5157 k9=T-5158 k16=T-5159 k17=T-5160 k11=T-5161 k10=T-5162 k12=T-5163; cross-milestone file clashes ordered T-4336 first (owns the measure registry), then by milestone number
- 2026-11-26T01:50:48Z batched into T-6732
## Follow-ups captured
## Design
note: finished, the panel kit (plugin/cards/_lib/panelkit.py, driven by sampo panels in plugin/lib/sampo/panels.py) is the one model of every mechanism kind Sampo shows: each kind draws from one spec as SVG and as terminal cells, moves by one motion model in the page and in cells, is bound to Sampo own live data by one feed, and is held to a code design gate, pinned drawings and a measure, so m2 (T-4328, live page and Board), m3 (T-4329, mod and sampo code TUI) and m4 (T-4331, site and README) only mount it.
interface: the model is a kit spec {name, style, panels: [{kind, title, stat, foot, n, accent, w, h, data, empty}]} checked by panelkit.check_spec; a kind is one @kind draw function with schema, sample, brief, size and moves (what moves, or still), and one calling card under plugin/cards/panel-KIND
interface: SVG is panelkit.panel_svg(panel, theme, n, ident) and sampo panels render (T-3662, done)
interface: empty and project (k15): plugin/cards/_lib/panelkit.py takes a panel with empty set to words and no data and draws its chrome with the words in the content box, the one empty state every kind shares (the reason picture T-4328 relies on); any object in a panel data may carry an optional project slug that check_spec keeps and the drawing ignores, for m2 All mode. Today the kit has neither: OBJ sets additionalProperties false, so a project key fails check_spec, and T-3733 leaves an empty part out because the spec has no such field
interface: cells: plugin/lib/sampo/panelterm.py rasterizes the kind own SVG (T-3734) into a cell grid; plugin/lib/sampo/panelcells.py gives grid(spec, cols, t) as rows of (text, fg, bg) runs and frames(spec, cols, n) as one loop of n frames, cached by spec digest and width; --term ANSI and --cells JSON are two writers of the same grid
interface: motion is the kit SMIL subset T-3736 writes with its _anim, _ride and _spin helpers (animate with values and keyTimes, animateMotion along a path with keyPoints, animateTransform rotate, begin offsets, repeatCount indefinite); the browser plays it, plugin/lib/sampo/panelmotion.py frame(svg, t, loop_s) evaluates it at phase t in 0..1 of a loop of loop_s seconds for cells (callers pass panelkit.LOOP_S, which k4 adds), a begin offset read as a phase shift so frame(svg, 0) equals frame(svg, 1); T-3734 data-p, data-drift and data-globe marks are retired for it (k14)
decision: every animation dur divides panelkit.LOOP_S, so n frames over one loop repeat with no jump; frame(svg, 0) is the still drawing, which reads alone
decision: plugin/lib/sampo/panelhtml.py script pauses and seeks the SMIL (svg pauseAnimations and setCurrentTime 0) under prefers-reduced-motion and in a hidden tab, and keeps its feed
interface: real data: plugin/lib/sampo/panelfeed.py spec(snapshot) maps the live snapshot (board.collect parts and live.py parts) to a kit spec, one panel per mechanism, every string through the redaction board.py uses, each item keeping its project tag for m2 All mode
decision: mechanism to kind: lanes to cluster, merge train to funnel, cpu to load (new), the loop to brief (new), library to globe, models to arch, sampo to terminal, state to filetree, tests to tiles (new), sessions to orbit, asks to river, ship and CI to lanes, usage to tanks, guard to gate, big tasks to lanes (a lane per child, the cart at its stage)
decision: a part with nothing to show is a panel with empty set to words saying what it waits for; a part larger than the kind schema keeps the newest and says how many more in its foot: never an empty slot, never a silent cut
interface: sampo panels live [--term|--cells|--html|--out DIR] [--width N] [--frames N] draws the feed from this machine snapshot, and sampo panels render SPEC takes --cells too; m2 and m3 mount panelfeed.spec and panelcells.frames, never a copy
decision: the gate is code, never a model: plugin/lib/sampo/panelqa.py and sampo panels qa [SPEC|--live] check text boxes (inside the panel, no overlap, cut only with an ellipsis), ink coverage of the content box, text contrast of 4.5 to 1 or more (panelkit.contrast), and cell rows (no blank panel, words whole), at the kind minimum, default and twice default size, dark and light, three styles, SVG (k9) and cells at 80 and 160 columns (k16), at t 0, 0.25, 0.5 and 0.75; a fault the gate finds in a kind is fixed in its drawing (k17), never waived
note: sampo panels qa is the kit share of T-3755 (captured: a UI QA gate every UI lane passes): the SVG-box and cell-grid checks for kit panels; the page DOM, pane and design-lens parts stay in T-3755, which calls plugin/lib/sampo/panelqa.py for kit panels
decision: surfaces pin a kit version: panelkit.KIT_VERSION and plugin/tests/fixtures/panel_pins.json (a digest per kind, size, theme and renderer); a drawing change needs the bump and refreshed pins (sampo panels pin)
decision: the measure kit-gaps is the fault count of the latest sampo panels qa run, read from its panel_qa ledger event and registered in plugin/lib/sampo/measure.py MEASURES (T-5005)
interface: docs/panels.md is the kit page: every registered kind with its brief and moves, every sampo panels action, the model, the two renderers, the motion subset, the feed map, the gate, the pins and the measure; docs/board.md The kit section points to it
decision: every new sampo module brings its plugin/lib/fmNAME.py shim, MASTER bullet and docs map line in its own child
decision: cost (T-4312): frames are drawn once per spec digest and width and cached; nothing redraws on a timer while the spec is unchanged
relied on: T-3662 (done: the kit, 13 kinds, SVG, calling cards), T-3659 (done: the Board, board.collect), T-3701 (done: the mod in the Board look), T-3734 (in a lane: --html page and --term cells from the kit SVG; creates plugin/lib/sampo/panelterm.py, plugin/lib/sampo/panelhtml.py and plugin/tests/test_panels_html.py), T-3736 (in a lane: eight moving kinds with the SMIL helpers; rewrites plugin/cards/_lib/panelkit.py), T-3733 (in a lane: sampo panels plan for any project; rewrites plugin/lib/sampo/panels.py and plugin/tests/test_panels.py), T-5001 (in a lane: custom panel sources), T-3731 (in a lane: SESSIONS, ASKS, SHIP and CI, USAGE, GUARD collectors in board.py), T-5027 (in a lane: board.bigs, the big-task tree data), T-5005 (in a lane: sampo measure)
note: T-5052 and T-5053 (planned: eight static kinds for time, scale and state) are not waited on: a kind that lands after k4 declares moves and passes plugin/tests/test_panel_moves.py like every other
note: external deps per child, set as depends_on at expand: k1 T-3736 T-3734 T-3733; k13 T-3736 T-3733; k2 T-3736 T-3733; k15 T-3736; k3 T-3734 T-3736; k4 T-3736 T-3734; k14 T-3734 T-3736; k5 T-3734; k6 none; k7 T-3731 T-5027; k8 T-3734 T-3733; k9 T-3733; k16 none; k17 T-3736; k10 T-3736 T-3733; k11 T-5005; k12 none
note: conflict to reconcile before T-4328 expands: its plan, written in the same minute as this one, maps the snapshot to kit panels a second time (boardspecs and boardkit), with other kinds (coremap for CPU, statemachine for the loop, circuit for tests, chord for models, tanks for library, sequence for ship and CI, gate for the train), and keeps the data-p marks this plan retires; T-4329 already mounts panelfeed.spec from here, so T-4328 boardspecs become mounts of panelfeed.spec, the SMIL motion and the kit empty state
note: criterion 1 (every surface draws from the kit and its screenshots pass the design critique) is the programme outcome: here only its kit side holds (Integration: sampo panels qa --live); the surfaces are T-4328, T-4329 and T-4331, and its verify (sampo critique --help) cannot fail
note: not here: moving the live page and Board onto the kit (T-4328), the mod and sampo code TUI (T-4329), site and README (T-4331), skills for other projects (T-4330)
## Breakdown
[k1] Kit kind load, for the Board CPU
type: FEATURE
tier: M
files: plugin/cards/_lib/panelkit.py, plugin/cards/panel-load, plugin/tests/test_panels.py, plugin/tests/test_panel_kinds.py
covers: 2
criterion: load (work by kind over 30 minutes as stacked bars against a dashed goal line, the cores busy now) is a kit kind with schema, sample and a panel-load calling card, drawn dark and light in three styles at minimum and default size, and test_panels lists it among the registered kinds :: python3 plugin/tests/run.py test_panel_kinds test_panels
step: failing tests in plugin/tests/test_panel_kinds.py for load, then its @kind draw function in panelkit.py, the panel-load calling card and load added to the KINDS list of test_panels.py

[k13] Kit kind tiles, for the Board TESTS
type: FEATURE
tier: M
files: plugin/cards/_lib/panelkit.py, plugin/cards/panel-tiles, plugin/tests/test_panels.py, plugin/tests/test_panel_kinds.py
after: k1
covers: 2
criterion: tiles (a tile per item coloured by state, sized to fill the panel, a count of each state above) is a kit kind with schema, sample and a panel-tiles calling card, drawn dark and light in three styles at minimum and default size, with 1 item and with the schema maximum and no tile outside the panel :: python3 plugin/tests/run.py test_panel_kinds test_panels
step: failing tests in plugin/tests/test_panel_kinds.py for tiles, then its @kind draw function in panelkit.py, the panel-tiles calling card and tiles added to the KINDS list of test_panels.py

[k2] Kit kind brief, for the Board THE LOOP
type: FEATURE
tier: M
files: plugin/cards/_lib/panelkit.py, plugin/cards/panel-brief, plugin/tests/test_panels.py, plugin/tests/test_panel_kinds.py
after: k13
covers: 2
criterion: brief (the words asked flowing into a brief card: criteria met or not, steps with the current one lit, the choice confidence as a ring, the stage track) is a kit kind with schema, sample and a panel-brief calling card, drawn dark and light in three styles at minimum and default size :: python3 plugin/tests/run.py test_panel_kinds test_panels
step: failing test for brief in plugin/tests/test_panel_kinds.py, then its @kind draw function, the panel-brief calling card and brief added to the KINDS list of test_panels.py

[k15] The kit empty state and project tag
type: FEATURE
tier: M
files: plugin/cards/_lib/panelkit.py, plugin/tests/test_panel_kinds.py
after: k2
covers: 5
criterion: a panel with empty set to words and no data passes check_spec and draws, for every registered kind, its chrome and the words inside the content box in SVG dark and light; check_spec refuses a panel with neither data nor empty; an object in any kind data that carries a project slug passes check_spec and draws as it does without one :: python3 plugin/tests/run.py test_panel_kinds
step: failing tests in plugin/tests/test_panel_kinds.py over every registered kind, then the empty field in PANEL, its drawing in panel_svg and the optional project key in the kit object schemas

[k3] Python SMIL player: any kind drawn at any phase
type: FEATURE
tier: M
files: plugin/lib/sampo/panelmotion.py, plugin/lib/fmpanelmotion.py, plugin/lib/sampo/panelterm.py, plugin/tests/test_panel_motion.py
covers: 4
criterion: panelmotion.frame(svg, t, loop_s) evaluates the kit SMIL subset (animate values and keyTimes, animateMotion along a path with keyPoints, animateTransform rotate, begin offsets as phase shifts) at phase t into an svg with no animation element, frame(svg, 0) equals frame(svg, 1) when every dur divides loop_s, an animation element outside the subset is refused by name, and sampo panels render --term draws every T-3736 kind through frame without refusing :: python3 plugin/tests/run.py test_panel_motion
step: failing tests over hand-written svgs with each animation form and over the T-3736 kinds samples, then frame() in panelmotion.py and panelterm drawing frame(svg, 0) instead of refusing animation elements

[k4] Every moving kind moves by the kit SMIL, one loop
type: FEATURE
tier: M
files: plugin/cards/_lib/panelkit.py, plugin/tests/test_panel_moves.py
after: k15, k3
covers: 4
criterion: every registered kind declares moves (what moves, or still); each kind that moves (packets on flows, drifting clusters, the turning globe, carts, orbits, buoys, tanks, tiles running) carries SMIL made by the _anim, _ride and _spin helpers whose every dur divides panelkit.LOOP_S, and panelmotion.frame(svg, 0.25, LOOP_S) differs from frame(svg, 0, LOOP_S) for it; a still kind carries no animation element :: python3 plugin/tests/run.py test_panel_moves
step: failing plugin/tests/test_panel_moves.py over every registered kind, then moves on @kind, LOOP_S, and the 13 original kinds, load, tiles and brief moved to the helpers; the data-p, data-drift and data-globe marks stay for the page until k14

[k14] The page plays the kit SMIL; the old marks retired
type: FEATURE
tier: M
files: plugin/cards/_lib/panelkit.py, plugin/lib/sampo/panelhtml.py, plugin/tests/test_panels_html.py
after: k4
covers: 4
criterion: no kind draws a data-p, data-drift or data-globe mark and the page script holds no mover for them; the page script pauses every svg and seeks it to 0 (pauseAnimations, setCurrentTime) under prefers-reduced-motion and while the tab is hidden, plays it again when shown, and keeps its feed :: python3 plugin/tests/run.py test_panels_html
step: failing tests in plugin/tests/test_panels_html.py, then the marks dropped from panelkit.py and the movers in the panelhtml.py script replaced by the SMIL pause and seek

[k5] Cells as data: grid and frames for TypeScript surfaces
type: FEATURE
tier: M
files: plugin/lib/sampo/panelcells.py, plugin/lib/fmpanelcells.py, plugin/lib/sampo/panelterm.py, plugin/tests/test_panel_cells.py
after: k3
covers: 3
criterion: panelcells.grid(spec, cols, t) gives per panel rows of (text, fg, bg) runs that panelterm writes as exactly the ANSI --term prints, frames(spec, cols, n) gives one loop of n frames whose first is grid(spec, cols, 0), a second call with the same spec and width reads the cache, and every registered kind gives a grid at 80 and 160 columns with no row wider than cols :: python3 plugin/tests/run.py test_panel_cells
step: failing tests in plugin/tests/test_panel_cells.py, then the cell grid out of the panelterm Canvas, grid() and frames() over it and panelmotion.frame, and --term written from the grid

[k6] The feed: the Board nine as kit specs of real data
type: FEATURE
tier: M
files: plugin/lib/sampo/panelfeed.py, plugin/lib/fmpanelfeed.py, plugin/tests/test_panel_feed.py
after: k15
covers: 5
criterion: panelfeed.spec(snapshot) maps lanes, train, cpu, loop, library, models, sampo, state and tests to cluster, funnel, load, brief, globe, arch, terminal, filetree and tiles panels that pass check_spec for an empty, a typical and a huge snapshot; an empty part is a panel with empty words saying what it waits for, an over-long part keeps the newest and says how many more in its foot, no home path or private term survives, and each item keeps its project tag :: python3 plugin/tests/run.py test_panel_feed
step: failing tests over three fixture snapshots, then one mapping function per part in panelfeed.py through the board.py redaction

[k7] The feed: sessions, asks, ship and CI, usage, guard and the big-task tree
type: FEATURE
tier: M
files: plugin/lib/sampo/panelfeed.py, plugin/tests/test_panel_feed.py
after: k6
covers: 2, 5
criterion: the SESSIONS, ASKS, SHIP and CI, USAGE and GUARD parts (T-3731) and the big-task tree (board.bigs, T-5027) map to orbit, river, lanes, tanks, gate and lanes panels that pass check_spec when present, empty and over-long :: python3 plugin/tests/run.py test_panel_feed
step: failing tests with the T-3731 and T-5027 part shapes, then their mapping functions in panelfeed.py

[k8] sampo panels live and --cells: the feed drawn from this machine
type: FEATURE
tier: M
files: plugin/lib/sampo/panels.py, plugin/lib/sampo/cli.py, plugin/tests/test_panels_live.py
after: k5, k6
covers: 3, 5
criterion: sampo panels live builds the snapshot, writes its spec with --json, and draws it as svg pairs (--out DIR), one page (--html), the terminal (--term) or cells JSON (--cells, --frames N, --width N) in a fresh project and in one with lanes, tasks and tests; sampo panels render SPEC --cells prints the same JSON for a spec file at 80 and 160 columns :: python3 plugin/tests/run.py test_panels_live
step: failing tests in plugin/tests/test_panels_live.py, then the live action and the --cells and --frames flags in cmd_panels routing the spec to the existing writers

[k9] The kit design gate in SVG: sampo panels qa
type: FEATURE
tier: M
files: plugin/lib/sampo/panelqa.py, plugin/lib/fmpanelqa.py, plugin/lib/sampo/panels.py, plugin/lib/sampo/cli.py, plugin/tests/test_panel_qa.py
after: k14, k8
covers: 6
criterion: sampo panels qa [SPEC|--live] checks every panel at the minimum, default and twice default size, dark and light, three styles, in SVG at t 0, 0.25, 0.5 and 0.75 for text outside its panel, overlapping text, a cut without an ellipsis, an empty content box and text contrast under 4.5 to 1; one seeded faulty drawing per check exits 1 naming kind, size, theme, style, renderer, phase and fault, and a clean spec exits 0 :: python3 plugin/tests/run.py test_panel_qa
step: failing tests with one seeded fault per check, then the checks in panelqa.py over text boxes from the kit glyph metrics, panelkit.contrast and panelmotion.frame, and the qa action

[k16] The kit design gate in cells: 80 and 160 columns
type: FEATURE
tier: M
files: plugin/lib/sampo/panelqa.py, plugin/tests/test_panel_qa.py
after: k9
covers: 6
criterion: sampo panels qa also draws every panel through panelcells.grid at 80 and 160 columns at the four phases and fails a blank cell panel, a word cut without an ellipsis and a row wider than its panel, naming renderer cells and the width; one seeded fault per check exits 1 and a clean spec exits 0 :: python3 plugin/tests/run.py test_panel_qa
step: failing tests with one seeded cell fault per check, then the cell checks in panelqa.py over panelcells.grid

[k17] Every kind passes the gate
type: FEATURE
tier: M
files: plugin/cards/_lib/panelkit.py, plugin/tests/test_panel_qa.py
after: k16, k7
covers: 6
criterion: sampo panels qa exits 0 over panelkit.sample_spec in each of the three styles and over panelfeed.spec of the empty, typical and huge fixture snapshots: every fault the gate finds in a kind is fixed in its drawing, never waived :: python3 plugin/tests/run.py test_panel_qa
step: run the gate over the samples and the feed fixtures, a failing test per faulty kind, then each drawing fixed in panelkit.py

[k10] Pinned drawings and the kit version
type: FEATURE
tier: M
files: plugin/cards/_lib/panelkit.py, plugin/tests/fixtures/panel_pins.json, plugin/tests/test_panel_pins.py, plugin/lib/sampo/panels.py, plugin/lib/sampo/cli.py
after: k17
covers: 7
criterion: panel_pins.json holds a digest per kind, size, theme and renderer under panelkit.KIT_VERSION; a changed drawing with the same version fails naming the kind, a kind with no pin fails, and sampo panels pin rewrites the pins only when KIT_VERSION changed :: python3 plugin/tests/run.py test_panel_pins
step: failing tests in plugin/tests/test_panel_pins.py, then KIT_VERSION, the pin action and the first pins file

[k11] The measure kit-gaps
type: FEATURE
tier: S
files: plugin/lib/sampo/measure.py, plugin/lib/sampo/panelqa.py, plugin/tests/test_measure_kit.py
after: k16
covers: 7
criterion: sampo panels qa logs a panel_qa ledger event with its fault count, and sampo measure kit-gaps --max 0 exits 0 after a clean run and 1 after a run with a fault, listed among the measure names :: python3 plugin/tests/run.py test_measure_kit
step: failing tests over a seeded ledger and one real qa run, then the panel_qa event in panelqa.py and kit-gaps in MEASURES

[k12] docs/panels.md: the kit and how a surface mounts it
type: FEATURE
tier: M
files: docs/panels.md, docs/board.md, plugin/tests/test_panel_docs.py
after: k7, k10, k11
covers: 8
criterion: docs/panels.md names every registered kind with its brief and moves, every sampo panels action, the model, the empty state, the two renderers, the motion subset, the feed map, the gate, the pins and the measure, and docs/board.md The kit section points to it :: python3 plugin/tests/run.py test_panel_docs
step: failing test reading the registry and the panels parser against docs/panels.md, then write the page and the pointer
## Integration
criterion: every kit kind and this project live feed draw in SVG and in cells, still and at four phases of the loop, with no design fault :: sampo panels qa --live
criterion: the kit gap count is zero :: sampo measure kit-gaps --max 0
criterion: the kit modules pass together :: python3 plugin/tests/run.py test_panels test_panel_kinds test_panel_motion test_panel_moves test_panel_cells test_panel_feed test_panels_live test_panel_qa test_panel_pins test_measure_kit test_panel_docs test_panels_html test_panels_term
covers: 1
## Children
k1 → T-5147  Kit kind load, for the Board CPU  (block 03f51cdd)
k3 → T-5148  Python SMIL player: any kind drawn at any phase  (block cbece17a)
k13 → T-5149  Kit kind tiles, for the Board TESTS  (block 10a1e3d6)
k5 → T-5150  Cells as data: grid and frames for TypeScript surfaces  (block 71f5b5f7)
k2 → T-5151  Kit kind brief, for the Board THE LOOP  (block 3dc67d76)
k15 → T-5152  The kit empty state and project tag  (block 1aab5ff3)
k4 → T-5153  Every moving kind moves by the kit SMIL, one loop  (block 8b81beb4)
k6 → T-5154  The feed: the Board nine as kit specs of real data  (block 3676c2d7)
k14 → T-5155  The page plays the kit SMIL; the old marks retired  (block ad71ad11)
k7 → T-5156  The feed: sessions, asks, ship and CI, usage, guard and the…  (block 639bc4d0)
k8 → T-5157  sampo panels live and --cells: the feed drawn from this mac…  (block 846a2f4a)
k9 → T-5158  The kit design gate in SVG: sampo panels qa  (block 7e325b55)
k16 → T-5159  The kit design gate in cells: 80 and 160 columns  (block f20619a0)
k17 → T-5160  Every kind passes the gate  (block 9611be2f)
k11 → T-5161  The measure kit-gaps  (block 1e3df58e)
k10 → T-5162  Pinned drawings and the kit version  (block 9cfe3033)
k12 → T-5163  docs/panels.md: the kit and how a surface mounts it  (block 9fef076b)
