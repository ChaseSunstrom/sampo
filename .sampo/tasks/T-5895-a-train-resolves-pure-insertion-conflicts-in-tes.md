---
id: T-5895
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T16:41:06Z
updated: 2026-12-03T03:18:18Z
asked: derived
done_in: T-6808
---
# A train resolves pure-insertion conflicts in test files itself: when every conflict hunk…
## Raw request
> A train resolves pure-insertion conflicts in test files itself: when every conflict hunk in a plugin/tests/*.py file has an empty base (both sides only added lines at one spot, e.g. two lanes appending a class at the end of test_hooks.py or test_lane_land.py), _merge_in keeps both sides (ours then theirs, like _union_map does for map files) and the gate's own run verifies it; any hunk that changed base lines still parks. Tonight 3 of 11 parks were this shape (T-5497, T-5725, T-5793), each costing a builder round and a train
> (a follow-up captured on T-5561)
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
- 2026-11-22T16:41:06Z created
- 2026-11-26T01:51:29Z batched into T-6808
- 2026-12-03T03:18:18Z done in T-6808 (batch)
## Follow-ups captured
