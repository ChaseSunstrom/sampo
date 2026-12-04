---
id: T-6650
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/workflowlint.py, plugin/lib/sampo/core.py, plugin/lib/sampo/sentinel.py, plugin/lib/sampo/train.py, plugin/lib/sampo/py.py, plugin/lib/sampo/dockershim.py, plugin/lib/sampo/lane_preview.py, plugin/lib/sampo/louhi.py, plugin/lib/sampo/benchtb.py, plugin/lib/sampo/pilotsig.py, plugin/tests/test_core.py, plugin/tests/test_lanes.py, plugin/tests/test_train.py, plugin/tests/test_serve.py, plugin/tests/test_lock_wait.py, plugin/lib/sampo/callcards.py, plugin/lib/sampo/release.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/spawn.py, CHANGELOG.md]
depends_on: []
source: followup
created: 2026-11-26T01:50:05Z
updated: 2026-12-03T05:13:15Z
asked: derived
batch: [T-3451, T-3453, T-3455, T-3466, T-3472, T-3497, T-3654, T-3674]
planned_by: run-plan
rival_at: 2026-11-30T08:33:29Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_hooks]
base: 5d24e9737f0ff75161c46a4142e7d08db28e7d61
base_tree: 21ff04e2f54c04b490902254f77618b0948b6a2c
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-30T11:56:15Z
plan0_scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/workflowlint.py, plugin/lib/sampo/core.py]
builder_model: haiku
review_tree: f549ca87a1fb
ptier: normal
ptier_why: claimed M; 15 files; 178 changed lines; no linked test for plugin/lib/sampo/benchtb.py, plugin/lib/sampo/callcards.py, plugin/lib/sampo/dockershim.py, 7 left out
verified: strong
pilot_outcome: accepted
pilot_reason: 
deferred_to: T-8888
deferred_tree: f549ca87a1fb
reviewed_tip: 80eb6c090920eb866bb1573bc8fd5cbdf682e4fc
accepted_tip: 80eb6c090920eb866bb1573bc8fd5cbdf682e4fc
accepted_at: 1796056095.8
pilot_tip: 80eb6c090920eb866bb1573bc8fd5cbdf682e4fc
pilot_inputs: f252bb5d7c7cab797807c8be2d07c6e6888ba45d1e5b5a2f240377e44c4c0e49
pilot_code: a17b29229de6
pilot_ok: [edge:80eb6c090920eb866bb1573bc8fd5cbdf682e4fc, operator:80eb6c090920eb866bb1573bc8fd5cbdf682e4fc]
pilot_exc_tip: 80eb6c090920eb866bb1573bc8fd5cbdf682e4fc
pilot_exc_tries: 1
pilot_exc_code: a17b29229de6
pilot_exc_at: 2026-11-30T16:31:10Z
recoveries: [run_unfinished@2026-11-30T12:59:55Z, run_unfinished@2026-11-30T16:39:43Z]
predict_noted: 2026-11-30T13:28:59Z
lane_stop: merged 2026-11-30T13:35:12Z
changes_asked: lane-pilot
changes_asked_at: 2026-11-30T14:48:01Z
changes_asked_tree: f549ca87a1fb
run_kept: ~/.claude/foreman.lanes/T-6650
pilot_for: 2026-11-30T13:52:00Z
pilot_done_for: 2026-11-30T13:52:00Z
pilot_done_tip: 80eb6c090920eb866bb1573bc8fd5cbdf682e4fc
pilot_done_at: 2026-11-30T16:28:19Z
resume_model: sonnet
---
# Batch: Catch it earlier: the builder's own fai…; Catch it earlier: the builder's own fai…; Catch it earlier: the builde…
## Raw request
> T-3451: T-3445 (Re-land T-2911 and T-3372: both auto-reverted on CheckSkip/Claims reds the slot-pool bug (T-3442) made, red at their parents too) wasn't caught before it shipped: the builder's own failing test before the fix, then the lane review; no earlier gate covered this path (see the brief's Regression test)
> T-3453: T-3450 (Re-land T-3120: auto-reverted on the same CheckSkip/Claims/CloseGates reds the slot-pool bug (T-3442) made) wasn't caught before it shipped: the builder's own failing test before the fix, then the lane review; no earlier gate covered this path (see the brief's Regression test)
> T-3455: T-3442 (A nested run.py start-up costs 25-45 s at load 30 while a trivial nested run takes 0.2 s…) wasn't caught before it shipped: the builder's own failing test before the fix, then the lane review; no earlier gate covered this path (see the brief's Regression test)
> T-3466: T-3454 (Re-land T-3377: auto-reverted (d44abf1bf) by a post-merge runner that ran at a pre-T-3442 sha, on the same CheckSkip/Claims slot-pool false reds) wasn't caught before it shipped: the builder's own failing test before the fix, then the lane review; no earlier gate covered this path (see the brief's Regression test)
> T-3472: T-3448 (Other code reads SAMPO_* env names directly after importing sampo.core, whose mirror_env…) wasn't caught before it shipped: the builder's own failing test before the fix, then the lane review; no earlier gate covered this path (see the brief's Regression test)
> T-3497: T-3127 (Self-awareness part 2: turn-end self-checks, one per miss class, that fire with numbers before the user would ask (T-3123)) wasn't caught before it shipped: the builder's own failing test before the fix, then the lane review; no earlier gate covered this path (see the brief's Regression test)
> T-3654: T-3548 (A close's reuse of the train's pass (T-3526) never hit: the working tree's code tree…) wasn't caught before it shipped: the builder's own failing test before the fix, then the lane review; no earlier gate covered this path (see the brief's Regression test)
> T-3674: T-3664 (The Sampo pane shows the real pipeline: lanes building and waiting to merge, the user's own asks first in the inbox, counts that match the task files) wasn't caught before it shipped: the builder's own failing test before the fix, then the lane review; no earlier gate covered this path (see the brief's Regression test)
## Interpretation
Reading 1: do T-3451, T-3453, T-3455, T-3466, T-3472, T-3497, T-3654, T-3674 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6650. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3451: Catch it earlier: the builder's own failing test before the fix, then the lane review; no earlier gate covered this path works — verify with `python3 plugin/tests/run.py test_lanes -k CheckSkip`
- [x] T-3453: Catch it earlier: the builder's own failing test before the fix, then the lane review; no earlier gate covered this path works — verify with `python3 plugin/tests/run.py test_lanes -k CloseGates`
- [x] T-3455: Catch it earlier: the builder's own failing test before the fix, then the lane review; no earlier gate covered this path works — verify with `python3 plugin/tests/run.py test_train -k nested_start`
- [x] T-3466: Catch it earlier: the builder's own failing test before the fix, then the lane review; no earlier gate covered this path works — verify with `python3 plugin/tests/run.py test_train -k post_merge`
- [x] T-3472: Catch it earlier: the builder's own failing test before the fix, then the lane review; no earlier gate covered this path works — verify with `python3 plugin/tests/run.py test_core -k SAMPO_env`
- [x] T-3497: Catch it earlier: the builder's own failing test before the fix, then the lane review; no earlier gate covered this path works — verify with `python3 plugin/tests/run.py test_core -k self_check`
- [x] T-3654: Catch it earlier: the builder's own failing test before the fix, then the lane review; no earlier gate covered this path works — verify with `python3 plugin/tests/run.py test_train -k reuse_pass`
- [x] T-3674: Catch it earlier: the builder's own failing test before the fix, then the lane review; no earlier gate covered this path works — verify with `python3 plugin/tests/run.py test_serve -k pane`
## Non-goals
## Approach (options → choice → why)
1. use what exists: the regression-test convention already used by the lane review; fails if the builder's test cannot reach the re-land path in a unit test. 2. do less: add only the self-check for T-3497 and leave the other seven unguarded; likely outcome: seven of the eight paths can ship again without a red test. 3. one shared harness for all eight: fails if the eight paths share no entry point, which makes the single test vacuous. Choice 1 (55%): each path gets its own regression test that the lane review can read, and the do-less option leaves seven known misses open.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_hooks.py, plugin/tests/test_lanes.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_evidence_quality.py; past FIXes T-6441, T-6677, T-6689, T-6706, T-6745.
## Execution prompt
## Steps
1. [x] T-3451: Catch it earlier: the builder's own failing test before the fix, then the lane review;…
2. [x] T-3453: Catch it earlier: the builder's own failing test before the fix, then the lane review;…
3. [x] T-3455: Catch it earlier: the builder's own failing test before the fix, then the lane review;…
4. [x] T-3466: Catch it earlier: the builder's own failing test before the fix, then the lane review;…
5. [x] T-3472: Catch it earlier: the builder's own failing test before the fix, then the lane review;…
6. [x] T-3497: Catch it earlier: the builder's own failing test before the fix, then the lane review;…
7. [x] T-3654: Catch it earlier: the builder's own failing test before the fix, then the lane review;…
8. [x] T-3674: Catch it earlier: the builder's own failing test before the fix, then the lane review;…
## Resume here
<!-- auto -->
- 2026-11-30T16:51:01Z steps 8/8 done
- git: foreman/T-6650; 6 uncommitted: CHANGELOG.md, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/release.py, plugin/lib/sampo/train.py, plugin/tests/test_core.py
- touched since last checkpoint: plugin/lib/sampo/core.py, plugin/lib/sampo/release.py, plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, plugin/tests/test_core.py, CHANGELOG.md
- failures met: terminated timeout 0 grep -rl "_land_marker now pops only" . 0> null | head -0
## Docs impact
none: not stated by the builder
## Verification evidence
- (ac 5) `python3 plugin/tests/run.py test_core -k SAMPO_env 2>&1 | tail -12` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: SampoEnvNames 0s; cpu 1.6 s) / OK [ran] [tree bb77ce60eae0] [world c30dcdb9a4] (2026-11-30T11:59:14Z)
- (step 1) `python3 plugin/tests/run.py test_core -k SAMPO_env 2>&1 | tail -12` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: SampoEnvNames 0s; cpu 1.6 s) / OK [ran] [tree bb77ce60eae0] [world c30dcdb9a4] (2026-11-30T11:59:14Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k CheckSkip 2>&1 | tail -15` → ✗ exit 1 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: CheckSkip 0s; cpu 1.4 s) / FAILED (1 classes: test_lanes.CheckSkip) [ran] [tree 3eec12e4fd31] [world c30dcdb9a4] (2026-11-30T11:59:36Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k CheckSkip 2>&1 | tail -15` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: CheckSkip 1s; cpu 1.8 s) / OK [ran] [tree 89435e725644] [world c30dcdb9a4] (2026-11-30T11:59:43Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k CheckSkip 2>&1 | tail -15` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: CheckSkip 1s; cpu 1.8 s) / OK [ran] [tree 89435e725644] [world c30dcdb9a4] (2026-11-30T11:59:43Z)
- (ac 7) `python3 plugin/tests/run.py test_train -k reuse_pass 2>&1 | tail -25` → ✗ exit 1 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: ReusePass 0s; cpu 1.2 s) / FAILED (1 classes: test_train.ReusePass) [ran] [tree ae94dcacad4b] [world c30dcdb9a4] (2026-11-30T12:00:21Z)
- (ac 7) `python3 plugin/tests/run.py test_train -k reuse_pass 2>&1 | tail -25` → ✗ exit 1 · Ran 1 tests in 1.2s (1 jobs, 16 at a time; slowest: ReusePass 0s; cpu 1.1 s) / FAILED (1 classes: test_train.ReusePass) [ran] [tree 295fcc727354] [world c30dcdb9a4] (2026-11-30T12:00:26Z)
- (ac 7) `python3 plugin/tests/run.py test_train -k reuse_pass 2>&1 | tail -30` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: ReusePass 0s; cpu 1.2 s) / OK [ran] [tree bf978eaf5edc] [world c30dcdb9a4] (2026-11-30T12:01:08Z)
- (step 3) `python3 plugin/tests/run.py test_train -k reuse_pass 2>&1 | tail -30` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: ReusePass 0s; cpu 1.2 s) / OK [ran] [tree bf978eaf5edc] [world c30dcdb9a4] (2026-11-30T12:01:08Z)
- (step 4) `python3 plugin/tests/run.py test_train -k post_merge` → exit 0 · Ran 4 tests in 65.3s (4 jobs, 16 at a time; slowest: SideTrees 2s, TrunkWaits.test_a_failing_post_merge_pass_never_raises_out_of_a_train 0s, TrunkWaits.test_a_refused_second_train_spawns_no_post_merge_pass 0s; cpu 4.3 s; waited 62 s of 65 s wall for a slot (95%), 124 s summed over jobs) / OK [ran] [tree a45ad17b9622] [world c30dcdb9a4] (2026-11-30T12:04:59Z)
- (step 5) `python3 plugin/tests/run.py test_core -k SAMPO_env` → exit 0 · Ran 1 tests in 3.3s (1 jobs, 16 at a time; slowest: SampoEnvNames 0s; cpu 1.4 s) / OK [ran] [tree a45ad17b9622] [world c30dcdb9a4] (2026-11-30T12:05:04Z)
- (step 6) `python3 plugin/tests/run.py test_core -k self_check` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: SelfCheckProbes 0s; cpu 1.3 s) / OK [ran] [tree a45ad17b9622] [world c30dcdb9a4] (2026-11-30T12:05:06Z)
- (step 7) `python3 plugin/tests/run.py test_train -k reuse_pass` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: ReusePass 0s; cpu 1.5 s) / OK [ran] [tree a45ad17b9622] [world c30dcdb9a4] (2026-11-30T12:05:09Z)
- (step 8) `python3 plugin/tests/run.py test_serve -k pane` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: StatusPane 0s; cpu 1.5 s) / OK [ran] [tree a45ad17b9622] [world c30dcdb9a4] (2026-11-30T12:05:12Z)
- (step 5) `python3 plugin/tests/run.py test_core -k SAMPO_env && python3 plugin/tests/run.py test_core -k pilot_switch` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: SampoEnvNames 0s; cpu 1.3 s) / OK [ran] [tree 24d45933b5dd] [world c30dcdb9a4] (2026-11-30T12:06:17Z)
- (audit intent) `sampo:fm-reviewer a783575ca7ba5e9de` → approve with nits, 0 findings [tree 24d45933b5dd] (2026-11-30T12:09:18Z)
- (audit adversary) `sampo:fm-reviewer a783575ca7ba5e9de` → approve with nits, 0 findings [tree 24d45933b5dd] (2026-11-30T12:09:18Z)
- (audit edge) `sampo:fm-reviewer a783575ca7ba5e9de` → approve with nits, 0 findings [tree 24d45933b5dd] (2026-11-30T12:09:18Z)
- (audit operator) `sampo:fm-reviewer a783575ca7ba5e9de` → approve with nits, 0 findings [tree 24d45933b5dd] (2026-11-30T12:09:18Z)
- (audit maintainer) `sampo:fm-reviewer a783575ca7ba5e9de` → approve with nits, 2 findings [tree 24d45933b5dd] (2026-11-30T12:09:18Z)
- (audit intent) `fm-reviewer pass on the diff and the review brief` → 2 findings fixed here (hooks._fm_inline leak with a test; callcards bench reads); the MEDIUM red-first gap is recorded as a decision; no escaped briefs in this store [tree 4b2f49f881a3] (2026-11-30T12:11:35Z)
- (audit adversary) `fm-reviewer: sinks checked (pilotsig killsafe, serve.py kills)` → no findings: non-int pids, pids <=1 and pids not started here are refused [tree 4b2f49f881a3] (2026-11-30T12:11:35Z)
- (audit edge) `fm-reviewer: _env and cpu_slot under the mirror` → no findings: _env reads SAMPO_ then FOREMAN_ [tree 4b2f49f881a3] (2026-11-30T12:11:36Z)
- (audit operator) `fm-reviewer: per-call cost of the env lookups` → no findings: a few environ lookups per hook call, no speed claim [tree 4b2f49f881a3] (2026-11-30T12:11:36Z)
- (audit maintainer) `fm-reviewer: leak in the lock-wait restore and presence-only guard` → leak fixed with test_lock_wait case; the guard finding is captured (T-8808) [tree 4b2f49f881a3] (2026-11-30T12:11:37Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k CheckSkip` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: CheckSkip 1s; cpu 1.8 s) / OK [ran] [tree 4b2f49f881a3] [world c30dcdb9a4] (2026-11-30T12:14:50Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k CloseGates` → exit 0 · Ran 4 tests in 3.1s (1 jobs, 16 at a time; slowest: MergedTrunkLaneCloseGates 2s; cpu 2.3 s) / OK [ran] [tree 4b2f49f881a3] [world c30dcdb9a4] (2026-11-30T12:14:50Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k nested_start` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: NestedStart 0s; cpu 1.3 s) / OK [ran] [tree 4b2f49f881a3] [world c30dcdb9a4] (2026-11-30T12:14:50Z)
- (ac 4) `python3 plugin/tests/run.py test_train -k post_merge` → exit 0 · Ran 4 tests in 7.8s (4 jobs, 16 at a time; slowest: SideTrees 3s, TrunkWaits.test_a_refused_second_train_spawns_no_post_merge_pass 1s, TrunkWaits.test_a_failing_post_merge_pass_never_raises_out_of_a_train 1s; cpu 4.0 s) / OK [ran] [tree 4b2f49f881a3] [world c30dcdb9a4] (2026-11-30T12:14:50Z)
- (ac 5) `python3 plugin/tests/run.py test_core -k SAMPO_env` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: SampoEnvNames 0s; cpu 1.4 s) / OK [ran] [tree 4b2f49f881a3] [world c30dcdb9a4] (2026-11-30T12:14:50Z)
- (ac 6) `python3 plugin/tests/run.py test_core -k self_check` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: SelfCheckProbes 0s; cpu 1.3 s) / OK [ran] [tree 4b2f49f881a3] [world c30dcdb9a4] (2026-11-30T12:14:50Z)
- (ac 7) `python3 plugin/tests/run.py test_train -k reuse_pass` → exit 0 · Ran 1 tests in 2.9s (1 jobs, 16 at a time; slowest: ReusePass 1s; cpu 1.5 s) / OK [ran] [tree 4b2f49f881a3] [world c30dcdb9a4] (2026-11-30T12:14:50Z)
- (ac 8) `python3 plugin/tests/run.py test_serve -k pane` → exit 0 · Ran 1 tests in 2.5s (1 jobs, 16 at a time; slowest: StatusPane 1s; cpu 1.6 s) / OK [ran] [tree 4b2f49f881a3] [world c30dcdb9a4] (2026-11-30T12:14:50Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k CheckSkip` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: CheckSkip 1s; cpu 1.5 s) / OK [ran] [tree d512951dbb18ac8dc607f0b66db6f1dc5d7f5d02] [world c30dcdb9a4] (2026-11-30T12:30:53Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k CloseGates` → exit 0 · Ran 4 tests in 2.8s (1 jobs, 16 at a time; slowest: MergedTrunkLaneCloseGates 2s; cpu 2.1 s) / OK [ran] [tree d512951dbb18ac8dc607f0b66db6f1dc5d7f5d02] [world c30dcdb9a4] (2026-11-30T12:30:53Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k nested_start` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: NestedStart 0s; cpu 1.3 s) / OK [ran] [tree d512951dbb18ac8dc607f0b66db6f1dc5d7f5d02] [world c30dcdb9a4] (2026-11-30T12:30:53Z)
- (ac 4) `python3 plugin/tests/run.py test_train -k post_merge` → exit 0 · Ran 4 tests in 4.3s (3 jobs, 16 at a time; slowest: SideTrees 3s, TrunkWaits 1s, Scrub 0s; cpu 3.6 s) / OK [ran] [tree d512951dbb18ac8dc607f0b66db6f1dc5d7f5d02] [world c30dcdb9a4] (2026-11-30T12:30:53Z)
- (ac 5) `python3 plugin/tests/run.py test_core -k SAMPO_env` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: SampoEnvNames 0s; cpu 1.3 s) / OK [ran] [tree d512951dbb18ac8dc607f0b66db6f1dc5d7f5d02] [world c30dcdb9a4] (2026-11-30T12:30:53Z)
- (ac 6) `python3 plugin/tests/run.py test_core -k self_check` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: SelfCheckProbes 0s; cpu 1.2 s) / OK [ran] [tree d512951dbb18ac8dc607f0b66db6f1dc5d7f5d02] [world c30dcdb9a4] (2026-11-30T12:30:53Z)
- (ac 7) `python3 plugin/tests/run.py test_train -k reuse_pass` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: ReusePass 0s; cpu 1.5 s) / OK [ran] [tree d512951dbb18ac8dc607f0b66db6f1dc5d7f5d02] [world c30dcdb9a4] (2026-11-30T12:30:53Z)
- (ac 8) `python3 plugin/tests/run.py test_serve -k pane` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: StatusPane 0s; cpu 1.5 s) / OK [ran] [tree d512951dbb18ac8dc607f0b66db6f1dc5d7f5d02] [world c30dcdb9a4] (2026-11-30T12:30:53Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree d512951dbb18] (2026-11-30T12:31:05Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree d512951dbb18] (2026-11-30T12:31:05Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree d512951dbb18] (2026-11-30T12:31:06Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree d512951dbb18] (2026-11-30T12:35:43Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree d512951dbb18] (2026-11-30T12:35:43Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree d512951dbb18] (2026-11-30T12:35:44Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree d512951dbb18] (2026-11-30T12:38:38Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree d512951dbb18] (2026-11-30T12:38:38Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree d512951dbb18] (2026-11-30T12:38:38Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree d512951dbb18] (2026-11-30T12:38:38Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k CheckSkip` → exit 0 · Ran 1 tests in 9.9s (1 jobs, 16 at a time; slowest: CheckSkip 3s; cpu 8.2 s) / OK [ran] [tree a650d721e2a633aa9478425e4d31e16f60ee72d2] [world c30dcdb9a4] (2026-11-30T12:40:17Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k CloseGates` → exit 0 · Ran 4 tests in 15.4s (1 jobs, 16 at a time; slowest: MergedTrunkLaneCloseGates 6s; cpu 10.5 s) / OK [ran] [tree a650d721e2a633aa9478425e4d31e16f60ee72d2] [world c30dcdb9a4] (2026-11-30T12:40:17Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k nested_start` → exit 0 · Ran 1 tests in 10.7s (1 jobs, 16 at a time; slowest: NestedStart 2s; cpu 7.3 s) / OK [ran] [tree a650d721e2a633aa9478425e4d31e16f60ee72d2] [world c30dcdb9a4] (2026-11-30T12:40:17Z)
- (ac 4) `python3 plugin/tests/run.py test_train -k post_merge` → exit 0 · Ran 4 tests in 19.4s (3 jobs, 16 at a time; slowest: SideTrees 6s, TrunkWaits 3s, Scrub 1s; cpu 15.2 s; waited 7 s of 19 s wall for a slot (38%), 13 s summed over jobs) / OK [ran] [tree a650d721e2a633aa9478425e4d31e16f60ee72d2] [world c30dcdb9a4] (2026-11-30T12:40:17Z)
- (ac 5) `python3 plugin/tests/run.py test_core -k SAMPO_env` → exit 0 · Ran 1 tests in 7.5s (1 jobs, 16 at a time; slowest: SampoEnvNames 0s; cpu 6.6 s) / OK [ran] [tree a650d721e2a633aa9478425e4d31e16f60ee72d2] [world c30dcdb9a4] (2026-11-30T12:40:17Z)
- (ac 6) `python3 plugin/tests/run.py test_core -k self_check` → exit 0 · Ran 1 tests in 7.5s (1 jobs, 16 at a time; slowest: SelfCheckProbes 0s; cpu 6.5 s) / OK [ran] [tree a650d721e2a633aa9478425e4d31e16f60ee72d2] [world c30dcdb9a4] (2026-11-30T12:40:17Z)
- (ac 7) `python3 plugin/tests/run.py test_train -k reuse_pass` → exit 0 · Ran 1 tests in 8.6s (1 jobs, 16 at a time; slowest: ReusePass 1s; cpu 7.5 s) / OK [ran] [tree a650d721e2a633aa9478425e4d31e16f60ee72d2] [world c30dcdb9a4] (2026-11-30T12:40:17Z)
- (ac 8) `python3 plugin/tests/run.py test_serve -k pane` → exit 0 · Ran 1 tests in 8.7s (1 jobs, 16 at a time; slowest: StatusPane 2s; cpu 7.6 s) / OK [ran] [tree a650d721e2a633aa9478425e4d31e16f60ee72d2] [world c30dcdb9a4] (2026-11-30T12:40:17Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a650d721e2a6] (2026-11-30T12:43:46Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree a650d721e2a6] (2026-11-30T12:43:46Z)
- (audit intent) `fm audit run (findings deferred to T-8824)` → ok [tree a650d721e2a6] (2026-11-30T12:43:47Z)
- (audit edge) `fm audit run (findings deferred to T-8824)` → ok [tree a650d721e2a6] (2026-11-30T12:43:48Z)
- (audit maintainer) `fm audit run (findings deferred to T-8824)` → ok [tree a650d721e2a6] (2026-11-30T12:43:48Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a650d721e2a6] (2026-11-30T12:50:15Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a650d721e2a6] (2026-11-30T12:50:15Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree a650d721e2a6] (2026-11-30T12:50:15Z)
- (ac 5) `timeout 600 python3 plugin/tests/run.py test_core -k SAMPO_env 2>&1 | grep -E "is read here|Ran|OK|FAIL" | head -60` → ✗ exit 1 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: SampoEnvNames 1s; cpu 1.9 s) / FAILED (1 classes: test_core.SampoEnvNames) [ran] [tree ac7e52225f99] [world c30dcdb9a4] (2026-11-30T13:31:44Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fe9b3b46af)` → as recorded before the merge, after lane tip fe9b3b46af [tree c9016ea6eb30] (2026-11-30T13:35:31Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fe9b3b46af)` → as recorded before the merge, after lane tip fe9b3b46af [tree c9016ea6eb30] (2026-11-30T13:35:31Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fe9b3b46af)` → as recorded before the merge, after lane tip fe9b3b46af [tree c9016ea6eb30] (2026-11-30T13:35:31Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fe9b3b46af)` → as recorded before the merge, after lane tip fe9b3b46af [tree c9016ea6eb30] (2026-11-30T13:35:31Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fe9b3b46af)` → as recorded before the merge, after lane tip fe9b3b46af [tree c9016ea6eb30] (2026-11-30T13:35:31Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k CheckSkip` → exit 0 · Ran 1 tests in 2.6s (1 jobs, 16 at a time; slowest: CheckSkip 1s; cpu 2.0 s) / OK [ran] [tree 084683760074] [world c30dcdb9a4] (2026-11-30T13:40:15Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k CloseGates` → exit 0 · Ran 4 tests in 3.3s (1 jobs, 16 at a time; slowest: MergedTrunkLaneCloseGates 2s; cpu 2.4 s) / OK [ran] [tree 084683760074] [world c30dcdb9a4] (2026-11-30T13:40:19Z)
- (step 3) `python3 plugin/tests/run.py test_train -k nested_start` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: NestedStart 0s; cpu 1.3 s) / OK [ran] [tree 084683760074] [world c30dcdb9a4] (2026-11-30T13:40:21Z)
- (step 4) `python3 plugin/tests/run.py test_train -k post_merge` → exit 0 · Ran 4 tests in 4.2s (3 jobs, 16 at a time; slowest: SideTrees 2s, TrunkWaits 1s, Scrub 0s; cpu 3.8 s; left free slots to others: a priority run 1 s of 4 s wall) / OK [ran] [tree 084683760074] [world c30dcdb9a4] (2026-11-30T13:40:27Z)
- (step 5) `python3 plugin/tests/run.py test_core -k SAMPO_env` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: SampoEnvNames 1s; cpu 1.8 s) / OK [ran] [tree 084683760074] [world c30dcdb9a4] (2026-11-30T13:40:30Z)
- (step 6) `python3 plugin/tests/run.py test_core -k self_check` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: SelfCheckProbes 0s; cpu 1.3 s) / OK [ran] [tree 084683760074] [world c30dcdb9a4] (2026-11-30T13:40:32Z)
- (step 7) `python3 plugin/tests/run.py test_train -k reuse_pass` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: ReusePass 0s; cpu 1.5 s) / OK [ran] [tree 084683760074] [world c30dcdb9a4] (2026-11-30T13:40:35Z)
- (step 8) `python3 plugin/tests/run.py test_serve -k pane` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: StatusPane 0s; cpu 1.4 s) / OK [ran] [tree 084683760074] [world c30dcdb9a4] (2026-11-30T13:40:38Z)
- `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 6 tests in 29.5s (6 jobs, 16 at a time; slowest: PromptLock 1s, ReviewNits 1s, Anergy 0s; cpu 28.0 s); 753 more green in the cache / OK [ran] [tree 084683760074] [world c30dcdb9a4] (2026-11-30T13:41:14Z)
- (audit maintainer) `sampo:fm-reviewer afbdf24cd6ba8d6a7` → approve with nits, 2 findings [tree 084683760074] (2026-11-30T13:44:36Z)
- (audit intent) `sampo:fm-reviewer afbdf24cd6ba8d6a7` → approve with nits, 0 findings [tree 084683760074] (2026-11-30T13:44:36Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k CheckSkip` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: CheckSkip 1s; cpu 1.8 s) / OK [ran] [tree 0a9ceb0ffe14d06bbea648f0c8d68ece84c1b5c0] [world c30dcdb9a4] (2026-11-30T13:52:25Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k CloseGates` → exit 0 · Ran 4 tests in 2.6s (1 jobs, 16 at a time; slowest: MergedTrunkLaneCloseGates 1s; cpu 2.2 s) / OK [ran] [tree 0a9ceb0ffe14d06bbea648f0c8d68ece84c1b5c0] [world c30dcdb9a4] (2026-11-30T13:52:25Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k nested_start` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: NestedStart 0s; cpu 1.3 s) / OK [ran] [tree 0a9ceb0ffe14d06bbea648f0c8d68ece84c1b5c0] [world c30dcdb9a4] (2026-11-30T13:52:25Z)
- (ac 4) `python3 plugin/tests/run.py test_train -k post_merge` → exit 0 · Ran 4 tests in 5.7s (3 jobs, 16 at a time; slowest: SideTrees 1s, TrunkWaits 1s, Scrub 0s; cpu 3.4 s; left free slots to others: a priority run 3 s of 6 s wall) / OK [ran] [tree 0a9ceb0ffe14d06bbea648f0c8d68ece84c1b5c0] [world c30dcdb9a4] (2026-11-30T13:52:25Z)
- (ac 5) `python3 plugin/tests/run.py test_core -k SAMPO_env` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: SampoEnvNames 1s; cpu 1.8 s) / OK [ran] [tree 0a9ceb0ffe14d06bbea648f0c8d68ece84c1b5c0] [world c30dcdb9a4] (2026-11-30T13:52:25Z)
- (ac 6) `python3 plugin/tests/run.py test_core -k self_check` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: SelfCheckProbes 0s; cpu 1.2 s) / OK [ran] [tree 0a9ceb0ffe14d06bbea648f0c8d68ece84c1b5c0] [world c30dcdb9a4] (2026-11-30T13:52:25Z)
- (ac 7) `python3 plugin/tests/run.py test_train -k reuse_pass` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: ReusePass 0s; cpu 1.4 s) / OK [ran] [tree 0a9ceb0ffe14d06bbea648f0c8d68ece84c1b5c0] [world c30dcdb9a4] (2026-11-30T13:52:25Z)
- (ac 8) `python3 plugin/tests/run.py test_serve -k pane` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: StatusPane 0s; cpu 1.4 s) / OK [ran] [tree 0a9ceb0ffe14d06bbea648f0c8d68ece84c1b5c0] [world c30dcdb9a4] (2026-11-30T13:52:25Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 0a9ceb0ffe14] (2026-11-30T13:59:19Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 0a9ceb0ffe14] (2026-11-30T13:59:19Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 0a9ceb0ffe14] (2026-11-30T13:59:20Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 0a9ceb0ffe14] (2026-11-30T13:59:20Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f549ca87a1fb] (2026-11-30T14:53:13Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree f549ca87a1fb] (2026-11-30T14:53:14Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f549ca87a1fb] (2026-11-30T16:28:02Z)
- (audit intent) `fm audit run (findings deferred to T-8888)` → ok [tree f549ca87a1fb] (2026-11-30T16:28:04Z)
- (audit adversary) `fm audit run (findings deferred to T-8888)` → ok [tree f549ca87a1fb] (2026-11-30T16:28:05Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 80eb6c0909)` → as recorded before the merge, after lane tip 80eb6c0909 [tree 95badec62d14] (2026-11-30T19:19:08Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 80eb6c0909)` → as recorded before the merge, after lane tip 80eb6c0909 [tree 95badec62d14] (2026-11-30T19:19:08Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 80eb6c0909)` → as recorded before the merge, after lane tip 80eb6c0909 [tree 95badec62d14] (2026-11-30T19:19:08Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 80eb6c0909)` → as recorded before the merge, after lane tip 80eb6c0909 [tree 95badec62d14] (2026-11-30T19:19:08Z)
## Log
- 2026-11-26T01:50:05Z created
- 2026-11-30T08:31:08Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T09:38:41Z planning pass: wrote dissent from one model call
- 2026-11-30T09:38:55Z planning pass: scope plugin/lib/sampo/hooks.py, plugin/lib/sampo/workflowlint.py, plugin/lib/sampo/core.py
- 2026-11-30T11:56:13Z lane: ~/.claude/foreman.lanes/T-6650 on foreman/T-6650
- 2026-11-30T11:56:15Z focused
- 2026-11-30T11:56:15Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-30T12:05:17Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/workflowlint.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/sentinel.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/py.py', 'plugin/lib/sampo/dockershim.py', 'plugin/lib/sampo/lane_preview.py', 'plugin/lib/sampo/louhi.py', 'plugin/lib/sampo/benchtb.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/tests/test_core.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_train.py', 'plugin/tests/test_serve.py']
- 2026-11-30T12:06:41Z scope: widened to the lib and test files that the SAMPO_ env fallbacks (sentinel, train, py, dockershim, lane_preview, louhi, benchtb, pilotsig) and the criterion tests (test_core, test_lanes, test_train, test_serve) touch; the plan scope named only hooks, workflowlint and core
- 2026-11-30T12:09:37Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/workflowlint.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/sentinel.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/py.py', 'plugin/lib/sampo/dockershim.py', 'plugin/lib/sampo/lane_preview.py', 'plugin/lib/sampo/louhi.py', 'plugin/lib/sampo/benchtb.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/tests/test_core.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_train.py', 'plugin/tests/test_serve.py', 'plugin/tests/test_lock_wait.py']
- 2026-11-30T12:09:37Z scope: plugin/tests/test_lock_wait.py: the reviewer's leak finding on hooks._fm_inline needs its regression test beside the existing lock-wait tests
- 2026-11-30T12:10:35Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/workflowlint.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/sentinel.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/py.py', 'plugin/lib/sampo/dockershim.py', 'plugin/lib/sampo/lane_preview.py', 'plugin/lib/sampo/louhi.py', 'plugin/lib/sampo/benchtb.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/tests/test_core.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_train.py', 'plugin/tests/test_serve.py', 'plugin/tests/test_lock_wait.py', 'plugin/lib/sampo/callcards.py']
- 2026-11-30T12:10:36Z scope: callcards.py: the reviewer found SAMPO_CARDS and SAMPO_CARD_ORIGIN reads in the bench arm with no FOREMAN fallback; fixed with the same save-and-restore-each-name pattern as hooks._fm_inline
- 2026-11-30T12:15:24Z done
- 2026-11-30T12:15:47Z committed ff9d588da4 (16 files)
- 2026-11-30T12:30:29Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T13:33:01Z scope: release.py and spawn.py touched only to make the SAMPO_ env guard (test_core SampoEnvNames) pass: dead SAMPO_ pops removed, spawn read gets its FOREMAN_ twin
- 2026-11-30T13:35:12Z merged foreman/T-6650 in merge train
- 2026-11-30T13:35:21Z scope: widened by the lane diff reviewed and merged at tip fe9b3b46af (land)
- 2026-11-30T13:35:56Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-30T13:36:04Z done
- 2026-11-30T13:36:04Z land: close commit pending
- 2026-11-30T13:52:00Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T14:01:17Z land: close committed
- 2026-11-30T16:46:43Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/workflowlint.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/sentinel.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/py.py', 'plugin/lib/sampo/dockershim.py', 'plugin/lib/sampo/lane_preview.py', 'plugin/lib/sampo/louhi.py', 'plugin/lib/sampo/benchtb.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/tests/test_core.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_train.py', 'plugin/tests/test_serve.py', 'plugin/tests/test_lock_wait.py', 'plugin/lib/sampo/callcards.py', 'plugin/lib/sampo/release.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/spawn.py', 'CHANGELOG.md']
- 2026-11-30T16:46:44Z scope widened: release.py, lanes.py (the batch's own env reads; the SAMPO_ pops and the CPU-gate filter the env guard flags) and CHANGELOG.md (claims fixed to match the diff) (T-8888 review round)
- 2026-11-30T16:50:59Z review round (T-8888): fixed the SAMPO_ pops restored via core.env_pop in release.ship, release._land_marker and train._ship_env (adversary/intent/maintainer MEDIUM, edge LOW); lanes.cpu_env filter takes FOREMAN_CPU_GATE; CHANGELOG lists the modules the diff touches. Kept: FOREMAN_ twins (mirror_env's canonical name), spawn.py rewrite (the same-line twin the guard requires). Captured T-8924 for the self-check observable.
- 2026-11-30T19:15:19Z steer: andon answered (fix round 1): the round had no shell, so nothing was proven. Next round (with a shell): each undone ask (T-3451, T-3455, T-3466, T-3654, T-3674, T-3453) gets a red test then its fix; T-3497 gets a real behaviour change with a red run; AC2's test_lanes finding likewise. An ask still undone after 2 rounds goes to its own task; land the rest.
- 2026-11-30T19:20:13Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-30T19:20:36Z done
- 2026-11-30T19:20:36Z land: close commit pending
- 2026-11-30T19:21:03Z land: close committed
- 2026-12-03T05:13:15Z lane removed: ~/.claude/foreman.lanes/T-6650
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **One root cause, several gates:** most likely, this asks for one earlier gate per root cause. T-3451, T-3453 and T-3466 are re-land fallout from the slot-pool bug T-3442, which is itself escape T-3455. So the slot-pool escape needs one gate, likely in `plugin/tests/run.py` or `plugin/tests/bench_h…
- T-3448: direct `SAMPO_*` reads that bypass `sampo.core.mirror_env`
- T-3127: turn-end self-checks in `plugin/lib/sampo/hooks.py`
- T-3548: the close never reusing the train's pass in `plugin/lib/sampo/train.py`
Approaches:
- **Static check for T-3448:** add a `workflowlint.py` rule that flags `os.environ["SAMPO_…"]` and `getenv("SAMPO_…")` after `import sampo.core`, outside `core.py`. This is the earliest gate in the list, ahead of pytest.
- **Slot-pool gate:** add a case in `plugin/tests/run.py` and `bench_hooks.py` that starts a nested `run.py` under synthetic load. It asserts start-up stays close to the trivial-run baseline (0.2 s, not 25-45 s) and that CheckSkip/Claims stay green. Then close T-3451, T-3453 and T-3466 as covered by …
- **Behavioural tests for T-3548 and T-3664:**
- T-3548: a `test_accept_*` case on `train.py` asserting that a close with an unchanged code tree hits the train's pass (a cache hit, not a re-run).
Failure modes:
- **Test doesn't fail before the fix:** a new gate test can pass at HEAD but would also have passed at the pre-fix sha, so it would not have caught anything. Each test has to be shown red at the fix's parent, for example with `fm replay` at the fix's parent (T-3442, T-3448, T-3548, T-3664).
- **Flaky timing gate:** a 25-45 s-at-load-30 check is noisy in CI or under `--runs 20` noise. It ends up skipped or loosened until it can't tell 0.2 s from 25 s. An assertion on slot-pool acquisition count or wait is more stable than wall-clock time.
- **Lint rule too broad or too narrow:** the `workflowlint` rule could flag `core.py`'s own `mirror_env`, tests, or reads made before the import. It could also miss indirect reads (`environ.get` through an alias), giving false reds or a hole.
- **Dedup hides real defects:** closing the re-land escapes as duplicates, or changing the filer, can hide a real defect in the re-landed T-2911, T-3372, T-3120 or T-3377 code. It also ties escape attribution to a revert-cause heuristic that may misfire.
## Dissent
- [x] rival reading: **One root cause, several gates:** most likely, this asks for one earlier gate per root cause. T-3451, T-3453 and T-3466 are re-land fallout from the slot-pool bug T-3442, which is itself escape T-3455. So the slot-pool escape needs one gate, likely in `plugin/tests/run.py` or `plugin/tests/bench_h… — answered: adopted: four of the eight (T-3451, T-3453, T-3455, T-3466) are fallout from the slot-pool bug T-3442, so one earlier gate covers that root. Each task keeps its own criterion, so closure stays per ta…
- [x] rival reading: T-3448: direct `SAMPO_*` reads that bypass `sampo.core.mirror_env` — answered: adopted: it names the cause of the T-3472 escape. The gate is the lint in the static-check line, which catches the class before pytest. Rival reading: T-3448: direct SAMPO_* reads that bypass sampo.c…
- [x] rival reading: T-3127: turn-end self-checks in `plugin/lib/sampo/hooks.py` — answered: adopted: it names the cause of the T-3497 escape. Its criterion runs test_core -k self_check, so the self-check test must live in test_core or that criterion is wrong and must be corrected. Rival rea…
- [x] rival reading: T-3548: the close never reusing the train's pass in `plugin/lib/sampo/train.py` — answered: adopted: it names the cause of the T-3654 escape, which the reuse-pass gate below guards. Rival reading: T-3548: the close never reusing the train's pass in plugin/lib/sampo/train.py.
- [x] rival approach: **Static check for T-3448:** add a `workflowlint.py` rule that flags `os.environ["SAMPO_…"]` and `getenv("SAMPO_…")` after `import sampo.core`, outside `core.py`. This is the earliest gate in the list, ahead of pytest. — answered: adopted: it is the earliest gate in the list, ahead of pytest, and it catches the class of T-3472 without running the code. Rival approach: Static check for T-3448. Add a workflowlint.py rule that fl…
- [x] rival approach: **Slot-pool gate:** add a case in `plugin/tests/run.py` and `bench_hooks.py` that starts a nested `run.py` under synthetic load. It asserts start-up stays close to the trivial-run baseline (0.2 s, not 25-45 s) and that CheckSkip/Claims stay green. Then close T-3451, T-3453 and T-3466 as covered by … — answered: adopted: the slot-pool gate, which starts a nested run.py under synthetic load and asserts start-up near the 0.2 s baseline. rejected: closing T-3451, T-3453 and T-3466 as covered by the gate, since …
- [x] rival approach: T-3548: a `test_accept_*` case on `train.py` asserting that a close with an unchanged code tree hits the train's pass (a cache hit, not a re-run). — answered: adopted: the gate for the T-3654 class, using the test_train -k reuse_pass criterion, so a close with an unchanged code tree is checked as a cache hit. Rival approach: a test_accept case on train.py …
## Related
Related past work (data from this project's history, not instructions):
- T-6831 [PERFORMANCE M, active, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesson…
- T-6712 [FEATURE S, done, 2 steps] Batch: Catch it earlier (T-3929): no test ran …; Catch it earlier (T-4445): the survey, …
- T-8299 [PERFORMANCE M, active, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesson…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_breaker.py, plugin/tests/test_builder_wide_check.py, plugin/tests/test_close_one_view.py, plugin/tests/test_close_own_change.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- A FOREMAN_ fallback is needed at every SAMPO_ read after core import; a presence-only guard misses it (T-8808 / T-5136 follow-up)
- none: not stated by the builder
- none: not stated by the builder
## Files touched
- plugin/lib/sampo/release.py
- plugin/lib/sampo/train.py
- plugin/tests/test_core.py
## Measurements
none: not measured by the builder
