---
id: T-6782
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/boardspecs/net.py, plugin/lib/sampo/boardspecs/projects.py, plugin/lib/sampo/live.py, plugin/tests/test_board_motion.py, plugin/tests/test_board_mount.py, plugin/tests/test_board_slots.py, plugin/tests/test_boardspecs_projects.py, plugin/tests/test_live_all.py, plugin/tests/test_live_net_kit.py, plugin/tests/test_live_offkit.py, plugin/tests/test_live_panel.py, plugin/web/live/board.css, plugin/web/live/board.js, plugin/web/live/index.html, plugin/web/live/live.css, plugin/web/live/live.js]
depends_on: [T-3019, T-3130, T-3731, T-3736, T-3739, T-5027, T-5029, T-5031, T-5034, T-5164, T-5166, T-5167, T-5169, T-5176]
source: user
created: 2026-11-26T01:51:14Z
updated: 2026-12-02T03:32:21Z
asked: derived
batch: [T-5165, T-5168, T-5170, T-5171, T-5172, T-5173, T-5174, T-5177]
---
# Batch: The live server serves kit pictures; Projects and Events as kit pictures; The Board mounts kit pictures; All mod…
## Raw request
> T-5165: Child serve of T-4328 (The live page and the Board): The live server serves kit pictures
> T-5168: Child projects of T-4328 (The live page and the Board): Projects and Events as kit pictures
> T-5170: Child mount of T-4328 (The live page and the Board): The Board mounts kit pictures
> T-5171: Child allmode of T-4328 (The live page and the Board): All mode carries the big tasks and jobs of every project
> T-5172: Child motion of T-4328 (The live page and the Board): Kit pictures hold still when motion is off
> T-5173: Child net of T-4328 (The live page and the Board): The Network view drawn from the kit
> T-5174: Child slots of T-4328 (The live page and the Board): No empty slot at any size
> T-5177: Child retire of T-4328 (The live page and the Board): Nothing in the modern live page is drawn outside the kit
## Interpretation
Reading 1: do T-5165, T-5168, T-5170, T-5171, T-5172, T-5173, T-5174, T-5177 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6782. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5165: the snapshot carries board.kit (Projects fed by the cached machine rows), GET /api/panel answers a panel svg as image/svg+xml by key, scheme and hash with a long cache and answers 404 to an unknown key or a stale hash, and a spec that raises leaves the rest of the snapshot whole — verify with `python3 plugin/tests/run.py test_live_panel`
- [ ] T-5168: Projects draws a cluster per registered project from ctx machine with its focus task, stage and queue size and a sensitive one by name only, Events draws a river of the latest events, both pass panelkit.check_data from empty and 40-project snapshots — verify with `python3 plugin/tests/run.py test_boardspecs_projects`
- [ ] T-5170: under node and in the headless page the Board draws one panel per board.kit entry in order with its chip, title, label and foot, fetches a picture only when its hash changes, drops scripts, on attributes and outside hrefs from it while SMIL with fragment hrefs stays, and keeps the canvas painter for a key with no entry — verify with `python3 plugin/tests/run.py test_board_mount`
- [ ] T-5171: an All snapshot carries board.bigs and the jobs of every non-sensitive project (hand-registered ones with their why), each tagged by project, a sensitive project only by name, and a board.kit drawn from the merged snapshot with the hidden chips in its hashes, within the All budget (other projects from the 10 s per-project cache) — verify with `python3 plugin/tests/run.py test_live_all`
- [ ] T-5172: every kind boardkit renders moves only by the kit SMIL subset (no script, no CSS animation), and every mounted kit svg on the Board is paused at time 0 under Still, reduced motion and a hidden tab, plays again when they lift, and kit panels start no requestAnimationFrame of their own — verify with `python3 plugin/tests/run.py test_board_motion`
- [ ] T-5173: in the modern theme the Network view shows one full-width arch picture (agents, tools and jobs, models, a packet per call) mounted by SampoBoard.mountKit in dark and light at desktop and phone, its calls still listed as text for screen readers, and the Forge look keeps its net painter — verify with `python3 plugin/tests/run.py test_live_net_kit`
- [ ] T-5174: under node the packer leaves no hole for every panel count from 1 to 24 with spans 1 to 3 and any hidden set at 1, 2 and 3 columns; in the headless page at 360, 390, 700, 900, 1199, 1200, 1600 and 2560 px wide, dark and light, with 9, 17, 22 and 24 panels and a layout with spans and hidden panels, every grid row is full, each picture fills at least four fifths of its panel body, no title or id is cut without its full text in a title attribute, nothing overlaps and nothing scrolls sideways — verify with `python3 plugin/tests/run.py test_board_slots`
- [ ] T-5177: in the modern theme every visible picture at desktop and phone, dark and light, is a kit svg; a static check that runs without Chromium finds a modern-theme rule hiding each deck, counter, chart, ticker and rail element and names the Board panel that carries each figure they showed; the Forge look still draws its scene and its Network painter — verify with `python3 plugin/tests/run.py test_live_offkit`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-5165: failing tests with fixture snapshots and a server on 127.0.0.1; live.board adds kit from boardkit.panels with ctx machine; the Handler adds the /api/panel route; nothing in _cached or _stale changes  <- CURRENT
2. [ ] T-5168: specs over the machine rows (the live.machine shape) and the snapshot events
3. [ ] T-5170: board.js turns board.kit entries into panels, fetches by hash, sanitizes and inserts the svg, and exports SampoBoard.mountKit; the mount, update and boardModel calls live.js makes keep working; tests with a fixture snapshot and a stub /api/panel
4. [ ] T-5171: _slice and snapshot_all gain bigs; jobs() adds the live hand-registered entries of the running journal with their why through the T-5031 reader (one job list); board.kit rebuilt from the merged snapshot with hide
5. [ ] T-5172: one hold function in board.js on the Still control, the reduced-motion query and visibilitychange; a test renders every kit kind through boardkit and lists any animation element outside the subset, and drives the hold under node with stub svgs
6. [ ] T-5173: a view net spec in boardspecs/net.py over the snapshot flows; live.js mounts it in place of the net canvas painter in the modern theme only
7. [ ] T-5174: T-3739 fillRow grows into a packer that also closes the holes a span leaves mid-grid; panel heights from each kind aspect; the node and page tests over the size grid
8. [ ] T-5177: hide the deck, counters, charts, ticker and rail lists in the modern theme and stop live.js filling them there; the figure to panel table in the test; a page test lists any visible canvas or list outside the kit
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:14Z created
## Follow-ups captured
- [ ] FIX: Board page save overwrites a CLI layout change: a stale page's whole-layout save (replace=True) writes the fields it loaded, so a sampo board layout set made after the page loaded is lost (board.py layout_set; live.py:1054). Fix: the page … (f-ea542c06 discovered) — whole text: audits/T-6782.finding-ea542c06.md
