---
id: T-3973
type: FIX
tier: M
status: done
priority: urgent
scope: [docs/map/files-lib-3.md, plugin/lib/sampo/train.py, plugin/tests/test_lane_land.py, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-08T18:26:13Z
updated: 2026-11-09T07:45:27Z
builder_model: sonnet
predict_minutes: 13
predict_attempts: 1
plan0_at: 2026-11-08T18:33:42Z
plan0_scope: []
builder_returned: 2026-11-08T19:05:42Z
recoveries: [merge_conflict@2026-11-09T05:27:08Z]
base: 09350a0dc3ba37658ae2b43eca545f7e9a84ecbf
base_tree: 375d80a23e4575f71661521baeffe0f9dc87bc57
group: land and merge-train ship timing
verified: strong
unproven: [docs]
lane_stop: merged 2026-11-09T07:40:43Z
lane_verified: a6541b3f8587f86153c23406c8d1c74d622ab4cd
---
# sampo lane land restarts itself on new code at a train boundary: a land outlives the trains that merge changes to Sampo's own modules (train.py, lanes.py, core.py, cli.py), so its train logic, close checks and verb list stay hours stale (T-3932, T-3890 refused with 'fm do isn't an fm command' after T-3922 had merged it)
## Raw request
> sampo lane land restarts itself on new code at a train boundary: a land outlives the trains that merge changes to Sampo's own modules (train.py, lanes.py, core.py, cli.py), so its train logic, close checks and verb list stay hours stale (T-3932, T-3890 refused with 'fm do isn't an fm command' after T-3922 had merged it)
## Interpretation
Reading 1: after a train whose merge changed plugin/lib/sampo/*.py, the running land should continue with the new code, so the remaining lanes are trained and closed by what is now on disk. Reading 2 (ruled out): restart only the closes in a fresh process: T-3970 already does that, and the train, sort, gate and leftover logic stay stale, so fixes like T-3961, T-3969 and T-3964 wait for the whole land to end.
## Assumptions (confidence)
## Acceptance criteria
- [x] A land whose train changed Sampo's modules, with lanes still ready, ends its loop with restart set and cmd_land execs a fresh sampo lane land (os.execv patched in the test records the argv, no --first) — verify with `python3 plugin/tests/run.py test_lane_land`
- [x] A land whose trains changed no Sampo module, or whose ready list is empty, never restarts; under FOREMAN_NO_BACKGROUND the exec is skipped and the output says the land restarts on new code — verify with `python3 plugin/tests/run.py test_lane_land`
## Non-goals
No supervisor process; no change to how --first ids or the land lock work; run_land5.sh (the operator's wrapper) is untouched.
## Approach (options → choice → why)
1) do less: stop the land after such a train with 'Stopped: code changed, run it again'; fails if: nobody restarts it (a user's background land, the drive), lanes wait for hours; likely outcome: the pile stalls. 2) use what exists: _land notes a code stamp (path, mtime, size of plugin/lib/sampo/*.py) at its start; after each train's closes, a changed stamp with lanes still ready ends the loop with restart=True; cmd_land prints its lines, flushes and os.execv's the same sampo lane land (no --first: first_ids already persists them) once the land lock is released, same pid and log, so run_land5-style wrappers and the --bg spawn keep tracking it; fails if: a test's FOREMAN_NO_BACKGROUND run would exec, so the exec is skipped there and the result says restart; likely outcome: every train after a self-change runs on new code. 3) full: a supervisor process that runs each train as its own subprocess; fails if: it rewrites the land's in-memory bookkeeping (hand, parked, closed) into files; likely outcome: a large diff for the same effect. Choice 2 (85%): smallest change that fixes the root, keeps the pid, reuses first_ids and the lock's release.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py, docs/map/files-lib-3.md.
## Execution prompt
## Steps
1. [x] Write the two failing tests in plugin/tests/test_lane_land.py (patch train._code_stamp to change after train 1; patch os.execv)
2. [x] train.py: _code_stamp() over plugin/lib/sampo/*.py (c.PLUGIN_ROOT); _land takes it at start, after close(got['merged']) breaks with restart=True when it changed and ready is non-empty; return restart in the dict
3. [x] train.cmd_land: after printing, if got['restart'] and not FOREMAN_NO_BACKGROUND: sys.stdout.flush(), os.execv(sys.executable, [sys.executable, os.path.join(c.PLUGIN_ROOT, 'bin', 'sampo'), 'lane', 'land']); add a 'Restarting on new code' line
## Resume here
## Docs impact
docs/map/files-lib-3.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lane_land 2>&1 | tail -15` → ✗ exit 1 · Ran 24 tests in 71.6s (3 jobs, 16 at a time; slowest: Land 48s, CloseFields 3s, Restart 2s; cpu 30.3 s) / FAILED (1 classes: test_lane_land.Restart) [ran] [tree 04309e7bb68f] [world 3c28630d6b] (2026-11-08T18:35:48Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_land 2>&1 | tail -15` → ✗ exit 1 · Ran 24 tests in 71.6s (3 jobs, 16 at a time; slowest: Land 48s, CloseFields 3s, Restart 2s; cpu 30.3 s) / FAILED (1 classes: test_lane_land.Restart) [ran] [tree 04309e7bb68f] [world 3c28630d6b] (2026-11-08T18:35:48Z)
- (step 1) `python3 plugin/tests/run.py test_lane_land` → ✗ exit 1 · Ran 2 tests in 32.8s (1 jobs, 16 at a time; slowest: Restart 2s; cpu 2.3 s); 22 more green in the cache / FAILED (1 classes: test_lane_land.Restart) [ran] [tree 04309e7bb68f] [world 3c28630d6b] (2026-11-08T18:36:23Z)
- (step 3) `python3 plugin/tests/run.py test_lane_land` → ✗ exit 1 · Ran 2 tests in 26.1s (2 jobs, 16 at a time; slowest: Restart.test_no_change_or_nothing_left_never_restarts_and_no_background_skips_the_exec 7s, Restart.test_changed_modules_with_lanes_still_ready_rest [ran] [tree d6219883a681] [world 3c28630d6b] (2026-11-08T18:44:33Z)
- (step 3) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 2 tests in 23.3s (2 jobs, 16 at a time; slowest: Restart.test_no_change_or_nothing_left_never_restarts_and_no_background_skips_the_exec 6s, Restart.test_changed_modules_with_lanes_still_ready_rest [ran] [tree b5181f05cb4a] [world 3c28630d6b] (2026-11-08T18:45:40Z)
- (step 2) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 0 tests in 2.8s (0 jobs, 16 at a time; slowest: ; cpu 1.3 s); 24 more green in the cache / OK [ran] [tree b5181f05cb4a] [world 3c28630d6b] (2026-11-08T18:45:47Z)
- (audit intent) `read train._land and cmd_land at f77469d40: _code_stamp taken at land start, compared after each train's closes; restart breaks the loop, saves the ready order via first_ids and re-execs the same command with --batch` → met: the rest of the pile lands under the merged code; leftovers close in the restarted process, which finds them merged and open [tree d6a206773c52] (2026-11-08T18:57:22Z)
- (audit adversary) `the exec: argv is sys.executable plus PLUGIN_ROOT/bin/sampo, 'lane land' and an int batch, nothing from briefs or env; skipped when FOREMAN_NO_BACKGROUND is set or the panic stop is on; the land lock is released before it` → no issues: no outside input reaches the exec, and a restart needs a train that merged and lanes still ready, so it cannot loop without progress [tree d6a206773c52] (2026-11-08T18:57:23Z)
- (audit edge) `an mtime-only change (checkout touching files) also restarts, harmlessly; the ship step still runs before the exec; a panic during the train keeps the process; first_ids covers one ready lane in the test, not a multi-lane reorder` → no issues: a spurious restart costs one exec; the multi-lane order relies on first_ids, which the accept path already uses [tree d6a206773c52] (2026-11-08T18:57:23Z)
- (step 1) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 31 tests in 15.9s (26 jobs, 16 at a time; slowest: Land.test_ships_after_each_train 9s, Land.test_urgent_lanes_land_first_then_performance_then_the_users_asks_then_the_rest 7s, Restart.test_no_cha [ran] [tree cca5090f53de] [world 3c28630d6b] (2026-11-09T06:13:50Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 0 tests in 1.9s (0 jobs, 16 at a time; slowest: ; cpu 1.7 s); 32 more green in the cache / OK [ran] [tree cca5090f53de] [world 3c28630d6b] (2026-11-09T06:13:52Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 2 tests in 28.0s (2 jobs, 16 at a time; slowest: Restart.test_no_change_or_nothing_left_never_restarts_and_no_background_skips_the_exec 4s, Restart.test_changed_modules_with_lanes_still_ready_rest [ran] [tree cca5090f53de] [world 3c28630d6b] (2026-11-09T06:14:20Z)
- `python3 plugin/tests/run.py test_lane_land` → ✗ exit 1 · Ran 32 tests in 41.0s (4 jobs, 16 at a time; slowest: Land 36s, CloseFields 4s, Restart 2s; cpu 38.4 s) / FAILED (1 classes: test_lane_land.Restart) (start tree + this task's tests) [ran] [tree cca5090f53de] [world 3c28630d6b] (2026-11-09T06:15:16Z)
- `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 23 tests in 13.1s (23 jobs, 16 at a time; slowest: Land.test_ships_after_each_train 7s, Land.test_urgent_lanes_land_first_then_performance_then_the_users_asks_then_the_rest 5s, Land.test_each_trai [ran] [tree cca5090f53de] [world 3c28630d6b] (2026-11-09T06:15:16Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T06:15:16Z [ran] [tree cca5090f53de] [world 3c28630d6b] (2026-11-09T06:15:36Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_land` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T06:15:16Z [ran] [tree cca5090f53de] [world 3c28630d6b] (2026-11-09T06:15:36Z)
- (audit edge) `self: read the train.py diff on today's tree: the land stamps Sampo's modules (path, mtime, size) when it starts; after a train whose merge changed them, with lanes still ready, it records their order in first_ids, skips its own closes and final ship (the successor does both) and returns restart; cmd_land prints why and, unless FOREMAN_NO_BACKGROUND or a pause, flushes and execs bin/sampo lane land with the same --batch, so the pid and log carry on under the new code after the lock is released; the conflict with the build branch kept the parked lane's tested tip` → no ready lanes left means no restart even when the code changed; a pause or FOREMAN_NO_BACKGROUND only says it; a restart's leftovers are found merged and open again and closed by the successor; the publish grant is spent by the successor's ship, not twice [tree cca5090f53de] (2026-11-09T06:15:36Z)
- (audit adversary) `self: read the train.py diff on today's tree: the land stamps Sampo's modules (path, mtime, size) when it starts; after a train whose merge changed them, with lanes still ready, it records their order in first_ids, skips its own closes and final ship (the successor does both) and returns restart; cmd_land prints why and, unless FOREMAN_NO_BACKGROUND or a pause, flushes and execs bin/sampo lane land with the same --batch, so the pid and log carry on under the new code after the lock is released; the conflict with the build branch kept the parked lane's tested tip` → the exec runs Sampo's own bin/sampo from PLUGIN_ROOT with fixed arguments and the same interpreter, no text from a lane or a brief [tree cca5090f53de] (2026-11-09T06:15:36Z)
- (audit operator) `self: read the train.py diff on today's tree: the land stamps Sampo's modules (path, mtime, size) when it starts; after a train whose merge changed them, with lanes still ready, it records their order in first_ids, skips its own closes and final ship (the successor does both) and returns restart; cmd_land prints why and, unless FOREMAN_NO_BACKGROUND or a pause, flushes and execs bin/sampo lane land with the same --batch, so the pid and log carry on under the new code after the lock is released; the conflict with the build branch kept the parked lane's tested tip` → the land.log shows 'Restarting on new code' once per restart, the same pid continues, and run_land5.sh's loop keeps waiting on it [tree cca5090f53de] (2026-11-09T06:15:36Z)
- (audit intent) `self: read the train.py diff on today's tree: the land stamps Sampo's modules (path, mtime, size) when it starts; after a train whose merge changed them, with lanes still ready, it records their order in first_ids, skips its own closes and final ship (the successor does both) and returns restart; cmd_land prints why and, unless FOREMAN_NO_BACKGROUND or a pause, flushes and execs bin/sampo lane land with the same --batch, so the pid and log carry on under the new code after the lock is released; the conflict with the build branch kept the parked lane's tested tip` → the two criteria (restart on a train that changed Sampo's modules, no restart when nothing changed) pass test_lane_land; red on the start tree in test_lane_land.Restart [tree cca5090f53de] (2026-11-09T06:15:36Z)
## Log
- 2026-11-08T18:26:13Z created
- 2026-11-08T18:26:20Z set priority=urgent
- 2026-11-08T18:33:31Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3973.builder.md
- 2026-11-08T18:33:42Z focused
- 2026-11-08T18:33:42Z predicted from its closes: 13 min, 1 attempt(s)
- 2026-11-08T18:49:32Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-08T18:53:04Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-08T19:54:51Z land: parked: conflicts with foreman/build: plugin/tests/test_lane_land.py
- 2026-11-09T05:27:08Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-abd38134646976db6 removed, work kept on worktree-agent-abd38134646976db6 — recovery 1 of 2: merge conflict
- 2026-11-09T06:09:43Z lane: ~/.claude/foreman.lanes/T-3973 on foreman/T-3973
- 2026-11-09T06:09:47Z focused
- 2026-11-09T06:15:31Z set scope=['docs/map/files-lib-3.md', 'plugin/lib/sampo/train.py', 'plugin/tests/test_lane_land.py', 'CHANGELOG.md']
- 2026-11-09T06:32:03Z done
- 2026-11-09T06:32:13Z committed 19712e957 (1 file)
- 2026-11-09T07:40:43Z merged foreman/T-3973 in merge train
- 2026-11-09T07:40:46Z lane removed: ~/.claude/foreman.lanes/T-3973
- 2026-11-09T07:45:27Z verified: the full suite is green on 49075ce31, which contains a6541b3f8
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3969 [FIX S, active, 5 steps] The land's leftover pass: retry changed merged-open closes at each train boundary, and remove merged lanes of closed ta…
- T-3970 [FIX S, active, 3 steps] FIX: the land closes tasks with its own in-memory code (train._sampo calls cli.main in…
- T-3757 [FIX M, active, 4 steps] Performance stays fixed: a CPU regression gate on every merge. The user asked why CPU is…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
## Close fields
CHANGELOG: sampo lane land now restarts itself on the new code after a train merges changes to Sampo's own modules (same pid and log, batch and ready-lane order kept), so the remaining lanes train and close under the merged logic instead of hours-stale code (T-3973)
TITLE: sampo lane land restarts on new code after a self-changing train (T-3973)
LESSON: a long-lived process that merges its own source must re-exec at a safe boundary and hand its queue to the successor through the persisted queue it already has
NUMBERS: none: behaviour fix, no metric measured
DOCS: docs/map/files-lib-3.md
## Why not caught
nothing compared the land's loaded code with the code on disk; T-3970 moved closes into a fresh process, which covered the closes but not the train logic itself
## Measurements
none: behaviour fix, no metric measured
## Lessons
- a long-lived process that merges its own source must re-exec at a safe boundary and hand its queue to the successor through the persisted queue it already reads
## Plan gaps
- failed first: step 1 Write the two failing tests in plugin/tests/test_lane_land.py (patch train._code_stamp to change af…
- failed first: step 3 train.cmd_land: after printing, if got['restart'] and not FOREMAN_NO_BACKGROUND: sys.stdout.flush()…
## Files touched
- docs/map/files-lib-3.md
- plugin/lib/sampo/train.py
- plugin/tests/test_lane_land.py
