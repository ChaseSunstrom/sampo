---
id: T-3705
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T19:33:33Z
updated: 2026-11-28T18:44:20Z
done_in: T-6681
---
# Train smart blame (T-3602) blamed T-3659 for test_live.Snapshot because the failure…
## Raw request
> Train smart blame (T-3602) blamed T-3659 for test_live.Snapshot because the failure output names test_live.py, a file T-3659 changed, though T-3677 alone caused it (2026-11-07 13:29; T-3659 was left out wrongly): a name-based blame must be confirmed by running the failing test on base+lane before it leaves the lane out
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
- 2026-11-07T19:33:33Z created
- 2026-11-26T01:50:23Z batched into T-6681
- 2026-11-28T18:44:20Z done in T-6681 (batch)
## Follow-ups captured
