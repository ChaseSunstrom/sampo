---
id: T-10447
type: FEATURE
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T16:57:41Z
updated: 2026-12-03T16:57:42Z
asked: derived
---
# Record every model-call 429 and 5xx wait with its endpoint, lane and task
## Raw request
> Record every model-call 429 and 5xx wait with its endpoint, lane and task
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] A mocked 429 then 200 reply logs one wait event with seconds and endpoint, and a call with no wait logs nothing — verify with `python3 plugin/tests/run.py test_models -k BusyWaitLedger`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Add failing test class BusyWaitLedger in plugin/tests/test_models.py: 429 then 200 logs one event with seconds and endpoint; plain 200 logs none; 5xx retry counts too  <- CURRENT
2. [ ] In models._send accumulate slept seconds over 429 and 5xx retries and, when above zero, write one wait event (endpoint name, seconds, lane and task id where known from the environment) via core.log_event, never failing the call
3. [ ] Run test_models and the affected gate; note the event in the map docs if models.py is mapped
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T16:57:41Z created
## Follow-ups captured
