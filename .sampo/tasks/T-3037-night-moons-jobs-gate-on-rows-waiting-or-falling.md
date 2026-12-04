---
id: T-3037
type: FEATURE
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-04T23:52:31Z
updated: 2026-12-03T17:51:33Z
---
# Night Moons jobs gate on rows waiting or falling novelty, not the fixed 10,000 target:…
## Raw request
> Night Moons jobs gate on rows waiting or falling novelty, not the fixed 10,000 target: today's store (10,007) keeps both zero-dollar Moons night jobs off (gen-4 critique, self-triggering)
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
- 2026-11-04T23:52:31Z created
- 2026-12-03T17:51:33Z dropped: done on trunk: plugin/lib/sampo/moonscale.py night_ready (7fd70ad0ef T-2916, 53d75b0e43 T-3046) funnels while rows wait and grows on kept survivors under TARGET, not stored-row count
## Follow-ups captured
