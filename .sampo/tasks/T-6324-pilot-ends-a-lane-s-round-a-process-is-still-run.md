---
id: T-6324
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-25T08:38:07Z
updated: 2026-12-02T06:51:50Z
asked: derived
inferred_deps: [T-6303]
inferred_why: T-6303: named in its request
done_in: T-6845
---
# Pilot ends a lane's round 'a process is still running in the lane' when the process is a short-lived Claude Code hook (2026-11-25 08:37: pid 276614, a security-guidance plugin hook, 44 s old, cwd in T-6303's lane) — the whole review is voided. Ignore hook processes of any plugin (their argv names a hooks/ script) or wait up to 60 s for the lane to clear before giving up
## Raw request
> Pilot ends a lane's round 'a process is still running in the lane' when the process is a short-lived Claude Code hook (2026-11-25 08:37: pid 276614, a security-guidance plugin hook, 44 s old, cwd in T-6303's lane) — the whole review is voided. Ignore hook processes of any plugin (their argv names a hooks/ script) or wait up to 60 s for the lane to clear before giving up
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a lane whose only process is a plugin hook script, or one that exits within the wait, is reviewed, and a live builder process still stops the round — verify with `python3 plugin/tests/run.py test_lanepilot -k LaneBusyHooks`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first: LaneBusyHooks red on trunk  <- CURRENT
2. [ ] the lane-busy check skips hook scripts and waits up to 60 s for others to exit; docs/map line
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-25T08:38:07Z created
- 2026-11-26T01:51:49Z batched into T-6845
- 2026-12-02T06:51:50Z done in T-6845 (batch)
## Follow-ups captured
