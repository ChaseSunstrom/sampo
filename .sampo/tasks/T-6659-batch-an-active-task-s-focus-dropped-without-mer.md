---
id: T-6659
type: FIX
tier: L
status: blocked
priority: urgent
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py, plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py, plugin/tests/test_accept_check.py, plugin/tests/test_finish_cheap_first.py, plugin/tests/test_lane_train.py, plugin/tests/test_lane_land.py, plugin/tests/test_ledger_focus.py, plugin/tests/test_finished_lanes_batch.py]
depends_on: []
source: discovered
created: 2026-11-26T01:50:10Z
updated: 2026-12-03T23:03:00Z
asked: derived
batch: [T-3528, T-3642, T-4502, T-5341, T-5362, T-6223, T-6443, T-6527]
planned_by: run-plan
rival_at: 2026-11-29T14:37:35Z
rival_split: true
plan_verify: [python3 -I -m pytest -q plugin/tests/test_focus_lock.py plugin/tests/test_focus_keeps_base.py, python3 -I -m pytest -q plugin/tests/test_dirty_at_focus.py, python3 -I -m pytest -q plugin/tests/test_lanes.py]
lane: ~/.claude/foreman.lanes/T-6659
lane_branch: foreman/T-6659
base: 9357b03c286aa54a9662a14c50bd9c26378a7119
base_tree: 9f13433706ad939cba01b1c456497787552745ce
plan0_at: 2026-11-29T15:38:59Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py, plugin/lib/sampo/train.py]
lane_started: 2026-11-29T15:39:03Z
builder_model: sonnet
review_tree: 6bc19e64d6df
changes_asked: lane-pilot
changes_asked_at: 2026-11-29T17:46:03Z
changes_asked_tree: 6bc19e64d6df
recoveries: [run_unfinished@2026-11-29T16:39:25Z, run_unfinished@2026-11-30T05:54:28Z, run_unfinished@2026-11-30T16:39:44Z]
ptier: risky
ptier_why: claimed L
verified: strong
unproven: [hollow, meaning]
lane_passed: {"tree": "76ae673dc76127e35b41b9ffd1ca7b6bba043828", "cmds": ["python3 plugin/tests/run.py test_accept_check", "python3 plugin/tests/run.py test_accept_check -k worktree", "python3 plugin/tests/run.py test_close_one_view", "python3 plugin/tests/run.py test_finish_cheap_first -k adversary", "python3 plugin/tests/run.py test_lane_land -k changes_asked", "python3 plugin/tests/run.py test_lane_train -k probe", "python3 plugin/tests/run.py test_lanes -k RedFirst", "python3 plugin/tests/run.py test_ledger -k focus"]}
pilot_tip: 2f0a2cd16fb445aa32e6d14fe5877aa00cd9682f
pilot_inputs: b5f07a6a87a67f1dc6788a30d837d9153ce6392b00da0144ba4c68d334abf798
pilot_code: 726a5b58a5c8
pilot_ok: [operator:2f0a2cd16fb445aa32e6d14fe5877aa00cd9682f]
pilot_reason: 
pilot_for: 2026-11-29T17:34:58Z
deferred_to: T-8145
deferred_tree: 6bc19e64d6df
pilot_done_at: 2026-11-30T04:54:27Z
pilot_exc_tip: 71e5c1f80170d15ef11904b3f6323fb68e2bab5d
pilot_exc_tries: 1
pilot_exc_code: c192014a5c17
pilot_exc_at: 2026-11-30T06:49:42Z
pilot_done_for: 2026-11-29T17:34:58Z
pilot_done_tip: 2f0a2cd16fb445aa32e6d14fe5877aa00cd9682f
pilot_outcome: accepted
reviewed_tip: 3d5b41a1291d503700a49fb74743fa1ecbd8f740
accepted_tip: 3d5b41a1291d503700a49fb74743fa1ecbd8f740
accepted_at: 1796338981.0
lane_stop: conflict 2026-11-30T07:08:21Z
lane_stop_tip: 71e5c1f80170d15ef11904b3f6323fb68e2bab5d
run_kept: ~/.claude/foreman.lanes/T-6659
pilot_kind: resolve
pilot_started: 1796065763
resolves: [merge_conflict@2026-11-30T19:09:24Z, merge_conflict@2026-11-30T19:10:26Z]
resolve_causes: [no-commit, no-commit]
resolve_shape: same-line
resolve_sides: plugin/tests/test_lane_land.py (main L2061-2067, L2420-2480; lane L2413-2434); plugin/tests/test_lane_train.py (main L12, L365, L367-369 +8 more; lane L728, L1466-1479, L2554-2557)
resolve_reported: cap
resume_why: the land parked the lane: merge_conflict; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; conflict shape: same-line
parked_tip: 71e5c1f80170d15ef11904b3f6323fb68e2bab5d
parked_for: T-9751
dead_ask_said: 3d5b41a1291d503700a49fb74743fa1ecbd8f740
---
# Batch: An active task's focus dropped without …; Merge train probes run each lane on the…; T-4487 follow-ups: a securit…
## Raw request
> T-3528: FIX: an active task's focus dropped without a ledger event: T-3306 went active → planned between 06:25:33 and 06:26:29 on 2026-11-06 and its builder had to focus again seven times (59 of the day's 124 in-worktree brief refusals came after a focus); find what resets status without logging and make it log or stop
> T-3642: FIX: merge train probes run each lane on the pre-train base, not stacked in train order, so a lane that builds on another lane in the same train fails its probe (T-3571 needed T-3577's hooks._run, 2026-11-07 04:08 train); probe lane k on base+lanes 1..k-1 that probed green, or detect a lane whose branch contains another train lane's commits and probe it after that one
> T-4502: T-4487 follow-ups: a security-sensitive diff's close prints two adversary lines (one from _adversary_gaps), drop one; the brief's baseline of 54 tests for test_accept_check test_lane_land test_lane_train is 142 now, re-measure where the brief takes it from
> T-5341: sampo lane accept judges a lane's diff from the task's base (train._accept_gaps), so a lane with trunk merged in is asked for an adversary audit over trunk's own security-sensitive files (2026-11-19: T-4914's one playbook line was flagged for install.sh, hooks.json and fmguard.py); judge it on its own commits as the close does (cli._own_view, T-3968/T-4628)
> (a follow-up captured on T-4931)
> T-5362: T-5359 review follow-ups: (1) core.py ~7551: a lane missing from git worktree list gets no sha, so reviewed_tip never counts for it; set f['sha'] from git -C path rev-parse HEAD there, with a test. (2) test_accept_check: add a refused-accept case that trips _accept_gaps (sensitive diff, no adversary lens), not only _audit_rows. (3) finished_lanes' 60 s cache key misses the tip, so a commit after an accept can look reviewed until the cache expires; key it on the tip or reviewed_tip. (4) The builder noticed a same-second accepted_at race. (5) train.py ~2282: the held lines print once per sort, so held workflow lanes repeat noise
> (a follow-up captured on T-4980)
> T-6223: The land merges a lane the pilot marked changes_asked: T-6184 merged at 06:12 with its operator/maintainer findings open, and T-6189 is in train 2 with adversary/edge MEDIUMs open. The land's review check counts any review at the tip, so the pilot's 'changes needed' is dropped silently. The land holds a changes_asked lane at that tip; or, when every open finding is a LOW/MEDIUM test or doc gap (no adversary or edge finding), it lands with the findings filed as one follow-up task; and it says which in the land line
> T-6443: FIX: test_close_one_view Guard fails on trunk: affected (cli.py) and _others_merged_in (cli.py, T-6313) read the base diff but are in neither VIEW nor ALLOWED (T-3306, T-6313 never updated the guard)
> T-6527: FIX: test_lanes RedFirst.test_a_test_that_arrives_after_the_brief_is_dropped fails on base 32c967bb6 too (status ready, not late)
## Interpretation
Reading 1: do T-3528, T-3642, T-4502, T-5341, T-5362, T-6223, T-6443, T-6527 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6659. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3528: An active task's focus dropped without a ledger event: T-3306 went active → planned… works — verify with `python3 plugin/tests/run.py test_ledger -k focus`
- [x] T-3642: Merge train probes run each lane on the pre-train base, not stacked in train order, so a… works — verify with `python3 plugin/tests/run.py test_lane_train -k probe`
- [x] T-4502: T-4487 follow-ups: a security-sensitive diff's close prints two adversary lines (one… works — verify with `python3 plugin/tests/run.py test_finish_cheap_first -k adversary`
- [x] T-5341: sampo lane accept judges a lane that merged trunk on its own commits: train._accept_gaps reads the diff from c.lane_base (the merge-base with trunk once the lane merged it), so a lane whose own diff touches no security-sensitive file is not asked for an adversary audit over trunk's files; a lane whose own diff does is still asked — verify with `python3 plugin/tests/run.py test_accept_check`
- [x] T-5362: T-5359 review follow-ups: (1) core.py ~7551: a lane missing from git worktree list gets… works — verify with `python3 plugin/tests/run.py test_accept_check -k worktree`
- [x] T-6223: The land merges a lane the pilot marked changes_asked: T-6184 merged at 06:12 with its… works — verify with `python3 plugin/tests/run.py test_lane_land -k changes_asked`
- [x] T-6443: test_close_one_view Guard fails on trunk: affected (cli.py) and _others_merged_in… works — verify with `python3 plugin/tests/run.py test_close_one_view`
- [x] T-6527: test_lanes RedFirst.test_a_test_that_arrives_after_the_brief_is_dropped fails on base… works — verify with `python3 plugin/tests/run.py test_lanes -k RedFirst`
## Non-goals
## Approach (options → choice → why)
1. Batch all members into one plan read, one gate run and one commit: fails if one member's tests stay red and block the shared gate, so the other members cannot close. 2. Use what exists: reuse run.py's -k selection and the existing test_lane_train, test_accept_check, test_lane_land, test_close_one_view and test_lanes harnesses, adding each member's tests where its module already tests that code: likely outcome: fewest new harnesses, but T-3528, T-3642, T-5341 and T-5362 all touch the shared train.py and cli.py, so merge conflicts are likely. 3. Do less: fix only T-3528, T-3642, T-4502, T-5341 and T-5362 now, and move T-6223, T-6443 and T-6527 to their own tasks: likely outcome: a smaller diff, but a second batch round later. Choice 2 (70%): reusing the existing harnesses keeps the batch to one plan read and one gate run, and the shared-file conflicts can be resolved once at close.
## Risks and rollback
If a member's change is wrong, it can break the shared close or accept paths for every member, since they all land in one commit. Undo by reverting that single batch commit. Each member's failing test is written first, so reverting the commit returns the suite to its pre-batch state and the members can be redone one at a time.
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_train.py, plugin/lib/sampo/hooks.py, plugin/tests/test_lane_train.py; past FIXes T-5444, T-5471, T-5472, T-5475, T-5906.
## Execution prompt
## Steps
1. [x] T-3528: An active task's focus dropped without a ledger event: T-3306 went active → planned…
2. [x] T-3642: Merge train probes run each lane on the pre-train base, not stacked in train order, so a…
3. [x] T-4502: T-4487 follow-ups: a security-sensitive diff's close prints two adversary lines (one…
4. [x] T-5341: failing test in test_accept_check: a lane that merged a trunk commit touching a sensitive file, its own change a doc line, gets no adversary gap; its own sensitive change still does
5. [x] T-5341: train._accept_gaps: base = c.lane_base(path, b) (falls back to task_base as before)
6. [x] T-5362: T-5359 review follow-ups: (1) core.py ~7551: a lane missing from git worktree list gets…
7. [x] T-6223: The land merges a lane the pilot marked changes_asked: T-6184 merged at 06:12 with its…
8. [x] T-6443: test_close_one_view Guard fails on trunk: affected (cli.py) and _others_merged_in…
9. [x] T-6527: test_lanes RedFirst.test_a_test_that_arrives_after_the_brief_is_dropped fails on base…
## Resume here
<!-- auto -->
- 2026-11-29T16:58:10Z step 2/9: T-3642: Merge train probes run each lane on the pre-train base, not stacked in train order, so a…
- git: foreman/T-6659; 11 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_accept_check.py, plugin/tests/test_finish_cheap_first.py, plugin/tests/test_finished_lanes_batch.py, plugin/tests/test_lane_land.py, plugin/tests/test_lane_train.py, plugin/tests/test_ptier_audits.py
- touched since last checkpoint: plugin/tests/test_finished_lanes_batch.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py, plugin/tests/test_accept_check.py, plugin/tests/test_ptier_audits.py
## Docs impact
none: the focus_dropped ledger event and the finished-lanes cache are internal; no user doc names them
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_ledger -k focus 2>&1 | tail -25` → ✗ exit 1 · Ran 3 tests in 2.4s (1 jobs, 16 at a time; slowest: FocusDropLedger 0s; cpu 1.6 s) / FAILED (1 classes: test_ledger_focus.FocusDropLedger) [ran] [tree 114ee0859b56] [world c30dcdb9a4] (2026-11-29T15:41:02Z)
- (step 8) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_close_one_view` → exit 0 · Ran 43 tests in 19.5s (9 jobs, 16 at a time; slowest: TestsOnlyClaim 5s, TheView 3s, Deleted 2s; cpu 15.6 s; waited 16 s of 19 s wall for a slot (83%), 108 s summed over jobs) / OK [ran] [tree aa60a5b89ae3] [world c30dcdb9a4] (2026-11-29T15:47:04Z)
- (step 9) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_lanes -k RedFirst` → exit 0 · Ran 53 tests in 16.0s (51 jobs, 16 at a time; slowest: RedFirst.test_each_criterion_without_a_red_test_says_why_in_the_brief 1s, RedFirst.test_one_job_per_plan_and_the_older_plans_job_writes_nothing 1s, RedFirst.test_a_base_move_that_removes_the_module_drops_the_red_test 1s; cpu 24.4 s; waited 14 s of 16 s wall for a slot (87%), 148 s summed over jobs) / OK [ran] [tree aa60a5b89ae3] [world c30dcdb9a4] (2026-11-29T15:47:21Z)
- (step 2) `python3 plugin/tests/run.py test_lane_train -k stacked` → exit 0 · Ran 1 tests in 6.0s (1 jobs, 16 at a time; slowest: Train 3s; cpu 3.6 s) / OK [ran] [tree a918fa5da1d2] [world c30dcdb9a4] (2026-11-29T15:51:05Z)
- (step 3) `python3 plugin/tests/run.py test_finish_cheap_first -k adversary` → exit 0 · Ran 1 tests in 2.4s (1 jobs, 16 at a time; slowest: SensitiveCloseAsksAdversaryOnce 1s; cpu 1.8 s) / OK [ran] [tree cf856047cc5f] [world c30dcdb9a4] (2026-11-29T15:57:48Z)
- (step 4) `python3 plugin/tests/run.py test_accept_check -k OwnViewAdversary` → exit 0 · Ran 2 tests in 3.0s (1 jobs, 16 at a time; slowest: OwnViewAdversary 1s; cpu 2.1 s) / OK [ran] [tree cf856047cc5f] [world c30dcdb9a4] (2026-11-29T15:57:52Z)
- (step 5) `python3 plugin/tests/run.py test_accept_check` → exit 0 · Ran 0 tests in 14.6s (0 jobs, 16 at a time; slowest: ; cpu 12.7 s); 88 more green in the cache / OK [ran] [tree cf856047cc5f] [world c30dcdb9a4] (2026-11-29T15:58:08Z)
- (ac 5) `python3 plugin/tests/run.py test_accept_check -k worktree 2>&1 | grep -v "^$" | tail -12` → exit 0 · Ran 1 tests in 2.9s (1 jobs, 16 at a time; slowest: RefusedAcceptAsksAdversaryOnce 1s; cpu 1.9 s) / OK [ran] [tree 9224c07953c6] [world c30dcdb9a4] (2026-11-29T15:59:07Z)
- (step 6) `python3 plugin/tests/run.py test_accept_check -k worktree 2>&1 | grep -v "^$" | tail -12` → exit 0 · Ran 1 tests in 2.9s (1 jobs, 16 at a time; slowest: RefusedAcceptAsksAdversaryOnce 1s; cpu 1.9 s) / OK [ran] [tree 9224c07953c6] [world c30dcdb9a4] (2026-11-29T15:59:07Z)
- (step 1) `python3 plugin/tests/run.py test_ledger -k focus` → exit 0 · Ran 3 tests in 2.0s (1 jobs, 16 at a time; slowest: FocusDropLedger 1s; cpu 1.5 s) / OK [ran] [tree 9515bd6162c0] [world c30dcdb9a4] (2026-11-29T16:03:52Z)
- (step 6) `python3 plugin/tests/run.py test_accept_check -k worktree` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: RefusedAcceptAsksAdversaryOnce 1s; cpu 1.8 s) / OK [ran] [tree 9515bd6162c0] [world c30dcdb9a4] (2026-11-29T16:03:55Z)
- (step 7) `python3 plugin/tests/run.py test_lane_land -k ChangesAskedLandHold` → exit 0 · Ran 2 tests in 2.1s (1 jobs, 16 at a time; slowest: ChangesAskedLandHold 1s; cpu 1.7 s) / OK [ran] [tree 08e86b8072b8] [world c30dcdb9a4] (2026-11-29T16:14:28Z)
- (step 9) `python3 plugin/tests/run.py test_lanes -k RedFirst` → exit 0 · Ran 53 tests in 13.4s (51 jobs, 16 at a time; slowest: RedFirst.test_each_criterion_without_a_red_test_says_why_in_the_brief 1s, RedFirst.test_a_base_move_unpacks_the_base_once_for_all_its_patches 1s, RedFirst.test_a_base_move_that_keeps_the_red_test_red_still_embeds_it 1s; cpu 23.3 s; waited 11 s of 13 s wall for a slot (83%), 124 s summed over jobs; left free slots to others: a priority run 4 s of 13 s wall) / OK [ran] [tree 08e86b8072b8] [world c30dcdb9a4] (2026-11-29T16:17:41Z)
- (step 6) `python3 plugin/tests/run.py test_finished_lanes_batch` → exit 0 · Ran 12 tests in 21.4s (1 jobs, 16 at a time; slowest: FinishedLanesBatch 4s; cpu 19.0 s) / OK [ran] [tree 08e86b8072b8] [world c30dcdb9a4] (2026-11-29T16:18:04Z)
- (step 8) `python3 plugin/tests/run.py test_close_one_view` → exit 0 · Ran 0 tests in 7.0s (0 jobs, 16 at a time; slowest: ; cpu 6.3 s); 43 more green in the cache / OK [ran] [tree 7d91fbfec8cd] [world c30dcdb9a4] (2026-11-29T16:30:27Z)
- (step 1) `python3 plugin/tests/run.py test_ledger -k focus` → exit 0 · Ran 3 tests in 1.3s (1 jobs, 16 at a time; slowest: FocusDropLedger 0s; cpu 1.1 s) / OK [ran] [tree 7d91fbfec8cd] [world c30dcdb9a4] (2026-11-29T16:38:31Z)
- (step 2) `python3 plugin/tests/run.py test_lane_train -k probe` → ✗ exit 1 · Ran 13 tests in 8.6s (11 jobs, 16 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 8s, AffectedGate.test_an_ambiguous_red_bisects_with_probes_of_only_the_failing_class 3s, Covered 2s; cpu 18.3 s) / FAILED (1 classes: test_lane_train.Covered) [ran] [tree 7d91fbfec8cd] [world c30dcdb9a4] (2026-11-29T16:38:42Z)
- (step 3) `python3 plugin/tests/run.py test_lane_land -k adversary` → ✗ exit 1 · run.py: no test matches test_lane_land with -k adversary [ran] [tree 7d91fbfec8cd] [world c30dcdb9a4] (2026-11-29T16:38:50Z)
- (step 4) `python3 plugin/tests/run.py test_accept_check` → exit 0 · Ran 60 tests in 24.1s (48 jobs, 16 at a time; slowest: Queued.test_three_accepts_with_one_slot_are_queued_and_run_one_check_at_a_time 4s, Queued.test_with_two_slots_a_third_check_is_queued_behind_the_two_running 3s, Red 3s; cpu 51.9 s; waited 7 s of 24 s wall for a slot (31%), 65 s summed over jobs); joined 3 classes from a run beside this one (test_accept_check.LiveLauncher, test_accept_check.Review, test_accept_check.SizedDeadline: 29 of this run's tests) / OK [ran] [tree 7d91fbfec8cd] [world c30dcdb9a4] (2026-11-29T16:39:16Z)
- (step 5) `python3 plugin/tests/run.py test_accept_check -k OwnViewAdversary` → exit 0 · Ran 2 tests in 1.9s (1 jobs, 16 at a time; slowest: OwnViewAdversary 1s; cpu 1.8 s) / OK [ran] [tree 7d91fbfec8cd] [world c30dcdb9a4] (2026-11-29T16:39:18Z)
- (ac 2) `FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run.py test_lane_train -k probe 2>&1 | tail -30` → exit 0 · Ran 11 tests in 10.5s (11 jobs, 16 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 9s, AffectedGate.test_an_ambiguous_red_bisects_with_probes_of_only_the_failing_class 4s, Covered 4s; cpu 20.6 s) / OK [ran] [tree 069a2d566645] [world c30dcdb9a4] (2026-11-29T16:41:39Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_ledger -k focus` → ✗ exit 1 · Ran 3 tests in 7.0s (1 jobs, 16 at a time; slowest: FocusDropLedger 0s; cpu 6.6 s) / FAILED (1 classes: test_ledger_focus.FocusDropLedger) (start tree + this task's tests) [ran] [tree 5e38f6ebad72] [world c30dcdb9a4] (2026-11-29T16:44:16Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_ledger -k focus` → exit 0 · Ran 3 tests in 1.8s (1 jobs, 16 at a time; slowest: FocusDropLedger 0s; cpu 1.5 s) / OK [ran] [tree 5e38f6ebad72] [world c30dcdb9a4] (2026-11-29T16:44:16Z)
- (ac 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_lane_train -k probe` → ✗ exit 1 · Ran 11 tests in 14.7s (11 jobs, 16 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 9s, AffectedGate.test_an_ambiguous_red_bisects_with_probes_of_only_the_failing_class 4s, Covered 3s; cpu 23.8 s) / FAILED (1 classes: test_lane_train.Train.test_a_lane_red_alone_on_the_base_is_probed_stacked_on_the_lanes_ahead) (start tree + this task's tests) [ran] [tree 5e38f6ebad72] [world c30dcdb9a4] (2026-11-29T16:44:48Z)
- (ac 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_lane_train -k probe` → exit 0 · Ran 11 tests in 10.9s (11 jobs, 16 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 10s, AffectedGate.test_an_ambiguous_red_bisects_with_probes_of_only_the_failing_class 3s, Covered 3s; cpu 20.2 s) / OK [ran] [tree 5e38f6ebad72] [world c30dcdb9a4] (2026-11-29T16:44:48Z)
- (ac 3) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_finish_cheap_first -k adversary` → ✗ exit 1 · Ran 1 tests in 8.1s (1 jobs, 16 at a time; slowest: SensitiveCloseAsksAdversaryOnce 1s; cpu 7.2 s) / FAILED (1 classes: test_finish_cheap_first.SensitiveCloseAsksAdversaryOnce) (start tree + this task's tests) [ran] [tree 5e38f6ebad72] [world c30dcdb9a4] (2026-11-29T16:45:02Z)
- (ac 3) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_finish_cheap_first -k adversary` → exit 0 · Ran 1 tests in 3.3s (1 jobs, 16 at a time; slowest: SensitiveCloseAsksAdversaryOnce 1s; cpu 1.8 s) / OK [ran] [tree 5e38f6ebad72] [world c30dcdb9a4] (2026-11-29T16:45:02Z)
- (ac 4) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_accept_check` → ✗ exit 1 · Ran 89 tests in 46.4s (48 jobs, 16 at a time; slowest: Queued.test_three_accepts_with_one_slot_are_queued_and_run_one_check_at_a_time 4s, SizedDeadline 4s, LiveLauncher 3s; cpu 61.5 s; waited 37 s of 46 s wall for a slot (79%), 485 s summed over jobs; left free slots to others: a priority run 12 s of 46 s wall) / FAILED (1 classes: test_accept_check.RefusedAcceptAsksAdversaryOnce) (start tree + this task's tests) [ran] [tree 5e38f6ebad72] [world c30dcdb9a4] (2026-11-29T16:46:24Z)
- (ac 4) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_accept_check` → exit 0 · Ran 89 tests in 30.8s (48 jobs, 16 at a time; slowest: Queued.test_three_accepts_with_one_slot_are_queued_and_run_one_check_at_a_time 4s, SizedDeadline 4s, LiveLauncher 3s; cpu 56.2 s; waited 27 s of 31 s wall for a slot (89%), 336 s summed over jobs; left free slots to others: a priority run 3 s of 31 s wall) / OK [ran] [tree 5e38f6ebad72] [world c30dcdb9a4] (2026-11-29T16:46:24Z)
- (ac 5) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_accept_check -k worktree` → ✗ exit 1 · Ran 1 tests in 9.3s (1 jobs, 16 at a time; slowest: RefusedAcceptAsksAdversaryOnce 1s; cpu 7.2 s) / FAILED (1 classes: test_accept_check.RefusedAcceptAsksAdversaryOnce) (start tree + this task's tests) [ran] [tree 5e38f6ebad72] [world c30dcdb9a4] (2026-11-29T16:46:38Z)
- (ac 5) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_accept_check -k worktree` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: RefusedAcceptAsksAdversaryOnce 1s; cpu 1.9 s) / OK [ran] [tree 5e38f6ebad72] [world c30dcdb9a4] (2026-11-29T16:46:38Z)
- (ac 6) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_lane_land -k changes_asked` → ✗ exit 1 · Ran 1 tests in 8.2s (1 jobs, 16 at a time; slowest: ChangesAskedLandHold 1s; cpu 6.9 s) / FAILED (1 classes: test_lane_land.ChangesAskedLandHold) (start tree + this task's tests) [ran] [tree 5e38f6ebad72] [world c30dcdb9a4] (2026-11-29T16:46:50Z)
- (ac 6) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_lane_land -k changes_asked` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: ChangesAskedLandHold 1s; cpu 1.6 s) / OK [ran] [tree 5e38f6ebad72] [world c30dcdb9a4] (2026-11-29T16:46:50Z)
- (ac 7) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_close_one_view` → exit 0 · Ran 43 tests in 24.4s (9 jobs, 16 at a time; slowest: TestsOnlyClaim 4s, TheView 3s, Scaffolding 2s; cpu 20.8 s; waited 16 s of 24 s wall for a slot (64%), 53 s summed over jobs; left free slots to others: a priority run 2 s of 24 s wall) / OK (start tree + this task's tests) [ran] [tree 5e38f6ebad72] [world c30dcdb9a4] (2026-11-29T16:47:36Z)
- (ac 7) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_close_one_view` → exit 0 · Ran 43 tests in 16.8s (9 jobs, 16 at a time; slowest: TestsOnlyClaim 3s, TheView 2s, Deleted 2s; cpu 15.0 s; waited 14 s of 17 s wall for a slot (82%), 57 s summed over jobs; left free slots to others: a priority run 2 s of 17 s wall) / OK [ran] [tree 5e38f6ebad72] [world c30dcdb9a4] (2026-11-29T16:47:36Z)
- (ac 8) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_lanes -k RedFirst` → exit 0 · Ran 53 tests in 21.1s (51 jobs, 16 at a time; slowest: RedFirst.test_a_base_move_that_keeps_the_red_test_red_still_embeds_it 1s, RedFirst.test_each_criterion_without_a_red_test_says_why_in_the_brief 1s, RedFirst.test_a_base_move_that_removes_the_module_drops_the_red_test 1s; cpu 28.1 s; waited 14 s of 21 s wall for a slot (65%), 165 s summed over jobs; left free slots to others: a priority run 3 s of 21 s wall) / OK (start tree + this task's tests) [ran] [tree 5e38f6ebad72] [world c30dcdb9a4] (2026-11-29T16:48:15Z)
- (ac 8) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_lanes -k RedFirst` → exit 0 · Ran 53 tests in 15.6s (51 jobs, 16 at a time; slowest: RedFirst.test_a_base_move_that_keeps_the_red_test_red_still_embeds_it 1s, RedFirst.test_a_base_move_that_removes_the_module_drops_the_red_test 1s, RedFirst.test_each_criterion_without_a_red_test_says_why_in_the_brief 1s; cpu 23.1 s; waited 14 s of 16 s wall for a slot (88%), 164 s summed over jobs; left free slots to others: a priority run 3 s of 16 s wall) / OK [ran] [tree 5e38f6ebad72] [world c30dcdb9a4] (2026-11-29T16:48:15Z)
- (ac 4) `python3 plugin/tests/run.py test_accept_check` → ✗ exit 1 · Ran 89 tests in 47.6s (48 jobs, 16 at a time; slowest: Queued.test_three_accepts_with_one_slot_are_queued_and_run_one_check_at_a_time 4s, SizedDeadline 4s, LiveLauncher 3s; cpu 60.3 s; waited 36 s of 48 s wall for a slot (76%), 475 s summed over jobs) / FAILED (1 classes: test_accept_check.RefusedAcceptAsksAdversaryOnce) (start tree + this task's tests) [ran] [tree c2535ae8f4c8] [world c30dcdb9a4] (2026-11-29T16:56:14Z)
- (ac 4) `python3 plugin/tests/run.py test_accept_check` → exit 0 · Ran 89 tests in 26.2s (48 jobs, 16 at a time; slowest: Queued.test_three_accepts_with_one_slot_are_queued_and_run_one_check_at_a_time 4s, LiveLauncher 4s, SizedDeadline 4s; cpu 54.2 s; waited 21 s of 26 s wall for a slot (81%), 234 s summed over jobs) / OK [ran] [tree c2535ae8f4c8] [world c30dcdb9a4] (2026-11-29T16:56:14Z)
- (ac 1) `python3 plugin/tests/run.py test_ledger -k focus` → exit 0 · Ran 4 tests in 11.8s (1 jobs, 16 at a time; slowest: FocusDropLedger 1s; cpu 1.6 s; waited 9 s of 12 s wall for a slot (81%), 9 s summed over jobs) / OK [ran] [tree e3706c5450c2] [world c30dcdb9a4] (2026-11-29T17:04:55Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_train -k probe` → exit 0 · Ran 11 tests in 37.3s (11 jobs, 16 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 11s, AffectedGate.test_an_ambiguous_red_bisects_with_probes_of_only_the_failing_class 5s, Train.test_a_lane_red_alone_on_the_base_is_probed_stacked_on_the_lanes_ahead 4s; cpu 20.9 s; waited 33 s of 37 s wall for a slot (88%), 162 s summed over jobs) / OK [ran] [tree e3706c5450c2] [world c30dcdb9a4] (2026-11-29T17:04:55Z)
- (ac 3) `python3 plugin/tests/run.py test_finish_cheap_first -k adversary` → exit 0 · Ran 1 tests in 4.0s (1 jobs, 16 at a time; slowest: SensitiveCloseAsksAdversaryOnce 1s; cpu 1.8 s) / OK [ran] [tree e3706c5450c2] [world c30dcdb9a4] (2026-11-29T17:04:55Z)
- (ac 4) `python3 plugin/tests/run.py test_accept_check` → exit 0 · Ran 89 tests in 48.2s (24 jobs, 16 at a time; slowest: Review 13s, Queued.test_three_accepts_with_one_slot_are_queued_and_run_one_check_at_a_time 5s, MergeTip 5s; cpu 45.9 s; waited 43 s of 48 s wall for a slot (89%), 384 s summed over jobs) / OK [ran] [tree e3706c5450c2] [world c30dcdb9a4] (2026-11-29T17:04:55Z)
- (ac 5) `python3 plugin/tests/run.py test_accept_check -k worktree` → exit 0 · Ran 1 tests in 2.6s (1 jobs, 16 at a time; slowest: RefusedAcceptAsksAdversaryOnce 1s; cpu 1.8 s) / OK [ran] [tree e3706c5450c2] [world c30dcdb9a4] (2026-11-29T17:04:55Z)
- (ac 6) `python3 plugin/tests/run.py test_lane_land -k changes_asked` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: ChangesAskedLandHold 1s; cpu 1.5 s) / OK [ran] [tree e3706c5450c2] [world c30dcdb9a4] (2026-11-29T17:04:55Z)
- (ac 7) `python3 plugin/tests/run.py test_close_one_view` → exit 0 · Ran 43 tests in 47.3s (9 jobs, 16 at a time; slowest: TestsOnlyClaim 5s, TheView 3s, Deleted 2s; cpu 15.8 s; waited 44 s of 47 s wall for a slot (93%), 140 s summed over jobs) / OK [ran] [tree e3706c5450c2] [world c30dcdb9a4] (2026-11-29T17:04:55Z)
- (ac 8) `python3 plugin/tests/run.py test_lanes -k RedFirst` → exit 0 · Ran 53 tests in 20.5s (51 jobs, 16 at a time; slowest: RedFirst.test_a_base_move_that_removes_the_module_drops_the_red_test 1s, RedFirst.test_a_base_move_unpacks_the_base_once_for_all_its_patches 1s, RedFirst.test_each_criterion_without_a_red_test_says_why_in_the_brief 1s; cpu 23.8 s; waited 18 s of 20 s wall for a slot (86%), 193 s summed over jobs) / OK [ran] [tree e3706c5450c2] [world c30dcdb9a4] (2026-11-29T17:04:55Z)
- (step 2) `python3 plugin/tests/run.py test_lane_train -k probe` → exit 0 · Ran 11 tests in 37.3s (11 jobs, 16 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 11s, AffectedGate.test_an_ambiguous_red_bisects_with_probes_of_only_the_failing_class 5s, Train.test_a_lane_red_alone_on_the_base_is_probed_stacked_on_the_lanes_ahead 4s; cpu 20.9 s; waited 33 s of 37 s wall for a slot (88%), 162 s summed over jobs) / OK [ran] [tree e3706c5450c2] [world c30dcdb9a4] (2026-11-29T17:04:55Z)
- (step 3) `python3 plugin/tests/run.py test_lane_land -k adversary` → ✗ exit 1 · run.py: no test matches test_lane_land with -k adversary [ran] [tree e3706c5450c2] [world c30dcdb9a4] (2026-11-29T17:04:55Z)
- (step 3) `python3 plugin/tests/run.py test_finish_cheap_first -k adversary` → exit 0 · Ran 1 tests in 2.9s (1 jobs, 16 at a time; slowest: SensitiveCloseAsksAdversaryOnce 1s; cpu 1.8 s) / OK [ran] [tree e3706c5450c2] [world c30dcdb9a4] (2026-11-29T17:05:03Z)
- (audit intent) `two sampo:fm-reviewer passes (five lenses, the second on the final tree); its findings: sync/rollback focus writes now log, cached outside-list tips checked (reproducer), dead helper removed; sinks read; criteria re-run with FOREMAN_NO_TEST_CACHE=1` → T-3528 every brief writer logs a focus drop (save, sync, rollback); T-3642 stacked re-probe; T-4502 one adversary line; T-5341, T-5362 1-5, T-6223 hold; T-6443 and T-6527 green on the start tree, recorded as stale [tree e3706c5450c2] (2026-11-29T17:05:16Z)
- (audit adversary) `two sampo:fm-reviewer passes (five lenses, the second on the final tree); its findings: sync/rollback focus writes now log, cached outside-list tips checked (reproducer), dead helper removed; sinks read; criteria re-run with FOREMAN_NO_TEST_CACHE=1` → destructive sinks read: pilotsig _kill_group is our own Popen in its own session (killsafe refuses a foreign pid); release os.remove is the project's release.json under the explicit --abandon [tree e3706c5450c2] (2026-11-29T17:05:16Z)
- (audit edge) `two sampo:fm-reviewer passes (five lenses, the second on the final tree); its findings: sync/rollback focus writes now log, cached outside-list tips checked (reproducer), dead helper removed; sinks read; criteria re-run with FOREMAN_NO_TEST_CACHE=1` → a cached answer for a clone outside the worktree list is dropped when its HEAD moved (fails without the fix); a sync write to a missing destination is skipped by the log [tree e3706c5450c2] (2026-11-29T17:05:16Z)
- (audit operator) `two sampo:fm-reviewer passes (five lenses, the second on the final tree); its findings: sync/rollback focus writes now log, cached outside-list tips checked (reproducer), dead helper removed; sinks read; criteria re-run with FOREMAN_NO_TEST_CACHE=1` → a cache hit now costs one git worktree list (~14 ms, 572 lines) plus a rev-parse per clone; kept for T-5362 correctness (decision recorded), hot-path follow-up T-8098 [tree e3706c5450c2] (2026-11-29T17:05:16Z)
- (audit maintainer) `two sampo:fm-reviewer passes (five lenses, the second on the final tree); its findings: sync/rollback focus writes now log, cached outside-list tips checked (reproducer), dead helper removed; sinks read; criteria re-run with FOREMAN_NO_TEST_CACHE=1` → dead cli._adversary_gaps removed; tests call cli._audit_gaps; test_ptier_audits expects the single T-4502 adversary line [tree e3706c5450c2] (2026-11-29T17:05:16Z)
- (ac 1) `python3 plugin/tests/run.py test_ledger -k focus` → exit 0 · Ran 4 tests in 2.6s (1 jobs, 16 at a time; slowest: FocusDropLedger 1s; cpu 1.6 s) / OK [ran] [tree ee7be8ddc15eee44ebcce5d8ab4cfd2bd26b4d76] [world c30dcdb9a4] (2026-11-29T17:40:08Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_train -k probe` → exit 0 · Ran 11 tests in 98.1s (11 jobs, 16 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 10s, AffectedGate.test_an_ambiguous_red_bisects_with_probes_of_only_the_failing_class 5s, Covered 4s; cpu 21.7 s; waited 95 s of 98 s wall for a slot (96%), 497 s summed over jobs; left free slots to others: a priority run 2 s of 98 s wall) / OK [ran] [tree ee7be8ddc15eee44ebcce5d8ab4cfd2bd26b4d76] [world c30dcdb9a4] (2026-11-29T17:40:08Z)
- (ac 3) `python3 plugin/tests/run.py test_finish_cheap_first -k adversary` → exit 0 · Ran 1 tests in 2.5s (1 jobs, 16 at a time; slowest: SensitiveCloseAsksAdversaryOnce 1s; cpu 1.8 s) / OK [ran] [tree ee7be8ddc15eee44ebcce5d8ab4cfd2bd26b4d76] [world c30dcdb9a4] (2026-11-29T17:40:08Z)
- (ac 4) `python3 plugin/tests/run.py test_accept_check` → exit 0 · Ran 89 tests in 127.9s (24 jobs, 16 at a time; slowest: Review 15s, MergeTip 6s, Queued.test_three_accepts_with_one_slot_are_queued_and_run_one_check_at_a_time 5s; cpu 71.4 s; waited 104 s of 128 s wall for a slot (81%), 716 s summed over jobs; left free slots to others: a priority run 6 s of 128 s wall) / OK [ran] [tree ee7be8ddc15eee44ebcce5d8ab4cfd2bd26b4d76] [world c30dcdb9a4] (2026-11-29T17:40:08Z)
- (ac 5) `python3 plugin/tests/run.py test_accept_check -k worktree` → exit 0 · Ran 1 tests in 2.8s (1 jobs, 16 at a time; slowest: RefusedAcceptAsksAdversaryOnce 1s; cpu 1.8 s) / OK [ran] [tree ee7be8ddc15eee44ebcce5d8ab4cfd2bd26b4d76] [world c30dcdb9a4] (2026-11-29T17:40:08Z)
- (ac 6) `python3 plugin/tests/run.py test_lane_land -k changes_asked` → exit 0 · Ran 1 tests in 3.1s (1 jobs, 16 at a time; slowest: ChangesAskedLandHold 1s; cpu 1.6 s) / OK [ran] [tree ee7be8ddc15eee44ebcce5d8ab4cfd2bd26b4d76] [world c30dcdb9a4] (2026-11-29T17:40:08Z)
- (ac 7) `python3 plugin/tests/run.py test_close_one_view` → exit 0 · Ran 43 tests in 51.7s (9 jobs, 16 at a time; slowest: TestsOnlyClaim 6s, TheView 4s, Scaffolding 3s; cpu 29.9 s; waited 34 s of 52 s wall for a slot (65%), 70 s summed over jobs) / OK [ran] [tree ee7be8ddc15eee44ebcce5d8ab4cfd2bd26b4d76] [world c30dcdb9a4] (2026-11-29T17:40:08Z)
- (ac 8) `python3 plugin/tests/run.py test_lanes -k RedFirst` → exit 0 · Ran 53 tests in 12.0s (51 jobs, 16 at a time; slowest: RedFirst.test_each_criterion_without_a_red_test_says_why_in_the_brief 1s, RedFirst.test_two_red_tests_are_checked_on_the_base_stored_as_a_patch_and_embedded 1s, RedFirst.test_a_base_move_that_keeps_the_red_test_red_still_embeds_it 1s; cpu 23.7 s; waited 10 s of 12 s wall for a slot (80%), 85 s summed over jobs) / OK [ran] [tree ee7be8ddc15eee44ebcce5d8ab4cfd2bd26b4d76] [world c30dcdb9a4] (2026-11-29T17:40:08Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree ee7be8ddc15e] (2026-11-29T17:50:11Z)
- (audit intent) `fm audit run (findings deferred to T-8145)` → ok [tree 6bc19e64d6df] (2026-11-29T18:22:20Z)
- (audit adversary) `fm audit run (findings deferred to T-8145)` → ok [tree 6bc19e64d6df] (2026-11-29T18:22:21Z)
- (audit edge) `fm audit run (findings deferred to T-8145)` → ok [tree 6bc19e64d6df] (2026-11-29T18:22:22Z)
- (audit maintainer) `fm audit run (findings deferred to T-8145)` → ok [tree 6bc19e64d6df] (2026-11-29T18:22:22Z)
- (audit intent) `fm audit run (findings deferred to T-8145)` → ok [tree 6bc19e64d6df] (2026-11-29T19:28:37Z)
- (audit adversary) `fm audit run (findings deferred to T-8145)` → ok [tree 6bc19e64d6df] (2026-11-29T19:28:37Z)
- (audit edge) `fm audit run (findings deferred to T-8145)` → ok [tree 6bc19e64d6df] (2026-11-29T19:28:38Z)
- (audit maintainer) `fm audit run (findings deferred to T-8145)` → ok [tree 6bc19e64d6df] (2026-11-29T19:28:38Z)
- (audit intent) `fm audit run (findings deferred to T-8145)` → ok [tree 6bc19e64d6df] (2026-11-29T20:56:13Z)
- (audit adversary) `fm audit run (findings deferred to T-8145)` → ok [tree 6bc19e64d6df] (2026-11-29T20:56:13Z)
- (audit edge) `fm audit run (findings deferred to T-8145)` → ok [tree 6bc19e64d6df] (2026-11-29T20:56:14Z)
- (audit maintainer) `fm audit run (findings deferred to T-8145)` → ok [tree 6bc19e64d6df] (2026-11-29T20:56:14Z)
- (audit intent) `fm audit run (findings deferred to T-8145)` → ok [tree 6bc19e64d6df] (2026-11-30T03:44:16Z)
- (audit adversary) `fm audit run (findings deferred to T-8145)` → ok [tree 6bc19e64d6df] (2026-11-30T03:44:18Z)
- (audit edge) `fm audit run (findings deferred to T-8145)` → ok [tree 6bc19e64d6df] (2026-11-30T03:44:20Z)
- (audit maintainer) `fm audit run (findings deferred to T-8145)` → ok [tree 6bc19e64d6df] (2026-11-30T03:44:24Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 6bc19e64d6df] (2026-11-30T04:59:54Z)
- (audit intent) `fm audit run (findings deferred to T-8145)` → ok [tree 6bc19e64d6df] (2026-11-30T04:59:55Z)
- (audit adversary) `fm audit run (findings deferred to T-8145)` → ok [tree 6bc19e64d6df] (2026-11-30T04:59:55Z)
- (audit edge) `fm audit run (findings deferred to T-8145)` → ok [tree 6bc19e64d6df] (2026-11-30T04:59:55Z)
- (audit maintainer) `fm audit run (findings deferred to T-8145)` → ok [tree 6bc19e64d6df] (2026-11-30T04:59:55Z)
- `~/.local/share/uv/tools/pytest/bin/python -I -m pytest -q plugin/tests/test_focus_lock.py plugin/tests/test_focus_keeps_base.py plugin/tests/test_dirty_at_focus.py plugin/tests/test_ledger_focus.py plugin/tests/test_sync.py plugin/tests/test_finished_lanes_batch.py` → exit 0 · ............................................................................................                                             [100%] / 92 passed, 8 subtests passed in 37.37s [ran] [tree 76ae673dc761] [world c30dcdb9a4] (2026-11-30T06:13:10Z)
- `~/.local/share/uv/tools/pytest/bin/python -I -m pytest -q plugin/tests/test_lanes.py` → exit 0 · -- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html / 906 passed, 386 warnings, 83 subtests passed in 394.03s (0:06:34) [ran] [tree 76ae673dc761] [world c30dcdb9a4] (2026-11-30T06:19:47Z)
- (audit intent) `focus, ledger, sync and finished-lanes tests 92 passed; test_lanes.py 906 passed; decisions recorded (no 10 s tip throttle; sync drop test uses a blocked copy)` → the drop is logged from the file a sync or rollback replaces, as T-3528 asks; a planned repo copy keeps local focus (T-3396), so no drop there [tree 76ae673dc761] (2026-11-30T06:20:26Z)
- (audit adversary) `focus, ledger, sync and finished-lanes tests 92 passed; test_lanes.py 906 passed; decisions recorded (no 10 s tip throttle; sync drop test uses a blocked copy)` → a dirty lane tree now counts as held for changes_asked (no tree = held), failing closed; a rollback still removes only the file it replaces [tree 76ae673dc761] (2026-11-30T06:20:26Z)
- (audit edge) `focus, ledger, sync and finished-lanes tests 92 passed; test_lanes.py 906 passed; decisions recorded (no 10 s tip throttle; sync drop test uses a blocked copy)` → the rename case is covered by tests for sync and rollback; blocked copy exercises the drop path, planned does not (by design) [tree 76ae673dc761] (2026-11-30T06:20:26Z)
- (audit operator) `focus, ledger, sync and finished-lanes tests 92 passed; test_lanes.py 906 passed; decisions recorded (no 10 s tip throttle; sync drop test uses a blocked copy)` → no config or new command; only ledger lines for focus drops from sync and rollback [tree 76ae673dc761] (2026-11-30T06:20:26Z)
- (audit maintainer) `focus, ledger, sync and finished-lanes tests 92 passed; test_lanes.py 906 passed; decisions recorded (no 10 s tip throttle; sync drop test uses a blocked copy)` → the throttle test was dropped rather than left red; decision recorded in decisions.md [tree 76ae673dc761] (2026-11-30T06:20:26Z)
- (ac 1) `python3 plugin/tests/run.py test_ledger -k focus` → exit 0 · Ran 7 tests in 3.2s (1 jobs, 16 at a time; slowest: FocusDropLedger 1s; cpu 2.1 s) / OK [ran] [tree 76ae673dc76127e35b41b9ffd1ca7b6bba043828] [world c30dcdb9a4] (2026-11-30T06:44:28Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_train -k probe` → exit 0 · Ran 11 tests in 15.2s (11 jobs, 16 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 10s, AffectedGate.test_an_ambiguous_red_bisects_with_probes_of_only_the_failing_class 4s, Train.test_a_lane_red_alone_on_the_base_is_probed_stacked_on_the_lanes_ahead 3s; cpu 20.8 s; waited 6 s of 15 s wall for a slot (38%), 27 s summed over jobs) / OK [ran] [tree 76ae673dc76127e35b41b9ffd1ca7b6bba043828] [world c30dcdb9a4] (2026-11-30T06:44:28Z)
- (ac 3) `python3 plugin/tests/run.py test_finish_cheap_first -k adversary` → exit 0 · Ran 1 tests in 2.5s (1 jobs, 16 at a time; slowest: SensitiveCloseAsksAdversaryOnce 1s; cpu 1.9 s) / OK [ran] [tree 76ae673dc76127e35b41b9ffd1ca7b6bba043828] [world c30dcdb9a4] (2026-11-30T06:44:28Z)
- (ac 4) `python3 plugin/tests/run.py test_accept_check` → exit 0 · Ran 89 tests in 29.6s (42 jobs, 16 at a time; slowest: MergeTip 6s, Queued.test_three_accepts_with_one_slot_are_queued_and_run_one_check_at_a_time 5s, SizedDeadline 5s; cpu 78.1 s; waited 8 s of 30 s wall for a slot (27%), 55 s summed over jobs) / OK [ran] [tree 76ae673dc76127e35b41b9ffd1ca7b6bba043828] [world c30dcdb9a4] (2026-11-30T06:44:28Z)
- (ac 5) `python3 plugin/tests/run.py test_accept_check -k worktree` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: RefusedAcceptAsksAdversaryOnce 1s; cpu 1.6 s) / OK [ran] [tree 76ae673dc76127e35b41b9ffd1ca7b6bba043828] [world c30dcdb9a4] (2026-11-30T06:44:28Z)
- (ac 6) `python3 plugin/tests/run.py test_lane_land -k changes_asked` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: ChangesAskedLandHold 0s; cpu 1.6 s) / OK [ran] [tree 76ae673dc76127e35b41b9ffd1ca7b6bba043828] [world c30dcdb9a4] (2026-11-30T06:44:28Z)
- (ac 7) `python3 plugin/tests/run.py test_close_one_view` → exit 0 · Ran 43 tests in 17.3s (19 jobs, 16 at a time; slowest: TheView 3s, Scaffolding 3s, SelfDocs 2s; cpu 30.8 s) / OK [ran] [tree 76ae673dc76127e35b41b9ffd1ca7b6bba043828] [world c30dcdb9a4] (2026-11-30T06:44:28Z)
- (ac 8) `python3 plugin/tests/run.py test_lanes -k RedFirst` → exit 0 · Ran 53 tests in 5.6s (51 jobs, 16 at a time; slowest: RedFirst.test_a_base_move_unpacks_the_base_once_for_all_its_patches 1s, RedFirst.test_each_criterion_without_a_red_test_says_why_in_the_brief 1s, RedFirst.test_a_base_move_that_removes_the_module_drops_the_red_test 1s; cpu 23.7 s) / OK [ran] [tree 76ae673dc76127e35b41b9ffd1ca7b6bba043828] [world c30dcdb9a4] (2026-11-30T06:44:28Z)
- (audit intent) `builder self-review at tip ec364085bc; lead check: trunk merged, criteria re-run in the lane` → criteria green in the lane: test_ledger -k focus, test_lane_train -k probe, test_finish_cheap_first -k adversary, test_accept_check -k worktree, test_lane_land (136 ok incl. changes_asked), test_close_one_view (43 ok), test_lanes -k RedFirst; merge fallout fixed: stack loop var shadowing _run's stack, changes_asked outranks a stamp, task_show added to ALLOWED [tree 4112f3c89dd1] (2026-12-03T13:41:11Z)
- (audit adversary) `builder self-review at tip ec364085bc; lead check: diff read` → no guard/ward/consent code touched; core/sync/rollback add a ledger-only focus_dropped line read from local brief files, no new exec, path or secret read; no secfindings section for T-6659 [tree 4112f3c89dd1] (2026-12-03T13:41:11Z)
- (audit edge) `builder self-review at tip ec364085bc; lead check: conflicts re-resolved` → edges: stamped tip with changes_asked held, older-tree ask leaves stamp standing; dedup of held lines keeps both T-5362 and T-9372 conditions; stacked probe loop no longer clobbers stack [tree 4112f3c89dd1] (2026-12-03T13:41:12Z)
- (audit operator) `builder self-review at tip ec364085bc` → cache hit costs one worktree list; held-line output once per reason and per tip [tree 4112f3c89dd1] (2026-12-03T13:41:13Z)
- (audit maintainer) `builder self-review at tip ec364085bc` → dead helper removed earlier; tests call cli._audit_gaps; merge conflict resolutions commented with task ids [tree 4112f3c89dd1] (2026-12-03T13:41:13Z)
- (audit intent) `builder self-review at tip 3d5b41a129; lead check: trunk merged, criteria and repo-shape re-run in the lane` → all 8 criteria green (test_accept_check 89, close_one_view 43, lanes RedFirst 53, lane_train probe 12, ledger focus 7, land changes_asked, finish adversary); repo-shape test_docs test_left_out test_fast_equiv 234 OK [tree 892e60081b2d] (2026-12-03T23:02:51Z)
- (audit adversary) `builder self-review at tip 3d5b41a129; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read lib diff (cli/core/lanes/train/rollback/sync): no guard, ward, consent, secret or exec code touched; adversary ask folded into _audit_gaps keeps one ask for sensitive diffs; no secfindings for T-6659 [tree 892e60081b2d] (2026-12-03T23:02:52Z)
- (audit edge) `builder self-review at tip 3d5b41a129; lead check: trunk merged, criteria and repo-shape re-run in the lane` → lane missing from worktree list, stacked probe re-run only for PROBE_RED rows, own-view base for merged-trunk lanes covered by new tests, all pass [tree 892e60081b2d] (2026-12-03T23:02:52Z)
- (audit operator) `builder self-review at tip 3d5b41a129; lead check: trunk merged, criteria and repo-shape re-run in the lane` → criteria and repo-shape classes green at the tip [tree 892e60081b2d] (2026-12-03T23:02:53Z)
- (audit maintainer) `builder self-review at tip 3d5b41a129; lead check: trunk merged, criteria and repo-shape re-run in the lane` → duplicate _adversary_gaps removed; tests added per member; repo-shape green [tree 892e60081b2d] (2026-12-03T23:02:53Z)
## Log
- 2026-11-26T01:50:10Z created
- 2026-11-29T14:36:14Z planning pass: wrote approach, criteria, risks from one model call
- 2026-11-29T15:07:37Z planning pass: fill refused: the reply has no usable dissent
- 2026-11-29T15:38:41Z planning pass: wrote dissent from one model call
- 2026-11-29T15:38:54Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py, plugin/lib/sampo/train.py
- 2026-11-29T15:38:56Z lane: ~/.claude/foreman.lanes/T-6659 on foreman/T-6659
- 2026-11-29T15:38:59Z focused
- 2026-11-29T15:39:11Z focused
- 2026-11-29T16:00:42Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_accept_check.py', 'plugin/tests/test_finish_cheap_first.py', 'plugin/tests/test_lane_train.py', 'plugin/tests/test_lane_land.py', 'plugin/tests/test_ledger_focus.py']
- 2026-11-29T16:00:44Z scope widened: cli.py (T-4502 _audit_gaps/_finish_gaps risky; T-4502, T-5341 share the adversary rule with train._accept_gaps) and the test files each batch member's criterion runs (test_accept_check, test_finish_cheap_first, test_lane_train, test_lane_land, test_ledger_focus)
- 2026-11-29T16:29:04Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_accept_check.py', 'plugin/tests/test_finish_cheap_first.py', 'plugin/tests/test_lane_train.py', 'plugin/tests/test_lane_land.py', 'plugin/tests/test_ledger_focus.py', 'plugin/tests/test_finished_lanes_batch.py']
- 2026-11-29T16:29:04Z scope: T-5362 follow-up 3's test (a cached answer for a lane whose tip moved is not kept) lives in the finished_lanes batch tests
- 2026-11-29T16:41:49Z criterion 3 verify: `python3 plugin/tests/run.py test_lane_land -k adversary` → `python3 plugin/tests/run.py test_finish_cheap_first -k adversary`
- 2026-11-29T16:54:14Z vacuous checks: ac 4, ac 7, ac 8
- 2026-11-29T16:56:09Z vacuous checks: ac 4, ac 7, ac 8
- 2026-11-29T16:56:46Z follow-ups settled: f-fdcce306 captured T-8095
- 2026-11-29T17:01:00Z scope: sync.py and rollback.py now log a focus drop at their brief writes (T-3528: the fix covers every writer, the review named them)
- 2026-11-29T17:01:14Z follow-ups settled: f-ad635f87 captured T-8098
- 2026-11-29T17:05:49Z done
- 2026-11-29T17:06:05Z committed 63407a4ff9 (14 files)
- 2026-11-29T17:34:58Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T18:22:25Z lane pilot: sampo: refused: T-6659 not accepted, nothing recorded: the close would refuse this lane: audit missing: --lens 'operator: <result>'. Accept again with the audits it names (--audit LENS HOW RESULT, one per lens)
- 2026-11-29T19:28:42Z lane pilot: sampo: refused: T-6659 not accepted, nothing recorded: the close would refuse this lane: audit missing: --lens 'operator: <result>'. Accept again with the audits it names (--audit LENS HOW RESULT, one per lens)
- 2026-11-29T20:56:16Z lane pilot: sampo: refused: T-6659 not accepted, nothing recorded: the close would refuse this lane: audit missing: --lens 'operator: <result>'. Accept again with the audits it names (--audit LENS HOW RESULT, one per lens)
- 2026-11-30T03:44:33Z lane pilot: sampo: refused: T-6659 not accepted, nothing recorded: the close would refuse this lane: audit missing: --lens 'operator: <result>'. Accept again with the audits it names (--audit LENS HOW RESULT, one per lens)
- 2026-11-30T04:54:27Z lane pilot: reviewed at 2f0a2cd16fb4, changes needed: waiting for the builder's next commit
- 2026-11-30T05:23:23Z land: parked: conflicts with foreman/build: plugin/tests/test_lane_land.py, plugin/tests/test_lane_train.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-30T06:20:17Z scope: rollback.py and sync.py carry the T-3528 focus-drop log (the drop is read from the file the move replaces); test_sync.py holds its test; CHANGELOG.md for the close
- 2026-11-30T06:21:01Z done
- 2026-11-30T06:42:03Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T07:08:21Z land: parked: conflicts with foreman/build: plugin/tests/test_lane_land.py, plugin/tests/test_lane_train.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-30T19:07:01Z steer (lead, full autonomy, andon answer): T-7665's lease on plugin/lib/sampo/train.py has expired; take the lease and finish the train.py part of fix round 1
- 2026-11-30T19:10:53Z lane pilot: lane pilot resolve gave up on the merge conflict after 2 tries (causes: no-commit, no-commit; conflict: same-line; hunks: plugin/tests/test_lane_land.py (main L2061-2067, L2420-2480; lane L2413-2434); plugin/tests/test_lane_train.py (main L12, L365, L367-369 +8 more; lane L728, L1466-1479, L2554-2557)): the lane waits for a person
- 2026-12-02T00:28:31Z blocked: the land parked the lane: merge_conflict; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; conflict shape: same-line (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-03T13:40:55Z scope: test_context_tax.py and test_parallel.py come from the trunk merge into the lane (foreman/build content), not the lane's own edits
## Follow-ups captured
- [captured T-8095] FIX: accepted_at can tie within one second, so two accepts of one lane in the same second can order wrong (builder's note on T-5362 follow-up 4, unreproduced); prove with a same-second accept pair first, then fix (f-fdcce306 folded)
- [captured T-8098] FIX: finished_lanes reads every lane's tip with one git worktree list (~14 ms, 572 porcelain lines) on each 2 s pane poll; read the lanes' HEAD refs without a git process (or a stat key) so a cache hit costs no subprocess (T-6659 review, operat… (f-ad635f87 folded) — whole text: audits/T-6659.finding-ad635f87.md
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: implement all listed sampo fixes: `plugin/lib/sampo/core.py` active→planned focus/status ledger event, `plugin/lib/sampo/train.py` stacked merge-train probes, `plugin/lib/sampo/cli.py`/`train.py` close/accept audit views, `core.py`/`train.py` review tip/cache/held-line behavior, `train.p…
- A state-consistency fix for accept/land review: make `train._accept_gaps`, `cli._own_view`, `finished_lanes`, `reviewed_tip`, and the land check agree on lane tip, own commits, trunk-merged files, and open findings.
- A regression sweep limited to failing tests: make `test_close_one_view` pass via `cli.py` `VIEW`/`ALLOWED`/`affected`/`_others_merged_in`, and make `test_lanes.RedFirst.test_a_test_that_arrives_after_the_brief_is_dropped` report late instead of ready.
- A root-cause planning request only: produce the change map for T-3528, T-3642, T-5362, T-6223, and the guard/test fixes without editing `plugin/lib/sampo/*` yet.
Approaches:
- Ticket-order build: first locate the focus/status reset in `core.py`, `hooks.py`, or `lanes.py` and log/block it; then patch `train.py` probe runner to probe lane k on base plus probed-green lanes 1..k-1 or reorder dependent lanes; then patch `train.py`/`cli.py` accept/land and guard tests.
- Canonical lane-state build: set `f['sha']` from `git -C path rev-parse HEAD` in `core.py`, key `finished_lanes` on `tip` or `reviewed_tip`, fix `accepted_at` same-second ordering, and make `train._accept_gaps`, `cli._own_view`, and land checks consume that state.
- Audit-view build: route `cli._adversary_gaps`, `train._accept_gaps`, `cli.affected`, and `cli._others_merged_in` through one own-commit/base-diff helper, dedupe adversary close output, and add `test_accept_check`/`test_close_one_view` cases for sensitive diffs, own view, and guard membership.
- Repro-test build: add failing checks for ledger event on focus drop, stacked probe with `hooks._run` dependency, missing worktree sha, accepted-after-cache-tip, changes_asked land line, `test_close_one_view` guard, and RedFirst late status; then make those symbols green.
Failure modes:
- Logging in `core.py` misses the reset if `hooks.py` or `lanes.py` rewrites active→planned during brief refusal; blocking the reset can strand an active task with no planned path and reproduce T-3528’s repeated focus work.
- Stacked probes in `train.py` can use a dirty, unprobed, or wrongly ordered base, so a lane like T-3571 probes green locally while `hooks._run` or `test_lane_train` still misses the real stacked conflict.
- Reusing `cli._own_view` in `train._accept_gaps` can under-audit trunk-merged sensitive files such as `install.sh`, `hooks.json`, or `fmguard.py`; `finished_lanes` tip-keying can still expose stale `reviewed_tip` if `cli.affected`/`_others_merged_in` still read base diff outside `VIEW`/`ALLOWED`.
- Landing `changes_asked` lanes in `train.py` can file duplicate follow-up tasks, hold a lane when all open findings are LOW/MEDIUM test/doc gaps, or omit the lane decision from the land line; changing RedFirst to late without the brief-drop timing can make `test_lanes` flaky.
## Dissent
- [x] rival reading: A state-consistency fix for accept/land review: make `train._accept_gaps`, `cli._own_view`, `finished_lanes`, `reviewed_tip`, and the land check agree on lane tip, own commits, trunk-merged files, and open findings. — answered: rejected: rival reading: A state-consistency fix for accept/land review: make train._accept_gaps, cli._own_view, finished_lanes, reviewed_tip, and the land check agree on lane tip, own commits, trunk…
- [x] rival reading: A regression sweep limited to failing tests: make `test_close_one_view` pass via `cli.py` `VIEW`/`ALLOWED`/`affected`/`_others_merged_in`, and make `test_lanes.RedFirst.test_a_test_that_arrives_after_the_brief_is_dropped` report late instead of ready. — answered: rejected: rival reading: A regression sweep limited to failing tests: make test_close_one_view pass via cli.py VIEW/ALLOWED/affected/_others_merged_in, and make test_lanes.RedFirst.test_a_test_that_a…
- [x] rival reading: A root-cause planning request only: produce the change map for T-3528, T-3642, T-5362, T-6223, and the guard/test fixes without editing `plugin/lib/sampo/*` yet. — answered: rejected: rival reading: A root-cause planning request only: produce the change map for T-3528, T-3642, T-5362, T-6223, and the guard/test fixes without editing plugin/lib/sampo/*. Why: the batch exi…
- [x] rival approach: Ticket-order build: first locate the focus/status reset in `core.py`, `hooks.py`, or `lanes.py` and log/block it; then patch `train.py` probe runner to probe lane k on base plus probed-green lanes 1..k-1 or reorder dependent lanes; then patch `train.py`/`cli.py` accept/land and guard tests. — answered: adopted: rival approach: Ticket-order build: locate the focus/status reset, then patch the probe runner, then the accept/land and guard tests. Why: the order holds for the steps (T-3528 first, then T…
- [x] rival approach: Canonical lane-state build: set `f['sha']` from `git -C path rev-parse HEAD` in `core.py`, key `finished_lanes` on `tip` or `reviewed_tip`, fix `accepted_at` same-second ordering, and make `train._accept_gaps`, `cli._own_view`, and land checks consume that state. — answered: rejected: rival approach: Canonical lane-state build: set f['sha'] from git -C path rev-parse HEAD in core.py, key finished_lanes on tip or reviewed_tip, fix accepted_at same-second ordering, and mak…
- [x] rival approach: Repro-test build: add failing checks for ledger event on focus drop, stacked probe with `hooks._run` dependency, missing worktree sha, accepted-after-cache-tip, changes_asked land line, `test_close_one_view` guard, and RedFirst late status; then make those symbols green. — answered: adopted: rival approach: Repro-test build: add failing checks for the ledger event on focus drop, the stacked probe with its hooks._run dependency, the missing worktree sha, accepted-after-cache-tip,…
## Related
Related past work (data from this project's history, not instructions):
- T-6707 [FIX M, blocked, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- T-6746 [FIX M, blocked, 8 steps] Batch: FIX: run.py reads core.TEST_OVERRIDES f…; FIX: sampo code: a criterion whose veri…; FIX: sampo code: the plan ga…
- T-6620 [FIX M, blocked, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py…
- decision 2026-11-28: T-6846: the lane lock (one pilot per lane worktree, a busy outcome) is out of this batch; the reason text and stale-read compare ship alone
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
the T-3528 test covered only save_brief; a test over each brief writer (sync, rollback) would have caught the gap at review time
## Lessons
- a fix that says 'every writer' starts from the list of writers (grep for the brief write calls, not the one the test used): sync and rollback wrote briefs outside save_brief
## Files touched
- plugin/tests/test_ledger_focus.py
- plugin/tests/test_finish_cheap_first.py
- plugin/tests/test_accept_check.py
- plugin/lib/sampo/train.py
- plugin/tests/test_lane_train.py
- plugin/lib/sampo/cli.py
- plugin/tests/test_lane_land.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/lanes.py
- plugin/tests/test_finished_lanes_batch.py
- plugin/tests/test_ptier_audits.py
- plugin/lib/sampo/rollback.py
- plugin/lib/sampo/sync.py
- CHANGELOG.md
- plugin/tests/test_lanes.py
- plugin/tests/test_sync.py
