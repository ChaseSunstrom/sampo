---
id: T-9676
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/recover.py, plugin/tests/test_lanes.py]
depends_on: []
source: discovered
created: 2026-12-01T20:57:19Z
updated: 2026-12-01T21:01:12Z
asked: derived
rival_at: 2026-12-01T20:58:50Z
rival_split: true
builder: 2026-12-01T21:01:12Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
inferred_deps: [T-5004, T-5008, T-5012]
inferred_why: T-5004: named in its request; T-5008: named in its request; T-5012: named in its request
---
# A lane record whose worktree folder is gone holds its task forever: the runner skips it as 'has a lane' and lane recover does not re-attach the kept branch (T-5004, T-5008, T-5012 sat blocked behind 40 tasks)
## Raw request
> A lane record whose worktree folder is gone holds its task forever: the runner skips it as 'has a lane' and lane recover does not re-attach the kept branch (T-5004, T-5008, T-5012 sat blocked behind 40 tasks)
## Interpretation
Reading 1 (taken): a lane record whose worktree folder no longer exists still marks its task as in a lane, so the runner skips it and lane recover does nothing; recover must re-create the worktree from the kept foreman/T-N branch (or drop the record when the branch is gone or merged) and brief it. Reading 2 (ruled out): the record should simply be deleted and the task restarted from scratch; ruled out because the kept branches of T-5004, T-5008 and T-5012 held finished work that re-attaching saved.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A lane record with a missing folder and a kept branch is re-attached and briefed by lane recover — verify with `python3 plugin/tests/run.py test_lanes -k MissingWorktree`
- [ ] A record with a missing folder and no branch is dropped and the task returns to planned — verify with `python3 plugin/tests/run.py test_lanes -k MissingWorktree`
## Non-goals
## Approach (options → choice → why)
1. In lane recover and the runner's lane sweep, for each record whose path is missing: branch present and ahead of the trunk → git worktree add from it and re-brief; branch merged or missing → drop the record and return the task to planned; fails if: two sweeps race on one record, so take the lane's lock first. 2. Use what exists: lanes.remove with keep=True already drops a record while keeping its branch, and lane recover already re-briefs a kept branch; chain the two for missing folders; fails if: remove's own checks need the folder present. 3. Prevent it: forbid deleting a worktree folder without its record (the clean-stop path); fails if: a reboot or a manual delete still orphans records. 4. Do less: print the orphan records in lane list for the lead; fails if: nobody acts, as these three sat behind 40 tasks. Choice 1 (70%) using 2's parts: it repairs every orphan whatever deleted the folder, and 3 is captured as a follow-up.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Failing tests on a fixture repo for both cases  <- CURRENT
2. [ ] Re-attach or drop in recover and the runner sweep
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k MissingWorktree` → ✗ exit 1 · run.py: no test matches test_lanes with -k MissingWorktree [ran] [world c30dcdb9a4] (2026-12-01T21:00:59Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k MissingWorktree` → ✗ exit 1 · run.py: no test matches test_lanes with -k MissingWorktree [ran] [world c30dcdb9a4] (2026-12-01T21:00:59Z)
## Log
- 2026-12-01T20:57:19Z created
- 2026-12-01T21:01:12Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9676.builder.md
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- Most likely: in `plugin/lib/sampo/lanes.py`, a lane record stores `task`, `branch`, and a worktree path; after the folder is deleted, the lane predicate used by the runner (`has_lane` / `lane_for_task`) still returns the record, so T-5004 is skipped as lane-held, and `lane recover` in `plugin/lib/f…
- Alternate: the real stale state is git worktree metadata, not just the checkout folder: the folder is gone but `.git/worktrees/<name>` or `git worktree list` still points at the lane, so `lane recover` must run `git worktree repair`/`prune` before re-attaching the kept branch.
- Alternate: “has a lane” is a scheduler lock on the task record itself, in `plugin/lib/sampo/core.py` or task state under `.sampo/tasks`; the lane record can be dead, but the task’s `lane_id` is never cleared, so the runner keeps skipping it.
- Alternate: “kept branch” means a branch preserved for the task but not currently checked out; the expected behavior is to recreate the worktree from that exact branch, not delete the lane record or reassign the task.
Approaches:
- Add a liveness check to the lane record in `plugin/lib/sampo/lanes.py`, e.g. `Lane.worktree_live()`, that validates the worktree directory and its `git worktree list --porcelain` entry, and make the runner’s lane lookup return false when `worktree_live()` is false.
- Extend `lane recover` in `plugin/lib/fmcli.py` / `plugin/lib/sampo/cli.py`: if `worktree_live()` is false and `record.branch` still exists, run `git worktree repair` for stale metadata or `git worktree add` to recreate the folder, then mark the lane active again.
- Add `prune_dead_lanes()` in `plugin/lib/sampo/lanes.py` and call it from the runner preflight in `plugin/lib/sampo/core.py`; it should release the task’s lane lock for missing worktrees so T-5004, T-5008, and T-5012 become schedulable.
- Add a regression in `plugin/tests/e2e/roundtrip.py` that creates a lane, deletes its worktree folder, asserts the runner no longer reports the task as lane-held, then asserts `lane recover` re-attaches the original branch without changing the task’s intended branch.
Failure modes:
- A fix that deletes the lane record when `worktree_live()` is false may clear T-5004’s `branch` reference instead of re-attaching it, turning a blocked task into lost lane state.
- Checking only the checkout directory misses stale `.git/worktrees/<name>` metadata, so `git worktree add` in `lane recover` can fail and the lane remains active.
- If the runner caches lane state from startup in `plugin/lib/sampo/core.py` or `plugin/lib/fmcli.py`, new liveness checks in `lanes.py` will not affect a running process, leaving T-5004 blocked until restart.
- Re-attaching by task name rather than `record.branch` can check out the wrong task branch, leaving the kept branch unattached and the lane still unable to resume T-5004.
## Dissent
- [x] rival reading: Most likely: in `plugin/lib/sampo/lanes.py`, a lane record stores `task`, `branch`, and a worktree path; after the folder is deleted, the lane predicate used by the runner (`has_lane` / `lane_for_task`) still returns the record, so T-5004 is skipped as lane-held, and `lane recover` in `plugin/lib/f… — answered: adopted: this is reading 1; the builder confirms the exact predicate the runner uses before changing it
- [x] rival reading: Alternate: the real stale state is git worktree metadata, not just the checkout folder: the folder is gone but `.git/worktrees/<name>` or `git worktree list` still points at the lane, so `lane recover` must run `git worktree repair`/`prune` before re-attaching the kept branch. — answered: adopted: run git worktree prune (or repair) before git worktree add, else add refuses the stale admin entry
- [x] rival reading: Alternate: “has a lane” is a scheduler lock on the task record itself, in `plugin/lib/sampo/core.py` or task state under `.sampo/tasks`; the lane record can be dead, but the task’s `lane_id` is never cleared, so the runner keeps skipping it. — answered: adopted: clear any task-side lane marker along with the record, so both views agree
- [x] rival reading: Alternate: “kept branch” means a branch preserved for the task but not currently checked out; the expected behavior is to recreate the worktree from that exact branch, not delete the lane record or reassign the task. — answered: adopted: re-create the worktree from that exact foreman/T-N branch; the task keeps its branch
- [x] rival approach: Add a liveness check to the lane record in `plugin/lib/sampo/lanes.py`, e.g. `Lane.worktree_live()`, that validates the worktree directory and its `git worktree list --porcelain` entry, and make the runner’s lane lookup return false when `worktree_live()` is false. — answered: adopted: a liveness check (folder plus worktree list entry) is the test recover and the runner both call
- [x] rival approach: Extend `lane recover` in `plugin/lib/fmcli.py` / `plugin/lib/sampo/cli.py`: if `worktree_live()` is false and `record.branch` still exists, run `git worktree repair` for stale metadata or `git worktree add` to recreate the folder, then mark the lane active again. — answered: adopted: this is option 1 in recover; the code lives in plugin/lib/sampo/lanes.py and recover.py, not fmcli.py
- [x] rival approach: Add `prune_dead_lanes()` in `plugin/lib/sampo/lanes.py` and call it from the runner preflight in `plugin/lib/sampo/core.py`; it should release the task’s lane lock for missing worktrees so T-5004, T-5008, and T-5012 become schedulable. — answered: rejected: releasing the lock alone loses the kept branch work; re-attach first, drop only when the branch is gone or merged
- [x] rival approach: Add a regression in `plugin/tests/e2e/roundtrip.py` that creates a lane, deletes its worktree folder, asserts the runner no longer reports the task as lane-held, then asserts `lane recover` re-attaches the original branch without changing the task’s intended branch. — answered: adopted in part: the regression goes in plugin/tests/test_lanes.py (MissingWorktree) on a fixture repo, not the e2e roundtrip
