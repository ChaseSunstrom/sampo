---
id: T-8986
type: CLEAN
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T18:18:21Z
updated: 2026-11-30T18:18:21Z
asked: derived
---
# test_doctor.py ends its classes after the if __name__ == '__main__' block (line ~983):…
## Raw request
> test_doctor.py ends its classes after the if __name__ == '__main__' block (line ~983): running the file directly skips about 20 classes; move the block to the end once their direct run is green
> (a follow-up captured on T-6693)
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
- 2026-11-30T18:18:21Z created
## Follow-ups captured
