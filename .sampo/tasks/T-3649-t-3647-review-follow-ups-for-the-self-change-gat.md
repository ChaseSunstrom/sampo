---
id: T-3649
type: SECURITY
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T11:25:24Z
updated: 2026-11-07T11:25:24Z
---
# T-3647 review follow-ups for the self-change gate: (1) a train gates each lane against…
## Raw request
> SECURITY: T-3647 review follow-ups for the self-change gate: (1) a train gates each lane against the original base, never the integrated tree base+A+B; gate the integration tip once after build() or lane N on base+lanes 1..N-1 (train.py ~326/342); (2) approved() and self_change_refused are keyed on the lane sha only, so a yes for merge(B1,S) passes merge(B2,S) unjudged: key on the judged tree; (3) log self_gate_tip_fallback when merge-tree fails; tests for the ancestor branch, a failed merge-tree and approval after the base moves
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
- 2026-11-07T11:25:24Z created
## Follow-ups captured
