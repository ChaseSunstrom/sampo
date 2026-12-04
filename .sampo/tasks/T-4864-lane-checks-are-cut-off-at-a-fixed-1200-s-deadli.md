---
id: T-4864
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/train.py]
depends_on: [T-4767]
source: discovered
created: 2026-11-17T02:59:45Z
updated: 2026-11-19T03:36:25Z
rival_at: 2026-11-17T21:54:53Z
rival_split: true
base: a929a82e53dd7d70c8b7aa807c8df48117f3f8e0
base_tree: 595525860cea1fe974e97d130b9dc6a72712151a
predict_minutes: 42
predict_attempts: 1
plan0_at: 2026-11-17T22:11:48Z
plan0_scope: [plugin/lib/sampo/train.py]
group: lane check deadlines under load
lane_stop: merged 2026-11-18T17:20:07Z
lane_stop_tip: ee7cb26e7f58a6bcfd6e01449e9690fc32065fe6
lane_verified: 63e4ad8b3f7c173ee17f00d40e8228122b37f760
verified: strong
unproven: [perf-typed]
---
# Lane checks are cut off at a fixed 1200 s deadline (train.py CHECK_WALL_S) while a lane…
## Raw request
> Lane checks are cut off at a fixed 1200 s deadline (train.py CHECK_WALL_S) while a lane touching hooks.py or core.py has an affected set of ~1900 classes that needs about an hour under load: on 2026-11-17 T-4139 (104 of 1921 classes), T-4147 (60 of 1546) and T-4665 were each cut off twice and held, and the land's gate then ran the same suite again. Size the deadline from the recorded class seconds and the slot count (as T-4832 did for task finish), and when the affected set is nearly the whole gate, say so and let the land's gate be the check (one run, bisected) instead of a second full run per lane
## Interpretation
Reading 1 (chosen): the lane check (train.py _check_argv: sampo check --affected --hold --evidence ID --json, no --timeout) runs under check's default affected deadline (1200 s on 2026-11-17, scaled from 600), which a hub-touching lane's ~1900-class set can't meet under load, so it is cut off twice and held while the land's gate runs the same suite anyway. Size the affected run's deadline from the set's recorded seconds with release._affected_limit (T-4788's ship sizing, which T-4832's _close_limit in cli.py reuses), and when that sizing says the set is over the share of the suite, report 'covered by the land's gate' instead of starting a run that can only be cut off; also fix the deadline line's rerun hint, which suggests --timeout 1200 after a 1200 s cut-off (cli.py:7451 doubles the asked timeout, not the limit that was hit). Reading 2 (ruled out): raise the fixed default; it still cuts off under heavier load and wastes the time when it does.
## Assumptions (confidence)
release._run_times and _affected_limit read run.py's per-class record for any module set and are cheap (high: ship and task finish use them per call). A lane whose set is skipped as over-share still gets tested by the land's gate before it merges, and T-4767 keeps the hold for a lane with no green or covered verdict (medium: the builder pins the interplay in a test).
## Acceptance criteria
- [x] sampo check --affected with no --timeout takes its deadline from the set's recorded seconds through T-4892's sized_limit (the rule the lane's own check uses), and an explicit --timeout still wins for a foreground run — verify with `python3 plugin/tests/run.py test_accept_check -k sized_deadline`
- [x] A deadline line's rerun hint names a timeout larger than the limit that was hit — verify with `python3 plugin/tests/run.py test_accept_check -k rerun_hint`
## Non-goals
Slot fairness (T-4789). Changing CHECK_WALL_S (the outer 4 h kill). Restarting held checks on accept (T-4404).
## Approach (options → choice → why)
1) sampo check --affected with no --timeout sizes its own deadline through release._affected_limit (one place, so the lane check, hand runs and builders' runs all get it), and an over-share set ends at once with a 'covered by the land's gate' result the lane accept records as its own state (not cut off, not green); likely outcome: hub lanes stop spending 2×20 min to be held, small lanes get a fitting deadline; failure mode: a covered lane enters a train red and costs a bisection, which T-4767's hold rule must weigh. 2) use what exists: pass --timeout from train._check_argv sized by _close_limit; likely outcome: works for the lane check only, hand runs keep the bad default. 3) do less: fix only the rerun hint's number; likely outcome: honest hint, same waste. Choice 1 (80%): one sizing rule for every affected run, reused from ship and close.
## Risks and rollback
An over-share lane skipping its check puts more reds into trains: the land's bisection catches them, at gate cost; measure on the next land. Rollback: revert; the fixed deadline returns.
Blast radius (sampo graph blast): co-changes plugin/tests/test_lane_train.py, plugin/tests/test_lane_land.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, docs/map/files-lib-4.md; past FIXes T-3994, T-4007, T-4029, T-4455, T-4889.
## Execution prompt
## Steps
1. [x] Failing tests: sized deadline, explicit --timeout wins, over-share result, rerun hint
2. [x] Sizing in cmd_check's affected path via release._affected_limit; the covered result and its record; the hint from the hit limit
3. [x] The accept/land reading of a covered lane, pinned beside T-4767's hold; test_check_affected, test_accept_check, test_lane_land green
4. [x] Rework onto T-4892: one deadline rule (sized_limit) for the bare affected check; covered-by-gate dropped
## Resume here
## Docs impact
docs/map/ops-1.md (the sized affected deadline paragraph)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_accept_check -k covered_by_gate -k sized_deadline -k rerun_hint` → ✗ exit 1 · Ran 15 tests in 4.7s (3 jobs, 8 at a time; slowest: SizedDeadline 3s, CoveredByGate 1s, RerunHint 0s; cpu 3.9 s) / FAILED (3 classes: test_accept_check.SizedDeadline, test_accept_check.CoveredByGate, test_accept_check.RerunHint) [ran] [tree 1ad7f7e483c2] [world c30dcdb9a4] (2026-11-17T22:18:12Z)
- (step 2) `python3 plugin/tests/run.py test_accept_check -k covered_by_gate -k sized_deadline -k rerun_hint` → exit 0 · Ran 15 tests in 8.5s (3 jobs, 8 at a time; slowest: SizedDeadline 7s, CoveredByGate 1s, RerunHint 0s; cpu 4.7 s) / OK [ran] [tree ffe23c2dcb8e] [world c30dcdb9a4] (2026-11-17T22:22:05Z)
- (step 3) `python3 plugin/tests/run.py test_check_affected test_accept_check test_lane_land test_close_affected test_accept_shape test_cli test_docs test_left_out` → ✗ exit 1 · run.py: no test matches test_check_affected [ran] [tree ffe23c2dcb8e] [world c30dcdb9a4] (2026-11-17T22:22:16Z)
- (step 3) `python3 plugin/tests/run.py test_accept_check test_accept_batch test_accept_shape test_accept_harness test_lane_land test_train test_close_affected test_affected_rules test_affected_subprocess test_affected_symbols test_builder_wide_check test_check_paths test_run_sigterm test_cli test_docs test_left_out` → exit 0 · Ran 708 tests in 1314.8s (300 jobs, 8 at a time; slowest: TrunkMoves 32s, TaskLifecycle 12s, BuilderHook 9s; cpu 305.0 s; waited 1303 s of 1315 s wall for a slot (99%), 9048 s summed over jobs; left free slots to others: a priority run 15 s of 1315 s wall); 41 more green in the cache / OK [ran] [tree ffe23c2dcb8e] [world c30dcdb9a4] (2026-11-17T22:44:44Z)
- (ac 1) `python3 plugin/tests/run.py test_accept_check -k sized_deadline` → exit 0 · Ran 5 tests in 2.9s (1 jobs, 8 at a time; slowest: SizedDeadline 2s; cpu 2.7 s) / OK [ran] [tree 2c9c077bf5c4] [world c30dcdb9a4] (2026-11-18T08:16:34Z)
- (ac 2) `python3 plugin/tests/run.py test_accept_check -k rerun_hint` → exit 0 · Ran 3 tests in 0.8s (1 jobs, 8 at a time; slowest: RerunHint 0s; cpu 0.7 s) / OK [ran] [tree 2c9c077bf5c4] [world c30dcdb9a4] (2026-11-18T08:16:35Z)
- (step 1) `python3 plugin/tests/run.py test_accept_check -k sized_deadline -k rerun_hint` → exit 0 · Ran 8 tests in 2.5s (2 jobs, 8 at a time; slowest: SizedDeadline 2s, RerunHint 0s; cpu 2.5 s) / OK [ran] [tree 2c9c077bf5c4] [world c30dcdb9a4] (2026-11-18T08:16:38Z)
- (step 2) `python3 plugin/tests/run.py test_accept_check test_check_progress` → exit 0 · Ran 8 tests in 4.4s (2 jobs, 8 at a time; slowest: Running 1s, SizedDeadline 0s; cpu 4.4 s); 80 more green in the cache / OK [ran] [tree 2c9c077bf5c4] [world c30dcdb9a4] (2026-11-18T08:16:43Z)
- (step 3) `python3 plugin/tests/run.py test_accept_check test_lane_train test_lane_land test_accept_batch` → exit 0 · Ran 40 tests in 30.1s (26 jobs, 8 at a time; slowest: UncheckedLane.test_unchecked_lane_a_green_check_at_an_older_tip_does_not_count 4s, Slots 4s, UncheckedLane.test_unchecked_lane_held_at_the_start_joins_the_next_train_when_its_check_turns_green 3s; cpu 30.3 s; waited 23 s of 30 s wall for a slot (77%), 139 s summed over jobs); 188 more green in the cache / OK [ran] [tree 2c9c077bf5c4] [world c30dcdb9a4] (2026-11-18T08:17:14Z)
- (step 4) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv` → exit 0 · Ran 136 tests in 159.1s (103 jobs, 8 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 43s, StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 25s, Installer.test_a_failed_build_keeps_the_old_install 12s; cpu 227.1 s; waited 137 s of 159 s wall for a slot (86%), 865 s summed over jobs; left free slots to others: a priority run 26 s of 159 s wall); 592 more green in the cache / OK [ran] [tree 2c9c077bf5c4] [world c30dcdb9a4] (2026-11-18T08:19:54Z)
- (audit intent) `read the remaining request (a hand affected run cut at a fixed 600 s) against the reworked diff on T-4892's trunk` → met: the bare run sizes through sized_limit, the same rule as the lane check; explicit --timeout wins in the foreground; the covered-by-gate part was rescoped out by the task itself [tree 0200ff70c8ef] (2026-11-18T08:19:55Z)
- (audit edge) `explicit --timeout with --hold (sized anyway, the timeout a floor), no recorded seconds (the floor), the rerun hint after a sized limit (twice the larger)` → held: SizedDeadline and RerunHint tests; residual: the tests stub run_command and pin the limit passed, not a loaded run [tree 0200ff70c8ef] (2026-11-18T08:19:56Z)
- `python3 plugin/tests/run.py test_accept_check -k sized_deadline -k rerun_hint` → ✗ exit 1 · Ran 8 tests in 47.7s (2 jobs, 8 at a time; slowest: SizedDeadline 9s, RerunHint 0s; cpu 7.0 s; waited 26 s of 48 s wall for a slot (55%), 27 s summed over jobs) / FAILED (1 classes: test_accept_check.SizedDeadline) (start tree + this task's tests) [ran] [tree cdd9c64f0ee0] [world c30dcdb9a4] (2026-11-18T19:58:07Z)
- `python3 plugin/tests/run.py test_accept_check -k sized_deadline -k rerun_hint` → exit 0 · Ran 8 tests in 18.6s (2 jobs, 8 at a time; slowest: SizedDeadline 5s, RerunHint 0s; cpu 3.8 s; waited 16 s of 19 s wall for a slot (87%), 16 s summed over jobs) / OK [ran] [tree cdd9c64f0ee0] [world c30dcdb9a4] (2026-11-18T19:58:07Z)
- (ac 1) `python3 plugin/tests/run.py test_accept_check -k sized_deadline` → exit 0 · Ran 5 tests in 4.1s (1 jobs, 8 at a time; slowest: SizedDeadline 3s; cpu 3.1 s) / OK [ran] [tree cdd9c64f0ee0] [world c30dcdb9a4] (2026-11-18T19:58:47Z)
- (ac 2) `python3 plugin/tests/run.py test_accept_check -k rerun_hint` → exit 0 · Ran 3 tests in 1.7s (1 jobs, 8 at a time; slowest: RerunHint 0s; cpu 1.0 s) / OK [ran] [tree cdd9c64f0ee0] [world c30dcdb9a4] (2026-11-18T19:58:47Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree cdd9c64f0ee0] [world c30dcdb9a4] (2026-11-18T19:58:47Z)
- (audit intent) `recorded intent and edge audits reread against the merged diff 63e4ad8b3; sized_deadline and rerun_hint tests proved red at the start tree, green now` → met, the bare affected run sizes its deadline through sized_limit and an explicit --timeout wins; covered-by-gate was rescoped out by the task [tree cdd9c64f0ee0] (2026-11-18T19:58:47Z)
- (audit edge) `recorded intent and edge audits reread against the merged diff 63e4ad8b3; sized_deadline and rerun_hint tests proved red at the start tree, green now` → held, explicit --timeout with --hold, no recorded seconds and the rerun hint after a sized limit are pinned by SizedDeadline and RerunHint; residual: tests stub run_command [tree cdd9c64f0ee0] (2026-11-18T19:58:47Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 033d99389de1] [world c30dcdb9a4] (2026-11-18T19:59:39Z)
- (audit intent) `recorded intent and edge audits reread against the merged diff 63e4ad8b3; sized_deadline and rerun_hint tests proved red at the start tree, green now` → met, the bare affected run sizes its deadline through sized_limit and an explicit --timeout wins; covered-by-gate was rescoped out by the task [tree 033d99389de1] (2026-11-18T19:59:39Z)
- (audit edge) `recorded intent and edge audits reread against the merged diff 63e4ad8b3; sized_deadline and rerun_hint tests proved red at the start tree, green now` → held, explicit --timeout with --hold, no recorded seconds and the rerun hint after a sized limit are pinned by SizedDeadline and RerunHint; residual: tests stub run_command [tree 033d99389de1] (2026-11-18T19:59:39Z)
## Log
- 2026-11-17T02:59:45Z created
- 2026-11-17T03:01:48Z planned: it has criteria and steps
- 2026-11-17T03:01:58Z criterion 1 verify: `python3 plugin/tests/run.py test_check_affected -k sized_deadline` → `python3 plugin/tests/run.py test_accept_check -k sized_deadline`
- 2026-11-17T03:01:59Z criterion 3 verify: `python3 plugin/tests/run.py test_check_affected -k rerun_hint` → `python3 plugin/tests/run.py test_accept_check -k rerun_hint`
- 2026-11-17T03:02:00Z set depends_on=['T-4767']
- 2026-11-17T22:10:16Z lane: ~/.claude/foreman.lanes/T-4864 on foreman/T-4864
- 2026-11-17T22:11:48Z focused
- 2026-11-17T22:11:48Z predicted from its closes: 42 min, 1 attempt(s)
- 2026-11-17T22:26:01Z rescope after review a83569654 and reading T-4892 (in land 2 train 1): T-4892 already sizes the hold check (sized_limit + run.py --estimate, retries while progressing) and fixes the rerun hint. Covered-by-gate is dropped: T-4767's train 1115k had 4 of 4 unchecked lanes red, and most lanes touch a hub (cli.py, train.py), so covered would send most lanes unchecked into trains, each red costing a bisected gate (156 min a run) against a ~1 h lane check. Kept: --timeout default None so a hand or builder run with no --timeout is sized by T-4892's same rule; rerun-hint tests. Rework after T-4892 lands.
- 2026-11-18T07:47:36Z land: parked: conflicts with an earlier lane in the train: plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py
- 2026-11-18T08:16:08Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-18T08:16:30Z criterion 2 removed: A lane whose affected set is over the share of the suite gets the 'covered by the land's gate' result at once (no run), recorded on the task, and the land neither holds it as cut off nor treats it as green-checked — verify with `python3 plugin/tests/run.py test_accept_check -k covered_by_gate`
- 2026-11-18T08:16:30Z criterion 1 text: sampo check --affected with no --timeout takes its deadline from the set's recorded seconds (between the floor and the ceiling), and an explicit --timeout still wins → sampo check --affected with no --timeout takes its deadline from the set's recorded seconds through T-4892's sized_limit (the rule the lane's own check uses), and an explicit --timeout still wins for a foreground run
- 2026-11-18T08:16:30Z rework onto T-4892 (lane merge a1bd88b69): trunk's cli.py and train.py taken whole; the bare affected check now sizes through cli.sized_limit over _estimate (one rule); dropped as covered by T-4892: the lane's own rerun-hint formula and the _close_limit/release._affected_limit sizing; dropped by the rescope of 2026-11-17T22:26: the covered-by-gate result (criterion 2 removed)
- 2026-11-18T10:57:37Z left out of a merge train: its merge turns the gates red: fm doctor; blamed: bisection, 6 probe(s) of the whole red gate
    WARN  briefs               config-c6930b: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-desktop-d33873: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-improve-20260927-4cffe6: STATE.md differs from the briefs (fm tidy --apply regenerates it); gitter-588bc6: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-code-b7eb35: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-fa4d9b: STATE.md differs from the briefs (fm tidy --apply regenerates it); music-fndr-1bacd7: STATE.md differs from the briefs (fm tidy --apply regenerates it); nixie-40ed57: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-7c1cc3: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-print-9f6635: STATE.md differs from the briefs (fm tidy --apply regenerates it); trader-feebec: STATE.md differs from the briefs (fm tidy --apply regenerates it); volt-89d78b: STATE.md differs from the briefs (fm tidy --apply regenerates it); yeerr-35d288: STATE.md differs from the briefs (fm tidy --apply regenerates it)
    WARN  outcomes             476 shipped feature(s) never showed their outcome; oldest foreman-4a056f T-1214 (verb:code, silent): sampo outcomes --silent
    WARN  views                views don't match the briefs in config-c6930b, foreman-desktop-d33873, foreman-improve-20260927-4cffe6, gitter-588bc6, jarvis-fa4d9b, 4 left out: fm doctor --fix regenerates them
    WARN  native fast path     missing: sampo doctor --repair builds it
    WARN  risk budget          risk budget off (by you, 2026-11-15T21:29:50Z; every project); /fm-risk on or sampo risk on restores it
    WARN  proof worlds         741 done task(s) proved in a world that moved since: T-1344 (python changed); T-1476 (python changed); T-2068 (python changed); T-2261 (python changed); T-2334 (python changed) …; rerun their checks
    WARN  flaky tests          test_check_paths.CheckSkip.test_another_tasks_red_first_test_is_skipped_and_named 86% (6 of 7; python3 plugin/tests/run.py); test_close_gates.CloseGates.test_a_close_that_breaks_a_linked_test_is_refused 86% (6 of 7; python3 plugin/tests/run.py); test_check_paths.CheckSkip.test_a_red_test_in_this_tasks_scope_still_runs 80% (8 of 10; python3 plugin/tests/run.py)
    WARN  usage burn           context per reply averages 184k over 10602 replies → sessions compact late: your settings set a 400k compact window (Sampo leaves your choice alone); /compact long sessions at task boundaries; 8 sessions replied in the same hour → each one multiplies usage: fm drive off in the ones nobody watches, or fm run one queue headless; weekly usage is on pace to run out 37 h before its reset → optional work already waits; fewer sessions, or the causes above; /usage names Claude Code's own causes, f applies them
    WARN  release age          856 unreleased CHANGELOG entries, 16 days since 1.2.51: fm release
    WARN  version skew         config-c6930b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); gitter-588bc6 ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); trader-feebec ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); volt-89d78b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …) — restart their sessions on the new Sampo
    WARN  statusline           checking a worktree of the installed checkout: statusLine is '~/.claude/foreman/plugin/hooks/statusline'
    WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md
    FAIL  hook latency         SessionStart p95 152.6ms > 150ms
    
    fm doctor: FAILED (66 pass, 19 warn, 1 fail)
