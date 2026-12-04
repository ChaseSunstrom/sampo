---
id: T-9825
type: CLEAN
tier: L
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-12-02T01:10:59Z
updated: 2026-12-03T06:11:46Z
asked: derived
inferred_deps: [T-6817]
inferred_why: T-6817: named in its request
---
# CLEAN: calls.jsonl rows store the caller twice (via and caller); decide one field name…
## Raw request
> CLEAN: calls.jsonl rows store the caller twice (via and caller); decide one field name and migrate call_stats/rank readers (T-6817 review; via kept for T-5613 rows)
> (a follow-up captured on T-6817)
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
- 2026-12-02T01:10:59Z created
- 2026-12-03T06:11:46Z dropped: duplicate of T-9370: same CLEAN (calls.jsonl via/caller double field, T-6817 review); T-9370 is the older one and carries the scope
## Follow-ups captured
