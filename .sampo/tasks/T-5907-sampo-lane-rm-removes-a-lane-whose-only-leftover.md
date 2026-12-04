---
id: T-5907
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py]
depends_on: []
source: discovered
created: 2026-11-22T17:42:12Z
updated: 2026-11-30T03:29:59Z
asked: derived
builder_model: haiku
builder_local: jarvis
base: 02125930595c0c2fbbcc3c3df9fa04e8702f43f7
base_tree: 3637de06aeb9b112ae389784a80ef2c2268dcd34
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T19:41:45Z
plan0_scope: []
resolves: [uncommitted@2026-11-22T20:17:04Z]
pilot_for: 2026-11-22T20:19:15Z
review_tree: a1eebb689026
plan_verify: [python3 -m pytest plugin/tests/test_lanes.py -q, python3 plugin/tests/run.py]
ptier: small
ptier_why: claimed S
verified: strong
builder_returned: 2026-11-30T00:24:53Z
returned_tip: 1e088094da5766cf22f9725a304ade10f0dd89ec
reviewed_tip: 8a0e2278635493efab3a67a3bb98927ff34d5fc8
accepted_tip: 8a0e2278635493efab3a67a3bb98927ff34d5fc8
accepted_at: 1795998605.7
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-30T03:29:37Z
---
# sampo lane rm removes a lane whose only leftovers are ignored build files (__pycache__, .pyc, target)
## Raw request
> sampo lane rm removes a lane whose only leftovers are ignored build files (__pycache__, .pyc, target)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a lane with only __pycache__ / *.pyc leftovers and no tracked change is removed without --force — verify with `python3 plugin/tests/run.py test_lanes -k LaneRm`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Treat untracked files matched by .gitignore or known build caches as removable in lane rm's dirty check; test
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k LaneRm` → ✗ exit 1 · run.py: no test matches test_lanes with -k LaneRm; did you mean -k test_lane_rm_drops_the_record? [ran] [tree 87ee164b5c68] [world c30dcdb9a4] (2026-11-22T19:41:51Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k LaneRm` → ✗ exit 1 · run.py: no test matches test_lanes with -k LaneRm; did you mean -k test_lane_rm_drops_the_record? [ran] [tree f32b9f3a544f] [world c30dcdb9a4] (2026-11-22T19:50:32Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k LaneRm` → ✗ exit 1 · Ran 3 tests in 45.1s (1 jobs, 16 at a time; slowest: LaneRm 0s; cpu 1.5 s; waited 40 s of 45 s wall for a slot (89%), 40 s summed over jobs) / FAILED (1 classes: test_lanes.LaneRm) [ran] [tree fcb9369eba39] [world c30dcdb9a4] (2026-11-22T19:55:06Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k LaneRm` → ✗ exit 1 · Ran 3 tests in 21.5s (1 jobs, 16 at a time; slowest: LaneRm 1s; cpu 1.2 s; waited 20 s of 22 s wall for a slot (94%), 20 s summed over jobs) / FAILED (1 classes: test_lanes.LaneRm) [ran] [tree d1478a5a423d] [world c30dcdb9a4] (2026-11-22T19:56:25Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k LaneRm` → exit 0 · Ran 3 tests in 3.9s (1 jobs, 16 at a time; slowest: LaneRm 2s; cpu 1.7 s) / OK [ran] [tree 4f259f692781] [world c30dcdb9a4] [rewound] (2026-11-22T20:17:51Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k LaneRm` → exit 0 · Ran 3 tests in 2.4s (1 jobs, 16 at a time; slowest: LaneRm 1s; cpu 1.9 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:34:32Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k LaneRm` → exit 0 · Ran 3 tests in 2.0s (1 jobs, 16 at a time; slowest: LaneRm 1s; cpu 1.8 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:34:35Z)
- `python3 plugin/tests/run.py test_lanes -k LaneRm` → ✗ exit 1 · Ran 3 tests in 6.2s (1 jobs, 16 at a time; slowest: LaneRm 1s; cpu 5.9 s) / FAILED (1 classes: test_lanes.LaneRm) (start tree + this task's tests) [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:34:48Z)
- `python3 plugin/tests/run.py test_lanes -k LaneRm` → exit 0 · Ran 3 tests in 2.3s (1 jobs, 16 at a time; slowest: LaneRm 1s; cpu 1.9 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:34:48Z)
- (audit self) `read the merged diff b127354dcc (lanes.py _cache_line, _drop_untracked_fast; LaneRm tests). _cache_line now sends untracked '??' lines through _is_cache; _is_cache treats any untracked dir whose files all match _CACHE as a cache, and _CACHE matches any path with a build/, dist/, target/, node_modules/ or .next/ segment (checked: build/notes.md and dist/deploy.sh match). Both lane-rm dirty checks (lanes.py ~10547, ~10879) drop such lines and _drop_untracked_fast (~10561) rmtrees them. Before the change an untracked build/notes.md counted as uncommitted work and lane rm refused. Ran LaneRm 3/3 OK; no test covers an untracked non-cache file under a cache-named folder` → fail: lane rm without --force now deletes untracked work inside build/, dist/, target/, node_modules/ and similar folders (regression from T-5907's untracked-line change); needs an excluded-untracked test and a narrower rule (untracked files only when a cache name matches the file itself, not its folder) [tree 1a93bd215ca8] (2026-11-29T02:34:52Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_lanes -k LaneRm 2>&1 | tail -60` → exit 0 · Ran 19 tests in 10.2s (19 jobs, 16 at a time; slowest: LaneRm.test_a_web_source_file_under_an_ignored_build_folder_is_kept_and_named 1s, LaneRm.test_an_ignored_node_modules_package_is_removed_without_force 1s, LaneRm.test_a_master_trunk_repo_drops_its_repo_ignored_build_folder 1s; cpu 15.1 s) / OK [ran] [tree 40241e8bdea4] [world c30dcdb9a4] (2026-11-29T23:29:47Z)
- (step 1) `timeout 600 python3 plugin/tests/run.py test_lanes -k LaneRm 2>&1 | tail -60` → exit 0 · Ran 19 tests in 10.2s (19 jobs, 16 at a time; slowest: LaneRm.test_a_web_source_file_under_an_ignored_build_folder_is_kept_and_named 1s, LaneRm.test_an_ignored_node_modules_package_is_removed_without_force 1s, LaneRm.test_a_master_trunk_repo_drops_its_repo_ignored_build_folder 1s; cpu 15.1 s) / OK [ran] [tree 40241e8bdea4] [world c30dcdb9a4] (2026-11-29T23:29:47Z)
- (step 1) `python3 plugin/tests/run.py -k LaneRm test_lanes` → exit 0 · Ran 19 tests in 8.5s (19 jobs, 16 at a time; slowest: LaneRm.test_an_ignored_node_modules_package_is_removed_without_force 1s, LaneRm.test_a_web_source_file_under_an_ignored_build_folder_is_kept_and_named 1s, LaneRm.test_a_develop_trunk_repo_drops_its_repo_ignored_build_folder 1s; cpu 10.1 s; waited 6 s of 8 s wall for a slot (73%), 43 s summed over jobs) / OK [ran] [tree 33e9f0add765] [world c30dcdb9a4] (2026-11-29T23:31:10Z)
- (step 1) `python3 plugin/tests/run.py -k LaneRm test_lanes` → exit 0 · Ran 19 tests in 12.8s (19 jobs, 16 at a time; slowest: LaneRm.test_ignored_build_caches_alone_are_removed_without_force 1s, LaneRm.test_a_build_folder_stays_kept_when_a_moved_origin_main_holds_the_lanes_gitignore 1s, LaneRm.test_a_build_folder_the_lane_ignores_by_its_own_gitignore_is_kept_and_named 1s; cpu 15.6 s; waited 5 s of 13 s wall for a slot (41%), 42 s summed over jobs) / OK (start tree + this task's tests) [ran] [tree 33e9f0add765] [world c30dcdb9a4] (2026-11-29T23:31:39Z)
- (step 1) `python3 plugin/tests/run.py -k LaneRm test_lanes` → exit 0 · Ran 19 tests in 7.9s (19 jobs, 16 at a time; slowest: LaneRm.test_a_develop_trunk_repo_drops_its_repo_ignored_build_folder 1s, LaneRm.test_a_build_folder_the_lane_ignores_by_its_own_gitignore_is_kept_and_named 1s, LaneRm.test_a_master_trunk_repo_drops_its_repo_ignored_build_folder 1s; cpu 10.3 s; waited 6 s of 8 s wall for a slot (74%), 48 s summed over jobs) / OK [ran] [tree 33e9f0add765] [world c30dcdb9a4] (2026-11-29T23:31:39Z)
- (audit self) `self-review of the diff: docstring only since 6f2af832d6. Callers (lanes.py 11074, 11091, 11410; test 11940) are removal paths only. Cache removal is safe: an untracked dir goes through _is_cache's walk (every file a cache name, no link, no secret name); git lists a symlink as a file, so the islink guard holds. No behaviour change; 19/19 LaneRm green.` → No findings: docstring-only change, behaviour unchanged, removal guards re-read [tree 33e9f0add765] (2026-11-29T23:34:49Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k LaneRm` → exit 0 · Ran 19 tests in 8.6s (19 jobs, 16 at a time; slowest: LaneRm.test_a_develop_trunk_repo_drops_its_repo_ignored_build_folder 1s, LaneRm.test_an_ignored_build_and_dist_folder_is_removed_without_force 1s, LaneRm.test_a_master_trunk_repo_drops_its_repo_ignored_build_folder 1s; cpu 10.3 s; waited 6 s of 9 s wall for a slot (74%), 44 s summed over jobs) / OK [ran] [tree 33e9f0add765] [world c30dcdb9a4] (2026-11-29T23:35:14Z)
- `python3 plugin/tests/run.py -k LaneRm test_lanes` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T23:31:39Z [ran] [tree 33e9f0add765] [world c30dcdb9a4] (2026-11-29T23:35:14Z)
- (audit self) `self: docstring-only since 6f2af832d6; callers and cache-removal guards re-read; red→green by reverting the untracked branch (2 of 19 red), restored green 19/19` → no findings [tree 33e9f0add765] (2026-11-29T23:35:14Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k LaneRm` → exit 0 · Ran 19 tests in 42.6s (19 jobs, 7 at a time; slowest: LaneRm.test_an_ignored_build_and_dist_folder_is_removed_without_force 1s, LaneRm.test_ignored_build_caches_alone_are_removed_without_force 1s, LaneRm.test_untracked_build_caches_alone_are_removed_without_force 1s; cpu 9.8 s; waited 38 s of 43 s wall for a slot (90%), 156 s summed over jobs) / OK [ran] [tree 9f61e5f1dd32f494e1ee532a2488762b04b6e5b6] [world c30dcdb9a4] (2026-11-30T00:25:39Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 9f61e5f1dd32] (2026-11-30T00:27:52Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 9f61e5f1dd32] (2026-11-30T00:27:53Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree a1eebb689026] (2026-11-30T00:30:03Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a1eebb689026] (2026-11-30T00:30:03Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a1eebb689026] (2026-11-30T00:30:03Z)
## Log
- 2026-11-22T17:42:12Z created
- 2026-11-22T19:37:10Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5907.builder.md
- 2026-11-22T19:41:29Z lane: ~/.claude/foreman.lanes/T-5907 on foreman/T-5907
- 2026-11-22T19:41:29Z local builder started: sampo code on jarvis in ~/.claude/foreman.lanes/T-5907
- 2026-11-22T19:41:45Z focused
- 2026-11-22T19:41:45Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T20:11:37Z local builder stopped: sampo code ended 1
- 2026-11-22T20:17:26Z focused
- 2026-11-22T20:19:15Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-11-22T20:55:31Z merged foreman/T-5907 in merge train
- 2026-11-29T00:16:04Z lane removed: ~/.claude/foreman.lanes/T-5907
- 2026-11-29T02:34:55Z scope: lanes.py and test_lanes.py are the lane-removal code the brief names (plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py); the task's scope is empty, so these are the reason
- 2026-11-29T10:49:00Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py
- 2026-11-29T23:29:13Z lane: ~/.claude/foreman.lanes/T-5907 on foreman/T-5907
- 2026-11-29T23:29:14Z focused
- 2026-11-29T23:29:22Z rewind: the working files (tree 40241e8bdea4) are back to before the proof of step(s) 1: reopened, their proofs kept as rewound
- 2026-11-29T23:34:44Z red→green (manual, sampo prove can't see it: the start tree already holds the fix): reverting only the _cache_line untracked branch to the pre-fix FAST_BUILD test fails test_untracked_build_caches_alone and test_ignored_build_caches_alone (2 of 19); restored, all 19 pass
- 2026-11-29T23:35:29Z done
- 2026-11-29T23:35:38Z committed 7feff9c535 (2 files)
- 2026-11-30T00:24:53Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T03:29:37Z merged foreman/T-5907 in merge train
- 2026-11-30T03:29:59Z lane removed: ~/.claude/foreman.lanes/T-5907
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4951 [FIX M, done, 3 steps] A Rust lane that sets CARGO_TARGET_DIR to its own worktree builds a second copy beside… — lesson: A setting written where git won't ignore …
- T-4655 [PERFORMANCE S, done, 1 steps] Lanes each keep their own Python bytecode: 949 MB of *.pyc across the worktrees in… — lesson: A cache removed by a sweep must be li…
- T-0833 [FEATURE S, done, 1 steps] Fm lane rm: offer to delete the lane's ignored build output (target/, voltc/target/) itsel — lesson: git status --ignored collapses a f…
- decision 2026-11-14: [costly] Parked T-4654 at a one-way, ambiguous step: delete the *.pyc files under the lane worktrees (.claude/worktrees and ~/.claude/foreman.lanes)…
## Preflight
Changed in scope since this was planned (2026-11-22): plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Files touched
- plugin/lib/sampo/lanes.py
