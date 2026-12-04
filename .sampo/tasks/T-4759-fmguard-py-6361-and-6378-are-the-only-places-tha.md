---
id: T-4759
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-15T21:52:37Z
updated: 2026-11-26T01:49:27Z
batched_in: T-6603
---
# fmguard.py:6361` and `:6378` are the only places that tell the agent `sampo rule add`…
## Raw request
> fmguard.py:6361` and `:6378` are the only places that tell the agent `sampo rule add` stays open. A catastrophic pattern added by an agent can only be removed by the user, and no test pins it
> (noticed by an agent; research T-4154-review2)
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
- 2026-11-15T21:52:37Z created
- 2026-11-26T01:49:27Z batched into T-6603
## Follow-ups captured
