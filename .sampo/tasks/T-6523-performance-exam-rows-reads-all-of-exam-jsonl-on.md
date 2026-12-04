---
id: T-6523
type: PERFORMANCE
tier: S
status: captured
priority: normal
scope: [plugin/lib/sampo/measure.py]
depends_on: []
source: discovered
created: 2026-11-25T19:52:57Z
updated: 2026-11-26T01:50:50Z
asked: derived
inferred_deps: [T-6522]
inferred_why: T-6522: both cap and order the exam.jsonl reads
group: exam and yardstick file reading
batched_in: T-6735
---
# PERFORMANCE: exam_rows reads all of exam.jsonl on every long-horizon measure call with…
## Raw request
> PERFORMANCE: exam_rows reads all of exam.jsonl on every long-horizon measure call with no cap; cap it like the ledger's TAIL/MAXTAIL (T-5323 review)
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
- 2026-11-25T19:52:57Z created
- 2026-11-26T01:50:50Z batched into T-6735
## Follow-ups captured
