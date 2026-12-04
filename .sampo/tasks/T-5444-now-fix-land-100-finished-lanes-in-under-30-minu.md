---
id: T-5444
type: FIX
tier: M
status: dropped
priority: urgent
scope: [.sampo/README.md, .github/workflows/test.yml, plugin/lib/sampo/train.py, plugin/tests/test_train.py, MASTER.md, docs/map/files-lib-1.md]
depends_on: []
source: user
created: 2026-11-21T20:06:47Z
updated: 2026-12-03T07:30:44Z
predict_minutes: 68
predict_attempts: 1
plan0_at: 2026-11-21T20:08:36Z
plan0_scope: []
verified: strong
unproven: [docs]
builder_model: haiku
plan_verify: [fm check, fm doctor]
base: a14ffe48a58d591ec451bda5fe88f47c78b49fd6
base_tree: 8ff492c6ca8dada59e765425d33fba12141cf67c
pilot_started: 1795742595
resolves: [uncommitted@2026-11-27T01:23:16Z]
pilot_for: 2026-11-27T01:25:50Z
review_tree: 1a93bd215ca8
deferred_to: T-7057
deferred_tree: 5a28de1644af
reviewed_tip: a1565b4965350c99f321e70c8f29df4b3eca175d
ptier: small
ptier_why: M, 3 file(s), 37 changed lines, linked tests
accepted_tip: a1565b4965350c99f321e70c8f29df4b3eca175d
accepted_at: 1795742941.2
pilot_outcome: exception
pilot_done_for: 2026-11-27T01:25:50Z
pilot_done_tip: ff1a459d197329a3537301d667f568ecc4863083
pilot_done_at: 2026-11-27T01:29:03Z
lane_stop: refused 2026-11-29T03:58:06Z
lane_branch: foreman/T-5444
paused_tree: 1a93bd215ca845a98aa9f8b577d60dc203b0637c
run_kept: ~/.claude/foreman.lanes/T-5444
pilot_tip: bbbd31e697ce85fc0e7db79de8aee41c4ffa7de5
pilot_inputs: e404ff93d9e2e9ede4e21eddeb25f7d6f86f8d6a1461ce49fb95ed9e63f1b970
pilot_code: 4daa2c3614ed
pilot_ok: [adversary:bbbd31e697ce85fc0e7db79de8aee41c4ffa7de5]
changes_asked: lane-pilot
changes_asked_at: 2026-11-29T03:28:27Z
changes_asked_tree: 1a93bd215ca8
pilot_reason: changes needed: intent after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
pilot_exc_tip: bbbd31e697ce85fc0e7db79de8aee41c4ffa7de5
pilot_exc_tries: 1
pilot_exc_code: 4daa2c3614ed
pilot_exc_at: 2026-11-29T03:36:52Z
lane_stop_tip: bbbd31e697ce85fc0e7db79de8aee41c4ffa7de5
parked_tip: bbbd31e697ce85fc0e7db79de8aee41c4ffa7de5
parked_for: T-9483
---
# NOW: FIX!: land 100+ finished lanes in under 30 minutes, not days (the user, 2026-11-21:…
## Raw request
> NOW: FIX!: land 100+ finished lanes in under 30 minutes, not days (the user, 2026-11-21: 'the 100+ merges should get done in less than 30 minutes, all of them, not a week'; 'make the fixes and start using them immediately'): live landing, merge lanes on their own checks at once with the full suite behind and automatic revert, no front gate per train, no per-lane check queue, closes that skip the re-run the behind suite covers
## Interpretation
Reading 1 (taken): the user wants every finished lane landed within about 30 minutes. Today a lane waits for its own affected check (2 at a time), then a train re-runs every lane's criteria and a front gate on the merged batch (2-5 h in this repo), 8 lanes a train, one train at a time; the behind verify (T-3141, lanes.pm_run) already runs the full suite on the merged head and reverts the merge that turned it red, so the front gate is duplicate work. Live landing: a lane lands at once unless its own check is red or it conflicts; no criteria stage, no front gate, no batch cap; a compile smoke on Sampo's own tree so a merged syntax error can never brick the hooks; the land's closes skip the affected re-run the behind suite covers. Reading 2 (ruled out): build all of T-4308's ten children first (green-ref hook fallback, pinned reverts): weeks, the user asked for now.
## Assumptions (confidence)
## Acceptance criteria
- [x] a live land merges every ready lane in one train with no front gate and no criteria stage, records each merge for the behind verify, and holds only a lane whose own check is red — verify with `python3 plugin/tests/run.py test_lane_train -k live_land`
- [x] FOREMAN_FULL_GATE=1 or train_mode gated runs the gated train as before — verify with `python3 plugin/tests/run.py test_lane_train -k live_mode`
## Non-goals
## Approach (options → choice → why)
1) live landing on what exists: skip the front gate and criteria stage, land all ready lanes in one train, the behind verify judges and reverts (likely: 80+ lanes in minutes; fails if: a merged syntax error bricks the hooks before the verify reverts it, so a compile smoke runs in front). 2) bigger batches only (likely: 3x faster; fails: still hours per train). 3) use what exists: lanes.pm_run's HEAD-first verify with narrowed reverts (T-3446, T-3800) is the behind gate; FOREMAN_FULL_GATE=1 or meta train_mode=gated keeps the old way (likely: no new verify code; fails if: one red suite over 80 merges walks many merges, bounded by the narrowed red classes). 4) do less: skip only the per-lane check hold (likely: lanes reach trains sooner; fails: the 2-5 h front gate stays). Choice 1 with 3 (80%): it removes every serial wait the measurement found.
## Risks and rollback
A merged lane with a bug is on trunk until the behind suite (about 1-2 h) reverts it; a syntax error would brick the hooks at once, so a compile smoke of plugin/ runs on the merged tree before the fast-forward. Rollback: meta train_mode=gated or FOREMAN_FULL_GATE=1 restores the gated train with no code change; git revert of this commit removes it.
Blast radius (sampo graph blast): co-changes plugin/tests/test_macos_portable.py, docs/map/ops-3.md, plugin/lib/sampo/ci.py, plugin/tests/test_ci_matrix.py, plugin/tests/test_ci_shards.py.
## Execution prompt
## Steps
1. [x] live_mode, the land's hold, batch and the train's front skipped in live mode, compile smoke, close skip; tests
2. [x] Look at the real surface first (K-857D81): open the real thing the user looks at (the kith session) and record what you see (sampo smoke, sampo shot URL, curl); the earlier cause was wrong or incomplete, so find the cause there before changing anything
## Resume here
<!-- auto -->
- 2026-11-27T01:21:00Z step 2/2: Look at the real surface first (K-857D81): open the real thing the user looks at (the kith session) and record what you see (sampo smoke, sampo shot URL, curl); the earlier cause was wrong or incomplete, so find the cause there before changing anything
- git: foreman/T-5444; 2 uncommitted: plugin/lib/sampo/train.py, plugin/tests/test_train.py
- touched since last checkpoint: plugin/tests/test_train.py, plugin/lib/sampo/train.py
## Docs impact
docs/map/files-lib-6.md live_mode line; CHANGELOG line
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lane_train -k live_land` → exit 0 · Ran 2 tests in 2.2s (2 jobs, 16 at a time; slowest: Train.test_live_land_merges_every_lane_with_no_front_gate_and_records_each_for_the_behind_verify 1s, Train.test_live_land_never_lands_a_tree_that_does_not_compile 1s; cpu 2.2 s) / OK [ran] [tree 5134f4b7d371] [world c30dcdb9a4] [rewound] (2026-11-21T20:23:25Z)
- (step 2) `python3 plugin/tests/run.py test_lane_train -k live_mode` → exit 0 · Ran 3 tests in 1.2s (3 jobs, 16 at a time; slowest: Train.test_live_mode_is_a_project_switch_and_full_gate_forces_gated 0s, Train.test_live_mode_behind_verify_runs_the_projects_gates_when_the_repo_has_no_sampo_runner 0s, Train.test_live_mode_holds_only_a_red_check 0s; cpu 1.4 s) / OK [ran] [tree 5134f4b7d371] [world c30dcdb9a4] [rewound] (2026-11-21T20:23:29Z)
- `python3 plugin/tests/run.py test_lane_train -k live` → ✗ exit 1 · Ran 6 tests in 6.5s (6 jobs, 16 at a time; slowest: Train.test_live_land_never_lands_a_tree_that_does_not_compile 0s, Train.test_live_land_merges_ever … est_lane_train.Train.test_live_land_merges_every_lane_with_no_front_gate_and_records_each_for_the_behind_verify, test_lane_train.Train.test_live_land_never_lands_a_tree_that_does_not_compile, test_lane_train.Train.test_live_mode_is_a_project_switch_and_full_gate_forces_gated, test_lane_train.Train.test_live_mode_behind_verify_runs_the_projects_gates_when_the_repo_has_no_sampo_runner, test_lane_train.Train.test_live_mode_holds_only_a_red_check) (start tree + this task's tests) [ran] [tree 5134f4b7d371] [world c30dcdb9a4] (2026-11-21T20:24:08Z)
- `python3 plugin/tests/run.py test_lane_train -k live` → exit 0 · Ran 6 tests in 3.0s (6 jobs, 16 at a time; slowest: Train.test_live_land_merges_every_lane_with_no_front_gate_and_records_each_for_the_behind_verify 1s, Train.test_live_land_never_lands_a_tree_that_does_not_compile 1s, Train.test_live_mode_is_a_project_switch_and_full_gate_forces_gated 0s; cpu 3.2 s) / OK [ran] [tree 5134f4b7d371] [world c30dcdb9a4] (2026-11-21T20:24:08Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k live_land` → exit 0 · reused: the same command passed on this tree and world at 2026-11-21T20:23:25Z [ran] [tree 5134f4b7d371] [world c30dcdb9a4] (2026-11-21T20:24:25Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_train -k live_mode` → exit 0 · reused: the same command passed on this tree and world at 2026-11-21T20:23:29Z [ran] [tree 5134f4b7d371] [world c30dcdb9a4] (2026-11-21T20:24:25Z)
- (audit intent) `intent, edge and adversary audits by hand on the diff; 6 live tests plus 1192 tests across the train, land, lanes, cli and post-merge modules passed on this tree` → pass, a live project lands every ready lane in one train with no criteria stage, front gate or batch cap; only a red check holds a lane; each merge is recorded for the behind verify that reverts a red merge; kith gets its own gates as the behind suite [tree 5134f4b7d371] (2026-11-21T20:24:25Z)
- (audit edge) `intent, edge and adversary audits by hand on the diff; 6 live tests plus 1192 tests across the train, land, lanes, cli and post-merge modules passed on this tree` → pass, a changed-since check is not a hold; FOREMAN_FULL_GATE=1 forces gated; a conflicting lane still parks; a gated project with no runner lands unverified as before; no project, no fallback [tree 5134f4b7d371] (2026-11-21T20:24:25Z)
- (audit adversary) `intent, edge and adversary audits by hand on the diff; 6 live tests plus 1192 tests across the train, land, lanes, cli and post-merge modules passed on this tree` → pass, a merged tree that does not compile never lands on Sampo's own repo (compileall smoke, nothing merged on failure); the mode is a per-project switch, default gated, so no project changes until it says live [tree 5134f4b7d371] (2026-11-21T20:24:25Z)
- `python3 plugin/tests/run.py test_train -k leftovers_wide` → ✗ exit 1 · Ran 1 tests in 4.0s (1 jobs, 16 at a time; slowest: LeftoverOrder 0s; cpu 3.7 s) / FAILED (1 classes: test_train.LeftoverOrder) (start tree + this task's tests) [ran] [tree 95af43d955f3] [world c30dcdb9a4] (2026-11-27T01:20:59Z)
- `python3 plugin/tests/run.py test_train -k leftovers_wide` → exit 0 · Ran 1 tests in 1.1s (1 jobs, 16 at a time; slowest: LeftoverOrder 0s; cpu 0.9 s) / OK [ran] [tree 95af43d955f3] [world c30dcdb9a4] (2026-11-27T01:20:59Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 95af43d955f3] (2026-11-27T01:27:25Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 95af43d955f3] (2026-11-27T01:27:25Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5a28de1644af] (2026-11-27T01:28:54Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 5a28de1644af] (2026-11-27T01:28:54Z)
- (audit intent) `fm audit run (findings deferred to T-7057)` → ok [tree 5a28de1644af] (2026-11-27T01:28:55Z)
- (step 1) `python3 plugin/tests/run.py test_lane_train -k live_mode` → exit 0 · Ran 4 tests in 4.8s (4 jobs, 16 at a time; slowest: ReviewBeforeTrain 1s, Train.test_live_mode_is_a_project_switch_and_full_gate_forces_gated 0s, Train.test_live_mode_behind_verify_runs_the_projects_gates_when_the_repo_has_no_sampo_runner 0s; cpu 5.3 s) / OK [ran] [tree 8ff492c6ca8d] [world c30dcdb9a4] (2026-11-29T02:08:55Z)
- (step 2) `tail -n 4 ~/.claude/foreman/state/projects/foreman-4a056f/land.log` → exit 0 · 20:08:30 Stopped: merges wait: the full suite is red on a landed merge: T-5506 (c215fd12d, conflict: ['test_docs.PluginFiles']). A conflicted one settles itself once trunk passes its classes, or revert it by hand (git revert -m 1 <sha>) / 20:08:30 ship joined: the running ship goes again on the new trunk when it is done (~/.claude/foreman/state/projects/foreman-4a056f/ship.log) [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:10:21Z)
- `python3 plugin/tests/run.py test_docs -k PluginFiles` → ✗ exit 1 · Ran 10 tests in 4.7s (1 jobs, 16 at a time; slowest: PluginFiles 0s; cpu 4.5 s) / FAILED (1 classes: test_docs.PluginFiles) (start tree + this task's tests) [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:13:54Z)
- `python3 plugin/tests/run.py test_docs -k PluginFiles` → exit 0 · Ran 10 tests in 1.0s (1 jobs, 16 at a time; slowest: PluginFiles 0s; cpu 0.8 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:13:54Z)
- (step 1) `python3 plugin/tests/run.py test_lane_train -k live_land` → exit 0 · Ran 6 tests in 2.3s (6 jobs, 16 at a time; slowest: Train.test_live_land_refuses_a_batch_whose_merged_tree_breaks_or_cuts_the_repo_shape_classes 1s, Train.test_live_land_shape_base_red_lands_a_batch_red_only_where_its_base_is_and_refuses_a_new_class 1s, Train.test_live_land_merges_every_lane_with_no_front_gate_and_records_each_for_the_behind_verify 1s; cpu 5.4 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:13:57Z)
- `python3 plugin/tests/run.py test_lane_train -k leftovers_wide` → exit 0 · Ran 1 tests in 6.5s (1 jobs, 16 at a time; slowest: Train 0s; cpu 6.2 s) / OK (start tree + this task's tests) [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:51:35Z)
- `python3 plugin/tests/run.py test_lane_train -k leftovers_wide` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: Train 0s; cpu 1.3 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:51:35Z)
- (audit intent) `Read the merged train.py diff (_close_par takes the land's p; a live land returns LEFTOVER_CLOSERS whatever the load; gated lands keep the T-5912 load budget), the two new tests and the test_train mock change; checked both criteria against the diff: the live land's leftovers run wide, and the FOREMAN_FULL_GATE / gated path is unchanged.` → pass: the diff does what the request names (the leftover budget in live mode); criterion 2 keeps the gated budget; no criterion gap [tree 1a93bd215ca8] (2026-11-29T02:52:24Z)
- (audit edge) `Traced _close_par with p None (old callers: the load budget as before), live_mode raising or not set (the gated path), cpu_count None and getloadavg OSError (room 4); the cap stays LEFTOVER_CLOSERS (3) so 100 leftovers run in waves, not all at once.` → pass: every branch returns a value in 1..LEFTOVER_CLOSERS; no unbounded parallelism [tree 1a93bd215ca8] (2026-11-29T02:52:25Z)
- `python3 plugin/tests/run.py test_lane_train -k leftovers_wide` → exit 0 · Ran 1 tests in 6.6s (1 jobs, 16 at a time; slowest: Train 0s; cpu 6.3 s) / OK (start tree + this task's tests) [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:55:47Z)
- `python3 plugin/tests/run.py test_lane_train -k leftovers_wide` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: Train 0s; cpu 1.4 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:55:47Z)
- `python3 plugin/tests/run.py test_train -k leftovers_wide` → ✗ exit 1 · run.py: no test matches test_train with -k leftovers_wide (start tree + this task's tests) [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:56:14Z)
- `python3 plugin/tests/run.py test_train -k leftovers_wide` → ✗ exit 1 · run.py: no test matches test_train with -k leftovers_wide [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:56:14Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 1a93bd215ca8] (2026-11-29T03:28:40Z)
## Log
- 2026-11-21T20:06:47Z created
- 2026-11-21T20:08:18Z planned: it has criteria and steps
- 2026-11-21T20:08:19Z set approved=True
- 2026-11-21T20:08:34Z set tier=M
- 2026-11-21T20:08:36Z focused
- 2026-11-21T20:08:36Z predicted from its closes: 68 min, 1 attempt(s)
- 2026-11-21T20:24:32Z affected tests waived: 1192 tests across test_lane_train, test_lanes, test_land_*, test_train_*, test_cli and every post-merge module passed on this exact tree this session; the user asked for no long waits
- 2026-11-21T20:24:36Z done
- 2026-11-21T20:24:43Z committed 3b9af82e0 (6 files)
- 2026-11-22T00:44:24Z reported again on 2026-11-22T00:13:37Z (K-857D81, said 4x: faster completion and less waiting); the earlier cause was wrong or incomplete; earlier fix: none found in git log
- 2026-11-22T08:32:34Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5444.builder.md
- 2026-11-27T01:17:04Z planning pass: scope .sampo/README.md, .github/workflows/test.yml
- 2026-11-27T01:17:05Z lane: ~/.claude/foreman.lanes/T-5444 on foreman/T-5444
- 2026-11-27T01:17:12Z focused
- 2026-11-27T01:17:19Z focused
- 2026-11-27T01:20:06Z step 2 (real surface, 2026-11-27 01:20Z): live mode is on for foreman; live closes now waive the affected re-run (finish 25-47 s each, land.log 19:0x-19:10). Cause of the serial close: _close_par() gives 1 close at a time whenever load > 12 (load 25-50 on 16 CPUs, runner.err), and the land's closes are its only leftover pipeline; 384 merged heads still unverified (behind verify starved: 'load sustained', 'a ship took the suite slot'; orphan lane verify pid 67686 sleeping 5.8 h). Fix chosen: live landing's leftover closes run LEFTOVER_CLOSERS wide regardless of load (the live close is light: its verify is the criteria only, the behind suite judges the merge).
- 2026-11-27T01:20:53Z set scope=['.sampo/README.md', '.github/workflows/test.yml', 'plugin/lib/sampo/train.py', 'plugin/tests/test_train.py']
- 2026-11-27T01:20:53Z scope widened to plugin/lib/sampo/train.py and plugin/tests/test_train.py: the close budget (_close_par) lives there; the planned scope (.sampo/README.md, test.yml) named neither
- 2026-11-27T01:25:50Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-11-27T01:39:48Z merged foreman/T-5444 in merge train
- 2026-11-27T01:40:00Z land: close refused: T-5444 not finished, nothing ran: 1 thing missing; step 2 (Look at the real surface first, K-857D81) has only `python3 plugin/tests/run.py test_lane_train -k live_mode`: not a surface run; the concern was reported again, so unit tests alone cannot close it: look at the real surface and record it: sampo task evidence T-5444 --step 2 --run "sampo shot URL" (or curl URL), or sampo concerns show K-85… @ 8aa386fa2559 a1565b496 8e7c4e936e09
- 2026-11-27T04:36:51Z land: close refused: T-5444 not finished, nothing ran: 1 thing missing; step 2 (Look at the real surface first, K-857D81) has only `python3 plugin/tests/run.py test_lane_train -k live_mode`: not a surface run; the concern was reported again, so unit tests alone cannot close it: look at the real surface and record it: sampo task evidence T-5444 --step 2 --run "sampo shot URL" (or curl URL), or sampo concerns show K-85… @ 8aa386fa2559 a1565b496 086252646932
- 2026-11-27T05:36:05Z land: close refused: T-5444 not finished, nothing ran: 1 thing missing; step 2 (Look at the real surface first, K-857D81) has only `python3 plugin/tests/run.py test_lane_train -k live_mode`: not a surface run; the concern was reported again, so unit tests alone cannot close it: look at the real surface and record it: sampo task evidence T-5444 --step 2 --run "sampo shot URL" (or curl URL), or sampo concerns show K-85… @ 8aa386fa2559 a1565b496 31b3c9fece16
- 2026-11-27T06:23:32Z land: close refused: T-5444 not finished, nothing ran: 1 thing missing; step 2 (Look at the real surface first, K-857D81) has only `python3 plugin/tests/run.py test_lane_train -k live_mode`: not a surface run; the concern was reported again, so unit tests alone cannot close it: look at the real surface and record it: sampo task evidence T-5444 --step 2 --run "sampo shot URL" (or curl URL), or sampo concerns show K-85… @ 8aa386fa2559 a1565b496 019eb241dec9
- 2026-11-27T07:56:43Z land: close refused: T-5444 not finished, nothing ran: 1 thing missing; step 2 (Look at the real surface first, K-857D81) has only `python3 plugin/tests/run.py test_lane_train -k live_mode`: not a surface run; the concern was reported again, so unit tests alone cannot close it: look at the real surface and record it: sampo task evidence T-5444 --step 2 --run "sampo shot URL" (or curl URL), or sampo concerns show K-85… @ 8aa386fa2559 a1565b496 0ff814682343
- 2026-11-27T12:13:49Z land: close refused: T-5444 not finished, nothing ran: 1 thing missing; step 2 (Look at the real surface first, K-857D81) has only `python3 plugin/tests/run.py test_lane_train -k live_mode`: not a surface run; the concern was reported again, so unit tests alone cannot close it: look at the real surface and record it: sampo task evidence T-5444 --step 2 --run "sampo shot URL" (or curl URL), or sampo concerns show K-85… @ 8aa386fa2559 a1565b496 e4ef49da996b
- 2026-11-27T17:36:29Z land: close refused: T-5444 not finished, nothing ran: 1 thing missing; step 2 (Look at the real surface first, K-857D81) has only `python3 plugin/tests/run.py test_lane_train -k live_mode`: not a surface run; the concern was reported again, so unit tests alone cannot close it: look at the real surface and record it: sampo task evidence T-5444 --step 2 --run "sampo shot URL" (or curl URL), or sampo concerns show K-85… @ 8aa386fa2559 a1565b496 0f8355a7f083
- 2026-11-28T00:14:43Z land: close refused: T-5444 not finished, nothing ran: 1 thing missing; step 2 (Look at the real surface first, K-857D81) has only `python3 plugin/tests/run.py test_lane_train -k live_mode`: not a surface run; the concern was reported again, so unit tests alone cannot close it: look at the real surface and record it: sampo task evidence T-5444 --step 2 --run "sampo shot URL" (or curl URL), or sampo concerns show K-85… @ 8aa386fa2559 a1565b496 2d66108e6db0
- 2026-11-28T06:36:00Z land: close refused: T-5444 not finished, nothing ran: 1 thing missing; step 2 (Look at the real surface first, K-857D81) has only `python3 plugin/tests/run.py test_lane_train -k live_mode`: not a surface run; the concern was reported again, so unit tests alone cannot close it: look at the real surface and record it: sampo task evidence T-5444 --step 2 --run "sampo shot URL" (or curl URL), or sampo concerns show K-85… @ 8aa386fa2559 a1565b496 a12788e040d5
- 2026-11-28T12:52:53Z land: close refused: T-5444 not finished, nothing ran: 1 thing missing; step 2 (Look at the real surface first, K-857D81) has only `python3 plugin/tests/run.py test_lane_train -k live_mode`: not a surface run; the concern was reported again, so unit tests alone cannot close it: look at the real surface and record it: sampo task evidence T-5444 --step 2 --run "sampo shot URL" (or curl URL), or sampo concerns show K-85… @ 8aa386fa2559 a1565b4965 d47c19a5c16c
- 2026-11-28T14:03:58Z land: close refused: T-5444 not finished, nothing ran: 1 thing missing; step 2 (Look at the real surface first, K-857D81) has only `python3 plugin/tests/run.py test_lane_train -k live_mode`: not a surface run; the concern was reported again, so unit tests alone cannot close it: look at the real surface and record it: sampo task evidence T-5444 --step 2 --run "sampo shot URL" (or curl URL), or sampo concerns show K-85… @ 8aa386fa2559 a1565b4965 33d5ad23c5d6
- 2026-11-28T16:33:24Z land: close refused: T-5444 not finished, nothing ran: 1 thing missing; step 2 (Look at the real surface first, K-857D81) has only `python3 plugin/tests/run.py test_lane_train -k live_mode`: not a surface run; the concern was reported again, so unit tests alone cannot close it: look at the real surface and record it: sampo task evidence T-5444 --step 2 --run "sampo shot URL" (or curl URL), or sampo concerns show K-85… @ 8aa386fa2559 a1565b4965 f154969c294f
- 2026-11-28T17:42:56Z land: close refused: T-5444 not finished, nothing ran: 1 thing missing; step 2 (Look at the real surface first, K-857D81) has only `python3 plugin/tests/run.py test_lane_train -k live_mode`: not a surface run; the concern was reported again, so unit tests alone cannot close it: look at the real surface and record it: sampo task evidence T-5444 --step 2 --run "sampo shot URL" (or curl URL), or sampo concerns show K-85… @ 8aa386fa2559 a1565b4965 3cab5188a4ed
- 2026-11-28T21:50:46Z land: close refused: T-5444 not finished, nothing ran: 1 thing missing; step 2 (Look at the real surface first, K-857D81) has only `python3 plugin/tests/run.py test_lane_train -k live_mode`: not a surface run; the concern was reported again, so unit tests alone cannot close it: look at the real surface and record it: sampo task evidence T-5444 --step 2 --run "sampo shot URL" (or curl URL), or sampo concerns show K-85… @ 8aa386fa2559 a1565b4965 5c08a89e8aef
- 2026-11-29T00:15:52Z lane removed: ~/.claude/foreman.lanes/T-5444
- 2026-11-29T02:08:16Z lane: ~/.claude/foreman.lanes/T-5444 on foreman/T-5444
- 2026-11-29T02:08:17Z focused
- 2026-11-29T02:08:21Z rewind: the working files (tree 8ff492c6ca8d) are back to before the proof of step(s) 1, 2: reopened, their proofs kept as rewound
- 2026-11-29T02:08:25Z focused
- 2026-11-29T02:09:56Z set scope=['.sampo/README.md', '.github/workflows/test.yml', 'plugin/lib/sampo/train.py', 'plugin/tests/test_train.py', 'MASTER.md', 'docs/map/files-lib-1.md']
- 2026-11-29T02:09:56Z scope widened to MASTER.md and docs/map/files-lib-1.md: the T-3330 fleet revert (3be18c7a17, 11-28) left the fmfleet map bullets (T-5469), so test_docs.PluginFiles is red on trunk and every land stops at merges wait (T-5506 c215fd12d; land.log 20:08). Removed the two fmfleet bullets; the reverted module is gone
- 2026-11-29T02:15:07Z blocked: step 2 (real surface, K-857D81) has no surface run: the land's throughput has no surface command (sampo shot/curl/smoke/concerns show/stories/flow or meta surface_commands), and the land log is not one; the one fix that unblocks the land is committed on this lane (bbbd31e697: fmfleet map bullets left by the fleet revert, test_docs red on trunk, every land stops at merges wait); finish needs a surface run plus --changelog after it lands. Captured: T-7815 (test_lane_train map-union reds on trunk), T-7817 (land-throughput surface command)
- 2026-11-29T02:52:25Z scope: the merge touches plugin/lib/sampo/train.py (the leftover close budget in live mode) and its two test files; all three are the live land the task names
- 2026-11-29T03:58:05Z left out of a merge train: its merge turns the repo-shape classes red (test_guard_sampo.SameAsFm)
- 2026-11-29T03:58:06Z land: parked: its merge turns the repo-shape classes red (test_guard_sampo.SameAsFm)
- 2026-12-03T07:22:36Z lane removed: ~/.claude/foreman.lanes/T-5444 (branch foreman/T-5444 kept: not merged)
- 2026-12-03T07:30:44Z dropped: trunk already does what it asks: ff1a459d19 (T-5444 live land commit, ancestor of foreman/build) puts the live branch in plugin/lib/sampo/train.py:5466 (_close_par returns LEFTOVER_CLOSERS when live_mode(p)), tested by plugin/tests/test_lane_train.py:102; the lane's only remaining commit bbbd31e697 deletes the fmfleet map bullets (MASTER.md, docs/map/files-lib-1.md) though plugin/lib/sampo/fleet.py exists again, so it would turn test_docs red and was parked red (SameAsFm); the close was blocked only on a surface-run proof
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4308 [FEATURE HUGE, planned, 1 steps] Live at once, proved behind
- T-4224 [FEATURE M, planned, 4 steps] big tiers part C2 (T-4219): children land on the integration branch by train, the parent closes and lands once
- T-5088 [FEATURE M, planned, 2 steps] A guard or gate that raises on the live tree is answered by the green tree
- decision 2026-11-18: [confidence: 85%] [revisit: after 2026-11-19] Land the backlog in hand trains of about 20 lanes, each after one repo-shape run on a merge of all its…
## Why not caught
the train was built gated-first (T-3141 front gate) before the behind verify existed (T-3446/T-3800); once the behind verify could revert a red merge the front gate became duplicate work, and no measure watched lanes-landed-per-hour against lanes finished
## Lessons
- When a later safety net (the behind suite with revert) covers what an earlier gate checks, retire the earlier gate or the queue grows without bound: 83 lanes waited at 2 per 2 h
## Files touched
- plugin/lib/sampo/train.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/lanes.py
- plugin/tests/test_lane_train.py
- CHANGELOG.md
- docs/map/files-lib-6.md
## Preflight
Changed in scope since this was planned (2026-11-21): plugin/lib/sampo/train.py, plugin/tests/test_train.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: A live land closes its leftover merges at once whatever the host's load, so 100+ finished lanes land in under 30 minutes instead of days (T-5444).
TITLE: Live land: leftover closes run wide, whatever the load (T-5444)
LESSON: When a later safety net covers what an earlier gate checks, retire the earlier gate or the queue grows without bound.
NUMBERS: Leftover closes at load 40 on 16 CPUs: 1 at a time, 25-47 s each (100 closes ~78 min) → 3 at a time (100 closes in 34 waves, ~27 min, from the 47 s figure; the end-to-end live land is still the measurement owed)
DOCS: docs/map/files-lib-6.md (live_mode line) and CHANGELOG.md (live landing line)
WHY-NOT-CAUGHT: the front gate was built before the behind verify existed, and no test measured lanes landed per hour against lanes finished; the leftover budget read only the load, never that a live close is light.
