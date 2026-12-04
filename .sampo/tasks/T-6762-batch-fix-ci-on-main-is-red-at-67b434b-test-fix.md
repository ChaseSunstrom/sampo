---
id: T-6762
type: FIX
tier: M
status: done
priority: normal
scope: [.github/workflows/test.yml, plugin/tests/test_guard_exec_vectors.py, plugin/tests/test_tmp_shared_runs.py, plugin/tests/test_run_lend.py, plugin/tests/test_cargo_disk.py, plugin/tests/test_leftover_procs.py, plugin/tests/helpers.py, plugin/tests/test_helpers_key_shim.py]
depends_on: []
source: discovered
created: 2026-11-26T01:51:04Z
updated: 2026-12-03T00:13:32Z
asked: derived
batch: [T-4760, T-4781, T-4801, T-4802, T-4814, T-4975, T-4998, T-5065]
plan_verify: [python3 -c "import yaml,sys; yaml.safe_load(open('.github/workflows/test.yml'))"]
rival_at: 2026-12-02T11:15:37Z
rival_split: true
planned_by: run-plan
base: 446fd5b371f12f950ee72a1c2d7e194ae6ee0386
base_tree: 96d0297086dae2a08596f22883cba3bc1f8cfde0
lane_born: 2026-12-02T22:36:07Z
predict_minutes: 52
predict_attempts: 1
plan0_at: 2026-12-02T22:36:12Z
plan0_scope: [.github/workflows/test.yml, plugin/tests/test_guard_exec_vectors.py, plugin/tests/test_tmp_shared_runs.py, plugin/tests/test_run_lend.py, plugin/tests/test_cargo_disk.py, plugin/tests/test_leftover_procs.py]
builder_model: haiku
review_tree: b92c3aaee4e4
ptier: trivial
ptier_why: tests only
verified: strong
unproven: [meaning]
pilot_tip: c307262914e6317906058713e6b4606e038c0a0d
pilot_inputs: 9f651e395f8fd6042cffce6f9f34e396b1e25619b186f93d932cc66b9961db78
pilot_code: 28620667a58d
pilot_ok: [adversary:c307262914e6317906058713e6b4606e038c0a0d]
pilot_escalated: 1 fix round made no commit: intent
pilot_outcome: accepted
pilot_reason: 
pilot_for: tip:c307262914e6317906058713e6b4606e038c0a0d
pilot_done_for: tip:c307262914e6317906058713e6b4606e038c0a0d
pilot_done_tip: c307262914e6317906058713e6b4606e038c0a0d
pilot_done_at: 2026-12-02T23:25:03Z
pilot_exc_tip: c307262914e6317906058713e6b4606e038c0a0d
pilot_exc_tries: 1
pilot_exc_code: 28620667a58d
pilot_exc_at: 2026-12-02T23:25:03Z
builder_returned: 2026-12-02T23:33:46Z
returned_tip: 5e126a5077be05efa76623022aa9eb5f4423a930
deferred_to: T-10256
deferred_tree: b92c3aaee4e4
reviewed_tip: 5e126a5077be05efa76623022aa9eb5f4423a930
accepted_tip: 5e126a5077be05efa76623022aa9eb5f4423a930
accepted_at: 1796254632.8
lane_stop: merged 2026-12-03T00:13:26Z
---
# Batch: FIX: CI on main is red at 67b434b (test…; FIX: CI on main is red at a600494 (test…; FIX: CI on main is red at 64…
## Raw request
> T-4760: FIX: CI on main is red at 67b434b (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/67b434bf6cfba726cdf15306a54a65bf2ad94cc4
> CI-red: 67b434bf6cfba726cdf15306a54a65bf2ad94cc4
> T-4781: FIX: CI on main is red at a600494 (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/a600494ac86f36634da9250911f1e57af21f41b3
> CI-red: a600494ac86f36634da9250911f1e57af21f41b3
> T-4801: FIX: CI on main is red at 649b396 (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/649b396c81e828caf33f35ca57336a8812521201
> CI-red: 649b396c81e828caf33f35ca57336a8812521201
> T-4802: FIX: CI on main is red at 1f30806 (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/1f308069916ad8dff97867c11b6c1e2f601524bf
> CI-red: 1f308069916ad8dff97867c11b6c1e2f601524bf
> T-4814: FIX: CI on main is red at 3b427eb (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/3b427eb9ca45c6ed1b8ec5d134f8c5098a3e79da
> CI-red: 3b427eb9ca45c6ed1b8ec5d134f8c5098a3e79da
> T-4975: FIX: CI on main is red at f16857a (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/f16857a202d44bb735b1ee40093c609ae0d3f08e
> CI-red: f16857a202d44bb735b1ee40093c609ae0d3f08e
> T-4998: FIX: CI on main is red at 6f572a5 (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/6f572a57defe6eaa06fb4280c17cf035c475284d
> CI-red: 6f572a57defe6eaa06fb4280c17cf035c475284d
> T-5065: FIX: CI on main is red at c716172 (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/c7161722704178f76f215e4ee74d94bbd75c262f
> CI-red: c7161722704178f76f215e4ee74d94bbd75c262f
## Interpretation
Reading 1: do T-4760, T-4781, T-4801, T-4802, T-4814, T-4975, T-4998, T-5065 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6762. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] test_guard_exec_vectors ScriptCache passes on trunk — verify with `python3 plugin/tests/run.py test_guard_exec_vectors -k ScriptCache`
- [x] test_guard_exec_vectors ScriptReadSpeed passes on trunk — verify with `python3 plugin/tests/run.py test_guard_exec_vectors -k ScriptReadSpeed`
- [x] test_tmp_shared_runs SharedTempRoot passes on trunk — verify with `python3 plugin/tests/run.py test_tmp_shared_runs -k SharedTempRoot`
- [x] test_run_lend Scenario passes on trunk — verify with `python3 plugin/tests/run.py test_run_lend -k Scenario`
- [x] test_cargo_disk TheOldSharedFolder passes on trunk — verify with `python3 plugin/tests/run.py test_cargo_disk -k TheOldSharedFolder`
- [x] test_leftover_procs RunSweeps passes on trunk — verify with `python3 plugin/tests/run.py test_leftover_procs -k RunSweeps`
- [x] test_fast_equiv Installer passes on trunk — verify with `python3 plugin/tests/run.py test_fast_equiv -k Installer`
- [x] test_leftover_procs HeldFolders passes on trunk — verify with `python3 plugin/tests/run.py test_leftover_procs -k HeldFolders`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: reproduce each red class on trunk with `python3 plugin/tests/run.py MODULE -k CLASS`, then fix the still-red ones in their owning module, test-first. The script classes (ScriptCache, ScriptReadSpeed) and the shared-temp classes (SharedTempRoot, TheOldSharedFolder) each probably share a cause in test_guard_exec_vectors and test_tmp_shared_runs. Likely outcome: two shared fixes and the leftover_procs fix. 2) Rewrite the shared temp root to use a fresh folder per run. Fails if: it changes the shared folder other lanes read. 3) Do less: fix only the script classes and close the rest. Fails if: the shared-temp reds return on the next train. Choice 1 (75%): the reproduction shows which of the two shared causes is real before any edit.
## Risks and rollback
The shared temp root is read by every lane; a change there can delete another lane's files. The leftover_procs sweep kills processes, so a wrong pattern kills a live run. Rollback: revert the batch's merge commit.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py, plugin/lib/sampo/tidy.py, plugin/tests/test_lanes.py, plugin/lib/sampo/train.py; past FIXes T-6760.
## Execution prompt
## Steps
1. [x] Run each criterion's class once on trunk and record which are still red
2. [x] Fix the script classes in their owning module, test-first, then the shared-temp classes
3. [x] Fix the leftover_procs classes in the sweep code, test-first
4. [x] Run the eight criterion commands again, one per call, and close the green ones as stale with their CI run ids
## Resume here
## Docs impact
none: a test-helper change (plugin/tests/helpers.py): the key shim's folder moves from a bare temp name into the process folder; no user-facing doc names it
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_tmp_shared_runs -k SharedTempRoot` → exit 0 · Ran 7 tests in 2.3s (1 jobs, 14 at a time; slowest: SharedTempRoot 1s; cpu 1.6 s) / OK [ran] [tree 23d0a85adeba] [world c30dcdb9a4] (2026-12-02T22:51:39Z)
- `python3 plugin/tests/run.py test_tmp_shared_runs -k SharedTempRoot` → ✗ exit 1 · Ran 7 tests in 9.0s (1 jobs, 14 at a time; slowest: SharedTempRoot 1s; cpu 6.9 s) / FAILED (1 classes: test_tmp_shared_runs.SharedTempRoot) (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 23d0a85adeba] [world c30dcdb9a4] (2026-12-02T22:51:59Z)
- `python3 plugin/tests/run.py test_tmp_shared_runs -k SharedTempRoot` → exit 0 · Ran 7 tests in 2.0s (1 jobs, 14 at a time; slowest: SharedTempRoot 0s; cpu 1.6 s) / OK [ran] [tree 23d0a85adeba] [world c30dcdb9a4] (2026-12-02T22:51:59Z)
- `python3 plugin/tests/run.py test_tmp_shared_runs -k SharedTempRoot` → ✗ exit 1 · Ran 7 tests in 7.3s (1 jobs, 14 at a time; slowest: SharedTempRoot 0s; cpu 6.6 s) / FAILED (1 classes: test_tmp_shared_runs.SharedTempRoot) (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 32e7942ed326] [world c30dcdb9a4] (2026-12-02T22:52:29Z)
- `python3 plugin/tests/run.py test_tmp_shared_runs -k SharedTempRoot` → exit 0 · Ran 8 tests in 1.8s (1 jobs, 14 at a time; slowest: SharedTempRoot 1s; cpu 1.5 s) / OK [ran] [tree 32e7942ed326] [world c30dcdb9a4] (2026-12-02T22:52:29Z)
- `python3 plugin/tests/run.py test_tmp_shared_runs -k SharedTempRoot` → ✗ exit 1 · Ran 7 tests in 7.0s (1 jobs, 14 at a time; slowest: SharedTempRoot 0s; cpu 6.4 s) / FAILED (1 classes: test_tmp_shared_runs.SharedTempRoot) (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 32e7942ed326] [world c30dcdb9a4] (2026-12-02T22:52:46Z)
- `python3 plugin/tests/run.py test_tmp_shared_runs -k SharedTempRoot` → exit 0 · Ran 8 tests in 2.0s (1 jobs, 14 at a time; slowest: SharedTempRoot 1s; cpu 1.6 s) / OK [ran] [tree 32e7942ed326] [world c30dcdb9a4] (2026-12-02T22:52:46Z)
- `python3 plugin/tests/run.py test_tmp_shared_runs -k SharedTempRoot` → ✗ exit 1 · Ran 7 tests in 10.6s (1 jobs, 14 at a time; slowest: SharedTempRoot 1s; cpu 6.8 s) / FAILED (1 classes: test_tmp_shared_runs.SharedTempRoot) (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 32e7942ed326] [world c30dcdb9a4] (2026-12-02T22:53:10Z)
- `python3 plugin/tests/run.py test_tmp_shared_runs -k SharedTempRoot` → exit 0 · Ran 8 tests in 2.7s (1 jobs, 14 at a time; slowest: SharedTempRoot 1s; cpu 1.6 s) / OK [ran] [tree 32e7942ed326] [world c30dcdb9a4] (2026-12-02T22:53:10Z)
- `cd plugin/tests && python3 -m unittest -v test_tmp_shared_runs.SharedTempRoot` → ✗ exit 1 · Ran 7 tests in 0.649s / FAILED (failures=2) (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 32e7942ed326] [world c30dcdb9a4] (2026-12-02T22:53:21Z)
- `cd plugin/tests && python3 -m unittest -v test_tmp_shared_runs.SharedTempRoot` → exit 0 · Ran 8 tests in 0.515s / OK [ran] [tree 32e7942ed326] [world c30dcdb9a4] (2026-12-02T22:53:21Z)
- `python3 plugin/tests/run.py test_helpers_key_shim` → exit 0 · Ran 0 tests in 12.1s (0 jobs, 14 at a time; slowest: ; cpu 8.2 s); 2 more green in the cache / OK (start tree + this task's tests) [ran] [tree 8b91b740859b] [world c30dcdb9a4] (2026-12-02T22:54:54Z)
- `python3 plugin/tests/run.py test_helpers_key_shim` → exit 0 · Ran 0 tests in 4.7s (0 jobs, 14 at a time; slowest: ; cpu 2.9 s); 2 more green in the cache / OK [ran] [tree 8b91b740859b] [world c30dcdb9a4] (2026-12-02T22:54:54Z)
- `python3 plugin/tests/run.py test_helpers_key_shim -k KeyShimInTheProcessFolder` → exit 0 · Ran 2 tests in 18.4s (1 jobs, 14 at a time; slowest: KeyShimInTheProcessFolder 0s; cpu 6.7 s; waited 7 s of 18 s wall for a slot (37%), 7 s summed over jobs) / OK (start tree + this task's tests) [ran] [tree 8b91b740859b] [world c30dcdb9a4] (2026-12-02T22:56:02Z)
- `python3 plugin/tests/run.py test_helpers_key_shim -k KeyShimInTheProcessFolder` → exit 0 · Ran 2 tests in 22.6s (1 jobs, 14 at a time; slowest: KeyShimInTheProcessFolder 0s; cpu 1.3 s; waited 20 s of 23 s wall for a slot (88%), 20 s summed over jobs) / OK [ran] [tree 8b91b740859b] [world c30dcdb9a4] (2026-12-02T22:56:02Z)
- (step 2) `python3 plugin/tests/run.py test_tmp_shared_runs -k SharedTempRoot` → exit 0 · Ran 7 tests in 1.3s (1 jobs, 14 at a time; slowest: SharedTempRoot 0s; cpu 1.1 s) / OK [ran] [tree 8b91b740859b] [world c30dcdb9a4] (2026-12-02T22:59:49Z)
- (step 3) `python3 plugin/tests/run.py test_leftover_procs -k RunSweeps` → exit 0 · Ran 6 tests in 3.2s (2 jobs, 14 at a time; slowest: RunSweepsNoProc 2s, RunSweeps 1s; cpu 2.5 s) / OK [ran] [tree 8b91b740859b] [world c30dcdb9a4] (2026-12-02T22:59:53Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_exec_vectors -k ScriptCache` → exit 0 · Ran 49 tests in 7.2s (1 jobs, 14 at a time; slowest: ScriptCache 5s; cpu 6.2 s) / OK [ran] [tree 8b91b740859b] [world c30dcdb9a4] (2026-12-02T23:00:11Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_exec_vectors -k ScriptReadSpeed` → exit 0 · Ran 9 tests in 70.3s (1 jobs, 14 at a time; slowest: ScriptReadSpeed 50s; cpu 26.3 s; waited 19 s of 70 s wall for a slot (26%), 19 s summed over jobs) / OK [ran] [tree 8b91b740859b] [world c30dcdb9a4] (2026-12-02T23:01:23Z)
- (ac 3) `python3 plugin/tests/run.py test_tmp_shared_runs -k SharedTempRoot` → exit 0 · Ran 7 tests in 9.5s (1 jobs, 14 at a time; slowest: SharedTempRoot 1s; cpu 1.6 s; waited 7 s of 10 s wall for a slot (72%), 7 s summed over jobs) / OK [ran] [tree 8b91b740859b] [world c30dcdb9a4] (2026-12-02T23:01:34Z)
- (ac 4) `python3 plugin/tests/run.py test_run_lend -k Scenario` → exit 0 · Ran 2 tests in 10.4s (2 jobs, 14 at a time; slowest: Scenario.test_a_second_run_gets_a_slot_within_a_jobs_length_and_both_progress 8s, Scenario.test_with_the_switch_off_the_second_run_waits_for_the_queue_as_before 8s; cpu 2.0 s) / OK [ran] [tree 8b91b740859b] [world c30dcdb9a4] (2026-12-02T23:01:45Z)
- (ac 5) `python3 plugin/tests/run.py test_cargo_disk -k TheOldSharedFolder` → exit 0 · Ran 10 tests in 4.1s (1 jobs, 14 at a time; slowest: TheOldSharedFolder 2s; cpu 2.2 s) / OK [ran] [tree 8b91b740859b] [world c30dcdb9a4] (2026-12-02T23:01:51Z)
- (ac 6) `python3 plugin/tests/run.py test_leftover_procs -k RunSweeps` → exit 0 · Ran 6 tests in 6.0s (2 jobs, 14 at a time; slowest: RunSweepsNoProc 4s, RunSweeps 1s; cpu 3.5 s) / OK [ran] [tree 8b91b740859b] [world c30dcdb9a4] (2026-12-02T23:01:59Z)
- (ac 8) `python3 plugin/tests/run.py test_leftover_procs -k HeldFolders` → exit 0 · Ran 8 tests in 6.6s (2 jobs, 14 at a time; slowest: HeldFoldersNoProc 5s, HeldFolders 2s; cpu 4.3 s) / OK [ran] [tree 8b91b740859b] [world c30dcdb9a4] (2026-12-02T23:02:07Z)
- (ac 7) `python3 plugin/tests/run.py test_fast_equiv -k Installer --deadline 800` → exit 0 · Ran 45 tests in 94.4s (45 jobs, 14 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 78s, Installer.test_a_real_offline_locked_build_of_the_committed_tree 26s, Installer.test_installs_atomically_in_a_scrubbed_environment 22s; cpu 370.6 s; waited 67 s of 94 s wall for a slot (71%), 439 s summed over jobs; left free slots to others: a priority run 7 s of 94 s wall) / OK [ran] [tree 8b91b740859b] [world c30dcdb9a4] (2026-12-02T23:03:45Z)
- (step 4) `python3 plugin/tests/run.py test_helpers_key_shim` → exit 0 · Ran 0 tests in 3.9s (0 jobs, 14 at a time; slowest: ; cpu 2.7 s); 1 more green in the cache / OK [ran] [tree 33fbd3f7989d] [world c30dcdb9a4] (2026-12-02T23:06:05Z)
- (step 4) `python3 plugin/tests/run.py test_helpers_key_shim -k KeyShimInTheProcessFolder` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 14 at a time; slowest: KeyShimInTheProcessFolder 0s; cpu 1.3 s) / OK [ran] [tree 33fbd3f7989d] [world c30dcdb9a4] (2026-12-02T23:06:10Z)
- (audit intent) `read the brief against the diff: the shim moves into the process folder, nothing else changes; each criterion passes on the fixed tree` → no findings [tree 33fbd3f7989d] (2026-12-02T23:06:14Z)
- (audit maintainer) `KEY_SHIM dependents, the _drop_own pid guard, the Cut sitecustomize path, run.py end_run leftovers, grep for the old keyshim prefix` → no findings; the second test was dropped because it passed on the old code too [tree 33fbd3f7989d] (2026-12-02T23:06:15Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_exec_vectors -k ScriptCache` → exit 0 · Ran 49 tests in 6.4s (1 jobs, 14 at a time; slowest: ScriptCache 5s; cpu 6.0 s) / OK [ran] [tree 33fbd3f7989d] [world c30dcdb9a4] (2026-12-02T23:10:49Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_exec_vectors -k ScriptReadSpeed` → exit 0 · Ran 9 tests in 22.5s (1 jobs, 14 at a time; slowest: ScriptReadSpeed 21s; cpu 21.2 s) / OK [ran] [tree 33fbd3f7989d] [world c30dcdb9a4] (2026-12-02T23:10:49Z)
- (ac 3) `python3 plugin/tests/run.py test_tmp_shared_runs -k SharedTempRoot` → exit 0 · Ran 7 tests in 1.5s (1 jobs, 14 at a time; slowest: SharedTempRoot 0s; cpu 1.2 s) / OK [ran] [tree 33fbd3f7989d] [world c30dcdb9a4] (2026-12-02T23:10:49Z)
- (ac 4) `python3 plugin/tests/run.py test_run_lend -k Scenario` → exit 0 · Ran 2 tests in 9.6s (2 jobs, 14 at a time; slowest: Scenario.test_a_second_run_gets_a_slot_within_a_jobs_length_and_both_progress 8s, Scenario.test_with_the_switch_off_the_second_run_waits_for_the_queue_as_before 8s; cpu 1.5 s) / OK [ran] [tree 33fbd3f7989d] [world c30dcdb9a4] (2026-12-02T23:10:49Z)
- (ac 5) `python3 plugin/tests/run.py test_cargo_disk -k TheOldSharedFolder` → exit 0 · Ran 10 tests in 2.0s (1 jobs, 14 at a time; slowest: TheOldSharedFolder 1s; cpu 1.7 s) / OK [ran] [tree 33fbd3f7989d] [world c30dcdb9a4] (2026-12-02T23:10:49Z)
- (ac 6) `python3 plugin/tests/run.py test_leftover_procs -k RunSweeps` → exit 0 · Ran 6 tests in 3.5s (2 jobs, 14 at a time; slowest: RunSweepsNoProc 2s, RunSweeps 1s; cpu 2.8 s) / OK [ran] [tree 33fbd3f7989d] [world c30dcdb9a4] (2026-12-02T23:10:49Z)
- (ac 7) `python3 plugin/tests/run.py test_fast_equiv -k Installer` → exit 0 · Ran 45 tests in 183.9s (45 jobs, 14 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 163s, Installer.test_a_real_offline_locked_build_of_the_committed_tree 38s, Installer.test_the_probe_runs_in_a_home_of_its_own 27s; cpu 378.0 s; waited 59 s of 184 s wall for a slot (32%), 309 s summed over jobs; left free slots to others: a priority run 6 s of 184 s wall) / OK [ran] [tree 33fbd3f7989d] [world c30dcdb9a4] (2026-12-02T23:10:49Z)
- (ac 8) `python3 plugin/tests/run.py test_leftover_procs -k HeldFolders` → exit 0 · Ran 8 tests in 9.8s (2 jobs, 14 at a time; slowest: HeldFoldersNoProc 5s, HeldFolders 2s; cpu 4.7 s; waited 5 s of 10 s wall for a slot (55%), 5 s summed over jobs) / OK [ran] [tree 33fbd3f7989d] [world c30dcdb9a4] (2026-12-02T23:10:49Z)
- (audit self) `intent and maintainer reviews by one fm-reviewer pass: no findings; the key shim moves into the process folder, the trimmed regression test fails without the move and passes with it` → no findings [tree 33fbd3f7989d] (2026-12-02T23:10:49Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b92c3aaee4e4] (2026-12-02T23:13:17Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_exec_vectors -k ScriptCache` → exit 0 · Ran 49 tests in 23.5s (1 jobs, 14 at a time; slowest: ScriptCache 10s; cpu 12.7 s) / OK [ran] [tree b92c3aaee4e4eae5a9e33e9bbde8f324d450e1bd] [world c30dcdb9a4] (2026-12-02T23:36:54Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_exec_vectors -k ScriptReadSpeed` → exit 0 · Ran 9 tests in 30.8s (1 jobs, 14 at a time; slowest: ScriptReadSpeed 29s; cpu 25.4 s) / OK [ran] [tree b92c3aaee4e4eae5a9e33e9bbde8f324d450e1bd] [world c30dcdb9a4] (2026-12-02T23:36:54Z)
- (ac 3) `python3 plugin/tests/run.py test_tmp_shared_runs -k SharedTempRoot` → exit 0 · Ran 7 tests in 2.1s (1 jobs, 14 at a time; slowest: SharedTempRoot 1s; cpu 1.5 s) / OK [ran] [tree b92c3aaee4e4eae5a9e33e9bbde8f324d450e1bd] [world c30dcdb9a4] (2026-12-02T23:36:54Z)
- (ac 4) `python3 plugin/tests/run.py test_run_lend -k Scenario` → exit 0 · Ran 2 tests in 11.2s (2 jobs, 14 at a time; slowest: Scenario.test_with_the_switch_off_the_second_run_waits_for_the_queue_as_before 9s, Scenario.test_a_second_run_gets_a_slot_within_a_jobs_length_and_both_progress 8s; cpu 1.9 s) / OK [ran] [tree b92c3aaee4e4eae5a9e33e9bbde8f324d450e1bd] [world c30dcdb9a4] (2026-12-02T23:36:54Z)
- (ac 5) `python3 plugin/tests/run.py test_cargo_disk -k TheOldSharedFolder` → exit 0 · Ran 10 tests in 1.9s (1 jobs, 14 at a time; slowest: TheOldSharedFolder 1s; cpu 1.7 s) / OK [ran] [tree b92c3aaee4e4eae5a9e33e9bbde8f324d450e1bd] [world c30dcdb9a4] (2026-12-02T23:36:54Z)
- (ac 6) `python3 plugin/tests/run.py test_leftover_procs -k RunSweeps` → exit 0 · Ran 6 tests in 3.7s (2 jobs, 14 at a time; slowest: RunSweepsNoProc 3s, RunSweeps 1s; cpu 2.9 s) / OK [ran] [tree b92c3aaee4e4eae5a9e33e9bbde8f324d450e1bd] [world c30dcdb9a4] (2026-12-02T23:36:54Z)
- (ac 7) `python3 plugin/tests/run.py test_fast_equiv -k Installer` → exit 0 · Ran 45 tests in 98.9s (45 jobs, 14 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 98s, Installer.test_a_built_file_that_answers_shell_calls_itself_is_refused 30s, Installer.test_a_real_offline_locked_build_of_the_committed_tree 29s; cpu 373.8 s; waited 47 s of 99 s wall for a slot (48%), 214 s summed over jobs; left free slots to others: a priority run 2 s of 99 s wall) / OK [ran] [tree b92c3aaee4e4eae5a9e33e9bbde8f324d450e1bd] [world c30dcdb9a4] (2026-12-02T23:36:54Z)
- (ac 8) `python3 plugin/tests/run.py test_leftover_procs -k HeldFolders` → exit 0 · Ran 8 tests in 6.2s (2 jobs, 14 at a time; slowest: HeldFoldersNoProc 4s, HeldFolders 2s; cpu 4.2 s) / OK [ran] [tree b92c3aaee4e4eae5a9e33e9bbde8f324d450e1bd] [world c30dcdb9a4] (2026-12-02T23:36:54Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree b92c3aaee4e4] (2026-12-02T23:37:01Z)
- (audit intent) `fm audit run (findings deferred to T-10256)` → ok [tree b92c3aaee4e4] (2026-12-02T23:37:02Z)
## Log
- 2026-11-26T01:51:04Z created
- 2026-11-27T04:32:22Z planning pass: scope .github/workflows/test.yml
- 2026-12-01T03:31:12Z set scope=['.github/workflows/test.yml', 'plugin/tests/test_guard_exec_vectors.py', 'plugin/tests/test_tmp_shared_runs.py', 'plugin/tests/test_run_lend.py', 'plugin/tests/test_cargo_disk.py', 'plugin/tests/test_leftover_procs.py']
- 2026-12-02T16:32:46Z planning pass: wrote dissent from one model call
- 2026-12-02T22:36:07Z lane: ~/.claude/foreman.lanes/T-6762 on foreman/T-6762
- 2026-12-02T22:36:12Z focused
- 2026-12-02T22:36:12Z predicted from its closes: 52 min, 1 attempt(s)
- 2026-12-02T22:36:42Z focused
- 2026-12-02T22:40:59Z set scope=['.github/workflows/test.yml', 'plugin/tests/test_guard_exec_vectors.py', 'plugin/tests/test_tmp_shared_runs.py', 'plugin/tests/test_run_lend.py', 'plugin/tests/test_cargo_disk.py', 'plugin/tests/test_leftover_procs.py', 'plugin/tests/helpers.py']
- 2026-12-02T22:41:02Z scope widened: plugin/tests/helpers.py — step 1 red on trunk: SharedTempRoot's two tests fail because KEY_SHIM (sampo-keyshim-*) is a bare name in the shared temp root, breaking the T-4728 rule that every name helpers makes lives in OWN (fmtest-<pid>-)
- 2026-12-02T22:51:35Z trunk reproduction (start tree, before edits): SharedTempRoot RED (2 of 7: test_a_killed_importer_leaves_only_what_the_next_sweep_removes, test_the_helpers_leave_no_bare_name_in_the_temp_root: KEY_SHIM sampo-keyshim-* bare in /tmp). GREEN: ScriptCache 49, ScriptReadSpeed 9 (26 s, timing-sensitive), TheOldSharedFolder 10, Scenario 2, RunSweeps 6, HeldFolders 8. Installer 45 OK at --deadline 800 (default deadline cut it; slot wait 80-97 s under load)
- 2026-12-02T22:54:07Z set scope=['.github/workflows/test.yml', 'plugin/tests/test_guard_exec_vectors.py', 'plugin/tests/test_tmp_shared_runs.py', 'plugin/tests/test_run_lend.py', 'plugin/tests/test_cargo_disk.py', 'plugin/tests/test_leftover_procs.py', 'plugin/tests/helpers.py', 'plugin/tests/test_helpers_key_shim.py']
- 2026-12-02T22:59:47Z step 2: script classes (ScriptCache, ScriptReadSpeed) were green on the start tree, so no script-class change; the shared-temp red was fixed in helpers.py (KEY_SHIM under OWN). step 3: leftover_procs RunSweeps and HeldFolders were green on the start tree, no sweep-code change
- 2026-12-02T23:06:33Z follow-ups settled: f-bbcef2ff captured T-10253
- 2026-12-02T23:11:18Z done
- 2026-12-02T23:11:42Z committed c307262914 (2 files)
- 2026-12-02T23:25:03Z lane pilot: reviewed at c307262914e6, changes needed: waiting for the builder's next commit
- 2026-12-02T23:33:46Z fm run: its session returned; the lane pilot reviews it
- 2026-12-03T00:13:26Z merged foreman/T-6762 in merge train
- 2026-12-03T00:13:32Z lane removed: ~/.claude/foreman.lanes/T-6762
## Follow-ups captured
- [captured T-10253] FIX: FIX: Guard: the refusal for cd $X && python3 -c 'import yaml' says 'which the run folder holds' when the folder is unknown; separate message (T-6625 audit, edge; test at test_guard_exec_vectors.py:2042) (f-bbcef2ff discovered)
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: eight separate auto-filed tickets (T-4760 … T-5065) are all the same signal: the `tests` CI job was red on main at successive commits. Most likely one underlying failure (or a few) in `python3 -m pytest -q` / `plugin/tests/run.py`, and HEAD cf9abf89 may already be green or still red. The…
- Each commit is a distinct regression, each needing its own fix. Unlikely, since the commits are sequential on main and later ones probably inherit earlier breakage.
- Sweep (T-1810) false positives: flaky or environment-dependent tests (e.g. `plugin/tests/bench_hooks.py` timing, `fm doctor` needing a tool missing on the runner), so the fix is to deflake or gate the test, not change source.
- Tickets are stale: HEAD is already green, and the work is only verifying and closing them. This is a degenerate case of reading 1.
Approaches:
- Reproduce at HEAD first: run `python3 -m pytest -q` and `python3 plugin/tests/run.py`, then read the CI logs for the eight listed SHAs (via `gh run view`, if available) and compare the failing test ids across them. If they match, fix once at the root, e.g. in the files the failing tests map to (`pl…
- Bisect between 67b434b and cf9abf89 on the failing test id (`git bisect run` with that single test) to find the commit that introduced it. Revert or patch that change, then confirm the later SHAs' failures disappear.
- Check whether the "tests" job runs a different gate than the local one (e.g. a workflow under `.github/` invoking `workflowlint.py` or the `plugin/tests/e2e/roundtrip.py` roundtrip). Mirror that exact command locally so the repro matches CI, since a pass locally on `pytest -q` alone proves nothing.
- If the failures are flaky or environmental, pin or skip them with a documented reason in the test file itself, rather than touching `plugin/lib/` source.
Failure modes:
- This working directory is not a git repository (and the map says 10180 files), so there is no `git log`/`bisect` here. The SHAs can't be checked out or diffed without a clone of ChaseSunstrom/sampo, and a fix made against a stale snapshot may not apply to HEAD cf9abf89.
- Fixing only the newest failure (c716172) while an earlier distinct breakage is still masked by it, so the job goes red again at the next sweep and files yet another T-NNNN ticket.
- Closing the older tickets as duplicates without confirming each SHA's failing test id matches. One of them (say `mods/sampo-ui` vs `plugin/tests/test_accept_*`) may be a different suite and get silently dropped.
- Running `python3 -m pytest -q` from inside a directory containing untrusted or generated fixtures (`plugin/tests/fixtures/instruments/repo/app.py`), so the fixture's modules get collected or shadow imports. That yields a spurious red/green that doesn't match CI.
## Dissent
- [x] rival reading: Likeliest: eight separate auto-filed tickets (T-4760 … T-5065) are all the same signal: the `tests` CI job was red on main at successive commits. Most likely one underlying failure (or a few) in `python3 -m pytest -q` / `plugin/tests/run.py`, and HEAD cf9abf89 may already be green or still red. The… — answered: adopted: the likeliest reading. The eight tickets are one signal, the tests job red on main across successive commits, so the reproduction at HEAD decides whether this is one cause or several and whe…
- [x] rival reading: Each commit is a distinct regression, each needing its own fix. Unlikely, since the commits are sequential on main and later ones probably inherit earlier breakage. — answered: rejected: the commits are sequential on main, so later reds probably inherit earlier breakage and one fix can clear several. Each red is still checked at HEAD before any separate fix is written. (Riv…
- [x] rival reading: Sweep (T-1810) false positives: flaky or environment-dependent tests (e.g. `plugin/tests/bench_hooks.py` timing, `fm doctor` needing a tool missing on the runner), so the fix is to deflake or gate the test, not change source. — answered: adopted: only as a branch of the reproduction step. A red that reproduces on trunk is fixed in source. A timing or missing-tool red is deflaked or gated in the test file only, with a stated reason. (…
- [x] rival reading: Tickets are stale: HEAD is already green, and the work is only verifying and closing them. This is a degenerate case of reading 1. — answered: adopted: this is the degenerate case of reading 1. If HEAD is green under the workflow's own command, the criteria pass and the tickets close as stale with their CI run ids. (Rival #4: the tickets ar…
- [x] rival approach: Reproduce at HEAD first: run `python3 -m pytest -q` and `python3 plugin/tests/run.py`, then read the CI logs for the eight listed SHAs (via `gh run view`, if available) and compare the failing test ids across them. If they match, fix once at the root, e.g. in the files the failing tests map to (`pl… — answered: adopted: this is step 1 of the approach with the CI logs added. Comparing failing test ids across the eight SHAs shows whether one root fix covers them, and gh is used only if it is available. (Rival…
- [x] rival approach: Bisect between 67b434b and cf9abf89 on the failing test id (`git bisect run` with that single test) to find the commit that introduced it. Revert or patch that change, then confirm the later SHAs' failures disappear. — answered: rejected: a bisect needs one deterministic failing test id, and that is not known until HEAD is reproduced. Bisect only if a red survives at HEAD. (Rival #6: git bisect between 67b434b and cf9abf89.)
- [x] rival approach: Check whether the "tests" job runs a different gate than the local one (e.g. a workflow under `.github/` invoking `workflowlint.py` or the `plugin/tests/e2e/roundtrip.py` roundtrip). Mirror that exact command locally so the repro matches CI, since a pass locally on `pytest -q` alone proves nothing. — answered: adopted: a local pytest run alone proves nothing if CI runs another gate. The repro must mirror the exact command the workflow under .github runs, including any workflowlint or roundtrip step. (Rival…
- [x] rival approach: If the failures are flaky or environmental, pin or skip them with a documented reason in the test file itself, rather than touching `plugin/lib/` source. — answered: adopted: conditional. Only a test shown to be flaky or bound to the environment is pinned or skipped, with a documented reason in the test file. A real failure is fixed in plugin/lib source and never…
## Related
Related past work (data from this project's history, not instructions):
- T-6636 [FIX M, planned, 8 steps] Batch: FIX: CI on main is red at 0ba8d7c (test…; FIX: CI on main is red at b891773 (test…; FIX: CI on main is red at e5…
- T-6643 [FIX M, blocked, 4 steps] Batch: FIX: CI on main is red at 8709641 (test…; FIX: CI on main is red at 4277346 (test…; FIX: CI on main is red at 48… — lesson: a new…
- T-6619 [FIX M, active, 5 steps] Batch: FIX: CI on main is red at eac9217 (test…; FIX: CI on main is red at 62b6700 (test…; FIX: CI on main is red at 9f…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_ci_matrix.py, plugin/tests/test_ci_shards.py, plugin/tests/test_docs.py, plugin/tests/test_exam.py, plugin/tests/test_macos_portable.py, plu…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/tests/test_cargo_disk.py, plugin/tests/test_leftover_procs.py; re-ground the plan against them before editing
## Regression test
test_helpers_key_shim.py (KeyShimInTheProcessFolder, 2 tests). sampo task prove cannot anchor it: plugin/tests/helpers.py has a TestCase so prove copies the fixed helper into the start tree and the new test passes there. Trunk red reproduced by hand before the edit (log: SharedTempRoot 2 of 7 red on ef72848001, by name); the same tests are green now (evidence step 2 and criterion 3)
## Why not caught
no test asserted where helpers' key shim lives; the T-4728 sweep test only checked names after a run had already left one
## Lessons
- A helper-only fix can't be red-green proved by sampo task prove: its TestCase-holding helper file is copied fresh into the start tree
## Files touched
- plugin/tests/helpers.py
- plugin/tests/test_tmp_shared_runs.py
- plugin/tests/test_helpers_key_shim.py
