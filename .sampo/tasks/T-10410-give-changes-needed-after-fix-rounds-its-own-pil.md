---
id: T-10410
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T15:37:33Z
updated: 2026-12-03T15:37:59Z
asked: derived
---
# Give 'changes needed after fix rounds' its own pilot outcome so it stops counting as an exception and tombstoning lanes
## Raw request
> Give 'changes needed after fix rounds' its own pilot outcome so it stops counting as an exception and tombstoning lanes
## Interpretation
Reading 1 (chosen): _hand_back's 'changes needed after fix rounds' verdict gets its own pilot outcome changes_pending that never counts toward the 3-try exception cap, enqueues one resume per tip with an owner field, and an ownerless hold becomes blocked with the findings; the sweep path also writes pilot_done. Reading 2 (ruled out): only raise the exception cap or silence the 'not asked again' announcement, because the verdict stays mislabelled, 69 lanes keep sitting with no actor, and the real reason stays hidden.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A changes-needed verdict after fix rounds records outcome changes_pending, creates exactly one resume per tip with an owner field, and never spends the exception try budget; the hold line names the real reason — verify with `python3 plugin/tests/run.py test_lanepilot -k ChangesPending`
- [ ] A hold with no live owner becomes blocked carrying the findings, and a sweep-path run writes its pilot_done row — verify with `python3 plugin/tests/run.py test_pilotsig -k ChangesPending`
## Non-goals
## Approach (options → choice → why)
Option 1: new outcome changes_pending emitted by _hand_back on the asked path, pilotsig records it without exception_tries and lanes enqueues one resume per tip with an owner field. likely outcome: exception counts drop to real crashes, lanes get an actor. Option 2: use-what-exists: reuse the existing 'changes' outcome plus the changes_asked mark that _hand_back already sets, and only stop pilotsig counting those rows as exception tries. likely outcome: cap fixed but no owner and no resume, lanes still sit. Option 3: do-less: raise the exception cap. fails if: the verdict still reads as an exception and lanes still go unowned. Option 4: reclassify at read time in the watchdog and repeat detector only. fails if: the ledger rows stay wrong and the cap still tombstones lanes. Choice 1 (70%): fixes the cause at the source and gives each held lane an owner; option 2's counting change is part of it.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write failing ChangesPending tests in plugin/tests/test_lanepilot.py and test_pilotsig.py: outcome changes_pending not exception, one resume per tip, no exception tries counted, sweep path writes pilot_done  <- CURRENT
2. [ ] In lanepilot._hand_back return changes_pending for the asked path (exception stays for crashes, guard refusals, escalations); pilotsig records it with an owner field and no exception_tries; sweep path writes pilot_done
3. [ ] In lanes.py enqueue exactly one resume per tip for changes_pending and make an ownerless hold blocked with the findings; run test_lanepilot, test_pilotsig, test_lanes
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k ChangesPending` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k ChangesPending [ran] [world c30dcdb9a4] (2026-12-03T15:37:59Z)
- (ac 2) `python3 plugin/tests/run.py test_pilotsig -k ChangesPending` → ✗ exit 1 · run.py: no test matches test_pilotsig with -k ChangesPending [ran] [world c30dcdb9a4] (2026-12-03T15:37:59Z)
## Log
- 2026-12-03T15:37:33Z created
## Follow-ups captured
