---
id: T-7502
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: followup
created: 2026-11-27T23:01:26Z
updated: 2026-11-29T14:40:05Z
asked: derived
rival_at: 2026-11-28T10:36:48Z
rival_split: true
builder_model: haiku
base: 1ae5ee9fa44122a67d93157c084b70c147a81489
base_tree: 1a93bd215ca845a98aa9f8b577d60dc203b0637c
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-28T10:46:09Z
plan0_scope: []
pilot_for: tip:392b0931f4a82d2d1a96553544ef568fda5a8234
review_tree: ef5c1f14be40
reviewed_tip: 392b0931f4a82d2d1a96553544ef568fda5a8234
ptier: normal
ptier_why: claimed M; 188 changed lines; no linked test for plugin/lib/sampo/release.py, plugin/lib/sampo/train.py
accepted_tip: 392b0931f4a82d2d1a96553544ef568fda5a8234
accepted_at: 1795917570.6
pilot_reason: settled: its MEDIUM and LOW findings are deferred to a follow-up, no review run
pilot_done_at: 2026-11-29T01:59:31Z
lane_stop: merged 2026-11-29T03:17:53Z
lane_stop_tip: 0c45d0e506405b0984e30e1b5750c4ef97434a31
run_kept: ~/.claude/foreman/.claude/worktrees/agent-aece8cb738ad066b4
resume_why: the land parked the lane: red_after_merge
recoveries: [run_unfinished@2026-11-28T11:25:27Z]
pilot_exc_tip: 392b0931f4a82d2d1a96553544ef568fda5a8234
pilot_exc_tries: 1
recover_swept: 392b0931f4a82d2d1a96553544ef568fda5a8234
pilot_tip: 392b0931f4a82d2d1a96553544ef568fda5a8234
pilot_inputs: 6866eaf2141e14ec299ce67e507441243207ec2773b523265fec30e4d43124c3
pilot_code: fe9c43a1675c
pilot_ok: [adversary:392b0931f4a82d2d1a96553544ef568fda5a8234, edge:392b0931f4a82d2d1a96553544ef568fda5a8234]
changes_asked: lane-pilot
changes_asked_at: 2026-11-29T00:17:44Z
changes_asked_tree: ef5c1f14be40
pilot_exc_code: fe9c43a1675c
pilot_exc_at: 2026-11-29T00:20:53Z
inferred_deps: [T-6831]
inferred_why: T-6831: named in its request
deferred_to: T-7813
deferred_tree: ef5c1f14be40
pilot_done_for: tip:392b0931f4a82d2d1a96553544ef568fda5a8234
pilot_done_tip: 392b0931f4a82d2d1a96553544ef568fda5a8234
pilot_outcome: accepted
verified: strong
unproven: [meaning]
---
# Ship fail-fast on a red trunk: run the last red ship's classes first, refuse in minutes instead of a 55-min full suite
## Raw request
> a ship's wait for a landed fix: skip the recorded-red rerun until a commit since the red touches the class's test file or its baseline task (T-6196's clause, deferred by T-6831)
> (a follow-up captured on T-6831)
## Interpretation
Reading 1 (chosen): a ship on a red trunk learns it is still red in minutes: the classes the previous red ship (or the open baseline task) named run first; when their input digests are unchanged (run.py known_red) it refuses with no run at all; still red after running them, it refuses without the full suite; all green, the full suite runs as today. Reading 2 (ruled out): stop shipping while trunk is red: a ship is how a fix proves trunk green. Evidence 2026-11-28: more than 22 red ships since 11-27, each ship_test 2668-3353 s, every one refused baseline still red, and the land starts the next at once.
## Assumptions (confidence)
## Acceptance criteria
- [x] a ship after a red ship whose red classes' input digests are unchanged refuses before the suite, names the classes and runs no test — verify with `python3 plugin/tests/run.py test_ship_failfast`
- [x] a ship whose prior red classes' inputs changed runs those classes first: still red refuses without the full suite; all green runs the full suite as before — verify with `python3 plugin/tests/run.py test_ship_failfast`
- [x] a green trunk ships as today and the existing ship tests hold — verify with `python3 plugin/tests/run.py test_ship test_ship_refusal_names test_land_ship test_ship_waits_for_ship`
## Non-goals
## Approach (options → choice → why)
1) a run.py fail-fast flag on the whole suite. Likely outcome: the red class may be scheduled late, so a red ship still costs most of 55 min. 2) use what exists: before release _phase(suite), read the last red ship_done's class list (uncapped) or the open baseline task's classes and ask run.py known_red whether their input digests moved; unchanged, refuse at once; changed, run those classes alone first: red refuses, green goes on to the full suite. Likely outcome: a red ship refuses in seconds (unchanged) or minutes (changed) and a green trunk ships as today; fails if: the ledger red list is capped at 20, so it must read the uncapped list or the baseline task. 3) do less: only the digest skip, with no red-first run. Fails if: a fix that touches a red class without fixing it still costs a full 55 min suite. Choice 2 (80%): it reuses known_red and the ledger, takes minutes in both red cases, and changes nothing for a green trunk.
## Risks and rollback
Blast radius (sampo graph blast): unknown, no co-change history for release.py.
## Execution prompt
## Steps
1. [x] failing tests in plugin/tests/test_ship_failfast.py, red on the start tree
2. [x] release.py: a red-first gate before _phase(args, suite) from the ledger's last red ship_done (uncapped class list) or the open baseline task, using run.py known_red digests
3. [x] refusal text names the classes, whether their inputs moved, and the rerun command; ledger event ship_failfast with seconds
4. [x] run the ship test classes and sampo check --affected
## Resume here
## Docs impact
none: the lane's commits change no docs file (drafted by the land)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_ship_failfast` → ✗ exit 1 · run.py: no test matches test_ship_failfast [ran] [world c30dcdb9a4] (2026-11-28T10:34:32Z)
- (ac 2) `python3 plugin/tests/run.py test_ship_failfast` → ✗ exit 1 · run.py: no test matches test_ship_failfast [ran] [world c30dcdb9a4] (2026-11-28T10:34:32Z)
- (ac 3) `python3 plugin/tests/run.py test_ship test_ship_refusal_names test_land_ship test_ship_waits_for_ship` → ✗ exit 1 · Ran 224 tests in 75.6s (186 jobs, 16 at a time; slowest: Sha 32s, Behind.test_behind_a_train_lands_while_the_previous_ships_push_is_held_and_trains_cost_one_more_ship 19s, Land 18s; cpu 219.1 s; waited 42 s of 76 s wall for a slot (56%), 297 s summed over jobs) / FAILED (2 classes: test_ship_waits_for_ship.Liveness.test_no_pid_only_check_is_left_outside_the_listed_ones, test_ship.Ship.test_a_saved_ship_test_with_a_hash_comment_is_judged_as_shipped) [ran] [world c30dcdb9a4] (2026-11-28T10:34:32Z)
- (ac 1) `python3 plugin/tests/run.py test_ship_failfast` → ✗ exit 1 · run.py: no test matches test_ship_failfast [ran] [world c30dcdb9a4] (2026-11-28T10:42:41Z)
- (ac 2) `python3 plugin/tests/run.py test_ship_failfast` → ✗ exit 1 · run.py: no test matches test_ship_failfast [ran] [world c30dcdb9a4] (2026-11-28T10:42:41Z)
- (ac 3) `python3 plugin/tests/run.py test_ship test_ship_refusal_names test_land_ship test_ship_waits_for_ship` → ✗ exit 1 · Ran 87 tests in 93.0s (18 jobs, 16 at a time; slowest: Ship 78s, Land 15s, Liveness.test_the_converted_waits_do_not_use_a_pid_alone 7s; cpu 94.2 s); 137 more green in the cache / FAILED (2 classes: test_ship_waits_for_ship.Liveness.test_no_pid_only_check_is_left_outside_the_listed_ones, test_ship.Ship) [ran] [world c30dcdb9a4] (2026-11-28T10:42:41Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree afdd1b1db75f] (2026-11-28T10:50:01Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree afdd1b1db75f] (2026-11-28T10:50:02Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree afdd1b1db75f] (2026-11-28T10:50:02Z)
- (step 2) `python3 plugin/tests/run.py test_ship_failfast test_run.ClosureReuse` → exit 0 · Ran 0 tests in 11.3s (0 jobs, 16 at a time; slowest: ; cpu 10.7 s); 18 more green in the cache / OK [ran] [tree ef5c1f14be40] [world c30dcdb9a4] (2026-11-28T11:39:32Z)
- (step 3) `python3 plugin/tests/run.py test_ship_failfast` → exit 0 · Ran 0 tests in 10.9s (0 jobs, 16 at a time; slowest: ; cpu 10.5 s); 7 more green in the cache / OK [ran] [tree ef5c1f14be40] [world c30dcdb9a4] (2026-11-28T11:39:53Z)
- (step 4) `python3 plugin/tests/run.py test_ship test_ship_refusal_names test_land_ship test_ship_waits_for_ship` → ✗ exit 1 · Ran 100 tests in 34.1s (98 jobs, 16 at a time; slowest: Land 11s, Liveness.test_the_converted_waits_do_not_use_a_pid_alone 6s, Liveness.test_no_pid_only_check_is_left_outside_the_listed_ones 6s; cpu 111.2 s; waited 14 s of 34 s wall for a slot (42%), 99 s summed over jobs); 135 more green in the cache / FAILED (2 classes: test_ship_waits_for_ship.Liveness.test_no_pid_only_check_is_left_outside_the_listed_ones, test_ship.Ship.test_a_saved_ship_test_with_a_hash_comment_is_judged_as_shipped) [ran] [tree ef5c1f14be40] [world c30dcdb9a4] (2026-11-28T11:40:35Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree ef5c1f14be40] (2026-11-29T00:19:36Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree ef5c1f14be40] (2026-11-29T00:19:37Z)
- (audit intent) `fm audit run (findings deferred to T-7813)` → ok [tree ef5c1f14be40] (2026-11-29T01:59:26Z)
- (step 1) `python3 plugin/tests/run.py test_ship_failfast` → exit 0 · Ran 7 tests in 19.7s (2 jobs, 16 at a time; slowest: PriorRed 0s, UncappedClasses 0s; cpu 17.9 s) / OK [ran] [tree d68129508671] [world c30dcdb9a4] (2026-11-29T07:44:54Z)
- (ac 1) `python3 plugin/tests/run.py test_ship_failfast` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T07:44:54Z [ran] [tree d68129508671] [world c30dcdb9a4] (2026-11-29T07:47:34Z)
- (ac 2) `python3 plugin/tests/run.py test_ship_failfast` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T07:44:54Z [ran] [tree d68129508671] [world c30dcdb9a4] (2026-11-29T07:47:34Z)
- (ac 3) `python3 plugin/tests/run.py test_ship test_ship_refusal_names test_land_ship test_ship_waits_for_ship` → ✗ exit 1 · Ran 224 tests in 76.1s (74 jobs, 16 at a time; slowest: Ship 58s, Sha 24s, Land 11s; cpu 177.7 s; waited 21 s of 76 s wall for a slot (27%), 136 s summed over jobs; left free slots to others: fair share 1 s of 76 s wall); 7 more green in the cache / FAILED (3 classes: test_ship_waits_for_ship.Liveness.test_no_pid_only_check_is_left_outside_the_listed_ones, test_ship.Ship, test_land_ship.ShipPhases.test_phase_the_self_gate_has_its_own_bound_and_is_named) [ran] [tree d68129508671] [world c30dcdb9a4] (2026-11-29T07:47:34Z)
- (step 4) `python3 plugin/tests/run.py test_ship test_ship_refusal_names test_land_ship test_ship_waits_for_ship` → ✗ exit 1 · Ran 224 tests in 76.1s (74 jobs, 16 at a time; slowest: Ship 58s, Sha 24s, Land 11s; cpu 177.7 s; waited 21 s of 76 s wall for a slot (27%), 136 s summed over jobs; left free slots to others: fair share 1 s of 76 s wall); 7 more green in the cache / FAILED (3 classes: test_ship_waits_for_ship.Liveness.test_no_pid_only_check_is_left_outside_the_listed_ones, test_ship.Ship, test_land_ship.ShipPhases.test_phase_the_self_gate_has_its_own_bound_and_is_named) [ran] [tree d68129508671] [world c30dcdb9a4] (2026-11-29T07:47:34Z)
- (ac 3) `python3 plugin/tests/run.py test_ship test_ship_refusal_names test_land_ship test_ship_waits_for_ship` → ✗ exit 1 · Ran 213 tests in 100.4s (157 jobs, 16 at a time; slowest: Sha 32s, Land 16s, Behind.test_behind_a_train_lands_while_the_previous_ships_push_is_held_and_trains_cost_one_more_ship 16s; cpu 216.7 s; waited 64 s of 100 s wall for a slot (63%), 663 s summed over jobs); 18 more green in the cache / FAILED (2 classes: test_ship_waits_for_ship.Liveness.test_no_pid_only_check_is_left_outside_the_listed_ones, test_ship.Ship.test_a_saved_ship_test_with_a_hash_comment_is_judged_as_shipped) [ran] [tree c7e278fcd0b8] [world c30dcdb9a4] (2026-11-29T11:57:39Z)
- (step 4) `python3 plugin/tests/run.py test_ship test_ship_refusal_names test_land_ship test_ship_waits_for_ship` → ✗ exit 1 · Ran 213 tests in 100.4s (157 jobs, 16 at a time; slowest: Sha 32s, Land 16s, Behind.test_behind_a_train_lands_while_the_previous_ships_push_is_held_and_trains_cost_one_more_ship 16s; cpu 216.7 s; waited 64 s of 100 s wall for a slot (63%), 663 s summed over jobs); 18 more green in the cache / FAILED (2 classes: test_ship_waits_for_ship.Liveness.test_no_pid_only_check_is_left_outside_the_listed_ones, test_ship.Ship.test_a_saved_ship_test_with_a_hash_comment_is_judged_as_shipped) [ran] [tree c7e278fcd0b8] [world c30dcdb9a4] (2026-11-29T11:57:39Z)
- (ac 3) `python3 plugin/tests/run.py test_ship test_ship_refusal_names test_land_ship test_ship_waits_for_ship` → ✗ exit 1 · Ran 184 tests in 80.0s (164 jobs, 16 at a time; slowest: Sha 30s, Land 13s, Behind.test_behind_a_train_lands_while_the_previous_ships_push_is_held_and_trains_cost_one_more_ship 12s; cpu 208.6 s; waited 49 s of 80 s wall for a slot (61%), 463 s summed over jobs; left free slots to others: fair share 9 s of 80 s wall); 47 more green in the cache / FAILED (2 classes: test_ship_waits_for_ship.Liveness.test_no_pid_only_check_is_left_outside_the_listed_ones, test_ship.Ship.test_a_saved_ship_test_with_a_hash_comment_is_judged_as_shipped) [ran] [tree 62ea3939c548] [world c30dcdb9a4] (2026-11-29T12:41:27Z)
- (step 4) `python3 plugin/tests/run.py test_ship test_ship_refusal_names test_land_ship test_ship_waits_for_ship` → ✗ exit 1 · Ran 184 tests in 80.0s (164 jobs, 16 at a time; slowest: Sha 30s, Land 13s, Behind.test_behind_a_train_lands_while_the_previous_ships_push_is_held_and_trains_cost_one_more_ship 12s; cpu 208.6 s; waited 49 s of 80 s wall for a slot (61%), 463 s summed over jobs; left free slots to others: fair share 9 s of 80 s wall); 47 more green in the cache / FAILED (2 classes: test_ship_waits_for_ship.Liveness.test_no_pid_only_check_is_left_outside_the_listed_ones, test_ship.Ship.test_a_saved_ship_test_with_a_hash_comment_is_judged_as_shipped) [ran] [tree 62ea3939c548] [world c30dcdb9a4] (2026-11-29T12:41:27Z)
- (ac 3) `python3 plugin/tests/run.py test_ship test_ship_refusal_names test_land_ship test_ship_waits_for_ship` → exit 0 · Ran 231 tests in 77.2s (193 jobs, 16 at a time; slowest: Sha 34s, Behind.test_behind_a_train_lands_while_the_previous_ships_push_is_held_and_trains_cost_one_more_ship 17s, Land 13s; cpu 214.1 s; waited 37 s of 77 s wall for a slot (48%), 246 s summed over jobs) / OK [ran] [tree b53573d59e82] [world c30dcdb9a4] (2026-11-29T14:18:26Z)
- (step 4) `python3 plugin/tests/run.py test_ship test_ship_refusal_names test_land_ship test_ship_waits_for_ship` → exit 0 · Ran 231 tests in 77.2s (193 jobs, 16 at a time; slowest: Sha 34s, Behind.test_behind_a_train_lands_while_the_previous_ships_push_is_held_and_trains_cost_one_more_ship 17s, Land 13s; cpu 214.1 s; waited 37 s of 77 s wall for a slot (48%), 246 s summed over jobs) / OK [ran] [tree b53573d59e82] [world c30dcdb9a4] (2026-11-29T14:18:26Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 392b0931f4)` → as recorded before the merge, after lane tip 392b0931f4 [tree b53573d59e82] (2026-11-29T14:18:26Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 392b0931f4)` → as recorded before the merge, after lane tip 392b0931f4 [tree b53573d59e82] (2026-11-29T14:18:26Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 392b0931f4)` → as recorded before the merge, after lane tip 392b0931f4 [tree b53573d59e82] (2026-11-29T14:18:26Z)
## Log
- 2026-11-27T23:01:26Z created
- 2026-11-28T10:31:28Z planned from capture
- 2026-11-28T10:32:52Z set priority=urgent, approved=True
- 2026-11-28T10:42:49Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-7502.builder.md
- 2026-11-28T10:46:09Z focused
- 2026-11-28T10:46:09Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-28T10:46:25Z focused
- 2026-11-28T10:56:37Z left out of a merge train: its merge turns the repo-shape classes red (test_run.ClosureReuse)
- 2026-11-28T10:56:38Z land: parked: its merge turns the repo-shape classes red (test_run.ClosureReuse)
- 2026-11-28T11:40:55Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-28T11:41:02Z blocked: AC1 and AC2 green (test_ship_failfast); the red-first gate and the sweep fix are committed (392b0931f). AC3 stays red on two trunk reds that predate this change: test_ship.Ship.test_a_saved_ship_test_with_a_hash_comment_is_judged_as_shipped (guard, T-7680) and test_ship_waits_for_ship.Liveness (serve.py os.kill(pid,0), T-7681). Both fail on base 1a9059f61 too. Unblock when T-7680 and T-7681 land.
- 2026-11-29T00:20:53Z lane pilot: changes needed: intent after 1 fix round (the fix session made no commit (it changed nothing): T-7502 fix round 1: no edits made. I stopped because the lane has no focused task, so every write is refused.**Blocker:** The Edit and Write hooks both refuse with "no active task in lane … No open task na
- 2026-11-29T03:17:53Z merged worktree-agent-aece8cb738ad066b4 in merge train
- 2026-11-29T03:17:56Z steps settled (land): step 1 took criterion 1's run (python3 plugin/tests/run.py test_ship_failfast)
- 2026-11-29T03:18:01Z land: close refused: T-7502 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 1d4b8d1bb18b 392b0931f4 6f8a2bd5b2ed
- 2026-11-29T04:55:35Z land: close refused: T-7502 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 1d4b8d1bb18b 392b0931f4 b5917b68dbe8
- 2026-11-29T05:55:33Z land: close refused: T-7502 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 1d4b8d1bb18b 392b0931f4 f792ccb0068f
- 2026-11-29T06:38:56Z land: close refused: T-7502 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 1d4b8d1bb18b 392b0931f4 c1a435d2b696
- 2026-11-29T08:12:16Z land: close refused: T-7502 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 1da4af9f07d4 392b0931f4 1c980878cec9
- 2026-11-29T08:56:46Z land: close refused: T-7502 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 1da4af9f07d4 392b0931f4 38dc6a09e8cb
- 2026-11-29T11:57:39Z land: close refused: T-7502 not finished; failing (recorded):; ac 3: python3 plugin/tests/run.py test_ship test_ship_refusal_names test_land_ship test_ship_waits_for_ship → ✗ exit 1 · Ran 213 tests in 100.4s (157 jobs, 16 at a time; slowest: Sha 32s, Land 16s, Behind.test_behind_a_train_lands_while_the_previous_ships_push_is_held_and_trains_cost_one_more_ship 16s; cpu 216.7 s; waited 64 s of 100 s wall for a slot (63… @ c0612471d191 392b0931f4 d1ca1d619bd5
- 2026-11-29T12:41:28Z land: close refused: T-7502 not finished; failing (recorded):; ac 3: python3 plugin/tests/run.py test_ship test_ship_refusal_names test_land_ship test_ship_waits_for_ship → ✗ exit 1 · Ran 184 tests in 80.0s (164 jobs, 16 at a time; slowest: Sha 30s, Land 13s, Behind.test_behind_a_train_lands_while_the_previous_ships_push_is_held_and_trains_cost_one_more_ship 12s; cpu 208.6 s; waited 49 s of 80 s wall for a slot (61%)… @ fb93319d4ff9 392b0931f4 f6d644e291c8
- 2026-11-29T14:18:33Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-29T14:18:38Z done
- 2026-11-29T14:18:38Z land: close commit pending
- 2026-11-29T14:40:04Z committed 1409006848 (1 file)
- 2026-11-29T14:40:05Z land: close committed
- 2026-11-29T14:40:05Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aece8cb738ad066b4
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Gate the rerun (likeliest).** A ship (`plugin/lib/sampo/train.py`) is waiting on a test class recorded red, expecting a fix to land. It should not rerun that class on each poll or base advance until some commit in `red_sha..base` changes the class's test file or lands the baseline task filed for …
- **"Touches its baseline task" means the `.sampo/tasks/` record changed.** Any commit editing that task file counts, including notes or status churn. The narrower alternative is a commit that delivers the task, identified by its ID in a trailer or message. T-6196's wording decides which, so read it …
- **Skip only the rerun inside the wait.** The final gate run before landing stays unconditional, and this changes only the early probe that asks whether the red has cleared. It does not cache the red as a verdict for other ships.
- **Apply it to every consumer of a recorded red.** This would cover manual re-ship and restart as well as the waiting loop. It is the least likely, since the request names "a ship's wait".
Approaches:
- **Predicate at the rerun site.** In `train.py`, next to where the wait decides to rerun, add a "could this red have changed?" check using `git log --name-only red_sha..base`. Match the test file path, or the baseline task by the same landed-commit lookup T-6831 uses. This is the smallest change and…
- **Store the watch set with the red.** When the red is recorded, save its SHA, the resolved test file and the baseline task ID. The wait then only intersects new commits with that set. Old records lack these fields and must fall back to rerunning.
- **Event-driven wake.** Have the landing path (`train.py` or `lanes.py`) mark matching recorded reds as eligible when a commit lands. This avoids repeated git scans but misses commits that arrive outside the train, such as direct commits or fetches.
- **Advance a checked-up-to cursor.** Same predicate, but remember the last base SHA examined so each commit is scanned once. The original red SHA must stay separate, and a rerun that is still red must reset the starting point, or one old matching commit triggers reruns forever.
Failure modes:
- **The fix touches neither file.** A fix in source, a fixture, a shared helper or config leaves the ship waiting until timeout. Check that the existing wait bound in `train.py` ends in a rerun or a clear report naming what it was watching, and confirm that T-6196 accepts this miss.
- **Class-to-file resolution fails.** A class name may be defined in a helper or mixin, appear in several `plugin/tests/test_*.py` files, or have been renamed or deleted since the red. An unresolved file or a missing baseline task should fail open (rerun). With several red classes, decide explicitly …
- **Wrong commit range.** A red recorded on the ship's candidate tree or a lane commit may not be an ancestor of base. `red_sha..base` then includes unrelated history or errors, and a rebased or pruned SHA must not read as "no commits". Merge commits also list no files under plain `--name-only`, so a…
- **Bookkeeping commits trip or starve the gate.** `.sampo/tasks/` is heavily churned, so filing or claiming the baseline task after the red would count as a touch and defeat the skip. Moving the task into `.sampo/archive/` on completion changes its path, so a literal path match can miss the landing.…
## Dissent
- [ ] rival reading: **Gate the rerun (likeliest).** A ship (`plugin/lib/sampo/train.py`) is waiting on a test class recorded red, expecting a fix to land. It should not rerun that class on each poll or base advance until some commit in `red_sha..base` changes the class's test file or lands the baseline task filed for …
- [ ] rival reading: **"Touches its baseline task" means the `.sampo/tasks/` record changed.** Any commit editing that task file counts, including notes or status churn. The narrower alternative is a commit that delivers the task, identified by its ID in a trailer or message. T-6196's wording decides which, so read it …
- [ ] rival reading: **Skip only the rerun inside the wait.** The final gate run before landing stays unconditional, and this changes only the early probe that asks whether the red has cleared. It does not cache the red as a verdict for other ships.
- [ ] rival reading: **Apply it to every consumer of a recorded red.** This would cover manual re-ship and restart as well as the waiting loop. It is the least likely, since the request names "a ship's wait".
- [ ] rival approach: **Predicate at the rerun site.** In `train.py`, next to where the wait decides to rerun, add a "could this red have changed?" check using `git log --name-only red_sha..base`. Match the test file path, or the baseline task by the same landed-commit lookup T-6831 uses. This is the smallest change and…
- [ ] rival approach: **Store the watch set with the red.** When the red is recorded, save its SHA, the resolved test file and the baseline task ID. The wait then only intersects new commits with that set. Old records lack these fields and must fall back to rerunning.
- [ ] rival approach: **Event-driven wake.** Have the landing path (`train.py` or `lanes.py`) mark matching recorded reds as eligible when a commit lands. This avoids repeated git scans but misses commits that arrive outside the train, such as direct commits or fetches.
- [ ] rival approach: **Advance a checked-up-to cursor.** Same predicate, but remember the last base SHA examined so each commit is scanned once. The original red SHA must stay separate, and a rerun that is still red must reset the starting point, or one old matching commit triggers reruns forever.
## Related
Related past work (data from this project's history, not instructions):
- T-6831 [PERFORMANCE M, blocked, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesso…
- T-6707 [FIX M, active, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- T-6620 [FIX M, active, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py…
- decision 2026-11-27: [confidence: 70%] T-6196's wait for a landed fix is a follow-up: a ship reruns the recorded red classes alone (minutes) and refuses at once if still…
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
none: not given by the lane's builder (drafted by the land; no catch-it-earlier follow-up is filed)
## Lessons
- none: not given by the lane's builder (drafted by the land; its code is on trunk)
## Files touched
- plugin/tests/test_ship_failfast.py
- plugin/lib/sampo/train.py
- plugin/lib/sampo/release.py
- plugin/tests/test_run.py
- plugin/tests/test_ship_waits_for_ship.py
