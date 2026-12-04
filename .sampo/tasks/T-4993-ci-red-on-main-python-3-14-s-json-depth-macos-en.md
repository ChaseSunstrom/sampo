---
id: T-4993
type: FIX
tier: M
status: blocked
priority: normal
scope: [.github/workflows/test.yml]
depends_on: []
source: user
created: 2026-11-18T19:40:10Z
updated: 2026-11-27T04:38:13Z
predict_minutes: 68
predict_attempts: 1
plan0_at: 2026-11-18T19:43:33Z
plan0_scope: []
plan_verify: [python3 -c "import yaml; yaml.safe_load(open('.github/workflows/test.yml'))"]
builder_model: haiku
base: de0a3815c8515c51b256f1829d7af30297a722ce
base_tree: 6c96c74b796a6b3cf6ba4a36273e9708e9ea1da9
paused_tree: 6c96c74b796a6b3cf6ba4a36273e9708e9ea1da9
---
# CI red on main: Python 3.14's json depth, macOS env and process times, slow-runner budgets
## Raw request
> CI red on main: Python 3.14's json depth, macOS env and process times, slow-runner budgets
## Interpretation
Reading 1 (chosen): CI's tests workflow is red on main for two runs (f16857a20, 6f572a57d) with the same seven tests on three platforms; each is a real platform difference (Python 3.14 bounds recursion by the C stack, so json reads 100,000 levels on a big-stack runner; macOS has no /proc and adds __CF_USER_TEXT_ENCODING to every exec; hosted runners are 2-3x slower CPU) and gets fixed at its cause, code where the product is wrong (callcards depth, editverdict start time), the test where only the fixture is (same-process slot holder, OS-added env name, CPU budgets unscaled). Reading 2 (ruled out): skip or retry the failing tests on CI; it hides a real crash (a deep reply crashes callcards on 3.14) and a real macOS bug (a reused pid holds an edit batch forever).
## Assumptions (confidence)
## Acceptance criteria
- [ ] every test CI failed on 6f572a57d passes here and its cause is fixed for that platform — verify with `cd plugin/tests && python3 -m unittest test_callcards.ModelStep test_editverdict.Ledger test_slot_priority test_guard_script_scale test_guard_exec_vectors.ScriptCache test_fast_equiv.Installer`
## Non-goals
## Approach (options → choice → why)
1) use what exists: helpers.cpu_scale (T-4758) for the two guard CPU budgets, core.ps_start for macOS start times, a thread with a big stack to reproduce 3.14's deep parse on any box; likely outcome: each fix small and local, CI green. 2) do less: mark the seven tests skip on macOS/3.14; fails if: the callcards crash and the macOS pid-reuse bug ship unfixed and the skip hides the next regression. 3) bound the interpreter instead: sys.setrecursionlimit / threading.stack_size around json.loads; fails if: 3.14 ignores the recursion limit for C code and a smaller stack only moves the cliff, and the encoder still overflows later. 4) retry flaky tests in CI; fails if: deterministic failures (env name, json depth) never pass. Choice 1 (90%): fixes causes with helpers the repo already has; the product bugs get code fixes and red tests first.
## Risks and rollback
## Execution prompt
## Steps
1. [x] callcards: bound a model answer's nesting depth in code, not by the interpreter's recursion limit (3.14)
2. [x] guard script budgets scale by cpu_scale on a slow runner
3. [x] macOS: editverdict start time, slot priority order, installer env
4. [x] ship and watch CI green
## Resume here
<!-- auto -->
- 2026-11-19T06:26:38Z step 4/4: ship and watch CI green
- git: foreman/build; 0 uncommitted
- touched since last checkpoint: /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/new_busfsync.sh, /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/lastfails.py, /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/plan.py, /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/whocargo.sh, ../foreman.lanes/T-4951/plugin/lib/sampo/hooks.py, ../foreman.lanes/T-4951/plugin/tests/test_hooks.py, /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/fix4951.sh, /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/fix3935.sh, /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/classfails.py, /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/whoenv.sh, /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/wholanes.sh, /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/mergetrunk.sh, ../foreman.lanes/T-4935/plugin/tests/test_run.py, ../foreman.lanes/T-4947/plugin/tests/run.py, ../foreman.lanes/T-4914/plugin/skills/playbooks/references/context/write-plainly.md
- failures met: bash: disk.sh: no such file or directory; agent-0 [worktree-agent-0]: t-0 active ci failed on main: run 0; bash: st0.sh: no such file or directory
## Docs impact
docs/map/files-lib-5.md: fmeditverdict says the start time comes from ps where there is no /proc. callcards' JSON_DEPTH is internal to the model step and its fmcallcards entry is at the 2000-character line cap, so no line there; the tests' docstrings carry the platform reasons.
## Verification evidence
- (step 1) `cd plugin/tests && python3 -m unittest test_callcards` → exit 0 · Ran 112 tests in 15.255s / OK [ran] [tree dde34bb5615d] [world c30dcdb9a4] (2026-11-18T19:46:36Z)
- (step 2) `python3 plugin/tests/run.py test_guard_script_scale test_guard_exec_vectors` → exit 0 · Ran 106 tests in 25.5s (9 jobs, 8 at a time; slowest: ScriptReadSpeed 21s, ScriptScale 13s, ScriptCache 4s; cpu 37.3 s); 3 more green in the cache / OK [ran] [tree fc4aca0a06dd] [world c30dcdb9a4] (2026-11-18T19:50:55Z)
- (step 3) `python3 plugin/tests/run.py test_editverdict test_slot_priority test_fast_equiv.Installer` → exit 0 · Ran 75 tests in 64.6s (59 jobs, 8 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 33s, Installer.test_a_real_offline_locked_build_of_the_committed_tree 10s, Installer.test_a_built_file_that_answers_shell_calls_itself_is_refused 4s; cpu 90.6 s; waited 53 s of 65 s wall for a slot (82%), 199 s summed over jobs; left free slots to others: a priority run 5 s of 65 s wall) / OK [ran] [tree 0256feb9dd0d] [world c30dcdb9a4] (2026-11-18T19:53:52Z)
- `python3 plugin/tests/run.py test_callcards.ModelStep test_editverdict.Ledger` → ✗ exit 1 · Ran 38 tests in 30.9s (18 jobs, 8 at a time; slowest: ModelStep 2s, Ledger.test_one_line_per_edited_file_and_a_harmful_note_names_it 2s, Ledger.test_check_ambient_edits_lists_the_last_verdict_per_file 2s; cpu 19.6 s; waited 10 s of 31 s wall for a slot (31%), 54 s summed over jobs) / FAILED (2 classes: test_callcards.ModelStep, test_editverdict.Ledger.test_a_host_without_proc_tells_a_reused_pid_by_ps) (start tree + this task's tests) [ran] [tree 0256feb9dd0d] [world c30dcdb9a4] (2026-11-18T19:54:58Z)
- `python3 plugin/tests/run.py test_callcards.ModelStep test_editverdict.Ledger` → exit 0 · Ran 21 tests in 12.7s (1 jobs, 8 at a time; slowest: ModelStep 2s; cpu 8.3 s); 17 more green in the cache / OK [ran] [tree 0256feb9dd0d] [world c30dcdb9a4] (2026-11-18T19:54:58Z)
- (step 1) `python3 plugin/tests/run.py test_callcards test_editverdict test_guard_script_scale` → ✗ exit 1 · Ran 144 tests in 1173.8s (41 jobs, 8 at a time; slowest: ScriptScale 25s, Apply 6s, Confinement.test_a_process_left_behind_cant_change_the_checked_output 3s; cpu 56.8 s; waited 1133 s of 1174 s wall for a slot (96%), 3364 s summed over jobs; left free slots to others: a priority run 2 s of 1174 s wall) / FAILED (2 classes: test_guard_script_scale.ScriptScale, test_callcards.ModelStep) [ran] [tree fbfead32a065] [world c30dcdb9a4] (2026-11-18T20:19:33Z)
- (step 2) `python3 plugin/tests/run.py test_guard_script_scale test_guard_exec_vectors.ScriptCache test_helpers_env` → exit 0 · Ran 65 tests in 555.4s (6 jobs, 8 at a time; slowest: ScriptScale 8s, ScriptCache 5s, CpuScale 0s; cpu 24.7 s; waited 540 s of 555 s wall for a slot (97%), 2127 s summed over jobs) / OK [ran] [tree 9ebe797800d1] [world c30dcdb9a4] (2026-11-18T20:31:53Z)
- (audit intent) `fm-reviewer pass on the diff (audit prep brief)` → ok after fixes: generator output past FACTS_DEPTH 500 now fails the call (was silent text); bad-build (macOS, once, passed next run) not reproduced: its assertion now prints the build line, logged as not fixed [tree 605c121e6108] (2026-11-18T20:42:19Z)
- (audit adversary) `fm-reviewer pass: _too_deep, extract_json cap, guard test thresholds` → ok: the depth walk is iterative and linear; no guard code changed, only test bounds (scaled by measured CPU speed and load), the guard's own budgets unscaled [tree 605c121e6108] (2026-11-18T20:42:20Z)
- (audit edge) `fm-reviewer pass plus a 256 MB-stack thread run of every deep case` → ok after fixes: ps without lstart skips the macOS test, a hung big-stack call fails by name, generator depth tested at 30,000 (inside OUT_CAP), 501 and 500 [tree 605c121e6108] (2026-11-18T20:42:20Z)
- (audit operator) `fm-reviewer pass` → ok: macOS adds one ps per foreign pid in _alive (own pid through core._self_ticks, cached); Linux unchanged [tree 605c121e6108] (2026-11-18T20:42:21Z)
- (audit maintainer) `fm-reviewer pass` → ok after fixes: own-pid start reuses core._self_ticks (no sixth cache); the script-scale docstring says the guard's hard read is not scaled; cpu_contention is a helper beside cpu_scale [tree 605c121e6108] (2026-11-18T20:42:21Z)
- (step 1) `python3 plugin/tests/run.py test_callcards test_editverdict` → exit 0 · Ran 133 tests in 750.9s (51 jobs, 8 at a time; slowest: ModelStep 5s, Chain 4s, Confinement.test_a_process_left_behind_cant_change_the_checked_output 4s; cpu 46.9 s; waited 737 s of 751 s wall for a slot (98%), 5075 s summed over jobs; left free slots to others: a priority run 2 s of 751 s wall) / OK [ran] [tree 605c121e6108] [world c30dcdb9a4] (2026-11-18T20:44:45Z)
- (ac 1) `cd plugin/tests && python3 -m unittest test_callcards.ModelStep test_editverdict.Ledger test_slot_priority test_guard_script_scale test_guard_exec_vectors.ScriptCache test_fast_equiv.Installer` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-3463895-nbcpaimn/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 6c96c74b796a] [world c30dcdb9a4] (2026-11-27T04:37:48Z)
- (step 4) `gh run view 45902144989 --json jobs (origin/main ddf75fdd5, the test workflow)` → failure: 12 of 12 jobs red, 56 distinct failing tests in unrelated modules; the six T-4993 modules are not among them (they hit the run deadline unstarted). No green test run on main since 2026-11-20; step 4 cannot be verified green while main is red. [tree 6c96c74b796a] (2026-11-27T04:37:51Z)
## Log
- 2026-11-18T19:40:10Z created
- 2026-11-18T19:43:31Z criterion 1 verify: `placeholder` → `cd plugin/tests && python3 -m unittest test_callcards.ModelStep test_editverdict.Ledger test_slot_priority test_guard_script_scale test_guard_exec_vectors.ScriptCache test_fast_equiv.Installer`
- 2026-11-18T19:43:33Z focused
- 2026-11-18T19:43:33Z predicted from its closes: 68 min, 1 attempt(s)
- 2026-11-18T19:46:20Z hypothesis: 3.14 bounds json recursion by the C stack, so a 256 MB thread stack reproduces CI's deep parse; confirmed (4 red here, then green with JSON_DEPTH); rules out a json-module bug
- 2026-11-18T20:10:54Z step 4 (ship, CI green) can't be verified yet: it runs after the affected gate and the step-1 re-run (both running in the background) pass; evidence is recorded from the CI run on the shipped commit
- 2026-11-18T20:19:38Z review: bad-build (macOS, once on f16857a20, passed on 6f572a57d) not reproduced: its assertion now prints the build line and recent output so the next failure names its cause; not fixed here
- 2026-11-18T21:35:30Z gate: stopped the local sampo check --affected at 48 min: helpers.py is a hub, so the affected set was 596 of ~606 modules, and it held one of the 8 pool slots the starving train-4 gate needs; a commit now would void train 4's gate (trunk moved). Plan: commit after train 4 lands, then rerun the gate on that tree; CI on the ship is step 4
- 2026-11-18T22:14:24Z committed fdf50b3b0 before train 5 (a train needs a clean trunk and a commit during its gate voids it); evidence: steps 1-3 green on the tree before 044f2f44f (hooks.py only) and cae11e48d (CHANGELOG only); a confirming run of the six modules is running; train 5's full gate covers the rest; ship + CI (step 4) and finish after train 5
- 2026-11-18T22:26:30Z confirming run on the committed tree: test_callcards test_editverdict test_slot_priority test_fast_equiv test_guard_script_scale test_guard_exec_vectors: Ran 197 tests in 2034 s, OK, exit 0 (16:48)
- 2026-11-18T22:37:36Z correction: the confirming run above ended at about 16:27, not 16:48
- 2026-11-19T03:33:01Z guard authorization added: publish
- 2026-11-19T03:36:28Z publish grant used by sampo lane land
- 2026-11-19T03:43:21Z guard authorization added: publish
- 2026-11-19T03:45:47Z publish grant used by sampo lane land
- 2026-11-19T03:56:11Z guard authorization added: publish
- 2026-11-19T04:04:08Z publish grant used by fm ship
- 2026-11-19T05:08:24Z step 4 not met: shipped c7161722 (17 commits) but GitHub run 44455739577 is red, 4 of 12 jobs. Fixed since run 44371709856: test_editverdict.Ledger, test_slot_priority, test_guard_script_scale (3 jobs), test_callcards.ModelStep. Still red: test_fast_equiv.Installer (macOS), test_guard_exec_vectors.ScriptCache (ubuntu 3.12), test_tmp_shared_runs.SharedTempRoot (macOS, killed at its timeout). New red: test_guard_writer_index.FailClosed (ubuntu 3.12 and 3.14). Fixes go in T-5064's lane; step 4 stays open until a run is green
- 2026-11-19T06:26:49Z paused: focus moved to T-5339
- 2026-11-19T08:09:27Z guard authorization added: publish
- 2026-11-19T09:15:50Z publish grant used by sampo lane land
- 2026-11-27T04:27:50Z planning pass: scope .github/workflows/test.yml
- 2026-11-27T04:33:07Z lane: ~/.claude/foreman.lanes/T-4993 on foreman/T-4993
- 2026-11-27T04:33:14Z focused
- 2026-11-27T04:33:20Z focused
- 2026-11-27T04:38:02Z blocked: Step 4 (CI green on the shipped commit) can't be met from this lane: origin/main's test workflow is red on every run since 2026-11-19 (latest 45902144989: 12 of 12 jobs, 56 distinct failing tests in unrelated modules, several jobs cut by the run deadline). The T-4993 fixes are shipped (c71617227 on origin/main; fdf50b3b0 on foreman/build) and the criterion's six test modules pass locally (163 tests OK, evidence recorded). Unblock when main's CI is green; the queued 'CI on main is red' batch tasks own that.
- 2026-11-27T04:38:13Z lane removed: ~/.claude/foreman.lanes/T-4993
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4820 [FIX M, done, 5 steps] FIX: CI red on main 3b427eb9c (run 43849881397): four jobs fail on five causes — lesson: a signal timer set around a read must be disarmed …
- T-4806 [FIX S, done, 1 steps] FIX: CI run 43833510598 on 1f30806 is red on a blocking Ubuntu job:… — lesson: a timing test should assert the property it is named for as …
- T-4587 [FIX M, done, 2 steps] FIX: CI on main is red (run of the T-4202 merge, and the one before): ubuntu… — lesson: A test that patches one source of a host value (cpu…
- decision 2026-11-16: [costly] Parked T-4820 at a one-way, ambiguous step: test_cargo_disk.TheOldSharedFolder.test_tidy_lists_it_and_apply_removes_it (test_cargo_disk.py:…
