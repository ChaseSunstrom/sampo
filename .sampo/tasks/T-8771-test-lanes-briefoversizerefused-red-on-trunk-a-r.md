---
id: T-8771
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/tests/test_brief_refusal_whole.py, plugin/templates/brief.md]
depends_on: []
source: discovered
created: 2026-11-30T10:13:04Z
updated: 2026-11-30T19:23:54Z
asked: derived
plan_verify: [python3 plugin/tests/run.py test_lanes.BaseTree test_lanes.TaskBase, python3 -m unittest plugin.tests.test_lanepilot_trigger]
base: fa3fcd74c18abf4d321659ca81c3602ca98a233e
base_tree: 2c55da3a4460d572c6faa7ed223dd1253b4744f9
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-30T10:54:48Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/tests/test_brief_refusal_whole.py, plugin/templates/brief.md]
builder_model: haiku
review_tree: ff7f9e3338d9
ptier: small
ptier_why: M, 2 file(s), 17 changed lines, linked tests
verified: strong
builder_returned: 2026-11-30T11:19:09Z
returned_tip: 5cd93e4741274c34dd6f9ec8a0cbba549a6e4216
reviewed_tip: 5cd93e4741274c34dd6f9ec8a0cbba549a6e4216
accepted_tip: 5cd93e4741274c34dd6f9ec8a0cbba549a6e4216
accepted_at: 1796037829.4
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-30T11:51:08Z
---
# test_lanes BriefOversizeRefused red on trunk: a refused oversize lane brief leaves the…
## Raw request
> FIX: test_lanes BriefOversizeRefused red on trunk: a refused oversize lane brief leaves the stale brief file in place (foreman/build, reproduced 2026-11-30)
## Interpretation
Reading 1: test_lanes.BriefOversizeRefused.test_lane_brief_refuses_an_oversize_brief_and_leaves_no_file is red on trunk 9652d5352f because a refused oversize lane brief leaves the stale brief file in place, which a builder could then read. Reading 2: the test's fixture is wrong and no stale file exists in real runs; ruled out because a re-brief of an existing lane does leave the old brief file.
## Assumptions (confidence)
## Acceptance criteria
- [x] test_lanes.BriefOversizeRefused is green — verify with `python3 plugin/tests/run.py test_lanes.BriefOversizeRefused`
- [x] the rest of test_lanes stays green — verify with `python3 plugin/tests/run.py test_lanes`
## Non-goals
## Approach (options → choice → why)
1) In the lane-brief writer, unlink an existing brief file before refusing an oversize one. Likely outcome: the class is green, one or two lines. 2) use what exists: the writer's own tmp-then-rename path; refuse before the rename and remove the old target. Likely outcome: same result in the existing write path. 3) do less: leave the stale file and only warn. Fails if: a builder reads the stale brief as current. Choice 2 (85%): smallest change in the existing path.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/lib/sampo/core.py, plugin/tests/test_recover.py; past FIXes T-5906, T-5907, T-6332, T-6548, T-6559.
## Execution prompt
## Steps
1. [x] A refused oversize lane brief unlinks the stale brief file
2. [x] Run test_lanes; green
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes.BriefOversizeRefused 2>&1 | tail -5` → exit 0 · Ran 1 tests in 25.4s (1 jobs, 16 at a time; slowest: BriefOversizeRefused 1s; cpu 20.7 s) / OK [ran] [tree f234df301e67] [world c30dcdb9a4] (2026-11-30T10:56:30Z)
- (step 1) `python3 plugin/tests/run.py test_lanes.BriefOversizeRefused 2>&1 | tail -5` → exit 0 · Ran 1 tests in 25.4s (1 jobs, 16 at a time; slowest: BriefOversizeRefused 1s; cpu 20.7 s) / OK [ran] [tree f234df301e67] [world c30dcdb9a4] (2026-11-30T10:56:30Z)
- (step 1) `python3 plugin/tests/run.py test_lanes.BriefOversizeRefused` → exit 0 · Ran 0 tests in 15.3s (0 jobs, 16 at a time; slowest: ; cpu 13.8 s); 1 more green in the cache / OK [ran] [tree f234df301e67] [world c30dcdb9a4] (2026-11-30T10:56:50Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_lanes 2>&1 | tail -15` → ✗ exit 1 · Ran 997 tests in 397.5s (684 jobs, 16 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, Land 8s, LocalBuilderTimeRun.test_a_lane_run_cut_by_its_deadline_exits_with_its_own_status_and_resume_carries_it_on 6s; cpu 566.9 s; waited 354 s of 397 s wall for a slot (89%), 4925 s summed over jobs; left free slots to others: a priority run 81 s of 397 s wall); 9 more green in the cache / FAILED (1 classes: test_lanes.AffectedFirstRunnerToken) [ran] [tree f234df301e67] [world c30dcdb9a4] (2026-11-30T11:03:59Z)
- (step 2) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 7 tests in 20.0s (6 jobs, 16 at a time; slowest: Land 4s, SelfCheck 1s, LaneList 0s; cpu 21.6 s); 999 more green in the cache / OK [ran] [tree dc35a14aa08c] [world c30dcdb9a4] (2026-11-30T11:10:11Z)
- (audit intent) `sampo:fm-reviewer af1e5a3126303e36d` → approve with nits, 1 finding [tree dc35a14aa08c] (2026-11-30T11:12:02Z)
- (step 2) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 7 tests in 49.0s (6 jobs, 16 at a time; slowest: Land 8s, SelfCheck 1s, LaneList 1s; cpu 35.9 s; waited 20 s of 49 s wall for a slot (41%), 60 s summed over jobs; left free slots to others: a priority run 1 s of 49 s wall); 999 more green in the cache / OK [ran] [tree 2482500508aa] [world c30dcdb9a4] (2026-11-30T11:17:26Z)
- (audit intent) `fm-reviewer subagent` → ok: the refusal drops the stale brief before the raise; the AffectedFirstRunnerToken makedirs is a pre-existing red fixed in this lane (verified red without the lanes.py change) [tree 2482500508aa] (2026-11-30T11:17:32Z)
- (audit adversary) `fm-reviewer subagent` → LOW fixed: the stale-brief removal path came from the unvalidated task id; _drop_stale_brief now requires T-<digits>. Other sinks (None, 0, empty, slash) resolve inside audits/ or are refused [tree 2482500508aa] (2026-11-30T11:17:33Z)
- `python3 plugin/tests/run.py test_lanes.BriefOversizeRefused` → ✗ exit 1 · Ran 1 tests in 23.5s (1 jobs, 16 at a time; slowest: BriefOversizeRefused 1s; cpu 20.2 s) / FAILED (1 classes: test_lanes.BriefOversizeRefused) (start tree + this task's tests) [ran] [tree 2482500508aa] [world c30dcdb9a4] (2026-11-30T11:18:15Z)
- `python3 plugin/tests/run.py test_lanes.BriefOversizeRefused` → exit 0 · Ran 0 tests in 13.9s (0 jobs, 16 at a time; slowest: ; cpu 13.2 s); 1 more green in the cache / OK [ran] [tree 2482500508aa] [world c30dcdb9a4] (2026-11-30T11:18:15Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes.BriefOversizeRefused` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T11:18:15Z [ran] [tree 2482500508aa] [world c30dcdb9a4] (2026-11-30T11:18:31Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T11:17:26Z [ran] [tree 2482500508aa] [world c30dcdb9a4] (2026-11-30T11:18:31Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes.BriefOversizeRefused` → exit 0 · Ran 0 tests in 14.2s (0 jobs, 16 at a time; slowest: ; cpu 13.5 s); 1 more green in the cache / OK [ran] [tree ff7f9e3338d923af6124daaf02ff79e2ac85aefc] [world c30dcdb9a4] (2026-11-30T11:22:08Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 646 tests in 161.4s (523 jobs, 16 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, Land 8s, LocalBuilderTimeRun.test_a_lane_run_cut_by_its_deadline_exits_with_its_own_status_and_resume_carries_it_on 6s; cpu 454.2 s; waited 124 s of 161 s wall for a slot (77%), 1357 s summed over jobs; left free slots to others: a priority run 11 s, fair share 1 s of 161 s wall); 360 more green in the cache / OK [ran] [tree ff7f9e3338d923af6124daaf02ff79e2ac85aefc] [world c30dcdb9a4] (2026-11-30T11:22:08Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree ff7f9e3338d9] (2026-11-30T11:23:45Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree ff7f9e3338d9] (2026-11-30T11:23:45Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree ff7f9e3338d9] (2026-11-30T11:23:46Z)
## Log
- 2026-11-30T10:13:04Z created
- 2026-11-30T10:40:45Z set priority=urgent
- 2026-11-30T10:53:35Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/tests/test_brief_refusal_whole.py, plugin/templates/brief.md
- 2026-11-30T10:54:45Z lane: ~/.claude/foreman.lanes/T-8771 on foreman/T-8771
- 2026-11-30T10:54:48Z focused
- 2026-11-30T10:54:48Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-30T11:18:45Z done
- 2026-11-30T11:18:55Z committed d7786831fc (3 files)
- 2026-11-30T11:19:09Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T11:51:08Z merged foreman/T-8771 in merge train
- 2026-11-30T19:23:54Z lane removed: ~/.claude/foreman.lanes/T-8771
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6869 [FIX M, active, 2 steps] Trunk red at a186b5b2e: ship refused 2026-11-25 20:37 (~24 classes) — lesson: a carve-out keyed on a substring is a loophole; anchor it t…
- T-5501 [CLEAN M, blocked, 2 steps] The agents lose the old Foreman prefix: sampo:builder, sampo:reviewer, sampo:recon,…
- T-7363 [FIX M, done, 2 steps] Baseline red at 20c331568, already-true briefs: test_lane_brief.AlreadyTrue (8 tests) refused by 'its verify selects only tests that predat…
- decision 2026-11-30: T-8561: the size-refused brief removes its stale audits file before the refusal raises (T-8158's test, found red in test_lanes)
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_bench_family.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_code_tui.py, plugin/tests/…
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
BriefOversizeRefused was red because the size-cap refusal (OWN_CAP) skipped the stale-file removal that the T-8158 size check already does; no earlier test covered the cap path
## Lessons
- Every refusal in builder_brief must drop the stale brief before it raises, not only the late size check
## Files touched
- plugin/lib/sampo/lanes.py
- plugin/tests/test_lanes.py