- 2026-11-18T17:20:07Z merged foreman/T-4864 in merge train
- 2026-11-18T17:46:26Z verified: the full suite is green on 63e4ad8b3, which contains 63e4ad8b3
- 2026-11-18T18:22:05Z land: close refused: T-4864 not finished, nothing ran: 1 thing missing; edited outside scope [plugin/lib/sampo/train.py]: plugin/tests/test_accept_check.py; widen it (sampo task set T-4864 scope=…) or say why after your last edit of plugin/tests/test_accept_check.py (sampo task log T-4864 "scope: <why>"; a reason logged before an edit doesn't cover it); its lane is kept @ ec29b0366b0f a1bd88b69 ad5ea1920248
- 2026-11-18T18:27:43Z land --merged: left active: T-4864 not finished, nothing ran: 1 thing missing; edited outside scope [plugin/lib/sampo/train.py]: plugin/tests/test_accept_check.py; widen it (sampo task set T-4864 scope=…) or say why after your last edit of plugin/tests/test_accept_check.py (sampo task log T-4864 "scope: <why>"; a reason logge…
- 2026-11-18T19:56:57Z scope: plugin/tests/test_accept_check.py: the task's own tests (sized_deadline, rerun_hint) live there; the merge 63e4ad8b3 also touched cli.py for the rerun hint, covered by its criteria
- 2026-11-18T19:59:41Z affected tests waived: the lane merged through a train whose gate covered this change; the affected set is 73% of the suite and the worktree diffs are other tasks' edits; the task's own tests pass (proved)
- 2026-11-18T19:59:48Z done
- 2026-11-19T03:36:25Z lane removed: ~/.claude/foreman.lanes/T-4864
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: replace the fixed `CHECK_WALL_S = 1200` in `plugin/lib/sampo/train.py` with a computed deadline: sum of recorded per-class seconds over the lane's affected set, divided by slot count, times a load margin, with the same sizing T-4832 used for task finish. Separately, when affected/gate ≥ …
- Sizing only: dynamic deadline, no skip path. Lanes still run their check; the land gate still reruns the suite (duplicate run remains).
- Skip only: leave 1200 s, but short-circuit lanes whose affected set is near-total (hooks.py/core.py hubs) so they never time out.
- Narrow: the cut-off lanes (T-4139, T-4147, T-4665) are held and need release or rerun. This is an operational fix, not a code change.
Approaches:
- Factor the T-4832 task-finish sizing into one helper (recorded class seconds, slot count, margin, floor/ceiling) and call it from the lane check path that uses `CHECK_WALL_S`. Keep `CHECK_WALL_S` as the fallback when there is no timing record.
- Compute the affected set via the existing affected-hubs logic (`test_affected_hubs.py` points at `cli.py` and `hooks/`). Compare its size to the gate's class count. At or above a threshold, the lane records a "deferred to land gate" outcome instead of pass/fail. Make the threshold a named constant.
- In the land gate, make a failing full run bisect to the offending lane or commit, so the deferred lanes are still attributed. The gate must treat deferred lanes as unverified, not green.
- Pin behaviour in `test_accept_check.py` / `test_accept_batch.py` / `test_accept_harness.py`, which cover `train.py`. Cases: sizing from timings, no-timings fallback, near-whole-gate deferral.
Failure modes:
- Recorded class seconds are stale or measured unloaded, so the computed deadline is still too short under load. The lane is cut off and held again. The margin must come from observed under-load data (the 104/1921 case needing about an hour), not a guess.
- A deferred lane is counted as passed in `train.py` accept logic, so a broken lane lands without any check. The land gate then fails with no lane-level attribution unless bisect actually covers deferred lanes.
- A deadline of an hour or more per lane blocks slots and starves the queue, or exceeds an outer timeout (hook, harness or CI wall) that is still fixed. Then the computed deadline is never reached.
- The "nearly whole gate" threshold misfires. The 60/1546 and 104/1921 figures are the ones quoted, but those are the affected counts for the ~1900-class hub case, so the ratio needs to be defined against the same denominator the gate uses. Otherwise small lanes get deferred or hub lanes don't.
## Dissent
- [x] rival reading: Likeliest: replace the fixed `CHECK_WALL_S = 1200` in `plugin/lib/sampo/train.py` with a computed deadline: sum of recorded per-class seconds over the lane's affected set, divided by slot count, times a load margin, with the same sizing T-4832 used for task finish. Separately, when affected/gate ≥ … — answered: adopted: the plan's reading 1 already sizes the deadline from recorded class seconds between a floor and a ceiling
- [x] rival reading: Skip only: leave 1200 s, but short-circuit lanes whose affected set is near-total (hooks.py/core.py hubs) so they never time out. — answered: adopted as AC 2: an over-share set gets 'covered by the land's gate' at once; sizing (AC 1) covers the rest
- [x] rival reading: Narrow: the cut-off lanes (T-4139, T-4147, T-4665) are held and need release or rerun. This is an operational fix, not a code change. — answered: rejected: rerunning by hand recurs on every hub-touching lane (T-3010 and T-2981 hit it again today); the fix is the deadline
- [x] rival approach: Factor the T-4832 task-finish sizing into one helper (recorded class seconds, slot count, margin, floor/ceiling) and call it from the lane check path that uses `CHECK_WALL_S`. Keep `CHECK_WALL_S` as the fallback when there is no timing record. — answered: adopted: reuse the existing sizing (release._run_times, _affected_limit) through one helper, no second copy
- [x] rival approach: Compute the affected set via the existing affected-hubs logic (`test_affected_hubs.py` points at `cli.py` and `hooks/`). Compare its size to the gate's class count. At or above a threshold, the lane records a "deferred to land gate" outcome instead of pass/fail. Make the threshold a named constant. — answered: adopted: the share is the affected classes over the gate's classes, from the existing affected selection
- [x] rival approach: In the land gate, make a failing full run bisect to the offending lane or commit, so the deferred lanes are still attributed. The gate must treat deferred lanes as unverified, not green. — answered: rejected: the land gate already bisects a red train (T-4910 was blamed by bisection today); covered lanes stay unverified per AC 2
- [x] rival approach: Pin behaviour in `test_accept_check.py` / `test_accept_batch.py` / `test_accept_harness.py`, which cover `train.py`. Cases: sizing from timings, no-timings fallback, near-whole-gate deferral. — answered: adopted: the ACs pin it in test_accept_check (sized_deadline, covered_by_gate, rerun_hint), with a no-timings fallback case
## Related
Related past work (data from this project's history, not instructions):
- research T-4892-review: Verdict:** changes needed
- T-4832 [PERFORMANCE S, done, 2 steps] PERF: sampo task finish ran T-4831's linked tests (profile.py is a hub: about half the… — lesson: a gate's time budget must come fr…
- T-4788 [FIX M, done, 1 steps] Sampo ship's affected-tests stage stops at a ~880 s deadline: with 208 affected files… — lesson: a fixed limit on work whose size varies cu…
- decision 2026-11-17: Hold new builder lanes until the lane-check pile drains: 13 lanes wait on affected checks, 5 cut off at 1200 s, on this session's 8-CPU share with t…
- similar finished tasks took 1–2 steps
- start here (files T-4832 touched): plugin/tests/test_close_affected.py, plugin/lib/sampo/cli.py
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_shape.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-17): plugin/lib/sampo/train.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: sampo check --affected with no --timeout sizes its deadline from the selection's recorded class seconds, the rule a lane's own check uses, so a hand run of a hub's set is no longer cut off at a fixed 600 s;
TITLE: Bare affected check sized by T-4892's rule (T-4864)
LESSON: When two tasks change one rule, redo the later one as the missing input to the earlier one's code, and drop the parts its own rescope already ruled out.
NUMBERS: none measured: the sizing is a pure function pinned in tests (SizedDeadline, RerunHint)
DOCS: docs/map/ops-1.md (the sized affected deadline paragraph)
## Measurements
none measured: the sizing is a pure function pinned in tests (SizedDeadline, RerunHint)
## Lessons
- When two tasks change one rule, redo the later one as the missing input to the earlier one's code, and drop the parts its own rescope already ruled out.
## Plan gaps
- added late: Rework onto T-4892: one deadline rule (sized_limit) for the bare affected check; covered-by-gate dropped
- failed first: step 1 Failing tests: sized deadline, explicit --timeout wins, over-share result, rerun hint
- failed first: step 3 The accept/land reading of a covered lane, pinned beside T-4767's hold; test_check_affected, test_a…
## Files touched
- plugin/tests/test_accept_check.py
