---
id: T-10419
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T15:38:17Z
updated: 2026-12-03T15:38:41Z
asked: derived
---
# Done-but-leftover lanes: auto-clean regenerable files, commit the rest to the kept branch, and stop counting them as hand closes
## Raw request
> Done-but-leftover lanes: auto-clean regenerable files, commit the rest to the kept branch, and stop counting them as hand closes
## Interpretation
Reading 1 (chosen): a done task whose branch is merged leaves its lane behind when the lane holds only regenerable ignored files (ANDON.md, __pycache__) or uncommitted work, and the land re-announces 'its lane stays' on every pass (about 2,195 lines for T-8848 and T-9057), inflating the hand-close headline by about a third; _close's done branch must clear the regenerable files, commit the rest to the kept branch, remove the lane, and leave these out of the hand-close count. Reading 2 (ruled out): skip the hold for every done task, because about 2,000 of the announcements are real unmerged work (the T-6970 done-unmerged guard in lanes.remove) and skipping would drop it.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A merged done task's lane holding only ANDON.md or __pycache__ is removed in one pass and never re-announced as 'its lane stays' — verify with `python3 plugin/tests/run.py test_train -k DoneLeftoverLane`
- [ ] A merged done task's lane holding uncommitted work has it committed to the kept branch, then the lane is removed; the leftover is not counted in the hand-close headline — verify with `python3 plugin/tests/run.py test_train -k DoneLeftoverLane`
## Non-goals
## Approach (options → choice → why)
Option 1: in train._close's done branch, before lanes.remove, for a lane whose branch is merged on trunk delete regenerable ignored files, WIP-commit remaining uncommitted tracked work onto the kept branch, then remove; return a leftover marker the hand-close count and _hand_close_lines skip. Likely outcome: merged lanes vanish in one pass, no repeat announcements, count falls by about a third. Option 2: use-what-exists: lanes.remove already drops regenerable caches and a lone ANDON.md note (T-5807, T-5907, T-9570) and lanes.resume already WIP-commits dirty files; reuse those helpers for the done branch instead of new code. Likely outcome: small diff, same behaviour as Option 1. Option 3: do-less: only dedupe the announcement so each lane is printed once. fails if: the lanes still sit on disk and the headline count stays inflated. Option 4: skip the hold for all done tasks. fails if: it drops about 2,000 real unmerged lanes' work. Choice 2 (75%): reuse the existing helpers inside the done branch, gated on the branch being merged, so unmerged work is never touched.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Failing tests on a fixture repo: a done+merged lane with only ANDON.md/__pycache__, one with uncommitted tracked work, one unmerged (must stay), and the hand-close count line  <- CURRENT
2. [ ] train._close done branch (train.py ~6828) and lanes.remove: clear regenerable ignored files, WIP-commit uncommitted work to the kept branch before removal, never touch an unmerged branch
3. [ ] Leave these leftovers out of the hand-close count and group lines (_hand_close_lines), announce each lane once; run test_train and test_lanes
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_train -k DoneLeftoverLane` → ✗ exit 1 · run.py: no test matches test_train with -k DoneLeftoverLane [ran] [world c30dcdb9a4] (2026-12-03T15:38:41Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k DoneLeftoverLane` → ✗ exit 1 · run.py: no test matches test_train with -k DoneLeftoverLane [ran] [world c30dcdb9a4] (2026-12-03T15:38:41Z)
## Log
- 2026-12-03T15:38:17Z created
## Follow-ups captured
