---
id: T-5708
type: FEATURE
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanepilot_trigger.py]
depends_on: [T-5706]
source: self
created: 2026-11-22T06:25:52Z
updated: 2026-11-26T03:11:04Z
builder_model: haiku
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-22T06:35:56Z
plan0_scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanepilot_trigger.py]
review_tree: 98efc5088838
changes_asked: add3b69172f64c7fc
changes_asked_at: 2026-11-26T03:11:04Z
changes_asked_tree: 3cccfe0cddc9
builder_returned: 2026-11-22T07:18:42Z
reviewed_tip: 7cdf16aef4c32f73914e76b653895b0ffeb00381
accepted_at: 1795332035.3
lane_stop: merged 2026-11-22T08:00:22Z
verified: strong
unproven: [docs]
---
# Lane pilot: spawn on builder return, one report line per lane, metrics
## Raw request
> Lane pilot: spawn on builder return, one report line per lane, metrics
## Interpretation
Reading 1 (chosen): the existing builder-returned stamp (hooks.py:7623) is the trigger: it spawns one detached pilotsig wrapper per lane, which runs T-5706's `sampo lane pilot ID --json` and turns its result into a pilot_done ledger event plus one report line, with the two measures (builder-done to landed time, lead turns per landed lane) in `sampo lane stats`. The module is its own file and talks to the pilot only through the verb's JSON, so it builds in parallel with T-5706 and touches no file that T-5706 does.
Reading 2 (ruled out): a periodic poll as the only trigger. Ruled out: it waits for a Stop hook (a lead turn) or a timer; T-5706 adds the poll as `lane pilot --all` in the sweep-lanes macro, as the recovery net.
## Assumptions (confidence)
## Acceptance criteria
- [x] a sampo:fm-builder SubagentStop spawns exactly one detached 'sampo lane pilot ID' per lane (single flight, honours FOREMAN_NO_BACKGROUND, pause and a pilot=off switch) — verify with `python3 plugin/tests/run.py test_lanepilot_trigger`
- [x] each lane ends in one pilot_done ledger event and one line to the lead (queued, fixed N rounds, or exception: why); sampo lane stats prints median builder-done to landed time and lead turns per landed lane — verify with `python3 plugin/tests/run.py test_lanepilot_trigger -k report`
## Non-goals
## Approach (options → choice → why)
1) Hook-spawned detached process with a claim in meta. fails if: a stale claim blocks a lane forever (the claim stores the pid and is retaken when the pid is dead) or the hook blocks (the spawn is Popen only, never waited). 2) use what exists: the night tick or sweep-lanes macro only. fails if: only the lead's Stop hook or an hourly timer fires it, adding up to an hour or a lead turn before the review starts. 3) do less: notification only, no spawn. fails if: the lead still types the review. Choice 1 (85%): the trigger is the existing builder_returned stamp; sweep-lanes keeps option 2 as the net for a lane whose hook missed.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Test first: hook fires for fm-builder only, not fm-reviewer; a second return while a pilot lives spawns none; a dead claim (pid gone) is retaken
2. [x] New plugin/lib/sampo/pilotsig.py spawn(p, tid) (its own module, so it builds beside T-5706 with no shared file): called from hooks.py:7623 right after _mark_builder(pl, True), in try/except (log_error, never the hook's failure): claim meta pilot_pid under the project lock (retaken when the pid is dead), detached Popen at nice 19 like train.spawn_land (train.py:3304) of [sys.executable, '-m', 'sampo.pilotsig', tid], log to p.dir/pilot.log
3. [x] pilotsig.main(tid): runs 'sampo lane pilot TID --json' (T-5706's verb; read the keys tid, outcome (queued or exception), why, rounds, seconds when present: the verb may lack some until T-5707 lands), then report(): one pilot_done ledger event and selfcheck.notify_detached (selfcheck.py:679) with the one line; an exception also leaves a task Log line; a verb that is missing or exits non-zero reports 'pilot could not run: <stderr tail>' as an exception, never a silent drop. Tests stub the verb with a script on PATH
4. [x] lanes.stats (lanes.py:631): add median builder_returned -> lane_landed seconds and lead turns per landed lane (ledger events on the task logged by a session other than the pilot's FOREMAN_PILOT). The sweep-lanes macro step ('lane pilot --all') is a follow-up once T-5706 has landed, not here
## Resume here
<!-- auto -->
- 2026-11-22T07:13:28Z step 1/4: Test first: hook fires for fm-builder only, not fm-reviewer; a second return while a pilot lives spawns none; a dead claim (pid gone) is retaken
- git: worktree-agent-ab747a51d60b6b3f5; 4 uncommitted: plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/pilotsig.py, plugin/tests/test_lanepilot_trigger.py
- touched since last checkpoint: plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/pilotsig.py, plugin/tests/test_lanepilot_trigger.py
## Docs impact
MASTER.md (fmpilotsig bullet), docs/map/files-lib-2.md (fmpilotsig entry)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanepilot_trigger` → ✗ exit 1 (never ran: no tests ran) · Ran 0 tests in 12.3s (1 jobs, 16 at a time; slowest: loader._FailedTest 0s; cpu 5.3 s) / FAILED (1 classes: unittest.loader._FailedTest) [ran] [tree 79b5540f646d] [world c30dcdb9a4] (2026-11-22T06:42:28Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_trigger` → ✗ exit 1 · Ran 9 tests in 11.7s (1 jobs, 16 at a time; slowest: LanePilot 1s; cpu 5.3 s) / FAILED (1 classes: test_lanepilot_trigger.LanePilot) [ran] [tree 581e7d0aee45] [world c30dcdb9a4] (2026-11-22T06:45:18Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger` → ✗ exit 1 · Ran 9 tests in 13.7s (1 jobs, 16 at a time; slowest: LanePilot 1s; cpu 5.2 s) / FAILED (1 classes: test_lanepilot_trigger.LanePilot) [ran] [tree 581e7d0aee45] [world c30dcdb9a4] (2026-11-22T06:45:47Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger` → ✗ exit 1 · Ran 9 tests in 12.4s (1 jobs, 16 at a time; slowest: LanePilot 2s; cpu 5.2 s) / FAILED (1 classes: test_lanepilot_trigger.LanePilot) [ran] [tree 4a853e411fa8] [world c30dcdb9a4] (2026-11-22T06:46:22Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger` → exit 0 · Ran 9 tests in 14.7s (1 jobs, 16 at a time; slowest: LanePilot 1s; cpu 9.0 s) / OK [ran] [tree b152ccb933d5] [world c30dcdb9a4] (2026-11-22T06:47:12Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger` → exit 0 · Ran 0 tests in 5.6s (0 jobs, 16 at a time; slowest: ; cpu 4.1 s); 9 more green in the cache / OK [ran] [tree b152ccb933d5] [world c30dcdb9a4] (2026-11-22T06:48:03Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger` → exit 0 · Ran 0 tests in 5.5s (0 jobs, 16 at a time; slowest: ; cpu 4.1 s); 9 more green in the cache / OK [ran] [tree b152ccb933d5] [world c30dcdb9a4] (2026-11-22T06:48:11Z)
- (ac 1) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_lanepilot_trigger` → exit 0 · Ran 9 tests in 2.8s (1 jobs, 16 at a time; slowest: LanePilot 1s; cpu 1.8 s) / OK [ran] [tree b152ccb933d5] [world c30dcdb9a4] (2026-11-22T06:48:20Z)
- (ac 1) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_lanepilot_trigger` → exit 0 · Ran 9 tests in 2.3s (1 jobs, 16 at a time; slowest: LanePilot 1s; cpu 1.7 s) / OK [ran] [tree b152ccb933d5] [world c30dcdb9a4] (2026-11-22T06:48:26Z)
- (step 5) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_docs` → exit 0 · Ran 124 tests in 29.5s (37 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 11s, DocsProof 2s, Site 2s; cpu 20.2 s; waited 28 s of 30 s wall for a slot (95%), 233 s summed over jobs) / OK [ran] [tree 98efc5088838] [world c30dcdb9a4] (2026-11-22T06:52:53Z)
- (step 2) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_lanepilot_trigger` → exit 0 · Ran 9 tests in 5.1s (1 jobs, 16 at a time; slowest: LanePilot 1s; cpu 1.7 s) / OK [ran] [tree 98efc5088838] [world c30dcdb9a4] (2026-11-22T06:53:03Z)
- (step 3) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_lanepilot_trigger -k report` → exit 0 · Ran 5 tests in 3.3s (1 jobs, 16 at a time; slowest: LanePilot 1s; cpu 1.5 s) / OK [ran] [tree 98efc5088838] [world c30dcdb9a4] (2026-11-22T06:53:12Z)
- (step 4) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_lanes -k stats` → exit 0 · Ran 1 tests in 5.4s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.3 s) / OK [ran] [tree 98efc5088838] [world c30dcdb9a4] (2026-11-22T06:53:23Z)
- (step 6) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_lanepilot_trigger` → ✗ exit 1 · Ran 21 tests in 10.7s (1 jobs, 16 at a time; slowest: LanePilot 3s; cpu 3.6 s) / FAILED (1 classes: test_lanepilot_trigger.LanePilot) [ran] [tree 2ee3c1b518ec] [world c30dcdb9a4] (2026-11-22T07:08:32Z)
- (step 7) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_lanepilot_trigger` → ✗ exit 1 · Ran 21 tests in 19.9s (1 jobs, 16 at a time; slowest: LanePilot 9s; cpu 2.9 s) / FAILED (1 classes: test_lanepilot_trigger.LanePilot) [ran] [tree cf1336778329] [world c30dcdb9a4] (2026-11-22T07:10:11Z)
- (ac 1) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_lanepilot_trigger` → ✗ exit 1 · Ran 21 tests in 11.1s (21 jobs, 16 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, LanePilot.test_report_the_pilot_runs_as_a_module_and_reports_once 1s, LanePilot.test_report_lane_stats_prints_the_builder_done_to_landed_median_and_the_lead_turns 1s; cpu 5.9 s; waited 8 s of 11 s wall for a slot (74%), 72 s summed over jobs) / FAILED (1 classes: test_lanepilot_trigger.LanePilot.test_report_the_pilot_runs_as_a_module_and_reports_once) [ran] [tree b680df0c7530] [world c30dcdb9a4] (2026-11-22T07:10:59Z)
- (ac 1) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_lanepilot_trigger` → exit 0 · Ran 21 tests in 21.6s (21 jobs, 16 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, LanePilot.test_report_the_pilot_runs_as_a_module_and_reports_once 1s, LanePilot.test_report_lane_stats_prints_the_builder_done_to_landed_median_and_the_lead_turns 1s; cpu 6.1 s; waited 19 s of 22 s wall for a slot (90%), 179 s summed over jobs) / OK [ran] [tree fc9202df465f] [world c30dcdb9a4] (2026-11-22T07:15:17Z)
- (step 7) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_lanepilot_trigger` → exit 0 · Ran 21 tests in 11.6s (21 jobs, 16 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, LanePilot.test_report_exception_when_the_verb_file_is_missing_names_why_and_logs_on_the_task 0s, LanePilot.test_report_queued_after_rounds_is_one_event_and_one_line 0s; cpu 5.8 s; waited 10 s of 12 s wall for a slot (84%), 107 s summed over jobs) / OK [ran] [tree fc9202df465f] [world c30dcdb9a4] (2026-11-22T07:15:32Z)
- (step 8) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_docs` → exit 0 · Ran 124 tests in 20.3s (37 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 11s, Site 3s, DocsProof 3s; cpu 19.9 s; waited 7 s of 20 s wall for a slot (33%), 64 s summed over jobs) / OK [ran] [tree dad3edf3c0cd] [world c30dcdb9a4] (2026-11-22T07:17:29Z)
- (step 9) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_lanepilot_trigger` → exit 0 · Ran 21 tests in 18.1s (21 jobs, 16 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, LanePilot.test_report_queued_after_rounds_is_one_event_and_one_line 1s, LanePilot.test_the_verb_is_the_plugins_own_bin_run_by_this_python_not_the_path 1s; cpu 6.2 s; waited 16 s of 18 s wall for a slot (89%), 163 s summed over jobs) / OK [ran] [tree 7b2e1e0ef34a] [world c30dcdb9a4] (2026-11-22T07:18:09Z)
- (audit intent) `re-read round-1 items vs 7cdf16aef` → one pilot per builder return, quiet while the verb is absent, reports once [tree 7b2e1e0ef34a] (2026-11-22T07:20:33Z)
- (audit adversary) `a hung verb` → killpg at 2 h kills its grandchildren (test) [tree 7b2e1e0ef34a] (2026-11-22T07:20:33Z)
- (audit edge) `died mid-report, a second return` → retake and skip tested; the flake is unreproduced, live_pid polls [tree 7b2e1e0ef34a] (2026-11-22T07:20:33Z)
- (audit operator) `pilot.log` → rotates at 256 KB; last JSON line from a 64 KB tail [tree 7b2e1e0ef34a] (2026-11-22T07:20:33Z)
- (audit maintainer) `read pilotsig.py` → absent-verb wording unverified until T-5706 lands [tree 7b2e1e0ef34a] (2026-11-22T07:20:34Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger` → exit 0 · Ran 21 tests in 10.9s (21 jobs, 16 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, LanePilot.test_report_the_pilot_runs_as_a_module_and_reports_once 1s, LanePilot.test_the_last_json_line_is_the_answer 1s; cpu 10.0 s) / OK [ran] [tree 88618f88af68] [world c30dcdb9a4] (2026-11-22T12:00:17Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot_trigger -k report` → exit 0 · Ran 8 tests in 1.0s (8 jobs, 16 at a time; slowest: LanePilot.test_report_the_pilot_runs_as_a_module_and_reports_once 0s, LanePilot.test_report_exception_on_a_nonzero_exit_names_the_exit_and_the_stderr 0s, LanePilot.test_a_pilot_that_died_mid_report_is_retaken_and_a_reported_return_is_not 0s; cpu 2.0 s) / OK [ran] [tree 88618f88af68] [world c30dcdb9a4] (2026-11-22T12:00:17Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7cdf16aef)` → as recorded before the merge, after lane tip 7cdf16aef [tree 88618f88af68] (2026-11-22T12:00:17Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7cdf16aef)` → as recorded before the merge, after lane tip 7cdf16aef [tree 88618f88af68] (2026-11-22T12:00:17Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7cdf16aef)` → as recorded before the merge, after lane tip 7cdf16aef [tree 88618f88af68] (2026-11-22T12:00:17Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7cdf16aef)` → as recorded before the merge, after lane tip 7cdf16aef [tree 88618f88af68] (2026-11-22T12:00:17Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7cdf16aef)` → as recorded before the merge, after lane tip 7cdf16aef [tree 88618f88af68] (2026-11-22T12:00:17Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7cdf16aef)` → as recorded before the merge, after lane tip 7cdf16aef [tree 88618f88af68] (2026-11-22T12:00:17Z)
## Log
- 2026-11-22T06:25:52Z created
- 2026-11-22T06:26:18Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5708.builder.md
- 2026-11-22T06:27:14Z builder slot freed
- 2026-11-22T06:27:25Z step 2 text: hooks.py:7623 after _mark_builder(pl, True): lanepilot.spawn(p, tid) in try/except (log_error, never the hook's failure): claim meta pilot_pid under the project lock, detached Popen like train.spawn_land (train.py:3304) at nice 19, log to p.dir/pilot.log → New plugin/lib/sampo/pilotsig.py spawn(p, tid) (its own module, so it builds beside T-5706 with no shared file): called from hooks.py:7623 right after _mark_builder(pl, True), in try/except (log_error, never the hook's failure): claim meta pilot_pid under the project lock (retaken when the pid is dead), detached Popen at nice 19 like train.spawn_land (train.py:3304) of [sys.executable, '-m', 'sampo.pilotsig', tid], log to p.dir/pilot.log
- 2026-11-22T06:27:25Z step 3 text: lanepilot.report(): pilot_done event {tid, outcome, rounds, seconds} and selfcheck.notify_detached (selfcheck.py:679) with the one line; exceptions also leave a task Log line → pilotsig.main(tid): runs 'sampo lane pilot TID --json' (T-5706's verb; its JSON is {tid, outcome: queued|exception, rounds, lenses, findings, seconds, why}), then report(): one pilot_done ledger event {tid, outcome, rounds, seconds} and selfcheck.notify_detached (selfcheck.py:679) with the one line; an exception also leaves a task Log line; a verb that is missing or exits non-zero reports 'pilot could not run: <stderr tail>' as an exception, never a silent drop. Tests stub the verb with a script on PATH
- 2026-11-22T06:27:26Z step 4 text: lanes.stats (lanes.py:631): add median builder_returned -> lane_landed seconds and lead turns per landed lane (ledger events on the task logged by a session other than the pilot's FOREMAN_PILOT); add ['lane','pilot','--all'] as the first step of plugin/macros/sweep-lanes.json → lanes.stats (lanes.py:631): add median builder_returned -> lane_landed seconds and lead turns per landed lane (ledger events on the task logged by a session other than the pilot's FOREMAN_PILOT). The sweep-lanes macro step belongs to T-5706, not here
- 2026-11-22T06:27:26Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanepilot_trigger.py']
- 2026-11-22T06:27:39Z step 4 text: lanes.stats (lanes.py:631): add median builder_returned -> lane_landed seconds and lead turns per landed lane (ledger events on the task logged by a session other than the pilot's FOREMAN_PILOT). The sweep-lanes macro step belongs to T-5706, not here → lanes.stats (lanes.py:631): add median builder_returned -> lane_landed seconds and lead turns per landed lane (ledger events on the task logged by a session other than the pilot's FOREMAN_PILOT). The sweep-lanes macro step ('lane pilot --all') is a follow-up once T-5706 has landed, not here
- 2026-11-22T06:27:40Z step 3 text: pilotsig.main(tid): runs 'sampo lane pilot TID --json' (T-5706's verb; its JSON is {tid, outcome: queued|exception, rounds, lenses, findings, seconds, why}), then report(): one pilot_done ledger event {tid, outcome, rounds, seconds} and selfcheck.notify_detached (selfcheck.py:679) with the one line; an exception also leaves a task Log line; a verb that is missing or exits non-zero reports 'pilot could not run: <stderr tail>' as an exception, never a silent drop. Tests stub the verb with a script on PATH → pilotsig.main(tid): runs 'sampo lane pilot TID --json' (T-5706's verb; read the keys tid, outcome (queued or exception), why, rounds, seconds when present: the verb may lack some until T-5707 lands), then report(): one pilot_done ledger event and selfcheck.notify_detached (selfcheck.py:679) with the one line; an exception also leaves a task Log line; a verb that is missing or exits non-zero reports 'pilot could not run: <stderr tail>' as an exception, never a silent drop. Tests stub the verb with a script on PATH
- 2026-11-22T06:27:43Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5708.builder.md
- 2026-11-22T06:35:56Z focused
- 2026-11-22T06:35:56Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-22T06:54:04Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T07:18:43Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T08:00:22Z merged worktree-agent-ab747a51d60b6b3f5 in merge train
- 2026-11-22T12:00:28Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T12:00:41Z done
- 2026-11-22T12:00:41Z land: close commit pending
- 2026-11-22T12:00:53Z committed 23be48435 (1 file)
- 2026-11-22T12:00:55Z land: close committed
- 2026-11-22T12:00:55Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ab747a51d60b6b3f5
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5569 [FEATURE L, planned, 1 steps] Lane autopilot (the user: 'get all tasks done in the queue faster ... genuinely…
- T-5235 [FEATURE S, planned, 2 steps] Foresight numbers in sampo measure, from ledger events that outlive the rows file
- T-5591 [PERFORMANCE M, active, 3 steps] Sampo pulse: one call shows load, disk, builders, lane land/train/verify/check/finish…
- decision 2026-11-01: [confidence: 75%] Fold six verbs (proof, triggers, calibration, incident, sweep, instruments) into prove, outcomes, capture, projects and which, and…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_breaker.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_hooks.py, plugin/tests/test_lan…
## Close fields
CHANGELOG: A builder's return starts one detached lane pilot that writes one pilot_done event and one line to the lead, and `sampo lane stats` prints the builder-done to landed median and the lead turns per landed lane (T-5708)
TITLE: Lane pilot: spawn on builder return, one report line per lane, metrics (T-5708)
LESSON: A detached child that reports back to its spawner must take the same project lock the spawner holds while it writes the claim, so a fast child cannot finish before the claim exists and cannot clear a claim it does not own.
NUMBERS: none: the lane pilot and its metrics are new output with no baseline measured yet; test_lanepilot_trigger (9 tests) and test_lanes -k stats are the evidence
DOCS: MASTER.md (fmpilotsig bullet), docs/map/files-lib-2.md (fmpilotsig entry)
## Measurements
none: the lane pilot and its metrics are new output with no baseline measured yet; test_lanepilot_trigger (9 tests) and test_lanes -k stats are the evidence
## Lessons
- A detached child that reports back to its spawner must take the same project lock the spawner holds while it writes the claim, so a fast child cannot finish before the claim exists and cannot clear a claim it does not own.
## Plan gaps
- failed first: step 1 Test first: hook fires for fm-builder only, not fm-reviewer; a second return while a pilot lives sp…
- failed first: step 2 New plugin/lib/sampo/pilotsig.py spawn(p, tid) (its own module, so it builds beside T-5706 with no …
## Files touched
- plugin/tests/test_lanepilot_trigger.py
- plugin/lib/sampo/pilotsig.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/lanes.py
- plugin/lib/fmpilotsig.py
- MASTER.md
- docs/map/files-lib-2.md
- .fm-scratch/commit-msg.txt
