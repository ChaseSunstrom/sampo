---
id: T-9021
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T19:16:27Z
updated: 2026-11-30T19:21:55Z
asked: verbatim
---
# Trains batch coupled lanes together, and every lane writes a heartbeat doctor and…
## Raw request
> FEATURE: Trains batch coupled lanes together, and every lane writes a heartbeat doctor and recover read
> CONTEXT: The user, 2026-11-30: "super research/brainstorm how we can super improve the intelligence/quality of sampo, without increasing cost or reducing efficiency/performance, etc. to be way smarter than frontier models like opus and fable, with local models like [a 27B model on the LAN box], for example". Brainstorm T-8878 (research note brainstorm-20261130-intelligence): 444 ideas in 26 clusters, every cluster grounded in the code. A 27B model beats a frontier model only on narrow, checkable work, through verifiers, selection among samples, test-time compute spent where candidates disagree, and learning from the ledger; these tasks build those levers. Every task holds cost flat or lower and adds nothing to a train's or lane's critical path. Local models stay on shadow lanes and idle work under T-8197's duty cap until shadow parity and speed match.
> CONTEXT: Grounding: foresight.py (about line 475) knows which files change together, but trains batch lanes without it and find joint reds afterwards (T-5806's peel bisects them); kickoff.py _predicted (248); doctor.py (2479) checks heartbeats for run and night only; recover.py (364, 894) and lanepilot.py (2221) find stuck lanes by indirect signs. Missing: (1) lanes whose files co-change go in the same train batch, or the later one waits for the earlier, so a conflict or a joint red is met once; (2) each lane's pilot writes a heartbeat (phase, last progress, pid), doctor names a lane silent for N minutes, and recover takes it up. Related: T-8882 (dormant lanes), T-8883 (runner fill), T-8885.
> MUST: the heartbeat is one small file write per phase change, never a process or poll on a hook path.
> DONE-WHEN: two coupled lanes go in the same train batch :: python3 plugin/tests/run.py test_lane_train -k coupling
> DONE-WHEN: a lane with a stale heartbeat is named by doctor and taken up by recover :: python3 plugin/tests/run.py test_doctor -k lane_heartbeat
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
- 2026-11-30T19:21:55Z dropped: duplicate of the same slate filed at 18:41 as T-8991..T-8999 (which the decision log cites); this intake pass repeated it
## Follow-ups captured
