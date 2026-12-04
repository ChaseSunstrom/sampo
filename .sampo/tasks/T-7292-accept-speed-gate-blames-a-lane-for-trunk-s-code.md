---
id: T-7292
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/train.py, plugin/tests/test_accept_check.py]
depends_on: []
source: user
created: 2026-11-27T10:21:11Z
updated: 2026-11-27T10:25:57Z
asked: derived
base: 45abac4f9eb378ed4ead3a8ca672bc2def3798a8
base_tree: 417e250cb4e2f773840408f0c3155d29dc37c46a
predict_minutes: 6
predict_attempts: 1
plan0_at: 2026-11-27T10:21:18Z
plan0_scope: [plugin/lib/sampo/train.py, plugin/tests/test_accept_check.py]
ptier: small
ptier_why: claimed S
verified: strong
---
# Accept speed gate blames a lane for trunk's code once the lane merged trunk
## Raw request
> Accept speed gate blames a lane for trunk's code once the lane merged trunk
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a lane that merged trunk is judged on its own diff: trunk's hook-path child process doesn't block its accept, the lane's own still does — verify with `python3 plugin/tests/run.py test_accept_check -k MergeTip`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] plugin/tests/test_accept_check.py MergeTip: trunk adds a hook file with subprocess.run, the lane merges trunk, accept is not refused for speed; a lane-own hook child still is; see it red
2. [x] plugin/lib/sampo/train.py _accept_gaps: read the lane's diff from c.lane_base (merge-base with trunk once merged) instead of task_base; run test_accept_check green
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_accept_check -k MergeTip` → ✗ exit 1 · Ran 5 tests in 7.3s (1 jobs, 16 at a time; slowest: MergeTip 3s; cpu 3.5 s) / FAILED (1 classes: test_accept_check.MergeTip) [ran] [tree f9da136ce77b] [world c30dcdb9a4] (2026-11-27T10:21:42Z)
- (step 1) `python3 plugin/tests/run.py test_accept_check -k MergeTip` → ✗ exit 1 · Ran 5 tests in 11.6s (1 jobs, 16 at a time; slowest: MergeTip 5s; cpu 3.5 s) / FAILED (1 classes: test_accept_check.MergeTip) [ran] [tree c7de9e063f2b] [world c30dcdb9a4] (2026-11-27T10:22:03Z)
- (step 2) `python3 plugin/tests/run.py test_accept_check test_ptier_audits test_gate_ledger test_recover` → exit 0 · Ran 278 tests in 155.2s (118 jobs, 16 at a time; slowest: Review 10s, Queued 7s, RemoveTakesTheLockFirst 5s; cpu 116.4 s; waited 142 s of 155 s wall for a slot (92%), 1252 s summed over jobs) / OK [ran] [tree 8af25194d222] [world c30dcdb9a4] (2026-11-27T10:24:55Z)
- (ac 1) `python3 plugin/tests/run.py test_accept_check -k MergeTip` → exit 0 · Ran 5 tests in 4.1s (1 jobs, 16 at a time; slowest: MergeTip 3s; cpu 3.4 s) / OK [ran] [tree 8af25194d222] [world c30dcdb9a4] (2026-11-27T10:25:40Z)
- (step 1) `python3 plugin/tests/run.py test_accept_check -k MergeTip` → exit 0 · Ran 5 tests in 4.1s (1 jobs, 16 at a time; slowest: MergeTip 3s; cpu 3.4 s) / OK [ran] [tree 8af25194d222] [world c30dcdb9a4] (2026-11-27T10:25:40Z)
- (audit adversary) `self: base moves only when task_base exists and lane_base finds the lane's start an ancestor of its merge-base with the main checkout's HEAD; otherwise unchanged` → the merge-base is a commit on trunk's own history, so diff mb..lane tree still holds every line the lane itself wrote or changed in a merge resolution; a lane cannot hide its own hook child (test_the_lanes_own_hook_child_still_blocks_after_a_trunk_merge) [tree 8af25194d222] (2026-11-27T10:25:40Z)
- (audit edge) `self: base moves only when task_base exists and lane_base finds the lane's start an ancestor of its merge-base with the main checkout's HEAD; otherwise unchanged` → no start left keeps the old no-base path (lane_base is only consulted when task_base answered); main-checkout tasks have no main worktree so lane_base returns task_base [tree 8af25194d222] (2026-11-27T10:25:40Z)
- (audit intent) `self: base moves only when task_base exists and lane_base finds the lane's start an ancestor of its merge-base with the main checkout's HEAD; otherwise unchanged` → the speed gate's sibling gates (cli.py close gates on task_base) are filed as T-7297, not widened here [tree 8af25194d222] (2026-11-27T10:25:40Z)
- (audit self) `self: base moves only when task_base exists and lane_base finds the lane's start an ancestor of its merge-base with the main checkout's HEAD; otherwise unchanged` → no findings [tree 8af25194d222] (2026-11-27T10:25:40Z)
## Log
- 2026-11-27T10:21:11Z created
- 2026-11-27T10:21:18Z focused
- 2026-11-27T10:21:18Z predicted from its closes: 6 min, 1 attempt(s)
- 2026-11-27T10:25:46Z affected tests waived: train.py's affected set is most of the suite; the changed function's own suites (test_accept_check, test_ptier_audits, test_gate_ledger, test_recover: 278 tests) ran green and the next land train's fu
- 2026-11-27T10:25:49Z done
- 2026-11-27T10:25:57Z committed 8a5085637 (2 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5444 [FIX M, active, 2 steps] NOW: FIX!: land 100+ finished lanes in under 30 minutes, not days (the user, 2026-11-21:… — lesson: When a later safety net (the behind s…
- T-7045 [FEATURE M, done, 4 steps] Pipeline verbs run from a promoted last-known-good build, not the live checkout — lesson: A re-exec gate keyed on an env var breaks on …
- T-5859 [PERFORMANCE M, active, 3 steps] A land resolves small merge conflicts in the train with a local model instead of parking the lane
- decision 2026-11-23: T-6160's train gate runs merged-tree dependents by a ranked time budget (patches a changed symbol > names one > reads a changed data/web file > name…
- similar past tasks were M: consider --tier M
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Plan gaps
- failed first: step 1 plugin/tests/test_accept_check.py MergeTip: trunk adds a hook file with subprocess.run, the lane me…
## Files touched
- plugin/tests/test_accept_check.py
- plugin/lib/sampo/train.py
