---
id: T-6669
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/marks.py, plugin/lib/sampo/pilotsig.py, plugin/tests/test_builder_mark.py, plugin/tests/test_pilotsig.py]
depends_on: []
source: discovered
created: 2026-11-26T01:50:16Z
updated: 2026-11-29T08:18:07Z
asked: derived
batch: [T-3615, T-6211]
planned_by: run-plan
plan_verify: [python3 -I -m pytest plugin/tests/test_builder_mark.py -q, python3 -I -m pytest plugin/tests/test_pilotsig.py -q]
---
# Batch: After T-3609, a builder mark retry can …; pilotsig.plan decides a conflict park i…
## Raw request
> T-3615: FIX: after T-3609, a builder mark retry can land out of order: a Stop mark waiting up to 3x5 s in cli.mutate can land after a resumed builder's Start cleared builder_returned, so a live builder reads as returned; and mutate saves and logs a builder_mark event even when mark changed nothing. In hooks.py _mark_builder's mark (~4863), skip when the brief is already in the wanted state, and order marks by a start/stop sequence or timestamp so a later Start wins (T-3609 review)
> T-6211: pilotsig.plan decides a conflict park is returned-and-quiet from the bare builder_returned string and the park time, ignoring lanes._builder_returned's relaunch check, so it can start a headless resolver in a relaunched builder's lane before the new agent clears the mark (T-5765 review, pilotsig.py:385-388)
## Interpretation
Reading 1: do T-3615, T-6211 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6669. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3615: After T-3609, a builder mark retry can land out of order: a Stop mark waiting up to 3x5 s in cli.mutate can land after a resumed builder's Start cleared builder_returned, so a live builder reads as returned; and mutate saves and logs a builder_mark event even when mark changed nothing. In hooks.py _mark_builder's mark (~4863), skip when the brief is already in the wanted state, and order marks by a start/stop sequence or timestamp so a later Start wins (T-3609 review) works — verify with `python3 plugin/tests/run.py test_hooks -k builder_mark_out_of_order`
- [ ] T-6211: pilotsig.plan decides a conflict park is returned-and-quiet from the bare builder_returned string and the park time, ignoring lanes._builder_returned's relaunch check, so it can start a headless resolver in a relaunched builder's lane before the new agent clears the mark (T-5765 review, pilotsig.py:385-388) works — verify with `python3 plugin/tests/run.py test_pilotsig -k conflict_park_relaunch`
## Non-goals
## Approach (options → choice → why)
1. use what exists: the relaunch check in lanes._builder_returned and the mark-state check already in hooks._mark_builder; fails if: pilotsig.plan still reads the bare builder_returned string, so a relaunched builder's lane can still get a headless resolver. 2. do less: fix only the no-op mark skip in T-3615 and leave pilotsig.plan for later; likely outcome: an out-of-order Stop can still land after a resumed Start, and the resolver race stays open. 3. do both: order marks by a start/stop sequence so a later Start wins, skip marks that change nothing, and have pilotsig.plan call lanes._builder_returned before it decides a conflict park is quiet; likely outcome: both races close, with the risk that a retry carrying no new sequence number is treated as stale. Choice 3 (70%): the two bugs read the same builder-returned state, so one ordered reading of that state fixes both, and the sequence number is the only new field.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-3615: After T-3609, a builder mark retry can land out of order: a Stop mark waiting up to 3x5…  <- CURRENT
2. [ ] T-6211: pilotsig.plan decides a conflict park is returned-and-quiet from the bare…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:50:16Z created
- 2026-11-27T15:12:55Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T15:13:10Z planning pass: scope plugin/lib/sampo/marks.py, plugin/lib/sampo/pilotsig.py, plugin/tests/test_builder_mark.py, plugin/tests/test_pilotsig.py
## Follow-ups captured
- [ ] FIX: test_pm_reopen AncestorExitCodes and test_train EveryPathToTrunkIsReviewed are red on HEAD: an --is-ancestor exit code read as a truth value (control.py:202, pilotsig.py:198) (f-7a476b44 discovered)
