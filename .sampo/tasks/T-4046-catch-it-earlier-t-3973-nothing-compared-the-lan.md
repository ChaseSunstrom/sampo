---
id: T-4046
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-09T06:32:10Z
updated: 2026-11-30T02:25:27Z
done_in: T-6710
---
# Catch it earlier (T-3973): nothing compared the land's loaded code with the code on…
## Raw request
> T-3973 (sampo lane land restarts itself on new code at a train boundary: a land outlives the trains that merge changes to Sampo's own modules (train.py, lanes.py, core.py, cli.py), so its train logic, close checks and verb list stay hours stale (T-3932, T-3890 refused with 'fm do isn't an fm command' after T-3922 had merged it)) wasn't caught before it shipped: nothing compared the land's loaded code with the code on disk; T-3970 moved closes into a fresh process, which covered the closes but not the train logic itself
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
- 2026-11-09T06:32:10Z created
- 2026-11-26T01:50:37Z batched into T-6710
- 2026-11-30T02:25:27Z done in T-6710 (batch)
## Follow-ups captured
