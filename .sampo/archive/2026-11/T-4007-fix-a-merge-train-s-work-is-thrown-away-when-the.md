---
id: T-4007
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T20:59:55Z
updated: 2026-11-08T23:09:50Z
predict_minutes: 13
predict_attempts: 1
plan0_at: 2026-11-08T21:58:27Z
plan0_scope: []
base: fc2569741b6e31acb29c818a3b7deac62f63677f
base_tree: e6664845a42c0b90472837338cce1f557f210536
verified: strong
lane_stop: merged 2026-11-08T23:06:47Z
lane_verified: 6e18542603cb26a2926e9f10a3d750d4a425fbb6
---
# FIX!: a merge train's work is thrown away when the main checkout is dirty at its…
## Raw request
> FIX!: a merge train's work is thrown away when the main checkout is dirty at its fast-forward: land round at 14:53 merged train 1 (T-3701, T-3897, T-3063, T-3274, T-3281, T-3713, T-3858, T-3908) green into 2f71da3af, then train.py's git merge --ff-only failed on local changes the land's own closes left in the main checkout (CHANGELOG.md), so 8 lanes go round again and the mod UI the user asked about still isn't on foreman/build. Make the land's closes and the train's fast-forward never overlap (one lock, or closes only between trains), have a refused close leave the tree clean, and check the tree before a train starts so it fails in seconds, not after the gate
## Interpretation
Reading 1 (chosen): two land rounds lost a green merge train at its last step because the main checkout was dirty: train.py runs git merge --ff-only there, which refuses when an uncommitted file is one the train changed, and the dirt came from the land itself: a close writes the task's CHANGELOG line (cli._changelog_line) and its --commit (_commit_task) leaves CHANGELOG.md out (T-3063's line today). Reading 2 (ruled out): a session's hand edits in the main checkout are the cause; the stray change is exactly the T-3063 close line, so the land made it.
## Assumptions (confidence)
## Acceptance criteria
- [x] a land close commits the CHANGELOG line it wrote, leaving the main checkout clean — verify with `python3 plugin/tests/run.py test_train`
- [x] a train whose fast-forward meets an uncommitted change to a file it merged still lands, and the change is put back or kept as a named stash — verify with `python3 plugin/tests/run.py test_train`
## Non-goals
## Approach (options → choice → why)
1) do less: the train checks the main checkout before it starts and refuses early. Likely outcome: no lost gate time, but nothing lands until someone cleans the tree. 2) use what exists: git merge --ff-only --autostash. Fails if: a conflicted re-apply leaves conflict markers in the main checkout, where the Ward runs (the JARVIS outage today). 3) stash only the dirty paths the merge changes, fast-forward, pop; a conflicted pop restores the landed files and keeps the stash, named in the train's notes. Likely outcome: the train always lands; fails if: stash itself errors, then the old refusal stands. 4) closes never leave files: _changelog_line returns whether it wrote and the close commits CHANGELOG.md with the task. Likely outcome: removes today's cause; fails if: other dirt appears. Choice 4+3 (80%): 4 is the root cause, 3 keeps any other dirt from throwing a green train away.
## Risks and rollback
Blast radius (sampo graph blast): co-changes MASTER.md, plugin/lib/fmgenesis.py, plugin/tests/test_genesis.py, plugin/lib/fmcli.py, plugin/lib/fmexam.py; past FIXes T-2083, T-2084, T-2086, T-2089, T-2100.
## Execution prompt
## Steps
1. [x] failing tests: the close's changelog line is committed; a dirty main checkout doesn't lose the train
2. [x] _changelog_line returns whether it wrote; _task_finish commits CHANGELOG.md with the task
3. [x] train: set dirty merged paths aside around the fast-forward, put them back, keep a conflicting change as a named stash
## Resume here
<!-- auto -->
- 2026-11-08T21:59:57Z step 2/3: _changelog_line returns whether it wrote; _task_finish commits CHANGELOG.md with the task
- git: foreman/build; 0 uncommitted
- touched since last checkpoint: CHANGELOG.md
## Docs impact
CHANGELOG.md: Everything else (T-4007's line and T-3063's line its close left uncommitted)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lane_train.Train.test_a_local_change_to_a_merged_file_is_set_aside_and_put_back test_lane_train.Train.test_a_local_change_the_train_conflicts_with_is_kept_as_a_named_stash test_lane_land.Land.test_a_close_commits_the_changelog_line_it_wrote_when_an_earlier_merge_also_changed_it` → exit 0 · Ran 3 tests in 2.3s (3 jobs, 16 at a time; slowest: Land 1s, Train.test_a_local_change_the_train_conflicts_with_is_kept_as_a_named_stash 0s, Train.test_a_local_change_to_a_merged_file_is_set_aside_and [ran] [tree 3251a038b158] [world 3c28630d6b] (2026-11-08T22:07:43Z)
- (step 2) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 27 tests in 25.3s (2 jobs, 16 at a time; slowest: Land 23s, CloseFields 1s; cpu 25.8 s); 1 more green in the cache / OK [ran] [tree 3251a038b158] [world 3c28630d6b] (2026-11-08T22:08:09Z)
- (step 3) `python3 plugin/tests/run.py test_lane_train` → exit 0 · Ran 39 tests in 18.0s (19 jobs, 16 at a time; slowest: Train 15s, AffectedGate.test_a_lane_needing_a_left_out_lane_is_caught_by_the_confirm 2s, AffectedGate.test_a_class_green_alone_bisects_with_the_w [ran] [tree 3251a038b158] [world 3c28630d6b] (2026-11-08T22:08:27Z)
- `python3 plugin/tests/run.py test_lane_train.Train.test_a_local_change_to_a_merged_file_is_set_aside_and_put_back test_lane_train.Train.test_a_local_change_the_train_conflicts_with_is_kept_as_a_named_stash test_lane_land.Land.test_a_close_commits_the_changelog_line_it_wrote_when_an_earlier_merge_also_changed_it` → ✗ exit 1 · Ran 3 tests in 4.1s (2 jobs, 16 at a time; slowest: Land 2s, Train 1s; cpu 4.6 s) / FAILED (2 classes: test_lane_train.Train, test_lane_land.Land) (start tree + this task's tests) [ran] [tree 3251a038b158] [world 3c28630d6b] (2026-11-08T22:08:39Z)
- `python3 plugin/tests/run.py test_lane_train.Train.test_a_local_change_to_a_merged_file_is_set_aside_and_put_back test_lane_train.Train.test_a_local_change_the_train_conflicts_with_is_kept_as_a_named_stash test_lane_land.Land.test_a_close_commits_the_changelog_line_it_wrote_when_an_earlier_merge_also_changed_it` → exit 0 · Ran 1 tests in 2.8s (1 jobs, 16 at a time; slowest: Land 1s; cpu 2.6 s); 21 more green in the cache / OK [ran] [tree 3251a038b158] [world 3c28630d6b] (2026-11-08T22:08:39Z)
- (step 3) `python3 plugin/tests/run.py test_lane_train` → exit 0 · Ran 0 tests in 2.7s (0 jobs, 16 at a time; slowest: ; cpu 2.3 s); 43 more green in the cache / OK [ran] [tree 130f130230a9] [world 3c28630d6b] (2026-11-08T22:27:49Z)
- (ac 1) `python3 plugin/tests/run.py test_train` → exit 0 · Ran 5 tests in 52.9s (2 jobs, 16 at a time; slowest: PrTrain 2s, Collect 0s; cpu 3.1 s) / OK [ran] [tree 130f130230a9] [world 3c28630d6b] (2026-11-08T22:28:57Z)
- (ac 2) `python3 plugin/tests/run.py test_train` → exit 0 · Ran 5 tests in 52.9s (2 jobs, 16 at a time; slowest: PrTrain 2s, Collect 0s; cpu 3.1 s) / OK [ran] [tree 130f130230a9] [world 3c28630d6b] (2026-11-08T22:28:57Z)
- (audit intent) `self-review of the lane diff in the main thread (the budget gate holds subagents): train._fast_forward, the land's note, cli._changelog_line's touch record, and the three new tests` → a green train lands even when the main checkout holds uncommitted changes to files it merged, and the close that caused today's two lost trains now commits its CHANGELOG line; T-3063's stray line rides back in with this commit [tree 130f130230a9] (2026-11-08T22:28:57Z)
- (audit edge) `self-review of the lane diff in the main thread (the budget gate holds subagents): train._fast_forward, the land's note, cli._changelog_line's touch record, and the three new tests` → a change that no longer applies leaves the landed files and no unmerged entries, its version kept as a named stash; a file the tip deletes is removed, its local copy in the stash; a failed fast-forward gets the change back on the old HEAD; untracked files the tip adds are stashed with -u [tree 130f130230a9] (2026-11-08T22:28:57Z)
- (audit adversary) `self-review of the lane diff in the main thread (the budget gate holds subagents): train._fast_forward, the land's note, cli._changelog_line's touch record, and the three new tests` → the stash stack is shared by every worktree and session, so the train finds its own stash by a tag carrying its time and pid and never pops stash@{0}; git runs with argument lists, no shell; conflict markers never reach the checkout the Ward runs from [tree 130f130230a9] (2026-11-08T22:28:57Z)
- (audit operator) `self-review of the lane diff in the main thread (the budget gate holds subagents): train._fast_forward, the land's note, cli._changelog_line's touch record, and the three new tests` → no cost when the checkout is clean (one status and one diff before the fast-forward); the land log names what was set aside or kept [tree 130f130230a9] (2026-11-08T22:28:57Z)
- (audit self) `self-review in the main thread, recorded on the close` → no findings: the train and land suites and the full gate green [tree 130f130230a9] (2026-11-08T22:36:03Z)
## Log
- 2026-11-08T20:59:55Z created
- 2026-11-08T21:56:59Z scope: CHANGELOG.md in the main checkout: T-3063's close left its line uncommitted, which would refuse train 2's fast-forward again; held aside in ~/.cache/claude-ops/t3063-changelog-line.md and put back after the train
- 2026-11-08T21:58:15Z planned: it has criteria and steps
- 2026-11-08T21:58:27Z focused
- 2026-11-08T21:58:27Z predicted from its closes: 13 min, 1 attempt(s)
- 2026-11-08T21:59:57Z set status=planned
- 2026-11-08T21:59:57Z unfocused in the main checkout: a running land closes nothing while a main task is active; the work goes in a lane once the load gate lets one open
- 2026-11-08T22:00:36Z lane: ~/.claude/foreman.lanes/T-4007 on foreman/T-4007
- 2026-11-08T22:00:40Z focused
- 2026-11-08T22:00:42Z scope: plugin/lib/sampo/cli.py (_changelog_line), plugin/lib/sampo/train.py (the fast-forward), plugin/tests/test_lane_land.py, plugin/tests/test_lane_train.py, CHANGELOG.md (T-3063's stray line, put back here)
- 2026-11-08T22:35:52Z done
- 2026-11-08T22:35:57Z committed e54d381bd (5 files)
- 2026-11-08T23:06:47Z merged foreman/T-4007 in merge train
- 2026-11-08T23:06:49Z lane removed: ~/.claude/foreman.lanes/T-4007
- 2026-11-08T23:09:50Z verified: the full suite is green on 3ea1d1592, which contains 6e1854260
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3757 [FIX M, done, 4 steps] Performance stays fixed: a CPU regression gate on every merge. The user asked why CPU is… — lesson: A fix that cuts a cost stays fixed only…
- T-3726 [FIX S, done, 1 steps] Restore the 37 files a reboot left empty in the main checkout (Sampo's cli.py, core.py, the live page, tests: everything the last train mer…
- T-3707 [FIX L, done, 5 steps] Finish T-2742's plugin rename: the marketplace and plugin ids become sampo (sampo@sampo, sampo-ui@sampo, sampo-design@sampo) with a one-ste…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
## Why not caught
no land test closed a lane after another lane's merge had changed CHANGELOG.md, and no train test had a dirty main checkout; test_lane_land and test_lane_train have both now
## Lessons
- A step that writes a file must hand it to the step that commits it: the close wrote the CHANGELOG line, its commit judged the file another lane's, and the leftover threw away the next green train
## Files touched
- CHANGELOG.md
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/train.py
- plugin/tests/test_lane_land.py
- plugin/tests/test_lane_train.py
## Close fields
CHANGELOG: A merge train no longer throws its green work away when the main checkout has uncommitted changes to files it merged: it sets them aside, fast-forwards and puts them back, keeping one that no longer applies as a named stash with the landed files in place; and a close now commits the CHANGELOG line it writes, which it used to leave uncommitted whenever another lane's merge had changed the file (T-4007).
