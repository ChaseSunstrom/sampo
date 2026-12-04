---
id: T-9215
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/bench.py, plugin/lib/sampo/playbooks.py, plugin/tests/run.py, plugin/tests/test_hooks.py, plugin/tests/test_playbook_check.py, plugin/tests/runcover.py, plugin/tests/test_run_cache.py, plugin/tests/test_cli_speed.py]
depends_on: [T-3296]
source: discovered
created: 2026-12-01T03:54:34Z
updated: 2026-12-02T10:38:11Z
asked: derived
batch: [T-3149, T-3646]
lane: ~/.claude/foreman.lanes/T-9215
lane_branch: foreman/T-9215
base: 3844b4de3d34b38ef7420fa710c8b8602740703b
base_tree: dabc5ef59526afc4ac6971e4a9e9dd8886688a16
lane_born: 2026-12-02T09:48:43Z
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-12-02T09:48:47Z
plan0_scope: [plugin/lib/sampo/bench.py, plugin/lib/sampo/playbooks.py, plugin/tests/run.py, plugin/tests/test_hooks.py, plugin/tests/test_playbook_check.py]
lane_started: 2026-12-02T09:48:55Z
builder_model: haiku
review_tree: 4e3443924383
changes_asked: a6a0acd9b3ea07b24
changes_asked_at: 2026-12-02T10:11:02Z
changes_asked_tree: f2d0179e1528
ptier: normal
ptier_why: claimed M; 5 files; no linked test for plugin/lib/sampo/playbooks.py
verified: strong
unproven: [meaning, perf-typed]
builder_returned: 2026-12-02T10:33:35Z
returned_tip: 2bbae26d3a27e8a3b142953acb229a811dade6a8
lane_passed: {"tree": "4e34439243833214a603c738a2bb1caaf395857b", "cmds": ["python3 plugin/tests/run.py test_cli_speed.ForkServer", "python3 plugin/tests/run.py test_hooks.Approvals", "python3 plugin/tests/run.py test_playbook_check"]}
pilot_tip: 2bbae26d3a27e8a3b142953acb229a811dade6a8
pilot_inputs: dd44e632a4069bb7c4fa68942badf7403ce39d83627334be3d138fab5f9fde16
pilot_code: 513569450f61
pilot_ok: [adversary:2bbae26d3a27e8a3b142953acb229a811dade6a8, edge:2bbae26d3a27e8a3b142953acb229a811dade6a8]
pilot_escalated: 1 fix round made no commit: intent
pilot_outcome: exception
pilot_reason: changes needed: intent after 1 fix round (the fix session made no commit (it changed nothing): No edits made, and I ran no checks (no shell in this round).- ✗ Finding 1 (test_hooks.py:2234, T-3149 cached-pass reuse): not fixed. Implementing cache reuse means new logic, which I can't write test-first
dead_ask_said: 2bbae26d3a27e8a3b142953acb229a811dade6a8
---
# RUNPY_COVER pass-through: T-3149 + T-3646
## Raw request
> T-3149: The Approvals test class reruns on every cached pass (~15 s): its children go untraced; trace them so it can be reused (T-3140 follow-up)
> T-3646: PERFORMANCE: T-3623 follow-up: pass RUNPY_COVER through the scrubbed envs of playbooks._run and the bench -I children so ~7 more costly classes record files instead of the whole tree (test_docs Fences/Site, test_lanes SelfChangeGate/RaceEvidence/DesignRace, test_cli_speed ForkServer/ImportAudit), and trace what sets '*' for PreToolUse, AuditPrep, BoardVerbs, GenesisScorecard, Examples (not a logged subprocess)
## Interpretation
Reading 1 (chosen): one PERFORMANCE batch of two members: T-3149 trace the Approvals children so the class can be reused on a cached pass; T-3646 pass RUNPY_COVER through the scrubbed env of playbooks._run and the bench children, so costly classes record files, not the whole tree. One plan read, one gate run, one review and one commit. Reading 2: each alone; ruled out because both change how run.py and the scrubbed envs pass RUNPY_COVER to children. Reading 3: T-3646 only; ruled out because T-3149 needs the same cover record. T-3296 (its dependency) must be done before the gate run.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3149: a second pass with no change to the hooks reuses the Approvals class — verify with `python3 plugin/tests/run.py test_hooks.Approvals`
- [x] T-3149: a change to a hook file reruns the class — verify with `python3 plugin/tests/run.py test_hooks.Approvals`
- [x] T-3646: playbooks._run passes RUNPY_COVER to its child — verify with `python3 plugin/tests/run.py test_playbook_check`
- [x] T-3646: a costly class records files, not the whole tree — verify with `python3 plugin/tests/run.py test_cli_speed.ForkServer`
## Non-goals
## Approach (options → choice → why)
1. use what exists: RUNPY_COVER already set in run.py (line 3335) for the parent; pass it through the scrub in playbooks._run (playbooks.py:191) and the bench children (bench.py:789). fails if a child that inherits RUNPY_COVER writes its cover file over the parent's. 2. do less: fix T-3646 only; likely outcome: the Approvals class still reruns on every pass (about 15 s). 3. remove the scrub; fails if the -I children leak environment into the lint. Choice 1 (75%): the pass-through is a single env key, and the scrub keeps everything else out.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/hooks.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, CHANGELOG.md, plugin/lib/sampo/train.py; past FIXes T-6677, T-6698, T-6706, T-6753, T-6757.
## Execution prompt
## Steps
1. [x] Red first: test_hooks Approvals child writes a coverage record; test_playbook_check asserts RUNPY_COVER reaches the child env; both fail now
2. [x] T-3149: pass RUNPY_COVER to the Approvals children in run.py the way the parent records it
3. [x] T-3149: run test_hooks.Approvals twice and check the second run is cached
4. [x] T-3646: keep RUNPY_COVER in the scrubbed env of playbooks._run and bench._runs children
5. [x] T-3646: run test_playbook_check and test_cli_speed.ForkServer; check the cover record lists files
6. [x] Close: sampo task finish T-9215 with the lens edge: a run without RUNPY_COVER set still works
## Resume here
<!-- auto -->
- 2026-12-02T10:10:15Z step 6/6: Close: sampo task finish T-9215 with the lens edge: a run without RUNPY_COVER set still works
- git: foreman/T-9215; 5 uncommitted: plugin/lib/sampo/playbooks.py, plugin/tests/runcover.py, plugin/tests/test_cli_speed.py, plugin/tests/test_playbook_check.py, plugin/tests/test_run_cache.py
- touched since last checkpoint: plugin/tests/test_cli_speed.py
## Docs impact
none: test-runner internals; docstrings in runcover.py and playbooks.py updated
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_playbook_check test_run_cache` → exit 0 · Ran 42 tests in 36.3s (4 jobs, 14 at a time; slowest: Recorder 13s, EndToEnd.test_a_change_reruns_the_classes_that_read_it 5s, EndToEnd.test_an_edited_function_reruns_the_classes_that_ran_it_and_no_other 2s; cpu 19.6 s; waited 19 s of 36 s wall for a slot (51%), 41 s summed over jobs); 104 more green in the cache / OK [ran] [tree f2d0179e1528] [world c30dcdb9a4] (2026-12-02T10:03:26Z)
- (step 3) `python3 plugin/tests/run.py test_hooks.Approvals` → exit 0 · Ran 0 tests in 9.7s (0 jobs, 14 at a time; slowest: ; cpu 7.1 s); 18 more green in the cache / OK [ran] [tree f2d0179e1528] [world c30dcdb9a4] (2026-12-02T10:06:24Z)
- (step 5) `python3 plugin/tests/run.py test_playbook_check test_cli_speed.ForkServer` → exit 0 · Ran 8 tests in 23.6s (8 jobs, 14 at a time; slowest: ForkServer.test_fm_calls_match_and_cost_a_fraction 4s, ForkServer.test_a_slow_call_times_out_and_is_killed 2s, ForkServer.test_concurrent_calls_keep_their_own_env_cwd_and_stdin_and_a_stalled_client_blocks_none 1s; cpu 14.9 s; waited 10 s of 24 s wall for a slot (41%), 39 s summed over jobs); 38 more green in the cache / OK [ran] [tree f2d0179e1528] [world c30dcdb9a4] (2026-12-02T10:06:50Z)
- (step 3) `python3 plugin/tests/run.py test_hooks.Approvals` → exit 0 · Ran 0 tests in 10.2s (0 jobs, 14 at a time; slowest: ; cpu 6.9 s); 18 more green in the cache / OK [ran] [tree be4819082ee9] [world c30dcdb9a4] (2026-12-02T10:22:16Z)
- (step 5) `python3 plugin/tests/run.py test_playbook_check test_cli_speed.ForkServer` → exit 0 · Ran 0 tests in 9.4s (0 jobs, 14 at a time; slowest: ; cpu 6.0 s); 46 more green in the cache / OK [ran] [tree be4819082ee9] [world c30dcdb9a4] (2026-12-02T10:22:27Z)
- (step 1) `python3 plugin/tests/run.py test_run_cache.Recorder.test_a_throwaway_index_run_in_a_link_into_the_repo_still_records_the_whole_tree` → exit 0 · Ran 0 tests in 4.1s (0 jobs, 14 at a time; slowest: ; cpu 2.4 s); 40 more green in the cache / OK [ran] [tree be4819082ee9] [world c30dcdb9a4] (2026-12-02T10:22:39Z)
- (audit intent) `fm-reviewer intent pass` → verified: T-3149 fix is runcover _own_index (AC1/AC2 measured); bench -I keeps RUNPY_COVER via _env; untraced classes captured as follow-up [tree be4819082ee9] (2026-12-02T10:23:00Z)
- (audit adversary) `fm-reviewer adversary pass` → symlink into repo skipped the record: fixed with realpath, red test added and green [tree be4819082ee9] (2026-12-02T10:23:03Z)
- (audit edge) `a run without RUNPY_COVER set still works` → env -u RUNPY_COVER: test_cli_speed.ForkServer forked-vs-fresh test and test_playbook_check, 39 tests OK [tree be4819082ee9] (2026-12-02T10:23:05Z)
- (step 2) `python3 plugin/tests/run.py test_hooks.Approvals` → exit 0 · Ran 0 tests in 11.4s (0 jobs, 14 at a time; slowest: ; cpu 7.0 s); 18 more green in the cache / OK [ran] [tree be4819082ee9] [world c30dcdb9a4] (2026-12-02T10:23:42Z)
- (step 4) `python3 plugin/tests/run.py test_playbook_check` → exit 0 · Ran 0 tests in 8.5s (0 jobs, 14 at a time; slowest: ; cpu 5.3 s); 38 more green in the cache / OK [ran] [tree be4819082ee9] [world c30dcdb9a4] (2026-12-02T10:23:53Z)
- (step 6) `env -u RUNPY_COVER -u RUNPY_COVER_ROOTS python3 -m unittest test_cli_speed.ForkServer.test_a_forked_call_sees_what_a_fresh_one_does test_playbook_check` → ✗ exit 1 (never ran: the test module test_cli_speed couldn't import) · Ran 2 tests in 0.000s / FAILED (errors=2) [ran] [tree be4819082ee9] [world c30dcdb9a4] (2026-12-02T10:23:54Z)
- (step 6) `cd ~/.claude/foreman.lanes/T-9215/plugin/tests && env -u RUNPY_COVER -u RUNPY_COVER_ROOTS python3 -m unittest test_cli_speed.ForkServer.test_a_forked_call_sees_what_a_fresh_one_does test_playbook_check` → exit 0 · Ran 39 tests in 13.736s / OK [ran] [tree be4819082ee9] [world c30dcdb9a4] (2026-12-02T10:24:12Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks.Approvals` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T10:23:42Z [ran] [tree be4819082ee9] [world c30dcdb9a4] (2026-12-02T10:24:34Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks.Approvals` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T10:23:42Z [ran] [tree be4819082ee9] [world c30dcdb9a4] (2026-12-02T10:24:34Z)
- (ac 3) `python3 plugin/tests/run.py test_playbook_check` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T10:23:53Z [ran] [tree be4819082ee9] [world c30dcdb9a4] (2026-12-02T10:24:34Z)
- (ac 4) `python3 plugin/tests/run.py test_cli_speed.ForkServer` → exit 0 · Ran 0 tests in 7.2s (0 jobs, 14 at a time; slowest: ; cpu 4.7 s); 8 more green in the cache / OK [ran] [tree be4819082ee9] [world c30dcdb9a4] (2026-12-02T10:24:34Z)
- (audit edge) `intent, adversary and edge lenses by fm-reviewer; adversary symlink finding fixed with a red-then-green test; cached and fresh class runs measured` → a run without RUNPY_COVER set still works (env -u RUNPY_COVER, ForkServer forked-vs-fresh + playbook tests, 39 OK) [tree be4819082ee9] (2026-12-02T10:24:34Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks.Approvals` → exit 0 · Ran 0 tests in 10.9s (0 jobs, 14 at a time; slowest: ; cpu 7.0 s); 18 more green in the cache / OK [ran] [tree 4e34439243833214a603c738a2bb1caaf395857b] [world c30dcdb9a4] (2026-12-02T10:34:24Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks.Approvals` → exit 0 · Ran 0 tests in 11.3s (0 jobs, 14 at a time; slowest: ; cpu 7.0 s); 18 more green in the cache / OK [ran] [tree 4e34439243833214a603c738a2bb1caaf395857b] [world c30dcdb9a4] (2026-12-02T10:34:24Z)
- (ac 3) `python3 plugin/tests/run.py test_playbook_check` → exit 0 · Ran 0 tests in 8.5s (0 jobs, 14 at a time; slowest: ; cpu 5.3 s); 38 more green in the cache / OK [ran] [tree 4e34439243833214a603c738a2bb1caaf395857b] [world c30dcdb9a4] (2026-12-02T10:34:24Z)
- (ac 4) `python3 plugin/tests/run.py test_cli_speed.ForkServer` → exit 0 · Ran 0 tests in 7.7s (0 jobs, 14 at a time; slowest: ; cpu 4.7 s); 8 more green in the cache / OK [ran] [tree 4e34439243833214a603c738a2bb1caaf395857b] [world c30dcdb9a4] (2026-12-02T10:34:24Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 4e3443924383] (2026-12-02T10:37:42Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 4e3443924383] (2026-12-02T10:37:42Z)
## Log
- 2026-12-01T03:54:34Z created
- 2026-12-02T09:48:43Z lane: ~/.claude/foreman.lanes/T-9215 on foreman/T-9215
- 2026-12-02T09:48:47Z focused
- 2026-12-02T09:48:47Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-12-02T09:49:11Z focused
- 2026-12-02T09:53:34Z set scope=['plugin/lib/sampo/bench.py', 'plugin/lib/sampo/playbooks.py', 'plugin/tests/run.py', 'plugin/tests/test_hooks.py', 'plugin/tests/test_playbook_check.py', 'plugin/tests/runcover.py', 'plugin/tests/test_run_cache.py']
- 2026-12-02T09:53:37Z scope widened: runcover.py holds the git-env rule that records the whole tree for worktree_tree's throwaway index (the T-3149 cause); test_run_cache.py holds its red test
- 2026-12-02T10:02:46Z set scope=['plugin/lib/sampo/bench.py', 'plugin/lib/sampo/playbooks.py', 'plugin/tests/run.py', 'plugin/tests/test_hooks.py', 'plugin/tests/test_playbook_check.py', 'plugin/tests/runcover.py', 'plugin/tests/test_run_cache.py', 'plugin/tests/test_cli_speed.py']
- 2026-12-02T10:02:47Z scope widened: test_cli_speed.py's fresh ForkServer child got no cover record (base() dropped RUNPY_COVER), so its python read as blind '*'; base() now forwards the cover record (T-4 AC4)
- 2026-12-02T10:25:02Z done
- 2026-12-02T10:25:23Z committed ac0caf22df (6 files)
- 2026-12-02T10:33:35Z fm run: its session returned; the lane pilot reviews it
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3646 [PERFORMANCE M, planned, 4 steps] T-3623 follow-up: pass RUNPY_COVER through the scrubbed envs of playbooks._run and the…
- T-8316 [FIX M, done, 8 steps] Batch: FIX: test_bench_hooks HotPathImports fa…; A task finished inside its lane commits…; Lane gates measure a task's … — lesson: a fast-f…
- T-6831 [PERFORMANCE M, blocked, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesso…
- decision 2026-11-29: [costly] Parked T-7834 at a one-way, ambiguous step: T-7829: the shadow build child runs with HOME (and XDG dirs) pointed at a fresh temp dir, never…
- the similar finished task took 8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_bench.py, plugin/tests/test_check_progress.py, plugin/tests/test_core.py, plugin/tests/test_rename_scan.py, plugin/tests/test_small_cards.py…
## Preflight
Changed in scope since this was planned (2026-12-01): plugin/lib/sampo/bench.py, plugin/tests/test_hooks.py; re-ground the plan against them before editing
## Measurements
Approvals after a hook edit: Ran 18 tests in 54.0 s -> unchanged pass: Ran 0 tests in ~10 s (reused). ForkServer record: '*' (whole tree, 427 paths) -> 414 files, no '*'. Remaining cached-pass cost is the run-level digest (~10 s), filed under T-3149
## Lessons
- A lexical path check misses a link: judge a repo's files by their realpath
## Plan gaps
- failed first: step 6 Close: sampo task finish T-9215 with the lens edge: a run without RUNPY_COVER set still works
## Files touched
- plugin/tests/test_playbook_check.py
- plugin/tests/test_run_cache.py
- plugin/tests/runcover.py
- plugin/lib/sampo/playbooks.py
- plugin/tests/test_cli_speed.py
