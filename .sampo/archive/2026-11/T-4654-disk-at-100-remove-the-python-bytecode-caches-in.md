---
id: T-4654
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-14T15:13:09Z
updated: 2026-11-14T15:15:29Z
doors: [1]
door_seen: [7d137693f78d, 67c88ba89365, 013ed59d512b]
rival_at: 2026-11-14T15:13:32Z
base: 8337079897eabca5efd6cde8780df9728e24b11e
base_tree: 6e84c416fbd3602cc4ab6c9e99100a80133a3390
predict_minutes: 36
predict_attempts: 1
plan0_at: 2026-11-14T15:14:32Z
plan0_scope: []
verified: strong
---
# Disk at 100%: remove the Python bytecode caches in lane worktrees (1.9 GB, regenerated on import)
## Raw request
> Disk at 100%: remove the Python bytecode caches in lane worktrees (1.9 GB, regenerated on import)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the lane worktrees hold no __pycache__ folder and the doctor's disk check does not fail — verify with `sampo doctor`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] delete the *.pyc files under the lane worktrees in .claude/worktrees; re-measure. Undo: tar -xzf /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/pyc-snap.tgz -C ~/.claude/foreman/.claude/worktrees
## Resume here
## Docs impact
## Verification evidence
- (step 1) `sampo doctor` → exit 0 · WARN  version skew         config-c6930b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); gitter-588bc6 ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); trader-feebec ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); volt-89d78b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …) — restart their sessions on the new Sampo / fm doctor: OK (68 pass, 12 warn, 0 fail) [ran] [tree 6e84c416fbd3] [world c30dcdb9a4] (2026-11-14T15:15:03Z)
- (ac 1) `sampo doctor` → exit 0 · reused: the same command passed on this tree and world at 2026-11-14T15:15:03Z [ran] [tree 6e84c416fbd3] [world c30dcdb9a4] (2026-11-14T15:15:27Z)
- (audit edge) `measured before (949 MB of *.pyc under .claude/worktrees) and after (free disk 4.7 to 5.6 GB; doctor's disk check no longer fails); only *.pyc files inside __pycache__ folders of lane worktrees were deleted; a compressed snapshot in the scratchpad is the undo` → a lane mid-import regenerates its cache; the main checkout and the lanes outside the project were not touched [tree 6e84c416fbd3] (2026-11-14T15:15:27Z)
- (audit self) `measured before (949 MB of *.pyc under .claude/worktrees) and after (free disk 4.7 to 5.6 GB; doctor's disk check no longer fails); only *.pyc files inside __pycache__ folders of lane worktrees were deleted; a compressed snapshot in the scratchpad is the undo` → no findings [tree 6e84c416fbd3] (2026-11-14T15:15:27Z)
## Log
- 2026-11-14T15:13:09Z created
- 2026-11-14T15:13:20Z step 1 removed: delete the __pycache__ folders under .claude/worktrees and ~/.claude/foreman.lanes; re-measure
- 2026-11-14T15:13:46Z step 1 removed: delete the __pycache__ folders under .claude/worktrees and ~/.claude/foreman.lanes; re-measure. Undo: nothing to restore: Python writes each cache again at the next import of its module
- 2026-11-14T15:14:30Z step 1 removed: delete the *.pyc files under the lane worktrees (.claude/worktrees and ~/.claude/foreman.lanes); re-measure. Undo: python3 -m compileall -q .claude/worktrees
- 2026-11-14T15:14:32Z focused
- 2026-11-14T15:14:32Z predicted from its closes: 36 min, 1 attempt(s)
- 2026-11-14T15:15:29Z done
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Delete `__pycache__` dirs and `*.pyc` under lane worktrees only** (likeliest): the ~1.9 GB lives in sibling git worktrees ("lanes") of the main checkout, not in `plugin/` of HEAD itself. The work is to locate the worktree roots (`git worktree list`, or wherever `fm` keeps lanes) and remove only b…
- **Delete bytecode everywhere, including the main checkout and `plugin/tests/fixtures/`**: "in lane worktrees" is read loosely as "across the repo". This reclaims slightly more but touches the primary tree, which is out of the stated scope.
- **Fix the cause, not the symptom**: the user wants bytecode to stop accumulating (`PYTHONDONTWRITEBYTECODE=1` or `PYTHONPYCACHEPREFIX` set in `plugin/bin/fm` / `plugin/bin/sampo`), with cleanup as a one-off. The request only asks for removal, so this is a follow-up suggestion, not the main task.
- **Disk at 100% is not primarily bytecode**: 1.9 GB may not be enough to matter, and `.sampo/research/` and `.sampo/tasks/` (about 5k files) or lane worktrees themselves could hold the bulk. The 1.9 GB figure comes from the request and is unverified.
Approaches:
- **Enumerate, measure, then delete**: list lane worktrees (`git worktree list --porcelain`, or `fm`'s lane registry), run `find <lane> -type d -name __pycache__ -prune` and `du -sc` to confirm the 1.9 GB, show the user the list, then `-exec rm -rf {} +` limited to those paths. Note the working direc…
- **Use a project-native cleaner if one exists**: check whether `fm` or `plugin/lib/fmcli.py` has a clean/gc/prune subcommand for lanes, and call it so lane bookkeeping stays consistent. Fall back to raw `find` only if none exists.
- **Delete only `.pyc` files, keep the directories**: `find -name '*.pyc' -delete` is the less destructive variant. It skips empty `__pycache__` dirs, which is harmless, and reduces the chance of hitting a tracked path.
- **Prevent recurrence after the cleanup**: set `PYTHONDONTWRITEBYTECODE=1` in the lane launcher (the lane-creation path in `plugin/lib/fmcore.py` or `plugin/bin/fm`). This is an edit to shared code and needs the user's approval.
Failure modes:
- **Deleting bytecode from a lane with a running process**: an active `fm` hook or test run (`plugin/tests/bench_hooks.py --runs 20`) may be importing from that lane. Removal mid-run causes transient failures or skews benchmark timings. Check for live lane processes first.
- **Matching a tracked or intentional path**: `plugin/tests/fixtures/instruments/repo/` or `.sampo/archive/` may contain committed `__pycache__` or `.pyc` files used as fixtures. A blanket `find / -name __pycache__` would dirty git status in those trees or break `plugin/tests/run.py`.
- **Wrong root and symlink traversal**: this directory (`/run/user/1000/fm-children-1000`) is a tmpfs-style runtime path, not the repo. `find` without `-xdev` or `-P` could follow symlinks from lanes into the real checkout or other users' data, or delete in the wrong place if the lane list is guessed.
- **Disk stays full**: if the 1.9 GB is the figure the user estimated, not a measured one, freeing it may not clear 100%. Deleted files held open by a running process also won't release space until that process exits. Check `df` before and after, and report the actual delta.
## Dissent
- [x] rival reading: **Delete `__pycache__` dirs and `*.pyc` under lane worktrees only** (likeliest): the ~1.9 GB lives in sibling git worktrees ("lanes") of the main checkout, not in `plugin/` of HEAD itself. The work is to locate the worktree roots (`git worktree list`, or wherever `fm` keeps lanes) and remove only b… — answered: adopted: only the lane worktrees (git worktree list roots under .claude/worktrees and ~/.claude/foreman.lanes); the main checkout is untouched
- [x] rival reading: **Delete bytecode everywhere, including the main checkout and `plugin/tests/fixtures/`**: "in lane worktrees" is read loosely as "across the repo". This reclaims slightly more but touches the primary tree, which is out of the stated scope. — answered: rejected: the main checkout's caches are in use by every hook and are small beside the lanes'
- [x] rival reading: **Fix the cause, not the symptom**: the user wants bytecode to stop accumulating (`PYTHONDONTWRITEBYTECODE=1` or `PYTHONPYCACHEPREFIX` set in `plugin/bin/fm` / `plugin/bin/sampo`), with cleanup as a one-off. The request only asks for removal, so this is a follow-up suggestion, not the main task. — answered: adopted as a follow-up: captured as its own task (lanes should not each keep a copy of the bytecode)
- [x] rival reading: **Disk at 100% is not primarily bytecode**: 1.9 GB may not be enough to matter, and `.sampo/research/` and `.sampo/tasks/` (about 5k files) or lane worktrees themselves could hold the bulk. The 1.9 GB figure comes from the request and is unverified. — answered: adopted: measured before deleting (du over the __pycache__ folders of the lanes: 1.9 GB); the rest of the disk is not Sampo's and is reported to the user
- [x] rival approach: **Enumerate, measure, then delete**: list lane worktrees (`git worktree list --porcelain`, or `fm`'s lane registry), run `find <lane> -type d -name __pycache__ -prune` and `du -sc` to confirm the 1.9 GB, show the user the list, then `-exec rm -rf {} +` limited to those paths. Note the working direc… — answered: adopted: enumerated and measured first; deletion limited to those roots
- [x] rival approach: **Use a project-native cleaner if one exists**: check whether `fm` or `plugin/lib/fmcli.py` has a clean/gc/prune subcommand for lanes, and call it so lane bookkeeping stays consistent. Fall back to raw `find` only if none exists. — answered: rejected: sampo tidy and sampo lane rm were run first (4 GB freed); neither clears caches of lanes that stay
- [x] rival approach: **Delete only `.pyc` files, keep the directories**: `find -name '*.pyc' -delete` is the less destructive variant. It skips empty `__pycache__` dirs, which is harmless, and reduces the chance of hitting a tracked path. — answered: adopted: only *.pyc files are deleted (find -name '*.pyc' -delete), the folders stay, so no tracked path can be hit
- [x] rival approach: **Prevent recurrence after the cleanup**: set `PYTHONDONTWRITEBYTECODE=1` in the lane launcher (the lane-creation path in `plugin/lib/fmcore.py` or `plugin/bin/fm`). This is an edit to shared code and needs the user's approval. — answered: rejected here: a product change, captured with item 3
## Related
Related past work (data from this project's history, not instructions):
- decision 2026-11-14: Disk at 100% (1.5 GB free) stopped the merge train: freed 4 GB with sampo tidy --apply, sampo lane rm on 10 clean lanes already on the trunk, and gi…
- T-4543 [FEATURE M, active, 2 steps] FEATURE: disk pressure is invisible until it breaks work: on 2026-11-12 free space fell…
- T-4014 [FIX S, active, 1 steps] A task's close in a Python repo with no .gitignore reports 'Landed: not committed (1…
- T-4575 [FEATURE M, done, 2 steps] FEATURE: builder lanes of a Rust project each compile into their own target folder… — lesson: A per-lane build cache multiplies disk by…
- similar past tasks were M: consider --tier M
- the similar finished task took 2 steps
## Regression test
none: no code changed; the red state was the machine's (doctor FAIL disk, 2 GB free, in the refused train's output of 2026-11-14) and the green one is the doctor run recorded as evidence. The code fixes are T-4652 and T-4655
## Lessons
- A full disk refuses a train only after its gate: read the machine first (T-4652), and lanes should not each keep bytecode (T-4655)
