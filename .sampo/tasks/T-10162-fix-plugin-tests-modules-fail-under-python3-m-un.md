---
id: T-10162
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T18:08:45Z
updated: 2026-12-03T17:32:04Z
asked: derived
---
# FIX: plugin/tests modules fail under python3 -m unittest plugin.tests.X: bare 'from…
## Raw request
> FIX: plugin/tests modules fail under python3 -m unittest plugin.tests.X: bare 'from helpers import' needs plugin/tests on sys.path, so the plan's module-form verify command errors on trunk (test_guard_cases, test_clean_helpers too); make the test files importable or stop planning that form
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
- 2026-12-02T18:08:45Z created
- 2026-12-03T17:32:04Z dropped: done on trunk: plugin/tests/__init__.py (T-8394) puts the tests folder on sys.path; python3 -m unittest plugin.tests.test_clean_helpers (6 ok) and plugin.tests.test_guard_cases (32 ok) pass
## Follow-ups captured
