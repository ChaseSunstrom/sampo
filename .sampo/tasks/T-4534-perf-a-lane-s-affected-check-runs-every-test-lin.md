---
id: T-4534
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-12T23:44:43Z
updated: 2026-11-26T01:50:34Z
batched_in: T-6703
---
# PERF: a lane's affected check runs every test linked to a changed file; a change to…
## Raw request
> PERF: a lane's affected check runs every test linked to a changed file; a change to hooks.py or smith.py links nearly the whole suite (26 to 45 min under an 8-core cap, 2026-11-12). Link by changed symbol where the map has it (sampo affected symbols exist), with the train's full gate as the backstop, and measure misses against a month of red merges before trusting it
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
- 2026-11-12T23:44:43Z created
- 2026-11-26T01:50:34Z batched into T-6703
## Follow-ups captured
