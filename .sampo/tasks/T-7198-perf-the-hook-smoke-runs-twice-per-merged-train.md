---
id: T-7198
type: PERFORMANCE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T06:37:50Z
updated: 2026-11-29T23:25:21Z
asked: derived
batched_in: T-8292
---
# PERF: the hook smoke runs twice per merged train on a Sampo tree (~0.3 s each,…
## Raw request
> PERF: the hook smoke runs twice per merged train on a Sampo tree (~0.3 s each, hooksmoke.run): skip the second run when the committed tree is unchanged since the first; wait for load before the smoke as the gate does; kill a hook's child process group on the smoke timeout (hooksmoke.py only kills the direct child).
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
- 2026-11-27T06:37:50Z created
- 2026-11-29T23:25:21Z batched into T-8292
## Follow-ups captured
