---
id: T-6144
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T03:34:04Z
updated: 2026-11-26T01:51:05Z
asked: derived
inferred_deps: [T-5107]
inferred_why: T-5107: named in its request
batched_in: T-6763
---
# Captures fold into a planned task only when they belong to it: a capture that merely names a file in that task's scope folded 9 unrelated findings into T-5093 and 7 into T-5107 (land summary, test cache counts, parity research, guard false positive…), hiding them until a hand --drain
## Raw request
> Captures fold into a planned task only when they belong to it: a capture that merely names a file in that task's scope folded 9 unrelated findings into T-5093 and 7 into T-5107 (land summary, test cache counts, parity research, guard false positive…), hiding them until a hand --drain
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a capture naming only a file in a planned task's scope (no task id, no title-term overlap above a threshold) files its own task; a capture naming the task id or an unlanded lane's id still folds; sampo capture says which and why — verify with `python3 plugin/tests/run.py test_capture -k FoldOnlyWhenItBelongs`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-23T03:34:04Z created
- 2026-11-26T01:51:05Z batched into T-6763
## Follow-ups captured
