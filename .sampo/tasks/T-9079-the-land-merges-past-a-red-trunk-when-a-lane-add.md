---
id: T-9079
type: PERFORMANCE
tier: M
status: active
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-30T21:29:01Z
updated: 2026-12-03T19:35:49Z
asked: derived
builder: 2026-12-03T18:31:40Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_9d2a4fda-4f5-81
lane_branch: worktree-wf_9d2a4fda-4f5-81
base: edfdf46c8314fb0fd09d10b4fb57d0263822e213
base_tree: e7c9c1531afd618580bcf1a82cb45749b7ac1752
predict_minutes: 35
predict_attempts: 1
plan0_at: 2026-12-03T18:45:53Z
plan0_scope: []
lane_started: 2026-12-03T18:46:09Z
reviewed_tip: b87dd035fdb9c97aa4ea50b3451041703aef8cc6
ptier: normal
ptier_why: claimed M; 6 files; 172 changed lines; no linked test for plugin/lib/sampo/big.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py
accepted_tip: b87dd035fdb9c97aa4ea50b3451041703aef8cc6
accepted_at: 1796326549.3
---
# The land merges past a red trunk when a lane adds no new red. Today one red class…
## Raw request
> PERF: the land merges past a red trunk when a lane adds no new red. Today one red class anywhere stops every merge (lanes.py _pm_check 'merges wait: the full suite is red on a landed merge'): since 13:45 on 2026-11-30, 8 lands landed 0 lanes and 54 waited behind T-3923's 16 conflict classes, which are trunk's own red, not any lane's. Compare each lane's verify failures at method level against trunk's known-red set at the lane's base; merge when the lane adds none, keep the stop for a lane that adds red, keep ship needing a green suite, and keep the urgent fixer capture for the trunk red (T-9045). Done when a fixture land with a known-red trunk and a lane that adds no red merges it, and a lane that adds a red class is still held :: python3 plugin/tests/run.py test_land_refused_active -k no_new_red
## Interpretation
Reading 1 (chosen): a landed merge's post-merge record in state red or conflict (lanes.py _pm_check, called by pm_wait at the train start, by merge(), by the stacked land and by the big land) holds every later land even when the record's blamed classes are trunk's own red and the lane being landed adds none; relax that hold per lane: a record whose every class run.py --known-red still shows red on trunk now (train._known_red) is excused for a lane whose own verify/gate failing classes are a subset of those classes (none, usually), while a lane that fails any other class is still held, and ship keeps needing a green suite. Reading 2 (ruled out): drop the hold altogether or let any red state merge, because it would land lanes that add red onto a red trunk and break the ship gate and the T-9045 trunk-red fixer capture.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a fixture land whose trunk has a conflict record with a known-red class merges a lane that adds no red, and a lane that fails another class is still held — verify with `python3 plugin/tests/run.py test_land_refused_active -k no_new_red`
- [ ] ship still needs a green suite and a record with an unknown or unreadable class (suite exit) still holds every land — verify with `python3 plugin/tests/run.py test_postmerge test_pm_reopen test_train_trunk_moved`
## Non-goals
## Approach (options → choice → why)
Option 1: add an optional lane argument to _pm_check (task id) and a helper _pm_excused(p, main, rec, lane_classes) that returns True when rec is red/conflict, rec['classes'] has no 'suite exit' entry, and train._known_red(main, classes) names every class; the lane's failing classes come from its latest verify or gate record (method level where the output names test methods: FAIL: test_x (mod.Class), else class level); the PolicyError names only the unexcused records. Callers pass the id they land (merge, stack land, big land, pm_wait at the train start passes none and only excuses records for the train, whose per-lane gate then judges each lane). likely outcome: lanes land past a known-red conflict record, a lane adding red is held, small diff in lanes.py and train.py plus the existing StackLand assertions updated. Option 2: use-what-exists: reuse the existing semantic state (a red that holds no land, T-9045) by re-marking a conflict record whose classes are all known red as semantic at verify time; likely outcome: one place changes, but it also drops the hold for lanes that do add red and loses the per-lane comparison, so the second criterion cannot pass. Option 3: do-less: raise nothing, only widen the train-start pm_wait; fails if: merge() and the stack land still call _pm_check and refuse the lane at the last step, so 0 lanes still land. Option 4: compare at the full-suite level, run the lane's whole suite against trunk's red set before each merge; fails if: a full suite is 2 to 4 hours, far past the land's wait. Choice 1 (75%): per-lane excuse inside _pm_check reuses _known_red and the lane's own verify record, costs no new runs, and keeps ship, the red revert and the trunk-red fixer unchanged.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/train.py, CHANGELOG.md, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lane_train.py; past FIXes T-6896, T-7189, T-7756, T-8419, T-8761.
## Execution prompt
## Steps
1. [x] Write failing fixture tests named no_new_red in plugin/tests/test_land_refused_active.py: a conflict record whose class run.py reports known red, a lane with no failing class lands, a lane failing a different class is refused with the merges wait line, a record with no known-red proof still holds
2. [ ] Add _pm_excused and the optional lane argument to lanes._pm_check, passed from merge(), the stacked land, the big land and the train start; keep ship (release.py) and the red auto-revert on the strict path; log one pm_excused event per excused record naming the lane and classes  <- CURRENT
3. [x] Update the StackLand assertions in plugin/tests/test_train.py for the new call shape, run test_postmerge test_pm_reopen test_train_trunk_moved test_lanes, then the gates (sampo check --affected) and close with a docs line in the land docs
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_land_refused_active -k no_new_red` → ✗ exit 1 · run.py: no test matches test_land_refused_active with -k no_new_red [ran] [world c30dcdb9a4] (2026-12-03T18:31:29Z)
- (ac 2) `python3 plugin/tests/run.py test_postmerge test_pm_reopen test_train_trunk_moved` → ✗ exit 1 · Ran 69 tests in 150.5s (54 jobs, 16 at a time; slowest: TrunkMoves 32s, AncestorExitCodes.test_every_ancestor_test_reads_its_exit_code_explicitly_or_says_why_not 10s, PmShapeFirst 6s; cpu 54.0 s; waited 125 s of 151 s wall for a slot (83%), 1421 s summed over jobs; left free slots to others: a priority run 26 s of 151 s wall); 38 more green in the cache / FAILED (1 classes: test_postmerge.PmShapeFirst) [ran] [world c30dcdb9a4] (2026-12-03T18:31:29Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_land_refused_active -k no_new_red 2>&1 | tail -25` → ✗ exit 1 · Ran 6 tests in 17.9s (1 jobs, 16 at a time; slowest: NoNewRed 4s; cpu 7.5 s) / FAILED (1 classes: test_land_refused_active.NoNewRed) [ran] [tree 518885efa33e] [world c30dcdb9a4] (2026-12-03T18:48:25Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_land_refused_active -k no_new_red 2>&1 | tail -30` → exit 0 · Ran 6 tests in 4.8s (1 jobs, 16 at a time; slowest: NoNewRed 3s; cpu 3.3 s) / OK [ran] [tree a0a477be82af] [world c30dcdb9a4] (2026-12-03T18:49:01Z)
- (step 3) `nice -n 15 python3 plugin/tests/run.py test_land_refused_active -k no_new_red 2>&1 | tail -30` → exit 0 · Ran 6 tests in 4.8s (1 jobs, 16 at a time; slowest: NoNewRed 3s; cpu 3.3 s) / OK [ran] [tree a0a477be82af] [world c30dcdb9a4] (2026-12-03T18:49:01Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_9d2a4fda-4f5-81 && nice -n 15 python3 plugin/tests/run.py test_land_refused_active -k no_new_red 2>&1 | tail -15` → exit 0 · Ran 6 tests in 6.3s (1 jobs, 16 at a time; slowest: NoNewRed 4s; cpu 3.2 s) / OK [ran] [tree 86ddad51d394] [world c30dcdb9a4] (2026-12-03T19:30:28Z)
- (step 1) `cd ~/.claude/foreman/.claude/worktrees/wf_9d2a4fda-4f5-81 && nice -n 15 python3 plugin/tests/run.py test_land_refused_active -k no_new_red 2>&1 | tail -15` → exit 0 · Ran 6 tests in 6.3s (1 jobs, 16 at a time; slowest: NoNewRed 4s; cpu 3.2 s) / OK [ran] [tree 86ddad51d394] [world c30dcdb9a4] (2026-12-03T19:30:28Z)
- (ac 2) `cd ~/.claude/foreman/.claude/worktrees/wf_9d2a4fda-4f5-81 && nice -n 15 python3 plugin/tests/run.py test_postmerge test_pm_reopen test_train_trunk_moved 2>&1 | tail -15` → ✗ exit 1 · Ran 107 tests in 221.3s (82 jobs, 16 at a time; slowest: TrunkMoves 32s, AncestorExitCodes.test_every_ancestor_test_reads_its_exit_code_explicitly_or_ … t_shape_first_a_timed_out_alone_rerun_in_verify_leaves_the_merge_pending_and_reverts_nothing, test_postmerge.PmShapeFirst.test_shape_first_a_shape_red_in_verify_whose_alone_rerun_times_out_still_gets_the_full_suite, test_postmerge.PmShapeFirst.test_shape_first_a_timed_out_alone_rerun_of_a_shape_red_falls_through_to_the_full_suite, test_postmerge.PmShapeFirst.test_shape_first_a_timed_out_rerun_keeps_the_partial_plan_from_going_green_on_nothing) [ran] [tree 86ddad51d394] [world c30dcdb9a4] (2026-12-03T19:34:12Z)
- (audit intent) `builder self-review at tip b87dd035fd; lead check: trunk already merged, criteria re-run in the lane` → no_new_red 6 tests OK; the lane's change is the excuse for trunk's own known-red records, held for any lane failing another class, any suite exit record, ship untouched; intent matches the brief [tree 86ddad51d394] (2026-12-03T19:35:40Z)
- (audit adversary) `builder self-review at tip b87dd035fd; lead check: diff read as adversary` → _pm_excused fails closed (no ids, unreadable brief or run.py, suite exit, unknown red, lane-owned test class, lane failing other class all hold); ship and auto-revert call strict; no guard/secret code touched; no T-9079 secfindings [tree 86ddad51d394] (2026-12-03T19:35:41Z)
- (audit edge) `builder self-review at tip b87dd035fd; lead check: criteria re-run in the lane` → test_land_refused_active NoNewRed 6 OK; test_postmerge test_pm_reopen test_train_trunk_moved: 103 of 107 pass, the 4 PmShapeFirst timed-out-rerun failures fail identically on trunk foreman/build (pre-existing, not this lane) [tree 86ddad51d394] (2026-12-03T19:35:41Z)
## Log
- 2026-11-30T21:29:01Z created
- 2026-12-03T18:31:40Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9079.builder.md
- 2026-12-03T18:45:53Z focused
- 2026-12-03T18:45:53Z predicted from its closes: 35 min, 1 attempt(s)
- 2026-12-03T18:46:04Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6673 [FIX M, active, 8 steps] Batch: Sampo lane merge (single lane) has no f…; A merge train's 'criterion N is red in …; Sampo check --affected cuts … — lesson: A flak…
- T-6831 [PERFORMANCE M, active, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesson…
- T-9049 [FIX M, blocked, 9 steps] Bottlenecks round 2: union-file leases, merged-not-done closes, L briefs, andon brief check, trunk-red auto-fixer, ando… — lesson: A rat…
- decision 2026-12-02: [confidence: 3%] T-9594: the excuse for a requeued HEAD red checks every pending merge's first parent (kept, 2179edbe55) and runs one narrowed test …
## Measurements
merges held behind trunk's own known-red record per lane that adds no red: held → passed (NoNewRed fixture, 6 tests OK, measured by test_land_refused_active -k no_new_red)
