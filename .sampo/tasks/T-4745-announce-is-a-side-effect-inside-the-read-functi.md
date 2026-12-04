---
id: T-4745
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-15T20:06:34Z
updated: 2026-11-30T02:10:32Z
done_in: T-6601
---
# - `announce` is a side effect inside the read function `core.state_dict`, so reading…
## Raw request
> - `announce` is a side effect inside the read function `core.state_dict`, so reading state can send a notification
> (noticed by an agent; research T-4742-review)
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
- 2026-11-15T20:06:34Z created
- 2026-11-26T01:49:26Z batched into T-6601
- 2026-11-30T02:10:32Z done in T-6601 (batch)
## Follow-ups captured
