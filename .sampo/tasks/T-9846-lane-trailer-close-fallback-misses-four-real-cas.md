---
id: T-9846
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_close_fields_trailer.py]
depends_on: []
source: discovered
created: 2026-12-02T02:06:20Z
updated: 2026-12-03T06:50:46Z
asked: derived
planned_by: run-plan
plan_verify: [python3 -m unittest plugin.tests.test_lanes, python3 -m unittest plugin.tests.test_close_fields_trailer]
lane_branch: foreman/T-9846
base: 8fb641ab90345a7f7e90058e32895901b35a202d
base_tree: 4443e5af7b49253ffddd481b4e361a7b09ea6dc5
predict_minutes: 48
predict_attempts: 1
plan0_at: 2026-12-02T06:50:04Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py]
builder_model: haiku
paused_tree: fb631ff82380a9e0143d07932456686a9cd89bee
run_kept: ~/.claude/foreman.lanes/T-9846
parked_tip: 8fb641ab90345a7f7e90058e32895901b35a202d
parked_for: T-10128
inferred_deps: [T-6846, T-8434]
inferred_why: T-6846: named in its request; T-8434: named in its request
---
# Lane-trailer close fallback misses four real cases (T-6846, T-8434, T-7833, T-6620 went to hand closes): batch member ids in a trailer, an id-list subject, a removed lane worktree, builder commits on a resumed merge's second parent
## Raw request
> Lane-trailer close fallback misses four real cases (T-6846, T-8434, T-7833, T-6620 went to hand closes): batch member ids in a trailer, an id-list subject, a removed lane worktree, builder commits on a resumed merge's second parent
## Interpretation
Reading 1: four targeted fixes to the lane-trailer close fallback, one per failing case (batch member trailer, id-list subject, removed lane worktree, resumed-builder merge), each proven by its own test on real-git fixture lanes. Reading 2: one general rewrite of close-field resolution that replaces the fallback wholesale. Reading 1 holds: the brief names four distinct failures, each criterion is a separate test for one case, and the scope is the fallback only.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A trailer whose CHANGELOG or TITLE names the task plus only its batch member ids is accepted for the task; a non-member task id is still refused — verify with `python3 plugin/tests/run.py test_close_fields_trailer -k BatchMemberTrailer`
- [ ] A subject ending in an id list like (T-A, T-B) that holds the task and only batch members derives the changelog — verify with `python3 plugin/tests/run.py test_close_fields_trailer -k IdListSubject`
- [ ] With the lane worktree removed, close fields come from the trunk merge commit's second parent — verify with `python3 plugin/tests/run.py test_close_fields_trailer -k GoneWorktree`
- [ ] Close lines on a resumed builder's branch, merged into the lane by a 'Merge the resumed T-N builder's work' commit, are found by the walk — verify with `python3 plugin/tests/run.py test_close_fields_trailer -k ResumedMerge`
## Non-goals
## Approach (options → choice → why)
1. use what exists: thread also= through _names_task, _older_changelog and close_line in lanes.py, extend the existing trailer and subject readers, and read the trunk merge's second parent when the lane dir is gone; likely outcome: all four cases pass with small diffs to existing helpers. 2. do less: fix only the batch-member trailer and id-list subject cases; fails if: the GoneWorktree and ResumedMerge cases still send T-6620 and T-7833 to hand closes, which is the reported problem. 3. do more: replace the fallback with one resolver that walks the trunk merge graph; fails if: it changes which task ids are accepted or refused for lanes that already close correctly, giving a wide regression surface. Choice 1 (80%): option 1 covers all four criteria with the helpers that already exist, and four separate tests keep each change verifiable; the 20% is that the fixture histories may show a shared cause that needs option 3.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/train.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py, CHANGELOG.md; past FIXes T-5906, T-5907, T-6332, T-6548, T-6559.
## Execution prompt
## Steps
1. [ ] Failing tests in test_close_fields_trailer for the four cases on real-git fixture lanes, shaped like the T-6846, T-8434, T-7833 and T-6620 histories
2. [ ] lanes.py: pass also= into _names_task, _older_changelog and close_line; accept an id-list subject; lane_trailers reads the trunk merge's second parent when the lane dir is gone; walk a resumed-builder merge's second parent  <- CURRENT
## Resume here
<!-- auto -->
- 2026-12-02T06:57:10Z step 2/2: lanes.py: pass also= into _names_task, _older_changelog and close_line; accept an id-list subject; lane_trailers reads the trunk merge's second parent when the lane dir is gone; walk a resumed-builder merge's second parent
- git: foreman/T-9846; 3 uncommitted: plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_close_fields_trailer.py
- touched since last checkpoint: plugin/tests/test_close_fields_trailer.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py
## Docs impact
## Verification evidence
- (step 1) `python3 -m unittest plugin.tests.test_close_fields_trailer.BatchMemberTrailer plugin.tests.test_close_fields_trailer.IdListSubject plugin.tests.test_close_fields_trailer.GoneWorktree plugin.tests.test_close_fields_trailer.ResumedMerge` → ✗ exit 1 · Ran 6 tests in 23.5s (4 jobs, 14 at a time; slowest: ResumedMerge 0s, BatchMemberTrailer 0s, IdListSubject 0s; cpu 6.7 s) / FAILED (4 classes: test_close_fields_trailer.BatchMemberTrailer, test_close_fields_trailer.IdListSubject, test_close_fields_trailer.GoneWorktree, test_close_fields_trailer.ResumedMerge) [ran] [tree e414bc0412a5] [world c30dcdb9a4] (2026-12-02T06:55:48Z)
- (step 2) `python3 -m unittest plugin.tests.test_lanes plugin.tests.test_close_fields_trailer` → ✗ exit 1 · Ran 1076 tests in 327.1s (465 jobs, 14 at a time; slowest: Lanes 183s, BuilderChores 28s, RedFirst 15s; cpu 568.4 s; waited 159 s of 327 s wall for a slot (49%), 1492 s summed over jobs; left free slots to others: a priority run 29 s of 327 s wall) / FAILED (2 classes: test_close_fields_trailer.CloseFieldsTrailer.test_a_lane_whose_tip_carries_no_trailers_is_still_a_hand_close, test_lanes.LaneReexec) [ran] [tree 07512396a102] [world c30dcdb9a4] (2026-12-02T07:13:01Z)
- (ac 1) `python3 plugin/tests/run.py test_close_fields_trailer -k BatchMemberTrailer` → ✗ exit 1 · run.py: no test matches test_close_fields_trailer with -k BatchMemberTrailer [ran] [world c30dcdb9a4] (2026-12-03T06:26:07Z)
- (ac 2) `python3 plugin/tests/run.py test_close_fields_trailer -k IdListSubject` → ✗ exit 1 · run.py: no test matches test_close_fields_trailer with -k IdListSubject [ran] [world c30dcdb9a4] (2026-12-03T06:26:07Z)
- (ac 3) `python3 plugin/tests/run.py test_close_fields_trailer -k GoneWorktree` → ✗ exit 1 · run.py: no test matches test_close_fields_trailer with -k GoneWorktree [ran] [world c30dcdb9a4] (2026-12-03T06:26:07Z)
- (ac 4) `python3 plugin/tests/run.py test_close_fields_trailer -k ResumedMerge` → ✗ exit 1 · run.py: no test matches test_close_fields_trailer with -k ResumedMerge [ran] [world c30dcdb9a4] (2026-12-03T06:26:07Z)
- (ac 1) `python3 plugin/tests/run.py test_close_fields_trailer -k BatchMemberTrailer` → ✗ exit 1 · run.py: no test matches test_close_fields_trailer with -k BatchMemberTrailer [ran] [world c30dcdb9a4] (2026-12-03T06:50:46Z)
- (ac 2) `python3 plugin/tests/run.py test_close_fields_trailer -k IdListSubject` → ✗ exit 1 · run.py: no test matches test_close_fields_trailer with -k IdListSubject [ran] [world c30dcdb9a4] (2026-12-03T06:50:46Z)
- (ac 3) `python3 plugin/tests/run.py test_close_fields_trailer -k GoneWorktree` → ✗ exit 1 · run.py: no test matches test_close_fields_trailer with -k GoneWorktree [ran] [world c30dcdb9a4] (2026-12-03T06:50:46Z)
- (ac 4) `python3 plugin/tests/run.py test_close_fields_trailer -k ResumedMerge` → ✗ exit 1 · run.py: no test matches test_close_fields_trailer with -k ResumedMerge [ran] [world c30dcdb9a4] (2026-12-03T06:50:46Z)
## Log
- 2026-12-02T02:06:20Z created
- 2026-12-02T02:07:01Z planning pass: wrote interpretation, approach from one model call
- 2026-12-02T02:07:08Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py
- 2026-12-02T06:50:01Z lane: ~/.claude/foreman.lanes/T-9846 on foreman/T-9846
- 2026-12-02T06:50:04Z focused
- 2026-12-02T06:50:04Z predicted from its closes: 48 min, 1 attempt(s)
- 2026-12-02T06:56:57Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_close_fields_trailer.py']
- 2026-12-02T06:57:00Z scope widened: train.py (_close and _close_record pass also= and the repo for a removed lane; the land's close_line checks must accept the batch member ids the lane fix accepts) and test_close_fields_trailer.py (the verify command's file, holds the four cases)
- 2026-12-02T07:14:02Z blocked: Four cases pass (BatchMemberTrailer, IdListSubject, GoneWorktree, ResumedMerge: 6 tests OK). Two reds block the step 2 gate: test_a_lane_whose_tip_carries_no_trailers_is_still_a_hand_close fails on unmodified HEAD too (captured T-9941; needs a rule decision on T-6524 derivation), and test_lanes.LaneReexec failed when FOREMAN_LANE_CHILD was inherited (fixed: test helper now strips both child markers, 8/8 pass). Changes are uncommitted in the lane worktree; the close waits on T-9941's rule decision.
- 2026-12-03T06:22:00Z lane removed: ~/.claude/foreman.lanes/T-9846 (branch foreman/T-9846 kept: not merged)
- 2026-12-03T06:24:00Z unblocked
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6658 [FEATURE M, blocked, 3 steps] Batch: A child task's close checks off the par…; The land closes a merged task without a…; Headless lane runs: the lane… — lesson: A…
- T-8418 [FIX M, done, 2 steps] Batch: Merged lanes become hand closes because…; A land leaves merged lanes for a hand c… — lesson: Blob equality proves content, not a fil…
- T-6707 [FIX M, blocked, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- decision 2026-11-30: T-8710 blocked, not closed: test_lanes red on trunk (4 classes) — the fix stays uncommitted in the lane
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plugin/tests/test_lane_brief.py, plug…
## Preflight
Changed in scope since this was planned (2026-12-02): plugin/lib/sampo/lanes.py; re-ground the plan against them before editing
