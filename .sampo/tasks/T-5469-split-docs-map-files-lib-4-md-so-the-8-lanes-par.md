---
id: T-5469
type: CLEAN
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-21T21:08:59Z
updated: 2026-11-27T14:53:43Z
base: 8d833120842443d35d530680b4e15249b7686eb8
base_tree: 6d5c3aa15b2f98410d1d11069b12d64aa3047892
predict_minutes: 13
predict_attempts: 1
plan0_at: 2026-11-21T21:09:02Z
plan0_scope: []
paused_tree: e6103fce75a030dadd5c3cd77fc5b87db8184650
done_in: T-6754
---
# Split docs/map/files-lib-4.md so the 8 lanes parked on its cap land
## Raw request
> Split docs/map/files-lib-4.md so the 8 lanes parked on its cap land
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] files-lib-4.md and the new files-lib-8.md are each under the 90000-byte cap, every moved module's MASTER.md line links files-lib-8, and doctor's map checks pass — verify with `python3 plugin/tests/run.py test_gitattributes_union test_doctor`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] split it with a block of entries no open lane touches, after the running train ends  <- CURRENT
## Resume here
<!-- auto -->
- 2026-11-21T21:18:03Z step 1/1: split it with a block of entries no open lane touches, after the running train ends
- git: foreman/build; 0 uncommitted
- touched since last checkpoint: /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/spot.sh
- failures met: ls: cannot access 'map_protect.py': no such file or directory
## Docs impact
## Verification evidence
## Log
- 2026-11-21T21:08:59Z created
- 2026-11-21T21:09:02Z focused
- 2026-11-21T21:09:02Z predicted from its closes: 13 min, 1 attempt(s)
- 2026-11-21T21:18:43Z paused: focus moved to T-5470
- 2026-11-26T01:51:00Z batched into T-6754
- 2026-11-27T14:53:43Z done in T-6754 (batch)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5467 [FIX M, planned, 3 steps] A train splits a docs/map shard its merges take over the cap instead of parking the lanes
- T-4907 [CLEAN S, done, 1 steps] Split docs/map/files-lib-4.md: the train and lane-land block moves to files-lib-6.md (T-3303 parked on 667 bytes of room)
- T-4375 [FEATURE M, done, 3 steps] FEATURE: a lane that conflicts with main only in docs/map/*.md is not parked by the… — lesson: A conflict gate has more than one door (…
- decision 2026-11-14: [costly] Parked T-4654 at a one-way, ambiguous step: delete the *.pyc files under the lane worktrees (.claude/worktrees and ~/.claude/foreman.lanes)…
- similar finished tasks took 1–3 steps
