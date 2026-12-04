---
id: T-8309
type: FIX
tier: M
status: blocked
priority: urgent
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/foldcheck.py, plugin/lib/sampo/concerns.py, plugin/tests/test_cli.py, plugin/tests/test_lanes.py, plugin/tests/test_lanepilot.py, plugin/lib/sampo/core.py, plugin/lib/sampo/train.py, plugin/lib/sampo/selfcheck.py, plugin/tests/test_selfcheck.py, plugin/lib/sampo/lanepilot.py]
depends_on: []
source: discovered
created: 2026-11-29T23:25:41Z
updated: 2026-12-01T15:54:09Z
asked: derived
batch: [T-6367, T-7354, T-7739, T-7841, T-7881, T-8074, T-8143, T-8250]
inferred_deps: [T-5862, T-6237, T-6343, T-6715]
inferred_why: T-5862: named in its request; T-6237: named in its request; T-6343: named in its request; T-6715: named in its request
planned_by: run-plan
rival_at: 2026-11-30T02:28:20Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_lane_train -k shape_run, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*', ! grep -q '^<<<<<<<' MASTER.md && test "$(git rev-list --parents -n1 HEAD | wc -w)" -eq 3]
base: f75fb3c2628a9b7c239e3c445dc5cbdb061f2bd8
base_tree: b8765664ac54c8e0ff3a6dfb4acca76d47741d0f
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-30T04:07:16Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/foldcheck.py, plugin/lib/sampo/concerns.py]
builder_model: sonnet
review_tree: dbe87bc7a8f1
changes_asked: lane-pilot
changes_asked_tree: dbe87bc7a8f1
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/lib/sampo/cardauthor.py, plugin/tests/test_cardauthor.py, 2 left out; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_guard_diff.py, 1 left out
verified: strong
unproven: [meaning, ui-unshot]
lane_passed: {"tree": "dbe87bc7a8f1cc43dabbf4f3e0570250be64484b", "cmds": ["python3 plugin/tests/run.py test_cli -k LeadSequences", "python3 plugin/tests/run.py test_lanepilot -k ExceptionLines", "python3 plugin/tests/run.py test_lanepilot -k PilotHaiku", "python3 plugin/tests/run.py test_lanes -k AndonMd", "python3 plugin/tests/run.py test_lanes -k BlockedLane", "python3 plugin/tests/run.py test_lanes -k LandedAsk", "python3 plugin/tests/run.py test_lanes -k LaneRecovery", "python3 plugin/tests/run.py test_lanes -k ParkClear"]}
deferred_to: T-9440
deferred_tree: dbe87bc7a8f1
pilot_reason: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (sampo: refused: T-8309 not accepted, nothing recorded: the close would refuse this lane: edited outside scope [plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/foldcheck.py, plugin/lib/sampo/concerns
recoveries: [run_unfinished@2026-11-30T05:54:36Z, run_unfinished@2026-11-30T16:40:00Z, run_unfinished@2026-11-30T21:21:40Z]
pilot_for: 2026-12-01T00:27:46Z
pilot_done_at: 2026-12-01T02:34:50Z
pilot_started: 1796083555
resolves: [merge_conflict@2026-12-01T00:05:55Z, merge_conflict@2026-12-01T00:08:58Z]
pilot_exc_tip: f1577b1a5944d1e77d265cd519b13e82457f42a1
pilot_exc_tries: 1
pilot_exc_code: 9bd9ddc77bdd
pilot_exc_at: 2026-12-01T01:42:04Z
pilot_outcome: exception
pilot_done_for: 2026-12-01T00:27:46Z
pilot_done_tip: 4b2c5f9bf4a7542d239e40c4bb92612b57311fa3
lane_stop_tip: 4b2c5f9bf4a7542d239e40c4bb92612b57311fa3
resume_why: the land parked the lane: its change waits on another lane's lease (that lane lands or returns first)
pilot_tip: b5e12f8849948896ccfd907fe14427347c9e55c6
pilot_inputs: e1bc325f9d97991786b812fa82d8f0ce752518a6bd92d48cc1fefb0e251d6b78
pilot_code: 576f6194dca2
pilot_ok: [adversary:b5e12f8849948896ccfd907fe14427347c9e55c6, maintainer:b5e12f8849948896ccfd907fe14427347c9e55c6]
parked_tip: b5e12f8849948896ccfd907fe14427347c9e55c6
parked_for: T-9543
pilot_gate_key: b5e12f8849948896ccfd907fe14427347c9e55c6|e1bc325f9d97991786b812fa82d8f0ce752518a6bd92d48cc1fefb0e251d6b78
---
# Batch: Trunk red:…; test_cli LeadSequences fold test passes…; A landed ask leaves the concerns nudge …; A lane merge ro…
## Raw request
> T-6367: Trunk red: test_lanepilot.PilotHaiku.test_a_busy_lock_costs_no_wait_between_two_paid_runs and test_a_busy_ledger_on_the_escalation_or_the_lens_log_still_runs_the_sonnet_run fail on foreman/build (53eee3a7c) with the close refusing 'audit missing: --lens'; reported by the T-6331 and T-6343 builders, red on trunk alone. The tests call pilot() directly and their stubbed lens run must record the lenses the close now requires
> T-7354: test_cli LeadSequences fold test passes on the base commit: make it red first (the fold verb not yet in trunk)
> T-7739: FIX: a landed ask leaves the concerns nudge with no line saying it landed; test_finished_lanes_uses_lane_base never sets big_base, so that half of lane_bases is untested
> T-7841: FIX: a lane merge rode a blocked lane through the train (seen on T-6715): a blocked task's lane must never merge
> T-7881: FIX: a park for a red class that a later trunk commit fixed is never cleared (T-7801 parked on test_guard_pipes.DataRead, fixed on trunk by T-7833), and lane land --first silently skips a parked lane. Re-check parks against the new trunk and name skipped --first ids.
> T-8074: FIX: test_lanepilot.ExceptionLines.test_exception_on_the_cli_is_one_line_and_nonzero is red at trunk: lane pilot's contract-over exception prints two lines (the exception and an e.g.: sampo lane new hint), the test expects one
> T-8143: lane branches commit ANDON.md (T-5862's merge with trunk conflicts on ANDON.md; T-6237's lane holds it): ANDON.md must never enter a lane commit, and a land must drop it from a merge rather than park the lane
> (a follow-up captured on T-5862)
> T-8250: FIX: trunk test_lanes is red since T-8158 (176d645ae5): LaneRecovery.test_next_in_full_autonomy… expects the Agent line, but the launch needs audits/ID.builder.md, which the test never writes; BriefOversizeRefused: a refused brief leaves its stale file
## Interpretation
Reading 1: do T-6367, T-7354, T-7739, T-7841, T-7881, T-8074, T-8143, T-8250 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8309. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-6367: Trunk red:… works — verify with `python3 plugin/tests/run.py test_lanepilot -k PilotHaiku`
- [x] T-7354: test_cli LeadSequences fold test passes on the base commit: make it red first (the fold… works — verify with `python3 plugin/tests/run.py test_cli -k LeadSequences`
- [x] T-7739: A landed ask leaves the concerns nudge with no line saying it landed;… works — verify with `python3 plugin/tests/run.py test_lanes -k LandedAsk`
- [x] T-7841: A lane merge rode a blocked lane through the train (seen on T-6715): a blocked task's… works — verify with `python3 plugin/tests/run.py test_lanes -k BlockedLane`
- [x] T-7881: A park for a red class that a later trunk commit fixed is never cleared (T-7801 parked… works — verify with `python3 plugin/tests/run.py test_lanes -k ParkClear`
- [x] T-8074: test_lanepilot.ExceptionLines.test_exception_on_the_cli_is_one_line_and_nonzero is red… works — verify with `python3 plugin/tests/run.py test_lanepilot -k ExceptionLines`
- [x] T-8143: Lane branches commit ANDON.md (T-5862's merge with trunk conflicts on ANDON.md; T-6237's… works — verify with `python3 plugin/tests/run.py test_lanes -k AndonMd`
- [x] T-8250: FIX: trunk test_lanes is red since T-8158 (176d645ae5):… works — verify with `python3 plugin/tests/run.py test_lanes -k LaneRecovery`
## Non-goals
## Approach (options → choice → why)
1. use what exists: fix each red test in place and make the stubbed runs record the lenses and states the close now requires; fails if: a stub hides a real close refusal the test should catch. 2. do less: repair only the two trunk-red tests (T-6367, T-8074) and defer the feature members; likely outcome: T-7841, T-7881 and T-8143 stay open and the lane train keeps riding blocked or parked lanes. 3. one shared lane-state check used by the merge train, park clearing and the ANDON handling; fails if: parks and merges need different states and the shared check blocks a valid merge. Choice 1 (55%): the red tests are independent and their fixes are local, so in-place repair is cheapest; the shared check is worth it only if the feature members prove to share a path.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/core.py, plugin/lib/sampo/train.py, plugin/tests/test_audit.py, plugin/lib/sampo/hooks.py; past FIXes T-5471, T-5472, T-5475, T-5906, T-6188.
## Execution prompt
## Steps
1. [x] T-6367: Trunk red:…
2. [x] T-7354: test_cli LeadSequences fold test passes on the base commit: make it red first (the fold…
3. [x] T-7739: A landed ask leaves the concerns nudge with no line saying it landed;…
4. [x] T-7841: A lane merge rode a blocked lane through the train (seen on T-6715): a blocked task's…
5. [x] T-7881: A park for a red class that a later trunk commit fixed is never cleared (T-7801 parked…
6. [x] T-8074: test_lanepilot.ExceptionLines.test_exception_on_the_cli_is_one_line_and_nonzero is red…
7. [x] T-8143: Lane branches commit ANDON.md (T-5862's merge with trunk conflicts on ANDON.md; T-6237's…
8. [x] T-8250: FIX: trunk test_lanes is red since T-8158 (176d645ae5):…
## Resume here
<!-- auto -->
- 2026-11-30T06:31:57Z steps 8/8 done
- git: foreman/T-8309; 0 uncommitted
## Docs impact
Docs impact: none beyond the one CHANGELOG line (user-visible lane-merge behaviour)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanepilot -k PilotHaiku` → exit 0 · Ran 17 tests in 14.3s (16 jobs, 16 at a time; slowest: PilotHaikuSensitive 3s, PilotHaiku.test_an_unparsed_haiku_reply_is_a_failed_run_retried_once_then_escalated 2s, PilotHaiku.test_a_busy_lock_costs_no_wait_between_two_paid_runs 2s; cpu 20.4 s; waited 11 s of 14 s wall for a slot (79%), 81 s summed over jobs; left free slots to others: a priority run 4 s of 14 s wall) / OK [ran] [tree b8765664ac54] [world c30dcdb9a4] (2026-11-30T04:09:34Z)
- (step 2) `python3 plugin/tests/run.py test_cli -k LeadSequences` → exit 0 · Ran 3 tests in 2.8s (1 jobs, 16 at a time; slowest: LeadSequences 1s; cpu 2.1 s) / OK [ran] [tree 4dc10c9e76ad] [world c30dcdb9a4] (2026-11-30T04:10:58Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k LandedAsk` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: LandedAsk 0s; cpu 1.3 s) / OK [ran] [tree 95b4ab306af6] [world c30dcdb9a4] (2026-11-30T04:13:16Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k BlockedLane` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: BlockedLane 1s; cpu 1.6 s) / OK [ran] [tree 84708a654911] [world c30dcdb9a4] (2026-11-30T04:14:13Z)
- (ac 5) `python3 plugin/tests/run.py test_lanes -k ParkClear 2>&1 | tail -30` → exit 0 · Ran 3 tests in 3.6s (1 jobs, 16 at a time; slowest: ParkClear 1s; cpu 2.1 s) / OK [ran] [tree 98b10a61c3cc] [world c30dcdb9a4] (2026-11-30T04:21:39Z)
- (step 5) `python3 plugin/tests/run.py test_lanes -k ParkClear 2>&1 | tail -30` → exit 0 · Ran 3 tests in 3.6s (1 jobs, 16 at a time; slowest: ParkClear 1s; cpu 2.1 s) / OK [ran] [tree 98b10a61c3cc] [world c30dcdb9a4] (2026-11-30T04:21:39Z)
- (step 5) `python3 plugin/tests/run.py test_lanes -k ParkClear` → exit 0 · Ran 3 tests in 3.2s (1 jobs, 16 at a time; slowest: ParkClear 1s; cpu 1.9 s) / OK [ran] [tree 98b10a61c3cc] [world c30dcdb9a4] (2026-11-30T04:21:47Z)
- (step 6) `python3 plugin/tests/run.py test_lanepilot -k ExceptionLines` → exit 0 · Ran 4 tests in 4.6s (4 jobs, 16 at a time; slowest: ExceptionLines.test_exception_contract_over_is_reported_and_nothing_runs 1s, ExceptionLines.test_exception_red_check_is_reported_and_nothing_runs 1s, ExceptionLines.test_exception_on_the_cli_is_one_line_and_nonzero 1s; cpu 3.2 s) / OK [ran] [tree 2a382621ebce] [world c30dcdb9a4] (2026-11-30T04:22:48Z)
- (ac 7) `python3 plugin/tests/run.py test_lanes -k AndonMd 2>&1 | tail -60` → ✗ exit 1 · Ran 2 tests in 2.4s (1 jobs, 16 at a time; slowest: AndonMd 0s; cpu 1.7 s) / FAILED (1 classes: test_lanes.AndonMd) [ran] [tree 5b72e2845209] [world c30dcdb9a4] (2026-11-30T04:24:45Z)
- (ac 7) `python3 plugin/tests/run.py test_lanes -k AndonMd 2>&1 | tail -40` → ✗ exit 1 · Ran 2 tests in 2.5s (1 jobs, 16 at a time; slowest: AndonMd 1s; cpu 1.7 s) / FAILED (1 classes: test_lanes.AndonMd) [ran] [tree 91a02523dfca] [world c30dcdb9a4] (2026-11-30T04:24:52Z)
- (ac 7) `python3 plugin/tests/run.py test_lanes -k AndonMd 2>&1 | tail -40` → ✗ exit 1 · Ran 2 tests in 1.6s (1 jobs, 16 at a time; slowest: AndonMd 1s; cpu 1.5 s) / FAILED (1 classes: test_lanes.AndonMd) [ran] [tree c34f804bbe36] [world c30dcdb9a4] (2026-11-30T04:25:04Z)
- (ac 7) `python3 plugin/tests/run.py test_lanes -k AndonMd 2>&1 | tail -25` → exit 0 · Ran 2 tests in 3.0s (1 jobs, 16 at a time; slowest: AndonMd 1s; cpu 2.1 s) / OK [ran] [tree 3460af33bec3] [world c30dcdb9a4] (2026-11-30T04:25:32Z)
- (step 7) `python3 plugin/tests/run.py test_lanes -k AndonMd 2>&1 | tail -25` → exit 0 · Ran 2 tests in 3.0s (1 jobs, 16 at a time; slowest: AndonMd 1s; cpu 2.1 s) / OK [ran] [tree 3460af33bec3] [world c30dcdb9a4] (2026-11-30T04:25:32Z)
- (step 7) `python3 plugin/tests/run.py test_lanes -k AndonMd` → exit 0 · Ran 2 tests in 4.5s (1 jobs, 16 at a time; slowest: AndonMd 1s; cpu 2.0 s) / OK [ran] [tree 3460af33bec3] [world c30dcdb9a4] (2026-11-30T04:25:45Z)
- (step 8) `python3 plugin/tests/run.py test_lanes -k LaneRecovery` → exit 0 · Ran 30 tests in 24.8s (30 jobs, 16 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, LaneRecovery.test_every_stop_cause_has_one_recovery_and_a_scenario_that_classifies_to_it 4s, LaneRecovery.test_the_cap_never_blocks_a_task_whose_lane_is_being_worked 3s; cpu 23.5 s; waited 22 s of 25 s wall for a slot (88%), 262 s summed over jobs; left free slots to others: a priority run 18 s of 25 s wall) / OK [ran] [tree 1c27d873a4d7] [world c30dcdb9a4] (2026-11-30T04:37:42Z)
- (step 8) `python3 plugin/tests/run.py test_lanes -k BriefOversizeRefused` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: BriefOversizeRefused 1s; cpu 1.8 s) / OK [ran] [tree 1c27d873a4d7] [world c30dcdb9a4] (2026-11-30T04:37:45Z)
- (ac 5) `timeout 600 python3 plugin/tests/run.py test_lanes -k ParkClear 2>&1 | grep -E "^(FAIL|ERROR):|^Ran |^OK|^FAILED|Error|assert" | head -20` → exit 0 · Ran 4 tests in 3.1s (1 jobs, 16 at a time; slowest: ParkClear 1s; cpu 2.4 s) / OK [ran] [tree 8f7146a26976] [world c30dcdb9a4] (2026-11-30T04:45:44Z)
- (step 5) `python3 plugin/tests/run.py test_lanes -k ParkClear` → exit 0 · Ran 4 tests in 7.2s (1 jobs, 16 at a time; slowest: ParkClear 1s; cpu 2.2 s) / OK [ran] [tree 8f7146a26976] [world c30dcdb9a4] (2026-11-30T04:45:55Z)
- (audit intent) `fm-reviewer intent pass on the final diff (each criterion's change against its task)` → no verified findings [tree 8f7146a26976] (2026-11-30T04:53:34Z)
- (audit edge) `fm-reviewer edge pass on the final diff; then a narrow re-check of the clear_fixed_parks sweep stop` → one medium fixed (the sweep stops after one unknown run.py check; ParkClear.test_after_one_unknown_check…); re-check: no verified findings [tree 8f7146a26976] (2026-11-30T04:53:34Z)
- `python3 plugin/tests/run.py test_lanes -k AndonMd` → ✗ exit 1 · Ran 2 tests in 14.6s (1 jobs, 16 at a time; slowest: AndonMd 1s; cpu 7.3 s; waited 5 s of 15 s wall for a slot (36%), 5 s summed over jobs) / FAILED (1 classes: test_lanes.AndonMd) (start tree + this task's tests) [ran] [tree 927eb67ccc63] [world c30dcdb9a4] (2026-11-30T04:54:22Z)
- `python3 plugin/tests/run.py test_lanes -k AndonMd` → exit 0 · Ran 2 tests in 12.6s (1 jobs, 16 at a time; slowest: AndonMd 1s; cpu 2.0 s; waited 10 s of 13 s wall for a slot (79%), 10 s summed over jobs) / OK [ran] [tree 927eb67ccc63] [world c30dcdb9a4] (2026-11-30T04:54:22Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k PilotHaiku` → exit 0 · Ran 17 tests in 25.1s (16 jobs, 16 at a time; slowest: PilotHaikuSensitive 3s, PilotHaiku.test_an_unparsed_haiku_reply_that_the_retry_answers_is_not_escalated 2s, PilotHaiku.test_a_busy_ledger_on_the_escalation_or_the_lens_log_still_runs_the_sonnet_run 2s; cpu 21.3 s; waited 20 s of 25 s wall for a slot (81%), 280 s summed over jobs) / OK [ran] [tree 850fa1527df7] [world c30dcdb9a4] (2026-11-30T04:57:13Z)
- (ac 2) `python3 plugin/tests/run.py test_cli -k LeadSequences` → exit 0 · Ran 3 tests in 23.3s (1 jobs, 16 at a time; slowest: LeadSequences 2s; cpu 2.2 s; waited 20 s of 23 s wall for a slot (86%), 20 s summed over jobs) / OK [ran] [tree 850fa1527df7] [world c30dcdb9a4] (2026-11-30T04:57:13Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k LandedAsk` → exit 0 · Ran 1 tests in 16.0s (1 jobs, 16 at a time; slowest: LandedAsk 0s; cpu 1.4 s; waited 14 s of 16 s wall for a slot (87%), 14 s summed over jobs) / OK [ran] [tree 850fa1527df7] [world c30dcdb9a4] (2026-11-30T04:57:13Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k BlockedLane` → exit 0 · Ran 1 tests in 22.4s (1 jobs, 16 at a time; slowest: BlockedLane 1s; cpu 1.7 s; waited 20 s of 22 s wall for a slot (89%), 20 s summed over jobs) / OK [ran] [tree 850fa1527df7] [world c30dcdb9a4] (2026-11-30T04:57:13Z)
- (ac 5) `python3 plugin/tests/run.py test_lanes -k ParkClear` → exit 0 · Ran 4 tests in 13.8s (1 jobs, 16 at a time; slowest: ParkClear 2s; cpu 2.4 s; waited 10 s of 14 s wall for a slot (76%), 10 s summed over jobs) / OK [ran] [tree 850fa1527df7] [world c30dcdb9a4] (2026-11-30T04:57:13Z)
- (ac 6) `python3 plugin/tests/run.py test_lanepilot -k ExceptionLines` → exit 0 · Ran 4 tests in 6.4s (1 jobs, 16 at a time; slowest: ExceptionLines 2s; cpu 2.4 s) / OK [ran] [tree 850fa1527df7] [world c30dcdb9a4] (2026-11-30T04:57:13Z)
- (ac 7) `python3 plugin/tests/run.py test_lanes -k AndonMd` → exit 0 · Ran 2 tests in 3.1s (1 jobs, 16 at a time; slowest: AndonMd 1s; cpu 2.0 s) / OK [ran] [tree 850fa1527df7] [world c30dcdb9a4] (2026-11-30T04:57:13Z)
- (ac 8) `python3 plugin/tests/run.py test_lanes -k LaneRecovery` → exit 0 · Ran 30 tests in 32.0s (30 jobs, 16 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, LaneRecovery.test_every_stop_cause_has_one_recovery_and_a_scenario_that_classifies_to_it 4s, LaneRecovery.test_the_cap_never_blocks_a_task_whose_lane_is_being_worked 3s; cpu 23.7 s; waited 30 s of 32 s wall for a slot (92%), 349 s summed over jobs; left free slots to others: a priority run 2 s of 32 s wall) / OK [ran] [tree 850fa1527df7] [world c30dcdb9a4] (2026-11-30T04:57:13Z)
- (audit edge) `fm-reviewer intent and edge passes on the final diff; the edge pass's one medium fixed (clear_fixed_parks stops after one unknown run.py check; ParkClear.test_after_one_unknown_check…), narrow re-check no verified findings. Checks: test_lanepilot -k PilotHaiku, test_cli -k LeadSequences, test_lanes -k LandedAsk / BlockedLane / ParkClear / AndonMd / LaneRecovery / BriefOversizeRefused, test_lanepilot -k ExceptionLines; full suites test_lanes 956 OK, test_lanepilot 532 OK, test_cli 209 OK, test_selfcheck 41 OK; test_lane_train 204 run, 4 failures all pre-existing on trunk 6f55c5dc8d (T-7666, T-8258 records)` → the sweep stops after one unknown check; a park is left parked, never cleared unchecked [tree 850fa1527df7] (2026-11-30T04:57:13Z)
- (audit intent) `fm-reviewer intent and edge passes on the final diff; the edge pass's one medium fixed (clear_fixed_parks stops after one unknown run.py check; ParkClear.test_after_one_unknown_check…), narrow re-check no verified findings. Checks: test_lanepilot -k PilotHaiku, test_cli -k LeadSequences, test_lanes -k LandedAsk / BlockedLane / ParkClear / AndonMd / LaneRecovery / BriefOversizeRefused, test_lanepilot -k ExceptionLines; full suites test_lanes 956 OK, test_lanepilot 532 OK, test_cli 209 OK, test_selfcheck 41 OK; test_lane_train 204 run, 4 failures all pre-existing on trunk 6f55c5dc8d (T-7666, T-8258 records)` → each criterion's change matches its task; no verified findings [tree 850fa1527df7] (2026-11-30T04:57:13Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k PilotHaiku` → exit 0 · Ran 17 tests in 23.4s (16 jobs, 16 at a time; slowest: PilotHaikuSensitive 3s, PilotHaiku.test_the_result_names_the_model_and_the_model_that_answered_each_lens 2s, PilotHaiku.test_an_unparsed_haiku_reply_that_the_retry_answers_is_not_escalated 2s; cpu 21.4 s; waited 20 s of 23 s wall for a slot (86%), 214 s summed over jobs) / OK [ran] [tree 850fa1527df7ed1ac4c0da745b83643672024924] [world c30dcdb9a4] (2026-11-30T05:02:37Z)
- (ac 2) `python3 plugin/tests/run.py test_cli -k LeadSequences` → exit 0 · Ran 3 tests in 4.9s (1 jobs, 16 at a time; slowest: LeadSequences 1s; cpu 2.2 s) / OK [ran] [tree 850fa1527df7ed1ac4c0da745b83643672024924] [world c30dcdb9a4] (2026-11-30T05:02:37Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k LandedAsk` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: LandedAsk 0s; cpu 1.4 s) / OK [ran] [tree 850fa1527df7ed1ac4c0da745b83643672024924] [world c30dcdb9a4] (2026-11-30T05:02:37Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k BlockedLane` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: BlockedLane 1s; cpu 1.6 s) / OK [ran] [tree 850fa1527df7ed1ac4c0da745b83643672024924] [world c30dcdb9a4] (2026-11-30T05:02:37Z)
- (ac 5) `python3 plugin/tests/run.py test_lanes -k ParkClear` → exit 0 · Ran 4 tests in 2.7s (1 jobs, 16 at a time; slowest: ParkClear 1s; cpu 2.2 s) / OK [ran] [tree 850fa1527df7ed1ac4c0da745b83643672024924] [world c30dcdb9a4] (2026-11-30T05:02:37Z)
- (ac 6) `python3 plugin/tests/run.py test_lanepilot -k ExceptionLines` → exit 0 · Ran 4 tests in 3.1s (1 jobs, 16 at a time; slowest: ExceptionLines 2s; cpu 2.4 s) / OK [ran] [tree 850fa1527df7ed1ac4c0da745b83643672024924] [world c30dcdb9a4] (2026-11-30T05:02:37Z)
- (ac 7) `python3 plugin/tests/run.py test_lanes -k AndonMd` → exit 0 · Ran 2 tests in 2.3s (1 jobs, 16 at a time; slowest: AndonMd 1s; cpu 1.9 s) / OK [ran] [tree 850fa1527df7ed1ac4c0da745b83643672024924] [world c30dcdb9a4] (2026-11-30T05:02:37Z)
- (ac 8) `python3 plugin/tests/run.py test_lanes -k LaneRecovery` → exit 0 · Ran 30 tests in 25.5s (30 jobs, 16 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, LaneRecovery.test_every_stop_cause_has_one_recovery_and_a_scenario_that_classifies_to_it 4s, LaneRecovery.test_a_stalled_builder_is_stopped_through_its_agent_first_and_never_forced 3s; cpu 23.9 s; waited 20 s of 25 s wall for a slot (79%), 283 s summed over jobs) / OK [ran] [tree 850fa1527df7ed1ac4c0da745b83643672024924] [world c30dcdb9a4] (2026-11-30T05:02:37Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 850fa1527df7] (2026-11-30T05:04:07Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 850fa1527df7] (2026-11-30T05:04:07Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 99132a37dc4c] (2026-11-30T05:05:36Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 99132a37dc4c] (2026-11-30T05:05:36Z)
- (audit intent) `fm audit run (findings deferred to T-8588)` → ok [tree 99132a37dc4c] (2026-11-30T05:05:37Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k PilotHaiku` → exit 0 · Ran 17 tests in 15.3s (16 jobs, 16 at a time; slowest: PilotHaikuSensitive 3s, PilotHaiku.test_a_lens_whose_haiku_run_times_out_twice_reruns_on_sonnet_with_the_reason_logged 2s, PilotHaiku.test_a_busy_lock_costs_no_wait_between_two_paid_runs 2s; cpu 20.6 s; waited 12 s of 15 s wall for a slot (77%), 74 s summed over jobs; left free slots to others: a priority run 3 s of 15 s wall) / OK [ran] [tree 99132a37dc4cc8cadf75b7ba12cb5c989ce680ab] [world c30dcdb9a4] (2026-11-30T06:51:08Z)
- (ac 2) `python3 plugin/tests/run.py test_cli -k LeadSequences` → exit 0 · Ran 3 tests in 3.0s (1 jobs, 16 at a time; slowest: LeadSequences 2s; cpu 2.2 s) / OK [ran] [tree 99132a37dc4cc8cadf75b7ba12cb5c989ce680ab] [world c30dcdb9a4] (2026-11-30T06:51:08Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k LandedAsk` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: LandedAsk 0s; cpu 1.4 s) / OK [ran] [tree 99132a37dc4cc8cadf75b7ba12cb5c989ce680ab] [world c30dcdb9a4] (2026-11-30T06:51:08Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k BlockedLane` → exit 0 · Ran 1 tests in 2.4s (1 jobs, 16 at a time; slowest: BlockedLane 1s; cpu 1.8 s) / OK [ran] [tree 99132a37dc4cc8cadf75b7ba12cb5c989ce680ab] [world c30dcdb9a4] (2026-11-30T06:51:08Z)
- (ac 5) `python3 plugin/tests/run.py test_lanes -k ParkClear` → exit 0 · Ran 4 tests in 3.6s (1 jobs, 16 at a time; slowest: ParkClear 2s; cpu 2.5 s) / OK [ran] [tree 99132a37dc4cc8cadf75b7ba12cb5c989ce680ab] [world c30dcdb9a4] (2026-11-30T06:51:08Z)
- (ac 6) `python3 plugin/tests/run.py test_lanepilot -k ExceptionLines` → exit 0 · Ran 4 tests in 3.5s (1 jobs, 16 at a time; slowest: ExceptionLines 2s; cpu 2.5 s) / OK [ran] [tree 99132a37dc4cc8cadf75b7ba12cb5c989ce680ab] [world c30dcdb9a4] (2026-11-30T06:51:08Z)
- (ac 7) `python3 plugin/tests/run.py test_lanes -k AndonMd` → exit 0 · Ran 3 tests in 2.9s (1 jobs, 16 at a time; slowest: AndonMd 1s; cpu 2.2 s) / OK [ran] [tree 99132a37dc4cc8cadf75b7ba12cb5c989ce680ab] [world c30dcdb9a4] (2026-11-30T06:51:08Z)
- (ac 8) `python3 plugin/tests/run.py test_lanes -k LaneRecovery` → exit 0 · Ran 30 tests in 23.6s (30 jobs, 16 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, LaneRecovery.test_every_stop_cause_has_one_recovery_and_a_scenario_that_classifies_to_it 4s, LaneRecovery.test_the_cap_never_blocks_a_task_whose_lane_is_being_worked 3s; cpu 23.9 s; waited 20 s of 24 s wall for a slot (84%), 180 s summed over jobs; left free slots to others: a priority run 1 s of 24 s wall) / OK [ran] [tree 99132a37dc4cc8cadf75b7ba12cb5c989ce680ab] [world c30dcdb9a4] (2026-11-30T06:51:08Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree db4b86250852] (2026-11-30T21:42:36Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree db4b86250852] (2026-11-30T21:42:37Z)
- (audit adversary) `fm audit run (findings deferred to T-9083)` → ok [tree db4b86250852] (2026-11-30T21:42:39Z)
- `python3 plugin/tests/run.py test_lane_train -k shape_run` → exit 0 · Ran 5 tests in 27.2s (5 jobs, 16 at a time; slowest: Train.test_live_shape_runs_the_repo_shape_classes_once_and_only_on_a_sampo_tree 1s, Train.test_shape_run_a_module_that_fails_to_import_is_run_bare_not_dropped_as_green 1s, Train.test_shape_run_of_the_land_takes_freed_slots_ahead_of_builders 1s; cpu 3.6 s; waited 23 s of 27 s wall for a slot (83%), 113 s summed over jobs) / OK [ran] [tree db4b86250852] [world c30dcdb9a4] (2026-11-30T22:00:06Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k PilotHaiku` → exit 0 · Ran 17 tests in 32.0s (16 jobs, 16 at a time; slowest: PilotHaikuSensitive 7s, PilotHaiku.test_a_busy_ledger_on_the_escalation_or_the_lens_log_still_runs_the_sonnet_run 6s, PilotHaiku.test_a_clean_ledger_writes_the_lens_lines_of_the_round_in_one_lock_take 6s; cpu 24.5 s; waited 20 s of 32 s wall for a slot (63%), 321 s summed over jobs) / OK [ran] [tree db4b8625085287e484e1e2852485ab523f8ea415] [world c30dcdb9a4] (2026-11-30T22:12:35Z)
- (ac 2) `python3 plugin/tests/run.py test_cli -k LeadSequences` → exit 0 · Ran 3 tests in 27.5s (1 jobs, 16 at a time; slowest: LeadSequences 3s; cpu 2.6 s; waited 20 s of 27 s wall for a slot (73%), 20 s summed over jobs) / OK [ran] [tree db4b8625085287e484e1e2852485ab523f8ea415] [world c30dcdb9a4] (2026-11-30T22:12:35Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k LandedAsk` → exit 0 · Ran 1 tests in 17.9s (1 jobs, 16 at a time; slowest: LandedAsk 0s; cpu 1.8 s; waited 13 s of 18 s wall for a slot (73%), 13 s summed over jobs) / OK [ran] [tree db4b8625085287e484e1e2852485ab523f8ea415] [world c30dcdb9a4] (2026-11-30T22:12:35Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k BlockedLane` → exit 0 · Ran 1 tests in 24.8s (1 jobs, 16 at a time; slowest: BlockedLane 1s; cpu 2.0 s; waited 20 s of 25 s wall for a slot (81%), 20 s summed over jobs) / OK [ran] [tree db4b8625085287e484e1e2852485ab523f8ea415] [world c30dcdb9a4] (2026-11-30T22:12:35Z)
- (ac 5) `python3 plugin/tests/run.py test_lanes -k ParkClear` → exit 0 · Ran 4 tests in 26.0s (1 jobs, 16 at a time; slowest: ParkClear 2s; cpu 2.7 s; waited 20 s of 26 s wall for a slot (77%), 20 s summed over jobs) / OK [ran] [tree db4b8625085287e484e1e2852485ab523f8ea415] [world c30dcdb9a4] (2026-11-30T22:12:35Z)
- (ac 6) `python3 plugin/tests/run.py test_lanepilot -k ExceptionLines` → exit 0 · Ran 4 tests in 26.9s (1 jobs, 16 at a time; slowest: ExceptionLines 3s; cpu 2.9 s; waited 20 s of 27 s wall for a slot (75%), 20 s summed over jobs) / OK [ran] [tree db4b8625085287e484e1e2852485ab523f8ea415] [world c30dcdb9a4] (2026-11-30T22:12:35Z)
- (ac 7) `python3 plugin/tests/run.py test_lanes -k AndonMd` → exit 0 · Ran 3 tests in 26.1s (1 jobs, 16 at a time; slowest: AndonMd 2s; cpu 2.6 s; waited 20 s of 26 s wall for a slot (77%), 20 s summed over jobs) / OK [ran] [tree db4b8625085287e484e1e2852485ab523f8ea415] [world c30dcdb9a4] (2026-11-30T22:12:35Z)
- (ac 8) `python3 plugin/tests/run.py test_lanes -k LaneRecovery` → exit 0 · Ran 30 tests in 44.7s (30 jobs, 16 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 10s, LaneRecovery.test_every_stop_cause_has_one_recovery_and_a_scenario_that_classifies_to_it 6s, LaneRecovery.test_stop_cause_is_at_once_for_a_reported_lane_the_land_parked_on_a_live_process 5s; cpu 28.0 s; waited 39 s of 45 s wall for a slot (87%), 418 s summed over jobs) / OK [ran] [tree db4b8625085287e484e1e2852485ab523f8ea415] [world c30dcdb9a4] (2026-11-30T22:12:35Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k PilotHaiku` → exit 0 · Ran 17 tests in 6.0s (16 jobs, 14 at a time; slowest: PilotHaikuSensitive 3s, PilotHaiku.test_a_busy_ledger_on_the_escalation_or_the_lens_log_still_runs_the_sonnet_run 3s, PilotHaiku.test_a_lens_whose_haiku_run_times_out_twice_reruns_on_sonnet_with_the_reason_logged 2s; cpu 19.7 s) / OK [ran] [tree f5c32bbaece26258fbe0a9c419540b7101030f1f] [world c30dcdb9a4] (2026-12-01T00:28:23Z)
- (ac 2) `python3 plugin/tests/run.py test_cli -k LeadSequences` → exit 0 · Ran 3 tests in 2.3s (1 jobs, 14 at a time; slowest: LeadSequences 1s; cpu 1.8 s) / OK [ran] [tree f5c32bbaece26258fbe0a9c419540b7101030f1f] [world c30dcdb9a4] (2026-12-01T00:28:23Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k LandedAsk` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 14 at a time; slowest: LandedAsk 0s; cpu 1.3 s) / OK [ran] [tree f5c32bbaece26258fbe0a9c419540b7101030f1f] [world c30dcdb9a4] (2026-12-01T00:28:23Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k BlockedLane` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 14 at a time; slowest: BlockedLane 0s; cpu 1.1 s) / OK [ran] [tree f5c32bbaece26258fbe0a9c419540b7101030f1f] [world c30dcdb9a4] (2026-12-01T00:28:23Z)
- (ac 5) `python3 plugin/tests/run.py test_lanes -k ParkClear` → exit 0 · Ran 4 tests in 1.8s (1 jobs, 14 at a time; slowest: ParkClear 1s; cpu 1.6 s) / OK [ran] [tree f5c32bbaece26258fbe0a9c419540b7101030f1f] [world c30dcdb9a4] (2026-12-01T00:28:23Z)
- (ac 6) `python3 plugin/tests/run.py test_lanepilot -k ExceptionLines` → exit 0 · Ran 4 tests in 2.3s (1 jobs, 14 at a time; slowest: ExceptionLines 1s; cpu 1.9 s) / OK [ran] [tree f5c32bbaece26258fbe0a9c419540b7101030f1f] [world c30dcdb9a4] (2026-12-01T00:28:23Z)
- (ac 7) `python3 plugin/tests/run.py test_lanes -k AndonMd` → exit 0 · Ran 3 tests in 1.8s (1 jobs, 14 at a time; slowest: AndonMd 1s; cpu 1.6 s) / OK [ran] [tree f5c32bbaece26258fbe0a9c419540b7101030f1f] [world c30dcdb9a4] (2026-12-01T00:28:23Z)
- (ac 8) `python3 plugin/tests/run.py test_lanes -k LaneRecovery` → exit 0 · Ran 30 tests in 13.1s (30 jobs, 14 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, LaneRecovery.test_every_stop_cause_has_one_recovery_and_a_scenario_that_classifies_to_it 4s, LaneRecovery.test_the_cap_never_blocks_a_task_whose_lane_is_being_worked 3s; cpu 20.6 s) / OK [ran] [tree f5c32bbaece26258fbe0a9c419540b7101030f1f] [world c30dcdb9a4] (2026-12-01T00:28:23Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f5c32bbaece2] (2026-12-01T00:36:41Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree f5c32bbaece2] (2026-12-01T00:36:41Z)
- (audit intent) `fm audit run (findings deferred to T-9175)` → ok [tree 969b705d5e3a] (2026-12-01T00:45:33Z)
- (audit adversary) `fm audit run (findings deferred to T-9175)` → ok [tree 969b705d5e3a] (2026-12-01T00:45:34Z)
- (audit edge) `fm audit run (findings deferred to T-9175)` → ok [tree 969b705d5e3a] (2026-12-01T00:45:34Z)
- (audit operator) `fm audit run (findings deferred to T-9175)` → ok [tree 969b705d5e3a] (2026-12-01T00:45:34Z)
- (audit maintainer) `fm audit run (findings deferred to T-9175)` → ok [tree 969b705d5e3a] (2026-12-01T00:45:35Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k PilotHaiku` → exit 0 · Ran 17 tests in 40.0s (16 jobs, 14 at a time; slowest: PilotHaiku.test_a_busy_lock_costs_no_wait_between_two_paid_runs 13s, PilotHaiku.test_every_tier_answers_haiku_and_the_run_names_it 11s, PilotHaikuSensitive 11s; cpu 22.8 s; waited 20 s of 40 s wall for a slot (51%), 145 s summed over jobs) / OK [ran] [tree 28cfc9d0bfefa7449920a5fdcfba5de8683adc3c] [world c30dcdb9a4] (2026-12-01T01:36:11Z)
- (ac 2) `python3 plugin/tests/run.py test_cli -k LeadSequences` → exit 0 · Ran 3 tests in 46.8s (1 jobs, 14 at a time; slowest: LeadSequences 13s; cpu 2.5 s; waited 20 s of 47 s wall for a slot (43%), 20 s summed over jobs) / OK [ran] [tree 28cfc9d0bfefa7449920a5fdcfba5de8683adc3c] [world c30dcdb9a4] (2026-12-01T01:36:11Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k LandedAsk` → exit 0 · Ran 1 tests in 41.2s (1 jobs, 14 at a time; slowest: LandedAsk 2s; cpu 1.7 s; waited 20 s of 41 s wall for a slot (49%), 20 s summed over jobs) / OK [ran] [tree 28cfc9d0bfefa7449920a5fdcfba5de8683adc3c] [world c30dcdb9a4] (2026-12-01T01:36:11Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k BlockedLane` → exit 0 · Ran 1 tests in 34.1s (1 jobs, 14 at a time; slowest: BlockedLane 3s; cpu 2.0 s) / OK [ran] [tree 28cfc9d0bfefa7449920a5fdcfba5de8683adc3c] [world c30dcdb9a4] (2026-12-01T01:36:11Z)
- (ac 5) `python3 plugin/tests/run.py test_lanes -k ParkClear` → exit 0 · Ran 4 tests in 33.3s (1 jobs, 14 at a time; slowest: ParkClear 8s; cpu 2.7 s; waited 13 s of 33 s wall for a slot (39%), 13 s summed over jobs) / OK [ran] [tree 28cfc9d0bfefa7449920a5fdcfba5de8683adc3c] [world c30dcdb9a4] (2026-12-01T01:36:11Z)
- (ac 6) `python3 plugin/tests/run.py test_lanepilot -k ExceptionLines` → exit 0 · Ran 4 tests in 53.2s (1 jobs, 14 at a time; slowest: ExceptionLines 20s; cpu 2.9 s; waited 20 s of 53 s wall for a slot (38%), 20 s summed over jobs) / OK [ran] [tree 28cfc9d0bfefa7449920a5fdcfba5de8683adc3c] [world c30dcdb9a4] (2026-12-01T01:36:11Z)
- (ac 7) `python3 plugin/tests/run.py test_lanes -k AndonMd` → exit 0 · Ran 3 tests in 37.0s (1 jobs, 14 at a time; slowest: AndonMd 9s; cpu 2.4 s; waited 20 s of 37 s wall for a slot (54%), 20 s summed over jobs) / OK [ran] [tree 28cfc9d0bfefa7449920a5fdcfba5de8683adc3c] [world c30dcdb9a4] (2026-12-01T01:36:11Z)
- (ac 8) `python3 plugin/tests/run.py test_lanes -k LaneRecovery` → exit 0 · Ran 30 tests in 45.8s (30 jobs, 14 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 14s, LaneRecovery.test_every_stop_cause_has_one_recovery_and_a_scenario_that_classifies_to_it 13s, LaneRecovery.test_stop_cause_is_at_once_for_a_reported_lane_the_land_parked_on_a_live_process 12s; cpu 25.7 s; waited 34 s of 46 s wall for a slot (74%), 247 s summed over jobs) / OK [ran] [tree 28cfc9d0bfefa7449920a5fdcfba5de8683adc3c] [world c30dcdb9a4] (2026-12-01T01:36:11Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 28cfc9d0bfef] (2026-12-01T01:42:02Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k PilotHaiku` → exit 0 · Ran 17 tests in 30.1s (16 jobs, 14 at a time; slowest: PilotHaiku.test_an_unparsed_haiku_reply_that_the_retry_answers_is_not_escalated 5s, PilotHaiku.test_the_result_names_the_model_and_the_model_that_answered_each_lens 5s, PilotHaiku.test_a_lens_whose_haiku_run_times_out_twice_reruns_on_sonnet_with_the_reason_logged 5s; cpu 22.2 s; waited 20 s of 30 s wall for a slot (67%), 133 s summed over jobs) / OK [ran] [tree fdf057faaa4a8ef1db2b3900f38d8380358e3e52] [world c30dcdb9a4] (2026-12-01T02:24:06Z)
- (ac 2) `python3 plugin/tests/run.py test_cli -k LeadSequences` → exit 0 · Ran 3 tests in 6.1s (1 jobs, 14 at a time; slowest: LeadSequences 3s; cpu 2.4 s) / OK [ran] [tree fdf057faaa4a8ef1db2b3900f38d8380358e3e52] [world c30dcdb9a4] (2026-12-01T02:24:06Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k LandedAsk` → exit 0 · Ran 1 tests in 5.3s (1 jobs, 14 at a time; slowest: LandedAsk 0s; cpu 1.4 s) / OK [ran] [tree fdf057faaa4a8ef1db2b3900f38d8380358e3e52] [world c30dcdb9a4] (2026-12-01T02:24:06Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k BlockedLane` → exit 0 · Ran 1 tests in 8.0s (1 jobs, 14 at a time; slowest: BlockedLane 3s; cpu 1.7 s) / OK [ran] [tree fdf057faaa4a8ef1db2b3900f38d8380358e3e52] [world c30dcdb9a4] (2026-12-01T02:24:06Z)
- (ac 5) `python3 plugin/tests/run.py test_lanes -k ParkClear` → exit 0 · Ran 4 tests in 19.8s (1 jobs, 14 at a time; slowest: ParkClear 13s; cpu 2.4 s) / OK [ran] [tree fdf057faaa4a8ef1db2b3900f38d8380358e3e52] [world c30dcdb9a4] (2026-12-01T02:24:06Z)
- (ac 6) `python3 plugin/tests/run.py test_lanepilot -k ExceptionLines` → exit 0 · Ran 4 tests in 21.7s (1 jobs, 14 at a time; slowest: ExceptionLines 16s; cpu 2.7 s) / OK [ran] [tree fdf057faaa4a8ef1db2b3900f38d8380358e3e52] [world c30dcdb9a4] (2026-12-01T02:24:06Z)
- (ac 7) `python3 plugin/tests/run.py test_lanes -k AndonMd` → exit 0 · Ran 3 tests in 25.9s (1 jobs, 14 at a time; slowest: AndonMd 8s; cpu 2.4 s) / OK [ran] [tree fdf057faaa4a8ef1db2b3900f38d8380358e3e52] [world c30dcdb9a4] (2026-12-01T02:24:06Z)
- (ac 8) `python3 plugin/tests/run.py test_lanes -k LaneRecovery` → exit 0 · Ran 30 tests in 45.5s (30 jobs, 14 at a time; slowest: LaneRecovery.test_stop_cause_is_at_once_for_a_reported_lane_the_land_parked_on_a_live_process 15s, LaneRecovery.test_every_stop_cause_has_one_recovery_and_a_scenario_that_classifies_to_it 13s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 13s; cpu 25.6 s; waited 36 s of 46 s wall for a slot (79%), 280 s summed over jobs) / OK [ran] [tree fdf057faaa4a8ef1db2b3900f38d8380358e3e52] [world c30dcdb9a4] (2026-12-01T02:24:06Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree fdf057faaa4a] (2026-12-01T02:34:44Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree fdf057faaa4a] (2026-12-01T02:34:44Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree fdf057faaa4a] (2026-12-01T02:34:45Z)
- (audit intent) `fm audit run (findings deferred to T-9198)` → ok [tree fdf057faaa4a] (2026-12-01T02:34:45Z)
- (audit maintainer) `fm audit run (findings deferred to T-9198)` → ok [tree fdf057faaa4a] (2026-12-01T02:34:46Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k PilotHaiku` → exit 0 · Ran 17 tests in 13.8s (16 jobs, 14 at a time; slowest: PilotHaikuSensitive 6s, PilotHaiku.test_a_busy_lock_costs_no_wait_between_two_paid_runs 5s, PilotHaiku.test_a_lens_whose_haiku_run_times_out_twice_reruns_on_sonnet_with_the_reason_logged 5s; cpu 57.4 s) / OK [ran] [tree dbe87bc7a8f1cc43dabbf4f3e0570250be64484b] [world c30dcdb9a4] (2026-12-01T12:53:20Z)
- (ac 2) `python3 plugin/tests/run.py test_cli -k LeadSequences` → exit 0 · Ran 3 tests in 7.1s (1 jobs, 14 at a time; slowest: LeadSequences 2s; cpu 6.4 s) / OK [ran] [tree dbe87bc7a8f1cc43dabbf4f3e0570250be64484b] [world c30dcdb9a4] (2026-12-01T12:53:20Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k LandedAsk` → exit 0 · Ran 1 tests in 5.7s (1 jobs, 14 at a time; slowest: LandedAsk 1s; cpu 5.1 s) / OK [ran] [tree dbe87bc7a8f1cc43dabbf4f3e0570250be64484b] [world c30dcdb9a4] (2026-12-01T12:53:20Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k BlockedLane` → exit 0 · Ran 1 tests in 5.9s (1 jobs, 14 at a time; slowest: BlockedLane 1s; cpu 5.4 s) / OK [ran] [tree dbe87bc7a8f1cc43dabbf4f3e0570250be64484b] [world c30dcdb9a4] (2026-12-01T12:53:20Z)
- (ac 5) `python3 plugin/tests/run.py test_lanes -k ParkClear` → exit 0 · Ran 4 tests in 8.5s (1 jobs, 14 at a time; slowest: ParkClear 4s; cpu 7.8 s) / OK [ran] [tree dbe87bc7a8f1cc43dabbf4f3e0570250be64484b] [world c30dcdb9a4] (2026-12-01T12:53:20Z)
- (ac 6) `python3 plugin/tests/run.py test_lanepilot -k ExceptionLines` → exit 0 · Ran 4 tests in 17.0s (1 jobs, 14 at a time; slowest: ExceptionLines 8s; cpu 11.3 s) / OK [ran] [tree dbe87bc7a8f1cc43dabbf4f3e0570250be64484b] [world c30dcdb9a4] (2026-12-01T12:53:20Z)
- (ac 7) `python3 plugin/tests/run.py test_lanes -k AndonMd` → exit 0 · Ran 3 tests in 19.3s (1 jobs, 14 at a time; slowest: AndonMd 7s; cpu 10.3 s) / OK [ran] [tree dbe87bc7a8f1cc43dabbf4f3e0570250be64484b] [world c30dcdb9a4] (2026-12-01T12:53:20Z)
- (ac 8) `python3 plugin/tests/run.py test_lanes -k LaneRecovery` → exit 0 · Ran 31 tests in 43.9s (31 jobs, 14 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 16s, LaneRecovery.test_every_stop_cause_has_one_recovery_and_a_scenario_that_classifies_to_it 14s, LaneRecovery.test_stop_cause_is_at_once_for_a_reported_lane_the_land_parked_on_a_live_process 12s; cpu 113.8 s; waited 27 s of 44 s wall for a slot (61%), 131 s summed over jobs) / OK [ran] [tree dbe87bc7a8f1cc43dabbf4f3e0570250be64484b] [world c30dcdb9a4] (2026-12-01T12:53:20Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree dbe87bc7a8f1] (2026-12-01T13:00:07Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree dbe87bc7a8f1] (2026-12-01T13:00:07Z)
- (audit intent) `fm audit run (findings deferred to T-9440)` → ok [tree dbe87bc7a8f1] (2026-12-01T13:00:08Z)
- (audit edge) `fm audit run (findings deferred to T-9440)` → ok [tree dbe87bc7a8f1] (2026-12-01T13:00:09Z)
- (audit operator) `fm audit run (findings deferred to T-9440)` → ok [tree dbe87bc7a8f1] (2026-12-01T13:00:09Z)
## Log
- 2026-11-29T23:25:41Z created
- 2026-11-30T02:26:07Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T03:37:30Z planning pass: wrote dissent from one model call
- 2026-11-30T03:37:57Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/foldcheck.py, plugin/lib/sampo/concerns.py
- 2026-11-30T04:07:12Z lane: ~/.claude/foreman.lanes/T-8309 on foreman/T-8309
- 2026-11-30T04:07:16Z focused
- 2026-11-30T04:07:16Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-30T04:07:30Z focused
- 2026-11-30T04:10:49Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/foldcheck.py', 'plugin/lib/sampo/concerns.py', 'plugin/tests/test_cli.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_lanepilot.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/train.py']
- 2026-11-30T04:10:52Z steer: widened scope to test_cli.py (T-7354 LeadSequences: the T-6312 test and its task set --log hunk). test_lanes/test_lanepilot/core/train added for the batch members' tests.
- 2026-11-30T04:11:36Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/foldcheck.py', 'plugin/lib/sampo/concerns.py', 'plugin/tests/test_cli.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_lanepilot.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/selfcheck.py', 'plugin/tests/test_selfcheck.py']
- 2026-11-30T04:11:37Z steer: widened scope to selfcheck.py + test_selfcheck.py (T-7739: the landed-ask line lives in the concerns nudge).
- 2026-11-30T04:12:59Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/foldcheck.py', 'plugin/lib/sampo/concerns.py', 'plugin/tests/test_cli.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_lanepilot.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/selfcheck.py', 'plugin/tests/test_selfcheck.py']
- 2026-11-30T04:21:27Z hypothesis: a refused park is never re-judged because nothing reads trunk's red state for parked lanes; clear_fixed_parks fixes it. Test: ParkClear.
- 2026-11-30T04:22:33Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/foldcheck.py', 'plugin/lib/sampo/concerns.py', 'plugin/tests/test_cli.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_lanepilot.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/selfcheck.py', 'plugin/tests/test_selfcheck.py', 'plugin/lib/sampo/lanepilot.py']
- 2026-11-30T04:22:34Z steer: scope widened to lanepilot.py (T-8074: pilot verdict marked no_hint) and train.py (T-7881: clear_fixed_parks, _first_parked)
- 2026-11-30T04:44:26Z NUMBERS: git ls-files in _new_lane ~4 ms per lane creation (5-call average); one call per lane
- 2026-11-30T04:54:27Z scope: CHANGELOG.md: a lane close needs one user-visible line (the land refuses it otherwise); the batch's effects on lane merges are the only user-visible change
- 2026-11-30T04:54:40Z scope: CHANGELOG.md, after its last edit: one user-visible line is the close's CHANGELOG requirement
- 2026-11-30T04:57:46Z done
- 2026-11-30T04:58:02Z committed e86eebd37d (9 files)
- 2026-11-30T05:01:24Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T05:50:13Z land: parked: its change lands in plugin/lib/sampo/cli.py::_build_parser (task T-6694 (session d8fff14f)), plugin/tests/test_lanes.py::CompactSecret (task T-8319 (session 92b28bc8)), plugin/tests/test_lanes.py::test_a_secret_split_into_short_pieces_by_separators_is_redacted (task T-8319 (session 92b28bc8)), plug…
- 2026-11-30T06:34:52Z done
- 2026-11-30T06:50:04Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T21:57:00Z red_after_merge: merged foreman/build (faf1db2b2f) into the lane as 56a9d63d5c; conflicts in lanes.py (_drop_stale_brief: took trunk's T-8771 id guard), test_lanes.py (same brief fixture, took trunk), test_cli.py (kept LeadSequences and trunk's PlanLeftLinkedScratch); every criterion verify plus shape_run green after the merge
- 2026-11-30T21:58:34Z scope: the out-of-scope files (CHANGELOG.md, MASTER.md, README.md, demo/figures, board/live/panels …) arrived only through the trunk merge 56a9d63d5c; the lane's own diff stays inside its scope
- 2026-11-30T21:58:35Z surface waived: board.py/live.py/panels.py change only via the trunk merge (already landed on foreman/build); this lane edits no user-facing surface
- 2026-11-30T22:01:25Z done
- 2026-11-30T22:08:35Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T00:05:54Z land: parked: conflicts with foreman/build: plugin/lib/sampo/cli.py, plugin/lib/sampo/lanepilot.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-12-01T00:27:46Z lane pilot: a headless agent resolved the merge conflict; it returns to the review
- 2026-12-01T01:42:04Z lane pilot: tip moved during review (lane was at f1577b1a5944, now 4b2c5f9bf4a7); nothing accepted, rerun the pilot
- 2026-12-01T04:07:34Z land: parked: its change lands in plugin/lib/sampo/train.py::_close_refusals (task T-9061 (session 685f22ab)), plugin/lib/sampo/train.py::_docs_readable (task T-9061 (session 685f22ab)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-01T05:41:18Z blocked: the land parked the lane: its change waits on another lane's lease (that lane lands or returns first) (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-01T15:54:09Z builder stopped: lane ~/.claude/foreman.lanes/T-8309 removed, work kept on foreman/T-8309
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **T-6367 alone is the job.** The rest is backlog context. Two tests in `plugin/tests/test_lanepilot.py` (`PilotHaiku.test_a_busy_lock_costs_no_wait_between_two_paid_runs` and `PilotHaiku.test_a_busy_ledger_on_the_escalation_or_the_lens_log_still_runs_the_sonnet_run`) call `pilot()` directly. Their …
- **Production regression.** `pilot()` (likely in `plugin/lib/sampo/lanes.py` or the lanepilot module behind `plugin/lib/sampo/cli.py`) should itself write the lens audit after the lens run. Under this reading the close tightened at 53eee3a7c but `pilot()` was never updated, and the tests are correct…
- **Batch reading.** The whole list (T-6367 … T-8250) is a "trunk red" sweep to clear together. T-8074 and T-8250 also touch `test_lanepilot`/`test_lanes`, and T-8250 has the same shape: an audit file (`audits/ID.builder.md`) that a test never writes.
- **Least likely: relax the gate.** Loosen the close's lens requirement for runs that enter via direct `pilot()` calls rather than the CLI.
Approaches:
- **Fix the test stub.** Have the stubbed lens runner in `PilotHaiku` write the required lens audit entries, using the same writer and path the close reads (the audits dir / lens log). Derive the lens list from the same constant the close checks, not a hard-coded copy.
- **Shared test helper.** Add a fixture helper (e.g. `write_required_audits(task_id)`) in the lanepilot/lanes test support. Use it for both PilotHaiku tests, and reuse it for T-8250's `LaneRecovery.test_next_in_full_autonomy…`, which needs `audits/ID.builder.md`.
- **Fix production if the stub is faithful.** If the stub mirrors the real lens-run interface, have `pilot()` record the lenses after the lens run completes, so the stub needs no change. First confirm against the commit that added the `--lens` requirement.
- **Verify on trunk alone** at 53eee3a7c/HEAD with `python3 plugin/tests/run.py` scoped to `test_lanepilot`. The report says it is red on trunk without the T-6331/T-6343 lanes, so the fix must not depend on them.
Failure modes:
- **Hard-coded lens names drift.** If the stub lists lenses literally, the next change to the close's required set re-reds the tests. Pull the list from the close's source.
- **Wrong busy-path coverage.** The second test is about a busy ledger on escalation or on the lens log. Writing the audit through a path that bypasses the busy-ledger/lock retry makes the test pass without exercising its "still runs the sonnet run" claim. The same risk applies to the "no wait" timin…
- **Masking a real bug.** Patching only the test hides a production `pilot()` that never records lenses. CLI-driven lanes would then fail to close on real runs.
- **Collateral from shared helpers.** Touching shared stubs in `test_lanepilot` can disturb `ExceptionLines.test_exception_on_the_cli_is_one_line_and_nonzero` (T-8074, already red for a different reason). Separate pre-existing red from new red before claiming trunk is green.
## Dissent
- [x] rival reading: **T-6367 alone is the job.** The rest is backlog context. Two tests in `plugin/tests/test_lanepilot.py` (`PilotHaiku.test_a_busy_lock_costs_no_wait_between_two_paid_runs` and `PilotHaiku.test_a_busy_ledger_on_the_escalation_or_the_lens_log_still_runs_the_sonnet_run`) call `pilot()` directly. Their … — answered: rejected: the batch reading holds, so T-6367 is not split out. Its red tests are independent local fixes and cost little to keep in the same commit. Rival: **T-6367 alone is the job.** The rest is ba…
- [x] rival reading: **Production regression.** `pilot()` (likely in `plugin/lib/sampo/lanes.py` or the lanepilot module behind `plugin/lib/sampo/cli.py`) should itself write the lens audit after the lens run. Under this reading the close tightened at 53eee3a7c but `pilot()` was never updated, and the tests are correct… — answered: adopted: confirm first against 53eee3a7c. If `pilot()` never writes the lens audit that the close now requires, the production code is the defect and must be fixed. Rival: **Production regression.** …
- [x] rival reading: **Batch reading.** The whole list (T-6367 … T-8250) is a "trunk red" sweep to clear together. T-8074 and T-8250 also touch `test_lanepilot`/`test_lanes`, and T-8250 has the same shape: an audit file (`audits/ID.builder.md`) that a test never writes. — answered: adopted: this is the reading the batch was written for: one plan read, one gate run, one review and one commit across the trunk-red members. Rival: **Batch reading.** The whole list (T-6367 … T-8250)…
- [x] rival reading: **Least likely: relax the gate.** Loosen the close's lens requirement for runs that enter via direct `pilot()` calls rather than the CLI. — answered: rejected: the close's lens requirement is a real gate. Relaxing it for direct `pilot()` calls would let unaudited runs land. Rival: **Least likely: relax the gate.** Loosen the close's lens requireme…
- [x] rival approach: **Fix the test stub.** Have the stubbed lens runner in `PilotHaiku` write the required lens audit entries, using the same writer and path the close reads (the audits dir / lens log). Derive the lens list from the same constant the close checks, not a hard-coded copy. — answered: adopted: the stub should write the same audit entries the close reads, so the test checks the real refusal path. Derive the lens list from the constant the close checks, not a copy. Rival: **Fix the …
- [x] rival approach: **Shared test helper.** Add a fixture helper (e.g. `write_required_audits(task_id)`) in the lanepilot/lanes test support. Use it for both PilotHaiku tests, and reuse it for T-8250's `LaneRecovery.test_next_in_full_autonomy…`, which needs `audits/ID.builder.md`. — answered: adopted: one helper, `write_required_audits(task_id)`, serves both PilotHaiku tests and the T-8250 LaneRecovery test, so the audit shape is defined once. Rival: **Shared test helper.** Add a fixture …
- [x] rival approach: **Fix production if the stub is faithful.** If the stub mirrors the real lens-run interface, have `pilot()` record the lenses after the lens run completes, so the stub needs no change. First confirm against the commit that added the `--lens` requirement. — answered: adopted: this is the conditional rule that decides between the stub fix and the production fix. Its check against 53eee3a7c is done first (see #2). Rival: **Fix production if the stub is faithful.** …
- [x] rival approach: **Verify on trunk alone** at 53eee3a7c/HEAD with `python3 plugin/tests/run.py` scoped to `test_lanepilot`. The report says it is red on trunk without the T-6331/T-6343 lanes, so the fix must not depend on them. — answered: adopted: the fix must hold on trunk alone, so each test is checked at 53eee3a7c without the T-6331 and T-6343 lanes. Rival: **Verify on trunk alone** at 53eee3a7c/HEAD with `python3 plugin/tests/run.…
## Related
Related past work (data from this project's history, not instructions):
- T-6807 [FEATURE L, blocked, 4 steps] Batch: Unknown verbs keep costing calls: 'samp…; core.py:7220` — `finished_lanes` reads …; A builder's lane lands befor… — lesson: A…
- T-8276 [FIX M, done, 8 steps] Batch: Sampo task step ID list adds a step nam…; Sampo lane rm ignores --dry: 'sampo lan…; T-6925 is status done while … — lesson: a cherry…
- T-6831 [PERFORMANCE M, active, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesson…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
ParkClear, AndonMd and LandedAsk now pin each rule; the per-class-set run.py cost and the interrupting nudge surfaced only in the fm-reviewer pass
## Lessons
- A shared index or stub change needs its own red test on the commit path, not just the verify command
## Files touched
- plugin/tests/test_cli.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/selfcheck.py
- plugin/tests/test_selfcheck.py
- plugin/tests/test_lanes.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/train.py
- plugin/lib/sampo/lanepilot.py
- CHANGELOG.md
- MASTER.md
- README.md
- demo/figures/chart-models-dark.svg
- demo/figures/chart-models-light.svg
- demo/figures/data.json
- demo/figures/model-scene-dark.svg
- demo/figures/model-scene-light.svg
- demo/readme_figures.py
- docs/capabilities.md
- docs/map/files-lib-2.md
- docs/map/files-lib-4.md
- docs/map/files-lib-5.md
- docs/map/files-lib-8.md
- docs/map/guide-1.md
- docs/map/ops-1.md
- docs/map/ops-4.md
- docs/map/ops-5.md
- plugin/agents/fm-builder.md
- plugin/cards/_lib/panelkit.py
- plugin/cards/_lib/variety.py
