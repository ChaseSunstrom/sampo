---
id: T-7672
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-28T10:41:40Z
updated: 2026-12-01T04:13:35Z
asked: derived
inferred_deps: [T-7357]
inferred_why: T-7357: named in its request
done_in: T-8305
---
# Sampo capture appended a guard finding to T-7357 (review leftovers of T-2886) only…
## Raw request
> FIX: sampo capture appended a guard finding to T-7357 (review leftovers of T-2886) only because T-7357's scope lists .fm-scratch/**: a scope glob over Sampo's scratch tree should not pull unrelated captures; match a capture to a task's scope only on project files it names, never scratch or state globs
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
- 2026-11-28T10:41:40Z created
- 2026-11-29T23:25:37Z batched into T-8305
- 2026-12-01T04:13:35Z done in T-8305 (batch)
## Follow-ups captured
