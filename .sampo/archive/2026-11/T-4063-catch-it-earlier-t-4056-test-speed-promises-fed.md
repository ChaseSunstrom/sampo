---
id: T-4063
type: FEATURE
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-09T09:55:48Z
updated: 2026-11-09T09:59:04Z
---
# Catch it earlier (T-4056): test_speed_promises fed hook_check run_bench rows with no…
## Raw request
> T-4056 (FIX: CI on main is red at 19ea58c (tests)) wasn't caught before it shipped: test_speed_promises fed hook_check run_bench rows with no pressure field, so the input it dropped never showed; the new Table test feeds one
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
- 2026-11-09T09:55:48Z created
- 2026-11-09T09:59:04Z dropped: duplicate: T-4056's catch landed with it (test_speed_promises.Table's pressure test)
## Follow-ups captured
