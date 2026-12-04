---
id: T-9227
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T04:14:15Z
updated: 2026-12-03T17:57:27Z
asked: derived
---
# Guard deny text for a state-env ask on a lane runner names the evidence path (sampo task…
## Raw request
> guard deny text for a state-env ask on a lane runner names the evidence path (sampo task evidence ID --step N --run CMD) that runs the same command (hooks.py _state_env_ask)
> (a follow-up captured on T-3330)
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
- 2026-12-01T04:14:15Z created
- 2026-12-03T17:57:27Z dropped: stale: the state-env deny text (hooks.py _state_env_ask, ~6899-6911) names sampo task block, not the sampo task evidence path; the claimed wording is not on trunk (test_guard_sampo asserts 'sampo task block')
## Follow-ups captured
