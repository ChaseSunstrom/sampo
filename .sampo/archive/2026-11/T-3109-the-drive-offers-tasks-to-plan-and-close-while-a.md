---
id: T-3109
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-05T03:07:29Z
updated: 2026-11-09T05:27:49Z
done_in: T-3129
---
# The drive offers tasks to plan and close while a merge chain waits for a quiet window,…
## Raw request
> the drive offers tasks to plan and close while a merge chain waits for a quiet window, so closes and suites starve the merge for hours (2026-11-05: 3 h); the drive should see a waiting merge (quiet-merge or lane merge pending) and say: let it land, plan only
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
- 2026-11-05T03:07:29Z created
- 2026-11-05T03:24:37Z batched into T-3129
- 2026-11-09T05:27:49Z done in T-3129 (batch)
## Follow-ups captured
