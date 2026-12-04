---
id: T-4328
type: FEATURE
tier: HUGE
status: planned
priority: normal
scope: []
depends_on: [T-4327, T-5164, T-5165, T-5166, T-5167, T-5168, T-5169, T-5170, T-5171, T-5172, T-5173, T-5174, T-5175, T-5176, T-5177]
source: user
created: 2026-11-11T16:55:59Z
updated: 2026-11-26T01:50:48Z
parent: T-4236
batched_in: T-6732
---
# The live page and the Board
## Raw request
> Milestone m2 of T-4236 (PROGRAMME 5 Surfaces: everything Sampo does is seen, live, and looks crafted): The live page and the Board. Outcome: the live page and the Board draw from the kit, show all projects, every running job's progress and the big-task tree (T-4223), with no empty slot at any size
## Interpretation
the live page and the Board draw from the kit, show all projects, every running job's progress and the big-task tree (T-4223), with no empty slot at any size
This milestone is part of T-4236's Design: its own full plan (Design, Breakdown, Integration) is written when it starts: sampo big plan T-4328.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the live page and the Board draw from the kit, show all projects, every running job's progress and the big-task tree (T-4223), with no empty slot at any size
- [ ] every picture the modern live page shows (each Board panel and the Network view) is drawn from the panel kit; canvas painters and DOM lists show only in the opt-in Forge look — verify with `python3 plugin/tests/run.py test_live_offkit`
- [ ] every project on the machine is on the Board: a Projects picture of each, and in All mode each non-sensitive project's lanes, merges, loops, big tasks and jobs tagged and coloured by project, a sensitive one by name only — verify with `python3 plugin/tests/run.py test_live_all`
- [ ] every running job (a sampo verb, a trainer, a hand-registered background job) is on the Board with its progress, elapsed against typical and last line, and an ended one with its result — verify with `python3 plugin/tests/run.py test_boardspecs_jobs`
- [ ] the big-task tree (T-4223) of each open XL, HUGE and GIANT task is on the Board: children done of total, the wave, a mark per child — verify with `python3 plugin/tests/run.py test_boardspecs_work`
- [ ] no empty grid slot, no mostly empty picture, no cut title and no sideways scroll on the Board at phone, tablet, desktop and wide sizes in dark and light — verify with `python3 plugin/tests/run.py test_board_slots`
- [ ] docs/board.md names every panel, the kit kind that draws it and the snapshot fields it pictures — verify with `python3 plugin/tests/run.py test_board_docs`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the full plan: sampo big plan T-4328, then sampo big check T-4328  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T16:55:59Z created
- 2026-11-18T21:00:41Z slice: T-5027 Board part bigs (backend)
- 2026-11-18T21:00:43Z slice: T-5029 Board panel Big tasks (board.js; stay off T-3731/T-3739 lanes' panel hunks)
- 2026-11-19T05:04:38Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-11-19T06:11:25Z big expand: kitpart=T-5164, serve=T-5165, bigs=T-5166, jobs=T-5167, projects=T-5168, deck=T-5169, mount=T-5170, allmode=T-5171, motion=T-5172, net=T-5173, slots=T-5174, docs=T-5175, unpaint=T-5176, retire=T-5177
- 2026-11-19T06:22:44Z expanded by the milestone planner workflow: kitpart=T-5164 serve=T-5165 bigs=T-5166 jobs=T-5167 projects=T-5168 deck=T-5169 mount=T-5170 allmode=T-5171 motion=T-5172 net=T-5173 slots=T-5174 docs=T-5175 unpaint=T-5176 retire=T-5177; cross-milestone file clashes ordered T-4336 first (owns the measure registry), then by milestone number
- 2026-11-26T01:50:48Z batched into T-6732
## Follow-ups captured
## Design
note: finished, the modern live page (sampo watch --web) is the Board: every panel and the Network view draw a kit picture from real data, a Projects panel and All mode show every project, a Jobs panel shows every running job and its progress, a Big tasks panel shows the big-task tree (T-4223) of every open big task, and no size or theme leaves an empty slot
note: review 2026-11-18: the panel kit milestone T-4327 (which this one depends on) already maps the Board nine (its child k6: lanes, train, cpu, loop, library, models, sampo, state, tests) and Sessions, Asks, Ship and CI, Usage, Guard and the big-task tree (its child k7) to kit panels in plugin/lib/sampo/panelfeed.py, and says m2 mounts panelfeed.spec, never a copy; so this plan writes no specs of its own for those panels and takes the kinds T-4327 chose (the machine, flow and people children and the Lanes and Merge train half of work were dropped as duplicates of T-4327 k6 and k7)
interface: plugin/lib/sampo/boardkit.py: panels(snapshot, ctx=None, hidden=()) is the ordered list [{key, n, kind, title, what, accent, stat, foot, hash, span, view}]: one entry per panelfeed panel, keyed by the part it maps (lanes, train, cpu, loop, library, models, sampo, state, tests, sessions, asks, ship, usage, guard, bigs), then one per boardspecs panel, in board layout order when T-3739 is in; the key stays outside the kit panel (kit panels refuse extra fields: panelkit.py:196); a spec that raises or fails check_data gives the kit reason picture for that panel, logged, never a 500; it is the one entry list: the mod view.kit of T-4329 (its modkit child) reads it, never a copy
interface: plugin/lib/sampo/boardspecs/NAME.py (a package found by pkgutil, so a new file needs no registry edit; no shim or MASTER bullet each) holds only the panels the feed lacks: Jobs, Projects, Events, GPU, Closed today, Benchmarks, Moons funnel and the Network view; each exports PANELS, a list of {key, title, what, accent, kind, build, view}; build(snapshot, ctx) returns {data, stat, foot}, data passing panelkit.check_data for its kind; an empty snapshot gives a picture with its reason, never a blank; view is board (default) or net; a key the feed already maps is refused at discovery
interface: boardkit.svg(key, scheme, hash) draws the kind body only (panelkit.panel_svg nested, panelkit.theme from the Board board-tokens.json, the same theme helper T-5001 custompanels uses, never a second); cached by hash, LRU bounded; boardkit.project_accent(slug) is the one project colour (board.js PCOL order)
interface: snapshot.board.kit is that list, built with ctx machine (live.machine rows, their own cache) so Projects reads every registered project; GET /api/panel?key=K&scheme=dark|light&h=HASH (and hide=slugs in All mode) returns image/svg+xml with a long cache; an unknown key or stale hash is 404
interface: board.js mounts one panel per board.kit entry of view board, in order: its HTML chrome (numbered chip, title, accent label, foot) around the fetched svg, refetched only when the hash changes; SampoBoard.mountKit(el, entry) is exported for the Network view and for custom panels (T-5002, T-5003); the mount, update and boardModel calls live.js makes keep working
decision: motion is the kit SMIL (T-4327 k4 with the T-3736 helpers; the T-3734 data-p, data-drift and data-globe marks are retired there): the browser plays it, board.js pauses every mounted kit svg and seeks it to 0 (pauseAnimations, setCurrentTime) under Still, reduced motion and a hidden tab and plays it again after, and kit panels add no requestAnimationFrame work
decision: an svg is parsed as image/svg+xml and its script elements, on attributes and non-fragment hrefs are dropped before it enters the page (SMIL animate, animateMotion, animateTransform and mpath with fragment hrefs stay); the page CSP is unchanged
decision: kinds: the feed panels take the kinds T-4327 maps (lanes to cluster, merge train to funnel, cpu to load, the loop to brief, library to globe, models to arch, sampo to terminal, state to filetree, tests to tiles, sessions to orbit, asks to river, ship and CI to lanes, usage to tanks, guard to gate, big tasks to lanes); the panels added here: conveyor for Jobs, cluster for Projects, river for Events and Closed today, tanks for GPU and Benchmarks, funnel for Moons funnel, arch for the Network view
decision: big tasks: the feed big-task panel draws every open XL, HUGE and GIANT task (a lane each: a station per child marked by its state, the cart at done of total, its wave in the label), not only one tree; the bigs child widens panelfeed to that (criterion 5 keeps its test name test_boardspecs_work)
decision: one job list: live.jobs is the running-job list (sampo verbs, trainers, T-5031 hand-registered entries with their why, T-5034 fields); T-4329 jobsview adds queued work on top of it, never a second reader of the journal; the Jobs panel is the Board part of T-4108
decision: All mode: every item carries its project and its colour from project_accent; the chips hidden set reaches the server as hide= and is part of the hash
decision: the Forge look stays an opt-in theme with its scene and its Network painter (it has no Board: live.js:1776); in the modern theme the old deck, counters, charts, ticker and rail lists are hidden because each figure has a Board panel (Cards and UI cards: Library; Moons: Moons funnel; Closed today; Calls: Models and the Network view; At work: Lanes and Jobs; Spend today: Usage; Queue: Sampo; focus: The loop; GPU; Jobs; Benchmarks; ticker: Events; rail: Sessions and Projects), and the Board canvas painters the kit replaced are deleted
decision: cost: specs read only the snapshot already built and the cached machine rows (no new file reads), an svg renders only when a page asks for a new hash, and boardkit.panels on an oversized snapshot stays under 50 ms
decision: the grid packer starts from T-3739 fillRow (the last shown panel takes the rest of its row, which already replaces the nth-of-type rule of board.css:50) and also closes the holes a span leaves mid-grid when it does not fit the row it would start, for any panel count, span and hidden set; each panel height follows its kind aspect so the picture fills it
note: relied on: T-4327 (the kit: panelfeed k6 and k7, SMIL k4, kinds load, tiles and brief), T-3730 (All mode, done: live.py:561 snapshot_all), T-4223 (big status tree, done: bigview.py:99 _tree), T-5027 (board.bigs), T-5029 (Big tasks canvas panel, replaced here), T-3731 (Sessions, Asks, Ship and CI, Usage, Guard parts), T-3739 (layouts and fillRow), T-5034 (job rows: elapsed, typical, last line, result), T-5031 (hand-registered jobs), T-3736 (conveyor and the SMIL helpers)
note: waits outside this plan, per child: mount on T-5029, T-3731 and T-3739; motion on T-3736; bigs on T-5027; jobs on T-5034, T-5031 and T-3736; allmode on T-5027, T-5031 and T-5034; net on T-3019 and T-3130; slots on T-3739
note: live.py: T-3811 (a blocked lane) reworks its collector caches on trunk; serve and allmode keep to the Handler route, the board field, _slice and snapshot_all, out of _cached and _stale, so that rework rebases cleanly
## Breakdown
[kitpart] Board panel entries and pictures from the panel kit
type: FEATURE
tier: M
files: plugin/lib/sampo/boardkit.py, plugin/lib/fmboardkit.py, plugin/lib/sampo/boardspecs/__init__.py, plugin/lib/sampo/panelfeed.py, MASTER.md, docs/map/files-lib-6.md, plugin/tests/test_boardkit.py
covers: 2
criterion: boardkit.panels gives one entry per panelfeed panel keyed by its part and one per boardspecs panel, in order, each with a hash that changes only with its data; svg draws every entry kind body in dark and light; a raising or invalid spec gives only that panel its reason picture; a boardspecs key the feed already maps is refused; panels on an oversized snapshot stays under 50 ms; the kit feed tests stay green :: python3 plugin/tests/run.py test_boardkit test_panel_feed
step: failing tests in plugin/tests/test_boardkit.py over empty, typical and oversized fixture snapshots and a raising stub spec
step: boardkit.py with panels, svg, project_accent and the bounded cache; the boardspecs package with pkgutil discovery; panelfeed gains parts(snapshot), the (part, panel) pairs its spec() is made of, if it has none, so the key stays outside the kit panel
step: the fmboardkit shim, its MASTER bullet and its docs/map/files-lib-6.md line

[serve] The live server serves kit pictures
type: FEATURE
tier: S
files: plugin/lib/sampo/live.py, plugin/tests/test_live_panel.py
after: kitpart
covers: 2
criterion: the snapshot carries board.kit (Projects fed by the cached machine rows), GET /api/panel answers a panel svg as image/svg+xml by key, scheme and hash with a long cache and answers 404 to an unknown key or a stale hash, and a spec that raises leaves the rest of the snapshot whole :: python3 plugin/tests/run.py test_live_panel
step: failing tests with fixture snapshots and a server on 127.0.0.1; live.board adds kit from boardkit.panels with ctx machine; the Handler adds the /api/panel route; nothing in _cached or _stale changes

[mount] The Board mounts kit pictures
type: FEATURE
tier: M
files: plugin/web/live/board.js, plugin/tests/test_board_mount.py
after: serve
covers: 2
criterion: under node and in the headless page the Board draws one panel per board.kit entry in order with its chip, title, label and foot, fetches a picture only when its hash changes, drops scripts, on attributes and outside hrefs from it while SMIL with fragment hrefs stays, and keeps the canvas painter for a key with no entry :: python3 plugin/tests/run.py test_board_mount
step: board.js turns board.kit entries into panels, fetches by hash, sanitizes and inserts the svg, and exports SampoBoard.mountKit; the mount, update and boardModel calls live.js makes keep working; tests with a fixture snapshot and a stub /api/panel

[motion] Kit pictures hold still when motion is off
type: FEATURE
tier: S
files: plugin/web/live/board.js, plugin/tests/test_board_motion.py
after: mount
covers: 2
criterion: every kind boardkit renders moves only by the kit SMIL subset (no script, no CSS animation), and every mounted kit svg on the Board is paused at time 0 under Still, reduced motion and a hidden tab, plays again when they lift, and kit panels start no requestAnimationFrame of their own :: python3 plugin/tests/run.py test_board_motion
step: one hold function in board.js on the Still control, the reduced-motion query and visibilitychange; a test renders every kit kind through boardkit and lists any animation element outside the subset, and drives the hold under node with stub svgs

[bigs] The tree of every open big task on the Board
type: FEATURE
tier: S
files: plugin/lib/sampo/panelfeed.py, plugin/tests/test_panel_feed.py, plugin/tests/test_boardspecs_work.py
after: kitpart
covers: 5
criterion: from empty, typical and oversized snapshots (14 big tasks, 40 children each) the Big tasks entry of boardkit.panels draws a lane per open XL, HUGE and GIANT task with done of total, its wave and a mark per child in its state, keeps the newest and counts the rest, tags each by project in All mode, and an empty snapshot draws its reason; the feed tests stay green :: python3 plugin/tests/run.py test_boardspecs_work test_panel_feed
step: failing tests over board.bigs fixtures in the T-5027 shape; the panelfeed big-task mapping widened from one tree to every open big task, test_panel_feed updated to match

[jobs] Jobs: every running job and its progress as a kit picture
type: FEATURE
tier: M
files: plugin/lib/sampo/boardspecs/jobs.py, plugin/tests/test_boardspecs_jobs.py
after: kitpart
covers: 4
criterion: every job row (a sampo verb, a trainer, a hand-registered job with its why) rides the conveyor with done of total or elapsed against typical and its last line, an ended job shows its result while it is kept, 60 jobs stay bounded with a count of the rest, and no jobs draws its reason :: python3 plugin/tests/run.py test_boardspecs_jobs
step: a conveyor spec over the snapshot jobs rows (T-5034 fields, T-5031 registered jobs), tagged by project in All mode

[projects] Projects and Events as kit pictures
type: FEATURE
tier: S
files: plugin/lib/sampo/boardspecs/projects.py, plugin/tests/test_boardspecs_projects.py
after: kitpart
covers: 3
criterion: Projects draws a cluster per registered project from ctx machine with its focus task, stage and queue size and a sensitive one by name only, Events draws a river of the latest events, both pass panelkit.check_data from empty and 40-project snapshots :: python3 plugin/tests/run.py test_boardspecs_projects
step: specs over the machine rows (the live.machine shape) and the snapshot events

[deck] GPU, Closed today, Benchmarks and Moons funnel as kit pictures
type: FEATURE
tier: S
files: plugin/lib/sampo/boardspecs/deck.py, plugin/tests/test_boardspecs_deck.py
after: kitpart
covers: 2
criterion: GPU (tanks), Closed today (river), Benchmarks (tanks) and Moons funnel (funnel) pass panelkit.check_data from empty, typical and oversized snapshots and carry the figures the old deck, counters and charts showed :: python3 plugin/tests/run.py test_boardspecs_deck
step: specs over the snapshot gpu, closed_today, bench rows and moons funnel stats

[allmode] All mode carries the big tasks and jobs of every project
type: FEATURE
tier: M
files: plugin/lib/sampo/live.py, plugin/tests/test_live_all.py
after: serve
covers: 3, 4
criterion: an All snapshot carries board.bigs and the jobs of every non-sensitive project (hand-registered ones with their why), each tagged by project, a sensitive project only by name, and a board.kit drawn from the merged snapshot with the hidden chips in its hashes, within the All budget (other projects from the 10 s per-project cache) :: python3 plugin/tests/run.py test_live_all
step: _slice and snapshot_all gain bigs; jobs() adds the live hand-registered entries of the running journal with their why through the T-5031 reader (one job list); board.kit rebuilt from the merged snapshot with hide

[net] The Network view drawn from the kit
type: FEATURE
tier: M
files: plugin/lib/sampo/boardspecs/net.py, plugin/web/live/live.js, plugin/web/live/live.css, plugin/tests/test_live_net_kit.py
after: mount
covers: 2
criterion: in the modern theme the Network view shows one full-width arch picture (agents, tools and jobs, models, a packet per call) mounted by SampoBoard.mountKit in dark and light at desktop and phone, its calls still listed as text for screen readers, and the Forge look keeps its net painter :: python3 plugin/tests/run.py test_live_net_kit
step: a view net spec in boardspecs/net.py over the snapshot flows; live.js mounts it in place of the net canvas painter in the modern theme only

[slots] No empty slot at any size
type: FEATURE
tier: M
files: plugin/web/live/board.css, plugin/web/live/board.js, plugin/tests/test_board_slots.py
after: mount, motion
covers: 6
criterion: under node the packer leaves no hole for every panel count from 1 to 24 with spans 1 to 3 and any hidden set at 1, 2 and 3 columns; in the headless page at 360, 390, 700, 900, 1199, 1200, 1600 and 2560 px wide, dark and light, with 9, 17, 22 and 24 panels and a layout with spans and hidden panels, every grid row is full, each picture fills at least four fifths of its panel body, no title or id is cut without its full text in a title attribute, nothing overlaps and nothing scrolls sideways :: python3 plugin/tests/run.py test_board_slots
step: T-3739 fillRow grows into a packer that also closes the holes a span leaves mid-grid; panel heights from each kind aspect; the node and page tests over the size grid

[unpaint] The Board keeps no canvas painter the kit replaced
type: CLEAN
tier: M
files: plugin/web/live/board.js, plugin/tests/test_board.py
after: slots
covers: 2
criterion: with a board.kit entry for every panel the Board opens no canvas: the painters and model code of the nine Board panels, the five T-3731 panels and Big tasks are gone, the mount, update and boardModel calls live.js makes still work, and test_board checks its data and All mode cases against board.kit :: python3 plugin/tests/run.py test_board
step: delete the replaced painters and their model code in board.js (deletions are most of the diff); move the painter cases of test_board.py to the kit entries; a node test over a full board.kit counts canvases

[retire] Nothing in the modern live page is drawn outside the kit
type: FEATURE
tier: M
files: plugin/web/live/index.html, plugin/web/live/live.css, plugin/web/live/live.js, plugin/tests/test_live_offkit.py
after: unpaint, net, jobs, projects, deck, bigs
covers: 2
criterion: in the modern theme every visible picture at desktop and phone, dark and light, is a kit svg; a static check that runs without Chromium finds a modern-theme rule hiding each deck, counter, chart, ticker and rail element and names the Board panel that carries each figure they showed; the Forge look still draws its scene and its Network painter :: python3 plugin/tests/run.py test_live_offkit
step: hide the deck, counters, charts, ticker and rail lists in the modern theme and stop live.js filling them there; the figure to panel table in the test; a page test lists any visible canvas or list outside the kit

[docs] docs/board.md: every panel, its kit kind and its data
type: FEATURE
tier: S
files: docs/board.md, plugin/tests/test_board_docs.py
after: bigs, jobs, projects, deck, net, allmode
covers: 7
criterion: docs/board.md has a row per boardkit panel (the feed panels and the boardspecs panels) naming its kit kind and the snapshot fields it pictures, and says how All mode, the Network view and the Forge look draw :: python3 plugin/tests/run.py test_board_docs
step: rewrite the panel table from boardkit.panels; a test diffs the table against boardkit.panels on a fixture snapshot
## Integration
criterion: the modern live page draws only from the kit, shows every project, job and big-task tree, and fills every size and theme :: python3 plugin/tests/run.py test_boardkit test_live_panel test_board_mount test_board_motion test_boardspecs_work test_boardspecs_jobs test_boardspecs_projects test_boardspecs_deck test_live_all test_live_net_kit test_board_slots test_live_offkit test_board_docs
covers: 1
criterion: the live server, page, Board and kit feed suites stay green with every child in :: python3 plugin/tests/run.py test_live test_live_page test_board test_panel_feed test_panels
covers: 1
## Children
kitpart → T-5164  Board panel entries and pictures from the panel kit  (block 2d1ab724)
serve → T-5165  The live server serves kit pictures  (block e8cf881c)
bigs → T-5166  The tree of every open big task on the Board  (block f5e47dd3)
jobs → T-5167  Jobs: every running job and its progress as a kit picture  (block 04a68c68)
projects → T-5168  Projects and Events as kit pictures  (block 2903e492)
deck → T-5169  GPU, Closed today, Benchmarks and Moons funnel as kit pictu…  (block 0ccc9700)
mount → T-5170  The Board mounts kit pictures  (block 62363f0d)
allmode → T-5171  All mode carries the big tasks and jobs of every project  (block b06bac7b)
motion → T-5172  Kit pictures hold still when motion is off  (block 52e73fae)
net → T-5173  The Network view drawn from the kit  (block a68db8d7)
slots → T-5174  No empty slot at any size  (block 1a78c15b)
docs → T-5175  docs/board.md: every panel, its kit kind and its data  (block 6a012835)
unpaint → T-5176  The Board keeps no canvas painter the kit replaced  (block 3d10c657)
retire → T-5177  Nothing in the modern live page is drawn outside the kit  (block 270b64e7)
