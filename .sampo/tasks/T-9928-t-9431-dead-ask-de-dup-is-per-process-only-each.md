---
id: T-9928
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T06:05:49Z
updated: 2026-12-03T17:46:34Z
asked: derived
inferred_deps: [T-6760, T-6764]
inferred_why: T-6760: named in its request; T-6764: named in its request
---
# T-9431 dead-ask de-dup is per process only: each land is its own process, so a dead…
## Raw request
> T-9431 dead-ask de-dup is per process only: each land is its own process, so a dead changes_asked lane is named again on every land run (train.py dead_said, DeadHold test); found by the T-6760 audit (fm-reviewer, medium, not run)
> (a follow-up captured on T-6764)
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
- 2026-12-02T06:05:49Z created
- 2026-12-03T17:46:34Z dropped: done on trunk: train.py:5677-5698 named_dead persists dead_ask_said on the brief (commits 88fcf35935, 3ea2f487a4), so a later land process holds it silently; DeadHold at test_lanes.py:11199
## Follow-ups captured
