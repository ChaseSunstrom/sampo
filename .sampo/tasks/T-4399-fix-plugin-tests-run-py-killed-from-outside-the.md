---
id: T-4399
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-11T21:37:17Z
updated: 2026-11-17T08:43:07Z
builder_model: haiku
base: 58342fb7a5e87cb745a04d473c5fc0b40eecf187
base_tree: 94bc9133ab5cfd30a40dd4fa54627bb40fe3a118
predict_minutes: 20
predict_attempts: 1
plan0_at: 2026-11-15T23:31:50Z
plan0_scope: []
builder_returned: 2026-11-16T16:44:07Z
lane_stop: merged 2026-11-16T18:30:41Z
lane_verified: 7f9ffe5e9a70a7a6e8ecf96b5b15b2b115eb79b3
verified: strong
unproven: [docs]
---
# FIX: plugin/tests/run.py killed from outside (the shell's timeout, exit 143) prints…
## Raw request
> FIX: plugin/tests/run.py killed from outside (the shell's timeout, exit 143) prints nothing: builders wrap it in timeout N and pipe to tail, and a run that was slow under load dies silent (3 in the 2026-11-11 friction digest, more in builder reports). A SIGTERM handler does what --deadline does: the running classes and their stacks, the classes already green, then exit 143; test: spawn run.py on a sleeping class, send SIGTERM, assert the output names it
## Interpretation
1) (chosen) plugin/tests/run.py has its own --deadline: at it, running classes are killed with their stacks, the classes that never started are named and the summary is printed. Agents wrap the run in the shell's timeout instead (timeout 110 python3 plugin/tests/run.py … | tail -6): SIGTERM kills the runner at once, the children are left to die or linger, nothing is printed, and tail shows an empty result (exit 143; three in the 2026-11-11 friction digest, more in builder reports that day). On SIGTERM (and SIGINT) the runner now does what its deadline does, at once: stops starting classes, kills the running ones with their stacks, prints the summary it has (green, failed, still running, not started) with one line saying it was ended from outside and how long it had run, records nothing as green that did not finish, and exits 143 (130 for SIGINT).
2) Tell agents to use --deadline in the builder prompt only: ruled out as the whole fix, the next agent wraps it anyway; the brief gains the line as well.
3) Catch SIGKILL: impossible; said in the docs line.
## Assumptions (confidence)
## Acceptance criteria
- [x] run.py on a class that sleeps, sent SIGTERM, exits 143 within a few seconds having printed the class as still running, the classes not started and one line that the run was ended from outside; its child processes are gone; the run's record marks no unfinished class green — verify with `python3 plugin/tests/run.py test_run_sigterm -k names_the_running_class -k children_gone -k nothing_green`
- [x] SIGINT does the same with exit 130; a second signal during the report ends at once; a run that finishes normally is unchanged — verify with `python3 plugin/tests/run.py test_run_sigterm -k sigint -k second_signal -k normal_run_unchanged`
- [x] the runner's own suites stay green — verify with `python3 plugin/tests/run.py test_run_sigterm test_run test_run_join test_run_record`
## Non-goals
## Approach (options → choice → why)
Choice 1 on 3 (80%): reuse the deadline's path.
1) the signal handler moves the run's deadline to now, so the loop that already kills running classes with their stacks and names the unstarted ones does the work; fails if: the main thread is blocked where a Python signal handler cannot run (then a wake-up pipe or a flag the pool loop polls).
2) use what exists: the --deadline path (run_one, _run_one's kill with stacks, NOT_STARTED, summary_notes), the record's not_run list; likely outcome: about 30 lines.
3) a separate report written from inside the handler: fails if: it prints from a signal context while the pool holds a lock.
4) do less: only the builder prompt's line: fails if: any other caller wraps it in timeout.
## Risks and rollback
A handler that hangs would make the runner unkillable by SIGTERM: the default handler is restored first, so a second signal always ends it, and a test holds that. Rollback: git revert of the lane's merge.
## Execution prompt
## Steps
1. [x] failing tests in a new plugin/tests/test_run_sigterm.py: a temp tests folder with one sleeping class and one quick one, run.py spawned as a subprocess on it (as test_run.py spawns it), the signal sent once the sleeping class has started
2. [x] run.py: a handler installed in main for SIGTERM and SIGINT that sets the run's end to now through the path --deadline already takes (no second report path), restores the default handler so a second signal ends at once, and the exit code
3. [x] plugin/agents/fm-builder.md and the docs/map line for run.py: use --deadline S, and what an outside kill now prints
## Resume here
<!-- auto -->
- 2026-11-15T23:59:59Z step 1/3: failing tests in a new plugin/tests/test_run_sigterm.py: a temp tests folder with one sleeping class and one quick one, run.py spawned as a subprocess on it (as test_run.py spawns it), the signal sent once the sleeping class has started
- git: worktree-agent-aef76cb50576de37a; 2 uncommitted: plugin/tests/run.py, plugin/tests/test_run_sigterm.py
- touched since last checkpoint: docs/map/ops-1.md, plugin/agents/fm-builder.md, plugin/tests/run.py, plugin/tests/test_run_sigterm.py
## Docs impact
docs/map/ops-1.md, plugin/agents/fm-builder.md (use --deadline S; what an outside kill prints)
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_run_sigterm` → ✗ exit 1 · Ran 6 tests in 155.1s (1 jobs, 8 at a time; slowest: SigtermRun 69s; cpu 6.1 s) / FAILED (1 classes: test_run_sigterm.SigtermRun) [ran] [tree 50c4a52f1437] [world c30dcdb9a4] (2026-11-15T23:37:22Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_run_sigterm -k names_the_running_class -k children_gone -k nothing_green` → exit 0 · Ran 4 tests in 2.0s (4 jobs, 8 at a time; slowest: SigtermRun.test_sigterm_leaves_nothing_green 1s, SigtermRun.test_sigterm_children_gone 1s, SigtermRun.test_sigint_exits_130_and_names_the_running_class 1s; cpu 1.8 s) / OK [ran] [tree f14dfc7a14e7] [world c30dcdb9a4] (2026-11-15T23:40:46Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_run_sigterm -k sigint -k second_signal -k normal_run_unchanged` → exit 0 · Ran 3 tests in 2.6s (3 jobs, 8 at a time; slowest: SigtermRun.test_second_signal_ends_at_once 1s, SigtermRun.test_sigint_exits_130_and_names_the_running_class 1s, SigtermRun.test_normal_run_unchanged 1s; cpu 1.7 s) / OK [ran] [tree f14dfc7a14e7] [world c30dcdb9a4] (2026-11-15T23:40:52Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_run_sigterm test_run test_run_join test_run_record` → exit 0 · Ran 340 tests in 49.9s (149 jobs, 8 at a time; slowest: PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 16s, SuiteSlot.test_the_switch_skips_the_slot_and_a_wait_runs_out_beside_the_holder 9s, Scenario.test_the_off_switch_is_todays_runner 8s; cpu 131.1 s; waited 37 s of 50 s wall for a slot (74%), 74 s summed over jobs) / OK [ran] [tree 958d52a948d0] [world c30dcdb9a4] (2026-11-15T23:42:01Z)
- (step 4) `nice -n 10 python3 plugin/tests/run.py test_run_sigterm test_run test_run_join test_run_record` → exit 0 · Ran 341 tests in 274.6s (141 jobs, 8 at a time; slowest: PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 9s, SuiteSlot.test_the_switch_skips_the_slot_and_a_wait_runs_out_beside_the_holder 9s, Scenario.test_the_off_switch_is_todays_runner 8s; cpu 123.4 s; waited 258 s of 275 s wall for a slot (94%), 1823 s summed over jobs) / OK [ran] [tree 964b88e6af42] [world c30dcdb9a4] (2026-11-16T00:05:31Z)
- (step 5) `nice -n 10 python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv` → exit 0 · Ran 114 tests in 24.0s (60 jobs, 8 at a time; slowest: Join 7s, Hang 5s, Looking 5s; cpu 51.0 s; waited 10 s of 24 s wall for a slot (43%), 21 s summed over jobs); 393 more green in the cache / OK [ran] [tree 964b88e6af42] [world c30dcdb9a4] (2026-11-16T00:06:45Z)
- (step 6) `nice -n 10 python3 plugin/tests/run.py test_run_sigterm test_run test_run_join test_run_record test_slot_priority test_slots test_run_lend test_run_small_slot` → exit 0 · Ran 447 tests in 153.2s (180 jobs, 8 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 24s, Stream.test_the_post_merge_verify_does_not_sit_at_zero_jobs_beside_a_stream_of_ordinary_runs 18s, Stream.test_a_priority_run_keeps_more_than_half_the_pool_beside_two_streams_of_short_runs 12s; cpu 208.5 s; waited 144 s of 153 s wall for a slot (94%), 865 s summed over jobs) / OK [ran] [tree c5fbec9fb048] [world c30dcdb9a4] (2026-11-16T16:43:52Z)
- `python3 plugin/tests/run.py test_run_sigterm` → ✗ exit 1 · not run (deadline): 1 / not run class: test_run_sigterm.SigtermRun.test_quoted_deadline_line_in_a_red_class_is_a_failure (start tree + this task's tests) [ran] [tree 87eb86c04912] [world c30dcdb9a4] (2026-11-16T18:33:37Z)
- `python3 plugin/tests/run.py test_run_sigterm` → exit 0 · Ran 0 tests in 1.2s (0 jobs, 8 at a time; slowest: ; cpu 1.0 s); 7 more green in the cache / OK [ran] [tree 87eb86c04912] [world c30dcdb9a4] (2026-11-16T18:33:37Z)
- (ac 1) `python3 plugin/tests/run.py test_run_sigterm -k names_the_running_class -k children_gone -k nothing_green` → exit 0 · Ran 4 tests in 1.5s (4 jobs, 8 at a time; slowest: SigtermRun.test_sigterm_children_gone 1s, SigtermRun.test_sigterm_leaves_nothing_green 1s, SigtermRun.test_sigterm_names_the_running_class_and_its_unstarted_ones 1s; cpu 1.3 s) / OK [ran] [tree 87eb86c04912] [world c30dcdb9a4] (2026-11-16T18:34:18Z)
- (ac 2) `python3 plugin/tests/run.py test_run_sigterm -k sigint -k second_signal -k normal_run_unchanged` → exit 0 · Ran 3 tests in 1.8s (3 jobs, 8 at a time; slowest: SigtermRun.test_second_signal_ends_at_once 1s, SigtermRun.test_sigint_exits_130_and_names_the_running_class 1s, SigtermRun.test_normal_run_unchanged 0s; cpu 1.1 s) / OK [ran] [tree 87eb86c04912] [world c30dcdb9a4] (2026-11-16T18:34:18Z)
- (ac 3) `python3 plugin/tests/run.py test_run_sigterm test_run test_run_join test_run_record` → exit 0 · Ran 70 tests in 30.2s (36 jobs, 8 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 20s, Stream.test_the_post_merge_verify_does_not_sit_at_zero_jobs_beside_a_stream_of_ordinary_runs 16s, Stream.test_a_priority_run_keeps_more_than_half_the_pool_beside_two_streams_of_short_runs 11s; cpu 142.4 s; waited 19 s of 30 s wall for a slot (64%), 20 s summed over jobs); 730 more green in the cache / OK [ran] [tree 87eb86c04912] [world c30dcdb9a4] (2026-11-16T18:34:18Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_run_sigterm` → exit 0 · Ran 0 tests in 1.1s (0 jobs, 8 at a time; slowest: ; cpu 0.9 s); 7 more green in the cache / OK [ran] [tree 87eb86c04912] [world c30dcdb9a4] (2026-11-16T18:34:18Z)
- (audit intent) `self: one reviewer (T-4399-review.md): nothing can print green, exit 0 or record ok:true after a signal; its MEDIUM (a drawn class's rerun dropping the cache after a kill) and LOW items (handlers set before main's readers, ENDED text test) fixed in 1f842fbcd; the run.py conflict with T-4789 resolved in 5afb86294 keeping both; train 1116e's gate passed with it merged` → run.py ended from outside (SIGTERM from a shell timeout, SIGINT) ends as --deadline does: the running classes are killed and named, the rest not run, one line says it was ended from outside, and it exits 143 or 130 [tree 87eb86c04912] (2026-11-16T18:34:18Z)
- (audit adversary) `self: one reviewer (T-4399-review.md): nothing can print green, exit 0 or record ok:true after a signal; its MEDIUM (a drawn class's rerun dropping the cache after a kill) and LOW items (handlers set before main's readers, ENDED text test) fixed in 1f842fbcd; the run.py conflict with T-4789 resolved in 5afb86294 keeping both; train 1116e's gate passed with it merged` → a partial run never reads as a pass: no green line, no exit 0, no ok:true record and no cache entry from a class cut by the signal; a second signal ends it at once [tree 87eb86c04912] (2026-11-16T18:34:18Z)
- (audit edge) `self: one reviewer (T-4399-review.md): nothing can print green, exit 0 or record ok:true after a signal; its MEDIUM (a drawn class's rerun dropping the cache after a kill) and LOW items (handlers set before main's readers, ENDED text test) fixed in 1f842fbcd; the run.py conflict with T-4789 resolved in 5afb86294 keeping both; train 1116e's gate passed with it merged` → a signal during the drawn-class rerun, during --last or --held, or before the first class starts is handled the same way; the fair-share slot notes from T-4789 still print beside the ended label [tree 87eb86c04912] (2026-11-16T18:34:18Z)
- (audit self) `self: one reviewer (T-4399-review.md): nothing can print green, exit 0 or record ok:true after a signal; its MEDIUM (a drawn class's rerun dropping the cache after a kill) and LOW items (handlers set before main's readers, ENDED text test) fixed in 1f842fbcd; the run.py conflict with T-4789 resolved in 5afb86294 keeping both; train 1116e's gate passed with it merged` → no findings [tree 87eb86c04912] (2026-11-16T18:34:18Z)
## Log
- 2026-11-11T21:37:17Z created
- 2026-11-11T21:43:31Z planned: it has criteria and steps
- 2026-11-15T22:45:14Z 2026-11-15: not launched: both builder lanes are busy (T-4758, T-4292); next free lane
- 2026-11-15T23:31:31Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4399.builder.md
- 2026-11-15T23:31:50Z focused
- 2026-11-15T23:31:50Z predicted from its closes: 20 min, 1 attempt(s)
- 2026-11-15T23:43:07Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-16T00:07:03Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-16T18:30:41Z merged worktree-agent-aef76cb50576de37a in merge train
- 2026-11-16T18:33:10Z verified: the full suite is green on 77a0c00b2, which contains 7f9ffe5e9
- 2026-11-16T18:34:28Z done
- 2026-11-17T08:43:07Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aef76cb50576de37a
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4152 [FIX M, deferred, 3 steps] FIX: the budget gate denied subagents 'while usage is ahead of pace' 9 times against the…
- T-4269 [PERFORMANCE M, done, 5 steps] Tests cost part C (T-4266): a class known red on the same inputs runs first and the verdict is said at once — lesson: A verdict tha…
- T-4267 [PERFORMANCE M, done, 4 steps] Tests cost part A (T-4266): two runs never run the same test class on the same inputs at once — lesson: A shortcut around a cache m…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: run.py ends a run killed from outside (SIGTERM, SIGINT) as --deadline does: the classes still running are named and killed, the rest not run, exit 143 or 130 (T-4399)
TITLE: run.py: SIGTERM and SIGINT end the run as --deadline does (T-4399)
LESSON: A runner killed from outside must still say how it ended; a silent death reads like a hang or a pass.
NUMBERS: none: behaviour only on an outside kill; a normal run adds one 0.5 s wake-up per running class and nothing else.
DOCS: `docs/map/ops-1.md` (Outside kill line), `plugin/agents/fm-builder.md` (`--deadline` and what an outside kill prints)
## Measurements
none: behaviour on an outside kill, pinned by test_run_sigterm (exit 143/130, partial result named)
## Why not caught
no test killed run.py from outside; builders wrapped long runs in timeout and read the silence as a hang
## Lessons
- a run ended from outside must say so and keep what it finished; a partial run that prints nothing reads as a hang, one that prints its usual summary reads as a pass
## Plan gaps
- failed first: step 1 failing tests in a new plugin/tests/test_run_sigterm.py: a temp tests folder with one sleeping clas…
## Files touched
- plugin/tests/test_run_sigterm.py
- plugin/tests/run.py
- docs/map/ops-1.md
- plugin/agents/fm-builder.md
- CHANGELOG.md
- MASTER.md
- README.md
- demo/figures/chart-closed-dark.svg
- demo/figures/chart-closed-light.svg
- demo/figures/chart-models-dark.svg
- demo/figures/chart-models-light.svg
- demo/figures/documentation-dark.svg
- demo/figures/documentation-light.svg
- demo/figures/features-dark.svg
- demo/figures/features-light.svg
- demo/figures/headless-on-a-server-dark.svg
- demo/figures/headless-on-a-server-light.svg
- demo/figures/quick-start-dark.svg
- demo/figures/quick-start-light.svg
- demo/figures/talking-to-it-dark.svg
- demo/figures/talking-to-it-light.svg
- demo/figures/the-ward-dark.svg
- demo/figures/the-ward-light.svg
- demo/figures/what-it-does-dark.svg
- demo/figures/what-it-does-light.svg
- demo/figures/when-not-to-use-sampo-dark.svg
- demo/figures/when-not-to-use-sampo-light.svg
- demo/readme_figures.py
- docs/map/files-lib-1.md
- docs/map/files-lib-4.md
