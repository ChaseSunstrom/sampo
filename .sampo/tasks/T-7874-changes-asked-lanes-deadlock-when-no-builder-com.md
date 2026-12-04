---
id: T-7874
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-29T05:56:45Z
updated: 2026-12-01T22:30:39Z
asked: derived
done_in: T-8403
---
# changes_asked lanes deadlock when no builder comes back: after MAX_FIX_ROUNDS the pilot…
## Raw request
> FIX: changes_asked lanes deadlock when no builder comes back: after MAX_FIX_ROUNDS the pilot waits for the builder's next commit, but runner-started lanes have no builder on record and the runner may be off, so 20+ lanes sat changes_asked for days with cached 'changes needed' verdicts. The pilot should launch a headless fm-fixer round itself (findings inline) when no builder is live.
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
- 2026-11-29T05:56:45Z created
- 2026-11-29T22:35:50Z evidence 2026-11-29: T-8128 (lane T-6815) and T-8146 (lane T-6625) sit 'changes needed: waiting for the builder's next commit' with no pilot or worker; every verb refuses and names the next: lane pilot → waiting; lane fixes → no builder on record, use resume; lane resume → no builder, use brief; lane recover → no builder, use brief; lane brief → refused, task active in the lane. Fix: one of these verbs must launch a fixer from the kept branch when no builder is on record.
- 2026-11-29T22:35:50Z set priority=urgent
- 2026-11-29T23:27:35Z batched into T-8403
- 2026-12-01T22:30:39Z done in T-8403 (batch)
## Follow-ups captured
