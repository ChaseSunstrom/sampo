---
id: T-3642
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T10:40:24Z
updated: 2026-11-29T17:05:54Z
done_in: T-6659
---
# Merge train probes run each lane on the pre-train base, not stacked in train order, so a…
## Raw request
> FIX: merge train probes run each lane on the pre-train base, not stacked in train order, so a lane that builds on another lane in the same train fails its probe (T-3571 needed T-3577's hooks._run, 2026-11-07 04:08 train); probe lane k on base+lanes 1..k-1 that probed green, or detect a lane whose branch contains another train lane's commits and probe it after that one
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
- 2026-11-07T10:40:24Z created
- 2026-11-26T01:50:10Z batched into T-6659
- 2026-11-29T17:05:54Z done in T-6659 (batch)
## Follow-ups captured
