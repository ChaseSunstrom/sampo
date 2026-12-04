---
id: T-3841
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T04:49:27Z
updated: 2026-11-08T09:07:54Z
base: ff58bfa51170c941210b907c7cb2fe532420f307
base_tree: 6b89feb4d2cf4cd4b0a60c540c4b0c0cb9ee8e59
lane_stop: merged 2026-11-08T09:05:56Z
verified: ok
lane_verified: f0e04858f2e0ea9097304ce01c51e7a79bf5bc38
---
# Kalevala climbs: every tower's first step (genesis spec) fails because a tower may not write exam scenarios, so all 26 towers failed on 2026-11-06 and no round ran since; a tower's spec maps its capabilities onto the root's exam run that covers them most, job output is kept, and a round where every tower fails becomes work
## Raw request
> Kalevala climbs: every tower's first step (genesis spec) fails because a tower may not write exam scenarios, so all 26 towers failed on 2026-11-06 and no round ran since; a tower's spec maps its capabilities onto the root's exam run that covers them most, job output is kept, and a round where every tower fails becomes work
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a tower's genesis spec under FOREMAN_TOWER_READONLY_EXAM writes its spec.md from the root's best-covering exam run, writes no scenario and never deletes the shared run — verify with `nice -n 10 python3 plugin/tests/run.py test_kalevala -k tower_spec_reuses_the_root_exam`
- [x] a Kalevala job's failure keeps its last output lines in the manifest step — verify with `nice -n 10 python3 plugin/tests/run.py test_kalevala -k failed_step_keeps_its_reason`
- [x] every tower past spec on this machine (sampo kalevala step, then status) — verify with `true`
- [x] a round whose every job fails captures one open FIX naming the commonest reason — verify with `nice -n 10 python3 plugin/tests/run.py test_kalevala -k every_job_fails_is_captured_once`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test: tower spec refused; fix rune.spec to reuse the root's best-covering run
2. [x] keep each job's tail on failure in the manifest
3. [x] run one Kalevala round here and fix the next stage that stops it
## Resume here
## Docs impact
none: kalevala/rune internals; the status line's new 'last step' is self-describing
## Verification evidence
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_kalevala -k tower_spec_reuses_the_root_exam` → exit 0 · Ran 1 tests in 0.7s (1 jobs, 16 at a time; slowest: KalevalaStep 0s) / OK [ran] [tree 77c41058e0e8] [world 3c28630d6b] (2026-11-08T04:55:23Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_kalevala -k failed_step_keeps_its_reason` → exit 0 · Ran 1 tests in 0.7s (1 jobs, 16 at a time; slowest: KalevalaStep 0s) / OK [ran] [tree 77c41058e0e8] [world 3c28630d6b] (2026-11-08T04:55:24Z)
- (ac 3) `sampo kalevala step (twice, from the lane), then sampo kalevala status` → 26 of 26 towers ran spec (24 in the first round; aspect-7 and docs failed the spec's cold read on the '9 per kind' header, fixed, then ran); every tower now waits on its gen-1 seed, a session step nothing drives (T-3842) [tree 77c41058e0e8] (2026-11-08T04:55:24Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_kalevala test_genesis` → exit 0 · Ran 120 tests in 23.2s (12 jobs, 16 at a time; slowest: GenerationReview 19s, ProofBeforePresentation 18s, KalevalaStep 11s); 189 more green in the cache / OK [ran] [tree 77c41058e0e8] [world 3c28630d6b] (2026-11-08T04:55:48Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_kalevala test_genesis` → exit 0 · Ran 69 tests in 185.2s (6 jobs, 16 at a time; slowest: KalevalaWatch 5s, GenesisDraft 4s, GenesisExam 4s); 240 more green in the cache / OK [ran] [tree 77c41058e0e8] [world 3c28630d6b] (2026-11-08T04:58:54Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_kalevala test_genesis` → exit 0 · Ran 10 tests in 18.1s (2 jobs, 16 at a time; slowest: GenesisLive 9s, GroundedMission 0s); 299 more green in the cache / OK [ran] [tree 77c41058e0e8] [world 3c28630d6b] (2026-11-08T04:59:13Z)
- `nice -n 10 python3 plugin/tests/run.py test_kalevala -k tower_spec_reuses_the_root_exam` → exit 0 · Ran 1 tests in 63.8s (1 jobs, 16 at a time; slowest: KalevalaStep 0s) / OK (start tree + this task's tests) [ran] [tree 77c41058e0e8] [world 3c28630d6b] (2026-11-08T05:00:38Z)
- `nice -n 10 python3 plugin/tests/run.py test_kalevala -k tower_spec_reuses_the_root_exam` → exit 0 · Ran 1 tests in 13.5s (1 jobs, 16 at a time; slowest: KalevalaStep 0s) / OK [ran] [tree 77c41058e0e8] [world 3c28630d6b] (2026-11-08T05:00:38Z)
- `nice -n 10 python3 plugin/tests/run.py test_kalevala -k tower_spec_reuses_the_root_exam` → exit 0 · Ran 1 tests in 2.4s (1 jobs, 16 at a time; slowest: KalevalaStep 0s) / OK (start tree + this task's tests) [ran] [tree 77c41058e0e8] [world 3c28630d6b] (2026-11-08T05:00:52Z)
- `nice -n 10 python3 plugin/tests/run.py test_kalevala -k tower_spec_reuses_the_root_exam` → exit 0 · Ran 1 tests in 0.7s (1 jobs, 16 at a time; slowest: KalevalaStep 0s) / OK [ran] [tree 77c41058e0e8] [world 3c28630d6b] (2026-11-08T05:00:52Z)
- (ac 4) `nice -n 10 python3 plugin/tests/run.py test_kalevala -k every_job_fails_is_captured_once` → exit 0 · Ran 1 tests in 0.7s (1 jobs, 16 at a time; slowest: KalevalaStep 0s) / OK [ran] [tree 2d3fadd54d69] [world 3c28630d6b] (2026-11-08T05:08:13Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_kalevala -k tower_spec_reuses_the_root_exam` → exit 0 · Ran 1 tests in 0.7s (1 jobs, 16 at a time; slowest: KalevalaStep 0s) / OK [ran] [tree 2d3fadd54d69] [world 3c28630d6b] (2026-11-08T05:08:14Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_kalevala test_genesis` → exit 0 · Ran 114 tests in 13.1s (11 jobs, 16 at a time; slowest: GenerationReview 10s, ProofBeforePresentation 10s, GenesisSweep 7s); 196 more green in the cache / OK [ran] [tree 2d3fadd54d69] [world 3c28630d6b] (2026-11-08T05:08:27Z)
- (audit intent) `fm-reviewer pass (changes needed) then fixes in 68d14f230: towers read the root's best-covering run; each failure's reason is kept and shown; an all-failed round now captures one FIX (the clause the review found missing, tested); live: 26 of 26 towers past spec` → no issues [tree 2d3fadd54d69] (2026-11-08T05:08:35Z)
- (audit edge) `fm-reviewer pass (changes needed) then fixes in 68d14f230: the shared run's own langs and per_kind go in the header the coverage parse reads (tested with rust only); runs with held-out scenarios beat a newer train-only one (tested); malformed run.json or scenarios are skipped; a refused put keeps the shared run (tested by patching put); the folder name, not run.json's field, names the run` → no issues [tree 2d3fadd54d69] (2026-11-08T05:08:35Z)
- (audit adversary) `fm-reviewer pass (changes needed) then fixes in 68d14f230: a tower reads only run.json metadata (ids, seed, counts), no scenario content; louhi.gen still refuses under FOREMAN_TOWER_READONLY_EXAM, so T-3081's no-write rule holds` → no issues [tree 2d3fadd54d69] (2026-11-08T05:08:35Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_kalevala -k tower_spec_reuses_the_root_exam` → exit 0 · Ran 1 tests in 0.9s (1 jobs, 16 at a time; slowest: KalevalaStep 0s; cpu 0.8 s) / OK [ran] [tree 668d9418c4fd] [world 3c28630d6b] (2026-11-08T09:06:04Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_kalevala -k failed_step_keeps_its_reason` → exit 0 · Ran 1 tests in 0.7s (1 jobs, 16 at a time; slowest: KalevalaStep 0s; cpu 0.6 s) / OK [ran] [tree 668d9418c4fd] [world 3c28630d6b] (2026-11-08T09:06:04Z)
- (ac 3) `true` → exit 0 · (no output) [ran] [tree 668d9418c4fd] [world 3c28630d6b] (2026-11-08T09:06:04Z)
- (ac 4) `nice -n 10 python3 plugin/tests/run.py test_kalevala -k every_job_fails_is_captured_once` → exit 0 · Ran 1 tests in 0.7s (1 jobs, 16 at a time; slowest: KalevalaStep 0s; cpu 0.6 s) / OK [ran] [tree 668d9418c4fd] [world 3c28630d6b] (2026-11-08T09:06:04Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 68d14f230)` → as recorded before the merge, after lane tip 68d14f230 [tree 668d9418c4fd] (2026-11-08T09:06:04Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 68d14f230)` → as recorded before the merge, after lane tip 68d14f230 [tree 668d9418c4fd] (2026-11-08T09:06:04Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 68d14f230)` → as recorded before the merge, after lane tip 68d14f230 [tree 668d9418c4fd] (2026-11-08T09:06:04Z)
## Log
- 2026-11-08T04:49:27Z created
- 2026-11-08T04:49:33Z lane: ~/.claude/foreman.lanes/T-3841 on foreman/T-3841
- 2026-11-08T04:51:25Z criterion 1 verify: `nice -n 10 python3 plugin/tests/run.py test_rune -k tower_spec_reuses_the_root_exam` → `nice -n 10 python3 plugin/tests/run.py test_kalevala -k tower_spec_reuses_the_root_exam`
- 2026-11-08T04:55:23Z start point recorded late (no focus had kept one): its diff starts at e31554c
- 2026-11-08T09:05:56Z merged foreman/T-3841 in merge train
- 2026-11-08T09:06:13Z done
- 2026-11-08T09:06:16Z committed e190f7922 (1 file)
- 2026-11-08T09:06:19Z lane removed: ~/.claude/foreman.lanes/T-3841
- 2026-11-08T09:07:54Z verified: the full suite is green on 37fc1977f, which contains f0e04858f
## Follow-ups captured
## Regression test
test_kalevala KalevalaStep.test_a_tower_spec_reuses_the_root_exam_and_writes_no_scenario: run in this lane before the rune.py change it failed with 'fm: exam scenarios are read-only for a Kalevala tower: the root makes new ones by hand' (the 2026-11-06 failure of all 26 towers); after it, green. test_a_failed_step_keeps_its_reason_and_status_shows_it fails on the old _job (a tuple rc counts as a failure with no why). sampo task prove reported 'passes without the change' from a start tree that already held the test and fix (one commit), logged on T-3808.
## Why not caught
KalevalaStep's tests ran every step through a fake runner, so no test ever ran a real tower spec under FOREMAN_TOWER_READONLY_EXAM, the one place the two rules (spec writes an exam; a tower may not) met; and the manifest kept only rc 1, so the live failure said nothing. Now a test runs the real spec in a tower, and a failed step keeps its reason and an all-failed round becomes a FIX.
## Close fields
CHANGELOG: Kalevala's towers climb past their first step: a tower's spec reads the root's exam run instead of writing one (which a tower may not do, so all 26 towers had failed it since 2026-11-06), a failed step keeps its reason and sampo kalevala status shows it, and a round where every tower fails becomes a FIX task (T-3841)
TITLE: Kalevala towers read the root's exam, so their first step runs (T-3841)
LESSON: Two rules that each hold alone (spec writes an exam; a tower never writes one) can deadlock where they meet; a test with a fake runner never reaches that seam, so one real step must run in the test.
NUMBERS: Kalevala towers past their first step: 0 of 26 → 26 of 26 (sampo kalevala step on this machine, 2026-11-08)
DOCS: none: kalevala/rune internals; the status line's new 'last step' is self-describing
## Measurements
Kalevala towers past their first step: 0 of 26 → 26 of 26 (sampo kalevala step on this machine, 2026-11-08)
## Lessons
- Two rules that each hold alone (spec writes an exam; a tower never writes one) can deadlock where they meet; a test with a fake runner never reaches that seam, so one real step must run in the test.
## Files touched
- plugin/lib/sampo/kalevala.py
- plugin/lib/sampo/rune.py
- plugin/tests/test_kalevala.py
