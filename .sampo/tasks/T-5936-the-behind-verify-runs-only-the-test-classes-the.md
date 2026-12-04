---
id: T-5936
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-22T19:00:27Z
updated: 2026-11-22T20:28:55Z
asked: derived
builder_model: sonnet
base: 5ae7177a1858269e098882678fb222ff965f762b
base_tree: 68409d29cc542014c6481a262dc31cb6467d209c
predict_minutes: 31
predict_attempts: 1
plan0_at: 2026-11-22T19:10:06Z
plan0_scope: []
pilot_for: 2026-11-22T20:10:53Z
review_tree: 04ab9319f10e
reviewed_tip: 37d6d8764fc2682b8757cb7bf454c4c9c8e631fd
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard.py; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard.py
accepted_at: 1795377084.0
resolves: [merge_conflict@2026-11-22T19:44:06Z]
builder_returned: 2026-11-22T20:10:53Z
verified: strong
unproven: [docs, perf-typed]
---
# The behind verify runs only the test classes the merged changes reach (import graph from the changed files), with a full-suite sweep at most every 3 hours or every 10 merged heads
## Raw request
> The behind verify runs only the test classes the merged changes reach (import graph from the changed files), with a full-suite sweep at most every 3 hours or every 10 merged heads
## Interpretation
user: 'why do all tests need to run?' and 'why is the CPU at 100%?' Reading 1 (chosen): the full suite after every merge is more than a merged head needs; run the affected classes and sweep in full on a timer. Reading 2, ruled out as the main fix because lowering parallelism alone keeps every class running and only stretches the CPU over a longer time; it stays below as the do-less option.
## Assumptions (confidence)
## Acceptance criteria
- [x] a merged head that changes one module runs only the classes cli.affected picks plus the repo-shape classes; a full run happens when 3 h or 10 heads have passed since the last full one, and a ship's 'newest fully verified commit' still means a full run — verify with `python3 plugin/tests/run.py test_train -k BehindAffected`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: cli.affected (T-3544, the map-based affected tests the gate and sampo ship already use) picks the classes, and lanes.pm_records already holds per-head verify records to count heads since the last full sweep; add the shape classes and a full sweep every 3 h or 10 heads. fails if: a test reads a file by path, not by import (the periodic full sweep is the backstop). 2) Keep the full suite at 8 jobs. fails if: CPU stays high and it takes longer. 3) Run the behind suite only every Nth head. fails if: a red head is found late and blame spans many lanes. 4) Do less: 8 jobs while builders run, 16 when idle. fails if: CPU still saturates. Choice 1 (80%): it cuts most of the behind CPU and keeps a full run on a timer, and sampo ship keeps shipping only fully verified heads.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first over a fake map: one changed module selects its affected classes only; the 10th head or 3 h runs the full suite; then use cli.affected in ensure_pm and mark records partial vs full so sampo ship keeps shipping only fully verified heads
## Resume here
<!-- auto -->
- 2026-11-22T19:36:38Z steps 1/1 done
- git: worktree-agent-adb21d2a007ca1c7f; 0 uncommitted
- touched since last checkpoint: plugin/tests/test_close_gates.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_train.py
## Docs impact
none: no doc names the behind verify's scope
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_train -k BehindAffected 2>&1 | tail -30` → ✗ exit 1 · Ran 10 tests in 15.5s (1 jobs, 16 at a time; slowest: BehindAffected 5s; cpu 7.6 s) / FAILED (1 classes: test_train.BehindAffected) [ran] [tree 66e3b4bf8af0] [world c30dcdb9a4] (2026-11-22T19:13:16Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k BehindAffected 2>&1 | tail -60` → ✗ exit 1 · Ran 10 tests in 9.8s (1 jobs, 16 at a time; slowest: BehindAffected 6s; cpu 4.8 s) / FAILED (1 classes: test_train.BehindAffected) [ran] [tree 7cb88a05d8ce] [world c30dcdb9a4] (2026-11-22T19:15:26Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k BehindAffected 2>&1 | tail -50` → exit 0 · Ran 10 tests in 6.7s (1 jobs, 16 at a time; slowest: BehindAffected 5s; cpu 4.5 s) / OK [ran] [tree 89006dc3597f] [world c30dcdb9a4] (2026-11-22T19:16:34Z)
- (step 1) `python3 plugin/tests/run.py test_train -k BehindAffected 2>&1 | tail -50` → exit 0 · Ran 10 tests in 6.7s (1 jobs, 16 at a time; slowest: BehindAffected 5s; cpu 4.5 s) / OK [ran] [tree 89006dc3597f] [world c30dcdb9a4] (2026-11-22T19:16:34Z)
- (step 1) `python3 plugin/tests/run.py test_train -k BehindAffected` → exit 0 · Ran 10 tests in 6.1s (10 jobs, 16 at a time; slowest: BehindAffected.test_behind_affected_the_tenth_head_since_the_last_full_run_is_a_full_run 2s, BehindAffected.test_behind_affected_three_hours_since_the_last_full_run_make_the_next_head_a_full_run 1s, BehindAffected.test_behind_affected_a_red_affected_class_is_judged_and_reverted_as_a_full_run_red_is 1s; cpu 6.6 s) / OK [ran] [tree 04ab9319f10e] [world c30dcdb9a4] (2026-11-22T19:22:23Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k BehindAffected 2>&1 | grep -vE "^run.py" | tail -30` → exit 0 · Ran 14 tests in 22.3s (14 jobs, 16 at a time; slowest: BehindAffected.test_behind_affected_every_sweep_is_an_uncached_full_pass_sampo_ship_can_push 3s, BehindAffected.test_behind_affected_the_probe_resets_the_sweep_counts_only_after_its_full_run_is_green 2s, BehindAffected.test_behind_affected_the_tenth_head_since_the_last_full_run_is_a_full_run 2s; cpu 10.8 s; waited 20 s of 22 s wall for a slot (90%), 139 s summed over jobs) / OK [ran] [tree b8b77b3f7bd5] [world c30dcdb9a4] (2026-11-22T19:28:04Z)
- (step 1) `python3 plugin/tests/run.py test_train -k BehindAffected` → exit 0 · Ran 14 tests in 24.9s (14 jobs, 16 at a time; slowest: BehindAffected.test_behind_affected_every_sweep_is_an_uncached_full_pass_sampo_ship_can_push 3s, BehindAffected.test_behind_affected_the_probe_resets_the_sweep_counts_only_after_its_full_run_is_green 2s, BehindAffected.test_behind_affected_the_tenth_head_since_the_last_full_run_is_a_full_run 2s; cpu 10.9 s; waited 20 s of 25 s wall for a slot (81%), 217 s summed over jobs) / OK [ran] [tree b8b77b3f7bd5] [world c30dcdb9a4] (2026-11-22T19:28:31Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k BehindAffected 2>&1 | tail -30` → ✗ exit 1 · Ran 15 tests in 9.5s (15 jobs, 16 at a time; slowest: BehindAffected.test_behind_affected_every_sweep_is_an_uncached_full_pass_sampo_ship_can_push 3s, BehindAffected.test_behind_affected_the_probe_resets_the_sweep_counts_only_after_its_full_run_is_green 2s, BehindAffected.test_behind_affected_a_flaky_excused_sweep_leaves_the_counts_due_and_the_next_head_sweeps_again 2s; cpu 11.9 s; waited 6 s of 10 s wall for a slot (58%), 37 s summed over jobs) / FAILED (1 classes: test_train.BehindAffected.test_behind_affected_a_requeued_merges_full_run_is_no_pass_so_it_leaves_the_sweep_counts) [ran] [tree 871794a3c3d2] [world c30dcdb9a4] (2026-11-22T19:38:07Z)
- (step 1) `python3 plugin/tests/run.py test_train -k BehindAffected` → exit 0 · Ran 15 tests in 8.4s (15 jobs, 16 at a time; slowest: BehindAffected.test_behind_affected_every_sweep_is_an_uncached_full_pass_sampo_ship_can_push 3s, BehindAffected.test_behind_affected_a_flaky_excused_sweep_leaves_the_counts_due_and_the_next_head_sweeps_again 2s, BehindAffected.test_behind_affected_the_probe_resets_the_sweep_counts_only_after_its_full_run_is_green 2s; cpu 11.7 s; waited 7 s of 8 s wall for a slot (78%), 52 s summed over jobs) / OK [ran] [tree 635db83c7ab6] [world c30dcdb9a4] (2026-11-22T19:39:42Z)
- (audit intent) `fm-reviewer round-2 delta (006f41e02) plus my read of round 3 (bbfcf2224)` → clean: sweeps uncached full passes, partials skip the sentinel; round 3 resets the counts only after a recorded pm_full_pass [tree 635db83c7ab6] (2026-11-22T19:40:36Z)
- (audit edge) `fm-reviewer: red sweep retry, flaky/unrelated/inherited reds, heads landing during a sweep` → held: a red or excused sweep stays due and the next head sweeps; heads during a sweep counted after the reset (bounded 2x gap) [tree 635db83c7ab6] (2026-11-22T19:40:37Z)
- (audit adversary) `fm-reviewer: can a partial run be read as a full pass by sampo ship` → held: only pm_full_pass on code 0 records a pass; partial greens carry partial:true and the sentinel skips them [tree 635db83c7ab6] (2026-11-22T19:40:37Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k BehindAffected 2>&1 | tail -4` → exit 0 · Ran 15 tests in 12.6s (15 jobs, 16 at a time; slowest: BehindAffected.test_behind_affected_every_sweep_is_an_uncached_full_pass_sampo_ship_can_push 2s, BehindAffected.test_behind_affected_a_flaky_excused_sweep_leaves_the_counts_due_and_the_next_head_sweeps_again 1s, BehindAffected.test_behind_affected_the_tenth_head_since_the_last_full_run_is_a_full_run 1s; cpu 10.5 s; waited 11 s of 13 s wall for a slot (85%), 90 s summed over jobs) / OK [ran] [tree e7ecaf130efb] [world c30dcdb9a4] (2026-11-22T19:50:39Z)
- (audit intent) `merge of trunk c6d9369e8 into the approved lane (37d6d8764): diff(trunk, tip) vs the reviewed diff` → same 5 files (+344/-29 vs +345/-29: one import line merged with SlimGate's in test_train.py); approval stands [tree e7ecaf130efb] (2026-11-22T19:51:21Z)
- (audit adversary) `merge-only delta` → held: no code beyond the reviewed round 3; BehindAffected 15 and SlimGate 9 green on the merged tree [tree e7ecaf130efb] (2026-11-22T19:51:21Z)
- (audit edge) `merge-only delta` → held: test_postmerge and test_pm_settle 49 green on the merged tree [tree e7ecaf130efb] (2026-11-22T19:51:22Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k BehindAffected` → exit 0 · Ran 15 tests in 2.8s (15 jobs, 16 at a time; slowest: BehindAffected.test_behind_affected_every_sweep_is_an_uncached_full_pass_sampo_ship_can_push 2s, BehindAffected.test_behind_affected_the_tenth_head_since_the_last_full_run_is_a_full_run 1s, BehindAffected.test_behind_affected_a_flaky_excused_sweep_leaves_the_counts_due_and_the_next_head_sweeps_again 1s; cpu 10.0 s) / OK [ran] [tree d1fb7431bb02] [world c30dcdb9a4] (2026-11-22T20:28:31Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 37d6d8764)` → as recorded before the merge, after lane tip 37d6d8764 [tree d1fb7431bb02] (2026-11-22T20:28:31Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 37d6d8764)` → as recorded before the merge, after lane tip 37d6d8764 [tree d1fb7431bb02] (2026-11-22T20:28:31Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 37d6d8764)` → as recorded before the merge, after lane tip 37d6d8764 [tree d1fb7431bb02] (2026-11-22T20:28:31Z)
## Log
- 2026-11-22T19:00:27Z created
- 2026-11-22T19:00:38Z set priority=urgent
- 2026-11-22T19:09:51Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5936.builder.md
- 2026-11-22T19:10:06Z focused
- 2026-11-22T19:10:06Z predicted from its closes: 31 min, 1 attempt(s)
- 2026-11-22T19:23:15Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-22T19:34:53Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T19:39:50Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T19:44:05Z land: parked: conflicts with foreman/build: plugin/tests/test_train.py
- 2026-11-22T19:51:10Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T20:00:07Z merged worktree-agent-adb21d2a007ca1c7f in merge train
- 2026-11-22T20:10:53Z lane pilot: a headless agent resolved the merge conflict; it returns to the review
- 2026-11-22T20:28:41Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T20:28:44Z done
- 2026-11-22T20:28:44Z land: close commit pending
- 2026-11-22T20:28:53Z committed 1eef58b23 (1 file)
- 2026-11-22T20:28:54Z land: close committed
- 2026-11-22T20:28:55Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-adb21d2a007ca1c7f
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5484 [PERFORMANCE M, done, 4 steps] The whole suite costs less: measure which classes cost the most CPU and which record… — lesson: Record why a cached record is whole…
- T-5736 [FEATURE M, planned, 3 steps] `sampo measure cpu-per-lane`: CPU core-minutes per merged lane each day, split by where…
- T-5935 [PERFORMANCE M, planned, 1 steps] Slim the live front gate: the hook timing bench runs only when a lane in the train changes a file the hooks load, and the repo-s…
- decision 2026-11-06: Post-merge suite paused for the serial landing run: its auto-revert reverted T-3410 (0cad059e5, a MASTER.md bullet) on load-only failures (CheckSkip…
- the similar finished task took 4 steps
## Close fields
CHANGELOG: The behind (post-merge) verify runs the shape modules and only the test classes the merged change reaches (cli.affected), with the full suite once per 10 merged heads or 3 h; partial records never stand as a full run for sampo ship, closes or the sentinel (T-5936).
TITLE: Behind verify runs affected classes, full sweep every 10 heads or 3 h (T-5936)
LESSON: A cheaper verify must be marked as cheaper in the record, so every consumer of a green record that means the full suite can tell a partial one apart.
NUMBERS: none: not measured; a head now runs its affected classes instead of the ~13,000-test suite except on each 10th head or 3 h
DOCS: none: no doc names the behind verify's scope
LENSES: cost: one cli.affected per head (~1 s) × heads/day × ~100 agents, replacing a full-suite run except every 10th head or 3 h; error: a selection failure runs the full suite, so it fails closed; races: the sweep counter is under the pm lock, and a runner crash after the count loses one count at worst; test: `test_train.BehindAffected.test_behind_affected_the_tenth_head_since_the_last_full_run_is_a_full_run`; input: only git shas and files the repo owns, no untrusted text reaches the shell.
## Measurements
none: not measured; a head now runs its affected classes instead of the ~13,000-test suite except on each 10th head or 3 h
## Lessons
- A cheaper verify must be marked as cheaper in the record, so every consumer of a green record that means the full suite can tell a partial one apart.
## Files touched
- plugin/tests/test_train.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/cli.py
- plugin/tests/test_postmerge.py
- plugin/tests/test_close_gates.py
- CHANGELOG.md
- MASTER.md
- docs/map/files-lib-2.md
- docs/map/files-lib-6.md
- docs/map/files-lib-8.md
- plugin/lib/fmguard.py
- plugin/lib/fmsinks.py
- plugin/lib/sampo/anergy.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/doors.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/outcomes.py
- plugin/lib/sampo/recover.py
- plugin/lib/sampo/selfgate.py
- plugin/lib/sampo/serve.py
- plugin/lib/sampo/sinks.py
- plugin/lib/sampo/train.py
- plugin/lib/sampo/watch.py
- plugin/skills/intake/references/audit.md
- plugin/tests/run.py
- plugin/tests/test_approve_reads.py
- plugin/tests/test_core.py
- plugin/tests/test_express_lane.py
- plugin/tests/test_guard.py
- plugin/tests/test_judgment.py
