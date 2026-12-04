---
id: T-4329
type: FEATURE
tier: XL
status: planned
priority: normal
scope: []
depends_on: [T-4327, T-5267, T-5268, T-5269, T-5270, T-5271, T-5272, T-5273, T-5274]
source: user
created: 2026-11-11T16:55:59Z
updated: 2026-11-26T01:50:48Z
parent: T-4236
inferred_deps: [T-4108]
inferred_why: T-4108: named in its request
batched_in: T-6732
---
# The mod and the terminal
## Raw request
> Milestone m3 of T-4236 (PROGRAMME 5 Surfaces: everything Sampo does is seen, live, and looks crafted): The mod and the terminal. Outcome: the Claude Code mod and sampo code's terminal UI draw from the kit: all panels, output and tool rows in the chat, progress of queued and background jobs (T-4108)
## Interpretation
the Claude Code mod and sampo code's terminal UI draw from the kit: all panels, output and tool rows in the chat, progress of queued and background jobs (T-4108)
This milestone is part of T-4236's Design: its own full plan (Design, Breakdown, Integration) is written when it starts: sampo big plan T-4329.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the Claude Code mod and sampo code's terminal UI draw from the kit: all panels, output and tool rows in the chat, progress of queued and background jobs (T-4108)
- [ ] the mod's pane draws every panel of the Board's live feed from the kit, cells in the terminal and SVG on desktop, moving on the kit loop and still with motion off, and its own canvas pictures are gone — verify with `python3 plugin/tests/run.py test_modkit test_mod_kitpane`
- [ ] every running, queued, hand-registered and just-ended job shows in the mod with its progress (done of total, else elapsed against typical), its last line, a queued one's place and an ended one's result — verify with `python3 plugin/tests/run.py test_jobsview test_mod_jobs`
- [ ] sampo code's terminal Board draws the same panels from the kit's cells, with no painter of its own — verify with `python3 plugin/tests/run.py test_code_kit`
- [ ] the mod's tool and output rows in the chat and sampo code's activity rows take each tool's icon, verb and colour from one row table in the Board's tokens — verify with `python3 plugin/tests/run.py test_row_faces`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the full plan: sampo big plan T-4329, then sampo big check T-4329  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T16:55:59Z created
- 2026-11-18T21:01:04Z slice: T-5031 hand-registered background jobs
- 2026-11-18T21:01:13Z slice: T-5034 job rows: typical, ratio, last line, result
- 2026-11-19T05:17:47Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-11-19T06:13:19Z big expand: modkit=T-5267, tuikit=T-5268, rows=T-5269, pane=T-5270, jobsview=T-5271, unpaint=T-5272, band=T-5273, details=T-5274
- 2026-11-19T06:23:34Z expanded by the milestone planner workflow: modkit=T-5267 tuikit=T-5268 rows=T-5269 pane=T-5270 jobsview=T-5271 unpaint=T-5272 band=T-5273 details=T-5274; cross-milestone file clashes ordered T-4336 first (owns the measure registry), then by milestone number
- 2026-11-26T01:50:48Z batched into T-6732
## Follow-ups captured
## Design
note: finished, the Claude Code mod and the sampo code TUI draw every mechanism from the panel kit (T-4327): the pane (its board page, and the LANES, MERGE and CPU panels of its details page) and the TUI Board mount the panels of the Board live feed, as kit cells in a terminal and kit SVG on desktop; every running, queued, hand-registered and just-ended job shows in the band with its progress; the chat tool and output rows and the sampo code activity rows take one row table
interface: the pane and the TUI mount the Board live feed, panelfeed.spec(snapshot) (T-4327 k6, k7), and keep no mapping of their own: key, title, what, accent, stat and foot come from the feed panel as T-4328 boardkit.panels reads them, never from a second table of names in the mod or the TUI
decision: the panels T-4328 adds beside the feed (its boardspecs: Jobs, Projects, Events, GPU and the rest) stay on the web Board; the mod shows jobs as the band rows read from jobsview, so no m3 child waits on an m2 child; boardkit.panels starts with these same feed keys in this order, so the pane and the Board agree
interface: plugin/lib/sampo/modkit.py view(p, cols, have=None, svg=False) gives {digest, cols, panels: [{key, n, kind, title, what, accent, stat, foot}], frames: {key: [one Raster cells string per frame]}, svg: {key: text}}; frames and svg are left out when have equals digest; sampo ui --json --kit COLS [--kit-have DIGEST] [--kit-svg] puts it at view.kit
decision: a frame is Raster-ready: standard base64 of little-endian u32 codePoint, fg, bg per cell, row-major (RasterProps, as kit.ts cells writes it at kit.ts:135, the default background 0x01000000), every code point printable, in the BMP and one column wide (else the kit dot), checked in Python, so the mod passes it to Raster unchanged
decision: frames are drawn in the detached board-cache refresh (sampo ui --board-cache, watch.py:720, niced) from panelfeed.spec and panelcells.frames at the widths the mod last asked for, kept in cache/kit-COLS.json; the 2 s poll only reads that file and never draws (T-4312)
decision: the mod draws the chrome (rows.tsx panelHead: chip, UPPERCASE title, accent label; panelFoot: stat and foot) and the kit draws the body; terminal: one Raster per panel, frame index from the frame clock over panelkit.LOOP_S, frame 0 with motion off or reduced; desktop: one Svg per panel, interactive so the SMIL plays, alt from title and stat
decision: the pane keeps the frames it holds until a poll brings a new digest; before the first kit arrives each panel shows its empty-state words, never a blank slot; once the board page mounts the kit (pane), the canvas.ts mechanism pictures (canvas.ts:260 to 933: merge, lanes, task, cpu, models, note, library, sampo, state, tests, sessions) and their tests are deleted (unpaint)
decision: the pane and the TUI keep the Board layout (T-3739, in a lane: view.board_layout for the pane, smithtui.board_panels for the TUI): kit panels in its order, less its hidden ones, with its spans; a layout key the feed lacks is skipped
decision: the details page (pageAtom details, register.tsx:6) draws a second set of mechanism bodies with painters of the mod (kit.ts laneClusters, flowCells and histCells at register.tsx:2577, 2610 and 2657); its LANES, MERGE and CPU bodies mount the same view.kit frames (lanes, train, cpu), and laneClusters and flowCells go; histCells stays for the history spark, and TASK, TOOLS, AGENTS, QUEUE and CHECKS keep their rows since the feed has no panel for them (details)
interface: plugin/lib/sampo/jobsview.py rows(p, now) is the one job list of the mod: running sampo verbs and trainers (live.jobs with the T-5034 jobprog fields elapsed, typical, ratio, last), hand-registered jobs (the T-5031 jobsreg.rows entries whose source is manual, with their why), queued work, and ended rows with their result while jobprog keeps them; newest 24 and a count of the rest; every string through board._t (c.redact and c.redact_local, board.py:34); sampo ui --json carries it as view.jobs
decision: queued work: a lane check waiting on a check slot is a lane meta with check_state running and check_queued set while check_pid lives, as train.check_notes reads it (train.py:2957) but without its git call per lane (there is no train.check_states); the lanes queued for the land are the land-first ids in their order, read from the file directly, since train.first_ids (train.py:2016) empties it when called with no ids
decision: one row per job: jobsreg.rows also lists the land, train, run, night and ship entries of the recover journal (source journal), which live.jobs already shows by pid, so a journal entry whose pid live.jobs lists is dropped, and a manual entry is matched by its id, so the list stays single before and after T-4328 allmode folds registered jobs into live.jobs
decision: the band waiting row (register.tsx:1429) becomes one row per job: a background shell the session started is matched to its sampo job by command line, else shown with its elapsed time only; each has a gauge in the Board tokens (done of total, else elapsed against typical, else the comet), its last line, the place of a queued one and the result of an ended one for a minute; at most five rows and a count of the rest
interface: plugin/web/live/row-faces.json holds each tool kind icon, verb and colour role (a key of board-tokens.json) and the running, ok, error, refused and background marks; mods/sampo-ui/tools/board_palette.py writes hooks/row-faces.ts from it as it writes board-palette.ts; kit.ts toolFace (kit.ts:451), the marks rows.tsx draws itself today (rows.tsx:403, 499, 537, 605, 728) and smithtui entry_segments (smithtui.py:1058, with the read, edit, write and run actions of sampo code mapped to tool kinds) read it
decision: the sampo code Board (smithboard.py, T-3699) draws panelfeed.spec over its own live snapshot with the run task as the loop focus, each body from panelcells.grid at the panel columns; its m_ and p_ painters are deleted; frames advance only while a run is live, at 10 fps at most, and the snapshot is read on its Feed thread, never on the drawing path
decision: mod paths are mods/sampo-ui (T-5059 moves the folder; mods/foreman-ui stays a link); the mod own tests run under claude plugin test, and each mod child has a Python module that checks the wiring and the data it reads
decision: every new sampo module brings its plugin/lib/fmNAME.py shim, MASTER bullet and docs map line in its own child (modkit: files-lib-3, fmmap to fmrollback; jobsview: files-lib-2, fmextras to fmmandate)
note: T-3516 (a lane since 2026-11-07) renames every entry of MASTER.md and of the map files modkit and jobsview add one line to; they do not wait on it: a one-line add merges as every module added since has
note: external deps per child, set as depends_on at expand: modkit T-4327 T-3734 T-3736; tuikit T-4327 T-3699 T-3739; rows T-5059 T-3699; pane T-4327 T-5059 T-3739; unpaint T-5059; jobsview T-5031 T-5034; band T-5059; details T-5059
note: relied on: T-4327 (planned: the kit, panelcells, panelfeed, sampo panels live, the qa gate), T-3734 and T-3736 (in lanes: cells from the kit SVG, the moving kinds), T-3699 (in a lane: the sampo code Board, smithboard.py), T-3739 (in a lane: Board layouts in the pane and the TUI), T-5031 and T-5034 (in lanes, slices of this milestone: registered jobs, job row fields), T-5059 (in a lane: the mod folder rename), T-3701 (done: the mod in the Board look, board-palette.ts generated from board-tokens.json by tools/board_palette.py)
note: T-4108 closes when the m2 Jobs panel and these band rows are in; the JARVIS box queued tasks its request names have no reader in plugin/lib/sampo, so neither milestone lists them: a follow-up of T-4108; not here: the Board page and its Jobs panel (T-4328), kit kinds and the gate (T-4327)
## Breakdown
[modkit] The view hands the mod kit panels as cells and SVG
type: FEATURE
tier: M
files: plugin/lib/sampo/modkit.py, plugin/lib/fmmodkit.py, plugin/lib/sampo/watch.py, plugin/lib/sampo/cli.py, MASTER.md, docs/map/files-lib-3.md, plugin/tests/test_modkit.py
covers: 2
criterion: sampo ui --json --kit 60 carries view.kit with a digest and an entry per panel of the live feed (key, n, kind, title, what, accent, stat, foot), frames for each as Raster-ready base64 whose every cell is a printable one-column BMP code point, none when --kit-have names the same digest, each panel SVG under 131072 characters with --kit-svg, and the poll draws nothing: it reads what the board-cache refresh drew :: python3 plugin/tests/run.py test_modkit
step: failing tests over a fixture snapshot; then modkit.view, its Raster encoding and its cache drawn in the board-cache refresh
step: the --kit, --kit-have and --kit-svg flags of sampo ui, view.kit in watch.py, the shim, its MASTER bullet and its map line

