---
id: T-3968
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T18:00:07Z
updated: 2026-11-09T10:09:05Z
builder_model: sonnet
base: 16fb5f3a3ce3c588094b6ce924932ca46014ba38
base_tree: 62202a2f16e4bd04fb71741f9597f0421c8407da
predict_minutes: 13
predict_attempts: 1
plan0_at: 2026-11-08T18:18:37Z
plan0_scope: []
builder_returned: 2026-11-08T18:20:21Z
lane_stop: merged 2026-11-08T19:25:19Z
lane_verified: cebb89eb18658b0799f49e118246ca75899af0bb
group: task close diffs judged against lane
verified: strong
---
# FIX: a merged lane's task closed from the main checkout is judged on the whole main diff…
## Raw request
> FIX: a merged lane's task closed from the main checkout is judged on the whole main diff since its base, not its lane's own diff: cli._task_files takes smap.changed(root, base) and c.task_diff(root, base) against the current tree, so every later merge's files and code count as this task's. On 2026-11-08 most of 63 hand-close refusals named the same 'security-sensitive: exec(, fetch(, http.client, sha1(, shell=True' (other tasks' code: T-3711, T-3808, T-3676 never touched it) and asked for adversary audits and scope reasons the lane never needed. When the brief's lane branch is an ancestor of HEAD, use base..lane tip for the files, the diff and the sensitive scan (the land's _close already keys audit freshness on the lane tip)
## Interpretation
Reading 1: when sampo task finish (or done) runs for a task whose lane branch is already merged into HEAD (the land's close from the main checkout, or a hand close after a train), cli._task_files measures base..lane tip, not base..the working tree: the files it touched, the security-sensitive scan and the diff the pre-audit reads come from the lane's own commits, so later merges by other tasks never count as this task's (scope reasons, adversary demands, stale audits). Reading 2 (ruled out): drop the sensitive scan for merged lanes; that would hide the lane's own exec or shell changes.
## Assumptions (confidence)
## Acceptance criteria
- [x] a task whose merged lane changed one plain file is not asked for an adversary audit or a scope reason when later merges in main touched exec/shell code and other files — verify with `python3 plugin/tests/run.py test_lane_land`
- [x] a task without a lane, or whose lane isn't merged, is judged as before (working tree since base) — verify with `python3 plugin/tests/run.py test_cli test_lane_land`
## Non-goals
## Approach (options → choice → why)
1. Do less: filter _theirs harder (attribute every later merge's files to its own task). Fails if: unattributed commits (hand edits, merges without a brief) still count. Likely outcome: fewer, not zero, false demands.
2. Use what exists: in _task_files, when b.meta lane_branch (or foreman/ID) resolves and is an ancestor of HEAD but not equal to base, take changed = git diff --name-only base tip and diff = git diff base tip (c._git), skipping touches made after the merge by others; the rest of the close unchanged. Fails if: a hand fix made in main after the merge for this task is missed (it would be its own commit, attributed by touches). Likely outcome: the 63-task backlog's shared 'exec(, fetch(, http.client, sha1(, shell=True' demands vanish; scope reasons only for the lane's files.
3. Full: record each lane's diff at merge time in the brief and judge every later close from it. Fails if: brief bloat and a new store to keep in sync. Likely outcome: same result, more parts.
Choice 2 (80%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test (test_lane_land): lane A changes a.txt and merges by a train; a later commit on main adds subprocess shell=True code in another file; sampo task finish A from main is refused today with 'security-sensitive' / a scope reason; after the fix it passes with only self audit
2. [x] cli._task_files: resolve the lane tip (b.meta lane_branch or foreman/ID); when it is an ancestor of HEAD, changed files and the diff are base..tip; else as now
3. [x] test_lane_land, test_cli, test_lane_train, test_left_out, test_rename_scan green; numbers: count of the 63 hand-close refusals naming a security-sensitive list from other tasks' code (from the land log) before → after (a dry finish on 3 of them)
## Resume here
## Docs impact
none: internal close-check behaviour
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lane_land 2>&1 | tail -25` → ✗ exit 1 · Ran 24 tests in 18.8s (2 jobs, 16 at a time; slowest: Land 16s, CloseFields 1s; cpu 19.3 s) / FAILED (1 classes: test_lane_land.Land) [ran] [tree 4515bdeefdea] [world 3c28630d6b] (2026-11-08T18:19:16Z)
- (audit self) `read cli._merged_lane_tip and _task_files diff: tip resolved from lane_branch, ancestor-of-HEAD check, tip==HEAD guard keeps in-lane closes on the working tree; changed files and sensitive diff both switch to base..tip; theirs filter still applies; test_lane_land new tests red before per builder, green after` → no issues [tree 853d7c67194a] (2026-11-08T18:21:13Z)
- (audit edge) `cases: lane_branch missing or deleted (rev-parse -q empty, so the old path), lane not merged (ancestor check fails, old path, test covers), fast-forward merge (tip equals HEAD, old path, same as today), git diff failure (changed empty, diff None so the T-0078 unreadable guard still fires)` → no issues; a hand fix in main after the merge done via shell is not counted (only Claude-recorded touches): accepted, noted [tree 853d7c67194a] (2026-11-08T18:21:14Z)
- (audit intent) `read the request (a merged lane's task closed from the main checkout was judged on the whole main diff since its base, so later merges' security-sensitive code asked it for adversary lenses) against the merged diff (cebb89eb1): _task_files takes the lane branch's tip when that tip is an ancestor of HEAD and not HEAD itself, and judges changed files and the diff on base..tip; a close in its own lane or a fast-forward still reads the working tree` → met: test_lane_land covers a lane A merged, then lane B's sensitive code merged, and A's close from the main checkout names only A's files [tree 07c5735bbe23] (2026-11-09T09:38:39Z)
- (step 1) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 0 tests in 6.2s (0 jobs, 16 at a time; slowest: ; cpu 2.1 s); 33 more green in the cache / OK [ran] [tree 387490d7c2e7] [world 3c28630d6b] (2026-11-09T10:00:38Z)
- (step 2) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 2 tests in 14.4s (2 jobs, 16 at a time; slowest: Restart.test_no_change_or_nothing_left_never_restarts_and_no_background_skips_the_exec 6s, Restart.test_changed_modules_with_lanes_still_ready_rest [ran] [tree 387490d7c2e7] [world 3c28630d6b] (2026-11-09T10:00:53Z)
- (step 3) `python3 plugin/tests/run.py test_lane_land test_cli test_lane_train` → exit 0 · Ran 62 tests in 11.0s (44 jobs, 16 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 7s, AuditPrep 5s, ForkServer.test_fm_calls_match_and_cost_a_fraction 3s; [ran] [tree 1ddfcaebc5f1] [world 3c28630d6b] (2026-11-09T10:01:05Z)
- `python3 plugin/tests/run.py test_lane_land` → ✗ exit 1 · Ran 33 tests in 25.5s (4 jobs, 16 at a time; slowest: Land 21s, CloseFields 2s, Restart 1s; cpu 26.8 s) / FAILED (3 classes: test_lane_land.Land, test_lane_land.Restart, test_lane_land.FreshProcess) (start tree + this task's tests) [ran] [tree f1caf94dc4fd] [world 3c28630d6b] (2026-11-09T10:01:41Z)
- `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 30 tests in 9.3s (30 jobs, 16 at a time; slowest: Land.test_ships_after_each_train 7s, Land.test_urgent_lanes_land_first_then_performance_then_the_users_asks_then_the_rest 5s, Land.test_each_train [ran] [tree f1caf94dc4fd] [world 3c28630d6b] (2026-11-09T10:01:41Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 8 tests in 45.9s (3 jobs, 16 at a time; slowest: Restart.test_no_change_or_nothing_left_never_restarts_and_no_background_skips_the_exec 6s, Restart.test_changed_modules_with_lanes_still_ready_rest [ran] [tree 3a3c4efdca93] [world 3c28630d6b] (2026-11-09T10:08:31Z)
- (ac 2) `python3 plugin/tests/run.py test_cli test_lane_land` → exit 0 · Ran 160 tests in 104.6s (82 jobs, 16 at a time; slowest: AffectedPairs 6s, DecisionsResearchSelf 5s, CaptureAndIntake 5s; cpu 57.3 s); 71 more green in the cache / OK [ran] [tree 3a3c4efdca93] [world 3c28630d6b] (2026-11-09T10:08:31Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 43c40778f)` → as recorded before the merge, after lane tip 43c40778f [tree 3a3c4efdca93] (2026-11-09T10:08:31Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 43c40778f)` → as recorded before the merge, after lane tip 43c40778f [tree 3a3c4efdca93] (2026-11-09T10:08:31Z)
## Log
- 2026-11-08T18:00:07Z created
- 2026-11-08T18:09:45Z planned: it has criteria and steps
- 2026-11-08T18:09:46Z set status=planned
- 2026-11-08T18:18:24Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3968.builder.md
- 2026-11-08T18:18:37Z focused
- 2026-11-08T18:18:37Z predicted from its closes: 13 min, 1 attempt(s)
- 2026-11-08T18:20:21Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-08T19:25:19Z merged worktree-agent-a60eebec232f874e3 in merge train
- 2026-11-08T19:55:51Z verified: the full suite is green on 5498b806b, which contains cebb89eb1
- 2026-11-08T20:52:39Z land: close refused: T-3968 not finished, nothing ran:; give --run "<cmd>" (or record evidence): step 1 (failing test (test_lane_land): lane A changes a.t…), step 2 (cli._task_files: resolve the lane tip (b.meta lan…), step 3 (test_lane_land, test_cli, test_lane_train, test_l…) has no verify command or evidence of its own; audit missing: --lens 'intent: <result>'; no red→green proof: sampo task prove T-3968 --run "<t… @ fc6ed003de73 43c40778f
- 2026-11-09T02:57:56Z land: close refused: T-3968 not finished, nothing ran:; give --run "<cmd>" (or record evidence): step 1 (failing test (test_lane_land): lane A changes a.t…), step 2 (cli._task_files: resolve the lane tip (b.meta lan…), step 3 (test_lane_land, test_cli, test_lane_train, test_l…) has no verify command or evidence of its own; audit missing: --lens 'intent: <result>'; no red→green proof: sampo task prove T-3968 --run "<t… @ fc6ed003de73 43c40778f
- 2026-11-09T09:30:59Z land: close refused: T-3968 not finished, nothing ran:; give --run "<cmd>" (or record evidence): step 1 (failing test (test_lane_land): lane A changes a.t…), step 2 (cli._task_files: resolve the lane tip (b.meta lan…), step 3 (test_lane_land, test_cli, test_lane_train, test_l…) has no verify command or evidence of its own; audit missing: --lens 'intent: <result>'; no red→green proof: sampo task prove T-3968 --run "<t… @ fc6ed003de73 43c40778f
- 2026-11-09T10:08:55Z done
- 2026-11-09T10:09:00Z committed 3211ea001 (1 file)
- 2026-11-09T10:09:05Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a60eebec232f874e3
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3696 [PERFORMANCE S, active, 4 steps] Sampo check --affected in a lane diffs from the task's start commit (cli.affected:…
- T-3940 [FIX S, active, 3 steps] Sampo task prove ignores a task's lane: before the merge it runs on the main checkout…
- T-2784 [FIX M, done, 3 steps] fm task finish answers only for the task's own changes when other lanes merge while it is focused: files a merge commit of another task's l…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
- the similar finished task took 3 steps
## Close fields
CHANGELOG: A merged lane's task closed from the main checkout is now judged on its own base..tip diff, so later merges' exec/shell code and files no longer demand adversary audits or scope reasons (T-3968)
TITLE: Judge a merged lane's close on its own diff (T-3968)
LESSON: A close that measures "since base" against the live tree inherits every later merge; pin the measurement to the task's own commits once they exist.
DOCS: none: internal close-check behaviour
NUMBERS: none: measured only by the regression test (a later shell=True merge no longer marks the merged lane risky)
## Why not caught
A land-level test that closes a merged lane from the main checkout after a later merge with shell=True code; the land tests closed each lane right after its own merge, so main never held other tasks' code at close time. Now covered by test_a_merged_lane_is_judged_on_its_own_diff_not_later_merges.
## Measurements
none: measured only by the regression test (a later shell=True merge no longer marks the merged lane risky)
## Lessons
- A close that measures "since base" against the live tree inherits every later merge; pin the measurement to the task's own commits once they exist.
## Files touched
- plugin/tests/test_lane_land.py
- plugin/lib/sampo/cli.py
