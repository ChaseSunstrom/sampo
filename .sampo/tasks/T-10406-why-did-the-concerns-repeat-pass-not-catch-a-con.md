---
id: T-10406
type: FIX
tier: L
status: planned
priority: normal
scope: []
depends_on: []
source: steer-recur
created: 2026-12-03T15:06:15Z
updated: 2026-12-04T01:01:01Z
asked: derived
trigger: steer-recur
trigger_key: b25c146ca03783a8
rival_at: 2026-12-04T01:01:01Z
rival_split: true
---
# Why did the concerns repeat pass not catch a concern said again and again? (3 steers in…
## Raw request
> Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-99F06E 2026-W49: 3 avoidable steers of the concern K-99F06E between 2026-12-02T15:29:27Z and 2026-12-03T14:56:24Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-12-03T14:17:59Z capture T-10393 {"from": "T-8288", "source": "discovered", "type": "FEATURE"}; 2026-12-03T15:05:00Z capture T-10404 {"source": "discovered", "type": "FIX", "via": "fold"}; 2026-12-03T15:06:04Z capture T-10405 {"source": "discovered", "trigger": "discovered", "type": "FIX"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: The standing instruction grants full autonomy and demands finishing the request unattended, so the assistant should proceed with the planne… | the standing instructions and earlier message already demanded full speed and subagents, so do not report parking lanes as a status update. | The standing instructions already granted full autonomy and never-ask, so act on the authority to close tasks immediately.
> CONTEXT: the fix is to that mechanism (why it did not act, or acted on the wrong thing), never a new one beside it.
## Interpretation
Reading 1 (chosen): concern K-99F06E was said 3 times (2026-12-02T15:29Z to 2026-12-03T14:56Z); the concerns repeat pass DID act on the third saying (ledger: a repeat event, trigger said, task T-10405, since 14:56:24Z, written 15:06:06Z), and nine seconds later steerrecur.tick, which runs right after concerns.tick in steermeter.cmd_steers, counted the same 3 avoidable steers (MIN_ROWS 3 equals UNLINKED_N 3) and filed this 'why did the pass not catch it' task. So the pass was not missed: steerrecur has no notion of a concern the pass already acted on, and a concern is by design acted on only at its third saying, so every unlinked concern that reaches 3 steers gets a false meta-task beside the real FIX. Reading 2 (ruled out): the repeat pass failed to act (as in T-8874, where batch closes wrote task_done_in and repeated() read only task_done): here a repeat event with the capture exists, so repeated() worked; changing repeated() or UNLINKED_N would add a new mechanism beside the fix and does not remove the false positive.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a concern said 3 times in a week that the repeat pass already acted on (a repeat event with since at its newest steer) files no steer-recur task, while the same concern with no repeat event still files one — verify with `python3 plugin/tests/run.py test_steer_recur -k ActedConcern`
- [ ] a concern acted on and then said 3 more times after the act files one steer-recur task, and the existing steer-recur tests still pass — verify with `python3 plugin/tests/run.py test_steer_recur`
## Non-goals
## Approach (options → choice → why)
Option 1: in steerrecur.tick, count a concern group's steers only after the newest repeat event the concerns pass wrote for that concern (its since stamp), the same way the group already counts only steers after its last filing (_filed_at); likely outcome: a concern the pass acted on files no meta-task until 3 more avoidable steers follow the act, and a concern the pass never acted on (a real miss like T-8874) still files; small change in steerrecur.py plus tests. Option 2: use-what-exists: call concerns.repeated() in tick and skip a concern the pass still has pending; likely outcome: covers the ordering where steerrecur runs before act, but the pass already runs first in cmd_steers and a handled concern is not in repeated(), so alone it does not stop this case. Option 3: do-less: raise MIN_ROWS for concerns to 4 so it files after the pass had a chance; fails if: a pass that really missed still files a saying late, and a concern said 3 times and acted on still files at the 4th saying with the act already in place. Option 4: drop the concern kind from steerrecur and rely on the repeat pass; fails if: a pass that silently fails (T-8874, T-9743 class) is then never noticed, losing the one check on that mechanism. Choice 1 (80%): it removes the false positive at its cause, keeps the real-miss signal, reuses the existing since-filter shape, and adds no new mechanism.
## Risks and rollback
Risk: a concern the pass acted on but whose steers still pile up is hidden until 3 more steers follow the act; mitigated by counting steers after the act, not ignoring the concern. A wrong since compare could hide a real miss: tests cover acted and not-acted. Rollback: git revert of the merge commit; steerrecur.py only.
## Execution prompt
## Steps
1. [ ] Test first in plugin/tests/test_steer_recur.py: add class ActedConcern(Concern) with tests (a) three steers of one concern plus a repeat event written with cn._write(p, {event: repeat, concern: kid, task, action: captured, trigger: said, since: newest steer at, ts}) files nothing from sr.tick; (b) the same three steers with no repeat event file one task; (c) the repeat event after the second steer and two more steers after it file nothing, three more file one. Run the class and see (a) and (c) red  <- CURRENT
2. [ ] Fix plugin/lib/sampo/steerrecur.py: add _acted_at(p, group) returning the newest since of the concerns ledger repeat events for that concern id (cn._events(p), empty string when none or when the group is a root), and in tick set the cut-off to max(_filed_at, _acted_at) so only steers newer than the pass's last act count; update the module docstring with one line naming the rule
3. [ ] Run python3 plugin/tests/run.py test_steer_recur and test_concerns_repeat, then the affected gate (sampo check --affected); log in the task that the cause was a pass that acted at the third saying followed by a meta-task for the same three steers
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T15:06:15Z created
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **The pass ran but didn't match the repeat (likeliest).** `sampo concerns act`, run from `sampo steers --tick`, did not recognise the three "just proceed, you have autonomy" thoughts between 2026-12-02T15:29 and 12-03T14:56 as concern K-99F06E said again. So it neither filed nor reopened a task. Th…
- **It matched but acted wrongly.** It saw the repeat but counted it as already covered: an open, parked or recently closed task linked to K-99F06E suppressed the reopen, or it reopened or folded into an unrelated task (T-10404 shows `via: fold`).
- **The pass never ran or never saw the input.** `steers --tick` was not scheduled, exited early, hit a cap or cooldown, or read a ledger or source that does not contain skipped thoughts. The listed "last firings" are `capture` events, which may not come from this pass at all.
- **The user wants only a diagnosis.** "Why did…" could ask for an explanation, but the CONTEXT line "the fix is to that mechanism" implies diagnosis plus a repair.
Approaches:
- **Replay first, then fix the gate that dropped it.** Run the `concerns act` logic read-only against the K-99F06E record and ledger as of 12-03T14:56. Find which condition returned "no action" in `plugin/lib/sampo/` (the concerns module, called from `cli.py`), and change only that condition.
- **Fix the recurrence signal.** If "again" is derived only from explicit concern mentions or captures, make the existing pass also count steer-meter hits attributed to K-99F06E since its last task closed or its last `act`.
- **Fix suppression by task state.** If a linked task blocks action, treat a repeat dated after that task's done or landed time as grounds to reopen it. An open but stalled task should receive the new evidence and be raised, not silently skipped.
- **Fix the trigger.** If the evidence shows `--tick` skipped or aborted before `act` (ordering, throttle, swallowed exception, wrong repo root or worktree), repair that call path in the `steers` command and have it record why it did not act.
Failure modes:
- **Wrong firings taken as evidence.** T-10393, T-10404 and T-10405 are generic `capture` rows of source `discovered`. Treating them as outputs of `concerns act` gives a false "it acted on the wrong thing". Confirm the writer of each, and whether any carries K-99F06E.
- **Wrong identity or window.** The three skipped thoughts are paraphrases of one standing-authority concern. A fix keyed on exact text or on one thought's wording still misses them. A threshold or watermark that advances on every tick, even without action, or that compares ISO week and timestamps wr…
- **Over-firing after the fix.** Without idempotence per steer (a high-water mark on K-99F06E), every tick reopens or refiles the same task, including for historical steers or for concerns deliberately dismissed or declined.
- **Fix proven only on a synthetic fixture.** The real record's shape (status, linked task, last-said timestamp, the `fold` path, archived tasks in `.sampo/archive/`) may differ from the fixture. Replaying the real K-99F06E data must show the pass now acting. A new watcher beside `concerns act` would…
## Dissent
- [ ] rival reading: **The pass ran but didn't match the repeat (likeliest).** `sampo concerns act`, run from `sampo steers --tick`, did not recognise the three "just proceed, you have autonomy" thoughts between 2026-12-02T15:29 and 12-03T14:56 as concern K-99F06E said again. So it neither filed nor reopened a task. Th…
- [ ] rival reading: **It matched but acted wrongly.** It saw the repeat but counted it as already covered: an open, parked or recently closed task linked to K-99F06E suppressed the reopen, or it reopened or folded into an unrelated task (T-10404 shows `via: fold`).
- [ ] rival reading: **The pass never ran or never saw the input.** `steers --tick` was not scheduled, exited early, hit a cap or cooldown, or read a ledger or source that does not contain skipped thoughts. The listed "last firings" are `capture` events, which may not come from this pass at all.
- [ ] rival reading: **The user wants only a diagnosis.** "Why did…" could ask for an explanation, but the CONTEXT line "the fix is to that mechanism" implies diagnosis plus a repair.
- [ ] rival approach: **Replay first, then fix the gate that dropped it.** Run the `concerns act` logic read-only against the K-99F06E record and ledger as of 12-03T14:56. Find which condition returned "no action" in `plugin/lib/sampo/` (the concerns module, called from `cli.py`), and change only that condition.
- [ ] rival approach: **Fix the recurrence signal.** If "again" is derived only from explicit concern mentions or captures, make the existing pass also count steer-meter hits attributed to K-99F06E since its last task closed or its last `act`.
- [ ] rival approach: **Fix suppression by task state.** If a linked task blocks action, treat a repeat dated after that task's done or landed time as grounds to reopen it. An open but stalled task should receive the new evidence and be raised, not silently skipped.
- [ ] rival approach: **Fix the trigger.** If the evidence shows `--tick` skipped or aborted before `act` (ordering, throttle, swallowed exception, wrong repo root or worktree), repair that call path in the `steers` command and have it record why it did not act.
