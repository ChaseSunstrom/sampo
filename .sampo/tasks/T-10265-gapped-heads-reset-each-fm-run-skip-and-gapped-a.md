---
id: T-10265
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T00:30:50Z
updated: 2026-12-03T00:30:50Z
asked: derived
inferred_deps: [T-8272]
inferred_why: T-8272: named in its request
---
# Gapped heads reset each fm run: skip and gapped are per _run_pool call, so an unscoped…
## Raw request
> Gapped heads reset each fm run: skip and gapped are per _run_pool call, so an unscoped gapped head is retried at the next fm run at once, not after PLAN_RETRY (serve.py T-7148 path)
> (a follow-up captured on T-8272)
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
- 2026-12-03T00:30:50Z created
## Follow-ups captured
