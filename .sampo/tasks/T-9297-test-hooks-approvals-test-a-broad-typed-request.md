---
id: T-9297
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T07:22:09Z
updated: 2026-12-03T17:39:40Z
asked: derived
---
# test_hooks.Approvals.test_a_broad_typed_request_still_takes_the_pasted_build_hint fails…
## Raw request
> FIX: test_hooks.Approvals.test_a_broad_typed_request_still_takes_the_pasted_build_hint fails on the base commit 968cb0bc57 too: UserPromptSubmit adds 'Broad request' next to 'Build request' for a pasted build log; the test asserts it is absent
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
- 2026-12-01T07:22:09Z created
- 2026-12-03T17:39:40Z dropped: done on trunk: T-9039 gating, hooks.py:3754/3763 (pasted_takes) drops Broad request beside a pasted build log; test_hooks test_a_broad_typed_request_with_a_pasted_build_log_gets_the_build_line_not_the_sweep passes (the named test was renamed)
## Follow-ups captured
