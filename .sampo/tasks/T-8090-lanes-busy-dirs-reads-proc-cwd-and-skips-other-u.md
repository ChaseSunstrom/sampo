---
id: T-8090
type: SECURITY
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T16:44:12Z
updated: 2026-11-29T16:44:12Z
asked: derived
---
# lanes._busy_dirs reads /proc/*/cwd and skips other uids' processes (OSError swallowed):…
## Raw request
> lanes._busy_dirs reads /proc/*/cwd and skips other uids' processes (OSError swallowed): a root process standing in a lane is invisible to orphaned, _lane_left and the T-8072 take-back. Low risk (only root can write a lane besides the owner), but read failures for non-own pids could count as unknown rather than absent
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
- 2026-11-29T16:44:12Z created
## Follow-ups captured
