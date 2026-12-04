---
id: T-6157
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-23T03:58:23Z
updated: 2026-11-23T04:23:12Z
asked: derived
builder_model: haiku
base: 3863086c8983514080c8c12b818cd3f8a5090ae4
base_tree: d32eb13be1582ee4a59ff8ae7c451ba26e819321
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-23T03:59:15Z
plan0_scope: []
builder_returned: 2026-11-23T04:03:09Z
pilot_for: 2026-11-23T04:03:09Z
pilot_done_for: 2026-11-23T04:03:09Z
pilot_done_tip: b942037714bfc1432a99432a41c31ed9cddbd5b3
pilot_outcome: exception
reviewed_tip: b942037714bfc1432a99432a41c31ed9cddbd5b3
ptier: trivial
ptier_why: tests only
accepted_tip: b942037714bfc1432a99432a41c31ed9cddbd5b3
accepted_at: 1795406625.8
lane_stop: merged 2026-11-23T04:17:09Z
verified: strong
---
# Baseline red: test_lanes.LocalBuilder's two group-kill tests fail on trunk (killpg(424242, SIGKILL) never called through the guarded helper)
## Raw request
> Baseline red: test_lanes.LocalBuilder's two group-kill tests fail on trunk (killpg(424242, SIGKILL) never called through the guarded helper)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] test_lanes.LocalBuilder passes on the lane tip merged with trunk, the guarded kill helper's safety check kept (the test stubs what the check reads, never a real pid) — verify with `python3 plugin/tests/run.py test_lanes.LocalBuilder`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] run it on trunk, find the merge that turned it red (git log -S on the helper, the merge's brief), decide which side is right
2. [x] fix the wrong side, commit naming the culprit task; run test_lanes -k LocalBuilder plus test_left_out test_docs
## Resume here
## Docs impact
none: the test comments name the T-6095 registry
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k LocalBuilder` → ✗ exit 1 · Ran 30 tests in 9.9s (6 jobs, 16 at a time; slowest: LocalBuilderTimeRun.test_a_lane_run_cut_by_its_deadline_exits_with_its_own_status_and_resume_carries_it_on 6s, LocalBuilderTimeRun.test_a_run_that_is_not_a_lane_run_keeps_exit_1_on_a_deadline 5s, LocalBuilderTimeRun.test_a_test_that_is_still_not_written_after_the_rounds_for_it_falls_to_the_fix_rounds 3s; cpu 14.1 s) / FAILED (1 classes: test_lanes.LocalBuilder) [ran] [tree 2bc0b2a8df9d] [world c30dcdb9a4] (2026-11-23T04:00:23Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k LocalBuilder` → exit 0 · Ran 30 tests in 7.4s (6 jobs, 16 at a time; slowest: LocalBuilderTimeRun.test_a_lane_run_cut_by_its_deadline_exits_with_its_own_status_and_resume_carries_it_on 6s, LocalBuilderTimeRun.test_a_run_that_is_not_a_lane_run_keeps_exit_1_on_a_deadline 5s, LocalBuilderTimeRun.test_a_test_that_is_still_not_written_after_the_rounds_for_it_falls_to_the_fix_rounds 4s; cpu 14.6 s) / OK [ran] [tree d3e0c67fe001] [world c30dcdb9a4] (2026-11-23T04:00:45Z)
- `python3 plugin/tests/run.py test_lanes -k LocalBuilder` → ✗ exit 1 · Ran 30 tests in 17.9s (6 jobs, 16 at a time; slowest: LocalBuilderTimeRun.test_a_lane_run_cut_by_its_deadline_exits_with_its_own_status_and_resume_carries_it_on 6s, LocalBuilderTimeRun.test_a_run_that_is_not_a_lane_run_keeps_exit_1_on_a_deadline 5s, LocalBuilderTimeRun.test_a_test_that_is_still_not_written_after_the_rounds_for_it_falls_to_the_fix_rounds 4s; cpu 19.1 s; waited 6 s of 18 s wall for a slot (35%), 14 s summed over jobs) / FAILED (1 classes: test_lanes.LocalBuilder) (start tree: baseline, a test-only repair of a trunk red) [ran] [tree d3e0c67fe001] [world c30dcdb9a4] (2026-11-23T04:01:18Z)
- `python3 plugin/tests/run.py test_lanes -k LocalBuilder` → exit 0 · Ran 30 tests in 10.9s (6 jobs, 16 at a time; slowest: LocalBuilderTimeRun.test_a_lane_run_cut_by_its_deadline_exits_with_its_own_status_and_resume_carries_it_on 6s, LocalBuilderTimeRun.test_a_run_that_is_not_a_lane_run_keeps_exit_1_on_a_deadline 5s, LocalBuilderTimeRun.test_a_test_that_is_still_not_written_after_the_rounds_for_it_falls_to_the_fix_rounds 4s; cpu 15.2 s) / OK [ran] [tree d3e0c67fe001] [world c30dcdb9a4] (2026-11-23T04:01:18Z)
- (step 2) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 80 tests in 31.6s (20 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 8s, DocsProof 3s, DocsImpactResolve 3s; cpu 35.6 s); 62 more green in the cache / OK [ran] [tree d3e0c67fe001] [world c30dcdb9a4] (2026-11-23T04:01:54Z)
- (step 2) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 1.2 s) / OK [ran] [tree d3e0c67fe001] [world c30dcdb9a4] (2026-11-23T04:01:58Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes.LocalBuilder` → exit 0 · Ran 19 tests in 25.5s (5 jobs, 16 at a time; slowest: LocalBuilderTimeRun.test_a_lane_run_cut_by_its_deadline_exits_with_its_own_status_and_resume_carries_it_on 6s, LocalBuilderTimeRun.test_a_run_that_is_not_a_lane_run_keeps_exit_1_on_a_deadline 5s, LocalBuilderTimeRun.test_a_test_that_is_still_not_written_after_the_rounds_for_it_falls_to_the_fix_rounds 5s; cpu 30.0 s); 11 more green in the cache / OK [ran] [tree d3e0c67fe001] [world c30dcdb9a4] (2026-11-23T04:02:27Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k LocalBuilder` → exit 0 · Ran 30 tests in 13.3s (6 jobs, 16 at a time; slowest: LocalBuilderTimeRun.test_a_lane_run_cut_by_its_deadline_exits_with_its_own_status_and_resume_carries_it_on 6s, LocalBuilderTimeRun.test_a_run_that_is_not_a_lane_run_keeps_exit_1_on_a_deadline 5s, LocalBuilderTimeRun.test_a_test_that_is_still_not_written_after_the_rounds_for_it_falls_to_the_fix_rounds 5s; cpu 15.2 s; waited 7 s of 13 s wall for a slot (54%), 17 s summed over jobs) / OK [ran] [tree 7fe9199f9b44] [world c30dcdb9a4] (2026-11-23T04:02:54Z)
- (audit intent) `test-only: the two LocalBuilder tests register their stub pid in killsafe._STARTED for the test's duration; killpg stays mocked; T-6095's started-only guard unchanged` → guard right, tests updated, culprit named [tree 7fe9199f9b44] (2026-11-23T04:03:44Z)
- (audit adversary) `no real pid can be signalled: os.killpg is a Mock and 424242 is only in the registry inside mock.patch.dict` → safe [tree 7fe9199f9b44] (2026-11-23T04:03:45Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes.LocalBuilder` → exit 0 · Ran 30 tests in 19.9s (6 jobs, 16 at a time; slowest: LocalBuilderTimeRun.test_a_lane_run_cut_by_its_deadline_exits_with_its_own_status_and_resume_carries_it_on 6s, LocalBuilderTimeRun.test_a_run_that_is_not_a_lane_run_keeps_exit_1_on_a_deadline 5s, LocalBuilderTimeRun.test_a_test_that_is_still_not_written_after_the_rounds_for_it_falls_to_the_fix_rounds 4s; cpu 27.7 s) / OK [ran] [tree 352da69b647c] [world c30dcdb9a4] (2026-11-23T04:17:42Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b94203771)` → as recorded before the merge, after lane tip b94203771 [tree 352da69b647c] (2026-11-23T04:17:42Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b94203771)` → as recorded before the merge, after lane tip b94203771 [tree 352da69b647c] (2026-11-23T04:17:42Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b94203771)` → as recorded before the merge, after lane tip b94203771 [tree 352da69b647c] (2026-11-23T04:17:42Z)
## Log
- 2026-11-23T03:58:23Z created
- 2026-11-23T03:58:25Z set priority=urgent
- 2026-11-23T03:59:04Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6157.builder.md
- 2026-11-23T03:59:15Z focused
- 2026-11-23T03:59:15Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-23T04:03:10Z lane pilot: a git attributes file names a driver: .gitattributes sets merge=sampo-map, which the git config defines (git would run it in the pilot's own calls)
- 2026-11-23T04:17:09Z merged worktree-agent-a145d64f1b04c10f1 in merge train
- 2026-11-23T04:17:43Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T04:17:47Z done
- 2026-11-23T04:17:47Z land: close commit pending
- 2026-11-23T04:23:11Z committed f3ebe427d (1 file)
- 2026-11-23T04:23:11Z land: close committed
- 2026-11-23T04:23:12Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a145d64f1b04c10f1
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6095 [FEATURE S, active, 2 steps] pilotsig._verb (~259) and _run_headless (~899) call _kill_group on whatever Popen…
- T-1094 [FEATURE M, done, 1 steps] Fmbench.py:259-267` already kills the process group on timeout, but `fmserve.py:466` and ` — lesson: Copied error handling drifts: the …
- T-5900 [FIX M, active, 3 steps] No stub or bad pid can make any Sampo kill site signal every process: one guarded helper for all os.kill/os.killpg sites, and the test ru…
- decision 2026-11-13: Accepted the plugin supply-chain baseline after review: security-guidance 2.0.19 to 2.0.20 from the official marketplace (auto-updated 2026-11-12). …
- similar past tasks were M: consider --tier M
- the similar finished task took 1 steps
## Measurements
none: a test-only repair; the LocalBuilder class goes from 2 failures to 0 (test_lanes -k LocalBuilder)
## Lessons
- A test that stubs a kill's target must stub what the guard reads for that target, not weaken the guard: a new check on a kill path turns every test that fakes the target red.
## Plan gaps
- failed first: step 1 run it on trunk, find the merge that turned it red (git log -S on the helper, the merge's brief), d…
## Files touched
- plugin/tests/test_lanes.py
