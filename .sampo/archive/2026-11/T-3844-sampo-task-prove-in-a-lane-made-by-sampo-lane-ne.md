---
id: T-3844
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T05:17:39Z
updated: 2026-11-09T16:01:31Z
inferred_deps: [T-3842]
inferred_why: T-3842: named in its request
done_in: T-4069
---
# sampo task prove in a lane made by sampo lane new reports 'start tree + 0 test file(s)' and passes on the start tree for a test that was red before the fix (T-3841, T-3842 on 2026-11-08), so every FIX from a main-session lane needs a hand-written Regression test section
## Raw request
> sampo task prove in a lane made by sampo lane new reports 'start tree + 0 test file(s)' and passes on the start tree for a test that was red before the fix (T-3841, T-3842 on 2026-11-08), so every FIX from a main-session lane needs a hand-written Regression test section
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] in a lane from sampo lane new, focused there, with a test commit and a fix commit, prove copies the changed test file onto the lane's start commit, fails there and passes now — verify with `nice -n 10 python3 plugin/tests/run.py test_prove -k lane_new_lane`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] reproduce in test_prove: sampo lane new, focus in the lane, add a failing test plus its fix in one commit, run prove; find which root or base it reads (p.root of the lane vs the main checkout, meta base set at lane new vs focus)  <- CURRENT
2. [ ] fix the root or base it reads; T-3808's run.py-as-test case stays its own task
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-08T05:17:39Z created
- 2026-11-09T15:03:09Z 2026-11-09: T-4069 (a lane task's late start point is its fork, not HEAD) fixed one cause of '+0 test file(s)'; since then T-4067, T-4071 and T-4076, all in lanes from sampo lane new, proved red→green ('start tree + 1 test file(s)'); T-3841's own lane is gone, so recheck on the next FIX lane before closing this
- 2026-11-09T16:01:31Z done in T-4069: T-4069 made a lane task's late start point its fork; since then every lane prove (T-4067, T-4071, T-4076; on 2026-11-09 T-4074, T-3485, T-4086, T-4087) said 'start tree + 1 test file(s): exit 1' and red→green
## Follow-ups captured