[tuikit] The sampo code Board draws the kit panels
type: FEATURE
tier: M
files: plugin/lib/sampo/smithboard.py, plugin/tests/test_code_kit.py, plugin/tests/test_code_tui.py, plugin/tests/fixtures/golden
covers: 4
criterion: sampo code tui draws its Board as the panels of panelfeed.spec over its live snapshot (the run task as the loop focus), in the Board layout order less its hidden panels (smithtui.board_panels, T-3739), each body from panelcells.grid at the panel columns, at 200x60, 120x40 and 80x24 with no line wider than the screen; smithboard keeps no painter of its own (no m_ or p_ function), and its frames move only while a run is live :: python3 plugin/tests/run.py test_code_kit
step: failing test_code_kit.py over a recorded demo stream and a fixture snapshot
step: panel bodies from panelcells.grid in the layout order, the m_ and p_ painters deleted, the goldens redrawn

[rows] One row table for the chat tool rows and the sampo code activity rows
type: FEATURE
tier: M
files: plugin/web/live/row-faces.json, mods/sampo-ui/tools/board_palette.py, mods/sampo-ui/hooks/row-faces.ts, mods/sampo-ui/hooks/kit.ts, mods/sampo-ui/hooks/rows.tsx, plugin/lib/sampo/smithtui.py, plugin/tests/test_row_faces.py, plugin/tests/fixtures/golden
after: tuikit
covers: 5
criterion: row-faces.json names every tool kind icon, verb and colour role (a board-tokens.json key) and the running, ok, error, refused and background marks; hooks/row-faces.ts is generated from it and board_palette.py --check fails a stale one; kit.ts toolFace and the tool and output rows of rows.tsx draw their icons, verbs and marks from it with no glyph of their own; the sampo code activity rows (smithtui entry_segments, its read, edit, write and run actions mapped to tool kinds) take the same icon, mark and colour role; a face changed in only one place fails :: python3 plugin/tests/run.py test_row_faces
step: failing test_row_faces.py reading the json, the generated ts, the rows.tsx marks and smithtui entry_segments
step: the json, board_palette.py writing row-faces.ts, toolFace, the rows.tsx marks and entry_segments reading it; the goldens redrawn

