---
id: T-8126
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py]
depends_on: []
source: discovered
created: 2026-11-29T17:58:38Z
updated: 2026-11-30T04:22:45Z
asked: derived
plan_verify: [python3 plugin/tests/run.py test_lanes.ResumeUnowned test_lanes.ResumeCarriesFindings]
builder_model: haiku
base: 9e1583e2e19438060e29d86c1077f33087bc5dc6
base_tree: 3b991c0e3a8a2d4257ceafd80f44099b709a454d
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-29T18:00:11Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py]
builder_returned: 2026-11-29T18:02:51Z
returned_tip: 56623d702e8e65064dc16bf5f3d43c9e632c1c33
pilot_for: 2026-11-29T18:02:51Z
review_tree: 9a30c6c8df81
deferred_to: T-8133
deferred_tree: 9a30c6c8df81
reviewed_tip: 72710f81eeb86da6d7c96dd91d7dc4b668e70615
ptier: small
ptier_why: claimed S
accepted_tip: 72710f81eeb86da6d7c96dd91d7dc4b668e70615
accepted_at: 1795976323.4
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-11-29T18:02:51Z
pilot_done_tip: 2d3bd6332aaa4bb23dec3b3ff707cb63c65e84bb
pilot_done_at: 2026-11-29T18:07:19Z
lane_stop: merged 2026-11-29T22:14:06Z
verified: strong
---
# fm lane resume refuses lanes the queue runner capped in the older wording '(resumed N times by the queue runner: no more resumes)': lanes._capped matches only the newer ', the last on <model>' line, so 8 finished lanes sit blocked forever
## Raw request
> fm lane resume refuses lanes the queue runner capped in the older wording '(resumed N times by the queue runner: no more resumes)': lanes._capped matches only the newer ', the last on <model>' line, so 8 finished lanes sit blocked forever
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a lane whose last block line ends '(resumed 2 times by the queue runner: no more resumes)' is unowned and fm lane resume takes it back, while a person's fm task block is still refused — verify with `python3 plugin/tests/run.py test_lanes -k ResumeUnowned`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test in ResumeUnowned: the older cap wording is taken back; a person's block line that merely quotes 'queue runner' is not
2. [x] lanes._CAP_MARKS/_capped: match the queue runner's cap line in both wordings (one anchored regex: '(resumed N times by the queue runner[, the last on M]: no more resumes)' at the end of the line)
## Resume here
## Docs impact
none: not stated by the builder
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k ResumeUnowned` → ✗ exit 1 · Ran 10 tests in 9.2s (10 jobs, 16 at a time; slowest: ResumeUnowned.test_an_unowned_blocked_lane_is_taken_back_with_its_work_and_findings 1s, ResumeUnowned.test_a_person_block_after_the_cap_is_refused 1s, ResumeUnowned.test_an_active_lane_with_no_builder_is_still_refused 1s; cpu 9.8 s) / FAILED (1 classes: test_lanes.ResumeUnowned.test_an_unowned_lane_capped_in_the_older_wording_is_taken_back) [ran] [tree ea398f012e23] [world c30dcdb9a4] (2026-11-29T18:00:44Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k ResumeUnowned` → exit 0 · Ran 10 tests in 6.6s (10 jobs, 16 at a time; slowest: ResumeUnowned.test_an_unowned_blocked_lane_is_taken_back_with_its_work_and_findings 1s, ResumeUnowned.test_an_unowned_lane_capped_in_the_older_wording_is_taken_back 1s, ResumeUnowned.test_a_lane_a_person_blocked_is_refused_and_kept 1s; cpu 5.9 s) / OK [ran] [tree 8615e9532a70] [world c30dcdb9a4] (2026-11-29T18:01:01Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k ResumeUnowned` → exit 0 · Ran 10 tests in 6.6s (10 jobs, 16 at a time; slowest: ResumeUnowned.test_an_unowned_blocked_lane_is_taken_back_with_its_work_and_findings 1s, ResumeUnowned.test_an_unowned_lane_capped_in_the_older_wording_is_taken_back 1s, ResumeUnowned.test_a_lane_a_person_blocked_is_refused_and_kept 1s; cpu 5.9 s) / OK [ran] [tree 8615e9532a70] [world c30dcdb9a4] (2026-11-29T18:01:01Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k ResumeUnowned` → exit 0 · Ran 10 tests in 3.0s (10 jobs, 16 at a time; slowest: ResumeUnowned.test_an_unowned_lane_capped_in_the_older_wording_is_taken_back 1s, ResumeUnowned.test_an_unowned_blocked_lane_is_taken_back_with_its_work_and_findings 1s, ResumeUnowned.test_a_guard_parked_lane_is_refused 1s; cpu 5.8 s) / OK [ran] [tree 8615e9532a709d0d81f2ec5dab1df63b1c8572b2] [world c30dcdb9a4] (2026-11-29T18:02:56Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 8615e9532a70] (2026-11-29T18:04:50Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 8615e9532a70] (2026-11-29T18:04:51Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 9a30c6c8df81] (2026-11-29T18:07:03Z)
- (audit adversary) `fm audit run (findings deferred to T-8133)` → ok [tree 9a30c6c8df81] (2026-11-29T18:07:04Z)
- (audit edge) `fm audit run (findings deferred to T-8133)` → ok [tree 9a30c6c8df81] (2026-11-29T18:07:05Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k ResumeUnowned` → exit 0 · Ran 11 tests in 10.3s (11 jobs, 16 at a time; slowest: ResumeUnowned.test_an_unowned_blocked_lane_is_taken_back_with_its_work_and_findings 1s, ResumeUnowned.test_an_unowned_lane_capped_in_the_older_wording_is_taken_back 1s, ResumeUnowned.test_a_person_block_after_the_cap_is_refused 1s; cpu 11.2 s) / OK [ran] [tree 9a30c6c8df817799870e26cfefa0012ea9f9ba6b] [world c30dcdb9a4] (2026-11-29T18:12:18Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k ResumeUnowned` → exit 0 · Ran 11 tests in 7.5s (1 jobs, 16 at a time; slowest: ResumeUnowned 5s; cpu 4.0 s) / OK [ran] [tree b8765664ac54] [world c30dcdb9a4] (2026-11-30T04:10:16Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k ResumeUnowned` → exit 0 · Ran 11 tests in 7.5s (1 jobs, 16 at a time; slowest: ResumeUnowned 5s; cpu 4.0 s) / OK [ran] [tree b8765664ac54] [world c30dcdb9a4] (2026-11-30T04:10:16Z)
- `fm prove --infra` → exit 0 · pass     research/formal/run.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree b8765664ac54] [world c30dcdb9a4] (2026-11-30T04:10:16Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 72710f81ee)` → as recorded before the merge, after lane tip 72710f81ee [tree b8765664ac54] (2026-11-30T04:10:16Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 72710f81ee)` → as recorded before the merge, after lane tip 72710f81ee [tree b8765664ac54] (2026-11-30T04:10:16Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 72710f81ee)` → as recorded before the merge, after lane tip 72710f81ee [tree b8765664ac54] (2026-11-30T04:10:16Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 72710f81ee)` → as recorded before the merge, after lane tip 72710f81ee [tree b8765664ac54] (2026-11-30T04:10:16Z)
## Log
- 2026-11-29T17:58:38Z created
- 2026-11-29T17:58:47Z set priority=urgent
- 2026-11-29T17:58:50Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py
- 2026-11-29T17:59:06Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8126.builder.md
- 2026-11-29T18:00:11Z focused
- 2026-11-29T18:00:11Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-29T18:00:22Z focused
- 2026-11-29T22:14:06Z merged worktree-agent-a5d3174a83f560725 in merge train
- 2026-11-30T00:13:29Z land --merged: left active: the trunk's gates are red, so no close rides on them: ✗ fm doctor → ✗ exit 1 · FAIL steer checks 2026-11-27 Supersedes the Parallel Missions 5-8 rows: an L no longer stays in the main thr…: no check (sampo decide … --cit … user steer …" --check CMD --revisited WORDS); 2026-11-27 a builder's first R…
- 2026-11-30T04:09:50Z scope: widened by the lane diff reviewed and merged at tip 72710f81ee (land)
- 2026-11-30T04:09:50Z follow-ups settled (land): f-db6bf3d8 captured T-8570
- 2026-11-30T04:10:35Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-30T04:10:49Z done
- 2026-11-30T04:10:49Z land: close commit pending
- 2026-11-30T04:22:40Z committed 1361ce611b (1 file)
- 2026-11-30T04:22:44Z land: close committed
- 2026-11-30T04:22:45Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a5d3174a83f560725
## Follow-ups captured
- [captured T-8570] FIX: lane launch start did not run for T-8126: the builder's first edit was refused with no active task in lane until a manual sampo focus (f-db6bf3d8 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-7320 [FIX S, planned, 2 steps] Lanes built on a blocked lane wait forever: T-6309 and T-6312 are held 'built on T-5731' every land, while T-5731 is blocked (its merge …
- T-7608 [FIX M, done, 7 steps] Runner plan fill: L tasks' Risks gap fillable, and every refused fill entry logged with its reason — lesson: An all-or-nothing pass must na…
- T-7060 [FEATURE M, blocked, 4 steps] Sentinel: the lead knows of a pipeline breakage within seconds, at no token cost while healthy — lesson: Test fixtures must name the…
- decision 2026-11-27: [confidence: 80%] T-5884 launch line is the lane wrapper: sampo lane local ID runs sampo code --task headless
- similar past tasks were M: consider --tier M
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plugin/tests/test_lane_brief.py, plug…
## Measurements
none: not measured by the builder
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- none: not stated by the builder
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/cli.py
