---
id: T-10583
type: FIX
tier: S
status: active
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-12-03T20:47:49Z
updated: 2026-12-04T00:45:21Z
asked: derived
builder: 2026-12-03T20:48:49Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_02b45af2-024-1
lane_branch: worktree-wf_02b45af2-024-1
base: edfdf46c8314fb0fd09d10b4fb57d0263822e213
base_tree: e7c9c1531afd618580bcf1a82cb45749b7ac1752
predict_minutes: 15
predict_attempts: 1
plan0_at: 2026-12-03T20:50:28Z
plan0_scope: []
lane_started: 2026-12-03T20:50:47Z
reviewed_tip: 6634bbd638f886f8a8cd913b2821048555a4a463
ptier: trivial
ptier_why: tests only
accepted_tip: 6634bbd638f886f8a8cd913b2821048555a4a463
accepted_at: 1796334807.6
lane_stop: merged 2026-12-04T00:31:31Z
---
# Trunk red blocking the pipeline-fix train: test_code.TaskRun (fm code ignores a task's confirm allow in the test's moved state since T-5378) and test_task_verbs_in_lane.BuilderTaskInLane (main-checkout audit refused as a builder's task)
## Raw request
> Trunk red blocking the pipeline-fix train: test_code.TaskRun (fm code ignores a task's confirm allow in the test's moved state since T-5378) and test_task_verbs_in_lane.BuilderTaskInLane (main-checkout audit refused as a builder's task)
## Interpretation
Reading 1 (chosen): two classes are red on trunk edfdf46c83 alone and every train now blames its lanes for them, because the old train's base judgment runs out of time after the 900 s extras and fails closed (the 7-lane pipeline-fix train was about to park T-10408 for them, 2026-12-03 14:40). test_code.TaskRun.test_a_task_waiting_for_the_users_yes_runs_nothing_until_it_is_given: after the test records allow=[confirm], fm code still refuses, since T-5378 made smith read a task's allow as nothing when the state is moved (core.consent_overridden), and the test's fm child runs on a moved state. test_task_verbs_in_lane.BuilderTaskInLane.test_the_same_verbs_from_the_main_checkout_write: sampo task audit from the main checkout is refused as a builder's task. Make both green by fixing the tests' setup the way T-5378 intends (the child is handed the consent explicitly; the test's main checkout is not read as a lane), never by weakening the consent rule or the builder refusal. Reading 2 (ruled out): change consent_overridden or the builder-task refusal; both are guards and stay as they are.
## Assumptions (confidence)
## Acceptance criteria
- [ ] test_code.TaskRun is green on trunk — verify with `python3 plugin/tests/run.py test_code -k TaskRun`
- [ ] test_task_verbs_in_lane.BuilderTaskInLane is green on trunk — verify with `python3 plugin/tests/run.py test_task_verbs_in_lane -k BuilderTaskInLane`
## Non-goals
## Approach (options → choice → why)
Option 1: hand the fm code child the consent through the tests' trusting fixture (fixtures/fm_trusting.py) that T-5378 names. likely outcome: TaskRun green with the rule intact. Option 2: use-what-exists: helpers.SampoTestCase already answers False in-process; extend the same to the child the helper starts. likely outcome: small. Option 3: do-less: mark the test known-red. fails if: the train still blames lanes for it. Option 4: weaken consent_overridden for tests by an env var. fails if: a session could set it (T-5378 forbids it). Choice 1 and 2 (80%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] Reproduce both on trunk; for TaskRun hand the fm code child the consent explicitly as T-5378 says (fixtures/fm_trusting.py or the helper the tests use), never by weakening consent_overridden
2. [ ] For BuilderTaskInLane find why the main-checkout audit is read as a builder's (session or lane context leaking into the test env) and isolate the test  <- CURRENT
3. [ ] Run both classes and test_code, test_task_verbs_in_lane whole, plus test_docs test_left_out test_fast_equiv
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_code -k TaskRun` → ✗ exit 1 · Ran 6 tests in 17.3s (6 jobs, 16 at a time; slowest: TaskRun.test_a_planned_brief_is_worked_without_a_plan_call 4s, TaskRun.test_it_refuses_checks_it_cant_run_and_a_criterion_without_one 1s, TaskRun.test_it_refuses_a_task_it_cant_work_and_says_why 1s; cpu 12.7 s; waited 7 s of 17 s wall for a slot (41%), 27 s summed over jobs) / FAILED (1 classes: test_code.TaskRun.test_a_task_waiting_for_the_users_yes_runs_nothing_until_it_is_given) [ran] [world c30dcdb9a4] (2026-12-03T20:48:39Z)
- (ac 2) `python3 plugin/tests/run.py test_task_verbs_in_lane -k BuilderTaskInLane` → ✗ exit 1 · Ran 10 tests in 10.1s (10 jobs, 16 at a time; slowest: BuilderTaskInLane.test_done_finish_and_drop_from_the_lane 1s, BuilderTaskInLane.test_audit_refusal_names_the_main_checkout 1s, BuilderTaskInLane.test_audit_from_the_lane 1s; cpu 6.0 s; waited 7 s of 10 s wall for a slot (68%), 36 s summed over jobs) / FAILED (1 classes: test_task_verbs_in_lane.BuilderTaskInLane.test_the_same_verbs_from_the_main_checkout_write) [ran] [world c30dcdb9a4] (2026-12-03T20:48:39Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_code -k TaskRun` → exit 0 · Ran 6 tests in 12.9s (6 jobs, 16 at a time; slowest: TaskRun.test_a_planned_brief_is_worked_without_a_plan_call 4s, TaskRun.test_a_task_waiting_for_the_users_yes_runs_nothing_until_it_is_given 3s, TaskRun.test_it_refuses_checks_it_cant_run_and_a_criterion_without_one 1s; cpu 8.9 s; waited 9 s of 13 s wall for a slot (72%), 28 s summed over jobs) / OK [ran] [tree 73dcc979b525] [world c30dcdb9a4] (2026-12-03T20:56:21Z)
- (step 1) `nice -n 15 python3 plugin/tests/run.py test_code -k TaskRun` → exit 0 · Ran 6 tests in 12.9s (6 jobs, 16 at a time; slowest: TaskRun.test_a_planned_brief_is_worked_without_a_plan_call 4s, TaskRun.test_a_task_waiting_for_the_users_yes_runs_nothing_until_it_is_given 3s, TaskRun.test_it_refuses_checks_it_cant_run_and_a_criterion_without_one 1s; cpu 8.9 s; waited 9 s of 13 s wall for a slot (72%), 28 s summed over jobs) / OK [ran] [tree 73dcc979b525] [world c30dcdb9a4] (2026-12-03T20:56:21Z)
- `python3 plugin/tests/run.py test_task_verbs_in_lane -k BuilderTaskInLane` → exit 0 · Ran 10 tests in 9.1s (10 jobs, 16 at a time; slowest: BuilderTaskInLane.test_the_same_verbs_from_the_main_checkout_write 1s, BuilderTaskInLane.test_done_finish_and_drop_from_the_lane 1s, BuilderTaskInLane.test_audit_from_the_lane 1s; cpu 10.8 s) / OK (start tree + this task's tests) [ran] [tree 73dcc979b525] [world c30dcdb9a4] (2026-12-03T21:52:51Z)
- `python3 plugin/tests/run.py test_task_verbs_in_lane -k BuilderTaskInLane` → exit 0 · Ran 10 tests in 3.4s (10 jobs, 16 at a time; slowest: BuilderTaskInLane.test_done_finish_and_drop_from_the_lane 1s, BuilderTaskInLane.test_the_same_verbs_from_the_main_checkout_write 1s, BuilderTaskInLane.test_auto_from_the_lane_is_refused_before_any_step_runs 1s; cpu 5.5 s) / OK [ran] [tree 73dcc979b525] [world c30dcdb9a4] (2026-12-03T21:52:51Z)
- `python3 plugin/tests/run.py test_code -k TaskRun` → ✗ exit 1 · Ran 6 tests in 11.8s (6 jobs, 16 at a time; slowest: TaskRun.test_a_planned_brief_is_worked_without_a_plan_call 3s, TaskRun.test_it_refuses_checks_it_cant_run_and_a_criterion_without_one 1s, TaskRun.test_it_refuses_a_task_it_cant_work_and_says_why 1s; cpu 12.4 s) / FAILED (1 classes: test_code.TaskRun.test_a_task_waiting_for_the_users_yes_runs_nothing_until_it_is_given) (start tree + this task's tests) [ran] [tree 73dcc979b525] [world c30dcdb9a4] (2026-12-03T21:53:13Z)
- `python3 plugin/tests/run.py test_code -k TaskRun` → exit 0 · Ran 6 tests in 5.9s (6 jobs, 16 at a time; slowest: TaskRun.test_a_task_waiting_for_the_users_yes_runs_nothing_until_it_is_given 3s, TaskRun.test_a_planned_brief_is_worked_without_a_plan_call 3s, TaskRun.test_it_refuses_checks_it_cant_run_and_a_criterion_without_one 1s; cpu 9.0 s) / OK [ran] [tree 73dcc979b525] [world c30dcdb9a4] (2026-12-03T21:53:13Z)
- (audit intent) `builder self-review at tip 6634bbd638; lead check: trunk merged (already up to date), criteria and repo-shape re-run in the lane` → test_code -k TaskRun OK (6), test_task_verbs_in_lane -k BuilderTaskInLane OK (10), test_docs test_left_out test_fast_equiv OK (140 ran, 102 cached); task prove: TaskRun red on start tree, green now; diff is tests and fixtures only [tree 73dcc979b525] (2026-12-03T21:53:19Z)
- (audit adversary) `builder self-review at tip 6634bbd638; lead check: read the full diff` → fm_trusting fixture is test-only; every_verb applies only when argv is fm code and consent_overridden is patched only inside that fixture; no guard or product code touched, no secfindings section; no hole [tree 73dcc979b525] (2026-12-03T21:53:19Z)
- (audit edge) `builder self-review at tip 6634bbd638; lead check: read the full diff` → trusting=False default leaves other code() callers unchanged; the main-checkout test asserts the refusal first, then lane rm, then the inherited case [tree 73dcc979b525] (2026-12-03T21:53:20Z)
## Log
- 2026-12-03T20:47:49Z created
- 2026-12-03T20:48:06Z set priority=urgent
- 2026-12-03T20:48:49Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10583.builder.md
- 2026-12-03T20:50:28Z focused
- 2026-12-03T20:50:28Z predicted from its closes: 15 min, 1 attempt(s)
- 2026-12-03T20:50:43Z focused
- 2026-12-03T22:21:24Z left out of a merge train: its merge turns the repo-shape classes red (test_selfgate.BaseCache)
- 2026-12-04T00:31:31Z merged worktree-wf_02b45af2-024-1 in merge train
- 2026-12-04T00:31:42Z land: close refused: T-10583 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-10583, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lan… @ 18da3ee55a7b 6634bbd638 1f72843d51c8
- 2026-12-04T00:45:21Z includes T-10357: Trunk red: test_task_verbs_in_lane.BuilderTaskInLane
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6764 [FIX M, active, 8 steps] Batch: A land that parks a lane records only l…; Lane checks end 'cut off twice' under s…; Sampo check --affected ends … — lesson: A park…
- T-9049 [FIX M, blocked, 9 steps] Bottlenecks round 2: union-file leases, merged-not-done closes, L briefs, andon brief check, trunk-red auto-fixer, ando… — lesson: A rat…
- T-6707 [FIX M, planned, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- decision 2026-11-28: [confidence: 80%] T-7502: finish with the two pre-existing trunk reds (T-7680 hash-comment guard, T-7681 serve.py pid-only wait) captured, not fixed…
