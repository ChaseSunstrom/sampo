---
id: T-4722
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-15T15:11:49Z
updated: 2026-12-03T08:33:06Z
---
# Post-merge records that stay pending have no recovery: only pm_spawn starts a runner, so…
## Raw request
> Post-merge records that stay pending have no recovery: only pm_spawn starts a runner, so a land killed between writing its records and starting the verify leaves merged work unverified with no visible sign, and a young pending record holds off the sentinel's full run (found by T-4718's review). Wanted: a periodic sweep (the drive tick or sampo doctor) that starts a runner for a pending record older than a bound with no live runner, and a doctor line naming such records.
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
- 2026-11-15T15:11:49Z created
- 2026-12-03T08:33:06Z dropped: done on trunk: T-5791 lanes.pm_ensure (lanes.py:10364) respawns a verify runner for a pending record older than PM_STALE_S with no live runner
## Follow-ups captured
