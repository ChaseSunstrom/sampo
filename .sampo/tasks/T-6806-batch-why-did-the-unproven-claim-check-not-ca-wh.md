---
id: T-6806
type: FIX
tier: L
status: blocked
priority: normal
scope: [plugin/lib/sampo/smith.py, plugin/lib/sampo/concerns.py, plugin/tests/test_unproven_close.py, plugin/tests/test_concerns_repeat.py]
depends_on: []
source: steer-recur
created: 2026-11-26T01:51:28Z
updated: 2026-12-03T12:50:46Z
asked: derived
batch: [T-5522, T-5523, T-5524, T-5525, T-6022, T-6424, T-6531, T-6574]
inferred_deps: [T-5378, T-5501, T-6419]
inferred_why: T-5378: named in its request; T-5501: named in its request; T-6419: named in its request
---
# Batch: Why did the unproven-claim check not ca…; Why did the concerns repeat pass not ca…; Why did the concerns repeat …
## Raw request
> T-5522: Why did the unproven-claim check not catch the 'runs is not done' root? (6 steers in 7 days)
> CONTEXT: steer-recur R7 2026-W47: 6 avoidable steers of the 'runs is not done' root between 2026-11-15T19:27:58Z and 2026-11-22T01:47:31Z; the mechanism that should have caught it is the unproven-claim check that reads a 'done' against the task's evidence.
> CONTEXT: its last 3 firings in the ledger (kinds unproven_claim, close_steps): 2026-11-22T02:35:36Z close_steps T-3330 {"notes": {}, "s": 8.2, "steps": {"other": 8.2}}; 2026-11-22T02:36:38Z close_steps T-3362 {"notes": {"affected": "waived"}, "s": 61.3, "steps": {"advice": 0.1, "affected": 10.1, "commit": 5.4, "done": 13.9, "landed": 2.6, "other": 12.3, "record": 0.…; 2026-11-22T02:36:46Z close_steps T-3364 {"notes": {}, "s": 7.1, "steps": {"other": 7.1}}
> CONTEXT: the thoughts the agent skipped, as the meter read them: acknowledge and address the user's repeated complaint about high CPU usage and slow tests before continuing with new tasks | Verify the CPU usage metrics against the 10% target before reporting the work as complete or moving on to tangential updates. | The standing instruction for full autonomy and the user's earlier emphasis on speed/efficiency meant the assistant should have proactively …
> CONTEXT: the fix is to that mechanism (why it did not act, or acted on the wrong thing), never a new one beside it.
> T-5523: Why did the concerns repeat pass not catch a concern said again and again? (5 steers in 7 days)
> CONTEXT: steer-recur K-857D81 2026-W47: 5 avoidable steers of the concern K-857D81 between 2026-11-19T21:35:49Z and 2026-11-22T01:40:56Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-22T02:19:35Z capture T-5517 {"source": "discovered", "type": "FIX"}; 2026-11-22T02:21:54Z capture T-5518 {"source": "discovered", "type": "FIX"}; 2026-11-22T02:36:26Z capture T-5519 {"source": "discovered", "type": "FIX"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: The user previously demanded speed and autonomy, so the assistant should have established the aggressive 30-minute timeline for the merge q… | verify the task count and subagent behavior to explain the slowness before claiming progress | the standing instructions and earlier messages already defined the goal as maximal speed and efficiency, so this should have been the defau…
> CONTEXT: the fix is to that mechanism (why it did not act, or acted on the wrong thing), never a new one beside it.
> T-5524: Why did the concerns repeat pass not catch a concern said again and again? (5 steers in 7 days)
> CONTEXT: steer-recur K-9547D5 2026-W47: 5 avoidable steers of the concern K-9547D5 between 2026-11-15T06:23:04Z and 2026-11-22T00:01:14Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-22T02:19:35Z capture T-5517 {"source": "discovered", "type": "FIX"}; 2026-11-22T02:21:54Z capture T-5518 {"source": "discovered", "type": "FIX"}; 2026-11-22T02:36:26Z capture T-5519 {"source": "discovered", "type": "FIX"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: The user's standing instructions and recent messages explicitly demanded full autonomy and rapid resolution of blocked tasks, so the assist… | The standing instruction is to act with full autonomy and never wait, so the agent should have applied the fixes and started the work immed… | the standing instruction is to continue working unattended, not to stop and wait for a prompt
> CONTEXT: the fix is to that mechanism (why it did not act, or acted on the wrong thing), never a new one beside it.
> T-5525: Why did the concerns repeat pass not catch a concern said again and again? (4 steers in 7 days)
> CONTEXT: steer-recur K-9C32D0 2026-W47: 4 avoidable steers of the concern K-9C32D0 between 2026-11-15T19:27:58Z and 2026-11-22T01:39:15Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-22T02:19:35Z capture T-5517 {"source": "discovered", "type": "FIX"}; 2026-11-22T02:21:54Z capture T-5518 {"source": "discovered", "type": "FIX"}; 2026-11-22T02:36:26Z capture T-5519 {"source": "discovered", "type": "FIX"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: tests running at 100% CPU and blocking immediate work is a visible state that conflicts with the standing instructions for speed and autono… | Verify the CPU usage metrics against the 10% target before reporting the work as complete or moving on to tangential updates. | The user previously demanded performance improvements for 'each session' and 'all of those', so the scope was system-wide, not just Sampo.
> CONTEXT: the fix is to that mechanism (why it did not act, or acted on the wrong thing), never a new one beside it.
> T-6022: Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-E8EF5F 2026-W47: 3 avoidable steers of the concern K-E8EF5F between 2026-11-22T22:03:13Z and 2026-11-22T22:14:02Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-22T22:44:10Z capture T-6018 {"source": "discovered", "type": "SECURITY"}; 2026-11-22T22:48:15Z capture T-6020 {"source": "discovered", "type": "FIX", "via": "fold"}; 2026-11-22T22:53:00Z capture T-6021 {"source": "discovered", "type": "PERFORMANCE", "via": "fold"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: report on the speed and cost metrics for the brainstormed optimizations alongside the task status | report the live system status (CPU load) and the quantified performance/cost improvements unasked | provide the specific speed and cost metrics in response to the earlier question about how much they improved
> CONTEXT: the fix is to that mechanism (why it did not act, or acted on the wrong thing), never a new one beside it.
> T-6424: Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-9463C8 2026-W48: 3 avoidable steers of the concern K-9463C8 between 2026-11-23T00:42:45Z and 2026-11-25T15:11:40Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-25T14:51:31Z capture T-6417 {"source": "discovered", "type": "SECURITY"}; 2026-11-25T14:51:32Z capture T-6418 {"about": ["T-5378"], "source": "discovered", "type": "SECURITY"}; 2026-11-25T14:59:16Z capture T-6419 {"about": ["T-6412"], "source": "discovered", "type": "FEATURE", "via": "fold"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: The standing instructions and brainstorm request explicitly demanded system-wide optimization for all subagents and a specific 10x cost goa… | the user's standing instructions and previous messages already mandated automation and cost reduction, so the agent should have stopped to … | The standing instructions for 'cheaper' and the open concerns for 'reducing token waste' and 'efficiency' already mandated minimizing model…
> CONTEXT: the fix is to that mechanism (why it did not act, or acted on the wrong thing), never a new one beside it.
> T-6531: Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-775E5D 2026-W48: 3 avoidable steers of the concern K-775E5D between 2026-11-25T14:10:50Z and 2026-11-25T17:49:48Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-25T20:20:07Z capture T-6526 {"about": ["T-6521"], "source": "discovered", "type": "SECURITY"}; 2026-11-25T20:25:19Z capture T-6527 {"source": "discovered", "type": "FIX", "via": "fold"}; 2026-11-25T20:26:17Z capture T-6528 {"about": ["T-1215"], "source": "discovered", "type": "FEATURE", "via": "fold"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: verify the runner status and the cause of any stop before reporting the plan update | explain the status and nature of T-5501 when mentioning it as a blocker | The user's standing instruction grants full autonomy and requires finishing the work unattended, so the assistant should have immediately s…
> CONTEXT: the fix is to that mechanism (why it did not act, or acted on the wrong thing), never a new one beside it.
> T-6574: Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-989C3A 2026-W48: 3 avoidable steers of the concern K-989C3A between 2026-11-25T17:53:14Z and 2026-11-26T00:49:33Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-26T00:10:44Z capture T-6562 {"from": "T-5241", "source": "discovered", "type": "FIX"}; 2026-11-26T00:24:00Z capture T-6571 {"source": "discovered", "trigger": "repeat", "type": "FIX"}; 2026-11-26T00:57:36Z capture T-6573 {"about": ["T-6565"], "source": "discovered", "type": "PERFORMANCE", "via": "fold"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: audit the system to find why self-land and self-review were not implemented proactively before the user reported the failure | the user's standing instruction is full autonomy and finishing work unattended, so I should have kept moving on the pending features and pr… | the user explicitly requested performance fixes to stop the runner from stalling, which is a separate action from just fixing the specific …
> CONTEXT: the fix is to that mechanism (why it did not act, or acted on the wrong thing), never a new one beside it.
## Interpretation
Reading 1: do T-5522, T-5523, T-5524, T-5525, T-6022, T-6424, T-6531, T-6574 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6806. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5522: the unproven-claim check flags a done that has no fresh evidence, for the runs is not done root — verify with `python3 plugin/tests/run.py test_unproven_close`
- [ ] T-5523: a concern said again is filed or reopened by the concerns repeat pass — verify with `python3 plugin/tests/run.py test_concerns_repeat`
- [ ] T-5524: the repeat pass acts on a concern repeated five times in seven days — verify with `python3 plugin/tests/run.py test_concerns_repeat`
- [ ] T-5525: the repeat pass acts on a concern repeated four times in seven days — verify with `python3 plugin/tests/run.py test_concerns_seen`
- [ ] T-6022: the repeat pass acts on a concern repeated three times within one hour — verify with `python3 plugin/tests/run.py test_steer_recur`
- [ ] T-6424: the repeat pass acts on a concern repeated three times in seven days across two days — verify with `python3 plugin/tests/run.py test_concerns_repeat`
- [ ] T-6531: the repeat pass acts on a concern repeated three times in seven days on one day — verify with `python3 plugin/tests/run.py test_concerns_seen`
- [ ] T-6574: the repeat pass acts on a concern repeated three times in seven days across a midnight — verify with `python3 plugin/tests/run.py test_steer_recur`
## Non-goals
## Approach (options → choice → why)
1. Fix the two mechanisms, not new ones: the unproven-claim check (plugin/lib/sampo/smith.py and the unproven path covered by plugin/tests/test_unproven_close.py) must read a 'done' against the task's evidence, and the concerns repeat pass (plugin/lib/sampo/concerns.py:act at line 1292, run by sampo steers --tick) must file or reopen a task when a concern is said again. For each member, write a failing test in the named module first (test_unproven_close, test_concerns_repeat, test_steer_recur), reproduce the miss from the member's ledger firings, then fix the branch that did not act. Fails if: the reproduction passes on current code, which means the miss is in the ledger read and not in the check. Likely outcome: the concerns act skips a repeat whose concern id is already marked seen. 2. Do less: fix only the T-5522 unproven-claim check and capture the seven concern-repeat members as one follow-up in test_concerns_seen.py. Fails if: the concern repeats keep filing nothing, so seven of eight members stay open and the batch closes with them undone. Likely outcome: T-5522 is met and the rest wait. 3. Add a new watcher beside concerns.act that counts repeats per concern. Fails if: the brief forbids a new mechanism beside the existing one ('the fix is to that mechanism, never a new one beside it'), so this option is ruled out. Choice 1 (70%): fix the branch in the two existing mechanisms with a failing test each, because it is the only option the brief allows and it reuses the seen marks already tested.
## Risks and rollback
Touches smith.py or the unproven-claim check, concerns.py act, and steer recurrence. A wrong repeat rule could file duplicate tasks or reopen closed ones, which the concerns tests cover. Rollback: revert the batch merge commit; each member's fix is a separate branch in its function.
## Execution prompt
## Steps
1. [ ] T-5522: failing test in test_unproven_close.py: a done with no fresh evidence is flagged  <- CURRENT
2. [ ] T-5522: fix the unproven-claim branch in smith.py so the done is read against the task evidence
3. [ ] T-5523: failing test in test_concerns_repeat.py: a concern said again files or reopens a task
4. [ ] T-5523: fix the repeat branch in concerns.act at concerns.py:1292
5. [ ] T-5524 to T-6574: one failing test per member in test_concerns_seen.py or test_steer_recur.py, then the fix in the same concerns.act branch
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:28Z created
- 2026-12-01T03:24:15Z set scope=['plugin/lib/sampo/smith.py', 'plugin/lib/sampo/concerns.py', 'plugin/tests/test_unproven_close.py', 'plugin/tests/test_concerns_repeat.py']
- 2026-12-03T12:50:46Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
