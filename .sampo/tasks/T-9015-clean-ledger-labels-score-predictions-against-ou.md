---
id: T-9015
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T19:16:27Z
updated: 2026-11-30T19:21:40Z
asked: verbatim
---
# Clean ledger labels, score predictions against outcomes, and rank recall by what…
## Raw request
> FEATURE: Clean ledger labels, score predictions against outcomes, and rank recall by what builders used
> CONTEXT: The user, 2026-11-30: "super research/brainstorm how we can super improve the intelligence/quality of sampo, without increasing cost or reducing efficiency/performance, etc. to be way smarter than frontier models like opus and fable, with local models like [a 27B model on the LAN box], for example". Brainstorm T-8878 (research note brainstorm-20261130-intelligence): 444 ideas in 26 clusters, every cluster grounded in the code. A 27B model beats a frontier model only on narrow, checkable work, through verifiers, selection among samples, test-time compute spent where candidates disagree, and learning from the ledger; these tasks build those levers. Every task holds cost flat or lower and adds nothing to a train's or lane's critical path. Local models stay on shadow lanes and idle work under T-8197's duty cap until shadow parity and speed match.
> CONTEXT: Grounding: verifier.py's labelled rows mix bench, exam and test-fixture closes with real ones; outcomes.py (about line 1161) and cli.py's outcomes.predict (5904) predict, but nothing scores the predicted fix-round count against the real one; recall.py (230, 307) ranks by a 180-day half-life with no use signal; friction.py (779); lessons carry no confidence. Missing: (1) every ledger row carries its source, and bench, exam and fixture rows never train or score the verifier or outcomes models; (2) each lane logs its predicted fix rounds beside the actual, and a report shows the error by tier; (3) each recalled item in a brief carries an id, the close records which ids the builder cited or used, and recall ranks by use as well as age; (4) a lesson's confidence rises when a lane that applied it passes first time and falls when it does not. Related: T-3761 (semantic retrieval), T-8917 (compound learnings), T-8895 and T-8896 (predicted cost and first-pass order).
> DONE-WHEN: bench, exam and fixture rows are left out of the verifier's training rows :: python3 plugin/tests/run.py test_verifier -k label_source
> DONE-WHEN: a lane's predicted and actual fix rounds are logged and the error reported :: python3 plugin/tests/run.py test_outcomes -k fix_round_prediction
> DONE-WHEN: recall ranks an item the builders used above an equally old unused one :: python3 plugin/tests/run.py test_recall -k used_items
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-30T19:16:27Z created
- 2026-11-30T19:21:40Z dropped: duplicate of the same slate filed at 18:41 as T-8991..T-8999 (which the decision log cites); this intake pass repeated it
## Follow-ups captured
