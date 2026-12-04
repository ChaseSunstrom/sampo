---
id: T-10466
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T16:59:16Z
updated: 2026-12-03T16:59:17Z
asked: derived
---
# Record the served local model identity on each booked model answer; a change splits promotion tallies
## Raw request
> Record the served local model identity on each booked model answer; a change splits promotion tallies
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] Two booked model answers from a swapped model carry different identities and louhi.replay_models tallies split on the change — verify with `python3 plugin/tests/run.py test_models -k ShadowModelIdentity`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Add models.served_identity(profile): served model id (or /api/show digest), falling back to path plus size, None when unknown; stamp it as model_id on the decide row in _booked, cached per backend  <- CURRENT
2. [ ] Make louhi.replay_models and promotion/demotion tally per identity (a changed identity starts a fresh history) and show the identity in doctor.py
3. [ ] Add ShadowModelIdentity tests in test_models.py: swapped model gives different ids, tallies split, hidden id falls back
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T16:59:16Z created
## Follow-ups captured
