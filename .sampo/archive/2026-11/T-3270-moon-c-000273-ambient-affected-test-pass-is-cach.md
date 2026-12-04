---
id: T-3270
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/ambient.py, plugin/lib/sampo/cli.py, plugin/tests/test_ambient.py, CHANGELOG.md]
depends_on: []
source: user
created: 2026-11-06T02:27:28Z
updated: 2026-11-09T09:46:06Z
builder_model: haiku
base: 3c8735ffb093d7e415296e679605b8148711e5fe
base_tree: 2e10ced241f29d76ad08fe0d22c8f9892dfe82dd
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-06T02:28:25Z
plan0_scope: [plugin/lib/sampo/ambient.py, plugin/lib/sampo/cli.py, plugin/tests/test_ambient.py, CHANGELOG.md]
recoveries: [merge_conflict@2026-11-08T15:06:09Z]
builder_returned: 2026-11-08T15:16:27Z
lane_stop: merged 2026-11-08T16:56:32Z
lane_verified: 8cd5af0a94651daef7f7637b85310fb352867f9c
verified: strong
---
# Moon C-000273: ambient affected-test pass is cached by working tree so the close's affected check reuses it
## Raw request
> Moon C-000273: ambient affected-test pass is cached by working tree so the close's affected check reuses it
## Interpretation
Reading 1 (chosen): ambient (T-0705, opt-in via sampo check ambient on) already runs the affected tests in the background after edits, but its result is only a flip note; the close (_close_affected, cli.py:1656) runs them again. Add a tree-keyed pass verdict that the close reuses. Reading 2 (ruled out): build a new background runner at idle priority, because ambient.after_edit already does the detached run with a host-strain skip; only the cache handoff is missing.
## Assumptions (confidence)
## Acceptance criteria
- [x] ambient records a verdict keyed by the working-tree id, only when the tree did not change during the run — verify with `python3 plugin/tests/run.py test_ambient`
- [x] _close_affected skips the rerun when a passing verdict for the same command and same tree exists, and still runs when the tree moved or the verdict was red — verify with `python3 plugin/tests/run.py test_ambient`
- [x] the reuse is logged on the close (close_affected event, cached=true) so the audit trail shows it — verify with `python3 plugin/tests/run.py test_ambient`
## Non-goals
## Approach (options → choice → why)
1. ambient writes verdict.json {cmd, tree, exit} using core.worktree_tree before and after the run (stored only if equal); ambient.verdict(p, cmd) returns True when the current tree and cmd match a pass; _close_affected skips the run then. Likely outcome: close skips a minute-scale rerun, safe because the tree id covers every working file.
2. Use what exists: ambient._record/last.json and core.worktree_tree already hold the run result and tree id; extend them rather than a new store. Likely outcome: no new module, about 30 lines.
3. Key by the changed-file list plus mtimes. fails if: an edit restoring an earlier mtime or a reverted change is mistaken for the same tree.
4. Make the close wait on a running ambient run and read its result. fails if: the wait stalls a close behind a 600 s run and adds a lock to reason about.
5. Do less: log the ambient pass in the ledger only and leave the close alone. Likely outcome: no time saved, the moon is not delivered.

