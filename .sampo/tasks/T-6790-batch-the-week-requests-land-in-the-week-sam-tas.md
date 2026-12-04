---
id: T-6790
type: FEATURE
tier: M
status: planned
priority: normal
scope: [MASTER.md, README.md, docs/map/files-lib-3.md, docs/map/files-lib-5.md, docs/map/files-lib-6.md, docs/map/ops-3.md, docs/map/ops-4.md, plugin/lib/fmidle.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/deferral.py, plugin/lib/sampo/idle.py, plugin/lib/sampo/measure.py, plugin/lib/sampo/modelup.py, plugin/lib/sampo/night.py, plugin/tests/test_blocked_review.py, plugin/tests/test_defer_conditions.py, plugin/tests/test_defer_read.py, plugin/tests/test_defer_review.py, plugin/tests/test_genesis.py, plugin/tests/test_idle_night.py, plugin/tests/test_inbox_more.py, plugin/tests/test_measure_week.py, plugin/tests/test_model_current.py, plugin/tests/test_night.py, plugin/tests/test_night_trigger.py, plugin/tests/test_planning.py, plugin/tests/test_robustness.py, plugin/tests/test_task_ergonomics.py, plugin/tests/test_wake_deferred.py]
depends_on: [T-5005, T-5048, T-5239, T-5255, T-5257, T-5259, T-5291]
source: user
created: 2026-11-26T01:51:19Z
updated: 2026-11-26T01:51:19Z
asked: derived
batch: [T-5260, T-5261, T-5262, T-5263, T-5264, T-5265, T-5266, T-5293]
---
# Batch: The week requests land in the week: sam…; task defer and task block refuse a far …; Heavy background work runs i…
## Raw request
> T-5260: Child week of T-4326 (Day-time rhythm): The week requests land in the week: sampo measure week-landed
> T-5261: Child far of T-4326 (Day-time rhythm): task defer and task block refuse a far date and name the conditions
> T-5262: Child idle of T-4326 (Day-time rhythm): Heavy background work runs in the next day-time idle stretch
> T-5263: Child review of T-4326 (Day-time rhythm): The tick revives deferred work when its condition comes
> T-5264: Child read of T-4326 (Day-time rhythm): The deferred pile gets real conditions
> T-5265: Child sweep of T-4326 (Day-time rhythm): No nightly clock is left
> T-5266: Child docs of T-4326 (Day-time rhythm): The docs say the night runs in the next idle stretch
> T-5293: Child c1 of T-4334 (Always current): Models come back to the chosen one after a downgrade and stay newest unattended
## Interpretation
Reading 1: do T-5260, T-5261, T-5262, T-5263, T-5264, T-5265, T-5266, T-5293 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6790. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5260: on a hand-built ledger, week-landed counts only captures whose source is in concerns.USER_SOURCES and that are at least 7 days old in the window, counts a task_done or a task_done_in within 7 days as landed and a plain drop as not, prints the percent, and exits 1 under --min while accept-to-live still reads minutes — verify with `python3 plugin/tests/run.py test_measure_week`
- [ ] T-5261: sampo task defer ID --until a date 8 days ahead and sampo task block ID WHY --until the same date exit non-zero naming every condition kind and change nothing; a date 7 days ahead and closed T-X, usage under N and match are stored; the seven tests that deferred or blocked to a far date pass on a near date or a condition — verify with `python3 plugin/tests/run.py test_defer_conditions test_inbox_more test_planning test_genesis test_robustness test_task_ergonomics test_wake_deferred test_blocked_review`
- [ ] T-5262: with an injected clock, five days of sessions from 09:00 to 17:00 and none at night start the night once a day in a stretch with no prompt for IDLE_MIN minutes; never during typing, under load, while a land holds the train lock or in the first IDLE_MIN minutes after boot; under constant load a night NIGHT_LATE_H overdue still starts at the next prompt-free stretch; two triggers in one stretch start it once, and a run another trigger started counts as the run — verify with `python3 plugin/tests/run.py test_idle_night`
- [ ] T-5263: a deferred task whose file changed, whose closed T-X came or that a capture woke is back to planned (captured with no criteria) with revived on its log after one tick, one still waiting stays deferred, a genesis-anticipation input is never revived or named, the review runs once an hour, and sampo deferred check exits 1 naming a far date, an overdue condition and a task with none, and 0 when none is left — verify with `python3 plugin/tests/run.py test_defer_review`
- [ ] T-5264: with models.decide stubbed, a reason naming T-5 waits on closed T-5, one naming a usage floor of 75% waits on usage under 75, an outside event waits on match, nothing-holds is revived, superseded is only named, an answer under the bar changes nothing, an unchanged reason is asked once, and a genesis-anticipation input is never asked — verify with `python3 plugin/tests/run.py test_defer_read`
- [ ] T-5265: night.units and write_staged hold only the hourly tick unit and cron line and the plan lines name the idle trigger and its catch-up; install removes an installed foreman-night unit of the project and uninstall still removes one; night.liveness names an installed foreman-night timer as a leftover nightly clock; the night help names the idle trigger, the catch-up and how to change the interval — verify with `python3 plugin/tests/run.py test_night_trigger`
- [ ] T-5266: README, docs/map/ops-3.md and the fmnight entry of docs/map/files-lib-3.md no longer say sampo night runs nightly or at 02:30 and name the idle trigger and its catch-up, and docs/map/ops-4.md names the new condition kinds, FAR_DAYS and sampo deferred — verify with `python3 plugin/tests/run.py test_night_trigger`
- [ ] T-5293: with a pin set a downgraded session is sent /model with the pin (SDK set_model the pin), with none the alias of the model it fell from, and the band names that way back; the daily refresh puts a drifted settings.json model back to its alias or pin and Codex to its newest at most once a day per machine (one stamp under the home however many projects tick), logs model_repin in the ledger of the project whose tick ran it and model_back for a session switched back, and changes nothing with models.newest off — verify with `python3 plugin/tests/run.py test_model_current`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-5260: write test_measure_week, then let a MEASURES entry name its ledger kinds and unit, and register week-landed reading capture, task_done and task_done_in events  <- CURRENT
2. [ ] T-5260: name week-landed in the fmmeasure entry of docs/map/files-lib-3.md
3. [ ] T-5261: extend test_defer_conditions with the CLI cases, then route the task defer and task block --until parse in cli.py through deferral.parse and rewrite both --until help texts
4. [ ] T-5261: move each far date in the seven tests (one line each: test_inbox_more:85, test_planning:31, test_genesis:1104 and 3218, test_robustness:109, test_task_ergonomics:124, test_wake_deferred:17, test_blocked_review:126) to a near date or a condition that keeps what the test checks
5. [ ] T-5262: write test_idle_night, then idle.stretch, night_due and maybe_night with the night_runs.json record (start, end, ok), which cmd_night writes on every run
6. [ ] T-5262: call idle.maybe_night from night.tick, so the hooks sweep and the hourly timer both start a due night detached at nice 19
7. [ ] T-5262: add plugin/lib/fmidle.py, a MASTER.md bullet under 100 bytes and the docs/map/files-lib-6.md entry
8. [ ] T-5263: write test_defer_review, then deferral.review_due, review and check with HELD_BY and the deferred_review.json record
9. [ ] T-5263: register sampo deferred review|list|check in cli.py with a help tier, and name it in the fmdeferral MASTER.md bullet and its docs/map/files-lib-5.md entry
10. [ ] T-5263: run the review from night.tick beside the blocked review, each in its own try
11. [ ] T-5264: write test_defer_read, then deferral.read with HOLDS and the structural arguments, called from deferral.review for deferred tasks with no condition or a date standing in for one (never one in HELD_BY), at most ASKS a review; the files-lib-5 entry names it
12. [ ] T-5265: write test_night_trigger, then drop the 02:30 unit from units and write_staged, remove an old nightly unit in install, keep its name in uninstall, name it in liveness, and update test_night where it asserted the nightly unit
13. [ ] T-5265: rewrite the night docstring and help
14. [ ] T-5266: extend test_night_trigger with the docs checks, then rewrite the README Runs unattended row and night timers line (README.md:330 and 645), the night lines of ops-3, the waiting-on-the-outside-world line of ops-4 (ops-4.md:72) and the fmnight entry
15. [ ] T-5293: failing tests on a scratch HOME: the way back with and without a pin, the band text, the machine-wide daily stamp across two projects, newest off
16. [ ] T-5293: modelup.way_back through target_model, used by _send and downgraded(); modelup.daily(p) calling setup.fix_model from the night tick, with the model_repin and model_back events
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:19Z created
## Follow-ups captured
