---
id: T-4531
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-12T23:25:53Z
updated: 2026-11-14T01:04:28Z
builder_model: haiku
base: 4932fd85da511f9615e02e43a9a4f236c14788a2
base_tree: efd8c2798f89bbdbf0583c94ce940eff70b690bb
predict_minutes: 35
predict_attempts: 1
plan0_at: 2026-11-12T23:29:58Z
plan0_scope: []
builder_returned: 2026-11-13T00:20:53Z
lane_stop: merged 2026-11-13T05:46:50Z
lane_verified: bbd90870ee807207a414dd276d008844ca48f497
verified: strong
unproven: [docs, meaning]
---
# FIX: Sampo counts CPUs with os.cpu_count() (core.py load_factor and two more places),…
## Raw request
> FIX: Sampo counts CPUs with os.cpu_count() (core.py load_factor and two more places), which ignores a cgroup CPU cap: on 2026-11-12 this session was capped at 8 of 16 cores (cpu.max 800000 100000), so every load-scaled test deadline assumed twice the CPU the run got and ten accepted lanes had their check cut off twice at its deadline; nothing landed for hours. One function gives the CPUs this process may use (the smaller of os.cpu_count, the scheduler affinity and each ancestor cgroup's cpu.max quota over period, rounded up, at least 1) and every reader uses it
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] with a cgroup cpu.max of 800000 100000 on a 16-CPU host the CPU count Sampo uses is 8, an unlimited or unreadable cpu.max leaves os.cpu_count, a FOREMAN_HOST cpus= stand-in still wins, and load_factor for the same load is twice as large under the cap — verify with `python3 plugin/tests/run.py test_cpu_cap_count`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests in plugin/tests/test_cpu_cap_count.py (the cgroup files read through a path argument so a temp folder stands in); then core.usable_cpus() and its use at every os.cpu_count() reader in plugin/lib/sampo and plugin/tests/run.py and helpers that size deadlines or worker counts
## Resume here
<!-- auto -->
- 2026-11-12T23:55:21Z steps 1/1 done
- git: worktree-agent-a969d4153889fc15e; 2 uncommitted: plugin/tests/bench_hooks.py, plugin/tests/test_bench_hooks.py
- touched since last checkpoint: plugin/lib/sampo/core.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/cli.py, plugin/tests/run.py, plugin/tests/test_doctor.py, plugin/tests/test_host_strain.py, plugin/tests/test_lanes.py, plugin/tests/test_run.py, plugin/tests/test_slots.py, plugin/tests/test_cpu_cap_count.py, docs/map/files-lib-5.md, plugin/tests/bench_hooks.py, plugin/tests/test_bench_hooks.py
## Docs impact
docs/map/files-lib-5.md (usable_cpus)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_cpu_cap_count` → ✗ exit 1 · Ran 12 tests in 3.4s (1 jobs, 8 at a time; slowest: CpuCapCount 0s; cpu 1.3 s) / FAILED (1 classes: test_cpu_cap_count.CpuCapCount) [ran] [tree c261f6d1df03] [world c30dcdb9a4] (2026-11-12T23:32:12Z)
- (ac 1) `python3 plugin/tests/run.py test_cpu_cap_count` → ✗ exit 1 · Ran 12 tests in 2.9s (1 jobs, 8 at a time; slowest: CpuCapCount 0s; cpu 1.7 s) / FAILED (1 classes: test_cpu_cap_count.CpuCapCount) [ran] [tree 48028195d052] [world c30dcdb9a4] (2026-11-12T23:33:06Z)
- (ac 1) `python3 plugin/tests/run.py test_cpu_cap_count` → exit 0 · Ran 12 tests in 5.3s (1 jobs, 8 at a time; slowest: CpuCapCount 0s; cpu 3.3 s) / OK [ran] [tree 1892638183af] [world c30dcdb9a4] (2026-11-12T23:33:18Z)
- (step 1) `python3 plugin/tests/run.py test_cpu_cap_count` → exit 0 · Ran 0 tests in 2.3s (0 jobs, 8 at a time; slowest: ; cpu 1.3 s); 12 more green in the cache / OK [ran] [tree 1892638183af] [world c30dcdb9a4] (2026-11-12T23:33:23Z)
- (ac 1) `python3 plugin/tests/run.py test_cpu_cap_count` → exit 0 · Ran 12 tests in 6.2s (1 jobs, 8 at a time; slowest: CpuCapCount 0s; cpu 3.4 s) / OK [ran] [tree d8ab0dd78829] [world c30dcdb9a4] (2026-11-12T23:43:12Z)
- (step 1) `python3 plugin/tests/run.py test_cpu_cap_count` → exit 0 · Ran 0 tests in 2.4s (0 jobs, 8 at a time; slowest: ; cpu 1.3 s); 12 more green in the cache / OK [ran] [tree d8ab0dd78829] [world c30dcdb9a4] (2026-11-12T23:43:16Z)
- (ac 1) `python3 plugin/tests/run.py test_cpu_cap_count` → exit 0 · Ran 12 tests in 5.8s (1 jobs, 8 at a time; slowest: CpuCapCount 0s; cpu 3.5 s) / OK [ran] [tree ba1b10535231] [world c30dcdb9a4] (2026-11-12T23:52:17Z)
- (ac 1) `python3 plugin/tests/run.py test_cpu_cap_count 2>&1 | tail -n 5` → exit 0 · Ran 13 tests in 5.2s (1 jobs, 8 at a time; slowest: CpuCapCount 0s; cpu 3.1 s) / OK [ran] [tree 97d5ec951e08] [world c30dcdb9a4] (2026-11-12T23:56:46Z)
- (step 1) `python3 plugin/tests/run.py test_cpu_cap_count` → exit 0 · Ran 0 tests in 2.4s (0 jobs, 8 at a time; slowest: ; cpu 1.3 s); 13 more green in the cache / OK [ran] [tree 97d5ec951e08] [world c30dcdb9a4] (2026-11-12T23:59:53Z)
- (audit intent) `read usable_cpus and load_factor against the ten lanes cut off twice under this session's 8-core cap` → load_factor multiplies by machine over usable CPUs, so a run capped at half the machine gets twice the time; run.py's default worker count is bounded by the cap [tree 97d5ec951e08] (2026-11-13T00:00:19Z)
- (audit edge) `read the cgroup walk for max, an unreadable or malformed cpu.max, a zero or negative quota and a path leaving the root` → each is ignored and the machine count stands; the count is at least 1; a FOREMAN_HOST cpus stand-in still wins [tree 97d5ec951e08] (2026-11-13T00:00:19Z)
- (audit adversary) `asked whether the capped count leaks into host-wide decisions` → host_load, host_strain, the slot pool and the hook benchmark are as on trunk (two were restored after a wrong instruction of mine); only the deadline scale and the -j default changed [tree 97d5ec951e08] (2026-11-13T00:00:19Z)
- (step 2) `python3 plugin/tests/run.py test_slots test_run test_bench_hooks -k pool -k hang_guards -k Capped -k cpu` → exit 0 · Ran 32 tests in 217.1s (19 jobs, 8 at a time; slowest: EndToEnd.test_a_class_the_cache_would_skip_still_runs_when_its_cached_cpu_is_over 4s, EndToEnd.test_a_gated_class_over_its_margin_fails_by_name_a [ran] [tree 97d5ec951e08] [world c30dcdb9a4] (2026-11-13T00:20:35Z)
- (audit intent) `read usable_cpus and load_factor at tip 6624c9349 (trunk merged in; host_load byte-identical to trunk again) against the lanes cut off under this session's 8-core cap` → load_factor multiplies by machine over usable CPUs; the -j default is bounded by the cap; sampo-fast's mirror hash for host_load holds (test_fast_equiv green in the lane) [tree efd8c2798f89] (2026-11-13T04:49:23Z)
- (audit edge) `read the cgroup walk for max, an unreadable or malformed cpu.max, a zero or negative quota and a path leaving the root` → each is ignored and the machine count stands; the count is at least 1 [tree efd8c2798f89] (2026-11-13T04:49:23Z)
- (audit adversary) `asked whether the capped count leaks into host-wide decisions` → host_load, host_strain, the slot pool and the hook benchmark are as on trunk; only the deadline scale and the -j default changed [tree efd8c2798f89] (2026-11-13T04:49:24Z)
- (ac 1) `python3 plugin/tests/run.py test_cpu_cap_count` → exit 0 · Ran 0 tests in 1.9s (0 jobs, 8 at a time; slowest: ; cpu 1.4 s); 13 more green in the cache / OK [ran] [tree 4b3fd2666200] [world c30dcdb9a4] (2026-11-14T01:04:03Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6624c9349)` → as recorded before the merge, after lane tip 6624c9349 [tree 4b3fd2666200] (2026-11-14T01:04:03Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6624c9349)` → as recorded before the merge, after lane tip 6624c9349 [tree 4b3fd2666200] (2026-11-14T01:04:03Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6624c9349)` → as recorded before the merge, after lane tip 6624c9349 [tree 4b3fd2666200] (2026-11-14T01:04:03Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6624c9349)` → as recorded before the merge, after lane tip 6624c9349 [tree 4b3fd2666200] (2026-11-14T01:04:03Z)
## Log
- 2026-11-12T23:25:53Z created
- 2026-11-12T23:25:55Z planned: it has criteria and steps
- 2026-11-12T23:25:56Z set status=planned
- 2026-11-12T23:29:41Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4531.builder.md
- 2026-11-12T23:29:58Z focused
- 2026-11-12T23:29:58Z predicted from its closes: 35 min, 1 attempt(s)
- 2026-11-12T23:50:02Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-13T00:00:20Z check started on fa1592393 (pid 4027861, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4531.log)
- 2026-11-13T00:00:21Z check waits its turn: another lane's check is running (one at a time in a project, T-4416)
- 2026-11-13T00:20:54Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-13T01:47:11Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 475 affected test module(s), failing test_accept_check.NamedTask, test_bench_swe.SweBench, test_docs.MasterShape, test_docs.PluginFiles, test_fast_equiv.Passthrough, test_lane_train.SlotPriority, test_nice_runs.NiceRuns, test_run.EnvClassified, 1 left out; blamed: its diff touches what test_bench_swe tests
    AssertionError: 'pull swebench/sweb.eval.x86_64.fake_1776_calc-0:latest' not found in 'info\nimage inspect swebench/sweb.eval.x86_64.fake_1776_calc-0:latest\nps -aq --filter name=^sampo-bench-\n'
    
    ======================================================================
    FAIL: test_results_and_trajectories_are_kept (test_bench_swe.SweBench.test_results_and_trajectories_are_kept)
    ----------------------------------------------------------------------
    Traceback (most recent call last):
      File "/tmp/sampo-train-pcp52j6t/plugin/tests/test_bench_swe.py", line 112, in test_results_and_trajectories_are_kept
        self.assertTrue(os.path.isfile(os.path.join(self.out, "results.jsonl")))
        ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: False is not true
    
    ----------------------------------------------------------------------
    Ran 12 tests in 1.243s
    
    FAILED (failures=5, errors=2)
- 2026-11-13T02:34:12Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 475 affected test module(s), failing test_accept_check.NamedTask, test_docs.MasterShape, test_docs.PluginFiles, test_fast_equiv.Passthrough, test_lane_train.SlotPriority, test_nice_runs.NiceRuns, test_run.EnvClassified, test_ship.Ship; blamed: the failure output names plugin/tests/run.py
      File "/tmp/sampo-train-d_7gv1cb/plugin/tests/test_lane_train.py", line 767, in test_the_train_and_the_main_checks_runs_take_slots_first_and_a_lanes_do_not
        self.fm("check", "--fresh", cwd=os.path.join(self.tmp, "lane1"), env=unset)
        ~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "/tmp/sampo-train-d_7gv1cb/plugin/tests/helpers.py", line 387, in fm
        raise AssertionError(f"fm {' '.join(args)} exited {p.returncode}\nstdout:{p.stdout}\nstderr:{p.stderr}")
    AssertionError: fm check --fresh exited 2
    stdout:
    stderr:sampo: refused: the full sampo check is the main thread's: it runs the affected check once at sampo lane accept, in a one-at-a-time queue; run your own test modules instead: python3 plugin/tests/run.py test_<module> [-k <slice>] (sampo task evidence ID --step N --run ...)
    Next: sampo next
    
    
    ----------------------------------------------------------------------
    Ran 1 test in 0.320s
    
    FAILED (failures=1)
- 2026-11-13T04:07:28Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 480 affected test module(s), failing test_fast_equiv.Passthrough, test_run.EnvClassified; blamed: the failure output names plugin/tests/run.py
    + [] : 
      WAIT_LIMIT_S: add 'WAIT_LIMIT_S' to run.OPERATOR_SWITCHES in plugin/tests/run.py (if it changes behaviour under test) or to HARNESS_ENV in plugin/tests/test_run.py (a path, setting or identity tests may inherit)
      WAIT_SETTLE_S: add 'WAIT_SETTLE_S' to run.OPERATOR_SWITCHES in plugin/tests/run.py (if it changes behaviour under test) or to HARNESS_ENV in plugin/tests/test_run.py (a path, setting or identity tests may inherit)
    
    ----------------------------------------------------------------------
    Ran 1 test in 0.101s
    
    FAILED (failures=1)
    
      failed class: test_fast_equiv.Passthrough
      failed class: test_run.EnvClassified
    
    Ran 9205 tests in 1034.5s (3811 jobs, 8 at a time; slowest: Rendered 105s, KeptArm.test_kept_arm_two_runs_that_differ_in_a_stamp_are_not_paired_and_it_says_which 91s, LeanKindGateRules 51s; cpu 5157.6 s; waited 6 s for a slot); 106 more green in the cache
    
    FAILED (2 classes: test_fast_equiv.Passthrough, test_run.EnvClassified)
- 2026-11-13T05:46:50Z merged worktree-agent-a969d4153889fc15e in merge train
- 2026-11-13T05:49:53Z verified: the full suite is green on 27bc52ffc, which contains bbd90870e
- 2026-11-14T01:04:16Z done
- 2026-11-14T01:04:20Z committed bd703456c (1 file)
- 2026-11-14T01:04:28Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a969d4153889fc15e
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3252 [PERFORMANCE L, dropped, 4 steps] PERF: Sampo's work shouldn't eat the whole CPU, and should get faster. Measured…
- T-4018 [FIX S, done, 1 steps] FIX!: the land's base check fails the hook bench under this session's 4-core CPU cap: bench_hooks judges wall time by machine load per core…
- T-4175 [FIX M, done, 6 steps] FIX: the lane load gate starves lanes on Sampo's own load: niced gate runs count as strain and lanes whose builder stop… — lesson: A gate o…
- decision 2026-11-06: No new builder lanes until T-3252's slot pool lands
- similar finished tasks took 1–6 steps
- start here (files T-4018 touched): plugin/tests/test_bench_hooks.py, plugin/tests/bench_hooks.py
## Close fields
CHANGELOG: A test run's load-scaled time limit and default worker count honour a cgroup CPU cap, so a capped session's checks are no longer cut off for running on fewer cores than the machine has (T-4531)
TITLE: Deadlines honour a cgroup CPU cap (T-4531)
LESSON: a deadline scaled by load must also be scaled by the share of the machine the run may use; host-wide gates and pools keep the machine count.
NUMBERS: under an 8-of-16 core cap load_factor for the same load doubles (1.5 to 3.0); ten accepted lanes were cut off twice on 2026-11-12 before it.
DOCS: docs/map/files-lib-5.md (usable_cpus)
## Measurements
under an 8-of-16 core cap load_factor for the same load doubles (1.5 to 3.0); ten accepted lanes were cut off twice on 2026-11-12 before it.
## Lessons
- a deadline scaled by load must also be scaled by the share of the machine the run may use; host-wide gates and pools keep the machine count.
## Plan gaps
- failed first: step 1 failing tests in plugin/tests/test_cpu_cap_count.py (the cgroup files read through a path argument …
## Files touched
- plugin/tests/test_cpu_cap_count.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/doctor.py
- plugin/lib/sampo/cli.py
- plugin/tests/run.py
- plugin/tests/bench_hooks.py
- plugin/tests/test_doctor.py
- plugin/tests/test_host_strain.py
- plugin/tests/test_lanes.py
- docs/map/files-lib-5.md
- plugin/tests/test_run.py
- plugin/tests/test_bench_hooks.py
- plugin/tests/test_slots.py
