---
id: T-6773
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/core.py, plugin/lib/sampo/reach.py, plugin/lib/sampo/release.py, plugin/lib/sampo/train.py, plugin/tests/test_express_ledger.py, plugin/tests/test_first_failures.py, plugin/tests/test_reach_boxes.py, plugin/tests/test_reach_land.py, plugin/tests/test_ship_affected_names.py, plugin/tests/test_ship_behind_pass.py, plugin/tests/test_train_gate_first_failure.py, plugin/tests/test_train_live.py]
depends_on: [T-4986, T-5004, T-5005, T-5007, T-5023, T-5040, T-5042, T-5046, T-5047, T-5082, T-5083, T-5084, T-5086, T-5088, T-5197, T-5200]
source: user
created: 2026-11-26T01:51:10Z
updated: 2026-11-26T01:51:10Z
asked: derived
batch: [T-5087, T-5090, T-5092, T-5096, T-5097, T-5194, T-5198, T-5201]
---
# Batch: Ship pushes only a tree every configure…; The train lands live in live mode; One reader for a run first failures…
## Raw request
> T-5087: Child c9 of T-4308 (Live at once, proved behind): Ship pushes only a tree every configured check passed
> T-5090: Child c8 of T-4308 (Live at once, proved behind): The train lands live in live mode
> T-5092: Child c1 of T-4309 (Tests cost what changed): One reader for a run first failures
> T-5096: Child c3 of T-4309 (Tests cost what changed): The ship affected stage names failing tests from its first run record
> T-5097: Child c4 of T-4309 (Tests cost what changed): The train merged-tree gate names failing tests from its first run record
> T-5194: Child ledger of T-4310 (The express lane): Land train events name their express lanes and the train start
> T-5198: Child c2 of T-4311 (Other machines within a minute): A merge tells the live sessions here within a minute
> T-5201: Child c4 of T-4311 (Other machines within a minute): A merge brings every registered box to its head
## Interpretation
Reading 1: do T-5087, T-5090, T-5092, T-5096, T-5097, T-5194, T-5198, T-5201 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6773. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5087: release._verified takes a pm_full_pass row that names every configured check, refuses one that lacks any (the ship then runs its own gate), and takes a suite-only row only when the train recorded pass covers the other checks on that tree — verify with `python3 plugin/tests/run.py test_ship_behind_pass`
- [ ] T-5090: in live mode a two-lane train of check-green lanes runs only their interaction tests, the tests both lanes reach, the front checks and the hook smoke, never a behind check, fast-forwards, records each merge with behind and reach, and marks the green ref at the tip; a test both lanes reach and trunk does not is in the front run; gated mode marks the green ref too and otherwise runs as today; a lane not check-green runs its whole affected set — verify with `python3 plugin/tests/run.py test_train_live`
- [ ] T-5092: core.first_failures reads failing tests and first exception lines from the record stamped with the run id, falls back to the output FAIL and ERROR blocks, and the ship refusal and the train probe notes read through it — verify with `python3 plugin/tests/run.py test_first_failures`
- [ ] T-5096: a ship stopped by its affected stage names up to three failing tests with their exception lines from the stage own record, as the full run refusal does — verify with `python3 plugin/tests/run.py test_ship_affected_names`
- [ ] T-5097: a red gate row on the merged tree carries firsts from its own record, and the left-out, bisection and flaky notes name each failing test with its first exception line without a run to learn them — verify with `python3 plugin/tests/run.py test_train_gate_first_failure`
- [ ] T-5194: a train that merges an express lane and an ordinary one writes a land_train event whose express lists only the express id and whose start is the train start; a train of ordinary lanes writes an empty express — verify with `python3 plugin/tests/run.py test_express_ledger`
- [ ] T-5198: a fixture train merging a hooks.json and a rules change sends one bus note to all naming /reload-plugins and the rules file to Read before its first close runs, a merge of plugin/lib alone sends none, a train in a repo that is not the Sampo checkout the plugin runs from or onto an integration branch sends none, and each train that moved the live branch writes reach_sessions with the seconds since its merge — verify with `python3 plugin/tests/run.py test_reach_land`
- [ ] T-5201: after a fixture merge a stand-in ssh on PATH pushes the head into each registered box clone as sampo-latest and runs its update --from there once per box, box_live records each status, head and seconds since the merge, an unreachable box and a refusal are recorded lines while the train still succeeds, a merge in a repo that is not the Sampo checkout pushes nowhere, and a merge during a running fan-out makes it go once more with the new head — verify with `python3 plugin/tests/run.py test_reach_boxes`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-5087: in _verified compare the row checks with the configured checks, reading the train pass through cli._cached_pass for a suite-only row  <- CURRENT
2. [ ] T-5090: in train._run read livegate.mode; in live mode narrow the suite names to the interaction union of check-green lanes plus the tests two or more lanes reach (reach(i)), and leave the behind checks out of gate and confirm
3. [ ] T-5090: train._unchecked calls livegate.own_green for its check-green rule
4. [ ] T-5090: pass behind and reach (the reach(i) set) to pm_record; after each fast-forward whose smoke passed call greenref.mark on the landed tip, in both modes
5. [ ] T-5092: once T-5046 and T-5047 have landed, add core.first_failures(root, cmd, run_id, output) beside core.run_record from release._red_tests and train._first_failures, and make both call it
6. [ ] T-5092: test a record, a cut output with no record, a subTest failing twice under one test, and a record that cannot be read
7. [ ] T-5096: stamp release._affected_first run and its one slot-cut retry with a run id, and build its refusal from core.first_failures
8. [ ] T-5097: once T-4986 has landed (it reworks train._blame and the bisection round in train._run), stamp the gate runs in land_train run1 (the merged tree, the confirm, the bisection probes) and fill each row firsts from core.first_failures, as T-5047 does for the base probe
9. [ ] T-5097: _blame and _why_red read the row firsts before the output text
10. [ ] T-5194: train.py _train_times adds express (the merged ids train.is_express names) and start (now minus wall) to the land_train event
11. [ ] T-5194: tests in plugin/tests/test_express_ledger.py
12. [ ] T-5198: failing test over a fixture land whose stand-in close records when it ran
13. [ ] T-5198: reach.tell and reach.after_merge in reach.py; one guarded call in train._run right after the fast-forward (merged_at from T-5004), and announce_skills moved from the land loop into after_merge
14. [ ] T-5201: failing tests with a fixture Sampo checkout, two box clones (one dirty) and an ssh shim on PATH that runs the remote command locally
15. [ ] T-5201: reach.push_boxes (detached through python3 -m sampo.reach, one marker per project with again, boxes in parallel, bus.remotes for the list, the box checkout from its registered fm path) and its call from reach.after_merge
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:10Z created
## Follow-ups captured
