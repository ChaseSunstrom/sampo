---
id: T-3678
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T17:32:53Z
updated: 2026-11-08T20:33:34Z
base: 5eca25c4bf631a2a9bdd4331b18654494725cbf3
base_tree: 673f04ab6c3f87a3e243253b800af6cc1f02a9a7
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-07T17:46:45Z
plan0_scope: []
builder_returned: 2026-11-07T19:03:18Z
lane_stop: merged 2026-11-07T23:22:29Z
inferred_deps: [T-3667]
inferred_why: T-3667: named in its request
group: per-call CPU profiling and cuts
lane_verified: defcd3f39b7194052d2b0a63e04393ba8e877458
verified: ok
unproven: [perf-typed, typed, ui-unshot]
---
# Tests: one template git repo per test class instead of git init and commit in every…
## Raw request
> Tests: one template git repo per test class instead of git init and commit in every setUp, and fewer git calls in ship and lane train (git is 13% of the test suite's CPU, T-3667); route tests' fresh python3 fm runs through the fork server (11%)
## Interpretation
Reading 1 (chosen): cut the test suite's own process overhead named by T-3667 without changing any test's meaning: (a) classes that commit a seed in every setUp (CodeCase: 63 classes, add + commit per test) start from a per-process template holding the seed staged, one commit process per test as T-3581 left the base repo; the Gallery test stops reading the real checkout's history (5.3 of the test-side VCS 17.2 CPU-s); (b) tests' fresh python3 fm runs (CodeCase.code, HarnessCanary) go through the fork server where nothing depends on a fresh interpreter; (c) the fork server forks the worker itself, no manager per call. Reading 2 (ruled out): also cut fm's own VCS calls in ship and lane train (30.8 CPU-s) and bench._seed's fresh fm runs (41.7): product code, not in the main thread's cut list; reported as Noticed.
## Assumptions (confidence)
## Acceptance criteria
- [x] A seeded class's repo is a copy of a per-process template plus one commit process; it reads clean, its history is init then the seed commit made now, and an edit in one test's repo reaches neither another's nor the template — verify with `python3 plugin/tests/run.py test_helpers_env`
- [x] The fork server forks one process per call (no manager): concurrent calls keep their own env, cwd and stdin, a client gone or timed out takes its call with it, and forked calls still match fresh ones — verify with `python3 plugin/tests/run.py test_cli_speed`
- [x] CodeCase starts from the seeded template and its fm code runs go through the fork server; every CodeCase module and HarnessCanary passes — verify with `python3 plugin/tests/run.py test_code test_code_hardening test_code_fakes test_code_plan_scaffold test_code_envelope test_ctx_variant test_code_tui test_judge_home test_safety_gate test_smith_cards test_smith_early_done test_retired_models test_code_loop_break test_code_planner test_code_close_scaffold test_code_bench test_code_reason test_code_truncation test_code_write_hygiene test_code_worker test_served_context test_smith_fit test_smith_small test_ecosystem`
- [x] The scene Gallery test reads its own scratch repo's history, never the checkout it runs from — verify with `python3 plugin/tests/run.py test_scene`
## Non-goals
## Approach (options → choice → why)
1) Zero VCS processes per test: template repo with its commits made once, index stat data rewritten in Python per copy. Likely outcome: one process fewer per test. Fails if: every test in a class shares one commit hash and an old commit time, which T-3581 rejected (lanes/rune/recall read commit times). 2) use what exists: T-3581's template + one per-test commit; a class names its seed (files + message) and the template commits init then stages the seed, so the per-test commit is the seed commit: CodeCase 3 processes per test -> 1, history unchanged (init, then 'seed the bug' made now). Fork server: one selector loop forks workers directly, a SIGCHLD wakeup pipe for exits, EOF on the client's socket kills its call. Likely outcome: 2 fewer processes per CodeCase test, one fork fewer per fm call. Fails if: a test reads the init commit's time. 3) do less: only route fresh fm runs and drop the manager. Likely outcome: the fresh-fm and server shares fall, the test-side VCS share stays. Fails if: the seeded classes stay the largest share. Choice 2 (85%): biggest safe cut, keeps T-3581's guarantees; 1 rejected on T-3581's grounds.
## Risks and rollback
A forked fm code run differs from a fresh one (threads, atexit, signal state): run all 23 CodeCase modules forked; FOREMAN_FORK_CLI=0 still runs fresh. The manager-less loop reads requests in one process: reads are non-blocking per connection, so a slow client stalls no one. A worker inheriting the server's wakeup pipe or other calls' sockets: the worker closes them and resets SIGCHLD/SIGTERM and the wakeup fd. Rollback: revert the commit (tests only, no product code).
## Execution prompt
## Steps
1. [x] Baseline: profile T-3667's 1-in-8 sample by process kind before any change (A run)
2. [x] Tests first: seeded-template isolation and history, concurrent forked calls keep their own env/cwd/stdin, one fork per call, CodeCase calls go through the server, Gallery reads its own repo; see them fail
3. [x] Seeded template: SampoTestCase.repo_seed staged after the template's init commit, one commit per test; CodeCase uses it; Gallery runs in its own repo
4. [x] Route fresh fm runs through the fork server: CodeCase.code, HarnessCanary.canary and test_code's one-shot runs
5. [x] Fork server without the manager fork: one selector loop forks each worker, reports its pid and exit status, kills a call whose client is gone
6. [x] Measure ABAB on the sample (before/after alternating) and report CPU-s by kind; sampo check --affected
## Resume here
<!-- auto -->
- 2026-11-07T18:37:47Z step 6/6: Measure ABAB on the sample (before/after alternating) and report CPU-s by kind; sampo check --affected
- git: worktree-agent-a52559104f8eda1ea; 7 uncommitted: plugin/tests/forkcli.py, plugin/tests/helpers.py, plugin/tests/test_cli_speed.py, plugin/tests/test_code.py, plugin/tests/test_ecosystem.py, plugin/tests/test_helpers_env.py, plugin/tests/test_scene.py
- touched since last checkpoint: plugin/tests/test_cli_speed.py, plugin/tests/forkcli.py, plugin/tests/test_code.py, plugin/tests/test_helpers_env.py, plugin/tests/helpers.py
## Docs impact
none: test support only; no README, MASTER.md or docs/ file changed
## Verification evidence
- (step 1) `prof.py + summ.py over T-3667's 1-in-8 sample (823 tests, run.py -j 4, niced, FOREMAN_NO_TEST_CACHE=1), HEAD 4e16b1f11, load ~45 (A0)` → total 528.4 CPU-s (wall 969.7, 12128 procs): fm calls forked 227.0, fresh python fm 73.9 (py:fm.test 33.9), git 52.8 (git.fm 31.3, git.test 16.8), fork server+managers 48.3, test-class python 47.0 [tree 5164b4270094] (2026-11-07T18:05:54Z)
- (step 2) `nice -n 19 env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_helpers_env test_cli_speed test_code.CodeEnv test_scene.Gallery (before the change)` → 4 new tests red as expected: seeded git_repo (TypeError: no seed), one fork per call (real parent is the manager, not the server), fm code via forkcli (forkcli.run never called), Gallery churn reads plugin/tests of the checkout, not self.repo; the concurrent-calls and inherit guards pass on the old server [tree 47e2dc658848] (2026-11-07T18:07:33Z)
- (step 3) `nice -n 19 env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_helpers_env test_scene.Gallery test_code.EndToEnd` → exit 0 · Ran 12 tests in 5.3s (7 jobs, 16 at a time; slowest: EndToEnd.test_openai_shape_fixes_the_seeded_bug 4s, EndToEnd.test_anthropic_shape_works_the_same 4s, EndToEnd.test_json_event_stream_and_no_api_key [ran] [tree fd3d1227f17b] [world 2f1906870a] (2026-11-07T18:08:36Z)
- (step 4) `nice -n 19 env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_code test_ecosystem` → ✗ exit 1 · Ran 537 tests in 594.4s (308 jobs, 16 at a time; slowest: Fuzz.test_any_event_stream_draws_at_any_size 27s, Cost 24s, OutcomeEscalation.test_closes_made_under_another_harness_do_not_count 21s) / FAILE [ran] [tree 24a0079af495] [world 2f1906870a] (2026-11-07T18:22:59Z)
- (step 5) `nice -n 19 env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_cli_speed` → exit 0 · Ran 14 tests in 90.8s (13 jobs, 16 at a time; slowest: ForkServer.test_fm_calls_match_and_cost_a_fraction 3s, SharedServer.test_another_trees_server_or_a_gone_one_is_not_used 2s, ForkServer.test_a_slo [ran] [tree 24a0079af495] [world 2f1906870a] (2026-11-07T18:26:04Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_cli_speed test_code test_doctor test_ecosystem test_helpers_env test_left_out test_models test_redefinitions test_rename_aliases test_rename_scan test_run test_scene test_suite_hygiene && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 181 tests across 6 files. [45.74s] [ran] [tree 8c8bd9608921] [world 2f1906870a] (2026-11-07T18:44:41Z)
- (step 4) `nice -n 19 env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_code test_ecosystem test_helpers_env test_cli_speed` → exit 0 · Ran 558 tests in 133.4s (338 jobs, 16 at a time; slowest: Fuzz.test_any_event_stream_draws_at_any_size 11s, Worker.test_a_hanging_worker_is_killed_at_the_timeout 10s, CodeFakes.test_tty_prompt 10s) / [ran] [tree 8c8bd9608921] [world 2f1906870a] (2026-11-07T18:47:02Z)
- (step 6) `ab.py (prof.py+summ.py, T-3667 1-in-8 sample, run.py -j 4, niced) in ABAB order A0 B1 A1 B2, then cmp.py all` → total CPU-s A 528.4/462.8 -> B 392.1/468.1 (mean -13%; A0 carries +22 of run.py slot polling under load); per-class sum 439.2 -> 388.3 (-12%); fresh python fm 73.9/66.9 -> 2.7/2.9 (moved into the server); fm forked+fresh+server 349.2/298.1 -> 254.8/313.9 (mean -12%); git 52.8/53.0 -> 42.1/45.8 (-17%); test-class python 47.0/58.7 -> 61.6/69.3 (job count 191/360 -> 498/455, run.py's timing split); procs 12128/11644 -> 11484/11406; sampled CodeCase modules 41.8 -> 32.0, test_scene 11.2 -> 5.3; sampo check --affected exit 0 [tree 8d695d774998] (2026-11-07T19:01:46Z)
- (ac 1) `nice -n 19 env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_helpers_env` → exit 0 · Ran 7 tests in 6.5s (3 jobs, 16 at a time; slowest: GitEnvIsolation 0s, ScratchRepoCost 0s, GateKeyIsolation 0s) / OK [ran] [tree 8d695d774998] [world 2f1906870a] (2026-11-07T19:02:02Z)
- (ac 2) `nice -n 19 env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_cli_speed` → exit 0 · Ran 14 tests in 12.7s (3 jobs, 16 at a time; slowest: ForkServer 5s, SharedServer 1s, ImportAudit 1s) / OK [ran] [tree 8d695d774998] [world 2f1906870a] (2026-11-07T19:02:15Z)
- (ac 4) `nice -n 19 env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_scene` → exit 0 · Ran 53 tests in 4.9s (17 jobs, 16 at a time; slowest: Soak.test_a_moving_scene_soaks_in_a_real_browser 4s, Import 2s, Gallery 1s) / OK [ran] [tree 8d695d774998] [world 2f1906870a] (2026-11-07T19:02:20Z)
- (ac 3) `nice -n 19 env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_code test_code_hardening test_code_fakes test_code_plan_scaffold test_code_envelope test_ctx_variant test_code_tui test_judge_home test_safety_gate test_smith_cards test_smith_early_done test_retired_models test_code_loop_break test_code_planner test_code_close_scaffold test_code_bench test_code_reason test_code_truncation test_code_write_hygiene test_code_worker test_served_context test_smith_fit test_smith_small test_ecosystem` → exit 0 · Ran 610 tests in 38.7s (357 jobs, 16 at a time; slowest: Fuzz.test_any_event_stream_draws_at_any_size 11s, Worker.test_a_hanging_worker_is_killed_at_the_timeout 11s, CodeFakes.test_silent 11s) / OK [ran] [tree 8d695d774998] [world 2f1906870a] (2026-11-07T19:02:59Z)
- (audit intent) `Read the diff of plugin/tests/helpers.py, forkcli.py, test_code.py, test_cli_speed.py, test_helpers_env.py, test_scene.py, test_ecosystem.py against the four criteria: git_repo(seed) copies a per-process template whose init commit is shared and makes one commit per test now (repo_seed on SampoTestCase, used by CodeCase); the fork server forks one worker per call with no manager process, a selector loop, a gone or timed-out client kills its call, new tests in test_cli_speed assert it; CodeCase.code, HarnessCanary and test_code one-shot runs go through forkcli.run (FOREMAN_FORK_CLI=0 still runs fresh); Gallery reads its own scratch repo. Only test support files changed, no product code` → no issues [tree 281b9f00f686] (2026-11-08T04:24:06Z)
- (audit edge) `Checked helpers.py _repo_template (functools.cache keyed on a hashable seed tuple, so each distinct seed has its own template; maintenance.auto=false stops the detached git maintenance process racing copytree; copies are separate dirs so one test's edit never reaches another's or the template, asserted in test_helpers_env), forkcli.py (EAGAIN or EMFILE on fork keeps serving and the client sees a closed connection, BlockingIOError on reads, a client that closes mid-call kills the worker's group, the worker closes inherited sockets, ChildProcessError on wait, ready-line pipe closed on stop), and run() fallback to a fresh subprocess when the server is unavailable` → no issues [tree 281b9f00f686] (2026-11-08T04:24:06Z)
- (audit adversary) `Read git diff M^1 M (tests forkcli.py/helpers.py): subprocess use` → clean: test-only; subprocess.run with argv lists and DEVNULL/explicit input, no shell=True, env copied from os.environ, no untrusted input [tree 2e10ced241f2] (2026-11-08T15:38:00Z)
- (audit edge) `Read git diff M^1 M; ran nice python3 plugin/tests/run.py test_cli_speed test_code test_helpers_env (shared run, OK)` → clean: fork helper and env handling covered by new test_helpers_env and test_cli_speed cases [tree 2e10ced241f2] (2026-11-08T15:38:00Z)
- (audit intent) `read merged diff (tests/forkcli.py, helpers.py, test_code.py, test_scene.py): per-class template repo copy, fork server forks one worker per call with no manager (selectors loop, SIGCHLD wakeup pipe), CodeCase uses the template and fork server, Gallery reads its own scratch repo; test_profile unaffected; test_helpers_env and test_cli_speed pass (cached green)` → no issues [tree 5c36e2e359fd] (2026-11-08T17:57:46Z)
- (audit edge) `forkcli: worker closes the server's connections, wakeup fd and handlers before running and os._exit(1) on any failure so it never re-enters the loop; a client closing early kills its call (read sees EOF); fork EAGAIN drops the connection so the client fails that call; reap handles ChildProcessError and a client gone first; fresh vs forked stdin matches (no input reads /dev/null)` → no issues [tree 5c36e2e359fd] (2026-11-08T17:57:46Z)
- (audit adversary) `test-only infrastructure, no shipped code path; the fork server's socket lives in the test process's own folder and dies with it; nothing network-facing or user-input driven` → held, no issues [tree 5c36e2e359fd] (2026-11-08T17:57:46Z)
- (ac 1) `python3 plugin/tests/run.py test_helpers_env` → exit 0 · Ran 4 tests in 1.9s (1 jobs, 16 at a time; slowest: ScratchRepoCost 0s; cpu 1.7 s); 3 more green in the cache / OK [ran] [tree ade19bcf7c5e] [world 3c28630d6b] (2026-11-08T20:33:09Z)
- (ac 2) `python3 plugin/tests/run.py test_cli_speed` → exit 0 · Ran 10 tests in 5.4s (2 jobs, 16 at a time; slowest: ForkServer 3s, ImportAudit 0s; cpu 4.5 s); 4 more green in the cache / OK [ran] [tree ade19bcf7c5e] [world 3c28630d6b] (2026-11-08T20:33:09Z)
- (ac 3) `python3 plugin/tests/run.py test_code test_code_hardening test_code_fakes test_code_plan_scaffold test_code_envelope test_ctx_variant test_code_tui test_judge_home test_safety_gate test_smith_cards test_smith_early_done test_retired_models test_code_loop_break test_code_planner test_code_close_scaffold test_code_bench test_code_reason test_code_truncation test_code_write_hygiene test_code_worker test_served_context test_smith_fit test_smith_small test_ecosystem` → exit 0 · Ran 133 tests in 11.3s (74 jobs, 16 at a time; slowest: HarnessCanary.test_a_new_claude_code_version_runs_the_checks 5s, Harness.test_a_matched_fix_card_is_applied_and_the_model_fills_one_schema_slot [ran] [tree ade19bcf7c5e] [world 3c28630d6b] (2026-11-08T20:33:09Z)
- (ac 4) `python3 plugin/tests/run.py test_scene` → exit 0 · Ran 11 tests in 2.4s (2 jobs, 16 at a time; slowest: Offline 0s, Terrain 0s; cpu 2.4 s); 42 more green in the cache / OK [ran] [tree ade19bcf7c5e] [world 3c28630d6b] (2026-11-08T20:33:09Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree ade19bcf7c5e] [world 3c28630d6b] (2026-11-08T20:33:09Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9a5a6a566)` → as recorded before the merge, after lane tip 9a5a6a566 [tree ade19bcf7c5e] (2026-11-08T20:33:09Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9a5a6a566)` → as recorded before the merge, after lane tip 9a5a6a566 [tree ade19bcf7c5e] (2026-11-08T20:33:09Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9a5a6a566)` → as recorded before the merge, after lane tip 9a5a6a566 [tree ade19bcf7c5e] (2026-11-08T20:33:09Z)
## Log
- 2026-11-07T17:32:53Z created
- 2026-11-07T17:46:29Z planned: it has criteria and steps
- 2026-11-07T17:46:36Z set approved=True
- 2026-11-07T17:46:45Z focused
- 2026-11-07T17:46:45Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-07T23:22:29Z merged worktree-agent-a52559104f8eda1ea in merge train
- 2026-11-08T00:57:32Z verified: the full suite is green on 4d3cb0cb2, which contains defcd3f39
- 2026-11-08T17:57:46Z close-prep: re-audited intent+edge+adversary on the merged diff
- 2026-11-08T20:33:22Z done
- 2026-11-08T20:33:34Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a52559104f8eda1ea
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3297 [PERFORMANCE L, done, 4 steps] PERF part 1: one slot pool for every test run on the machine, a fork server for the tests' fm calls, a perf bench, and a builder ce…
- T-3663 [PERFORMANCE M, dropped, 4 steps] Test classes start from a pre-imported fork server: run.py spawns a fresh python per…
- T-3572 [PERFORMANCE M, done, 4 steps] A new test engine (user 2026-11-06): the suite has ~7,000 call sites that spawn the… — lesson: Check that forked or daemonised work…
- decision 2026-11-05: T-3140's test cache is not merged now: the branch (c5970e7a) is kept and the task blocked; the speed goes after the slowest classes instead (T-3166 …
- similar finished tasks took 4–4 steps
## Close fields
CHANGELOG: the test suite uses less CPU: seeded test classes copy a ready-made git repo, fm code runs in tests go through the fork server, and the fork server no longer spawns a manager process per call, cutting a profiled 823-test sample by about 13% (T-3678)
TITLE: Tests: seeded template repo, fork-server routing, no manager fork (T-3678)
LESSON: Compare before and after in alternating runs (ABAB) on a shared busy machine, because one run's CPU swung by tens of seconds with load.
NUMBERS: CPU-s of the 1-in-8 test sample (823 tests, run.py -j 4, niced, cache off), ABAB, two runs each: total 528.4 / 462.8 → 392.1 / 468.1 (mean -13%); fresh python fm 73.9 / 66.9 → 2.7 / 2.9; git 52.8 / 53.0 → 42.1 / 45.8 (-17%); sampled CodeCase modules 41.8 → 32.0; test_scene 11.2 → 5.3 (the first before-run carried about 22 CPU-s of slot polling under load)
DOCS: none: test support only; no README, MASTER.md or docs/ file changed
## Measurements
CPU-s of the 1-in-8 test sample (823 tests, run.py -j 4, niced, cache off), ABAB, two runs each: total 528.4 / 462.8 → 392.1 / 468.1 (mean -13%); fresh python fm 73.9 / 66.9 → 2.7 / 2.9; git 52.8 / 53.0 → 42.1 / 45.8 (-17%); sampled CodeCase modules 41.8 → 32.0; test_scene 11.2 → 5.3 (the first before-run carried about 22 CPU-s of slot polling under load)
## Lessons
- Compare before and after in alternating runs (ABAB) on a shared busy machine, because one run's CPU swung by tens of seconds with load.
## Plan gaps
- failed first: step 4 Route fresh fm runs through the fork server: CodeCase.code, HarnessCanary.canary and test_code's on…
## Files touched
- .fm-scratch/prof/prof.py
- .fm-scratch/scan_setup.py
- .fm-scratch/prof/runsample.py
- .fm-scratch/ab/ab.py
- .fm-scratch/draft_serve.py
- plugin/tests/test_helpers_env.py
- plugin/tests/test_cli_speed.py
- plugin/tests/test_code.py
- plugin/tests/test_scene.py
- plugin/tests/helpers.py
- plugin/tests/test_ecosystem.py
- plugin/tests/forkcli.py
- .fm-scratch/ab/cmp.py
- docs/board.md
- plugin/hooks/hooks.json
- plugin/lib/fmboard.py
- plugin/lib/fmprofile.py
- plugin/lib/sampo/board.py
- plugin/lib/sampo/doors.py
- plugin/lib/sampo/louhi.py
- plugin/lib/sampo/map.py
- plugin/lib/sampo/mcp.py
- plugin/lib/sampo/steer.py
- plugin/tests/fixtures/live/snap-1.json
- plugin/tests/fixtures/live/snap-2.json
- plugin/tests/fixtures/live/snap-3.json
- plugin/tests/fixtures/live/snap-4.json
- plugin/tests/fixtures/live/snap-5.json
- plugin/tests/test_affected_symbols.py
- plugin/tests/test_exam_smith_findings.py
