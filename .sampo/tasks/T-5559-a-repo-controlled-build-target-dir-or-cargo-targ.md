---
id: T-5559
type: SECURITY
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-22T04:34:57Z
updated: 2026-12-02T07:34:57Z
done_in: T-6809
---
# A repo-controlled build.target-dir or CARGO_TARGET_DIR value reaches the lane brief…
## Raw request
> A repo-controlled build.target-dir or CARGO_TARGET_DIR value reaches the lane brief unsanitized through cargo_brief (core.py:2575, :2579): a newline injects brief text; strip control characters (T-4575 close review)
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
- 2026-11-22T04:34:57Z created
- 2026-11-26T01:51:30Z batched into T-6809
- 2026-12-02T07:34:57Z done in T-6809 (batch)
## Follow-ups captured
