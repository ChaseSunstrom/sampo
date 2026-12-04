---
id: T-4656
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-14T15:16:35Z
updated: 2026-11-14T15:27:38Z
rival_at: 2026-11-14T15:16:50Z
doors: [1]
base: 8337079897eabca5efd6cde8780df9728e24b11e
base_tree: 6e84c416fbd3602cc4ab6c9e99100a80133a3390
predict_minutes: 36
predict_attempts: 1
plan0_at: 2026-11-14T15:17:04Z
plan0_scope: []
paused_tree: 6e84c416fbd3602cc4ab6c9e99100a80133a3390
verified: strong
---
# Disk at 100%: remove eleven exported trunk snapshots from this session's exam scratch (1.5 GB, plain exports of commits in the repo)
## Raw request
> Disk at 100%: remove eleven exported trunk snapshots from this session's exam scratch (1.5 GB, plain exports of commits in the repo)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the eleven folders are gone and the doctor's disk check does not fail — verify with `sampo doctor`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] delete trunk-02b1 trunk-04f8 trunk-40e9 trunk-4425 trunk-5f4f trunk-b874 lane-4566 lane-4571 m4252 m4359 mainonly under ~/.cache/claude-ops/merged. Undo: tar -xzf /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/exam-trees-snap.tgz -C ~/.cache/claude-ops/merged
## Resume here
## Docs impact
## Verification evidence
- (step 1) `sampo doctor` → ✗ exit 1 · FAIL  disk                 5 GB free (0%) on the disk holding Sampo's state: hooks and builders fail when it fills; Sampo could free: lane build output (1 target folder, shared) 8.7 GB, lane build output (10 target folders) 3.8 GB, no-task lane merge70 428.0 MB, done lane T-0663 15.4 MB, done lane T-0662 15.4 MB, 17 left out (sampo tidy --apply removes the lanes); builder worktrees: foreman 41, volt 18, kith 4 (git worktree list; fm lane rm the merged ones) / fm doctor: FAILED (67 pass, 12 warn, 1 fail) [ran] [tree 6e84c416fbd3] [world c30dcdb9a4] (2026-11-14T15:19:22Z)
- (ac 1) `sampo doctor` → ✗ exit 1 · FAIL  disk                 5 GB free (0%) on the disk holding Sampo's state: hooks and builders fail when it fills; Sampo could free: lane build output (1 target folder, shared) 8.7 GB, lane build output (10 target folders) 3.8 GB, no-task lane merge70 428.0 MB, done lane T-0663 15.4 MB, done lane T-0662 15.4 MB, 17 left out (sampo tidy --apply removes the lanes); builder worktrees: foreman 41, volt 18, kith 4 (git worktree list; fm lane rm the merged ones) / fm doctor: FAILED (67 pass, 12 warn, 1 fail) [ran] [tree 6e84c416fbd3] [world c30dcdb9a4] (2026-11-14T15:19:41Z)
- (step 1) `sampo doctor` → ✗ exit 1 · FAIL  disk                 5 GB free (0%) on the disk holding Sampo's state: hooks and builders fail when it fills; Sampo could free: lane build output (1 target folder, shared) 8.7 GB, lane build output (10 target folders) 3.8 GB, no-task lane merge70 428.0 MB, done lane T-0663 15.4 MB, done lane T-0662 15.4 MB, 17 left out (sampo tidy --apply removes the lanes); builder worktrees: foreman 41, volt 18, kith 4 (git worktree list; fm lane rm the merged ones) / fm doctor: FAILED (67 pass, 12 warn, 1 fail) [ran] [tree 6e84c416fbd3] [world c30dcdb9a4] (2026-11-14T15:19:41Z)
- (step 1) `sampo doctor` → exit 0 · WARN  version skew         config-c6930b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); gitter-588bc6 ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); trader-feebec ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); volt-89d78b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …) — restart their sessions on the new Sampo / fm doctor: OK (67 pass, 13 warn, 0 fail) [ran] [tree 6e84c416fbd3] [world c30dcdb9a4] (2026-11-14T15:27:28Z)
- (ac 1) `sampo doctor` → exit 0 · reused: the same command passed on this tree and world at 2026-11-14T15:27:28Z [ran] [tree 6e84c416fbd3] [world c30dcdb9a4] (2026-11-14T15:27:34Z)
- (audit edge) `the eleven folders were listed, sized (1.5 GB), checked for a .git entry and for files beyond the repo's own, archived (203 MB compressed, in the scratchpad) and then removed by name; the grant was set on this task alone for these paths` → no process or git worktree used them [tree 6e84c416fbd3] (2026-11-14T15:27:34Z)
- (audit self) `the eleven folders were listed, sized (1.5 GB), checked for a .git entry and for files beyond the repo's own, archived (203 MB compressed, in the scratchpad) and then removed by name; the grant was set on this task alone for these paths` → no findings [tree 6e84c416fbd3] (2026-11-14T15:27:34Z)
## Log
- 2026-11-14T15:16:35Z created
- 2026-11-14T15:17:04Z focused
- 2026-11-14T15:17:04Z predicted from its closes: 36 min, 1 attempt(s)
- 2026-11-14T15:17:05Z guard authorization added: rm-outside
- 2026-11-14T15:25:29Z paused: focus moved to T-4657
- 2026-11-14T15:27:38Z done
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: delete the eleven exported trunk-snapshot directories sitting in this session's exam scratch area (under or near `/run/user/1000/fm-children-1000`), about 1.5 GB total, to free space on a full tmpfs/`/run/user/1000`. The target is only those plain exports, not the repo.
- The "snapshots" are git worktrees or `git archive` exports registered with the repo (e.g. `git worktree list`). Removal then needs `git worktree remove`/`prune` rather than a bare `rm -rf`, or the repo keeps stale metadata.
- The user wants disk space freed generally, and these eleven are just the example. That would mean also clearing caches or `.sampo/archive/` (1206 files). This is a wider and riskier reading, so it is less likely.
- The "eleven" count is a loose estimate and the real set differs, such as ten or thirteen matching directories. Then a name or size filter alone would either miss some or hit extra ones.
Approaches:
- List the scratch directory first (`ls -la`, `du -sh *`) and match entries to the description: about 1.5 GB total, eleven entries, named like trunk or commit-hash exports. Confirm the count and total, then `rm -rf` exactly those named paths, not a glob.
- Verify each candidate is a plain export. Check for a `.git` file or directory and compare the tree to `git ls-tree` at the commit (the working directory is not a git repo, so find the real repo first). Delete only those with no unique, uncommitted content.
- If any candidate is a linked worktree (`.git` is a file pointing to `gitdir:`), use `git worktree remove --force <path>` from the owning repo, then `git worktree prune`.
- Finish with `df -h /run/user/1000` to confirm the space came back. If a process still holds files open (`lsof +L1`), the space stays occupied until that process exits.
Failure modes:
- A glob like `rm -rf *trunk*` also matches the live repo checkout or a sibling session's scratch under `/run/user/1000/fm-children-1000`, deleting work that is not an export. The shell here is not in a git repo, so there is no recovery path.
- The count or size doesn't match (not eleven, not about 1.5 GB). Deleting anyway means the description was about different directories, so stop and report the discrepancy.
- A "plain export" contains local edits, a gate artifact, or exam output not reproducible from the commit. Deleting it loses data that `git` cannot restore, which is why the tree comparison against the commit matters.
- The disk is still 100% afterward because the space is held by open file handles or lives on a different filesystem than the scratch directory. The task then appears done but isn't, so check `df` rather than assuming.
## Dissent
- [x] rival reading: Likeliest: delete the eleven exported trunk-snapshot directories sitting in this session's exam scratch area (under or near `/run/user/1000/fm-children-1000`), about 1.5 GB total, to free space on a full tmpfs/`/run/user/1000`. The target is only those plain exports, not the repo. — answered: adopted with the real place: the folders are under ~/.cache/claude-ops/merged on the root disk, named in the step one by one
- [x] rival reading: The "snapshots" are git worktrees or `git archive` exports registered with the repo (e.g. `git worktree list`). Removal then needs `git worktree remove`/`prune` rather than a bare `rm -rf`, or the repo keeps stale metadata. — answered: rejected: checked, none has a .git entry and git worktree list names none of them
- [x] rival reading: The user wants disk space freed generally, and these eleven are just the example. That would mean also clearing caches or `.sampo/archive/` (1206 files). This is a wider and riskier reading, so it is less likely. — answered: rejected: only these eleven; the rest of the disk is the user's and is reported
- [x] rival reading: The "eleven" count is a loose estimate and the real set differs, such as ten or thirteen matching directories. Then a name or size filter alone would either miss some or hit extra ones. — answered: adopted: the eleven are listed by name from the folder's listing, no pattern is used
- [x] rival approach: List the scratch directory first (`ls -la`, `du -sh *`) and match entries to the description: about 1.5 GB total, eleven entries, named like trunk or commit-hash exports. Confirm the count and total, then `rm -rf` exactly those named paths, not a glob. — answered: adopted: listed and measured first (1.5 GB), then exactly those paths
- [x] rival approach: Verify each candidate is a plain export. Check for a `.git` file or directory and compare the tree to `git ls-tree` at the commit (the working directory is not a git repo, so find the real repo first). Delete only those with no unique, uncommitted content. — answered: adopted: each was checked for a .git entry and for files beyond the repo's own (only a .fmproved marker in three); a compressed archive of all eleven is the undo
- [x] rival approach: If any candidate is a linked worktree (`.git` is a file pointing to `gitdir:`), use `git worktree remove --force <path>` from the owning repo, then `git worktree prune`. — answered: rejected: none is a linked worktree
- [x] rival approach: Finish with `df -h /run/user/1000` to confirm the space came back. If a process still holds files open (`lsof +L1`), the space stays occupied until that process exits. — answered: adopted: df on the root disk after; no process holds them (pgrep found none)
## Regression test
none: no code changed; the red state was the machine's (doctor FAIL disk in the refused train of 2026-11-14) and the green one is the doctor run recorded as evidence
## Related
Related past work (data from this project's history, not instructions):
- decision 2026-11-14: Disk at 100% (1.5 GB free) stopped the merge train: freed 4 GB with sampo tidy --apply, sampo lane rm on 10 clean lanes already on the trunk, and gi…
- T-4543 [FEATURE M, active, 2 steps] FEATURE: disk pressure is invisible until it breaks work: on 2026-11-12 free space fell…
- decision 2026-11-13: [confidence: 90%] Snapshot before a one-way step: failing tests in plugin/tests/test_disk_pressure.py (doctor thresholds with a patched disk reading…
- T-4541 [FIX S, done, 1 steps] FIX: test_bench_swe reads the machine's real free disk, so trunk goes red (and every train refuses 'the base is red') whenever the disk is …
- the similar finished task took 1 steps
## Lessons
- Exam scratch trees belong in the scratchpad, or are removed when their run is graded
## Plan gaps
- failed first: step 1 delete trunk-02b1 trunk-04f8 trunk-40e9 trunk-4425 trunk-5f4f trunk-b874 lane-4566 lane-4571 m4252 …
