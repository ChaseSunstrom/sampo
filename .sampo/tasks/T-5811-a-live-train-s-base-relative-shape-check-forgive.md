---
id: T-5811
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: [T-5806]
source: user
created: 2026-11-22T10:18:16Z
updated: 2026-11-28T18:44:21Z
done_in: T-6681
---
# A live train's base-relative shape check forgives by failing test, not by whole class
## Raw request
> A live train's base-relative shape check forgives by failing test, not by whole class
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a merge that adds a new failing test inside a repo-shape class already red on the base is still refused, naming the new test — verify with `python3 plugin/tests/run.py test_lane_train -k shape_base_test_level`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Red test: base red on Class.test_a; merged tree red on Class.test_a and Class.test_b  <- CURRENT
2. [ ] Keep the base's failing test ids (not only classes) in live_shape_base and forgive only those
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T10:18:16Z created
- 2026-11-22T10:18:17Z set depends_on=['T-5806']
- 2026-11-26T01:50:23Z batched into T-6681
- 2026-11-28T18:44:21Z done in T-6681 (batch)
## Follow-ups captured
