---
id: T-9974
type: FIX
tier: S
status: dropped
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-12-02T08:45:27Z
updated: 2026-12-03T17:30:37Z
asked: derived
---
# SECURITY: _hook_process exempts a busy-lock holder whose argv names a hooks/ script with…
## Raw request
> SECURITY: _hook_process exempts a busy-lock holder whose argv names a hooks/ script with a hooks.json beside it (argv is self-reported, so a lane process can spoof it): resolve the script with realpath, accept only the installed plugin hooks dir, reject paths under the lane; or wait BUSY_WAIT_S for every process @plugin/lib/sampo/lanepilot.py:1499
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
- 2026-12-02T08:45:27Z created
- 2026-12-03T17:30:37Z dropped: duplicate of T-9939: its adversary and edge findings name the same _hook_process lane-hooks.json spoof (lanepilot.py:1509-1510) and ask the same realpath/installed-hooks-dir fix
## Follow-ups captured
