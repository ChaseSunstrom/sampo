---
id: T-9249
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T04:55:23Z
updated: 2026-12-03T17:38:39Z
asked: derived
inferred_deps: [T-6816]
inferred_why: T-6816: named in its request
---
# test_hooks.Approvals.test_a_broad_typed_request_still_takes_the_pasted_build_hint is red…
## Raw request
> FIX: test_hooks.Approvals.test_a_broad_typed_request_still_takes_the_pasted_build_hint is red at HEAD too: the hook prints 'Broad request' where the test asserts it is absent (found while finishing T-6816)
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
- 2026-12-01T04:55:23Z created
- 2026-12-03T17:38:39Z dropped: stale: test_a_broad_typed_request_still_takes_the_pasted_build_hint no longer exists (renamed by T-9039 to ..._with_a_pasted_build_log_gets_the_build_line_not_the_sweep, test_hooks.py:2427, green alone on trunk)
## Follow-ups captured
