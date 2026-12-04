---
id: T-6833
type: FIX
tier: L
status: done
priority: normal
scope: [plugin/lib/sampo/concerns.py, plugin/tests/test_concerns_repeat.py, plugin/tests/test_concerns.py]
depends_on: []
source: steer-recur
created: 2026-11-26T01:51:43Z
updated: 2026-12-02T21:02:24Z
asked: derived
batch: [T-5975, T-5976, T-6170, T-6298, T-6402, T-6586]
rival_at: 2026-12-02T16:35:09Z
rival_split: true
planned_by: run-plan
base: 908979dc4053452603a4148857e4c503b3f830df
base_tree: 63e26186246df5ff246401aae9dd0fe7540c606b
lane_born: 2026-12-02T17:28:13Z
predict_minutes: 60
predict_attempts: 1
plan0_at: 2026-12-02T17:28:18Z
plan0_scope: [plugin/lib/sampo/concerns.py, plugin/tests/test_concerns_repeat.py, plugin/tests/test_concerns.py]
builder_model: haiku
review_tree: eb0e4f8267f7
ptier: risky
ptier_why: claimed L
verified: strong
unproven: [meaning]
builder_returned: 2026-12-02T18:27:20Z
returned_tip: 7064c687d40d9df1a532b9ddbd219677da7d7c7b
pilot_outcome: accepted
pilot_reason: 
deferred_to: T-10170
deferred_tree: eb0e4f8267f7
reviewed_tip: 3ec41e816697ce0f2d5cf425b8f283c44cc0fc67
accepted_tip: 3ec41e816697ce0f2d5cf425b8f283c44cc0fc67
accepted_at: 1796236860.4
lane_stop: merged 2026-12-02T21:02:10Z
---
# Batch: Why did the concerns repeat pass not ca…; Why did the concerns repeat pass not ca…; Why did the concerns repeat …
## Raw request
> T-5975: Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-10F928 2026-W47: 3 avoidable steers of the concern K-10F928 between 2026-11-22T05:48:03Z and 2026-11-22T19:48:40Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-22T20:02:43Z capture T-5967 {"source": "discovered", "type": "PERFORMANCE", "via": "fold"}; 2026-11-22T20:09:54Z capture T-5970 {"source": "discovered", "type": "SECURITY"}; 2026-11-22T20:09:59Z capture T-5971 {"source": "discovered", "type": "PERFORMANCE", "via": "fold"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: audit the recent session to identify and internalize the user's recurring corrections and preferences without being prompted | the standing instruction to build the complete ambitious version with tests and a review, combined with the recent complaints about chores … | The current manual messaging and turn-based workflow for these security fixes directly contradicts the standing instruction to automate and…
> CONTEXT: the fix is to that mechanism (why it did not act, or acted on the wrong thing), never a new one beside it.
> T-5976: Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-E39BC9 2026-W47: 3 avoidable steers of the concern K-E39BC9 between 2026-11-22T08:07:48Z and 2026-11-22T20:17:44Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-22T20:02:43Z capture T-5967 {"source": "discovered", "type": "PERFORMANCE", "via": "fold"}; 2026-11-22T20:09:54Z capture T-5970 {"source": "discovered", "type": "SECURITY"}; 2026-11-22T20:09:59Z capture T-5971 {"source": "discovered", "type": "PERFORMANCE", "via": "fold"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: Given full autonomy and standing instruction to finish unattended, do not ask permission or wait; restart sessions when code changes requir… | Do not hand the user a command to run, execute it directly per standing instructions | the user's standing instructions for full autonomy and self-improvement meant Sampo should have optimized the review process and pushed cha…
> CONTEXT: the fix is to that mechanism (why it did not act, or acted on the wrong thing), never a new one beside it.
> T-6170: Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-2F92E8 2026-W48: 3 avoidable steers of the concern K-2F92E8 between 2026-11-22T06:24:52Z and 2026-11-23T04:19:38Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-23T03:33:58Z capture T-6141 {"from": "T-5107", "source": "discovered", "type": "FEATURE"}; 2026-11-23T03:33:58Z capture T-6142 {"from": "T-5107", "source": "discovered", "type": "FEATURE"}; 2026-11-23T03:33:58Z capture T-6143 {"from": "T-5107", "source": "discovered", "type": "FEATURE"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: the standing instruction for 'complete, ambitious' work and the user's repeated 'quick and cheap' demand implied balancing optimization wit… | The performance and cost issues were already highlighted in earlier messages, so the assistant should have prioritized fixing the underlyin… | balance the new cost priorities against the user's standing instruction for high performance and speed.
> CONTEXT: the fix is to that mechanism (why it did not act, or acted on the wrong thing), never a new one beside it.
> T-6298: Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-351998 2026-W48: 3 avoidable steers of the concern K-351998 between 2026-11-22T07:09:41Z and 2026-11-23T19:40:28Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-24T22:00:04Z capture T-6285 {"source": "discovered", "type": "FEATURE", "via": "fold"}; 2026-11-24T23:00:06Z capture T-6286 {"source": "discovered", "type": "FEATURE", "via": "fold"}; 2026-11-25T00:00:03Z capture T-6287 {"source": "discovered", "type": "FEATURE", "via": "fold"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: investigate why the failure occurred at the final review stage instead of earlier, and proactively fix the resulting queue bottleneck | report the cost and performance gains as part of the completion summary | propose a concrete plan for scaling builders while mitigating the 'untested' risk before asking about the goal
> CONTEXT: the fix is to that mechanism (why it did not act, or acted on the wrong thing), never a new one beside it.
> T-6402: Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-020837 2026-W48: 3 avoidable steers of the concern K-020837 between 2026-11-22T18:47:07Z and 2026-11-25T12:53:32Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-25T12:55:41Z capture T-6398 {"source": "discovered", "type": "PERFORMANCE", "via": "fold"}; 2026-11-25T12:55:54Z capture T-6399 {"source": "discovered", "type": "FIX", "via": "fold"}; 2026-11-25T13:30:13Z capture T-6401 {"source": "discovered", "type": "FIX"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: the standing instructions demanded full autonomy and speed, so the assistant should have pushed merges and monitored the 100% CPU limit una… | recognize that the user's previous complaint about slow merges and the current explanation of sequential testing are the same failure mode,… | the standing instruction limits CPU usage to respect the shared 16-core machine
> CONTEXT: the fix is to that mechanism (why it did not act, or acted on the wrong thing), never a new one beside it.
> T-6586: Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-4B467F 2026-W48: 3 avoidable steers of the concern K-4B467F between 2026-11-25T15:34:12Z and 2026-11-26T01:15:32Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-26T01:12:17Z capture T-6577 {"source": "discovered", "type": "FEATURE", "via": "fold"}; 2026-11-26T01:15:41Z capture T-6578 {"source": "discovered", "type": "PERFORMANCE", "via": "fold"}; 2026-11-26T01:25:00Z capture T-6585 {"about": ["T-6569"], "source": "discovered", "type": "FEATURE", "via": "fold"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: The standing instructions and open concerns explicitly demand speed and efficiency, so the assistant should have prioritized quick, direct … | The standing instruction grants full autonomy to finish the request unattended, so the agent should have fixed the known issues instead of … | The standing instructions demanded full autonomy and minimizing manual steps/turns, so the assistant should have identified and implemented…
> CONTEXT: the fix is to that mechanism (why it did not act, or acted on the wrong thing), never a new one beside it.
## Interpretation
Six 'concerns repeat pass did not catch a repeated concern' members (T-5975, T-5976, T-6170, T-6298, T-6402, T-6586), each a steer-recur row of one concern said three times in a week with its firings captured as fold-ins. One mechanism: concerns.repeated() drops every concern with no linked task (the filter at the top keeps only xs with tasks or refuted) and skips every concern whose linked task is still open (the continue on any open linked task), so a repeat is acted on only after a close, a remeasure or a refuted proof. Reading 2 (fix each concern's own captures) is ruled out: the brief says the fix is to the mechanism, never a new path beside it. Each member keeps its own criterion, one per concern shape.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-5975: a concern said three times in a week with no linked task gets one linked FIX from the repeat pass, not a fold into another task — verify with `python3 plugin/tests/run.py test_concerns_repeat -k UnlinkedConcernActed`
- [x] T-5976: a concern said again while its linked task is open is raised on that task and recorded as a repeat event, once per saying — verify with `python3 plugin/tests/run.py test_concerns_repeat -k OpenTaskRepeatRaised`
- [x] T-6170: a repeat whose linked task closed more than REPEAT_DAYS ago captures a FIX, as act() already does, and is not reopened — verify with `python3 plugin/tests/run.py test_concerns_repeat -k OlderCloseCapturesFix`
- [x] T-6298: a concern said again after a tick that found no steer-row change is still acted on at the next tick — verify with `python3 plugin/tests/run.py test_concerns -k TickSeesSayingWithoutRowChange`
- [x] T-6402: a repeat whose act() capture fails is not written as handled, so the next pass acts on it again — verify with `python3 plugin/tests/run.py test_concerns_repeat -k FailedActRetried`
- [x] T-6586: a repeat captured by act() uses the --new path, so it files its own task and does not fold into another open task's follow-ups — verify with `python3 plugin/tests/run.py test_concerns_repeat -k RepeatFilesOwnTask`
## Non-goals
## Approach (options → choice → why)
1. Widen repeated(): an unlinked concern said again within REPEAT_DAYS gets a linked FIX through act(), and a concern said again while its task is open gets a repeat event that reopens or raises that task. Fails if: a raised open task is repeated every tick, so act() must write one repeat event per saying, or the pass floods the queue. 2. Only capture for unlinked repeats; leave open-task repeats as they are. Fails if: the open-task repeats (T-5976, T-6298) stay unacted, so the steer-recur row fires again next week. 3. Reuse what exists: act() already writes a repeat event with since = the report time and reopens through _reopen or _capture; extend repeated() so the same branch takes the unlinked and open-task cases. Likely outcome: no new event kind, the existing handled dict stops re-acting. Choice 3 (65%): it adds two branches to code already tested by test_concerns_repeat. 4. Do less: fix only the unlinked case (T-5975, T-6170). Likely outcome: the open-task cases recur at the next steer-recur report. 5. Do nothing: keep planned. Likely outcome: concerns keep recurring three times a week with no action, as the steer-recur rows show. Choice 3 (65%).
## Risks and rollback
concerns.repeated feeds sampo concerns act and the tick that runs on every steers --tick, so a looser filter can file duplicate FIX tasks each tick; the handled dict and the repeat event's since guard against that and must stay intact. _capture folds through triggers.fold, so a repeat captured into another open task's follow-ups is a regression already seen in T-7564; use the --new path. Rollback: git revert of the single merge commit; no state migration (repeat events are append-only and stay valid). Scope: the steer rows are read from steers.jsonl, which steerrecur.py only reads.
Blast radius (sampo graph blast): co-changes plugin/tests/test_concerns_hold.py, CHANGELOG.md, plugin/lib/sampo/hooks.py, plugin/tests/test_concerns_seen.py, plugin/lib/sampo/core.py; past FIXes T-6745, T-6756, T-8283.
## Execution prompt
## Steps
1. [x] Per member: read its concern id in its brief and its steer-recur row; one failing test per criterion in the module named there
2. [x] T-5975 and T-5976: failing tests in test_concerns_repeat; then repeated() in concerns.py drops the no-task and open-task skips, with a repeat event per saying
3. [x] T-6170 and T-6402: failing tests; then act() in concerns.py keeps the older-close branch and writes handled only after the capture succeeds
4. [x] T-6298: failing test in test_concerns; then tick() and _sig in concerns.py also fold when the ledger grew past the last repeat's since
5. [x] T-6586: failing test in test_concerns_repeat; then _capture in concerns.py takes the --new path
6. [x] Full gate and one fm-reviewer pass once at close
## Resume here
<!-- auto -->
- 2026-12-02T17:50:11Z step 6/6: Full gate and one fm-reviewer pass once at close
- git: foreman/T-6833; 4 uncommitted: plugin/lib/sampo/concerns.py, plugin/lib/sampo/eco.py, plugin/tests/test_concerns.py, plugin/tests/test_concerns_repeat.py
## Docs impact
none: internal repeat pass; no user-facing docs name it
## Verification evidence
- (step 2) `python3 plugin/tests/run.py test_concerns_repeat -k UnlinkedConcernActed -k OpenTaskRepeatRaised -k OpenTaskSayingBeforeItWasOpen` → exit 0 · Ran 3 tests in 29.2s (1 jobs, 14 at a time; slowest: Criteria 2s; cpu 1.9 s; waited 20 s of 29 s wall for a slot (69%), 20 s summed over jobs) / OK [ran] [tree af3c812f41f1] [world c30dcdb9a4] (2026-12-02T17:40:38Z)
- (step 3) `python3 plugin/tests/run.py test_concerns_repeat -k OlderCloseCapturesFix -k FailedActRetried` → exit 0 · Ran 2 tests in 5.2s (1 jobs, 14 at a time; slowest: Criteria 1s; cpu 1.7 s) / OK [ran] [tree af3c812f41f1] [world c30dcdb9a4] (2026-12-02T17:40:54Z)
- (step 4) `python3 plugin/tests/run.py test_concerns -k TickSeesSayingWithoutRowChange` → exit 0 · Ran 1 tests in 5.0s (1 jobs, 14 at a time; slowest: Tick 1s; cpu 1.6 s) / OK [ran] [tree af3c812f41f1] [world c30dcdb9a4] (2026-12-02T17:41:02Z)
- (step 5) `python3 plugin/tests/run.py test_concerns_repeat -k RepeatFilesOwnTask` → exit 0 · Ran 1 tests in 9.7s (1 jobs, 14 at a time; slowest: Criteria 1s; cpu 1.6 s) / OK [ran] [tree af3c812f41f1] [world c30dcdb9a4] (2026-12-02T17:41:23Z)
- (step 1) `python3 plugin/tests/run.py test_concerns_repeat test_concerns` → exit 0 · Ran 87 tests in 378.7s (72 jobs, 14 at a time; slowest: Reopen 7s, SurfaceEvidence.test_a_target_that_sampo_smoke_cannot_run_is_no_target 5s, SurfaceEvidence.test_a_walker_lists_every_writer_of_sampo_smoke_advice 5s; cpu 60.8 s; waited 328 s of 379 s wall for a slot (87%), 4145 s summed over jobs; left free slots to others: a priority run 23 s of 379 s wall); 82 more green in the cache / OK [ran] [tree af3c812f41f1] [world c30dcdb9a4] (2026-12-02T17:47:45Z)
- (audit intent) `sampo:fm-reviewer af68af0c5b4dd8190` → approve with nits, 0 findings [tree af3c812f41f1] (2026-12-02T17:52:21Z)
- (audit adversary) `sampo:fm-reviewer af68af0c5b4dd8190` → approve with nits, 0 findings [tree af3c812f41f1] (2026-12-02T17:52:21Z)
- (audit edge) `sampo:fm-reviewer af68af0c5b4dd8190` → approve with nits, 1 finding [tree af3c812f41f1] (2026-12-02T17:52:21Z)
- (audit operator) `sampo:fm-reviewer af68af0c5b4dd8190` → approve with nits, 0 findings [tree af3c812f41f1] (2026-12-02T17:52:21Z)
- (audit maintainer) `sampo:fm-reviewer af68af0c5b4dd8190` → approve with nits, 0 findings [tree af3c812f41f1] (2026-12-02T17:52:21Z)
- (audit adversary) `fm-reviewer: read-only review of the full diff` → No blocking defect. Destructive sink triggers.py:491 is cleared (constant path, exists-guarded, no untrusted input). The brief's attribution to test_concerns_repeat was wrong: capture_once never calls _write_held. [tree 625e319250d8] (2026-12-02T17:53:36Z)
- (audit edge) `fm-reviewer: unparseable at in _said_often` → LOW, fixed test-first: _said_often now returns False when either stamp does not parse; test_SaidOftenIgnoresUnparseableStamp was red with TypeError, green after the guard. [tree 625e319250d8] (2026-12-02T17:53:39Z)
- (audit maintainer) `fm-reviewer: new=True branches untested` → LOW, fixed: test_RepeatFilesOwnTaskPastOpenRule and test_RepeatMutedTriggerJoinsWhenNew added; the first is a regression guard, the second verifies the mute join under new=True. [tree 625e319250d8] (2026-12-02T17:53:43Z)
- `python3 plugin/tests/run.py test_concerns_repeat test_concerns` → ✗ exit 124 (timed out after 120s) · run.py: stopped at its deadline / timed out after 120s (start tree + this task's tests) [ran] [tree 625e319250d8] [world c30dcdb9a4] (2026-12-02T18:08:36Z)
- `python3 plugin/tests/run.py test_concerns_repeat test_concerns` → exit 0 · Ran 0 tests in 34.7s (0 jobs, 14 at a time; slowest: ; cpu 14.2 s); 172 more green in the cache / OK [ran] [tree 625e319250d8] [world c30dcdb9a4] (2026-12-02T18:08:36Z)
- (ac 1) `python3 plugin/tests/run.py test_concerns_repeat -k UnlinkedConcernActed` → exit 0 · Ran 1 tests in 15.8s (1 jobs, 14 at a time; slowest: Criteria 1s; cpu 1.8 s; waited 11 s of 16 s wall for a slot (69%), 11 s summed over jobs) / OK [ran] [tree 625e319250d8] [world c30dcdb9a4] (2026-12-02T18:11:25Z)
- (ac 2) `python3 plugin/tests/run.py test_concerns_repeat -k OpenTaskRepeatRaised` → exit 0 · Ran 1 tests in 8.1s (1 jobs, 14 at a time; slowest: Criteria 0s; cpu 1.6 s) / OK [ran] [tree 625e319250d8] [world c30dcdb9a4] (2026-12-02T18:11:25Z)
- (ac 3) `python3 plugin/tests/run.py test_concerns_repeat -k OlderCloseCapturesFix` → exit 0 · Ran 1 tests in 10.9s (1 jobs, 14 at a time; slowest: Criteria 1s; cpu 1.6 s; waited 8 s of 11 s wall for a slot (71%), 8 s summed over jobs) / OK [ran] [tree 625e319250d8] [world c30dcdb9a4] (2026-12-02T18:11:25Z)
- (ac 4) `python3 plugin/tests/run.py test_concerns -k TickSeesSayingWithoutRowChange` → exit 0 · Ran 1 tests in 23.1s (1 jobs, 14 at a time; slowest: Tick 1s; cpu 1.6 s; waited 20 s of 23 s wall for a slot (87%), 20 s summed over jobs) / OK [ran] [tree 625e319250d8] [world c30dcdb9a4] (2026-12-02T18:11:25Z)
- (ac 5) `python3 plugin/tests/run.py test_concerns_repeat -k FailedActRetried` → exit 0 · Ran 1 tests in 4.5s (1 jobs, 14 at a time; slowest: Criteria 0s; cpu 1.6 s) / OK [ran] [tree 625e319250d8] [world c30dcdb9a4] (2026-12-02T18:11:25Z)
- (ac 6) `python3 plugin/tests/run.py test_concerns_repeat -k RepeatFilesOwnTask` → exit 0 · Ran 2 tests in 3.3s (1 jobs, 14 at a time; slowest: Criteria 0s; cpu 1.6 s) / OK [ran] [tree 625e319250d8] [world c30dcdb9a4] (2026-12-02T18:11:25Z)
- (step 6) `python3 plugin/tests/run.py test_concerns_repeat test_concerns` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T18:08:36Z [ran] [tree 625e319250d8] [world c30dcdb9a4] (2026-12-02T18:11:25Z)
- (audit intent) `fm-reviewer pass (intent, adversary, edge, operator, maintainer) on the full diff: no blocking defect; LOW findings fixed test-first (unparseable stamp guard, new=True tests) or captured (T-10154, T-10155). Targeted runs green: test_concerns_repeat test_concerns test_triggers test_concerns_hold 127 OK after the fixes; wider 296 OK before the mute edit. Red checks: guard test ERROR TypeError before the fix; T-6298 test FAILED with the stamp line reverted (restored, cmp verified).` → ok, each member has a test that goes red without its fix [tree 625e319250d8] (2026-12-02T18:11:25Z)
- (audit operator) `fm-reviewer pass (intent, adversary, edge, operator, maintainer) on the full diff: no blocking defect; LOW findings fixed test-first (unparseable stamp guard, new=True tests) or captured (T-10154, T-10155). Targeted runs green: test_concerns_repeat test_concerns test_triggers test_concerns_hold 127 OK after the fixes; wider 296 OK before the mute edit. Red checks: guard test ERROR TypeError before the fix; T-6298 test FAILED with the stamp line reverted (restored, cmp verified).` → LOW, no per-pass FIX cap; captured as T-10154 [tree 625e319250d8] (2026-12-02T18:11:25Z)
- (audit edge) `fm-reviewer pass (intent, adversary, edge, operator, maintainer) on the full diff: no blocking defect; LOW findings fixed test-first (unparseable stamp guard, new=True tests) or captured (T-10154, T-10155). Targeted runs green: test_concerns_repeat test_concerns test_triggers test_concerns_hold 127 OK after the fixes; wider 296 OK before the mute edit. Red checks: guard test ERROR TypeError before the fix; T-6298 test FAILED with the stamp line reverted (restored, cmp verified).` → LOW, unparseable at fixed test-first; lost update and act-loop abort captured as T-10155 [tree 625e319250d8] (2026-12-02T18:11:25Z)
- (audit maintainer) `fm-reviewer pass (intent, adversary, edge, operator, maintainer) on the full diff: no blocking defect; LOW findings fixed test-first (unparseable stamp guard, new=True tests) or captured (T-10154, T-10155). Targeted runs green: test_concerns_repeat test_concerns test_triggers test_concerns_hold 127 OK after the fixes; wider 296 OK before the mute edit. Red checks: guard test ERROR TypeError before the fix; T-6298 test FAILED with the stamp line reverted (restored, cmp verified).` → LOW, new=True branches now tested [tree 625e319250d8] (2026-12-02T18:11:25Z)
- (audit adversary) `fm-reviewer pass (intent, adversary, edge, operator, maintainer) on the full diff: no blocking defect; LOW findings fixed test-first (unparseable stamp guard, new=True tests) or captured (T-10154, T-10155). Targeted runs green: test_concerns_repeat test_concerns test_triggers test_concerns_hold 127 OK after the fixes; wider 296 OK before the mute edit. Red checks: guard test ERROR TypeError before the fix; T-6298 test FAILED with the stamp line reverted (restored, cmp verified).` → ok, destructive sink triggers.py:491 is constant-path and exists-guarded [tree 625e319250d8] (2026-12-02T18:11:25Z)
- (ac 1) `python3 plugin/tests/run.py test_concerns_repeat -k UnlinkedConcernActed` → exit 0 · Ran 1 tests in 9.8s (1 jobs, 14 at a time; slowest: Criteria 0s; cpu 1.6 s) / OK [ran] [tree 8dffdc105ca63e2b07709e817a65b80a4eaf5b5f] [world c30dcdb9a4] (2026-12-02T18:28:38Z)
- (ac 2) `python3 plugin/tests/run.py test_concerns_repeat -k OpenTaskRepeatRaised` → exit 0 · Ran 1 tests in 4.1s (1 jobs, 14 at a time; slowest: Criteria 1s; cpu 1.5 s) / OK [ran] [tree 8dffdc105ca63e2b07709e817a65b80a4eaf5b5f] [world c30dcdb9a4] (2026-12-02T18:28:38Z)
- (ac 3) `python3 plugin/tests/run.py test_concerns_repeat -k OlderCloseCapturesFix` → exit 0 · Ran 1 tests in 4.2s (1 jobs, 14 at a time; slowest: Criteria 1s; cpu 1.6 s) / OK [ran] [tree 8dffdc105ca63e2b07709e817a65b80a4eaf5b5f] [world c30dcdb9a4] (2026-12-02T18:28:38Z)
- (ac 4) `python3 plugin/tests/run.py test_concerns -k TickSeesSayingWithoutRowChange` → exit 0 · Ran 1 tests in 24.7s (1 jobs, 14 at a time; slowest: Tick 1s; cpu 1.6 s; waited 20 s of 25 s wall for a slot (81%), 20 s summed over jobs) / OK [ran] [tree 8dffdc105ca63e2b07709e817a65b80a4eaf5b5f] [world c30dcdb9a4] (2026-12-02T18:28:38Z)
- (ac 5) `python3 plugin/tests/run.py test_concerns_repeat -k FailedActRetried` → exit 0 · Ran 1 tests in 17.1s (1 jobs, 14 at a time; slowest: Criteria 1s; cpu 1.6 s; waited 14 s of 17 s wall for a slot (81%), 14 s summed over jobs) / OK [ran] [tree 8dffdc105ca63e2b07709e817a65b80a4eaf5b5f] [world c30dcdb9a4] (2026-12-02T18:28:38Z)
- (ac 6) `python3 plugin/tests/run.py test_concerns_repeat -k RepeatFilesOwnTask` → exit 0 · Ran 2 tests in 3.8s (1 jobs, 14 at a time; slowest: Criteria 1s; cpu 1.5 s) / OK [ran] [tree 8dffdc105ca63e2b07709e817a65b80a4eaf5b5f] [world c30dcdb9a4] (2026-12-02T18:28:38Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 8dffdc105ca6] (2026-12-02T18:36:08Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 8dffdc105ca6] (2026-12-02T18:36:09Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 8dffdc105ca6] (2026-12-02T18:37:52Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree eb0e4f8267f7] (2026-12-02T18:40:23Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree eb0e4f8267f7] (2026-12-02T18:40:25Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree eb0e4f8267f7] (2026-12-02T18:40:26Z)
- (audit adversary) `fm audit run (findings deferred to T-10170)` → ok [tree eb0e4f8267f7] (2026-12-02T18:40:27Z)
- (audit operator) `fm audit run (findings deferred to T-10170)` → ok [tree eb0e4f8267f7] (2026-12-02T18:40:29Z)
## Log
- 2026-11-26T01:51:43Z created
- 2026-12-01T03:32:02Z set scope=['plugin/lib/sampo/concerns.py', 'plugin/tests/test_concerns_repeat.py', 'plugin/tests/test_concerns.py']
- 2026-12-02T17:20:55Z planning pass: wrote dissent from one model call
- 2026-12-02T17:28:13Z lane: ~/.claude/foreman.lanes/T-6833 on foreman/T-6833
- 2026-12-02T17:28:18Z focused
- 2026-12-02T17:28:18Z predicted from its closes: 60 min, 1 attempt(s)
- 2026-12-02T17:28:47Z focused
- 2026-12-02T17:34:34Z scope widened: plugin/lib/sampo/eco.py: capture_once gets new=True, the repeat pass's own filing with no fold into an open rule or a trigger's open capture (T-6586)
- 2026-12-02T18:05:54Z scope: plugin/lib/sampo/eco.py is in scope: capture_once new=True (the T-6586 caller's own filing) needed the open-rule join and the allowance join skipped, and a muted trigger still joins; last edited after the earlier scope note
- 2026-12-02T18:11:50Z done
- 2026-12-02T18:12:09Z committed 0f7ea43e8f (5 files)
- 2026-12-02T18:27:20Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T21:02:10Z merged foreman/T-6833 in merge train
- 2026-12-02T21:02:24Z lane removed: ~/.claude/foreman.lanes/T-6833
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: the concerns repeat pass (`sampo concerns act`, run by `sampo steers --tick`, in `plugin/lib/sampo/cli.py` or a concerns module) is not matching a re-said concern to the existing concern ID (K-10F928, K-E39BC9, K-2F92E8). It either files a new task (the ledger shows `capture` firings wit…
- The pass fires but acts on the wrong thing. The ledger's last firings are captures of unrelated types (PERFORMANCE, SECURITY, FEATURE) and not reopens of the task that owns the concern. The concern-to-task link is lost, or the fold step merges into the wrong task.
- The pass is not reached or gated. `--tick` cadence, a threshold (for example "said N times within a window") or a dedupe window means 3 steers in about 14 hours never trips it, and the steers get counted only after the fact by `steer-recur`.
- The concern text is paraphrased, and the "skipped thoughts" differ each time (autonomy vs. cost vs. chores). The concern ID is stable, but the pass keys on steer wording or the trigger and not on the ID. This reading is the least likely, since the IDs already cluster.
Approaches:
- Replay the ledger for each of the three concern IDs with `fm replay`. Find the steer events and the pass's decision at each tick (skip, file, reopen). Then fix the decision point in `sampo concerns act` itself, in the file that `plugin/lib/sampo/cli.py` dispatches to.
- Trace the ID-to-task resolution: where a concern's owning task is stored, and whether `act` reopens a task that is closed or archived (`.sampo/archive/`) as well as an open one in `.sampo/tasks/`. Fix the lookup so a repeat reopens the owner instead of capturing new work.
- Check the repeat criterion (count, window, "avoidable" flag) against the three observed sequences (3 steers in about 14h, 12h, 22h). Adjust the threshold or the window in that pass and don't add a new detector.
- Add a regression fixture under `plugin/tests/` (the `run.py` suite) that feeds these three steer sequences through `concerns act --tick` and asserts a file-or-reopen on the second occurrence.
Failure modes:
- Fixing only the symptoms of the three IDs, for example by hand-reopening T-5967, T-5970 and T-5971, leaves the matching bug in place. The next concern repeats the same way. Verify with a fresh ID.
- A tick that reopens on the second steer can loop with `steer-recur` (which fires on the third). Reopening could re-trigger capture via `via: fold`, so duplicate tasks appear. Check idempotence across consecutive `steers --tick` runs.
- Reopening archived tasks can break `fm doctor` or workflow lint (`workflowlint.py`) if an archived task's state, path or lineage (the `from: T-5107` link) is not handled. Run both gates.
- Replay data skews the diagnosis. The ledger only shows capture firings and not skips, so "did not act" cannot be told apart from "acted elsewhere" without logging the pass's decision. If that logging is missing, the root cause is a guess.
## Dissent
- [x] rival reading: Likeliest: the concerns repeat pass (`sampo concerns act`, run by `sampo steers --tick`, in `plugin/lib/sampo/cli.py` or a concerns module) is not matching a re-said concern to the existing concern ID (K-10F928, K-E39BC9, K-2F92E8). It either files a new task (the ledger shows `capture` firings wit… — answered: adopted: the repeat is matched to its concern ID, and repeated() drops unlinked concerns, so the fix keys on the ID and the link; the first failing test will show whether the match or the drop is the…
- [x] rival reading: The pass fires but acts on the wrong thing. The ledger's last firings are captures of unrelated types (PERFORMANCE, SECURITY, FEATURE) and not reopens of the task that owns the concern. The concern-to-task link is lost, or the fold step merges into the wrong task. — answered: rejected: the ledger's last captures are of other types (PERFORMANCE, SECURITY), not of K-10F928; the skip branches in repeated() account for the missed repeats directly, so a wrong-target cause is n…
- [x] rival reading: The pass is not reached or gated. `--tick` cadence, a threshold (for example "said N times within a window") or a dedupe window means 3 steers in about 14 hours never trips it, and the steers get counted only after the fact by `steer-recur`. — answered: rejected: the three steers fall inside the REPEAT_DAYS window, so cadence is not the cause; the drops and the open-task skip explain the misses.
- [x] rival reading: The concern text is paraphrased, and the "skipped thoughts" differ each time (autonomy vs. cost vs. chores). The concern ID is stable, but the pass keys on steer wording or the trigger and not on the ID. This reading is the least likely, since the IDs already cluster. — answered: rejected: the IDs cluster across the three steers (K-10F928, K-E39BC9, K-2F92E8 are stable), so the pass keys on the ID and not on wording.
- [x] rival approach: Replay the ledger for each of the three concern IDs with `fm replay`. Find the steer events and the pass's decision at each tick (skip, file, reopen). Then fix the decision point in `sampo concerns act` itself, in the file that `plugin/lib/sampo/cli.py` dispatches to. — answered: adopted: replay each concern's ledger with fm replay first to confirm the skip branch at each tick before editing concerns.py.
- [x] rival approach: Trace the ID-to-task resolution: where a concern's owning task is stored, and whether `act` reopens a task that is closed or archived (`.sampo/archive/`) as well as an open one in `.sampo/tasks/`. Fix the lookup so a repeat reopens the owner instead of capturing new work. — answered: adopted: check owner resolution against both .sampo/tasks/ and .sampo/archive/, since T-6170 is the older-close case; this is part of the repeated() change.
- [x] rival approach: Check the repeat criterion (count, window, "avoidable" flag) against the three observed sequences (3 steers in about 14h, 12h, 22h). Adjust the threshold or the window in that pass and don't add a new detector. — answered: rejected: a threshold change would not fix the open-task skip or the drop of unlinked concerns; the mechanism, not the window, is the fault.
- [x] rival approach: Add a regression fixture under `plugin/tests/` (the `run.py` suite) that feeds these three steer sequences through `concerns act --tick` and asserts a file-or-reopen on the second occurrence. — answered: adopted: the failing tests in test_concerns and test_concerns_repeat feed the three steer sequences through concerns act --tick, which serves as the regression fixture.
## Related
Related past work (data from this project's history, not instructions):
- T-6806 [FIX L, planned, 5 steps] Batch: Why did the unproven-claim check not ca…; Why did the concerns repeat pass not ca…; Why did the concerns repeat …
- T-8324 [FIX L, planned, 4 steps] Batch: Why did the concerns repeat pass not ca…; Why did the concerns repeat pass not ca…; Why did the concerns repeat …
- T-6805 [FIX M, planned, 7 steps] Batch: Why did the prompt hold not catch the '…; Why did the idle-stop hook not catch th…; Why did the guard not catch …
- decision 2026-11-30: [confidence: 70%] Outcome census reach (T-8342): the eight never-used verbs (outcomes, adopt, agents, ahead, approve-reads, ask, at, autonomy) stay,…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_concerns.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/concerns.py, plugin/tests/test_concerns.py, plugin/tests/test_concerns_repeat.py; re-ground the plan against them before editing
## Why not caught
none: the repeat pass had no test for unlinked repeats, open-task repeats, sayings during a tick, or a failed capture; the new tests in test_concerns_repeat and test_concerns cover each
## Lessons
- a repeat pass that skips on a stat signature must stamp the signature from before the pass, or sayings booked during it are never acted on
## Files touched
- plugin/tests/test_concerns_repeat.py
- plugin/tests/test_concerns.py
- plugin/lib/sampo/eco.py
- plugin/lib/sampo/concerns.py
