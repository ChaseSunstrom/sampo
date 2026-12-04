---
id: T-5999
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T21:44:54Z
updated: 2026-12-03T17:57:14Z
asked: derived
inferred_deps: [T-5884]
inferred_why: T-5884: named in its request
---
# models._loopback accepts the unspecified addresses 0.0.0.0 and :: as local (T-5884): pin…
## Raw request
> models._loopback accepts the unspecified addresses 0.0.0.0 and :: as local (T-5884): pin it on purpose with a test, or refuse them for the plain-http key exemption (T-5997)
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
- 2026-11-22T21:44:54Z created
- 2026-12-03T17:57:14Z dropped: done on trunk: plugin/tests/test_models.py:1341 (LoopbackForms) pins 0.0.0.0 and :: as loopback on purpose, with the reason in the comment (T-5884); models.py _loopback docstring says unspecified is intended
## Follow-ups captured
