---
id: T-8705
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/long.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/landlock.py, plugin/lib/sampo/core.py, plugin/lib/sampo/train.py, plugin/tests/test_lanes.py]
depends_on: []
source: discovered
created: 2026-11-30T07:31:43Z
updated: 2026-12-03T18:01:32Z
asked: derived
plan_verify: [python3 -m unittest plugin.tests.test_lanepilot_trigger, python3 plugin/tests/run.py test_lanes -k BuilderChecklist]
base: a839afdf9a5b81b5e101aaf1f77000696283c6c4
base_tree: 8a935081048c22aae0e56ab0771fa9645f208fae
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-30T18:10:34Z
plan0_scope: [plugin/lib/sampo/long.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/landlock.py]
builder_model: haiku
ptier: small
ptier_why: claimed S
verified: strong
pilot_for: tip:8f58b8b5d76e102744470f96954d72f9f13e2d08
review_tree: 04a704852815
reviewed_tip: f0bd870d925719d148485530f4adf0abe9b5dcba
accepted_tip: f0bd870d925719d148485530f4adf0abe9b5dcba
accepted_at: 1796079692.1
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: tip:8f58b8b5d76e102744470f96954d72f9f13e2d08
pilot_done_tip: 8f58b8b5d76e102744470f96954d72f9f13e2d08
pilot_done_at: 2026-11-30T18:33:48Z
lane_stop: merged 2026-12-01T01:27:00Z
lane_stop_tip: 8f58b8b5d76e102744470f96954d72f9f13e2d08
recoveries: [run_unfinished@2026-11-30T21:21:47Z]
builder_returned: 2026-11-30T22:55:20Z
returned_tip: 649336f52a93d77d32720b7e4924f2e4fff6863a
---
# The long-running land reaps its fire-and-forget children
## Raw request
> The long-running land reaps its fire-and-forget children
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a land-style fire-and-forget child that exits leaves no defunct child of the parent — verify with `python3 plugin/tests/run.py test_lanes`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] reap the Popen children the land never waits on (lanes.py:5333 classify, :6978 rival, :9576 verify; train.py:4066 and :4162 ship); land 2209130 held 6 defunct python3 children, the oldest 2 h 8 min old
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k LandChildrenReaped` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: LandChildrenReaped 0s; cpu 1.5 s) / OK [ran] [tree 2a93d78cf27b] [world c30dcdb9a4] (2026-11-30T18:23:43Z)
- `python3 plugin/tests/run.py test_lanes -k LandChildrenReaped` → ✗ exit 1 · Ran 1 tests in 7.5s (1 jobs, 16 at a time; slowest: LandChildrenReaped 0s; cpu 6.7 s) / FAILED (1 classes: test_lanes.LandChildrenReaped) (start tree + this task's tests) [ran] [tree 2a93d78cf27b] [world c30dcdb9a4] (2026-11-30T18:23:57Z)
- `python3 plugin/tests/run.py test_lanes -k LandChildrenReaped` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: LandChildrenReaped 0s; cpu 1.5 s) / OK [ran] [tree 2a93d78cf27b] [world c30dcdb9a4] (2026-11-30T18:23:57Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 8 tests in 40.7s (7 jobs, 16 at a time; slowest: Land 9s, SelfCheck 1s, LaneList 1s; cpu 36.6 s; waited 12 s of 41 s wall for a slot (29%), 53 s summed over jobs); 1001 more green in the cache / OK [ran] [tree 2a93d78cf27b] [world c30dcdb9a4] (2026-11-30T18:24:56Z)
- `python3 plugin/tests/run.py test_lanes -k LandChildrenReaped` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T18:23:57Z [ran] [tree 2a93d78cf27b] [world c30dcdb9a4] (2026-11-30T18:24:56Z)
- (audit self) `self: diff read; reap_later waits on each detached child in a daemon thread (no argv change); every named site wrapped; 4 test_lane_train failures (test_map_union_follow_up, test_map_rewrite_on_both_sides, test_live_land_shape_base_red, test_a_green_owner_probe) also fail with the lib changes reverted, so pre-existing; planned -k BuilderChecklist matches no test` → no findings [tree 2a93d78cf27b] (2026-11-30T18:24:56Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 03720e9a143b] (2026-11-30T18:33:41Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 03720e9a143b] (2026-11-30T18:33:41Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 03720e9a143b] (2026-11-30T18:33:42Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 757 tests in 130.6s (637 jobs, 16 at a time; slowest: Land 9s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, LocalBuilderTimeRun.test_a_lane_run_cut_by_its_deadline_exits_with_its_own_status_and_resume_carries_it_on 6s; cpu 544.3 s; waited 93 s of 131 s wall for a slot (71%), 799 s summed over jobs; left free slots to others: a priority run 4 s of 131 s wall); 252 more green in the cache / OK [ran] [tree 03720e9a143b0bb5ab987648dc0c39044b256db2] [world c30dcdb9a4] (2026-11-30T18:48:26Z)
- (step 1) `python3 -m unittest plugin.tests.test_lanes.LaneRecovery.test_a_lane_the_land_parked_on_another_lanes_lease_is_no_red_and_no_stop_cause` → exit 0 · Ran 1 tests in 31.5s (1 jobs, 14 at a time; slowest: LaneRecovery 1s; cpu 16.9 s) / OK [ran] [tree 8ff2bad6d753] [world c30dcdb9a4] (2026-11-30T22:34:33Z)
- (audit self) `self: diff read; lease parks are stamped refused+leased (train._park_kind), stop_causes skips them, the pilot note names the lease; real reds still red_after_merge; test_lanes full module OK (1002 tests); test_lanepilot_trigger OK (111); planned -k BuilderChecklist matches no test (no such test exists)` → no findings [tree 8ff2bad6d753] (2026-11-30T22:34:58Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 1010 tests in 215.9s (726 jobs, 14 at a time; slowest: Land 10s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, LocalBuilderTimeRun.test_a_lane_run_cut_by_its_deadline_exits_with_its_own_status_and_resume_carries_it_on 7s; cpu 572.6 s; waited 176 s of 216 s wall for a slot (82%), 1744 s summed over jobs) / OK [ran] [tree 8ff2bad6d75343a08d39de8ed238318c4d81962f] [world c30dcdb9a4] (2026-11-30T22:59:08Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 8ff2bad6d753] (2026-11-30T23:00:26Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 8ff2bad6d753] (2026-11-30T23:00:26Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 04a704852815] (2026-11-30T23:01:28Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 04a704852815] (2026-11-30T23:01:28Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 04a704852815] (2026-11-30T23:01:28Z)
## Log
- 2026-11-30T07:31:43Z created
- 2026-11-30T08:31:22Z planning pass: scope plugin/lib/sampo/long.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/landlock.py
- 2026-11-30T18:10:32Z lane: ~/.claude/foreman.lanes/T-8705 on foreman/T-8705
- 2026-11-30T18:10:34Z focused
- 2026-11-30T18:10:34Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-30T18:12:04Z set scope=['plugin/lib/sampo/long.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/landlock.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_lanes.py']
- 2026-11-30T18:12:04Z scope widened: core.py (reap_later helper), train.py (its detached spawns), test_lanes.py (the failing test): the land's Popen children are reaped where they are started, and no other module starts one
- 2026-11-30T18:25:20Z done
- 2026-11-30T18:25:30Z committed 8f58b8b5d7 (5 files)
- 2026-11-30T18:33:45Z speed note: 5 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/lanes.py: c.reap_later(subprocess.Popen([sys.executable, bin_, "lane", "verify"], cwd=mai…; plugin/lib/sampo/train.py: c.reap_later(subprocess.Popen([os.path.join(c.PLUGIN_ROOT, "bin", "fm"), "lane"…; plugin/lib/sampo/train.py: c.reap_later(subprocess.Popen([os.path.join(c.PLUGIN_ROOT, "bin", "fm"), "frict… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-30T18:46:13Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T19:13:24Z land: parked: its change lands in CHANGELOG.md::* (task T-9010 (session bc38e64d)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-11-30T22:34:50Z scope: CHANGELOG.md gets the close line the lane close requires (sampo task finish --changelog)
- 2026-11-30T22:35:36Z done
- 2026-11-30T22:35:53Z committed 649336f52a (3 files)
- 2026-11-30T22:55:20Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T23:01:30Z speed note: 5 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/lanes.py: c.reap_later(subprocess.Popen([sys.executable, bin_, "lane", "verify"], cwd=mai…; plugin/lib/sampo/train.py: c.reap_later(subprocess.Popen([os.path.join(c.PLUGIN_ROOT, "bin", "fm"), "lane"…; plugin/lib/sampo/train.py: c.reap_later(subprocess.Popen([os.path.join(c.PLUGIN_ROOT, "bin", "fm"), "frict… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-01T01:27:00Z merged foreman/T-8705 in merge train
- 2026-12-01T04:21:49Z lane removed: ~/.claude/foreman.lanes/T-8705
- 2026-12-03T18:01:32Z includes T-10384: The long-running land leaves its fire-and-forget children unreaped: land 2209130 holds 6…
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5323 [FEATURE M, done, 2 steps] sampo measure long-horizon-lead and long-horizon-graded read the graded long lines — lesson: A count measure and its library summary mu…
- T-5197 [FEATURE S, done, 2 steps] What a change needs from a running session — lesson: keep the path-to-action table as data in one module; first matching prefix wins, a…
- T-7360 [FIX M, done, 3 steps] sampo run never loads landed code: its pick loop re-execs via lanes._reexec_if_code_changed between rounds, as the verify and pilot loops d…
- decision 2026-11-25: [costly] [revisit: when plugin/lib/sampo/landlock.py changes @9a56e015c3ef] T-6237: strict headless runs keep their write grants on home package cac…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_core.py, plugin/tests/test_landlock.py, plugin/tests/test_lan…
## Preflight
Changed in scope since this was planned (2026-11-30): plugin/lib/sampo/lanes.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Files touched
- plugin/lib/sampo/core.py
- plugin/lib/sampo/lanes.py
- plugin/tests/test_lanes.py
- plugin/lib/sampo/train.py
- CHANGELOG.md
