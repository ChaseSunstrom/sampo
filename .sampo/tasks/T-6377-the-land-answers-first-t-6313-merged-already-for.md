---
id: T-6377
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T10:36:17Z
updated: 2026-11-26T01:50:54Z
asked: derived
inferred_deps: [T-6313]
inferred_why: T-6313: named in its request
batched_in: T-6743
---
# The land answers '--first T-6313: merged already' for a lane whose branch gained a…
## Raw request
> FIX: the land answers '--first T-6313: merged already' for a lane whose branch gained a commit after its landed merge (a8e742ccd on T-6313's branch, accepted at 10:15Z), so a post-landing fix on the same lane never lands and nothing says so. A lane with commits beyond its landed tip must train again (or the accept must refuse and say to open a follow-up task)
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
- 2026-11-25T10:36:17Z created
- 2026-11-26T01:50:54Z batched into T-6743
## Follow-ups captured
