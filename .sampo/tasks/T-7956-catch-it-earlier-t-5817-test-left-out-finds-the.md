---
id: T-7956
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-29T08:39:51Z
updated: 2026-11-29T23:26:49Z
asked: derived
batched_in: T-8366
---
# Catch it earlier (T-5817): test_left_out finds the silent cut in 3 s, but only at the…
## Raw request
> T-5817 (Builders run the cheap repo-shape scans before reporting; live accepts never reach a train with a silent cut) wasn't caught before it shipped: test_left_out finds the silent cut in 3 s, but only at the train: live mode runs no accept check (T-5447); the builder contract now runs it before the report, pinned by ContractShape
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
- 2026-11-29T08:39:51Z created
- 2026-11-29T23:26:49Z batched into T-8366
## Follow-ups captured
