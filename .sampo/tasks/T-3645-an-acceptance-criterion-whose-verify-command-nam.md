---
id: T-3645
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T11:14:22Z
updated: 2026-11-26T01:50:17Z
batched_in: T-6671
---
# An acceptance criterion whose verify command names a test module that never existed…
## Raw request
> FIX: an acceptance criterion whose verify command names a test module that never existed (T-2878: test_louhi_smith) is only warned about at 'sampo task ac add', then fails every merge train's acceptance re-run as 'red'; make lane brief / approval refuse a criterion whose run.py command matches no test (the 'names no test module' check already exists), and have the train say 'no such test' instead of 'red'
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
- 2026-11-07T11:14:22Z created
- 2026-11-26T01:50:17Z batched into T-6671
## Follow-ups captured
