---
id: T-5528
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-22T02:57:43Z
updated: 2026-11-27T07:40:47Z
done_in: T-6626
---
# Sampo lane brief's planned-enough refusal names one miss per call, so a plan takes…
## Raw request
> FIX: sampo lane brief's planned-enough refusal names one miss per call, so a plan takes several round trips: T-5518 on 2026-11-21 was refused for no do-less option, then no use-what-exists option, then option 2 without a failure mode (3 extra calls on one brief). The refusal lists every miss at once, and sampo task plan --file (T-5516) runs the same readiness check per task as it writes, reporting each task's misses before any brief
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
- 2026-11-22T02:57:43Z created
- 2026-11-26T01:49:45Z batched into T-6626
- 2026-11-27T07:40:47Z done in T-6626 (batch)
## Follow-ups captured
