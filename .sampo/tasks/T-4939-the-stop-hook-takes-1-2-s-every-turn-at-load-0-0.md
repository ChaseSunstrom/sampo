---
id: T-4939
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-18T03:21:53Z
updated: 2026-11-29T23:25:15Z
batched_in: T-8286
---
# The Stop hook takes ~1.2 s every turn at load 0.0 and none of it is attributed:…
## Raw request
> the Stop hook takes ~1.2 s every turn at load 0.0 and none of it is attributed: STAGE_MARKS (hooks.py:244) covers PreToolUse only, so _stop (hooks.py:4977) books all its time as 'after'; add stage marks between _stop's phases (load_briefs, state_dict, the gate chain, _drive), then cut the largest
> (a follow-up captured on T-3363)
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
- 2026-11-18T03:21:53Z created
- 2026-11-29T23:25:15Z batched into T-8286
## Follow-ups captured
