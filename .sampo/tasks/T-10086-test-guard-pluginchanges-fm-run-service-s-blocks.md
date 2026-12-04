---
id: T-10086
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-12-02T16:10:29Z
updated: 2026-12-03T18:02:01Z
asked: derived
inferred_deps: [T-8347]
inferred_why: T-8347: named in its request
---
# test_guard.PluginChanges ('fm run --service=$S' blocks as system not plugin),…
## Raw request
> test_guard.PluginChanges ('fm run --service=$S' blocks as system not plugin), test_guard.DataPythonAfter (BASH_ENV case) and test_guard_latency.Latency (3000 from-imports 5-11 s CPU vs 4 s bar) are red in lane T-8347 though its diff touches neither guard.py nor test_guard.py; check whether trunk is red too
> (a follow-up captured on T-8347)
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
- 2026-12-02T16:10:29Z created
- 2026-12-03T18:02:01Z dropped: stale: test_guard.PluginChanges, DataPythonAfter and test_guard_latency.Latency all green alone on trunk (16 tests OK; 3000 from-imports 0.39 s, bar 4 s); red in the lane was CPU load
## Follow-ups captured