[pane] The pane paints the kit panels
type: FEATURE
tier: M
files: mods/sampo-ui/hooks/kitpane.tsx, mods/sampo-ui/hooks/register.tsx, mods/sampo-ui/types/index.d.ts, mods/sampo-ui/tests/kitpane.test.tsx, mods/sampo-ui/tests/pictures.test.tsx, mods/sampo-ui/tests/fixtures/pane-kit.ts, plugin/tests/test_mod_kitpane.py
after: modkit
covers: 2
criterion: the board page of the pane asks sampo ui for --kit at its width with the digest it holds, mounts one Raster per view.kit panel in the terminal and one Svg per panel on desktop inside its numbered chrome, in the Board layout order less its hidden panels and with its spans (view.board_layout, T-3739), plays the frames on its frame clock and holds frame 0 with motion off, keeps its frames when a poll sends none, shows empty-state words before the first kit, and register.tsx imports nothing from canvas.ts :: python3 plugin/tests/run.py test_mod_kitpane
step: failing kitpane.test.tsx over a pane-kit fixture and test_mod_kitpane.py (the wiring, and the fixture through pane_replay when claude is installed)
step: kitpane.tsx and the board page mounting it; the pane grid tests of pictures.test.tsx moved to kitpane.test.tsx

[unpaint] The mod keeps no canvas picture
type: CLEAN
tier: M
files: mods/sampo-ui/hooks/canvas.ts, mods/sampo-ui/tests/pictures.test.tsx, mods/sampo-ui/README.md, plugin/tests/test_mod_kitpane.py
after: pane
covers: 2
criterion: canvas.ts keeps none of the mechanism pictures (merge, lanes, task, cpu, models, note, library, sampo, state, tests, sessions) and goes when nothing else draws with it, no file of the mod imports one, pictures.test.tsx tests none, and the mod README describes the kit pane and names no canvas picture :: python3 plugin/tests/run.py test_mod_kitpane
step: failing checks in test_mod_kitpane.py over the mod sources and its README
step: the pictures and their tests deleted; the README pane paragraph rewritten for the kit pane

