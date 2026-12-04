---
id: T-5880
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/shape.py, plugin/lib/sampo/bisecthunk.py, plugin/tests/test_shape.py]
depends_on: []
source: user
created: 2026-11-22T16:08:24Z
updated: 2026-11-29T12:37:44Z
asked: derived
builder_model: haiku
base: 67789cd738ec0603a7908d0ee615c58ee4bdc54e
base_tree: 1339616d5064072d9ad9d39716926976c6a7abea
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T16:09:03Z
plan0_scope: []
pilot_for: 2026-11-22T16:14:35Z
lane_stop: merged 2026-11-29T12:37:41Z
review_tree: 96441be8a59f
plan_verify: [python3 -m pytest plugin/tests/test_shape.py -q, python3 -m pytest plugin/tests/test_fast_equiv.py -q, python3 -m pytest plugin/tests/test_bisect_hunks.py -q]
ptier: small
ptier_why: claimed S
verified: strong
pilot_tip: 5288a1ce96271514d7baae58d39553b80d6b4ea2
pilot_inputs: 8015cf4a0b84a021e48acad647bcd445a63926c530e8a60fb45e103b38304d96
pilot_code: 0afbd83ae7fc
pilot_ok: [adversary:5288a1ce96271514d7baae58d39553b80d6b4ea2]
pilot_escalated: 1 fix round made no commit: intent
pilot_outcome: accepted
pilot_reason: 
resume_why: the lane pilot asked for changes (intent after 1 fix round) and nothing took them up; open findings: (intent): MEDIUM CHANGELOG.md:13 The reviewed diff (5512f1aa..foreman/T-5880) changes only CHANGELOG.md, so the requested cull behaviour is not in the branch's committed / +1 more findings (sampo task show T-5880); the pilot's findings: changes needed: intent after 1 fix round (the fix session made no commit (it changed nothing): No edits made this round. I have no shell, so I could not check t
recoveries: [run_unfinished@2026-11-29T11:43:02Z]
builder_returned: 2026-11-29T11:49:47Z
returned_tip: 37dbfe14744f96ef77796ac73bd5684b1fa587a0
reviewed_tip: 37dbfe14744f96ef77796ac73bd5684b1fa587a0
accepted_tip: 37dbfe14744f96ef77796ac73bd5684b1fa587a0
accepted_at: 1795953083.7
---
# Shape cull blames every lane for a class that is red in every subset tree: 16 of 16 lanes parked for test_fast_equiv.Passthrough at 10:05, none at fault
## Raw request
> Shape cull blames every lane for a class that is red in every subset tree: 16 of 16 lanes parked for test_fast_equiv.Passthrough at 10:05, none at fault
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] when the cull finds the same class red in every lane's subset tree, it reruns that class on the base tree alone (same conditions) and, red or flaky there, parks no lane for it and names the class as a base or flaky red instead — verify with `python3 plugin/tests/run.py test_train -k CullAllRed`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test: 3 lanes whose subset trees all go red on one class while base is green on its first run and red on a rerun: none parked, the summary names the class
2. [x] in the cull (train.py shape cull, T-5853), after the per-lane runs: if every tried lane is red on class K, rerun K on base once; red → base red (no park), green → flaky under load (no park, a line, a ledger finding)
3. [x] a land.log line: 'repo-shape class K red in all N subset trees: base rerun <red|green>, no lane parked for it'
## Resume here
## Docs impact
none: internal land behaviour, described in the docstrings of `_shape_cull` and `_base_shape_rerun
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_train -k CullAllRed 2>&1 | tail -15` → exit 0 · Ran 5 tests in 1.6s (1 jobs, 16 at a time; slowest: CullAllRed 0s; cpu 1.2 s) / OK [ran] [tree ae51e0a7192e] [world c30dcdb9a4] (2026-11-22T16:11:58Z)
- (step 2) `python3 plugin/tests/run.py test_train -k CullAllRed 2>&1 | tail -15` → exit 0 · Ran 5 tests in 1.6s (1 jobs, 16 at a time; slowest: CullAllRed 0s; cpu 1.2 s) / OK [ran] [tree ae51e0a7192e] [world c30dcdb9a4] [rewound] (2026-11-22T16:11:58Z)
- (step 1) `python3 plugin/tests/run.py test_train -k CullAllRed` → exit 0 · Ran 5 tests in 1.7s (1 jobs, 16 at a time; slowest: CullAllRed 0s; cpu 1.2 s) / OK [ran] [tree 660cdae6e6f9] [world c30dcdb9a4] [rewound] (2026-11-22T16:12:56Z)
- (step 2) `python3 plugin/tests/run.py test_lane_train -k shape` → exit 0 · Ran 18 tests in 13.8s (18 jobs, 16 at a time; slowest: Train.test_live_shape_confirm_a_class_red_only_on_the_kept_builds_full_run_gets_one_more_split_on_it 4s, Train.test_live_shape_confirm_a_second_new_red_on_the_kept_build_stops_the_land_with_nothing_parked 3s, Train.test_live_shape_cull_runs_only_the_red_classes_on_each_subset_tree_and_the_kept_build_once_in_full 3s; cpu 14.9 s; waited 11 s of 14 s wall for a slot (83%), 68 s summed over jobs) / OK [ran] [tree 660cdae6e6f9] [world c30dcdb9a4] [rewound] (2026-11-22T16:13:10Z)
- (step 3) `python3 plugin/tests/run.py test_lane_train -k cull_all_red` → exit 0 · Ran 1 tests in 4.8s (1 jobs, 16 at a time; slowest: Train 3s; cpu 2.4 s) / OK [ran] [tree 660cdae6e6f9] [world c30dcdb9a4] [rewound] (2026-11-22T16:13:16Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k CullAllRed` → exit 0 · Ran 5 tests in 1.7s (1 jobs, 16 at a time; slowest: CullAllRed 0s; cpu 1.3 s) / OK [ran] [tree 660cdae6e6f9] [world c30dcdb9a4] (2026-11-22T16:13:19Z)
- `python3 plugin/tests/run.py test_train -k CullAllRed` → ✗ exit 1 · Ran 5 tests in 6.6s (1 jobs, 16 at a time; slowest: CullAllRed 0s; cpu 5.5 s) / FAILED (1 classes: test_train.CullAllRed) (start tree + this task's tests) [ran] [tree 660cdae6e6f9] [world c30dcdb9a4] (2026-11-22T16:13:31Z)
- `python3 plugin/tests/run.py test_train -k CullAllRed` → exit 0 · Ran 5 tests in 1.6s (1 jobs, 16 at a time; slowest: CullAllRed 0s; cpu 1.2 s) / OK [ran] [tree 660cdae6e6f9] [world c30dcdb9a4] (2026-11-22T16:13:31Z)
- (step 1) `python3 plugin/tests/run.py test_train -k CullAllRed` → exit 0 · Ran 5 tests in 1.0s (1 jobs, 16 at a time; slowest: CullAllRed 0s; cpu 0.8 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:33:13Z)
- (step 2) `python3 plugin/tests/run.py test_train -k CullAllRed` → exit 0 · Ran 5 tests in 1.0s (1 jobs, 16 at a time; slowest: CullAllRed 0s; cpu 0.9 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:33:17Z)
- (step 3) `python3 plugin/tests/run.py test_lane_train -k all_red` → exit 0 · Ran 1 tests in 2.5s (1 jobs, 16 at a time; slowest: Train 1s; cpu 2.1 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:33:21Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k CullAllRed` → exit 0 · Ran 5 tests in 1.0s (1 jobs, 16 at a time; slowest: CullAllRed 0s; cpu 0.9 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:33:25Z)
- `python3 plugin/tests/run.py test_train -k CullAllRed` → ✗ exit 1 · run.py: no test matches test_train with -k CullAllRed (start tree + this task's tests) [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:33:31Z)
- `python3 plugin/tests/run.py test_train -k CullAllRed` → exit 0 · Ran 5 tests in 1.0s (1 jobs, 16 at a time; slowest: CullAllRed 0s; cpu 0.9 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:33:31Z)
- (audit self) `read the merged diff 63fc7b72b5 (train.py _shape_cull base_rerun branch, _base_shape_rerun, the land.log line; CullAllRed tests): rerun gated on every lane parked and a class in all their trees; cut rerun raises; flake/red keep no lane parked; a lane with its own class stays parked for that class only; ran test_train -k CullAllRed and test_lane_train -k all_red (both OK)` → pass: the rerun runs once per shared class, parks nothing for it, and the land line names the class; no defect found [tree 1a93bd215ca8] (2026-11-29T02:33:50Z)
- (step 1) `python3 plugin/tests/run.py test_train -k CullAllRed` → exit 0 · Ran 6 tests in 1.6s (1 jobs, 16 at a time; slowest: CullAllRed 0s; cpu 1.3 s) / OK [ran] [tree b25f1d0add47] [world c30dcdb9a4] (2026-11-29T10:29:46Z)
- (step 2) `python3 plugin/tests/run.py test_lane_train -k shape_cull_all_red` → exit 0 · Ran 1 tests in 5.2s (1 jobs, 16 at a time; slowest: Train 4s; cpu 3.0 s) / OK [ran] [tree b25f1d0add47] [world c30dcdb9a4] (2026-11-29T10:29:52Z)
- (step 3) `python3 plugin/tests/run.py test_lane_train -k all_red` → exit 0 · Ran 1 tests in 5.6s (1 jobs, 16 at a time; slowest: Train 4s; cpu 3.0 s) / OK [ran] [tree b25f1d0add47] [world c30dcdb9a4] (2026-11-29T10:29:59Z)
- (step 2) `python3 plugin/tests/run.py test_shape test_fast_equiv test_bisect_hunks` → exit 0 · Ran 8 tests in 19.9s (2 jobs, 16 at a time; slowest: Train 1s, Format 0s; cpu 13.3 s; waited 6 s of 20 s wall for a slot (29%), 7 s summed over jobs); 98 more green in the cache / OK [ran] [tree b25f1d0add47] [world c30dcdb9a4] (2026-11-29T10:32:53Z)
- (audit self) `Read the landed cull at HEAD (train.py _shape_cull, _base_shape_rerun, the _run notes loop) against the criterion: the all-red branch runs when every lane is parked, which is when a class is red in every lane's tree (bisect parks each); the base rerun red drops the class from every park, green drops it only where red in every parked tree; no new exec, auth or secret surface; the T-5880 commit 16f265cc44 changed only train.py and the two test files; the pre-fix red is the brief's FAILED CullAllRed run (16:13, start tree)` → clean: no defect found in the cull at HEAD; the notes and log line match the criterion [tree b25f1d0add47] (2026-11-29T10:33:20Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k CullAllRed` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T10:29:46Z [ran] [tree b25f1d0add47] [world c30dcdb9a4] (2026-11-29T10:33:24Z)
- (audit self) `self: read the cull at HEAD against the criterion; test_train CullAllRed 6/6 OK, test_lane_train live shape-cull-all-red OK, test_shape+test_fast_equiv+test_bisect_hunks 106/106 OK (plugin/tests/run.py); the pre-fix red is the brief's 16:13 FAILED CullAllRed run` → clean [tree b25f1d0add47] (2026-11-29T10:33:24Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k CullAllRed` → exit 0 · Ran 6 tests in 0.9s (1 jobs, 16 at a time; slowest: CullAllRed 0s; cpu 0.8 s) / OK [ran] [tree 3a0d5381dfcd34485c8276d9ae7e9d41de7c9bf2] [world c30dcdb9a4] (2026-11-29T10:34:17Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 3a0d5381dfcd] (2026-11-29T10:34:59Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_train -k CullAllRed 2>&1 | grep -v "^$" | tail -25` → ✗ exit 1 · Ran 7 tests in 1.2s (1 jobs, 16 at a time; slowest: CullAllRed 0s; cpu 1.1 s) / FAILED (1 classes: test_train.CullAllRed) [ran] [tree a9576a56234a] [world c30dcdb9a4] (2026-11-29T11:44:26Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_train -k CullAllRed 2>&1 | grep -B2 -A12 "^FAIL\|^ERROR" | head -50` → ✗ exit 1 · Ran 7 tests in 1.2s (1 jobs, 16 at a time; slowest: CullAllRed 0s; cpu 1.0 s) / FAILED (1 classes: test_train.CullAllRed) [ran] [tree e2a1158676ec] [world c30dcdb9a4] (2026-11-29T11:44:40Z)
- (audit self) `intent: the cull reruns a class red in every lane's tree once on the base and parks no lane for it (16f265cc44, on the review base 5512f1aa; the pilot's range 5512..HEAD only showed the CHANGELOG line because the code predates it). The land.log line was printed for any base-reran class, so a partial park said 'red in all N subset trees … no lane parked' while the lane stayed parked: fixed (37dbfe1474), the T-7857 test expectation corrected. adversary: a log line only, no auth, exec or secret surface. edge: a partial class with a cut base rerun still keeps its park (unchanged). operator: no cost change. maintainer: CullAllRed 7/7 fails before the fix on the partial note, passes after; test_lane_train all_red and shape_cull_all_red OK; test_shape+test_fast_equiv+test_bisect_hunks OK` → clean [tree 96441be8a59f] (2026-11-29T11:47:17Z)
- `python3 plugin/tests/run.py test_train -k CullAllRed` → exit 0 · Ran 7 tests in 1.7s (1 jobs, 16 at a time; slowest: CullAllRed 0s; cpu 1.3 s) / OK [ran] [tree 96441be8a59f] [world c30dcdb9a4] (2026-11-29T11:47:33Z)
- (audit intent) `self, recorded on 37dbfe1474: intent (the cull fix is 16f265cc44 on the review base; the partial-park land.log line fixed), adversary (log line only), edge, operator, maintainer (CullAllRed 7/7; test_lane_train all_red and shape_cull_all_red OK; test_shape+test_fast_equiv+test_bisect_hunks OK)` → the pilot's range 5512f1aa..HEAD showed only CHANGELOG.md because 16f265cc44 predates the review base; the code is in the branch's history and on foreman/build [tree 96441be8a59f] (2026-11-29T11:47:33Z)
- (audit self) `self, recorded on 37dbfe1474: intent (the cull fix is 16f265cc44 on the review base; the partial-park land.log line fixed), adversary (log line only), edge, operator, maintainer (CullAllRed 7/7; test_lane_train all_red and shape_cull_all_red OK; test_shape+test_fast_equiv+test_bisect_hunks OK)` → no findings [tree 96441be8a59f] (2026-11-29T11:47:33Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k CullAllRed` → exit 0 · Ran 7 tests in 1.7s (1 jobs, 16 at a time; slowest: CullAllRed 0s; cpu 1.3 s) / OK [ran] [tree 96441be8a59f8c741485f8b4a3c549f31d4e0444] [world c30dcdb9a4] (2026-11-29T11:49:51Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 96441be8a59f] (2026-11-29T11:51:20Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 96441be8a59f] (2026-11-29T11:51:21Z)
## Log
- 2026-11-22T16:08:24Z created
- 2026-11-22T16:08:41Z set priority=urgent
- 2026-11-22T16:08:43Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5880.builder.md
- 2026-11-22T16:09:03Z focused
- 2026-11-22T16:09:03Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T16:14:35Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T16:23:20Z merged worktree-agent-ab851114252dacd44 in merge train
- 2026-11-29T00:16:00Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ab851114252dacd44
- 2026-11-29T02:33:52Z scope: the edits are in train.py's shape cull (the T-5853 path the brief names) and its two test files; the task's scope is empty, so the cull's own module and tests are the reason
- 2026-11-29T10:28:21Z planning pass: scope plugin/lib/sampo/shape.py, plugin/lib/sampo/bisecthunk.py, plugin/tests/test_shape.py
- 2026-11-29T10:28:36Z lane: ~/.claude/foreman.lanes/T-5880 on foreman/T-5880
- 2026-11-29T10:28:36Z focused
- 2026-11-29T10:28:49Z rewind: the working files (tree b25f1d0add47) are back to before the proof of step(s) 1, 2, 3: reopened, their proofs kept as rewound
- 2026-11-29T10:28:54Z focused
- 2026-11-29T10:33:29Z done
- 2026-11-29T10:33:38Z committed 69e6dde6d2 (1 file)
- 2026-11-29T10:34:15Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T11:44:31Z scope: plugin/lib/sampo/train.py and plugin/tests/test_train.py are the cull itself (the fix's own files, 16f265cc44); the land.log line for a partial park was wrong (found in the intent review)
- 2026-11-29T11:47:51Z done
- 2026-11-29T11:49:47Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T12:37:41Z merged foreman/T-5880 in merge train
- 2026-11-29T12:37:44Z lane removed: ~/.claude/foreman.lanes/T-5880
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5879 [FIX S, active, 3 steps] test_fast_equiv.Passthrough flakes when two checkouts run it at once (shared ~/.cache/sampo/cargo-target): the 09:23 train's shape cull b…
- T-5853 [PERFORMANCE M, active, 3 steps] Live train's repo-shape cull runs only the red classes on each subset tree, one full run on the kept build
- T-4289 [FIX M, done, 4 steps] FIX: a merge train drops lane after lane for one test that is red without any of them.… — lesson: A 'passes alone' check on a cached run ca…
- decision 2026-11-07: T-3602: a red train blames the lane whose diff changed the file the failure output names first (rule a), before the lane that changed the failing te…
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: The land's repo-shape cull no longer parks lanes for a class red in every subset tree: it reruns the class once on the base, parks no lane for it, and names it a base or flaky red in land.log (T-5880).
TITLE: Shape cull parks no lane for a class red in every subset tree (T-5880)
LESSON: A blame search must test whether the culprit class is lane-independent before parking: a failure present in every candidate's tree points at the base or the environment, not at the candidates.
NUMBERS: none: a behaviour fix with no metric to measure
DOCS: none: internal land behaviour, described in the docstrings of `_shape_cull` and `_base_shape_rerun
WHY-NOT-CAUGHT: none: T-5853's narrowed cull assumed a class red in a subset tree is the lane's; no test covered a class red in all subset trees while the base is green, and the flake itself appears only when checkouts run at once
## Preflight
Changed in scope since this was planned (2026-11-22): plugin/lib/sampo/bisecthunk.py; re-ground the plan against them before editing
## Measurements
none: a behaviour fix with no metric to measure
## Why not caught
none: T-5853's narrowed cull assumed a class red in a subset tree is the lane's; no test covered a class red in all subset trees while the base is green, and the flake itself appears only when checkouts run at once
## Lessons
- A blame search must test whether the culprit class is lane-independent before parking: a failure present in every candidate's tree points at the base or the environment, not at the candidates.
- A blame search must test whether the culprit class is lane-independent before parking: a failure present in every candidate's tree points at the base or the environment, not at the candidates.
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Files touched
- CHANGELOG.md
- plugin/tests/test_train.py
- plugin/lib/sampo/train.py
