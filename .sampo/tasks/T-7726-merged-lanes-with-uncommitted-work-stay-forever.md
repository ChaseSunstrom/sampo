---
id: T-7726
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-28T17:14:08Z
updated: 2026-11-29T23:24:55Z
asked: derived
inferred_deps: [T-7298, T-7299]
inferred_why: T-7298: named in its request; T-7299: named in its request
group: lane cleanup and hand-close leftovers
batched_in: T-8268
---
# Merged lanes with uncommitted work stay forever (T-4240 T-4543 T-4575 T-5732 T-5906…
## Raw request
> Merged lanes with uncommitted work stay forever (T-4240 T-4543 T-4575 T-5732 T-5906 T-6698, 12 of 80 hand-close lines on 2026-11-28): the land should save the uncommitted diff as a patch on a follow-up task (as T-7298/T-7299 were filed by hand), then remove the lane, so no lane waits on a hand chore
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
- 2026-11-28T17:14:08Z created
- 2026-11-29T23:24:55Z batched into T-8268
## Follow-ups captured