[jobsview] One job list: running, queued, hand-registered and ended
type: FEATURE
tier: M
files: plugin/lib/sampo/jobsview.py, plugin/lib/fmjobsview.py, plugin/lib/sampo/watch.py, MASTER.md, docs/map/files-lib-2.md, plugin/tests/test_jobsview.py
after: modkit
covers: 3
criterion: jobsview.rows lists each job once: a running sampo verb with done of total or elapsed against typical and its last line, a hand-registered job (jobsreg source manual) with its why, a journal entry whose pid live.jobs already lists not again, a lane check waiting on a check slot and a lane queued for the land (the land-first ids, read without calling train.first_ids, the file unchanged) as queued with their place, and an ended job with its result; 60 jobs keep the newest 24 and count the rest, no home path shows, and sampo ui --json carries them as view.jobs :: python3 plugin/tests/run.py test_jobsview
step: failing tests over seeded live.jobs rows, a jobsreg journal (a manual entry, and a journal entry sharing a live pid), lane metas with check_queued and a land-first ids file; then rows() in jobsview.py
step: view.jobs in watch.py at no more cost on the poll than the jobprog shared typical; the shim, its MASTER bullet and its map line

[band] Every job in the band with its gauge
type: FEATURE
tier: M
files: mods/sampo-ui/hooks/register.tsx, mods/sampo-ui/hooks/rows.tsx, mods/sampo-ui/types/index.d.ts, mods/sampo-ui/tests/jobs.test.tsx, mods/sampo-ui/tests/fixtures/pane-jobs.ts, plugin/tests/test_mod_jobs.py
after: pane, jobsview, rows
covers: 3
criterion: the band draws a row per job in view.jobs and per background shell the session started (matched to its job by command line), each with a gauge in the Board tokens (done of total, else elapsed against typical, else the comet), its last line, the place of a queued one and the result of an ended one, at most five and a count of the rest, and no row when nothing runs :: python3 plugin/tests/run.py test_mod_jobs
step: failing jobs.test.tsx over a pane-jobs fixture and test_mod_jobs.py
step: the job rows in rows.tsx and the band waiting row replaced by them in register.tsx

