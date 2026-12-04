---
id: T-7996
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-29T10:40:11Z
updated: 2026-11-29T23:24:53Z
asked: derived
batched_in: T-8267
---
# Catch it earlier (T-5900): TheShape in test_killguard pins every nonzero plugin/lib kill…
## Raw request
> T-5900 (No stub or bad pid can make any Sampo kill site signal every process: one guarded helper for all os.kill/os.killpg sites, and the test runner refuses such pids for every class) wasn't caught before it shipped: TheShape in test_killguard pins every nonzero plugin/lib kill and was red on trunk at drill.py:468 and shadow.py:462 before they were fixed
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
- 2026-11-29T10:40:11Z created
- 2026-11-29T23:24:53Z batched into T-8267
## Follow-ups captured
