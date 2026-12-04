---
id: T-7404
type: PERFORMANCE
tier: M
status: dropped
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-27T16:49:20Z
updated: 2026-12-03T17:28:20Z
asked: derived
---
# Post-merge verify runs records oldest first (pm_records dict order): after 4 h it is at…
## Raw request
> PERF!: post-merge verify runs records oldest first (pm_records dict order): after 4 h it is at record 684 of 1111 (T-3843) with 427 pending behind it, so trunk reds like T-7403 (24 tests) are seen hours to days late and every close meanwhile is refused or waived. Verify the trunk tip's merge first; a green tip settles all pending ancestors at once, a red tip bisects back over the pending merges to the culprit (log2 runs, not N); measure pending count and detection delay before/after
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
- 2026-11-27T16:49:20Z created
- 2026-12-03T17:28:20Z dropped: done on trunk: lanes.py pm_run probes the pending tip first (head probe, T-3800/T-5936; _pm_cover settles all pending ancestors on green, _pm_first_red bisects on red)
## Follow-ups captured
