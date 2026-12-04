---
id: T-8874
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: steer-recur
created: 2026-11-30T15:38:05Z
updated: 2026-12-03T08:30:07Z
asked: derived
trigger: steer-recur
trigger_key: 068d48ad4c246990
inferred_deps: [T-6710, T-8870, T-8871, T-8873]
inferred_why: T-6710: named in its request; T-8870: named in its request; T-8871: named in its request; T-8873: named in its request
---
# Why did the concerns repeat pass not catch a concern said again and again? (3 steers in…
## Raw request
> Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-0B61CE 2026-W49: 3 avoidable steers of the concern K-0B61CE between 2026-11-29T05:17:15Z and 2026-11-30T14:29:43Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-30T15:25:08Z capture T-8870 {"deferred_from": "T-5512", "findings": 3, "source": "discovered"}; 2026-11-30T15:27:15Z capture T-8871 {"deferred_from": "T-6838", "findings": 2, "source": "discovered"}; 2026-11-30T15:37:56Z capture T-8873 {"deferred_from": "T-6710", "findings": 7, "source": "discovered"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: The user explicitly stated in their previous message that they would be away and wanted the queue processed, so the scope should have been … | the user is asking about a specific stalled workflow (merging) which contradicts the 'full speed' claim, so the assistant should have check… | The user's standing instruction demands unattended completion without idle time, so the assistant should have been actively progressing or …
> CONTEXT: the fix is to that mechanism (why it did not act, or acted on the wrong thing), never a new one beside it.
## Interpretation
Reading 1 (chosen): concern K-0B61CE was said again at 2026-11-30T14:29Z after its linked task T-7865 closed at 10:56Z, yet the repeat pass did not act. Cause found on trunk: T-7865 was closed through batch T-8323, so the ledger holds a task_done_in event for it (host T-8323, reason batch) and no task_done; concerns.repeated() builds done_at from task_done events only (plugin/lib/sampo/concerns.py line 1249), so closed_at is None, no 'closed' trigger fires and the concern is skipped. Fix that mechanism. Reading 2 (ruled out): the 'open task' or 'unlinked' paths T-6833 already fixed, because T-7865 is status done and linked, so neither applies; and a new detector beside the pass, because the task says fix the existing mechanism.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a concern said again after its linked task was closed through a batch host (task_done_in event, no task_done) is returned by repeated() as a closed repeat and acted on once by act() — verify with `python3 plugin/tests/run.py test_concerns_repeat -k BatchClosedRepeat`
- [ ] the existing concerns repeat tests still pass — verify with `python3 plugin/tests/run.py test_concerns_repeat`
## Non-goals
## Approach (options → choice → why)
Option 1: in repeated(), read kinds task_done and task_done_in when building done_at, so a batch or host-closed member counts as closed at that time; likely outcome: the batch-closed repeat is acted on by the existing closed path (reopen or linked FIX), one-line change plus a test. Option 2: use-what-exists: blocked.py already names CLOSES = (task_done, task_done_in, task_drop); import or mirror a closes tuple from there instead of a literal; likely outcome: same fix, no second list to drift, but a cross-module import for two strings. Option 3: do-less: fall back to the brief's updated stamp when status is done and no event is found; fails if: a later edit to the done brief moves the stamp past the repeat and hides a real closed-before-said ordering. Option 4: log a task_done for every batch member at batch close; fails if: it rewrites ledger semantics that bigview, away and friction rely on (one task_done per host) and double-counts closes. Choice 1 (80%): smallest change on the one reader that is wrong, and task_done_in is already the ledger's close marker for members.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first: in plugin/tests/test_concerns_repeat.py add class BatchClosedRepeat(Repeat) with a helper that closes a linked task by setting status done and logging c.log_event(p, 'task_done_in', task=tid, data={'host': 'T-9999', 'reason': 'batch'}) at FOREMAN_NOW stamp(10); tests: chain(first_h=30, again_h=1) makes repeated() return one row with trigger 'closed' and task tid; act() returns one 'reopened'; a saying before the close is not a repeat; run it and see it red  <- CURRENT
2. [ ] Fix plugin/lib/sampo/concerns.py repeated(): build done_at from ledger_events kinds ('task_done', 'task_done_in') so the later close wins; update the docstring line on 'closed' to say a batch-closed member counts
3. [ ] Run python3 plugin/tests/run.py test_concerns_repeat and test_concerns; fix any fallout; add one line to the task log naming the cause (batch members close with task_done_in)
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-30T15:38:05Z created
## Follow-ups captured
