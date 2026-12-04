---
id: T-7043
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T01:04:54Z
updated: 2026-11-29T23:27:06Z
asked: derived
inferred_deps: [T-7031]
inferred_why: T-7031: named in its request
batched_in: T-8379
---
# Stop the rework loop. Since 2026-11-22, 168 tasks logged 417 rework events…
## Raw request
> PERF: Stop the rework loop. Since 2026-11-22, 168 tasks logged 417 rework events (lane_recover, changes_asked, pilot_changes, lane_train_red); 34 tasks (20%) carry half of them, up to 16 on one task. From a task's 3rd rework, it gets no more same-size rounds: split it on the plan's step files (T-7031 --split), or escalate the model (T-6101), or replan from the failure text, chosen by the failure class. Add rework per landed lane to sampo lane stats and to the cost ratchet, so the effect is measured. DONE-WHEN: a fixture task with 3 recorded reworks is routed to a split/escalate/replan instead of a 4th builder round; lane stats prints rework per landed lane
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
- 2026-11-27T01:04:54Z created
- 2026-11-29T23:27:06Z batched into T-8379
## Follow-ups captured
