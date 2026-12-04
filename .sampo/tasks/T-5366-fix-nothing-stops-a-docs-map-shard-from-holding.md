---
id: T-5366
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-19T13:46:15Z
updated: 2026-11-29T17:39:33Z
done_in: T-6676
---
# FIX: nothing stops a docs/map shard from holding two entries for one module (files-lib-3…
## Raw request
> FIX: nothing stops a docs/map shard from holding two entries for one module (files-lib-3 had two fmpanels and two fmreadme entries, files-lib-4 two fmselfcheck, files-lib-6 two train map union lines; the older ones stale). Add a doc test that flags a repeated backticked fmX key per shard with both line numbers, and merge or delete the existing pairs (found by the T-5361 review, 2026-11-19)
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
- 2026-11-19T13:46:15Z created
- 2026-11-26T01:50:20Z batched into T-6676
- 2026-11-29T17:39:33Z done in T-6676 (batch)
## Follow-ups captured
