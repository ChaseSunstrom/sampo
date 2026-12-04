---
id: T-10337
type: CLEAN
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-12-03T12:42:46Z
updated: 2026-12-03T12:43:07Z
asked: derived
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-12-03T12:42:53Z
plan0_scope: []
paused_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
---
# Land T-3516 lane: merge trunk, verify, accept
## Raw request
> Land T-3516 lane: merge trunk, verify, accept
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3516 lane accepted — verify with `sampo task show T-3516`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] merge trunk into lane, verify, accept  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T12:42:46Z created
- 2026-12-03T12:42:53Z focused
- 2026-12-03T12:42:53Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-12-03T12:43:07Z paused: focus moved to T-10338
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-10300 [FIX M, active, 3 steps] Trunk red: test_exam.LanesKind, test_split.ParentAllPartsClosed, test_macros.Accept
- T-7666 [FIX M, blocked, 4 steps] Live land moves trunk on a compile and 6 shape modules: run the whole-tree scan classes and the batch's affected classes, base reds forg…
- T-6673 [FIX M, active, 8 steps] Batch: Sampo lane merge (single lane) has no f…; A merge train's 'criterion N is red in …; Sampo check --affected cuts … — lesson: A flak…
- decision 2026-11-30: T-5007: a big child's train lands on big/<PARENT> with the affected tests only; trunk's full gate and FOREMAN_FULL_GATE are not theirs
