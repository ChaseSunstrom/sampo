---
id: T-6989
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-26T23:11:32Z
updated: 2026-11-26T23:11:32Z
asked: derived
---
# FOREMAN_FULL_GATE=0 is read two ways: train._affected_gate (train.py:153) forces the…
## Raw request
> FOREMAN_FULL_GATE=0 is read two ways: train._affected_gate (train.py:153) forces the full suite on any non-empty value, train.live_mode treats 0 as unset; lanes.py:7387 and train.py:5271 also read meta train_mode directly instead of live_mode
> (a follow-up captured on T-6355)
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
- 2026-11-26T23:11:32Z created
## Follow-ups captured
