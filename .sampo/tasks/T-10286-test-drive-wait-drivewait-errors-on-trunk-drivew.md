---
id: T-10286
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/tests/test_drive_wait.py, plugin/tests/helpers.py]
depends_on: []
source: discovered
created: 2026-12-03T02:48:15Z
updated: 2026-12-03T03:34:04Z
asked: derived
plan_verify: [python3 -m unittest discover -s plugin/tests -p test_drive_wait.py, python3 -m unittest discover -s plugin/tests -p test_hooks.py]
base: 25d6ead41316083cdc3501c889e0c91154f7fc60
base_tree: a9adcafdcb9269f1c3528fba94a2f5a97c98ce6d
lane_born: 2026-12-03T02:48:32Z
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-12-03T02:48:36Z
plan0_scope: [plugin/tests/test_drive_wait.py, plugin/tests/helpers.py]
builder_model: haiku
ptier: trivial
ptier_why: tests only
verified: strong
builder_returned: 2026-12-03T03:04:20Z
returned_tip: 713e497e01645d4fb1adb7eaf4d33f2ad6a5e72a
review_tree: 5486a3789b3b
pilot_outcome: accepted
pilot_reason: 
reviewed_tip: 8cf3fb93834bfbd2126e45dc768cae622e10e0d4
accepted_tip: 8cf3fb93834bfbd2126e45dc768cae622e10e0d4
accepted_at: 1796267221.1
lane_stop: merged 2026-12-03T03:33:57Z
---
# test_drive_wait.DriveWait errors on trunk: 'DriveWait' object has no attribute 'backdate' (the helper lives on test_hooks.StopOnlyWaits, DriveWait inherits HookCase)
## Raw request
> test_drive_wait.DriveWait errors on trunk: 'DriveWait' object has no attribute 'backdate' (the helper lives on test_hooks.StopOnlyWaits, DriveWait inherits HookCase)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] test_drive_wait is green — verify with `python3 plugin/tests/run.py test_drive_wait`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Move backdate to the shared base (or give DriveWait the helper), then run test_drive_wait and test_hooks -k StopOnlyWaits
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 -m unittest discover -s plugin/tests -p test_drive_wait.py` → exit 0 · Ran 4 tests in 3.098s / OK [ran] [tree 5486a3789b3b] [world c30dcdb9a4] (2026-12-03T02:59:43Z)
- (ac 1) `python3 plugin/tests/run.py test_drive_wait 2>&1 | tail -4` → exit 0 · Ran 47 tests in 52.3s (19 jobs, 14 at a time; slowest: DetachedClose 5s, DriveWaitQueue 5s, Startable 3s; cpu 58.8 s; waited 7 s of 52 s wall for a slot (14%), 50 s summed over jobs) / OK [ran] [tree 5486a3789b3b] [world c30dcdb9a4] (2026-12-03T03:00:46Z)
- `python3 -m unittest discover -s plugin/tests -p test_drive_wait.py` → ✗ exit 1 · Ran 4 tests in 3.806s / FAILED (errors=1) (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 5486a3789b3b] [world c30dcdb9a4] (2026-12-03T03:01:04Z)
- `python3 -m unittest discover -s plugin/tests -p test_drive_wait.py` → exit 0 · Ran 4 tests in 2.466s / OK [ran] [tree 5486a3789b3b] [world c30dcdb9a4] (2026-12-03T03:01:04Z)
- (ac 1) `python3 plugin/tests/run.py test_drive_wait` → exit 0 · Ran 1 tests in 33.2s (1 jobs, 14 at a time; slowest: Stop 1s; cpu 26.5 s); 46 more green in the cache / OK [ran] [tree 5486a3789b3b] [world c30dcdb9a4] (2026-12-03T03:01:57Z)
- (audit self) `test_drive_wait: 4 verify-cmd tests OK; plugin/tests/run.py test_drive_wait: 47 OK. Diff touches only test_drive_wait.py. test_hooks: 750 run, 23 failures in Approvals, PluginPins and PreToolUse; test_hooks.py and the code it tests are unchanged from base 25d6ead41; filed as a follow-up on T-8264.` → no findings [tree 5486a3789b3b] (2026-12-03T03:01:57Z)
- (ac 1) `python3 plugin/tests/run.py test_drive_wait` → exit 0 · Ran 9 tests in 54.5s (20 jobs, 14 at a time; slowest: DriveWait 4s, SubagentInFlight 2s; cpu 38.2 s; waited 11 s of 54 s wall for a slot (19%), 127 s summed over jobs; left free slots to others: a priority run 1 s of 54 s wall); joined 8 classes from a run beside this one (test_drive_wait_queue.DriveWaitQueue, test_drive_wait_requeue.DetachedClose, test_drive_wait_requeue.EndToEndPush, +5 more: 38 of this run's tests) / OK [ran] [tree f508d0dbe398728db097134dac72ea45fa5e5068] [world c30dcdb9a4] (2026-12-03T03:05:38Z)
- (ac 1) `python3 plugin/tests/run.py test_drive_wait` → exit 0 · Ran 38 tests in 65.5s (20 jobs, 14 at a time; slowest: DriveWaitQueue 5s, Startable 3s, EndToEndPush 2s; cpu 53.5 s; waited 12 s of 66 s wall for a slot (18%), 103 s summed over jobs; left free slots to others: a priority run 1 s of 66 s wall); joined 2 classes from a run beside this one (test_drive_wait.DriveWait, test_drive_wait_queue.SubagentInFlight: 9 of this run's tests) / OK [ran] [tree f508d0dbe398728db097134dac72ea45fa5e5068] [world c30dcdb9a4] (2026-12-03T03:05:45Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree f508d0dbe398] (2026-12-03T03:06:04Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree f508d0dbe398] (2026-12-03T03:06:24Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree f508d0dbe398] (2026-12-03T03:06:24Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 5486a3789b3b] (2026-12-03T03:06:46Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5486a3789b3b] (2026-12-03T03:06:47Z)
- (ac 1) `python3 plugin/tests/run.py test_drive_wait` → exit 0 · Ran 47 tests in 51.5s (23 jobs, 14 at a time; slowest: DetachedClose 4s, DriveWait 3s, Startable 2s; cpu 61.2 s) / OK [ran] [tree 5486a3789b3b23c5d8a88448e4d6d5368dffb2be] [world c30dcdb9a4] (2026-12-03T03:08:20Z)
## Log
- 2026-12-03T02:48:15Z created
- 2026-12-03T02:48:28Z planning pass: scope plugin/tests/test_drive_wait.py, plugin/tests/helpers.py
- 2026-12-03T02:48:32Z lane: ~/.claude/foreman.lanes/T-10286 on foreman/T-10286
- 2026-12-03T02:48:36Z focused
- 2026-12-03T02:48:36Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-12-03T02:48:54Z focused
- 2026-12-03T03:00:56Z scope: test_hooks.py was edited then reverted with git checkout; no net change, so it is not in the diff
- 2026-12-03T03:02:02Z done
- 2026-12-03T03:02:12Z committed 3bca9b6eb0 (2 files)
- 2026-12-03T03:04:20Z fm run: its session returned; the lane pilot reviews it
- 2026-12-03T03:33:57Z merged foreman/T-10286 in merge train
- 2026-12-03T03:34:04Z lane removed: ~/.claude/foreman.lanes/T-10286
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5911 [FIX S, done, 2 steps] Trunk's known-red shape tests go green, so the land's closes stop failing on them (1,000+ hand-close lines today) — lesson: A test class th…
- T-8691 [FIX M, done, 5 steps] FIX: test_builder.Contract.test_lane_rm_ignores_tool_caches and test_hooks.StopOnlyWaits… — lesson: A cache rule has to match the names Sam…
- T-6840 [FIX M, done, 3 steps] Batch: cost.usd divides by turns: a share whos…; Squash landings are attributed by any '… — lesson: python3 -m pytest is missing here; add …
- decision 2026-11-30: T-8339: the hooks.py base and my change both fail the same test_hooks classes (PluginPins, StopOnlyWaits) and test_lanes (BaseTree, LaneRecovery, Ta…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Regression test
test_drive_wait.DriveWait.test_a_drained_queue_is_held_by_a_fresh_job_and_not_by_an_old_service_with_no_record: red on the start tree as an ERROR (AttributeError: 'DriveWait' object has no attribute 'backdate'; sampo task prove reads it as no named failure, so no prove record), green now (4/4 module, 47/47 via plugin/tests/run.py).
## Files touched
- plugin/tests/test_hooks.py
- plugin/tests/test_drive_wait.py
