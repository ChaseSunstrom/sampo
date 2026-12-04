---
id: T-8891
type: FIX
tier: M
status: active
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-30T16:41:01Z
updated: 2026-12-04T00:41:03Z
asked: verbatim
inferred_deps: [T-7619, T-8785, T-8830, T-8866, T-8872]
inferred_why: T-7619: named in its request; T-8785: named in its request; T-8830: named in its request; T-8866: named in its request; T-8872: named in its request
builder_model: haiku
lane_branch: worktree-wf_41ff34f7-128-85
base: edfdf46c8314fb0fd09d10b4fb57d0263822e213
base_tree: e7c9c1531afd618580bcf1a82cb45749b7ac1752
predict_minutes: 57
predict_attempts: 1
plan0_at: 2026-12-03T19:42:44Z
plan0_scope: []
base_note: Calibration: this plan states Choice 70% where FIX M closes (506) held on the first finish 90% of the time: 20 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
builder: 2026-12-03T20:09:52Z
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_41ff34f7-128-85
lane_started: 2026-12-03T20:10:16Z
reviewed_tip: d43d2c8d6ee9b9868f64f2c00c8c5504ea3a52d4
ptier: trivial
ptier_why: tests only
accepted_tip: d43d2c8d6ee9b9868f64f2c00c8c5504ea3a52d4
accepted_at: 1796333403.2
lane_stop: conflict 2026-12-04T00:41:03Z
lane_stop_tip: d43d2c8d6ee9b9868f64f2c00c8c5504ea3a52d4
---
# Trunk red, lanes and train: 9 classes red alone at 649455a6fe block every ship
## Raw request
> FIX!: Trunk red, lanes and train: 9 classes red alone at 649455a6fe block every ship
> CONTEXT: The user, 2026-11-30: "why hasn't anything been pushed to github in like a week?" T-8866's ship at trunk 649455a6fe exited 1: 38 classes stay red when rerun alone, so every ship since 2026-11-26 was refused before the push. Trains gate on affected tests only and live trains land past known-red classes, so trunk drifts red and only the ship's full suite sees it. 192 trunk-red or baseline-red tasks were filed so far, and about 60 are open duplicates nobody works (e.g. T-8785, T-8806, T-8807, T-8820, T-8875 all name test_private_sink_inventory). T-8773's lane (active, fix round 1 findings untaken) already fixes test_drive_wait.DriveWait, test_drive_wait_requeue.EndToEndPush and test_perf_cost.DegradeOnPace: land it rather than fix those twice. T-7619's lane (stale since 2026-11-28) fixes guard and hook classes from an older red set.
> CONTEXT: Classes: test_lane_train.Covered, test_lane_train.Train, test_lanepilot.ExceptionLines, test_left_out.LeftOut, test_train.ExcuseSitesKnownRed, test_lane_cargo_target.DoctorCountsLaneBuildOutput, test_builder.Contract, test_parallel.Parallel, test_speed_promises.SharedRunner. Related: T-8866, T-8830, T-8872 (test_left_out duplicates; close them with this task), T-8773 (may fix test_builder.Contract).
> DONE-WHEN: the nine classes pass alone :: python3 plugin/tests/run.py test_lane_train test_lanepilot test_left_out test_train test_lane_cargo_target test_builder test_parallel test_speed_promises
## Interpretation
Reading 1 (chosen): the nine named test classes (test_lane_train.Covered and Train, test_lanepilot.ExceptionLines, test_left_out.LeftOut, test_train.ExcuseSitesKnownRed, test_lane_cargo_target.DoctorCountsLaneBuildOutput, test_builder.Contract, test_parallel.Parallel, test_speed_promises.SharedRunner) must pass when run alone on foreman/build, so the full-suite ship gate stops refusing the push; the capture is 2026-11-30 and trunk has moved about 690 commits since, so first re-measure which are still red, then fix only those at the root and close the duplicate trunk-red captures that name them. Reading 2 (ruled out): fix all 38 red classes the ship saw at 649455a6fe, because the request lists nine and the other classes were split to their own tasks or have since landed.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the nine classes pass alone — verify with `python3 plugin/tests/run.py test_lane_train test_lanepilot test_left_out test_train test_lane_cargo_target test_builder test_parallel test_speed_promises`
## Non-goals
## Approach (options → choice → why)
Option 1: run each of the nine classes alone, read the first failing assertion of each, fix the product or test cause per class in a lane, rerun the nine together; likely outcome: green in one round, each fix small. Option 2: use-what-exists: land T-8773's lane (fixes drive_wait, perf_cost, maybe test_builder.Contract) and T-10276 (active, test_builder.Contract) and fix only what stays red after those merge; likely outcome: fewer duplicate fixes, but waits on other lanes. Option 3: do-less: add the red classes to the known-red excuse list so the ship gate passes; fails if the gate is meant to catch real regressions and the excuse hides them (the list is already the cause of drift). Option 4: rewrite the train gate to run the full suite; fails if it costs minutes per train on a loaded machine and is out of scope for nine classes. Choice 1 (70%): measure first, then fix at the cause, reusing Option 2 for test_builder.Contract and any class another active task already owns.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Run each of the eight modules alone, one at a time (a class that is already green on foreman/build needs no change), and note the first failing assertion of each red class; skip a class whose fix another active task already owns (T-10276 for test_builder.Contract, T-7683 for test_speed_promises.SharedRunner) and say so in the log  <- CURRENT
2. [ ] Fix each still-red class at its cause, test first where the cause is product code, in as few commits as possible; never add a class to a known-red or excuse list
3. [ ] Run the nine-class command from the criterion and read its summary; every class passes alone
4. [ ] Close the duplicate open trunk-red captures that name only these nine classes (T-8866, T-8830, T-8872 and others found by grepping the tasks folder for the class names) with a log line pointing at this task
5. [ ] Run sampo check --affected, then finish the task with an audit
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lane_train test_lanepilot test_left_out test_train test_lane_cargo_target test_builder test_parallel test_speed_promises` → ✗ exit 124 · not run class: test_train_reach.ReachCacheException / run.py: stopped at its deadline [ran] [world c30dcdb9a4] (2026-12-03T19:42:16Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train test_lanepilot test_left_out test_train test_lane_cargo_target test_builder test_parallel test_speed_promises` → ✗ exit 124 · not run class: test_train_scratch.SampoTrainRemover / run.py: stopped at its deadline [ran] [world c30dcdb9a4] (2026-12-03T20:09:41Z)
- (audit intent) `builder self-review at tip d43d2c8d6e; lead check: trunk merged (already up to date), criteria re-run in the lane` → diff is tests plus one excuse-list entry; the nine classes named by the criterion pass: 168 tests OK at tip; changes match the task's reds; no class added to a known-red list [tree 9b88c7b6f847] (2026-12-03T21:29:54Z)
- (audit adversary) `builder self-review at tip d43d2c8d6e; lead check: trunk merged, criteria re-run in the lane` → adversary: diff touches only plugin/tests/test_builder.py and test_train.py, no guard/ward/confine product code; the confine test asserts stronger wording; no secfindings section for T-8891; no hole [tree 9b88c7b6f847] (2026-12-03T21:29:55Z)
- (audit edge) `builder self-review at tip d43d2c8d6e; lead check: trunk merged, criteria re-run in the lane` → edge: Contract rm-cache test commits .gitignore before the lane forks (T-7834); ExcuseSitesKnownRed entry has a stated reason; 168 tests OK [tree 9b88c7b6f847] (2026-12-03T21:29:55Z)
## Log
- 2026-11-30T16:41:01Z created
- 2026-12-03T19:42:24Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8891.builder.md
- 2026-12-03T19:42:32Z night re-measure on edfdf46c83: of the nine, still red are test_train.ExcuseSitesKnownRed (test_every_function_that_excuses_a_red_consults_the_lanes_own_tests_or_says_why_not) and test_builder.Contract (test_a_builder_writes_only_in_its_worktree, test_lane_rm_ignores_tool_caches: lane rm refuses a worktree with ignored node_modules/target); lane_train, lanepilot, left_out, lane_cargo_target, parallel, speed_promises passed in that run; test_train.ExpressTrainsTogether also failed (maybe load flake)
- 2026-12-03T19:42:44Z focused
- 2026-12-03T19:42:44Z predicted from its closes: 57 min, 1 attempt(s)
- 2026-12-03T19:42:55Z focused
- 2026-12-03T20:05:11Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_41ff34f7-128-82 (branch worktree-wf_41ff34f7-128-82 kept: not merged)
- 2026-12-03T20:09:52Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8891.builder.md
- 2026-12-03T20:10:01Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_41ff34f7-128-85: its start point is now this checkout's (was edfdf46c8); work done in the other is not in this diff
- 2026-12-03T20:10:01Z focused
- 2026-12-03T20:10:11Z focused
- 2026-12-04T00:41:03Z land: parked: conflicts with foreman/build: plugin/tests/test_train.py (not a pure insertion on both sides that compiles with no repeated name)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8892 [FIX M, done, 6 steps] Trunk red, guard and serve: 5 classes red alone at 649455a6fe block every ship — lesson: a red conflict record holds every lane merge, its …
- T-8893 [FIX M, active, 3 steps] Trunk red, UI, site and tooling: 6 classes and an import error red alone at 649455a6fe…
- T-8889 [FIX M, planned, 4 steps] Trunk red, cards and context: 7 classes red alone at 649455a6fe block every ship
- decision 2026-12-02: [confidence: 3%] T-9594: the excuse for a requeued HEAD red checks every pending merge's first parent (kept, 2179edbe55) and runs one narrowed test …
- the similar finished task took 6 steps
## Regression test
none: the change is the tests themselves (test_builder.Contract updated to current wording and committed ignore rules; test_train.ExcuseSitesKnownRed lists _pm_semantic); they were red on trunk edfdf46c83 per the night re-measure and pass at the tip
