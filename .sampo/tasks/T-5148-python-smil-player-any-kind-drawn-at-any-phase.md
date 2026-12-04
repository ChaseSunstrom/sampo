---
id: T-5148
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/panelmotion.py, plugin/lib/fmpanelmotion.py, plugin/lib/sampo/panelterm.py, plugin/tests/test_panel_motion.py]
depends_on: [T-3734, T-3736]
source: user
created: 2026-11-19T06:11:12Z
updated: 2026-11-25T17:42:23Z
parent: T-4327
big_key: k3
big_sig: cbece17a
harness_plan: big
builder_model: haiku
lane_branch: foreman/T-5148
base: 792be2ca6d31f9d0ba1d95191dcd49f775b4c6e3
base_tree: 8d19c3cc0a4cae39f64431a95b44847beead393c
predict_minutes: 39
predict_attempts: 1
plan0_at: 2026-11-25T16:41:35Z
plan0_scope: [plugin/lib/sampo/panelmotion.py, plugin/lib/fmpanelmotion.py, plugin/lib/sampo/panelterm.py, plugin/tests/test_panel_motion.py]
review_tree: 4dc0626ef361
changes_asked: aded9a79fe8d3cd55
changes_asked_at: 2026-11-25T17:09:48Z
changes_asked_tree: 4dc0626ef361
ptier: normal
ptier_why: claimed M; 5 files; 738 changed lines; no linked test for plugin/lib/sampo/panelmotion.py, plugin/lib/sampo/panelterm.py
verified: strong
unproven: [docs]
---
# Python SMIL player: any kind drawn at any phase
## Raw request
> Child k3 of T-4327 (The panel kit): Python SMIL player: any kind drawn at any phase
## Interpretation
T-4327's Design, the interfaces this child touches:
- interface: cells: plugin/lib/sampo/panelterm.py rasterizes the kind own SVG (T-3734) into a cell grid; plugin/lib/sampo/panelcells.py gives grid(spec, cols, t) as rows of (text, fg, bg) runs and frames(spec, cols, n) as one loop of n frames, cached by spec digest and width; --term ANSI and --cells JSON are two writers of the same grid
- interface: motion is the kit SMIL subset T-3736 writes with its _anim, _ride and _spin helpers (animate with values and keyTimes, animateMotion along a path with keyPoints, animateTransform rotate, begin offsets, repeatCount indefinite); the browser plays it, plugin/lib/sampo/panelmotion.py frame(svg, t, loop_s) evaluates it at phase t in 0..1 of a loop of loop_s seconds for cells (callers pass panelkit.LOOP_S, which k4 adds), a begin offset read as a phase shift so frame(svg, 0) equals frame(svg, 1); T-3734 data-p, data-drift and data-globe marks are retired for it (k14)
- relied on: T-3662 (done: the kit, 13 kinds, SVG, calling cards), T-3659 (done: the Board, board.collect), T-3701 (done: the mod in the Board look), T-3734 (in a lane: --html page and --term cells from the kit SVG; creates plugin/lib/sampo/panelterm.py, plugin/lib/sampo/panelhtml.py and plugin/tests/test_panels_html.py), T-3736 (in a lane: eight moving kinds with the SMIL helpers; rewrites plugin/cards/_lib/panelkit.py), T-3733 (in a lane: sampo panels plan for any project; rewrites plugin/lib/sampo/panels.py and plugin/tests/test_panels.py), T-5001 (in a lane: custom panel sources), T-3731 (in a lane: SESSIONS, ASKS, SHIP and CI, USAGE, GUARD collectors in board.py), T-5027 (in a lane: board.bigs, the big-task tree data), T-5005 (in a lane: sampo measure)
## Assumptions (confidence)
## Acceptance criteria
- [x] panelmotion.frame(svg, t, loop_s) evaluates the kit SMIL subset (animate values and keyTimes, animateMotion along a path with keyPoints, animateTransform rotate, begin offsets as phase shifts) at phase t into an svg with no animation element, frame(svg, 0) equals frame(svg, 1) when every dur divides loop_s, an animation element outside the subset is refused by name, and sampo panels render --term draws every T-3736 kind through frame without refusing — verify with `python3 plugin/tests/run.py test_panel_motion`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_panels_term.py, plugin/tests/test_kalevala_landed.py, plugin/tests/test_readme_claims.py, MASTER.md, docs/map/files-lib-3.md.
## Execution prompt
## Steps
1. [x] failing tests over hand-written svgs with each animation form and over the T-3736 kinds samples, then frame() in panelmotion.py and panelterm drawing frame(svg, 0) instead of refusing animation elements
## Resume here
<!-- auto -->
- 2026-11-25T17:08:41Z steps 1/1 done
- git: foreman/T-5148; 4 uncommitted: plugin/lib/sampo/panelterm.py, plugin/tests/test_panels_term.py, plugin/lib/sampo/panelmotion.py, plugin/tests/test_panel_motion.py
- touched since last checkpoint: plugin/lib/sampo/panelmotion.py
## Docs impact
docs/map/files-lib-3.md: new panelmotion entry; fmpanelterm draws animations at phase 0
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_panel_motion 2>&1 | tail -80` → ✗ exit 1 (never ran: the test module test_panel_motion couldn't import) · Ran 3 tests in 7.5s (3 jobs, 16 at a time; slowest: Forms 0s, Kinds 0s, Refusals 0s; cpu 6.1 s) / FAILED (3 classes: test_panel_motion.Forms, test_panel_motion.Refusals, test_panel_motion.Kinds) [ran] [tree 20f7bd97c11d] [world c30dcdb9a4] (2026-11-25T16:46:17Z)
- (step 1) `python3 plugin/tests/run.py test_panel_motion` → exit 0 · Ran 0 tests in 12.0s (0 jobs, 16 at a time; slowest: ; cpu 11.1 s); 22 more green in the cache / OK [ran] [tree 4ee955d7bcf1] [world c30dcdb9a4] (2026-11-25T16:53:27Z)
- (step 1) `python3 plugin/tests/run.py test_panel_motion test_panels_term test_panels` → exit 0 · Ran 118 tests in 57.3s (29 jobs, 16 at a time; slowest: Browser 27s, Project.test_both_pass_works_check_rendered 16s, Width 5s; cpu 67.6 s; waited 41 s of 57 s wall for a slot (72%), 216 s summed over jobs) / OK [ran] [tree 4ee955d7bcf1] [world c30dcdb9a4] (2026-11-25T16:55:22Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_panel_motion test_panels_term test_panels 2>&1 | tail -60` → exit 0 · Ran 126 tests in 108.1s (29 jobs, 16 at a time; slowest: Browser 26s, Project.test_both_pass_works_check_rendered 18s, Width 5s; cpu 66.0 s; waited 102 s of 108 s wall for a slot (94%), 770 s summed over jobs; left free slots to others: a priority run 47 s of 108 s wall) / OK [ran] [tree 4dc0626ef361] [world c30dcdb9a4] (2026-11-25T17:04:42Z)
- (step 1) `python3 plugin/tests/run.py test_panel_motion test_panels_term test_panels` → exit 0 · Ran 126 tests in 38.2s (29 jobs, 16 at a time; slowest: Browser 26s, Project.test_both_pass_works_check_rendered 20s, Width 5s; cpu 62.8 s; waited 12 s of 38 s wall for a slot (32%), 135 s summed over jobs; left free slots to others: a priority run 3 s of 38 s wall) / OK [ran] [tree 4dc0626ef361] [world c30dcdb9a4] (2026-11-25T17:05:23Z)
- (step 1) `python3 plugin/tests/run.py test_panel_motion test_panels_term test_panels` → exit 0 · Ran 129 tests in 84.6s (30 jobs, 16 at a time; slowest: Browser 27s, Project.test_both_pass_works_check_rendered 20s, Width 5s; cpu 66.6 s; waited 80 s of 85 s wall for a slot (95%), 557 s summed over jobs) / OK [ran] [tree 669a08557b5b] [world c30dcdb9a4] (2026-11-25T17:11:37Z)
- (audit intent) `read the acceptance criteria against the diff and the tests` → criteria 1-4 met: frame evaluates the subset at phase t with no animation element left; periodic over lcm durations (10 kinds over 3600 s pinned by name); out-of-subset refused by name; render --term draws all 29 sample kinds through frame with no refusal (940 lines, exit 0). Reviewer intent LOW (terminal phase 0 only) is the recorded decision. [tree 66d54bb99a24] (2026-11-25T17:12:11Z)
- (audit adversary) `reviewer adversary lens over the diff (fm-reviewer, read-only)` → namespaced animation attributes refused (fixed, tested); no DOCTYPE or ENTITY; depth limit 200; dur 1 ms to 1e6 s; terminal cells map control characters to ?; defusedxml not adopted: refusal before parse covers DOCTYPE and ENTITY [tree 66d54bb99a24] (2026-11-25T17:12:12Z)
- (audit edge) `reviewer edge lens over the diff (fm-reviewer, read-only)` → text tail after an animation kept (fixed, tested); NaN phase refused (fixed, tested); wrong transform arity refused (tested); xml: and xlink: keep their prefix with xmlns:xlink declared (tested) [tree 66d54bb99a24] (2026-11-25T17:12:12Z)
- (ac 1) `python3 plugin/tests/run.py test_panel_motion` → exit 0 · Ran 33 tests in 21.5s (3 jobs, 16 at a time; slowest: Kinds 1s, Refusals 0s, Forms 0s; cpu 18.7 s) / OK [ran] [tree 66d54bb99a24] [world c30dcdb9a4] (2026-11-25T17:13:19Z)
- (audit intent) `fm-reviewer pass (intent, adversary, edge); 4 verified findings, 3 fixed with tests, 1 nit decided (terminal phase 0); tests: python3 plugin/tests/run.py test_panel_motion test_panels_term test_panels (129 OK, uncached); render --term of the 29-panel sample exits 0 with no refusals` → criteria 1-4 met; loops over 3600 s pinned by name [tree 66d54bb99a24] (2026-11-25T17:13:19Z)
- (audit adversary) `fm-reviewer pass (intent, adversary, edge); 4 verified findings, 3 fixed with tests, 1 nit decided (terminal phase 0); tests: python3 plugin/tests/run.py test_panel_motion test_panels_term test_panels (129 OK, uncached); render --term of the 29-panel sample exits 0 with no refusals` → prefixed animation attributes refused; DOCTYPE/ENTITY refused before parse [tree 66d54bb99a24] (2026-11-25T17:13:19Z)
- (audit edge) `fm-reviewer pass (intent, adversary, edge); 4 verified findings, 3 fixed with tests, 1 nit decided (terminal phase 0); tests: python3 plugin/tests/run.py test_panel_motion test_panels_term test_panels (129 OK, uncached); render --term of the 29-panel sample exits 0 with no refusals` → text tail kept; NaN phase refused; transform arity checked [tree 66d54bb99a24] (2026-11-25T17:13:19Z)
- (audit intent) `fm-reviewer pass (intent, adversary, edge); 4 verified findings, 3 fixed with tests, 1 nit decided (terminal phase 0); tests: python3 plugin/tests/run.py test_panel_motion test_panels_term test_panels (129 OK, uncached); render --term of the 29-panel sample exits 0 with no refusals` → criteria 1-4 met; loops over 3600 s pinned by name [tree 66d54bb99a24] (2026-11-25T17:13:58Z)
- (audit adversary) `fm-reviewer pass (intent, adversary, edge); 4 verified findings, 3 fixed with tests, 1 nit decided (terminal phase 0); tests: python3 plugin/tests/run.py test_panel_motion test_panels_term test_panels (129 OK, uncached); render --term of the 29-panel sample exits 0 with no refusals` → prefixed animation attributes refused; DOCTYPE/ENTITY refused before parse [tree 66d54bb99a24] (2026-11-25T17:13:58Z)
- (audit edge) `fm-reviewer pass (intent, adversary, edge); 4 verified findings, 3 fixed with tests, 1 nit decided (terminal phase 0); tests: python3 plugin/tests/run.py test_panel_motion test_panels_term test_panels (129 OK, uncached); render --term of the 29-panel sample exits 0 with no refusals` → text tail kept; NaN phase refused; transform arity checked [tree 66d54bb99a24] (2026-11-25T17:13:58Z)
## Log
- 2026-11-19T06:11:12Z created
- 2026-11-19T06:18:43Z set depends_on=['T-3734', 'T-3736']
- 2026-11-25T16:41:25Z lane: ~/.claude/foreman.lanes/T-5148 on foreman/T-5148
- 2026-11-25T16:41:35Z focused
- 2026-11-25T16:41:35Z predicted from its closes: 39 min, 1 attempt(s)
- 2026-11-25T16:41:39Z focused
- 2026-11-25T16:52:58Z scope: widened to plugin/tests/test_panels_term.py; its T-5552 test asserted the static frame and a set element, both changed by raster drawing frame(svg, 0)
- 2026-11-25T17:12:07Z scope widened: docs/map/files-lib-3.md (a new module entry and the terminal phase-0 note; the doc map is part of the docs impact)
- 2026-11-25T17:12:37Z scope: plugin/tests/test_panels_term.py (T-5552 test renamed for SMIL additive replace; a set refusal test added; kit output unchanged) and docs/map/files-lib-3.md (docs impact of the new module)
- 2026-11-25T17:14:10Z affected tests waived: run worker may not run sampo check; focused tests (129 OK uncached) cover the change; the next train's full gate covers this tree
- 2026-11-25T17:14:24Z done
- 2026-11-25T17:14:35Z committed 3984b7504 (6 files)
- 2026-11-25T17:42:23Z lane removed: ~/.claude/foreman.lanes/T-5148 (branch foreman/T-5148 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5150 [FEATURE M, planned, 1 steps] Cells as data: grid and frames for TypeScript surfaces
- T-5155 [FEATURE M, planned, 1 steps] The page plays the kit SMIL; the old marks retired
- T-5157 [FEATURE M, planned, 1 steps] sampo panels live and --cells: the feed drawn from this machine
- decision 2026-11-07: [costly] T-3571: speed Sampo up with a native Rust fast path for the per-call hot paths (hook dispatch, guard, statusline, ui, next) plus a state in…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Preflight
Changed in scope since this was planned (2026-11-19): plugin/lib/sampo/panelterm.py; re-ground the plan against them before editing
## Lessons
- A refusal list keyed on local names misses prefixed attributes, and removing an element drops its tail text: test both when a parser edits a tree
## Files touched
- plugin/tests/test_panel_motion.py
- plugin/lib/sampo/panelmotion.py
- plugin/lib/sampo/panelterm.py
- plugin/tests/test_panels_term.py
- docs/map/files-lib-3.md
