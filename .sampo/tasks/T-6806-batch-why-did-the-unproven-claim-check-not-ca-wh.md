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
inferred_deps: [T-5501, T-6419]
---
# Batch: Why did the unproven-claim check not ca…; Why did the concerns repeat pass not ca…; Why did the concerns repeat …
## Raw request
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
