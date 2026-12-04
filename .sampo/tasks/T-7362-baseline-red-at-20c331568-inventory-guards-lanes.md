---
id: T-7362
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/shadow.py, plugin/lib/sampo/train.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/sentinel.py, plugin/tests/test_outward_sink_inventory.py]
depends_on: []
source: discovered
created: 2026-11-27T13:51:50Z
updated: 2026-12-01T09:17:23Z
asked: derived
planned_by: run-plan
plan_verify: [python3 -m pytest -q plugin/tests/test_outward_sink_inventory.py, python3 -m pytest -q plugin/tests/test_state_write_inventory.py]
done_in: T-8407
---
# Baseline red at 20c331568, inventory guards: lanes._headless_spawn skips the claude gate and launcher, lanes._start unplaced, train excuse site, shadow.py:462 killpg, hooks._sweep_killed/sentinel._pid_alive pid-only, serve._run_flags dead, measure.py:394 home derivation
## Raw request
> Baseline red at 20c331568, inventory guards: lanes._headless_spawn skips the claude gate and launcher, lanes._start unplaced, train excuse site, shadow.py:462 killpg, hooks._sweep_killed/sentinel._pid_alive pid-only, serve._run_flags dead, measure.py:394 home derivation
## Interpretation
Reading 1: run the eight named inventory classes alone on trunk, and for each red one identify the culprit commit and whether the code or the pin is wrong, then fix each, one commit per culprit. Reading 2: fix the eight named sites only, without running the classes first to confirm which are red. Reading 1 holds: the brief names the baseline commit 20c331568 and asks for a culprit per red class, so the first step must establish which classes are red before any fix, and the steps already order it that way.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the eight inventory classes pass on trunk — verify with `python3 plugin/tests/run.py test_claude_gate.ClaudeGate test_child_launch.LaunchSites test_train.EveryPathToTrunkIsReviewed test_train.ExcuseSitesKnownRed test_killguard.TheShape test_ship_waits_for_ship.Liveness test_suite_hygiene.DeadFunctions test_state_write_inventory.StateWriteInventory`
## Non-goals
## Approach (options → choice → why)
1. Bisect each red class to its culprit commit, then fix code or pin per culprit, one commit each. Fails if: a culprit commit bundles unrelated changes, so the one-commit-per-culprit rule cannot be kept cleanly. 2. Fix the named sites directly from the inventory names without bisecting: likely outcome: a pin gets changed where the code was wrong, hiding a real regression. 3. Use what exists: run the eight classes with the existing run.py selectors to list the red names, then read each culprit's diff from git history. Fails if: the selectors miss a class that is red only in a combined run. 4. Do less: report the red list and stop before any fix. Likely outcome: the criterion stays red and the task is not closed. Choice 3 (75%): the classes already give the red names and the diffs give the culprits, so reading them is cheaper than bisecting, and it keeps the code-or-pin decision grounded in each commit's stated reason.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] run the classes alone on trunk; for each red name the culprit commit and whether code or pin is wrong  <- CURRENT
2. [ ] fix each (code first; a pin only when the culprit deliberately changed the rule, with its reason), one commit per culprit
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-27T13:51:50Z created
- 2026-11-27T13:52:08Z set priority=urgent
- 2026-11-27T13:57:44Z planning pass: wrote interpretation, approach from one model call
- 2026-11-27T13:57:53Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/lib/sampo/shadow.py, plugin/lib/sampo/train.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/sentinel.py, plugin/tests/test_outward_sink_inventory.py
- 2026-11-29T23:27:40Z batched into T-8407
- 2026-12-01T09:17:23Z done in T-8407 (batch)
## Follow-ups captured
- [captured T-9354] FEATURE: drill.py:468 and shadow.py:462 call os.killpg with SIGKILL outside sampo.killsafe; test_killguard.TheShape fails on trunk for them (from T-5900's audit) (f-d85abee2 discovered)
- [captured T-9355] FIX: FIX: shadow.py _kill_group and drill.py:468 call os.killpg directly; test_killguard TheShape fails on base too: route both through sampo.killsafe.killpg (T-5900) (f-d148f944 discovered)
- [captured T-9356] FEATURE: shadow.py:511 has a third _kill_group(pid) doing killpg only; route it through core.kill_group like pilotsig (f-791e9700 discovered)
- [captured T-9357] FIX: lane foreman.lanes/T-8029's branch does not descend from its start point 6be4c36a7: its diff vs the start point reverts T-7853 in shadow.py and trims test_local_shadow/test_plan_gate (f-46833dc6 discovered)
- [captured T-9358] FEATURE: Duty file read-modify-write has no lock: two loopback starts can drop a record (shadow.py _duty_open/_duty_close) (f-f9216076 discovered)
- [captured T-9359] FEATURE: Watcher re-pick (shadow.py _watch_build) can disagree with launch's pick; no reproducer yet (f-6a493d15 discovered)
