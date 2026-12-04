---
id: T-8424
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/doctor.py, plugin/lib/sampo/steer.py, plugin/tests/test_doctor.py, plugin/tests/test_standing_steers.py]
depends_on: []
source: discovered
created: 2026-11-29T23:27:59Z
updated: 2026-12-03T08:15:42Z
asked: derived
batch: [T-7500, T-7548]
planned_by: run-plan
plan_verify: [python3 -m unittest plugin.tests.test_lanepilot_trigger, python3 plugin/tests/run.py test_lanepilot_trigger -k BriefInLane]
lane_branch: foreman/T-8424
base: e9cbbde0574cd7bf19719156a220da8f316fe622
base_tree: 95badec62d148bde18e8bbd508f75fff598eb93a
predict_minutes: 34
predict_attempts: 1
plan0_at: 2026-11-30T19:43:30Z
plan0_scope: [plugin/lib/sampo/doctor.py, plugin/lib/sampo/steer.py, plugin/tests/test_doctor.py]
builder_model: haiku
review_tree: 1c9b023710e9
changes_asked: a6afef913a34c4820
changes_asked_at: 2026-11-30T19:54:36Z
changes_asked_tree: 1c9b023710e9
paused_tree: ae3a716f7151a2c871a012cf06f342e39345ef35
run_kept: ~/.claude/foreman.lanes/T-8424
parked_tip: e9cbbde0574cd7bf19719156a220da8f316fe622
parked_for: T-9781
---
# Batch: Sampo doctor's steer checks fail on tru…; FIX: fm doctor exits 1 on the steer che…
## Raw request
> T-7500: FIX: sampo doctor's steer checks fail on trunk: recent decisions (2026-11-27 Supersedes the Parallel Missions rows, Standing, builder first Read, live steer expansion) have no --check, so the doctor's one fail is this, not self docs
> T-7548: FIX: fm doctor exits 1 on the steer checks FAIL: 4 steer decisions (2026-11-27) have no --check, so sampo decide --check CMD --revisited WORDS must name a check for each
## Interpretation
Reading 1: do T-7500, T-7548 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8424. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7500: Sampo doctor's steer checks fail on trunk: recent decisions (2026-11-27 Supersedes the… works — verify with `python3 plugin/tests/run.py test_core`
- [ ] T-7548: FIX: fm doctor exits 1 on the steer checks FAIL: 4 steer decisions (2026-11-27) have no… works — verify with `python3 plugin/tests/run.py test_core`
## Non-goals
## Approach (options → choice → why)
1. Write a failing test for each steer decision that lacks a --check, then add the missing check names: fails if a decision's check cannot be named without changing the decision text. 2. use what exists: run sampo decide --check with the existing steer records and the doctor output as the reproduction: fails if the doctor's steer check already passes on this base. 3. do less: add checks only to the four 2026-11-27 decisions named in the brief and leave the rest: likely outcome: the doctor's one fail is cleared without touching other rules. Choice 1 (70%): the brief names exactly which decisions lack checks, so a per-decision failing test is direct, and the one-line doctor fix keeps the change small.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_doctor_hook_fallback.py, CHANGELOG.md, plugin/lib/sampo/cli.py, plugin/tests/test_census_doctor.py, plugin/tests/test_recordings.py; past FIXes T-6188, T-8394.
## Execution prompt
## Steps
1. [x] T-7500: Sampo doctor's steer checks fail on trunk: recent decisions (2026-11-27 Supersedes the…
2. [x] T-7548: FIX: fm doctor exits 1 on the steer checks FAIL: 4 steer decisions (2026-11-27) have no…
## Resume here
## Docs impact
none: the steer ledger (decisions.md) is state, not a doc; the test module docstring is amended in the diff
## Verification evidence
- (step 1) `sampo doctor` → exit 0 · WARN  version skew         config-c6930b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); gitter-588bc6 ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); trader-feebec ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); volt-89d78b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …) — restart their sessions on the new Sampo / fm doctor: OK (71 pass, 20 warn, 0 fail) [ran] [tree 1c9b023710e9] [world c30dcdb9a4] (2026-11-30T19:52:53Z)
- (step 2) `python3 plugin/tests/run.py test_standing_steers.SteerRows` → exit 0 · Ran 0 tests in 3.2s (0 jobs, 16 at a time; slowest: ; cpu 2.7 s); 1 more green in the cache / OK [ran] [tree 1c9b023710e9] [world c30dcdb9a4] (2026-11-30T19:52:58Z)
- (audit intent) `fm-reviewer pass (sampo audit prep)` → changes needed, answered: 8 steer rows re-recorded with checks (3 real tests, 5 pending T-9034); docstring amended; rows sit in the state ledger the doctor reads; doctor 0 fail [tree ae3a716f7151] (2026-11-30T19:55:29Z)
- (audit adversary) `fm-reviewer pass (sampo audit prep)` → ok: test reads a fixed repo template, no untrusted input, no destructive sink [tree ae3a716f7151] (2026-11-30T19:55:30Z)
- (ac 1) `python3 plugin/tests/run.py test_core` → ✗ exit 1 · Ran 67 tests in 47.8s (28 jobs, 16 at a time; slowest: SampoEnvNames 3s, Migrate 3s, RoundFirst 1s; cpu 52.3 s; waited 8 s of 48 s wall for a slot (17%), 83 s summed over jobs); 183 more green in the cache / FAILED (2 classes: test_core.SampoEnvNames, test_core.LazyPatterns) [ran] [tree ae3a716f7151] [world c30dcdb9a4] (2026-11-30T19:56:44Z)
- (ac 2) `python3 plugin/tests/run.py test_core` → ✗ exit 1 · Ran 67 tests in 47.8s (28 jobs, 16 at a time; slowest: SampoEnvNames 3s, Migrate 3s, RoundFirst 1s; cpu 52.3 s; waited 8 s of 48 s wall for a slot (17%), 83 s summed over jobs); 183 more green in the cache / FAILED (2 classes: test_core.SampoEnvNames, test_core.LazyPatterns) [ran] [tree ae3a716f7151] [world c30dcdb9a4] (2026-11-30T19:56:44Z)
## Log
- 2026-11-29T23:27:59Z created
- 2026-11-30T05:35:10Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T05:35:47Z planning pass: scope plugin/lib/sampo/doctor.py, plugin/lib/sampo/steer.py, plugin/tests/test_doctor.py
- 2026-11-30T19:43:28Z lane: ~/.claude/foreman.lanes/T-8424 on foreman/T-8424
- 2026-11-30T19:43:30Z focused
- 2026-11-30T19:43:30Z predicted from its closes: 34 min, 1 attempt(s)
- 2026-11-30T19:46:24Z set scope=['plugin/lib/sampo/doctor.py', 'plugin/lib/sampo/steer.py', 'plugin/tests/test_doctor.py', 'plugin/tests/test_standing_steers.py']
- 2026-11-30T19:46:27Z scope: test_standing_steers.py added: the steer rows' checks live there (SteerRows, T-5563 genesis rule); the doctor reads decisions, not this file
- 2026-11-30T19:57:10Z blocked: Doctor steer FAIL is cleared (fm doctor 0 fail; 8 steer rows re-recorded with checks: 3 real tests, 5 pending T-9034). Not closed: the brief's criterion 'python3 plugin/tests/run.py test_core' is red on 2 classes outside this change (test_core.SampoEnvNames: lanes.py:9446 SAMPO_CPU_GATE without its FOREMAN_ twin; test_core.LazyPatterns: fmguard.py:5273/5276/5375 module-level pattern), so the close gate refuses. Change is uncommitted in the lane (plugin/tests/test_standing_steers.py: SteerRows class + docstring). Unblock once the test_core reds are fixed (filed on T-6234).
- 2026-12-03T08:07:40Z lane removed: ~/.claude/foreman.lanes/T-8424 (branch foreman/T-8424 kept: not merged)
- 2026-12-03T08:15:42Z unblocked
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6631 [FEATURE M, blocked, 8 steps] Batch: Cap the CPU that Sampo and everything i…; CPU is no longer a constraint. Run buil…; Keep Sampo's working state (…
- T-6634 [FEATURE M, done, 8 steps] Batch: Now: list every blocked item in the Sam…; Before calling any piece of work done, …; Any rule, discipline or stan… — lesson: Ever…
- T-8300 [FIX M, done, 2 steps] Batch: Small correctness notes from builders: …; test_verifying.Independent red on trunk… — lesson: Test a verify path by calling it direct…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- similar finished tasks took 2–8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_doctor.py, plugin/tests/test_scratch_root.py, plugin/tests/test_steer.py
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/tests/test_doctor.py; re-ground the plan against them before editing
## Regression test
none: the doctor FAIL was missing [check:] tags on steer rows (state data), not code; proof is fm doctor FAIL (4+4 rows) -> OK (0 fail), and SteerRows green
