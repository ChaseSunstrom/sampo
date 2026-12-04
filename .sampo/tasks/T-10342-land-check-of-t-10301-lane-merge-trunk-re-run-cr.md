---
id: T-10342
type: FIX
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-12-03T12:43:20Z
updated: 2026-12-03T12:44:35Z
asked: derived
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
predict_minutes: 15
predict_attempts: 1
plan0_at: 2026-12-03T12:43:33Z
plan0_scope: []
paused_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
---
# Land check of T-10301 lane (merge trunk, re-run criteria, accept)
## Raw request
> Land check of T-10301 lane (merge trunk, re-run criteria, accept)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-10301 lane tip carries trunk and its three classes are green — verify with `python3 plugin/tests/run.py test_verify_check -k VerifyCheck`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] merge trunk into the lane, run criteria, accept  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T12:43:20Z created
- 2026-12-03T12:43:33Z focused
- 2026-12-03T12:43:33Z predicted from its closes: 15 min, 1 attempt(s)
- 2026-12-03T12:44:35Z paused: focus moved to T-10344
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6673 [FIX M, active, 8 steps] Batch: Sampo lane merge (single lane) has no f…; A merge train's 'criterion N is red in …; Sampo check --affected cuts … — lesson: A flak…
- T-10300 [FIX M, active, 3 steps] Trunk red: test_exam.LanesKind, test_split.ParentAllPartsClosed, test_macros.Accept
- T-6710 [FEATURE M, planned, 8 steps] Batch: Catch it earlier (T-3974): the T-2878 t…; Catch it earlier (T-3119): the train al…; Catch it earlier (T-4029): T… — lesson: A…
- decision 2026-11-27: [cites: T-5410 brief: the landed trunk is pushed] T-5410 acceptance criterion checks origin/main is an ancestor of the lane HEAD; a replayed push ne…
