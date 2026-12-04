---
id: T-5306
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-19T06:13:44Z
updated: 2026-11-26T01:50:19Z
batched_in: T-6675
---
# The guard credits only the main checkout's active task for Bash grants: a lane-held task…
## Raw request
> The guard credits only the main checkout's active task for Bash grants: a lane-held task with --allow system can't run systemd-run/systemctl from the main session even with cd into its lane (the hook payload's cwd is the main checkout), so a split task was needed (T-4989 for T-4988)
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
- 2026-11-19T06:13:44Z created
- 2026-11-26T01:50:19Z batched into T-6675
## Follow-ups captured
