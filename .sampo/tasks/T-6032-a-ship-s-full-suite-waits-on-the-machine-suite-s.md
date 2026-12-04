---
id: T-6032
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: [plugin/tests/run.py, plugin/tests/test_run.py, plugin/lib/sampo/lanes.py]
depends_on: []
source: user
created: 2026-11-23T00:06:19Z
updated: 2026-11-23T01:21:38Z
asked: derived
builder_model: sonnet
base: 00fbea7ff7decd61505c280972d13bf992ddcb19
base_tree: 44ebb9f60a336e7e55d17cdd48c54d4f790c8305
predict_minutes: 33
predict_attempts: 1
plan0_at: 2026-11-23T00:08:55Z
plan0_scope: [plugin/tests/run.py, plugin/tests/test_run.py, plugin/lib/sampo/lanes.py]
base_note: Calibration: this plan states Choice 75% where PERFORMANCE M closes (154) held on the first finish 95% of the time: 20 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
pilot_for: 2026-11-23T00:54:30Z
review_tree: 27f69ce8929d
group: ship and verify backlog
pilot_tip: b1fc68349296918b11aa2eebc64bbf1a017aecfb
pilot_done_for: 2026-11-23T00:54:30Z
pilot_done_tip: b1fc68349296918b11aa2eebc64bbf1a017aecfb
pilot_outcome: changes
builder_returned: 2026-11-23T00:54:30Z
reviewed_tip: b1fc68349296918b11aa2eebc64bbf1a017aecfb
ptier: normal
ptier_why: claimed M; 6 files; 401 changed lines; no linked test for plugin/lib/sampo/ambient.py, plugin/lib/sampo/lanes.py
accepted_tip: b1fc68349296918b11aa2eebc64bbf1a017aecfb
accepted_at: 1795395624.0
lane_stop: merged 2026-11-23T01:20:24Z
verified: strong
unproven: [docs, perf-typed]
---
# A ship's full suite waits on the machine suite slot held by a niced background verify suite (priority inversion): the ship asks a low-priority holder to end, the verify reruns later and its ended run never counts red
## Raw request
> A ship's full suite waits on the machine suite slot held by a niced background verify suite (priority inversion): the ship asks a low-priority holder to end, the verify reruns later and its ended run never counts red
## Interpretation
run.py's suite_slot (T-3541) lets one full suite run machine-wide; the post-merge verify's suite runs niced/low (origin=verify) and under full load holds the slot for hours while the ship's suite waits behind it (ship.log: 'waiting for the full suite running in .../fm-verify-.../wt (pid …, 211 min)' on 11-20; today 16:35-16:43). Reading 1 (chosen): a ship-priority waiter asks a low-priority holder to end; the holder's run.py ends itself through the existing ENDED path (T-4399: classes not run, never red) between classes; the verify treats an ended run as no result, its records stay pending, and it reruns after the ship (it yields to ships anyway, ship_yield). Reading 2: the ship skips the slot (SAMPO_NO_SUITE_SLOT=1); ruled out, two full suites at once each take 3x (T-3541).
## Assumptions (confidence)
## Acceptance criteria
- [x] a ship's full run waiting on the suite slot held by a low-priority (verify) full run makes that run end itself as 'ended from outside' between classes and takes the slot; the verify leaves its merge records pending (no red, no revert) and runs again after the ship; a holder of equal or higher priority is never ended — verify with `python3 plugin/tests/run.py test_run -k SuitePreempt`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: the lock file holds pid/cwd/at; add the holder's priority (low for origin=verify, ship for the ship's run) and an end-request marker in the slot folder written by a ship waiter; the holder checks it between classes and ends via ENDED; pm_verify/_pm_green_at treat an ENDED run as no result (pending), never red, never a revert. fails if: a class is mid-run when asked: it finishes that class first (bounded by the slowest class). 2) Run verify suites only when no ship is due. fails if: a ship starting mid-suite still waits. 3) Do less: a shorter until for the ship. fails if: two suites run together and both slow 3x. Choice 1 (75%).
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, docs/map/ops-1.md, plugin/lib/sampo/core.py; past FIXes T-5386, T-5444, T-5471, T-5472, T-5475.
## Execution prompt
## Steps
1. [x] test-first: preemption of a low holder, no preemption of an equal holder, the verify's ended run leaves records pending; red on trunk
2. [x] run.py suite_slot: priority in the lock file, end request from a ship waiter, holder ends between classes; lanes verify: an ended run is no result
## Resume here
<!-- auto -->
- 2026-11-23T00:33:14Z step 1/2: test-first: preemption of a low holder, no preemption of an equal holder, the verify's ended run leaves records pending; red on trunk
- git: worktree-agent-ae6ad38553eb1f062; 5 uncommitted: docs/map/ops-1.md, plugin/lib/sampo/lanes.py, plugin/tests/run.py, plugin/tests/test_lanes.py, plugin/tests/test_run.py
- touched since last checkpoint: plugin/tests/run.py, plugin/tests/test_run.py, plugin/tests/test_lanes.py, plugin/lib/sampo/lanes.py, docs/map/ops-1.md
## Docs impact
docs/map/ops-1.md (the T-3541 suite slot line)
## Verification evidence
- (ac 1) `timeout 280 python3 plugin/tests/run.py test_run -k SuitePreempt 2>&1 | grep -v "^ File\|^ " | tail -40` → ✗ exit 1 · Ran 5 tests in 173.5s (1 jobs, 16 at a time; slowest: SuitePreempt 86s; cpu 3.4 s) / FAILED (1 classes: test_run.SuitePreempt) [ran] [tree 6b9c3d1955c9] [world c30dcdb9a4] (2026-11-23T00:14:12Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k a_verify_run_a_ship_ended -k a_probe_or_alone_rerun` → ✗ exit 1 · Ran 2 tests in 2.9s (1 jobs, 16 at a time; slowest: PostMergeVerify 0s; cpu 1.5 s) / FAILED (1 classes: test_lanes.PostMergeVerify) [ran] [tree 1cb19fff30da] [world c30dcdb9a4] (2026-11-23T00:14:19Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k a_verify_run_a_ship_ended -k a_probe_or_alone_rerun -k an_alone_rerun_of_a_red_class_that` → exit 0 · Ran 3 tests in 22.3s (1 jobs, 16 at a time; slowest: PostMergeVerify 1s; cpu 1.7 s; waited 20 s of 22 s wall for a slot (90%), 20 s summed over jobs) / OK [ran] [tree 0ab4c2f3164a] [world c30dcdb9a4] (2026-11-23T00:15:59Z)
- (ac 1) `timeout 290 python3 plugin/tests/run.py test_run -k SuitePreempt 2>&1 | grep -v "^ File\|^ " | tail -30` → exit 0 · Ran 5 tests in 50.1s (1 jobs, 16 at a time; slowest: SuitePreempt 29s; cpu 3.2 s; waited 20 s of 50 s wall for a slot (40%), 20 s summed over jobs) / OK [ran] [tree 0ab4c2f3164a] [world c30dcdb9a4] (2026-11-23T00:16:51Z)
- (ac 1) `python3 plugin/tests/run.py test_run -k SuitePreempt` → exit 0 · Ran 5 tests in 29.8s (1 jobs, 16 at a time; slowest: SuitePreempt 29s; cpu 3.2 s) / OK [ran] [tree 0ab4c2f3164a] [world c30dcdb9a4] (2026-11-23T00:19:40Z)
- (ac 1) `python3 plugin/tests/run.py test_run -k SuitePreempt` → exit 0 · Ran 7 tests in 33.4s (1 jobs, 16 at a time; slowest: SuitePreempt 33s; cpu 2.9 s) / OK [ran] [tree 64656b328017] [world c30dcdb9a4] (2026-11-23T00:33:08Z)
- (ac 1) `python3 plugin/tests/run.py test_run -k SuitePreempt` → exit 0 · Ran 7 tests in 16.2s (7 jobs, 16 at a time; slowest: SuitePreempt.test_a_holder_with_no_rank_in_its_lock_file_is_not_asked 8s, SuitePreempt.test_the_ask_is_a_marker_for_the_holders_pid_and_no_signal_is_sent 8s, SuitePreempt.test_a_holder_of_equal_priority_is_never_asked_to_end 7s; cpu 4.6 s; waited 9 s of 16 s wall for a slot (53%), 33 s summed over jobs) / OK [ran] [tree 39a7103b6fbd] [world c30dcdb9a4] (2026-11-23T00:37:11Z)
- (ac 1) `python3 plugin/tests/run.py test_run -k SuitePreempt` → exit 0 · Ran 7 tests in 29.8s (7 jobs, 16 at a time; slowest: SuitePreempt.test_the_ask_is_a_marker_for_the_holders_pid_and_no_signal_is_sent 8s, SuitePreempt.test_a_holder_with_no_rank_in_its_lock_file_is_not_asked 8s, SuitePreempt.test_a_holder_of_equal_priority_is_never_asked_to_end 7s; cpu 4.7 s; waited 20 s of 30 s wall for a slot (68%), 90 s summed over jobs) / OK [ran] [tree 27f69ce8929d] [world c30dcdb9a4] (2026-11-23T00:54:20Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 27f69ce8929d] (2026-11-23T00:56:58Z)
- (audit intent) `round 2: any outside end is read as preemption; criterion verify covers run.py half` → ok with follow-up: captured into T-5093's follow-ups [tree 27f69ce8929d] (2026-11-23T01:00:21Z)
- (audit edge) `round 2: _watch_end at run.py:996-1008, settle_head unstamped on _PmEnded, stale marker for dead holder` → ok with follow-up: captured, none loses a verdict (an end spends no try) [tree 27f69ce8929d] (2026-11-23T01:00:22Z)
- (audit operator) `round 2: rerun after the ship only when a train starts the next verify; docstring and docs cost line` → ok with follow-up: captured into T-5093 [tree 27f69ce8929d] (2026-11-23T01:00:22Z)
- (audit maintainer) `round 2: _pm_settle swallows _PmEnded via PolicyError; duplicate red-line check; sleep(3) test` → ok with follow-up: captured into T-5093 [tree 27f69ce8929d] (2026-11-23T01:00:22Z)
- (ac 1) `python3 plugin/tests/run.py test_run -k SuitePreempt` → exit 0 · Ran 7 tests in 10.7s (7 jobs, 16 at a time; slowest: SuitePreempt.test_a_holder_with_no_rank_in_its_lock_file_is_not_asked 9s, SuitePreempt.test_the_ask_is_a_marker_for_the_holders_pid_and_no_signal_is_sent 9s, SuitePreempt.test_a_holder_of_equal_priority_is_never_asked_to_end 7s; cpu 4.9 s) / OK [ran] [tree 31b6e3770f6d] [world c30dcdb9a4] (2026-11-23T01:21:01Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k a_verify_run_a_ship_ended -k a_probe_or_alone_rerun` → exit 0 · Ran 2 tests in 2.2s (1 jobs, 16 at a time; slowest: PostMergeVerify 1s; cpu 1.4 s) / OK [ran] [tree 31b6e3770f6d] [world c30dcdb9a4] (2026-11-23T01:21:01Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b1fc68349)` → as recorded before the merge, after lane tip b1fc68349 [tree 31b6e3770f6d] (2026-11-23T01:21:01Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b1fc68349)` → as recorded before the merge, after lane tip b1fc68349 [tree 31b6e3770f6d] (2026-11-23T01:21:01Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b1fc68349)` → as recorded before the merge, after lane tip b1fc68349 [tree 31b6e3770f6d] (2026-11-23T01:21:01Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b1fc68349)` → as recorded before the merge, after lane tip b1fc68349 [tree 31b6e3770f6d] (2026-11-23T01:21:01Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b1fc68349)` → as recorded before the merge, after lane tip b1fc68349 [tree 31b6e3770f6d] (2026-11-23T01:21:01Z)
## Log
- 2026-11-23T00:06:19Z created
- 2026-11-23T00:06:47Z set priority=urgent
- 2026-11-23T00:06:48Z set scope=['plugin/tests/run.py', 'plugin/tests/test_run.py', 'plugin/lib/sampo/lanes.py']
- 2026-11-23T00:08:26Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6032.builder.md
- 2026-11-23T00:08:55Z focused
- 2026-11-23T00:08:55Z predicted from its closes: 33 min, 1 attempt(s)
- 2026-11-23T00:20:53Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-23T00:37:20Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-23T00:54:30Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-23T01:20:24Z merged worktree-agent-ae6ad38553eb1f062 in merge train
- 2026-11-23T01:20:33Z scope: widened by the lane diff reviewed and merged at tip b1fc68349 (land)
- 2026-11-23T01:21:16Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T01:21:25Z done
- 2026-11-23T01:21:25Z land: close commit pending
- 2026-11-23T01:21:36Z committed bb31c82e4 (1 file)
- 2026-11-23T01:21:37Z land: close committed
- 2026-11-23T01:21:38Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ae6ad38553eb1f062
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4789 [PERFORMANCE M, done, 1 steps] PERF: fair test slots (T-4688) cut the runs that gate everything to a crawl when several… — lesson: before reporting a scheduler ch…
- research T-4718-review: Verdict: approve with nits.** None of the findings below blocks the merge. I did not run `python3 plugin/tests/run.py test_train_ship_order`, so …
- T-6012 [PERFORMANCE M, active, 3 steps] PERF: behind-verify backlog — 256 landed merges still unverified after 30+ min; verify…
- decision 2026-11-19: T-5365: a train's confirm after a lane is left out reruns only the red names (and flaky ones) and the other gates whole, no longer every test the le…
- the similar finished task took 1 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_check_progress.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, …
## Close fields
CHANGELOG: A ship's full suite waiting on the machine suite slot held by a low-priority verify suite now asks it to end (ended from outside, never red), takes the slot, and the verify leaves its merges pending to run again after the ship (T-6032).
TITLE: A waiting ship preempts the low-priority verify suite that holds the suite slot (T-6032)
LESSON: A lock shared by priorities needs the holder's priority in it and a way for a higher waiter to ask it to leave, and whoever reads the ended run must treat it as no result, never as red.
NUMBERS: none: a scheduling rule; the 11-20 ship waited 211 min behind a verify suite, now the verify ends within 0.5 s plus the class kill
DOCS: docs/map/ops-1.md (the T-3541 suite slot line)
LENSES: cost: one lock read per second per waiting ship and one lexists per 0.5 s per low holder, about 100 agents is negligible; error: fails closed, no marker or no rank means no end; races: a stale marker from a holder that exited is removed by the next holder of that pid at lock take; test: `SuitePreempt.test_a_ship_waiting_on_a_verify_run_ends_it_between_classes_and_takes_the_slot`; input: the lock JSON is parsed in try/except and no pid from a file is ever signalled
## Measurements
none: a scheduling rule; the 11-20 ship waited 211 min behind a verify suite, now the verify ends within 0.5 s plus the class kill
## Lessons
- A lock shared by priorities needs the holder's priority in it and a way for a higher waiter to ask it to leave, and whoever reads the ended run must treat it as no result, never as red.
## Plan gaps
- failed first: step 1 test-first: preemption of a low holder, no preemption of an equal holder, the verify's ended run le…
## Files touched
- plugin/tests/test_run.py
- plugin/tests/test_lanes.py
- plugin/tests/run.py
- plugin/lib/sampo/lanes.py
- docs/map/ops-1.md
- plugin/lib/sampo/ambient.py
