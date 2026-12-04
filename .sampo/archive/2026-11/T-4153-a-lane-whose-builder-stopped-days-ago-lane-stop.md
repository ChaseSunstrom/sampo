---
id: T-4153
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T05:00:35Z
updated: 2026-11-11T07:32:12Z
done_in: T-4175
---
# A lane whose builder stopped days ago (lane_stop set, no agent) still counts as a…
## Raw request
> FIX: a lane whose builder stopped days ago (lane_stop set, no agent) still counts as a builder out: it fills lane max and voids the first-lane exemption of the load gate (T-3811 stopped 2026-11-09 and T-3906 2026-11-08 held 2 of 3 slots on 2026-11-10, so no brief was issued at load 36)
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
- 2026-11-11T05:00:35Z created
- 2026-11-11T05:27:49Z batched into T-4175
- 2026-11-11T07:32:12Z done in T-4175 (batch)
## Follow-ups captured
