---
id: T-5789
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T09:14:13Z
updated: 2026-11-27T01:28:21Z
builder_model: opus
base: 5bda9d038c12c8ad709e51d042b5ea10e0cbae23
base_tree: 717128c3c0c2de0dfcaba195a5f6a52471c47869
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T09:37:05Z
plan0_scope: []
pilot_for: 2026-11-26T22:47:26Z
review_tree: 92d5595c794a
ptier: normal
ptier_why: claimed M; 4 files; 157 changed lines; no linked test for plugin/lib/sampo/lanes.py, plugin/lib/sampo/watch.py
lane_stop_tip: 83889e5ae23847dca8242f150f52746fc3da06a8
resolves: [merge_conflict@2026-11-22T16:19:19Z, merge_conflict@2026-11-22T18:09:07Z]
resolve_reported: cap
recoveries: [merge_conflict@2026-11-22T18:58:34Z]
builder_returned: 2026-11-26T22:47:26Z
returned_tip: e346e2817b55b2b805a55c2ecd76e18d2cbe66b7
pilot_tip: e346e2817b55b2b805a55c2ecd76e18d2cbe66b7
pilot_code: 3667daf8bcc3
pilot_ok: [adversary:e346e2817b55b2b805a55c2ecd76e18d2cbe66b7]
changes_asked: lane-pilot
changes_asked_at: 2026-11-26T22:47:47Z
changes_asked_tree: 5922c91781d1
deferred_to: T-6984
deferred_tree: 92d5595c794a
reviewed_tip: 29baa3a9f6c237ad62d33b8d319be3df4af79500
accepted_tip: 29baa3a9f6c237ad62d33b8d319be3df4af79500
accepted_at: 1795733721.5
pilot_outcome: accepted
pilot_done_for: 2026-11-26T22:47:26Z
pilot_done_tip: 29baa3a9f6c237ad62d33b8d319be3df4af79500
lane_stop: merged 2026-11-26T23:36:53Z
verified: strong
unproven: [perf-typed]
---
# fm ui --json costs 3.4 s CPU per build (57 s wall at load 35) and the pane rebuilds it about every 2.5 s: lanes._newest stats every file of every lane (114k os.stat for 10 lanes) and next_for spends 2 s in stop_causes/recovery_line with 49 git calls
## Raw request
> fm ui --json costs 3.4 s CPU per build (57 s wall at load 35) and the pane rebuilds it about every 2.5 s: lanes._newest stats every file of every lane (114k os.stat for 10 lanes) and next_for spends 2 s in stop_causes/recovery_line with 49 git calls
## Interpretation
Reading 1: the pane's `fm ui --json` stops being a constant CPU tax. One build costs under 0.8 s CPU on a 10-lane project, the lane-activity read no longer stats every file of every lane, and concurrent calls never build twice. A lane's newest change is still detected exactly (edits, new files, commits, a fresh worktree). Reading 2: only raise the ui cache TTL. Chosen: Reading 1. The cache key changes on every state write (the land writes constantly), so a longer TTL hides fresh state and still rebuilds; the cost is in the build itself (114,601 os.stat calls, 1.1 s in lanes._newest; 2.0 s in next_for).
## Assumptions (confidence)
## Acceptance criteria
- [x] fm ui --json on a seeded 10-lane fixture does at most 2000 os.stat calls and its view build takes under 0.8 s CPU — verify with `python3 plugin/tests/run.py test_watch -k ui_cost`
- [x] A lane's newest change moves for an edited tracked file, a new untracked file and a commit, and a fresh worktree with no edits reads its creation time, not an old commit — verify with `python3 plugin/tests/run.py test_lanes -k newest`
- [x] While one fm ui --json build runs, a second call serves the cached view or waits on that build instead of building again — verify with `python3 plugin/tests/run.py test_watch -k ui_stampede`
## Non-goals
## Approach (options → choice → why)
1) use what exists: watch._cached_view with its key and FOREMAN_UI_CACHE_S. Outcome: hits while nothing changes. Fails because the land and closes change the key every few seconds, measured 3.4 s CPU per build and 57 s wall under a load of 35, 2) do less: cap _newest at fewer files. Outcome: cheaper. Fails because a builder editing file 2001 would read as stalled. 3) _newest reads `git status --porcelain -uall -z` (git's own index-cached stat, in C) and stats only the dirty and untracked files, plus the last commit time, plus the worktree's .git file mtime (its creation), cached per lane for FM_STALL_CACHE_S keyed on HEAD and the status output's hash. A build lock beside cache/ui.json makes a second caller serve the cached view (or wait for the running build when none exists). Outcome: about 50 stats per lane instead of 11,000, one build at a time. Fails if git status itself is slow on a huge lane; it is bounded by git's index cache and the 60 s per-lane cache. Choice 3 (85%): removes the measured cost at its source and the stampede, with detection kept exact.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Write red tests: os.stat count on a 10-lane fixture, the four newest-change cases, two concurrent ui calls build once
2. [x] Rewrite lanes._newest on git status plus commit time plus worktree creation time, with the per-lane cache
3. [x] Add the build lock beside cache/ui.json with serve-cached-or-wait
4. [x] Measure CPU per build before and after on the real project and record the numbers
## Resume here
<!-- auto -->
- 2026-11-26T22:45:18Z steps 4/4 done
- git: worktree-agent-a9fc6b436b69ea2e0; 4 uncommitted: plugin/lib/sampo/lanes.py, plugin/lib/sampo/watch.py, plugin/tests/test_recover.py, plugin/tests/test_watch.py
- touched since last checkpoint: plugin/tests/test_recover.py, plugin/lib/sampo/watch.py, plugin/tests/test_watch.py, .fm-scratch/measure_ui.py, plugin/lib/sampo/lanes.py, .fm-scratch/prof_read.py
## Docs impact
none: an internal read path, no command or flag changed
## Verification evidence
- (ac 2) `python3 plugin/tests/run.py test_lanes -k newest 2>&1 | tail -30` → exit 0 · Ran 13 tests in 18.3s (7 jobs, 16 at a time; slowest: LaneNewest 2s, PostMergeVerify.test_full_passes_keep_the_newest_fifty 1s, PostMergeVerify.test_a_red_newest_is_narrowed_to_its_first_merge_with_the_red_classes_alone 1s; cpu 7.5 s; waited 12 s of 18 s wall for a slot (63%), 57 s summed over jobs) / OK [ran] [tree 42a26b239dec] [world c30dcdb9a4] (2026-11-22T09:40:24Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k newest 2>&1 | tail -30` → exit 0 · Ran 13 tests in 18.3s (7 jobs, 16 at a time; slowest: LaneNewest 2s, PostMergeVerify.test_full_passes_keep_the_newest_fifty 1s, PostMergeVerify.test_a_red_newest_is_narrowed_to_its_first_merge_with_the_red_classes_alone 1s; cpu 7.5 s; waited 12 s of 18 s wall for a slot (63%), 57 s summed over jobs) / OK [ran] [tree 42a26b239dec] [world c30dcdb9a4] (2026-11-22T09:40:24Z)
- (ac 1) `python3 plugin/tests/run.py test_watch -k ui_cost 2>&1 | tail -30` → exit 0 · Ran 1 tests in 4.0s (1 jobs, 16 at a time; slowest: UiCost 2s; cpu 2.4 s) / OK [ran] [tree b4d107350f2e] [world c30dcdb9a4] (2026-11-22T09:41:03Z)
- (step 2) `python3 plugin/tests/run.py test_watch -k ui_cost 2>&1 | tail -30` → exit 0 · Ran 1 tests in 4.0s (1 jobs, 16 at a time; slowest: UiCost 2s; cpu 2.4 s) / OK [ran] [tree b4d107350f2e] [world c30dcdb9a4] (2026-11-22T09:41:03Z)
- (ac 1) `python3 plugin/tests/run.py test_watch -k ui_cost 2>&1 | grep -E "PROBE|OK|FAIL"` → ✗ exit 1 · FAILED (failures=1) / FAILED (1 classes: test_watch.UiCost) [ran] [tree d6c3661d122f] [world c30dcdb9a4] (2026-11-22T09:41:22Z)
- (ac 3) `python3 plugin/tests/run.py test_watch -k ui_stampede 2>&1 | tail -30` → ✗ exit 1 · Ran 3 tests in 4.5s (1 jobs, 16 at a time; slowest: UiStampede 1s; cpu 1.3 s) / FAILED (1 classes: test_watch.UiStampede) [ran] [tree b4d107350f2e] [world c30dcdb9a4] (2026-11-22T09:41:34Z)
- (step 1) `python3 plugin/tests/run.py test_watch -k ui_stampede` → exit 0 · Ran 3 tests in 2.9s (1 jobs, 16 at a time; slowest: UiStampede 1s; cpu 1.2 s) / OK [ran] [tree 945eb3b03f54] [world c30dcdb9a4] (2026-11-22T09:46:05Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k newest` → exit 0 · Ran 13 tests in 7.1s (7 jobs, 16 at a time; slowest: LaneNewest 1s, PostMergeVerify.test_a_red_newest_is_narrowed_to_its_first_merge_with_the_red_classes_alone 1s, PostMergeVerify.test_full_passes_keep_the_newest_fifty 1s; cpu 4.1 s; waited 5 s of 7 s wall for a slot (71%), 19 s summed over jobs) / OK [ran] [tree 945eb3b03f54] [world c30dcdb9a4] (2026-11-22T09:46:13Z)
- (step 3) `python3 plugin/tests/run.py test_watch test_ui_cache test_lane_stall` → exit 0 · Ran 11 tests in 74.0s (10 jobs, 16 at a time; slowest: Passthrough 13s, LaneStall.test_a_live_lane_with_nothing_new_is_stalled_and_a_fresh_edit_clears_it 5s, LaneStall.test_a_returned_builder_with_commits_and_a_clean_worktree_is_not_stalled 5s; cpu 28.4 s; waited 55 s of 74 s wall for a slot (74%), 297 s summed over jobs); 16 more green in the cache / OK [ran] [tree 945eb3b03f54] [world c30dcdb9a4] (2026-11-22T09:47:29Z)
- (step 4) `python3 .fm-scratch/measure.py` → exit 0 · run 0 rc 0 bytes 103778 cpu 0.83 wall 1.06 / run 1 rc 0 bytes 103778 cpu 0.69 wall 0.73 [ran] [tree 945eb3b03f54] [world c30dcdb9a4] (2026-11-22T09:48:46Z)
- `python3 plugin/tests/run.py test_watch -k ui_` → ✗ exit 1 · Ran 4 tests in 11.7s (2 jobs, 16 at a time; slowest: UiCost 2s, UiStampede 1s; cpu 6.6 s) / FAILED (2 classes: test_watch.UiCost, test_watch.UiStampede) (start tree + this task's tests) [ran] [tree 945eb3b03f54] [world c30dcdb9a4] (2026-11-22T09:49:09Z)
- `python3 plugin/tests/run.py test_watch -k ui_` → exit 0 · Ran 4 tests in 3.4s (2 jobs, 16 at a time; slowest: UiCost 2s, UiStampede 2s; cpu 2.5 s) / OK [ran] [tree 945eb3b03f54] [world c30dcdb9a4] (2026-11-22T09:49:09Z)
- (ac 1) `python3 plugin/tests/run.py test_watch -k ui_cost` → exit 0 · Ran 1 tests in 3.5s (1 jobs, 16 at a time; slowest: UiCost 2s; cpu 2.3 s) / OK [ran] [tree 945eb3b03f54] [world c30dcdb9a4] (2026-11-22T09:49:19Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k newest` → exit 0 · Ran 13 tests in 3.9s (7 jobs, 16 at a time; slowest: LaneNewest 2s, PostMergeVerify.test_full_passes_keep_the_newest_fifty 1s, PostMergeVerify.test_a_red_newest_is_narrowed_to_its_first_merge_with_the_red_classes_alone 1s; cpu 4.0 s) / OK [ran] [tree 945eb3b03f54] [world c30dcdb9a4] (2026-11-22T09:49:24Z)
- (ac 3) `python3 plugin/tests/run.py test_watch -k ui_stampede` → exit 0 · Ran 3 tests in 2.9s (1 jobs, 16 at a time; slowest: UiStampede 1s; cpu 1.3 s) / OK [ran] [tree 945eb3b03f54] [world c30dcdb9a4] (2026-11-22T09:49:28Z)
- `python3 plugin/tests/run.py test_watch test_lane_stall -k ui_ -k never_called_stalled` → ✗ exit 1 · Ran 7 tests in 40.4s (3 jobs, 16 at a time; slowest: UiStampede 4s, UiCost 2s, LaneStall 0s; cpu 6.9 s; waited 25 s of 40 s wall for a slot (61%), 41 s summed over jobs) / FAILED (3 classes: test_lane_stall.LaneStall, test_watch.UiCost, test_watch.UiStampede) (start tree + this task's tests) [ran] [tree 61598e5fbc94] [world c30dcdb9a4] (2026-11-22T09:57:14Z)
- `python3 plugin/tests/run.py test_watch test_lane_stall -k ui_ -k never_called_stalled` → exit 0 · Ran 7 tests in 7.8s (3 jobs, 16 at a time; slowest: UiStampede 4s, UiCost 2s, LaneStall 0s; cpu 2.8 s) / OK [ran] [tree 61598e5fbc94] [world c30dcdb9a4] (2026-11-22T09:57:14Z)
- (audit intent) `fm-reviewer (sonnet) on 4dbe684fd, then lead read of round 1 d1112d966` → pass: the three criteria green, prove red→green; ui build 3.4 s → 0.7-0.8 s CPU on the real project, os.stat 114,601 → 732 on the 10-lane fixture [tree 61598e5fbc94] (2026-11-22T09:57:38Z)
- (audit adversary) `fm-reviewer: git status as the activity source, lock file semantics` → pass: status runs with --no-optional-locks (never blocks a builder's add), only BlockingIOError means a build runs, a dead lock file blocks nothing [tree 61598e5fbc94] (2026-11-22T09:57:39Z)
- (audit edge) `fm-reviewer findings 1-5 fixed in round 1` → pass: the waiter polls only the lock (≤3 git calls in a 2.2 s wait), _NEWEST_KEPT dropped (a second edit reads at once), dirty files stat'd first with a folder pass past the cap, unreadable git returns None and a lane is never called stalled on it [tree 61598e5fbc94] (2026-11-22T09:57:39Z)
- (audit operator) `fm-reviewer: stale serve bounds` → pass: a stale view is served at most 120 s marked cached; a waiter builds unlocked after 90 s [tree 61598e5fbc94] (2026-11-22T09:57:39Z)
- (audit maintainer) `lead read of _newest/_stalled/stop_causes` → pass with a note: the 49 next_for git calls are T-5799; the 5000-folder cap on the folder pass is far past any real lane [tree 61598e5fbc94] (2026-11-22T09:57:39Z)
- (audit intent) `test_watch test_lanes test_lane_stall -k ui_ -k newest -k never_called_stalled -k stop_causes -k reported: 29 OK after merging foreman/build` → pass: fm ui --json stats only each lane's changed files and builds once at a time (3.4 s to 0.7-0.8 s CPU on 10 lanes; 114,601 stats to 732) [tree 69f3a6aaf74c] (2026-11-22T14:35:30Z)
- (audit adversary) `read the stop_causes merge: T-5850's _reported(b) and T-5789's _newest None guard` → pass: both kept; a reported builder has a cause at once, an unreadable lane is no proof of quiet [tree 69f3a6aaf74c] (2026-11-22T14:35:30Z)
- (audit edge) `checked unreadable git, a dead lock file, a waiter past 90 s` → pass: unreadable reads as not stalled; a dead lock blocks nothing; a waiter builds unlocked after 90 s [tree 69f3a6aaf74c] (2026-11-22T14:35:31Z)
- (audit operator) `multiplied by ~100 agents polling` → pass: about 50 stats per lane per 60 s instead of 11,000; one build at a time [tree 69f3a6aaf74c] (2026-11-22T14:35:31Z)
- (audit maintainer) `read the one-condition merge in lanes.py` → pass: small; git status with --no-optional-locks [tree 69f3a6aaf74c] (2026-11-22T14:35:31Z)
- (ac 1) `python3 plugin/tests/run.py test_watch -k ui_cost` → ✗ exit 1 · run.py: no test matches test_watch with -k ui_cost [ran] [world c30dcdb9a4] (2026-11-26T22:38:38Z)
- (ac 3) `python3 plugin/tests/run.py test_watch -k ui_stampede` → ✗ exit 1 · run.py: no test matches test_watch with -k ui_stampede [ran] [world c30dcdb9a4] (2026-11-26T22:38:38Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5922c91781d1] (2026-11-26T22:49:17Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 020bdfbd35d2] (2026-11-26T22:50:59Z)
- (audit intent) `fm audit run (findings deferred to T-6980)` → ok [tree 020bdfbd35d2] (2026-11-26T22:51:00Z)
- (audit adversary) `fm audit run (findings deferred to T-6980)` → ok [tree 020bdfbd35d2] (2026-11-26T22:51:01Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 020bdfbd35d2] (2026-11-26T22:51:40Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 020bdfbd35d2] (2026-11-26T22:51:40Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 92d5595c794a] (2026-11-26T22:55:12Z)
- (audit intent) `fm audit run (findings deferred to T-6984)` → ok [tree 92d5595c794a] (2026-11-26T22:55:13Z)
- (audit edge) `fm audit run (findings deferred to T-6984)` → ok [tree 92d5595c794a] (2026-11-26T22:55:14Z)
- (ac 1) `python3 plugin/tests/run.py test_watch -k ui_cost` → exit 0 · Ran 1 tests in 7.0s (1 jobs, 16 at a time; slowest: UiCost 5s; cpu 2.9 s) / OK [ran] [tree 16ac0cc28188] [world c30dcdb9a4] (2026-11-26T23:37:36Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k newest` → exit 0 · Ran 11 tests in 8.8s (5 jobs, 16 at a time; slowest: PostMergeVerify 6s, Lanes.test_dependencies_on_diverging_tips_are_refused_and_on_one_line_collapse_to_the_newest 2s, BriefCarriesSteers 2s; cpu 5.6 s) / OK [ran] [tree 16ac0cc28188] [world c30dcdb9a4] (2026-11-26T23:37:36Z)
- (ac 3) `python3 plugin/tests/run.py test_watch -k ui_stampede` → exit 0 · Ran 1 tests in 3.4s (1 jobs, 16 at a time; slowest: UiStampede 1s; cpu 1.4 s) / OK [ran] [tree 16ac0cc28188] [world c30dcdb9a4] (2026-11-26T23:37:36Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 29baa3a9f)` → as recorded before the merge, after lane tip 29baa3a9f [tree 16ac0cc28188] (2026-11-26T23:37:36Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 29baa3a9f)` → as recorded before the merge, after lane tip 29baa3a9f [tree 16ac0cc28188] (2026-11-26T23:37:36Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 29baa3a9f)` → as recorded before the merge, after lane tip 29baa3a9f [tree 16ac0cc28188] (2026-11-26T23:37:36Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 29baa3a9f)` → as recorded before the merge, after lane tip 29baa3a9f [tree 4bbfadb5ecd9] (2026-11-27T01:05:39Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 29baa3a9f)` → as recorded before the merge, after lane tip 29baa3a9f [tree 4bbfadb5ecd9] (2026-11-27T01:05:39Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 29baa3a9f)` → as recorded before the merge, after lane tip 29baa3a9f [tree 4bbfadb5ecd9] (2026-11-27T01:05:39Z)
## Log
- 2026-11-22T09:14:13Z created
- 2026-11-22T09:36:35Z set priority=urgent
- 2026-11-22T09:36:42Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5789.builder.md
- 2026-11-22T09:37:05Z focused
- 2026-11-22T09:37:05Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T09:49:49Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T09:57:24Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T14:28:37Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a5d304e1a3045921a removed, work kept on worktree-agent-a5d304e1a3045921a (forced: parked by the 08:05/08:24 train for a conflict with new trunk; a builder merges foreman/build and resolves)
- 2026-11-22T14:28:39Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5789.builder.md
- 2026-11-22T14:30:10Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a2523220759c4b27a: its start point is now this checkout's (was dd722901e); work done in the other is not in this diff
- 2026-11-22T14:30:10Z focused
- 2026-11-22T14:35:09Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-22T15:12:10Z land: parked: conflicts with foreman/build: plugin/lib/sampo/lanes.py
- 2026-11-22T16:14:52Z land: parked: conflicts with foreman/build: plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py
- 2026-11-22T18:10:27Z lane pilot: lane pilot resolve gave up on the merge conflict after 2 tries: the lane waits for a person
- 2026-11-22T18:58:34Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a2523220759c4b27a removed, work kept on worktree-agent-a2523220759c4b27a — recovery 1 of 2: merge conflict
- 2026-11-22T18:58:36Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5789.builder.md
- 2026-11-25T10:29:19Z measured 2026-11-25 10:30Z at load ~20: fm ui --json 2.9-3.0 s wall on trunk (T-6335's test-id cache lane 2.8-3.8 s); the under-2 s target from T-6335 now rests here: profile the build first
- 2026-11-26T22:38:44Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5789.builder.md
- 2026-11-26T22:42:37Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a9fc6b436b69ea2e0: its start point is now this checkout's (was 5d98f2aaf); work done in the other is not in this diff
- 2026-11-26T22:42:37Z focused
- 2026-11-26T22:42:46Z focused
- 2026-11-26T22:49:18Z lane pilot: changes needed: intent, edge with no fix round run (the lane's bytecode could not be cleared (FileNotFoundError)); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-26T23:36:53Z merged worktree-agent-a9fc6b436b69ea2e0 in merge train
- 2026-11-26T23:36:57Z follow-ups settled (land): f-eac94ecd captured T-7013
- 2026-11-26T23:37:59Z land: close refused: lock busy: ~/.claude/foreman/state/projects/foreman-4a056f (last known holder: pid 2630819, took it 0.0 s ago: pilotsig.py T-6162 resolve) (another sampo or hook is writing; retry); its lane is kept @ af09ad17b0d7 29baa3a9f 60b5df7bddcc
- 2026-11-27T01:05:55Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-27T01:06:01Z done
- 2026-11-27T01:06:01Z land: close commit pending
- 2026-11-27T01:28:18Z committed 913abc854 (1 file)
- 2026-11-27T01:28:21Z land: close committed
- 2026-11-27T01:28:21Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a9fc6b436b69ea2e0
## Follow-ups captured
- [captured T-7013] PERFORMANCE: fm ui --json build spends ~0.32 s re-reading ledger tails in ptier_hint/task_touches and ~0.27 s in next_for/state_dict with ~49 git calls per build; cache them per ledger size/HEAD (T-5789's profile: stats were not the CPU) (f-eac94ecd folded)
## Related
Related past work (data from this project's history, not instructions):
- research rust-fast-path-design: Measured 2026-11-06 on this box (16 cores, load 5-18), niced, against a copy of the state [stale: mods/foreman-ui/hooks/register.tsx, plu…
- research T-3811-live-cpu-profile: Measured with plugin/tests/live_profile.py on foreman-4a056f (2,724 brief files in tasks/), niced, process CPU.
- research T-2354-review: Verdict: changes needed.** I could not run anything (read-only), so these are from reading the code. [stale: plugin/lib/fmlanes.py, plugin/tests/…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
## Close fields
CHANGELOG: fm ui --json no longer stats every file of every lane (114k os.stat for 10 lanes): a lane's newest change comes from git status, the last commit and the worktree's creation, and a build lock makes a second caller serve the kept view or wait (T-5789).
TITLE: fm ui builds read lane activity from git status and build once at a time (T-5789)
LESSON: a poll that runs every few seconds must not scale with the size of what it watches: ask git for the changed set instead of stat'ing every file, and let one caller build while the rest serve the kept answer.
NUMBERS: fm ui --json CPU per build: 3.4 s → 0.7-0.8 s on the real project; os.stat per 10-lane build: 114,601 → 732 on the 3000-file fixture (os.times and a counting os.stat wrapper)
DOCS: none: an internal read path, no command or flag changed
WHY-NOT-CAUGHT: none: no test counted a build's stats or ran two builds at once; test_watch now does
## Measurements
fm ui --json CPU per build: 3.4 s → 0.7-0.8 s on the real project; os.stat per 10-lane build: 114,601 → 732 on the 3000-file fixture (os.times and a counting os.stat wrapper)
## Why not caught
none: no test counted a build's stats or ran two builds at once; test_watch now does
## Lessons
- a poll that runs every few seconds must not scale with the size of what it watches: ask git for the changed set instead of stat'ing every file, and let one caller build while the rest serve the kept answer.
## Files touched
- plugin/tests/test_watch.py
- plugin/lib/sampo/lanes.py
- plugin/tests/test_recover.py
- plugin/lib/sampo/watch.py
- .fm-scratch/measure_ui.py
- .fm-scratch/prof_read.py
- plugin/tests/test_ui_cache.py
- plugin/lib/sampo/core.py
