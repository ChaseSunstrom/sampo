---
id: T-6104
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-23T03:02:05Z
updated: 2026-11-23T04:33:03Z
asked: verbatim
builder_model: haiku
base: 479fdefa0485a992739e5f9c9bf13f1c4ca40311
base_tree: 38623f1b71197360d80e6454502ec4761abc9ef8
predict_minutes: 42
predict_attempts: 1
plan0_at: 2026-11-23T03:47:16Z
plan0_scope: []
builder_returned: 2026-11-23T03:56:27Z
pilot_for: 2026-11-23T03:56:27Z
pilot_done_for: 2026-11-23T03:56:27Z
pilot_done_tip: a52ff0b7e2fd53a71f9522e5f7154b17000c9aef
pilot_outcome: exception
reviewed_tip: a52ff0b7e2fd53a71f9522e5f7154b17000c9aef
ptier: normal
ptier_why: claimed M; 95 changed lines
accepted_tip: a52ff0b7e2fd53a71f9522e5f7154b17000c9aef
accepted_at: 1795406251.5
lane_stop: merged 2026-11-23T04:13:03Z
verified: strong
---
# Sampo lane recover counts a returned Claude builder as alive: record the agent's stop…
## Raw request
> FIX: sampo lane recover counts a returned Claude builder as alive: record the agent's stop (the SubagentStop event and its returned report) on the lane so recover and the stall hints act at once (sibling of the open "Lane stall/recover hints misfire on resumed builders" task; fold if it is the same cause).
> CONTEXT: the user (2026-11-22 21:0x): "try to use haiku for everything instead of sonnet, so we can get more done with the little usage we have left, and for every single failure/possible failure, have automations or something in place so stuff like that doesn't happen again, and cost is saved, and performance, and its faster".
> CONTEXT: failures seen this evening, each needing a lead turn: T-6090 parked on a lanes.py conflict twice, T-5707 and T-6061 parked (lanepilot.py, test_child_launch.py, lanes.py); T-6048 and T-6062 each grew a docs/map line past 2000 chars (test_docs.MapShards red at land); sampo lane recover refused T-6090 "builder's process is alive" after its agent had returned; sampo lane brief refused T-6089 "waits on T-6044: still building" after T-6044's merge 0ec3dc293 was in foreman/build; four builders lost a turn when the harness refused their .fm-scratch/report.md write ("Subagents should return findings as text"); T-6088's local run spent its output budget thinking 3 times and hit the deadline before step 1; sampo task prove refuses a test-only repair of a trunk red.
> DONE-WHEN: a lane whose builder agent stopped is recoverable immediately :: python3 plugin/tests/run.py test_lanes -k RecoverAfterStop
## Interpretation
Reading 1 (chosen): the cause is in the stop classifier. lanes.recover (lanes.py 1836) refuses with 'builder's process is alive' (1864-1865) because the lane's only process record is builder_proc, the launching session's process, which stays alive after a Claude builder returns. stop_causes (lanes.py 1600) takes the ended branch (commits ahead on a clean tree gives no_report, 1648-1653) only when that process is 'stopped'; for 'alive' it asks only whether the lane is stalled or its last merge attempt is old. A returned Claude builder is stamped builder_returned by the SubagentStop hook (hooks._mark_builder, hooks.py 8802, called at 9172) and read by _builder_returned (lanes.py 9989), but stop_causes never uses that stamp. The fix: an alive lane whose builder_returned stamp is set, and whose lane shows no file or commit change since the stamp, takes the same ended branch at once. This is the same cause as the open sibling T-3337 ('Lane stall/recover hints misfire on resumed builders'), so T-3337 is folded into this task. Reading 2: have the SubagentStop hook write a lane_stop record or clear builder_proc: ruled out, because the hook runs async and touches hooks.py, the stamp already carries the fact, and clearing builder_proc would misread a resumed builder.
## Assumptions (confidence)
## Acceptance criteria
- [x] a lane whose builder agent stopped is recoverable immediately — verify with `python3 plugin/tests/run.py test_lanes -k RecoverAfterStop`
- [x] the open 'Lane stall/recover hints misfire on resumed builders' task is read first: the same cause is fixed here and that task dropped as done in T-6104 — verify with `python3 plugin/tests/run.py test_lanes -k RecoverAfterStop`
## Non-goals
## Approach (options → choice → why)
1) Reuse the stamp and the ended branch: _builder_returned (lanes.py 9989), the newest-change and moved-past tests already in stop_causes, and the no_report cause (1447, 1652). fails if: a resumed builder (SendMessage) keeps a stale stamp: the resume path (hooks._mark_builder with returned False, hooks.py 8758) must clear it, and the test covers that case. 2) A new lane_stop record written by the SubagentStop hook. fails if: the lane is read before the async hook writes it, and it adds a hooks change that needs its own adversary pass. 3) Let recover ignore builder_proc. fails if: it recovers a builder that is still at work, the case T-2354 exists to stop. Choice 1 (75%). Never let a stubbed Popen's pid reach os.kill/os.killpg; never write real home paths, user names or hosts into tests or commits. 4) Do less: shorten recover's 15-minute quiet window. fails if: a builder still working gets recovered.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: RecoverAfterStop red on trunk (an alive builder_proc with a builder_returned stamp and a commit ahead on a clean tree, with no lane change since the stamp: stop_causes names no_report and recover runs; a lane changed after the stamp, and a resumed builder whose stamp is cleared, are still refused)
2. [x] implementation in lanes.stop_causes (1600-1653) and recover's refusal (1836-1870); T-3337 folded into this task and its note closed as folded; no docs/map line
## Resume here
<!-- auto -->
- 2026-11-23T03:55:04Z step 1/2: test-first: RecoverAfterStop red on trunk (an alive builder_proc with a builder_returned stamp and a commit ahead on a clean tree, with no lane change since the stamp: stop_causes names no_report and recover runs; a lane changed after the stamp, and a resumed builder whose stamp is cleared, are still refused)
- git: worktree-agent-aec21eac40f118fa4; 0 uncommitted
- touched since last checkpoint: plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py
## Docs impact
none: the docstrings carry the rule; the brief says no docs/map line.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k RecoverAfterStop` → ✗ exit 1 · Ran 3 tests in 4.0s (1 jobs, 16 at a time; slowest: RecoverAfterStop 1s; cpu 3.6 s) / FAILED (1 classes: test_lanes.RecoverAfterStop) [ran] [tree b44730981ec1] [world c30dcdb9a4] (2026-11-23T03:49:22Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k RecoverAfterStop` → ✗ exit 1 · Ran 3 tests in 1.7s (1 jobs, 16 at a time; slowest: RecoverAfterStop 1s; cpu 1.4 s) / FAILED (1 classes: test_lanes.RecoverAfterStop) [ran] [tree bdee45233978] [world c30dcdb9a4] (2026-11-23T03:49:58Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k RecoverAfterStop` → ✗ exit 1 · Ran 3 tests in 1.5s (1 jobs, 16 at a time; slowest: RecoverAfterStop 1s; cpu 1.3 s) / FAILED (1 classes: test_lanes.RecoverAfterStop) [ran] [tree 9618b3ba3170] [world c30dcdb9a4] (2026-11-23T03:50:05Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k RecoverAfterStop` → exit 0 · Ran 3 tests in 1.7s (1 jobs, 16 at a time; slowest: RecoverAfterStop 1s; cpu 1.4 s) / OK [ran] [tree ecd0af6d1e7c] [world c30dcdb9a4] (2026-11-23T03:50:18Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k LaneRecovery` → exit 0 · Ran 29 tests in 9.6s (29 jobs, 16 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, LaneRecovery.test_every_stop_cause_has_one_recovery_and_a_scenario_that_classifies_to_it 3s, LaneRecovery.test_the_cap_never_blocks_a_task_whose_lane_is_being_worked 3s; cpu 16.9 s) / OK [ran] [tree ecd0af6d1e7c] [world c30dcdb9a4] (2026-11-23T03:50:32Z)
- (step 2) `python3 plugin/tests/run.py test_recover` → exit 0 · Ran 85 tests in 20.4s (12 jobs, 16 at a time; slowest: Cause 3s, ParkedReturned 3s, Recover 1s; cpu 26.1 s) / OK [ran] [tree ecd0af6d1e7c] [world c30dcdb9a4] (2026-11-23T03:50:53Z)
- (step 2) `python3 plugin/tests/run.py test_lanes --deadline 500` → ✗ exit 1 · Ran 537 tests in 158.0s (206 jobs, 16 at a time; slowest: Lanes 87s, LaneRecovery 37s, Land 14s; cpu 278.3 s; waited 52 s of 158 s wall for a slot (33%), 524 s summed over jobs) / FAILED (1 classes: test_lanes.LocalBuilder) [ran] [tree ecd0af6d1e7c] [world c30dcdb9a4] (2026-11-23T03:53:34Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k LocalBuilder` → ✗ exit 1 · Ran 30 tests in 11.6s (20 jobs, 16 at a time; slowest: LocalBuilderTimeRun.test_a_lane_run_cut_by_its_deadline_exits_with_its_own_status_and_resume_carries_it_on 6s, LocalBuilderTimeRun.test_a_run_that_is_not_a_lane_run_keeps_exit_1_on_a_deadline 5s, LocalBuilderTimeRun.test_a_test_that_is_still_not_written_after_the_rounds_for_it_falls_to_the_fix_rounds 5s; cpu 18.1 s) / FAILED (2 classes: test_lanes.LocalBuilder.test_a_cut_run_kills_its_group_only_through_the_guarded_helper, test_lanes.LocalBuilder.test_a_wrapper_that_is_stopped_takes_the_child_group_with_it) [ran] [tree ecd0af6d1e7c] [world c30dcdb9a4] (2026-11-23T03:53:50Z)
- (step 2) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 86 tests in 20.7s (22 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 6s, DocsProof 3s, DocsImpactResolve 3s; cpu 31.8 s); 56 more green in the cache / OK [ran] [tree ecd0af6d1e7c] [world c30dcdb9a4] (2026-11-23T03:54:21Z)
- (step 2) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 1.1 s) / OK [ran] [tree ecd0af6d1e7c] [world c30dcdb9a4] (2026-11-23T03:54:24Z)
- `python3 plugin/tests/run.py test_lanes -k RecoverAfterStop` → ✗ exit 1 · Ran 3 tests in 7.7s (1 jobs, 16 at a time; slowest: RecoverAfterStop 1s; cpu 6.5 s) / FAILED (1 classes: test_lanes.RecoverAfterStop) (start tree + this task's tests) [ran] [tree ecd0af6d1e7c] [world c30dcdb9a4] (2026-11-23T03:54:47Z)
- `python3 plugin/tests/run.py test_lanes -k RecoverAfterStop` → exit 0 · Ran 3 tests in 2.9s (1 jobs, 16 at a time; slowest: RecoverAfterStop 1s; cpu 2.1 s) / OK [ran] [tree ecd0af6d1e7c] [world c30dcdb9a4] (2026-11-23T03:54:47Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k RecoverAfterStop` → exit 0 · Ran 3 tests in 2.3s (1 jobs, 16 at a time; slowest: RecoverAfterStop 1s; cpu 1.9 s) / OK [ran] [tree ecd0af6d1e7c] [world c30dcdb9a4] (2026-11-23T03:56:02Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k RecoverAfterStop` → exit 0 · Ran 3 tests in 2.3s (1 jobs, 16 at a time; slowest: RecoverAfterStop 1s; cpu 1.9 s) / OK [ran] [tree ecd0af6d1e7c] [world c30dcdb9a4] (2026-11-23T03:56:02Z)
- (audit intent) `read _returned_quiet and its use in stop_causes and recover: a live launcher whose agent returned (SubagentStop stamp) with the lane quiet since reads as ended` → matches the cause; no_report keeps its merge pointer per the existing contract [tree ecd0af6d1e7c] (2026-11-23T03:57:29Z)
- (audit edge) `git failure gives inf, not quiet, fails closed; a resume mid-call refuses rather than recovers` → RecoverAfterStop red first then green [tree ecd0af6d1e7c] (2026-11-23T03:57:30Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k RecoverAfterStop` → exit 0 · Ran 3 tests in 3.2s (1 jobs, 16 at a time; slowest: RecoverAfterStop 2s; cpu 2.1 s) / OK [ran] [tree d32eb13be158] [world c30dcdb9a4] (2026-11-23T04:14:48Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k RecoverAfterStop` → exit 0 · Ran 3 tests in 3.2s (1 jobs, 16 at a time; slowest: RecoverAfterStop 2s; cpu 2.1 s) / OK [ran] [tree d32eb13be158] [world c30dcdb9a4] (2026-11-23T04:14:48Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a52ff0b7e)` → as recorded before the merge, after lane tip a52ff0b7e [tree d32eb13be158] (2026-11-23T04:14:48Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a52ff0b7e)` → as recorded before the merge, after lane tip a52ff0b7e [tree d32eb13be158] (2026-11-23T04:14:48Z)
## Log
- 2026-11-23T03:02:05Z created
- 2026-11-23T03:46:51Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6104.builder.md
- 2026-11-23T03:47:16Z focused
- 2026-11-23T03:47:16Z predicted from its closes: 42 min, 1 attempt(s)
- 2026-11-23T03:56:27Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-23T03:56:27Z lane pilot: a git attributes file names a driver: .gitattributes sets merge=sampo-map, which the git config defines (git would run it in the pilot's own calls)
- 2026-11-23T03:57:31Z includes T-3337: Lane stall/recover hints misfire on resumed builders: after SendMessage resumes a…
- 2026-11-23T04:13:03Z merged worktree-agent-aec21eac40f118fa4 in merge train
- 2026-11-23T04:14:56Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T04:15:02Z done
- 2026-11-23T04:15:02Z land: close commit pending
- 2026-11-23T04:33:02Z committed f1a12ec99 (1 file)
- 2026-11-23T04:33:03Z land: close committed
- 2026-11-23T04:33:03Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aec21eac40f118fa4
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6105 [FIX M, planned, 2 steps] A dependency whose merge is already in the integration branch counts as met at brief…
- T-6103 [FIX M, active, 2 steps] A builder returns a lane that would pass the land's repo-shape gate: its finish check…
- T-6108 [FIX M, done, 2 steps] Sampo task prove accepts a test-only repair of a trunk red: red on the start tree's HEAD… — lesson: a prove's start-tree run must keep the …
- decision 2026-11-17: JARVIS box synced from the T-4910 lane (trunk 47e01ca53 merged with T-4910's README rules) on the user's 'update sampo on the jarvis machine and hav…
- the similar finished task took 2 steps
- start here (files T-6108 touched): plugin/tests/test_prove.py, plugin/lib/sampo/cli.py
## Close fields
CHANGELOG: sampo lane recover and the stop hints read a live Claude builder whose agent returned, with its lane quiet since, as stopped, so it recovers at once (T-6104).
TITLE: Recover reads a returned Claude builder as stopped (T-6104)
LESSON: A process that stays alive after its agent returned is no proof the work is still running: the return stamp and the lane's quiet since decide the stop.
NUMBERS: none: a stop classification fix; the stall wait it removes was not measured.
DOCS: none: the docstrings carry the rule; the brief says no docs/map line.
WHY-NOT-CAUGHT: none: the stop-cause tests never covered a live builder whose agent returned with the lane quiet; RecoverAfterStop now pins it.
LENSES: cost: `_newest` (≤20000 files) runs per alive, returned, kind-less builder per stop_causes call; error: git failure → inf → not quiet, fails closed; races: stamp read once per call, a resume mid-call refuses rather than recovers; test: test_a_returned_live_builder_with_uncommitted_work_is_recovered_at_once fails without the change; input: stamp and lane paths are sampo-written, no external text.
## Measurements
none: a stop classification fix; the stall wait it removes was not measured.
## Why not caught
none: the stop-cause tests never covered a live builder whose agent returned with the lane quiet; RecoverAfterStop now pins it.
## Lessons
- A process that stays alive after its agent returned is no proof the work is still running: the return stamp and the lane's quiet since decide the stop.
## Plan gaps
- failed first: step 1 test-first: RecoverAfterStop red on trunk (an alive builder_proc with a builder_returned stamp and …
- failed first: step 2 implementation in lanes.stop_causes (1600-1653) and recover's refusal (1836-1870); T-3337 folded in…
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
