---
id: T-6701
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/landlock.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_recover.py]
depends_on: []
source: discovered
created: 2026-11-26T01:50:33Z
updated: 2026-12-03T07:14:14Z
asked: derived
batch: [T-3937, T-6218]
inferred_deps: [T-5851]
inferred_why: T-5851: named in its request
---
# Batch: Prune refs/sampo/safe/* snapshot refs (…; Lane resume/recover: builder_brief's ci…
## Raw request
> T-3937: Prune refs/sampo/safe/* snapshot refs (sampo safe keeps one chain per worktree; nothing deletes them once the work is recovered or the lane is gone)
> T-6218: lane resume/recover: builder_brief's cited_missing and big-task/stacked-dependency waits refuse after the worktree is removed, so a recovered lane can still be left on an orphan branch; move them into _brief_gates' preflight (T-5851 follow-up)
## Interpretation
Two members. (a) T-3937: nothing prunes the refs/sampo/safe/* snapshot refs once their work is recovered or their lane is gone. The writer of these refs was not found by name in plugin/lib (no 'sampo/safe' literal); the candidate home is plugin/lib/sampo/landlock.py, which already deletes and updates lane refs (update-ref -d at 522-526 and 758). Step 1 confirms the writer before any prune is added. (b) T-6218: builder_brief's cited_missing (plugin/lib/sampo/lanes.py:6107, called at 7861) and the big-task and stacked-dependency waits refuse only after the worktree is removed, so a recovered lane can sit on an orphan branch; they must move into the brief's preflight. The name _brief_gates does not exist in the code; the preflight is found in step 2. Reading 1 (chosen): one batch, one plan read, one gate run; both are recovery refs and a recovered lane's branch. Reading 2 (ruled out): each alone; ruled out because the prune must not delete a ref that the orphan check still reads.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3937: a snapshot ref is pruned once its work is recovered or its lane is gone, and a live one is kept — verify with `python3 plugin/tests/run.py test_recover -k SnapshotPrune`
- [ ] T-6218: a recovered lane whose worktree is removed has its cited-missing and big-task waits refused in the preflight, before any branch is made — verify with `python3 plugin/tests/run.py test_recover -k Orphan`
## Non-goals
## Approach (options → choice → why)
1. use what exists: builder_brief already refuses through cited_missing; move those checks to run before the worktree is needed, and prune only refs whose lane is gone or whose work is recovered; fails if: the preflight cannot see the recovered branch, then read the branch from the ref list it already gets. 2. a separate prune daemon for every ref namespace; likely outcome: it deletes refs a later recovery still needs. 3. do less: prune only at lane close, with no recover path; likely outcome: the snapshot refs keep growing and the orphan refusal stays after the worktree is gone. Choice 1 (75%): one preflight order change plus one prune that keys on lane state; the recover path stays the only reader of the refs.
## Risks and rollback
Pruning a snapshot ref a recovery still needs loses the only copy of the work: prune only after the work is recovered or the lane is gone, and keep the ref when either is unknown. Moving the waits earlier must not refuse a lane that is still live.
## Execution prompt
## Steps
1. [ ] T-3937 red-first: a SnapshotPrune case in plugin/tests/test_recover.py with a recovered snapshot and a live one; confirm the writer's name in plugin/lib/sampo/landlock.py, then add the prune on lane-gone or recovered only.  <- CURRENT
2. [ ] T-6218 red-first: an Orphan case in plugin/tests/test_recover.py: remove the worktree, run the recover path, assert the refusal comes before the branch is created; move cited_missing (plugin/lib/sampo/lanes.py:6107) and the big-task and stacked waits into the preflight, found in plugin/lib/sampo/cli.py (_preflight, about 4937) or the builder brief path in lanes.py.
3. [ ] Run only the new -k case per step; the full gates and the review run once at close.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:50:33Z created
- 2026-12-01T03:55:33Z set scope=['plugin/lib/sampo/landlock.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_recover.py']
## Follow-ups captured
- [ ] FEATURE: Unlanded work left in T-5909's merged lane: plugin/lib/sampo/landlock.py and plugin/tests/test_landlock.py, a dead STATE_DIRS cleanup (STATE_DIRS is always empty; drops its makedirs loop, the S_ISDIR branch and the one test assert); kept a… (f-c8e31a5f discovered) — whole text: audits/T-6701.finding-c8e31a5f.md
