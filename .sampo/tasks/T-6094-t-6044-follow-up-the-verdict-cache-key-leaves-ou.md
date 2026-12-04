---
id: T-6094
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T02:35:37Z
updated: 2026-11-30T05:47:06Z
asked: derived
batched_in: T-8620
---
# T-6044 follow-up: the verdict cache key leaves out the review context (touched callee…
## Raw request
> T-6044 follow-up: the verdict cache key leaves out the review context (touched callee bodies, threat model) that comes from trunk, so a cached ok survives a trunk change that alters what the unchanged lane diff calls; add the merge-base sha (or a hash of the context file) to the key for the adversary lens at least; and test an all-cache-hit ok review through sampo lane accept (prep stamps)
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
- 2026-11-23T02:35:37Z created
- 2026-11-30T05:47:06Z batched into T-8620
## Follow-ups captured
