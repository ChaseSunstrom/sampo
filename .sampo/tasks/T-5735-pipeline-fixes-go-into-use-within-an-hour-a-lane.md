---
id: T-5735
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T07:51:23Z
updated: 2026-11-22T19:17:08Z
builder_model: haiku
base: 66ec37838a5e53f1e01ecef7140cf6d570317061
base_tree: 60bddebcedd3d821ee64ffead931f43203697a09
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T08:29:25Z
plan0_scope: []
pilot_for: 2026-11-22T14:41:25Z
review_tree: edd81d1791f8
lane_stop_tip: b0529ba297d2e449f7cc973e6f7a4b207e3b94b8
builder_returned: 2026-11-22T14:41:25Z
reviewed_tip: 5e4a40d12448a93d5015ca6b6fd5fbbc25342d2e
ptier: normal
ptier_why: claimed M; 15 files; 712 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, 3 left out
accepted_at: 1795358548.2
lane_stop: merged 2026-11-22T15:22:41Z
verified: strong
unproven: [docs, perf-typed]
---
# Pipeline fixes go into use within an hour. A lane whose diff touches the pipeline itself…
## Raw request
> PERF!: Pipeline fixes go into use within an hour. A lane whose diff touches the pipeline itself trains ahead of every other lane even when it is not tagged PERFORMANCE: the land and train, lane brief/accept/start, the test runner and affected selection, the check gates, the hot hooks. A conflict in such a lane leads `sampo next`, and the lane pilot launches its recover first. Every long-running Sampo process re-execs onto the new trunk within a minute of the merge: land, pilot, ahead, the watchers. The ledger records each pipeline lane's filed-to-in-use hours, and `sampo status` shows the median. Test: a pipeline lane accepted behind 20 feature lanes trains in the next train.
> CONTEXT: the user 2026-11-22: "But why isn't it all that much better? And what about when fixes are made that allow more fixes to be made quicker, etc. Thats what I meant by compound growth" and "How come the compound stuff takes forever to start going into effect?". Measured: throughput is CPU-bound (load 45-50 on 16 cores at ~72 merged lanes a day, about 256 core-minutes per lane) and bound by the main session's turns (~125 lanes a day). A fix only compounds once it is in use. T-5368 (the land's closes take seconds) was filed 2026-11-19 13:57Z and went into use 2026-11-22 07:46Z, 65 hours later, because it sat in the slow land it fixes. It was forced first by hand with a one-off train. In an hourly model, a 65 h filed-to-in-use time with 0.3% gain per fix doubles throughput by day 12. A 2 h time with the biggest measured cost cut first (about 1% per fix) doubles it by day 3.
## Interpretation
Reading 1: a fix to the pipeline itself (the land and train, lane brief/accept/start, the test runner and affected selection, the check gates, the hot hooks and guard) trains ahead of every other lane whatever its type. A conflict-parked one leads `sampo next` with its recover. Every long-running Sampo process uses the new code within minutes of the merge, and each pipeline lane's filed-to-in-use hours are recorded, so the delay is measured. Reading 2: narrower: only reorder the land so pipeline lanes merge first, and leave other processes and measurement alone. Chosen: Reading 1, because the user asked why compounding starts slowly. T-5368 sat 65 hours, partly in a conflict park and partly behind old code in long-running processes, so ordering alone would leave most of that delay.
## Assumptions (confidence)
## Acceptance criteria
- [x] A lane whose diff touches a PIPELINE_PATHS file is express whatever its type, and trains in the next train ahead of 20 earlier feature lanes — verify with `python3 plugin/tests/run.py test_train -k pipeline`
- [x] A long-running loop re-execs at the next unit boundary after the code stamp changes and never mid-unit — verify with `python3 plugin/tests/run.py test_train -k code_stamp`
- [x] A conflict-parked pipeline lane leads sampo next with its recover line, and the ledger records filed, merged and first-used times, with the median in sampo status — verify with `python3 plugin/tests/run.py test_measure -k pipeline_in_use`
- [x] Pipeline fixes go into use within an hour: a seeded pipeline lane accepted at t0 is merged and its code stamp picked up by the running loops before t0+60 min in the simulated land, and sampo status flags a median above an hour — verify with `python3 plugin/tests/run.py test_measure -k within_hour`
## Non-goals
- Decision: cli.py (12k lines) and core.py (10k) are touched by most lanes, so a whole-file match would make nearly every lane express. They are listed by top-level function in `train.PIPELINE_FUNCS` (cli.py: task_finish, _close_affected, _finish_gaps, affected, _check_affected, cmd_check, _affected_why; core.py: next_for, lock, scratch_tree) and matched from `git diff -U0` hunk headers. Every other pipeline module is matched whole-file in `PIPELINE_PATHS`.
- Decision: the verify pass (`pm_run`) skips the re-exec while a HEAD probe is pending (`probed` and `patience` are lost on exec); it re-execs at the first boundary after the probe settles.
- Non-goal: a lane pilot, ahead runner and check-worker loop do not exist as long-lived processes on this base, so there is no re-exec wiring for them; `pm_run`, `watch._follow` and the land's own restart (now asked through `CodeWatch`) are the loops that exist. Wire a new loop through `train.process_watch()` and `train.unit_boundary()` when one is added.
- Non-goal: the land's restart is not switched off by `SAMPO_NO_REEXEC` (unchanged from before).
## Approach (options → choice → why)
1) use what exists: tag pipeline tasks PERFORMANCE so land_key and is_express (train.py:2603, T-3796, T-5023; batched in live mode by T-5726) already sort them first. Outcome: no code. Fails because tagging is by hand: a FIX to train.py (T-5518) or a FEATURE to lanes.py is not express, and processes other than the land keep old code. 2) do less: only is_express, which is true when the lane's diff against main touches PIPELINE_PATHS. Outcome: pipeline lanes merge first. Fails because a conflict-parked pipeline lane still waits for a person, the pilot, ahead runner and check workers keep old code, and nothing measures the delay. 3) pipeline-aware express plus code-stamp re-exec plus a ledger. A PIPELINE_PATHS tuple sits in train.py. is_express is also true when `git diff --name-only main...tip` touches it, cached per tip so an unchanged lane costs no git process. A conflict-parked pipeline lane leads `sampo next` with its `sampo lane recover ID` line. The land already re-execs at train.py:3610. The other long-running loops (lane pilot, ahead runner, check workers) read one code stamp, the newest mtime of plugin/lib/sampo/*.py, between units of work and re-exec when it changes, never mid-unit. Ledger rows record filed, merged and first-used times per pipeline lane, and `sampo status` shows their median. Outcome: a pipeline fix is in use within an hour of its accept. Fails if the stamp check is costly (one stat pass per unit) or a re-exec loses a unit (it runs only between units; tested). 4) restart every Sampo process on each merge (kill and respawn). Outcome: simplest. Fails because it kills in-flight tests, closes and holds. Choice 3 (80%): it covers order, conflict, adoption and measurement, reusing the land's existing execv and the express path.
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/files-lib-4.md, plugin/lib/sampo/cli.py, docs/map/files-lib-2.md, docs/map/files-lib-3.md, plugin/lib/sampo/hooks.py; past FIXes T-5470, T-5472, T-5845.
## Execution prompt
## Steps
1. [x] Add PIPELINE_PATHS and is_express by diff, cached per tip, with tests written red first
2. [x] Make a parked pipeline lane lead sampo next with its recover line
3. [x] Add a code-stamp re-exec between units in the pilot, ahead runner and check worker loops
4. [x] Add ledger rows for filed, merged and first-used times, the median in sampo status, and docs/map plus MASTER.md lines
## Resume here
<!-- auto -->
- 2026-11-22T09:38:10Z steps 4/4 done
- git: worktree-agent-a6019b871a1a0b4be; 9 uncommitted: docs/map/files-lib-3.md, docs/map/files-lib-6.md, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/measure.py, plugin/lib/sampo/train.py, plugin/lib/sampo/watch.py, plugin/tests/test_measure.py, plugin/tests/test_train.py
- touched since last checkpoint: plugin/lib/sampo/measure.py, plugin/lib/sampo/core.py, plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/watch.py, plugin/tests/test_train.py, plugin/tests/test_measure.py, docs/map/files-lib-6.md, docs/map/files-lib-3.md
## Docs impact
MASTER.md fmmeasure line, docs/map/files-lib-3.md (pipeline-in-use), docs/map/files-lib-6.md (pipeline lanes, code-stamp re-exec)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_train -k pipeline 2>&1 | tail -25` → ✗ exit 1 · Ran 6 tests in 176.6s (1 jobs, 16 at a time; slowest: PipelineLanesTrainFirst 90s; cpu 27.8 s) / FAILED (1 classes: test_train.PipelineLanesTrainFirst) [ran] [tree a8ddfd4451ad] [world c30dcdb9a4] (2026-11-22T08:39:39Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k pipeline 2>&1 | tail -15` → exit 0 · Ran 6 tests in 94.3s (1 jobs, 16 at a time; slowest: PipelineLanesTrainFirst 92s; cpu 25.5 s) / OK [ran] [tree f98056202dad] [world c30dcdb9a4] (2026-11-22T08:42:53Z)
- (step 1) `python3 plugin/tests/run.py test_train -k pipeline 2>&1 | tail -15` → exit 0 · Ran 6 tests in 94.3s (1 jobs, 16 at a time; slowest: PipelineLanesTrainFirst 92s; cpu 25.5 s) / OK [ran] [tree f98056202dad] [world c30dcdb9a4] (2026-11-22T08:42:53Z)
- (step 1) `python3 plugin/tests/run.py test_train -k pipeline` → exit 0 · Ran 6 tests in 73.2s (1 jobs, 16 at a time; slowest: PipelineLanesTrainFirst 72s; cpu 24.6 s) / OK [ran] [tree f98056202dad] [world c30dcdb9a4] (2026-11-22T08:44:09Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k conflict_parked_pipeline` → exit 0 · Ran 1 tests in 3.1s (1 jobs, 16 at a time; slowest: LaneRecovery 1s; cpu 1.5 s) / OK [ran] [tree ba1aaed767bd] [world c30dcdb9a4] (2026-11-22T08:51:41Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k code_stamp 2>&1 | tail -30` → exit 0 · Ran 5 tests in 4.8s (1 jobs, 16 at a time; slowest: CodeStampReexec 0s; cpu 1.2 s) / OK [ran] [tree 4111a9676b52] [world c30dcdb9a4] (2026-11-22T08:56:04Z)
- (step 3) `python3 plugin/tests/run.py test_train -k code_stamp 2>&1 | tail -30` → exit 0 · Ran 5 tests in 4.8s (1 jobs, 16 at a time; slowest: CodeStampReexec 0s; cpu 1.2 s) / OK [ran] [tree 4111a9676b52] [world c30dcdb9a4] (2026-11-22T08:56:04Z)
- (step 3) `python3 plugin/tests/run.py test_train -k code_stamp` → exit 0 · Ran 5 tests in 2.3s (1 jobs, 16 at a time; slowest: CodeStampReexec 0s; cpu 1.2 s) / OK [ran] [tree 4111a9676b52] [world c30dcdb9a4] (2026-11-22T08:56:11Z)
- (step 4) `python3 plugin/tests/run.py test_measure` → exit 0 · Ran 3 tests in 13.6s (3 jobs, 16 at a time; slowest: Scenario.test_measure_a_module_of_four_classes 2s, Scenario.test_measure_one_class 2s, FinishGaps 1s; cpu 9.5 s); 40 more green in the cache / OK [ran] [tree edd81d1791f8] [world c30dcdb9a4] (2026-11-22T09:01:11Z)
- (step 4) `python3 plugin/tests/run.py test_train -k pipeline -k code_stamp` → exit 0 · Ran 18 tests in 159.0s (10 jobs, 16 at a time; slowest: PipelineLanesTrainFirst.test_pipeline_lane_among_20_feature_lanes_trains_first_when_live 155s, PipelineLanesTrainFirst.test_pipeline_lanes_live_train_together_capped_at_the_batch 25s, PipelineLanesTrainFirst.test_pipeline_lane_of_feature_type_trains_alone_ahead_of_the_rest_when_gated 19s; cpu 58.3 s; waited 20 s of 159 s wall for a slot (13%), 79 s summed over jobs; left free slots to others: a priority run 6 s of 159 s wall) / OK [ran] [tree a5a02102adb5] [world c30dcdb9a4] (2026-11-22T09:44:08Z)
- (step 4) `python3 plugin/tests/run.py test_measure test_express_lane test_pm_settle test_lane_land -k pipeline -k Pipeline -k express -k Express -k pm_ -k Settle -k restart -k Restart` → exit 0 · Ran 35 tests in 199.6s (16 jobs, 16 at a time; slowest: ExpressLand.test_security_and_urgent_lanes_each_train_alone_before_the_ordinary_ones 24s, ExpressRestart.test_a_lane_that_only_waited_in_the_queue_is_not_promoted_by_the_restart 23s, ExpressLand.test_an_express_lane_held_by_the_recheck_and_readmitted_still_trains_alone_ahead_of_the_rest 16s; cpu 77.0 s; waited 184 s of 200 s wall for a slot (92%), 897 s summed over jobs; left free slots to others: a priority run 24 s of 200 s wall) / OK [ran] [tree a5a02102adb5] [world c30dcdb9a4] (2026-11-22T09:47:32Z)
- (audit intent) `lead read of round 2 (fb10966cd) against the review items` → pass: pipeline paths cover release/selfgate/hooksmoke/hooks/run.py, monoliths by top-level function, the land/pm_run/watch follow take new code at a unit boundary, failed execv logged once; AC1-4 green [tree a5a02102adb5] (2026-11-22T09:48:19Z)
- (audit adversary) `lead read of reexec_on_new_code and the probe hold` → pass: execv OSError keeps the old code and retries only after a later change; no re-exec while a probe is pending (two-merge test: one exec) [tree a5a02102adb5] (2026-11-22T09:48:20Z)
- (audit edge) `lead read: nested defs, shared helpers in cli/core` → pass with a note: hunk-header matching can miss a nested def or over-match a shared one (an over-match only makes a lane express) [tree a5a02102adb5] (2026-11-22T09:48:20Z)
- (audit operator) `lead read of status line` → pass: sampo status shows median filed-to-in-use of pipeline fixes, flagged over an hour [tree a5a02102adb5] (2026-11-22T09:48:20Z)
- (audit maintainer) `lead read: pipeline-open.json locked, next_for uses PIPELINE_LEAD, pipeline_merged events dropped` → pass; the 20-lane test is slow (155 s), noted [tree a5a02102adb5] (2026-11-22T09:48:20Z)
- (audit intent) `test_train -k pipeline -k code_stamp -k express 22 OK; test_measure -k pipeline_in_use -k within_hour 9 OK; recovery merge kept T-5848's asked_batch with the pipe clause` → pass: a pipeline-diff lane is express and trains ahead of feature lanes, loops re-exec at a unit boundary, the ledger and status show filed-to-in-use hours [tree a92c0c0cab0f] (2026-11-22T14:02:26Z)
- (audit adversary) `checked the lane diff input` → pass: file names and hunk headers from the lane's own branch matched against fixed tuples, never run [tree a92c0c0cab0f] (2026-11-22T14:02:26Z)
- (audit edge) `checked an exec OSError and a stamp read mid-rename` → pass: OSError keeps the old code and retries after a later change; a mid-rename stamp counts as no change [tree a92c0c0cab0f] (2026-11-22T14:02:26Z)
- (audit operator) `checked cost per unit boundary and the SAMPO_NO_REEXEC switch` → pass: one stat pass of lib/*.py per boundary; SAMPO_NO_REEXEC classed in OPERATOR_SWITCHES (EnvClassified green) [tree a92c0c0cab0f] (2026-11-22T14:02:26Z)
- (audit maintainer) `read CodeWatch, reexec_on_new_code, pipeline_lane, is_express` → pass: trunk's dead stamp local dropped; MASTER.md and map shards updated [tree a92c0c0cab0f] (2026-11-22T14:02:26Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k code_stamp` → exit 0 · Ran 9 tests in 2.2s (1 jobs, 16 at a time; slowest: CodeStampReexec 0s; cpu 1.2 s) / OK [ran] [tree 981dc29e38ec] [world c30dcdb9a4] (2026-11-22T14:34:46Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k pipeline` → exit 0 · Ran 9 tests in 107.1s (9 jobs, 16 at a time; slowest: PipelineLanesTrainFirst.test_pipeline_lane_among_20_feature_lanes_trains_first_when_live 92s, PipelineLanesTrainFirst.test_pipeline_lanes_live_train_together_capped_at_the_batch 18s, PipelineLanesTrainFirst.test_pipeline_lane_of_feature_type_trains_alone_ahead_of_the_rest_when_gated 15s; cpu 59.1 s; waited 20 s of 107 s wall for a slot (19%), 144 s summed over jobs) / OK [ran] [tree 981dc29e38ec] [world c30dcdb9a4] (2026-11-22T14:36:35Z)
- (audit intent) `test_train -k pipeline 9 OK, -k code_stamp 9 OK, test_measure 43 OK, test_left_out test_docs OK, test_run -k EnvClassified OK after merging onto trunk with T-5843 and T-5561` → pass: a lane touching the pipeline trains ahead of every other lane, long loops re-exec between units, status shows the median filed-to-in-use hours [tree 0fa6fb1e4aac] (2026-11-22T14:42:26Z)
- (audit adversary) `read the measure.py and train.py sort-loop merges` → pass: T-5843's review_cost/_num/_lens_count/DAILY/KINDS and the lane's pipeline_in_use kept; sort keeps the pipeline-first land_key and trunk's hold(b) with T-5561's stale check [tree 0fa6fb1e4aac] (2026-11-22T14:42:26Z)
- (audit edge) `checked the ledger kinds default and the KINDS override` → pass: read's default kinds add pipeline_used; KINDS still overrides for review-cost [tree 0fa6fb1e4aac] (2026-11-22T14:42:26Z)
- (audit operator) `checked the 20-lane train test time (about 92 s) and the map line cap` → pass: map line trimmed to 1944 characters; the slow test is noted [tree 0fa6fb1e4aac] (2026-11-22T14:42:27Z)
- (audit maintainer) `read the merge` → pass: registries keep both entries; LESSON recorded [tree 0fa6fb1e4aac] (2026-11-22T14:42:27Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k pipeline` → exit 0 · Ran 9 tests in 79.7s (1 jobs, 16 at a time; slowest: PipelineLanesTrainFirst 79s; cpu 52.1 s) / OK [ran] [tree 7c86cbe986df] [world c30dcdb9a4] (2026-11-22T19:05:46Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k code_stamp` → exit 0 · Ran 9 tests in 1.4s (1 jobs, 16 at a time; slowest: CodeStampReexec 0s; cpu 1.1 s) / OK [ran] [tree 7c86cbe986df] [world c30dcdb9a4] (2026-11-22T19:05:46Z)
- (ac 3) `python3 plugin/tests/run.py test_measure -k pipeline_in_use` → exit 0 · Ran 5 tests in 1.9s (1 jobs, 16 at a time; slowest: Measure 0s; cpu 1.3 s) / OK [ran] [tree 7c86cbe986df] [world c30dcdb9a4] (2026-11-22T19:05:46Z)
- (ac 4) `python3 plugin/tests/run.py test_measure -k within_hour` → exit 0 · Ran 4 tests in 2.0s (1 jobs, 16 at a time; slowest: Measure 0s; cpu 1.4 s) / OK [ran] [tree 7c86cbe986df] [world c30dcdb9a4] (2026-11-22T19:05:46Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5e4a40d12)` → as recorded before the merge, after lane tip 5e4a40d12 [tree 7c86cbe986df] (2026-11-22T19:05:46Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5e4a40d12)` → as recorded before the merge, after lane tip 5e4a40d12 [tree 7c86cbe986df] (2026-11-22T19:05:46Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5e4a40d12)` → as recorded before the merge, after lane tip 5e4a40d12 [tree 7c86cbe986df] (2026-11-22T19:05:46Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5e4a40d12)` → as recorded before the merge, after lane tip 5e4a40d12 [tree 7c86cbe986df] (2026-11-22T19:05:46Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5e4a40d12)` → as recorded before the merge, after lane tip 5e4a40d12 [tree 7c86cbe986df] (2026-11-22T19:05:46Z)
## Log
- 2026-11-22T07:51:23Z created
- 2026-11-22T08:28:16Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5735.builder.md
- 2026-11-22T08:29:25Z focused
- 2026-11-22T08:29:25Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T09:20:19Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T09:48:07Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T13:55:41Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a6019b871a1a0b4be removed, work kept on worktree-agent-a6019b871a1a0b4be (forced: accepted lane parked by the running land at 07:20 on a trunk conflict; its builder returned hours ago; recover cannot see the park until the land ends (T-5852))
- 2026-11-22T13:55:45Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5735.builder.md
- 2026-11-22T13:56:11Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a941c3b2648f5c462: its start point is now this checkout's (was 8bbc2c773); work done in the other is not in this diff
- 2026-11-22T13:56:11Z focused
- 2026-11-22T14:02:06Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T14:05:44Z land: parked: conflicts with foreman/build: plugin/lib/sampo/train.py
- 2026-11-22T14:24:12Z land: parked: conflicts with an earlier lane in the train: plugin/lib/sampo/measure.py, plugin/lib/sampo/train.py
- 2026-11-22T14:28:26Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a941c3b2648f5c462 removed, work kept on worktree-agent-a941c3b2648f5c462 (forced: parked by the 08:05/08:24 train for a conflict with new trunk; a builder merges foreman/build and resolves)
- 2026-11-22T14:28:29Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5735.builder.md
- 2026-11-22T14:30:27Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-ad7b06caa811ccbd7: its start point is now this checkout's (was 6cf53e3bf); work done in the other is not in this diff
- 2026-11-22T14:30:27Z focused
- 2026-11-22T14:41:26Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T15:22:41Z merged worktree-agent-ad7b06caa811ccbd7 in merge train
- 2026-11-22T19:06:01Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:06:18Z done
- 2026-11-22T19:06:18Z land: close commit pending
- 2026-11-22T19:17:05Z committed a8b688e7c (1 file)
- 2026-11-22T19:17:07Z land: close committed
- 2026-11-22T19:17:08Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ad7b06caa811ccbd7
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5736 [FEATURE M, planned, 3 steps] `sampo measure cpu-per-lane`: CPU core-minutes per merged lane each day, split by where…
- T-5766 [FEATURE M, planned, 3 steps] The lane pilot clears conflicts and stops headlessly. For a lane the land parked for a…
- T-5482 [PERFORMANCE S, done, 1 steps] The behind verify's uncached whole-suite run is due once a day (after 24 hours or 20… — lesson: A safety cadence set in hours must …
- decision 2026-11-18: [confidence: 85%] [revisit: after 2026-11-19] Land the backlog in hand trains of about 20 lanes, each after one repo-shape run on a merge of all its…
- the similar finished task took 1 steps
## Close fields
CHANGELOG: A lane that changes the lane pipeline's own modules is express and trains first, a parked one leads sampo next, the verify pass and the watch follow take new code at their next unit, and sampo status shows the median filed-to-in-use time of pipeline fixes, flagged above an hour (T-5735).
TITLE: Pipeline fixes go into use within an hour (T-5735)
LESSON: A fix to the machinery that lands fixes waits behind the very queue it repairs, so it must jump that queue and be taken up by running loops at their next unit boundary, with its own filed-to-in-use number on the ledger.
NUMBERS: none: the pipeline-in-use measure has no history yet; it reads the pipeline_used events the next pipeline lane writes
DOCS: MASTER.md fmmeasure line, docs/map/files-lib-3.md (pipeline-in-use), docs/map/files-lib-6.md (pipeline lanes, code-stamp re-exec)
## Measurements
none: the pipeline-in-use measure has no history yet; it reads the pipeline_used events the next pipeline lane writes
## Lessons
- A fix to the machinery that lands fixes waits behind the very queue it repairs, so it must jump that queue and be taken up by running loops at their next unit boundary, with its own filed-to-in-use number on the ledger.
## Files touched
- plugin/tests/test_lane_train.py
- plugin/tests/test_train.py
- plugin/lib/sampo/train.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/core.py
- plugin/tests/test_lanes.py
- plugin/lib/sampo/watch.py
- plugin/lib/sampo/measure.py
- plugin/lib/sampo/cli.py
- plugin/tests/test_measure.py
- docs/map/files-lib-3.md
- MASTER.md
- docs/map/files-lib-6.md
- .fm-scratch/nongoals.md
- plugin/tests/run.py
