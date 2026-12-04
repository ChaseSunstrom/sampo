---
id: T-9221
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-12-01T04:13:21Z
updated: 2026-12-03T18:06:02Z
asked: derived
---
# cli.py cmd_focus: a fleet claim taken before the project lock leaks when c.lock or…
## Raw request
> cli.py cmd_focus: a fleet claim taken before the project lock leaks when c.lock or need_brief raises before the focus is saved (T-3330 review, edge): the lease holds a task that never started for 30 min
> (a follow-up captured on T-3330)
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
- 2026-12-01T04:13:21Z created
- 2026-12-03T18:06:02Z dropped: done on trunk: cli.py cmd_focus try/finally releases the fleet claim when the locked pass fails (cli.py:6285, failed flag), pinned by test_fleet_focus test_a_failed_locked_focus_gives_the_claim_back
## Follow-ups captured
