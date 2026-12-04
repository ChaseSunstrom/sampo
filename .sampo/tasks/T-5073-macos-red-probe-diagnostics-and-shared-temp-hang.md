---
id: T-5073
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-19T05:10:03Z
updated: 2026-11-20T08:40:26Z
lane_branch: worktree-agent-ae19d1b0239979beb
base: fdf50b3b0d21fdb1db6d19c8e42cf4a5f22654ba
base_tree: 5594a56bf9146ca87688e933fa36dfbf583832d4
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-19T05:10:09Z
plan0_scope: []
---
# macOS red: probe diagnostics and shared-temp hang (T-5064 lane)
## Raw request
> macOS red: probe diagnostics and shared-temp hang (T-5064 lane)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] tests pass — verify with `python3 plugin/tests/run.py test_tmp_shared_runs`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] fix  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T05:10:03Z created
- 2026-11-19T05:10:09Z focused
- 2026-11-19T05:10:09Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-19T05:20:36Z dropped: throwaway task a CI-fix agent opened to pass the edit hook; its work is T-5064's
- 2026-11-20T08:40:26Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ae19d1b0239979beb (branch worktree-agent-ae19d1b0239979beb kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4728 [FIX M, done, 2 steps] Something removes other runs' folders directly under /tmp while they are in use:… — lesson: a run in a vanished folder ends 127 and reads a…
- T-4196 [FIX S, done, 1 steps] FIX: sampo doctor dies with 'refused: paused' when its daily model-pin probe is due on a paused machine, so every full gate run and lane tr…
- T-4268 [PERFORMANCE M, done, 5 steps] Tests cost part B (T-4266): a red run leaves a record; the per-class times are shared by every worktree — lesson: A record shared a…
- decision 2026-11-16: [costly] Parked T-4820 at a one-way, ambiguous step: test_cargo_disk.TheOldSharedFolder.test_tidy_lists_it_and_apply_removes_it (test_cargo_disk.py:…
