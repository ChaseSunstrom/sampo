---
id: T-8419
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/tests/test_recovery_ladder.py, plugin/tests/test_verify_command.py, plugin/tests/test_train.py, plugin/tests/test_serve.py]
depends_on: []
source: user
created: 2026-11-29T23:27:53Z
updated: 2026-12-01T15:43:30Z
asked: derived
batch: [T-7420, T-7421, T-7425]
planned_by: run-plan
plan_verify: [python3 -m unittest plugin.tests.test_train, python3 -m unittest plugin.tests.test_lane_stall]
base: 1593653068c2378bac481d871cbbd9ba566f5949
base_tree: b175a6a32133f8d4dbecc876ad4668780c776a09
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-30T07:16:33Z
plan0_scope: [plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py]
builder_model: sonnet
recoveries: [run_unfinished@2026-11-30T08:16:40Z, run_unfinished@2026-11-30T16:40:02Z, run_unfinished@2026-11-30T21:21:44Z]
ptier: normal
ptier_why: claimed M; 7 files; 488 changed lines; no linked test for plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanepilot.py, 1 left out
verified: strong
unproven: [meaning]
review_tree: 7d02bb313008
deferred_to: T-9458
deferred_tree: 7d02bb313008
reviewed_tip: 80f336dfca12cfa13c5c243c889b743f159d7d6f
accepted_tip: 80f336dfca12cfa13c5c243c889b743f159d7d6f
accepted_at: 1796138067.8
pilot_reason: 
run_kept: ~/.claude/foreman.lanes/T-8419
pilot_for: 2026-12-01T14:05:53Z
pilot_tip: da3edb7a68f63402a4c42b087aebabf1addc6a01
pilot_inputs: d635b59f805aed3c4fed07ef2b3204c23606261a55187ab272f7c7deb23ceaf6
pilot_code: 576f6194dca2
pilot_ok: [operator:da3edb7a68f63402a4c42b087aebabf1addc6a01]
changes_asked: lane-pilot
changes_asked_at: 2026-12-01T14:15:10Z
changes_asked_tree: 29f2a208fa8a
pilot_done_at: 2026-12-01T14:20:21Z
pilot_exc_tip: c1a872c4c00b2d7079008f047e44c8200ef89986
pilot_exc_tries: 1
pilot_exc_code: 576f6194dca2
pilot_exc_at: 2026-12-01T12:52:01Z
pilot_done_for: 2026-12-01T14:05:53Z
pilot_done_tip: 4b06e4fefdf827d107a9d271bd93f6f90e7b958a
pilot_outcome: accepted
pilot_started: 1796133890
resolves: [merge_conflict@2026-12-01T14:04:51Z]
builder_returned: 2026-12-01T14:05:53Z
returned_tip: 4b06e4fefdf827d107a9d271bd93f6f90e7b958a
lane_stop: refused 2026-12-01T15:43:30Z
---
# Batch: Lanes past RECOVERIES_MAX or blocked ge…; train.EXCEPTION_TRIES dead-ends a lane …; A verify command that matche…
## Raw request
> T-7420: FIX: Lanes past RECOVERIES_MAX or blocked get no action and no task (12 blocked, 5 capped on 2026-11-27): a recovery ladder — retry on a stronger model once, then file one discovered FIX task with the lane's last reasons and park it with a pointer, re-armed when its tip moves
> CONTEXT: User 2026-11-27: "why is landing taking so long? and how can we make it so the runner/pilot can capture tasks on their own and such? literally everything possible, etc."
> CONTEXT: Measured 2026-11-27: builder-done to on trunk median 39.97 h, p90 136 h; 53 lanes returned and not landed, 16 parked past 2 h, 100 at the pilot stage; the runner says every minute "7 slot(s) free, none filled; 138 waits on an unlanded lane's files". Causes: A pilot refused closed tasks (T-7414), B take-back gaps (T-7386; blocked and capped lanes still get no action), C ~52 hand closes (T-7329, T-7411, T-6137, T-7044), D EXCEPTION_TRIES dead-ends, E denied lens reads (T-7418), F empty NUMBERS. Every one was found by the lead reading logs hours or days later.
> CONTEXT: Brainstorm record: research brainstorm-20261127 (266 ideas, 6 lenses, 4 rounds). Existing pieces to build on, not duplicate: eco.capture_once (core.py ~9120, repeat-exception andon), watchdog.hoist (stage alarms), lanepilot's deferred out-of-scope findings, train_base_red captures.
> MUST: everything general (any repo and language), works headless and in the Claude Code plugin; the SubagentStop hook path reads no git and runs no subprocess; Haiku-first, cheap; every self-filed task is deduped by a stable key and carries its evidence line.
> NEVER: a lead turn needed for a routine stuck lane; a finding that only prints to a log.
> T-7421: FIX: train.EXCEPTION_TRIES dead-ends a lane at one tip with a 45 min cooldown and no follow-up: past the tries, file one discovered task with the lens findings and the tip, and resume the builder with them when a fix is possible
> CONTEXT: User 2026-11-27: "why is landing taking so long? and how can we make it so the runner/pilot can capture tasks on their own and such? literally everything possible, etc."
> CONTEXT: Measured 2026-11-27: builder-done to on trunk median 39.97 h, p90 136 h; 53 lanes returned and not landed, 16 parked past 2 h, 100 at the pilot stage; the runner says every minute "7 slot(s) free, none filled; 138 waits on an unlanded lane's files". Causes: A pilot refused closed tasks (T-7414), B take-back gaps (T-7386; blocked and capped lanes still get no action), C ~52 hand closes (T-7329, T-7411, T-6137, T-7044), D EXCEPTION_TRIES dead-ends, E denied lens reads (T-7418), F empty NUMBERS. Every one was found by the lead reading logs hours or days later.
> CONTEXT: Brainstorm record: research brainstorm-20261127 (266 ideas, 6 lenses, 4 rounds). Existing pieces to build on, not duplicate: eco.capture_once (core.py ~9120, repeat-exception andon), watchdog.hoist (stage alarms), lanepilot's deferred out-of-scope findings, train_base_red captures.
> MUST: everything general (any repo and language), works headless and in the Claude Code plugin; the SubagentStop hook path reads no git and runs no subprocess; Haiku-first, cheap; every self-filed task is deduped by a stable key and carries its evidence line.
> NEVER: a lead turn needed for a routine stuck lane; a finding that only prints to a log.
> T-7425: FIX: A verify command that matches no test is caught at the builder's return (the task-new warning exists; nothing acts on it later): the builder is told and the step is not counted green
> CONTEXT: User 2026-11-27: "why is landing taking so long? and how can we make it so the runner/pilot can capture tasks on their own and such? literally everything possible, etc."
> CONTEXT: Measured 2026-11-27: builder-done to on trunk median 39.97 h, p90 136 h; 53 lanes returned and not landed, 16 parked past 2 h, 100 at the pilot stage; the runner says every minute "7 slot(s) free, none filled; 138 waits on an unlanded lane's files". Causes: A pilot refused closed tasks (T-7414), B take-back gaps (T-7386; blocked and capped lanes still get no action), C ~52 hand closes (T-7329, T-7411, T-6137, T-7044), D EXCEPTION_TRIES dead-ends, E denied lens reads (T-7418), F empty NUMBERS. Every one was found by the lead reading logs hours or days later.
> CONTEXT: Brainstorm record: research brainstorm-20261127 (266 ideas, 6 lenses, 4 rounds). Existing pieces to build on, not duplicate: eco.capture_once (core.py ~9120, repeat-exception andon), watchdog.hoist (stage alarms), lanepilot's deferred out-of-scope findings, train_base_red captures.
> MUST: everything general (any repo and language), works headless and in the Claude Code plugin; the SubagentStop hook path reads no git and runs no subprocess; Haiku-first, cheap; every self-filed task is deduped by a stable key and carries its evidence line.
> NEVER: a lead turn needed for a routine stuck lane; a finding that only prints to a log.
## Interpretation
Reading 1: do T-7420, T-7421, T-7425 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8419. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-7420: Lanes past RECOVERIES_MAX or blocked get no action and no task (12 blocked, 5 capped on… works — verify with `python3 -m unittest plugin.tests.test_recovery_ladder -k T7420 2>&1 | grep -qx OK`
- [x] T-7421: train.EXCEPTION_TRIES dead-ends a lane at one tip with a 45 min cooldown and no… works — verify with `python3 -m unittest plugin.tests.test_train -k T7421 2>&1 | grep -qx OK`
- [x] T-7425: A verify command that matches no test is caught at the builder's return (the task-new… works — verify with `python3 -m unittest plugin.tests.test_verify_command -k T7425 2>&1 | grep -qx OK`
## Non-goals
## Approach (options → choice → why)
1. use what exists: extend eco.capture_once (core.py) and the watchdog stage alarms into a recovery ladder that retries once on a stronger model, then files one deduped discovered FIX task with the lane's reasons, fails if: the capture hook cannot run without git or a subprocess on the SubagentStop path; likely outcome: a pure-Python ladder keyed by a stable task key. 2. do less: file a task for each blocked lane without retry, fails if: the 12 blocked and 5 capped lanes still need a lead turn to resume; likely outcome: the queue grows and nothing resumes. 3. build a new scheduler service, fails if: it breaks the headless path and the Haiku-first cost goal; likely outcome: scope creep. Choice 1 (60%): reuse of capture_once and the existing alarms meets the MUST rules and avoids duplicate mechanisms. Runner: python3 -m unittest form from the listed verify commands; plugin.tests.test_recovery_ladder, plugin.tests.test_train and plugin.tests.test_verify_command are assumed and must be confirmed on the plan read.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_train.py, plugin/tests/test_lane_train.py, plugin/lib/sampo/core.py; past FIXes T-5906, T-5907, T-6332, T-6548, T-6745.
## Execution prompt
## Steps
1. [x] T-7420: Lanes past RECOVERIES_MAX or blocked get no action and no task (12 blocked, 5 capped on…
2. [x] T-7421: train.EXCEPTION_TRIES dead-ends a lane at one tip with a 45 min cooldown and no…
3. [x] T-7425: A verify command that matches no test is caught at the builder's return (the task-new…
## Resume here
<!-- auto -->
- 2026-11-30T07:23:44Z step 3/3: T-7425: A verify command that matches no test is caught at the builder's return (the task-new…
- git: foreman/T-8419; 4 uncommitted: plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/serve.py, plugin/tests/test_train.py, plugin/tests/test_recovery_ladder.py
- touched since last checkpoint: plugin/lib/sampo/serve.py, plugin/tests/test_recovery_ladder.py, plugin/tests/test_train.py, plugin/lib/sampo/lanepilot.py
## Docs impact
none: not stated by the builder
## Verification evidence
- (step 1) `python3 -m unittest plugin.tests.test_recovery_ladder -k T7420 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 270797c2a8a7] [world c30dcdb9a4] (2026-11-30T07:21:01Z)
- (step 2) `python3 -m unittest plugin.tests.test_train -k T7421 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 060f2af9c2d0] [world c30dcdb9a4] (2026-11-30T07:22:32Z)
- (step 3) `python3 -m unittest plugin.tests.test_verify_command -k T7425 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 8d1e601344da] [world c30dcdb9a4] (2026-11-30T07:47:12Z)
- (step 1) `python3 -m unittest plugin.tests.test_recovery_ladder -k T7420 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 8d1e601344da] [world c30dcdb9a4] (2026-11-30T08:42:06Z)
- (step 2) `python3 -m unittest plugin.tests.test_train -k T7421 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 8d1e601344da] [world c30dcdb9a4] (2026-11-30T08:42:08Z)
- (step 3) `python3 -m unittest plugin.tests.test_verify_command -k T7425 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 8d1e601344da] [world c30dcdb9a4] (2026-11-30T08:42:09Z)
- `python3 -m unittest plugin.tests.test_recovery_ladder plugin.tests.test_verify_command plugin.tests.test_lane_stall` → ✗ exit 1 · Ran 21 tests in 63.0s (8 jobs, 16 at a time; slowest: LaneStall.test_a_live_lane_with_nothing_new_is_stalled_and_a_fresh_edit_clears_it 5s, LaneStall.test_a_stopped_lane_keeps_its_own_label 5s, LaneStall.test_a_returned_builder_with_commits_and_a_clean_worktree_is_not_stalled 5s; cpu 29.2 s; waited 34 s of 63 s wall for a slot (54%), 142 s summed over jobs; left free slots to others: a priority run 4 s of 63 s wall) / FAILED (3 classes: test_verify_command.VerifyCommandGaps, test_recovery_ladder.RecoveryLadder, test_verify_command.BuilderReturnGaps) (start tree + this task's tests) [ran] [tree 8d1e601344da] [world c30dcdb9a4] (2026-11-30T08:44:33Z)
- `python3 -m unittest plugin.tests.test_recovery_ladder plugin.tests.test_verify_command plugin.tests.test_lane_stall` → exit 0 · Ran 21 tests in 65.2s (8 jobs, 16 at a time; slowest: LaneStall.test_a_live_lane_with_nothing_new_is_stalled_and_a_fresh_edit_clears_it 5s, LaneStall.test_a_stopped_lane_keeps_its_own_label 5s, LaneStall.test_a_returned_builder_with_commits_and_a_clean_worktree_is_not_stalled 5s; cpu 26.8 s; waited 37 s of 65 s wall for a slot (57%), 105 s summed over jobs) / OK [ran] [tree 8d1e601344da] [world c30dcdb9a4] (2026-11-30T08:44:33Z)
- (ac 1) `python3 -m unittest plugin.tests.test_recovery_ladder -k T7420 2>&1 | grep -qx OK` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T08:42:06Z [ran] [tree 8d1e601344da] [world c30dcdb9a4] (2026-11-30T08:44:49Z)
- (ac 2) `python3 -m unittest plugin.tests.test_train -k T7421 2>&1 | grep -qx OK` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T08:42:08Z [ran] [tree 8d1e601344da] [world c30dcdb9a4] (2026-11-30T08:44:49Z)
- (ac 3) `python3 -m unittest plugin.tests.test_verify_command -k T7425 2>&1 | grep -qx OK` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T08:42:09Z [ran] [tree 8d1e601344da] [world c30dcdb9a4] (2026-11-30T08:44:49Z)
- (audit intent) `Targeted tests pass: T7420 (test_recovery_ladder, 5), T7421 (test_train -k, 4), T7425 (test_verify_command -k, 11); test_lane_stall + test_verify_command full (16). Full test_train: 230 run, 1 failure + 2 errors, identical on clean HEAD bd3f3c2a07, filed as a T-5290 follow-up.` → blocked and capped lanes with work get one parked FIX task; a verify naming no test is never green [tree 8d1e601344da] (2026-11-30T08:44:49Z)
- (audit edge) `Targeted tests pass: T7420 (test_recovery_ladder, 5), T7421 (test_train -k, 4), T7425 (test_verify_command -k, 11); test_lane_stall + test_verify_command full (16). Full test_train: 230 run, 1 failure + 2 errors, identical on clean HEAD bd3f3c2a07, filed as a T-5290 follow-up.` → a verify command matching no test is inconclusive in add_evidence; _dead_end fires only at EXCEPTION_TRIES [tree 8d1e601344da] (2026-11-30T08:44:49Z)
- (ac 1) `python3 -m unittest plugin.tests.test_recovery_ladder -k T7420 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree b9a022ff1be1af4aafb664036b0b8616cf89b29d] [world c30dcdb9a4] (2026-11-30T08:45:51Z)
- (ac 2) `python3 -m unittest plugin.tests.test_train -k T7421 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree b9a022ff1be1af4aafb664036b0b8616cf89b29d] [world c30dcdb9a4] (2026-11-30T08:45:51Z)
- (ac 3) `python3 -m unittest plugin.tests.test_verify_command -k T7425 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree b9a022ff1be1af4aafb664036b0b8616cf89b29d] [world c30dcdb9a4] (2026-11-30T08:45:51Z)
- (audit intent) `fm audit run (findings deferred to T-8739)` → ok [tree 0451f8eb6c57] (2026-11-30T08:58:37Z)
- (audit adversary) `fm audit run (findings deferred to T-8739)` → ok [tree 0451f8eb6c57] (2026-11-30T08:58:38Z)
- (audit edge) `fm audit run (findings deferred to T-8739)` → ok [tree 0451f8eb6c57] (2026-11-30T08:58:38Z)
- (audit operator) `fm audit run (findings deferred to T-8739)` → ok [tree 0451f8eb6c57] (2026-11-30T08:58:38Z)
- (audit maintainer) `fm audit run (findings deferred to T-8739)` → ok [tree 0451f8eb6c57] (2026-11-30T08:58:39Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree ce82d3abcfa5] (2026-11-30T21:48:30Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree ce82d3abcfa5] (2026-12-01T13:53:11Z)
- (audit intent) `fm audit run (findings deferred to T-9447)` → ok [tree ce82d3abcfa5] (2026-12-01T13:53:12Z)
- (audit adversary) `fm audit run (findings deferred to T-9447)` → ok [tree ce82d3abcfa5] (2026-12-01T13:53:13Z)
- (audit edge) `fm audit run (findings deferred to T-9447)` → ok [tree ce82d3abcfa5] (2026-12-01T13:53:13Z)
- (audit maintainer) `fm audit run (findings deferred to T-9447)` → ok [tree ce82d3abcfa5] (2026-12-01T13:53:14Z)
- (ac 1) `python3 -m unittest plugin.tests.test_recovery_ladder -k T7420 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 03edc2b89f78dafcdcfcc7cef33c642eeab561e6] [world c30dcdb9a4] (2026-12-01T14:06:03Z)
- (ac 2) `python3 -m unittest plugin.tests.test_train -k T7421 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 03edc2b89f78dafcdcfcc7cef33c642eeab561e6] [world c30dcdb9a4] (2026-12-01T14:06:03Z)
- (ac 3) `python3 -m unittest plugin.tests.test_verify_command -k T7425 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 03edc2b89f78dafcdcfcc7cef33c642eeab561e6] [world c30dcdb9a4] (2026-12-01T14:06:03Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 03edc2b89f78] (2026-12-01T14:11:20Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 03edc2b89f78] (2026-12-01T14:13:19Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 893372c65939] (2026-12-01T14:13:21Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 29f2a208fa8a] (2026-12-01T14:18:27Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 29f2a208fa8a] (2026-12-01T14:20:10Z)
- (audit intent) `fm audit run (findings deferred to T-9452)` → ok [tree 29f2a208fa8a] (2026-12-01T14:20:11Z)
- (audit adversary) `fm audit run (findings deferred to T-9452)` → ok [tree 29f2a208fa8a] (2026-12-01T14:20:11Z)
- (audit edge) `fm audit run (findings deferred to T-9452)` → ok [tree 29f2a208fa8a] (2026-12-01T14:20:12Z)
- (audit maintainer) `fm audit run (findings deferred to T-9452)` → ok [tree 29f2a208fa8a] (2026-12-01T14:20:12Z)
- (ac 1) `python3 -m unittest plugin.tests.test_recovery_ladder -k T7420 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 7d02bb3130083eed3788dcd3f9e25d6756ae41bb] [world c30dcdb9a4] (2026-12-01T15:07:30Z)
- (ac 2) `python3 -m unittest plugin.tests.test_train -k T7421 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 7d02bb3130083eed3788dcd3f9e25d6756ae41bb] [world c30dcdb9a4] (2026-12-01T15:07:30Z)
- (ac 3) `python3 -m unittest plugin.tests.test_verify_command -k T7425 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 7d02bb3130083eed3788dcd3f9e25d6756ae41bb] [world c30dcdb9a4] (2026-12-01T15:07:30Z)
- (audit intent) `read the parked lane's red class (VerifyCommandGaps) and the run pattern; ran test_verify_command and test_recovery_ladder in the lane` → the PYTHON-variable spelling is now checked (12 OK); RecoveryLadder's key test makes its own project (11 OK); test_train's only red, StandingShip, is trunk's own (T-9299) [tree 7d02bb313008] (2026-12-01T15:08:12Z)
- (audit edge) `probed a word that only ends in python, an absolute interpreter path and a defaulted variable` → mypython3 is not matched; /usr/bin/python3 and the defaulted PYTHON variable still are [tree 7d02bb313008] (2026-12-01T15:08:13Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 7d02bb313008] (2026-12-01T15:14:18Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 7d02bb313008] (2026-12-01T15:14:18Z)
- (audit intent) `fm audit run (findings deferred to T-9458)` → ok [tree 7d02bb313008] (2026-12-01T15:14:19Z)
- (audit adversary) `fm audit run (findings deferred to T-9458)` → ok [tree 7d02bb313008] (2026-12-01T15:14:20Z)
- (audit edge) `fm audit run (findings deferred to T-9458)` → ok [tree 7d02bb313008] (2026-12-01T15:14:20Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 80f336dfca)` → as recorded before the merge, after lane tip 80f336dfca [tree dedbe3b3a4b0] (2026-12-01T15:42:46Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 80f336dfca)` → as recorded before the merge, after lane tip 80f336dfca [tree dedbe3b3a4b0] (2026-12-01T15:42:46Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 80f336dfca)` → as recorded before the merge, after lane tip 80f336dfca [tree dedbe3b3a4b0] (2026-12-01T15:42:46Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 80f336dfca)` → as recorded before the merge, after lane tip 80f336dfca [tree dedbe3b3a4b0] (2026-12-01T15:42:46Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 80f336dfca)` → as recorded before the merge, after lane tip 80f336dfca [tree dedbe3b3a4b0] (2026-12-01T15:42:46Z)
## Log
- 2026-11-29T23:27:53Z created
- 2026-11-30T05:37:26Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T05:37:47Z planning pass: scope plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py
- 2026-11-30T07:16:31Z lane: ~/.claude/foreman.lanes/T-8419 on foreman/T-8419
- 2026-11-30T07:16:33Z focused
- 2026-11-30T07:16:33Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-30T07:19:32Z set scope=['plugin/lib/sampo/train.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/serve.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_recovery_ladder.py', 'plugin/tests/test_verify_command.py', 'plugin/tests/test_train.py', 'plugin/tests/test_serve.py']
- 2026-11-30T07:19:36Z scope widened: T-7420 ladder lives in serve (the runner's sweep), T-7421 in lanepilot, T-7425 in core lint + hooks return; new tests for each
- 2026-11-30T08:45:16Z done
- 2026-11-30T08:45:30Z committed ce6eb7d427 (8 files)
- 2026-11-30T08:45:46Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T09:27:39Z land: parked: its change lands in plugin/tests/test_train.py::test_an_inline_ship_that_finds_a_ship_running_joins_it_no_longer_than_the_land_waits (task T-8266 (session 076beec3)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-11-30T21:36:46Z steer: red_after_merge park — leaseholder T-8266 landed; merged foreman/build; fixed two round-1 regressions it surfaced (missing unittest module double-reported as a -k miss; T7420 test expected no park on an empty lane, round 1 parks it on purpose)
- 2026-11-30T21:48:36Z lane pilot: changes needed: intent, adversary, edge, operator after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T22:34:42Z lane pilot: reviewed at c1a872c4c00b, changes needed: waiting for the builder's next commit
- 2026-11-30T23:20:20Z lane pilot: reviewed at c1a872c4c00b, changes needed: waiting for the builder's next commit
- 2026-12-01T00:06:11Z lane pilot: reviewed at c1a872c4c00b, changes needed: waiting for the builder's next commit
- 2026-12-01T01:30:03Z lane pilot: reviewed at c1a872c4c00b, changes needed: waiting for the builder's next commit
- 2026-12-01T02:20:58Z lane pilot: reviewed at c1a872c4c00b, changes needed: waiting for the builder's next commit
- 2026-12-01T12:52:01Z lane pilot: reviewed at c1a872c4c00b, changes needed: waiting for the builder's next commit
- 2026-12-01T14:04:49Z land: parked: conflicts with foreman/build: plugin/lib/sampo/lanepilot.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-12-01T14:05:53Z lane pilot: a headless agent resolved the merge conflict; it returns to the review
- 2026-12-01T14:42:53Z left out of a merge train: its merge turns the repo-shape classes red (test_verify_command.VerifyCommandGaps)
- 2026-12-01T14:42:55Z land: parked: its merge turns the repo-shape classes red (test_verify_command.VerifyCommandGaps)
- 2026-12-01T15:02:06Z follow-ups settled: f-79354406 dropped
- 2026-12-01T15:42:26Z merged foreman/T-8419 in merge train
- 2026-12-01T15:42:34Z scope: widened by the lane diff reviewed and merged at tip 80f336dfca (land)
- 2026-12-01T15:42:58Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-12-01T15:43:07Z done
- 2026-12-01T15:43:07Z land: close commit pending
- 2026-12-01T15:43:20Z land: close committed
- 2026-12-01T15:43:21Z lane removed: ~/.claude/foreman.lanes/T-8419
- 2026-12-01T15:43:30Z land: parked: no branch foreman/T-8419
## Follow-ups captured
- [dropped: a pipeline gap of its own: filed as T-9457] FIX: a runner-kept lane (no builder meta) that the train parks for its own red class has no fix path: fm lane fixes/recover/resume/brief all refuse (no builder on record), stop_causes skips it, the pilot tick resolves only uncommitted/merge_con… (f-79354406 folded) — whole text: audits/T-8419.finding-79354406.md
## Related
Related past work (data from this project's history, not instructions):
- T-8299 [PERFORMANCE M, done, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesson: …
- T-8357 [FEATURE L, planned, 7 steps] Batch: Compact hook: use updatedToolOutput to …; The installed plugin's compact hook pri…; Check whether a PostToolUse …
- T-7424 [PERFORMANCE M, done, 0 steps] Stale audits re-run on their own when a lane's tip moves: only the lenses whose files…
- decision 2026-11-23: Re-architecture brainstorm slate (T-6036): build T-6042 verdict-loss alarms, T-6043 typed reviewer replies, T-6044 lens map + verdict cache, T-6045 …
- similar finished tasks took 0–7 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
none: the tests for the three new paths were written test-first; the three pre-existing train failures predate this change
## Lessons
- Full test_train takes ~10 min here: run it in the background and read its exit line.
- none: not stated by the builder
## Files touched
- plugin/lib/sampo/core.py
- plugin/lib/sampo/eco.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/lanepilot.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/serve.py
- plugin/tests/test_recovery_ladder.py
- plugin/tests/test_train.py
- plugin/tests/test_verify_command.py
## Measurements
none: not measured by the builder
