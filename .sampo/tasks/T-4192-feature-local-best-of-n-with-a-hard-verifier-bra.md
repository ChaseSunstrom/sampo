---
id: T-4192
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-11T06:13:58Z
updated: 2026-11-26T01:50:43Z
inferred_deps: [T-4168]
inferred_why: T-4168: named in its request
batched_in: T-6721
---
# FEATURE: local best-of-N with a hard verifier (brainstorm 2026-11-11, D; part of…
## Raw request
> FEATURE: local best-of-N with a hard verifier (brainstorm 2026-11-11, D; part of T-4168): an S/M task runs N times on local models in parallel lanes (this machine's GPU and the box), each attempt judged only by the task's criteria commands; the first green wins, the rest stop; frontier models only when all N fail, and the failure rows feed sampo code's scaffolds. Measure pass rate at N=1,3,5 on the same tasks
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
- 2026-11-11T06:13:58Z created
- 2026-11-26T01:50:43Z batched into T-6721
## Follow-ups captured
