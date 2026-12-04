---
id: T-7454
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T19:49:18Z
updated: 2026-11-29T23:27:42Z
asked: derived
inferred_deps: [T-6626]
inferred_why: T-6626: named in its request
batched_in: T-8409
---
# - Unconfined sessions skip the `_CONFINED_WRITE_API` list (fmguard.py:7184-7186), so…
## Raw request
> - Unconfined sessions skip the `_CONFINED_WRITE_API` list (fmguard.py:7184-7186), so `os.symlink`, `os.makedirs` and `os.chmod` into the state folder pass. This predates the diff; it needs its own ta…
> (noticed by an agent; research T-6626-review)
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
- 2026-11-27T19:49:18Z created
- 2026-11-29T23:27:42Z batched into T-8409
## Follow-ups captured
