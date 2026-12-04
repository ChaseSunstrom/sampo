---
id: T-7390
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/lanes.py]
depends_on: []
source: discovered
created: 2026-11-27T16:02:29Z
updated: 2026-11-28T13:47:27Z
asked: derived
base: 9dcd0aec5ccb1f44135f09e172c123ff37fe0260
base_tree: b3a9c53b376a2a78ba6a037680bbb09c08b87892
predict_minutes: 17
predict_attempts: 1
plan0_at: 2026-11-28T12:18:14Z
plan0_scope: [plugin/lib/sampo/lanes.py]
builder_model: haiku
ptier: small
ptier_why: claimed S
verified: strong
builder_returned: 2026-11-28T12:37:56Z
returned_tip: 00730541370361b53d3a3f2433967b414d186bdc
review_tree: da5a769e2286
reviewed_tip: 00730541370361b53d3a3f2433967b414d186bdc
accepted_tip: 00730541370361b53d3a3f2433967b414d186bdc
accepted_at: 1795872831.8
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-28T13:47:22Z
---
# sampo lane new records no base on the brief, so sampo task prove refuses with 'no start commit on record' (T-7386, 2026-11-27)
## Raw request
> sampo lane new records no base on the brief, so sampo task prove refuses with 'no start commit on record' (T-7386, 2026-11-27)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a brief whose lane sampo lane new made has base = the lane's start commit, and sampo task prove runs on it — verify with `python3 plugin/tests/run.py test_lanes -k LaneNewBase`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test, then lane new stamps base from the lane's start commit
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k LaneNewBase` → exit 0 · Ran 1 tests in 3.7s (1 jobs, 16 at a time; slowest: LaneNewBase 0s; cpu 3.4 s) / OK [ran] [tree 0742a93ed24a] [world c30dcdb9a4] (2026-11-28T12:36:28Z)
- `python3 plugin/tests/run.py test_lanes -k LaneNewBase` → ✗ exit 1 · Ran 1 tests in 5.2s (1 jobs, 16 at a time; slowest: LaneNewBase 0s; cpu 4.9 s) / FAILED (1 classes: test_lanes.LaneNewBase) (start tree + this task's tests) [ran] [tree 0742a93ed24a] [world c30dcdb9a4] (2026-11-28T12:36:47Z)
- `python3 plugin/tests/run.py test_lanes -k LaneNewBase` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: LaneNewBase 0s; cpu 1.2 s) / OK [ran] [tree 0742a93ed24a] [world c30dcdb9a4] (2026-11-28T12:36:47Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k LaneNewBase` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T12:36:47Z [ran] [tree 0742a93ed24a] [world c30dcdb9a4] (2026-11-28T12:36:53Z)
- (audit self) `red: LaneNewBase failed (brief base None after lane new); green after _new_lane stamps base and base_tree from the lane's HEAD; sampo task prove: fails on the start tree, passes now; test_lanes, test_prove_lane, test_lane_brief, test_lane_flow: the same 16 failures as parent d4312c4c5 (pre-existing, none from this change)` → no findings [tree 0742a93ed24a] (2026-11-28T12:36:53Z)
- (audit self) `red: LaneNewBase failed (brief base None after lane new); green after _new_lane stamps base and base_tree from the lane's HEAD; sampo task prove: fails on the start tree, passes now; test_lanes, test_prove_lane, test_lane_brief, test_lane_flow: the same 16 failures as parent d4312c4c5 (pre-existing, none from this change)` → no findings [tree 0742a93ed24a] (2026-11-28T12:37:07Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k LaneNewBase` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: LaneNewBase 1s; cpu 1.7 s) / OK [ran] [tree da5a769e228660c84583e51122ac0ddfb80cb251] [world c30dcdb9a4] (2026-11-28T12:38:00Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree da5a769e2286] (2026-11-28T13:33:47Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree da5a769e2286] (2026-11-28T13:33:48Z)
## Log
- 2026-11-27T16:02:29Z created
- 2026-11-28T12:18:12Z lane: ~/.claude/foreman.lanes/T-7390 on foreman/T-7390
- 2026-11-28T12:18:14Z focused
- 2026-11-28T12:18:14Z predicted from its closes: 17 min, 1 attempt(s)
- 2026-11-28T12:37:11Z affected tests waived: run worker: the 85-file affected set is 38% of test time; sampo run runs the gates once when it merges this lane (T-6441); the four lane suites above were run in full
- 2026-11-28T12:37:14Z done
- 2026-11-28T12:37:20Z committed 8ba01e2d9 (3 files)
- 2026-11-28T12:37:56Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T13:47:22Z merged foreman/T-7390 in merge train
- 2026-11-28T13:47:27Z lane removed: ~/.claude/foreman.lanes/T-7390
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6158 [FEATURE M, done, 3 steps] Sampo does a builder's bookkeeping, so the builder only reads, edits and runs tests. (1)… — lesson: Bookkeeping a builder does by hand …
- T-7053 [FEATURE M, done, 4 steps] Sampo run picks an M task whose brief lacks Interpretation or a use-what-exists Approach… — lesson: A pool gate needs the same predicat…
- T-6159 [FEATURE M, blocked, 3 steps] The brief carries the code, not pointers. The working-set note's line ranges are…
- decision 2026-11-27: [outward] T-7148's land refusal guard_refused (core) is a self-change guard row, base 'state-direct' vs branch 'allow' on one recorded ps command; t…
- similar past tasks were M: consider --tier M
- similar finished tasks took 3–4 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plugin/tests/test_lane_brief.py, plug…
## Preflight
Changed in scope since this was planned (2026-11-27): plugin/lib/sampo/lanes.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
