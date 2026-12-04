---
id: T-6331
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T08:44:15Z
updated: 2026-11-25T10:36:03Z
asked: derived
builder_model: haiku
base: 83499699cb65970ee67ce4cebf5bdea355ad01fa
base_tree: 12106e88bd07e7907be0034d8385471da9001d94
predict_minutes: 26
predict_attempts: 1
plan0_at: 2026-11-25T09:26:45Z
plan0_scope: []
pilot_for: 2026-11-25T10:14:57Z
review_tree: 619d1cec234b
pilot_tip: bacaf81d5eec6e2a36be64ed5efdbeebcbff7e41
pilot_code: 4d48e814c599
pilot_ok: []
changes_asked: lane-pilot
changes_asked_at: 2026-11-25T09:47:40Z
changes_asked_tree: 7e8957a44eaf
pilot_outcome: accepted
pilot_done_for: 2026-11-25T10:14:57Z
pilot_done_tip: 1432d5e5bfb371dccb009a4109d5250f91f633b9
builder_returned: 2026-11-25T10:14:57Z
reviewed_tip: 1432d5e5bfb371dccb009a4109d5250f91f633b9
ptier: small
ptier_why: claimed S
accepted_tip: 1432d5e5bfb371dccb009a4109d5250f91f633b9
accepted_at: 1795601814.5
lane_stop: merged 2026-11-25T10:25:37Z
verified: strong
unproven: [perf-typed]
---
# lane pilot --all reviews returned lanes one at a time from a list fixed at its start: on 2026-11-25 one sweep held its lock 27+ min (08:16-08:43) while 6 lanes retried at 08:28 waited for the next sweep; review up to PILOT_SWEEP_MAX lanes at once and pick up lanes returned or retried mid-sweep
## Raw request
> lane pilot --all reviews returned lanes one at a time from a list fixed at its start: on 2026-11-25 one sweep held its lock 27+ min (08:16-08:43) while 6 lanes retried at 08:28 waited for the next sweep; review up to PILOT_SWEEP_MAX lanes at once and pick up lanes returned or retried mid-sweep
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the sweep reviews up to PILOT_SWEEP_MAX lanes concurrently (one row each, a crash stays its own row) and a lane retried during the sweep is reviewed before it ends — verify with `python3 plugin/tests/run.py test_lanepilot -k SweepParallel`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: SweepParallel red on trunk (sequential, start-time list)
2. [x] a bounded thread pool over pilot(p, i, main); after each pass re-list the awaiting lanes once more and review the new ones; NUMBERS: sweep wall time for 6 lanes before and after
## Resume here
<!-- auto -->
- 2026-11-25T10:12:56Z step 1/2: test-first: SweepParallel red on trunk (sequential, start-time list)
- git: worktree-agent-a1367e6b6943ef855; 0 uncommitted
- touched since last checkpoint: plugin/tests/test_lanepilot.py, plugin/lib/sampo/lanepilot.py
## Docs impact
none: no doc says lane pilot --all runs one lane at a time (grep of docs and plugin markdown for the wording)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanepilot -k SweepParallel` → ✗ exit 1 · Ran 4 tests in 5.6s (1 jobs, 16 at a time; slowest: SweepParallel 1s; cpu 4.8 s) / FAILED (1 classes: test_lanepilot.SweepParallel) [ran] [tree 8e497060ccbf] [world c30dcdb9a4] (2026-11-25T09:29:46Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot -k SweepParallel` → ✗ exit 1 · Ran 4 tests in 18.5s (1 jobs, 16 at a time; slowest: SweepParallel 8s; cpu 2.3 s) / FAILED (1 classes: test_lanepilot.SweepParallel) [ran] [tree a1172de7a92b] [world c30dcdb9a4] (2026-11-25T09:32:39Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k SweepParallel` → exit 0 · Ran 4 tests in 9.3s (1 jobs, 16 at a time; slowest: SweepParallel 8s; cpu 2.3 s) / OK [ran] [tree 94390281f6d5] [world c30dcdb9a4] (2026-11-25T09:32:58Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot -k SweepParallel` → exit 0 · Ran 4 tests in 9.4s (1 jobs, 16 at a time; slowest: SweepParallel 8s; cpu 2.3 s) / OK [ran] [tree 94390281f6d5] [world c30dcdb9a4] (2026-11-25T09:33:10Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k SweepParallel` → exit 0 · Ran 4 tests in 8.7s (4 jobs, 16 at a time; slowest: SweepParallel.test_pilot_sweep_max_one_runs_the_lanes_one_at_a_time 3s, SweepParallel.test_up_to_pilot_sweep_max_lanes_run_at_once_and_never_more 2s, SweepParallel.test_a_lane_returned_during_the_sweep_is_reviewed_before_it_ends 2s; cpu 2.9 s) / OK [ran] [tree 129ad00f3d6c] [world c30dcdb9a4] (2026-11-25T09:39:17Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k SweepParallel` → exit 0 · Ran 4 tests in 9.7s (4 jobs, 16 at a time; slowest: SweepParallel.test_pilot_sweep_max_one_runs_the_lanes_one_at_a_time 3s, SweepParallel.test_up_to_pilot_sweep_max_lanes_run_at_once_and_never_more 2s, SweepParallel.test_a_lane_returned_during_the_sweep_is_reviewed_before_it_ends 2s; cpu 2.9 s; waited 7 s of 10 s wall for a slot (71%), 15 s summed over jobs) / OK [ran] [tree b095b44ac8b7] [world c30dcdb9a4] (2026-11-25T09:41:23Z)
- (step 2) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 147 tests in 149.7s (43 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 15s, DocsProof 4s, DocsImpactResolve 3s; cpu 47.3 s; waited 128 s of 150 s wall for a slot (86%), 884 s summed over jobs) / OK [ran] [tree b095b44ac8b7] [world c30dcdb9a4] (2026-11-25T09:44:02Z)
- (step 2) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 1.3 s) / OK [ran] [tree b095b44ac8b7] [world c30dcdb9a4] (2026-11-25T09:44:05Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k SweepParallel` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k SweepParallel [ran] [world c30dcdb9a4] (2026-11-25T10:05:28Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot -k SweepParallel` → ✗ exit 1 · Ran 9 tests in 6.6s (9 jobs, 16 at a time; slowest: SweepParallel.test_a_child_ending_frees_its_slot_for_a_lane_returned_at_once 1s, SweepParallel.tes … test_lanepilot.SweepParallel.test_pilot_sweep_max_one_runs_the_lanes_one_at_a_time, test_lanepilot.SweepParallel.test_up_to_pilot_sweep_max_lanes_run_at_once_and_never_more, test_lanepilot.SweepParallel.test_a_crash_is_its_own_row_and_the_other_lanes_still_run, test_lanepilot.SweepParallel.test_a_child_ending_frees_its_slot_for_a_lane_returned_at_once, test_lanepilot.SweepParallel.test_a_child_stderr_reason_has_no_control_characters, +4 more) [ran] [tree 94185dc73e55] [world c30dcdb9a4] (2026-11-25T10:08:36Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot -k SweepParallel` → exit 0 · Ran 9 tests in 4.7s (9 jobs, 16 at a time; slowest: SweepParallel.test_a_child_ending_frees_its_slot_for_a_lane_returned_at_once 4s, SweepParallel.test_pilot_sweep_max_one_runs_the_lanes_one_at_a_time 3s, SweepParallel.test_a_lane_returned_during_a_pass_starts_before_the_pass_ends 3s; cpu 4.0 s) / OK [ran] [tree 619d1cec234b] [world c30dcdb9a4] (2026-11-25T10:09:16Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k SweepParallel` → exit 0 · Ran 9 tests in 10.3s (9 jobs, 16 at a time; slowest: SweepParallel.test_a_child_ending_frees_its_slot_for_a_lane_returned_at_once 4s, SweepParallel.test_a_lane_returned_during_a_pass_starts_before_the_pass_ends 3s, SweepParallel.test_pilot_sweep_max_one_runs_the_lanes_one_at_a_time 3s; cpu 4.6 s; waited 6 s of 10 s wall for a slot (58%), 34 s summed over jobs) / OK [ran] [tree 619d1cec234b] [world c30dcdb9a4] (2026-11-25T10:13:32Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 619d1cec234b] (2026-11-25T10:16:49Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 619d1cec234b] (2026-11-25T10:16:50Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k SweepParallel` → exit 0 · Ran 9 tests in 6.6s (9 jobs, 16 at a time; slowest: SweepParallel.test_a_child_ending_frees_its_slot_for_a_lane_returned_at_once 4s, SweepParallel.test_pilot_sweep_max_one_runs_the_lanes_one_at_a_time 3s, SweepParallel.test_a_lane_returned_during_a_pass_starts_before_the_pass_ends 3s; cpu 4.9 s) / OK [ran] [tree 5c6ee1ddf0bc] [world c30dcdb9a4] (2026-11-25T10:31:38Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1432d5e5b)` → as recorded before the merge, after lane tip 1432d5e5b [tree 5c6ee1ddf0bc] (2026-11-25T10:31:38Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1432d5e5b)` → as recorded before the merge, after lane tip 1432d5e5b [tree 5c6ee1ddf0bc] (2026-11-25T10:31:38Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1432d5e5b)` → as recorded before the merge, after lane tip 1432d5e5b [tree 5c6ee1ddf0bc] (2026-11-25T10:31:38Z)
## Log
- 2026-11-25T08:44:15Z created
- 2026-11-25T08:47:58Z steer: T-6322 adds a process-global auditrun._DEFER list; a threaded sweep would defer audits into the wrong lane's list, so run each lane's pilot in its own process (subprocess of sampo lane pilot ID --json, as pilotsig does), not a thread
- 2026-11-25T09:26:10Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6331.builder.md
- 2026-11-25T09:26:45Z focused
- 2026-11-25T09:26:45Z predicted from its closes: 26 min, 1 attempt(s)
- 2026-11-25T09:44:21Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-25T09:48:17Z lane pilot: changes needed: intent, adversary after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-25T10:04:39Z steer: round-2: refill free slots from a re-read awaiting list as each child ends (not after the pass drains); a lane retried mid-sweep at a new tip is reviewed again (key 'ran' by tid+tip); install a SIGTERM handler for the sweep that kills and reaps the children (same path as the finally); strip control characters from a child's stderr reason. The env override and out-of-process children stay (needed for parallel)
- 2026-11-25T10:04:40Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a8c1ad4d49dcfdf30 removed, work kept on worktree-agent-a8c1ad4d49dcfdf30 (forced: the pilot's review ended changes_asked after its fix round; the builder returned long ago (T-6305 class))
- 2026-11-25T10:05:34Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6331.builder.md
- 2026-11-25T10:06:05Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a1367e6b6943ef855: its start point is now this checkout's (was af1cd5394); work done in the other is not in this diff
- 2026-11-25T10:06:05Z focused
- 2026-11-25T10:25:37Z merged worktree-agent-a1367e6b6943ef855 in merge train
- 2026-11-25T10:31:50Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-25T10:31:54Z done
- 2026-11-25T10:31:54Z land: close commit pending
- 2026-11-25T10:36:01Z committed ff6a7774a (1 file)
- 2026-11-25T10:36:02Z land: close committed
- 2026-11-25T10:36:03Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a1367e6b6943ef855
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6226 [PERFORMANCE S, done, 2 steps] Pilot retries a round its own bug spent: a lane stamped changes_asked after a fix round… — lesson: A retry must spend itself before…
- T-5708 [FEATURE S, done, 4 steps] Lane pilot: spawn on builder return, one report line per lane, metrics — lesson: A detached child that reports back to its spawner must…
- T-5411 [PERFORMANCE M, done, 1 steps] PERFORMANCE: small tasks take hours from start to landed in kith (the user, 2026-11-20:… — lesson: A session follows the next step …
- decision 2026-11-25: [revisit: when plugin/lib/sampo/bus.py changes @b58ced158291] T-6238 lease rule: a builder's return drops only builder-made leases (tags scope, edit…
## Close fields
CHANGELOG: lane pilot --all reviews up to PILOT_SWEEP_MAX returned lanes at once, each in its own process, and picks up lanes retried mid-sweep (T-6331).
TITLE: lane pilot --all sweeps returned lanes in parallel (T-6331)
LESSON: a sweep that holds a lock for its whole run must bound its concurrency and re-list its queue after each pass, or one slow lane starves the retried lanes queued behind it.
NUMBERS: sweep wall time for 6 stubbed lanes (0.8 s each): sequential (width 1) 5.14 s -> parallel (width 3) 1.72 s (scratch timing of _sweep_pass, all 6 rows answered in both)
DOCS: none: no doc says lane pilot --all runs one lane at a time (grep of docs and plugin markdown for the wording)
LENSES: cost: one child process per lane, at most PILOT_SWEEP_MAX live at once, each bounded by VERB_WALL_S (2 h); error: a child that dies, prints garbage or overruns becomes that lane's own exception row, and the sweep goes on, so it fails closed with no accept; races: the child records its own outcome and the sweep records only rows it made for a child that gave none, while the lock is held through the sweep; test: test_a_crash_is_its_own_row_and_the_other_lanes_still_run fails without the change, since the sequential sweep has no crash row; input: lane ids come from the awaiting list and go to argv with no shell, and child stdout and stderr are capped at ANSWER_MAX and ERR_MAX.
## Measurements
sweep wall time for 6 stubbed lanes (0.8 s each): sequential (width 1) 5.14 s -> parallel (width 3) 1.72 s (scratch timing of _sweep_pass, all 6 rows answered in both)
## Lessons
- a sweep that holds a lock for its whole run must bound its concurrency and re-list its queue after each pass, or one slow lane starves the retried lanes queued behind it.
## Plan gaps
- failed first: step 1 test-first: SweepParallel red on trunk (sequential, start-time list)
- failed first: step 2 a bounded thread pool over pilot(p, i, main); after each pass re-list the awaiting lanes once more …
## Files touched
- plugin/tests/test_lanepilot.py
- plugin/lib/sampo/lanepilot.py
- plugin/tests/test_lanepilot_fix.py
- .fm-scratch/numbers.py
- .fm-scratch/t6331_sweep_timing.py
- plugin/tests/run.py
