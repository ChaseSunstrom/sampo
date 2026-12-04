---
id: T-6381
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-25T10:43:48Z
updated: 2026-11-30T02:25:27Z
asked: derived
inferred_deps: [T-6313, T-6369]
inferred_why: T-6313: named in its request; T-6369: named in its request
done_in: T-6710
---
# Catch it earlier (T-6376): the pilot accepted T-6313 after a no-shell fix round without…
## Raw request
> T-6376 (T-6313 landed with the commit-subject check its own criterion refuses (test_audit OwnFilesOnly red on trunk): drop the check, trust a lane_landed record by git alone) wasn't caught before it shipped: the pilot accepted T-6313 after a no-shell fix round without running its criterion at the new tip (T-6369).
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
- 2026-11-25T10:43:48Z created
- 2026-11-26T01:50:37Z batched into T-6710
- 2026-11-30T02:25:27Z done in T-6710 (batch)
## Follow-ups captured
