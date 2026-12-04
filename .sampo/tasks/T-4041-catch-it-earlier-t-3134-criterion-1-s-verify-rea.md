---
id: T-4041
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-09T05:58:04Z
updated: 2026-12-02T18:03:34Z
done_in: T-6708
---
# Catch it earlier (T-3134): criterion 1's verify read the main checkout by absolute path,…
## Raw request
> T-3134 (Batch: FIX: cross-cutting review gen-4 #8 (wha…; FIX: cross-cutting review gen-4 #11 (wh…; FIX: cross-cutting review ge…) wasn't caught before it shipped: criterion 1's verify read the main checkout by absolute path, so the lane stayed red after merge until it landed (T-4033 rewrites such paths to the lane's tree); the builder dropped the repeat card pointer without running test_edit_cards, which only the close's linked run reached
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
- 2026-11-09T05:58:04Z created
- 2026-11-26T01:50:36Z batched into T-6708
- 2026-12-02T18:03:34Z done in T-6708 (batch)
## Follow-ups captured
