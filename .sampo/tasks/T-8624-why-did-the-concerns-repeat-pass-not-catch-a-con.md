---
id: T-8624
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: steer-recur
created: 2026-11-30T05:54:33Z
updated: 2026-12-04T01:01:43Z
asked: derived
trigger: steer-recur
trigger_key: b3dedf3eac038ebc
inferred_deps: [T-8602, T-8603, T-8622]
inferred_why: T-8602: named in its request; T-8603: named in its request; T-8622: named in its request
builder: 2026-12-04T01:01:43Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
---
# Why did the concerns repeat pass not catch a concern said again and again? (3 steers in…
## Raw request
> Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-25C87E 2026-W49: 3 avoidable steers of the concern K-25C87E between 2026-11-29T22:51:14Z and 2026-11-30T03:24:06Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-30T05:41:59Z capture T-8602 {"source": "discovered", "type": "FIX"}; 2026-11-30T05:42:01Z capture T-8603 {"deferred_from": "T-8283", "findings": 6, "source": "discovered"}; 2026-11-30T05:53:21Z capture T-8622 {"deferred_from": "T-8380", "findings": 2, "source": "discovered"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: translate the raw task IDs and status into a simple progress update and a direct answer to the capacity question | Provide a status update on the active work rather than waiting for the user to ask. | the user asked 'How is it going' and 'why hasn't anything merged', implying a need for specific details on the backlog, which the assistant…
> CONTEXT: the fix is to that mechanism (why it did not act, or acted on the wrong thing), never a new one beside it.
## Interpretation
Reading 1 (chosen): concern K-25C87E (clear status and timeline) was said 6 times between 2026-11-29 and 2026-12-02. Its first three sayings had no linked task (the T-5975 path, since fixed and merged by T-6833). It then got linked to T-8546, an unrelated watchdog task that is only captured (never planned or started), and three more sayings arrived while that task sat open. The repeat pass only logs 'raised' on an open task (concerns.repeated() trigger 'open', act() _raise), which is no action when the linked task is not being worked, so the user kept steering. Fix that mechanism: an open linked task that nobody has started and that the concern has been said UNLINKED_N times against since it was created must get a linked FIX filed, as an unlinked concern does. Reading 2 (ruled out): the unlinked path again, because T-6833 landed it 2026-12-02 and a repeat event for K-25C87E now exists; and Reading 3 (ruled out): the batch-closed gap, owned by T-8874, because T-8546 is not closed.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a concern said UNLINKED_N times after its only linked open task was created, while that task is still only captured, is returned by repeated() with trigger 'stale' and act() captures one linked FIX with the surface step, not a raise — verify with `python3 plugin/tests/run.py test_concerns_repeat -k StaleOpenRepeat`
- [ ] a linked task that is planned or active, or a concern said fewer than UNLINKED_N times since it was created, is still raised on that task, never re-filed — verify with `python3 plugin/tests/run.py test_concerns_repeat -k StaleOpenKeepsRaise`
- [ ] the existing concerns repeat and concerns tests still pass — verify with `python3 plugin/tests/run.py test_concerns_repeat test_concerns`
## Non-goals
## Approach (options → choice → why)
Option 1: add a 'stale' trigger in repeated(): when every linked open task has status captured, blocked or deferred (none planned, active or verifying) and the concern was said at least UNLINKED_N times after the newest such task was created, return trigger 'stale' instead of 'open'; act() sends it to _capture (a FIX named by the concern id, via the existing eco.capture_once --new path, with the surface step), whose why-text gains a 'stale' entry; likely outcome: the K-25C87E shape files one real FIX, later sayings are raised on that FIX as before, no new mechanism beside the pass. Option 2: use-what-exists: reuse the 'said' trigger by treating a not-started linked task as unlinked (drop non-runnable tasks from linked); likely outcome: smaller change but it would also re-file when a captured task is only a day old and loses the task id in the repeat event. Option 3: do-less: leave 'raised' and only bump the stalled task's priority; fails if: the linked task is unrelated (as T-8546 is), so priority on it changes nothing the user sees. Option 4: have act() promote the linked captured task to planned; fails if: a mislinked task is planned and run for a concern it does not address. Choice 1 (75%): a not-started task that three further sayings did not move is the same case as no task, and the existing capture path already does the filing, keying and the surface step.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first: in plugin/tests/test_concerns_repeat.py add class StaleOpen(Repeat) with tests StaleOpenRepeat (link a captured task created 60 h ago via linked_task and Brief meta created, say the concern 3 times after that, expect repeated() trigger 'stale' and act() action 'captured' with a FIX naming the concern id and the surface step, a second act() empty, and a fourth saying then raised on the new FIX) and StaleOpenKeepsRaise (the same with the task status planned, or with only 2 later sayings: trigger 'open', action 'raised'); run both and see them red  <- CURRENT
2. [ ] Fix plugin/lib/sampo/concerns.py: in repeated() branch 'opened', when no opened task is runnable (status in c.RUNNABLE) and at least UNLINKED_N sayings are later than the newest opened task's created stamp, set kind 'stale'; add 'stale' to the docstring trigger list and to the _capture why dict ('said again and again while its linked task sat unstarted'); act() already sends a non-open trigger with no close to _capture
3. [ ] Run python3 plugin/tests/run.py test_concerns_repeat test_concerns and fix fallout; add one CHANGELOG line naming the stale trigger; log on the task that K-25C87E sat on the unrelated captured T-8546
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_concerns_repeat -k StaleOpenRepeat` → ✗ exit 1 · run.py: no test matches test_concerns_repeat with -k StaleOpenRepeat [ran] [world c30dcdb9a4] (2026-12-03T19:15:17Z)
- (ac 2) `python3 plugin/tests/run.py test_concerns_repeat -k StaleOpenKeepsRaise` → ✗ exit 1 · run.py: no test matches test_concerns_repeat with -k StaleOpenKeepsRaise [ran] [world c30dcdb9a4] (2026-12-03T19:15:17Z)
- (ac 1) `python3 plugin/tests/run.py test_concerns_repeat -k StaleOpenRepeat` → ✗ exit 1 · run.py: no test matches test_concerns_repeat with -k StaleOpenRepeat [ran] [world c30dcdb9a4] (2026-12-04T01:01:26Z)
- (ac 2) `python3 plugin/tests/run.py test_concerns_repeat -k StaleOpenKeepsRaise` → ✗ exit 1 · run.py: no test matches test_concerns_repeat with -k StaleOpenKeepsRaise [ran] [world c30dcdb9a4] (2026-12-04T01:01:26Z)
## Log
- 2026-11-30T05:54:33Z created
- 2026-12-04T01:01:43Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8624.builder.md
## Follow-ups captured
