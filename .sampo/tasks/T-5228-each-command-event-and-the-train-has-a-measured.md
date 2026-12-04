---
id: T-5228
type: FEATURE
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/selfcheck.py, plugin/tests/test_typical.py]
depends_on: [T-5034]
source: user
created: 2026-11-19T06:12:41Z
updated: 2026-11-25T17:42:26Z
parent: T-4320
big_key: typical
big_sig: 4d79ff43
harness_plan: big
builder_model: haiku
lane_branch: foreman/T-5228
base: d9ea18a014a228e07c1f385906cbabb1674a4336
base_tree: 7c42f6fc033360d176ff519859a0438d8a1c4b6c
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-25T16:54:42Z
plan0_scope: [plugin/lib/sampo/selfcheck.py, plugin/tests/test_typical.py]
ptier: small
ptier_why: claimed S
verified: ok
---
# Each command, event and the train has a measured typical time
## Raw request
> Child typical of T-4320 (Nothing sits): Each command, event and the train has a measured typical time
## Interpretation
T-4320's Design, the interfaces this child touches:
- none names its files: read T-4320's Design
## Assumptions (confidence)
## Acceptance criteria
- [x] selfcheck.typical_of gives the median of the last passing runs of a command (check_run results and timed evidence), an event (typical_s) or the train (land_train seconds), None under 3 runs and never counting a red run; over_typical is True only past SLOW_X times typical and SLOW_OVER_S over; slow_jobs reads the same two and its lines stay as they are — verify with `python3 plugin/tests/run.py test_typical`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] tests first in plugin/tests/test_typical.py over a planted ledger; then typical_of and over_typical beside typical_s, with slow_jobs through them
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_typical 2>&1 | tail -15` → ✗ exit 1 · Ran 11 tests in 27.7s (2 jobs, 16 at a time; slowest: UiView 1s, Typical 1s; cpu 15.8 s; waited 11 s of 28 s wall for a slot (41%), 19 s summed over jobs) / FAILED (1 classes: test_typical.Typical) [ran] [tree a551469626e5] [world c30dcdb9a4] (2026-11-25T16:56:24Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_typical test_selfcheck test_jobprog test_ahead 2>&1 | tail -25` → exit 0 · Ran 210 tests in 54.7s (42 jobs, 16 at a time; slowest: ActHook 4s, SelfCheck.test_a_close_removes_its_own_merged_lane_and_keeps_an_unmerged_one 2s, Quiet 1s; cpu 45.0 s; waited 33 s of 55 s wall for a slot (60%), 250 s summed over jobs); flaky 1 (red before on these inputs, green now) / OK [ran] [tree 0569b2539580] [world c30dcdb9a4] (2026-11-25T16:57:32Z)
- (step 1) `timeout 600 python3 plugin/tests/run.py test_typical test_selfcheck test_jobprog test_ahead 2>&1 | tail -25` → exit 0 · Ran 210 tests in 54.7s (42 jobs, 16 at a time; slowest: ActHook 4s, SelfCheck.test_a_close_removes_its_own_merged_lane_and_keeps_an_unmerged_one 2s, Quiet 1s; cpu 45.0 s; waited 33 s of 55 s wall for a slot (60%), 250 s summed over jobs); flaky 1 (red before on these inputs, green now) / OK [ran] [tree 0569b2539580] [world c30dcdb9a4] (2026-11-25T16:57:32Z)
- (step 1) `python3 plugin/tests/run.py test_typical` → exit 0 · Ran 1 tests in 13.6s (1 jobs, 16 at a time; slowest: UiView 1s; cpu 12.5 s); 10 more green in the cache / OK [ran] [tree 0569b2539580] [world c30dcdb9a4] (2026-11-25T16:57:49Z)
- (ac 1) `python3 plugin/tests/run.py test_typical` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T16:57:49Z [ran] [tree 0569b2539580] [world c30dcdb9a4] (2026-11-25T16:58:34Z)
- `python3 plugin/tests/run.py test_typical test_selfcheck test_jobprog test_ahead` → exit 0 · Ran 6 tests in 16.2s (4 jobs, 16 at a time; slowest: Dead 1s, AheadCommand 1s, UiView 1s; cpu 15.2 s); 204 more green in the cache / OK [ran] [tree 0569b2539580] [world c30dcdb9a4] (2026-11-25T16:58:34Z)
- (audit self) `self: re-read the diff against the criterion; red run and cached pass excluded as _secs does; slow_jobs lines unchanged, its 4 related test classes green; train reader ignores non-numeric seconds` → no findings [tree 0569b2539580] (2026-11-25T16:58:34Z)
- `python3 plugin/tests/run.py test_typical test_selfcheck test_jobprog test_ahead` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T16:58:34Z [ran] [tree 0569b2539580] [world c30dcdb9a4] (2026-11-25T16:58:54Z)
- (audit self) `self: re-read the diff against the criterion; red run and cached pass excluded as _secs does; slow_jobs lines unchanged, its 4 related test classes green; train reader ignores non-numeric seconds` → no findings [tree 0569b2539580] (2026-11-25T16:58:54Z)
## Log
- 2026-11-19T06:12:41Z created
- 2026-11-19T06:19:22Z set depends_on=['T-5034']
- 2026-11-25T16:54:33Z lane: ~/.claude/foreman.lanes/T-5228 on foreman/T-5228
- 2026-11-25T16:54:42Z focused
- 2026-11-25T16:54:42Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-25T16:58:59Z affected tests waived: sampo run worker: the affected set (174 files) runs at the lane's merge gate, not in the lane (T-6441); targeted tests above are green
- 2026-11-25T16:59:03Z done
- 2026-11-25T16:59:11Z committed 2e49ed442 (3 files)
- 2026-11-25T17:42:26Z lane removed: ~/.claude/foreman.lanes/T-5228 (branch foreman/T-5228 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5230 [FEATURE S, planned, 1 steps] sampo task wait states elapsed against typical
- T-5094 [PERFORMANCE S, done, 2 steps] Focus playbook and card notes are no input of a class that does not test them
- T-5231 [FEATURE S, planned, 1 steps] Work the steward stall watch names is told with its one action
- decision 2026-11-23: T-6160's train gate runs merged-tree dependents by a ranked time budget (patches a changed symbol > names one > reads a changed data/web file > name…
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_selfcheck.py
## Preflight
Changed in scope since this was planned (2026-11-19): plugin/lib/sampo/selfcheck.py; re-ground the plan against them before editing
## Files touched
- plugin/tests/test_typical.py
- plugin/lib/sampo/selfcheck.py
