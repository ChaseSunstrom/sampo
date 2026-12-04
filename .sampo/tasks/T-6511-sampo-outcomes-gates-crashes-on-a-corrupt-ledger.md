---
id: T-6511
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T19:21:26Z
updated: 2026-11-26T01:50:56Z
asked: derived
batched_in: T-6747
---
# Sampo outcomes --gates crashes on a corrupt ledger line: a gate event whose task is a…
## Raw request
> sampo outcomes --gates crashes on a corrupt ledger line: a gate event whose task is a JSON list/object raises TypeError in tier() (outcomes.py ~333/346, outside the try), and a NaN/Infinity close_steps time prints 'seconds nan' (~358). Skip unhashable task ids and non-finite numbers like the non-dict data guard does (T-5716 review).
> (a follow-up captured on T-5239)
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
- 2026-11-25T19:21:26Z created
- 2026-11-26T01:50:56Z batched into T-6747
## Follow-ups captured
