---
id: T-10344
type: FIX
tier: S
status: active
priority: normal
scope: []
depends_on: []
source: user
created: 2026-12-03T12:44:30Z
updated: 2026-12-03T17:00:27Z
asked: derived
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
predict_minutes: 15
predict_attempts: 1
plan0_at: 2026-12-03T12:44:34Z
plan0_scope: []
predict_noted: 2026-12-03T17:18:26Z
---
# Land T-10299 lane: merge trunk into its lane and accept
## Raw request
> Land T-10299 lane: merge trunk into its lane and accept
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-10299 lane accepted — verify with `sampo task show T-10299`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] merge trunk into lane, verify, accept  <- CURRENT
## Resume here
<!-- auto -->
- 2026-12-03T17:00:27Z step 1/1: merge trunk into lane, verify, accept
- git: foreman/build; 0 uncommitted
- touched since last checkpoint: ~/.cache/claude-ops/night/plans/ship-4000.json, ~/.cache/claude-ops/night/plans/ship-4002.json, ~/.cache/claude-ops/night/plans/ship-4007.json, ~/.cache/claude-ops/night/plans/ship-4001.json, ~/.cache/claude-ops/night/plans/ship-4008.json, ~/.cache/claude-ops/night/plans/ship-4013.json, ~/.cache/claude-ops/night/plans/ship-4009.json, ~/.cache/claude-ops/night/plans/ship-4006.json, ~/.cache/claude-ops/night/plans/ship-4012.json, ~/.cache/claude-ops/night/plans/ship-4011.json, ~/.cache/claude-ops/night/plans/ship-4003.json, ~/.cache/claude-ops/night/notes/ship-4015.md, ~/.cache/claude-ops/night/notes/T-10438.md, ~/.cache/claude-ops/night/notes/T-10443.md, ~/.cache/claude-ops/night/notes/T-10442.md
## Docs impact
## Verification evidence
## Log
- 2026-12-03T12:44:30Z created
- 2026-12-03T12:44:34Z focused
- 2026-12-03T12:44:34Z predicted from its closes: 15 min, 1 attempt(s)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-10300 [FIX M, active, 3 steps] Trunk red: test_exam.LanesKind, test_split.ParentAllPartsClosed, test_macros.Accept
- T-9049 [FIX M, blocked, 9 steps] Bottlenecks round 2: union-file leases, merged-not-done closes, L briefs, andon brief check, trunk-red auto-fixer, ando… — lesson: A rat…
- T-6659 [FIX L, blocked, 9 steps] Batch: An active task's focus dropped without …; Merge train probes run each lane on the…; T-4487 follow-ups: a securit… — lesson: a fix…
- decision 2026-11-30: T-5007: lane accept's land path (_land_trains) is not routed to big/<PARENT> in this slice; lane merge and _merge_gated are
