---
id: T-7493
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-27T21:51:45Z
updated: 2026-11-30T00:04:01Z
asked: derived
inferred_deps: [T-7047]
inferred_why: T-7047: named in its request
done_in: T-8390
---
# Trunk red in three more test_lanes classes at 19830a26d (reproduced in the main checkout…
## Raw request
> FIX: trunk red in three more test_lanes classes at 19830a26d (reproduced in the main checkout and in the T-7047 lane, one test each): RecoverAfterStop.test_a_lane_touched_after_the_return_or_whose_stamp_a_resume_cleared_is_left_alone ('T-0001' found in {'T-0001': ('no_report', '')}); BuilderChores.test_the_builder_rules_name_none_of_the_bookkeeping_verbs ('sampo task evidence' found in the builder rules text, likely from 19830a26d/T-6162's report rules); Lanes.test_a_lane_without_edit_is_not_bound_to_a_task_the_builder_did_not_read (an .claude/worktrees/agent-… path bound where None is expected). Bisect which merge turned each red and fix the code or the stale test. Done when: run.py test_lanes -k RecoverAfterStop -k BuilderChores -k test_a_lane_without_edit_is_not_bound passes on trunk.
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
- 2026-11-27T21:51:45Z created
- 2026-11-29T23:27:19Z batched into T-8390
- 2026-11-30T00:04:01Z done in T-8390 (batch)
## Follow-ups captured
