---
id: T-7285
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-27T10:08:22Z
updated: 2026-11-29T23:26:49Z
asked: derived
batched_in: T-8366
---
# Catch it earlier (T-7284): 56bab48f6 went onto trunk after T-7148's merge without…
## Raw request
> T-7284 (Runner pool crashes on its next pass: T-7259's gapped bool overwrites T-7148's gapped dict in _run_pool) wasn't caught before it shipped: 56bab48f6 went onto trunk after T-7148's merge without test_serve run on the combined tree; PlanGate and PlanHeadsRun catch it in 20 s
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
- 2026-11-27T10:08:22Z created
- 2026-11-29T23:26:49Z batched into T-8366
## Follow-ups captured
