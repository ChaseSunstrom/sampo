---
id: T-8385
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/tests/test_selfcheck.py, plugin/tests/test_hooks.py, plugin/tests/test_lanes.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_land_settle.py]
depends_on: []
source: discovered
created: 2026-11-29T23:27:13Z
updated: 2026-12-03T05:31:14Z
asked: derived
batch: [T-7077, T-7243, T-7376, T-7585, T-7879, T-8259]
inferred_deps: [T-6357]
inferred_why: T-6357: named in its request
rival_at: 2026-12-03T05:31:14Z
rival_split: true
---
# Batch: FIX: test_selfcheck…; FIX: test_lanes.RedFirst.test_a_test_th…; test_selfcheck test_a_stop_with_no_work…; test_h…
## Raw request
> T-7077: FIX: test_selfcheck SelfCheck.test_a_stop_with_no_work_and_nothing_listed_skips_the_event_scan fails: its scan mock lambda takes no builders= kwarg that hooks._running now passes (added in 9c9b1db80, T-6705)
> T-7243: FIX: test_lanes.RedFirst.test_a_test_that_arrives_after_the_brief_is_dropped fails on trunk (expects 'late', gets 'ready'); it fails the same on the parent of T-6357 (826105d1f), so it predates it. Found while running test_lanes during T-6357.
> T-7376: FIX: test_selfcheck test_a_stop_with_no_work_and_nothing_listed_skips_the_event_scan: its lambda takes *a but hooks._running is called with builders=, a TypeError; the same test fails on trunk too
> T-7585: FIX: test_hooks LockBusy flakes: the test writes time.time()-75 with :.1f, so a rounded-down stamp reads 74.96 and fails held>=75
> T-7879: FIX: land.log lines carry only a clock time, no date, so a multi-day log is ambiguous; stamp the date.
> T-8259: FIX: test_hooks StopOnlyWaits.test_builders_running_with_nothing_queued_end_the_turn and test_a_monitor_armed_with_nothing_queued_ends_the_turn fail on trunk (no waiting_on entry; T-6311's wait record) and PluginPins.test_GuardFriction_an_update_is_never_covered_by_a_pin fails (the guard's pin message lacks 'update')
## Interpretation
Reading 1: do T-7077, T-7243, T-7376, T-7585, T-7879, T-8259 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8385. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7077 and T-7376: the event-scan mock takes builders= and the no-work Stop skips the scan with nothing listed — verify with `python3 plugin/tests/run.py test_selfcheck -k a_stop_with_no_work_and_nothing_listed_skips_the_event_scan`
- [ ] T-7243: a test that arrives after the brief is dropped is not kept in the brief — verify with `python3 plugin/tests/run.py test_lanes -k test_a_test_that_arrives_after_the_brief_is_dropped`
- [ ] T-7585: LockBusy reads held at 75 s when the stamp is written at whole seconds — verify with `python3 plugin/tests/run.py test_hooks -k LockBusy`
- [ ] T-8259: a Stop with builders running and nothing queued ends the turn — verify with `python3 plugin/tests/run.py test_hooks -k test_builders_running_with_nothing_queued_end_the_turn`
- [ ] T-7879: every land.log line carries the date — verify with `python3 plugin/tests/run.py test_land_settle -k LandLogStampsDate`
## Non-goals
## Approach (options → choice → why)
Batch of six FIX members, all small trunk reds: the selfcheck mock signature (T-7077, T-7376), the RedFirst late-test drop (T-7243), the LockBusy rounding flake (T-7585), the StopOnlyWaits wait record (T-8259) and the land.log date stamp (T-7879). One plan, one commit; each keeps its own criterion. The first four are already red on trunk, so their existing tests are the failing-first tests; T-7879 gets a new one. The PluginPins.test_GuardFriction red named in T-8259 is a guard test and is not in this plan's criteria. 1. Fix each member where it sits: the mock lambda in plugin/tests/test_selfcheck.py:314 must take builders= to match hooks._running (plugin/lib/sampo/hooks.py:9580); the LockBusy stamp in plugin/tests/test_hooks.py:7913 writes time.time()-75 with :.1f, so write whole seconds with margin; the StopOnlyWaits tests (test_hooks.py:412, 476) need the waiting_on record from T-6311; test_lanes.py:10834 fails because the brief keeps a late test, so fix the drop rule in plugin/lib/sampo/lanes.py; stamp the date on each land.log line where train.py writes it (line 4897). fails if: a fix makes a red test green by weakening its assertion. 2. Option 2: stamp land.log lines with a date through one helper that both writers share. Likely outcome: one format for every land.log line. fails if: an existing reader of the clock-only line breaks. 3. Option 3: replace the StopOnlyWaits assertions with one shared fixture that writes a waiting_on entry. Likely outcome: one fixture for both tests. fails if: the fixture hides the wait-record check it is meant to cover. 4. Use what exists: reuse hooks' own _running signature and the HookCase helpers for stamps instead of new helpers. Likely outcome: each fix is a line or two. fails if: a reused helper's default changes another test's expected value. 5. Do less: fix the four test-side reds and leave the land.log date stamp (T-7879) to a follow-up task. Likely outcome: a smaller diff, and T-7879 stays open. Choice 4 (70%):each member is one or two lines and the helpers already exist, so one pass with tests first covers all six. Option 5 is the fallback if the RedFirst drop rule proves larger than a line. Capture is not allowed in this planning run, so any split is left to the lead. Confidence in the chosen option: 70 percent; the main risk is a member's code path being larger than its line estimate, which option 5 covers.
## Risks and rollback
Blast radius: hooks._running feeds every Stop decision, so the selfcheck fix must not change its behaviour; train.py writes land.log for every land, so a date stamp changes a line every land reader parses. Rollback: revert the batch merge commit; no state migration.
## Execution prompt
## Steps
1. [ ] For each member, read the cited code and say live or stale in the brief; write the new failing test for T-7879 first in plugin/tests/test_land_settle.py and run its -k command; the other four already fail on trunk, so run their -k commands and confirm each red reason.  <- CURRENT
2. [ ] Fix the selfcheck mock (plugin/tests/test_selfcheck.py:314), the LockBusy stamp (plugin/tests/test_hooks.py:7913), the StopOnlyWaits record (plugin/tests/test_hooks.py:412, 476), the brief drop rule (plugin/lib/sampo/lanes.py) and the land.log stamp (plugin/lib/sampo/train.py:4897); run each -k command.
3. [ ] Full gates and one review run once at close, not per step.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:27:13Z created
- 2026-12-01T03:37:10Z set scope=['plugin/tests/test_selfcheck.py', 'plugin/tests/test_hooks.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_land_settle.py']
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- T-7077 … T-8259 is a batch of six tickets covering five distinct fixes (T-7077 and T-7376 are the same bug, so one change closes both): the `test_selfcheck` mock signature, the `test_lanes` late-test case, the `test_hooks` LockBusy flake, the date in `land.log`, and the three `test_hooks` failures …
- Same batch, but "make the named tests green" by editing tests only, except T-7879. This is wrong wherever the test has caught a real regression, which is possible for T-7243, T-8259 StopOnlyWaits and the pin message.
- The request is a list to triage: check which still fail at HEAD 6cb83238, close the already-fixed or duplicate ones, and fix the rest. This works as the first step of the first reading.
- Each ticket is meant to be a separate task, lane or commit under the repo's own `.sampo/tasks` workflow, rather than one combined change.
Approaches:
- Reproduce first, then bisect each failure to the commit that changed the behaviour (9c9b1db80 for `builders=`, T-6311 for the wait record, T-6357's parent for `late`). Decide from that commit's intent whether the test or `plugin/lib` is stale.
- Test-side minimal fixes: make the scan lambda accept `**kw`; in LockBusy, write the stamp with enough margin (e.g. `time.time()-76`) or freeze the clock; give the StopOnlyWaits fixtures whatever `waiting_on` record the Stop hook now requires. For `land.log`, change the one writer's timestamp format…
- For T-7879, find every writer and reader of `land.log` (likely `plugin/lib/sampo/lanes.py` or `train.py`) and use one shared timestamp format. Parsers must accept both old time-only lines and new dated ones.
- One commit per fix, each verified by running its named test alone, repeating LockBusy many times, then running `python3 plugin/tests/run.py` and comparing against the trunk baseline.
Failure modes:
- StopOnlyWaits: adding a `waiting_on` entry to the fixtures hides that `hooks.py` may now wrongly refuse to end a turn when builders are running or a monitor is armed and nothing is queued. Check T-6311's intended contract first. The same applies to PluginPins `GuardFriction`: if `fmguard.py`'s pin …
- `test_a_test_that_arrives_after_the_brief_is_dropped`: changing the expected value to `ready` would bless a broken red-first check in `lanes.py`, where a late test is no longer dropped. It could also be a fixture that depends on timestamp or commit-order granularity.
- LockBusy: switching `:.1f` to `:.3f` or just widening the margin may not cover the product's own rounding or `int()` of `held`. Check how the `held>=75` comparison parses the stamp, and don't lower the 75 s threshold.
- `land.log` date: something may slice or regex the fixed-width `HH:MM:SS` prefix (the CLI log tail, the web UI, the `sampo-fast` crate, or tests), so it would silently misparse the new lines.
## Dissent
- [ ] rival reading: Same batch, but "make the named tests green" by editing tests only, except T-7879. This is wrong wherever the test has caught a real regression, which is possible for T-7243, T-8259 StopOnlyWaits and the pin message.
- [ ] rival reading: The request is a list to triage: check which still fail at HEAD 6cb83238, close the already-fixed or duplicate ones, and fix the rest. This works as the first step of the first reading.
- [ ] rival reading: Each ticket is meant to be a separate task, lane or commit under the repo's own `.sampo/tasks` workflow, rather than one combined change.
- [ ] rival approach: Reproduce first, then bisect each failure to the commit that changed the behaviour (9c9b1db80 for `builders=`, T-6311 for the wait record, T-6357's parent for `late`). Decide from that commit's intent whether the test or `plugin/lib` is stale.
- [ ] rival approach: Test-side minimal fixes: make the scan lambda accept `**kw`; in LockBusy, write the stamp with enough margin (e.g. `time.time()-76`) or freeze the clock; give the StopOnlyWaits fixtures whatever `waiting_on` record the Stop hook now requires. For `land.log`, change the one writer's timestamp format…
