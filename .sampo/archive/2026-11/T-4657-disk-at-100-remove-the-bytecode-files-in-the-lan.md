---
id: T-4657
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-14T15:24:50Z
updated: 2026-11-14T15:26:40Z
rival_at: 2026-11-14T15:25:07Z
doors: [1, 2]
base: 8337079897eabca5efd6cde8780df9728e24b11e
base_tree: 6e84c416fbd3602cc4ab6c9e99100a80133a3390
predict_minutes: 36
predict_attempts: 1
plan0_at: 2026-11-14T15:25:29Z
plan0_scope: []
verified: strong
---
# Disk at 100%: remove the bytecode files in the lanes outside the project and twelve old exam arm trees (about 3 GB, this session's own scratch)
## Raw request
> Disk at 100%: remove the bytecode files in the lanes outside the project and twelve old exam arm trees (about 3 GB, this session's own scratch)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the doctor's disk check does not fail — verify with `sampo doctor`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] delete the *.pyc files under ~/.claude/foreman.lanes. Undo: tar -xzf /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/pyc-lanes-snap.tgz -C ~/.claude/foreman.lanes
2. [x] delete goalfix-A B C D E F G H I K L and goalfix-L-cards under ~/.cache/claude-ops/merged (exam arms of 2026-11-11, their lanes since landed). Undo: tar -xzf /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/goalfix-snap.tgz -C ~/.cache/claude-ops/merged
## Resume here
## Docs impact
## Verification evidence
- (step 1) `sampo doctor` → exit 0 · WARN  version skew         config-c6930b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); gitter-588bc6 ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); trader-feebec ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); volt-89d78b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …) — restart their sessions on the new Sampo / fm doctor: OK (67 pass, 13 warn, 0 fail) [ran] [tree 6e84c416fbd3] [world c30dcdb9a4] (2026-11-14T15:26:30Z)
- (ac 1) `sampo doctor` → exit 0 · reused: the same command passed on this tree and world at 2026-11-14T15:26:30Z [ran] [tree 6e84c416fbd3] [world c30dcdb9a4] (2026-11-14T15:26:35Z)
- (step 2) `sampo doctor` → exit 0 · reused: the same command passed on this tree and world at 2026-11-14T15:26:30Z [ran] [tree 6e84c416fbd3] [world c30dcdb9a4] (2026-11-14T15:26:35Z)
- (audit edge) `both sets were listed, sized and archived to the scratchpad before removal (984 MB and 330 MB archives); only *.pyc files under the outside lanes folder and the twelve named arm trees were removed; free disk 4.6 to 7.2 GB` → no process used the arm trees; lanes regenerate bytecode on import; trees of unknown origin were left [tree 6e84c416fbd3] (2026-11-14T15:26:35Z)
- (audit self) `both sets were listed, sized and archived to the scratchpad before removal (984 MB and 330 MB archives); only *.pyc files under the outside lanes folder and the twelve named arm trees were removed; free disk 4.6 to 7.2 GB` → no findings [tree 6e84c416fbd3] (2026-11-14T15:26:35Z)
## Log
- 2026-11-14T15:24:50Z created
- 2026-11-14T15:25:29Z focused
- 2026-11-14T15:25:29Z predicted from its closes: 36 min, 1 attempt(s)
- 2026-11-14T15:25:33Z guard authorization added: rm-outside
- 2026-11-14T15:26:40Z done
## Follow-ups captured
## Regression test
none: no code changed; the red state is the machine's (doctor FAIL disk, recorded on T-4656) and the green one is the doctor run recorded as evidence
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: delete `__pycache__` dirs and `*.pyc` files in sibling "lanes" (other worktrees/child dirs next to the project, e.g. under `/run/user/1000/fm-children-1000`, not the repo at HEAD 83370798), plus delete twelve old "exam arm" trees that this session created as scratch (~3 GB). The "lanes" …
- "Outside the project" could mean outside the repo root while still being under `fm-children-1000`. In that case the cwd (not a git repo) is itself the lane area, and the pycache sweep must not touch `plugin/` in the main repo.
- "Twelve old" might mean the twelve oldest by mtime among more arm trees, not exactly the twelve that exist. "This session's own scratch" might mean only trees this session created, which means anything not provably session-made is off limits.
- Less likely: a general disk cleanup including `.sampo/archive/` or `.sampo/research/`. The request names only bytecode and arm trees, so this is out of scope.
Approaches:
- Inventory first, delete second: `find /run/user/1000/fm-children-1000 -maxdepth 3 -name '*arm*' -type d`, run `du -sh` on each, check mtimes and ownership, and print the candidate list. Confirm the list is exactly twelve and totals ~3 GB, then `rm -rf` those paths one by one (absolute paths, no glo…
- Bytecode sweep scoped by explicit root: `find <lane> -type d -name __pycache__ -prune -exec rm -rf {} +` and `find <lane> -name '*.pyc' -delete`, run per lane with a dry run (`-print`) beforehand. Skip the main repo's `plugin/lib/` and `plugin/tests/`.
- Provenance check for "this session's own": look for a manifest or marker (a session ID in the dir name, a creation log, or timestamps inside this session's window) and only delete trees matching it. Anything unmatched gets reported, not removed.
- Free space check as the stopping condition: run `df -h` before and after, and stop once usage is below 100% with margin, rather than deleting everything listed if bytecode alone frees enough.
Failure modes:
- The name pattern `*arm*` matches more than twelve dirs, or matches things like `farm`/`charm` or real project content. Deleting by pattern would then remove non-scratch work, and the count or size mismatch against "twelve / ~3 GB" is the signal to stop.
- Symlinked lanes or arm trees: `rm -rf` or `find -delete` following into a link target (e.g. a shared venv or the main repo's `plugin/`) removes files outside the intended set. Use `-xdev`, don't follow symlinks, and check with `readlink -f`.
- A full disk (and `/run/user` is typically tmpfs) means writes fail. If the lanes hold live processes' working dirs, removing trees under an active run breaks it, and `fm doctor` or `fm replay` state may point at the deleted paths. Check with `fuser`/`lsof` before deleting.
- Deleting the bytecode in lanes that are a running test's import path, or pycache inside the main repo by overbroad `find` root, causes slow recompiles or touches tracked-adjacent dirs. The map says the repo has `plugin/tests/fixtures/` that may ship intentional `.pyc` fixtures, which a blanket `*.p…
## Dissent
- [x] rival reading: Likeliest: delete `__pycache__` dirs and `*.pyc` files in sibling "lanes" (other worktrees/child dirs next to the project, e.g. under `/run/user/1000/fm-children-1000`, not the repo at HEAD 83370798), plus delete twelve old "exam arm" trees that this session created as scratch (~3 GB). The "lanes" … — answered: adopted with the real places: *.pyc files under ~/.claude/foreman.lanes, and the twelve named folders under ~/.cache/claude-ops/merged
- [x] rival reading: "Outside the project" could mean outside the repo root while still being under `fm-children-1000`. In that case the cwd (not a git repo) is itself the lane area, and the pycache sweep must not touch `plugin/` in the main repo. — answered: adopted: the main checkout and the project's own plugin tree are not touched; the sweep's root is the outside lanes folder only
- [x] rival reading: "Twelve old" might mean the twelve oldest by mtime among more arm trees, not exactly the twelve that exist. "This session's own scratch" might mean only trees this session created, which means anything not provably session-made is off limits. — answered: adopted: the twelve are named one by one (all the goalfix-* folders there, made on 2026-11-11 by this work's own scripts build_arm*.sh in the ops cache); nothing is chosen by age or pattern
- [x] rival reading: Less likely: a general disk cleanup including `.sampo/archive/` or `.sampo/research/`. The request names only bytecode and arm trees, so this is out of scope. — answered: rejected: out of scope
- [x] rival approach: Inventory first, delete second: `find /run/user/1000/fm-children-1000 -maxdepth 3 -name '*arm*' -type d`, run `du -sh` on each, check mtimes and ownership, and print the candidate list. Confirm the list is exactly twelve and totals ~3 GB, then `rm -rf` those paths one by one (absolute paths, no glo… — answered: adopted: listed and sized first (2.0 GB of arm trees, 984 MB of bytecode), no process uses them
- [x] rival approach: Bytecode sweep scoped by explicit root: `find <lane> -type d -name __pycache__ -prune -exec rm -rf {} +` and `find <lane> -name '*.pyc' -delete`, run per lane with a dry run (`-print`) beforehand. Skip the main repo's `plugin/lib/` and `plugin/tests/`. — answered: adopted: only *.pyc files inside __pycache__ folders, by find -delete under that one root
- [x] rival approach: Provenance check for "this session's own": look for a manifest or marker (a session ID in the dir name, a creation log, or timestamps inside this session's window) and only delete trees matching it. Anything unmatched gets reported, not removed. — answered: adopted: provenance is the build scripts in the same ops cache that name each tree; the trees with unknown origin (probe-*, trunk-c6, trunk-c7, trunk-4445) stay
- [x] rival approach: Free space check as the stopping condition: run `df -h` before and after, and stop once usage is below 100% with margin, rather than deleting everything listed if bytecode alone frees enough. — answered: rejected: free space fell from 5.6 to 4.6 GB within minutes of the last clean-up, so the margin is needed; free space is measured before and after
## Related
Related past work (data from this project's history, not instructions):
- T-4656 [FIX S, active, 1 steps] Disk at 100%: remove eleven exported trunk snapshots from this session's exam scratch (1.5 GB, plain exports of commits in the repo)
- T-4016 [FIX S, done, 1 steps] GitLab box disk: the JARVIS project's package registry holds about 24 GB and grows 1-2… — lesson: a CI artefact store needs a retention rul…
- decision 2026-11-14: [costly] Removed eleven exported trunk snapshots (1.5 GB) of this session's own exam scratch outside the project, setting the rm-outside grant on T-…
- T-4543 [FEATURE M, active, 2 steps] FEATURE: disk pressure is invisible until it breaks work: on 2026-11-12 free space fell…
- the similar finished task took 1 steps
## Lessons
- Free space that is won back is spent again within minutes on a full disk: the durable fixes are T-4652 (read the machine first) and T-4655 (no bytecode per lane)
