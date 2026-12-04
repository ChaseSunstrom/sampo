---
id: T-6401
type: FIX
tier: M
status: dropped
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-25T13:30:13Z
updated: 2026-11-25T13:32:31Z
asked: derived
---
# test_serve.RunRoute is red on trunk (2026-11-25):…
## Raw request
> FIX!: test_serve.RunRoute is red on trunk (2026-11-25): test_no_models_and_none_kept_routes_each_session_and_prints_it and test_a_probe_session_is_marked_and_runs_one_model_down expect the per-tier route to pick sonnet, but the route now gives haiku (the Haiku-first routing); update the tests to the route's real model, or fix the route if haiku there is wrong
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
- 2026-11-25T13:30:13Z created
- 2026-11-25T13:32:31Z dropped: folded into T-6399 (same test file, fixed there)
## Follow-ups captured
