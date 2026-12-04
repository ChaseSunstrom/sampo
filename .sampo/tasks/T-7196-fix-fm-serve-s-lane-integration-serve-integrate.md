---
id: T-7196
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/serve.py]
depends_on: []
source: discovered
created: 2026-11-27T06:30:10Z
updated: 2026-11-29T23:27:18Z
asked: derived
batched_in: T-8389
---
# FIX: fm serve's lane integration (serve._integrate_lane) fast-forwards trunk with git…
## Raw request
> FIX: fm serve's lane integration (serve._integrate_lane) fast-forwards trunk with git merge --ff-only and runs no hook smoke, so a lane whose hook fails the smoke can land through fm serve; run train._hook_smoke on the tip before the fast-forward, refuse with the smoke failure, keep the lane. A test in test_train_hooksmoke pins that it is not refused today (test_a_lane_integrated_outside_the_train...) and must flip.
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
- 2026-11-27T06:30:10Z created
- 2026-11-29T23:27:18Z batched into T-8389
## Follow-ups captured
