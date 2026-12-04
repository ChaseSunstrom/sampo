---
id: T-5168
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/boardspecs/projects.py, plugin/tests/test_boardspecs_projects.py]
depends_on: [T-5164]
source: user
created: 2026-11-19T06:11:25Z
updated: 2026-11-26T01:51:15Z
parent: T-4328
big_key: projects
big_sig: 2903e492
harness_plan: big
batched_in: T-6782
---
# Projects and Events as kit pictures
## Raw request
> Child projects of T-4328 (The live page and the Board): Projects and Events as kit pictures
## Interpretation
T-4328's Design, the interfaces this child touches:
- none names its files: read T-4328's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] Projects draws a cluster per registered project from ctx machine with its focus task, stage and queue size and a sensitive one by name only, Events draws a river of the latest events, both pass panelkit.check_data from empty and 40-project snapshots — verify with `python3 plugin/tests/run.py test_boardspecs_projects`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] specs over the machine rows (the live.machine shape) and the snapshot events  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:25Z created
- 2026-11-26T01:51:15Z batched into T-6782
## Follow-ups captured
