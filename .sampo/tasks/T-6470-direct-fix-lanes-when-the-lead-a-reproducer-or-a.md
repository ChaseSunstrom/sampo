---
id: T-6470
type: FEATURE
tier: M
status: blocked
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-25T17:36:16Z
updated: 2026-11-27T04:13:45Z
asked: derived
batched_in: T-6714
---
# Direct-fix lanes. When the lead, a reproducer or a review already knows the exact…
## Raw request
> FEATURE: direct-fix lanes. When the lead, a reproducer or a review already knows the exact change, the brief carries it (sampo task new/lane brief --patch FILE, or a fix spec of file+symbol+replacement): Sampo applies it in a lane worktree with no builder agent, runs the red-first test and the criteria's verify, and lands it; only a patch that fails to apply or turns tests red goes to a Haiku builder, which gets the patch and the failure as its start. Also emit such patches from review findings (fixer skipped when the finding names its exact fix). Measure: share of lanes landed with zero builder turns, and dollars per lane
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
- 2026-11-25T17:36:16Z created
- 2026-11-25T17:36:22Z set priority=urgent
- 2026-11-26T01:50:39Z batched into T-6714
- 2026-11-27T04:13:45Z blocked: Not built in this run: direct-fix lanes change the lane start and land path (a patch applied with no builder agent, the red-first test and the land in one lane), which needs its own design pass for the patch format and the fallback to a Haiku builder. Not started; no partial change was landed.
## Follow-ups captured
