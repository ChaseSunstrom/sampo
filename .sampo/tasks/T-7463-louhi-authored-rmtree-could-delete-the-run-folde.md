---
id: T-7463
type: SECURITY
tier: M
status: captured
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-27T20:28:02Z
updated: 2026-11-29T23:27:58Z
asked: derived
batched_in: T-8423
---
# Louhi _authored rmtree could delete the run folder when a scenario id is empty or '..'…
## Raw request
> SECURITY: louhi _authored rmtree could delete the run folder when a scenario id is empty or '..' (plugin/lib/sampo/louhi.py:2856-2863: base = root/run/s[id], then shutil.rmtree(base) on a failed check)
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
- 2026-11-27T20:28:02Z created
- 2026-11-29T23:27:58Z batched into T-8423
## Follow-ups captured
