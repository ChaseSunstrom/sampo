---
id: T-4009
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-08T22:00:07Z
updated: 2026-11-08T22:00:33Z
done_in: T-3989
---
# Catch it earlier: nothing read the recordings: the rename sweep grepped source files,…
## Raw request
> T-3989 (FIX: stale recordings go unflagged: demo/code-tui.mp4 (2026-10-20) and code-tui-tour.svg…) wasn't caught before it shipped: nothing read the recordings: the rename sweep grepped source files, and casts, SVGs and event logs were never scanned; doctor.check_recordings now does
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
- 2026-11-08T22:00:07Z created
- 2026-11-08T22:00:33Z done in T-3989: T-3989 landed the catch itself: doctor.check_recordings and test_recordings
## Follow-ups captured
