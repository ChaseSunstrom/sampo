---
id: T-5552
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T04:05:33Z
updated: 2026-11-22T12:09:42Z
builder_model: haiku
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 62
predict_attempts: 1
plan0_at: 2026-11-22T04:06:36Z
plan0_scope: []
builder_returned: 2026-11-22T04:24:51Z
reviewed_tip: 39fda90bbf3d88858eb80887d022eafc992cf72c
accepted_at: 1795329930.7
lane_stop: merged 2026-11-22T08:00:20Z
verified: strong
---
# Trunk red in three places: test_panels_term (an <animateTransform> in a panel SVG raises in the terminal renderer), test_kalevala_landed.Landed (select.md names GIANT T-0001 for a gen with none), test_readme_claims panels count 0 (register.tsx has no const ORDER)
## Raw request
> Trunk red in three places: test_panels_term (an <animateTransform> in a panel SVG raises in the terminal renderer), test_kalevala_landed.Landed (select.md names GIANT T-0001 for a gen with none), test_readme_claims panels count 0 (register.tsx has no const ORDER)
## Interpretation
1. Trunk (foreman/build) fails three test classes that block hand closes at every land boundary (T-3734, T-3737 and others re-run them and stay open): (a) test_panels_term.Look and .Width raise ValueError '<animateTransform> can't be drawn in a terminal' because plugin/lib/sampo/works.py now emits SMIL animateTransform in a panel SVG and plugin/lib/sampo/panelterm.py refuses any element it does not know; (b) test_kalevala_landed.Landed.test_a_gen_with_no_giant_task_says_so_and_still_selects finds 'Landed: GIANT T-0001 ...' in select.md for a gen that recorded no GIANT task, most likely since the T-3843 merge (c46fb91df) changed how select finds the gen's GIANT task; (c) test_readme_claims.ReadmeClaims.test_live_sources_are_found(name='panels') counts 0 because the test still reads mods/foreman-ui/hooks/register.tsx and its const ORDER, and the mod is now mods/sampo-ui. Done when all three classes pass on the lane's tree, each fixed at its cause, no assertion weakened.
2. A wider reading, a full SMIL player for the terminal: that is T-5148, kept separate; here the terminal draws the static (first) frame.
## Assumptions (confidence)
## Acceptance criteria
- [x] the three classes are green on the lane's tree — verify with `python3 plugin/tests/run.py test_panels_term test_kalevala_landed test_readme_claims`
- [x] a panel SVG with SMIL animation draws in the terminal from its static frame, identically on a second run — verify with `python3 plugin/tests/run.py test_panels_term`
- [x] a Kalevala gen with no GIANT task records 'Landed: no GIANT task recorded for gen N' and still selects — verify with `python3 plugin/tests/run.py test_kalevala_landed`
- [x] the README claims test finds the live panel count in the current mod — verify with `python3 plugin/tests/run.py test_readme_claims`
## Non-goals
## Approach (options → choice → why)
1) Fix each at its cause in one lane: panelterm.py treats SMIL animation elements (animate, animateTransform, animateMotion, set) as no-ops and draws the element's static attributes (the frame at time 0), so a second run is identical; kalevala select finds the GIANT task only among tasks recorded for that gen (read the T-3843 diff with git show c46fb91df -- plugin/lib/sampo, restore the per-gen filter); test_readme_claims reads the live mod path (mods/sampo-ui/hooks/register.tsx or wherever the panel order now lives, found with grep), keeping its >0 assertion. Fails if the panel order no longer exists as a list anywhere: then count the registered panels the mod exports and say so in the test's docstring.
2) use what exists: T-5148's planned SMIL player would draw animations at any phase; borrowing its phase-0 rule is the static frame. Fails alone: T-5148 is unbuilt and larger; here only phase 0 is needed.
3) do less: skip the three classes in run.py's known-red list. Fails: a muted check catches nothing, and every hand close citing these modules stays open.
Choice 1 (85%): three small causes, each visible in the failure text; one lane, tests unchanged except the readme test's path.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, plugin/lib/sampo/worksgrow.py, plugin/tests/test_works_grow.py, MASTER.md, plugin/tests/test_design_works.py.
## Execution prompt
## Steps
1. [x] find each cause (git log -S on the moved names), fix at the cause, run the criterion
2. [x] run the three classes and read each failure; git show c46fb91df -- plugin/lib/sampo for the Kalevala change; grep the mods for the panel order
3. [x] fix panelterm.py (SMIL elements are no-ops), the Kalevala select filter, and test_readme_claims' mod path; add a test in test_panels_term for an animateTransform child
4. [x] run the three criteria plus test_panels and test_kalevala
## Resume here
<!-- auto -->
- 2026-11-22T04:10:51Z step 3/4: fix panelterm.py (SMIL elements are no-ops), the Kalevala select filter, and test_readme_claims' mod path; add a test in test_panels_term for an animateTransform child
- git: worktree-agent-a7a2cd1b5915e9efb; 2 uncommitted: plugin/lib/sampo/panelterm.py, plugin/tests/test_panels_term.py
- touched since last checkpoint: plugin/tests/test_panels_term.py, plugin/lib/sampo/panelterm.py
## Docs impact
none: the panelterm module docstring already records the static frame and arc flattening; no docs or map changed
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_panels_term test_kalevala_landed test_readme_claims` → ✗ exit 1 · Ran 26 tests in 20.8s (4 jobs, 16 at a time; slowest: Landed 4s, Look 2s, Width 2s; cpu 13.9 s); 6 more green in the cache / FAILED (4 classes: test_kalevala_landed.Landed, test_panels_term.Look, test_panels_term.Width, test_readme_claims.ReadmeClaims) [ran] [tree c536fea483cc] [world c30dcdb9a4] (2026-11-22T04:07:05Z)
- (step 1) `python3 plugin/tests/run.py test_panels_term -k test_an_svg_animation` → ✗ exit 1 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: Raster 0s; cpu 1.1 s) / FAILED (1 classes: test_panels_term.Raster) [ran] [tree 8a3d6d8435f3] [world c30dcdb9a4] (2026-11-22T04:09:22Z)
- (ac 2) `python3 plugin/tests/run.py test_panels_term` → ✗ exit 1 · Ran 15 tests in 25.7s (4 jobs, 16 at a time; slowest: Look 2s, Width 2s, Cli 1s; cpu 12.5 s; waited 8 s of 26 s wall for a slot (32%), 15 s summed over jobs) / FAILED (2 classes: test_panels_term.Look, test_panels_term.Width) [ran] [tree abe61afd5d9e] [world c30dcdb9a4] (2026-11-22T04:09:57Z)
- (ac 2) `python3 plugin/tests/run.py test_panels_term` → exit 0 · Ran 15 tests in 24.0s (4 jobs, 16 at a time; slowest: Look 8s, Width 5s, Cli 1s; cpu 20.4 s) / OK [ran] [tree aa4170c4dfd7] [world c30dcdb9a4] (2026-11-22T04:12:11Z)
- (step 3) `python3 plugin/tests/run.py test_panels_term` → exit 0 · Ran 15 tests in 24.0s (4 jobs, 16 at a time; slowest: Look 8s, Width 5s, Cli 1s; cpu 20.4 s) / OK [ran] [tree aa4170c4dfd7] [world c30dcdb9a4] (2026-11-22T04:12:11Z)
- (step 3) `python3 plugin/tests/run.py test_panels_term` → exit 0 · Ran 4 tests in 21.1s (4 jobs, 16 at a time; slowest: Look.test_the_depth_follows_the_terminal 5s, Look.test_titles_labels_and_stats_are_real_text 4s, Look.test_fills_are_true_colour_half_blocks_and_thin_lines_braille 2s; cpu 15.8 s); 11 more green in the cache / OK [ran] [tree aa4170c4dfd7] [world c30dcdb9a4] (2026-11-22T04:12:49Z)
- (ac 1) `python3 plugin/tests/run.py test_panels_term test_kalevala_landed test_readme_claims` → exit 0 · Ran 18 tests in 22.9s (2 jobs, 16 at a time; slowest: Landed 6s, ReadmeClaims 1s; cpu 12.7 s; waited 6 s of 23 s wall for a slot (25%), 6 s summed over jobs); 15 more green in the cache / OK [ran] [tree 778af69d9429] [world c30dcdb9a4] (2026-11-22T04:13:47Z)
- (ac 2) `python3 plugin/tests/run.py test_panels_term test_kalevala_landed test_readme_claims` → exit 0 · Ran 18 tests in 22.9s (2 jobs, 16 at a time; slowest: Landed 6s, ReadmeClaims 1s; cpu 12.7 s; waited 6 s of 23 s wall for a slot (25%), 6 s summed over jobs); 15 more green in the cache / OK [ran] [tree 778af69d9429] [world c30dcdb9a4] (2026-11-22T04:13:47Z)
- (ac 3) `python3 plugin/tests/run.py test_panels_term test_kalevala_landed test_readme_claims` → exit 0 · Ran 18 tests in 22.9s (2 jobs, 16 at a time; slowest: Landed 6s, ReadmeClaims 1s; cpu 12.7 s; waited 6 s of 23 s wall for a slot (25%), 6 s summed over jobs); 15 more green in the cache / OK [ran] [tree 778af69d9429] [world c30dcdb9a4] (2026-11-22T04:13:47Z)
- (ac 4) `python3 plugin/tests/run.py test_panels_term test_kalevala_landed test_readme_claims` → exit 0 · Ran 18 tests in 22.9s (2 jobs, 16 at a time; slowest: Landed 6s, ReadmeClaims 1s; cpu 12.7 s; waited 6 s of 23 s wall for a slot (25%), 6 s summed over jobs); 15 more green in the cache / OK [ran] [tree 778af69d9429] [world c30dcdb9a4] (2026-11-22T04:13:47Z)
- (step 4) `python3 plugin/tests/run.py test_panels_term test_kalevala_landed test_readme_claims` → exit 0 · Ran 18 tests in 22.9s (2 jobs, 16 at a time; slowest: Landed 6s, ReadmeClaims 1s; cpu 12.7 s; waited 6 s of 23 s wall for a slot (25%), 6 s summed over jobs); 15 more green in the cache / OK [ran] [tree 778af69d9429] [world c30dcdb9a4] (2026-11-22T04:13:47Z)
- (ac 1) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_panels_term test_kalevala_landed test_readme_claims` → exit 0 · Ran 33 tests in 25.9s (12 jobs, 16 at a time; slowest: Look.test_the_depth_follows_the_terminal 8s, Landed 6s, Width.test_every_kind_fills_exactly_the_width_at_80_and_160 5s; cpu 19.0 s; waited 19 s of 26 s wall for a slot (73%), 134 s summed over jobs) / OK [ran] [tree 778af69d9429] [world c30dcdb9a4] (2026-11-22T04:14:28Z)
- (ac 2) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_panels_term test_kalevala_landed test_readme_claims` → exit 0 · Ran 33 tests in 25.9s (12 jobs, 16 at a time; slowest: Look.test_the_depth_follows_the_terminal 8s, Landed 6s, Width.test_every_kind_fills_exactly_the_width_at_80_and_160 5s; cpu 19.0 s; waited 19 s of 26 s wall for a slot (73%), 134 s summed over jobs) / OK [ran] [tree 778af69d9429] [world c30dcdb9a4] (2026-11-22T04:14:28Z)
- (ac 3) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_panels_term test_kalevala_landed test_readme_claims` → exit 0 · Ran 33 tests in 25.9s (12 jobs, 16 at a time; slowest: Look.test_the_depth_follows_the_terminal 8s, Landed 6s, Width.test_every_kind_fills_exactly_the_width_at_80_and_160 5s; cpu 19.0 s; waited 19 s of 26 s wall for a slot (73%), 134 s summed over jobs) / OK [ran] [tree 778af69d9429] [world c30dcdb9a4] (2026-11-22T04:14:28Z)
- (ac 4) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_panels_term test_kalevala_landed test_readme_claims` → exit 0 · Ran 33 tests in 25.9s (12 jobs, 16 at a time; slowest: Look.test_the_depth_follows_the_terminal 8s, Landed 6s, Width.test_every_kind_fills_exactly_the_width_at_80_and_160 5s; cpu 19.0 s; waited 19 s of 26 s wall for a slot (73%), 134 s summed over jobs) / OK [ran] [tree 778af69d9429] [world c30dcdb9a4] (2026-11-22T04:14:28Z)
- (step 3) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_panels_term test_kalevala_landed test_readme_claims` → exit 0 · Ran 33 tests in 12.1s (12 jobs, 16 at a time; slowest: Look.test_the_depth_follows_the_terminal 4s, Landed 4s, Look.test_titles_labels_and_stats_are_real_text 4s; cpu 17.6 s; waited 9 s of 12 s wall for a slot (76%), 49 s summed over jobs) / OK [ran] [tree 778af69d9429] [world c30dcdb9a4] (2026-11-22T04:14:46Z)
- (step 4) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_panels test_kalevala test_kalevala_giant` → exit 0 · Ran 251 tests in 178.6s (49 jobs, 16 at a time; slowest: Project.test_both_pass_works_check_rendered 25s, Browser 24s, KalevalaStep 22s; cpu 88.2 s; waited 176 s of 179 s wall for a slot (99%), 1785 s summed over jobs) / OK [ran] [tree 778af69d9429] [world c30dcdb9a4] (2026-11-22T04:20:06Z)
- `python3 plugin/tests/run.py test_panels_term test_kalevala_landed test_readme_claims` → ✗ exit 1 · Ran 15 tests in 32.4s (10 jobs, 16 at a time; slowest: Cli 1s, Look.test_fills_are_true_colour_half_blocks_and_thin_lines_braille 1s, Look.test_titles_labels_and_stats_are_real_text 1s; cpu 18.1 s); 18 more green in the cache / FAILED (6 classes: test_panels_term.Look.test_the_depth_follows_the_terminal, test_panels_term.Look.test_titles_labels_and_stats_are_real_text, test_panels_term.Width.test_a_second_run_is_identical, test_panels_term.Width.test_every_kind_fills_exactly_the_width_at_80_and_160, test_panels_term.Look.test_fills_are_true_colour_half_blocks_and_thin_lines_braille, +1 more) (start tree + this task's tests) [ran] [tree 778af69d9429] [world c30dcdb9a4] (2026-11-22T04:20:52Z)
- `python3 plugin/tests/run.py test_panels_term test_kalevala_landed test_readme_claims` → exit 0 · Ran 0 tests in 7.5s (0 jobs, 16 at a time; slowest: ; cpu 4.8 s); 33 more green in the cache / OK [ran] [tree 778af69d9429] [world c30dcdb9a4] (2026-11-22T04:20:52Z)
- (step 3) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_panels_term test_kalevala_landed test_readme_claims` → exit 0 · Ran 34 tests in 10.3s (6 jobs, 16 at a time; slowest: Look 9s, Width 6s, Landed 3s; cpu 16.6 s) / OK [ran] [tree ad5408fa1224] [world c30dcdb9a4] (2026-11-22T04:21:42Z)
- `python3 plugin/tests/run.py test_panels_term test_kalevala_landed test_readme_claims` → ✗ exit 1 · Ran 16 tests in 98.4s (10 jobs, 16 at a time; slowest: Cli 1s, Look.test_fills_are_true_colour_half_blocks_and_thin_lines_braille 1s, Width.test_every … wall for a slot (75%), 153 s summed over jobs); 18 more green in the cache / FAILED (6 classes: test_panels_term.Look.test_fills_are_true_colour_half_blocks_and_thin_lines_braille, test_panels_term.Look.test_titles_labels_and_stats_are_real_text, test_panels_term.Width.test_every_kind_fills_exactly_the_width_at_80_and_160, test_panels_term.Width.test_a_second_run_is_identical, test_panels_term.Look.test_the_depth_follows_the_terminal, +1 more) (start tree + this task's tests) [ran] [tree ad5408fa1224] [world c30dcdb9a4] (2026-11-22T04:24:09Z)
- `python3 plugin/tests/run.py test_panels_term test_kalevala_landed test_readme_claims` → exit 0 · Ran 16 tests in 42.9s (4 jobs, 16 at a time; slowest: Look 12s, Width 9s, Cli 1s; cpu 23.3 s; waited 20 s of 43 s wall for a slot (47%), 61 s summed over jobs); 18 more green in the cache / OK [ran] [tree ad5408fa1224] [world c30dcdb9a4] (2026-11-22T04:24:09Z)
- (audit intent) `the lead read the lane's diff (4 files, +96/-10) and the builder's report on 2026-11-21` → approve: all three classes are fixed at their causes (SMIL drawn at rest, arcs flattened, the README panel reader follows BUILT in mods/sampo-ui, the Kalevala fixture fails GIANT creation since T-5014 always creates one); no assertion weakened [tree ad5408fa1224] (2026-11-22T04:25:42Z)
- (audit adversary) `the lead read the lane's diff (4 files, +96/-10) and the builder's report on 2026-11-21` → approve: arc numbers must be finite, flags 0 or 1, radii outside 1e-9..1e9 fall back to the chord; nothing untrusted reaches a shell [tree ad5408fa1224] (2026-11-22T04:25:42Z)
- (audit edge) `the lead read the lane's diff (4 files, +96/-10) and the builder's report on 2026-11-21` → approve with nits: SMIL set/begin timing is ignored (the static frame is the element's own attributes); degenerate arcs are tested [tree ad5408fa1224] (2026-11-22T04:25:43Z)
- (audit operator) `the lead read the lane's diff (4 files, +96/-10) and the builder's report on 2026-11-21` → approve: test and terminal-render paths only; no hook or scheduled cost [tree ad5408fa1224] (2026-11-22T04:25:43Z)
- (audit maintainer) `the lead read the lane's diff (4 files, +96/-10) and the builder's report on 2026-11-21` → approve with nits: arc flattening is checked by cell widths and no-crash cases, not reference geometry; a full SMIL player stays T-5148 [tree ad5408fa1224] (2026-11-22T04:25:43Z)
- (ac 1) `python3 plugin/tests/run.py test_panels_term test_kalevala_landed test_readme_claims` → exit 0 · Ran 23 tests in 22.0s (5 jobs, 16 at a time; slowest: Look 10s, Width 7s, Cli 2s; cpu 21.7 s); 12 more green in the cache / OK [ran] [tree d9555b2bcaa1] [world c30dcdb9a4] (2026-11-22T09:27:49Z)
- (ac 2) `python3 plugin/tests/run.py test_panels_term` → exit 0 · Ran 0 tests in 6.5s (0 jobs, 16 at a time; slowest: ; cpu 4.1 s); 16 more green in the cache / OK [ran] [tree d9555b2bcaa1] [world c30dcdb9a4] (2026-11-22T09:27:49Z)
- (ac 3) `python3 plugin/tests/run.py test_kalevala_landed` → exit 0 · Ran 0 tests in 7.5s (0 jobs, 16 at a time; slowest: ; cpu 3.9 s); 12 more green in the cache / OK [ran] [tree d9555b2bcaa1] [world c30dcdb9a4] (2026-11-22T09:27:49Z)
- (ac 4) `python3 plugin/tests/run.py test_readme_claims` → exit 0 · Ran 0 tests in 5.3s (0 jobs, 16 at a time; slowest: ; cpu 2.2 s); 7 more green in the cache / OK [ran] [tree d9555b2bcaa1] [world c30dcdb9a4] (2026-11-22T09:27:49Z)
- (step 1) `python3 plugin/tests/run.py test_panels_term test_kalevala_landed test_readme_claims` → exit 0 · Ran 23 tests in 22.0s (5 jobs, 16 at a time; slowest: Look 10s, Width 7s, Cli 2s; cpu 21.7 s); 12 more green in the cache / OK [ran] [tree d9555b2bcaa1] [world c30dcdb9a4] (2026-11-22T09:27:49Z)
- (step 2) `python3 plugin/tests/run.py test_panels_term test_kalevala_landed test_readme_claims` → exit 0 · Ran 23 tests in 22.0s (5 jobs, 16 at a time; slowest: Look 10s, Width 7s, Cli 2s; cpu 21.7 s); 12 more green in the cache / OK [ran] [tree d9555b2bcaa1] [world c30dcdb9a4] (2026-11-22T09:27:49Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 39fda90bb)` → as recorded before the merge, after lane tip 39fda90bb [tree d9555b2bcaa1] (2026-11-22T09:27:49Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 39fda90bb)` → as recorded before the merge, after lane tip 39fda90bb [tree d9555b2bcaa1] (2026-11-22T09:27:49Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 39fda90bb)` → as recorded before the merge, after lane tip 39fda90bb [tree d9555b2bcaa1] (2026-11-22T09:27:49Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 39fda90bb)` → as recorded before the merge, after lane tip 39fda90bb [tree d9555b2bcaa1] (2026-11-22T09:27:49Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 39fda90bb)` → as recorded before the merge, after lane tip 39fda90bb [tree d9555b2bcaa1] (2026-11-22T09:27:49Z)
## Log
- 2026-11-22T04:05:33Z created
- 2026-11-22T04:06:04Z set tier=M
- 2026-11-22T04:06:11Z plan: files it changes: plugin/lib/sampo/panelterm.py, plugin/tests/test_panels_term.py, plugin/lib/sampo/kalevala.py, plugin/tests/test_readme_claims.py
- 2026-11-22T04:06:18Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5552.builder.md
- 2026-11-22T04:06:36Z focused
- 2026-11-22T04:06:36Z predicted from its closes: 62 min, 1 attempt(s)
- 2026-11-22T04:24:51Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T08:00:20Z merged worktree-agent-a7a2cd1b5915e9efb in merge train
- 2026-11-22T09:26:42Z steps settled (land): step 2 took criterion 1's run (python3 plugin/tests/run.py test_panels_term test_kalevala_…)
- 2026-11-22T09:28:01Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T09:28:15Z done
- 2026-11-22T09:28:15Z land: close commit pending
- 2026-11-22T12:09:39Z committed 5b254a897 (1 file)
- 2026-11-22T12:09:42Z land: close committed
- 2026-11-22T12:09:42Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a7a2cd1b5915e9efb
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5506 [FIX M, planned, 3 steps] Trunk is red in five places, which makes every lane's run noisy and starts bisects:…
- T-5546 [PERFORMANCE M, active, 3 steps] The sampo-ui mod's motion costs about half a core per busy Claude session: measured…
- T-5269 [FEATURE M, planned, 2 steps] One row table for the chat tool rows and the sampo code activity rows
- decision 2026-11-17: JARVIS box synced from the T-4910 lane (trunk 47e01ca53 merged with T-4910's README rules) on the user's 'update sampo on the jarvis machine and hav…
## Close fields
CHANGELOG: The terminal panel view draws animations at rest and reads arc commands, and the README claims and Kalevala landed tests read live state again (T-5552)
TITLE: Trunk red in three places: SMIL draws still, arcs draw, readme and Kalevala tests read live state (T-5552)
LESSON: A test fixture must follow the product's current contract: when a step now always happens, the test that needs its absence makes it fail rather than assume it; and a test that reads a renamed constant must count the live source, not a stale name.
NUMBERS: none: this restores red tests; no measured quantity changed
DOCS: none: the panelterm module docstring already records the static frame and arc flattening; no docs or map changed
WHY-NOT-CAUGHT: the three modules were red on trunk after T-5014 and the mod rename; no gate runs the panel, readme and Kalevala modules on each landing, and the readme test fails on a missing source only by name, not on a renamed constant.
## Measurements
none: this restores red tests; no measured quantity changed
## Why not caught
the three modules were red on trunk after T-5014 and the mod rename; no gate runs the panel, readme and Kalevala modules on each landing, and the readme test fails on a missing source only by name, not on a renamed constant.
## Lessons
- A test fixture must follow the product's current contract: when a step now always happens, the test that needs its absence makes it fail rather than assume it; and a test that reads a renamed constant must count the live source, not a stale name.
## Plan gaps
- failed first: step 1 find each cause (git log -S on the moved names), fix at the cause, run the criterion
## Files touched
- plugin/tests/test_panels_term.py
- plugin/lib/sampo/panelterm.py
- plugin/tests/test_readme_claims.py
- plugin/tests/test_kalevala_landed.py
