---
id: T-7394
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-27T16:03:39Z
updated: 2026-11-29T23:27:30Z
asked: derived
inferred_deps: [T-3971]
inferred_why: T-3971: named in its request
batched_in: T-8399
---
# Uplift close and retry race: check, bench and append are not under one lock, so two…
## Raw request
> uplift close and retry race: check, bench and append are not under one lock, so two closes of one generation can both bench (cost); take a non-blocking store lock around the check and append (T-3971 review, edge)
> (a follow-up captured on T-3971)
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
- 2026-11-27T16:03:39Z created
- 2026-11-29T23:27:30Z batched into T-8399
## Follow-ups captured
