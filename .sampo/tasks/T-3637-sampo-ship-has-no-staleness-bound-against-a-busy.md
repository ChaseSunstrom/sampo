---
id: T-3637
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T09:48:12Z
updated: 2026-11-29T17:39:33Z
done_in: T-6676
---
# Sampo ship has no staleness bound against a busy merge pipeline: ship_loop shipped only…
## Raw request
> FIX: sampo ship has no staleness bound against a busy merge pipeline: ship_loop shipped only when no train/close ran, and with back-to-back trains nothing shipped 23:37 -> 03:47 (24 landed lanes). Make the drive/self-check name 'unshipped for over 60 min while trains run' and ship beside a train (a ship tests a fixed sha in its own tree), or have the train runner ship every N trains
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
- 2026-11-07T09:48:12Z created
- 2026-11-26T01:50:20Z batched into T-6676
- 2026-11-29T17:39:33Z done in T-6676 (batch)
## Follow-ups captured
