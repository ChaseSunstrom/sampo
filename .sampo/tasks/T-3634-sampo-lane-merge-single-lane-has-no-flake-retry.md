---
id: T-3634
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T08:04:44Z
updated: 2026-12-02T06:01:39Z
done_in: T-6673
---
# Sampo lane merge (single lane) has no flake retry for a red acceptance criterion, unlike…
## Raw request
> FIX: sampo lane merge (single lane) has no flake retry for a red acceptance criterion, unlike lane train after T-3629; give it the same single rerun of only the red criterion (from T-3629 review)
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
- 2026-11-07T08:04:44Z created
- 2026-11-07T09:58:41Z also: sampo task finish re-runs each criterion once with no flake rerun; T-3605's close failed 2026-11-07 03:53 on test_exam.ExamTs (load ~60), which passed alone in 30 s. Closes should rerun a red criterion once (only that one) like train._verify after T-3629, and reuse the merge's pass where T-3566 allows
- 2026-11-26T01:50:18Z batched into T-6673
- 2026-12-02T06:01:39Z done in T-6673 (batch)
## Follow-ups captured
