---
id: T-9019
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T19:16:27Z
updated: 2026-11-30T19:21:50Z
asked: verbatim
---
# Exams flag contamination and report a cost-versus-pass front with always-valid intervals
## Raw request
> FEATURE: Exams flag contamination and report a cost-versus-pass front with always-valid intervals
> CONTEXT: The user, 2026-11-30: "super research/brainstorm how we can super improve the intelligence/quality of sampo, without increasing cost or reducing efficiency/performance, etc. to be way smarter than frontier models like opus and fable, with local models like [a 27B model on the LAN box], for example". Brainstorm T-8878 (research note brainstorm-20261130-intelligence): 444 ideas in 26 clusters, every cluster grounded in the code. A 27B model beats a frontier model only on narrow, checkable work, through verifiers, selection among samples, test-time compute spent where candidates disagree, and learning from the ledger; these tasks build those levers. Every task holds cost flat or lower and adds nothing to a train's or lane's critical path. Local models stay on shadow lanes and idle work under T-8197's duty cap until shadow parity and speed match.
> CONTEXT: Grounding: bench.py (about lines 1013, 1052, 1291), louhi.py (502, 790) and outcomes.py (179-230) score runs, but nothing checks whether an exam task's answer is reachable from recall, lessons or briefs the model sees; no scorecard shows the cost-versus-pass-rate front per role and setting; intervals assume a fixed sample size although runs are watched as they come in. Missing: (1) an exam task whose fix (or a near copy) appears in what the model is given is flagged and scored apart; (2) the scorecard draws the Pareto front of cost versus pass rate per role; (3) pass rates carry confidence sequences, so stopping a run early stays honest. This changes scoring code only: no Claude-model benchmark runs come from it (the user's rule).
> DONE-WHEN: an exam task whose fix appears in recall is flagged and scored apart :: python3 plugin/tests/run.py test_exam -k contamination
> DONE-WHEN: the scorecard lists the cost-versus-pass front :: python3 plugin/tests/run.py test_bench -k pareto
> DONE-WHEN: pass-rate intervals stay valid under early stopping :: python3 plugin/tests/run.py test_bench -k always_valid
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
- 2026-11-30T19:21:50Z dropped: duplicate of the same slate filed at 18:41 as T-8991..T-8999 (which the decision log cites); this intake pass repeated it
## Follow-ups captured
