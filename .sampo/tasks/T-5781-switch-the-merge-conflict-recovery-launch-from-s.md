---
id: T-5781
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-22T09:01:20Z
updated: 2026-12-03T17:57:05Z
---
# Switch the merge-conflict recovery launch from sampo:fm-builder to sampo:fm-resolver…
## Raw request
> Switch the merge-conflict recovery launch from sampo:fm-builder to sampo:fm-resolver once the agent type is loaded in running sessions: resume removes the conflicted lane, which fm-resolver does not expect, so recover's brief and resume need a resolver path that keeps the lane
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
- 2026-11-22T09:01:20Z created
- 2026-12-03T17:57:05Z dropped: done on trunk: pilotsig.py:576 launches sampo:fm-resolver for a parked merge conflict, keeping the lane (headless resolver, T-5766)
## Follow-ups captured
