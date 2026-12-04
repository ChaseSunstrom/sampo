---
id: T-5814
type: FIX
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T10:27:40Z
updated: 2026-11-26T01:50:42Z
batched_in: T-6720
---
# sampo task prove proves a test-only fix from the start tree's own test file
## Raw request
> sampo task prove proves a test-only fix from the start tree's own test file
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] prove on a lane whose diff touches only test files runs the verify command on the start tree with the start tree's test files and records red there, green on the lane — verify with `python3 plugin/tests/run.py test_prove -k test_only_fix`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Red test: a test-only fix (a skip decorator) that prove refuses today as 'passes without the change too'  <- CURRENT
2. [ ] When every changed file is a test, prove runs the start tree unmodified
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T10:27:40Z created
- 2026-11-26T01:50:42Z batched into T-6720
## Follow-ups captured
