---
id: T-3945
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T17:02:14Z
updated: 2026-11-08T17:02:14Z
---
# Audit prep should list the readers of every output string a diff changes or removes:…
## Raw request
> audit prep should list the readers of every output string a diff changes or removes: T-3936 changed run.py's last line ('stopped at its deadline' → '…: incomplete') and dropped cut classes from 'failed class:' lines, silently breaking cli._timed_out (endswith) and train._red/_LISTED; the builder's tests passed and only a manual grep caught it. Pre-audit: for each removed or changed string literal in the diff, grep the repo for it and name each match outside the diff as 'reader to check'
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
- 2026-11-08T17:02:14Z created
## Follow-ups captured
