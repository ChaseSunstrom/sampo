---
id: T-8329
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/serve.py, plugin/tests/test_serve.py, plugin/tests/test_runner.py]
depends_on: []
source: discovered
created: 2026-11-29T23:26:05Z
updated: 2026-12-03T05:22:41Z
asked: derived
batch: [T-6880, T-7137, T-7218]
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_lane_train -k shape_run, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*', ! grep -q '^<<<<<<<' MASTER.md && test "$(git rev-list --parents -n1 HEAD | wc -w)" -eq 3]
base: 33af694c8309a563bf370099a851daf954382d9b
base_tree: 0608cf726c1f75649a03abbdb37c2d9dd5f16550
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-30T03:49:00Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py]
builder_model: haiku
review_tree: c25617adc4a1
changes_asked: lane-pilot
changes_asked_at: 2026-11-30T04:07:50Z
changes_asked_tree: b1d73552a5a3
ptier: normal
ptier_why: claimed M; 96 changed lines
verified: strong
unproven: [meaning]
builder_returned: 2026-11-30T04:05:30Z
returned_tip: 76a92988a2a9f96e33f44c24f1eb2e4c2a9afb55
pilot_outcome: accepted
pilot_reason: 
pilot_tip: 76a92988a2a9f96e33f44c24f1eb2e4c2a9afb55
pilot_inputs: 0df775388609fa5249172de21721ffa5659ccdf5518349baeff739ca752c3237
pilot_code: 726a5b58a5c8
pilot_ok: []
pilot_for: 2026-11-30T04:05:30Z
deferred_to: T-8575
deferred_tree: b1d73552a5a3
reviewed_tip: 76a92988a2a9f96e33f44c24f1eb2e4c2a9afb55
accepted_tip: 76a92988a2a9f96e33f44c24f1eb2e4c2a9afb55
accepted_at: 1796013077.0
pilot_done_for: 2026-11-30T04:05:30Z
pilot_done_tip: 76a92988a2a9f96e33f44c24f1eb2e4c2a9afb55
pilot_done_at: 2026-11-30T04:31:18Z
lane_stop: merged 2026-11-30T05:22:51Z
pilot_exc_tip: 76a92988a2a9f96e33f44c24f1eb2e4c2a9afb55
pilot_exc_tries: 1
pilot_exc_code: c192014a5c17
pilot_exc_at: 2026-11-30T06:49:38Z
---
# Batch: T-6851 follow-up: runner planning pass …; The queue runner's lane resume sets res…; The queue runner's resume pr…
## Raw request
> T-6880: T-6851 follow-up: runner planning pass stores plan_verify but nothing reads it (wire it into the builder prompt or add_ac); skip planning dep-blocked heads; remember a failed plan attempt with a TTL so each run doesn't re-call Haiku; git ls-files -z for non-ASCII paths
> T-7137: FIX: the queue runner's lane resume sets resume_why but never clears it after the resume, so a later pass or prompt can carry a stale park reason; clear it once the resumed builder starts
> T-7218: FIX: the queue runner's resume prompt strips apostrophes from the park reason (regex in serve._prompt), so test_serve DeadEndResume fails on d234b9fbc and on T-7148; decide whether ' is safe in an argv prompt, then keep the text or update the test
## Interpretation
Reading 1: do T-6880, T-7137, T-7218 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8329. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-6880: T-6851 follow-up: runner planning pass stores plan_verify but nothing reads it (wire it… works — verify with `python3 plugin/tests/run.py test_runner -k plan_verify_wired`
- [x] T-7137: The queue runner's lane resume sets resume_why but never clears it after the resume, so… works — verify with `python3 plugin/tests/run.py test_runner -k resume_why_cleared`
- [x] T-7218: The queue runner's resume prompt strips apostrophes from the park reason (regex in… works — verify with `python3 plugin/tests/run.py test_serve -k apostrophe_park_reason`
## Non-goals
## Approach (options → choice → why)
1. use what exists: wire plan_verify into the builder prompt through the add_ac path the runner already uses, and clear resume_why once the resumed builder starts; fails if: the builder path does not read add_ac in the resume case, so plan_verify is still unread. 2. do less: store plan_verify and skip the reader; likely outcome: the value stays unread and Haiku is called again on each run. 3. keep the apostrophe regex and rewrite the test instead; fails if: an apostrophe reaches a shell rather than an argv list, which would break the prompt. Choice 1 (60%): the add_ac path exists, and an apostrophe is safe in an argv list passed without a shell, so the prompt keeps the apostrophe and the regex is narrowed. The TTL and the dep-blocked skip belong to the same planning pass.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_train.py, plugin/tests/test_lane_train.py, plugin/lib/sampo/core.py; past FIXes T-5471, T-5472, T-5475, T-5906, T-6332.
## Execution prompt
## Steps
1. [x] T-6880: T-6851 follow-up: runner planning pass stores plan_verify but nothing reads it (wire it…
2. [x] T-7137: The queue runner's lane resume sets resume_why but never clears it after the resume, so…
3. [x] T-7218: The queue runner's resume prompt strips apostrophes from the park reason (regex in…
## Resume here
## Docs impact
none: internal runner behaviour, no doc describes the planning prompt or the resume clear
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_runner -k plan_verify_wired` → exit 0 · Ran 1 tests in 1.1s (1 jobs, 16 at a time; slowest: PlanVerifyWired 0s; cpu 0.9 s) / OK [ran] [tree 45bf03e1db57] [world c30dcdb9a4] (2026-11-30T03:52:55Z)
- (step 2) `python3 plugin/tests/run.py test_runner -k resume_why_cleared` → exit 0 · Ran 1 tests in 1.2s (1 jobs, 16 at a time; slowest: ResumeWhyCleared 0s; cpu 1.0 s) / OK [ran] [tree 45bf03e1db57] [world c30dcdb9a4] (2026-11-30T03:52:57Z)
- (step 3) `python3 plugin/tests/run.py test_serve -k apostrophe_park_reason` → exit 0 · Ran 1 tests in 1.2s (1 jobs, 16 at a time; slowest: DeadEndResume 0s; cpu 1.0 s) / OK [ran] [tree 45bf03e1db57] [world c30dcdb9a4] (2026-11-30T03:52:59Z)
- `python3 plugin/tests/run.py test_runner -k plan_verify_wired` → ✗ exit 1 · Ran 1 tests in 6.9s (1 jobs, 16 at a time; slowest: PlanVerifyWired 0s; cpu 6.6 s) / FAILED (1 classes: test_runner.PlanVerifyWired) (start tree + this task's tests) [ran] [tree 45bf03e1db57] [world c30dcdb9a4] (2026-11-30T03:53:16Z)
- `python3 plugin/tests/run.py test_runner -k plan_verify_wired` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: PlanVerifyWired 0s; cpu 1.1 s) / OK [ran] [tree 45bf03e1db57] [world c30dcdb9a4] (2026-11-30T03:53:16Z)
- (step 1) `python3 plugin/tests/run.py test_runner -k plan_verify_wired` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: PlanVerifyWired 0s; cpu 1.3 s) / OK [ran] [tree 7c5c7946a935] [world c30dcdb9a4] (2026-11-30T03:54:44Z)
- (step 1) `python3 plugin/tests/run.py test_runner -k plan_verify_wired` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: PlanVerifyWired 0s; cpu 1.3 s) / OK [ran] [tree cb588293aad5] [world c30dcdb9a4] (2026-11-30T03:59:21Z)
- (step 2) `python3 plugin/tests/run.py test_runner -k resume_why_cleared` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: ResumeWhyCleared 0s; cpu 1.4 s) / OK [ran] [tree cb588293aad5] [world c30dcdb9a4] (2026-11-30T03:59:24Z)
- (step 3) `python3 plugin/tests/run.py test_serve -k apostrophe_park_reason` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: DeadEndResume 0s; cpu 1.4 s) / OK [ran] [tree cb588293aad5] [world c30dcdb9a4] (2026-11-30T03:59:26Z)
- (audit intent) `read T-6880, T-7137, T-7218 against the diff` → fm-reviewer: T-6880 wired (plan_verify in the builder prompt), T-7137 resume_why cleared before launch, T-7218 apostrophe kept; the ls-files -z part is captured as T-8554 [tree cb588293aad5] (2026-11-30T03:59:36Z)
- (audit edge) `read the resume clear and its failure paths` → fm-reviewer found 2 MEDIUM (clear after Popen escapes on OSError; busy lock left a stale reason): fixed by clearing before launch and returning False on LockTimeout, with a busy-lock test; the start-path wiring is verified by reading, not by a test [tree cb588293aad5] (2026-11-30T03:59:36Z)
- (audit adversary) `read the destructive sinks and the prompt path` → fm-reviewer: no new sinks; kill, unlink and stop paths guarded; apostrophe is safe, no shell [tree cb588293aad5] (2026-11-30T03:59:37Z)
- (ac 1) `python3 plugin/tests/run.py test_runner -k plan_verify_wired` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T03:59:21Z [ran] [tree cb588293aad5] [world c30dcdb9a4] (2026-11-30T03:59:52Z)
- (ac 2) `python3 plugin/tests/run.py test_runner -k resume_why_cleared` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T03:59:24Z [ran] [tree cb588293aad5] [world c30dcdb9a4] (2026-11-30T03:59:52Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k apostrophe_park_reason` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T03:59:26Z [ran] [tree cb588293aad5] [world c30dcdb9a4] (2026-11-30T03:59:52Z)
- (audit edge) `fm-reviewer intent, edge, adversary passes; test_serve + test_run_slots + test_runner green except PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap, which fails identically on base serve.py (pre-existing)` → resume clear moved before launch; busy lock returns False, covered by a test [tree cb588293aad5] (2026-11-30T03:59:52Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 7fd5ab22ba36] (2026-11-30T04:03:18Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7fd5ab22ba36] (2026-11-30T04:03:18Z)
- (ac 1) `python3 plugin/tests/run.py test_runner -k plan_verify_wired` → exit 0 · Ran 1 tests in 7.9s (1 jobs, 16 at a time; slowest: PlanVerifyWired 0s; cpu 6.8 s) / OK [ran] [tree c25617adc4a1297b47452240034017b8b96b1642] [world c30dcdb9a4] (2026-11-30T04:05:49Z)
- (ac 2) `python3 plugin/tests/run.py test_runner -k resume_why_cleared` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: ResumeWhyCleared 0s; cpu 1.4 s) / OK [ran] [tree c25617adc4a1297b47452240034017b8b96b1642] [world c30dcdb9a4] (2026-11-30T04:05:49Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k apostrophe_park_reason` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: DeadEndResume 1s; cpu 1.5 s) / OK [ran] [tree c25617adc4a1297b47452240034017b8b96b1642] [world c30dcdb9a4] (2026-11-30T04:05:49Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c25617adc4a1] (2026-11-30T04:06:13Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree c25617adc4a1] (2026-11-30T04:06:14Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree c25617adc4a1] (2026-11-30T04:06:14Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree c25617adc4a1] (2026-11-30T04:09:51Z)
- (ac 1) `python3 plugin/tests/run.py test_runner -k plan_verify_wired` → exit 0 · Ran 1 tests in 38.4s (1 jobs, 16 at a time; slowest: PlanVerifyWired 3s; cpu 7.9 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T04:29:35Z)
- (ac 2) `python3 plugin/tests/run.py test_runner -k resume_why_cleared` → exit 0 · Ran 1 tests in 44.2s (1 jobs, 16 at a time; slowest: ResumeWhyCleared 5s; cpu 7.7 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T04:29:35Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k apostrophe_park_reason` → exit 0 · Ran 1 tests in 51.7s (1 jobs, 16 at a time; slowest: DeadEndResume 7s; cpu 8.1 s; waited 8 s of 52 s wall for a slot (15%), 8 s summed over jobs) / OK [ran] [world c30dcdb9a4] (2026-11-30T04:29:35Z)
- (audit intent) `fm audit run (findings deferred to T-8575)` → ok [tree b1d73552a5a3] (2026-11-30T04:31:11Z)
- (audit adversary) `fm audit run (findings deferred to T-8575)` → ok [tree b1d73552a5a3] (2026-11-30T04:31:12Z)
- (audit edge) `fm audit run (findings deferred to T-8575)` → ok [tree b1d73552a5a3] (2026-11-30T04:31:13Z)
## Log
- 2026-11-29T23:26:05Z created
- 2026-11-30T03:47:49Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T03:48:06Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py
- 2026-11-30T03:48:57Z lane: ~/.claude/foreman.lanes/T-8329 on foreman/T-8329
- 2026-11-30T03:49:00Z focused
- 2026-11-30T03:49:00Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-30T03:49:14Z focused
- 2026-11-30T03:50:37Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py', 'plugin/tests/test_runner.py']
- 2026-11-30T03:50:39Z scope widened: the three members' code and tests live in serve.py (the queue runner: _prompt, start, plan) and test_serve.py; lanes.py and train.py are not touched by these criteria
- 2026-11-30T03:53:22Z follow-ups settled: f-83c87b57 captured T-8554
- 2026-11-30T04:00:07Z done
- 2026-11-30T04:00:18Z committed 2b11c4864b (4 files)
- 2026-11-30T04:05:30Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T05:22:51Z merged foreman/T-8329 in merge train
- 2026-12-03T05:22:41Z lane removed: ~/.claude/foreman.lanes/T-8329
## Follow-ups captured
- [captured T-8554] FIX: the queue runner's planning pass skips dep-blocked heads, remembers a failed plan attempt with a TTL so a run does not re-call Haiku for it, and lists tracked files with git ls-files -z so non-ASCII paths are read whole (rest of T-6880) (f-83c87b57 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-6841 [SECURITY M, done, 2 steps] Batch: core._git returns an empty string on fa…; sensitive() string stripping (core.py _… — lesson: A string-literal scanner needs a t…
- T-6768 [FIX M, done, 2 steps] Batch: FIX: a multi-line --step is cut to its …; Audit results are stored cut at about 4… — lesson: A text cut or join belongs in every pat…
- T-6831 [PERFORMANCE M, active, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesson…
- decision 2026-11-27: T-7148 closes with DeadEndResume red: it fails identically on its base d234b9fbc (the resume regex strips apostrophes, unchanged by this task); fixi…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py; re-ground the plan against them before editing
## Why not caught
test_runner busy-lock test and the existing DeadEndResume prompt tests
## Lessons
- a state clear must come before the launch that reads it, or its failure path leaves a stale reason
## Files touched
- plugin/lib/sampo/serve.py
- plugin/tests/test_serve.py
- plugin/tests/test_runner.py
