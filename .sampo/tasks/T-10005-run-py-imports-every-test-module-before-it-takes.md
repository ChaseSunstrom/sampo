---
id: T-10005
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T10:25:09Z
updated: 2026-12-02T10:25:09Z
asked: derived
---
# run.py imports every test module before it takes a CPU slot: a run waiting on a slot…
## Raw request
> run.py imports every test module before it takes a CPU slot: a run waiting on a slot holds about 187 MB (test_run_slots -k Starve), so defer test-module imports until a slot is held
> (a follow-up captured on T-3149)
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
- 2026-12-02T10:25:09Z created
## Follow-ups captured
