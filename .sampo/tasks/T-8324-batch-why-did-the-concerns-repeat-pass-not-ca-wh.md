---
id: T-8324
type: FIX
tier: L
status: blocked
priority: normal
scope: [plugin/lib/sampo/concerns.py, plugin/tests/test_concerns_repeat.py, plugin/tests/test_concerns.py]
depends_on: []
source: steer-recur
created: 2026-11-29T23:25:58Z
updated: 2026-12-03T12:51:36Z
asked: derived
batch: [T-6867, T-6962, T-7030, T-7141, T-7413, T-7462, T-7489, T-7673]
inferred_deps: [T-6149, T-6869, T-6961, T-7458, T-7665]
inferred_why: T-6149: named in its request; T-6869: named in its request; T-6961: named in its request; T-7458: named in its request; T-7665: named in its request
---
# Batch: Why did the concerns repeat pass not ca…; Why did the concerns repeat pass not ca…; Why did the concerns repeat …
## Raw request
> T-6867: Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-FE10E5 2026-W48: 3 avoidable steers of the concern K-FE10E5 between 2026-11-25T16:09:08Z and 2026-11-26T02:05:17Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-26T02:02:34Z capture T-6861 {"source": "discovered", "type": "FEATURE", "via": "fold"}; 2026-11-26T02:02:36Z capture T-6862 {"source": "discovered", "type": "FEATURE", "via": "fold"}; 2026-11-26T02:02:37Z capture T-6863 {"source": "discovered", "type": "FEATURE", "via": "fold"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: the standing instruction to finish unattended and efficiently implies preventing these inefficiencies, not just reporting them after the fa… | the assistant should have recognized that relying on manual reporting or passive logging was insufficient and proactively implemented the m… | The systemic failure to self-diagnose unknown unknowns was a core concern expressed in earlier messages that should have been addressed pro…
> CONTEXT: the fix is to that mechanism (why it did not act, or acted on the wrong thing), never a new one beside it.
> T-6962: Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-4B4CF7 2026-W48: 3 avoidable steers of the concern K-4B4CF7 between 2026-11-25T17:09:48Z and 2026-11-26T21:15:59Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-26T21:38:40Z capture T-6959 {"about": ["T-6305"], "source": "discovered", "type": "FIX", "via": "fold"}; 2026-11-26T21:38:42Z capture T-6960 {"about": ["T-6305"], "source": "discovered", "type": "FIX", "via": "fold"}; 2026-11-26T21:38:43Z capture T-6961 {"about": ["T-6305"], "source": "discovered", "type": "FIX", "via": "fold"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: The user's standing instruction is to provide full visibility and not sit idle or report partial status without details; I should have proa… | check the status of the other active lanes/agents before reporting a bottleneck | Provide a clear status summary of what is finished versus what is in progress instead of only detailing recent changes.
> CONTEXT: the fix is to that mechanism (why it did not act, or acted on the wrong thing), never a new one beside it.
> T-7030: Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-AE5BEC 2026-W48: 3 avoidable steers of the concern K-AE5BEC between 2026-11-25T15:59:14Z and 2026-11-26T22:36:04Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-27T00:01:33Z capture T-7024 {"deferred_from": "T-6869", "findings": 6, "source": "discovered"}; 2026-11-27T00:01:49Z capture T-7025 {"deferred_from": "T-6238", "findings": 5, "source": "discovered"}; 2026-11-27T00:06:23Z capture T-7028 {"deferred_from": "T-5365", "findings": 4, "source": "discovered"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: The standing instruction to finish unattended and the previous complaint about bottlenecks meant the assistant should have proactively expl… | provide the specific reason for the delay or a precise ETA without being asked | the delay in fixing was the user's primary pain point and should have been addressed immediately rather than just listing status
> CONTEXT: the fix is to that mechanism (why it did not act, or acted on the wrong thing), never a new one beside it.
> T-7141: Why did the concerns repeat pass not catch a concern said again and again? (4 steers in 7 days)
> CONTEXT: steer-recur K-C856E1 2026-W48: 4 avoidable steers of the concern K-C856E1 between 2026-11-26T15:32:03Z and 2026-11-27T04:09:36Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-27T04:38:41Z capture T-7136 {"source": "discovered", "type": "PERFORMANCE", "via": "fold"}; 2026-11-27T04:38:43Z capture T-7137 {"source": "discovered", "type": "FIX", "via": "fold"}; 2026-11-27T04:41:47Z capture T-7140 {"deferred_from": "T-7110", "findings": 4, "source": "discovered"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: The standing instruction 'Never sit idle on a long job' and 'Full autonomy' meant the agent should have proactively defined a fallback or f… | align the monitoring latency with the user's requirement for immediate reaction, not a 45-minute wait. | resolve the captured blockers immediately instead of waiting for permission or a nudge
> CONTEXT: the fix is to that mechanism (why it did not act, or acted on the wrong thing), never a new one beside it.
> T-7413: Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-F94E74 2026-W48: 3 avoidable steers of the concern K-F94E74 between 2026-11-26T23:55:35Z and 2026-11-27T16:57:38Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-27T17:27:13Z capture T-7410 {"about": ["T-7386", "T-7409"], "source": "discovered", "type": "FEATURE", "via": "fold"}; 2026-11-27T17:27:15Z capture T-7411 {"about": ["T-7148", "T-7339"], "source": "discovered", "type": "FIX", "via": "fold"}; 2026-11-27T17:27:21Z capture T-7412 {"about": ["T-6149", "T-6311"], "source": "discovered", "type": "FIX", "via": "fold"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: provide a status summary with counts and ETA alongside the update | proactively report the status of the planned tasks (T-7060/61) and the current watcher state, rather than staying silent. | Report the volume of completed tasks and the cost metrics proactively as part of the status update
> CONTEXT: the fix is to that mechanism (why it did not act, or acted on the wrong thing), never a new one beside it.
> T-7462: Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-0B4173 2026-W48: 3 avoidable steers of the concern K-0B4173 between 2026-11-26T01:53:39Z and 2026-11-27T17:49:52Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-27T20:09:52Z capture T-7458 {"from": "T-6925-review", "source": "discovered", "type": "FEATURE", "via": "fold"}; 2026-11-27T20:24:42Z capture T-7460 {"source": "discovered", "type": "FIX"}; 2026-11-27T20:24:47Z capture T-7461 {"about": ["T-5771"], "source": "discovered", "type": "CLEAN", "via": "fold"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: measure the land's actual progress and provide a concrete status or ETA rather than just saying it is normal | The 300+ second duration for the pilot command was just captured in the logs, so the assistant should have flagged the latency or explained… | proactively diagnose the land bottleneck and propose autonomous capture mechanisms immediately, as per the standing instruction to finish t…
> CONTEXT: the fix is to that mechanism (why it did not act, or acted on the wrong thing), never a new one beside it.
> T-7489: Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-9DCC60 2026-W48: 3 avoidable steers of the concern K-9DCC60 between 2026-11-26T00:17:58Z and 2026-11-27T20:25:14Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-27T21:26:21Z capture T-7484 {"about": ["T-1320"], "source": "discovered", "type": "FEATURE", "via": "fold"}; 2026-11-27T21:32:55Z capture T-7487 {"about": ["T-6524"], "source": "discovered", "type": "FIX"}; 2026-11-27T21:34:46Z capture T-7488 {"source": "discovered", "type": "FIX", "via": "fold"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: The user explicitly demanded fixing performance problems and ensuring no CPU issues in previous messages, so the assistant should have inve… | check system resource usage and test concurrency settings before declaring the work done | the user's standing concern is speed and high volume, so the assistant should have proactively diagnosed and reported on the low merge rate…
> CONTEXT: the fix is to that mechanism (why it did not act, or acted on the wrong thing), never a new one beside it.
> T-7673: Why did the concerns repeat pass not catch a concern said again and again? (4 steers in 7 days)
> CONTEXT: steer-recur K-8BB044 2026-W48: 4 avoidable steers of the concern K-8BB044 between 2026-11-26T00:17:55Z and 2026-11-28T03:49:59Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-28T10:34:48Z capture T-7669 {"source": "discovered", "type": "CLEAN", "via": "fold"}; 2026-11-28T10:41:10Z capture T-7670 {"about": ["T-7665"], "source": "discovered", "type": "PERFORMANCE", "via": "fold"}; 2026-11-28T10:41:40Z capture T-7672 {"about": ["T-7357", "T-2886"], "source": "discovered", "type": "FIX", "via": "fold"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: verify that the previous fixes actually resolved the slowness before declaring them in place or moving on | The assistant should have recognized that complex, high-reliability orchestration logic requires robust design (e.g., explicit return handl… | acknowledge that the promised fixes had not actually resolved the recurring issues and stop relying on the queue/land cycle as the solution.
> CONTEXT: the fix is to that mechanism (why it did not act, or acted on the wrong thing), never a new one beside it.
## Interpretation
Eight 'concerns repeat pass did not catch a concern said again' members (T-6867, T-6962, T-7030, T-7141, T-7413, T-7462, T-7489, T-7673), the same mechanism as T-6833: concerns.repeated() drops a concern with no linked task (the top filter) and skips one whose linked task is still open (the continue on any open linked task), so only a close, a remeasure or a refuted proof triggers act(). These 8 and the 6 of T-6833 are one fix: the duplicate of T-6833 should be merged into it or run after it, not built twice. Each member keeps its own criterion; the plan reuses T-6833's six criteria plus two for the repeats of T-7141 and T-7673 (4 steers in 7 days). Reading 2 (each member alone, its own concern and fix) is ruled out: the eight share one repeat function and one tick, so eight fixes would edit the same branches.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-6867: a concern said three times in a week with no linked task gets a linked FIX from the repeat pass — verify with `python3 plugin/tests/run.py test_concerns_repeat -k UnlinkedConcernActed`
- [ ] T-6962: a concern said again while its task is open is raised on that task, once per saying — verify with `python3 plugin/tests/run.py test_concerns_repeat -k OpenTaskRepeatRaised`
- [ ] T-7030: a repeat with a closed linked task is acted on at the next tick after the close — verify with `python3 plugin/tests/run.py test_concerns_repeat -k ClosedTaskRepeatNextTick`
- [ ] T-7141: a concern said four times in a week is acted on once per week, not once per saying — verify with `python3 plugin/tests/run.py test_concerns_repeat -k FourSayingsOneAction`
- [ ] T-7413: a repeat whose act() capture fails is not recorded as handled — verify with `python3 plugin/tests/run.py test_concerns_repeat -k FailedActRetried`
- [ ] T-7462: a repeat captured by act() files its own task through the --new path, not a fold — verify with `python3 plugin/tests/run.py test_concerns_repeat -k RepeatFilesOwnTask`
- [ ] T-7489: a tick that finds no steer-row change still acts on a saying the ledger recorded — verify with `python3 plugin/tests/run.py test_concerns -k TickSeesSayingWithoutRowChange`
- [ ] T-7673: a concern said four times in a week whose linked task was refuted by a proof is acted on as a proof repeat — verify with `python3 plugin/tests/run.py test_concerns_repeat -k RefutedProofRepeatActed`
## Non-goals
## Approach (options → choice → why)
1. Same fix as T-6833: widen repeated() for unlinked and open-task repeats, one repeat event per saying. Fails if: T-6833 is built first and this batch's criteria are then already green, which the builder must confirm by reading each member's concern id, not by assuming. Choice 1 (65%). 2. Merge T-8324 into T-6833 (one batch, one plan, one gate run). Does less: no second copy of the change. Likely outcome: fewer tasks, the same fix. Choice 2 (70%): the two batches name one mechanism, and the brief says the fix is to that mechanism. 3. Capture only (new FIX per concern). Fails if: each capture folds into an unrelated task, which the --new path (T-7564) already shows. 4. Reuse what exists: act() and its repeat event, as T-6833. Likely outcome: no new event kind; the existing handled dict stops re-acting. 5. Do nothing: keep both planned. Likely outcome: the same concern is said again each week. Choice 2 (70%): merge with T-6833.
## Risks and rollback
Same as T-6833: concerns.repeated feeds the tick on every steers --tick, so a looser filter can file duplicate FIX tasks each tick; the handled dict and the since guard must stay intact. Merging with T-6833 means one revert covers both. Rollback: git revert of the merge commit.
## Execution prompt
## Steps
1. [ ] Merge with T-6833: one failing test per criterion in test_concerns_repeat and test_concerns, as T-6833's steps  <- CURRENT
2. [ ] repeated() and act() in concerns.py carry the unlinked, open-task and refuted-proof branches, with one repeat event per saying
3. [ ] tick() in concerns.py acts on a ledger-recorded saying even with no steer-row change
4. [ ] Full gate and one fm-reviewer pass once at close
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:25:58Z created
- 2026-12-01T03:35:25Z set scope=['plugin/lib/sampo/concerns.py', 'plugin/tests/test_concerns_repeat.py', 'plugin/tests/test_concerns.py']
- 2026-12-03T12:51:36Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
