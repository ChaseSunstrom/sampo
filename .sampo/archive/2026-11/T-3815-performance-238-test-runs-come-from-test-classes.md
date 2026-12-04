---
id: T-3815
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T03:41:13Z
updated: 2026-11-08T20:48:16Z
builder_model: haiku
base: 3c8735ffb093d7e415296e679605b8148711e5fe
base_tree: 2e10ced241f29d76ad08fe0d22c8f9892dfe82dd
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-08T13:06:24Z
plan0_scope: []
builder_returned: 2026-11-08T13:48:15Z
lane_stop: merged 2026-11-08T16:56:31Z
lane_verified: 1123d5413a718748a3969363e654f851d3cc6674
verified: strong
unproven: [meaning, perf-typed]
---
# PERFORMANCE: 238 test runs come from test classes that inherit another class's test_…
## Raw request
> PERFORMANCE: 238 test runs come from test classes that inherit another class's test_ methods, so each runs again under the subclass (an AST scan, 2026-11-08): test_long MissionEightFaults(Long) and DoorFault(Long) 43 each, test_doctor PermissionMode(Checks) 36 (only wanted Checks' setUp and write: fixed in T-3814), test_ledger_chain Cap(Chain) 32, test_task_ergonomics SplitVerify(TaskErgonomics) 15, test_incident, test_reaper, test_showpieces, test_mint, test_docsdrift, test_exam, test_moons_scale, test_graph, test_lanes. Keep the deliberate variants (a fault or no-/proc rerun of the same tests: mark them, e.g. a RERUNS_BASE = True attribute), move shared helpers into a test-less base for the rest, and add a lint test that fails on an unmarked inherited-test class. Scan: /tmp/claude-1000/-home-~--claude-foreman/46d2c60e-5e7f-5a7c-8611-d13c130ac8c2/scratchpad/dup_tests.py
## Interpretation
Reading 1 (taken): each test runs once unless rerunning it under a different fixture is the point: a subclass that only wants another class's setUp or helpers takes them from a test-free base, a deliberate rerun says 'reruns:' in its docstring, and a hygiene test keeps new ones from creeping back.
Reading 2 (ruled out): delete the inheriting classes. Ruled out because some reruns are the test (test_long's fault classes run the same cases under an injected fault), and deleting them loses that coverage.
## Assumptions (confidence)
## Acceptance criteria
- [x] test_suite_hygiene fails when a test class inherits another module-local test class's test_ methods, unless its docstring says why with a 'reruns:' line (a different fixture on purpose) — verify with `nice -n 10 python3 plugin/tests/run.py test_suite_hygiene -k inherited_test_methods`
- [x] every inheriting class either takes its helpers from a shared base with no tests (as test_doctor's _TmpDir, T-3814) or says 'reruns:' why; the unmarked reruns go from 238 to 0 and the touched modules pass — verify with `nice -n 10 python3 plugin/tests/run.py test_suite_hygiene test_ledger_chain test_task_ergonomics test_incident test_reaper`
- [x] the suite's test-run count before and after is recorded (run.py's Ran N over the touched modules) — verify with `true`
## Non-goals
## Approach (options → choice → why)
A complete version has: an AST scan in test_suite_hygiene naming each class that inherits module-local test_ methods without a 'reruns:' line; every one of today's 238 reruns either split into a test-free base or marked; Ran N before and after.
1) do less: mark them all 'reruns:'. Fails if: any rerun only wanted setUp (the 36 PermissionMode-style ones): the CPU stays.
2) a run.py loader filter that skips inherited test_ methods. Fails if: a rerun is deliberate: it hides the variant and changes what unittest means in this suite.
3) mixins everywhere, rewriting each module's class layout. Fails if: the diff must stay reviewable: 15 modules rewritten for the same result as 4.
4) use what exists: test_suite_hygiene's AST scans, T-3814's _TmpDir pattern for the split; per class, split when the subclass only needs setUp/fixtures, mark 'reruns:' when it changes the environment on purpose. Likely outcome: most of the 238 go (Cap, SplitVerify, PermissionMode-style), test_long's fault classes stay marked. Fails if: a split base changes test order dependencies (run the touched modules).
Choice 4 (85%): the pattern is proven by T-3814 and the scan reuses the hygiene module's walker.
## Risks and rollback
## Execution prompt
## Steps
1. [x] write the hygiene test (AST scan of plugin/tests, red on today's 238)
2. [x] per inheriting class: split the helpers into a test-free base, or mark 'reruns:' with the reason when rerunning under another fixture is the point (test_long's fault classes likely are)
3. [x] run the touched modules; record Ran N before and after
## Resume here
<!-- auto -->
- 2026-11-08T13:19:24Z step 3/3: run the touched modules; record Ran N before and after
- git: worktree-agent-a4aaa287843fdcc5d; 12 uncommitted: plugin/tests/test_docsdrift.py, plugin/tests/test_exam.py, plugin/tests/test_graph.py, plugin/tests/test_incident.py, plugin/tests/test_lanes.py, plugin/tests/test_ledger_chain.py, plugin/tests/test_mint.py, plugin/tests/test_moons_scale.py, plugin/tests/test_reaper.py, plugin/tests/test_showpieces.py
- touched since last checkpoint: plugin/tests/test_docsdrift.py, plugin/tests/test_exam.py, plugin/tests/test_graph.py, plugin/tests/test_incident.py, plugin/tests/test_ledger_chain.py, plugin/tests/test_lanes.py, plugin/tests/test_suite_hygiene.py, plugin/tests/test_moons_scale.py, plugin/tests/test_mint.py, plugin/tests/test_reaper.py, plugin/tests/test_showpieces.py, plugin/tests/test_task_ergonomics.py
## Docs impact
none: test structure only; the hygiene test's docstring states the reruns: convention
## Verification evidence
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_suite_hygiene -k inherited_test_methods 2>&1 | tail -80` → ✗ exit 1 · Ran 1 tests in 33.4s (1 jobs, 16 at a time; slowest: SuiteHygiene 6s; cpu 6.0 s) / FAILED (1 classes: test_suite_hygiene.SuiteHygiene) [ran] [tree 434f6ee41201] [world 3c28630d6b] (2026-11-08T13:07:31Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_suite_hygiene -k inherited_test_methods` → red as expected (exit 1) · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: SuiteHygiene 2s; cpu 2.2 s) / FAILED (1 classes: test_suite_hygiene.SuiteHygiene) [ran] [tree 3c3b1c30e4ea] [world 3c28630d6b] (2026-11-08T13:09:10Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_suite_hygiene -k inherited_test_methods 2>&1 | grep -E "^\+ |^- |^ '|^Ran|^OK|FAIL|Error" | head -60` → ✗ exit 1 · Ran 1 tests in 2.4s (1 jobs, 16 at a time; slowest: SuiteHygiene 2s; cpu 2.3 s) / FAILED (1 classes: test_suite_hygiene.SuiteHygiene) [ran] [tree 15b64eee1b6b] [world 3c28630d6b] (2026-11-08T13:10:15Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_suite_hygiene -k inherited_test_methods 2>&1 | grep -E "^\+ |^- |^ '|^Ran|^OK|FAIL|Error" | head -40` → exit 0 · Ran 1 tests in 116.0s (1 jobs, 16 at a time; slowest: SuiteHygiene 3s; cpu 3.8 s) / OK [ran] [tree 4f8a801a8053] [world 3c28630d6b] (2026-11-08T13:12:57Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_suite_hygiene -k inherited_test_methods 2>&1 | grep -E "^\+ |^- |^ '|^Ran|^OK|FAIL|Error" | head -40` → exit 0 · Ran 1 tests in 116.0s (1 jobs, 16 at a time; slowest: SuiteHygiene 3s; cpu 3.8 s) / OK [ran] [tree 4f8a801a8053] [world 3c28630d6b] (2026-11-08T13:12:57Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_suite_hygiene -k inherited_test_methods` → exit 0 · (no output) [ran] [tree 4f8a801a8053] [world 3c28630d6b] (2026-11-08T13:40:29Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_suite_hygiene -k inherited_test_methods` → exit 0 · (no output) [ran] [tree 4f8a801a8053] [world 3c28630d6b] (2026-11-08T13:40:29Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_suite_hygiene -k inherited_test_methods` → exit 0 · Ran 1 tests in 62.2s (1 jobs, 16 at a time; slowest: SuiteHygiene 3s; cpu 3.8 s) / OK [ran] [tree 4f8a801a8053] [world 3c28630d6b] (2026-11-08T13:43:37Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_suite_hygiene test_ledger_chain test_task_ergonomics test_incident test_reaper test_docsdrift test_exam test_graph test_lanes test_long test_mint test_moons_scale test_showpieces` → exit 0 · Ran 468 tests in 269.3s (372 jobs, 16 at a time; slowest: ExamGen.test_exists_parts_and_trigger_scenarios_render_check_and_grade 33s, LeanKindGateGuardAllow 31s, LeanKindGateHookDelay 30s; cpu 549.3 s [ran] [tree 4f8a801a8053] [world 3c28630d6b] (2026-11-08T13:45:00Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_board_verbs test_cli test_core test_diff_gates test_docsdrift test_doctor test_ecosystem test_exam test_graph test_headroom test_hooks test_incident test_lanes test_ledger_chain test_left_out test_mint test_models test_moons_scale test_perf_bench test_prove test_reaper test_redefinitions test_rename_aliases test_rename_scan test_robustness test_run test_sandbox test_scout test_showpieces test_suite_hygiene test_task_ergonomics test_unattended && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 182 tests across 6 files. [27.02s] [ran] [tree 4f8a801a8053] [world 3c28630d6b] (2026-11-08T13:47:57Z)
- (audit intent) `read ef28d3218: test_suite_hygiene.inherited_tests (AST, module-local bases, reruns: docstring, None-assigned and locals().update hidden tests) and the base splits in 12 test files` → pass: inherited reruns go (770 to 689 cases in the touched modules, every removed id a duplicate by id diff) and a lint keeps new ones out [tree 2e10ced241f2] (2026-11-08T13:49:00Z)
- (audit edge) `edges: cross-module bases are not seen (stated in the docstring); a class nulling tests via locals().update counts as hiding them; a test-free base shares freely; the 238 first count included classes that already nulled their base's tests, hence 81 removed` → pass [tree 2e10ced241f2] (2026-11-08T13:49:00Z)
- (audit intent) `Re-read merged diff 1123d541: test_suite_hygiene.inherited_tests (ast.parse of test sources, module-local bases only) plus its test with six synthetic cases, and the base splits in 12 test modules (e.g. test_graph _BlastPlan shared by BlastInPlan/BlastReach); ran test_suite_hygiene (OK)` → no issues: reruns of inherited tests removed (770 to 689 cases in the touched modules per the brief) and an unmarked rerun now fails the hygiene test [tree 5c36e2e359fd] (2026-11-08T17:57:32Z)
- (audit adversary) `Flagged security-sensitive by keyword only: checked the diff for exec/eval/subprocess/shell/network use; the hygiene helper only ast.parse()s file text (no import, no exec), globs under the tests dir HERE, and 'locals().update' is matched as text; test edits only reshape class bases` → no issues: nothing executes untrusted input and no guard or secret path is touched [tree 5c36e2e359fd] (2026-11-08T17:57:33Z)
- (audit edge) `Checked helper edges: cross-module bases unseen (documented in docstring), a base cycle bounded by the seen tuple, None-assigned and locals().update-hidden tests counted as hidden, test-free base shares freely, nested mixed bases; base-split classes keep their own tests (spot-read test_graph, test_lanes)` → no issues [tree 5c36e2e359fd] (2026-11-08T17:57:33Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_suite_hygiene -k inherited_test_methods` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: SuiteHygiene 2s; cpu 1.9 s) / OK [ran] [tree 436456281b9b] [world 3c28630d6b] (2026-11-08T20:48:02Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_suite_hygiene test_ledger_chain test_task_ergonomics test_incident test_reaper` → exit 0 · Ran 47 tests in 11.4s (14 jobs, 16 at a time; slowest: TimeoutWithoutProc 8s, TaskErgonomics 3s, UndefinedNames 2s; cpu 15.0 s); 55 more green in the cache / OK [ran] [tree 436456281b9b] [world 3c28630d6b] (2026-11-08T20:48:02Z)
- (ac 3) `true` → exit 0 · (no output) [ran] [tree 436456281b9b] [world 3c28630d6b] (2026-11-08T20:48:02Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ef28d3218)` → as recorded before the merge, after lane tip ef28d3218 [tree 436456281b9b] (2026-11-08T20:48:02Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ef28d3218)` → as recorded before the merge, after lane tip ef28d3218 [tree 436456281b9b] (2026-11-08T20:48:02Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ef28d3218)` → as recorded before the merge, after lane tip ef28d3218 [tree 436456281b9b] (2026-11-08T20:48:02Z)
## Log
- 2026-11-08T03:41:13Z created
- 2026-11-08T04:31:49Z planned: it has criteria and steps
- 2026-11-08T13:06:13Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3815.builder.md
- 2026-11-08T13:06:24Z focused
- 2026-11-08T13:06:24Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-08T16:56:31Z merged worktree-agent-a4aaa287843fdcc5d in merge train
- 2026-11-08T17:02:16Z verified: the full suite is green on 8cd5af0a9, which contains 1123d5413
- 2026-11-08T17:57:33Z close-prep: re-recorded intent, adversary, edge audits after merge; Docs impact already set
- 2026-11-08T20:48:08Z done
- 2026-11-08T20:48:16Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a4aaa287843fdcc5d
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research crest-shots: Taken 2026-11-05 after the merge, with mods/foreman-ui/tools/shot.py: Claude Code 2.1.318 in a tmux harness with the merged mod, in a scratch folde…
- T-2964 [FIX M, done, 2 steps] Fix the cold review of the shipped site (/tmp/claude-1000/-home-~--claude-foreman/46d2c60e-5e7f-5a7c-8611-d13c130ac8c2/scratchpad/shipr…
- T-2746 [FEATURE M, done, 3 steps] sampo migrate: move ~/.claude/foreman and its siblings (foreman.draft, foreman.evolve, foreman.lanes) to ~/.claude/sampo once, leave sy…
- decision 2026-11-03: SAMPO_X moves into FOREMAN_X when sampo.core loads and leaves the environment (SAMPO wins); FOREMAN_X is not copied back to SAMPO_X
- similar finished tasks took 2–3 steps
## Close fields
CHANGELOG: Inherited test classes no longer rerun their base's tests, and a hygiene test fails on an unmarked rerun (T-3815).
TITLE: Inherited test classes stop rerunning their base's tests (T-3815)
DOCS: none: test structure only; the hygiene test's docstring states the reruns: convention
LESSON: A test class that inherits another class's test methods reruns them; move shared fixtures into a test-free base and mark deliberate reruns, so a lint can enforce it.
NUMBERS: test cases in the 12 touched modules: 770 → 689 (loader count, removed ids checked as duplicates)
## Measurements
test cases in the 12 touched modules: 770 → 689 (loader count, removed ids checked as duplicates)
## Lessons
- A test class that inherits another class's test methods reruns them; move shared fixtures into a test-free base and mark deliberate reruns, so a lint can enforce it.
## Files touched
- plugin/tests/test_suite_hygiene.py
- plugin/tests/test_docsdrift.py
- plugin/tests/test_exam.py
- plugin/tests/test_graph.py
- plugin/tests/test_incident.py
- plugin/tests/test_ledger_chain.py
- plugin/tests/test_lanes.py
- plugin/tests/test_moons_scale.py
- plugin/tests/test_mint.py
- plugin/tests/test_reaper.py
- plugin/tests/test_showpieces.py
- plugin/tests/test_task_ergonomics.py
- .fm-scratch/count_tests.py
- .fm-scratch/list_ids.py
- plugin/lib/fmbenchswe.py
- plugin/lib/fmdockershim.py
- plugin/lib/sampo/bench.py
- plugin/lib/sampo/bench_swe.py
- plugin/lib/sampo/dockershim.py
- plugin/tests/test_bench_swe.py
