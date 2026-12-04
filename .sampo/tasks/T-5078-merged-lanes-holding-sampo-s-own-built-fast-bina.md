---
id: T-5078
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-19T05:27:01Z
updated: 2026-11-22T04:38:18Z
builder_model: haiku
base: fdf50b3b0d21fdb1db6d19c8e42cf4a5f22654ba
base_tree: 5594a56bf9146ca87688e933fa36dfbf583832d4
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-19T05:27:24Z
plan0_scope: []
builder_returned: 2026-11-19T05:57:12Z
lane_stop: merged 2026-11-19T12:23:29Z
lane_verified: ced370035e260574e21aed68a4af4f2fbcca865d
verified: strong
---
# Merged lanes holding Sampo's own built fast binary are removed: lane cleanup counts plugin/native/sampo-fast and its stamps as cache
## Raw request
> Merged lanes holding Sampo's own built fast binary are removed: lane cleanup counts plugin/native/sampo-fast and its stamps as cache
## Interpretation
Reading 1 (taken): merged lanes stay on disk because lanes._ignored/_is_cache (plugin/lib/sampo/lanes.py ~1319-1325, _LANE_CACHE ~2913) treat the fast build's outputs as user files; add them to the cache set. Reading 2 (ruled out): delete every ignored file in a merged lane; that loses a user's real ignored files.
## Assumptions (confidence)
## Acceptance criteria
- [x] a merged lane whose only untracked or ignored files are plugin/native/sampo-fast, sampo-fast.sha256, sampo-fast.src or .sampo-fast-* is removed by lane cleanup like one holding only cache — verify with `python3 plugin/tests/run.py test_lanes`
## Non-goals
## Approach (options → choice → why)
1) Add the four names to _LANE_CACHE; likely outcome: those lanes are removed; fails if: the fast build writes another name (grep fastbuild for every output path).
2) Use what exists: fastbuild already knows its output paths; import them into lanes so the two cannot drift; likely outcome: one source of the names; fails if: the import pulls fastbuild's start-up cost into lanes (keep it a plain constant).
3) Do less: a doctor note listing such lanes; likely outcome: the user removes them by hand; fails if: nobody acts on the note.
Choice: 1, the names taken from fastbuild's constants (85%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test in the lanes cleanup tests: a merged lane holding the built fast binary and its stamps is removed; one holding any other ignored file is kept
2. [x] extend lanes._LANE_CACHE (or _is_cache) with the fast binary and its stamp names
## Resume here
## Docs impact
none: no doc lists the lane cache names
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_lanes -k fast` → exit 0 · Ran 4 tests in 3.7s (4 jobs, 8 at a time; slowest: Lanes.test_rm_discards_a_merged_lane_holding_only_the_built_fast_binary 1s, Lanes.test_rm_keeps_a_lane_holding_another_ignored_file_beside_the_fast_binary 0s, Lanes.test_rm_discards_a_merged_lane_holding_untracked_fast_outputs 0s; cpu 1.8 s) / OK [ran] [tree 755295ce02fd] [world c30dcdb9a4] (2026-11-19T05:30:15Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 271 tests in 750.4s (145 jobs, 8 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, SelfChangeGate 8s, DesignRace 7s; cpu 121.2 s; waited 739 s of 750 s wall for a slot (98%), 5208 s summed over jobs; left free slots to others: a priority run 3 s of 750 s wall) / OK [ran] [tree 755295ce02fd] [world c30dcdb9a4] (2026-11-19T05:42:50Z)
- (audit intent) `main thread read lanes.py and the four tests` → met: ignored and untracked fast outputs count as cache in remove() and _left_work(); names pinned to fastbuild's constants by a test [tree 755295ce02fd] (2026-11-19T05:58:02Z)
- (audit adversary) `a user file with a fast-build name; a link` → the pattern is anchored to plugin/native/ and one path segment; the unlink takes regular files only, never a link, and only after the lane passed the cache check [tree 755295ce02fd] (2026-11-19T05:58:03Z)
- (audit edge) `quoted porcelain paths, a whole untracked folder, a locked worktree` → a quoted or folder line does not match and is kept as work (conservative); files unlinked before a refused remove are caches, rebuilt by doctor --repair [tree 755295ce02fd] (2026-11-19T05:58:03Z)
- (audit operator) `diff stat` → lanes.py and its tests only; no install or hook change [tree 755295ce02fd] (2026-11-19T05:58:03Z)
- (audit maintainer) `main thread` → one _cache_name/_cache_line path for both callers; follow-up logged: resume() would commit an untracked fast binary as WIP [tree 755295ce02fd] (2026-11-19T05:58:03Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → self docs: MASTER.md lacks fm headroom · ✗ exit 1 · Ran 15 tests in 65.3s (12 jobs, 8 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 5s, RenameAliases.test_an_old_import_path_is_the_same_module_object 0s, RenameAliases.test_completion_and_help_teach_the_sampo_names 0s; cpu 14.0 s; waited 56 s of 65 s wall for a slot (86%), 309 s summed over jobs); 10 more green in the cache / OK [ran] [tree 755295ce02fd] [world c30dcdb9a4] (2026-11-19T13:38:03Z)
- `python3 plugin/tests/run.py test_lanes -k test_rm_` → ✗ exit 1 · Ran 8 tests in 10.2s (8 jobs, 4 at a time; slowest: Lanes.test_rm_unlocks_a_finished_agents_worktree_once_merged 1s, Lanes.test_rm_keeps_ignored_files_and_frees_a_hand_deleted_lane 1s, Lanes.test_rm_waits_for_an_open_conflict_unless_the_task_is_dropped 1s; cpu 6.4 s) / FAILED (3 classes: test_lanes.Lanes.test_rm_discards_a_merged_lane_holding_untracked_fast_outputs, test_lanes.Lanes.test_rm_discards_a_merged_lane_holding_only_the_built_fast_binary, test_lanes.Lanes.test_rm_keeps_a_lane_holding_another_ignored_file_beside_the_fast_binary) (start tree + this task's tests) [ran] [tree 42a7d98b26f3] [world c30dcdb9a4] (2026-11-19T18:11:18Z)
- `python3 plugin/tests/run.py test_lanes -k test_rm_` → exit 0 · Ran 8 tests in 7.9s (8 jobs, 4 at a time; slowest: Lanes.test_rm_keeps_ignored_files_and_frees_a_hand_deleted_lane 1s, Lanes.test_rm_discards_a_merged_lane_holding_untracked_fast_outputs 1s, Lanes.test_rm_unlocks_a_finished_agents_worktree_once_merged 1s; cpu 3.6 s; waited 5 s of 8 s wall for a slot (64%), 13 s summed over jobs) / OK [ran] [tree 42a7d98b26f3] [world c30dcdb9a4] (2026-11-19T18:11:18Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 290 tests in 64.2s (224 jobs, 16 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, Land 5s, LanePrecheck 4s; cpu 146.0 s; waited 51 s of 64 s wall for a slot (80%), 594 s summed over jobs) / OK [ran] [tree 8876522e7fb2] [world c30dcdb9a4] (2026-11-22T02:49:18Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 8876522e7fb2] [world c30dcdb9a4] (2026-11-22T02:49:18Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 255e1cc98)` → as recorded before the merge, after lane tip 255e1cc98 [tree 8876522e7fb2] (2026-11-22T02:49:18Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 255e1cc98)` → as recorded before the merge, after lane tip 255e1cc98 [tree 8876522e7fb2] (2026-11-22T02:49:18Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 255e1cc98)` → as recorded before the merge, after lane tip 255e1cc98 [tree 8876522e7fb2] (2026-11-22T02:49:18Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 255e1cc98)` → as recorded before the merge, after lane tip 255e1cc98 [tree 8876522e7fb2] (2026-11-22T02:49:18Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 255e1cc98)` → as recorded before the merge, after lane tip 255e1cc98 [tree 8876522e7fb2] (2026-11-22T02:49:18Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 255e1cc98)` → as recorded before the merge, after lane tip 255e1cc98 [tree 8876522e7fb2] (2026-11-22T02:49:18Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree e0d9dc26db2b] [world c30dcdb9a4] (2026-11-22T04:38:18Z)
- (audit self) `the lens audits already recorded on the task (fm-reviewer passes and main-thread reads, each named in its entry); merged by the lane train; no new review at this close` → no findings [tree e0d9dc26db2b] (2026-11-22T04:38:18Z)
## Log
- 2026-11-19T05:27:01Z created
- 2026-11-19T05:27:08Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_lanes`
- 2026-11-19T05:27:10Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5078.builder.md
- 2026-11-19T05:27:24Z focused
- 2026-11-19T05:27:24Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-19T05:57:12Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T05:58:02Z builder noticed: lanes.resume() commits every uncommitted file as WIP, so an untracked sampo-fast binary in a resumed lane would be committed to its branch; follow-up: resume should skip _cache_line paths
- 2026-11-19T05:58:04Z check started on 255e1cc98 (pid 3297998, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5078.log)
- 2026-11-19T06:12:43Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-19T12:23:29Z merged worktree-agent-ad55e0e855bf942a2 in merge train
- 2026-11-19T13:38:03Z its lane's check is red: no failing class recorded (tip 255e1cc98; no retry until the tip moves)
- 2026-11-19T14:37:38Z land --merged: left active: a running train holds trunk: the close waits for it, and the next land retries it; its lane is kept
- 2026-11-19T16:29:19Z verified: the full suite is green on 787233b4a, which contains ced370035
- 2026-11-19T17:39:53Z land: close refused: T-5078 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5078 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5078 --run "<test cmd>", both times), or say why there is none (sampo task set T-5078 --section "Regression test" --text "none: <why>"); its lane … @ 54d8465c88a4 255e1cc98 74b9c0b6ba61
- 2026-11-19T17:41:04Z land --merged: left active: T-5078 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5078 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5078 --run "<test cmd>", both times), or say w…
- 2026-11-20T19:57:16Z land --merged: left active: the trunk's gates are red, so no close rides on them: ✓ fm doctor → exit 0 · WARN core integrity protected core differs from the last commit: plugin/lib/sampo/louhi.py, plugin/lib/sampo/models.py — commit it through a task, or git checkout it back / fm doctor: OK (67 pass, 19 warn, 0 fail) (32.7 s)…
- 2026-11-20T20:19:58Z land: close refused: T-5078 not finished, nothing ran: 1 thing missing; T-5078: the newest full sampo check on this tree failed (python3 plugin/tests/run.py: test_run.EnvClassified.test_every_env_name_sampo_reads_is_an_operator_switch_or_a_named_harness_name): fix it and run sampo check again before closing; its lane is kept @ ee88011852a8 255e1cc98 4b96c957ba4d
- 2026-11-22T00:37:00Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T02:15:08Z land: close refused: T-5078 not finished, nothing ran: 1 thing missing; T-5078: the newest full sampo check on this tree failed (python3 plugin/tests/bench_hooks.py --runs 20): fix it and run sampo check again before closing; its lane is kept @ ee88011852a8 255e1cc98 c17377dad809
- 2026-11-22T02:49:25Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T02:49:30Z done
- 2026-11-22T02:49:36Z committed 640ff1559 (1 file)
- 2026-11-22T02:49:40Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ad55e0e855bf942a2
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4951 [FIX M, active, 3 steps] A Rust lane that sets CARGO_TARGET_DIR to its own worktree builds a second copy beside…
- T-3969 [FIX S, active, 5 steps] The land's leftover pass: retry changed merged-open closes at each train boundary, and remove merged lanes of closed ta…
- research T-4717-review: Verdict: changes needed.** One finding blocks the merge (F1). The rest are non-blocking and ranked below. [stale: plugin/lib/sampo/lanes.py chang…
- decision 2026-11-14: Disk at 100% (1.5 GB free) stopped the merge train: freed 4 GB with sampo tidy --apply, sampo lane rm on 10 clean lanes already on the trunk, and gi…
## Close fields
CHANGELOG: Lane cleanup removes a merged lane whose only leftovers are the native fast build's outputs (plugin/native/sampo-fast, its .sha256 and .src stamps and .sampo-fast-* temp copies), ignored or untracked (T-5078)
TITLE: Lane cleanup treats the native fast build's outputs as cache (T-5078)
LESSON: A cache set must name every output its build writes; derive the names from the builder's own constants and test the two against each other.
NUMBERS: none: a behaviour fix with no timing or size metric
DOCS: none: no doc lists the lane cache names
WHY-NOT-CAUGHT: none: no lane test held a built fast binary; the merged lanes that stayed were found by reading why lane rm kept them
## Measurements
none: a behaviour fix with no timing or size metric
## Why not caught
none: no lane test held a built fast binary; the merged lanes that stayed were found by reading why lane rm kept them
## Lessons
- A cache set must name every output its build writes; derive the names from the builder's own constants and test the two against each other.
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
