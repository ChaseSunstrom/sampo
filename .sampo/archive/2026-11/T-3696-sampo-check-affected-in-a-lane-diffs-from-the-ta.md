---
id: T-3696
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-07T18:49:24Z
updated: 2026-11-08T20:37:32Z
base: 5eca25c4bf631a2a9bdd4331b18654494725cbf3
base_tree: 673f04ab6c3f87a3e243253b800af6cc1f02a9a7
predict_minutes: 8
predict_attempts: 1
plan0_at: 2026-11-07T18:52:57Z
plan0_scope: []
builder_returned: 2026-11-07T19:09:13Z
lane_stop: merged 2026-11-07T23:22:29Z
inferred_deps: [T-3659]
inferred_why: T-3659: named in its request
group: sampo check affected output and scope
lane_verified: ae02fd2d86ce62fe15dbd953c56c09cc40005089
verified: ok
unproven: [docs, perf-typed, ui-unshot]
---
# Sampo check --affected in a lane diffs from the task's start commit (cli.affected:…
## Raw request
> sampo check --affected in a lane diffs from the task's start commit (cli.affected: c.task_base), so once a builder merges foreman/build into its lane every file build changed since counts as the lane's and its affected run grows to ~400 modules (T-3659's check at 12:50 used ~21 sampled cores); diff from the merge-base with the main checkout's branch, so only the lane's own changes select tests
## Interpretation
Reading 1 (chosen): only the test selection (cli.affected with no explicit since: fm check --affected, the ambient runner, a close run in a lane) diffs from the newer of the task's start commit and the merge-base of HEAD with the main checkout's HEAD, when the checkout is a linked worktree; the main checkout and every since= caller (train probes, ship, the train's affected gate) are unchanged. Reading 2 (ruled out): change core.task_base itself, because audits, scope checks, stale_refs and commit_task want the task's own start (and its focus snapshot tree), and the main checkout must keep its behaviour.
## Assumptions (confidence)
## Acceptance criteria
- [x] A lane that merged main's branch selects only its own changes' tests; the main checkout and a checkout with no main worktree keep the task base — verify with `nice -n 19 python3 plugin/tests/run.py test_affected_rules`
- [x] The train, ship and affected-hub selection tests stay green (since= callers unchanged) — verify with `nice -n 19 python3 plugin/tests/run.py test_affected_hubs test_affected_symbols test_finished_lanes_batch`
## Non-goals
## Approach (options → choice → why)
1) core.lane_base(root, b): in a linked worktree, the merge-base of HEAD and the main checkout's HEAD when it strictly descends from the task's start commit, else task_base; affected uses it when since is None. likely outcome: a lane that merged build selects only its own files' tests; fails if: main's HEAD is behind the lane's merge (then the merge-base is older and it falls back, no worse than today). 2) use what exists: merged_in and _theirs drop the files of 'Merge T-' commits; misses build's direct commits (forward fixes, re-lands), costs a diff per merge commit and drops files the lane also edited. 3) do less: re-stamp the task base when the lane merges build; misses a manual merge. Choice 1 (90%): one helper, three extra calls, catches any merge of main's branch.
## Risks and rollback
Risk: a lane whose own commits already landed in build (merge-base = its own commit) stops selecting those commits' tests; the train gated them. Rollback: revert the commit; affected goes back to task_base.
## Execution prompt
## Steps
1. [x] Measure before: selected modules on a real lane that merged build (T-3603's lane)
2. [x] Red-first tests in test_affected_rules: merged build file excluded, own file kept, no main worktree falls back
3. [x] core.lane_base and cli.affected use it when no since is given
4. [x] Measure after on the same lane; affected check
## Resume here
<!-- auto -->
- 2026-11-07T19:02:34Z steps 4/4 done
- git: worktree-agent-a9a7d05858485d23d; 3 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/tests/test_affected_rules.py
- touched since last checkpoint: .fm-scratch/count.py, .fm-scratch/runin.py, plugin/tests/test_affected_rules.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py, .fm-scratch/dbg.py
## Docs impact
docs/map/ops-1.md (updated in the diff)
## Verification evidence
- (step 1) `nice -n 19 python3 .fm-scratch/count.py .fm-scratch/lane 176946a5a` → exit 0 · base=176946a5a changed=41 modules=104 select_cpu=3.60s wall=9.03s [ran] [tree 187c850efd8c] [world 2f1906870a] (2026-11-07T18:55:04Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 nice -n 19 python3 plugin/tests/run.py test_affected_rules` → ✗ exit 1 · Ran 3 tests in 8.6s (3 jobs, 16 at a time; slowest: AffectedLaneBase.test_no_main_worktree_or_the_main_checkout_keeps_the_task_base 5s, AffectedLaneBase.test_a_lane_that_merged_main_selects_only_its_o [ran] [tree 8c427228f388] [world 2f1906870a] (2026-11-07T18:56:34Z)
- (step 3) `FOREMAN_NO_TEST_CACHE=1 nice -n 19 python3 plugin/tests/run.py test_affected_rules` → exit 0 · Ran 3 tests in 7.7s (2 jobs, 16 at a time; slowest: AffectedLaneBase 6s, AffectedRules 2s) / OK [ran] [tree 747140864571] [world 2f1906870a] (2026-11-07T18:57:21Z)
- (step 4) `nice -n 19 python3 .fm-scratch/count.py .fm-scratch/lane 176946a5a --lane` → exit 0 · base=0c99af26a92f changed=6 modules=21 select_cpu=2.23s wall=13.37s [ran] [tree 747140864571] [world 2f1906870a] (2026-11-07T18:58:37Z)
- (step 4) `measure.py (subreaper CPU-s) over the after selection's command, run once in a detached worktree at T-3603's lane tip 00d012192, FOREMAN_NO_TEST_CACHE=1, nice 19; the before selection was counted, not run (user: count only)` → T-3603 lane (merged build 0c99af26a over start 176946a5a): changed files 41 -> 6, selected modules 104 -> 21, selection CPU 3.6-5.7 s -> 2.2 s; after run 247 CPU-s (190 s wall, 709 py tests + 181 foreman-ui tests, all green) [tree 747140864571] (2026-11-07T18:58:42Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_cli test_close_affected test_core test_doctor test_left_out test_louhi_models test_mint test_models test_models_systemone test_redefinitions test_rename_aliases test_rename_scan test_suite_hygiene test_verify_alias test_verify_unittest_form && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 181 tests across 6 files. [22.93s] [ran] [tree 747140864571] [world 2f1906870a] (2026-11-07T19:01:35Z)
- (ac 1) `nice -n 19 python3 plugin/tests/run.py test_affected_rules` → exit 0 · Ran 0 tests in 0.7s (0 jobs, 16 at a time; slowest: ); 3 more green in the cache / OK [ran] [tree 747140864571] [world 2f1906870a] (2026-11-07T19:01:45Z)
- (ac 2) `nice -n 19 python3 plugin/tests/run.py test_affected_hubs test_affected_symbols test_finished_lanes_batch` → exit 0 · Ran 7 tests in 29.1s (4 jobs, 16 at a time; slowest: AffectedHubs 4s, FinishedLanesBatch.test_the_same_ids_as_the_per_lane_calls 1s, FinishedLanesBatch.test_a_new_tip_main_or_index_is_read_again 1s); [ran] [tree 747140864571] [world 2f1906870a] (2026-11-07T19:02:15Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_ambient test_board_export test_bookkeeping test_bus test_cli test_close_affected test_code test_core test_design_tokens test_docs test_docsdrift test_doctor test_doctrace test_exam test_find test_genesis test_goal test_hooks test_inbox_spec test_lanes test_left_out test_library test_louhi_models test_mcp test_mint test_models test_models_systemone test_moons_scale test_parallel test_proof test_redefinitions test_rename_aliases test_rename_scan test_run_cache test_scaffold test_session_fixes test_showpieces test_site_build test_small_cards test_snapshots test_suite_hygiene test_ui_signals test_verify_alias test_verify_unittest_form && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 181 tests across 6 files. [62.54s] [ran] [tree 081c463e0bd3] [world 2f1906870a] (2026-11-07T19:08:52Z)
- (audit self) `Read the merged diff (ae02fd2d8^1..ae02fd2d8: core.py lane_base, cli.py affected, test_affected_rules.py, docs/map/ops-1.md): affected() uses lane_base only when no since is passed, so train, ship and every since= caller are unchanged; lane_base returns the merge-base of HEAD and the main checkout's HEAD only when it differs from the start commit and descends from it, else task_base, and the main checkout (no main worktree) or a missing base falls back to task_base; every git call has a 10 s timeout. Edge: a lane whose own commits already landed in build selects no tests for them, the recorded risk (the train gates them). Tests cover merged-build file excluded, own file kept, no main worktree; AC1 and AC2 runs are green.` → no issues [tree 281b9f00f686] (2026-11-08T04:23:36Z)
- (audit adversary) `Read git diff M^1 M (core.lane_base, cli.affected); read the git calls` → clean: lane_base runs git via _git with argv lists (no shell), only on refs from the task brief and rev-parse output; falls back to task_base; no secrets, hashing or deserialization [tree 2e10ced241f2] (2026-11-08T15:37:59Z)
- (audit self) `Read the merge diff: core.lane_base (merge-base of lane HEAD and main HEAD, used only when it descends from the task start commit, else task_base), cli.affected using it only when since is absent, 3 new tests in test_affected_rules, ops-1.md line` → no issues [tree 5c36e2e359fd] (2026-11-08T17:58:11Z)
- (audit adversary) `Tried hostile inputs against lane_base: it reaches git only through _git with argv lists (no shell=True, no string interpolation); refs come from the brief's base field and rev-parse output of the local repo; a forged or garbage base makes merge-base/--is-ancestor fail, which falls to task_base; no fetch, http, hashing or file writes added. The security-sensitive match in the diff is existing git plumbing, not new exec surface` → held: no injection path, falls back safely [tree 5c36e2e359fd] (2026-11-08T17:58:11Z)
- (audit edge) `no main worktree or the main checkout itself keeps task_base (tested); a lane that never merged main gives mb == start so task_base; start not an ancestor of mb gives task_base; empty rev-parse output skips the merge-base call` → no issues [tree 5c36e2e359fd] (2026-11-08T17:58:11Z)
- (ac 1) `nice -n 19 python3 plugin/tests/run.py test_affected_rules` → exit 0 · Ran 0 tests in 0.8s (0 jobs, 16 at a time; slowest: ; cpu 0.7 s); 3 more green in the cache / OK [ran] [tree 7f144a8ac9d0] [world 3c28630d6b] (2026-11-08T20:37:13Z)
- (ac 2) `nice -n 19 python3 plugin/tests/run.py test_affected_hubs test_affected_symbols test_finished_lanes_batch` → exit 0 · Ran 29 tests in 3.5s (27 jobs, 16 at a time; slowest: FinishedLanesBatch 1s, AffectedSymbols.test_a_record_from_before_function_keys_adds_nothing 1s, AffectedSymbols.test_a_changed_import_pulls_in_the [ran] [tree 7f144a8ac9d0] [world 3c28630d6b] (2026-11-08T20:37:13Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree 7f144a8ac9d0] [world 3c28630d6b] (2026-11-08T20:37:13Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2e36c41be)` → as recorded before the merge, after lane tip 2e36c41be [tree 7f144a8ac9d0] (2026-11-08T20:37:13Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2e36c41be)` → as recorded before the merge, after lane tip 2e36c41be [tree 7f144a8ac9d0] (2026-11-08T20:37:13Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2e36c41be)` → as recorded before the merge, after lane tip 2e36c41be [tree 7f144a8ac9d0] (2026-11-08T20:37:13Z)
## Log
- 2026-11-07T18:49:24Z created
- 2026-11-07T18:52:53Z planned: it has criteria and steps
- 2026-11-07T18:52:55Z set approved=True
- 2026-11-07T18:52:57Z focused
- 2026-11-07T18:52:57Z predicted from its closes: 8 min, 1 attempt(s)
- 2026-11-07T23:22:29Z merged worktree-agent-a9a7d05858485d23d in merge train
- 2026-11-08T00:57:32Z verified: the full suite is green on 4d3cb0cb2, which contains ae02fd2d8
- 2026-11-08T17:58:12Z close-prep: fresh self+adversary+edge audits, Docs impact
- 2026-11-08T20:37:22Z done
- 2026-11-08T20:37:32Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a9a7d05858485d23d
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3566 [PERFORMANCE M, done, 3 steps] Every close still reruns its linked tests (135-399 s each; T-3082 211 s, T-3321 399 s,… — lesson: A check that reuses another step'…
- T-2784 [FIX M, done, 3 steps] fm task finish answers only for the task's own changes when other lanes merge while it is focused: files a merge commit of another task's l…
- T-3596 [FEATURE M, done, 1 steps] PERFORMANCE merge latency (user 2026-11-06 21:40: why is merging still so slow): a… — lesson: Measure which phase of a merge is slow be…
- decision 2026-11-06: Post-merge suite back on (supersedes the pause): a close runs only its criteria and affected tests, not the full suite, so the post-merge run is the…
## Close fields
CHANGELOG: `sampo check --affected` in a lane that merged the main branch now picks tests only for the lane's own changes, not for every file the main branch changed meanwhile, so the run is much smaller. (T-3696)
TITLE: check --affected in a lane diffs from the merge with main, not the task start (T-3696)
LESSON: A test-selection base must follow where the branch's own work starts after it merges main, or every merge makes the selection grow to the whole tree.
NUMBERS: selected test modules: 104 → 21; changed files: 41 → 6; selection CPU: 3.6-5.7 s → 2.2 s (T-3603's real lane that merged build; before counted, after measured with measure.py, nice 19)
DOCS: docs/map/ops-1.md (updated in the diff)
## Measurements
selected test modules: 104 → 21; changed files: 41 → 6; selection CPU: 3.6-5.7 s → 2.2 s (T-3603's real lane that merged build; before counted, after measured with measure.py, nice 19)
## Lessons
- A test-selection base must follow where the branch's own work starts after it merges main, or every merge makes the selection grow to the whole tree.
## Plan gaps
- failed first: step 2 Red-first tests in test_affected_rules: merged build file excluded, own file kept, no main worktree…
## Files touched
- .fm-scratch/count.py
- .fm-scratch/runin.py
- plugin/tests/test_affected_rules.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/cli.py
- .fm-scratch/dbg.py
- docs/map/ops-1.md
- docs/board.md
- plugin/lib/fmboard.py
- plugin/lib/sampo/board.py
- plugin/lib/sampo/doors.py
- plugin/lib/sampo/louhi.py
- plugin/lib/sampo/map.py
- plugin/lib/sampo/steer.py
- plugin/tests/fixtures/live/snap-1.json
- plugin/tests/fixtures/live/snap-2.json
- plugin/tests/fixtures/live/snap-3.json
- plugin/tests/fixtures/live/snap-4.json
- plugin/tests/fixtures/live/snap-5.json
- plugin/tests/test_affected_symbols.py
- plugin/tests/test_exam_smith_findings.py
- plugin/tests/test_guard_debris.py
- plugin/tests/test_judgment.py
- plugin/tests/test_smith_small.py
- plugin/web/live/board-tokens.json
- plugin/web/live/index.html
- plugin/web/live/live.css
