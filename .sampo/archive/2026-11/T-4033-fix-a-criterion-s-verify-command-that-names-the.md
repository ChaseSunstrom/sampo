---
id: T-4033
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/core.py, plugin/tests/test_verify_unittest_form.py, CHANGELOG.md, plugin/tests/test_parallel.py]
depends_on: []
source: discovered
created: 2026-11-09T05:11:48Z
updated: 2026-11-09T07:05:20Z
inferred_deps: [T-3133]
inferred_why: T-3133: named in its request
base: 43adbd0956a3ab1a772fd703eeb604f768cabc89
base_tree: 4967811cda0aacfbfde1e07cdf4a372c9180c3f9
predict_minutes: 25
predict_attempts: 1
plan0_at: 2026-11-09T05:36:04Z
plan0_scope: [plugin/lib/sampo/core.py, plugin/tests/test_verify_unittest_form.py, CHANGELOG.md]
verified: strong
lane_stop: merged 2026-11-09T06:58:59Z
lane_verified: 09350a0dc3ba37658ae2b43eca545f7e9a84ecbf
---
# FIX: a criterion's verify command that names the main checkout by absolute path (T-3133:…
## Raw request
> FIX: a criterion's verify command that names the main checkout by absolute path (T-3133: grep -q '3,137' /home/…/foreman/CHANGELOG.md) judges a lane by main, so it stays red until the lane lands and the land parks it forever; sampo task ac add/edit (and a builder's brief) should refuse or rewrite an absolute path under the project root to a relative one
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a stored verify that names the main checkout by absolute path, run in a linked worktree (a lane), reads that worktree's own copy; a path whose top entry the worktree lacks (main's untracked state) and a sibling like main.lanes stay as written; in main it runs as written — verify with `python3 plugin/tests/run.py test_verify_unittest_form`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Test first: MainPathInALane in test_verify_unittest_form (a lane's grep and git -C on the main path read the lane; state and siblings untouched)
2. [x] core.normalize_verify rewrites the main checkout's path to the running worktree's (one helper, every runner goes through it)
## Resume here
## Docs impact
none
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_verify_unittest_form.MainPathInALane` → ✗ exit 1 · Ran 2 tests in 6.0s (1 jobs, 16 at a time; slowest: MainPathInALane 0s; cpu 1.1 s) / FAILED (1 classes: test_verify_unittest_form.MainPathInALane) [ran] [tree a38ae3952f2c] [world 3c28630d6b] (2026-11-09T05:38:20Z)
- (step 2) `python3 plugin/tests/run.py test_verify_unittest_form` → exit 0 · Ran 1 tests in 24.3s (1 jobs, 16 at a time; slowest: AcNote 0s; cpu 3.6 s); 10 more green in the cache / OK [ran] [tree 17396da9a128] [world 3c28630d6b] (2026-11-09T05:42:13Z)
- (ac 1) `python3 plugin/tests/run.py test_verify_unittest_form` → exit 0 · Ran 1 tests in 72.8s (1 jobs, 16 at a time; slowest: AcNote 0s; cpu 3.5 s); 10 more green in the cache / OK [ran] [tree 17396da9a128] [world 3c28630d6b] (2026-11-09T05:43:26Z)
- `python3 plugin/tests/run.py test_verify_unittest_form` → ✗ exit 1 · Ran 11 tests in 59.0s (4 jobs, 16 at a time; slowest: UnittestForm 0s, MainPathInALane 0s, AcNote 0s; cpu 6.6 s) / FAILED (1 classes: test_verify_unittest_form.MainPathInALane) (start tree + this task's tests) [ran] [tree 17396da9a128] [world 3c28630d6b] (2026-11-09T05:44:29Z)
- `python3 plugin/tests/run.py test_verify_unittest_form` → exit 0 · Ran 0 tests in 2.0s (0 jobs, 16 at a time; slowest: ; cpu 1.7 s); 11 more green in the cache / OK [ran] [tree 17396da9a128] [world 3c28630d6b] (2026-11-09T05:44:29Z)
- (ac 1) `python3 plugin/tests/run.py test_verify_unittest_form` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T05:44:29Z [ran] [tree 17396da9a128] [world 3c28630d6b] (2026-11-09T05:44:54Z)
- (step 1) `python3 plugin/tests/run.py test_verify_unittest_form.MainPathInALane` → exit 0 · Ran 0 tests in 4.3s (0 jobs, 16 at a time; slowest: ; cpu 1.4 s); 2 more green in the cache / OK [ran] [tree 17396da9a128] [world 3c28630d6b] (2026-11-09T05:44:54Z)
- (audit edge) `self: read the core.py diff (one helper, 18 lines, and its call at the top of normalize_verify): only a linked worktree pays the git call (a .git file and an absolute path in the command); the main checkout's path is replaced only where the following top entry exists in this tree, so main's untracked state and sibling folders like main.lanes are untouched; main runs every command as written` → a path quoted in single or double quotes, a bare path (git -C /main), a cd into main, and a path followed by ; | & ) all rewrite; a sibling sharing the prefix (foreman.lanes) does not; a worktree whose main can't be read leaves the command as written [tree 17396da9a128] (2026-11-09T05:44:54Z)
- (audit adversary) `self: read the core.py diff (one helper, 18 lines, and its call at the top of normalize_verify): only a linked worktree pays the git call (a .git file and an absolute path in the command); the main checkout's path is replaced only where the following top entry exists in this tree, so main's untracked state and sibling folders like main.lanes are untouched; main runs every command as written` → the rewrite only swaps one absolute directory for another the same project owns, inside a command Sampo already runs from the brief; it adds no new command, no shell expansion and reads nothing outside the two checkouts [tree 17396da9a128] (2026-11-09T05:44:54Z)
- (audit intent) `self: read the core.py diff (one helper, 18 lines, and its call at the top of normalize_verify): only a linked worktree pays the git call (a .git file and an absolute path in the command); the main checkout's path is replaced only where the following top entry exists in this tree, so main's untracked state and sibling folders like main.lanes are untouched; main runs every command as written` → a lane's verify that greps or git -C's the main checkout now judges the lane (the T-3133 and T-3134 parks), proved red on the start tree [tree 17396da9a128] (2026-11-09T05:44:54Z)
- (audit self) `self: read the core.py diff (one helper, 18 lines, and its call at the top of normalize_verify): only a linked worktree pays the git call (a .git file and an absolute path in the command); the main checkout's path is replaced only where the following top entry exists in this tree, so main's untracked state and sibling folders like main.lanes are untouched; main runs every command as written` → no findings [tree 17396da9a128] (2026-11-09T05:44:54Z)
- (audit edge) `self: read the core.py diff (one helper, 18 lines, and its call at the top of normalize_verify): only a linked worktree pays the git call (a .git file and an absolute path in the command); the main checkout's path is replaced only where the following top entry exists in this tree, so main's untracked state and sibling folders like main.lanes are untouched; main runs every command as written; gate checks go through the same runner, so a lane's gates judge the lane too` → a path quoted in single or double quotes, a bare path (git -C /main), a cd into main, and a path followed by ; | & ) all rewrite; a sibling sharing the prefix (foreman.lanes) does not; a worktree whose main can't be read leaves the command as written; a command that must touch main on purpose does it from a script, as test_parallel now does [tree 6c72cae22a94] (2026-11-09T06:02:32Z)
- (audit adversary) `self: read the core.py diff (one helper, 18 lines, and its call at the top of normalize_verify): only a linked worktree pays the git call (a .git file and an absolute path in the command); the main checkout's path is replaced only where the following top entry exists in this tree, so main's untracked state and sibling folders like main.lanes are untouched; main runs every command as written; gate checks go through the same runner, so a lane's gates judge the lane too` → the rewrite only swaps one absolute directory for another the same project owns, inside a command Sampo already runs; it adds no new command, no shell expansion and reads nothing outside the two checkouts [tree 6c72cae22a94] (2026-11-09T06:02:32Z)
- (audit intent) `self: read the core.py diff (one helper, 18 lines, and its call at the top of normalize_verify): only a linked worktree pays the git call (a .git file and an absolute path in the command); the main checkout's path is replaced only where the following top entry exists in this tree, so main's untracked state and sibling folders like main.lanes are untouched; main runs every command as written; gate checks go through the same runner, so a lane's gates judge the lane too` → a lane's verify that greps or git -C's the main checkout now judges the lane (the T-3133 and T-3134 parks), proved red on the start tree [tree 6c72cae22a94] (2026-11-09T06:02:32Z)
- (audit self) `self: read the core.py diff (one helper, 18 lines, and its call at the top of normalize_verify): only a linked worktree pays the git call (a .git file and an absolute path in the command); the main checkout's path is replaced only where the following top entry exists in this tree, so main's untracked state and sibling folders like main.lanes are untouched; main runs every command as written; gate checks go through the same runner, so a lane's gates judge the lane too` → no findings [tree 6c72cae22a94] (2026-11-09T06:02:32Z)
## Log
- 2026-11-09T05:11:48Z created
- 2026-11-09T05:35:44Z lane: ~/.claude/foreman.lanes/T-4033 on foreman/T-4033
- 2026-11-09T05:35:59Z planned: it has criteria and steps
- 2026-11-09T05:36:00Z set scope=['plugin/lib/sampo/core.py', 'plugin/tests/test_verify_unittest_form.py', 'CHANGELOG.md']
- 2026-11-09T05:36:04Z focused
- 2026-11-09T05:36:04Z predicted from its closes: 25 min, 1 attempt(s)
- 2026-11-09T06:02:17Z set scope=['plugin/lib/sampo/core.py', 'plugin/tests/test_verify_unittest_form.py', 'CHANGELOG.md', 'plugin/tests/test_parallel.py']
- 2026-11-09T06:02:18Z scope: test_parallel's main-moves-during-gates test named main by path in a gate command, which a lane now runs against itself; it moves main from a script outside both trees instead
- 2026-11-09T06:08:29Z done
- 2026-11-09T06:08:35Z committed ee0d919fe (1 file)
- 2026-11-09T06:58:59Z merged foreman/T-4033 in merge train
- 2026-11-09T06:59:02Z lane removed: ~/.claude/foreman.lanes/T-4033
- 2026-11-09T07:05:20Z verified: the full suite is green on 09350a0dc, which contains 09350a0dc
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2988 [FIX S, done, 1 steps] A criterion's verify that names a state/ path relative to the repo always fails in a… — lesson: When the same refusal hits twice from one c…
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- T-3411 [FIX M, done, 2 steps] A criterion verify written as 'python3 -m unittest test_X.Class' only runs from… — lesson: none: a reviewed builder lane; its lessons are i…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_core.py, plugin/tests/test_verify_alias.py, plugin/tests/test_verify_unittest_form.py
## Close fields
CHANGELOG: A stored check command that names the main checkout by its absolute path now reads the lane's own copy when it runs in a lane (git -C, grep on a file), so a lane is no longer red until it lands; paths into main's untracked state stay as written (T-4033).
TITLE: Lane checks read the lane, not main (T-4033)
LESSON: Rewrite at the one runner every verify goes through (normalize_verify), so stored briefs written before the fix are covered too, rather than refusing the form at write time.
NUMBERS: none: two lanes (T-3133, T-3134) parked by it, no metric
DOCS: none
## Measurements
none: two lanes (T-3133, T-3134) parked by it, no metric
## Why not caught
no test ran a stored verify inside a linked worktree with a path into the main checkout; lanes ran relative verifies, and builders wrote absolute ones only for git ls-files and CHANGELOG greps
## Lessons
- Rewrite at the one runner every verify goes through (normalize_verify), so stored briefs written before the fix are covered too, rather than refusing the form at write time.
## Plan gaps
- failed first: step 1 Test first: MainPathInALane in test_verify_unittest_form (a lane's grep and git -C on the main path…
## Files touched
- plugin/lib/sampo/core.py
- plugin/tests/test_parallel.py
- plugin/tests/test_verify_unittest_form.py
