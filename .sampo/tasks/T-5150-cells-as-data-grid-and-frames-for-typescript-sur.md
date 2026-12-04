---
id: T-5150
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/panelcells.py, plugin/lib/fmpanelcells.py, plugin/lib/sampo/panelterm.py, plugin/tests/test_panel_cells.py, plugin/lib/sampo/panelmotion.py, plugin/lib/fmpanelmotion.py, plugin/tests/test_panel_motion.py, plugin/tests/test_panels_term.py]
depends_on: [T-5148, T-3734]
source: user
created: 2026-11-19T06:11:12Z
updated: 2026-12-03T17:40:07Z
parent: T-4327
big_key: k5
big_sig: 71f5b5f7
harness_plan: big
builder_model: sonnet
base: 68720306a6cbfeaf918b9168e67ac91dd7aad4a6
base_tree: 14de88eec2f00f4c219f56e9e7f3a98d9d02b560
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-11-25T18:26:56Z
plan0_scope: [plugin/lib/sampo/panelcells.py, plugin/lib/fmpanelcells.py, plugin/lib/sampo/panelterm.py, plugin/tests/test_panel_cells.py]
pilot_for: 2026-11-27T06:57:01Z
review_tree: 7acda061257b
pilot_tip: 4c37bcf27de2ae4c96c61adb3d6990bf104122ba
pilot_code: d49b21196a3c
pilot_ok: [adversary:4c37bcf27de2ae4c96c61adb3d6990bf104122ba, edge:4c37bcf27de2ae4c96c61adb3d6990bf104122ba]
changes_asked: a031ddca880a8d20b
changes_asked_at: 2026-12-01T21:18:31Z
changes_asked_tree: 974641225dfd
pilot_outcome: accepted
pilot_done_for: 2026-11-27T06:57:01Z
pilot_done_tip: 4c37bcf27de2ae4c96c61adb3d6990bf104122ba
pilot_done_at: 2026-11-27T08:26:57Z
pilot_exc_tip: 4c37bcf27de2ae4c96c61adb3d6990bf104122ba
pilot_exc_tries: 1
ptier: normal
ptier_why: claimed M; 8 files; 1142 changed lines; no linked test for plugin/lib/sampo/panelcells.py, plugin/lib/sampo/panelmotion.py, plugin/lib/sampo/panelterm.py
verified: strong
unproven: [docs]
pilot_reason: 
deferred_to: T-9684
deferred_tree: 974641225dfd
reviewed_tip: 7bf77380a4b8b590c0d12d371dd26e0d024a8334
accepted_tip: 7bf77380a4b8b590c0d12d371dd26e0d024a8334
accepted_at: 1796160428.3
lane_stop_tip: f11750fe0ef1ba1beaa80ab5c1413e4ba3b5833c
parked_tip: f11750fe0ef1ba1beaa80ab5c1413e4ba3b5833c
parked_for: T-9479
recoveries: [run_unfinished@2026-12-01T20:53:08Z]
dead_ask_said: 22f641a388a22ce283bc43c36fa8adb2725d1ee8
builder_returned: 2026-12-01T21:24:21Z
returned_tip: 7bf77380a4b8b590c0d12d371dd26e0d024a8334
lane_stop: merged 2026-12-01T22:33:03Z
---
# Cells as data: grid and frames for TypeScript surfaces
## Raw request
> Child k5 of T-4327 (The panel kit): Cells as data: grid and frames for TypeScript surfaces
## Interpretation
T-4327's Design, the interfaces this child touches:
- interface: cells: plugin/lib/sampo/panelterm.py rasterizes the kind own SVG (T-3734) into a cell grid; plugin/lib/sampo/panelcells.py gives grid(spec, cols, t) as rows of (text, fg, bg) runs and frames(spec, cols, n) as one loop of n frames, cached by spec digest and width; --term ANSI and --cells JSON are two writers of the same grid
- relied on: T-3662 (done: the kit, 13 kinds, SVG, calling cards), T-3659 (done: the Board, board.collect), T-3701 (done: the mod in the Board look), T-3734 (in a lane: --html page and --term cells from the kit SVG; creates plugin/lib/sampo/panelterm.py, plugin/lib/sampo/panelhtml.py and plugin/tests/test_panels_html.py), T-3736 (in a lane: eight moving kinds with the SMIL helpers; rewrites plugin/cards/_lib/panelkit.py), T-3733 (in a lane: sampo panels plan for any project; rewrites plugin/lib/sampo/panels.py and plugin/tests/test_panels.py), T-5001 (in a lane: custom panel sources), T-3731 (in a lane: SESSIONS, ASKS, SHIP and CI, USAGE, GUARD collectors in board.py), T-5027 (in a lane: board.bigs, the big-task tree data), T-5005 (in a lane: sampo measure)
## Assumptions (confidence)
## Acceptance criteria
- [x] panelcells.grid(spec, cols, t) gives per panel rows of (text, fg, bg) runs that panelterm writes as exactly the ANSI --term prints, frames(spec, cols, n) gives one loop of n frames whose first is grid(spec, cols, 0), a second call with the same spec and width reads the cache, and every registered kind gives a grid at 80 and 160 columns with no row wider than cols — verify with `python3 plugin/tests/run.py test_panel_cells`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_panels_term.py, plugin/tests/test_kalevala_landed.py, plugin/tests/test_readme_claims.py, MASTER.md, docs/map/files-lib-3.md.
## Execution prompt
## Steps
1. [x] failing tests in plugin/tests/test_panel_cells.py, then the cell grid out of the panelterm Canvas, grid() and frames() over it and panelmotion.frame, and --term written from the grid
## Resume here
<!-- auto -->
- 2026-12-01T21:17:10Z steps 1/1 done
- git: foreman/T-5150; 0 uncommitted
- touched since last checkpoint: MASTER.md, docs/map/files-lib-3.md
## Docs impact
MASTER.md and docs/map/files-lib-3.md: bullets for fmpanelcells and fmpanelmotion
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_panel_cells 2>&1 | tail -40` → ✗ exit 1 · Ran 14 tests in 40.2s (5 jobs, 16 at a time; slowest: Grid 4s, Writer 2s, Loop 2s; cpu 28.3 s; waited 7 s of 40 s wall for a slot (16%), 16 s summed over jobs) / FAILED (3 classes: test_panel_cells.Loop, test_panel_cells.Writer, test_panel_cells.Cache) [ran] [tree 54044260963d] [world c30dcdb9a4] (2026-11-25T18:31:44Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 54044260963d] (2026-11-26T23:54:06Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 54044260963d] (2026-11-26T23:54:06Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_panel_cells 2>&1 | tail -80` → ✗ exit 1 · Ran 10 tests in 52.6s (3 jobs, 16 at a time; slowest: Loop 2s, Writer 2s, Cache 0s; cpu 19.6 s; waited 19 s of 53 s wall for a slot (37%), 26 s summed over jobs); 4 more green in the cache / FAILED (3 classes: test_panel_cells.Writer, test_panel_cells.Loop, test_panel_cells.Cache) [ran] [tree 54044260963d] [world c30dcdb9a4] (2026-11-27T06:38:07Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_panel_cells 2>&1 | tail -60` → exit 0 · Ran 14 tests in 31.0s (5 jobs, 16 at a time; slowest: Grid 4s, Loop 3s, Writer 2s; cpu 24.5 s; waited 7 s of 31 s wall for a slot (21%), 19 s summed over jobs) / OK [ran] [tree bce81f8688b4] [world c30dcdb9a4] (2026-11-27T06:40:38Z)
- (step 1) `timeout 600 python3 plugin/tests/run.py test_panel_cells 2>&1 | tail -60` → exit 0 · Ran 14 tests in 31.0s (5 jobs, 16 at a time; slowest: Grid 4s, Loop 3s, Writer 2s; cpu 24.5 s; waited 7 s of 31 s wall for a slot (21%), 19 s summed over jobs) / OK [ran] [tree bce81f8688b4] [world c30dcdb9a4] (2026-11-27T06:40:38Z)
- (step 1) `python3 plugin/tests/run.py test_panel_cells` → exit 0 · Ran 0 tests in 12.2s (0 jobs, 16 at a time; slowest: ; cpu 11.4 s); 14 more green in the cache / OK [ran] [tree 0c9081ec00cf] [world c30dcdb9a4] (2026-11-27T06:43:55Z)
- (step 1) `python3 plugin/tests/run.py test_panel_cells` → exit 0 · Ran 15 tests in 26.2s (5 jobs, 16 at a time; slowest: Grid 4s, Loop 2s, Writer 2s; cpu 24.7 s; waited 8 s of 26 s wall for a slot (30%), 17 s summed over jobs) / OK [ran] [tree 37520e6e7bab] [world c30dcdb9a4] (2026-11-27T06:53:54Z)
- (audit intent) `the reviewer's report` → clean [tree 37520e6e7bab] (2026-11-27T06:54:03Z)
- (audit adversary) `the reviewer's report` → clean [tree 37520e6e7bab] (2026-11-27T06:54:03Z)
- (audit edge) `the reviewer's report` → clean [tree 37520e6e7bab] (2026-11-27T06:54:03Z)
- (ac 1) `python3 plugin/tests/run.py test_panel_cells` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T06:53:54Z [ran] [tree 37520e6e7bab] [world c30dcdb9a4] (2026-11-27T06:55:28Z)
- (audit edge) `fm-reviewer pass (intent, adversary, edge): 4 findings; fixed the theme cache key (values, not object address; test holds two live themes) and MAX_FRAMES = CACHE_MAX; loop length captured as a T-5151 follow-up; regex backtrack captured as T-7207. python3 plugin/tests/run.py test_panel_cells: 15 OK; FOREMAN_NO_TEST_CACHE=1 test_panel_cells test_panels_term: 33 OK` → theme cache key on values; a frames loop fits the cache; rows widen to 20 cells below cols 20 (documented in layout) [tree 37520e6e7bab] (2026-11-27T06:55:28Z)
- (audit edge) `fm-reviewer pass (intent, adversary, edge): 4 findings; fixed the theme cache key (values, not object address; test holds two live themes) and MAX_FRAMES = CACHE_MAX; loop length captured as a T-5151 follow-up; regex backtrack captured as T-7207. python3 plugin/tests/run.py test_panel_cells: 15 OK; FOREMAN_NO_TEST_CACHE=1 test_panel_cells test_panels_term: 33 OK` → theme cache key on values; a frames loop fits the cache; rows widen to 20 cells below cols 20 (documented in layout) [tree 37520e6e7bab] (2026-11-27T06:56:09Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 611abd4632cb] (2026-11-27T06:59:44Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 611abd4632cb] (2026-11-27T06:59:44Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 99997a2774ef] (2026-11-27T07:01:50Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 99997a2774ef] (2026-11-27T07:01:50Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 99997a2774ef] (2026-11-27T07:03:01Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 99997a2774ef] (2026-11-27T07:03:02Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5fa6b4698374] (2026-11-27T07:07:38Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 5fa6b4698374] (2026-11-27T07:07:38Z)
- (audit intent) `fm audit run (findings deferred to T-7211)` → ok [tree 5fa6b4698374] (2026-11-27T07:07:39Z)
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_panel_cells 2>&1 | tail -40` → ✗ exit 1 · Ran 15 tests in 25.4s (5 jobs, 16 at a time; slowest: Grid 4s, Writer 2s, Loop 1s; cpu 27.6 s) / FAILED (1 classes: test_panel_cells.Loop) [ran] [tree 5fa6b4698374] [world c30dcdb9a4] (2026-11-27T08:16:36Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_panel_cells test_panels_term test_panel_motion 2>&1 | tail -15` → exit 0 · Ran 65 tests in 43.7s (14 jobs, 16 at a time; slowest: Look.test_the_depth_follows_the_terminal 4s, Width 4s, Grid 4s; cpu 38.5 s; waited 9 s of 44 s wall for a slot (20%), 71 s summed over jobs); 1 more green in the cache / OK [ran] [tree a83215082495] [world c30dcdb9a4] (2026-11-27T08:17:51Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 timeout 600 python3 plugin/tests/run.py test_panel_cells test_panels_term 2>&1 | tail -25` → exit 0 · Ran 34 tests in 46.3s (12 jobs, 16 at a time; slowest: Grid 9s, Look.test_the_depth_follows_the_terminal 8s, Loop 6s; cpu 23.1 s; waited 41 s of 46 s wall for a slot (88%), 277 s summed over jobs; left free slots to others: a priority run 4 s of 46 s wall) / OK [ran] [tree ff1309391732] [world c30dcdb9a4] (2026-11-27T08:18:47Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_panel_cells test_panels_term test_panel_motion test_panels_html test_panels test_rename_aliases test_file_map_close test_gatemap test_map` → exit 0 · Ran 215 tests in 34.2s (59 jobs, 16 at a time; slowest: Browser 27s, Project.test_both_pass_works_check_rendered 16s, RenameAliases.test_nothing_but_the_shims_names_an_old_module 12s; cpu 104.9 s; waited 22 s of 34 s wall for a slot (63%), 230 s summed over jobs) / OK [ran] [tree 3bec90784340] [world c30dcdb9a4] (2026-11-27T08:22:19Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 3bec90784340] (2026-11-27T08:25:23Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 3bec90784340] (2026-11-27T08:25:23Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7cce2a9e9ee5] (2026-11-27T08:30:56Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 7cce2a9e9ee5] (2026-11-27T08:30:56Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run.py test_panel_cells test_panels_term test_panel_motion test_panels test_panels_html test_rename_aliases test_file_map_close test_gatemap test_map 2>&1 | tail -20` → exit 0 · Ran 216 tests in 30.0s (59 jobs, 16 at a time; slowest: Browser 27s, Project.test_both_pass_works_check_rendered 18s, RenameAliases.test_nothing_but_the_shims_names_an_old_module 11s; cpu 104.3 s; waited 20 s of 30 s wall for a slot (65%), 181 s summed over jobs) / OK [ran] [tree f04a5c46dfd9] [world c30dcdb9a4] (2026-11-27T08:31:30Z)
- (audit intent) `fm-reviewer pass (intent, adversary, edge) on 91a58a85b; its adversary finding (mutable run.bold) fixed in a82a1edb0 with a read-only test; 216 panel and map tests OK` → ok — frames loop length deferred to T-5151, begin-phase SMIL to T-7246, the cache test already compares the two grids [tree f04a5c46dfd9] (2026-11-27T08:31:57Z)
- (audit adversary) `fm-reviewer pass (intent, adversary, edge) on 91a58a85b; its adversary finding (mutable run.bold) fixed in a82a1edb0 with a read-only test; 216 panel and map tests OK` → ok — runs read-only, non-finite numbers refused by name; the T-5148 regex-backtrack lead is T-7207 [tree f04a5c46dfd9] (2026-11-27T08:31:57Z)
- (audit edge) `fm-reviewer pass (intent, adversary, edge) on 91a58a85b; its adversary finding (mutable run.bold) fixed in a82a1edb0 with a read-only test; 216 panel and map tests OK` → ok — width=inf and x=nan refused as plain numbers; the scaled-circle facets are T-7257 [tree f04a5c46dfd9] (2026-11-27T08:31:57Z)
- (audit intent) `fm-reviewer pass (intent, adversary, edge) on 91a58a85b; its adversary finding (mutable run.bold) fixed in a82a1edb0 with a read-only test; 216 panel and map tests OK` → ok — frames loop length deferred to T-5151, begin-phase SMIL to T-7246, the cache test already compares the two grids [tree f04a5c46dfd9] (2026-11-27T08:32:26Z)
- (audit adversary) `fm-reviewer pass (intent, adversary, edge) on 91a58a85b; its adversary finding (mutable run.bold) fixed in a82a1edb0 with a read-only test; 216 panel and map tests OK` → ok — runs read-only, non-finite numbers refused by name; the T-5148 regex-backtrack lead is T-7207 [tree f04a5c46dfd9] (2026-11-27T08:32:26Z)
- (audit edge) `fm-reviewer pass (intent, adversary, edge) on 91a58a85b; its adversary finding (mutable run.bold) fixed in a82a1edb0 with a read-only test; 216 panel and map tests OK` → ok — width=inf and x=nan refused as plain numbers; the scaled-circle facets are T-7257 [tree f04a5c46dfd9] (2026-11-27T08:32:26Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree f04a5c46dfd9] (2026-11-27T08:49:27Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f04a5c46dfd9] (2026-11-27T08:49:28Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 83a4a6f127ed] (2026-11-27T08:52:32Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 83a4a6f127ed] (2026-11-27T08:52:32Z)
- (audit intent) `fm audit run (findings deferred to T-7262)` → ok [tree 83a4a6f127ed] (2026-11-27T08:52:33Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 974641225dfd] (2026-12-01T21:17:27Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 974641225dfd] (2026-12-01T21:17:28Z)
- (audit intent) `fm audit run (findings deferred to T-9684)` → ok [tree 974641225dfd] (2026-12-01T21:17:29Z)
- (step 1) `python3 plugin/tests/run.py test_panel_cells test_panel_motion test_panels_term test_docs` → exit 0 · Ran 86 tests in 46.3s (22 jobs, 14 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 10s, DocsProof 4s, DocsImpactResolve 3s; cpu 34.9 s; waited 26 s of 46 s wall for a slot (57%), 261 s summed over jobs; left free slots to others: a priority run 8 s of 46 s wall); 132 more green in the cache / OK [ran] [tree 7acda061257b] [world c30dcdb9a4] (2026-12-01T21:21:15Z)
- (audit intent) `fm-reviewer + 80/160 col checks` → grid/frames/cache criteria met; 160-col colour compare left as a test-strength nit (captured), bold-in-JSON no consumer here [tree 7acda061257b] (2026-12-01T21:21:17Z)
- (audit adversary) `fm-reviewer` → tspan transform now refused, Run delattr/deepcopy fixed test-first [tree 7acda061257b] (2026-12-01T21:21:18Z)
- (audit edge) `fm-reviewer` → ok: clamps, cache lock [tree 7acda061257b] (2026-12-01T21:21:19Z)
- (ac 1) `python3 plugin/tests/run.py test_panel_cells` → exit 0 · Ran 0 tests in 11.4s (0 jobs, 14 at a time; slowest: ; cpu 9.8 s); 17 more green in the cache / OK [ran] [tree 7acda061257bb38623776bcf3611ed322ae9cde6] [world c30dcdb9a4] (2026-12-01T21:24:34Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 7acda061257b] (2026-12-01T21:25:00Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7acda061257b] (2026-12-01T21:25:01Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 7acda061257b] (2026-12-01T21:25:01Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree 7acda061257b] (2026-12-01T21:26:23Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7acda061257b] (2026-12-01T21:26:23Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 7acda061257b] (2026-12-01T21:26:24Z)
## Log
- 2026-11-19T06:11:12Z created
- 2026-11-19T06:18:44Z set depends_on=['T-5148', 'T-3734']
- 2026-11-25T18:26:45Z lane: ~/.claude/foreman.lanes/T-5150 on foreman/T-5150
- 2026-11-25T18:26:56Z focused
- 2026-11-25T18:26:56Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-11-25T18:27:01Z focused
- 2026-11-25T19:04:53Z lane pilot: its builder has not returned
- 2026-11-25T20:20:22Z lane pilot: its builder has not returned
- 2026-11-25T20:31:52Z lane pilot: its builder has not returned
- 2026-11-25T20:45:52Z lane pilot: its builder has not returned
- 2026-11-25T21:19:16Z lane pilot: its builder has not returned
- 2026-11-25T21:35:57Z lane pilot: its builder has not returned
- 2026-11-25T23:28:30Z lane pilot: its builder has not returned
- 2026-11-25T23:56:39Z lane pilot: its builder has not returned
- 2026-11-26T00:24:00Z lane pilot: its builder has not returned
- 2026-11-26T00:58:37Z lane pilot: its builder has not returned
- 2026-11-26T01:39:15Z lane pilot: its builder has not returned
- 2026-11-26T02:09:40Z lane pilot: its builder has not returned
- 2026-11-26T02:39:41Z lane pilot: its builder has not returned
- 2026-11-26T03:00:33Z lane pilot: its builder has not returned
- 2026-11-26T03:58:19Z lane pilot: its builder has not returned
- 2026-11-26T04:11:08Z lane pilot: its builder has not returned
- 2026-11-26T04:26:25Z lane pilot: its builder has not returned
- 2026-11-26T07:01:05Z lane pilot: its builder has not returned
- 2026-11-26T08:01:04Z lane pilot: its builder has not returned
- 2026-11-26T09:00:16Z lane pilot: its builder has not returned
- 2026-11-26T19:00:06Z lane pilot: its builder has not returned
- 2026-11-26T19:30:35Z lane pilot: its builder has not returned
- 2026-11-26T20:00:08Z lane pilot: its builder has not returned
- 2026-11-26T20:38:00Z lane pilot: its builder has not returned
- 2026-11-26T21:00:08Z lane pilot: its builder has not returned
- 2026-11-26T22:10:05Z lane pilot: its builder has not returned
- 2026-11-26T22:47:47Z lane pilot: its builder has not returned
- 2026-11-26T23:15:01Z lane pilot: its builder has not returned
- 2026-11-26T23:20:57Z lane pilot: its builder has not returned
- 2026-11-26T23:39:40Z lane pilot: its builder has not returned
- 2026-11-26T23:54:08Z lane pilot: changes needed: intent with no fix round run (the lane holds uncommitted work before the fix session (plugin/lib/sampo/panelterm.py): the fix commit would take it); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-27T06:43:05Z scope widened to plugin/tests/test_panels_term.py: its raster refusal case used rotate(), which this task makes drawable; now skewX/rotated text, plus a rotated-shape test
- 2026-11-27T06:55:11Z scope: plugin/tests/test_panels_term.py is the Raster test for the drawing change (rotate/scale drawn as outlines; skewX and rotated text refused by name); it is the test file for plugin/lib/sampo/panelterm.py, which the task edits. CHANGELOG.md, plugin/lib/sampo/panelmotion.py and plugin/tests/test_panel_motion.py are in this branch's diff only from the merged T-5148 (3471c9560); this task did not edit them
- 2026-11-27T06:56:22Z affected tests waived: the affected set is 395 of 716 test files (about 5.6 h recorded); a run worker can't run sampo check; the full gate runs at the lane train, which covers this tree
- 2026-11-27T06:56:33Z done
- 2026-11-27T06:56:45Z committed 47d63f002 (5 files)
- 2026-11-27T06:57:01Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T07:14:46Z left out of a merge train: its merge turns the repo-shape classes red (test_rename_aliases.RenameAliases)
- 2026-11-27T07:14:46Z land: parked: its merge turns the repo-shape classes red (test_rename_aliases.RenameAliases)
- 2026-11-27T08:22:31Z scope: plugin/lib/fmpanelcells.py and plugin/lib/fmpanelmotion.py are the old-path shims test_rename_aliases requires for each new sampo module (the land's red_after_merge)
- 2026-11-27T08:22:31Z scope: plugin/tests/test_panels_term.py restores the rotate/scale test and adds a non-finite refusal case; it is the Raster test for panelterm.py
- 2026-11-27T08:26:35Z scope: plugin/tests/test_panels_term.py: the non-finite refusal cases (review edge LOW: width=inf reached math.floor)
- 2026-11-27T08:26:57Z lane pilot: reviewed at 4c37bcf27de2, changes needed: waiting for the builder's next commit
- 2026-11-27T08:32:35Z affected tests waived: affected set is 79% of the suite; a run worker's full gate is the land train (T-6441). The panel, rename and map modules were run here: 216 OK
- 2026-11-27T08:32:45Z done
- 2026-11-27T08:42:14Z left out of a merge train: its merge turns the repo-shape classes red (test_docs.MapShards, test_docs.PluginFiles)
- 2026-11-27T08:42:15Z land: parked: its merge turns the repo-shape classes red (test_docs.MapShards, test_docs.PluginFiles)
- 2026-11-27T08:43:01Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T09:01:49Z left out of a merge train: its merge turns the repo-shape classes red (test_docs.MapShards, test_docs.PluginFiles)
- 2026-11-27T09:04:45Z land: parked: its merge turns the repo-shape classes red (test_docs.MapShards, test_docs.PluginFiles)
- 2026-11-27T09:13:45Z blocked: the land parked the lane: red_after_merge (resumed 2 times by the queue runner: no more resumes)
- 2026-11-30T04:00:15Z reopened: its dependencies are closed
- 2026-11-30T04:21:46Z blocked: the land parked the lane: red_after_merge; its andon: # ANDON: T-5150 review finding on panelmotion (scope) (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane) (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-01T20:50:15Z set scope=['plugin/lib/sampo/panelcells.py', 'plugin/lib/fmpanelcells.py', 'plugin/lib/sampo/panelterm.py', 'plugin/tests/test_panel_cells.py', 'plugin/lib/sampo/panelmotion.py', 'plugin/lib/fmpanelmotion.py', 'plugin/tests/test_panel_motion.py', 'plugin/tests/test_panels_term.py']
- 2026-12-01T20:50:16Z andon: keep panelmotion. T-5148 is marked done but its code never reached foreman/build (panelmotion.py is absent there); its branch is merged into this lane, so T-5150 lands it. Scope widened to T-5148's four files for that reason
- 2026-12-01T20:50:17Z scope: mods/sampo-ui/hooks/register.tsx, mods/sampo-ui/tests/headless.test.tsx, plugin/tests/test_lane_flow.py, test_reaper.py, test_release.py, test_run_memcap.py and test_suite_hygiene.py are in the edit log only; the lane's diff against foreman/build is 10 files, all in the widened scope or owed companions (CHANGELOG.md, docs/map/files-lib-3.md), so no change of them lands
- 2026-12-01T20:50:43Z unblocked: andon decided (keep panelmotion, scope widened to T-5148's files); phantom scope touches explained in the Log; re-piloting
- 2026-12-01T21:10:03Z focused
- 2026-12-01T21:14:07Z scope: MASTER.md and docs/map/files-lib-3.md are the owed map bullets for fmpanelcells and fmpanelmotion (test_docs MapShards, PluginFiles were the red classes)
- 2026-12-01T21:22:02Z follow-ups settled: f-455988a6 captured T-9686
- 2026-12-01T21:23:25Z affected tests waived: affected set is 46% of the suite; a run worker's full gate is the land train (T-6441). Ran panel_cells, panel_motion, panels_term and test_docs here: OK
- 2026-12-01T21:23:51Z done
- 2026-12-01T21:24:21Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T22:33:03Z merged foreman/T-5150 in merge train
- 2026-12-01T22:34:05Z lane removed: ~/.claude/foreman.lanes/T-5150
- 2026-12-03T17:40:07Z includes T-9479: FIX: T-5150's lane stopped for good, and the runner won't resume it
## Follow-ups captured
- [captured T-9686] FEATURE: Test strength: test_panel_cells compares --term to the grid only at 80 cols; at 160 colour and bold are unchecked (T-5150 review) (f-455988a6 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-5148 [FEATURE M, done, 1 steps] Python SMIL player: any kind drawn at any phase — lesson: A refusal list keyed on local names misses prefixed attributes, and removing …
- T-5157 [FEATURE M, planned, 1 steps] sampo panels live and --cells: the feed drawn from this machine
- T-5153 [FEATURE M, planned, 1 steps] Every moving kind moves by the kit SMIL, one loop
- decision 2026-11-04: [cites: user steer 2026-11-04: MOON CATALOGUE AT SCALE: grow the Moons catalogue to 10,000 candidate moons, all about what Sampo can do for its user…
- the similar finished task took 1 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Preflight
Changed in scope since this was planned (2026-11-19): plugin/lib/fmpanelcells.py, plugin/lib/fmpanelmotion.py, plugin/lib/sampo/panelcells.py, plugin/lib/sampo/panelmotion.py, plugin/lib/sampo/panelterm.py, plugin/tests/test_panel_cells.py, plugin/tests…; re-ground the plan against them before editing
## Lessons
- A cache key built from repr(object) embeds its address; key on values and keep both objects alive in the test to see address reuse
- A review-round fix reverted this task's recorded decision (rotate drawn as outlines) and broke the grid test; check a fix round's diff against the task's decisions before committing it
- A new plugin/lib shim module needs its own bullet in docs/map/files-lib-N.md and a name in MASTER.md, or test_docs MapShards and PluginFiles turn the land red; add them with the module
## Files touched
- MASTER.md
- docs/map/files-lib-3.md
- plugin/lib/sampo/panelterm.py
- plugin/tests/test_panel_cells.py
- plugin/tests/test_panels_term.py
- CHANGELOG.md
- plugin/lib/fmpanelcells.py
- plugin/lib/fmpanelmotion.py
- plugin/lib/sampo/panelcells.py
- plugin/lib/sampo/panelmotion.py
- plugin/tests/test_panel_motion.py
