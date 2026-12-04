---
id: T-6132
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T03:33:57Z
updated: 2026-11-23T03:33:57Z
asked: derived
---
# T-6032 follow-ups from review round 2: (1) a pending post-merge verify after a ship ends…
## Raw request
> T-6032 follow-ups from review round 2: (1) a pending post-merge verify after a ship ends it reruns only when a train starts the next verify; start it from the ship's end too; (2) _pm_settle swallows _PmEnded through except PolicyError silently; (3) any outside end of a verify is read as a ship preemption, narrow it to a recorded ask; (4) run.py _watch_end edge at 996-1008; LOWs: stale end marker for a dead holder, ship_yield docstring, a time.sleep(3) test
> (a follow-up captured on T-5093)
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
- 2026-11-23T03:33:57Z created
## Follow-ups captured
