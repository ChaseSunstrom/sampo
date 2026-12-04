---
id: T-9063
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/targets.py, plugin/lib/sampo/outcomes.py, plugin/data/targets.json, plugin/tests/test_targets.py, plugin/tests/test_outcomes.py, plugin/lib/sampo/selfcheck.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py]
depends_on: []
source: discovered
created: 2026-11-30T20:43:18Z
updated: 2026-12-01T10:40:45Z
asked: derived
plan_verify: [python3 plugin/tests/run.py test_targets, python3 plugin/tests/run.py test_outcomes]
inferred_deps: [T-8982]
inferred_why: T-8982: named in its request
base: 6b39f343e5553f614fd3d10f8c215ba7b48fa692
base_tree: 719718b4590c8b4de2c469375699e17a6d8e7494
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-12-01T03:30:21Z
plan0_scope: [plugin/lib/sampo/targets.py, plugin/lib/sampo/outcomes.py, plugin/data/targets.json, plugin/tests/test_targets.py, plugin/tests/test_outcomes.py]
builder_model: haiku
ptier: small
ptier_why: claimed S
verified: strong
review_tree: 1ab7db7eae7b
reviewed_tip: eccaaac0f70870967e17acdd427353817646d23f
accepted_tip: eccaaac0f70870967e17acdd427353817646d23f
accepted_at: 1796120075.0
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-12-01T10:40:40Z
lane_stop_tip: 5774bf95dd3c44b413c371a9de6324848fcc1221
recoveries: [run_unfinished@2026-12-01T05:41:33Z, run_unfinished@2026-12-01T09:58:05Z]
builder_returned: 2026-12-01T10:12:14Z
returned_tip: eccaaac0f70870967e17acdd427353817646d23f
---
# A regressed outcome target escalates its open capture instead of filing another: rework_rounds filed T-6068, T-6286, T-6550, T-8982 (1.67 to 3.7 rounds per lane, 2026-11-26 to 11-30) and none was built
## Raw request
> A regressed outcome target escalates its open capture instead of filing another: rework_rounds filed T-6068, T-6286, T-6550, T-8982 (1.67 to 3.7 rounds per lane, 2026-11-26 to 11-30) and none was built
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] when a target regresses again while its earlier capture is open, no new task is filed: the open one gets the new reading logged, priority raised to urgent, and after the second refire it moves to the queue front; a target with no open capture still files one — verify with `python3 plugin/tests/run.py test_targets -k escalate_open`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red: test_targets escalate_open (two refires, one open capture); targets.py capture path: find the open capture by PREFIX and key before filing; log, raise priority, hoist; fold the three older rework_rounds duplicates into T-8982
## Resume here
<!-- auto -->
- 2026-12-01T03:44:32Z steps 1/1 done
- git: foreman/T-9063; 5 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/selfcheck.py, plugin/lib/sampo/targets.py, plugin/tests/test_targets.py
- touched since last checkpoint: plugin/tests/test_targets.py
- failures met: fix: sampo task prove t-0 --run "<test cmd>" (runs it on the start tree with this task's …
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_targets -k escalate_open` → exit 0 · Ran 1 tests in 5.2s (1 jobs, 14 at a time; slowest: Targets 0s; cpu 1.6 s) / OK [ran] [tree 9af50a6ee238] [world c30dcdb9a4] (2026-12-01T03:44:16Z)
- `python3 plugin/tests/run.py test_targets -k escalate` → ✗ exit 1 · Ran 3 tests in 37.2s (3 jobs, 14 at a time; slowest: Targets.test_escalate_verb_logs_the_reading_raises_urgent_and_counts_refires 1s, Targets.test_escalated_at_the_second_refire_the_queue_front 1s, Targets.test_escalate_open 0s; cpu 7.8 s; waited 22 s of 37 s wall for a slot (58%), 32 s summed over jobs) / FAILED (3 classes: test_targets.Targets.test_escalate_verb_logs_the_reading_raises_urgent_and_counts_refires, test_targets.Targets.test_escalate_open, test_targets.Targets.test_escalated_at_the_second_refire_the_queue_front) (start tree + this task's tests) [ran] [tree 9af50a6ee238] [world c30dcdb9a4] (2026-12-01T03:46:05Z)
- `python3 plugin/tests/run.py test_targets -k escalate` → exit 0 · Ran 3 tests in 15.6s (3 jobs, 14 at a time; slowest: Targets.test_escalate_verb_logs_the_reading_raises_urgent_and_counts_refires 1s, Targets.test_escalated_at_the_second_refire_the_queue_front 0s, Targets.test_escalate_open 0s; cpu 2.2 s; waited 10 s of 16 s wall for a slot (67%), 29 s summed over jobs) / OK [ran] [tree 9af50a6ee238] [world c30dcdb9a4] (2026-12-01T03:46:05Z)
- (ac 1) `python3 plugin/tests/run.py test_targets -k escalate_open` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T03:44:16Z [ran] [tree 9af50a6ee238] [world c30dcdb9a4] (2026-12-01T03:46:17Z)
- (audit self) `test_targets -k escalate: 3 tests red on start tree, green now (sampo task prove); full test_targets + test_outcomes earlier: 139 tests OK` → no findings [tree 9af50a6ee238] (2026-12-01T03:46:17Z)
- (ac 1) `python3 plugin/tests/run.py test_targets -k escalate_open` → exit 0 · Ran 1 tests in 4.4s (1 jobs, 14 at a time; slowest: Targets 0s; cpu 1.6 s) / OK [ran] [tree 54fd41cbcf1c0d17ce8a4fdde6f2f6c2c20ec6ef] [world c30dcdb9a4] (2026-12-01T03:49:27Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 54fd41cbcf1c] (2026-12-01T03:51:58Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 54fd41cbcf1c] (2026-12-01T03:52:00Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 54fd41cbcf1c] (2026-12-01T03:52:01Z)
- `python3 plugin/tests/run.py test_targets -k escalate` → ✗ exit 1 · Ran 4 tests in 22.7s (1 jobs, 14 at a time; slowest: Targets 1s; cpu 7.2 s; waited 13 s of 23 s wall for a slot (57%), 13 s summed over jobs) / FAILED (1 classes: test_targets.Targets) (start tree + this task's tests) [ran] [tree bc612624bef6] [world c30dcdb9a4] (2026-12-01T05:50:39Z)
- `python3 plugin/tests/run.py test_targets -k escalate` → exit 0 · Ran 4 tests in 3.1s (1 jobs, 14 at a time; slowest: Targets 1s; cpu 1.8 s) / OK [ran] [tree bc612624bef6] [world c30dcdb9a4] (2026-12-01T05:50:39Z)
- (audit self) `re-read the change after the refusal fix: the verb refuses a non-target title before logging; test_targets (73 OK) and test_outcomes (27 OK) run on this tree; red→green proof recorded` → clean: review finding (escalate takes any task) fixed test-first; deferred or blocked target captures still count as open (kept: the capture is the target's record) [tree bc612624bef6] (2026-12-01T05:50:53Z)
- `python3 plugin/tests/run.py test_targets -k escalate` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T05:50:39Z [ran] [tree bc612624bef6] [world c30dcdb9a4] (2026-12-01T05:51:16Z)
- (audit self) `self: re-read after the refusal fix; test_targets 73 OK, test_outcomes 27 OK; red→green proof recorded` → no findings [tree bc612624bef6] (2026-12-01T05:51:16Z)
- (ac 1) `python3 plugin/tests/run.py test_targets -k escalate_open` → exit 0 · Ran 1 tests in 2.4s (1 jobs, 14 at a time; slowest: Targets 0s; cpu 1.4 s) / OK [ran] [tree bc612624bef6fe92d94a54c5419faf9677cb5053] [world c30dcdb9a4] (2026-12-01T05:53:52Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree bc612624bef6] (2026-12-01T05:57:01Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree bc612624bef6] (2026-12-01T05:57:01Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 173f89d1efdb] (2026-12-01T05:57:59Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 173f89d1efdb] (2026-12-01T05:58:00Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 173f89d1efdb] (2026-12-01T05:58:00Z)
- (step 1) `python3 plugin/tests/run.py test_targets` → exit 0 · Ran 1 tests in 17.2s (1 jobs, 14 at a time; slowest: Capture 1s; cpu 13.3 s); 72 more green in the cache / OK [ran] [tree 1ab7db7eae7b] [world c30dcdb9a4] (2026-12-01T10:08:48Z)
- `python3 plugin/tests/run.py test_outcomes` → exit 0 · Ran 68 tests in 110.1s (57 jobs, 14 at a time; slowest: TrackRecord.test_track_record_and_would_do_differently_in_digest_and_focus 15s, Survival.test_settling_logs_one_grade_per_task_and_shows_in_digest_and_history 13s, ModelRouter.test_too_few_samples_or_a_small_gap_keeps_sonnet_and_says_so 10s; cpu 124.4 s; waited 67 s of 110 s wall for a slot (60%), 355 s summed over jobs); 17 more green in the cache / OK [ran] [tree 1ab7db7eae7b] [world c30dcdb9a4] (2026-12-01T10:10:57Z)
- (audit self) `self: diff read; escalate parses via build_parser and the partial parser; test_targets and test_outcomes green; the verb's refusal and the queue order are tested` → approve [tree 1ab7db7eae7b] (2026-12-01T10:10:57Z)
- (ac 1) `python3 plugin/tests/run.py test_targets -k escalate_open` → exit 0 · Ran 2 tests in 2.2s (1 jobs, 14 at a time; slowest: Targets 1s; cpu 1.5 s) / OK [ran] [tree 1ab7db7eae7b0df6e6134497964fc7f89688e611] [world c30dcdb9a4] (2026-12-01T10:12:19Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 1ab7db7eae7b] (2026-12-01T10:14:27Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 1ab7db7eae7b] (2026-12-01T10:14:27Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 1ab7db7eae7b] (2026-12-01T10:14:28Z)
## Log
- 2026-11-30T20:43:18Z created
- 2026-11-30T20:43:58Z planning pass: scope plugin/lib/sampo/targets.py, plugin/lib/sampo/outcomes.py, plugin/data/targets.json, plugin/tests/test_targets.py, plugin/tests/test_outcomes.py
- 2026-12-01T03:30:18Z lane: ~/.claude/foreman.lanes/T-9063 on foreman/T-9063
- 2026-12-01T03:30:21Z focused
- 2026-12-01T03:30:21Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-12-01T03:30:46Z focused
- 2026-12-01T03:35:13Z set scope=['plugin/lib/sampo/targets.py', 'plugin/lib/sampo/outcomes.py', 'plugin/data/targets.json', 'plugin/tests/test_targets.py', 'plugin/tests/test_outcomes.py', 'plugin/lib/sampo/selfcheck.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/core.py']
- 2026-12-01T03:35:14Z steer: scope widened to selfcheck.py, cli.py, core.py: the escalate verb (task escalate), the escalation branch in targets_regressed, the queue front for a twice-refired capture
- 2026-12-01T03:46:56Z done
- 2026-12-01T03:47:24Z committed a362080ae5 (6 files)
- 2026-12-01T03:49:18Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T04:38:10Z land: parked: its change lands in plugin/lib/sampo/cli.py::_build_parser (task T-6816 (session 1e538c8e)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-01T05:51:02Z scope: CHANGELOG.md holds the task's one release line (the land refuses a lane without it)
- 2026-12-01T05:51:49Z done
- 2026-12-01T05:53:45Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T06:19:52Z land: parked: its change lands in plugin/lib/sampo/cli.py::_build_parser (task T-6823 (session 34d9fb0b)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-01T10:11:30Z done
- 2026-12-01T10:12:14Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T10:40:40Z merged foreman/T-9063 in merge train
- 2026-12-01T10:40:45Z lane removed: ~/.claude/foreman.lanes/T-9063
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8349 [FEATURE M, active, 8 steps] Batch: Outcome target regressed: steers 17.14 …; Outcome target regressed: rework_rounds…; Measure cpu-per-lane: run re… — lesson: A …
- T-8697 [FIX L, blocked, 3 steps] Returned-and-stuck lanes: record why builders stop, measure the backlog honestly — lesson: A read cap that ends the start search must no…
- T-6834 [FEATURE M, blocked, 8 steps] Batch: Outcome target regressed: push_lag 1148…; Outcome target regressed: compactions 1…; Outcome target regressed: re…
- decision 2026-11-25: [revisit: after 2026-11-27] Lanes past 3 review rounds whose open findings are MEDIUM edge cases (no HIGH, no security hole) are accepted and their …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_agents.py, plugin/tests/test_ambient.py, plugin/tests/test_audit.py, plugin/tests/test_audit_run.py, plugin/tests/test_away.py, plugin/tests…
## Preflight
Changed in scope since this was planned (2026-11-30): plugin/lib/sampo/outcomes.py; re-ground the plan against them before editing
## Files touched
- plugin/tests/test_targets.py
- plugin/lib/sampo/targets.py
- plugin/lib/sampo/selfcheck.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/core.py
- CHANGELOG.md
