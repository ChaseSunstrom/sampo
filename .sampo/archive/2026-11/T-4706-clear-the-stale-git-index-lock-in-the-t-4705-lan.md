---
id: T-4706
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-15T10:58:00Z
updated: 2026-11-15T10:58:32Z
base: c5760a43c08fc31382e76f684f8d2776e566481b
base_tree: 3538d0738bd7bb2e9a30a71dae944ee0c391f1fb
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-15T10:58:02Z
plan0_scope: []
verified: strong
---
# Clear the stale git index.lock in the T-4705 lane's git folder (16 minutes old, no git process holds it) so its builder can commit
## Raw request
> Clear the stale git index.lock in the T-4705 lane's git folder (16 minutes old, no git process holds it) so its builder can commit
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the lock file is gone and the lane's git status runs — verify with `test ! -e .git/worktrees/agent-ab175f86d1d9e2fdd/index.lock`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] check no git process holds it, remove it
## Resume here
## Docs impact
## Verification evidence
- (step 1) `test ! -e .git/worktrees/agent-ab175f86d1d9e2fdd/index.lock` → exit 0 · (no output) [ran] [tree 3538d0738bd7] [world c30dcdb9a4] (2026-11-15T10:58:23Z)
- (ac 1) `test ! -e .git/worktrees/agent-ab175f86d1d9e2fdd/index.lock` → exit 0 · reused: the same command passed on this tree and world at 2026-11-15T10:58:23Z [ran] [tree 3538d0738bd7] [world c30dcdb9a4] (2026-11-15T10:58:27Z)
- (audit edge) `self: no git process named the lane; the lock was 16 minutes old; after removal the lane's git status runs and lists the builder's four files` → only the one lock file was removed; the lane's index and work are untouched [tree 3538d0738bd7] (2026-11-15T10:58:27Z)
- (audit self) `self: no git process named the lane; the lock was 16 minutes old; after removal the lane's git status runs and lists the builder's four files` → no findings [tree 3538d0738bd7] (2026-11-15T10:58:27Z)
## Log
- 2026-11-15T10:58:00Z created
- 2026-11-15T10:58:02Z focused
- 2026-11-15T10:58:02Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-15T10:58:32Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4616 [FIX S, done, 1 steps] A stale git index.lock in a lane's git dir (no git process alive, older than a minute)… — lesson: A cleanup that deletes on age alone is un…
- T-3374 [FIX M, planned, 1 steps] A stale per-worktree index.lock (.git/worktrees/<lane>/index.lock, left by a killed…
- T-4615 [FIX S, done, 1 steps] Clear the stale git index.lock that blocks the T-4612 builder's commit
- decision 2026-10-22: T-1405: an unreadable /proc process of ours keeps a stale index.lock only when it is a git; any other unreadable process doesn't block (31 of this h…
- similar finished tasks took 1–1 steps
## Regression test
none: a one-off removal of a leftover lock file; the missing product behaviour (Sampo clearing a stale lock in a lane's git folder itself) is captured as its own task
