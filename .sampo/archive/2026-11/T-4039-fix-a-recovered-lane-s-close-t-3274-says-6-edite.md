---
id: T-4039
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/tests/test_round_i.py, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-09T05:50:45Z
updated: 2026-11-09T16:43:37Z
group: task close diffs judged against lane
base: d94739fbc7e77328aec2fe2fcd22c9c5cbefcb6d
base_tree: 5492514d14d9967ef95cbfcb157c76d0566ec188
predict_minutes: 24
predict_attempts: 1
plan0_at: 2026-11-09T08:49:15Z
plan0_scope: [plugin/lib/sampo/cli.py, plugin/tests/test_round_i.py, CHANGELOG.md]
verified: strong
lane_stop: merged 2026-11-09T16:41:19Z
lane_verified: 2dbdfa4528d4c3b61e5411af5c505903871dff6a
---
# FIX: a recovered lane's close (T-3274) says '6 edited file(s) in /home/…/foreman not…
## Raw request
> FIX: a recovered lane's close (T-3274) says '6 edited file(s) in /home/…/foreman not committed (another repo): commit them there' while both the main checkout and the lane are clean: edits recorded in the removed builder worktree are read as the main checkout's; the close should drop edit records whose worktree is gone or whose files are already committed in the lane
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a close names another repo's edits only when that repo still shows them uncommitted: edits in a removed worktree or already committed there are not reported — verify with `python3 plugin/tests/run.py test_round_i`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test next to T-0360's in test_round_i, then _commit_task's elsewhere pass keeps only files git status shows in their repo
## Resume here
## Docs impact
none: a notice's accuracy
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_round_i` → exit 0 · Ran 0 tests in 1.6s (0 jobs, 16 at a time; slowest: ; cpu 1.2 s); 15 more green in the cache / OK [ran] [tree 1b1baa1d6165] [world 3c28630d6b] (2026-11-09T08:51:39Z)
- (ac 1) `python3 plugin/tests/run.py test_round_i` → exit 0 · Ran 0 tests in 1.6s (0 jobs, 16 at a time; slowest: ; cpu 1.2 s); 15 more green in the cache / OK [ran] [tree 1b1baa1d6165] [world 3c28630d6b] (2026-11-09T08:51:42Z)
- `python3 plugin/tests/run.py test_round_i` → ✗ exit 1 · Ran 15 tests in 32.6s (1 jobs, 16 at a time; slowest: RoundI 15s; cpu 9.9 s) / FAILED (1 classes: test_round_i.RoundI) (start tree + this task's tests) [ran] [tree 1b1baa1d6165] [world 3c28630d6b] (2026-11-09T08:52:19Z)
- `python3 plugin/tests/run.py test_round_i` → exit 0 · Ran 0 tests in 2.8s (0 jobs, 16 at a time; slowest: ; cpu 1.3 s); 15 more green in the cache / OK [ran] [tree 1b1baa1d6165] [world 3c28630d6b] (2026-11-09T08:52:19Z)
- (ac 1) `python3 plugin/tests/run.py test_round_i` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T08:52:19Z [ran] [tree 1b1baa1d6165] [world 3c28630d6b] (2026-11-09T08:52:27Z)
- (audit intent) `self: read the diff: _commit_task still groups the task's touched files outside its root by git_root, now by realpath; before printing, each repo runs one git status --porcelain -z -uall --no-renames limited to those paths, and only a repo with at least one entry is named, with that count; a repo with none is dropped from elsewhere, so the later 'nothing to commit here' wording follows too; dry runs skip the git call as they skipped the print. T-0360's test (a real uncommitted edit in another repo) still sees the notice; the new test logs a committed file and a file under a removed worktree path and sees none` → the false notice T-3274's recovered close printed (a removed builder worktree's edits read as the main checkout's) is gone, while a real uncommitted edit elsewhere is still named [tree 1b1baa1d6165] (2026-11-09T08:52:27Z)
- (audit edge) `self: read the diff: _commit_task still groups the task's touched files outside its root by git_root, now by realpath; before printing, each repo runs one git status --porcelain -z -uall --no-renames limited to those paths, and only a repo with at least one entry is named, with that count; a repo with none is dropped from elsewhere, so the later 'nothing to commit here' wording follows too; dry runs skip the git call as they skipped the print. T-0360's test (a real uncommitted edit in another repo) still sees the notice; the new test logs a committed file and a file under a removed worktree path and sees none` → a deleted tracked file still shows (an uncommitted deletion), an untracked new file shows (-uall), a path through a symlink is compared by realpath, a git failure or timeout reads as nothing to report [tree 1b1baa1d6165] (2026-11-09T08:52:27Z)
- (audit self) `self: read the diff: _commit_task still groups the task's touched files outside its root by git_root, now by realpath; before printing, each repo runs one git status --porcelain -z -uall --no-renames limited to those paths, and only a repo with at least one entry is named, with that count; a repo with none is dropped from elsewhere, so the later 'nothing to commit here' wording follows too; dry runs skip the git call as they skipped the print. T-0360's test (a real uncommitted edit in another repo) still sees the notice; the new test logs a committed file and a file under a removed worktree path and sees none` → no findings [tree 1b1baa1d6165] (2026-11-09T08:52:27Z)
## Log
- 2026-11-09T05:50:45Z created
- 2026-11-09T08:49:08Z planned: it has criteria and steps
- 2026-11-09T08:49:09Z set status=planned, scope=['plugin/lib/sampo/cli.py', 'plugin/tests/test_round_i.py', 'CHANGELOG.md']
- 2026-11-09T08:49:10Z lane: ~/.claude/foreman.lanes/T-4039 on foreman/T-4039
- 2026-11-09T08:49:15Z focused
- 2026-11-09T08:49:15Z predicted from its closes: 24 min, 1 attempt(s)
- 2026-11-09T09:04:47Z done
- 2026-11-09T09:05:02Z committed e252f5812 (1 file)
- 2026-11-09T16:41:19Z merged foreman/T-4039 in merge train
- 2026-11-09T16:41:24Z lane removed: ~/.claude/foreman.lanes/T-4039
- 2026-11-09T16:43:37Z verified: the full suite is green on afc6581d4, which contains 2dbdfa452
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2784 [FIX M, done, 3 steps] fm task finish answers only for the task's own changes when other lanes merge while it is focused: files a merge commit of another task's l…
- T-2756 [FIX S, done, 1 steps] fm doctor's steer-check hint says 'fm decide … --check CMD --revisited WORDS', but a row… — lesson: Key a dedupe on the stable identifier (…
- T-3406 [FIX M, done, 1 steps] Sampo lane train can never pass in this repo: its gates run in a scratch worktree, where… — lesson: none: a reviewed builder lane; its less…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_cli.py, plugin/tests/test_mint.py, plugin/tests/test_rename_sca…
## Preflight
Changed in scope since this was planned (2026-11-09): CHANGELOG.md, plugin/lib/sampo/cli.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: a close names another repo's edits only when that repo still shows them uncommitted, so a recovered lane's close no longer reports a removed builder worktree's edits as uncommitted files in a clean checkout (T-4039)
TITLE: no false 'another repo' notice for gone or committed edits (T-4039)
LESSON: a record of an edit says where it happened, not that it is still pending; ask the repo before reporting
NUMBERS: T-3274's close named 6 uncommitted files in a clean checkout; 0 now
DOCS: none: a notice's accuracy
## Measurements
T-3274's close named 6 uncommitted files in a clean checkout; 0 now
## Lessons
- a record of an edit says where it happened, not that it is still pending; ask the repo before reporting
## Files touched
- plugin/lib/sampo/cli.py
- plugin/tests/test_round_i.py
