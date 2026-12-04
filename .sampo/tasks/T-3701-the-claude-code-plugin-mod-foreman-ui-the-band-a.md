---
id: T-3701
type: FEATURE
tier: L
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-07T19:03:32Z
updated: 2026-11-18T08:39:22Z
rival_at: 2026-11-07T19:11:23Z
rival_split: true
base: ef69471faef8b3bf178ccd18af41cc54631eceb5
base_tree: b94d5940999818f47e5c17b28a8734a5a49c46ae
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-07T19:11:44Z
plan0_scope: []
lane_stop: merged 2026-11-08T22:21:37Z
lane_verified: d50c8b61a10af4662dd0738f86415f00b85cd9c6
verified: strong
unproven: [docs, infra, tui-unshot, ui-unshot]
---
# The Claude Code plugin mod (foreman-ui: the band above the prompt, the docked pane, the tool, agent and shell rows, toasts) in the Board look the user picked: numbered neon chips per section, UPPERCASE 'NAME · what it does' titles with an accent label, corner brackets, the Board kit's palette as the default (board-tokens.json, one source of truth), sections that draw mechanisms (lanes in flight, the merge train, CPU against the goal, checks as cells) from the view model
## Raw request
> The Claude Code plugin mod (foreman-ui: the band above the prompt, the docked pane, the tool, agent and shell rows, toasts) in the Board look the user picked: numbered neon chips per section, UPPERCASE 'NAME · what it does' titles with an accent label, corner brackets, the Board kit's palette as the default (board-tokens.json, one source of truth), sections that draw mechanisms (lanes in flight, the merge train, CPU against the goal, checks as cells) from the view model
## Interpretation
The user (2026-11-07): "and can you make the CC plugin mod UI also have CC match the look of it too", "it" being the live page Board (T-3659), then "will the restyle have the graphs/visualisations in the terminal UI?" (yes).
Reading 1 (chosen): mods/foreman-ui takes the Board look in full: the board palette (board-tokens.json, one source of truth) as the default; every pane section a Board panel (numbered chip, UPPERCASE "NAME · what it does", right accent label, corner brackets, dim footer caption with a stat), each drawing a real graphic of a Sampo mechanism on the terminal (Raster cells; text twins elsewhere): LANES as node clusters with links, MERGE as flows from waiting lanes into the build, CPU as a stacked histogram against the dashed goal, CHECKS as cells, QUEUE as a table with status pills, SESSIONS, HISTORY with an area sparkline; the band above the prompt as one dense chip-and-pills line with a tiny meter; the chat tool, agent and shell rows with an accent chip per kind. CPU: animate only while work runs, no new timers.
Reading 2 (ruled out): only the colours, the Board palette on the existing pane. Ruled out: the user then asked for the graphs and visualisations in the terminal, and the brief names the chips, titles, brackets and mechanisms.
## Assumptions (confidence)
## Acceptance criteria
- [x] the board palette comes from board-tokens.json (generated, drift-tested) and is the default; cb, riso, custom and forge keep every colour — verify with `claude plugin test mods/foreman-ui`
- [x] each pane section is a Board panel (chip, UPPERCASE title, accent label, brackets, footer) drawing its mechanism as a terminal graphic with a text twin: lanes, merge, cpu, checks, queue, sessions, history — verify with `claude plugin test mods/foreman-ui`
- [x] the band is one chip-and-pills line with a meter; tool, agent and shell rows carry an accent chip per kind — verify with `claude plugin test mods/foreman-ui`
- [x] the view carries the Sampo sessions CPU from state/cpu.json, cheap and cached, no new subprocess — verify with `python3 plugin/tests/run.py test_ui test_board_surfaces`
- [x] layouts fit every pane size, hostile text stays clean, goldens updated on purpose; render cost and view build time measured before and after — verify with `claude plugin test mods/foreman-ui`
## Non-goals
## Approach (options → choice → why)
1) Re-skin in place: the pane keeps its layout engine (kit.layout: a titled section costs 1 row plus the gap row); the titled divider becomes the Board header (chip, title, rule, label, corner brackets) and the gap row becomes the footer under the panel (caption, stat), so row budgets hold; new panels (lanes, merge, cpu, checks) are pure cell functions in kit.ts (a braille canvas for nodes, links and curves; block columns for bars) with text twins. The palette is generated (hooks/board-palette.ts from plugin/web/live/board-tokens.json, a drift test). Likely: most of the 181 tests hold, a handful change on purpose (band words become pills, the section row count, forge named forge). Fails if extra panels starve the task on a short dock (layout drops the least important first; pane-sweep checks).
2) A second pane component (board.tsx) beside the classic one behind a look option. Likely: clean new code, but two panes to test and keep in sync, and the user asked the look to change, not for a setting. Fails if a fix lands in one pane only.
3) Use what exists: the mod already has Raster cell kit (progressCells, laneCells, ganttCells, tankCells, sparkCells, ruleCells), sectionHead for chat rows, the user-config palette switch, pane_replay and shot.py for images; T-3659 has board-tokens.json and board.js drawers. Reused by 1): new drawings join kit.ts beside those; the tokens are read, not copied by hand. Fails alone: none of it draws chips, pills, clusters or flows.
4) Do less: palette and chrome only, no new graphics. Fails: the user asked for the graphs in the terminal.
Choice 1 (80%): one pane, one layout, the same tests; graphics are pure functions that test cheaply. CPU: the cpu field comes from state/cpu.json (one small file read inside the cached view, no subprocess); static rasters draw once per poll; only the existing moving ones join the blit while work runs.
## Risks and rollback
- Test churn hides a regression: each changed assertion changes on purpose and is named in the commit; pane-sweep, hostile text and the golden guard the rest.
- Row budget on short docks: new panels sit low in layout priority and drop first; pane-sweep 30-200 x 8-60.
- Render cost grows with more Rasters: measured before/after with a render-cost test on one view (ms per mount) and the view build time; budget +30% per mount at most.
- Palette: cb, riso and a saved custom palette keep every colour (baseline tests); the old default stays as forge.
Rollback: revert the branch commits, or set the palette option to forge for the old colours.
Blast radius (sampo graph blast): unknown, no co-change history for plugin/web/live/board-tokens.json.
## Execution prompt
## Steps
1. [x] measure before: render cost test and view build time
2. [x] board palette generated from the tokens, the default (test first)
3. [x] panel chrome: chip, title, label, brackets, footer (test first)
4. [x] mechanism graphics: lanes, merge, cpu, checks, queue pills, history sparkline (test first)
5. [x] view: cpu field from state/cpu.json (test first)
6. [x] band pills and chat row chips (test first)
7. [x] visual QA, 3 rounds against board-1600-dark.png; goldens; measure after
## Resume here
<!-- auto -->
- 2026-11-07T23:34:15Z steps 7/7 done
- git: worktree-agent-ac01d1d843c745a02; 0 uncommitted
- touched since last checkpoint: .fm-scratch/tests-board.tsx, .fm-scratch/splice-tests2.py, mods/foreman-ui/tests/replay.test.tsx, .fm-scratch/fix-caps.py, .fm-scratch/sessions-section.ts, .fm-scratch/fix-qa1.py, .fm-scratch/qa2.py, .fm-scratch/fix-qa2.py, mods/foreman-ui/hooks/rows.tsx, .fm-scratch/fix-sampo.py, mods/foreman-ui/hooks/canvas.ts, mods/foreman-ui/tests/fixtures/board-busy.ts, mods/foreman-ui/tests/fixtures/board-task.ts, mods/foreman-ui/tests/pane-hostile.test.tsx, mods/foreman-ui/tests/pictures.test.tsx
## Docs impact
mods/foreman-ui/README.md, docs/board.md and README.md describe the Board pane's ten panels and the look option
## Verification evidence
- (step 1) `python3 /tmp/claude-1000/-home-~--claude-foreman/46d2c60e-5e7f-5a7c-8611-d13c130ac8c2/scratchpad/t3701/onetest.py mods/foreman-ui render-cost.test.tsx` → exit 0 · 0 fail / Ran 1 test across 1 file. [0.95s] [ran] [tree 60448e70bea4] [world 2f1906870a] (2026-11-07T19:13:39Z)
- (step 2) `python3 plugin/tests/../../mods/foreman-ui/tools/board_palette.py --check` → exit 0 · board palette: matches the tokens [ran] [tree 6e91bf7dc12a] [world 2f1906870a] (2026-11-07T19:17:08Z)
- (step 3) `python3 /tmp/claude-1000/-home-~--claude-foreman/46d2c60e-5e7f-5a7c-8611-d13c130ac8c2/scratchpad/t3701/onetest.py mods/foreman-ui board.test.tsx` → exit 0 · 0 fail / Ran 10 tests across 1 file. [1.76s] [ran] [tree 38bcbb6d3ae1] [world 2f1906870a] (2026-11-07T19:40:42Z)
- (step 4) `python3 /tmp/claude-1000/-home-~--claude-foreman/46d2c60e-5e7f-5a7c-8611-d13c130ac8c2/scratchpad/t3701/onetest.py mods/foreman-ui board.test.tsx pane-sweep.test.tsx pane-hostile.test.tsx` → exit 0 · 0 fail / Ran 20 tests across 3 files. [3.32s] [ran] [tree 38bcbb6d3ae1] [world 2f1906870a] (2026-11-07T19:40:46Z)
- (step 5) `python3 -m unittest -q plugin/tests/test_ui.py` → ✗ exit 1 (never ran: the test module test_ui couldn't import) · Ran 1 test in 0.000s / FAILED (errors=1) [ran] [tree 38bcbb6d3ae1] [world 2f1906870a] (2026-11-07T19:40:47Z)
- (step 5) `cd plugin/tests && python3 -m unittest -q test_ui test_board_surfaces` → exit 0 · Ran 32 tests in 38.613s / OK [ran] [tree 38bcbb6d3ae1] [world 2f1906870a] (2026-11-07T19:41:29Z)
- (step 6) `python3 /tmp/claude-1000/-home-~--claude-foreman/46d2c60e-5e7f-5a7c-8611-d13c130ac8c2/scratchpad/t3701/onetest.py mods/foreman-ui board.test.tsx` → exit 0 · 0 fail / Ran 13 tests across 1 file. [2.23s] [ran] [tree 580732584950] [world 2f1906870a] (2026-11-07T19:47:14Z)
- (step 7) `claude plugin test mods/foreman-ui` → exit 0 · 0 fail / Ran 197 tests across 8 files. [20.57s] [ran] [tree 8b70b2ddbf34] [world 2f1906870a] (2026-11-07T20:04:22Z)
- (step 7) `claude plugin test mods/foreman-ui` → exit 0 · 0 fail / Ran 209 tests across 9 files. [30.33s] [ran] [tree 6886ac2e28c9] [world 2f1906870a] (2026-11-07T21:55:33Z)
- (step 5) `cd plugin/tests && python3 -m unittest -q test_ui test_board_surfaces` → exit 0 · Ran 34 tests in 14.669s / OK [ran] [tree 6886ac2e28c9] [world 2f1906870a] (2026-11-07T21:55:48Z)
- (step 7) `claude plugin test mods/foreman-ui` → exit 0 · 0 fail / Ran 210 tests across 9 files. [36.37s] [ran] [tree d68c9fb8a222] [world 2f1906870a] (2026-11-07T22:34:40Z)
- (step 5) `cd plugin/tests && python3 -m unittest -q test_ui test_board_surfaces` → exit 0 · Ran 35 tests in 26.501s / OK [ran] [tree d68c9fb8a222] [world 2f1906870a] (2026-11-07T22:35:07Z)
- (audit design) `checked rework3 wide, narrow and tall shots against the reference and the web Board: nine picture panels in a 2-column grid, braille dot clouds and flows, the loop in words, globe, Sankey, terminal + table, tree + doc card, test cells; the merge gate's edge is still half-block and names cut at 41 columns (noted for a follow-up)` → no issues [tree 673f04ab6c3f] (2026-11-07T22:36:01Z)
- (audit self) `read the report: 210 mod and 175 Python tests pass, render 6.5 ms for nine, frame 1.4 ms of 2, slow reads behind a 30 s cache file` → no issues [tree 673f04ab6c3f] (2026-11-07T22:36:02Z)
- (step 7) `claude plugin test mods/foreman-ui` → exit 0 · 0 fail / Ran 214 tests across 9 files. [34.08s] [ran] [tree 7279247a0506] [world 3c28630d6b] (2026-11-07T23:31:05Z)
- (step 5) `cd plugin/tests && python3 -m unittest -q test_ui test_board_surfaces test_bus` → exit 0 · Ran 63 tests in 28.221s / OK [ran] [tree 7279247a0506] [world 3c28630d6b] (2026-11-07T23:31:34Z)
- (ac 4) `nice -n 10 python3 plugin/tests/run.py test_ui test_board_surfaces` → exit 0 · Ran 36 tests in 5.3s (29 jobs, 16 at a time; slowest: UiView.test_the_board_panels_read_a_cache_a_detached_run_refreshes 3s, BoardSurfaces 2s, UiView.test_the_view_carries_budget_bench_research_and_th [ran] [tree 32b7ba4f9481] [world 3c28630d6b] (2026-11-08T03:38:35Z)
- (audit self) `merged foreman/build (5 conflicts in the pane mod against T-3707's sampo-ui rename and T-3752's /fm-risk, resolved by a helper in a scratch tree as f3515d8, fast-forwarded into the lane); claude plugin test mods/foreman-ui 215 pass, test_ui and test_board_surfaces green; criterion 4 now runs through run.py` → no issues [tree 2c45c4b1edf5] (2026-11-08T03:51:14Z)
- (audit intent) `the pane's Board page with the merge train's gate as the web's funnel, under the sampo-ui name` → no issues [tree 2c45c4b1edf5] (2026-11-08T03:51:14Z)
- (audit design) `merged onto foreman/build 5498b806b in a scratch worktree; read the round-7 log and its 10-panel Board grid shots` → test_rename_scan and test_settings (the two that parked it at 06:09Z) pass on the merge: 171 tests OK [tree 80d75d57d800] (2026-11-08T19:35:35Z)
- (audit design) `merged onto foreman/build 5498b806b; read the round-7 log and its 10-panel Board grid shots` → test_rename_scan and test_settings (the two that parked it at 06:09Z) pass on the merge: 171 tests OK [tree 804e172a315c] (2026-11-08T19:35:47Z)
- (audit intent) `main-thread review of the merged diff d50c8b61a (34 files) plus claude plugin test mods/foreman-ui on the merged tree (215 pass) and the rework4 screenshots` → matches the ask: the pane is the Board's 10 numbered panels in a grid (lanes, merge train, CPU, the loop, library, models, Sampo, state, sessions, tests), the band one chip-and-pills line, rows with an accent chip per kind; no findings [tree e6664845a42c] (2026-11-08T22:28:12Z)
- (audit adversary) `main-thread review of the merged diff d50c8b61a (34 files) plus claude plugin test mods/foreman-ui on the merged tree (215 pass) and the rework4 screenshots` → no findings: panel text goes through the kit's sanitiser (pane-hostile tests pass); the board cache is read with type checks; the refresh is spawned with an argument list, no shell, detached and niced; cpu.series validates every sample; the security-sensitive paths the close named (install.sh, plugin/evals) were never in the merged diff, they came from touch records of another worktree [tree e6664845a42c] (2026-11-08T22:28:12Z)
- (audit edge) `main-thread review of the merged diff d50c8b61a (34 files) plus claude plugin test mods/foreman-ui on the merged tree (215 pass) and the rework4 screenshots` → no findings: FOREMAN_NO_BACKGROUND stops the refresh spawn; a missing or corrupt cache answers with an empty dict; a crashed refresh's .building mark ages out after 30 s; no samples gives a None CPU series the panel draws empty [tree e6664845a42c] (2026-11-08T22:28:13Z)
- (audit operator) `main-thread review of the merged diff d50c8b61a (34 files) plus claude plugin test mods/foreman-ui on the merged tree (215 pass) and the rework4 screenshots` → no findings: one niced refresh per project at most every 30 s (measured 1.4 s wall, 0.2 s CPU with the 10-minute counts cached; about 8 s when they are read again), never on the 2 s poll; nothing installed or enabled [tree e6664845a42c] (2026-11-08T22:28:13Z)
- (audit maintainer) `main-thread review of the merged diff d50c8b61a (34 files) plus claude plugin test mods/foreman-ui on the merged tree (215 pass) and the rework4 screenshots` → one nit, not blocking: watch.py's parked count is a 150-character lambda line; tests cover the board, pictures, render cost and the view [tree e6664845a42c] (2026-11-08T22:28:13Z)
- `python3 plugin/tests/run.py test_board test_bus test_ui` → ✗ exit 1 · Ran 162 tests in 88.9s (35 jobs, 16 at a time; slowest: UiView 11s, BoardVerbs 8s, BoardPostureBench 8s; cpu 56.1 s) / FAILED (7 classes: test_ui.UiView, test_bus.Lease, test_board_verbs.BoardVerbs, t (start tree + this task's tests) [ran] [tree 387490d7c2e7] [world 3c28630d6b] (2026-11-09T09:59:22Z)
- `python3 plugin/tests/run.py test_board test_bus test_ui` → exit 0 · Ran 118 tests in 95.5s (33 jobs, 16 at a time; slowest: UiView 15s, BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home 5s, BoardExport.test_lessons_export_one_rule_file_per_task_sc [ran] [tree 387490d7c2e7] [world 3c28630d6b] (2026-11-09T09:59:22Z)
- (ac 1) `claude plugin test mods/foreman-ui` → exit 0 · 0 fail / Ran 216 tests across 9 files. [16.30s] [ran] [tree 8c4999a9e1a3] [world 3c28630d6b] (2026-11-09T17:42:25Z)
- (ac 2) `claude plugin test mods/foreman-ui` → exit 0 · 0 fail / Ran 216 tests across 9 files. [16.30s] [ran] [tree 8c4999a9e1a3] [world 3c28630d6b] (2026-11-09T17:42:25Z)
- (ac 3) `claude plugin test mods/foreman-ui` → exit 0 · 0 fail / Ran 216 tests across 9 files. [16.30s] [ran] [tree 8c4999a9e1a3] [world 3c28630d6b] (2026-11-09T17:42:25Z)
- (ac 4) `python3 plugin/tests/run.py test_ui test_board_surfaces` → exit 0 · Ran 0 tests in 1.9s (0 jobs, 16 at a time; slowest: ; cpu 1.8 s); 121 more green in the cache / OK [ran] [tree 8c4999a9e1a3] [world 3c28630d6b] (2026-11-09T17:42:25Z)
- (ac 5) `claude plugin test mods/foreman-ui` → exit 0 · 0 fail / Ran 216 tests across 9 files. [16.30s] [ran] [tree 8c4999a9e1a3] [world 3c28630d6b] (2026-11-09T17:42:25Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a6b822b21)` → as recorded before the merge, after lane tip a6b822b21 [tree 8c4999a9e1a3] (2026-11-09T17:42:25Z)
- (audit design) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a6b822b21)` → as recorded before the merge, after lane tip a6b822b21 [tree 8c4999a9e1a3] (2026-11-09T17:42:25Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a6b822b21)` → as recorded before the merge, after lane tip a6b822b21 [tree 8c4999a9e1a3] (2026-11-09T17:42:25Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a6b822b21)` → as recorded before the merge, after lane tip a6b822b21 [tree 8c4999a9e1a3] (2026-11-09T17:42:25Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a6b822b21)` → as recorded before the merge, after lane tip a6b822b21 [tree 8c4999a9e1a3] (2026-11-09T17:42:25Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a6b822b21)` → as recorded before the merge, after lane tip a6b822b21 [tree 8c4999a9e1a3] (2026-11-09T17:42:25Z)
## Log
- 2026-11-07T19:03:32Z created
- 2026-11-07T19:11:35Z set approved=True
- 2026-11-07T19:11:44Z focused
- 2026-11-07T19:11:44Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-07T19:13:40Z before: render cost pane 24.6-28.7 ms, band 3.0-6.8 ms (median of 12 mounts, board-busy fixture, 90x60 pane, 120-col band); view build 281 ms in-process median, sampo ui --json uncached 345 ms
- 2026-11-07T20:04:28Z after: render cost (lower quartile of 30 mounts, best of 5 alternating runs on a loaded host) busy view pane 11.6 -> 14.5 ms (4 more panels; medians 21.2 -> 18.0), golden view 9.2 -> 9.2 ms, band 2.3 -> 2.5 ms; view build 281.5 -> 285.7 ms in-process median (cpu.series 0.11 ms). Images: scratchpad t3701/img final-wide.png final-narrow.png final-tall.png final-band-wide.png r5-band-narrow.png; before-band.png is the old look. Skipped a wide sampo check --affected until T-3696 lands (CPU).
- 2026-11-07T20:04:58Z close fields from the general-purpose's report: changelog, title, lesson, numbers
- 2026-11-07T20:28:50Z steer: the pane looks crowded and has no real visualizations like the reference, only graphs and lists. Rework: fewer, bigger panels, each one a pictorial mechanism drawn in Raster pixels (half-block/braille), e.g. the merge funnel with flowing packets, a lane constellation, a brief-to-commit diagram. Held from landing until then.
- 2026-11-07T21:55:53Z rework (user: 'crowded, no actual visualizations'): board page = slim head + at most 2 pixel heroes by state (MERGE funnel+gate+packets, LANES clusters, TASK page->changes, MODELS sankey, CPU core map), p toggles details. hooks/canvas.ts half-block canvas. View fields: train (lock probe + ledger), lane files (leases), flows (calls/spend logs, no live import). Render cost lower quartile before->after: busy pane 10.3->4.2 ms, golden 7.0->2.9, band 2.2->2.7; cold picture 2.1-3.6 ms; packet frame ~1.0 ms (<2); view build median 361->350 ms (noise; flows 0.3 ms). QA r1-r3 (230x62, 160x60): .fm-scratch/img/rework-{busy,task,models,narrow-busy,narrow-task,narrow-models}.png. LIBRARY globe not ported (library stats are the slow 30 s card/moon read).
- 2026-11-07T22:02:15Z steer: the user wants all 9 Board panels in the pane, not 2: 'theres only 2, instead of all 9'. All nine as pictures in a grid by pane width (3/2/1 columns), relevant first, scroll on short docks
- 2026-11-07T22:35:14Z rework 2+3 (user: 'only 2, instead of all 9'; never pixelated): board page = slim head + all nine Board panels (LANES, MERGE TRAIN, CPU, THE LOOP, LIBRARY, MODELS, SAMPO, STATE, TESTS) in a 3/2/1-column grid (>=200/>=84 cols), Board chrome, fixed picture height 12-20, short docks scroll with relevant panels first, off-screen panels draw no picture. Braille fine layer (2x4 dots, brightest dot colours a cell) for clouds, hairlines, globe, trend; half blocks keep fills. LOOP in words (YOU ASKED card >>> brief with [x]/[ ] and steps, stage words). CPU 4x4 tiles + 30-min trend vs goal. View: active.words, board from cache/board.json (detached fm ui --board-cache, <=1 per 30 s, niced; card/moon totals 8 s so kept 10 min). Dock request 76->104. Render cost lower quartile best of 3 (first pass / two heroes / nine): busy pane 10.8/4.4/7.3 ms, all nine drawn (104x120) 11.8/3.2/6.5, golden 8.0/3.2/6.5, band ~2.5; frame 1.4 ms lq; view build median 397->428 ms (loaded host). Shots: .fm-scratch/img/rework3-{wide,narrow,tall}.png and *-vs-web.png.
- 2026-11-07T23:31:39Z rework 4 (user: '10 panels so there isnt an empty one', 'the top looks weird/bad', 'I shouldnt even need to say stuff like that'): SESSIONS panel (every live session orbiting the machine: context ring gauge in project colour, task pill, model; idle dim; fleet rows carry model); gridRows: a short last row widens, no empty slot at 9/10/11 x 1/2/3 cols; top bar in panel chrome (SAMPO chip, project, counts bright/dim, NOW strip, amber callout with key caps a/s); footer key caps (hotkey Buttons kept 0 wide so the host's 'p:' never shows); whole words or none in pills/lane boxes; footers fit whole. Render cost lq best of 3 at load ~50 (first/heroes/ten): busy 13.6/5.4/11.1 ms, all drawn 17.3/4.8/9.8, golden 10.0/3.6/8.2. Shots: .fm-scratch/img/rework4-{wide,narrow,tall,quiet,wide-forge,wide-cb,narrow-riso}.png, rework4-*-vs-web.png.
- 2026-11-08T00:08:36Z round 5: STATE tree as wide as its names with times, card titled decisions.md + date; MERGE TRAIN in the web's shape (lane boxes with titles, gate · running, foreman/build · N landed · 24 h, ✓ ID HH:MM list from train.landed_at); TESTS tiles fill the panel, idle in the legend; LANES hubs with named file leaves, level dotted link for a shared file; CPU by kind from cache/board.json (board.cpu_tick every=0, two reads a second apart, a row a minute for 30 min), big figure, stacked bars; SAMPO '+N more' row; web subtitles when whole; key caps proven live (shot harness: ctrl+x tab, p turned the page, a toasted approved via the stub fm). Mod 214/214, Python 204 OK; sampo check --affected skipped until T-3696 lands
- 2026-11-08T00:22:00Z round 6: MERGE gate as a wide pixel funnel (outline gold, darker fill, ~as wide as tall), label clear of lane boxes; mod 214/214; shots rework6-wide/narrow/tall/quiet
- 2026-11-08T03:38:07Z criterion 4 verify: `python3 -m unittest -q test_ui test_board_surfaces` → `python3 plugin/tests/run.py test_ui test_board_surfaces`
- 2026-11-08T03:40:01Z focused
- 2026-11-08T03:40:27Z focused
- 2026-11-08T05:01:39Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 364 affected test module(s), failing test_rename_scan.RenameScan, test_settings.Schema; blamed: the failure output names mods/foreman-ui/hooks/register.tsx
    ======================================================================
    FAIL: test_user_visible_foreman_only_goes_down (test_rename_scan.RenameScan.test_user_visible_foreman_only_goes_down)
    ----------------------------------------------------------------------
    Traceback (most recent call last):
      File "/tmp/sampo-train-8dje60lj/plugin/tests/test_rename_scan.py", line 173, in test_user_visible_foreman_only_goes_down
        self.assertLessEqual(len(rows), BASELINE, f"{len(rows)} lines still say Foreman (baseline {BASELINE}); "
        ~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
                                                  f"first: {rows[:3]}")
                                                  ^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 17 not less than or equal to 16 : 17 lines still say Foreman (baseline 16); first: [('mods/foreman-ui/hooks/register.tsx', 'const m = why?.match(/^(?:\\S+ hook error: )?(?:Foreman|Sampo|Ward)(?: guard)?:\\s*([\\s\\S]*)/) // a re'), ('mods/foreman-ui/hooks/register.tsx', "return r.decision === 'ask' && r.hook === 'PreToolUse' && /^(?:Foreman|Sampo) asks /.test(r.reason ?"), ('mods/foreman-ui/hooks/register.tsx', '// T-0143: the working line is Sampo\'s (\'get rid of … the "Seasoning" thing … and have it be a forem')]
    
    ----------------------------------------------------------------------
    Ran 11 tests in 10.786s
    
    FAILED (failures=1)
- 2026-11-08T05:58:21Z round 7: merged foreman/build (0 behind); palette back to the shared default/cb/riso, Board-or-forge is the mod's own look option; rename scan: KEPT the FOREMAN/BUILD label and the guard regex's new form (14 rows, baseline 16 unchanged); test_rename_scan + test_settings OK, criteria 449 OK, mod 215/215
- 2026-11-08T06:09:33Z land: parked: its merge turns the gates red: python3 plugin/tests/run.py on 364 affected test module(s), failing test_rename_scan.RenameScan, test_settings.Schema; blamed: the failure output names mods/foreman-ui/hooks/register.tsx
    ======================================================================
    FA…
- 2026-11-08T20:14:40Z merged worktree-agent-ac01d1d843c745a02 in merge train
- 2026-11-08T22:21:37Z merged worktree-agent-ac01d1d843c745a02 in merge train
- 2026-11-08T22:21:43Z land: close refused: T-3701 not finished, nothing ran:; audit missing: --lens 'intent: <result>'; audit missing: --lens 'adversary: <result>'; audit missing: --lens 'edge: <result>'; audit missing: --lens 'operator: <result>'; audit missing: --lens 'maintainer: <result>'; audit missing: adversary (security-sensitive: .fm-scratch/sessions-section.ts, install.sh, plugin/evals/guard-force-push/prompt.md, plugin/evals/gu… @ ae2d624d5120 a6b822b21
- 2026-11-08T22:35:15Z verified: the full suite is green on fc2569741, which contains d50c8b61a
- 2026-11-08T23:51:43Z land: close refused: T-3701 not finished, nothing ran:; capability miss: `helpers` (ran `python3 -m unittest -q plugin/tests/test_ui.py`) is unresolved; find it (fm which "helpers"), or build and test it (fm new tool NAME), then run the command green with fm task evidence T-3701 --step N --run '<the command>' (or queue the grant, fm ask T-3701 plugin, with a fallback step that passes); only a later passing run closes… @ 1e06c930ea0f a6b822b21
- 2026-11-09T09:22:20Z land: close refused: T-3701 not finished, nothing ran:; plugin/lib/sampo/louhi.py is listed in .fmproved: no red→green proof: sampo task prove T-3701 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3701 --run "<test cmd>", both times), or say why there is none (sampo task set T-3701 --section "Regression test… @ 1e06c930ea0f a6b822b21
- 2026-11-09T15:41:30Z land: close refused: T-3701: the newest full sampo check on this tree failed (fm doctor): fix it and run sampo check again before closing; its lane is kept @ bd9775dfb082 a6b822b21
- 2026-11-09T17:45:08Z done
- 2026-11-09T17:45:11Z committed 6299bb02d (1 file)
- 2026-11-18T08:39:22Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ac01d1d843c745a02
## Follow-ups captured
## Build vs reuse
Reuses: kit.ts Raster cells (cells, mix, progressCells, ruleCells, sparkCells, laneCells, ganttCells, tankCells), kit.layout for row budgets, rows.tsx sectionHead for chat rows, the palette option and setPalette, tools/pane_replay.py and tools/shot.py render() for images, plugin/web/live/board-tokens.json (T-3659) for colours, sampo.cpu state/cpu.json samples for CPU. New: a braille canvas (dots, lines, curves) in kit.ts, since nothing draws node clusters or flows on the terminal.
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Restyle the existing foreman-ui mod (likeliest):** keep the mod's structure (band, docked pane, tool/agent/shell rows, toasts) and re-skin it to the Board look, with colors read from a single `board-tokens.json`. Sections that draw mechanisms (lanes, merge train, CPU vs goal, check cells) are new…
- **Theme system with Board as the default:** build a theme layer where Board is only the default palette, and users can swap or override tokens. This reads "default" as selectable, not fixed.
- **Design-only deliverable:** produce a Board kit mockup or spec under `design/` (like `design/site/12-forge-illustrated/index.html`) and leave the live mod unchanged. This is unlikely, since the request names the plugin mod and its surfaces.
- **View-model extension:** the mechanisms need data the view model lacks (merge train state, CPU against goal), so the real work is in `plugin/lib/` producers, with the UI as a thin layer on top.
Approaches:
- **Token-first, then primitives:** create `board-tokens.json` and a loader that exposes the palette. Then build shared primitives (numbered neon chip, UPPERCASE `NAME · what it does` title with accent label, corner-bracket frame). Port each surface (band, pane, rows, toasts) onto those primitives, s…
- **Section renderers keyed by view-model slice:** one pure function per mechanism (lanes in flight, merge train, CPU vs goal, check cells) taking its slice of the view model and returning cells or glyphs. Section numbering comes from render order, not hardcoded.
- **Gate on the plugin's own checks:** run `claude plugin test mods/foreman-ui` and `python3 plugin/tests/bench_hooks.py --runs 20` after the port, and add golden-frame snapshots of each surface to `foreman-ui.test.tsx`.
- **Audit the view model first:** before drawing anything, diff the fields the four mechanisms need against what `plugin/lib/` already emits. Add any missing fields on the producer side, then render.
Failure modes:
- **Token drift:** a hardcoded color survives in a toast or row component, or the tokens file is copied into the mod instead of being the one source. The Board palette then diverges from `board-tokens.json`, which breaks the "one source of truth" requirement.
- **Narrow terminal wrapping:** corner brackets, chips, and long UPPERCASE titles overflow in the band above the prompt and in the docked pane. Width math that ignores ANSI codes or wide glyphs misaligns the frames.
- **Mechanism sections on empty or partial data:** with zero lanes, an empty merge train, or no CPU goal set, the renderers divide by zero or draw misleading cells. They need a defined empty state per section.
- **Hook latency regression:** richer rendering or token loading on each refresh pushes past the `bench_hooks.py` budget, since the band redraws on hook events. Reading the tokens JSON from disk each time is the likely cause.
## Dissent
- [x] rival reading: **Theme system with Board as the default:** build a theme layer where Board is only the default palette, and users can swap or override tokens. This reads "default" as selectable, not fixed. — answered: adopted: Board is the default; forge, cb, riso and a saved custom palette stay selectable (the palette option)
- [x] rival reading: **Design-only deliverable:** produce a Board kit mockup or spec under `design/` (like `design/site/12-forge-illustrated/index.html`) and leave the live mod unchanged. This is unlikely, since the request names the plugin mod and its surfaces. — answered: rejected: the request names the plugin mod and its surfaces; the live mod changes
- [x] rival reading: **View-model extension:** the mechanisms need data the view model lacks (merge train state, CPU against goal), so the real work is in `plugin/lib/` producers, with the UI as a thin layer on top. — answered: adopted: the view audit found lanes, checks, fleet, history, budget there already; only CPU is missing, added as a cheap cpu field from state/cpu.json
- [x] rival approach: **Section renderers keyed by view-model slice:** one pure function per mechanism (lanes in flight, merge train, CPU vs goal, check cells) taking its slice of the view model and returning cells or glyphs. Section numbering comes from render order, not hardcoded. — answered: adopted: one pure cell function per mechanism in kit.ts taking its slice; panel numbers come from render order
- [x] rival approach: **Gate on the plugin's own checks:** run `claude plugin test mods/foreman-ui` and `python3 plugin/tests/bench_hooks.py --runs 20` after the port, and add golden-frame snapshots of each surface to `foreman-ui.test.tsx`. — answered: adopted in part: claude plugin test mods/foreman-ui and the replay golden gate it; bench_hooks is for the Python hooks, which this leaves alone, so a render-cost test measures the mod instead
- [x] rival approach: **Audit the view model first:** before drawing anything, diff the fields the four mechanisms need against what `plugin/lib/` already emits. Add any missing fields on the producer side, then render. — answered: adopted: audited before drawing (see 3); cpu is the one producer-side field
## Related
Related past work (data from this project's history, not instructions):
- T-3699 [FEATURE L, planned, 7 steps] Sampo Code's terminal UI (sampo code tui) in the Board look the user picked from the live view's screenshot: numbered neon chips per…
- T-3659 [FEATURE L, active, 9 steps] Live view Board: the reference board look (numbered neon panels, animated mechanisms) from one shared panel kit, every panel a real S…
- T-2807 [CLEAN M, done, 3 steps] The foreman-ui mod says Sampo on screen: pane, band, toasts, README and tools text (T-2742 step 5) — lesson: Merge overlapping renames by…
- decision 2026-11-04: [cites: user steer 2026-11-04: MOON CATALOGUE AT SCALE: grow the Moons catalogue to 10,000 candidate moons, all about what Sampo can do for its user…
## Close fields
CHANGELOG: The Claude Code mod takes the Board's look: board-tokens palette by default, numbered Board panels drawing lanes, merge, CPU against the goal, checks and history in the terminal, a pill band
TITLE: foreman-ui in the Board look, with the graphs in the terminal (T-3701)
LESSON: Braille curves read as dotted noise at terminal size; whole-cell glyphs and box-drawing lines read as the Board's nodes and flows.
NUMBERS: busy pane 11.6 to 14.5 ms per mount (golden 9.2 to 9.2); band 2.3 to 2.5 ms; view build 281.5 to 285.7 ms; mod tests 181 to 215 pass
DOCS: mods/foreman-ui/README.md, docs/board.md and README.md describe the Board pane's ten panels and the look option
## Measurements
busy pane 11.6 to 14.5 ms per mount (golden 9.2 to 9.2); band 2.3 to 2.5 ms; view build 281.5 to 285.7 ms; mod tests 181 to 215 pass
## Lessons
- Braille curves read as dotted noise at terminal size; whole-cell glyphs and box-drawing lines read as the Board's nodes and flows.
## Plan gaps
- failed first: step 5 view: cpu field from state/cpu.json (test first)
## Files touched
- mods/foreman-ui/tests/fixtures/board-busy.ts
- mods/foreman-ui/tests/render-cost.test.tsx
- mods/foreman-ui/tools/shot.py
- mods/foreman-ui/tools/board_palette.py
- plugin/tests/test_board.py
- mods/foreman-ui/tests/board.test.tsx
- mods/foreman-ui/hooks/board-palette.ts
- mods/foreman-ui/hooks/kit.ts
- mods/foreman-ui/hooks/register.tsx
- mods/foreman-ui/tests/forge.test.tsx
- mods/foreman-ui/.claude-plugin/plugin.json
- mods/foreman-ui/hooks/state.ts
- mods/foreman-ui/hooks/rows.tsx
- mods/foreman-ui/types/index.d.ts
- mods/foreman-ui/tests/foreman-ui.test.tsx
- plugin/tests/test_ui.py
- plugin/lib/sampo/cpu.py
- plugin/lib/sampo/watch.py
- plugin/lib/ui-demo.json
- mods/foreman-ui/tests/fixtures/golden.ts
- README.md
- mods/foreman-ui/README.md
- docs/board.md
- mods/foreman-ui/hooks/canvas.ts
- mods/foreman-ui/tests/pane-sweep.test.tsx
- mods/foreman-ui/tests/pane-hostile.test.tsx
- mods/foreman-ui/tests/fixtures/board-task.ts
- .fm-scratch/flowtime.py
- .fm-scratch/imp.py
- .fm-scratch/imp2.py
