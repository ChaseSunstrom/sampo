---
id: T-6934
type: SECURITY
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-26T17:30:25Z
updated: 2026-12-03T06:46:20Z
asked: derived
inferred_deps: [T-5862]
inferred_why: T-5862: named in its request
---
# ran_green treats a runner followed by '; true' or piped into '| tail' as a green run:…
## Raw request
> ran_green treats a runner followed by '; true' or piped into '| tail' as a green run: the evidence exit 0 hides the failed test (same class as concerns.py:1277, T-5862 review)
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
- 2026-11-26T17:30:25Z created
- 2026-12-03T06:46:20Z dropped: done on trunk: core.ran_green requires the runner's exit status (core.py:12700-12713); test_ptier_audits test_ran_green_real_runner_exit_status_and_shapes passes and asserts '; echo done' and '| tee log' are no run (same shape as '; true' / '| tail')
## Follow-ups captured
