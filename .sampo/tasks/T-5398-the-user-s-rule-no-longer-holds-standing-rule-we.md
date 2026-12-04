---
id: T-5398
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-20T08:40:24Z
updated: 2026-11-26T01:50:01Z
batched_in: T-6646
---
# The user's rule no longer holds: Standing rule: weakness-finding uses signals Foreman didn't author: outcome sur…
## Raw request
> [steer-check 5f514212@a5f7e2086016] fm genesis steer (T-2350): the user's rule `Standing rule: weakness-finding uses signals Foreman didn't author: outcome sur…` has the check `python3 plugin/tests/run.py test_exam.ExamAuthors`, and at commit a5f7e2086016 it fails: exit 1: FAILED (16 classes: test_exam.ExamAuthors.test_children_write_the_vague_ambiguous_and_missing_tool_…. Fix what broke the rule; the rule stands until the user's own steer reverses it.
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
- 2026-11-20T08:40:24Z created
- 2026-11-26T01:50:01Z batched into T-6646
## Follow-ups captured
