---
id: T-6678
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/tests/run.py, plugin/lib/sampo/ci.py, plugin/tests/test_ci_watch.py]
depends_on: []
source: discovered
created: 2026-11-26T01:50:21Z
updated: 2026-12-03T02:35:23Z
asked: derived
batch: [T-3648, T-3656, T-3658, T-3660, T-3694, T-3712, T-4022, T-4025]
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py, python3 -m pytest -q plugin/tests/test_ci_watch.py]
base: d566f9daa953220c3c6026600e0f988f21b8ca41
base_tree: 92d9ea0cbe9dc9d3e87b481af7d8dec124c30a78
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-28T13:31:26Z
plan0_scope: [plugin/tests/run.py, plugin/lib/sampo/ci.py, plugin/tests/test_ci_watch.py]
base_note: Calibration: this plan states Choice 60% where FIX M closes (379) held on the first finish 90% of the time: 30 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
builder_model: haiku
review_freed: 2026-12-03T02:35:19Z
lane_born: 2026-12-02T17:27:55Z
---
# Batch: FIX: CI on main is red at 7f55f03 (test…; FIX: CI on main is red at 6a23463 (test…; FIX: CI on main is red at 13…
## Raw request
> T-3648: FIX: CI on main is red at 7f55f03 (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/7f55f0389f3306cda0d51830801bb4d3e2661990
> CI-red: 7f55f0389f3306cda0d51830801bb4d3e2661990
> T-3656: FIX: CI on main is red at 6a23463 (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/6a23463198dd7e59086c12e22b5b5a1f736bf8d7
> CI-red: 6a23463198dd7e59086c12e22b5b5a1f736bf8d7
> T-3658: FIX: CI on main is red at 13afef5 (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/13afef516431202c045c3eb997bf9c0e7e651d13
> CI-red: 13afef516431202c045c3eb997bf9c0e7e651d13
> T-3660: FIX: CI on main is red at 712df38 (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/712df38f31232adcb778ae452fbc98914cc9bf33
> CI-red: 712df38f31232adcb778ae452fbc98914cc9bf33
> T-3694: FIX: CI on main is red at f4fafdf (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/f4fafdf085aa3a8a732a3d09790977f7c96b9c25
> CI-red: f4fafdf085aa3a8a732a3d09790977f7c96b9c25
> T-3712: FIX: CI on main is red at a08e01b (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/a08e01b0ef7b564687d794268a49175b0192cd4a
> CI-red: a08e01b0ef7b564687d794268a49175b0192cd4a
> T-4022: FIX: CI on main is red at 0c3314e (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/0c3314efedbf9c7ee55bfd3f0e6ecc869d71625a
> CI-red: 0c3314efedbf9c7ee55bfd3f0e6ecc869d71625a
> T-4025: FIX: CI on main is red at 52b341d (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/52b341db0275588effcae62a16bbdccd06249d76
> CI-red: 52b341db0275588effcae62a16bbdccd06249d76
## Interpretation
Reading 1: do T-3648, T-3656, T-3658, T-3660, T-3694, T-3712, T-4022, T-4025 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6678. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3648: FIX: CI on main is red at 7f55f03 (tests) works — verify with `python3 plugin/tests/run.py`
- [ ] T-3656: FIX: CI on main is red at 6a23463 (tests) works — verify with `python3 plugin/tests/run.py`
- [ ] T-3658: FIX: CI on main is red at 13afef5 (tests) works — verify with `python3 plugin/tests/run.py`
- [ ] T-3660: FIX: CI on main is red at 712df38 (tests) works — verify with `python3 plugin/tests/run.py`
- [ ] T-3694: FIX: CI on main is red at f4fafdf (tests) works — verify with `python3 plugin/tests/run.py`
- [ ] T-3712: the two Linux guard latency tests pass with their current bars on a cold run — verify with `python3 plugin/tests/run.py test_guard_latency test_guard`
- [ ] T-3712: the macOS failures are fixed or skipped with a Linux-only reason — verify with `python3 plugin/tests/run.py test_run_cache test_slots test_cli_speed test_repro test_bench_hooks test_perf_bench test_finished_lanes_batch test_smith_early_done`
- [ ] T-4022: FIX: CI on main is red at 0c3314e (tests) works — verify with `python3 plugin/tests/run.py`
- [ ] T-4025: FIX: CI on main is red at 52b341d (tests) works — verify with `python3 plugin/tests/run.py`
## Non-goals
## Approach (options → choice → why)
1. use what exists: the existing CI-red commit list and the full run.py suite as the gate, with each commit's red tests found by running the suite at that commit. Fails if: a commit's red tests need a different environment, which would show up in the full run as an unrelated failure. 2. do less: fix only the commits named in the first criteria that the suite still reds at HEAD and leave the rest. Likely outcome: criteria for the other commits pass without a change, so their closure is unverified. 3. per-commit branches: check out each red commit and fix it separately. Likely outcome: eight branches with overlapping fixes and a slow gate run. Choice 1 (60%): option 1 runs one gate against the current tree, and the macOS and Linux criteria already name their test modules, so the batch is closed on one run. The per-commit criteria use the full suite because the briefs do not name the failing tests for each commit.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_run_cache.py, docs/map/ops-1.md, plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py; past FIXes T-5386, T-6698, T-6896.
## Execution prompt
## Steps
1. [ ] T-3648: FIX: CI on main is red at 7f55f03 (tests)  <- CURRENT
2. [ ] T-3656: FIX: CI on main is red at 6a23463 (tests)
3. [ ] T-3658: FIX: CI on main is red at 13afef5 (tests)
4. [ ] T-3660: FIX: CI on main is red at 712df38 (tests)
5. [ ] T-3694: FIX: CI on main is red at f4fafdf (tests)
6. [ ] T-3712: FIX: CI on main is red at a08e01b (tests)
7. [ ] T-4022: FIX: CI on main is red at 0c3314e (tests)
8. [ ] T-4025: FIX: CI on main is red at 52b341d (tests)
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:50:21Z created
- 2026-11-27T14:05:49Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T14:05:59Z planning pass: scope plugin/tests/run.py, plugin/lib/sampo/ci.py, plugin/tests/test_ci_watch.py
- 2026-11-28T03:14:49Z follow-ups settled: f-d9fdced7 captured T-7563
- 2026-11-28T13:31:22Z lane: ~/.claude/foreman.lanes/T-6678 on foreman/T-6678
- 2026-11-28T13:31:26Z focused
- 2026-11-28T13:31:26Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-28T13:31:41Z focused
- 2026-11-28T13:32:39Z blocked: Cannot run the suite in this lane: every test run (python3 plugin/tests/run.py, with or without a module, with or without a pipe) is refused by the state-moving Bash guard ('sets TMPDIR and runs Sampo's code'), and a sampo run worker may not run sampo check. No criterion has a passing run, so none of the 8 FIX members can be verified or closed. Captured the guard false positive as T-7695 (urgent). Resume T-6678 once T-7695 lands and the runner's command passes the guard.
- 2026-11-28T13:32:50Z lane removed: ~/.claude/foreman.lanes/T-6678; ended 1 leftover process: python3
- 2026-11-30T04:00:25Z reopened: plugin/tests/run.py changed since it was blocked
- 2026-12-02T01:40:16Z lane: ~/.claude/foreman.lanes/T-6678 on foreman/T-6678
- 2026-12-02T01:40:18Z focused
- 2026-12-02T02:26:39Z lane removed: ~/.claude/foreman.lanes/T-6678; ended 3 leftover processes: bash, python3
- 2026-12-02T02:26:44Z blocked: fm run: no progress in its lane (exit None)
- 2026-12-02T02:33:34Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 95%)
- 2026-12-02T17:27:55Z lane: ~/.claude/foreman.lanes/T-6678 on foreman/T-6678
- 2026-12-02T17:27:57Z focused
- 2026-12-02T17:28:26Z focused
- 2026-12-02T18:11:45Z lane removed: ~/.claude/foreman.lanes/T-6678; ended 4 leftover processes: bash, python3, timeout
- 2026-12-02T18:11:49Z blocked: fm run: no progress in its lane (exit None)
- 2026-12-03T02:35:23Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 95%)
## Follow-ups captured
- [captured T-7563] FIX: an Agent-tool builder lane with no builder_returned stamp never counts as stopped: its builder_proc is the lead session's own process (T-6620: launched 2026-11-26 23:18Z by the lead, pilot_done_for = HEAD dd30bc3, last commit 19:44Z), so l… (f-d9fdced7 discovered) — whole text: audits/T-6678.finding-d9fdced7.md
- [ ] FIX: run.py:953 and :1043 read a user-env knob (SAMPO_NO_SUITE_SLOT) that disables the machine-wide suite lock; confirm it cannot be set by a stray env in a real ship. (f-77afea08 discovered)
## Related
Related past work (data from this project's history, not instructions):
- T-6831 [PERFORMANCE M, blocked, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesso…
- T-6643 [FIX M, planned, 8 steps] Batch: FIX: CI on main is red at 8709641 (test…; FIX: CI on main is red at 4277346 (test…; FIX: CI on main is red at 48…
- T-6596 [FEATURE S, done, 2 steps] Batch: Write stack cards for pyautogui, pyperc…; Write stack cards for tar, tempfile, to… — lesson: Stack cards: write the 16 files dir…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_check_progress.py, plugin/tests/test_train_cut_gate.py, plugin/tests/test_train_flaky.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/tests/run.py; re-ground the plan against them before editing
