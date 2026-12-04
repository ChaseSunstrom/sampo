---
id: T-6677
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/examgrade.py, plugin/lib/sampo/budget.py, plugin/tests/test_exam.py, plugin/tests/test_run_slots.py, plugin/tests/test_slots.py, plugin/tests/run.py, plugin/lib/sampo/cli.py, plugin/tests/test_check_progress.py, plugin/tests/test_run_join.py, plugin/tests/test_run_record.py, plugin/lib/sampo/core.py, plugin/lib/sampo/models.py, plugin/lib/sampo/smith.py, plugin/tests/test_served_context.py]
depends_on: []
source: discovered
created: 2026-11-26T01:50:20Z
updated: 2026-11-28T13:31:11Z
asked: derived
batch: [T-3639, T-3984, T-4253, T-4262, T-4446, T-4479, T-4518]
planned_by: run-plan
plan_verify: [python3 -m pytest -q plugin/tests/test_exam.py, python3 -m pytest -q plugin/tests/test_run_slots.py, python3 -m pytest -q plugin/tests/test_slots.py]
base: d4312c4c5a1a3e0128db6cc88dad9e9e254345bf
base_tree: c7d1eb19ba16fe921fcf4360f2f613d851ca6a56
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-28T11:46:35Z
plan0_scope: [plugin/lib/sampo/examgrade.py, plugin/lib/sampo/budget.py, plugin/tests/test_exam.py, plugin/tests/test_run_slots.py, plugin/tests/test_slots.py]
base_note: Calibration: this plan states Choice 65% where FIX M closes (379) held on the first finish 90% of the time: 25 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
builder_model: haiku
ptier: risky
ptier_why: sensitive: sha1(
verified: strong
unproven: [meaning]
builder_returned: 2026-11-28T12:13:47Z
returned_tip: eee9d05b8b8db16b2e3b5ad30af17fb36e0fcef2
pilot_for: 2026-11-28T12:13:47Z
review_tree: 15cdae9dd9b5
pilot_tip: eee9d05b8b8db16b2e3b5ad30af17fb36e0fcef2
pilot_inputs: b60c85b49152025e7f817ceb74bf96fa877823bc805e3cb0f1ee0658643ef5c5
pilot_code: c6726b054b63
pilot_ok: []
changes_asked: lane-pilot
changes_asked_at: 2026-11-28T13:07:22Z
changes_asked_tree: 6228d12668a2
pilot_outcome: accepted
pilot_reason: 
deferred_to: T-7692
deferred_tree: 15cdae9dd9b5
reviewed_tip: 2fca575ff480bcff76bde92d5910acc6f5a3494d
accepted_tip: 2fca575ff480bcff76bde92d5910acc6f5a3494d
accepted_at: 1795872496.4
pilot_done_for: 2026-11-28T12:13:47Z
pilot_done_tip: eee9d05b8b8db16b2e3b5ad30af17fb36e0fcef2
pilot_done_at: 2026-11-28T13:21:43Z
lane_stop: merged 2026-11-28T13:31:09Z
---
# Batch: T-3421's slot-wait messages print once …; FIX: the exam arm reserves a flat $0.50…; Sampo check --affected print…
## Raw request
> T-3639: FIX: T-3421's slot-wait messages print once per waiting test class, so a busy pool floods the output with dozens of 'waiting for a test slot' lines; print once per run.py invocation (the request said once)
> T-3984: FIX: the exam arm reserves a flat $0.50 per scenario against the daily spend cap, but plain sessions cost $0.006 to $0.135, so the guard over-reserves 4 to 80 times and blocked T-3952's ladder A/B at the cap; reserve by model or a rolling average of recorded costs
> T-4253: FIX: sampo check --affected prints no failure detail when it stops at its deadline (exit 124): the T-4239 builder and the T-4221 lane both got a bare timeout with no class named; print the classes still running and the slowest finished ones at the deadline
> T-4262: FIX: a test run with one or two classes and no --deadline outlives the Bash tool's 120 s limit (run.py:1299 default max(8*cap, 600)), so the harness kills it and its output is lost (4 timeouts and 2 exit 143 in the digest): with no deadline given and at most two classes, stop near 100 s and print what finished, the slowest class and the rerun line with --deadline N
> T-4446: FIX: test runner, two findings from the T-4267/T-4268 close review. (1) run.py's run record computes ok as 'not failed and not cpu_red and bool(total or skip)', ignoring joined, while the exit code and OK line count joined classes: an all-joined green run exits 0 and leaves a red record. (2) a join's marker is keyed on the class and its input digest and matched by test count only (Joins.path, want = len(parts[c])): when names select different tests of one class with the same count, run B could take run A's green for a test it never ran; check whether names can select below class level with the cache on, and if so put the selected ids into the marker's identity (the cache record has the same shape: check it too). Also low: night's wait for a land does not re-run the usage and panic stops after waiting and has no shared budget per night; argv and selection are stored unredacted in the run record. DONE-WHEN: tests in test_run_record and test_run_join show an all-joined run records ok, and two runs selecting different tests of one class never join.
> T-4479: sampo check --hold writes nothing until it exits; a builder waiting 25 minutes sees no progress line: print one per finished class group
> T-4518: FIX: sampo code sent a 22,860-token prompt to an on-machine model whose profile says 24,576 and the server truncated it to 1,311 tokens, ending the run (exam split-j27-g12, invoice totals, gpu-gemma12-32k): the profile's context is not what the server gives one request. sampo code asks the server for its real per-request context once per run (the server's own props), budgets against that less the output reserve, and says so when the profile is wrong
## Interpretation
Reading 1: do T-3639, T-3984, T-4253, T-4262, T-4446, T-4479, T-4518 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6677. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3639: T-3421's slot-wait messages print once per waiting test class, so a busy pool floods the… works — verify with `python3 plugin/tests/run.py -k slot_wait_once`
- [x] T-3984: FIX: the exam arm reserves a flat $0.50 per scenario against the daily spend cap, but… works — verify with `python3 plugin/tests/run.py -k exam_reserve`
- [x] T-4253: Sampo check --affected prints no failure detail when it stops at its deadline (exit… works — verify with `python3 plugin/tests/run.py -k deadline_detail`
- [x] T-4262: A test run with one or two classes and no --deadline outlives the Bash tool's 120 s… works — verify with `python3 plugin/tests/run.py -k short_run_deadline`
- [x] T-4446: FIX: test runner, two findings from the T-4267/T-4268 close review. (1) run.py's run… works — verify with `python3 plugin/tests/run.py test_run_record test_run_join`
- [x] T-4479: Sampo check --hold writes nothing until it exits; a builder waiting 25 minutes sees no… works — verify with `python3 plugin/tests/run.py -k hold_progress`
- [x] T-4518: FIX: sampo code sent a 22,860-token prompt to an on-machine model whose profile says… works — verify with `python3 plugin/tests/run.py -k sampo_code_prompt_budget`
## Non-goals
## Approach (options → choice → why)
1. use what exists: the run.py -k selector, the existing deadline and cache code, and the run record and join marker code. Fails if: the join marker and the cache record do not carry the same identity fields, so each must be changed together. 2. do less: fix only the T-4446 correctness items and defer the output and timeout items. Likely outcome: five criteria stay red and the batch is not closed. 3. new runner: write a separate runner for short runs and progress output. Likely outcome: two code paths that diverge on deadline behaviour. Choice 1 (65%): option 1 keeps one runner, and each member's -k selector matches its own new test written in the first step. T-4446 names test_run_record and test_run_join directly, so its criterion uses those modules.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_exam_hard_grade.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/serve.py; past FIXes T-5386.
## Execution prompt
## Steps
1. [x] T-3639: T-3421's slot-wait messages print once per waiting test class, so a busy pool floods the…
2. [x] T-3984: FIX: the exam arm reserves a flat $0.50 per scenario against the daily spend cap, but…
3. [x] T-4253: Sampo check --affected prints no failure detail when it stops at its deadline (exit…
4. [x] T-4262: A test run with one or two classes and no --deadline outlives the Bash tool's 120 s…
5. [x] T-4446: FIX: test runner, two findings from the T-4267/T-4268 close review. (1) run.py's run…
6. [x] T-4479: Sampo check --hold writes nothing until it exits; a builder waiting 25 minutes sees no…
7. [x] T-4518: FIX: sampo code sent a 22,860-token prompt to an on-machine model whose profile says…
## Resume here
<!-- auto -->
- 2026-11-28T11:54:27Z step 6/7: T-4479: Sampo check --hold writes nothing until it exits; a builder waiting 25 minutes sees no…
- git: foreman/T-6677; 8 uncommitted: plugin/lib/sampo/budget.py, plugin/lib/sampo/cli.py, plugin/tests/run.py, plugin/tests/test_check_progress.py, plugin/tests/test_exam.py, plugin/tests/test_run_join.py, plugin/tests/test_run_record.py, plugin/tests/test_slots.py
- touched since last checkpoint: plugin/tests/test_check_progress.py, plugin/tests/test_run_join.py, plugin/tests/test_run_record.py, plugin/tests/run.py
## Docs impact
none: internal behaviour; the hold progress line and rerun hint are self-describing
## Verification evidence
- (step 1) `cd plugin/tests && python3 -m unittest test_slots` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-2586449-pc3do13l/.runlock' mode='w' encoding='UTF-8'> [ran] [tree d575d155828d] [world c30dcdb9a4] (2026-11-28T11:50:25Z)
- (step 2) `cd plugin/tests && python3 -m unittest test_exam.ExamReserve` → exit 0 · Ran 1 test in 0.047s / OK [ran] [tree d575d155828d] [world c30dcdb9a4] (2026-11-28T11:50:25Z)
- (step 3) `cd plugin/tests && python3 -m unittest test_check_progress` → exit 0 · Ran 14 tests in 2.838s / OK [ran] [tree d575d155828d] [world c30dcdb9a4] (2026-11-28T11:50:29Z)
- (step 4) `cd plugin/tests && python3 -m unittest test_check_progress.ShortRunDeadline` → exit 0 · Ran 2 tests in 0.000s / OK [ran] [tree a24068529112] [world c30dcdb9a4] (2026-11-28T11:51:04Z)
- (step 3) `cd plugin/tests && python3 -m unittest test_check_progress.SizedDeadline` → exit 0 · Ran 8 tests in 0.149s / OK [ran] [tree a24068529112] [world c30dcdb9a4] (2026-11-28T11:51:05Z)
- (step 5) `cd plugin/tests && python3 -m unittest test_run_record test_run_join` → exit 0 · Ran 85 tests in 35.466s / OK [ran] [tree c57d18fc6c7b] [world c30dcdb9a4] (2026-11-28T11:53:36Z)
- (step 6) `cd plugin/tests && python3 -m unittest test_check_progress` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-2917942-5ucr3l_7/.runlock' mode='w' encoding='UTF-8'> [ran] [tree b829079fcc23] [world c30dcdb9a4] (2026-11-28T11:56:54Z)
- (step 7) `cd plugin/tests && python3 -m unittest test_served_context` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-3066194-8oo3lmvn/.runlock' mode='w' encoding='UTF-8'> [ran] [tree c9f1335bd52c] [world c30dcdb9a4] (2026-11-28T12:00:04Z)
- `cd plugin/tests && python3 -m unittest test_served_context test_check_progress` → ✗ exit 1 · FAILED (failures=4, errors=5) / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-3552647-6bymbwza/.runlock' mode='w' encoding='UTF-8'> (start tree + this task's tests) [ran] [tree c9f1335bd52c] [world c30dcdb9a4] (2026-11-28T12:12:12Z)
- `cd plugin/tests && python3 -m unittest test_served_context test_check_progress` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-3559381-09irw5ql/.runlock' mode='w' encoding='UTF-8'> [ran] [tree c9f1335bd52c] [world c30dcdb9a4] (2026-11-28T12:12:12Z)
- (ac 1) `python3 plugin/tests/run.py -k slot_wait_once` → exit 0 · Ran 1 tests in 5.3s (1 jobs, 16 at a time; slowest: Slots 1s; cpu 4.3 s) / OK [ran] [tree c9f1335bd52c] [world c30dcdb9a4] (2026-11-28T12:12:53Z)
- (ac 2) `python3 plugin/tests/run.py -k exam_reserve` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: ExamReserve 0s; cpu 1.4 s) / OK [ran] [tree c9f1335bd52c] [world c30dcdb9a4] (2026-11-28T12:12:53Z)
- (ac 3) `python3 plugin/tests/run.py -k deadline_detail` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: SizedDeadline 0s; cpu 1.3 s) / OK [ran] [tree c9f1335bd52c] [world c30dcdb9a4] (2026-11-28T12:12:53Z)
- (ac 4) `python3 plugin/tests/run.py -k short_run_deadline` → exit 0 · Ran 2 tests in 1.2s (1 jobs, 16 at a time; slowest: ShortRunDeadline 0s; cpu 1.0 s) / OK [ran] [tree c9f1335bd52c] [world c30dcdb9a4] (2026-11-28T12:12:53Z)
- (ac 5) `python3 plugin/tests/run.py test_run_record test_run_join` → exit 0 · Ran 85 tests in 10.1s (28 jobs, 16 at a time; slowest: Selection 5s, Scope 3s, RunId 3s; cpu 34.3 s) / OK [ran] [tree c9f1335bd52c] [world c30dcdb9a4] (2026-11-28T12:12:53Z)
- (ac 6) `python3 plugin/tests/run.py -k hold_progress` → exit 0 · Ran 3 tests in 3.2s (1 jobs, 16 at a time; slowest: HoldProgress 2s; cpu 1.0 s) / OK [ran] [tree c9f1335bd52c] [world c30dcdb9a4] (2026-11-28T12:12:53Z)
- (ac 7) `python3 plugin/tests/run.py -k sampo_code_prompt_budget` → exit 0 · Ran 5 tests in 1.6s (2 jobs, 16 at a time; slowest: Smith 1s, LlamaCppProps 0s; cpu 1.5 s) / OK [ran] [tree c9f1335bd52c] [world c30dcdb9a4] (2026-11-28T12:12:53Z)
- (audit intent) `unittest green: test_exam test_slots test_check_progress test_run_join test_run_record test_served_context (284, 1 skipped); test_code test_code_truncation (163). Red→green proved on start tree (failures=4, errors=5). Intent: each item of the seven FIX lines has its own test. Adversary: selection_digest (sha1) is an identity check for whether a join's green covers the same tests, not a security boundary; a collision could only join a green for a different selection, so the digest is checked against the run's ids on read. Edge: a held run's echo that raises is suppressed so the run's output stays intact; a timeout keeps the lines read so far. T-3639 already satisfied; T-3984 red not separately observed; T-4446 low items (wait-for-land re-run, unredacted argv in run record) left undone.` → each FIX item maps to a test; T-3639 needed no code [tree c9f1335bd52c] (2026-11-28T12:12:53Z)
- (audit adversary) `unittest green: test_exam test_slots test_check_progress test_run_join test_run_record test_served_context (284, 1 skipped); test_code test_code_truncation (163). Red→green proved on start tree (failures=4, errors=5). Intent: each item of the seven FIX lines has its own test. Adversary: selection_digest (sha1) is an identity check for whether a join's green covers the same tests, not a security boundary; a collision could only join a green for a different selection, so the digest is checked against the run's ids on read. Edge: a held run's echo that raises is suppressed so the run's output stays intact; a timeout keeps the lines read so far. T-3639 already satisfied; T-3984 red not separately observed; T-4446 low items (wait-for-land re-run, unredacted argv in run record) left undone.` → selection_digest is an identity check, a collision only joins a green for another selection; read against the run ids; not a security boundary [tree c9f1335bd52c] (2026-11-28T12:12:53Z)
- (audit edge) `unittest green: test_exam test_slots test_check_progress test_run_join test_run_record test_served_context (284, 1 skipped); test_code test_code_truncation (163). Red→green proved on start tree (failures=4, errors=5). Intent: each item of the seven FIX lines has its own test. Adversary: selection_digest (sha1) is an identity check for whether a join's green covers the same tests, not a security boundary; a collision could only join a green for a different selection, so the digest is checked against the run's ids on read. Edge: a held run's echo that raises is suppressed so the run's output stays intact; a timeout keeps the lines read so far. T-3639 already satisfied; T-3984 red not separately observed; T-4446 low items (wait-for-land re-run, unredacted argv in run record) left undone.` → echo that raises is suppressed; timeout keeps lines read; run_ok with joined=None still false [tree c9f1335bd52c] (2026-11-28T12:12:53Z)
- (audit intent) `unittest green: test_exam test_slots test_check_progress test_run_join test_run_record test_served_context (284, 1 skipped); test_code test_code_truncation (163). Red→green proved on start tree (failures=4, errors=5). Intent: each item of the seven FIX lines has its own test. Adversary: selection_digest (sha1) is an identity check for whether a join's green covers the same tests, not a security boundary; a collision could only join a green for a different selection, so the digest is checked against the run's ids on read. Edge: a held run's echo that raises is suppressed so the run's output stays intact; a timeout keeps the lines read so far. T-3639 already satisfied; T-3984 red not separately observed; T-4446 low items (wait-for-land re-run, unredacted argv in run record) left undone.` → each FIX item maps to a test; T-3639 needed no code [tree c9f1335bd52c] (2026-11-28T12:13:14Z)
- (audit adversary) `unittest green: test_exam test_slots test_check_progress test_run_join test_run_record test_served_context (284, 1 skipped); test_code test_code_truncation (163). Red→green proved on start tree (failures=4, errors=5). Intent: each item of the seven FIX lines has its own test. Adversary: selection_digest (sha1) is an identity check for whether a join's green covers the same tests, not a security boundary; a collision could only join a green for a different selection, so the digest is checked against the run's ids on read. Edge: a held run's echo that raises is suppressed so the run's output stays intact; a timeout keeps the lines read so far. T-3639 already satisfied; T-3984 red not separately observed; T-4446 low items (wait-for-land re-run, unredacted argv in run record) left undone.` → selection_digest is an identity check, a collision only joins a green for another selection; read against the run ids; not a security boundary [tree c9f1335bd52c] (2026-11-28T12:13:14Z)
- (audit edge) `unittest green: test_exam test_slots test_check_progress test_run_join test_run_record test_served_context (284, 1 skipped); test_code test_code_truncation (163). Red→green proved on start tree (failures=4, errors=5). Intent: each item of the seven FIX lines has its own test. Adversary: selection_digest (sha1) is an identity check for whether a join's green covers the same tests, not a security boundary; a collision could only join a green for a different selection, so the digest is checked against the run's ids on read. Edge: a held run's echo that raises is suppressed so the run's output stays intact; a timeout keeps the lines read so far. T-3639 already satisfied; T-3984 red not separately observed; T-4446 low items (wait-for-land re-run, unredacted argv in run record) left undone.` → echo that raises is suppressed; timeout keeps lines read; run_ok with joined=None still false [tree c9f1335bd52c] (2026-11-28T12:13:14Z)
- (ac 1) `python3 plugin/tests/run.py -k slot_wait_once` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: Slots 1s; cpu 1.3 s) / OK [ran] [tree 3c5593d84ce70a66362a8bc785547ab8158af82c] [world c30dcdb9a4] (2026-11-28T12:14:15Z)
- (ac 2) `python3 plugin/tests/run.py -k exam_reserve` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: ExamReserve 0s; cpu 1.3 s) / OK [ran] [tree 3c5593d84ce70a66362a8bc785547ab8158af82c] [world c30dcdb9a4] (2026-11-28T12:14:15Z)
- (ac 3) `python3 plugin/tests/run.py -k deadline_detail` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: SizedDeadline 0s; cpu 1.2 s) / OK [ran] [tree 3c5593d84ce70a66362a8bc785547ab8158af82c] [world c30dcdb9a4] (2026-11-28T12:14:15Z)
- (ac 4) `python3 plugin/tests/run.py -k short_run_deadline` → exit 0 · Ran 2 tests in 1.3s (1 jobs, 16 at a time; slowest: ShortRunDeadline 0s; cpu 1.1 s) / OK [ran] [tree 3c5593d84ce70a66362a8bc785547ab8158af82c] [world c30dcdb9a4] (2026-11-28T12:14:15Z)
- (ac 5) `python3 plugin/tests/run.py test_run_record test_run_join` → exit 0 · Ran 44 tests in 11.4s (28 jobs, 16 at a time; slowest: Selection 5s, Last 3s, RunId 3s; cpu 37.0 s); 41 more green in the cache / OK [ran] [tree 3c5593d84ce70a66362a8bc785547ab8158af82c] [world c30dcdb9a4] (2026-11-28T12:14:15Z)
- (ac 6) `python3 plugin/tests/run.py -k hold_progress` → exit 0 · Ran 3 tests in 3.2s (1 jobs, 16 at a time; slowest: HoldProgress 2s; cpu 1.0 s) / OK [ran] [tree 3c5593d84ce70a66362a8bc785547ab8158af82c] [world c30dcdb9a4] (2026-11-28T12:14:15Z)
- (ac 7) `python3 plugin/tests/run.py -k sampo_code_prompt_budget` → exit 0 · Ran 5 tests in 1.8s (2 jobs, 16 at a time; slowest: Smith 1s, LlamaCppProps 0s; cpu 1.7 s) / OK [ran] [tree 3c5593d84ce70a66362a8bc785547ab8158af82c] [world c30dcdb9a4] (2026-11-28T12:14:15Z)
- (ac 1) `python3 plugin/tests/run.py -k slot_wait_once` → exit 0 · Ran 1 tests in 11.0s (1 jobs, 16 at a time; slowest: Slots 1s; cpu 7.1 s) / OK [ran] [tree 15cdae9dd9b5572de50d7072efaf725a9f841b0c] [world c30dcdb9a4] (2026-11-28T13:16:46Z)
- (ac 2) `python3 plugin/tests/run.py -k exam_reserve` → exit 0 · Ran 1 tests in 2.8s (1 jobs, 16 at a time; slowest: ExamReserve 0s; cpu 1.5 s) / OK [ran] [tree 15cdae9dd9b5572de50d7072efaf725a9f841b0c] [world c30dcdb9a4] (2026-11-28T13:16:46Z)
- (ac 3) `python3 plugin/tests/run.py -k deadline_detail` → exit 0 · Ran 1 tests in 2.6s (1 jobs, 16 at a time; slowest: SizedDeadline 0s; cpu 1.4 s) / OK [ran] [tree 15cdae9dd9b5572de50d7072efaf725a9f841b0c] [world c30dcdb9a4] (2026-11-28T13:16:46Z)
- (ac 4) `python3 plugin/tests/run.py -k short_run_deadline` → exit 0 · Ran 2 tests in 2.6s (1 jobs, 16 at a time; slowest: ShortRunDeadline 0s; cpu 1.5 s) / OK [ran] [tree 15cdae9dd9b5572de50d7072efaf725a9f841b0c] [world c30dcdb9a4] (2026-11-28T13:16:46Z)
- (ac 5) `python3 plugin/tests/run.py test_run_record test_run_join` → exit 0 · Ran 85 tests in 34.3s (47 jobs, 16 at a time; slowest: KnownRed.test_not_known_red_once_the_record_is_older_than_the_window_so_no_flaky_line 3s, KnownRed.test_known_red_first_never_skips_a_class_and_the_switch_turns_it_off 3s, KnownRed.test_red_then_green_on_the_same_inputs_says_flaky_exits_0_and_is_not_known_red_after 3s; cpu 45.2 s; waited 19 s of 34 s wall for a slot (56%), 152 s summed over jobs) / OK [ran] [tree 15cdae9dd9b5572de50d7072efaf725a9f841b0c] [world c30dcdb9a4] (2026-11-28T13:16:46Z)
- (ac 6) `python3 plugin/tests/run.py -k hold_progress` → exit 0 · Ran 5 tests in 14.7s (1 jobs, 16 at a time; slowest: HoldProgress 12s; cpu 1.5 s) / OK [ran] [tree 15cdae9dd9b5572de50d7072efaf725a9f841b0c] [world c30dcdb9a4] (2026-11-28T13:16:46Z)
- (ac 7) `python3 plugin/tests/run.py -k sampo_code_prompt_budget` → exit 0 · Ran 5 tests in 4.1s (2 jobs, 16 at a time; slowest: Smith 2s, LlamaCppProps 0s; cpu 2.3 s) / OK [ran] [tree 15cdae9dd9b5572de50d7072efaf725a9f841b0c] [world c30dcdb9a4] (2026-11-28T13:16:46Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 15cdae9dd9b5] (2026-11-28T13:21:28Z)
- (audit intent) `fm audit run (findings deferred to T-7692)` → ok [tree 15cdae9dd9b5] (2026-11-28T13:21:29Z)
- (audit edge) `fm audit run (findings deferred to T-7692)` → ok [tree 15cdae9dd9b5] (2026-11-28T13:21:30Z)
- (audit operator) `fm audit run (findings deferred to T-7692)` → ok [tree 15cdae9dd9b5] (2026-11-28T13:21:31Z)
- (audit maintainer) `fm audit run (findings deferred to T-7692)` → ok [tree 15cdae9dd9b5] (2026-11-28T13:21:32Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 15cdae9dd9b5] (2026-11-28T13:28:09Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 15cdae9dd9b5] (2026-11-28T13:28:09Z)
- (audit intent) `fm audit run (findings deferred to T-7692)` → ok [tree 15cdae9dd9b5] (2026-11-28T13:28:10Z)
- (audit edge) `fm audit run (findings deferred to T-7692)` → ok [tree 15cdae9dd9b5] (2026-11-28T13:28:10Z)
- (audit maintainer) `fm audit run (findings deferred to T-7692)` → ok [tree 15cdae9dd9b5] (2026-11-28T13:28:11Z)
## Log
- 2026-11-26T01:50:20Z created
- 2026-11-27T14:05:47Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T14:05:59Z planning pass: scope plugin/lib/sampo/examgrade.py, plugin/lib/sampo/budget.py, plugin/tests/test_exam.py, plugin/tests/test_run_slots.py, plugin/tests/test_slots.py
- 2026-11-28T11:46:33Z lane: ~/.claude/foreman.lanes/T-6677 on foreman/T-6677
- 2026-11-28T11:46:35Z focused
- 2026-11-28T11:46:35Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-28T11:46:50Z focused
- 2026-11-28T11:49:15Z set scope=['plugin/lib/sampo/examgrade.py', 'plugin/lib/sampo/budget.py', 'plugin/tests/test_exam.py', 'plugin/tests/test_run_slots.py', 'plugin/tests/test_slots.py', 'plugin/tests/run.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_check_progress.py']
- 2026-11-28T11:49:16Z scope widened to run.py, cli.py, test_check_progress.py: the batch's T-4253/T-4262/T-4479 deadline, progress and hold output live there (the planned scope named only the exam and slot files)
- 2026-11-28T11:52:59Z set scope=['plugin/lib/sampo/examgrade.py', 'plugin/lib/sampo/budget.py', 'plugin/tests/test_exam.py', 'plugin/tests/test_run_slots.py', 'plugin/tests/test_slots.py', 'plugin/tests/run.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_check_progress.py', 'plugin/tests/test_run_join.py', 'plugin/tests/test_run_record.py']
- 2026-11-28T11:52:59Z scope widened: test_run_join.py and test_run_record.py hold the T-4446 join-identity and run-record tests (the batch names test_run_join/test_run_record)
- 2026-11-28T11:55:43Z set scope=['plugin/lib/sampo/examgrade.py', 'plugin/lib/sampo/budget.py', 'plugin/tests/test_exam.py', 'plugin/tests/test_run_slots.py', 'plugin/tests/test_slots.py', 'plugin/tests/run.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_check_progress.py', 'plugin/tests/test_run_join.py', 'plugin/tests/test_run_record.py', 'plugin/lib/sampo/core.py']
- 2026-11-28T11:55:43Z scope: core.py run_command echo= for T-4479 (line echo of a held run's output)
- 2026-11-28T11:57:45Z set scope=['plugin/lib/sampo/examgrade.py', 'plugin/lib/sampo/budget.py', 'plugin/tests/test_exam.py', 'plugin/tests/test_run_slots.py', 'plugin/tests/test_slots.py', 'plugin/tests/run.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_check_progress.py', 'plugin/tests/test_run_join.py', 'plugin/tests/test_run_record.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/models.py', 'plugin/lib/sampo/smith.py', 'plugin/tests/test_served_context.py']
- 2026-11-28T11:57:46Z scope: T-4518 touches models.py (_props_context), smith.py (served budget), test_served_context.py
- 2026-11-28T12:13:23Z affected tests waived: the affected set is 147 of 755 files (47% of recorded seconds): too long for a close; the land train runs the full gate on this tree after merge, and the six modules plus test_code were run green here
- 2026-11-28T12:13:26Z done
- 2026-11-28T12:13:33Z committed 7927f4ed4 (13 files)
- 2026-11-28T12:13:47Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T13:21:35Z speed note: 3 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/core.py: pr.wait(timeout=every if left is None else min(every, left)); plugin/lib/sampo/core.py: raise subprocess.TimeoutExpired(pr.args, timeout, output="".join(lines)) from N…; plugin/lib/sampo/core.py: raise subprocess.TimeoutExpired(pr.args, None, output="".join(lines))  # no tim… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-28T13:28:13Z speed note: 3 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/core.py: pr.wait(timeout=every if left is None else min(every, left)); plugin/lib/sampo/core.py: raise subprocess.TimeoutExpired(pr.args, timeout, output="".join(lines)) from N…; plugin/lib/sampo/core.py: raise subprocess.TimeoutExpired(pr.args, None, output="".join(lines))  # no tim… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-28T13:31:09Z merged foreman/T-6677 in merge train
- 2026-11-28T13:31:11Z lane removed: ~/.claude/foreman.lanes/T-6677
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6831 [PERFORMANCE M, blocked, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesso…
- T-7026 [FEATURE M, active, 6 steps] Local models build real lanes in shadow, one local-vs-Claude parity record, and the site shows the measured results
- T-6707 [FIX M, active, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_budget.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/tests/test_run_slots.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
test_check_progress HoldProgress would have caught the missing echo= before the hold path
## Lessons
- an echo for a waiting run needs its reader thread to own the pipe; a timeout raises with the text read so far
## Files touched
- plugin/lib/sampo/budget.py
- plugin/tests/test_exam.py
- plugin/tests/test_slots.py
- plugin/tests/test_check_progress.py
- plugin/lib/sampo/cli.py
- plugin/tests/run.py
- plugin/tests/test_run_join.py
- plugin/tests/test_run_record.py
- plugin/lib/sampo/core.py
- plugin/tests/test_served_context.py
- plugin/lib/sampo/models.py
- plugin/lib/sampo/smith.py
