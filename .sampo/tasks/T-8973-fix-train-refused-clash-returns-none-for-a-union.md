---
id: T-8973
type: FIX
tier: S
status: captured
priority: normal
scope: [plugin/lib/sampo/train.py]
depends_on: []
source: discovered
created: 2026-11-30T17:58:27Z
updated: 2026-12-02T02:04:35Z
asked: derived
---
# FIX: train._refused_clash returns None for a unionable clash as well as a clean merge…
## Raw request
> FIX: train._refused_clash returns None for a unionable clash as well as a clean merge (T-6014, split from T-8300's batch)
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
- 2026-11-30T17:58:27Z created
- 2026-12-01T00:04:43Z folded in from a discovered capture: FIX: train._refused_clash returns None for a unionable clash as well as a clean merge (T-6014, split from T-8300's batch) (f-869773b7)
## Follow-ups captured
- [ ] FIX: _note_flaky returns the test ids even when the flakes.json write is suppressed, so the train note can say recorded in flakes.json when nothing was written (train.py _note_flaky) (f-7437c4fd discovered)
