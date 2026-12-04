---
id: T-8316
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/tests/bench_hooks.py, plugin/tests/test_bench_hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/bench.py, plugin/tests/test_lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py]
depends_on: []
source: followup
created: 2026-11-29T23:25:49Z
updated: 2026-11-30T09:08:21Z
asked: derived
batch: [T-6510, T-7158, T-7278, T-7496, T-7917, T-7918, T-8246, T-8247]
inferred_deps: [T-3339, T-5584, T-5731]
inferred_why: T-3339: named in its request; T-5584: named in its request; T-5731: named in its request
planned_by: run-plan
rival_at: 2026-11-30T02:28:26Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_lane_train -k shape_run, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*', ! grep -q '^<<<<<<<' MASTER.md && test "$(git rev-list --parents -n1 HEAD | wc -w)" -eq 3]
base: 33af694c8309a563bf370099a851daf954382d9b
base_tree: 0608cf726c1f75649a03abbdb37c2d9dd5f16550
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-30T03:38:06Z
plan0_scope: [plugin/tests/bench_hooks.py, plugin/tests/test_bench_hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/bench.py]
builder_model: haiku
review_tree: 7166c6325645
changes_asked: ad14f65098b25a4e2
changes_asked_at: 2026-11-30T04:08:45Z
changes_asked_tree: 85786b38a4b7
ptier: normal
ptier_why: claimed M; 6 files; 314 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, 1 left out
verified: strong
unproven: [meaning]
builder_returned: 2026-11-30T04:26:47Z
returned_tip: c1da987a4620e090bc8d9f15c737d002d8927140
pilot_for: 2026-11-30T04:26:47Z
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-11-30T04:26:47Z
pilot_done_tip: de4fbc5af233a0a2b32b6975df2e57e897c44c96
pilot_done_at: 2026-11-30T04:35:20Z
pilot_exc_tip: de4fbc5af233a0a2b32b6975df2e57e897c44c96
pilot_exc_tries: 1
pilot_exc_code: 726a5b58a5c8
pilot_exc_at: 2026-11-30T04:35:20Z
deferred_to: T-8582
deferred_tree: 7166c6325645
reviewed_tip: 1b9aceedfbb913f800b62e25efa24d34e9fdda06
accepted_tip: 1b9aceedfbb913f800b62e25efa24d34e9fdda06
accepted_at: 1796013663.2
lane_stop: merged 2026-11-30T05:22:50Z
---
# Batch: FIX: test_bench_hooks HotPathImports fa…; A task finished inside its lane commits…; Lane gates measure a task's …
## Raw request
> T-6510: FIX: test_bench_hooks HotPathImports fails: PreToolUse:Bash loads tempfile, shutil, bz2, lzma, random via 'import fmguard' in _pre_tool_use (same import on foreman/build, so not from T-5088's diff; base run not measured)
> (a follow-up captured on T-5088)
> T-7158: FIX: a task finished inside its lane commits only the files its hooks saw edited after its focus: the lead's close of T-7153 committed CHANGELOG.md alone and left the seven code files uncommitted (audit prep's diff had the same hole), so a land would have merged a changelog line with no code. In a lane every change is the lane's task's: commit and diff the whole lane tree against its base
> T-7278: FIX: lane gates measure a task's diff from its recorded base_tree (set at focus); a task focused weeks before its close reads every trunk change as its own, so the speed, scope and sensitive gates refuse on files the task never touched (T-3339 closed on this)
> T-7496: test_bench_hooks HotPathImports red: the T-5731 watchdog's lazy import threading (hooks.py:7315) loads on every PreToolUse:Bash, so the hot-path test fails with or without T-5584
> (a follow-up captured on T-5584)
> T-7917: merged-trunk fixtures for the close gates not yet covered: _landed, _owed_companions, _commit_task, cmd_audit prep, audit_tree_past_merges (T-7297 follow-up)
> (a follow-up captured on T-7297)
> T-7918: task_base callers outside the close gates still diff trunk's files for a lane that merged trunk: prove --hunks/--vacuous/--same (cli.py 3764, 4086, 4109), prove.py:826, miss.py:91, split.py:131, map.py:794, objections.py:71, find.py:798, hooks.py:5500, train.py:7305 (T-7297 follow-up)
> (a follow-up captured on T-7297)
> T-8246: the PreToolUse watchdog marks at 4.5 s though the harness kill is 20 s: every call past 4.5 s writes and removes a marker; re-tune it (hooks.py HOOK_WATCH_S)
> (a follow-up captured on T-5782)
> T-8247: the lanes stall check (lanes.py ~5766), the local-run made check (lanes.py ~7849) and the close hook (hooks.py ~10125) still diff against main HEAD, not the lane's base (T-4348's class)
> (a follow-up captured on T-5782)
## Interpretation
Reading 1: do T-6510, T-7158, T-7278, T-7496, T-7917, T-7918, T-8246, T-8247 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8316. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-6510: FIX: test_bench_hooks HotPathImports fails: PreToolUse:Bash loads tempfile, shutil, bz2,… works — verify with `python3 plugin/tests/run.py test_bench_hooks -k HotPathImports`
- [x] T-7158: A task finished inside its lane commits only the files its hooks saw edited after its… works — verify with `python3 plugin/tests/run.py test_lanes -k LaneCommit`
- [x] T-7278: Lane gates measure a task's diff from its recorded base_tree (set at focus); a task… works — verify with `python3 plugin/tests/run.py test_lanes -k BaseTree`
- [x] T-7496: test_bench_hooks HotPathImports red: the T-5731 watchdog's lazy import threading… works — verify with `python3 plugin/tests/run.py test_bench_hooks -k HotPathImports`
- [x] T-7917: Merged-trunk fixtures for the close gates not yet covered: _landed, _owed_companions,… works — verify with `python3 plugin/tests/run.py test_lanes -k MergedTrunk`
- [x] T-7918: task_base callers outside the close gates still diff trunk's files for a lane that… works — verify with `python3 plugin/tests/run.py test_lanes -k TaskBase`
- [x] T-8246: The PreToolUse watchdog marks at 4.5 s though the harness kill is 20 s: every call past… works — verify with `python3 plugin/tests/run.py test_bench_hooks -k Watchdog`
- [x] T-8247: The lanes stall check (lanes.py ~5766), the local-run made check (lanes.py ~7849) and… works — verify with `python3 plugin/tests/run.py test_lanes -k StallBase`
## Non-goals
## Approach (options → choice → why)
1. use what exists: change the watchdog and import sites in place and pin each with its existing hot-path or lane test; fails if: a lazy import moved to another module still loads on every PreToolUse:Bash. 2. do less: fix only the two HotPathImports reds (T-6510, T-7496) and the watchdog marker (T-8246); likely outcome: the lane diff and base-tree members (T-7158, T-7278, T-7918, T-8247) stay on trunk's diff. 3. one shared base-diff helper that every lane gate and task_base caller uses; fails if: a caller needs the trunk-relative diff on purpose. Choice 3 (55%): T-7158, T-7278, T-7918 and T-8247 all diff against the wrong base, so one helper fixes the class at once, and the tests for each can pin it.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/tests/test_recover.py, plugin/lib/sampo/core.py; past FIXes T-5471, T-5472, T-5475, T-5906, T-6332.
## Execution prompt
## Steps
1. [x] T-6510: FIX: test_bench_hooks HotPathImports fails: PreToolUse:Bash loads tempfile, shutil, bz2,…
2. [x] T-7158: A task finished inside its lane commits only the files its hooks saw edited after its…
3. [x] T-7278: Lane gates measure a task's diff from its recorded base_tree (set at focus); a task…
4. [x] T-7496: test_bench_hooks HotPathImports red: the T-5731 watchdog's lazy import threading…
5. [x] T-7917: Merged-trunk fixtures for the close gates not yet covered: _landed, _owed_companions,…
6. [x] T-7918: task_base callers outside the close gates still diff trunk's files for a lane that…
7. [x] T-8246: The PreToolUse watchdog marks at 4.5 s though the harness kill is 20 s: every call past…
8. [x] T-8247: The lanes stall check (lanes.py ~5766), the local-run made check (lanes.py ~7849) and…
## Resume here
<!-- auto -->
- 2026-11-30T04:09:37Z steps 8/8 done
- git: foreman/T-8316; 6 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/tests/test_bench_hooks.py, plugin/tests/test_lanes.py
- touched since last checkpoint: plugin/tests/test_lanes.py
- failures met: sed: -e expression #0, char 0: unknown command: '
## Docs impact
none: no doc states the watchdog's old 4.5 s or the lane base; code comments updated from 5 s to the 20 s kill
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_bench_hooks -k HotPathImports` → exit 0 · Ran 3 tests in 12.2s (3 jobs, 16 at a time; slowest: HotPathImports.test_the_measurement_sees_what_the_interpreter_itself_imports_at_start 5s, HotPathImports.test_the_hot_events_load_no_heavy_module 5s, HotPathImports.test_core_finds_tempfiles_folder_and_makes_its_files_without_loading_it 0s; cpu 9.1 s; waited 8 s of 12 s wall for a slot (64%), 14 s summed over jobs) / OK [ran] [tree 4e5615f16f87] [world c30dcdb9a4] (2026-11-30T03:39:18Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k LaneCommit` → exit 0 · Ran 3 tests in 3.2s (1 jobs, 16 at a time; slowest: LaneCommit 2s; cpu 2.1 s) / OK [ran] [tree 6b89d1733aef] [world c30dcdb9a4] (2026-11-30T03:45:08Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k BaseTree` → exit 0 · Ran 2 tests in 2.5s (1 jobs, 16 at a time; slowest: BaseTree 1s; cpu 1.9 s) / OK [ran] [tree 37447543562a] [world c30dcdb9a4] (2026-11-30T03:48:10Z)
- (step 4) `python3 plugin/tests/run.py test_bench_hooks -k HotPathImports` → exit 0 · Ran 3 tests in 5.1s (3 jobs, 16 at a time; slowest: HotPathImports.test_the_measurement_sees_what_the_interpreter_itself_imports_at_start 4s, HotPathImports.test_the_hot_events_load_no_heavy_module 4s, HotPathImports.test_core_finds_tempfiles_folder_and_makes_its_files_without_loading_it 0s; cpu 8.5 s) / OK [ran] [tree 37447543562a] [world c30dcdb9a4] (2026-11-30T03:49:41Z)
- (step 5) `python3 plugin/tests/run.py test_lanes -k MergedTrunk` → exit 0 · Ran 3 tests in 2.1s (1 jobs, 16 at a time; slowest: MergedTrunkLaneCloseGates 1s; cpu 1.9 s) / OK [ran] [tree ecffd2e56924] [world c30dcdb9a4] (2026-11-30T03:50:00Z)
- (step 6) `python3 plugin/tests/run.py test_lanes -k TaskBase` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: TaskBase 1s; cpu 1.4 s) / OK [ran] [tree 353e97658336] [world c30dcdb9a4] (2026-11-30T03:50:26Z)
- (step 7) `python3 plugin/tests/run.py test_bench_hooks -k Watchdog` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: Watchdog 0s; cpu 1.1 s) / OK [ran] [tree f9f6e2739790] [world c30dcdb9a4] (2026-11-30T03:50:51Z)
- (step 8) `python3 plugin/tests/run.py test_lanes -k StallBase` → exit 0 · Ran 3 tests in 4.5s (1 jobs, 16 at a time; slowest: StallBase 3s; cpu 2.1 s) / OK [ran] [tree 85786b38a4b7] [world c30dcdb9a4] (2026-11-30T03:54:21Z)
- (step 1) `python3 plugin/tests/run.py test_bench_hooks -k HotPathImports` → exit 0 · Ran 3 tests in 4.6s (3 jobs, 16 at a time; slowest: HotPathImports.test_the_measurement_sees_what_the_interpreter_itself_imports_at_start 4s, HotPathImports.test_the_hot_events_load_no_heavy_module 4s, HotPathImports.test_core_finds_tempfiles_folder_and_makes_its_files_without_loading_it 0s; cpu 8.2 s) / OK [ran] [tree d6f581531346] [world c30dcdb9a4] (2026-11-30T04:17:13Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k LaneCommit` → exit 0 · Ran 3 tests in 2.5s (1 jobs, 16 at a time; slowest: LaneCommit 1s; cpu 2.0 s) / OK [ran] [tree d6f581531346] [world c30dcdb9a4] (2026-11-30T04:17:16Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k BaseTree` → exit 0 · Ran 3 tests in 2.5s (1 jobs, 16 at a time; slowest: BaseTree 1s; cpu 1.9 s) / OK [ran] [tree d6f581531346] [world c30dcdb9a4] (2026-11-30T04:17:20Z)
- (step 4) `python3 plugin/tests/run.py test_bench_hooks -k HotPathImports` → exit 0 · Ran 3 tests in 5.6s (3 jobs, 16 at a time; slowest: HotPathImports.test_the_measurement_sees_what_the_interpreter_itself_imports_at_start 4s, HotPathImports.test_the_hot_events_load_no_heavy_module 4s, HotPathImports.test_core_finds_tempfiles_folder_and_makes_its_files_without_loading_it 0s; cpu 8.6 s) / OK [ran] [tree d6f581531346] [world c30dcdb9a4] (2026-11-30T04:17:27Z)
- (step 5) `python3 plugin/tests/run.py test_lanes -k MergedTrunk` → exit 0 · Ran 3 tests in 3.3s (1 jobs, 16 at a time; slowest: MergedTrunkLaneCloseGates 2s; cpu 2.1 s) / OK [ran] [tree d6f581531346] [world c30dcdb9a4] (2026-11-30T04:17:34Z)
- (step 6) `python3 plugin/tests/run.py test_lanes -k TaskBase` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: TaskBase 1s; cpu 1.6 s) / OK [ran] [tree d6f581531346] [world c30dcdb9a4] (2026-11-30T04:17:37Z)
- (step 7) `python3 plugin/tests/run.py test_bench_hooks -k Watchdog` → exit 0 · Ran 3 tests in 2.7s (1 jobs, 16 at a time; slowest: Watchdog 1s; cpu 1.3 s) / OK [ran] [tree d6f581531346] [world c30dcdb9a4] (2026-11-30T04:17:41Z)
- (step 8) `python3 plugin/tests/run.py test_lanes -k StallBase` → exit 0 · Ran 3 tests in 5.1s (1 jobs, 16 at a time; slowest: StallBase 4s; cpu 2.1 s) / OK [ran] [tree d6f581531346] [world c30dcdb9a4] (2026-11-30T04:17:47Z)
- (audit intent) `fm-reviewer pass on the batch diff (one round): finding 1 lane_base fast-forward regression; 2 HEAVY threading exemption; 3/4 Watchdog test strength and stale 5 s comments` → 1: fixed red->green (BaseTree fast-forward test; lane_base uses the task start for a merged lane). 2: kept, decided (pre-existing exemption, batch changes no HEAVY entry). 3/4: Watchdog now drives the real timer (fires / cancelled); 5 s comments updated to 20 s [tree d6f581531346] (2026-11-30T04:18:02Z)
- (audit edge) `edge cases on the fixed paths: a lane merged by fast-forward (HEAD == trunk, own commits in start..HEAD); a lane with no start left (pruned base_tree); the watchdog's stubbed timer and a call answered before the threshold` → lane_base returns the start (or merge-base, or HEAD when none left) for a merged lane; no-start falls through to mb; the two new Watchdog tests cover fire and cancel [tree d6f581531346] (2026-11-30T04:18:07Z)
- `python3 plugin/tests/run.py test_lanes -k BaseTree` → ✗ exit 1 · Ran 3 tests in 9.4s (1 jobs, 16 at a time; slowest: BaseTree 1s; cpu 7.4 s) / FAILED (1 classes: test_lanes.BaseTree) (start tree + this task's tests) [ran] [tree d6f581531346] [world c30dcdb9a4] (2026-11-30T04:25:51Z)
- `python3 plugin/tests/run.py test_lanes -k BaseTree` → exit 0 · Ran 3 tests in 4.3s (1 jobs, 16 at a time; slowest: BaseTree 2s; cpu 2.0 s) / OK [ran] [tree d6f581531346] [world c30dcdb9a4] (2026-11-30T04:25:51Z)
- (ac 1) `python3 plugin/tests/run.py test_bench_hooks -k HotPathImports` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T04:17:27Z [ran] [tree d6f581531346] [world c30dcdb9a4] (2026-11-30T04:26:00Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k LaneCommit` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T04:17:16Z [ran] [tree d6f581531346] [world c30dcdb9a4] (2026-11-30T04:26:00Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k BaseTree` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T04:25:51Z [ran] [tree d6f581531346] [world c30dcdb9a4] (2026-11-30T04:26:00Z)
- (ac 4) `python3 plugin/tests/run.py test_bench_hooks -k HotPathImports` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T04:17:27Z [ran] [tree d6f581531346] [world c30dcdb9a4] (2026-11-30T04:26:00Z)
- (ac 5) `python3 plugin/tests/run.py test_lanes -k MergedTrunk` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T04:17:34Z [ran] [tree d6f581531346] [world c30dcdb9a4] (2026-11-30T04:26:00Z)
- (ac 6) `python3 plugin/tests/run.py test_lanes -k TaskBase` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T04:17:37Z [ran] [tree d6f581531346] [world c30dcdb9a4] (2026-11-30T04:26:00Z)
- (ac 7) `python3 plugin/tests/run.py test_bench_hooks -k Watchdog` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T04:17:41Z [ran] [tree d6f581531346] [world c30dcdb9a4] (2026-11-30T04:26:00Z)
- (ac 8) `python3 plugin/tests/run.py test_lanes -k StallBase` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T04:17:47Z [ran] [tree d6f581531346] [world c30dcdb9a4] (2026-11-30T04:26:00Z)
- (audit intent) `fm-reviewer pass on the batch diff; finding 1 (lane_base fast-forward) fixed red->green (sampo task prove: fails without, passes with); 2 kept as decided; 3/4 Watchdog tests drive the real timer, 5 s comments updated to 20 s; criteria 1-8 evidenced; test_core.LazyPatterns, test_lanes (2 tests) and test_hooks (3 tests) fail identically at base cf3fd0a180` → the eight members land with their criteria green; a fast-forward-landed lane counts its own files [tree d6f581531346] (2026-11-30T04:26:00Z)
- (audit edge) `fm-reviewer pass on the batch diff; finding 1 (lane_base fast-forward) fixed red->green (sampo task prove: fails without, passes with); 2 kept as decided; 3/4 Watchdog tests drive the real timer, 5 s comments updated to 20 s; criteria 1-8 evidenced; test_core.LazyPatterns, test_lanes (2 tests) and test_hooks (3 tests) fail identically at base cf3fd0a180` → a fast-forward landed lane uses its task start (then merge-base, then HEAD only when none is left); the watchdog fires once when unanswered and is cancelled when answered first [tree d6f581531346] (2026-11-30T04:26:00Z)
- (ac 1) `python3 plugin/tests/run.py test_bench_hooks -k HotPathImports` → exit 0 · Ran 3 tests in 7.4s (3 jobs, 16 at a time; slowest: HotPathImports.test_the_hot_events_load_no_heavy_module 6s, HotPathImports.test_the_measurement_sees_what_the_interpreter_itself_imports_at_start 5s, HotPathImports.test_core_finds_tempfiles_folder_and_makes_its_files_without_loading_it 0s; cpu 8.9 s) / OK [ran] [tree b4325ec88e593a99ebd3b075a6b3d7bf54737432] [world c30dcdb9a4] (2026-11-30T04:27:42Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k LaneCommit` → exit 0 · Ran 3 tests in 3.9s (1 jobs, 16 at a time; slowest: LaneCommit 2s; cpu 2.2 s) / OK [ran] [tree b4325ec88e593a99ebd3b075a6b3d7bf54737432] [world c30dcdb9a4] (2026-11-30T04:27:42Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k BaseTree` → exit 0 · Ran 3 tests in 3.5s (1 jobs, 16 at a time; slowest: BaseTree 2s; cpu 2.1 s) / OK [ran] [tree b4325ec88e593a99ebd3b075a6b3d7bf54737432] [world c30dcdb9a4] (2026-11-30T04:27:42Z)
- (ac 4) `python3 plugin/tests/run.py test_bench_hooks -k HotPathImports` → exit 0 · Ran 3 tests in 12.8s (3 jobs, 16 at a time; slowest: HotPathImports.test_the_hot_events_load_no_heavy_module 5s, HotPathImports.test_the_measurement_sees_what_the_interpreter_itself_imports_at_start 5s, HotPathImports.test_core_finds_tempfiles_folder_and_makes_its_files_without_loading_it 0s; cpu 9.0 s; waited 5 s of 13 s wall for a slot (43%), 7 s summed over jobs) / OK [ran] [tree b4325ec88e593a99ebd3b075a6b3d7bf54737432] [world c30dcdb9a4] (2026-11-30T04:27:42Z)
- (ac 5) `python3 plugin/tests/run.py test_lanes -k MergedTrunk` → exit 0 · Ran 3 tests in 4.2s (1 jobs, 16 at a time; slowest: MergedTrunkLaneCloseGates 2s; cpu 2.1 s) / OK [ran] [tree b4325ec88e593a99ebd3b075a6b3d7bf54737432] [world c30dcdb9a4] (2026-11-30T04:27:42Z)
- (ac 6) `python3 plugin/tests/run.py test_lanes -k TaskBase` → exit 0 · Ran 1 tests in 2.7s (1 jobs, 16 at a time; slowest: TaskBase 1s; cpu 1.6 s) / OK [ran] [tree b4325ec88e593a99ebd3b075a6b3d7bf54737432] [world c30dcdb9a4] (2026-11-30T04:27:42Z)
- (ac 7) `python3 plugin/tests/run.py test_bench_hooks -k Watchdog` → exit 0 · Ran 3 tests in 3.5s (1 jobs, 16 at a time; slowest: Watchdog 1s; cpu 1.3 s) / OK [ran] [tree b4325ec88e593a99ebd3b075a6b3d7bf54737432] [world c30dcdb9a4] (2026-11-30T04:27:42Z)
- (ac 8) `python3 plugin/tests/run.py test_lanes -k StallBase` → exit 0 · Ran 3 tests in 5.5s (1 jobs, 16 at a time; slowest: StallBase 4s; cpu 2.2 s) / OK [ran] [tree b4325ec88e593a99ebd3b075a6b3d7bf54737432] [world c30dcdb9a4] (2026-11-30T04:27:42Z)
- (ac 1) `python3 plugin/tests/run.py test_bench_hooks -k HotPathImports` → exit 0 · reused: passed on this lane tree before (b4325ec88) [ran] [tree b4325ec88e593a99ebd3b075a6b3d7bf54737432] [world c30dcdb9a4] (2026-11-30T04:29:24Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k LaneCommit` → exit 0 · Ran 3 tests in 31.1s (1 jobs, 16 at a time; slowest: LaneCommit 17s; cpu 2.4 s) / OK [ran] [tree b4325ec88e593a99ebd3b075a6b3d7bf54737432] [world c30dcdb9a4] (2026-11-30T04:29:24Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k BaseTree` → exit 0 · Ran 3 tests in 17.4s (1 jobs, 16 at a time; slowest: BaseTree 8s; cpu 2.3 s) / OK [ran] [tree b4325ec88e593a99ebd3b075a6b3d7bf54737432] [world c30dcdb9a4] (2026-11-30T04:29:24Z)
- (ac 4) `python3 plugin/tests/run.py test_bench_hooks -k HotPathImports` → exit 0 · reused: passed on this lane tree before (b4325ec88) [ran] [tree b4325ec88e593a99ebd3b075a6b3d7bf54737432] [world c30dcdb9a4] (2026-11-30T04:29:24Z)
- (ac 5) `python3 plugin/tests/run.py test_lanes -k MergedTrunk` → exit 0 · Ran 3 tests in 21.2s (1 jobs, 16 at a time; slowest: MergedTrunkLaneCloseGates 15s; cpu 2.3 s) / OK [ran] [tree b4325ec88e593a99ebd3b075a6b3d7bf54737432] [world c30dcdb9a4] (2026-11-30T04:29:24Z)
- (ac 6) `python3 plugin/tests/run.py test_lanes -k TaskBase` → exit 0 · Ran 1 tests in 14.1s (1 jobs, 16 at a time; slowest: TaskBase 6s; cpu 1.8 s) / OK [ran] [tree b4325ec88e593a99ebd3b075a6b3d7bf54737432] [world c30dcdb9a4] (2026-11-30T04:29:24Z)
- (ac 7) `python3 plugin/tests/run.py test_bench_hooks -k Watchdog` → exit 0 · Ran 3 tests in 21.1s (1 jobs, 16 at a time; slowest: Watchdog 2s; cpu 1.5 s) / OK [ran] [tree b4325ec88e593a99ebd3b075a6b3d7bf54737432] [world c30dcdb9a4] (2026-11-30T04:29:24Z)
- (ac 8) `python3 plugin/tests/run.py test_lanes -k StallBase` → exit 0 · Ran 3 tests in 15.5s (1 jobs, 16 at a time; slowest: StallBase 9s; cpu 2.3 s) / OK [ran] [tree b4325ec88e593a99ebd3b075a6b3d7bf54737432] [world c30dcdb9a4] (2026-11-30T04:29:24Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree b4325ec88e59] (2026-11-30T04:34:14Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b4325ec88e59] (2026-11-30T04:34:15Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b4325ec88e59] (2026-11-30T04:35:19Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree b4325ec88e59] (2026-11-30T04:35:20Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7166c6325645] (2026-11-30T04:40:58Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 7166c6325645] (2026-11-30T04:40:58Z)
- (audit intent) `fm audit run (findings deferred to T-8582)` → ok [tree 7166c6325645] (2026-11-30T04:40:59Z)
- (audit edge) `fm audit run (findings deferred to T-8582)` → ok [tree 7166c6325645] (2026-11-30T04:41:00Z)
- (audit maintainer) `fm audit run (findings deferred to T-8582)` → ok [tree 7166c6325645] (2026-11-30T04:41:00Z)
## Log
- 2026-11-29T23:25:49Z created
- 2026-11-30T02:26:13Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T03:37:30Z planning pass: wrote dissent from one model call
- 2026-11-30T03:37:58Z planning pass: scope plugin/tests/bench_hooks.py, plugin/tests/test_bench_hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/bench.py
- 2026-11-30T03:38:02Z lane: ~/.claude/foreman.lanes/T-8316 on foreman/T-8316
- 2026-11-30T03:38:06Z focused
- 2026-11-30T03:38:06Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-30T03:38:19Z focused
- 2026-11-30T03:44:58Z set scope=['plugin/tests/bench_hooks.py', 'plugin/tests/test_bench_hooks.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/bench.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/cli.py']
- 2026-11-30T03:45:01Z steer: scope widened to plugin/tests/test_lanes.py and plugin/lib/sampo/cli.py: T-7158's lane-own edit fix is in cli._others (the close's commit path), its test in test_lanes.LaneCommit
- 2026-11-30T03:46:17Z set scope=['plugin/tests/bench_hooks.py', 'plugin/tests/test_bench_hooks.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/bench.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/core.py']
- 2026-11-30T03:46:18Z steer: scope widened to plugin/lib/sampo/core.py (lane_base: a fast-forwarded lane's base is its HEAD, T-7278) and plugin/tests/test_lanes.py (BaseTree tests); the batch's lane-base members touch these
- 2026-11-30T03:50:54Z set scope=['plugin/tests/bench_hooks.py', 'plugin/tests/test_bench_hooks.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/bench.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/hooks.py']
- 2026-11-30T03:50:55Z steer: scope widened to plugin/lib/sampo/hooks.py: T-8246 re-tunes HOOK_WATCH_S there (its watchdog), T-8247's close hook (hooks ~10125) is the same file
- 2026-11-30T04:26:21Z done
- 2026-11-30T04:26:31Z committed de4fbc5af2 (7 files)
- 2026-11-30T04:26:47Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T04:35:20Z lane pilot: tip moved during review (lane was at c1da987a4620, now c1da987a4620); nothing accepted, rerun the pilot
- 2026-11-30T05:22:50Z merged foreman/T-8316 in merge train
- 2026-11-30T09:08:21Z lane removed: ~/.claude/foreman.lanes/T-8316
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Fix the lane-base diff class as one change (likeliest).** T-7158, T-7278, T-7918, T-8247 and T-7917 all come down to one fault: gates and commits diff against the wrong base. Some use the `base_tree` recorded at focus, some use main HEAD, and some use the hook-seen edit set. They should all diff …
- **Make `bench_hooks.py` HotPathImports green.** This is T-6510, T-7496 and T-8246. `import fmguard` in `_pre_tool_use` pulls in tempfile, shutil, bz2, lzma and random. The T-5731 watchdog's lazy `import threading` (hooks.py:7315) runs on every PreToolUse:Bash. `HOOK_WATCH_S` = 4.5 s against a 20 s …
- **Triage only.** Sort the eight items into those two clusters, mark duplicates (T-6510 and T-7496 are the same red test; T-8247 is a subset of T-7918), and ship nothing.
- **Fix only T-7158.** Close commits the whole lane tree against its base, because it is the one item that can land code-less merges.
Approaches:
- **Single base resolver.** Add a `lane_base(task)` in plugin/lib/sampo/lanes.py that returns `git merge-base <lane HEAD> <trunk>`, or the recorded base advanced past merge commits as `audit_tree_past_merges` already does. Make `task_base` delegate to it. Then `_commit_task` and `cmd_audit prep` stag…
- **Scoped variant.** Keep `base_tree` for non-lane tasks. Only when the task runs in a lane worktree, switch to the merge-base and the whole-tree diff. This keeps trunk-mode behaviour byte-identical.
- **Hot path, if bundled.** Split the part of fmguard that `_pre_tool_use` needs into a stdlib-light module, or defer the imports inside the functions that use them. Start the watchdog with `_thread.start_new_thread` or a `signal.alarm` timer instead of `threading`. Raise `HOOK_WATCH_S` toward roughl…
- **Fixtures.** Build a lane that merges trunk after focus, and assert that `_landed`, `_owed_companions`, `_commit_task`, audit prep, and the speed, scope and sensitive gates see only the lane's own files.
Failure modes:
- **Merge-base after a trunk merge.** Taking the merge-base after the lane merged trunk can still count trunk's files as the lane's when the merge pulled in conflict resolutions. It also shrinks to nothing if the lane was fast-forwarded. `audit_tree_past_merges` semantics must match.
- **Whole-tree commit in `_commit_task`.** Committing the whole lane tree also sweeps in untracked junk such as scratch files and `.sampo/` state, so ignore rules and the sensitive gate must run on that full set.
- **Leftover callers.** Updating close gates but missing a caller (hooks.py ~10125 close hook, lanes.py stall check, train.py:7305) leaves mixed bases. Gates would then disagree, for example scope passes while stall reports changes.
- **Hot-path import leaks.** Any new import in the resolver that sits on the PreToolUse path (hooks.py:5500 runs in hooks) re-breaks HotPathImports. Deferring imports in fmguard can also move the cost rather than remove it, if `_pre_tool_use` calls the deferred function every time.
## Dissent
- [x] rival reading: **Make `bench_hooks.py` HotPathImports green.** This is T-6510, T-7496 and T-8246. `import fmguard` in `_pre_tool_use` pulls in tempfile, shutil, bz2, lzma and random. The T-5731 watchdog's lazy `import threading` (hooks.py:7315) runs on every PreToolUse:Bash. `HOOK_WATCH_S` = 4.5 s against a 20 s … — answered: adopted: the HotPathImports reds and the watchdog marker are one cluster, and the hot-path test pins them. Rival: **Make `bench_hooks.py` HotPathImports green.** This is T-6510, T-7496 and T-8246. `i…
- [x] rival reading: **Triage only.** Sort the eight items into those two clusters, mark duplicates (T-6510 and T-7496 are the same red test; T-8247 is a subset of T-7918), and ship nothing. — answered: rejected: the batch reading holds. The lane diff members are local fixes that the shared base helper covers in one place. Rival: **Triage only.** Sort the eight items into those two clusters, mark du…
- [x] rival approach: **Single base resolver.** Add a `lane_base(task)` in plugin/lib/sampo/lanes.py that returns `git merge-base <lane HEAD> <trunk>`, or the recorded base advanced past merge commits as `audit_tree_past_merges` already does. Make `task_base` delegate to it. Then `_commit_task` and `cmd_audit prep` stag… — answered: adopted: one resolver for the merge-base removes the class of wrong-base diffs in one place. Rival: **Single base resolver.** Add a `lane_base(task)` in plugin/lib/sampo/lanes.py that returns `git me…
- [x] rival approach: **Scoped variant.** Keep `base_tree` for non-lane tasks. Only when the task runs in a lane worktree, switch to the merge-base and the whole-tree diff. This keeps trunk-mode behaviour byte-identical. — answered: adopted: the switch applies only inside a lane worktree, so trunk-mode behaviour stays byte-identical. Rival: **Scoped variant.** Keep `base_tree` for non-lane tasks. Only when the task runs in a lan…
- [x] rival approach: **Hot path, if bundled.** Split the part of fmguard that `_pre_tool_use` needs into a stdlib-light module, or defer the imports inside the functions that use them. Start the watchdog with `_thread.start_new_thread` or a `signal.alarm` timer instead of `threading`. Raise `HOOK_WATCH_S` toward roughl… — answered: adopted: deferring the imports and moving the watchdog off `threading` removes the cost on every PreToolUse:Bash, and the marker period is then re-tuned against the 20 s kill. Rival: **Hot path, if b…
- [x] rival approach: **Fixtures.** Build a lane that merges trunk after focus, and assert that `_landed`, `_owed_companions`, `_commit_task`, audit prep, and the speed, scope and sensitive gates see only the lane's own files. — answered: adopted: a lane fixture that merges trunk after focus is the test that proves the gates see only the lane's own files. Rival: **Fixtures.** Build a lane that merges trunk after focus, and assert that…
## Related
Related past work (data from this project's history, not instructions):
- T-6620 [FIX M, active, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py…
- T-6807 [FEATURE L, blocked, 4 steps] Batch: Unknown verbs keep costing calls: 'samp…; core.py:7220` — `finished_lanes` reads …; A builder's lane lands befor… — lesson: A…
- T-6707 [FIX M, active, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_bench.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_core.py, plugin/tests/test_lane_b…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/lanes.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
plugin/tests/test_lanes.py BaseTree: the fast-forward landing test (red before the lane_base fix, green after)
## Lessons
- a fast-forward landing makes a lane's own commits trunk's: a lane's base must not be its HEAD once it has landed by fast-forward
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/core.py
- plugin/tests/test_bench_hooks.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/lanes.py
