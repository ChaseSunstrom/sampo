---
id: T-9640
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T18:49:54Z
updated: 2026-12-01T18:49:54Z
asked: derived
---
# test_drill.py runs unittest.main() at line 170 before its classes RestoreDrill, NoLead,…
## Raw request
> FIX: test_drill.py runs unittest.main() at line 170 before its classes RestoreDrill, NoLead, DrillLoadGate (lines 173-499), so running the file directly skips them; 19 test files share the pattern (test_accept_check.py:1130 has the guard at the end)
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
- 2026-12-01T18:49:54Z created
## Follow-ups captured
