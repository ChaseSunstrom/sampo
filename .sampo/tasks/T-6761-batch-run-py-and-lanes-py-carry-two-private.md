---
id: T-6761
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/tests/run.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py, plugin/lib/fmguard.py, plugin/tests/test_proc_copies.py, plugin/tests/test_run_cache.py, plugin/tests/test_guard_sampo.py, plugin/tests/test_lanes.py]
depends_on: []
source: discovered
created: 2026-11-26T01:51:03Z
updated: 2026-12-02T19:28:28Z
asked: derived
batch: [T-4726, T-4738, T-4766, T-4946, T-6131, T-6134, T-6140, T-6432]
inferred_deps: [T-6197]
inferred_why: T-6197: named in its request
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_draft_verify, sampo research show brainstorm-20261130-intelligence]
rival_at: 2026-12-02T11:17:58Z
rival_split: true
lane: ~/.claude/foreman.lanes/T-6761
lane_branch: foreman/T-6761
base: d566f9daa953220c3c6026600e0f988f21b8ca41
base_tree: 92d9ea0cbe9dc9d3e87b481af7d8dec124c30a78
lane_born: 2026-12-02T17:35:17Z
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-12-02T17:35:24Z
plan0_scope: [plugin/tests/run.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py, plugin/lib/fmguard.py, plugin/tests/test_proc_copies.py, plugin/tests/test_run_cache.py, plugin/tests/test_guard_sampo.py, plugin/tests/test_lanes.py]
lane_started: 2026-12-02T17:35:39Z
builder_model: haiku
recoveries: [run_unfinished@2026-12-02T18:33:49Z]
review_tree: c9e01fc78509
changes_asked: a40a9a52c01d7f1f0
changes_asked_at: 2026-12-02T18:53:50Z
changes_asked_tree: 157bda8cc8c3
ptier: risky
ptier_why: sensitive: plugin/tests/test_guard_sampo.py; hook, guard, schema or migration path: plugin/tests/test_guard_sampo.py
verified: strong
unproven: [meaning]
builder_returned: 2026-12-02T19:13:07Z
returned_tip: 3d4eb7055ec411adb9326603919b175c0408881c
lane_passed: {"tree": "c9e01fc785096d7aec1485d06039cf7be9d1d091", "cmds": ["python3 plugin/tests/run.py test_guard_sampo -k runner_cd -k runner_lane_cwd", "python3 plugin/tests/run.py test_lanes -k CargoOwnWorktree -k runner_command", "python3 plugin/tests/run.py test_proc_copies", "python3 plugin/tests/run.py test_run_cache -k DeadlineLastLine -k CachedCounts"]}
pilot_outcome: accepted
pilot_reason: 
deferred_to: T-10178
deferred_tree: c9e01fc78509
reviewed_tip: 6598d7476f5a1a0bd5d47080a561959669a8fa3c
accepted_tip: 6598d7476f5a1a0bd5d47080a561959669a8fa3c
accepted_at: 1796239495.0
lane_stop: conflict 2026-12-02T19:28:00Z
lane_stop_tip: 6598d7476f5a1a0bd5d47080a561959669a8fa3c
---
# Batch: run.py` and `lanes.py` carry two copies…; - `~/.claude/foreman/plugin/t…; plugin/tests/run.py:2717-276…
## Raw request
> T-4726: run.py` and `lanes.py` carry two copies of `proc_table`, `_family`, `under`, `holders` and `end_procs`, with no test that they agree
> (noticed by an agent; research T-4720-review)
> T-4738: - `~/.claude/foreman/plugin/tests/test_guard.py:2197`: `subprocess.run(sys.argv[2].split())` with `--run "claude plugin install x@y"` probably now refuses as unreadable. Check it
> (noticed by an agent; research T-4736-review)
> T-4766: plugin/tests/run.py:2717-2763` — the substring test `"the run's deadline" in r[2]` can hide a real red as exit 124. Match the last line, as `ended_stop` does
> (noticed by an agent; research T-4399-review)
> T-4946: Lanes: a CARGO_TARGET_DIR inherited from the session that points inside another worktree of the same repo (the main checkout's target/, set by an export there) counts as the user's choice in cargo_choice (core.py:2200), so a lane's evidence runs build into the shared folder and an e2e can run another branch's binary (reported by the kith session, its T-0440). Treat a value under a different worktree of the same repo as not this lane's choice and hand the lane its own folder. Done when a test with CARGO_TARGET_DIR set to the main checkout's target gets the lane's own folder from cargo_lane_env, and one set outside every worktree is kept
> (a follow-up captured on T-3288)
> T-6131: Guard false positive: 'cd ~/.claude/foreman; python3 plugin/tests/run.py test_state_write_inventory' (also with a timeout prefix) is refused as 'sets TMPDIR and runs Sampo's code'; the same command without the cd passes. state_env_run's runner-alone exemption should allow a leading cd into the repo and a timeout wrapper
> (a follow-up captured on T-5093)
> T-6134: run.py's test cache prints 'Ran 0 tests' for classes it served from cache, so a cached green hides the real count in builder reports and evidence; print the cached classes' recorded test counts beside the ran count. DONE-WHEN: a run with two cached classes prints their recorded counts and a total :: python3 plugin/tests/run.py test_run_cache -k CachedCounts
> (a follow-up captured on T-5093)
> T-6140: Guard false positive: the test runner (python3 plugin/tests/run.py …) run with cwd in a lane worktree is refused as 'sets TMPDIR and runs Sampo's code' (state_env_run Rule B reads run.py's own TMPDIR set), even as a bare 'cd LANE && python3 plugin/tests/run.py test_x -k y'; from the main checkout the same shape passes. Costs a lead turn per lane check; the runner from any checkout of this repo should pass.
> (a follow-up captured on T-5107)
> T-6432: kith sessions ran foreman's own test runner (python3 plugin/tests/run.py) 185 times in 157 sessions and got 'No such file' (mined 2026-11-25 from every project's transcripts, T-6388): every Sampo hint, brief template, card and verify default names the repo's own test command from its adapter, never foreman's; with T-6197's generality sweep.
> (a follow-up captured on T-5093)
## Interpretation
Reading 1 (chosen): eight small test-runner and guard defects from the 2026-11-25 to 2026-11-26 follow-ups, each in one existing function with its own -k test. T-4726: run.py (proc_table 3012, _family 3037, under 3114, holders 3126, end_procs 3170) and lanes.py (222, 276, 346, 355, 453) keep two copies with no agreement test. T-4738 and T-6131, T-6140: state_env_run (fmguard.py 9257, Rule B 8831-8854) refuses the runner when it is preceded by a cd into the repo or a lane worktree, or wrapped in timeout, although the bare form passes. T-4766: the deadline test (run.py deadline_stop 3281) already matches the last line, so the remaining work is its regression test. T-6134: the cache line (run.py record_lines ~1685) prints Ran 0 for cached classes, hiding their recorded counts. T-4946: core.py cargo_choice (3036) treats a CARGO_TARGET_DIR inside another worktree of the same repo as the user's choice; cargo_lane_env (3104) then keeps it. T-6432: lanes.py 9567, 9756 and 9862 build the foreman runner command for kith sessions; those three builders only, with the other hits left to the T-6197 generality sweep. Reading 2 (ruled out): one task per member; ruled out because all eight share the runner and one gate run, and each fix is under 30 lines. Reading 3 (ruled out): replace the runner's copies with one shared module and rewrite the guard's Rule B; ruled out because run.py must run when the sampo package is broken, and Rule B carries the T-7801 security history.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-4726 run.py and lanes.py proc helpers (proc_table, _family, under, holders, end_procs) give the same results on the same fixture tables — verify with `python3 plugin/tests/run.py test_proc_copies`
- [x] T-4738, T-6131 and T-6140 the runner's own run passes the guard when it runs with a leading cd into the repo or a lane worktree, or under timeout, and a non-runner command setting TMPDIR still asks — verify with `python3 plugin/tests/run.py test_guard_sampo -k runner_cd -k runner_lane_cwd`
- [x] T-4766 a deadline is read only from the last line, and T-6134 a run with two cached classes prints their recorded counts and a total beside the ran count — verify with `python3 plugin/tests/run.py test_run_cache -k DeadlineLastLine -k CachedCounts`
- [x] T-4946 a CARGO_TARGET_DIR under another worktree of the same repo gets the lane's own folder, one outside every worktree is kept, and T-6432 the kith-facing runner command names the foreman runner only in the foreman repo — verify with `python3 plugin/tests/run.py test_lanes -k CargoOwnWorktree -k runner_command`
## Non-goals
## Approach (options → choice → why)
1. Use what exists: keep both proc helper copies and add an agreement test over the same fixture tables (the copies stay independent of the sampo package); widen state_env_run to strip a leading static cd into the repo or a lane and a timeout wrapper before its runner-alone check; reuse deadline_stop's last-line match and the cache record already kept per class; reuse cargo_owned (core.py) and cargo_lane_env for the worktree test; fails if: the guard's stripping opens a bypass where a non-runner command sets TMPDIR or HOME behind a cd; likely outcome: four small diffs in run.py, fmguard.py, core.py and lanes.py, each with its own test module. 2. Import the proc helpers from sampo.lanes into run.py (one copy); fails if: the test runner cannot start when the sampo package fails to import, which is the case the runner must survive; likely outcome: less duplicated code, but the runner loses its independence. 3. Do less: ship only T-4726 and T-4766 now (the copies agreement test and the deadline regression), and defer the guard, cargo and kith-command members to their own tasks; fails if: the guard false positives keep costing a lead turn per lane check (T-6140), which is the reported pain; likely outcome: two small diffs, one test module. Choice 1 (60%): the agreement test catches drift for the one defect that was reported (T-4726), and option 2 breaks the runner's own failure mode; option 3 adds a module without removing the guard work.
## Risks and rollback
The guard change is the security-sensitive part: a leading cd or timeout must strip only when the named folder is the repo or one of its worktrees, and a TMPDIR or HOME the command itself sets outside the runner must still ask (T-7801 rules). The cargo change must not hand a lane a folder that another live lane uses, and a CARGO_TARGET_DIR outside every worktree must be kept. The cache count change alters the text other tools read (the run record and the evidence line); keep the 'red at' and 'green at' prefixes unchanged. The T-6432 builder change only switches the command text for kith-facing briefs; it must still name the foreman runner when the repo is foreman itself. Rollback: each member is one function, revertible alone.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/hooks.py, CHANGELOG.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/tests/test_guard.py; past FIXes T-10000, T-3538, T-5906, T-5907, T-6332.
## Execution prompt
## Steps
1. [x] Red first: create plugin/tests/test_proc_copies.py (the five helpers from run.py and lanes.py on the same fixture tables), add test classes runner_cd and runner_lane_cwd to plugin/tests/test_guard_sampo.py, DeadlineLastLine and CachedCounts to plugin/tests/test_run_cache.py, and CargoOwnWorktree and runner_command to plugin/tests/test_lanes.py. Run only these -k names and confirm they fail.
2. [x] Runner copies and counts: in plugin/tests/run.py make the five helpers (3012-3170) match plugin/lib/sampo/lanes.py (222-453) on the fixture tables; keep deadline_stop (3281) on the last line; print each cached class's recorded count beside the ran count and a total in record_lines (~1685), keeping the red at and green at prefixes. Make the step's own -k tests green.
3. [x] Guard: in plugin/lib/fmguard.py state_env_run (9257) and its Rule B (8831-8854), strip a leading static cd into the repo or a lane worktree and a timeout wrapper before the runner-alone check, and leave TMPDIR and HOME set by the runner itself exempt while a non-runner command setting them still asks. Keep the refusal text in plugin/lib/sampo/hooks.py unchanged. Make the step's own -k tests green.
4. [x] Cargo and kith command: in plugin/lib/sampo/core.py cargo_choice (3036) treat a CARGO_TARGET_DIR under another worktree of the same repo as not the user's choice, so cargo_lane_env (3104) hands the lane its own folder; in plugin/lib/sampo/lanes.py make the runner command builders at 9567, 9756 and 9862 name plugin/tests/run.py only when that file exists under the repo. Make the step's own -k tests green.
## Resume here
<!-- auto -->
- 2026-12-02T18:53:02Z step 1/4: Red first: create plugin/tests/test_proc_copies.py (the five helpers from run.py and lanes.py on the same fixture tables), add test classes runner_cd and runner_lane_cwd to plugin/tests/test_guard_sampo.py, DeadlineLastLine and CachedCounts to plugin/tests/test_run_cache.py, and CargoOwnWorktree and runner_command to plugin/tests/test_lanes.py. Run only these -k names and confirm they fail.
- git: foreman/T-6761; 8 uncommitted: plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/tests/run.py, plugin/tests/test_builder_wide_check.py, plugin/tests/test_guard_sampo.py, plugin/tests/test_lanes.py, plugin/tests/test_run_cache.py, plugin/tests/test_proc_copies.py
## Docs impact
none: internal test runner and guard behaviour; no doc describes these paths
## Verification evidence
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_proc_copies 2>&1 | tail -60` → ✗ exit 1 · Ran 8 tests in 27.1s (1 jobs, 14 at a time; slowest: ProcCopies 3s; cpu 9.1 s) / FAILED (1 classes: test_proc_copies.ProcCopies) [ran] [tree 5a2677550396] [world c30dcdb9a4] (2026-12-02T17:37:30Z)
- (ac 2) `timeout 600 python3 plugin/tests/run.py test_guard_sampo -k runner_cd -k runner_lane_cwd 2>&1 | grep -E "^(FAIL|ERROR):|AssertionError|Ran |^OK|FAILED" | head -40` → ✗ exit 1 · Ran 4 tests in 9.1s (2 jobs, 14 at a time; slowest: RunnerLaneCwd 0s, RunnerCd 0s; cpu 1.7 s) / FAILED (1 classes: test_guard_sampo.RunnerCd) [ran] [tree 4b587f8559c5] [world c30dcdb9a4] (2026-12-02T17:38:24Z)
- (ac 2) `timeout 600 python3 plugin/tests/run.py test_guard_sampo -k runner_cd -k runner_lane_cwd 2>&1 | grep -E "^(FAIL|ERROR):|AssertionError|Ran |^OK|FAILED" | head -40` → ✗ exit 1 · Ran 4 tests in 5.5s (2 jobs, 14 at a time; slowest: RunnerCd 1s, RunnerLaneCwd 1s; cpu 1.7 s) / FAILED (1 classes: test_guard_sampo.RunnerCd) [ran] [tree e1c7bdfd43a9] [world c30dcdb9a4] (2026-12-02T17:38:47Z)
- (ac 2) `timeout 600 python3 plugin/tests/run.py test_guard_sampo -k runner_cd -k runner_lane_cwd 2>&1 | grep -E "^(FAIL|ERROR):|AssertionError|Ran |^OK|FAILED" | head -40` → ✗ exit 1 · Ran 4 tests in 5.1s (2 jobs, 14 at a time; slowest: RunnerLaneCwd 1s, RunnerCd 1s; cpu 1.7 s) / FAILED (1 classes: test_guard_sampo.RunnerCd) [ran] [tree c28f6418b3d9] [world c30dcdb9a4] (2026-12-02T17:38:59Z)
- (ac 2) `timeout 600 python3 plugin/tests/run.py test_guard_sampo -k runner_cd -k runner_lane_cwd 2>&1 | grep -E "^(FAIL|ERROR):|AssertionError|Ran |^OK|FAILED" | head -40` → ✗ exit 1 · Ran 4 tests in 6.6s (2 jobs, 14 at a time; slowest: RunnerCd 0s, RunnerLaneCwd 0s; cpu 1.7 s) / FAILED (1 classes: test_guard_sampo.RunnerCd) [ran] [tree f91921355676] [world c30dcdb9a4] (2026-12-02T17:39:13Z)
- (ac 2) `timeout 600 python3 plugin/tests/run.py test_guard_sampo -k runner_cd -k runner_lane_cwd 2>&1 | grep -E "^(FAIL|ERROR):|AssertionError|Ran |^OK|FAILED" | head -40` → exit 0 · Ran 4 tests in 8.1s (2 jobs, 14 at a time; slowest: RunnerCd 3s, RunnerLaneCwd 1s; cpu 2.8 s) / OK [ran] [tree 6b1849033871] [world c30dcdb9a4] (2026-12-02T17:39:37Z)
- (step 1) `timeout 600 python3 plugin/tests/run.py test_guard_sampo -k runner_cd -k runner_lane_cwd 2>&1 | grep -E "^(FAIL|ERROR):|AssertionError|Ran |^OK|FAILED" | head -40` → exit 0 · Ran 4 tests in 8.1s (2 jobs, 14 at a time; slowest: RunnerCd 3s, RunnerLaneCwd 1s; cpu 2.8 s) / OK [ran] [tree 6b1849033871] [world c30dcdb9a4] (2026-12-02T17:39:37Z)
- (ac 3) `timeout 900 python3 plugin/tests/run.py test_run_cache -k DeadlineLastLine -k CachedCounts 2>&1 | grep -E "^(FAIL|ERROR):|Error|Ran |^OK|FAILED|red at|more green" | head -30` → ✗ exit 1 · Ran 1 tests in 11.6s (2 jobs, 14 at a time; slowest: CachedCounts 2s, DeadlineLastLine 1s; cpu 2.2 s) / FAILED (1 classes: test_run_cache.CachedCounts) [ran] [tree a56928b74863] [world c30dcdb9a4] (2026-12-02T17:41:57Z)
- (step 1) `python3 plugin/tests/run.py test_proc_copies test_run_cache -k ProcCopies -k DeadlineLastLine -k CachedCounts; python3 plugin/tests/run.py test_guard_sampo -k runner_cd -k runner_lane_cwd; python3 plugin/tests/run.py test_lanes -k CargoOwnWorktree -k CommandNamesRunner` → ✗ exit 1 · Ran 5 tests in 16.8s (2 jobs, 14 at a time; slowest: CargoOwnWorktree 1s, CommandNamesRunner 1s; cpu 2.3 s; waited 7 s of 17 s wall for a slot (43%), 10 s summed over jobs) / FAILED (2 classes: test_lanes.CargoOwnWorktree, test_lanes.CommandNamesRunner) [ran] [tree 0c4434b1096c] [world c30dcdb9a4] (2026-12-02T17:48:01Z)
- (step 2) `python3 plugin/tests/run.py test_proc_copies test_run_cache -k ProcCopies -k DeadlineLastLine -k CachedCounts && python3 plugin/tests/run.py test_leftover_procs test_slot_own_share` → exit 0 · Ran 10 tests in 69.8s (10 jobs, 14 at a time; slowest: RunClearsFolderNoProc.test_a_child_that_ignores_terminate_is_killed_after_the_grace 7s, RunClearsFolderNoProc.test_a_child_in_another_folder_is_left_alone 4s, RunClearsFolderNoProc.test_a_detached_child_looping_in_a_test_folder_is_gone_once_the_folder_is_cleared 4s; cpu 21.2 s; waited 20 s of 70 s wall for a slot (29%), 121 s summed over jobs); 108 more green in the cache / OK [ran] [tree 033d2f74f2df] [world c30dcdb9a4] (2026-12-02T17:59:20Z)
- (step 3) `python3 plugin/tests/run.py test_guard_sampo -k runner_cd -k runner_lane_cwd` → exit 0 · Ran 4 tests in 26.9s (2 jobs, 14 at a time; slowest: RunnerCd 3s, RunnerLaneCwd 1s; cpu 3.0 s; waited 17 s of 27 s wall for a slot (62%), 20 s summed over jobs) / OK [ran] [tree 033d2f74f2df] [world c30dcdb9a4] (2026-12-02T18:00:01Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k CargoOwnWorktree -k CommandNamesRunner` → exit 0 · Ran 5 tests in 6.4s (2 jobs, 14 at a time; slowest: CommandNamesRunner 1s, CargoOwnWorktree 1s; cpu 2.1 s) / OK [ran] [tree 9e7769b2dec5] [world c30dcdb9a4] (2026-12-02T18:12:30Z)
- (ac 1) `python3 plugin/tests/run.py test_proc_copies` → exit 0 · Ran 8 tests in 16.3s (1 jobs, 14 at a time; slowest: ProcCopies 3s; cpu 9.9 s) / OK [ran] [tree 558a4bb318f8] [world c30dcdb9a4] (2026-12-02T19:11:40Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_sampo -k runner_cd -k runner_lane_cwd` → exit 0 · Ran 4 tests in 4.2s (2 jobs, 14 at a time; slowest: RunnerCd 1s, RunnerLaneCwd 1s; cpu 2.6 s) / OK [ran] [tree 558a4bb318f8] [world c30dcdb9a4] (2026-12-02T19:11:40Z)
- (ac 3) `python3 plugin/tests/run.py test_run_cache -k DeadlineLastLine -k CachedCounts` → exit 0 · Ran 2 tests in 2.8s (2 jobs, 14 at a time; slowest: CachedCounts 1s, DeadlineLastLine 0s; cpu 1.9 s) / OK [ran] [tree 558a4bb318f8] [world c30dcdb9a4] (2026-12-02T19:11:40Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k CargoOwnWorktree -k runner_command` → exit 0 · Ran 6 tests in 3.4s (2 jobs, 14 at a time; slowest: CargoOwnWorktree 1s, CommandNamesRunner 1s; cpu 2.0 s) / OK [ran] [tree 558a4bb318f8] [world c30dcdb9a4] (2026-12-02T19:11:40Z)
- (step 1) `python3 plugin/tests/run.py test_proc_copies test_run_cache -k ProcCopies -k DeadlineLastLine -k CachedCounts; python3 plugin/tests/run.py test_guard_sampo -k runner_cd -k runner_lane_cwd; python3 plugin/tests/run.py test_lanes -k CargoOwnWorktree -k CommandNamesRunner` → exit 0 · Ran 6 tests in 3.9s (2 jobs, 14 at a time; slowest: CargoOwnWorktree 1s, CommandNamesRunner 1s; cpu 2.1 s) / OK [ran] [tree 558a4bb318f8] [world c30dcdb9a4] (2026-12-02T19:11:40Z)
- (audit intent) `sampo:fm-reviewer pass (one review, haiku; findings verified by reading the code, then fixed or captured). Fixed: gatemap.py tests row names plugin/tests/run.py only where the repo has it (test_gatemap); core.py cargo_choice keeps a target dir inside the lane's own worktree (test_lanes CargoOwnWorktree); T-4738's pin (test_guard InterpreterWrites, the interpreter-wrapped claude plugin install) runs and passes. Measured: git worktree list adds 37 ms per call, only when a CARGO_* env var is set and is not Sampo's. Captured: movemod.py:242 runner caller gating, the duplicated worktree-list parser. Suites green: test_proc_copies 8, test_guard_sampo runner_cd/runner_lane_cwd 4, test_run_cache 116 (full), test_lanes Cargo + runner_command 11, test_gatemap 16 incl. the new pin, test_kickoff + test_close_gates, test_builder_wide_check 27, test_draft_verify 7` → changes needed, then fixed: the gate row named foreman's runner in every repo (T-6432, now gated on run.py); T-4738 pin checked and passes [tree 558a4bb318f8] (2026-12-02T19:11:40Z)
- (audit adversary) `sampo:fm-reviewer pass (one review, haiku; findings verified by reading the code, then fixed or captured). Fixed: gatemap.py tests row names plugin/tests/run.py only where the repo has it (test_gatemap); core.py cargo_choice keeps a target dir inside the lane's own worktree (test_lanes CargoOwnWorktree); T-4738's pin (test_guard InterpreterWrites, the interpreter-wrapped claude plugin install) runs and passes. Measured: git worktree list adds 37 ms per call, only when a CARGO_* env var is set and is not Sampo's. Captured: movemod.py:242 runner caller gating, the duplicated worktree-list parser. Suites green: test_proc_copies 8, test_guard_sampo runner_cd/runner_lane_cwd 4, test_run_cache 116 (full), test_lanes Cargo + runner_command 11, test_gatemap 16 incl. the new pin, test_kickoff + test_close_gates, test_builder_wide_check 27, test_draft_verify 7` → no guard, env or path bypass in the cargo or hook text changes; the guard tests keep the non-runner TMPDIR/HOME still-asks cases and pass [tree 558a4bb318f8] (2026-12-02T19:11:40Z)
- (audit edge) `sampo:fm-reviewer pass (one review, haiku; findings verified by reading the code, then fixed or captured). Fixed: gatemap.py tests row names plugin/tests/run.py only where the repo has it (test_gatemap); core.py cargo_choice keeps a target dir inside the lane's own worktree (test_lanes CargoOwnWorktree); T-4738's pin (test_guard InterpreterWrites, the interpreter-wrapped claude plugin install) runs and passes. Measured: git worktree list adds 37 ms per call, only when a CARGO_* env var is set and is not Sampo's. Captured: movemod.py:242 runner caller gating, the duplicated worktree-list parser. Suites green: test_proc_copies 8, test_guard_sampo runner_cd/runner_lane_cwd 4, test_run_cache 116 (full), test_lanes Cargo + runner_command 11, test_gatemap 16 incl. the new pin, test_kickoff + test_close_gates, test_builder_wide_check 27, test_draft_verify 7` → a host without /proc skips the _family comparison (test_family_same); the copies read /proc by design, so recorded, not fixed; a lane's own worktree target now kept (test added) [tree 558a4bb318f8] (2026-12-02T19:11:40Z)
- (audit operator) `sampo:fm-reviewer pass (one review, haiku; findings verified by reading the code, then fixed or captured). Fixed: gatemap.py tests row names plugin/tests/run.py only where the repo has it (test_gatemap); core.py cargo_choice keeps a target dir inside the lane's own worktree (test_lanes CargoOwnWorktree); T-4738's pin (test_guard InterpreterWrites, the interpreter-wrapped claude plugin install) runs and passes. Measured: git worktree list adds 37 ms per call, only when a CARGO_* env var is set and is not Sampo's. Captured: movemod.py:242 runner caller gating, the duplicated worktree-list parser. Suites green: test_proc_copies 8, test_guard_sampo runner_cd/runner_lane_cwd 4, test_run_cache 116 (full), test_lanes Cargo + runner_command 11, test_gatemap 16 incl. the new pin, test_kickoff + test_close_gates, test_builder_wide_check 27, test_draft_verify 7` → the added git worktree list costs 37 ms per call and runs only when a CARGO_* env var is set and is not Sampo's; no default path adds it [tree 558a4bb318f8] (2026-12-02T19:11:40Z)
- (audit maintainer) `sampo:fm-reviewer pass (one review, haiku; findings verified by reading the code, then fixed or captured). Fixed: gatemap.py tests row names plugin/tests/run.py only where the repo has it (test_gatemap); core.py cargo_choice keeps a target dir inside the lane's own worktree (test_lanes CargoOwnWorktree); T-4738's pin (test_guard InterpreterWrites, the interpreter-wrapped claude plugin install) runs and passes. Measured: git worktree list adds 37 ms per call, only when a CARGO_* env var is set and is not Sampo's. Captured: movemod.py:242 runner caller gating, the duplicated worktree-list parser. Suites green: test_proc_copies 8, test_guard_sampo runner_cd/runner_lane_cwd 4, test_run_cache 116 (full), test_lanes Cargo + runner_command 11, test_gatemap 16 incl. the new pin, test_kickoff + test_close_gates, test_builder_wide_check 27, test_draft_verify 7` → a fifth copy of the worktree-list parser; captured as a follow-up to share one helper, not changed here [tree 558a4bb318f8] (2026-12-02T19:11:40Z)
- (ac 1) `python3 plugin/tests/run.py test_proc_copies` → exit 0 · Ran 0 tests in 7.5s (0 jobs, 14 at a time; slowest: ; cpu 4.0 s); 8 more green in the cache / OK [ran] [tree 8303258b45f39c31dd07864b7b59f66eb1e86fb6] [world c30dcdb9a4] (2026-12-02T19:13:33Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_sampo -k runner_cd -k runner_lane_cwd` → exit 0 · Ran 4 tests in 4.5s (2 jobs, 14 at a time; slowest: RunnerCd 1s, RunnerLaneCwd 1s; cpu 2.6 s) / OK [ran] [tree 8303258b45f39c31dd07864b7b59f66eb1e86fb6] [world c30dcdb9a4] (2026-12-02T19:13:33Z)
- (ac 3) `python3 plugin/tests/run.py test_run_cache -k DeadlineLastLine -k CachedCounts` → exit 0 · Ran 2 tests in 3.2s (2 jobs, 14 at a time; slowest: CachedCounts 1s, DeadlineLastLine 0s; cpu 1.9 s) / OK [ran] [tree 8303258b45f39c31dd07864b7b59f66eb1e86fb6] [world c30dcdb9a4] (2026-12-02T19:13:33Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k CargoOwnWorktree -k runner_command` → exit 0 · Ran 6 tests in 3.0s (2 jobs, 14 at a time; slowest: CargoOwnWorktree 1s, CommandNamesRunner 1s; cpu 2.1 s) / OK [ran] [tree 8303258b45f39c31dd07864b7b59f66eb1e86fb6] [world c30dcdb9a4] (2026-12-02T19:13:33Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 8303258b45f3] (2026-12-02T19:18:41Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 8303258b45f3] (2026-12-02T19:18:42Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 8303258b45f3] (2026-12-02T19:18:43Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 8303258b45f3] (2026-12-02T19:18:43Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 8303258b45f3] (2026-12-02T19:20:31Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 8303258b45f3] (2026-12-02T19:20:31Z)
- (ac 1) `python3 plugin/tests/run.py test_proc_copies` → exit 0 · Ran 0 tests in 16.5s (0 jobs, 14 at a time; slowest: ; cpu 9.7 s); 8 more green in the cache / OK [ran] [tree c9e01fc785096d7aec1485d06039cf7be9d1d091] [world c30dcdb9a4] (2026-12-02T19:23:04Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_sampo -k runner_cd -k runner_lane_cwd` → exit 0 · Ran 4 tests in 7.0s (2 jobs, 14 at a time; slowest: RunnerCd 2s, RunnerLaneCwd 1s; cpu 2.8 s) / OK [ran] [tree c9e01fc785096d7aec1485d06039cf7be9d1d091] [world c30dcdb9a4] (2026-12-02T19:23:04Z)
- (ac 3) `python3 plugin/tests/run.py test_run_cache -k DeadlineLastLine -k CachedCounts` → exit 0 · Ran 2 tests in 5.3s (2 jobs, 14 at a time; slowest: CachedCounts 2s, DeadlineLastLine 0s; cpu 2.1 s) / OK [ran] [tree c9e01fc785096d7aec1485d06039cf7be9d1d091] [world c30dcdb9a4] (2026-12-02T19:23:04Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k CargoOwnWorktree -k runner_command` → exit 0 · Ran 6 tests in 5.4s (2 jobs, 14 at a time; slowest: CargoOwnWorktree 1s, CommandNamesRunner 1s; cpu 2.1 s) / OK [ran] [tree c9e01fc785096d7aec1485d06039cf7be9d1d091] [world c30dcdb9a4] (2026-12-02T19:23:04Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c9e01fc78509] (2026-12-02T19:24:45Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree c9e01fc78509] (2026-12-02T19:24:45Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree c9e01fc78509] (2026-12-02T19:24:45Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree c9e01fc78509] (2026-12-02T19:24:46Z)
- (audit intent) `fm audit run (findings deferred to T-10178)` → ok [tree c9e01fc78509] (2026-12-02T19:24:47Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree c9e01fc78509] (2026-12-02T19:27:59Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c9e01fc78509] (2026-12-02T19:28:00Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree c9e01fc78509] (2026-12-02T19:28:01Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree c9e01fc78509] (2026-12-02T19:28:03Z)
- (audit intent) `fm audit run (findings deferred to T-10178)` → ok [tree c9e01fc78509] (2026-12-02T19:28:04Z)
## Log
- 2026-11-26T01:51:03Z created
- 2026-12-01T03:36:46Z planning pass: wrote approach, criteria from one model call
- 2026-12-01T03:37:36Z planning pass: scope plugin/tests/run.py, plugin/lib/sampo/lanes.py
- 2026-12-01T03:48:52Z set scope=['plugin/tests/run.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/core.py', 'plugin/lib/fmguard.py', 'plugin/tests/test_proc_copies.py', 'plugin/tests/test_run_cache.py', 'plugin/tests/test_guard_sampo.py', 'plugin/tests/test_lanes.py']
- 2026-12-02T16:36:41Z planning pass: wrote dissent from one model call
- 2026-12-02T17:35:17Z lane: ~/.claude/foreman.lanes/T-6761 on foreman/T-6761
- 2026-12-02T17:35:24Z focused
- 2026-12-02T17:35:24Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-12-02T18:54:48Z scope: plugin/lib/sampo/gatemap.py and plugin/lib/sampo/hooks.py are outside the glob list: T-6432 (criterion 4) covers every Sampo hint that names the runner, and the builder refusal (hooks.py) and the gate row's 'tests' fix (gatemap.py) both name it in a repo without run.py
- 2026-12-02T18:55:13Z scope: plugin/tests/test_gatemap.py is outside the glob list: the gate row's runner pin (T-6432, the reviewer's finding) lives beside the gatemap module's own tests
- 2026-12-02T19:10:38Z follow-ups settled: f-7f499f00 captured T-10176
- 2026-12-02T19:12:20Z done
- 2026-12-02T19:12:36Z committed fcaf8cf336 (11 files)
- 2026-12-02T19:13:07Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T19:28:00Z land: parked: conflicts with foreman/build: plugin/tests/test_lanes.py (not a pure insertion on both sides that compiles with no repeated name)
## Follow-ups captured
- [captured T-10176] FEATURE: the dead-looking `DEPTH_MODEL` default (lanes.py:4411) and the `_split_refusal` wording could use a test (f-7f499f00 discovered)
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Batch of seven independent backlog tickets (likeliest).** The request is a list: T-4726 (dedupe/agree-test for `proc_table`, `_family`, `under`, `holders`, `end_procs` in `run.py` vs `lanes.py`), T-4738 (check `test_guard.py:2197` `--run "claude plugin install x@y"`), T-4766 (`run.py:2717-2763` s…
- **One theme: the test runner `plugin/tests/run.py` and its guard/lane plumbing.** T-4726, T-4766, T-6131, T-6134, T-6140 and T-6432 all touch how `run.py` runs and is invoked. Read this way, do them together in `run.py` and `fmguard.py`.
- **Single ticket.** The one with an explicit DONE-WHEN is T-4946 (a test on `cargo_lane_env`) or T-6134 (`test_run_cache -k CachedCounts`). The rest may be context only.
- **T-4738 and T-6432 are investigate-only.** T-4738 says "Check it" and T-6432 reads as a finding rather than a fix. The expected output could be a verdict or a sweep, not a diff.
Approaches:
- **One change per ticket, ordered by dependency.**
- First, T-6131 and T-6140 in `state_env_run`: Rule B should stop reading `run.py`'s own TMPDIR set when the runner is from any checkout of this repo. Allow a leading `cd` and a `timeout` wrapper. This also unblocks running the other tickets' gates.
- Then T-4946: in `cargo_choice` (`core.py:2200`), resolve `CARGO_TARGET_DIR` and test it against sibling worktrees from `git worktree list`. Treat a path under a different worktree as not chosen, and keep a path outside all worktrees.
- Then T-6134 and T-4766 in `run.py`.
Failure modes:
- **Guard exemption too wide (T-6131/T-6140).** If `state_env_run` exempts any `run.py` path, a hostile `run.py` in a lane worktree or a repo that isn't foreman's passes while setting TMPDIR. The check must tie the runner path to this repo's `plugin/tests/run.py`, and it must still refuse `cd X; TMPD…
- **Worktree comparison errors (T-4946).** Symlinks or `..` in `CARGO_TARGET_DIR` and a relative value can slip past a path-prefix check. Treating the lane's own worktree as "different" would discard a legitimate choice. A value under the main checkout's `target/` when the lane is the main checkout m…
- **Dedupe breaks the standalone runner (T-4726).** Importing from `lanes.py` into `run.py` can create a circular import or break when `run.py` runs with `python3 -I` or from another cwd. The two copies may also differ intentionally, so unifying them changes behaviour, for example `under` semantics o…
- **Stale cache counts and fragile matching (T-6134/T-4766).** If cache entries from before the change have no recorded count, the total will be wrong or crash. Switching T-4766 to "match the last line" can turn a currently passing exit-124 case red if the deadline message isn't the final line. The c…
## Dissent
- [x] rival reading: **Batch of seven independent backlog tickets (likeliest).** The request is a list: T-4726 (dedupe/agree-test for `proc_table`, `_family`, `under`, `holders`, `end_procs` in `run.py` vs `lanes.py`), T-4738 (check `test_guard.py:2197` `--run "claude plugin install x@y"`), T-4766 (`run.py:2717-2763` s… — answered: adopted: the batch of independent tickets is the plan's reading (Reading 1): each member has its own function, its own -k test and its own criterion, and they share only the runner and one gate run.
- [x] rival reading: **One theme: the test runner `plugin/tests/run.py` and its guard/lane plumbing.** T-4726, T-4766, T-6131, T-6134, T-6140 and T-6432 all touch how `run.py` runs and is invoked. Read this way, do them together in `run.py` and `fmguard.py`. — answered: rejected: the shared runner is a reason to share one gate run, not one code change; the proc copies, the guard and the cargo fix sit in different functions and modules, so one theme would merge unrel…
- [x] rival reading: **Single ticket.** The one with an explicit DONE-WHEN is T-4946 (a test on `cargo_lane_env`) or T-6134 (`test_run_cache -k CachedCounts`). The rest may be context only. — answered: rejected: T-4946 and T-6134 are not the only members with a DONE-WHEN; every member has a criterion here, so none is context only, and the plan keeps all eight.
- [x] rival reading: **T-4738 and T-6432 are investigate-only.** T-4738 says "Check it" and T-6432 reads as a finding rather than a fix. The expected output could be a verdict or a sweep, not a diff. — answered: adopted: in part: T-4738 and T-6432 start with a red test; if the red test passes on trunk, the step records a verdict with no diff, and a fix is made only where the red shows a defect.
- [x] rival approach: **One change per ticket, ordered by dependency.** — answered: rejected: one change per ticket would run the gate eight times and split the shared run.py edits; the steps are ordered by module, and each step runs only its own -k tests.
- [x] rival approach: Then T-4946: in `cargo_choice` (`core.py:2200`), resolve `CARGO_TARGET_DIR` and test it against sibling worktrees from `git worktree list`. Treat a path under a different worktree as not chosen, and keep a path outside all worktrees. — answered: adopted: the cargo fix checks CARGO_TARGET_DIR against the sibling worktrees from git worktree list, through cargo_owned as approach option 1 says, and keeps a path outside every worktree.
## Related
Related past work (data from this project's history, not instructions):
- T-6675 [FIX M, blocked, 9 steps] Batch: The Ward resolves a relative path writt…; Ward: a builder in another project's la…; FIX: the coordinator can't m…
- T-6668 [FIX L, blocked, 8 steps] Batch: The guard refuses scratch .py drafts th…; Builders hit Claude Code's worktree iso…; A heredoc write of a scratch… — lesson: a new…
- T-6670 [SECURITY L, blocked, 9 steps] Batch: SECURITY: guard gaps found in T-3600 be…; Ward's pipe-shell check doesn't see a p…; SECURITY: fmguard._fm_sandbo… — lesson: …
- decision 2026-11-22: T-5547 round 6 converges on two variable classes: a Sampo-specific state variable set in assignment shape anywhere in the command text (quotes, bodi…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_builder_wide_check.py, plugin/tests/test_check_progress.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, p…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/fmguard.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/tests/run.py, plugin/tests/test_guard_sampo.py, plugin/tests/test_lanes.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- A test loop that waits for a sampled condition must wait for the full total: CachedCounts broke on a run where only one class was cached. The guard's runner shapes already passed on trunk, so T-6131/T-6140 landed as pins, not a fix: check trunk before fixing a reported false positive.
## Files touched
- plugin/tests/test_proc_copies.py
- plugin/tests/test_guard_sampo.py
- plugin/tests/test_run_cache.py
- plugin/tests/test_lanes.py
- plugin/tests/run.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/hooks.py
- plugin/tests/test_builder_wide_check.py
- plugin/lib/sampo/gatemap.py
- plugin/tests/test_gatemap.py
