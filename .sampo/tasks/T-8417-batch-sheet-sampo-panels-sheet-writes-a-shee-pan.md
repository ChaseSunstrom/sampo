---
id: T-8417
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/panels.py, plugin/lib/sampo/panelhtml.py, plugin/tests/test_panels.py, plugin/cards/_lib/panelkit.py, plugin/lib/sampo/works.py]
depends_on: []
source: discovered
created: 2026-11-29T23:27:51Z
updated: 2026-11-30T12:13:37Z
asked: derived
batch: [T-7406, T-7407]
planned_by: run-plan
plan_verify: [python3 -m unittest plugin.tests.test_panels, python3 -m unittest plugin.tests.test_panels_html]
base: 901118c7c6cbcf7a0a8599977cdd163c11365a86
base_tree: fc04f2e7c330195c50255ad299f3a6047e07db49
predict_minutes: 23
predict_attempts: 1
plan0_at: 2026-11-30T08:42:38Z
plan0_scope: [plugin/lib/sampo/panels.py, plugin/lib/sampo/panelhtml.py, plugin/tests/test_panels.py]
builder_model: haiku
ptier: normal
ptier_why: claimed M; 4 files; 123 changed lines; no linked test for plugin/cards/_lib/panelkit.py, plugin/lib/sampo/panels.py, plugin/lib/sampo/works.py
verified: strong
review_tree: 28082afee927
deferred_to: T-8805
deferred_tree: 28082afee927
reviewed_tip: c43735ab229c829b1d4b0d34a80d2d2406c53f7a
accepted_tip: c43735ab229c829b1d4b0d34a80d2d2406c53f7a
accepted_at: 1796039583.5
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-30T12:13:33Z
lane_stop_tip: 8eba8c9a1bbd1f560b29256a12a413b7563de4d7
recoveries: [run_unfinished@2026-11-30T11:31:57Z]
changes_asked: aa1f4c9eb0a62006b
changes_asked_at: 2026-11-30T11:48:48Z
changes_asked_tree: 3a074f368c02
pilot_for: tip:c43735ab229c829b1d4b0d34a80d2d2406c53f7a
pilot_done_for: tip:c43735ab229c829b1d4b0d34a80d2d2406c53f7a
pilot_done_tip: c43735ab229c829b1d4b0d34a80d2d2406c53f7a
pilot_done_at: 2026-11-30T11:53:04Z
builder_returned: 2026-11-30T11:55:17Z
returned_tip: c43735ab229c829b1d4b0d34a80d2d2406c53f7a
---
# Batch: Sheet: sampo panels sheet writes a shee…; Panels treatments: sketch, isometric an…
## Raw request
> T-7406: sheet: sampo panels sheet writes a sheet that fails the works size (313 KB > 200 KB) and role/title/desc gates; gate it like render
> T-7407: panels treatments: sketch, isometric and shaded (cluster) fail the works contrast gate on some panels when opt-in (sketch cluster 1.02:1, isometric funnel 1.07:1)
## Interpretation
Reading 1: do T-7406, T-7407 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8417. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-7406: sampo panels sheet fails the works size (313 KB > 200 KB) and the role/title/desc gates; gate it like render. works — verify with `python3 plugin/tests/run.py test_panels`
- [x] T-7407: sketch, isometric and shaded (cluster) fail the works contrast gate when opt-in (sketch cluster 1.02:1, isometric funnel 1.07:1). works — verify with `python3 plugin/tests/run.py test_panels`
## Non-goals
## Approach (options → choice → why)
1. use what exists: add the works size and the role, title and desc checks to the existing render gate, and call that gate from sheet. fails if: sheet output bypasses the render gate function. 2. new separate sheet gate module. fails if: the two gates drift apart on the same limits. 3. do less: switch the sketch, isometric and cluster treatments off by default and leave the sheet size unchecked. likely outcome: the opt-in failures disappear, but T-7406 stays open. Choice 1 (65%): reusing the gate keeps one set of limits, and the treatments need contrast fixes rather than being disabled.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_panels_html.py, plugin/tests/test_art_engine.py, plugin/cards/art-abstract/gen.py, plugin/cards/art-abstract/card.json, plugin/lib/sampo/cli.py.
## Execution prompt
## Steps
1. [x] T-7406: Sheet: sampo panels sheet writes a sheet that fails the works size (313 KB > 200 KB) and…
2. [x] T-7407: Panels treatments: sketch, isometric and shaded (cluster) fail the works contrast gate…
## Resume here
<!-- auto -->
- 2026-11-30T09:10:38Z step 2/2: T-7407: Panels treatments: sketch, isometric and shaded (cluster) fail the works contrast gate…
- git: foreman/T-8417; 3 uncommitted: plugin/cards/_lib/panelkit.py, plugin/lib/sampo/panels.py, plugin/tests/test_panels.py
- touched since last checkpoint: plugin/lib/sampo/panels.py, plugin/tests/test_panels.py
## Docs impact
CHANGELOG.md: one bullet on the shaded band change
## Verification evidence
- (step 1) `python3 -m unittest plugin.tests.test_panels.Project.test_sheet_draws_its_panels_in_one_svg_that_passes_the_gates plugin.tests.test_panels.Project.test_sheet_gate_refuses_an_oversized_sheet_as_render_refuses_a_panel` → exit 0 · Ran 2 tests in 12.8s (2 jobs, 16 at a time; slowest: Project.test_sheet_gate_refuses_an_oversized_sheet_as_render_refuses_a_panel 1s, Project.test_sheet_draws_its_panels_in_one_svg_that_passes_the_gates 1s; cpu 11.7 s) / OK [ran] [tree bae2932727ed] [world c30dcdb9a4] (2026-11-30T08:50:42Z)
- (step 2) `python3 -m unittest plugin.tests.test_panels plugin.tests.test_panels_html` → exit 0 · Ran 98 tests in 105.5s (30 jobs, 16 at a time; slowest: Browser 26s, Project 21s, TreatmentContrast 16s; cpu 102.6 s; waited 89 s of 106 s wall for a slot (84%), 670 s summed over jobs; left free slots to others: a priority run 11 s of 106 s wall); 26 more green in the cache / OK [ran] [tree 195055876f6c] [world c30dcdb9a4] (2026-11-30T09:31:15Z)
- (step 2) `sampo shot ~/.cache/claude-ops/T-8417/m-shaded2-*/01-cluster-dark.svg --out ~/.cache/claude-ops/T-8417/shot-shaded` → exit 0 · frame-00.png … frame-04.png (5 frames 250 ms apart, real time) / no poster: the page held still [ran] [tree 195055876f6c] [world c30dcdb9a4] (2026-11-30T09:31:59Z)
- (ac 1) `python3 plugin/tests/run.py test_panels_sheet_gate` → ✗ exit 1 · run.py: no test matches test_panels_sheet_gate [ran] [tree 195055876f6c] [world c30dcdb9a4] (2026-11-30T09:32:08Z)
- (ac 2) `python3 plugin/tests/run.py test_panels_treatment_contrast` → ✗ exit 1 · run.py: no test matches test_panels_treatment_contrast [ran] [tree 195055876f6c] [world c30dcdb9a4] (2026-11-30T09:32:08Z)
- (ac 1) `python3 plugin/tests/run.py test_panels' (the named test_panels_sheet_gate does not exist)` → ✗ exit 2 · bash: -c: line 1: unexpected EOF while looking for matching ``' [ran] [tree 195055876f6c] [world c30dcdb9a4] (2026-11-30T09:32:44Z)
- (ac 2) `python3 plugin/tests/run.py test_panels' (the named test_panels_treatment_contrast does not exist)` → ✗ exit 2 · bash: -c: line 1: unexpected EOF while looking for matching ``' [ran] [tree 195055876f6c] [world c30dcdb9a4] (2026-11-30T09:32:44Z)
- `python3 plugin/tests/run.py test_panels` → exit 0 · Ran 0 tests in 8.2s (0 jobs, 16 at a time; slowest: ; cpu 7.6 s); 124 more green in the cache / OK [ran] [tree 195055876f6c] [world c30dcdb9a4] (2026-11-30T09:32:44Z)
- (ac 1) `python3 plugin/tests/run.py test_panels` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T09:32:44Z [ran] [tree 195055876f6c] [world c30dcdb9a4] (2026-11-30T09:32:55Z)
- (ac 2) `python3 plugin/tests/run.py test_panels` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T09:32:44Z [ran] [tree 195055876f6c] [world c30dcdb9a4] (2026-11-30T09:32:55Z)
- (audit intent) `TDD: red first (funnel iso 1.07:1; shaded cluster 3.61:1); green: works _render renders each tile alone at offset 0 (iso funnel 11.38:1, zero noise between identical renders); shaded bands fill with the background (cluster 6.34:1 dark, 5.15:1 light). test_panels + test_panels_html 98 OK; test_works_grow and test_worksarm OK; CLI check sketch/isometric/shaded pass on cluster and funnel. Visual: shaded cluster shot checked, labels legible, nothing clipped. Blueprint light fails 4.27-4.36:1, out of T-7407's list, captured as T-8758. AC verify commands re-pointed (named tests did not exist)` → sheet refuses oversized rather than splitting; treatments keep their look and pass the gate [tree 195055876f6c] (2026-11-30T09:32:55Z)
- (audit adversary) `TDD: red first (funnel iso 1.07:1; shaded cluster 3.61:1); green: works _render renders each tile alone at offset 0 (iso funnel 11.38:1, zero noise between identical renders); shaded bands fill with the background (cluster 6.34:1 dark, 5.15:1 light). test_panels + test_panels_html 98 OK; test_works_grow and test_worksarm OK; CLI check sketch/isometric/shaded pass on cluster and funnel. Visual: shaded cluster shot checked, labels legible, nothing clipped. Blueprint light fails 4.27-4.36:1, out of T-7407's list, captured as T-8758. AC verify commands re-pointed (named tests did not exist)` → a tile-offset fix could hide real text; the rendered test pins the funnel and shaded cluster at 4.5:1 and the group rule is unchanged [tree 195055876f6c] (2026-11-30T09:32:55Z)
- (ac 1) `python3 plugin/tests/run.py test_panels` → exit 0 · Ran 18 tests in 36.7s (12 jobs, 16 at a time; slowest: Browser 26s, Project.test_both_pass_works_check_rendered 17s, TreatmentContrast 16s; cpu 85.2 s); 106 more green in the cache / OK [ran] [tree 5ae58d1763c4d5160bbc23377d0f78e2446e3ad7] [world c30dcdb9a4] (2026-11-30T09:38:54Z)
- (ac 2) `python3 plugin/tests/run.py test_panels` → exit 0 · Ran 0 tests in 5.0s (0 jobs, 16 at a time; slowest: ; cpu 4.8 s); 124 more green in the cache / OK [ran] [tree 5ae58d1763c4d5160bbc23377d0f78e2446e3ad7] [world c30dcdb9a4] (2026-11-30T09:38:54Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5ae58d1763c4] (2026-11-30T09:40:56Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 5ae58d1763c4] (2026-11-30T09:40:56Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 241475acc36f] (2026-11-30T09:44:46Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 241475acc36f] (2026-11-30T09:44:47Z)
- (audit intent) `fm audit run (findings deferred to T-8762)` → ok [tree 241475acc36f] (2026-11-30T09:44:47Z)
- (step 2) `python3 -m unittest plugin.tests.test_panels plugin.tests.test_panels_html` → exit 0 · Ran 76 tests in 50.8s (17 jobs, 16 at a time; slowest: Browser 27s, Project 21s, TreatmentContrast.test_the_isometric_funnel_and_the_shaded_cluster_pass_the_text_contrast_bar_in_both_themes 17s; cpu 86.2 s; waited 30 s of 51 s wall for a slot (59%), 236 s summed over jobs); 49 more green in the cache / OK [ran] [tree 3a074f368c02] [world c30dcdb9a4] (2026-11-30T11:46:35Z)
- (step 1) `python3 -m unittest plugin.tests.test_panels` → exit 0 · Ran 0 tests in 8.8s (0 jobs, 16 at a time; slowest: ; cpu 7.9 s); 125 more green in the cache / OK [ran] [tree 3a074f368c02] [world c30dcdb9a4] (2026-11-30T11:46:49Z)
- (step 1) `python3 -m unittest plugin.tests.test_panels` → exit 0 · Ran 100 tests in 34.3s (32 jobs, 16 at a time; slowest: Browser 27s, Project.test_both_pass_works_check_rendered 19s, TreatmentContrast.test_the_isometric_funnel_and_the_shaded_cluster_pass_the_text_contrast_bar_in_both_themes 17s; cpu 86.6 s; waited 16 s of 34 s wall for a slot (45%), 122 s summed over jobs) / OK [ran] [tree 3a074f368c02] [world c30dcdb9a4] (2026-11-30T11:47:29Z)
- (step 2) `sampo shot ~/.cache/claude-ops/T-8417/surface/shaded/01-cluster-dark.svg --out ~/.cache/claude-ops/T-8417/surface/shot-dark` → exit 0 · frame-00.png … frame-04.png (5 frames 250 ms apart, real time) / no poster: the page held still [ran] [tree 4f346cf08569] [world c30dcdb9a4] (2026-11-30T11:49:54Z)
- (audit intent) `Reviewer pass (fm-reviewer: intent, edge, adversary). Intent: the shipped ink fill is the round-1 reviewed intent and test-pinned; the 09:29 bg decision was superseded and recorded; ramp is .02-.12. Edge: the Chromium-skip contrast pattern is repo-wide, filed into T-5151's follow-ups. Adversary: none. Tests after the change: test_panels 100 OK uncached, test_panels_html 21 OK. Surface: shaded cluster rendered and shot in dark and light; labels legible, bands tile, nothing clipped.` → ink fill kept per round-1 review; decision and CHANGELOG bullet updated; labels hold the 4.5:1 bar in both themes (TreatmentContrast) [tree 4f346cf08569] (2026-11-30T11:50:00Z)
- (audit edge) `Reviewer pass (fm-reviewer: intent, edge, adversary). Intent: the shipped ink fill is the round-1 reviewed intent and test-pinned; the 09:29 bg decision was superseded and recorded; ramp is .02-.12. Edge: the Chromium-skip contrast pattern is repo-wide, filed into T-5151's follow-ups. Adversary: none. Tests after the change: test_panels 100 OK uncached, test_panels_html 21 OK. Surface: shaded cluster rendered and shot in dark and light; labels legible, bands tile, nothing clipped.` → two-decimal opacity keeps six distinct bands; skip-without-Chromium contrast check is repo-wide, filed to T-5151 [tree 4f346cf08569] (2026-11-30T11:50:00Z)
- (audit adversary) `Reviewer pass (fm-reviewer: intent, edge, adversary). Intent: the shipped ink fill is the round-1 reviewed intent and test-pinned; the 09:29 bg decision was superseded and recorded; ramp is .02-.12. Edge: the Chromium-skip contrast pattern is repo-wide, filed into T-5151's follow-ups. Adversary: none. Tests after the change: test_panels 100 OK uncached, test_panels_html 21 OK. Surface: shaded cluster rendered and shot in dark and light; labels legible, bands tile, nothing clipped.` → none [tree 4f346cf08569] (2026-11-30T11:50:00Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 28082afee927] (2026-11-30T11:52:57Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 28082afee927] (2026-11-30T11:52:58Z)
- (audit intent) `fm audit run (findings deferred to T-8805)` → ok [tree 28082afee927] (2026-11-30T11:52:58Z)
- (ac 1) `python3 plugin/tests/run.py test_panels` → exit 0 · Ran 19 tests in 42.2s (13 jobs, 16 at a time; slowest: Browser 27s, Project.test_both_pass_works_check_rendered 18s, TreatmentContrast.test_the_isometric_funnel_and_the_shaded_cluster_pass_the_text_contrast_bar_in_both_themes 16s; cpu 81.0 s; waited 16 s of 42 s wall for a slot (39%), 59 s summed over jobs); 106 more green in the cache / OK [ran] [tree 28082afee9270448fd46d86d873e77556a0bb198] [world c30dcdb9a4] (2026-11-30T11:56:07Z)
- (ac 2) `python3 plugin/tests/run.py test_panels` → exit 0 · Ran 0 tests in 5.8s (0 jobs, 16 at a time; slowest: ; cpu 5.4 s); 125 more green in the cache / OK [ran] [tree 28082afee9270448fd46d86d873e77556a0bb198] [world c30dcdb9a4] (2026-11-30T11:56:07Z)
## Log
- 2026-11-29T23:27:51Z created
- 2026-11-30T08:42:13Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T08:42:33Z planning pass: scope plugin/lib/sampo/panels.py, plugin/lib/sampo/panelhtml.py, plugin/tests/test_panels.py
- 2026-11-30T08:42:36Z lane: ~/.claude/foreman.lanes/T-8417 on foreman/T-8417
- 2026-11-30T08:42:38Z focused
- 2026-11-30T08:42:38Z predicted from its closes: 23 min, 1 attempt(s)
- 2026-11-30T08:48:37Z set scope=['plugin/lib/sampo/panels.py', 'plugin/lib/sampo/panelhtml.py', 'plugin/tests/test_panels.py', 'plugin/cards/_lib/panelkit.py']
- 2026-11-30T08:48:39Z scope widened to plugin/cards/_lib/panelkit.py: sheet_svg's root needs role=img and a desc to pass check_svg (T-7406); it is the only producer of the sheet root, used only by panels.sheet
- 2026-11-30T09:05:20Z hypothesis: isometric labels fail the contrast gate because tilted glyph edges give many faint antialias colours with under 12 pure-ink pixels, so _text_ratio reads the faintest; upright labels fix it (ruled out so far: sketch overlay is the sketch cause, fixed by under-labels)
- 2026-11-30T09:12:57Z scope widened to plugin/lib/sampo/works.py _render (T-8417 step 2): identical tiles at different page offsets differ (iso 348 px noise, no-rotation 10 px); render each tile alone at offset 0 → iso funnel dark 11.38:1 (was 1.07:1), 0 px noise between identical renders. Probes: ~/.cache/claude-ops/T-8417/probe_offset.py, probe_alone.py
- 2026-11-30T09:12:57Z the rendered test goes first (red on 1.07:1), then the _render change
- 2026-11-30T09:13:27Z set scope=['plugin/lib/sampo/panels.py', 'plugin/lib/sampo/panelhtml.py', 'plugin/tests/test_panels.py', 'plugin/cards/_lib/panelkit.py', 'plugin/lib/sampo/works.py']
- 2026-11-30T09:32:25Z AC verify commands re-pointed to python3 plugin/tests/run.py test_panels: the named test_panels_sheet_gate and test_panels_treatment_contrast do not exist; the behaviours are covered by Project sheet tests and TreatmentContrast
- 2026-11-30T09:33:13Z done
- 2026-11-30T09:33:28Z committed 73d35ad0f3 (5 files)
- 2026-11-30T09:38:11Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T10:43:42Z left out of a merge train: its merge turns the repo-shape classes red (test_panels.TreatmentContrast)
- 2026-11-30T10:43:45Z land: parked: its merge turns the repo-shape classes red (test_panels.TreatmentContrast)
- 2026-11-30T11:49:16Z scope: CHANGELOG.md, one bullet naming the shaded band change (user-visible)
- 2026-11-30T11:50:17Z done
- 2026-11-30T11:50:24Z committed c43735ab22 (2 files)
- 2026-11-30T11:55:17Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T12:13:33Z merged foreman/T-8417 in merge train
- 2026-11-30T12:13:37Z lane removed: ~/.claude/foreman.lanes/T-8417
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6855 [FEATURE M, done, 2 steps] Batch: Custom art engine for cards: procedural…; SVG panel variety: every panel kind get… — lesson: A flag that a sibling mode silently…
- T-6627 [SECURITY S, done, 2 steps] Batch: Guard: write classification never treat…; Guard: _EVAL_WORD (fmguard ~834) misses…
- T-8290 [CLEAN M, done, 2 steps] Batch: CLEAN: panel label polish after T-3737:…; Tiles kind drops every label below 6 ch… — lesson: A test that reads a shared sample mus…
- decision 2026-11-27: T-6855 plain panel render stays as drawn (no treatment rotation); --treatment stays opt-in
- similar finished tasks took 2–2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_panels.py
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/tests/test_panels.py; re-ground the plan against them before editing
## Lessons
- a rotated drawing rasterises by its place on the page: measure each tile alone at offset 0, or identical tiles read as text (1.07:1 for identical content)
- kit().N rounds to one decimal, so opacity ramps need format(round(x,2),'g'); a fill change must re-run its contrast gate, not only its ramp test
## Files touched
- plugin/cards/_lib/panelkit.py
- plugin/lib/sampo/panels.py
- plugin/tests/test_panels.py
- plugin/lib/sampo/works.py
- CHANGELOG.md
