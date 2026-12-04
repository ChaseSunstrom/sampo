---
id: T-7453
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-27T19:49:00Z
updated: 2026-11-29T23:27:42Z
asked: derived
inferred_deps: [T-6626]
inferred_why: T-6626: named in its request
batched_in: T-8409
---
# Guard: with no Landlock or confinement, unconfined sessions skip _CONFINED_WRITE_API, so…
## Raw request
> Guard: with no Landlock or confinement, unconfined sessions skip _CONFINED_WRITE_API, so os.symlink, os.makedirs and os.chmod into the state folder pass (fmguard.py:7184-7186; pre-existing, found by the T-6626 audit)
> (a follow-up captured on T-6626)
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
- 2026-11-27T19:49:00Z created
- 2026-11-29T23:27:42Z batched into T-8409
## Follow-ups captured
