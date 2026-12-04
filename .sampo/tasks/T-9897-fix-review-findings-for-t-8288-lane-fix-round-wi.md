---
id: T-9897
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-12-02T04:27:57Z
updated: 2026-12-03T04:57:35Z
asked: derived
lane: ~/.claude/foreman.lanes/T-8288
lane_branch: foreman/T-8288
base: 4bc20ba1e4e2023fef668653cf4057566f9ce4f3
base_tree: 1634926e40b6856f05503b64f38a8aae49e41ded
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-12-02T04:28:29Z
plan0_scope: []
lane_started: 2026-12-02T04:29:56Z
recoveries: [run_unfinished@2026-12-02T04:31:23Z, run_unfinished@2026-12-03T03:34:53Z]
builder_model: haiku
ptier: risky
ptier_why: sensitive: plugin/tests/fixtures/harness_guard.py; hook, guard, schema or migration path: plugin/tests/fixtures/harness_guard.py
verified: strong
lane_passed: {"tree": "7acb6cd5483bf175d3c017f31fe20861162ece4f", "cmds": ["python3 -m pytest -q plugin/tests/test_lane_pilot.py"]}
review_tree: 7acb6cd5483b
lane_stop: refused 2026-12-03T04:57:35Z
lane_stop_tip: bb0742b8ee73de8f667ce2b4e83cc815f7a73050
pilot_for: 2026-12-02T04:49:04Z
pilot_done_for: 2026-12-02T04:49:04Z
pilot_done_tip: ea454db18d9c9b57e4a99fa4e6ca7ceb5a7ca5fd
pilot_done_at: 2026-12-02T14:21:45Z
deferred_to: T-10057
deferred_tree: 7acb6cd5483b
pilot_inputs: a1b774b0552fd426bfd128767bf7896c21500819712b3e6425ac625e2501ea75
pilot_ok: [adversary:924698c65d3cf2fcc2f396a1bb42ba983173ffd1, edge:924698c65d3cf2fcc2f396a1bb42ba983173ffd1]
pilot_relayed: 2026-12-02T15:02:00Z
dead_ask_said: 8a83148275c7dc5d8d86d19861b5a6aafadc0677
reviewed_tip: 72f7700014c2eacb4d93aaa954e111811eeccf2d
accepted_tip: 72f7700014c2eacb4d93aaa954e111811eeccf2d
accepted_at: 1796227099.6
builder_returned: 2026-12-03T03:41:32Z
returned_tip: 3483b55b38c987c87fe49ec6d0cf486f5ef681d0
---
# Fix review findings for T-8288 lane: fix-round window guard, pinned control env, builder window, -m sampo guard
## Raw request
> Fix review findings for T-8288 lane: fix-round window guard, pinned control env, builder window, -m sampo guard
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] fix_round returns a reason when the fix window cannot be opened — verify with `python3 -m pytest -q plugin/tests/test_lane_pilot.py`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] fix the review findings
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `timeout 600 python3 -m pytest -q plugin/tests/test_lane_pilot.py 2>&1 | tail -15` → exit 0 · ................                                                         [100%] / 16 passed in 11.84s [ran] [tree 1634926e40b6] [world c30dcdb9a4] (2026-12-02T04:32:36Z)
- (step 1) `timeout 600 python3 -m pytest -q plugin/tests/test_lane_pilot.py 2>&1 | tail -15` → exit 0 · ................                                                         [100%] / 16 passed in 11.84s [ran] [tree 1634926e40b6] [world c30dcdb9a4] (2026-12-02T04:32:36Z)
- (step 1) `python3 -m pytest -q plugin/tests/test_lane_pilot.py` → exit 0 · .................                                                        [100%] / 17 passed in 12.01s [ran] [tree c3e36fc547ea] [world c30dcdb9a4] (2026-12-02T04:35:08Z)
- `python3 -m pytest -q plugin/tests/test_lane_pilot.py -k cannot_be_opened` → ✗ exit 1 · FAILED plugin/tests/test_lane_pilot.py::FixToken:[REDACTED] / 1 failed, 16 deselected in 3.32s (start tree + this task's tests) [ran] [tree c3e36fc547ea] [world c30dcdb9a4] (2026-12-02T04:43:50Z)
- `python3 -m pytest -q plugin/tests/test_lane_pilot.py -k cannot_be_opened` → exit 0 · .                                                                        [100%] / 1 passed, 16 deselected in 0.77s [ran] [tree c3e36fc547ea] [world c30dcdb9a4] (2026-12-02T04:43:50Z)
- (ac 1) `python3 -m pytest -q plugin/tests/test_lane_pilot.py` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T04:35:08Z [ran] [tree c3e36fc547ea] [world c30dcdb9a4] (2026-12-02T04:43:58Z)
- (audit self) `self-review: edge (window open fails, no session starts, no token left) and adversary (reason text is redacted, capped at 300) on the diff; test_lane_pilot 17 passed, test_lanepilot + test_lanepilot_fix 459 passed` → no findings [tree c3e36fc547ea] (2026-12-02T04:43:58Z)
- (ac 1) `python3 -m pytest -q plugin/tests/test_lane_pilot.py` → exit 0 · .................                                                        [100%] / 17 passed in 7.58s [ran] [tree 319eda7a5f739a05cf75f85b473022816047a3a4] [world c30dcdb9a4] (2026-12-02T04:49:14Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 319eda7a5f73] (2026-12-02T05:02:58Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 319eda7a5f73] (2026-12-02T05:02:59Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 319eda7a5f73] (2026-12-02T05:02:59Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 319eda7a5f73] (2026-12-02T05:10:19Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 319eda7a5f73] (2026-12-02T05:10:20Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 319eda7a5f73] (2026-12-02T05:10:21Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 319eda7a5f73] (2026-12-02T05:35:51Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 319eda7a5f73] (2026-12-02T05:35:52Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 319eda7a5f73] (2026-12-02T07:02:06Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 319eda7a5f73] (2026-12-02T07:02:07Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 319eda7a5f73] (2026-12-02T07:15:32Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 319eda7a5f73] (2026-12-02T07:15:33Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 319eda7a5f73] (2026-12-02T07:24:43Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 319eda7a5f73] (2026-12-02T07:24:43Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 319eda7a5f73] (2026-12-02T07:24:44Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 319eda7a5f73] (2026-12-02T07:37:25Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 319eda7a5f73] (2026-12-02T07:37:26Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 319eda7a5f73] (2026-12-02T07:37:26Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 319eda7a5f73] (2026-12-02T07:37:27Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 319eda7a5f73] (2026-12-02T08:01:46Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 319eda7a5f73] (2026-12-02T08:01:47Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 319eda7a5f73] (2026-12-02T08:47:24Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 319eda7a5f73] (2026-12-02T08:47:26Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 319eda7a5f73] (2026-12-02T08:47:27Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 319eda7a5f73] (2026-12-02T13:02:51Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 319eda7a5f73] (2026-12-02T13:02:52Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 319eda7a5f73] (2026-12-02T13:02:53Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 319eda7a5f73] (2026-12-02T13:11:39Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 319eda7a5f73] (2026-12-02T13:11:40Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 319eda7a5f73] (2026-12-02T13:29:31Z)
- (ac 1) `python3 -m pytest -q plugin/tests/test_lane_pilot.py` → exit 0 · .................                                                        [100%] / 17 passed in 9.04s [ran] [tree 3520a3fdbbe3aa68fe2789ba86483cc1a719cabb] [world c30dcdb9a4] (2026-12-02T13:52:55Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 3520a3fdbbe3] (2026-12-02T14:05:04Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 3520a3fdbbe3] (2026-12-02T14:05:04Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 3520a3fdbbe3] (2026-12-02T14:10:40Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 3520a3fdbbe3] (2026-12-02T14:10:40Z)
- (ac 1) `python3 -m pytest -q plugin/tests/test_lane_pilot.py` → exit 0 · .................                                                        [100%] / 17 passed in 7.46s [ran] [tree 7acb6cd5483bf175d3c017f31fe20861162ece4f] [world c30dcdb9a4] (2026-12-02T14:15:51Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 7acb6cd5483b] (2026-12-02T14:21:43Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 7acb6cd5483b] (2026-12-02T14:21:43Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 7acb6cd5483b] (2026-12-02T14:30:57Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7acb6cd5483b] (2026-12-02T14:30:58Z)
- (audit intent) `fm audit run (findings deferred to T-10057)` → ok [tree 7acb6cd5483b] (2026-12-02T14:30:58Z)
- (audit operator) `fm audit run (findings deferred to T-10057)` → ok [tree 7acb6cd5483b] (2026-12-02T14:31:00Z)
- (audit maintainer) `fm audit run (findings deferred to T-10057)` → ok [tree 7acb6cd5483b] (2026-12-02T14:31:00Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 7acb6cd5483b] (2026-12-02T14:49:14Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 7acb6cd5483b] (2026-12-02T14:49:15Z)
- (audit intent) `fm audit run (findings deferred to T-10057)` → ok [tree 7acb6cd5483b] (2026-12-02T14:49:15Z)
- (audit operator) `fm audit run (findings deferred to T-10057)` → ok [tree 7acb6cd5483b] (2026-12-02T14:49:16Z)
- (audit maintainer) `fm audit run (findings deferred to T-10057)` → ok [tree 7acb6cd5483b] (2026-12-02T14:49:16Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 7acb6cd5483b] (2026-12-02T14:51:34Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 7acb6cd5483b] (2026-12-02T14:51:35Z)
- (audit intent) `fm audit run (findings deferred to T-10057)` → ok [tree 7acb6cd5483b] (2026-12-02T14:51:36Z)
- (audit operator) `fm audit run (findings deferred to T-10057)` → ok [tree 7acb6cd5483b] (2026-12-02T14:51:36Z)
- (audit maintainer) `fm audit run (findings deferred to T-10057)` → ok [tree 7acb6cd5483b] (2026-12-02T14:51:37Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 7acb6cd5483b] (2026-12-02T14:54:25Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 7acb6cd5483b] (2026-12-02T14:54:26Z)
- (audit intent) `fm audit run (findings deferred to T-10057)` → ok [tree 7acb6cd5483b] (2026-12-02T14:54:26Z)
- (audit operator) `fm audit run (findings deferred to T-10057)` → ok [tree 7acb6cd5483b] (2026-12-02T14:54:27Z)
- (audit maintainer) `fm audit run (findings deferred to T-10057)` → ok [tree 7acb6cd5483b] (2026-12-02T14:54:27Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 7acb6cd5483b] (2026-12-02T15:01:43Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 7acb6cd5483b] (2026-12-02T15:01:44Z)
- (audit intent) `fm audit run (findings deferred to T-10057)` → ok [tree 7acb6cd5483b] (2026-12-02T15:01:44Z)
- (audit operator) `fm audit run (findings deferred to T-10057)` → ok [tree 7acb6cd5483b] (2026-12-02T15:01:45Z)
- (audit maintainer) `fm audit run (findings deferred to T-10057)` → ok [tree 7acb6cd5483b] (2026-12-02T15:01:46Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 7acb6cd5483b] (2026-12-02T15:57:33Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 7acb6cd5483b] (2026-12-02T15:57:34Z)
- (audit intent) `fm audit run (findings deferred to T-10057)` → ok [tree 7acb6cd5483b] (2026-12-02T15:57:35Z)
- (audit operator) `fm audit run (findings deferred to T-10057)` → ok [tree 7acb6cd5483b] (2026-12-02T15:57:36Z)
- (audit maintainer) `fm audit run (findings deferred to T-10057)` → ok [tree 7acb6cd5483b] (2026-12-02T15:57:37Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7acb6cd5483b] (2026-12-02T20:37:12Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 7acb6cd5483b] (2026-12-02T22:52:59Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7acb6cd5483b] (2026-12-02T22:52:59Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 7acb6cd5483b] (2026-12-02T23:04:13Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 7acb6cd5483b] (2026-12-02T23:04:13Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 7acb6cd5483b] (2026-12-02T23:31:13Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 7acb6cd5483b] (2026-12-02T23:47:19Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 7acb6cd5483b] (2026-12-03T00:04:17Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 7acb6cd5483b] (2026-12-03T00:13:24Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 7acb6cd5483b] (2026-12-03T00:13:24Z)
- (step 1) `python3 -m pytest -q plugin/tests/test_lane_pilot.py` → exit 0 · .................                                                        [100%] / 17 passed in 6.20s [ran] [tree 7acb6cd5483b] [world c30dcdb9a4] (2026-12-03T03:38:45Z)
- `python3 -m pytest -q plugin/tests/test_lane_pilot.py` → exit 0 · reused: the same command passed on this tree and world at 2026-12-03T03:38:45Z [ran] [tree 7acb6cd5483b] [world c30dcdb9a4] (2026-12-03T03:39:19Z)
- (audit self) `self-review: tree 7acb6cd5483b unchanged since the recorded edge/adversary/operator/maintainer audits; pilot stamp cleared for rerun (lane tip 3483b55b38 stable, clean tree)` → no findings [tree 7acb6cd5483b] (2026-12-03T03:39:19Z)
## Log
- 2026-12-02T04:27:57Z created
- 2026-12-02T04:28:29Z focused
- 2026-12-02T04:28:29Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-12-02T04:29:19Z focused
- 2026-12-02T04:29:33Z focused
- 2026-12-02T04:44:19Z done
- 2026-12-02T04:44:34Z committed 67266176ff (3 files)
- 2026-12-02T04:49:04Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T06:21:45Z left out of a merge train: its merge turns the repo-shape classes red (test_run.EnvClassified)
- 2026-12-02T06:21:47Z land: parked: its merge turns the repo-shape classes red (test_run.EnvClassified)
- 2026-12-02T07:09:49Z land: parked: its change lands in plugin/lib/sampo/pilotsig.py::* (task T-7740 (session e43fecc5)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-02T11:59:40Z left out of a merge train: its merge turns the repo-shape classes red (test_run.EnvClassified)
- 2026-12-02T12:04:13Z land: parked: its merge turns the repo-shape classes red (test_run.EnvClassified)
- 2026-12-02T14:21:45Z lane pilot: tip moved during review (lane was at 10149a198a97, now 0a3f5e7498e3); nothing accepted, rerun the pilot
- 2026-12-02T15:57:56Z speed note: 2 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/cli.py: pr = subprocess.Popen(low + ["sh", "-c", script, "sentinel", pidf, argv[0], sta…; plugin/lib/sampo/risk.py: subprocess.Popen([sys.executable, "-c", _TELL, libdir, p.root, *([line] if line… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-02T22:16:32Z land: parked: its change lands in plugin/lib/sampo/cli.py::_build_parser (task T-6653 (session 544acf16)), plugin/lib/sampo/lanes.py::builder_brief (task T-6653 (session 544acf16)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-02T23:04:58Z left out of a merge train: its merge turns the repo-shape classes red (test_close_one_view.Guard, test_lanepilot_trigger.LanePilot)
- 2026-12-02T23:05:00Z land: parked: its merge turns the repo-shape classes red (test_close_one_view.Guard, test_lanepilot_trigger.LanePilot)
- 2026-12-02T23:56:07Z left out of a merge train: its merge turns the repo-shape classes red (test_lanepilot_trigger.LanePilot, test_lanepilot_trigger.UnreadableTip)
- 2026-12-02T23:56:09Z land: parked: its merge turns the repo-shape classes red (test_lanepilot_trigger.LanePilot, test_lanepilot_trigger.UnreadableTip)
- 2026-12-03T01:27:04Z left out of a merge train: its merge turns the repo-shape classes red (test_lanepilot_trigger.LanePilot)
- 2026-12-03T01:29:57Z land: parked: its merge turns the repo-shape classes red (test_lanepilot_trigger.LanePilot)
- 2026-12-03T03:15:05Z left out of a merge train: its merge turns the repo-shape classes red (test_lanepilot_trigger.LanePilot, test_serve.HeldStartWaits)
- 2026-12-03T03:15:08Z land: parked: its merge turns the repo-shape classes red (test_lanepilot_trigger.LanePilot, test_serve.HeldStartWaits)
- 2026-12-03T03:40:17Z done
- 2026-12-03T03:41:32Z fm run: its session returned; the lane pilot reviews it
- 2026-12-03T04:57:30Z left out of a merge train: its merge turns the repo-shape classes red (test_lanepilot_trigger.LanePilot)
- 2026-12-03T04:57:35Z land: parked: its merge turns the repo-shape classes red (test_lanepilot_trigger.LanePilot)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8288 [FIX M, done, 7 steps] Batch: T-3536 follow-up: FOREMAN_EVIDENCE_TREE…; Lane brief --why passes the land-backlo…; Sampo control promote|rollba… — lesson: a fail-c…
- T-9379 [FIX S, blocked, 1 steps] FIX: stacked-hold review findings round 2 on T-8407 (cap block text, lane stop on person block, lock timeout, re-check under lock, throt…
- research T-7045-review: T-7045 review (sampo:fm-reviewer, round 1), verified findings and disposition
- decision 2026-11-30: T-8319: pin the FOREMAN_DRIVE_TASK skips to the run or pilot window via a session-id-keyed fix window, not an env RUN_LANE
- similar past tasks were M: consider --tier M
- the similar finished task took 7 steps
## Files touched
- plugin/tests/test_lane_pilot.py
- plugin/lib/sampo/lanepilot.py
- CHANGELOG.md
- plugin/lib/sampo/py.py
- plugin/tests/run.py
- plugin/tests/test_control.py
- plugin/tests/test_evidence_tree.py
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
