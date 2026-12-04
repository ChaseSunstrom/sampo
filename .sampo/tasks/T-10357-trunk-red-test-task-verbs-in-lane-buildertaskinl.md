---
id: T-10357
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/tests/test_task_verbs_in_lane.py, plugin/lib/sampo/cli.py]
depends_on: []
source: trunk-red
created: 2026-12-03T12:57:01Z
updated: 2026-12-04T00:45:21Z
asked: derived
trigger: trunk-red
trigger_key: c41c0d29acf8b8e6
trunk_red_classes: [test_task_verbs_in_lane.BuilderTaskInLane]
harness_plan: trunk-red
done_in: T-10583
---
# Trunk red: test_task_verbs_in_lane.BuilderTaskInLane
## Raw request
> Trunk red: test_task_verbs_in_lane.BuilderTaskInLane
> 
> The repo-shape classes fail on trunk at 2b73589b7; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
> (Filed at low priority: trigger trunk-red has precision 0.10 over its last 20 closed captures; fm triggers shows the record.)
## Interpretation
Trunk red: test_task_verbs_in_lane.BuilderTaskInLane  The repo-shape classes fail on trunk at 2b73589b7; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
## Assumptions (confidence)
## Acceptance criteria
- [ ] test_task_verbs_in_lane.BuilderTaskInLane passes — verify with `python3 plugin/tests/run.py test_task_verbs_in_lane -k test_task_verbs_in_lane.BuilderTaskInLane`
## Non-goals
## Approach (options → choice → why)
Run each criterion's verify alone and fix what it names, test first. The class is red on trunk, so no merge is reverted for it.
## Risks and rollback
A fix that only silences the test is refused at review: the class must pass on its code.
## Execution prompt
## Steps
1. [ ] Run each criterion's verify on trunk and fix the red class  <- CURRENT
2. [ ] Run the full suite on trunk once every class passes
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T12:57:01Z created
- 2026-12-04T00:45:21Z done in T-10583: test_task_verbs_in_lane BuilderTaskInLane is green on trunk 52d370569b (fixed by T-10583, merged 0b663cf078)
## Follow-ups captured
