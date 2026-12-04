---
id: T-9617
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-12-01T18:13:42Z
updated: 2026-12-03T18:06:20Z
asked: derived
inferred_deps: [T-5379]
inferred_why: T-5379: named in its request
---
# test_guard PluginChanges (fm run --service=$S expects system, rule says plugin) and…
## Raw request
> test_guard PluginChanges (fm run --service=$S expects system, rule says plugin) and DataPythonAfter (BASH_ENV=<missing> expects system, gets pipe-shell): red on trunk foreman/build too (T-5379 found it, not caused by it)
> (a follow-up captured on T-5379)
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
- 2026-12-01T18:13:42Z created
- 2026-12-03T18:06:20Z dropped: stale: test_guard (PluginChanges test_guard.py:3303, DataPythonAfter test_guard.py:1888) green on trunk foreman/build (run.py test_guard test_lane_train, OK)
## Follow-ups captured
