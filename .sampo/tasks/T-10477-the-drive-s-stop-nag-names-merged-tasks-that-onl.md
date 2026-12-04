---
id: T-10477
type: FIX
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-12-03T17:37:10Z
updated: 2026-12-03T17:37:11Z
asked: derived
---
# The drive's Stop nag names merged tasks that only wait for a land's close, and repeats them every turn while a train runs
## Raw request
> The drive's Stop nag names merged tasks that only wait for a land's close, and repeats them every turn while a train runs
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] With a train or land running, the drive's Stop nag leaves out tasks whose lane tip is on trunk or in the running train, and names each merged-open task at most once per land — verify with `python3 plugin/tests/run.py test_hooks -k DriveMergedWait`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test-first in test_hooks (class DriveMergedWait): a merged-open task and a land running: the nag skips it; the same nag twice in one land: said once  <- CURRENT
2. [ ] Change the drive's Stop nag to skip merged-open tasks while a land or merge train holds the lock
3. [ ] Run test_hooks -k DriveMergedWait and test_hooks -k Drive
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T17:37:10Z created
## Follow-ups captured
