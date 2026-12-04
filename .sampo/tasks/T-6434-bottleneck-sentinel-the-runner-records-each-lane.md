---
id: T-6434
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-25T15:47:33Z
updated: 2026-11-26T03:26:51Z
asked: derived
done_in: T-6851
---
# Bottleneck sentinel. The runner records each lane's phase times (wait for a slot, plan,…
## Raw request
> PERF: bottleneck sentinel. The runner records each lane's phase times (wait for a slot, plan, build, test, review, land) and the fraction of slots left idle. A cheap job every 30 min ranks the biggest time sink by lane-minutes lost and files or updates one deduped task with the measured numbers. When that fix lands, it re-measures the same phase and reopens the task if the gain fell short. Done when: sampo lane stats prints the phase breakdown and the top sink, and a seeded slow phase files exactly one task.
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
- 2026-11-25T15:47:33Z created
- 2026-11-26T01:51:52Z batched into T-6851
- 2026-11-26T03:26:51Z done in T-6851 (batch)
## Follow-ups captured
