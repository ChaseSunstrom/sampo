---
id: T-7006
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-26T23:29:25Z
updated: 2026-11-29T23:26:58Z
asked: derived
inferred_deps: [T-6977]
inferred_why: T-6977: named in its request
batched_in: T-8373
---
# lanes.py never_started treats a builder stamp with no lane as dead after 1800 s, while…
## Raw request
> lanes.py never_started treats a builder stamp with no lane as dead after 1800 s, while T-6977's stale window is FM_BRIEF_STALE_H (6 h): two clocks for one question; derive both from one constant and document FM_BRIEF_STALE_H
> (a follow-up captured on T-6355)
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
- 2026-11-26T23:29:25Z created
- 2026-11-29T23:26:58Z batched into T-8373
## Follow-ups captured
