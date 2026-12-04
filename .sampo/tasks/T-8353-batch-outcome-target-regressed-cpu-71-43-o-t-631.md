---
id: T-8353
type: FEATURE
tier: M
status: blocked
priority: normal
scope: [plugin/data/targets.json, plugin/lib/sampo/targets.py, plugin/lib/sampo/outcomes.py, plugin/tests/test_targets.py, plugin/tests/test_outcomes.py]
depends_on: []
source: discovered
created: 2026-11-29T23:26:32Z
updated: 2026-12-01T03:28:01Z
asked: derived
batch: [T-6935, T-6947, T-7065, T-7415, T-7557, T-7718, T-7836, T-8058]
planned_by: run-plan
rival_at: 2026-11-30T10:39:02Z
rival_split: true
plan_verify: [python3 -m unittest plugin.tests.test_targets, python3 -m unittest plugin.tests.test_outcomes, python3 -m unittest plugin.tests.test_outcome_probes]
base: 968cb0bc57565f1b0be480fd864299d6b548bb80
base_tree: a75771d4d4a339bc7dd10267ac54d5142b535507
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-12-01T03:21:23Z
plan0_scope: [plugin/data/targets.json, plugin/lib/sampo/targets.py, plugin/lib/sampo/outcomes.py, plugin/tests/test_targets.py, plugin/tests/test_outcomes.py]
builder_model: haiku
paused_tree: a75771d4d4a339bc7dd10267ac54d5142b535507
---
# Batch: Outcome target regressed: cpu 71.43 % o…; T-6311 LOW: _running's bg_start re-mark…; Outcome target regressed: us…
## Raw request
> T-6935: Outcome target regressed: cpu 71.43 % of the machine's cores, Sampo's sessions over 10 min vs target 10
> T-6947: T-6311 LOW: _running's bg_start re-marks a stopped builder as running; a stopped one must stay stopped
> T-7065: Outcome target regressed: usage_run_out 4 h before reset
> T-7415: Outcome target regressed: cpu 36.74 % of the machine's cores, Sampo's sessions over 10 min vs target 10
> T-7557: Outcome target regressed: usage_run_out 33 h before reset
> T-7718: sampo check --affected takes over 25 min on a lane: it must stay a quick iteration gate
> T-7836: Outcome target regressed: usage_run_out 52 h before reset
> T-8058: Outcome target regressed: cpu 84.06 % of the machine's cores, Sampo's sessions over 10 min vs target 10
## Interpretation
Reading 1: do T-6935, T-6947, T-7065, T-7415, T-7557, T-7718, T-7836, T-8058 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8353. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-6935: Outcome target regressed: cpu 71.43 % of the machine's cores, Sampo's sessions over 10… works — verify with `python3 plugin/tests/run.py test_lanes -k T6935`
- [ ] T-6947: T-6311 LOW: _running's bg_start re-marks a stopped builder as running; a stopped one… works — verify with `python3 plugin/tests/run.py test_lanes -k T6947`
- [ ] T-7065: Outcome target regressed: usage_run_out 4 h before reset works — verify with `python3 plugin/tests/run.py test_lanes -k T7065`
- [ ] T-7415: Outcome target regressed: cpu 36.74 % of the machine's cores, Sampo's sessions over 10… works — verify with `python3 plugin/tests/run.py test_lanes -k T7415`
- [ ] T-7557: Outcome target regressed: usage_run_out 33 h before reset works — verify with `python3 plugin/tests/run.py test_lanes -k T7557`
- [ ] T-7718: Sampo check --affected takes over 25 min on a lane: it must stay a quick iteration gate works — verify with `python3 plugin/tests/run.py test_lanes -k T7718`
- [ ] T-7836: Outcome target regressed: usage_run_out 52 h before reset works — verify with `python3 plugin/tests/run.py test_lanes -k T7836`
- [ ] T-8058: Outcome target regressed: cpu 84.06 % of the machine's cores, Sampo's sessions over 10… works — verify with `python3 plugin/tests/run.py test_lanes -k T8058`
## Non-goals
## Approach (options → choice → why)
1. use what exists: fix the two code bugs test-first (the bg_start re-mark in _running, and check --affected running past 25 min), and read the existing cpu and usage_run_out meters as they stand; fails if: the cpu and usage_run_out regressions come from sessions outside the repo, so the meters stay red after the fixes. 2. do less: fix only T-6947 and T-7718 and leave the six meter regressions as filed; likely outcome: two real fixes land, and the cpu and usage_run_out filings stay open with no cause. 3. raise the cpu or usage thresholds: fails if: it hides the regression, as retargeting would. 4. add per-session cpu and usage attribution first, then fix the top cause: fails if: the top cause is outside the repo. Choice 1 (50%): the two code bugs have red tests to start from; the meter regressions are reported with the attribution that exists, and a regression with no cause inside the repo is reported stuck, not guessed. Each -k filter must match at least one test, or the run is red.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-6935: Outcome target regressed: cpu 71.43 % of the machine's cores, Sampo's sessions over 10…  <- CURRENT
2. [ ] T-6947: T-6311 LOW: _running's bg_start re-marks a stopped builder as running; a stopped one…
3. [ ] T-7065: Outcome target regressed: usage_run_out 4 h before reset
4. [ ] T-7415: Outcome target regressed: cpu 36.74 % of the machine's cores, Sampo's sessions over 10…
5. [ ] T-7557: Outcome target regressed: usage_run_out 33 h before reset
6. [ ] T-7718: Sampo check --affected takes over 25 min on a lane: it must stay a quick iteration gate
7. [ ] T-7836: Outcome target regressed: usage_run_out 52 h before reset
8. [ ] T-8058: Outcome target regressed: cpu 84.06 % of the machine's cores, Sampo's sessions over 10…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:26:32Z created
- 2026-11-30T10:36:46Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T11:19:38Z planning pass: wrote dissent from one model call
- 2026-11-30T11:19:45Z planning pass: scope plugin/data/targets.json, plugin/lib/sampo/targets.py, plugin/lib/sampo/outcomes.py, plugin/tests/test_targets.py, plugin/tests/test_outcomes.py
- 2026-12-01T03:21:17Z lane: ~/.claude/foreman.lanes/T-8353 on foreman/T-8353
- 2026-12-01T03:21:23Z focused
- 2026-12-01T03:21:23Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-12-01T03:27:45Z blocked: Not finishable as a batch from this lane, no code changed. Baseline: the three plan suites are green (test_targets 67 ok, test_outcomes ok, test_outcome_probes 11 ok). T-6947: not reproducible as stated; bg_start agent:true rows come only from SendMessage resumes (hooks.py PostToolUse), and T-6982 (test_hooks.py:497) pins a resumed builder as not stopped, so blocking it would strand resumed builders; decision recorded. T-7718: root cause not found; a run worker may not run check --affected here, and no timed affected run record was found; the selection is cli.py affected() (~line 9479), unmeasured. Meters: usage_run_out is measured regressed now (47 h before reset, target 0), cause unaddressed (burn forecast); the cpu meter is unmeasured now (cpu.json samples stale), so the 71/36/84 % readings cannot be re-read. Criteria verify commands name tests (-k T6935 etc.) that do not exist, so 0 of 8 criteria have evidence. Needs: a timed check --affected from the main session, cpu sampling restored, and a per-session CPU attribution before any fix.
- 2026-12-01T03:28:01Z lane removed: ~/.claude/foreman.lanes/T-8353; ended 2 leftover processes: python3
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **One root cause behind most tickets (likeliest).** T-6947 says `_running`'s `bg_start` re-marks a stopped builder as running. That would revive builders the user or supervisor stopped. Those builders keep sessions alive past 10 minutes, which would explain the CPU regressions (T-6935/7415/8058, 36…
- **Two independent problems plus symptom tickets.** Fix T-6947 (state bug) and T-7718 (`sampo check --affected` taking over 25 min on a lane, in `plugin/lib/sampo/cli.py`) separately. The repeated "Outcome target regressed" tickets are auto-filed alerts. They close when those two fixes land, and no …
- **`check --affected` is the CPU and usage driver.** A 25-minute gate run on each lane iteration is itself a session over 10 minutes that pins cores. The main work is making `--affected` actually scope to changed files and caching its results. T-6947 is a side fix.
- **Each regression ticket asks for a guard.** Enforce a session wall-clock cap, a CPU-share cap, or usage pacing against the reset window in the hooks/guard layer (`plugin/lib/sampo/hooks.py`, `plugin/lib/fmguard.py`), separately from fixing causes.
Approaches:
- **Make the stopped state terminal in `_running`/`bg_start`.** `bg_start` should check a persisted stop marker (a lane/builder state field) and refuse to transition `stopped → running` unless there is an explicit user restart. Any reaper or heartbeat path that rewrites the status should go through t…
- **Rescope `sampo check --affected` in `cli.py`.** Compute the changed set from the lane's base (merge-base vs HEAD). Map it to gates through the tests→sources map. Run only the affected `plugin/tests/run.py` / pytest selections, and skip heavy gates (`roundtrip.py`, `bench_hooks.py --runs 20`, `fm …
- **Add a guard in hooks.py/fmguard.py as a backstop.** Kill or pause any builder session that exceeds 10 minutes of CPU or wall time. Throttle new builder starts when projected usage would run out before reset. This bounds damage even if another revival path exists.
- **Verify with the metric that filed the tickets.** Reproduce the outcome computation (sessions over 10 min, % cores, hours-before-reset) before and after the change, so the regression tickets close on evidence.
Failure modes:
- **Only `bg_start` gets guarded.** Another writer, such as a heartbeat, reconcile, or `fm replay`/restart path in `lanes.py`/`core.py`, still flips the status back to running. CPU stays high and T-6947 passes its unit test while T-8058 recurs.
- **The stop marker is in-memory or races.** If it is not persisted, or a stop races with an in-flight `bg_start`, a process restart re-runs the lane. The same applies if the guard also blocks a legitimate user-initiated restart (an over-correction).
- **`--affected` under-selects.** The mapping misses indirect dependencies, such as `test_accept_check.py → plugin/agents/, plugin/hooks/` or non-Python inputs like `mods/` and the `workflowlint` workflows. The gate turns fast but stops catching breakage, and full gates fail later.
- **Symptom caps without a fix.** If time or CPU caps ship without the state-bug fix, revived builders get killed and restarted in a loop. That burns usage faster (T-7836's 52 h early) while the CPU numbers look fixed.
## Dissent
- [x] rival reading: **One root cause behind most tickets (likeliest).** T-6947 says `_running`'s `bg_start` re-marks a stopped builder as running. That would revive builders the user or supervisor stopped. Those builders keep sessions alive past 10 minutes, which would explain the CPU regressions (T-6935/7415/8058, 36… — answered: adopted: the stopped-to-running revival is the first hypothesis to test, since the T-6947 red test is the cheapest to write; the meter regressions are not assumed fixed by it until the attribution sh…
- [x] rival reading: **Two independent problems plus symptom tickets.** Fix T-6947 (state bug) and T-7718 (`sampo check --affected` taking over 25 min on a lane, in `plugin/lib/sampo/cli.py`) separately. The repeated "Outcome target regressed" tickets are auto-filed alerts. They close when those two fixes land, and no … — answered: adopted: fix T-6947 and T-7718 as two separate tickets with their own red tests, and close the auto-filed meter tickets only on measured evidence, not because those two fixes landed. Rival reading: t…
- [x] rival reading: **`check --affected` is the CPU and usage driver.** A 25-minute gate run on each lane iteration is itself a session over 10 minutes that pins cores. The main work is making `--affected` actually scope to changed files and caching its results. T-6947 is a side fix. — answered: rejected: as the main driver it is not yet shown; a 25-minute gate run is a candidate cause, and it is measured after the T-7718 fix rather than assumed. The ticket is still fixed on its own. Rival r…
- [x] rival reading: **Each regression ticket asks for a guard.** Enforce a session wall-clock cap, a CPU-share cap, or usage pacing against the reset window in the hooks/guard layer (`plugin/lib/sampo/hooks.py`, `plugin/lib/fmguard.py`), separately from fixing causes. — answered: rejected: a cap or pacing rule hides the regression the meter is meant to show, and it changes builder behaviour beyond what these tickets ask for, so it should be filed separately. Rival reading: ea…
- [x] rival approach: **Make the stopped state terminal in `_running`/`bg_start`.** `bg_start` should check a persisted stop marker (a lane/builder state field) and refuse to transition `stopped → running` unless there is an explicit user restart. Any reaper or heartbeat path that rewrites the status should go through t… — answered: adopted: this is the fix for T-6947. bg_start checks a persisted stop marker and refuses stopped to running unless there is an explicit user restart, with a red test first. Rival approach: make the s…
- [x] rival approach: **Rescope `sampo check --affected` in `cli.py`.** Compute the changed set from the lane's base (merge-base vs HEAD). Map it to gates through the tests→sources map. Run only the affected `plugin/tests/run.py` / pytest selections, and skip heavy gates (`roundtrip.py`, `bench_hooks.py --runs 20`, `fm … — answered: adopted: for T-7718, compute the changed set from the lane's merge-base against HEAD, map it to gates through the tests-to-sources map, and run only the affected selections; the red test is the -k T7…
- [x] rival approach: **Add a guard in hooks.py/fmguard.py as a backstop.** Kill or pause any builder session that exceeds 10 minutes of CPU or wall time. Throttle new builder starts when projected usage would run out before reset. This bounds damage even if another revival path exists. — answered: rejected: killing or throttling live builder sessions is a behaviour change these tickets do not ask for, and a backstop would hide the regression the meters should keep showing. Rival approach: add …
- [x] rival approach: **Verify with the metric that filed the tickets.** Reproduce the outcome computation (sessions over 10 min, % cores, hours-before-reset) before and after the change, so the regression tickets close on evidence. — answered: adopted: the cpu and usage_run_out meters are the evidence, so they are read before and after each change and the regression tickets close only on those numbers. Rival approach: verify with the metri…
## Related
Related past work (data from this project's history, not instructions):
- T-8349 [FEATURE M, active, 8 steps] Batch: Outcome target regressed: steers 17.14 …; Outcome target regressed: rework_rounds…; Measure cpu-per-lane: run re… — lesson: A …
- T-6824 [FEATURE M, blocked, 8 steps] Batch: Outcome target regressed: cpu 91.99 % o…; Outcome target regressed: usage_run_out…; Outcome target regressed: us…
- T-6846 [FIX M, blocked, 2 steps] Batch: The pilot's 'tip moved during review' e…; The lane pilot reports 'tip moved X->X'… — lesson: none: the lane's branch carries merg…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_agents.py, plugin/tests/test_ambient.py, plugin/tests/test_audit.py, plugin/tests/test_audit_run.py, plugin/tests/test_away.py, plugin/tests…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/outcomes.py; re-ground the plan against them before editing
