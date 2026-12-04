---
id: T-5753
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T08:14:56Z
updated: 2026-12-03T17:57:10Z
---
# test_context_tax fails at base 19f47b5ba: SessionStart injects 1048 bytes against a 1000…
## Raw request
> test_context_tax fails at base 19f47b5ba: SessionStart injects 1048 bytes against a 1000 budget (UserPromptSubmit 374, PreToolUse 1360); pre-existing, not from T-5685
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
- 2026-11-22T08:14:56Z created
- 2026-12-03T17:57:10Z dropped: stale: test_context_tax is green alone on trunk (2 tests OK; SessionStart budget raised to 1450 in plugin/tests/test_context_tax.py:20)
## Follow-ups captured
