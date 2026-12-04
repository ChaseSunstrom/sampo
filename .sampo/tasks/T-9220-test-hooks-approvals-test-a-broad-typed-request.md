---
id: T-9220
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T04:08:04Z
updated: 2026-12-03T17:37:17Z
asked: derived
inferred_deps: [T-9039]
inferred_why: T-9039: named in its request
---
# test_hooks.Approvals.test_a_broad_typed_request_still_takes_the_pasted_build_hint is red…
## Raw request
> FIX: test_hooks.Approvals.test_a_broad_typed_request_still_takes_the_pasted_build_hint is red on trunk: a broad typed request with a pasted build log gets the 'Broad request' hint too (T-9039 expects only 'Build request')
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
- 2026-12-01T04:08:04Z created
- 2026-12-03T17:37:17Z dropped: stale: Approvals.test_a_broad_typed_request_with_a_pasted_build_log_gets_the_build_line_not_the_sweep (plugin/tests/test_hooks.py:2426, T-9039) is green alone on trunk now; the red test name no longer exists
## Follow-ups captured
