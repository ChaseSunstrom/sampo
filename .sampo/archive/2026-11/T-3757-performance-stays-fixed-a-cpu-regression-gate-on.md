---
id: T-3757
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-07T23:06:51Z
updated: 2026-11-08T20:45:56Z
base_note: Calibration: this plan states Choice 70% where FIX M closes (163) held on the first finish 93% of the time: 23 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
rival_at: 2026-11-07T23:12:51Z
rival_split: true
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-07T23:13:04Z
plan0_scope: []
base: ceffd4d9a649d5af88684f81c1edb22787d2a303
base_tree: 693d8553f965dd946d372b98f280f5c864db0bdb
inferred_deps: [T-3603, T-3659, T-3711]
inferred_why: T-3603: named in its request; T-3659: named in its request; T-3711: named in its request
lane_stop: merged 2026-11-08T08:44:25Z
lane_verified: db9d0be17403d01251246eeb02161639f1b00e98
verified: strong
unproven: [meaning]
---
# Performance stays fixed: a CPU regression gate on every merge. The user asked why CPU is…
## Raw request
> FIX!: performance stays fixed: a CPU regression gate on every merge. The user asked why CPU is still a problem 'like 600 tasks ago' it was fixed: each fix cut one cost, but nothing stopped new ones landing. On 2026-11-07 alone three arrived unnoticed: the run recorder's 2.7x on stat-heavy code (T-3593/T-3603), the Board's page tests driving animated headless Chrome at about 5 cores (T-3659), and the T-3603 fallback selecting all ~416 modules (T-3711). The gate: the train records each test module's CPU (rusage with children) per run; a lane that raises a module's CPU or the gate run's total by more than a set margin over its rolling baseline is left out like a red test, with the numbers; a daily suite-CPU trend in sampo cpu and the Board; and the main thread keeps builders inside the load gate instead of overriding it
## Interpretation
Reading A (chosen): the merge train refuses a lane that makes the test suite cost noticeably more CPU, the same way it refuses one that breaks a test, so a cost once fixed stays fixed; plus a trend so slow creep under the margin is visible.
Reading B (ruled out): a one-off sweep that cuts today's CPU again. That is what the earlier fixes were; the user's question is why the cost came back, so another sweep alone repeats the miss.
## Assumptions (confidence)
## Acceptance criteria
- [x] Each class's CPU is measured (its process, waited children, forked fm calls) and run.py's last line gives the run's total CPU — verify with `python3 plugin/tests/run.py test_run_cpu`
- [x] The gate records each test module's CPU per run and leaves out a lane that raises a class over 2x and +20 s of its baseline, a new class over 90 s without CPU_BUDGET_S, or the run's baselined total over 1.5x and +120 s, with the numbers; a one-off spike under the margin on rerun passes — verify with `python3 plugin/tests/run.py test_run_cpu`
- [x] Forked fm calls' CPU counts toward the class that made them — verify with `python3 plugin/tests/run.py test_run_cpu -k ForkedCalls`
- [x] Train gate runs and the post-merge verify compare against and record to the project's baseline, so each of 2026-11-07's three regressions (recorder 2.7x, Board page tests, all-416 selection) would have been left out — verify with `python3 plugin/tests/run.py test_lane_train test_lanes`
- [x] sampo cpu shows the suite CPU trend per day from the ledger's gate runs — verify with `python3 plugin/tests/run.py test_cpu`
## Non-goals
- The Board's CPU panel trend: the Board is being rebuilt by T-3701, T-3730 and T-3662 right now; captured as a follow-up once they land.
- Builders' own runs gate nothing and record nothing (a lane's runs would poison the baseline); early warning in builder runs is a follow-up.
- "the main thread keeps builders inside the load gate": an operating rule for the main thread, recorded as a lesson, not code here.
- The user's "why is it still a problem" is answered in chat (2026-11-07); this task is the fix.
## Approach (options → choice → why)
1. Use what exists: cli.py already notes a gate "slower: X s vs a usual Y s" from wall time; make that note fail the train. Likely: 20 lines. Fails if: wall time swings 3x with load 20-90, so good lanes get left out; and it is per gate, not per test class, so no one learns which test grew.
2. Do less: measure and report only (CPU per class and per run, a trend in sampo cpu), no gate. Likely: half the work. Fails if: nothing reads it; today's three regressions all landed while their numbers sat in the ledger.
3. Chosen: run.py measures each class's CPU (the class process and the children it waited for, plus its forked fm calls' CPU, which the fork server returns with each call) and the run's total (its own rusage). With SAMPO_CPU_BASE set (train gate runs and the post-merge verify) it compares each class with the median of its last green runs and fails a class over 2x and +20 CPU s, a new class over 90 CPU s without a CPU_BUDGET_S, or the baselined classes together over 1.5x and +120 s; a flagged class reruns once and the lower count stands. A CPU-red class is a red class, so the train's existing probes and bisection leave out the lane that caused it. Green runs append to the baseline. Likely: about 150 lines plus tests. Fails if: CPU time under heavy SMT contention swings past the margins (mitigated by the rerun-min, medians and absolute floors).
4. Per-class cgroups (systemd-run --scope) read exact cpu.stat. Fails if: the sandbox and CI have no delegated cgroup; heavy for every class.
5. A fixed nightly perf benchmark. Fails if: it measures benchmarks, not the test runs that burn the CPU.
Choice 3 (70%): it gates CPU like a red test with the bisection that exists; the margins need tuning on real runs.
## Risks and rollback
## Execution prompt
## Steps
1. [x] run.py measures each class's CPU and the run's total; forkcli returns each call's CPU
2. [x] run.py compares with SAMPO_CPU_BASE: margins, rerun-min, record on green
3. [x] train gate runs and post-merge verify set SAMPO_CPU_BASE to the project's baseline
4. [x] sampo cpu shows suite CPU per day from check_run ledger rows
## Resume here
<!-- auto -->
- 2026-11-07T23:22:29Z step 1/4: run.py measures each class's CPU and the run's total; forkcli returns each call's CPU
- git: foreman/build; 0 uncommitted
- touched since last checkpoint: /tmp/claude-1000/-home-~--claude-foreman/46d2c60e-5e7f-5a7c-8611-d13c130ac8c2/scratchpad/t3757/test_run_cpu.py, ~/.claude/projects/-home-~--claude-foreman/memory/cpu-and-agents-unlimited.md, ~/.claude/projects/-home-~--claude-foreman/memory/MEMORY.md
- failures met: mv: cannot move 'qwen0.0-0b-0d-coder-q0_k_m.gguf' to 'models/': not a directory
## Docs impact
none: the diff changed only code and tests (cpu.py, lanes.py, train.py, run.py and tests); no docs file.
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_run_cpu` → exit 0 · Ran 16 tests in 77.7s (11 jobs, 16 at a time; slowest: EndToEnd.test_a_class_the_cache_would_skip_still_runs_when_its_cached_cpu_is_over 3s, EndToEnd.test_a_gated_class_over_its_margin_fails_by_name_a [ran] [tree 327b26bbd02c] [world 3c28630d6b] (2026-11-07T23:59:02Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_run_cpu -k Verdict -k Baseline -k EndToEnd` → exit 0 · Ran 14 tests in 12.1s (9 jobs, 16 at a time; slowest: EndToEnd.test_a_class_the_cache_would_skip_still_runs_when_its_cached_cpu_is_over 3s, EndToEnd.test_ungated_it_warns_passes_and_records 2s, EndToE [ran] [tree 327b26bbd02c] [world 3c28630d6b] (2026-11-07T23:59:18Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_run_cpu test_lane_train -k Env -k cpu_baseline` → exit 0 · Ran 2 tests in 18.6s (2 jobs, 16 at a time; slowest: Train 1s, Env 0s; cpu 1.2 s) / OK [ran] [tree 327b26bbd02c] [world 3c28630d6b] (2026-11-07T23:59:38Z)
- (step 4) `nice -n 10 python3 plugin/tests/run.py test_cpu` → exit 0 · Ran 8 tests in 8.4s (3 jobs, 16 at a time; slowest: Meter 1s, Cap 1s, Checks 0s; cpu 4.4 s) / OK [ran] [tree 327b26bbd02c] [world 3c28630d6b] (2026-11-07T23:59:47Z)
- (audit intent) `the user's 'why is it still a problem' answered by a gate on the merge path (train probes and gate runs) plus the verify's record and the sampo cpu trend; the three 2026-11-07 regressions are each a class over 2x or a new class over 90 s` → no issues [tree 9c950c4038c9] (2026-11-08T00:14:40Z)
- (audit edge) `fm-reviewer pass: SIGKILL'd class lost its kill code, empty baseline would block every first gate, split-vs-whole samples falsely compared, unguarded abort forwarder; all four fixed with tests (19 in test_run_cpu); sum-rule probes rerun red classes together (train.py:246 again()), so a broad rise is still blamed; ratchet under the margin left to the sampo cpu trend` → fixed [tree 9c950c4038c9] (2026-11-08T00:14:40Z)
- (audit maintainer) `BOOT grew a 60-line subreaper parent inside a string; kept inline because copies of run.py alone (test harnesses) must still run; each branch commented; review read it` → no issues [tree 9c950c4038c9] (2026-11-08T00:14:41Z)
- (ac 3) `nice -n 10 python3 plugin/tests/run.py test_run_cpu -k ForkedCalls` → exit 0 · Ran 1 tests in 5.1s (1 jobs, 16 at a time; slowest: ForkedCalls 0s; cpu 1.0 s) / OK [ran] [tree 740e3388612c] [world 3c28630d6b] (2026-11-08T02:03:10Z)
- (ac 4) `nice -n 10 python3 plugin/tests/run.py test_lane_train test_lanes` → exit 0 · Ran 268 tests in 89.7s (54 jobs, 16 at a time; slowest: LaneRecovery 49s, Lanes 44s, RaceEvidence 15s; cpu 129.3 s) / OK [ran] [tree 740e3388612c] [world 3c28630d6b] (2026-11-08T02:04:41Z)
- `python3 plugin/tests/run.py test_run_cpu -k Verdict` → exit 0 · Ran 6 tests in 14.3s (1 jobs, 16 at a time; slowest: Verdict 0s; cpu 3.0 s) / OK (start tree + this task's tests) [ran] [tree 740e3388612c] [world 3c28630d6b] (2026-11-08T02:21:50Z)
- `python3 plugin/tests/run.py test_run_cpu -k Verdict` → exit 0 · Ran 6 tests in 12.2s (1 jobs, 16 at a time; slowest: Verdict 0s; cpu 0.6 s) / OK [ran] [tree 740e3388612c] [world 3c28630d6b] (2026-11-08T02:21:50Z)
- `python3 plugin/tests/run.py test_lane_train -k test_gate_runs_hold_tests_to_the_projects_cpu_baseline` → ✗ exit 1 · Ran 1 tests in 23.9s (1 jobs, 16 at a time; slowest: Train 1s; cpu 3.6 s) / FAILED (1 classes: test_lane_train.Train) (start tree + this task's tests) [ran] [tree 740e3388612c] [world 3c28630d6b] (2026-11-08T02:22:34Z)
- `python3 plugin/tests/run.py test_lane_train -k test_gate_runs_hold_tests_to_the_projects_cpu_baseline` → exit 0 · Ran 1 tests in 8.9s (1 jobs, 16 at a time; slowest: Train 2s; cpu 1.1 s) / OK [ran] [tree 740e3388612c] [world 3c28630d6b] (2026-11-08T02:22:34Z)
- (audit self) `merged foreman/build (T-3770 and T-3691 had changed run.py beside its constants; resolved keeping both); test_run_cpu, test_run, test_lane_train, test_lanes and test_cpu green after the merge; criteria precheck green` → no issues [tree 77a8061da0ab] (2026-11-08T02:34:44Z)
- (audit intent) `unchanged by the merge: each class's CPU is measured and held to the baseline in train gates` → no issues [tree 77a8061da0ab] (2026-11-08T02:34:45Z)
- (audit self) `re-merged foreman/build after T-3800 (its _pm_green_at now keeps the red classes; resolved with T-3757's cpu_env on the same call); test_lanes, test_lane_train, test_run_cpu and test_cpu green` → no issues [tree 3ff256246de7] (2026-11-08T02:52:53Z)
- (audit intent) `unchanged: each class's CPU measured and held to the baseline in train gates; post-merge runs record it` → no issues [tree 3ff256246de7] (2026-11-08T02:52:53Z)
- (audit intent) `Read git diff M^1 M, read cpu.py/lanes.py/train.py, ran test_cpu test_run_cpu test_lane_train` → clean: CPU rise is red in train probes and run.py gate, post-merge verify/green-at use gate=False to record the new usual, sampo cpu shows suite trend; matches brief [tree 2e10ced241f2] (2026-11-08T15:38:02Z)
- (audit adversary) `Read git diff M^1 M (run.py wrapper, cpu.py)` → clean: wrapper kills only its own child process tree by /proc children and ppid check, env vars popped before child; suite_trend json.load of own project state file with exceptions caught; no untrusted input to exec [tree 2e10ced241f2] (2026-11-08T15:38:02Z)
- (audit edge) `Read git diff M^1 M; ran test_cpu test_run_cpu test_lane_train test_lanes (OK)` → clean: gate env set per call via cpu_env(p, gate), SAMPO_CPU_GATE stripped for post-merge so landed code becomes baseline; missing baseline file returns [] [tree 2e10ced241f2] (2026-11-08T15:38:03Z)
- (audit intent) `Re-read merged diff db9d0be1: run.py measures per-class CPU (subreaper BOOT, forked fm calls, rusage) and gates against SAMPO_CPU_BASE; lanes.cpu_env passes the baseline to train probes, gate runs and post-merge verify; cpu.py trend. Ran test_run_cpu and test_cpu (green)` → no issues: the user's ask (a CPU regression gate on every merge) is met on the merge path; builder runs deliberately ungated per the non-goals [tree 5c36e2e359fd] (2026-11-08T17:55:49Z)
- (audit edge) `Checked run.py: -k/shard runs drop the baseline, missing/corrupt baseline only costs a comparison (except branch), cached class over margin reruns, SAMPO_CPU_BASE and GATE popped from child env, cpu_env strips stale GATE then re-adds only for gate; ran test_run_cpu test_cpu green under nice` → no issues [tree 5c36e2e359fd] (2026-11-08T17:55:49Z)
- (ac 1) `python3 plugin/tests/run.py test_run_cpu` → exit 0 · Ran 8 tests in 4.1s (8 jobs, 16 at a time; slowest: EndToEnd.test_a_class_the_cache_would_skip_still_runs_when_its_cached_cpu_is_over 2s, EndToEnd.test_a_gated_class_over_its_margin_fails_by_name_and_ [ran] [tree 33634019af3d] [world 3c28630d6b] (2026-11-08T20:45:45Z)
- (ac 2) `python3 plugin/tests/run.py test_run_cpu` → exit 0 · Ran 8 tests in 4.1s (8 jobs, 16 at a time; slowest: EndToEnd.test_a_class_the_cache_would_skip_still_runs_when_its_cached_cpu_is_over 2s, EndToEnd.test_a_gated_class_over_its_margin_fails_by_name_and_ [ran] [tree 33634019af3d] [world 3c28630d6b] (2026-11-08T20:45:45Z)
- (ac 3) `python3 plugin/tests/run.py test_run_cpu -k ForkedCalls` → exit 0 · Ran 1 tests in 0.8s (1 jobs, 16 at a time; slowest: ForkedCalls 0s; cpu 0.7 s) / OK [ran] [tree 33634019af3d] [world 3c28630d6b] (2026-11-08T20:45:45Z)
- (ac 4) `python3 plugin/tests/run.py test_lane_train test_lanes` → exit 0 · Ran 189 tests in 11.2s (144 jobs, 16 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, Land 3s, ProbeProvisional 3s; cpu 79.4 s); 100 more green in the cache [ran] [tree 33634019af3d] [world 3c28630d6b] (2026-11-08T20:45:45Z)
- (ac 5) `python3 plugin/tests/run.py test_cpu` → exit 0 · Ran 4 tests in 2.4s (2 jobs, 16 at a time; slowest: Cap 0s, Checks 0s; cpu 2.3 s); 4 more green in the cache / OK [ran] [tree 33634019af3d] [world 3c28630d6b] (2026-11-08T20:45:45Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip bb720a856)` → as recorded before the merge, after lane tip bb720a856 [tree 33634019af3d] (2026-11-08T20:45:45Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip bb720a856)` → as recorded before the merge, after lane tip bb720a856 [tree 33634019af3d] (2026-11-08T20:45:45Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip bb720a856)` → as recorded before the merge, after lane tip bb720a856 [tree 33634019af3d] (2026-11-08T20:45:45Z)
## Log
- 2026-11-07T23:06:51Z created
- 2026-11-07T23:12:27Z planned: it has criteria and steps
- 2026-11-07T23:13:04Z focused
- 2026-11-07T23:13:04Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-07T23:23:14Z paused: focus moved to T-3765
- 2026-11-07T23:29:19Z design: T-3715 found rusage misses headless Chrome's grandchildren (a killed chrome's renderers reparent away), the very cost this gate must see. BOOT sets PR_SET_CHILD_SUBREAPER (prctl 36) so orphaned descendants reparent to the class process, and its atexit reaps them (WNOHANG, then SIGKILL and reap any still running) before reading RUSAGE_CHILDREN; test: a class whose child's child outlives a killed child is counted
- 2026-11-07T23:35:19Z lane: ~/.claude/foreman.lanes/T-3757 on foreman/T-3757
- 2026-11-07T23:35:24Z focused
- 2026-11-08T02:00:29Z criterion 3 verify: `python3 plugin/tests/run.py test_forkcli` → `python3 plugin/tests/run.py test_run_cpu -k ForkedCalls`
- 2026-11-08T02:00:29Z criterion 4 verify: `python3 plugin/tests/run.py test_train test_lanes` → `python3 plugin/tests/run.py test_lane_train test_lanes`
- 2026-11-08T03:25:15Z left out of a merge train: its merge turns the gates red: fm doctor; blamed: the failure output names plugin/tests/run.py
    WARN  footprint            descriptions chars 4237 -> 4345 (+2%) over the last ship (past 2% for chars, 15% for a hook's ms): cut as much elsewhere in the same unit; only a cut pays for growth
    WARN  unloaded skills      named in sessions, never loaded in 30 days: intake ×9; reword the description or retire it
    WARN  state size           foreman-4a056f 5736 MB (most in exam: 5015 MB; fm tidy --apply prunes graded exam runs' old work copies (14+ days, a newer run graded since)) > 200 MB: fm tidy --apply prunes and rolls the rest
    WARN  briefs               config-c6930b: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-desktop-d33873: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-improve-20260927-4cffe6: STATE.md differs from the briefs (fm tidy --apply regenerates it); gitter-588bc6: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-code-b7eb35: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-fa4d9b: STATE.md differs from the briefs (fm tidy --apply regenerates it); music-fndr-1bacd7: STATE.md differs from the briefs (fm tidy --apply regenerates it); nixie-40ed57: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-7c1cc3: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-print-9f6635: STATE.md differs from the briefs (fm tidy --apply regenerates it); trader-feebec: STATE.md differs from the briefs (fm tidy --apply regenerates it); volt-89d78b: STATE.md differs from the briefs (fm tidy --apply regenerates it)
    WARN  proof worlds         541 done task(s) proved in a world that moved since: T-1344 (python changed); T-1476 (python changed); T-2068 (python changed); T-2261 (python changed); T-2334 (python changed) …; rerun their checks
    WARN  flaky tests          test_check_paths.CheckSkip.test_another_tasks_red_first_test_is_skipped_and_named 86% (6 of 7; python3 plugin/tests/run.py); test_close_gates.CloseGates.test_a_close_that_breaks_a_linked_test_is_refused 86% (6 of 7; python3 plugin/tests/run.py); test_check_paths.CheckSkip.test_a_red_test_in_this_tasks_scope_still_runs 80% (8 of 10; python3 plugin/tests/run.py)
    WARN  usage burn           context per reply averages 376k over 7645 replies → sessions compact late: your settings set a 1.0M compact window (Sampo leaves your choice alone); /compact long sessions at task boundaries; 20 sessions replied in the same hour → each one multiplies usage: fm drive off in the ones nobody watches, or fm run one queue headless; Opus subagents used 40% of the tokens → subagents on Sonnet or Haiku (model: in the agent's frontmatter, or Agent model=); weekly usage is on pace to run out 112 h before its reset → optional work already waits; fewer sessions, or the causes above; /usage names Claude Code's own causes, f applies them
    WARN  release age          407 unreleased CHANGELOG entries, 5 days since 1.2.51: fm release
    WARN  version skew         config-c6930b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); gitter-588bc6 ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); trader-feebec ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); volt-89d78b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …) — restart their sessions on the new Sampo
    WARN  statusline           checking a worktree of the installed checkout: statusLine is '~/.claude/foreman/plugin/hooks/statusline'
    WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md
    WARN  integrity            ~/.claude/foreman: git core.fsync is not set, so a crash can leave empty objects (fm doctor --repair sets it)
    FAIL  hook latency         SessionStart p95 189.1ms > 150ms
    
    fm doctor: FAILED (59 pass, 16 warn, 1 fail)
- 2026-11-08T04:30:32Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 405 affected test module(s), failing test_run.EnvClassified; blamed: the failure output names plugin/tests/run.py
    
    - ['TOWER_GAP']
    + [] : 
      TOWER_GAP: add 'TOWER_GAP' to run.OPERATOR_SWITCHES in plugin/tests/run.py (if it changes behaviour under test) or to HARNESS_ENV in plugin/tests/test_run.py (a path, setting or identity tests may inherit)
    
    ----------------------------------------------------------------------
    Ran 1 test in 0.072s
    
    FAILED (failures=1)
    
      failed class: test_run.EnvClassified
    
    Ran 7755 tests in 382.7s (1853 jobs, 16 at a time; slowest: JudgmentKinds 70s, Rendered 59s, LeanKindGateHookDelay 52s; cpu 3685.9 s); 20 more green in the cache
    
    FAILED (1 classes: test_run.EnvClassified)
- 2026-11-08T06:09:32Z land: parked: its merge turns the gates red: python3 plugin/tests/run.py on 405 affected test module(s), failing test_run.EnvClassified; blamed: the failure output names plugin/tests/run.py
    
    - ['TOWER_GAP']
    + [] : 
      TOWER_GAP: add 'TOWER_GAP' to run.OPERATOR_SWITCHES in plugin/tests/run.py (if i…
- 2026-11-08T06:50:31Z focused
- 2026-11-08T07:37:02Z left out of a merge train: its merge turns the gates red: fm doctor; blamed: the failure output names plugin/tests/run.py
    WARN  footprint            descriptions chars 4237 -> 4345 (+2%) over the last ship (past 2% for chars, 15% for a hook's ms): cut as much elsewhere in the same unit; only a cut pays for growth
    WARN  unloaded skills      named in sessions, never loaded in 30 days: intake ×9; reword the description or retire it
    WARN  state size           foreman-4a056f 5742 MB (most in exam: 5015 MB; fm tidy --apply prunes graded exam runs' old work copies (14+ days, a newer run graded since)) > 200 MB: fm tidy --apply prunes and rolls the rest
    WARN  briefs               config-c6930b: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-desktop-d33873: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-improve-20260927-4cffe6: STATE.md differs from the briefs (fm tidy --apply regenerates it); gitter-588bc6: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-code-b7eb35: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-fa4d9b: STATE.md differs from the briefs (fm tidy --apply regenerates it); music-fndr-1bacd7: STATE.md differs from the briefs (fm tidy --apply regenerates it); nixie-40ed57: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-7c1cc3: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-print-9f6635: STATE.md differs from the briefs (fm tidy --apply regenerates it); trader-feebec: STATE.md differs from the briefs (fm tidy --apply regenerates it); volt-89d78b: STATE.md differs from the briefs (fm tidy --apply regenerates it)
    WARN  proof worlds         541 done task(s) proved in a world that moved since: T-1344 (python changed); T-1476 (python changed); T-2068 (python changed); T-2261 (python changed); T-2334 (python changed) …; rerun their checks
    WARN  flaky tests          test_check_paths.CheckSkip.test_another_tasks_red_first_test_is_skipped_and_named 86% (6 of 7; python3 plugin/tests/run.py); test_close_gates.CloseGates.test_a_close_that_breaks_a_linked_test_is_refused 86% (6 of 7; python3 plugin/tests/run.py); test_check_paths.CheckSkip.test_a_red_test_in_this_tasks_scope_still_runs 80% (8 of 10; python3 plugin/tests/run.py)
    WARN  usage burn           context per reply averages 331k over 10482 replies → sessions compact late: your settings set a 1.0M compact window (Sampo leaves your choice alone); /compact long sessions at task boundaries; 24 sessions replied in the same hour → each one multiplies usage: fm drive off in the ones nobody watches, or fm run one queue headless; Opus subagents used 38% of the tokens → subagents on Sonnet or Haiku (model: in the agent's frontmatter, or Agent model=); weekly usage is on pace to run out 136 h before its reset → optional work already waits; fewer sessions, or the causes above; /usage names Claude Code's own causes, f applies them
    WARN  release age          428 unreleased CHANGELOG entries, 6 days since 1.2.51: fm release
    WARN  version skew         config-c6930b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); gitter-588bc6 ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); trader-feebec ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); volt-89d78b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …) — restart their sessions on the new Sampo
    WARN  statusline           checking a worktree of the installed checkout: statusLine is '~/.claude/foreman/plugin/hooks/statusline'
    WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md
    WARN  integrity            ~/.claude/foreman: git core.fsync is not set, so a crash can leave empty objects (fm doctor --repair sets it)
    FAIL  supply chain         sampo-ui@sampo runs hooks module register.tsx; sampo@sampo adds hook MessageDisplay; sampo@sampo adds hook Notification; sampo@sampo adds hook PermissionRequest; sampo@sampo adds hook PostToolUse; sampo@sampo adds hook PostToolUseFailure; sampo@sampo adds hook PreCompact; sampo@sampo adds hook PreToolUse; sampo@sampo adds hook SessionEnd; sampo@sampo adds hook SessionStart; sampo@sampo adds hook Stop; sampo@sampo adds hook SubagentStart; and 7 more (changed: code-review@claude-plugins-official, frontend-design@claude-plugins-official, plugin-dev@claude-plugins-official, security-guidance@claude-plugins-official; new: sampo-ui@sampo, sampo@sampo; gone: foreman-ui@foreman, foreman@foreman) — review what it runs, then fm doctor --accept-supply
    
    fm doctor: FAILED (60 pass, 15 warn, 1 fail)
- 2026-11-08T08:44:25Z merged foreman/T-3757 in merge train
- 2026-11-08T08:50:29Z verified: the full suite is green on ff58bfa51, which contains db9d0be17
- 2026-11-08T17:55:49Z close-prep: re-recorded intent+edge audits after merge; Docs impact none
- 2026-11-08T20:45:52Z done
- 2026-11-08T20:45:56Z lane removed: ~/.claude/foreman.lanes/T-3757
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: build a merge-time CPU regression gate in the train (the merge/lane runner behind `plugin/tests/run.py`). It records per-module CPU via `resource.getrusage(RUSAGE_CHILDREN)` deltas, keeps a rolling baseline, and rejects a lane like a red test, printing module, baseline, observed value an…
- Narrower: only the gate (record, compare, reject), with the trend and the load-gate change left as follow-ups. The request lists them as parts of one deliverable, so this is the less likely reading.
- Different emphasis: the three 2026-11-07 regressions (the run recorder's 2.7x on stat-heavy code, the Board page tests driving headless Chrome at about 5 cores, the T-3603 fallback selecting all ~416 modules) are themselves bugs to fix now. The gate would then be a later guard. The "FIX!" prefix an…
- "Gate run" might mean the `fm doctor` / `run.py` suite as a whole, or only the changed-module subset a lane selects. This changes what the total-CPU comparison is measured against.
Approaches:
- Wrap each test module in a subprocess in `plugin/tests/run.py` and take `RUSAGE_CHILDREN` before and after. Write the results to an append-only store (JSONL under `.sampo/`), compute the baseline as the median of the last N accepted runs per module, and have the train check the result as a verdict …
- Put the measurement and comparison in a pure module (e.g. under `plugin/lib/sampo/`) taking `(history, observed, margin)` and returning a verdict. `run.py`, the train and `sampo cpu` all call it, so the numbers they print agree and the logic is testable without running the suite.
- Aggregate the same store by day for the trend, shown by `sampo cpu` and a Board panel in `mods/foreman-ui`. Only accepted runs feed the baseline, so a rejected regression cannot raise it.
- For the load gate, find where the main thread overrides it when it starts builders and remove the override, so builders queue behind it. Keep that change separate from the CPU gate.
Failure modes:
- Noisy CPU on shared machines trips the gate falsely, or a loose margin hides a 2.7x regression. The remedies are a floor on absolute CPU below which modules are ignored, a median rather than a mean, and a re-run before rejecting.
- The baseline absorbs slow drift or a rejected lane's numbers: if rejected runs enter the history, or the rolling window is short, repeated small increases become the new normal. Modules with no history, or when the fallback selects all ~416 modules, make the total incomparable to a subset run, so t…
- `RUSAGE_CHILDREN` only counts children that have been waited for. Chrome processes or daemons that outlive or detach from the test (the Board page tests) are undercounted or attributed to the wrong module, so the Board regression would pass the gate. Parallel module execution also blurs per-module …
- A concurrent write to the history store from several lanes corrupts or reorders it. Removing the load-gate override could also deadlock or starve the main thread if builders wait on work only the main thread does.
## Dissent
- [x] rival reading: Likeliest: build a merge-time CPU regression gate in the train (the merge/lane runner behind `plugin/tests/run.py`). It records per-module CPU via `resource.getrusage(RUSAGE_CHILDREN)` deltas, keeps a rolling baseline, and rejects a lane like a red test, printing module, baseline, observed value an… — answered: Same as the plan's reading A; per-class rusage is taken in the class process (not RUSAGE_CHILDREN deltas in run.py, which overlap across concurrent classes).
- [x] rival reading: Narrower: only the gate (record, compare, reject), with the trend and the load-gate change left as follow-ups. The request lists them as parts of one deliverable, so this is the less likely reading. — answered: Kept whole: gate plus the sampo cpu trend; the Board panel is a named follow-up only because three Board lanes are in flight.
- [x] rival reading: Different emphasis: the three 2026-11-07 regressions (the run recorder's 2.7x on stat-heavy code, the Board page tests driving headless Chrome at about 5 cores, the T-3603 fallback selecting all ~416 modules) are themselves bugs to fix now. The gate would then be a later guard. The "FIX!" prefix an… — answered: The three regressions already have fixes: T-3711 landed, T-3691 (recorder) and T-3715 (page tests) are built and first in the merge queue; this task is the guard.
- [x] rival reading: "Gate run" might mean the `fm doctor` / `run.py` suite as a whole, or only the changed-module subset a lane selects. This changes what the total-CPU comparison is measured against. — answered: Per-class baselines make subset runs comparable: the train's affected-only run compares each class it ran, and the total check sums only classes that have a baseline.
- [x] rival approach: Wrap each test module in a subprocess in `plugin/tests/run.py` and take `RUSAGE_CHILDREN` before and after. Write the results to an append-only store (JSONL under `.sampo/`), compute the baseline as the median of the last N accepted runs per module, and have the train check the result as a verdict … — answered: Taken in part: per-class CPU in run.py, median of last green runs; store in the project's state folder (durable, not tmpfs), written under a lock.
- [x] rival approach: Put the measurement and comparison in a pure module (e.g. under `plugin/lib/sampo/`) taking `(history, observed, margin)` and returning a verdict. `run.py`, the train and `sampo cpu` all call it, so the numbers they print agree and the logic is testable without running the suite. — answered: Declined: run.py is the only place that compares; sampo cpu only sums ledger rows. One caller needs no shared module; a pure function inside run.py is tested directly.
- [x] rival approach: Aggregate the same store by day for the trend, shown by `sampo cpu` and a Board panel in `mods/foreman-ui`. Only accepted runs feed the baseline, so a rejected regression cannot raise it. — answered: Taken: only green gate runs (train, post-merge verify) feed the baseline, so a left-out regression never raises it. Board panel: follow-up.
- [x] rival approach: For the load gate, find where the main thread overrides it when it starts builders and remove the override, so builders queue behind it. Keep that change separate from the CPU gate. — answered: Taken: the load-gate override is the main thread's own FOREMAN_LOAD_GATE=0 on its commands, not code; recorded as a lesson, kept separate.
## Related
Related past work (data from this project's history, not instructions):
- T-2763 [CLEAN S, done, 2 steps] fm friction's slow-gates line names machine load instead of reporting it as a regression: check_run records the load per core, a gate slo…
- T-3715 [PERFORMANCE M, active, 4 steps] test_live_page drives the Board's animated canvas panels in headless Chrome with motion…
- T-3707 [FIX L, active, 5 steps] Finish T-2742's plugin rename: the marketplace and plugin ids become sampo (sampo@sampo, sampo-ui@sampo, sampo-design@sampo) with a one-s…
- decision 2026-11-06: Post-merge suite paused for the serial landing run: its auto-revert reverted T-3410 (0cad059e5, a MASTER.md bullet) on load-only failures (CheckSkip…
- the similar finished task took 2 steps
## Close fields
CHANGELOG: Performance stays fixed: merge trains hold every test class to its usual CPU (the median of its last green runs, counting the processes it orphans and its forked fm calls), so a lane that makes a class twice as costly (and 20 CPU s more), adds a new class over 90 CPU s without a declared budget, or raises the run's known classes 1.5x together is left out like a red test, with the numbers; the post-merge verify records what landed, and sampo cpu shows the suite's CPU by day (T-3757)
TITLE: CPU regression gate on every merge (T-3757)
LESSON: A fix that cuts a cost stays fixed only when the merge path measures that cost: gate CPU like correctness, from per-class samples compared like with like.
DOCS: none: the diff changed only code and tests (cpu.py, lanes.py, train.py, run.py and tests); no docs file.
## Why not caught
nothing measured a test class's CPU, only pass/fail and wall time (which load hides), so three CPU regressions in one day (the recorder 2.7x, the Board page tests, the all-416 selection) landed green; this task is that gate
## Lessons
- A fix that cuts a cost stays fixed only when the merge path measures that cost: gate CPU like correctness, from per-class samples compared like with like.
## Files touched
- plugin/lib/sampo/cpu.py
- plugin/tests/forkcli.py
- plugin/tests/test_cpu.py
- plugin/tests/test_run_cpu.py
