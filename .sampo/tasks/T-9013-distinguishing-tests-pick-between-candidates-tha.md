---
id: T-9013
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T19:16:27Z
updated: 2026-11-30T19:21:31Z
asked: verbatim
---
# Distinguishing tests pick between candidates that disagree; shadow parity by a…
## Raw request
> FEATURE: Distinguishing tests pick between candidates that disagree; shadow parity by a sequential test; sampling stops when candidates collapse; one select verb
> CONTEXT: The user, 2026-11-30: "super research/brainstorm how we can super improve the intelligence/quality of sampo, without increasing cost or reducing efficiency/performance, etc. to be way smarter than frontier models like opus and fable, with local models like [a 27B model on the LAN box], for example". Brainstorm T-8878 (research note brainstorm-20261130-intelligence): 444 ideas in 26 clusters, every cluster grounded in the code. A 27B model beats a frontier model only on narrow, checkable work, through verifiers, selection among samples, test-time compute spent where candidates disagree, and learning from the ledger; these tasks build those levers. Every task holds cost flat or lower and adds nothing to a train's or lane's critical path. Local models stay on shadow lanes and idle work under T-8197's duty cap until shadow parity and speed match.
> CONTEXT: Grounding: lanes.py _cross (about line 3848), _rank (3926) and pick (4111) cross-check candidates; vsearch.py; shadow.py judges parity with fixed MATCH_MIN and MATCH_RATE counts. Missing: (1) two candidates that both pass the criteria but behave differently get inputs written by a cheap model on which they disagree; both run, and the pick follows the output that matches the brief (a reviewer settles a tie); (2) shadow parity is decided by a sequential probability ratio test that stops as soon as the evidence decides, either way, instead of fixed counts; (3) sampling stops early when the candidates collapse to one behaviour (same diff, or same test outcomes); (4) `sampo select` ranks candidates for any harness (Claude Code, sampo code, headless). Build on T-6721 (local best-of-N with a hard verifier, planned) and T-4192; do not duplicate them.
> MUST: no extra model call when the candidates agree; the distinguishing step runs only on disagreement and has its own USD cap.
> DONE-WHEN: two passing candidates that differ get distinguishing inputs and the pick follows them :: python3 plugin/tests/run.py test_lanes -k distinguishing
> DONE-WHEN: shadow parity stops early on clear evidence either way :: python3 plugin/tests/run.py test_local_shadow -k sequential
> DONE-WHEN: candidates with the same behaviour stop further sampling :: python3 plugin/tests/run.py test_lanes -k collapse
> DONE-WHEN: sampo select ranks given candidates from the command line :: python3 plugin/tests/run.py test_cli -k select_verb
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
- 2026-11-30T19:21:31Z dropped: duplicate of the same slate filed at 18:41 as T-8991..T-8999 (which the decision log cites); this intake pass repeated it
## Follow-ups captured
