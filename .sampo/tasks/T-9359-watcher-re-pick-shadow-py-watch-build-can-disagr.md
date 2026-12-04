---
id: T-9359
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T09:17:23Z
updated: 2026-12-03T18:00:02Z
asked: derived
---
# Watcher re-pick (shadow.py _watch_build) can disagree with launch's pick; no reproducer…
## Raw request
> Watcher re-pick (shadow.py _watch_build) can disagree with launch's pick; no reproducer yet
> (a follow-up captured on T-7362)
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
- 2026-12-01T09:17:23Z created
- 2026-12-03T18:00:02Z dropped: done on trunk: shadow.py _watch_build (778-783) re-probes and skips with 'server changed since launch' when the kind (loopback vs LAN) differs from launch's pick (T-8500), so a disagreement never runs a build without a duty record
## Follow-ups captured
