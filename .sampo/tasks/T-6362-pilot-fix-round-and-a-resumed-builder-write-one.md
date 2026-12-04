---
id: T-6362
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T09:46:16Z
updated: 2026-11-26T01:50:12Z
asked: derived
inferred_deps: [T-6313]
inferred_why: T-6313: named in its request
batched_in: T-6663
---
# Pilot fix round and a resumed builder write one lane at once (seen on T-6313: the…
## Raw request
> Pilot fix round and a resumed builder write one lane at once (seen on T-6313: the pilot's fixer committed d9c7e5696 while the resumed builder worked, re-adding commit-subject matching the lead's steer had ruled out; the builder's edit was then refused by the fixer's lease). Fix for every lane: a pilot fix round skips when the lane has a live builder or another session's lease on its files; the fixer's brief carries the task's logged steers and non-goals so it never re-adds what a steer removed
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
- 2026-11-25T09:46:16Z created
- 2026-11-26T01:50:12Z batched into T-6663
## Follow-ups captured
