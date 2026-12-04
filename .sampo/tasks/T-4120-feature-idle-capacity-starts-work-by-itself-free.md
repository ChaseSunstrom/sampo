---
id: T-4120
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-10T14:40:18Z
updated: 2026-12-01T07:16:50Z
inferred_deps: [T-4115]
inferred_why: T-4115: named in its request
done_in: T-6713
---
# FEATURE: idle capacity starts work by itself: free builder slots plus ready tasks for…
## Raw request
> FEATURE: idle capacity starts work by itself: free builder slots plus ready tasks for more than 10 minutes starts a lane (under the load gate), and a land queue with finished lanes and no running land starts one CONTEXT: steer audit T-4115 (2026-11-10; research steer-audit-2026-11-10): 134 steers in 262 messages, 68% repeat an earlier one; the prompt-side detectors match 17% of steers; root R1: 13 steers, 11 repeats; nothing compares free slots with ready work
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
- 2026-11-10T14:40:18Z created
- 2026-11-26T01:50:39Z batched into T-6713
- 2026-12-01T07:16:50Z done in T-6713 (batch)
## Follow-ups captured
