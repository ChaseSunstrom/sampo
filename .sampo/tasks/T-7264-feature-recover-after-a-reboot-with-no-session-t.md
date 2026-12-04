---
id: T-7264
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T08:56:02Z
updated: 2026-11-27T08:59:39Z
asked: derived
---
# FEATURE: recover after a reboot with no session: the hourly tick runs the safe subset of recover, and the land restarts itself
## Raw request
> FEATURE: recover after a reboot with no session: the hourly tick runs the safe subset of recover, and the land restarts itself
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] after a reboot with no session open, the hourly tick restarts the land and lanes without a lead — verify with `python3 plugin/tests/run.py test_recover 2>&1 | tail -3`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] wire the safe subset of recover into the hourly tick (night.py tick), gated by the boot id so it runs once per boot  <- CURRENT
2. [ ] test: a simulated reboot with leases and a half-merged land recovers unattended
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-27T08:56:02Z created
- 2026-11-27T08:59:39Z dropped: duplicate of T-6008 (same hourly-tick recover gap, captured from cluster R1)
## Follow-ups captured
