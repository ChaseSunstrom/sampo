---
id: T-6856
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/tests/test_lock_wait.py, plugin/tests/test_lanepilot.py, plugin/lib/sampo/lanepilot.py]
depends_on: []
source: discovered
created: 2026-11-26T01:51:55Z
updated: 2026-12-03T00:13:31Z
asked: derived
batch: [T-6534, T-6577]
planned_by: run-plan
plan_verify: [python3 -I -m pytest -q plugin/tests/test_lock_wait.py, python3 -I -m pytest -q plugin/tests/test_lanepilot.py]
base: 446fd5b371f12f950ee72a1c2d7e194ae6ee0386
base_tree: 96d0297086dae2a08596f22883cba3bc1f8cfde0
lane_born: 2026-12-02T22:36:25Z
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-12-02T22:36:30Z
plan0_scope: [plugin/tests/test_lock_wait.py, plugin/tests/test_lanepilot.py, plugin/lib/sampo/lanepilot.py]
builder_model: haiku
review_tree: 309b77eb01b4
changes_asked: a6d37db664ff3bac8
changes_asked_at: 2026-12-02T23:06:08Z
changes_asked_tree: 2f42e44c7246
recoveries: [run_unfinished@2026-12-02T23:09:56Z]
ptier: small
ptier_why: M, 2 file(s), 59 changed lines, linked tests
verified: strong
unproven: [meaning]
deferred_to: T-10255
deferred_tree: 309b77eb01b4
reviewed_tip: 47b056409e3f50859ea2f3533ae4e7a09b1095bc
accepted_tip: 47b056409e3f50859ea2f3533ae4e7a09b1095bc
accepted_at: 1796254556.3
pilot_outcome: accepted
pilot_reason: 
builder_returned: 2026-12-02T23:37:14Z
returned_tip: 47b056409e3f50859ea2f3533ae4e7a09b1095bc
lane_stop: merged 2026-12-03T00:13:25Z
---
# Batch: PilotHaiku tests test_a_busy_lock_costs…; PilotHaiku busy-lock tests red on trunk…
## Raw request
> T-6534: PilotHaiku tests test_a_busy_lock_costs_no_wait_between_two_paid_runs and test_a_busy_ledger_on_the_escalation_or_the_lens_log_still_runs_the_sonnet_run fail on trunk (audit-lens timeouts)
> T-6577: PilotHaiku busy-lock tests red on trunk: test_a_busy_lock_costs_no_wait_between_two_paid_runs and test_a_busy_ledger_on_the_escalation... accept refuses with audit missing for intent/adversary (unlogged deferred audits never written)
## Interpretation
Reading 1: do T-6534, T-6577 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6856. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-6534: PilotHaiku tests test_a_busy_lock_costs_no_wait_between_two_paid_runs and… works — verify with `python3 plugin/tests/run.py -k busy_lock_costs_no_wait`
- [x] T-6577: PilotHaiku busy-lock tests red on trunk:… works — verify with `python3 plugin/tests/run.py -k busy_ledger_on_the_escalation`
## Non-goals
## Approach (options → choice → why)
1. use what exists: fix the deferred audit path so unlogged intent and adversary audits are written before accept checks them; fails if: the audit is written only on the success path, so the timeout case stays red. 2. do less: mark the two tests as skipped with a reason; likely outcome: the suite goes green while the bug stays, so this option is rejected. 3. rewrite the busy lock; fails if: the lock change alters the paid-run ordering that other PilotHaiku tests depend on. Choice 1 (65%): the defect is in the ledger write, so a narrow fix is enough, and the two tests then pin the behavior.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanepilot_fix.py, plugin/lib/sampo/core.py, CHANGELOG.md, plugin/lib/sampo/cli.py, plugin/tests/test_lanes.py; past FIXes T-6188, T-6239, T-6496, T-6570, T-6836.
## Execution prompt
## Steps
1. [x] T-6534: PilotHaiku tests test_a_busy_lock_costs_no_wait_between_two_paid_runs and…
2. [x] T-6577: PilotHaiku busy-lock tests red on trunk:…
## Resume here
## Docs impact
none
## Verification evidence
- (step 1) `python3 plugin/tests/run.py -k busy_lock_costs_no_wait` → exit 0 · Ran 1 tests in 16.4s (1 jobs, 14 at a time; slowest: PilotHaiku 3s; cpu 2.8 s; waited 12 s of 16 s wall for a slot (72%), 12 s summed over jobs) / OK [ran] [tree 9c9d40b95df4] [world c30dcdb9a4] (2026-12-02T22:56:25Z)
- (step 2) `python3 plugin/tests/run.py -k busy_ledger_on_the_escalation` → exit 0 · Ran 1 tests in 25.4s (1 jobs, 14 at a time; slowest: PilotHaiku 3s; cpu 2.9 s; waited 20 s of 25 s wall for a slot (79%), 20 s summed over jobs) / OK [ran] [tree 9c9d40b95df4] [world c30dcdb9a4] (2026-12-02T22:56:52Z)
- (step 2) `python3 -m pytest -q plugin/tests/test_lock_wait.py` → exit 0 · ................                                                         [100%] / 16 passed in 21.81s [ran] [tree 9c9d40b95df4] [world c30dcdb9a4] (2026-12-02T22:57:23Z)
- (step 1) `python3 plugin/tests/run.py -k busy_lock_costs_no_wait -k cache_write_that_finds -k ledger_busy_at_the_round_try` → exit 0 · Ran 3 tests in 6.8s (3 jobs, 14 at a time; slowest: PilotHaiku.test_a_cache_write_that_finds_the_lock_busy_does_not_fail_the_pilot 2s, PilotHaiku.test_a_busy_lock_costs_no_wait_between_two_paid_runs 2s, PilotHaiku.test_a_ledger_busy_at_the_round_try_gets_its_lens_lines_on_the_wait_and_accepts 2s; cpu 6.0 s) / OK [ran] [tree 2f42e44c7246] [world c30dcdb9a4] (2026-12-02T23:03:34Z)
- (step 2) `python3 plugin/tests/run.py -k busy_ledger_on_the_escalation -k ledger_busy_at_the_round_try` → exit 0 · Ran 2 tests in 3.2s (2 jobs, 14 at a time; slowest: PilotHaiku.test_a_ledger_busy_at_the_round_try_gets_its_lens_lines_on_the_wait_and_accepts 2s, PilotHaiku.test_a_busy_ledger_on_the_escalation_or_the_lens_log_still_runs_the_sonnet_run 2s; cpu 4.2 s) / OK [ran] [tree 2f42e44c7246] [world c30dcdb9a4] (2026-12-02T23:03:38Z)
- (step 2) `python3 -m pytest -q plugin/tests/test_lock_wait.py` → exit 0 · ................                                                         [100%] / 16 passed in 21.83s [ran] [tree 2f42e44c7246] [world c30dcdb9a4] (2026-12-02T23:04:14Z)
- (step 2) `python3 -m pytest -q plugin/tests/test_lanepilot.py` → exit 0 · ............................................................... [ 85%] / ..... · files changed during the run [ran] [tree 9c9d40b95df4] [world c30dcdb9a4] (2026-12-02T23:07:13Z)
- (step 1) `python3 plugin/tests/run.py -k busy_lock_costs_no_wait` → exit 0 · Ran 1 tests in 3.8s (1 jobs, 14 at a time; slowest: PilotHaiku 2s; cpu 2.7 s) / OK [ran] [tree bad7e89549e8] [world c30dcdb9a4] (2026-12-02T23:23:11Z)
- (step 2) `python3 plugin/tests/run.py -k busy_ledger_on_the_escalation` → exit 0 · Ran 1 tests in 3.7s (1 jobs, 14 at a time; slowest: PilotHaiku 2s; cpu 2.7 s) / OK [ran] [tree bad7e89549e8] [world c30dcdb9a4] (2026-12-02T23:23:16Z)
- (ac 1) `python3 plugin/tests/run.py -k busy_lock_costs_no_wait` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T23:23:11Z [ran] [tree bad7e89549e8] [world c30dcdb9a4] (2026-12-02T23:23:46Z)
- (ac 2) `python3 plugin/tests/run.py -k busy_ledger_on_the_escalation` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T23:23:16Z [ran] [tree bad7e89549e8] [world c30dcdb9a4] (2026-12-02T23:23:46Z)
- (audit edge) `Full test_lanepilot.py: 322 passed, 15 subtests (5m16s). test_lock_wait.py: 16 passed. Criterion 1 (run.py -k busy_lock_costs_no_wait) OK; criterion 2 (run.py -k busy_ledger_on_the_escalation) OK. On base lanepilot.py the new cache-write test fails and the other target tests pass. Trunk red for T-6534 did not reproduce in this lane: base code and base tests pass under both pytest and run.py.` → the cache write takes one non-blocking try and a busy lock is dropped, not raised, by review_cached; the backoff-retry test asserts the second lens-line take after one backoff [tree bad7e89549e8] (2026-12-02T23:23:46Z)
- (audit intent) `Full test_lanepilot.py: 322 passed, 15 subtests (5m16s). test_lock_wait.py: 16 passed. Criterion 1 (run.py -k busy_lock_costs_no_wait) OK; criterion 2 (run.py -k busy_ledger_on_the_escalation) OK. On base lanepilot.py the new cache-write test fails and the other target tests pass. Trunk red for T-6534 did not reproduce in this lane: base code and base tests pass under both pytest and run.py.` → the reviewer tripwires about core.py/cli.py are out of scope and not acted on; the LockTimeout catch covers the reviewer's medium finding [tree bad7e89549e8] (2026-12-02T23:23:46Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree fd9bbe1f9668] (2026-12-02T23:33:59Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree fd9bbe1f9668] (2026-12-02T23:34:01Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 309b77eb01b4] (2026-12-02T23:35:29Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 309b77eb01b4] (2026-12-02T23:35:30Z)
- (audit intent) `fm audit run (findings deferred to T-10255)` → ok [tree 309b77eb01b4] (2026-12-02T23:35:31Z)
- (ac 1) `python3 plugin/tests/run.py -k busy_lock_costs_no_wait` → exit 0 · Ran 1 tests in 13.0s (1 jobs, 14 at a time; slowest: PilotHaiku 3s; cpu 8.2 s) / OK [ran] [tree 309b77eb01b4d35ce09a167688a5c1d8af9cdd5b] [world c30dcdb9a4] (2026-12-02T23:37:37Z)
- (ac 2) `python3 plugin/tests/run.py -k busy_ledger_on_the_escalation` → exit 0 · Ran 1 tests in 6.0s (1 jobs, 14 at a time; slowest: PilotHaiku 4s; cpu 2.9 s) / OK [ran] [tree 309b77eb01b4d35ce09a167688a5c1d8af9cdd5b] [world c30dcdb9a4] (2026-12-02T23:37:37Z)
## Log
- 2026-11-26T01:51:55Z created
- 2026-11-27T14:23:22Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T14:23:34Z planning pass: scope plugin/tests/test_lock_wait.py, plugin/tests/test_lanepilot.py, plugin/lib/sampo/lanepilot.py
- 2026-12-02T22:36:25Z lane: ~/.claude/foreman.lanes/T-6856 on foreman/T-6856
- 2026-12-02T22:36:30Z focused
- 2026-12-02T22:36:30Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-12-02T22:37:10Z focused
- 2026-12-02T22:56:03Z criterion 1 verify: `python3 plugin/tests/run.py test_pilothaiku_busy_lock` → `python3 plugin/tests/run.py -k busy_lock_costs_no_wait`
- 2026-12-02T22:56:04Z criterion 2 verify: `python3 plugin/tests/run.py test_pilothaiku_audit_ledger` → `python3 plugin/tests/run.py -k busy_ledger_on_the_escalation`
- 2026-12-02T23:17:20Z hypothesis: test_a_busy_lock_costs_no_wait counted the cache write as a wait; with _store unmocked it must count only the lens-line backoff wait (1 take >0). Checking it on the current code.
- 2026-12-02T23:24:02Z done
- 2026-12-02T23:24:27Z committed 4caf851bdc (3 files)
- 2026-12-02T23:37:14Z fm run: its session returned; the lane pilot reviews it
- 2026-12-03T00:13:25Z merged foreman/T-6856 in merge train
- 2026-12-03T00:13:31Z lane removed: ~/.claude/foreman.lanes/T-6856
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7466 [FIX M, blocked, 4 steps] Lane pilot stops stalling: a fix round can edit in a lane with no focused task, and a changes-asked lane does not wait … — lesson: a spe…
- T-6846 [FIX M, active, 2 steps] Batch: The pilot's 'tip moved during review' e…; The lane pilot reports 'tip moved X->X'… — lesson: none: the lane's branch carries merge…
- T-6627 [SECURITY S, done, 2 steps] Batch: Guard: write classification never treat…; Guard: _EVAL_WORD (fmguard ~834) misses…
- decision 2026-11-27: [costly] Parked T-6598 at a one-way, ambiguous step: T-3708: Never disable a useful capability outright (`rm`, `mv`, `git clean`, `truncate`, `dd`,…
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_baseline_close.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lock_wait.py; re-ground the plan against them before editing
## Lessons
- A lock-take counting test counts every project-lock take in the run, not only the path under test; count only the path under test or mock the other writes.
## Files touched
- plugin/tests/test_lanepilot.py
- plugin/lib/sampo/lanepilot.py
