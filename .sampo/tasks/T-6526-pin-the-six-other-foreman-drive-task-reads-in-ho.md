---
id: T-6526
type: SECURITY
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-25T20:20:07Z
updated: 2026-11-30T05:33:33Z
asked: derived
done_in: T-8319
---
# Pin the six other FOREMAN_DRIVE_TASK reads in hooks.py (~1266, 2162, 6267, 6638, 7960,…
## Raw request
> SECURITY: pin the six other FOREMAN_DRIVE_TASK reads in hooks.py (~1266, 2162, 6267, 6638, 7960, 8008: dialog, queue and stop-hook skips) to the pilot marker (c.headless_pilot + headless_lane), like T-6521's _drive_lane_brief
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
- 2026-11-25T20:20:07Z created
- 2026-11-25T20:31:35Z also close T-6521's known residual: a headless builder that cd's into a done lane and sets the pilot marker itself passes _drive_lane_brief; needs a pilot-issued token or a fix window recorded by the pilot (FOREMAN_PILOT_* are already guarded in Bash command text, scripts are not)
- 2026-11-25T20:31:36Z set priority=urgent
- 2026-11-29T23:25:52Z batched into T-8319
- 2026-11-30T05:33:33Z done in T-8319 (batch)
## Follow-ups captured
