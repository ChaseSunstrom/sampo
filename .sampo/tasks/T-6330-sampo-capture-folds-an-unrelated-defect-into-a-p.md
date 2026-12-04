---
id: T-6330
type: FIX
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T08:41:44Z
updated: 2026-11-26T01:51:05Z
asked: derived
batched_in: T-6763
---
# sampo capture folds an unrelated defect into a planned task because the text names a file in that task's scope (3 wrong folds on 2026-11-25); a file match alone must not fold
## Raw request
> sampo capture folds an unrelated defect into a planned task because the text names a file in that task's scope (3 wrong folds on 2026-11-25); a file match alone must not fold
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a capture naming only a file in another task's scope is filed as a new task; one naming that task's id or its title words still folds — verify with `python3 plugin/tests/run.py test_cli -k CaptureFileFold`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first: CaptureFileFold red on trunk  <- CURRENT
2. [ ] the fold needs the task id or a title-word overlap, not a scope file alone
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-25T08:41:44Z created
- 2026-11-25T10:00:52Z instance 2026-11-25: 'sampo capture --new' still folded a map.py file-leak note into T-5664's follow-ups because it names a file in T-5664's scope; --new must file a task whatever the text names
- 2026-11-26T01:51:05Z batched into T-6763
## Follow-ups captured
