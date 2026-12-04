---
id: T-4615
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-14T07:32:02Z
updated: 2026-11-14T07:32:40Z
base: ee1939a4cb36310267fe505db39fa5913e7d7bb0
base_tree: f4a73a22a829df50c5f49a3595c9a48ff13afdae
predict_minutes: 39
predict_attempts: 1
plan0_at: 2026-11-14T07:32:05Z
plan0_scope: []
verified: ok
---
# Clear the stale git index.lock that blocks the T-4612 builder's commit
## Raw request
> Clear the stale git index.lock that blocks the T-4612 builder's commit
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the lane's index.lock is gone and git status in the lane works — verify with `test ! -e .git/worktrees/agent-aa29f8b4ed111be1e/index.lock`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] confirm no git process holds it, remove it
## Resume here
## Docs impact
## Verification evidence
- (step 1) `test ! -e .git/worktrees/agent-aa29f8b4ed111be1e/index.lock` → exit 0 · (no output) [ran] [tree f4a73a22a829] [world c30dcdb9a4] (2026-11-14T07:32:20Z)
- (ac 1) `test ! -e .git/worktrees/agent-aa29f8b4ed111be1e/index.lock` → exit 0 · reused: the same command passed on this tree and world at 2026-11-14T07:32:20Z [ran] [tree f4a73a22a829] [world c30dcdb9a4] (2026-11-14T07:32:34Z)
- (audit self) `checked no git process ran in the lane (pgrep count 0), the lock was 9 minutes old, removed it, git status in the lane lists the builder's 6 changed files` → no findings [tree f4a73a22a829] (2026-11-14T07:32:34Z)
## Log
- 2026-11-14T07:32:02Z created
- 2026-11-14T07:32:05Z focused
- 2026-11-14T07:32:05Z predicted from its closes: 39 min, 1 attempt(s)
- 2026-11-14T07:32:40Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3374 [FIX M, planned, 1 steps] A stale per-worktree index.lock (.git/worktrees/<lane>/index.lock, left by a killed…
- decision 2026-10-22: T-1405: an unreadable /proc process of ours keeps a stale index.lock only when it is a git; any other unreadable process doesn't block (31 of this h…
- T-1405 [FIX M, done, 4 steps] Crash hygiene: stack dumps for hung verbs, safe stale index.lock removal, a lock probe in doctor — lesson: A safety rule written as 'unknow…
- research rust-fast-path-design: Measured 2026-11-06 on this box (16 cores, load 5-18), niced, against a copy of the state [stale: mods/foreman-ui/hooks/register.tsx, plu…
- similar past tasks were M: consider --tier M
- the similar finished task took 4 steps
## Regression test
none: a one-off removal of a leftover lock file in a lane's git dir, no code changed; the general fix is T-4616
