---
id: T-6896
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-26T04:28:14Z
updated: 2026-11-26T18:27:45Z
asked: derived
builder_model: haiku
base: d8006f0406fece000482924568bfef170da87d56
base_tree: 5938b44c8b4c12a06945c9e640035eb1a129ccd4
predict_minutes: 20
predict_attempts: 1
plan0_at: 2026-11-26T04:29:19Z
plan0_scope: []
recoveries: [uncommitted@2026-11-26T16:14:19Z]
builder: 2026-11-26T16:14:21Z
builder_proc: archbox-hardened|pid:[4026531836]|695143|10364310
review_tree: d08096c4842f
changes_asked: aefe83f23bb746945
changes_asked_at: 2026-11-26T17:22:38Z
changes_asked_tree: c1b56af2fc7e
ptier: normal
ptier_why: claimed M; 16 files; 664 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/ideas.py, plugin/lib/sampo/lanes.py, 1 left out
verified: strong
unproven: [docs]
---
# Post-merge red on trunk after train 3: ShipNoWait patches train.cli (train imports cli lazily now); SpeedStandingAccept's subprocess-off-hook-path and full-suite dict/int-default cases find no block
## Raw request
> Post-merge red on trunk after train 3: ShipNoWait patches train.cli (train imports cli lazily now); SpeedStandingAccept's subprocess-off-hook-path and full-suite dict/int-default cases find no block
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] ShipNoWait green on trunk — verify with `python3 plugin/tests/run.py test_train -k ShipNoWait`
- [x] SpeedStanding classes green; a fix in lanes.speed_blocks, not a loosened test — verify with `python3 plugin/tests/run.py test_lanes -k SpeedStanding`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] ShipNoWait: patch sampo.cli.out where cmd_land imports it
2. [x] SpeedStanding: find why speed_blocks misses the two cases on merged trunk, fix the code
## Resume here
<!-- auto -->
- 2026-11-26T18:25:24Z steps 2/2 done
- git: foreman/build; 17 uncommitted: MASTER.md, docs/map/files-lib-6.md, docs/map/ops-1.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/ideas.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/run.py, plugin/tests/test_lane_flow.py, plugin/tests/test_lanepilot_fix.py
- ruled out: awaiting_merge treats the lane as still running.
- failures met: typeerror: 'cmd' object is not iterable; failed class: test_lane_flow.liveflow.test_gated_project_unchanged; failed class: test_train.behindaffected.test_behind_affected_every_sweep_is_a_full_pass_a…
## Docs impact
docs/map/files-lib-6.md (the land's ship wait defaults to 0), docs/map/ops-1.md (the per-class memory cap), MASTER.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_train -k ShipNoWait` → ✗ exit 1 · Ran 2 tests in 7.1s (1 jobs, 16 at a time; slowest: ShipNoWait 2s; cpu 6.4 s) / FAILED (1 classes: test_train.ShipNoWait) [ran] [world c30dcdb9a4] (2026-11-26T04:28:37Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k SpeedStanding` → ✗ exit 1 · Ran 42 tests in 10.2s (2 jobs, 16 at a time; slowest: SpeedStandingAccept 9s, SpeedStanding 1s; cpu 10.3 s) / FAILED (2 classes: test_lanes.SpeedStandingAccept, test_lanes.SpeedStanding) [ran] [world c30dcdb9a4] (2026-11-26T04:28:37Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k ShipNoWait` → exit 0 · (no output) [ran] [tree 18f05f2cc897] [world c30dcdb9a4] (2026-11-26T04:32:30Z)
- (step 1) `python3 plugin/tests/run.py test_train -k ShipNoWait` → exit 0 · (no output) [ran] [tree 18f05f2cc897] [world c30dcdb9a4] (2026-11-26T04:32:30Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k SpeedStanding` → ✗ exit 1 · Ran 42 tests in 26.0s (2 jobs, 16 at a time; slowest: SpeedStandingAccept 11s, SpeedStanding 1s; cpu 12.8 s) / FAILED (2 classes: test_lanes.SpeedStandingAccept, test_lanes.SpeedStanding) [ran] [tree 18f05f2cc897] [world c30dcdb9a4] (2026-11-26T04:33:02Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k SpeedStanding` → exit 0 · Ran 42 tests in 15.5s (2 jobs, 16 at a time; slowest: SpeedStandingAccept 13s, SpeedStanding 1s; cpu 13.2 s) / OK [ran] [tree fe5b3596c202] [world c30dcdb9a4] (2026-11-26T04:34:14Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k SpeedStanding` → exit 0 · Ran 42 tests in 15.5s (2 jobs, 16 at a time; slowest: SpeedStandingAccept 13s, SpeedStanding 1s; cpu 13.2 s) / OK [ran] [tree fe5b3596c202] [world c30dcdb9a4] (2026-11-26T04:34:14Z)
- `python3 plugin/tests/run.py test_train -k ShipNoWait` → ✗ exit 1 · Ran 2 tests in 7.7s (1 jobs, 16 at a time; slowest: ShipNoWait 2s; cpu 7.0 s) / FAILED (1 classes: test_train.ShipNoWait) (start tree + this task's tests) [ran] [tree 993611f10c51] [world c30dcdb9a4] (2026-11-26T16:23:26Z)
- `python3 plugin/tests/run.py test_train -k ShipNoWait` → ✗ exit 1 · Ran 2 tests in 3.3s (1 jobs, 16 at a time; slowest: ShipNoWait 2s; cpu 2.6 s) / FAILED (1 classes: test_train.ShipNoWait) [ran] [tree 993611f10c51] [world c30dcdb9a4] (2026-11-26T16:23:26Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k ShipNoWait` → exit 0 · Ran 2 tests in 3.5s (1 jobs, 16 at a time; slowest: ShipNoWait 2s; cpu 2.9 s) / OK [ran] [tree d08096c4842f] [world c30dcdb9a4] (2026-11-26T16:26:14Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k SpeedStanding` → exit 0 · Ran 42 tests in 10.5s (31 jobs, 16 at a time; slowest: SpeedStandingAccept.test_each_blocking_call_on_a_hook_path_blocks_accept 2s, SpeedStandingAccept.test_the_other_ways_to_start_or_wait_a_child_block_too 2s, SpeedStandingAccept.test_the_spawn_spellings_an_alias_or_a_module_call_use_block_too 1s; cpu 21.8 s; waited 9 s of 11 s wall for a slot (81%), 88 s summed over jobs; left free slots to others: a priority run 5 s of 11 s wall) / OK [ran] [tree d08096c4842f] [world c30dcdb9a4] (2026-11-26T16:26:25Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k SpeedStanding` → exit 0 · Ran 42 tests in 11.4s (31 jobs, 16 at a time; slowest: SpeedStandingAccept.test_each_blocking_call_on_a_hook_path_blocks_accept 2s, SpeedStandingAccept.test_the_other_ways_to_start_or_wait_a_child_block_too 2s, SpeedStandingAccept.test_the_spawn_spellings_an_alias_or_a_module_call_use_block_too 1s; cpu 22.4 s; waited 9 s of 11 s wall for a slot (83%), 90 s summed over jobs; left free slots to others: a priority run 6 s of 11 s wall) / OK [ran] [tree d08096c4842f] [world c30dcdb9a4] (2026-11-26T16:26:38Z)
- (step 1) `python3 plugin/tests/run.py test_train -k ShipNoWait` → exit 0 · Ran 2 tests in 3.4s (1 jobs, 16 at a time; slowest: ShipNoWait 2s; cpu 2.7 s) / OK [ran] [tree d08096c4842f] [world c30dcdb9a4] (2026-11-26T16:26:47Z)
- (audit intent) `fm-reviewer pass on the diff (research T-6896-review)` → the land never waits for its own ship (default 0, the T-6858 review intent; SAMPO_LAND_SHIP_WAIT_S asks a bounded wait); ShipNoWait patches train.cli and its sleep raises at once, so a red run fails in ms instead of busy-looping to 38.7 GB; SpeedStanding finds the subprocess-off-hook-path and full-suite dict/int/bool defaults [tree 4d23122277e9] (2026-11-26T16:35:47Z)
- (audit adversary) `hostile env values for the wait and an ambient env leak` → 'abc' (ValueError), nan, inf, -5 all give a 0 s wait, one subTest each; ambient FOREMAN_/SAMPO_LAND_SHIP_WAIT_S pinned out of the test env; residual LOW: SPEED_SUITE misses full = 2 style integers other than 1 [tree 4d23122277e9] (2026-11-26T16:35:48Z)
- (audit edge) `brief_merged-only stage, an ended ship, a joined ship` → brief_merged-only stages give no lane flag (asserted); a ship already ended is still read and reported; a join keeps its not-awaited path; stage test 1 OK, SpeedStanding 42 OK, ShipNoWait 2 OK, all under a memory cap [tree 4d23122277e9] (2026-11-26T16:35:48Z)
- `sampo check: fm doctor; python3 plugin/tests/e2e/roundtrip.py; python3 plugin/tests/bench_hooks.py --runs 20; claude plugin test mods/foreman-ui; python3 plugin/tests/run.py; fm replay; python3 -I plugin/lib/sampo/workflowlint.py` → ✗ exit 1 · 2 of 7 failed: test_lane_flow.LiveFlow.test_clean_return_reviews_lands_closes, test_lane_flow.LiveFlow.test_findings_stop_flow, test_lane_flow.LiveFlow.test_gated_project_unchanged, test_lane_train.AffectedGate.test_the_gate_names_only_the_affected_modules_and_the_rule_tests, test_lane_train.MergedAffected.test_a_change_to_a_new_name_alone_sends_the_importers_to_the_verify_not_the_gate, test_lane_train.MergedAffected.test_a_module_change_runs_the_patching_importing_and_data_naming_tests_on_the_merged_tip, test_lanepilot_fix.SensitiveFix, test_leftover_procs.LaneRemoval.test_removing [ran] [tree 4d23122277e9] [world c30dcdb9a4] (2026-11-26T16:53:22Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k ShipNoWait` → exit 0 · Ran 2 tests in 2.2s (1 jobs, 16 at a time; slowest: ShipNoWait 2s; cpu 1.9 s) / OK [ran] [tree d18627b1776f] [world c30dcdb9a4] (2026-11-26T17:40:30Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k SpeedStanding` → exit 0 · Ran 42 tests in 2.6s (31 jobs, 16 at a time; slowest: SpeedStandingAccept.test_each_blocking_call_on_a_hook_path_blocks_accept 2s, SpeedStandingAccept.test_the_other_ways_to_start_or_wait_a_child_block_too 2s, SpeedStandingAccept.test_the_posix_spawn_and_getattr_spellings_on_a_hook_path_block 1s; cpu 22.6 s) / OK [ran] [tree d18627b1776f] [world c30dcdb9a4] (2026-11-26T17:40:30Z)
- (audit intent) `one sampo:fm-reviewer pass (adversary + edge) over the whole diff; each finding verified against the code, the two real ones fixed test-first; full sampo check: the only red is LiveFlow (T-6894, pre-existing); the gate's priority rerun of the 7 load-time reds left only LiveFlow` → the post-merge reds are green (ShipNoWait patches the cli train imports lazily; SpeedStandingAccept's subprocess-off-hook-path and full-suite dict/int-default cases block), and the busy loop behind the 22:34 OOM cannot recur: cmd_land's own-ship wait defaults to 0 (FOREMAN_LAND_SHIP_WAIT_S), so a mocked always-alive ship returns at once [tree d18627b1776f] (2026-11-26T17:40:30Z)
- (audit adversary) `one sampo:fm-reviewer pass (adversary + edge) over the whole diff; each finding verified against the code, the two real ones fixed test-first; full sampo check: the only red is LiveFlow (T-6894, pre-existing); the gate's priority rerun of the 7 load-time reds left only LiveFlow` → ideas.sweep_orphans could SIGKILL its own process group when it ran inside a dead helper's group: fixed test-first (test_reaper Sweep.test_a_sweep_inside_the_dead_leaders_group_never_ends_itself, red then green); end_lane_procs reading every mount namespace is deliberate: a lane folder is a real path shared into sandboxes, so a sandboxed command left in a removed lane is its leftover [tree d18627b1776f] (2026-11-26T17:40:30Z)
- (audit edge) `one sampo:fm-reviewer pass (adversary + edge) over the whole diff; each finding verified against the code, the two real ones fixed test-first; full sampo check: the only red is LiveFlow (T-6894, pre-existing); the gate's priority rerun of the 7 load-time reds left only LiveFlow` → a SAMPO_TEST_MEM_MB past rlim_t raised OverflowError and killed the class before its first test: each limit is now set on its own (test_run_memcap MemCap.test_a_cap_past_what_the_kernel_takes_leaves_the_rest_standing, red then green); 0, negative and garbage values covered by CapKnob [tree d18627b1776f] (2026-11-26T17:40:30Z)
- (audit intent) `self: root cause of the 2026-11-25 22:34 global OOM was ShipNoWait: mocked _ship_alive=True + bare-mock sleep made cmd_land busy-loop _ship_wait(p,1800) recording mock calls to 38.7 GB; cmd_land now never waits on its own ship (FOREMAN_LAND_SHIP_WAIT_S, default 0). Same commit: T-6927 cli._symbol_names NameError (every gate ran the full suite) fixed by a local import + symtable lint in test_suite_hygiene; T-6926 run.py BOOT child caps RLIMIT_DATA at SAMPO_TEST_MEM_MB (6144), RLIMIT_CORE=1, oom_score_adj 500, peak RSS reported; lanes.end_procs and ideas.sweep_orphans go through killsafe (never signal own/ancestor groups); LiveFlow (T-6894) moves its worktree to a real agent-<id> folder and pins the gated path with a newer red run. Full sampo check green on this tree (run.py OK 908.5 s, doctor 0 fail, roundtrip 17/17)` → the user's ask was fix what actually crashes the machine: the runaway test is bounded twice (no wait loop, 6 GB child cap), cores are off, and the trunk-red classes this task named are green [tree 60ed007c901e] (2026-11-26T18:27:25Z)
- (audit edge) `self: root cause of the 2026-11-25 22:34 global OOM was ShipNoWait: mocked _ship_alive=True + bare-mock sleep made cmd_land busy-loop _ship_wait(p,1800) recording mock calls to 38.7 GB; cmd_land now never waits on its own ship (FOREMAN_LAND_SHIP_WAIT_S, default 0). Same commit: T-6927 cli._symbol_names NameError (every gate ran the full suite) fixed by a local import + symtable lint in test_suite_hygiene; T-6926 run.py BOOT child caps RLIMIT_DATA at SAMPO_TEST_MEM_MB (6144), RLIMIT_CORE=1, oom_score_adj 500, peak RSS reported; lanes.end_procs and ideas.sweep_orphans go through killsafe (never signal own/ancestor groups); LiveFlow (T-6894) moves its worktree to a real agent-<id> folder and pins the gated path with a newer red run. Full sampo check green on this tree (run.py OK 908.5 s, doctor 0 fail, roundtrip 17/17)` → a land with FOREMAN_LAND_SHIP_WAIT_S unset returns at once; set >0 it waits bounded; a test whose mocks keep a loop alive now dies at 6 GB in its own child, not the host [tree 60ed007c901e] (2026-11-26T18:27:25Z)
- (audit adversary) `self: root cause of the 2026-11-25 22:34 global OOM was ShipNoWait: mocked _ship_alive=True + bare-mock sleep made cmd_land busy-loop _ship_wait(p,1800) recording mock calls to 38.7 GB; cmd_land now never waits on its own ship (FOREMAN_LAND_SHIP_WAIT_S, default 0). Same commit: T-6927 cli._symbol_names NameError (every gate ran the full suite) fixed by a local import + symtable lint in test_suite_hygiene; T-6926 run.py BOOT child caps RLIMIT_DATA at SAMPO_TEST_MEM_MB (6144), RLIMIT_CORE=1, oom_score_adj 500, peak RSS reported; lanes.end_procs and ideas.sweep_orphans go through killsafe (never signal own/ancestor groups); LiveFlow (T-6894) moves its worktree to a real agent-<id> folder and pins the gated path with a newer red run. Full sampo check green on this tree (run.py OK 908.5 s, doctor 0 fail, roundtrip 17/17)` → killsafe refuses own pgid/ancestors so a sweep can't kill the lead or tmux; the data cap applies only to the test child, never the runner [tree 60ed007c901e] (2026-11-26T18:27:25Z)
## Log
- 2026-11-26T04:28:14Z created
- 2026-11-26T04:28:17Z set priority=urgent
- 2026-11-26T04:28:43Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6896.builder.md
- 2026-11-26T04:29:19Z focused
- 2026-11-26T04:29:19Z predicted from its closes: 20 min, 1 attempt(s)
- 2026-11-26T04:29:26Z focused
- 2026-11-26T16:14:19Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-ade67fd4066a152e4 removed, work kept on worktree-agent-ade67fd4066a152e4 — recovery 1 of 2: process ended with work uncommitted
- 2026-11-26T16:14:21Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6896.builder.md
- 2026-11-26T16:22:50Z focused
- 2026-11-26T16:23:12Z set tier=M
- 2026-11-26T16:23:13Z steer: root cause of the 2026-11-25 22:34 global OOM: the builder's rerun of ShipNoWait after the mock fix busy-looped _ship_wait (mocked sleep, _ship_alive always True) for 1800 s recording mock calls, 38.7 GB. Scope: the test's sleep raises (red is fast), cmd_land no longer waits for its own ship by default (the T-6858 review finding the test pins), docs map line
- 2026-11-26T16:35:41Z scope: lanes.py SPEED_SUITE/what wording and test_lanes stage assertions are the SpeedStandingAccept half of this task's title; docs/map/files-lib-6.md line 30 documents the new cmd_land default; the 12 other trunk-red classes on HEAD are not this task's (captured T-6927)
- 2026-11-26T18:07:47Z hypothesis: LiveFlow gated test was stale: PilotCase's clean run at the tip makes any accept skip the check (T-4286); a newer red affected run sends the gated accept to _accept_check, which under FOREMAN_NO_BACKGROUND gives its claim back and queues nothing (accepted_at unset). A future-dated lane commit was ruled out: awaiting_merge treats the lane as still running.
- 2026-11-26T18:08:11Z steer: LiveFlow (T-6894) fixed inline: it blocks the close's full check. Hypothesis confirmed: test_lane_flow 8/8 green with the red-run setup; setUp moves the worktree to a real agent-<id> folder (T-6227 O_NOFOLLOW lane root)
- 2026-11-26T18:27:41Z done
- 2026-11-26T18:27:45Z committed f3ab7b645 (17 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6168 [FEATURE M, active, 3 steps] Speed is a standing criterion of every lane. (1) builder_brief names the hot path the…
- T-6160 [FIX M, done, 3 steps] Trunk red is stopped at the train, not found by the ship. A train runs, on its merged… — lesson: A merged change's gate reaches the tests t…
- T-4554 [FIX M, done, 2 steps] FIX: the 12-lane train's gate passed T-4511 on 2026-11-13 although… — lesson: A filter that drops "old-format" records must be checked agai…
- decision 2026-11-23: T-6160's train gate runs merged-tree dependents by a ranked time budget (patches a changed symbol > names one > reads a changed data/web file > name…
- similar past tasks were M: consider --tier M
## Measurements
land own-ship wait 1800 s -> 0 s; the runaway class peaked at 38.7 GB -> now capped at 6144 MB a process
## Why not caught
no per-test memory cap or core limit existed (T-6926 adds both), and the wait loop's only bound was a mocked sleep: a lint for loops whose exit depends only on a mockable poll would have caught it
## Lessons
- A wait loop whose only exit is a mockable poll (alive(), sleep) becomes an unbounded busy loop under mocks: give every wait an env-tunable bound with a safe default, and run tests under a memory cap so a runaway dies alone
## Files touched
- plugin/tests/test_train.py
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/train.py
- docs/map/files-lib-6.md
- plugin/tests/test_reaper.py
- docs/map/ops-1.md
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/ideas.py
- plugin/tests/run.py
- plugin/tests/test_lanepilot_fix.py
- plugin/tests/test_parallel.py
- plugin/tests/test_pm_reopen.py
- plugin/tests/test_suite_hygiene.py
- plugin/tests/test_run_memcap.py
- MASTER.md
- plugin/tests/test_lane_flow.py
