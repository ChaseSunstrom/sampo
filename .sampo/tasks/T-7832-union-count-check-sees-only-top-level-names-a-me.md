---
id: T-7832
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T02:49:23Z
updated: 2026-11-30T09:31:18Z
asked: derived
done_in: T-8297
---
# Union count check sees only top-level names: a method or nested def added at one spot…
## Raw request
> Union count check sees only top-level names: a method or nested def added at one spot that repeats a method already in a class elsewhere in the same file passes _insertion_union and Python shadows it silently; extend the duplicate check into class bodies (from T-5937's audit)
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
- 2026-11-29T02:49:23Z created
- 2026-11-29T23:25:27Z batched into T-8297
- 2026-11-30T09:31:18Z done in T-8297 (batch)
## Follow-ups captured
