---
id: T-6679
type: FEATURE
tier: M
status: planned
priority: normal
scope: [mods/sampo-ui/hooks/kit.ts, mods/sampo-ui/hooks/kitpane.tsx, mods/sampo-ui/hooks/register.tsx, mods/sampo-ui/hooks/row-faces.ts, mods/sampo-ui/hooks/rows.tsx, mods/sampo-ui/tests/board.test.tsx, mods/sampo-ui/tests/fixtures/pane-jobs.ts, mods/sampo-ui/tests/fixtures/pane-kit.ts, mods/sampo-ui/tests/jobs.test.tsx, mods/sampo-ui/tests/kitpane.test.tsx, mods/sampo-ui/tests/pictures.test.tsx, mods/sampo-ui/tools/board_palette.py, mods/sampo-ui/types/index.d.ts, plugin/lib/sampo/smithboard.py, plugin/lib/sampo/smithtui.py, plugin/tests/fixtures/golden, plugin/tests/test_code_kit.py, plugin/tests/test_code_tui.py, plugin/tests/test_mod_details.py, plugin/tests/test_mod_jobs.py, plugin/tests/test_mod_kitpane.py, plugin/tests/test_row_faces.py, plugin/web/live/row-faces.json]
depends_on: [T-3659, T-3699, T-3739, T-4327, T-5059, T-5267, T-5271]
source: user
created: 2026-11-26T01:50:22Z
updated: 2026-11-26T01:50:22Z
asked: derived
batch: [T-3661, T-5268, T-5269, T-5270, T-5273, T-5274]
---
# Batch: Site live demos: the website runs the l…; The sampo code Board draws the kit pane…; One row table for the chat t…
## Raw request
> T-3661: Site live demos: the website runs the live view's Board panels (the shared kit from T-3659) on a replay of real, redacted Sampo data (a night's merge trains, lanes, CPU against the 10% goal, the task loop), playable and interactive, no install or account
> T-5268: Child tuikit of T-4329 (The mod and the terminal): The sampo code Board draws the kit panels
> T-5269: Child rows of T-4329 (The mod and the terminal): One row table for the chat tool rows and the sampo code activity rows
> T-5270: Child pane of T-4329 (The mod and the terminal): The pane paints the kit panels
> T-5273: Child band of T-4329 (The mod and the terminal): Every job in the band with its gauge
> T-5274: Child details of T-4329 (The mod and the terminal): The details page draws LANES, MERGE and CPU from the kit
## Interpretation
Reading 1: do T-3661, T-5268, T-5269, T-5270, T-5273, T-5274 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6679. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3661: Site live demos: the website runs the live view's Board panels (the shared kit from… works
- [ ] T-5268: sampo code tui draws its Board as the panels of panelfeed.spec over its live snapshot (the run task as the loop focus), in the Board layout order less its hidden panels (smithtui.board_panels, T-3739), each body from panelcells.grid at the panel columns, at 200x60, 120x40 and 80x24 with no line wider than the screen; smithboard keeps no painter of its own (no m_ or p_ function), and its frames move only while a run is live — verify with `python3 plugin/tests/run.py test_code_kit`
- [ ] T-5269: row-faces.json names every tool kind icon, verb and colour role (a board-tokens.json key) and the running, ok, error, refused and background marks; hooks/row-faces.ts is generated from it and board_palette.py --check fails a stale one; kit.ts toolFace and the tool and output rows of rows.tsx draw their icons, verbs and marks from it with no glyph of their own; the sampo code activity rows (smithtui entry_segments, its read, edit, write and run actions mapped to tool kinds) take the same icon, mark and colour role; a face changed in only one place fails — verify with `python3 plugin/tests/run.py test_row_faces`
- [ ] T-5270: the board page of the pane asks sampo ui for --kit at its width with the digest it holds, mounts one Raster per view.kit panel in the terminal and one Svg per panel on desktop inside its numbered chrome, in the Board layout order less its hidden panels and with its spans (view.board_layout, T-3739), plays the frames on its frame clock and holds frame 0 with motion off, keeps its frames when a poll sends none, shows empty-state words before the first kit, and register.tsx imports nothing from canvas.ts — verify with `python3 plugin/tests/run.py test_mod_kitpane`
- [ ] T-5273: the band draws a row per job in view.jobs and per background shell the session started (matched to its job by command line), each with a gauge in the Board tokens (done of total, else elapsed against typical, else the comet), its last line, the place of a queued one and the result of an ended one, at most five and a count of the rest, and no row when nothing runs — verify with `python3 plugin/tests/run.py test_mod_jobs`
- [ ] T-5274: the details page mounts the view.kit frames of lanes, train and cpu as the bodies of its LANES, MERGE and CPU panels (a Raster in the terminal, the kit SVG on desktop) with their captions and stats kept; kit.ts keeps no laneClusters or flowCells (nor dotCanvas once nothing draws with it), and no panel of the pane draws a Board mechanism with a painter of its own — verify with `python3 plugin/tests/run.py test_mod_details`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-3661: Site live demos: the website runs the live view's Board panels (the shared kit from…  <- CURRENT
2. [ ] T-5268: failing test_code_kit.py over a recorded demo stream and a fixture snapshot
3. [ ] T-5268: panel bodies from panelcells.grid in the layout order, the m_ and p_ painters deleted, the goldens redrawn
4. [ ] T-5269: failing test_row_faces.py reading the json, the generated ts, the rows.tsx marks and smithtui entry_segments
5. [ ] T-5269: the json, board_palette.py writing row-faces.ts, toolFace, the rows.tsx marks and entry_segments reading it; the goldens redrawn
6. [ ] T-5270: failing kitpane.test.tsx over a pane-kit fixture and test_mod_kitpane.py (the wiring, and the fixture through pane_replay when claude is installed)
7. [ ] T-5270: kitpane.tsx and the board page mounting it; the pane grid tests of pictures.test.tsx moved to kitpane.test.tsx
8. [ ] T-5273: failing jobs.test.tsx over a pane-jobs fixture and test_mod_jobs.py
9. [ ] T-5273: the job rows in rows.tsx and the band waiting row replaced by them in register.tsx
10. [ ] T-5274: failing test_mod_details.py over the mod sources, and board.test.tsx over the busy fixture with a kit
11. [ ] T-5274: the three bodies swapped for kit frames; laneClusters, flowCells and their tests deleted
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:50:22Z created
## Follow-ups captured
