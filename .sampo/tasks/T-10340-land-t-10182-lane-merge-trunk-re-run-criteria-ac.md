---
id: T-10340
type: CLEAN
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-12-03T12:43:09Z
updated: 2026-12-03T12:43:33Z
asked: derived
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-12-03T12:43:21Z
plan0_scope: []
paused_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
---
# Land T-10182 lane: merge trunk, re-run criteria, accept
## Raw request
> Land T-10182 lane: merge trunk, re-run criteria, accept
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-10182 lane accepted at a tip holding trunk — verify with `git merge-base --is-ancestor foreman/build worktree-agent-a5166ca7b7767ccc1`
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
- 2026-12-03T12:43:09Z created
- 2026-12-03T12:43:21Z focused
- 2026-12-03T12:43:21Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-12-03T12:43:33Z paused: focus moved to T-10342
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6673 [FIX M, active, 8 steps] Batch: Sampo lane merge (single lane) has no f…; A merge train's 'criterion N is red in …; Sampo check --affected cuts … — lesson: A flak…
- T-10300 [FIX M, active, 3 steps] Trunk red: test_exam.LanesKind, test_split.ParentAllPartsClosed, test_macros.Accept
- T-9049 [FIX M, blocked, 9 steps] Bottlenecks round 2: union-file leases, merged-not-done closes, L briefs, andon brief check, trunk-red auto-fixer, ando… — lesson: A rat…
- decision 2026-11-27: [cites: T-5410 brief: the landed trunk is pushed] T-5410 acceptance criterion checks origin/main is an ancestor of the lane HEAD; a replayed push ne…
