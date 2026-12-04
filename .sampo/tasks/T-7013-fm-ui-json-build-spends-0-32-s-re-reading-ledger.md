---
id: T-7013
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-26T23:36:57Z
updated: 2026-11-29T23:27:00Z
asked: derived
batched_in: T-8375
---
# fm ui --json build spends ~0.32 s re-reading ledger tails in ptier_hint/task_touches and…
## Raw request
> fm ui --json build spends ~0.32 s re-reading ledger tails in ptier_hint/task_touches and ~0.27 s in next_for/state_dict with ~49 git calls per build; cache them per ledger size/HEAD (T-5789's profile: stats were not the CPU)
> (a follow-up captured on T-5789)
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
- 2026-11-26T23:36:57Z created
- 2026-11-29T23:27:00Z batched into T-8375
## Follow-ups captured