[details] The details page draws LANES, MERGE and CPU from the kit
type: FEATURE
tier: M
files: mods/sampo-ui/hooks/register.tsx, mods/sampo-ui/hooks/kit.ts, mods/sampo-ui/tests/board.test.tsx, plugin/tests/test_mod_details.py
after: pane, band
covers: 1
criterion: the details page mounts the view.kit frames of lanes, train and cpu as the bodies of its LANES, MERGE and CPU panels (a Raster in the terminal, the kit SVG on desktop) with their captions and stats kept; kit.ts keeps no laneClusters or flowCells (nor dotCanvas once nothing draws with it), and no panel of the pane draws a Board mechanism with a painter of its own :: python3 plugin/tests/run.py test_mod_details
step: failing test_mod_details.py over the mod sources, and board.test.tsx over the busy fixture with a kit
step: the three bodies swapped for kit frames; laneClusters, flowCells and their tests deleted
## Integration
criterion: the mod, the band and sampo code draw from the kit together :: python3 plugin/tests/run.py test_modkit test_mod_kitpane test_jobsview test_mod_jobs test_code_kit test_row_faces test_mod_details test_code_tui test_ui test_ui_replay
criterion: the mod own tests pass with the kit pane, the job rows and the row table in :: claude plugin test mods/sampo-ui
covers: 1
## Children
modkit → T-5267  The view hands the mod kit panels as cells and SVG  (block 38a5a9e8)
tuikit → T-5268  The sampo code Board draws the kit panels  (block 6369751a)
rows → T-5269  One row table for the chat tool rows and the sampo code act…  (block 62131ded)
pane → T-5270  The pane paints the kit panels  (block 4a5d46d4)
jobsview → T-5271  One job list: running, queued, hand-registered and ended  (block 1beab4fd)
unpaint → T-5272  The mod keeps no canvas picture  (block 1cc39a12)
band → T-5273  Every job in the band with its gauge  (block 332e3a0b)
details → T-5274  The details page draws LANES, MERGE and CPU from the kit  (block af1280f5)
