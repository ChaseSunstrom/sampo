---
id: T-6156
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T03:56:22Z
updated: 2026-11-23T04:32:52Z
asked: derived
builder_model: haiku
base: 3863086c8983514080c8c12b818cd3f8a5090ae4
base_tree: d32eb13be1582ee4a59ff8ae7c451ba26e819321
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-23T03:56:59Z
plan0_scope: []
pilot_for: 2026-11-23T04:03:13Z
pilot_done_for: 2026-11-23T04:03:13Z
pilot_done_tip: 56b663da1e7770033ac94f54b1b65312eced2347
pilot_outcome: exception
reviewed_tip: 56b663da1e7770033ac94f54b1b65312eced2347
ptier: small
ptier_why: claimed S
accepted_tip: 56b663da1e7770033ac94f54b1b65312eced2347
accepted_at: 1795406627.4
lane_stop: merged 2026-11-23T04:17:09Z
lane_stop_tip: 1a751024ad0254f91c0bfdd2942236cc8e1e6c2c
builder_returned: 2026-11-23T04:03:13Z
verified: strong
unproven: [red]
---
# The live page's native-cost panel shows '10xundefinedx' when native has points but no target
## Raw request
> The live page's native-cost panel shows '10xundefinedx' when native has points but no target
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] board.js renders the native panel with points and no target as the points alone, with no 'undefined' text — verify with `python3 plugin/tests/run.py test_exam_gap`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: a no-target fixture in test_exam_gap, red on trunk
2. [x] board.js guards the target where the label is built
## Resume here
## Docs impact
none: the Board's panel text is unchanged for a present target
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_exam_gap -k native` → ✗ exit 1 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: Gap 0s; cpu 1.4 s) / FAILED (1 classes: test_exam_gap.Gap) [ran] [tree 2989011efa80] [world c30dcdb9a4] (2026-11-23T03:58:18Z)
- (ac 1) `timeout 590 python3 plugin/tests/run.py test_exam_gap` → ✗ exit 1 · Ran 12 tests in 11.1s (1 jobs, 16 at a time; slowest: Gap 3s; cpu 8.1 s) / FAILED (1 classes: test_exam_gap.Gap) [ran] [tree dfb9193d47ba] [world c30dcdb9a4] (2026-11-23T03:58:38Z)
- (ac 1) `timeout 590 python3 plugin/tests/run.py test_exam_gap` → exit 0 · Ran 12 tests in 14.8s (1 jobs, 16 at a time; slowest: Gap 3s; cpu 13.3 s) / OK [ran] [tree 7e51b6e74eba] [world c30dcdb9a4] (2026-11-23T03:59:11Z)
- (step 2) `timeout 590 python3 plugin/tests/run.py test_exam_gap` → exit 0 · Ran 12 tests in 14.8s (1 jobs, 16 at a time; slowest: Gap 3s; cpu 13.3 s) / OK [ran] [tree 7e51b6e74eba] [world c30dcdb9a4] (2026-11-23T03:59:11Z)
- (step 2) `python3 plugin/tests/run.py test_exam_gap` → exit 0 · Ran 0 tests in 6.6s (0 jobs, 16 at a time; slowest: ; cpu 5.4 s); 12 more green in the cache / OK [ran] [tree 7e51b6e74eba] [world c30dcdb9a4] (2026-11-23T03:59:22Z)
- `python3 plugin/tests/run.py test_exam_gap -k native` → ✗ exit 1 · Ran 1 tests in 7.6s (1 jobs, 16 at a time; slowest: Gap 0s; cpu 6.0 s) / FAILED (1 classes: test_exam_gap.Gap) (start tree + this task's tests) [ran] [tree 7e51b6e74eba] [world c30dcdb9a4] (2026-11-23T03:59:34Z)
- `python3 plugin/tests/run.py test_exam_gap -k native` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: Gap 0s; cpu 1.3 s) / OK [ran] [tree 7e51b6e74eba] [world c30dcdb9a4] (2026-11-23T03:59:34Z)
- (audit intent) `read board.js: Number.isFinite(d.native.target) guards the dashed target line and its label` → points alone when the target is missing; present target unchanged [tree 7e51b6e74eba] (2026-11-23T04:00:32Z)
- (audit edge) `NaN, null, undefined and strings skip; test_exam_gap DRAW harness also fixed by T-6145 (same geometry): expect a test-file overlap the land resolves` → covered by the new native test, red first [tree 7e51b6e74eba] (2026-11-23T04:00:33Z)
- (ac 1) `timeout 590 python3 plugin/tests/run.py test_exam_gap test_left_out test_docs` → exit 0 · Ran 95 tests in 35.0s (23 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 10s, DocsProof 4s, DocsImpactResolve 4s; cpu 39.4 s; waited 14 s of 35 s wall for a slot (40%), 78 s summed over jobs; left free slots to others: a priority run 1 s of 35 s wall); 64 more green in the cache / OK [ran] [tree a0e1ea180e6f] [world c30dcdb9a4] (2026-11-23T04:02:53Z)
- (ac 1) `env FOREMAN_NO_TEST_CACHE=1 timeout 590 python3 plugin/tests/run.py test_exam_gap` → exit 0 · Ran 12 tests in 5.1s (1 jobs, 16 at a time; slowest: Gap 4s; cpu 3.7 s) / OK [ran] [tree a0e1ea180e6f] [world c30dcdb9a4] (2026-11-23T04:03:01Z)
- (audit intent) `merge kept trunk's obj(d.native) guard and gap-box constants, added the Number.isFinite target guard and the no-target test` → conflict resolved without duplicate harness edits [tree a0e1ea180e6f] (2026-11-23T04:03:46Z)
- (audit edge) `test_exam_gap uncached green after merge; node syntax check on board.js` → ok [tree a0e1ea180e6f] (2026-11-23T04:03:46Z)
- (ac 1) `python3 plugin/tests/run.py test_exam_gap` → exit 0 · Ran 12 tests in 13.4s (1 jobs, 16 at a time; slowest: Gap 2s; cpu 11.7 s) / OK [ran] [tree 352da69b647c] [world c30dcdb9a4] (2026-11-23T04:18:20Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 56b663da1)` → as recorded before the merge, after lane tip 56b663da1 [tree 352da69b647c] (2026-11-23T04:18:20Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 56b663da1)` → as recorded before the merge, after lane tip 56b663da1 [tree 352da69b647c] (2026-11-23T04:18:20Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 56b663da1)` → as recorded before the merge, after lane tip 56b663da1 [tree 352da69b647c] (2026-11-23T04:18:20Z)
## Log
- 2026-11-23T03:56:22Z created
- 2026-11-23T03:56:46Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6156.builder.md
- 2026-11-23T03:56:59Z focused
- 2026-11-23T03:56:59Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-23T04:00:26Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-23T04:00:26Z lane pilot: a git attributes file names a driver: .gitattributes sets merge=sampo-map, which the git config defines (git would run it in the pilot's own calls)
- 2026-11-23T04:01:41Z land: parked: conflicts with foreman/build: plugin/tests/test_exam_gap.py, plugin/web/live/board.js
- 2026-11-23T04:03:13Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-23T04:03:14Z lane pilot: a git attributes file names a driver: .gitattributes sets merge=sampo-map, which the git config defines (git would run it in the pilot's own calls)
- 2026-11-23T04:17:09Z merged worktree-agent-a651d8ec5dae7030d in merge train
- 2026-11-23T04:18:25Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T04:18:29Z done
- 2026-11-23T04:18:29Z land: close commit pending
- 2026-11-23T04:32:51Z committed 92193642d (1 file)
- 2026-11-23T04:32:52Z land: close committed
- 2026-11-23T04:32:52Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a651d8ec5dae7030d
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6060 [FEATURE M, done, 3 steps] Cost meter against native: dollars per landed lane across all roles (lead, builders,… — lesson: a cost target in dollars needs a dated …
- T-5549 [PERFORMANCE M, done, 3 steps] The live page's Board shows 'waiting for the first snapshot' for 10-60 s and an open… — lesson: A stream that waits for its own bui…
- T-6029 [FEATURE S, done, 2 steps] sampo shot --height H and --full: capture below the fold — the live Board's 14 panels show only 9 in shot's fixed 1280x800/--width view…
- decision 2026-11-11: [costly] Reference arms, after Sonnet plain cost under a dollar for the twelve goal requests: the same twelve once on Sonnet with Sampo loaded (--ag…
## Close fields
CHANGELOG: The live Board's cost-vs-native panel draws the points alone, with no dashed 10x line and no 'undefined' label, when a native target is missing (T-6156).
TITLE: Native-cost panel: no 'undefined' label when the target is missing (T-6156)
LESSON: a drawer that labels a value must guard that value where the label is built; a fixture with the field absent is the test that shows it.
NUMBERS: none: a drawing guard with no timing or cost change
DOCS: none: the Board's panel text is unchanged for a present target
LENSES: cost: none (one isFinite per draw); error: a missing target skips the line and label, failing to points alone; races: none; test: test_the_native_panel_with_points_and_no_target_draws_the_points_alone (red on trunk with '10x undefinedx'); input: the target comes from the stats file, and only finite numbers pass.
## Measurements
none: a drawing guard with no timing or cost change
## Lessons
- a drawer that labels a value must guard that value where the label is built; a fixture with the field absent is the test that shows it.
## Plan gaps
- failed first: step 1 test-first: a no-target fixture in test_exam_gap, red on trunk
## Files touched
- plugin/tests/test_exam_gap.py
- plugin/web/live/board.js
- CHANGELOG.md
- plugin/lib/sampo/cost.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/louhi.py
- plugin/lib/sampo/mapmerge.py
- plugin/lib/sampo/recall.py
- plugin/tests/state_write_pins.json
- plugin/tests/test_bookkeeping.py
- plugin/tests/test_cloned_config.py
- plugin/tests/test_docs.py
- plugin/tests/test_learning2.py
- plugin/tests/test_misses_why.py
- plugin/tests/test_state_write_inventory.py
