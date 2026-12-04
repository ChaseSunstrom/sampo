---
id: T-10382
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T13:41:16Z
updated: 2026-12-03T18:01:29Z
asked: derived
---
# guard_refused lanes are resumed by the queue runner (resume_cause in lanes.py takes…
## Raw request
> guard_refused lanes are resumed by the queue runner (resume_cause in lanes.py takes every _STOP_KINDS entry): a guard park waits for a person's grant, so a resume re-runs it for nothing (from T-7110's audit)
> (a follow-up captured on T-4349)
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
- 2026-12-03T13:41:16Z created
- 2026-12-03T18:01:29Z dropped: done on trunk: lanes.py resume_cause returns '' for a parked guard refusal (T-7835), pinned by plugin/tests/test_serve.py:1638 (resume_cause empty for guard park)
## Follow-ups captured
