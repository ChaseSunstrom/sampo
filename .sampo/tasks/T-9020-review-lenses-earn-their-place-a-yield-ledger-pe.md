---
id: T-9020
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T19:16:27Z
updated: 2026-11-30T19:21:52Z
asked: verbatim
---
# Review lenses earn their place: a yield ledger per lens, a same-family check, and review…
## Raw request
> FEATURE: Review lenses earn their place: a yield ledger per lens, a same-family check, and review of sub-steps as they are committed
> CONTEXT: The user, 2026-11-30: "super research/brainstorm how we can super improve the intelligence/quality of sampo, without increasing cost or reducing efficiency/performance, etc. to be way smarter than frontier models like opus and fable, with local models like [a 27B model on the LAN box], for example". Brainstorm T-8878 (research note brainstorm-20261130-intelligence): 444 ideas in 26 clusters, every cluster grounded in the code. A 27B model beats a frontier model only on narrow, checkable work, through verifiers, selection among samples, test-time compute spent where candidates disagree, and learning from the ledger; these tasks build those levers. Every task holds cost flat or lower and adds nothing to a train's or lane's critical path. Local models stay on shadow lanes and idle work under T-8197's duty cap until shadow parity and speed match.
> CONTEXT: Grounding: lanes.py delta re-review (about line 2851, T-6303); louhi.py (2286, 5106); lens yield exists only for brainstorm lenses (ideas.py 1228, 1260). Missing: (1) per review lens, tier and path class: how often its findings were real (kept by the judge and fixed) against dropped, and its cost; a lens that never pays on a class is skipped there and the skip is reported; (2) when the reviewer and the builder are the same model family, the review says so and the adversary lens moves to another family where one is available at equal or lower cost; (3) each committed sub-step is reviewed while the builder goes on, so findings arrive before the lane ends. Related: T-8905, T-8913, T-8918, T-6044.
> DONE-WHEN: lens yield is recorded and a lens that never pays on a class is skipped there :: python3 plugin/tests/run.py test_lanepilot -k lens_yield
> DONE-WHEN: a same-family review is flagged and its adversary lens moved :: python3 plugin/tests/run.py test_lanepilot -k same_family
> DONE-WHEN: a committed sub-step is reviewed before the lane ends :: python3 plugin/tests/run.py test_lanepilot -k substep_review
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
- 2026-11-30T19:21:52Z dropped: duplicate of the same slate filed at 18:41 as T-8991..T-8999 (which the decision log cites); this intake pass repeated it
## Follow-ups captured