Choice 1 (86%): option 2's building blocks make option 1 small; only passes are reused so a flake or red still reruns at the close. Captured: none.
## Risks and rollback
Blast radius (sampo graph blast): co-changes MASTER.md, plugin/lib/fmcli.py, plugin/lib/fmgenesis.py, plugin/tests/test_genesis.py, plugin/lib/fmcore.py; past FIXes T-1303, T-1468, T-1473, T-1485, T-1521.
## Execution prompt
## Steps
1. [x] failing tests first: verdict stored with tree; close reuses pass; moved tree and red verdict rerun
2. [x] ambient.py: tree id before and after the run, write verdict.json; ambient.verdict(p, cmd) returns a pass for the current tree
3. [x] cli._close_affected: consult ambient.verdict before running; log cached
4. [x] CHANGELOG line
## Resume here
<!-- auto -->
- 2026-11-06T02:38:50Z step 3/4: cli._close_affected: consult ambient.verdict before running; log cached
- git: worktree-agent-a5ab088b88213fd1e; 3 uncommitted: plugin/lib/sampo/ambient.py, plugin/lib/sampo/cli.py, plugin/tests/test_ambient.py
- touched since last checkpoint: plugin/tests/test_ambient.py
## Docs impact
none: internal cache, no verb changes
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_ambient` → ✗ exit 1 · Ran 15 tests in 5.4s (15 jobs, 16 at a time; slowest: Ambient.test_a_full_check_waits_for_another_on_this_tree 5s, Ambient.test_a_full_check_waits_for_fm_ships_test_run_but_not_inside_it 5s, Ambient.t [ran] [tree a7be97a01417] [world 2f1906870a] (2026-11-06T02:31:00Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_ambient` → ✗ exit 1 · Ran 15 tests in 71.3s (15 jobs, 16 at a time; slowest: Ambient.test_a_close_reuses_the_ambient_pass_for_the_same_command_and_tree 63s, Ambient.test_a_close_reruns_after_a_red_ambient_run 52s, Ambient. [ran] [tree a4b2d6f52f0a] [world 2f1906870a] (2026-11-06T02:37:14Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_close_gates` → ✗ exit 1 · Ran 16 tests in 83.7s (16 jobs, 16 at a time; slowest: CloseGates.test_a_close_starts_a_full_run_when_the_last_one_is_old 67s, CloseGates.test_a_file_its_scope_log_names_is_committed_with_it 64s, Clos [ran] [tree a4b2d6f52f0a] [world 2f1906870a] (2026-11-06T02:38:48Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_ambient` → ✗ exit 1 · Ran 15 tests in 69.9s (15 jobs, 16 at a time; slowest: Ambient.test_a_close_reuses_the_ambient_pass_for_the_same_command_and_tree 55s, Ambient.test_a_close_reruns_when_the_tree_moved_since_the_pass 52 [ran] [tree a4b2d6f52f0a] [world 2f1906870a] (2026-11-06T02:47:52Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_ambient.Ambient.test_a_close_reuses_the_ambient_pass_for_the_same_command_and_tree test_ambient.Ambient.test_a_close_reruns_when_the_tree_moved_since_the_pass test_ambient.Ambient.test_a_close_reruns_after_a_red_ambient_run` → exit 0 · Ran 3 tests in 101.1s (3 jobs, 16 at a time; slowest: Ambient.test_a_close_reruns_after_a_red_ambient_run 86s, Ambient.test_a_close_reuses_the_ambient_pass_for_the_same_command_and_tree 74s, Ambient.t [ran] [tree a4b2d6f52f0a] [world 2f1906870a] (2026-11-06T02:49:45Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_ambient.Ambient.test_a_clean_ambient_run_records_a_pass_for_the_tree_it_ran_on test_ambient.Ambient.test_a_run_that_moves_the_tree_records_no_verdict` → exit 0 · Ran 2 tests in 91.3s (2 jobs, 16 at a time; slowest: Ambient.test_a_clean_ambient_run_records_a_pass_for_the_tree_it_ran_on 70s, Ambient.test_a_run_that_moves_the_tree_records_no_verdict 67s) / OK [ran] [tree a4b2d6f52f0a] [world 2f1906870a] (2026-11-06T02:51:43Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_ambient test_cli test_doctor test_kalevala test_left_out test_louhi_models test_mint test_models test_rename_scan test_verify_alias && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 174 tests across 6 files. [135.18s] [ran] [tree a4b2d6f52f0a] [world 2f1906870a] (2026-11-06T02:57:05Z)
- (step 1) `PYTHON_CPU_COUNT=2 nice -n 10 python3 plugin/tests/run.py test_ambient.Ambient.test_a_run_an_edit_landed_in_writes_no_pass test_ambient.Ambient.test_a_pass_from_another_environment_is_not_reused test_ambient.Ambient.test_a_pass_older_than_the_cache_window_is_not_reused` → ✗ exit 1 · Ran 3 tests in 61.8s (3 jobs, 2 at a time; slowest: Ambient.test_a_pass_from_another_environment_is_not_reused 28s, Ambient.test_a_pass_older_than_the_cache_window_is_not_reused 25s, Ambient.test_a_ru [ran] [tree 4c7e4a92ed14] [world 2f1906870a] (2026-11-06T03:37:45Z)
- (step 2) `PYTHON_CPU_COUNT=2 nice -n 10 python3 plugin/tests/run.py test_ambient.Ambient.test_a_clean_ambient_run_records_a_pass_for_the_tree_it_ran_on test_ambient.Ambient.test_a_run_that_moves_the_tree_records_no_verdict test_ambient.Ambient.test_a_run_an_edit_landed_in_writes_no_pass test_ambient.Ambient.test_a_pass_from_another_environment_is_not_reused test_ambient.Ambient.test_a_pass_older_than_the_cache_window_is_not_reused` → exit 0 · Ran 5 tests in 56.2s (5 jobs, 2 at a time; slowest: Ambient.test_a_clean_ambient_run_records_a_pass_for_the_tree_it_ran_on 27s, Ambient.test_a_run_that_moves_the_tree_records_no_verdict 18s, Ambient.t [ran] [tree 626370f034c7] [world 2f1906870a] (2026-11-06T03:41:48Z)
- (step 3) `PYTHON_CPU_COUNT=2 nice -n 10 python3 plugin/tests/run.py test_ambient.Ambient.test_a_close_reuses_the_ambient_pass_for_the_same_command_and_tree test_ambient.Ambient.test_a_close_reruns_when_the_tree_moved_since_the_pass test_ambient.Ambient.test_a_close_reruns_after_a_red_ambient_run` → exit 0 · Ran 3 tests in 99.2s (3 jobs, 2 at a time; slowest: Ambient.test_a_close_reruns_after_a_red_ambient_run 50s, Ambient.test_a_close_reuses_the_ambient_pass_for_the_same_command_and_tree 45s, Ambient.tes [ran] [tree 626370f034c7] [world 2f1906870a] (2026-11-06T03:43:36Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_ambient test_cli test_doctor test_kalevala test_left_out test_louhi_models test_mint test_models test_rename_scan test_verify_alias && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 174 tests across 6 files. [48.04s] [ran] [tree 626370f034c7] [world 2f1906870a] (2026-11-06T03:46:01Z)
- (ac 1) `python3 plugin/tests/run.py test_ambient 2>&1 | tail -25` → exit 0 · Ran 18 tests in 66.8s (18 jobs, 16 at a time; slowest: Ambient.test_a_full_check_waits_for_an_ambient_run 3s, Ambient.test_a_full_check_waits_for_another_on_this_tree 3s, Ambient.test_a_full_check_wai [ran] [tree fd495bd461c1] [world 3c28630d6b] (2026-11-08T15:08:40Z)
- (ac 2) `python3 plugin/tests/run.py test_ambient 2>&1 | tail -25` → exit 0 · Ran 18 tests in 66.8s (18 jobs, 16 at a time; slowest: Ambient.test_a_full_check_waits_for_an_ambient_run 3s, Ambient.test_a_full_check_waits_for_another_on_this_tree 3s, Ambient.test_a_full_check_wai [ran] [tree fd495bd461c1] [world 3c28630d6b] (2026-11-08T15:08:40Z)
- (ac 3) `python3 plugin/tests/run.py test_ambient 2>&1 | tail -25` → exit 0 · Ran 18 tests in 66.8s (18 jobs, 16 at a time; slowest: Ambient.test_a_full_check_waits_for_an_ambient_run 3s, Ambient.test_a_full_check_waits_for_another_on_this_tree 3s, Ambient.test_a_full_check_wai [ran] [tree fd495bd461c1] [world 3c28630d6b] (2026-11-08T15:08:40Z)
- (step 4) `python3 plugin/tests/run.py test_ambient 2>&1 | tail -25` → exit 0 · Ran 18 tests in 66.8s (18 jobs, 16 at a time; slowest: Ambient.test_a_full_check_waits_for_an_ambient_run 3s, Ambient.test_a_full_check_waits_for_another_on_this_tree 3s, Ambient.test_a_full_check_wai [ran] [tree fd495bd461c1] [world 3c28630d6b] (2026-11-08T15:08:40Z)
- (step 1) `python3 plugin/tests/run.py test_ambient` → exit 0 · Ran 0 tests in 2.1s (0 jobs, 16 at a time; slowest: ; cpu 1.4 s); 18 more green in the cache / OK [ran] [tree fd495bd461c1] [world 3c28630d6b] (2026-11-08T15:08:53Z)
- (step 2) `python3 plugin/tests/run.py test_ambient` → exit 0 · Ran 0 tests in 2.2s (0 jobs, 16 at a time; slowest: ; cpu 1.4 s); 18 more green in the cache / OK [ran] [tree fd495bd461c1] [world 3c28630d6b] (2026-11-08T15:08:58Z)
- (step 3) `python3 plugin/tests/run.py test_ambient` → exit 0 · Ran 0 tests in 2.6s (0 jobs, 16 at a time; slowest: ; cpu 1.4 s); 18 more green in the cache / OK [ran] [tree fd495bd461c1] [world 3c28630d6b] (2026-11-08T15:09:01Z)
- (audit self) `Read merged diff 8cd5af0a (ambient._write_pass writes verdict.json only if tree before==after and no dirty marker; ambient.passed checks cmd, exit 0, env id, age under CACHE_DAYS, tree equality; cli._close_affected returns early and logs cached true; test_ambient 103 new lines); ran test_ambient (OK)` → no issues [tree 5c36e2e359fd] (2026-11-08T17:57:51Z)
- (audit edge) `Cases: unreadable or non-dict verdict.json -> False; red exit, other command, other env, stale age, moved tree each rerun; edit during run or test-written file moves tree so nothing is kept; documented limit: gitignored inputs are not in the tree id; cached flag added to the close_affected event for both paths` → no issues [tree 5c36e2e359fd] (2026-11-08T17:57:51Z)
- (audit intent) `read the moon (C-000273: the ambient affected-test pass, cached by working tree, so the close's affected check reuses it) against the merged diff (8cd5af0a9): ambient.run keeps a verdict only when the tree it began on is the tree it ended on and no edit landed meanwhile; the close's _close_affected asks ambient.passed(p, cmd) and skips its own run on a green verdict for the same command, environment and tree inside the gate cache window` → met: a close right after a green ambient pass on an unchanged tree reruns nothing (test_ambient covers same tree, moved tree, red verdict, other command, stale verdict); the stated limit (git-ignored inputs aren't in the tree id) is the gate cache's own and is named in the docstring [tree 07c5735bbe23] (2026-11-09T09:33:25Z)
- (ac 1) `python3 plugin/tests/run.py test_ambient` → exit 0 · Ran 18 tests in 105.2s (1 jobs, 16 at a time; slowest: Ambient 43s; cpu 12.7 s) / OK [ran] [tree 07c5735bbe23] [world 3c28630d6b] (2026-11-09T09:45:32Z)
- (ac 2) `python3 plugin/tests/run.py test_ambient` → exit 0 · Ran 18 tests in 105.2s (1 jobs, 16 at a time; slowest: Ambient 43s; cpu 12.7 s) / OK [ran] [tree 07c5735bbe23] [world 3c28630d6b] (2026-11-09T09:45:32Z)
- (ac 3) `python3 plugin/tests/run.py test_ambient` → exit 0 · Ran 18 tests in 105.2s (1 jobs, 16 at a time; slowest: Ambient 43s; cpu 12.7 s) / OK [ran] [tree 07c5735bbe23] [world 3c28630d6b] (2026-11-09T09:45:32Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b337d84a4)` → as recorded before the merge, after lane tip b337d84a4 [tree 07c5735bbe23] (2026-11-09T09:45:32Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b337d84a4)` → as recorded before the merge, after lane tip b337d84a4 [tree 07c5735bbe23] (2026-11-09T09:45:32Z)
## Log
- 2026-11-06T02:27:28Z created
- 2026-11-06T02:27:35Z set scope=['plugin/lib/sampo/ambient.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_ambient.py', 'CHANGELOG.md']
- 2026-11-06T02:27:41Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3270.builder.md
- 2026-11-06T02:28:24Z focused
- 2026-11-06T02:28:25Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-08T06:09:31Z land: parked: conflicts with foreman/build: plugin/lib/sampo/cli.py
- 2026-11-08T15:06:09Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a5ab088b88213fd1e removed, work kept on worktree-agent-a5ab088b88213fd1e — recovery 1 of 2: merge conflict
- 2026-11-08T15:06:10Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3270.builder.md
- 2026-11-08T15:06:34Z focused
- 2026-11-08T16:56:32Z merged worktree-agent-a90397f1fb0ae25cd in merge train
- 2026-11-08T17:02:17Z verified: the full suite is green on 8cd5af0a9, which contains 8cd5af0a9
- 2026-11-08T17:57:52Z close-prep: recorded self and edge audits on the merged diff; Docs impact none
- 2026-11-08T20:19:27Z land: close refused: T-3270 not finished, nothing ran:; audit missing: --lens 'intent: <result>'; its lane is kept @ 7824ead0c1fb b337d84a4
- 2026-11-09T02:56:16Z land: close refused: T-3270 not finished, nothing ran:; audit missing: --lens 'intent: <result>'; its lane is kept @ 7824ead0c1fb b337d84a4
- 2026-11-09T09:08:39Z land: close refused: T-3270 not finished, nothing ran:; audit missing: --lens 'intent: <result>'; its lane is kept @ 7824ead0c1fb b337d84a4
- 2026-11-09T09:45:54Z done
- 2026-11-09T09:46:00Z committed 4fbe6d0fc (1 file)
- 2026-11-09T09:46:06Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a90397f1fb0ae25cd (branch foreman/T-3270 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3277 [FEATURE M, planned, 4 steps] Moon C-001115: rule keep/neutral/harmful on each edit's replay, at the edit
- T-2644 [PERFORMANCE M, done, 3 steps] fm task finish reuses a criterion's passing run when the same command already ran on this exact tree and world, instead of running …
- T-3273 [FEATURE M, planned, 4 steps] Moon C-001202 (partial): mutation-test any Sampo module: bench guard --mutate --module X --flip --func F flips comparisons/constants…
- decision 2026-10-15: Recommendation: build T-0969..T-0975 (edit-time test-first note, background affected tests, fm rule, tool-output injection flag, fm cost --forecast,…
- the similar finished task took 3 steps
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_ambient.py, plugin/tests/test_cli.py, plugin/tests/test_mint.py, plugin/tests/test_rename_scan.py, plugin/tests/test_verify_alias.py
## Preflight
Changed in scope since this was planned (2026-11-06): CHANGELOG.md, plugin/lib/sampo/ambient.py, plugin/lib/sampo/cli.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: The ambient affected-test pass is now cached by working tree: when the close runs the same affected command on the same tree, in the same environment and within the gate cache window, it reuses the passing verdict instead of re-running the tests; no pass is written when an edit lands during the run. (T-3270)
TITLE: The close reuses an ambient affected-test pass on the same tree (T-3270)
LESSON: Key a cached verdict on everything that can change it (tree, command, environment, age), and refuse to write it when the input moved during the run.
NUMBERS: none measured: saves one affected run per close when the ambient pass is fresh
DOCS: none: internal cache, no verb changes
## Measurements
none measured: saves one affected run per close when the ambient pass is fresh
## Lessons
- Key a cached verdict on everything that can change it (tree, command, environment, age), and refuse to write it when the input moved during the run.
## Files touched
- plugin/tests/test_ambient.py
- plugin/lib/sampo/ambient.py
- plugin/lib/sampo/cli.py
