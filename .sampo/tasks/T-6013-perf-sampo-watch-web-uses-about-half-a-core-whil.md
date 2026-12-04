---
id: T-6013
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T22:29:56Z
updated: 2026-11-23T01:22:25Z
asked: derived
builder_model: sonnet
base: 00fbea7ff7decd61505c280972d13bf992ddcb19
base_tree: 44ebb9f60a336e7e55d17cdd48c54d4f790c8305
predict_minutes: 20
predict_attempts: 1
plan0_at: 2026-11-22T23:58:23Z
plan0_scope: []
base_note: Calibration: this plan states Choice 75% where PERFORMANCE S closes (85) held on the first finish 100% of the time: 25 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
pilot_for: 2026-11-23T01:01:16Z
review_tree: c9369c0e90d4
pilot_tip: 299e900b64330d802262dde60357e83edd9a2857
pilot_done_for: 2026-11-23T01:01:16Z
pilot_done_tip: 299e900b64330d802262dde60357e83edd9a2857
pilot_outcome: changes
builder_returned: 2026-11-23T01:01:16Z
reviewed_tip: 299e900b64330d802262dde60357e83edd9a2857
ptier: small
ptier_why: claimed S
accepted_tip: 299e900b64330d802262dde60357e83edd9a2857
accepted_at: 1795396189.4
lane_stop: merged 2026-11-23T01:20:24Z
verified: strong
unproven: [perf-typed]
---
# PERF: sampo watch --web uses about half a core while idle (measured 16:14 by origin);…
## Raw request
> PERF: sampo watch --web uses about half a core while idle (measured 16:14 by origin); push on state change or slow the idle poll
## Interpretation
sampo watch --web used about half a core while idle (measured 16:14 by origin). Reading 1 (chosen): the server's idle loop re-reads state on a short poll whatever changed; make it event-driven or cheap when nothing changed (stat/mtime stamps of the files it reads, one cheap check per tick, full collection only on change, a longer idle tick when no client is connected). Reading 2: lower the page's own refresh rate; ruled out, the user wants a continuously live page.
## Assumptions (confidence)
## Acceptance criteria
- [x] an idle sampo watch --web (no state change for 60 s) uses under 5% of one core, measured with a cputime delta before and after and recorded; a state change still reaches a connected page within its current latency; collectors whose input files did not change are not re-run — verify with `python3 plugin/tests/run.py test_live -k IdleCost`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: find the watch --web collection loop (plugin/lib/sampo watch/live/board modules); key its collectors on the mtimes/sizes of the state files they read and skip unchanged ones; no client connected -> tick slowly; measure CPU over 60 s idle before and after (ps cputime delta) and record both. 2) inotify. fails if: not portable to every harness (macOS, containers). 3) Do less: lengthen the poll. fails if: the board stops feeling live. Choice 1 (75%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] measure: idle cputime over 60 s on trunk and profile which collectors run each tick; record in the brief
2. [x] test-first: a collector whose inputs are unchanged is skipped; no-client tick is slow; a change still pushes; find the module that tests watch --web (grep plugin/tests) and fix the verify with sampo task ac ID edit 1 --verify if not test_live
3. [x] key collectors on input stamps; slow idle tick; re-measure
4. [x] live.py: stop the server's own cache/lastcmd/.lock writes and the per-build brief re-parse and per-lane autonomy read from waking or slowing the idle stream (FRAME_SELF in _listing, a stat-keyed _briefs memo, lanes() reading the autonomy once)
## Resume here
<!-- auto -->
- 2026-11-23T00:52:55Z steps 3/3 done
- git: worktree-agent-af77ecc9ba0fe7d0d; 2 uncommitted: plugin/lib/sampo/live.py, plugin/tests/test_live.py
- touched since last checkpoint: .fm-scratch/timeone.py, plugin/lib/sampo/live.py, plugin/tests/test_live.py
## Docs impact
none: no behaviour a doc states changed
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_live -k IdleCost` → ✗ exit 1 · Ran 9 tests in 8.7s (1 jobs, 16 at a time; slowest: IdleCost 2s; cpu 5.4 s) / FAILED (1 classes: test_live.IdleCost) [ran] [tree 3a2eccb2cc40] [world c30dcdb9a4] (2026-11-23T00:04:56Z)
- (ac 1) `python3 plugin/tests/run.py test_live -k IdleCost` → exit 0 · Ran 9 tests in 7.9s (1 jobs, 16 at a time; slowest: IdleCost 7s; cpu 2.5 s) / OK [ran] [tree 764c1c41574c] [world c30dcdb9a4] (2026-11-23T00:05:30Z)
- (step 1) `python3 plugin/tests/run.py test_live -k IdleCost` → exit 0 · Ran 9 tests in 7.9s (1 jobs, 16 at a time; slowest: IdleCost 7s; cpu 2.5 s) / OK [ran] [tree 764c1c41574c] [world c30dcdb9a4] (2026-11-23T00:05:30Z)
- (step 1) `python3 .fm-scratch/real.py one` → exit 0 · 133    0.000    0.000    0.009    0.000 ~/.claude/foreman/.claude/worktrees/agent-af77ecc9ba0fe7d0d/plugin/lib/sampo/board.py:38(_t) / 643    0.001    0.000    0.009    0.000 /usr/lib/python3.14/json/__init__.py:304(loads) [ran] [tree 764c1c41574c] [world c30dcdb9a4] (2026-11-23T00:13:51Z)
- (step 2) `python3 plugin/tests/run.py test_live -k IdleCost` → exit 0 · Ran 9 tests in 26.7s (1 jobs, 16 at a time; slowest: IdleCost 7s; cpu 2.7 s; waited 18 s of 27 s wall for a slot (67%), 18 s summed over jobs) / OK [ran] [tree 764c1c41574c] [world c30dcdb9a4] (2026-11-23T00:14:19Z)
- (step 3) `python3 plugin/tests/run.py test_live test_live_page` → ✗ exit 1 · Ran 169 tests in 278.2s (122 jobs, 16 at a time; slowest: PipelineLanesTrainFirst 61s, Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 30s, Page.test_the_board_edit_mode_reorders_resizes_hides_and_restores_and_a_reload_keeps_it 28s; cpu 567.2 s; waited 246 s of 278 s wall for a slot (88%), 2945 s summed over jobs); 4 more green in the cache / FAILED (1 classes: test_live.Serve.test_first_frame_a_corrupt_or_linked_kept_frame_is_not_served) [ran] [tree 764c1c41574c] [world c30dcdb9a4] (2026-11-23T00:19:00Z)
- (step 3) `python3 plugin/tests/run.py test_live test_live_page` → exit 0 · Ran 156 tests in 178.1s (128 jobs, 16 at a time; slowest: PipelineLanesTrainFirst 83s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 35s, Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 30s; cpu 505.0 s; waited 85 s of 178 s wall for a slot (48%), 868 s summed over jobs; left free slots to others: a priority run 1 s of 178 s wall); 17 more green in the cache / OK [ran] [tree 420a08463ddf] [world c30dcdb9a4] (2026-11-23T00:25:44Z)
- (ac 1) `python3 plugin/tests/run.py test_live -k IdleCost` → exit 0 · Ran 9 tests in 10.1s (9 jobs, 16 at a time; slowest: IdleCost.test_an_idle_stream_costs_under_five_percent_of_a_core 3s, IdleCost.test_no_stream_no_build_and_no_wake 2s, IdleCost.test_collectors_whose_inputs_did_not_change_are_not_re_run 1s; cpu 4.3 s; waited 8 s of 10 s wall for a slot (81%), 42 s summed over jobs) / OK [ran] [tree 420a08463ddf] [world c30dcdb9a4] (2026-11-23T00:25:57Z)
- (ac 1) `python3 plugin/tests/run.py test_live -k IdleCost` → ✗ exit 1 · Ran 11 tests in 25.4s (11 jobs, 16 at a time; slowest: IdleCost.test_an_idle_stream_costs_under_five_percent_of_a_core 3s, IdleCost.test_no_stream_no_build_and_no_wake 2s, IdleCost.test_a_collector_that_raised_leaves_its_field_empty_and_the_next_build_runs_it 1s; cpu 5.4 s; waited 20 s of 25 s wall for a slot (79%), 187 s summed over jobs) / FAILED (1 classes: test_live.IdleCost.test_the_kept_briefs_expire_before_the_frame_ceiling) [ran] [tree ca1ee0a275ca] [world c30dcdb9a4] (2026-11-23T00:54:27Z)
- (ac 1) `python3 plugin/tests/run.py test_live -k IdleCost` → exit 0 · Ran 11 tests in 15.2s (11 jobs, 16 at a time; slowest: IdleCost.test_an_idle_stream_costs_under_five_percent_of_a_core 3s, IdleCost.test_no_stream_no_build_and_no_wake 2s, IdleCost.test_the_briefs_are_parsed_again_only_when_a_brief_file_moved 1s; cpu 5.1 s; waited 13 s of 15 s wall for a slot (87%), 107 s summed over jobs) / OK [ran] [tree c9369c0e90d4] [world c30dcdb9a4] (2026-11-23T00:54:51Z)
- (step 4) `python3 plugin/tests/run.py test_live -k IdleCost` → exit 0 · Ran 11 tests in 15.2s (11 jobs, 16 at a time; slowest: IdleCost.test_an_idle_stream_costs_under_five_percent_of_a_core 3s, IdleCost.test_no_stream_no_build_and_no_wake 2s, IdleCost.test_the_briefs_are_parsed_again_only_when_a_brief_file_moved 1s; cpu 5.1 s; waited 13 s of 15 s wall for a slot (87%), 107 s summed over jobs) / OK [ran] [tree c9369c0e90d4] [world c30dcdb9a4] (2026-11-23T00:54:51Z)
- (step 4) `python3 plugin/tests/run.py test_live -k IdleCost` → exit 0 · Ran 11 tests in 9.6s (11 jobs, 16 at a time; slowest: IdleCost.test_an_idle_stream_costs_under_five_percent_of_a_core 3s, IdleCost.test_no_stream_no_build_and_no_wake 2s, IdleCost.test_a_collector_that_raised_leaves_its_field_empty_and_the_next_build_runs_it 1s; cpu 5.1 s; waited 7 s of 10 s wall for a slot (75%), 39 s summed over jobs) / OK [ran] [tree c9369c0e90d4] [world c30dcdb9a4] (2026-11-23T01:00:54Z)
- (ac 1) `python3 plugin/tests/run.py test_live -k IdleCost` → exit 0 · Ran 11 tests in 6.7s (11 jobs, 16 at a time; slowest: IdleCost.test_an_idle_stream_costs_under_five_percent_of_a_core 3s, IdleCost.test_no_stream_no_build_and_no_wake 2s, IdleCost.test_the_briefs_are_parsed_again_only_when_a_brief_file_moved 1s; cpu 5.0 s) / OK [ran] [tree c9369c0e90d4] [world c30dcdb9a4] (2026-11-23T01:01:02Z)
- (audit self) `round 1 two MEDIUM (memo key staleness, unplanned live.py hunks) fixed in 299e900b6: output memo dropped, step 4 added with evidence; round 2 self finding has no text (parse loss)` → ok: IdleCost 11 tests green, CPU 5.42% -> 1.91% [tree c9369c0e90d4] (2026-11-23T01:09:48Z)
- (ac 1) `python3 plugin/tests/run.py test_live -k IdleCost` → exit 0 · Ran 11 tests in 4.9s (11 jobs, 16 at a time; slowest: IdleCost.test_an_idle_stream_costs_under_five_percent_of_a_core 4s, IdleCost.test_no_stream_no_build_and_no_wake 2s, IdleCost.test_the_briefs_are_parsed_again_only_when_a_brief_file_moved 1s; cpu 4.9 s) / OK [ran] [tree cafc925be4f2] [world c30dcdb9a4] (2026-11-23T01:21:53Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 299e900b6)` → as recorded before the merge, after lane tip 299e900b6 [tree cafc925be4f2] (2026-11-23T01:21:53Z)
## Log
- 2026-11-22T22:29:56Z created
- 2026-11-22T23:56:29Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6013.builder.md
- 2026-11-22T23:58:23Z focused
- 2026-11-22T23:58:23Z predicted from its closes: 20 min, 1 attempt(s)
- 2026-11-23T00:27:20Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-23T01:01:16Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-23T01:20:24Z merged worktree-agent-af77ecc9ba0fe7d0d in merge train
- 2026-11-23T01:22:04Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T01:22:11Z done
- 2026-11-23T01:22:11Z land: close commit pending
- 2026-11-23T01:22:23Z committed a44f319dd (1 file)
- 2026-11-23T01:22:24Z land: close committed
- 2026-11-23T01:22:25Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-af77ecc9ba0fe7d0d
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5549 [PERFORMANCE M, done, 3 steps] The live page's Board shows 'waiting for the first snapshot' for 10-60 s and an open… — lesson: A stream that waits for its own bui…
- T-3811 [PERFORMANCE M, blocked, 4 steps] PERFORMANCE: the live page's server (sampo watch --web) costs ~0.19 cores for as long as…
- research T-3811-live-cpu-profile: Measured with plugin/tests/live_profile.py on foreman-4a056f (2,724 brief files in tasks/), niced, process CPU.
- decision 2026-11-08: [costly] T-3843: Kalevala's sessions run in the night's rounds and on demand (sampo kalevala step), not in the hourly tick, which stays model-free b…
- similar past tasks were M: consider --tier M
- the similar finished task took 3 steps
## Close fields
CHANGELOG: An idle sampo watch --web with a page open no longer rebuilds on its own cache/, lastcmd and lock writes, re-runs its four brief collectors only when the briefs or autonomy changed, and reads the autonomy once per build: about 5.4% down to 1.3-1.7% of a core on 2700 briefs, 0.07% with no page open (T-6013).
TITLE: Idle sampo watch --web stops rebuilding on its own writes and re-running unchanged collectors (T-6013)
LESSON: A change-detector that watches a folder its producer also writes wakes itself: exclude what the build and guards write, and key each collector on the inputs it reads.
NUMBERS: idle server CPU, one stream, 2700 briefs with churn: 5.42% → 1.26-1.71% of a core (cputime delta over 60 s)
DOCS: none: no behaviour a doc states changed
LENSES: cost: idle tick = 1 stamp scan, one rebuild per 25 s at most, ~100 agents x 1 stream is near 1.5% of a core each; error: a failed key read or a raising collector runs fresh and is never kept, so it fails closed; races: kept value expires at 25 s, under the 30 s frame ceiling, and memo access is under `_LOCK`; test: `IdleCost.test_collectors_whose_inputs_did_not_change_are_not_re_run`; input: only file names, sizes and mtimes under the project dir, no untrusted text parsed.
## Measurements
idle server CPU, one stream, 2700 briefs with churn: 5.42% → 1.26-1.71% of a core (cputime delta over 60 s)
## Lessons
- A change-detector that watches a folder its producer also writes wakes itself: exclude what the build and guards write, and key each collector on the inputs it reads.
## Plan gaps
- added late: live.py: stop the server's own cache/lastcmd/.lock writes and the per-build brief re-parse and per-lane autonomy read f…
- failed first: step 3 key collectors on input stamps; slow idle tick; re-measure
## Files touched
- .fm-scratch/measure.py
- .fm-scratch/threads.py
- .fm-scratch/real.py
- .fm-scratch/churn.py
- .fm-scratch/lanes.py
- .fm-scratch/selfloop.py
- plugin/tests/test_live.py
- plugin/lib/sampo/live.py
- .fm-scratch/selftest.py
- .fm-scratch/loop.py
- .fm-scratch/timeone.py
