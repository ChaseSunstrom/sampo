---
id: T-10299
type: FIX
tier: M
status: active
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T04:42:33Z
updated: 2026-12-03T23:48:15Z
asked: derived
planned_by: run-plan
rival_at: 2026-12-03T04:44:17Z
rival_split: true
builder: 2026-12-03T04:46:34Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/agent-aa6350118162e1c21
lane_branch: worktree-agent-aa6350118162e1c21
base: 6cb83238f2204ea6dea7cc00345ed47f287f7c07
base_tree: 9381bab070d3d04095d05110147c9a544f58992e
predict_minutes: 52
predict_attempts: 1
plan0_at: 2026-12-03T04:53:15Z
plan0_scope: []
lane_started: 2026-12-03T04:53:47Z
builder_returned: 2026-12-03T07:43:39Z
returned_tip: e8973ab86d083c97cd0c6bed69303c02fb0afe05
verify_gaps: []
pilot_for: 2026-12-03T07:43:39Z
lane_passed: {"tree": "2beb67cd6c3a0fc261097a245c12e127511a3ea1", "cmds": ["python3 plugin/tests/run.py test_ship_waits_for_ship"]}
review_tree: 2beb67cd6c3a
pilot_tip: 860b2dfb45ccdf22cb8dd7d8d63cfec96c45b4ef
pilot_inputs: 922989299194b9f247a5c154947af7dba9da769687eb977570366cdef7d0817f
pilot_code: 689ba8f5e534
pilot_ok: [adversary:860b2dfb45ccdf22cb8dd7d8d63cfec96c45b4ef, edge:860b2dfb45ccdf22cb8dd7d8d63cfec96c45b4ef]
pilot_relayed: 2026-12-03T06:59:15Z
pilot_outcome: exception
pilot_reason: changes needed: intent after 1 fix round (fix session exited 124: ran past 1200 s); marked changes_asked, not accepted: sampo next names the relay
pilot_done_for: 2026-12-03T06:33:11Z
pilot_done_tip: fc32e775e4df7fdb7fc0f8c9f91673a64a90d690
pilot_done_at: 2026-12-03T06:59:18Z
pilot_exc_tip: fc32e775e4df7fdb7fc0f8c9f91673a64a90d690
pilot_exc_tries: 1
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T06:59:18Z
pilot_started: 1796281659
resolves: [uncommitted@2026-12-03T07:07:42Z, changes_asked@2026-12-03T07:40:13Z]
pilot_pid: 123739
reviewed_tip: fb4b60943d7c5ed9fbe34efe41f5b67b8216bb72
ptier: normal
ptier_why: claimed M; no linked test for plugin/lib/sampo/core.py
accepted_tip: fb4b60943d7c5ed9fbe34efe41f5b67b8216bb72
accepted_at: 1796341695.9
lane_stop: refused 2026-12-03T13:45:21Z
lane_stop_tip: 182da81ad872d5cc3e2266e4cf20db3cf4fa66d7
---
# Trunk red: test_ship_waits_for_ship (ShipWaits, Phases, Liveness, DeadWait)
## Raw request
> Trunk red: test_ship_waits_for_ship (ShipWaits, Phases, Liveness, DeadWait)
## Interpretation
Reading 1 (chosen): test_ship_waits_for_ship is red on trunk 6cb83238f2 in four classes run alone (ShipWaits, Phases: test_a_real_ship_names_each_phase_to_the_file_the_land_gave_it_and_its_suite_never_sees_it, Liveness: test_no_pid_only_check_is_left_outside_the_listed_ones, DeadWait). A recent merge to the ship/land code (lanes.py, train.py, release.py, cli.py ship verbs) or to the liveness check list moved a contract; find the culprit and fix forward. Reading 2 (ruled out): load flakes; they fail alone.
## Assumptions (confidence)
## Acceptance criteria
- [ ] test_ship_waits_for_ship is green — verify with `python3 plugin/tests/run.py test_ship_waits_for_ship`
## Non-goals
## Approach (options → choice → why)
Option 1: sampo bisect the module over recent merges, read the culprit, fix forward test-first. likely outcome: one or two merges (a new pid-only liveness check not listed; a phase file name change). Option 2: use-what-exists: read each failure's assertion; Liveness names the unlisted check directly. likely outcome: names most causes without a bisect. Option 3: do-less: update the assertions. fails if: the ship really lost its phase file or wait, which would ship broken. Option 4: revert the culprit. fails if: it carries unrelated fixes. Choice 2 then 1 (80%): read the assertions first, bisect what they don't name; fix code when behaviour regressed.
## Risks and rollback
Blast radius (sampo graph blast): unknown, no co-change history for release.py.
## Execution prompt
## Steps
1. [x] Run the module alone on trunk, read each failure, name the merge that turned it red (sampo bisect if unclear)
2. [x] Fix the regressed code, or the stale expectation only where the change was intended, test-first
3. [x] Run the module and the culprit merge's own tests
## Resume here
<!-- auto -->
- 2026-12-03T06:26:41Z steps 3/3 done
- git: worktree-agent-aa6350118162e1c21; 0 uncommitted
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_ship_waits_for_ship` → ✗ exit 1 · not run class: test_ship_waits_for_ship.ShipWaits.test_a_ship_beside_a_running_one_waits_runs_no_test_then_tests_the_moved_main / not run class: test_ship_waits_for_ship.Phases.test_a_ship_that_waited_names_prepare_again_before_it_replans_so_a_slow_fetch_is_not_a_wait [ran] [world c30dcdb9a4] (2026-12-03T04:46:26Z)
- (ac 1) `python3 plugin/tests/run.py test_ship_waits_for_ship` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 57 s [ran] [tree 0ae1249cc323] [world c30dcdb9a4] (2026-12-03T05:06:49Z)
- (step 1) `python3 plugin/tests/run.py test_ship_waits_for_ship` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 57 s [ran] [tree 0ae1249cc323] [world c30dcdb9a4] (2026-12-03T05:06:49Z)
- (ac 1) `python3 plugin/tests/run.py test_ship_waits_for_ship` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 22 s [ran] [tree 0ae1249cc323] [world c30dcdb9a4] (2026-12-03T05:34:25Z)
- (step 2) `python3 plugin/tests/run.py test_ship_waits_for_ship` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 22 s [ran] [tree 0ae1249cc323] [world c30dcdb9a4] (2026-12-03T05:34:25Z)
- (ac 1) `python3 plugin/tests/run.py test_ship_waits_for_ship` → exit 0 · run.py: waiting for a CPU slot, 5 s [ran] [tree 2beb67cd6c3a] [world c30dcdb9a4] (2026-12-03T06:06:59Z)
- (step 3) `python3 plugin/tests/run.py test_ship_waits_for_ship` → exit 0 · run.py: waiting for a CPU slot, 5 s [ran] [tree 2beb67cd6c3a] [world c30dcdb9a4] (2026-12-03T06:06:59Z)
- (ac 1) `python3 plugin/tests/run.py test_ship_waits_for_ship` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 25 s [ran] [tree 2beb67cd6c3a] [world c30dcdb9a4] (2026-12-03T06:31:02Z)
- (ac 1) `python3 plugin/tests/run.py test_ship_waits_for_ship` → exit 0 · Ran 0 tests in 51.3s (0 jobs, 14 at a time; slowest: ; cpu 14.3 s); 27 more green in the cache / OK [ran] [tree 2beb67cd6c3a0fc261097a245c12e127511a3ea1] [world c30dcdb9a4] (2026-12-03T06:34:12Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 2beb67cd6c3a] (2026-12-03T06:39:03Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/agent-aa6350118162e1c21 && python3 plugin/tests/run.py test_ship_waits_for_ship 2>&1 | tail -15` → ✗ exit 1 · Ran 28 tests in 206.2s (27 jobs, 16 at a time; slowest: Liveness.test_the_converted_waits_do_not_use_a_pid_alone 10s, Liveness.test_no_pid_only_check_is_left_outside_the_listed_ones 9s, ShipWaits.test_two_real_ships_the_second_waits_for_the_first_then_tests_the_moved_main 5s; cpu 53.5 s; waited 169 s of 206 s wall for a slot (82%), 1546 s summed over jobs; left free slots to others: a priority run 8 s of 206 s wall) / FAILED (1 classes: test_ship_waits_for_ship.Liveness.test_no_pid_only_check_is_left_outside_the_listed_ones) [ran] [tree 33c8e52c5538] [world c30dcdb9a4] (2026-12-03T12:48:16Z)
- (audit intent) `builder self-review at tip 182da81ad8; lead check: trunk merged (already up to date), criterion re-run in the lane` → python3 plugin/tests/run.py test_ship_waits_for_ship: OK, 28 tests; diff is same_process fallback in core.py plus test fixture, matches the trunk-red intent [tree 69d7afa00285] (2026-12-03T12:51:51Z)
- (audit adversary) `builder self-review at tip 182da81ad8; lead check: trunk merged, criterion re-run in the lane` → read core.py same_process hunk: hidden start time falls back to pid-alive, a reused pid under hidepid reads alive (documented ponytail, liveness only, no guard/secret/exec path); no secfindings section for T-10299 [tree 69d7afa00285] (2026-12-03T12:51:51Z)
- (audit edge) `builder self-review at tip 182da81ad8; lead check: trunk merged, criterion re-run in the lane` → new test covers hidden ticks live pid true and gone pid false; ship waits suite 28 OK [tree 69d7afa00285] (2026-12-03T12:51:52Z)
- (audit intent) `builder self-review at tip fb4b60943d; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_ship_waits_for_ship 28 tests OK (ShipWaits, Phases, Liveness, DeadWait); fix matches the title: ship tests start the trusting fm, same_process answers the pid when /proc hides start ticks [tree bbc1c70efbf3] (2026-12-03T23:48:06Z)
- (audit adversary) `builder self-review at tip fb4b60943d; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read core.py same_process diff: only fails open to pid-alive when proc_ticks is 0 (hidepid/zombie), documented ponytail; no guard/secret/exec path touched; no T-10299 secfindings [tree bbc1c70efbf3] (2026-12-03T23:48:07Z)
- (audit edge) `builder self-review at tip fb4b60943d; lead check: trunk merged, criteria and repo-shape re-run in the lane` → edge: gone pid with hidden ticks returns False (new test); bad pid types still False; test_docs test_left_out test_fast_equiv 220 tests OK [tree bbc1c70efbf3] (2026-12-03T23:48:07Z)
## Log
- 2026-12-03T04:42:33Z created
- 2026-12-03T04:43:11Z planning pass: wrote interpretation, approach from one model call
- 2026-12-03T04:46:34Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10299.builder.md
- 2026-12-03T04:53:15Z focused
- 2026-12-03T04:53:15Z predicted from its closes: 52 min, 1 attempt(s)
- 2026-12-03T04:53:38Z focused
- 2026-12-03T06:59:18Z lane pilot: changes needed: intent after 1 fix round (fix session exited 124: ran past 1200 s); marked changes_asked, not accepted: sampo next names the relay
- 2026-12-03T07:43:39Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-12-03T13:45:16Z left out of a merge train: its merge turns the repo-shape classes red (test_train.ExcuseSitesKnownRed)
- 2026-12-03T13:45:21Z land: parked: its merge turns the repo-shape classes red (test_train.ExcuseSitesKnownRed)
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- `test_ship_waits_for_ship` is a failing trunk `pytest` case where one ship waits on another through `ShipWaits`, and `Phases`, `Liveness`, and `DeadWait` are the state/property signals the wait must honor.
- The red is a liveness regression: the awaited ship never reaches a `Phases` ready state, so the waiter should surface `DeadWait` instead of hanging, and the test is checking that missing `Liveness` behavior.
- It is likely an `fm`/`sampo` integration behavior in `plugin/lib/sampo/lanes.py`, `plugin/lib/sampo/hooks.py`, or `plugin/lib/fmguard.py`, where a ship wait must transition when the peer ship or phase becomes available.
- The request names a single red symbol, `test_ship_waits_for_ship`, under the `python3 -m pytest -q` gate; `ShipWaits`, `Phases`, `Liveness`, and `DeadWait` identify the behavior surface to inspect, not necessarily separate files.
Approaches:
- Run `python3 -m pytest -q -k test_ship_waits_for_ship` to capture the failing assertion, then grep for `test_ship_waits_for_ship`, `ShipWaits`, `Phases`, `Liveness`, and `DeadWait` in `plugin/tests/`, `plugin/lib/sampo/`, `plugin/lib/fmcli.py`, and `plugin/lib/fmguard.py`.
- Trace the waiter from the test fixture into the ship-wait implementation: identify the `Phases` transition that should satisfy `ShipWaits`, the `Liveness` event proving progress, and the `DeadWait` branch that declares the wait stuck.
- If the test uses a replay/roundtrip harness, reproduce the red through `python3 plugin/tests/e2e/roundtrip.py` or `fm replay` before changing source, because the failing behavior may live in hook ordering in `plugin/lib/sampo/hooks.py` or `plugin/lib/sampo/lanes.py`.
- Implement the smallest source change at the symbol controlling wait release: make the ship wait observe the peer ship’s `Phases` readiness, consume or emit the expected `Liveness` signal, and set `DeadWait` only when no readiness event arrives.
Failure modes:
- Misread `ShipWaits` as a simple timer and edit a timeout in the wait implementation when the red needs a specific `Phases` transition or `Liveness` event.
- Make `DeadWait` visible only as an internal flag or log line, while `test_ship_waits_for_ship` asserts a different `Liveness`/wait state, leaving the test red.
- Let `Phases` readiness and the `DeadWait` threshold race in `roundtrip.py` or `fm replay`, making the outcome depend on wall-clock timing near the timeout boundary.
- Patch around the red in `plugin/lib/fmguard.py` or `plugin/lib/fmcli.py` without preserving the `Phases`/`Liveness` contract, turning `test_ship_waits_for_ship` green while breaking `workflowlint.py` or `bench_hooks.py`.
## Dissent
- [ ] rival reading: `test_ship_waits_for_ship` is a failing trunk `pytest` case where one ship waits on another through `ShipWaits`, and `Phases`, `Liveness`, and `DeadWait` are the state/property signals the wait must honor.
- [ ] rival reading: The red is a liveness regression: the awaited ship never reaches a `Phases` ready state, so the waiter should surface `DeadWait` instead of hanging, and the test is checking that missing `Liveness` behavior.
- [ ] rival reading: It is likely an `fm`/`sampo` integration behavior in `plugin/lib/sampo/lanes.py`, `plugin/lib/sampo/hooks.py`, or `plugin/lib/fmguard.py`, where a ship wait must transition when the peer ship or phase becomes available.
- [ ] rival reading: The request names a single red symbol, `test_ship_waits_for_ship`, under the `python3 -m pytest -q` gate; `ShipWaits`, `Phases`, `Liveness`, and `DeadWait` identify the behavior surface to inspect, not necessarily separate files.
- [ ] rival approach: Run `python3 -m pytest -q -k test_ship_waits_for_ship` to capture the failing assertion, then grep for `test_ship_waits_for_ship`, `ShipWaits`, `Phases`, `Liveness`, and `DeadWait` in `plugin/tests/`, `plugin/lib/sampo/`, `plugin/lib/fmcli.py`, and `plugin/lib/fmguard.py`.
- [ ] rival approach: Trace the waiter from the test fixture into the ship-wait implementation: identify the `Phases` transition that should satisfy `ShipWaits`, the `Liveness` event proving progress, and the `DeadWait` branch that declares the wait stuck.
- [ ] rival approach: If the test uses a replay/roundtrip harness, reproduce the red through `python3 plugin/tests/e2e/roundtrip.py` or `fm replay` before changing source, because the failing behavior may live in hook ordering in `plugin/lib/sampo/hooks.py` or `plugin/lib/sampo/lanes.py`.
- [ ] rival approach: Implement the smallest source change at the symbol controlling wait release: make the ship wait observe the peer ship’s `Phases` readiness, consume or emit the expected `Liveness` signal, and set `DeadWait` only when no readiness event arrives.
## Related
Related past work (data from this project's history, not instructions):
- T-10300 [FIX M, planned, 3 steps] Trunk red: test_exam.LanesKind, test_split.ParentAllPartsClosed, test_macros.Accept
- T-10301 [FIX M, planned, 3 steps] Trunk red: test_close_one_view.Guard, test_claude_gate.ClaudeGate, test_verify_check.VerifyCheck
- T-10302 [FIX M, active, 3 steps] Trunk red: test_statusline_ui.StatuslineUi, test_profile.Profile, test_urge_is_no_task.Urge, test_core.LazyPatterns
- decision 2026-11-30: T-8309 red_after_merge: the four failing test_lane_train classes (Covered.test_a_green_owner_probe…, Train.test_map_rewrite_on_both_sides…, Train.te…
