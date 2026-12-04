---
id: T-8699
type: FIX
tier: M
status: dropped
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-30T07:13:48Z
updated: 2026-12-03T08:08:56Z
asked: derived
---
# Main's tests workflow is red: test_tidy.Footprint (lane_worktrees bytes 90112 != 81920),…
## Raw request
> FIX: main's tests workflow is red: test_tidy.Footprint (lane_worktrees bytes 90112 != 81920), test_anergy.Anergy (reflex and Bash(git status *) rules), test_lanepilot_fix.ConfigParity (run 46364405147, 2026-11-30)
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
- 2026-11-30T07:13:48Z created
- 2026-12-03T08:08:56Z dropped: stale: test_tidy.Footprint (12 passed), test_anergy (11 passed) and test_lanepilot_fix.ConfigParity (6 passed) are green alone on trunk 6cb83238f2
## Follow-ups captured
