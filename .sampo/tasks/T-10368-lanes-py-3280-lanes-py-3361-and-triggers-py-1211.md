---
id: T-10368
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T13:20:13Z
updated: 2026-12-03T13:20:13Z
asked: derived
---
# lanes.py:3280, lanes.py:3361 and triggers.py:1211 use c.DOC or c._TEST_DIR alone, so…
## Raw request
> lanes.py:3280, lanes.py:3361 and triggers.py:1211 use c.DOC or c._TEST_DIR alone, so build-file and test-name exclusions do not apply; route them through c._is_test / c._is_prose (same class as T-5715 review 2). Pre-existing
> (a follow-up captured on T-4865)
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
- 2026-12-03T13:20:13Z created
## Follow-ups captured
