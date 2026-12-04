---
id: T-4694
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-15T08:32:25Z
updated: 2026-11-15T08:37:01Z
base: 0c4ae84aeb00a3b1a79f6ffe66bca78fc9ae6ab3
base_tree: 753774482272836d615aaf033413d9898f571460
predict_minutes: 34
predict_attempts: 1
plan0_at: 2026-11-15T08:32:29Z
plan0_scope: []
verified: strong
---
# test_train_machine_first.MachineLine reads the real machine's old outputs through doctor.check_disk, so the trunk went red when outputs aged mid-train and two lanes were left out
## Raw request
> test_train_machine_first.MachineLine reads the real machine's old outputs through doctor.check_disk, so the trunk went red when outputs aged mid-train and two lanes were left out
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the pinned doctor line test brings its own reclaimables and passes uncached whatever the machine holds — verify with `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_train_machine_first`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] patch disk_reclaimables in the test; run uncached
## Resume here
<!-- auto -->
- 2026-11-15T08:32:54Z steps 1/1 done
- git: foreman/build; 1 uncommitted: plugin/tests/test_train_machine_first.py
- touched since last checkpoint: plugin/tests/test_train_machine_first.py
## Docs impact
## Verification evidence
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_train_machine_first` → exit 0 · Ran 9 tests in 7.7s (4 jobs, 8 at a time; slowest: MachineFirst 6s, SweepFirst 2s, MachineStopVerdict 0s; cpu 3.5 s) / OK [ran] [tree 55dd51e907a5] [world c30dcdb9a4] (2026-11-15T08:32:52Z)
- `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_train_machine_first` → exit 0 · Ran 9 tests in 18.4s (7 jobs, 8 at a time; slowest: MachineFirst.test_at_the_ok_level_the_train_runs_as_before 2s, MachineFirst.test_a_gate_red_only_on_the_disk_line_is_a_machine_condition_not_a_red_base 2s, SweepFirst 2s; cpu 7.3 s; waited 9 s of 18 s wall for a slot (51%), 47 s summed over jobs) / OK (start tree + this task's tests) [ran] [tree 55dd51e907a5] [world c30dcdb9a4] (2026-11-15T08:35:22Z)
- `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_train_machine_first` → exit 0 · Ran 9 tests in 11.0s (7 jobs, 8 at a time; slowest: MachineFirst.test_at_the_ok_level_the_train_runs_as_before 4s, MachineFirst.test_at_the_warn_level_the_train_runs_as_before 3s, MachineFirst.test_a_gate_red_only_on_the_disk_line_is_a_machine_condition_not_a_red_base 3s; cpu 4.2 s; waited 6 s of 11 s wall for a slot (51%), 22 s summed over jobs) / OK [ran] [tree 55dd51e907a5] [world c30dcdb9a4] (2026-11-15T08:35:22Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_train_machine_first` → exit 0 · reused: the same command passed on this tree and world at 2026-11-15T08:35:22Z [ran] [tree 55dd51e907a5] [world c30dcdb9a4] (2026-11-15T08:36:08Z)
- (audit edge) `self: ran the module uncached after the edit (exit 0, 9 tests); the patch replaces only doctor.disk_reclaimables for the one call, so the pinned line is still doctor's own rendering; test_disk_pressure's calls pass their own tmp state folder and project list` → with real old outputs present in the state folder the test passed (it was red before the edit on this same machine) [tree 55dd51e907a5] (2026-11-15T08:36:08Z)
- (audit self) `self: ran the module uncached after the edit (exit 0, 9 tests); the patch replaces only doctor.disk_reclaimables for the one call, so the pinned line is still doctor's own rendering; test_disk_pressure's calls pass their own tmp state folder and project list` → no findings [tree 55dd51e907a5] (2026-11-15T08:36:08Z)
## Log
- 2026-11-15T08:32:25Z created
- 2026-11-15T08:32:29Z focused
- 2026-11-15T08:32:29Z predicted from its closes: 34 min, 1 attempt(s)
- 2026-11-15T08:36:51Z done
- 2026-11-15T08:37:01Z committed 29c44b758 (1 file)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4411 [FIX S, done, 2 steps] FIX: a docs/map shard's read cap is checked on the trunk only: four waiting lanes added… — lesson: A limit on a shared file has to be check…
- T-4596 [FIX M, done, 2 steps] FIX: 55 lanes hold tasks still 'active' though their work is on the trunk: a hand train… — lesson: A step that lands work must close its ta…
- T-4541 [FIX S, done, 1 steps] FIX: test_bench_swe reads the machine's real free disk, so trunk goes red (and every train refuses 'the base is red') whenever the disk is …
- decision 2026-11-13: Accepted the plugin supply-chain baseline after review: security-guidance 2.0.19 to 2.0.20 from the official marketplace (auto-updated 2026-11-12). …
## Regression test
none: the change is to the test itself (it now supplies its own reclaimables), so the start tree run with this task's test file is already green. The red was seen before the edit on this machine: FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_train_machine_first -k MachineLine exited 1 with the rendered line carrying '; Sampo could free: 42 old outputs 2.6 MB', and train 1115a left two lanes out on the same assertion. After the edit the same module exits 0 uncached with those old outputs still present.
## Why not caught
the bare-base check ran at the train's start, the outputs aged past the threshold during the train
## Lessons
- a test that pins a rendered line must supply every input of that line; a call with None for the state folder reads the live machine
## Files touched
- plugin/tests/test_train_machine_first.py
