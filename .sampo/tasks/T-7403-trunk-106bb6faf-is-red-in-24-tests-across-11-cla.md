---
id: T-7403
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-27T16:48:44Z
updated: 2026-11-30T19:50:33Z
asked: derived
done_in: T-8416
---
# Trunk 106bb6faf is red in 24 tests across 11 classes of the linked set…
## Raw request
> FIX!: trunk 106bb6faf is red in 24 tests across 11 classes of the linked set (test_lane_brief.AlreadyTrue x9, test_lanes.DerivedChangelog x2, test_lanes.LaneStart lock timeout, test_lanes.Lanes lane-without-edit, test_lanes.RecoverAfterStop, test_doctor.Checks + CodeTreeDocs self docs, test_bench_hooks.HotPathImports heavy module, test_selfcheck stop skips event scan, test_suite_hygiene DeadFunctions + inherited methods, test_train.EveryPathToTrunkIsReviewed call sites + ExcuseSitesKnownRed, test_train_worktree_gone.SideTrees post-merge verify); every close linked to them is refused; bisect each to its merge and fix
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
- 2026-11-27T16:48:44Z created
- 2026-11-29T23:27:50Z batched into T-8416
- 2026-11-30T19:50:33Z done in T-8416 (batch)
## Follow-ups captured
