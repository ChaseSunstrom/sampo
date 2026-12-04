---
id: T-8435
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/jobsreg.py, plugin/tests/test_cli.py, plugin/tests/test_jobsreg.py]
depends_on: []
source: discovered
created: 2026-11-29T23:28:11Z
updated: 2026-11-30T19:23:45Z
asked: derived
batch: [T-7641, T-7642]
planned_by: run-plan
plan_verify: [python3 -m unittest plugin.tests.test_drive_plan_left, python3 -m unittest plugin.tests.test_jobsreg]
base: 809a96a9dc3f39cc9899b3e64b434d61cd2fb70e
base_tree: 77f50aeb846e8c0acfb844e829fd1ae5df404903
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-30T06:52:01Z
plan0_scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/jobsreg.py]
builder_model: haiku
review_tree: db0fab2284d4
ptier: normal
ptier_why: claimed M; no linked test for plugin/lib/sampo/jobsreg.py
verified: strong
builder_returned: 2026-11-30T07:11:34Z
returned_tip: 64a1a6ab8f58f4926365871f89acc8e9a17dab02
reviewed_tip: 64a1a6ab8f58f4926365871f89acc8e9a17dab02
accepted_tip: 64a1a6ab8f58f4926365871f89acc8e9a17dab02
accepted_at: 1796022822.1
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-30T08:58:45Z
---
# Batch: Test the task-plan path (cli._plan_left…; jobsreg.log_ok takes realpath of .fm-sc…
## Raw request
> T-7641: FIX: test the task-plan path (cli._plan_left) for a linked .fm-scratch: its ScratchLinked branch has no test (T-6321 review, LOW)
> T-7642: FIX: jobsreg.log_ok takes realpath of .fm-scratch as a tail-able log root, so a linked .fm-scratch widens the roots to its target (is_secret still applies) (T-6321 review, LOW)
## Interpretation
Reading 1: do T-7641, T-7642 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8435. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-7641: Test the task-plan path (cli._plan_left) for a linked .fm-scratch: its ScratchLinked… works — verify with `python3 plugin/tests/run.py test_cli -k T7641 2>&1 | grep -qx OK`
- [x] T-7642: jobsreg.log_ok takes realpath of .fm-scratch as a tail-able log root, so a linked… works — verify with `python3 plugin/tests/run.py test_jobsreg -k T7642 2>&1 | grep -qx OK`
## Non-goals
## Approach (options → choice → why)
1. use what exists: add tests for the ScratchLinked branch of cli._plan_left and for the realpath root in jobsreg.log_ok, using the existing fixture pattern, fails if: no fixture for a linked .fm-scratch exists; likely outcome: a small fixture built in the test. 2. do less: test only the happy path of the linked case, fails if: the root widening bug stays untested; likely outcome: the LOW finding repeats. 3. rewrite the scratch resolution in both places, fails if: it changes the secret check that is_secret applies; likely outcome: regression. Choice 1 (75%): both findings are coverage and a narrow root fix, so the existing seams are enough. Runner: python3 -m unittest form from the listed verify commands; plugin.tests.test_cli and plugin.tests.test_jobsreg are assumed and must be confirmed on the plan read.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_audit.py, plugin/lib/sampo/core.py, plugin/tests/test_lanes.py, plugin/lib/sampo/train.py; past FIXes T-6188, T-6677, T-6723, T-6768, T-6896.
## Execution prompt
## Steps
1. [x] T-7641: Test the task-plan path (cli._plan_left) for a linked .fm-scratch: its ScratchLinked…
2. [x] T-7642: jobsreg.log_ok takes realpath of .fm-scratch as a tail-able log root, so a linked…
## Resume here
## Docs impact
none: root check in jobsreg.log_ok, no doc describes it
## Verification evidence
- (step 1) `PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest plugin.tests.test_cli -k T7641 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree a1f19aed46fc] [world c30dcdb9a4] (2026-11-30T06:55:08Z)
- (step 2) `PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest plugin.tests.test_jobsreg -k T7642 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree a1f19aed46fc] [world c30dcdb9a4] (2026-11-30T06:55:08Z)
- `PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest plugin.tests.test_jobsreg -k T7642 2>&1 | grep -qx OK` → ✗ exit 1 · (no output) (start tree + this task's tests) [ran] [tree a1f19aed46fc] [world c30dcdb9a4] (2026-11-30T07:06:25Z)
- `PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest plugin.tests.test_jobsreg -k T7642 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree a1f19aed46fc] [world c30dcdb9a4] (2026-11-30T07:06:25Z)
- (audit intent) `sampo:fm-reviewer a378038741500f999` → approve with nits, 2 findings [tree a1f19aed46fc] (2026-11-30T07:08:57Z)
- (audit adversary) `sampo:fm-reviewer a378038741500f999` → approve with nits, 1 finding [tree a1f19aed46fc] (2026-11-30T07:08:57Z)
- (audit edge) `sampo:fm-reviewer a378038741500f999` → approve with nits, 0 findings [tree a1f19aed46fc] (2026-11-30T07:08:57Z)
- (step 1) `PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest plugin.tests.test_cli -k T7641 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree a26e31ea93db] [world c30dcdb9a4] (2026-11-30T07:09:13Z)
- (audit intent) `fm-reviewer pass on T-8435.review.md` → approve: both criteria met on reading; one nit on the refusal text (declined, not a defect) [tree a26e31ea93db] (2026-11-30T07:09:27Z)
- (audit adversary) `fm-reviewer pass on T-8435.review.md` → tail-time root gap in pulse._tail: CONFIRMED, filed as T-8694; no destructive sink added by the diff (7 of 7 cleared) [tree a26e31ea93db] (2026-11-30T07:09:28Z)
- (audit edge) `fm-reviewer pass on T-8435.review.md` → dangling link, regular file, nested link: no wrong behaviour; plans-link subtest added (fixed) [tree a26e31ea93db] (2026-11-30T07:09:28Z)
- (ac 1) `python3 -m unittest plugin.tests.test_cli -k T7641 2>&1 | grep -qx OK` → ✗ exit 1 · (no output) [ran] [tree a26e31ea93db] [world c30dcdb9a4] (2026-11-30T07:09:48Z)
- (ac 2) `python3 -m unittest plugin.tests.test_jobsreg -k T7642 2>&1 | grep -qx OK` → ✗ exit 1 · (no output) [ran] [tree a26e31ea93db] [world c30dcdb9a4] (2026-11-30T07:09:48Z)
- (ac 1) `python3 plugin/tests/run.py test_cli -k T7641 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree a26e31ea93db] [world c30dcdb9a4] (2026-11-30T07:10:52Z)
- (ac 2) `python3 plugin/tests/run.py test_jobsreg -k T7642 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree a26e31ea93db] [world c30dcdb9a4] (2026-11-30T07:10:52Z)
- (audit intent) `fm-reviewer intent/adversary/edge pass; criteria T-7641 and T-7642 each verified with its own test (red then green); suite: test_jobsreg, test_cli, test_drive_plan_left green; test_lanes and state_write_inventory have 5 red classes that also fail on the untouched base (pre-existing)` → approve, no defect [tree a26e31ea93db] (2026-11-30T07:10:52Z)
- (audit adversary) `fm-reviewer intent/adversary/edge pass; criteria T-7641 and T-7642 each verified with its own test (red then green); suite: test_jobsreg, test_cli, test_drive_plan_left green; test_lanes and state_write_inventory have 5 red classes that also fail on the untouched base (pre-existing)` → pulse._tail root gap, filed T-8694 [tree a26e31ea93db] (2026-11-30T07:10:52Z)
- (audit edge) `fm-reviewer intent/adversary/edge pass; criteria T-7641 and T-7642 each verified with its own test (red then green); suite: test_jobsreg, test_cli, test_drive_plan_left green; test_lanes and state_write_inventory have 5 red classes that also fail on the untouched base (pre-existing)` → no wrong behaviour; plans-link subtest added [tree a26e31ea93db] (2026-11-30T07:10:52Z)
- (ac 1) `python3 plugin/tests/run.py test_cli -k T7641 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree db0fab2284d4c562c6408a2aab8fbaa4264421a8] [world c30dcdb9a4] (2026-11-30T07:11:45Z)
- (ac 2) `python3 plugin/tests/run.py test_jobsreg -k T7642 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree db0fab2284d4c562c6408a2aab8fbaa4264421a8] [world c30dcdb9a4] (2026-11-30T07:11:45Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree db0fab2284d4] (2026-11-30T07:13:37Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree db0fab2284d4] (2026-11-30T07:13:38Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree db0fab2284d4] (2026-11-30T07:13:38Z)
## Log
- 2026-11-29T23:28:11Z created
- 2026-11-30T05:37:29Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T05:37:48Z planning pass: scope plugin/lib/sampo/cli.py, plugin/lib/sampo/jobsreg.py
- 2026-11-30T06:51:59Z lane: ~/.claude/foreman.lanes/T-8435 on foreman/T-8435
- 2026-11-30T06:52:01Z focused
- 2026-11-30T06:52:01Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-30T06:55:15Z set scope=['plugin/lib/sampo/cli.py', 'plugin/lib/sampo/jobsreg.py', 'plugin/tests/test_cli.py', 'plugin/tests/test_jobsreg.py']
- 2026-11-30T06:55:18Z scope widened: the two test files the plan_verify names (test_cli for T-7641, test_jobsreg for T-7642) hold the new tests; the code change stays in jobsreg.py
- 2026-11-30T07:09:39Z follow-ups settled: f-7d827928 dropped
- 2026-11-30T07:10:30Z verify fix: the criteria ran python3 -m unittest plugin.tests.X, which cannot import helpers from the repo root (ImportError, every suite module); the documented runner plugin/tests/run.py runs the same tests and prints OK
- 2026-11-30T07:11:07Z done
- 2026-11-30T07:11:18Z committed a72f2a0f9c (4 files)
- 2026-11-30T07:11:34Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T08:58:45Z merged foreman/T-8435 in merge train
- 2026-11-30T19:23:45Z lane removed: ~/.claude/foreman.lanes/T-8435
## Follow-ups captured
- [dropped: filed as its own task T-8694] FIX: pulse._tail reads a registered log without the root check (jobsreg.log_ok runs only at add): a log registered under a real .fm-scratch is still tailed after .fm-scratch becomes a link to an outside folder (T-8435 review, LOW) (f-7d827928 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-8437 [FIX M, active, 2 steps] Batch: The intent audit reviewer still Reads t…; Builders and fixers cannot read their b…
- T-6768 [FIX M, done, 2 steps] Batch: FIX: a multi-line --step is cut to its …; Audit results are stored cut at about 4… — lesson: A text cut or join belongs in every pat…
- T-8448 [FIX S, done, 2 steps] Batch: FIX: sampo shot --full measured a 1000p…; TEST: board footer overflow regression:…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- similar finished tasks took 2–2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/cli.py; re-ground the plan against them before editing
## Why not caught
test_jobsreg LinkedScratchIsNoLogRoot (T-7642) fails on the old log_ok
## Lessons
- A linked scratch is never a root: check the link itself before resolving it, or the resolved target widens the roots
## Files touched
- plugin/tests/test_jobsreg.py
- plugin/lib/sampo/jobsreg.py
- plugin/tests/test_cli.py
