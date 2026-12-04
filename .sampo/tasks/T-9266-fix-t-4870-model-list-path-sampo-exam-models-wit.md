---
id: T-9266
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T05:46:56Z
updated: 2026-12-03T18:01:21Z
asked: derived
inferred_deps: [T-6649]
inferred_why: T-6649: named in its request
---
# FIX: T-4870 model list path: sampo exam models with one bench row has no test (only the…
## Raw request
> FIX: T-4870 model list path: sampo exam models with one bench row has no test (only the no-bench line is pinned; louhi.py:1615-1621) (intent review, T-6649)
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
- 2026-12-01T05:46:56Z created
- 2026-12-03T18:01:21Z dropped: duplicate of T-9362: its review findings on T-6649 name the same T-4870 gap (sampo exam models with a bench row is not asserted; only the no-bench line is pinned in test_exam.py:2782); T-9362 is still captured and carries it
## Follow-ups captured
