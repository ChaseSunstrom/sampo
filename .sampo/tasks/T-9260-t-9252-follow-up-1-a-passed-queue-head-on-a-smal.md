---
id: T-9260
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T05:25:55Z
updated: 2026-12-01T05:25:55Z
asked: derived
---
# T-9252 follow-up: (1) a passed queue head on a small exclusive file plus a big shared…
## Raw request
> FIX: T-9252 follow-up: (1) a passed queue head on a small exclusive file plus a big shared file can now wait behind 16 later sharers of the big file once its small file frees (not indefinite; head is first each pick): reserve one share slot on a big file while a passed task names it, both in _passed_hit and the batch admission cap, test with 16 sharers; (2) _passed_on names the first passed task overlapping a big file, but only a passed folder/glob holds it: search only _in_lits owners for big files so the tally names the real blocker (serve.py _passed_on, test_serve UnlandedShare)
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
- 2026-12-01T05:25:55Z created
## Follow-ups captured
