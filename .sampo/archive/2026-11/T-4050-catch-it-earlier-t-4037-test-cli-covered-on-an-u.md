---
id: T-4050
type: FEATURE
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-09T07:23:40Z
updated: 2026-11-09T09:03:38Z
---
# Catch it earlier (T-4037): test_cli covered += on an unscoped task with no edits only;…
## Raw request
> T-4037 (FIX: sampo task set ID scope+=A,B on a task whose scope is empty (unscoped: every edit…) wasn't caught before it shipped: test_cli covered += on an unscoped task with no edits only; nothing checked += after edits had been made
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
- 2026-11-09T07:23:40Z created
- 2026-11-09T09:03:38Z dropped: covered: T-4037's own test (test_diff_gates.test_widening_an_unscoped_task_keeps_what_it_already_edited) checks += after edits
## Follow-ups captured
