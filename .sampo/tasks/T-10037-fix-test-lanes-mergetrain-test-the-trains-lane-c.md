---
id: T-10037
type: FIX
tier: S
status: active
priority: urgent
scope: [plugin/tests/test_lanes.py]
depends_on: []
source: discovered
created: 2026-12-02T13:20:59Z
updated: 2026-12-03T07:06:50Z
asked: derived
base: ef72848001e865a6c369b7c79c4e9645b69ae2bd
base_tree: 9c9d40b95df46181e8b1b0441d8fedc6d1b41b56
lane_born: 2026-12-02T22:29:54Z
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-12-02T22:29:59Z
plan0_scope: [plugin/tests/test_lanes.py]
builder_model: haiku
builder_local: jarvis
review_tree: 96d0297086da
recoveries: [run_unfinished@2026-12-02T22:34:24Z]
run_kept: ~/.claude/foreman.lanes/T-10037
reviewed_tip: ceb9f7463ddf48f0a0ae3308d5ca95c10eff2383
ptier: trivial
ptier_why: tests only
accepted_tip: ceb9f7463ddf48f0a0ae3308d5ca95c10eff2383
accepted_at: 1796252749.5
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-12-02T23:16:06Z
hand_close: 2026-12-03T07:06:50Z
---
# FIX: test_lanes MergeTrain.test_the_trains_lane_check_is_a_child_process is red on clean…
## Raw request
> FIX: test_lanes MergeTrain.test_the_trains_lane_check_is_a_child_process is red on clean HEAD: the criterion's parent (ps -o args= -p $PPID) is the fixture train_trusting.py, not sampo.train
## Interpretation
Reading 1 (chosen): the test is stale, not the train. Under the test harness, plugin/tests/fixtures/trusting_children.py rewrites every `python -m sampo.train` start into fixtures/train_trusting.py, which runs sampo.train via runpy under the consent patch (its docstring: it is `python -m sampo.train` as a test runs it). So the lane's check process is a child as the test claims, but `ps -o args=` of the criterion's parent shows train_trusting.py, and the assertIn('sampo.train', ...) fails. It is red on trunk (run 2026-12-02 on 484e4284) and parks every train lane that runs test_lanes.MergeTrain (T-9624, T-8420, T-6600, T-6702 at 16:06). Reading 2 (ruled out): the train stopped running each lane's check in its own process. Ruled out: the fixture's argv in the output is a separate python process whose parent chain is the train, and test_each_lanes_check_runs_in_its_own_process passes.
## Assumptions (confidence)
## Acceptance criteria
- [ ] test_the_trains_lane_check_is_a_child_process passes on trunk and still fails if the criterion's parent is the fm process itself — verify with `python3 plugin/tests/run.py test_lanes -k test_the_trains_lane_check_is_a_child_process`
- [ ] the rest of MergeTrain stays green — verify with `python3 plugin/tests/run.py test_lanes -k MergeTrain`
## Non-goals
## Approach (options → choice → why)
Option 1: accept either spelling of the train's check process in the assertion: 'sampo.train' (a real run) or 'train_trusting.py' (the harness's rewrite of the same module), with a comment naming trusting_children.rewrite. likely outcome: green, and the claim (the criterion's parent is the train's own child process, not fm) still holds. Option 2: use-what-exists: compare the parent's argv with trusting_children.argv_for(['-m','sampo.train']) so the expectation follows the rewrite rule itself. fails if: the helper's name or shape changes, it ties the test to the fixture's internals. Option 3: do-less: drop the assertion. fails if: the child-process claim loses its only test. Option 4: stop rewriting the lane check's train start. fails if: the consent patch is what lets the train run under the harness at all (T-5378). Choice 1 (85%): the smallest change that keeps the claim and matches what the harness really starts.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red: the test fails on trunk (already seen: 'sampo.train' not found in the train_trusting.py argv)
2. [x] Assert the parent is the train's check process in either spelling, with a comment naming the harness rewrite
3. [x] Run MergeTrain whole
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k test_the_trains_lane_check_is_a_child_process` → ✗ exit 1 · Ran 1 tests in 17.8s (1 jobs, 14 at a time; slowest: MergeTrain 3s; cpu 8.5 s) / FAILED (1 classes: test_lanes.MergeTrain) [ran] [world c30dcdb9a4] (2026-12-02T22:30:25Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k MergeTrain` → ✗ exit 1 · Ran 9 tests in 20.8s (9 jobs, 14 at a time; slowest: MergeTrain.test_a_red_lane_stays_out_named_and_a_conflicting_later_lane_leaves_with_its_files 5s, MergeTrain.test_several_ids_land_as_one_train_with_a_merge_commit_per_lane_in_order 4s, MergeTrain.test_all_trains_the_finished_lanes_only_with_one_gate_run 4s; cpu 16.3 s; waited 13 s of 21 s wall for a slot (61%), 41 s summed over jobs) / FAILED (1 classes: test_lanes.MergeTrain.test_the_trains_lane_check_is_a_child_process) [ran] [world c30dcdb9a4] (2026-12-02T22:30:25Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k test_the_trains_lane_check_is_a_child_process` → ✗ exit 1 · Ran 1 tests in 6.4s (1 jobs, 14 at a time; slowest: MergeTrain 3s; cpu 2.9 s) / FAILED (1 classes: test_lanes.MergeTrain) [ran] [tree 9c9d40b95df4] [world c30dcdb9a4] (2026-12-02T22:31:31Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k test_the_trains_lane_check_is_a_child_process` → exit 0 · Ran 1 tests in 11.3s (1 jobs, 14 at a time; slowest: MergeTrain 7s; cpu 3.0 s) / OK [ran] [tree 96d0297086da] [world c30dcdb9a4] (2026-12-02T22:32:31Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k MergeTrain` → exit 0 · Ran 9 tests in 32.8s (9 jobs, 14 at a time; slowest: MergeTrain.test_a_red_lane_stays_out_named_and_a_conflicting_later_lane_leaves_with_its_files 10s, MergeTrain.test_all_trains_the_finished_lanes_only_with_one_gate_run 9s, MergeTrain.test_several_ids_land_as_one_train_with_a_merge_commit_per_lane_in_order 7s; cpu 17.5 s; waited 20 s of 33 s wall for a slot (61%), 119 s summed over jobs) / OK [ran] [tree 96d0297086da] [world c30dcdb9a4] (2026-12-02T22:33:11Z)
- `python3 plugin/tests/run.py test_lanes -k test_the_trains_lane_check_is_a_child_process` → ✗ exit 1 · Ran 1 tests in 14.8s (1 jobs, 14 at a time; slowest: MergeTrain 2s; cpu 8.4 s) / FAILED (1 classes: test_lanes.MergeTrain) (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 96d0297086da] [world c30dcdb9a4] (2026-12-02T22:33:37Z)
- `python3 plugin/tests/run.py test_lanes -k test_the_trains_lane_check_is_a_child_process` → exit 0 · Ran 1 tests in 4.7s (1 jobs, 14 at a time; slowest: MergeTrain 3s; cpu 2.8 s) / OK [ran] [tree 96d0297086da] [world c30dcdb9a4] (2026-12-02T22:33:37Z)
- (step 1) `bash .fm-scratch/t10037-red.sh` → red as expected (exit 1) · Ran 1 tests in 9.7s (1 jobs, 14 at a time; slowest: MergeTrain 3s; cpu 3.0 s) / FAILED (1 classes: test_lanes.MergeTrain) [ran] [tree 96d0297086da] [world c30dcdb9a4] (2026-12-02T22:35:39Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 96d0297086da] (2026-12-02T23:05:35Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 96d0297086da] (2026-12-02T23:05:36Z)
## Log
- 2026-12-02T13:20:59Z created
- 2026-12-02T22:29:37Z set scope=['plugin/tests/test_lanes.py']
- 2026-12-02T22:29:54Z lane: ~/.claude/foreman.lanes/T-10037 on foreman/T-10037
- 2026-12-02T22:29:59Z focused
- 2026-12-02T22:29:59Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-12-02T22:30:29Z focused
- 2026-12-02T22:30:43Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10037.builder.md
- 2026-12-02T23:16:06Z merged foreman/T-10037 in merge train
- 2026-12-02T23:16:09Z land: close refused: T-10037 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-10037, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lan… @ 8d104c0929a3 ceb9f7463d 9e8ea7ebf0d7
- 2026-12-03T02:25:27Z land: close refused: T-10037 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-10037, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lan… @ 8d104c0929a3 ceb9f7463d 658827d7068b
- 2026-12-03T04:04:50Z land: close refused: T-10037 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-10037, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lan… @ 8d104c0929a3 ceb9f7463d d58d8f6f420a
- 2026-12-03T06:30:33Z land: close refused: T-10037 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-10037, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lan… @ 8d104c0929a3 ceb9f7463d 9a0e20653e24
- 2026-12-03T07:06:50Z lane removed: ~/.claude/foreman.lanes/T-10037
- 2026-12-03T07:06:50Z left for a hand close T-10037: its merge is on trunk; its lane is removed
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6673 [FIX M, active, 8 steps] Batch: Sampo lane merge (single lane) has no f…; A merge train's 'criterion N is red in …; Sampo check --affected cuts … — lesson: A flak…
- T-6710 [FEATURE M, blocked, 8 steps] Batch: Catch it earlier (T-3974): the T-2878 t…; Catch it earlier (T-3119): the train al…; Catch it earlier (T-4029): T… — lesson: A…
- T-9049 [FIX M, blocked, 9 steps] Bottlenecks round 2: union-file leases, merged-not-done closes, L briefs, andon brief check, trunk-red auto-fixer, ando… — lesson: A rat…
- decision 2026-12-02: T-7448 AC13 satisfied by a passing guard test, not a red one
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Preflight
Changed in scope since this was planned (2026-12-02): plugin/tests/test_lanes.py; re-ground the plan against them before editing
