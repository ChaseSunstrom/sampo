---
id: T-9133
type: FIX
tier: M
status: active
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-30T23:58:43Z
updated: 2026-12-03T19:41:30Z
asked: derived
inferred_deps: [T-9056]
inferred_why: T-9056: named in its request
builder_model: haiku
lane_branch: worktree-wf_9d2a4fda-4f5-91
base: edfdf46c8314fb0fd09d10b4fb57d0263822e213
base_tree: e7c9c1531afd618580bcf1a82cb45749b7ac1752
predict_minutes: 57
predict_attempts: 1
plan0_at: 2026-12-03T18:45:05Z
plan0_scope: []
builder: 2026-12-03T19:00:32Z
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_9d2a4fda-4f5-91
lane_started: 2026-12-03T19:01:10Z
reviewed_tip: 29c45998fc10a7575629541eb7167e836a171556
ptier: normal
ptier_why: claimed M; 6 files; 533 changed lines; no linked test for plugin/lib/sampo/big.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py
accepted_tip: 29c45998fc10a7575629541eb7167e836a171556
accepted_at: 1796326891.0
---
# A conflict verify record on trunk blocks the very lane that fixes its red classes: the…
## Raw request
> FIX: a conflict verify record on trunk blocks the very lane that fixes its red classes: the train path (pm_wait, train, big.py stack land) still holds all merges on a red or conflict record (T-9056's logged known gap), and T-9056's scoped hold on the merge path holds exactly the merges that touch the red class's test module — so a fix lane can never land and trunk settles only by a hand commit in the main checkout (T-8892, 2026-11-30: the land stopped 17:21 on T-3923's record a24ffcc2a, 16 classes). Let a merge through when its merged tree passes the record's red classes (run them on the merge result before the hold), on both the merge and train paths; test: a fixture trunk with a conflict record on class X, a lane whose merge turns X green lands, one that leaves X red is held
## Interpretation
Reading 1 (chosen): the hold in lanes._pm_check (called by pm_wait on the merge path, again under the pm lock right before git merge, by big.py's stage-4 land and by train._Stack.land / train.py's serial pm_wait) refuses every merge while any record is red or conflict; make it let a merge through when the merge result's tree passes the record's named red classes (run with the existing pm_rerun_cmd + _pm_cmd_green_at in a scratch worktree of the merge result, before the hold raises), on the merge, big and train paths, and keep the names plus output tail of the red classes on the record so a settle pass that stays conflict says why and retries a flaky-looking red once (the steer). Reading 2 (ruled out): scope the hold to merges touching the red class's test module (T-9056's lane approach, not on trunk) because that holds exactly the fix lanes that change non-test code to turn a class green, and a lane that touches the module but leaves it red would pass; only running the classes on the merged tree answers both.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a fixture trunk with a conflict record on class X lets a lane whose merge turns X green land, and holds one that leaves X red with the hold text naming X, on the merge path — verify with `python3 plugin/tests/run.py test_lane_land -k PmHoldMergedTree`
- [ ] the same two outcomes hold on the train path (serial pm_wait and the stack land) and the big stage-4 land — verify with `python3 plugin/tests/run.py test_train -k PmHoldMergedTree`
- [ ] a record with no named classes (suite exit N) keeps holding every merge, and a lane tip that conflicts with trunk is never run — verify with `python3 plugin/tests/run.py test_lane_land -k PmHoldNoClasses`
- [ ] a settle pass that leaves a conflict red keeps the red classes' names and an output tail on the record, and retries a flaky-looking red (one class passing on a rerun) once — verify with `python3 plugin/tests/run.py test_lane_land -k PmSettleTail`
## Non-goals
## Approach (options → choice → why)
Option 1: a helper lanes._pm_hold_clear(p, main, merged_sha) that, for the blocking records (red or conflict) with named classes, builds a throwaway merge commit of main HEAD and the lane tip (git merge-tree --write-tree + commit-tree), runs pm_rerun_cmd(classes) via _pm_cmd_green_at on it, and stores a verdict file (HEAD, tip, record shas) so the under-lock _pm_check is a cheap read; pm_wait(p, main, tip=None) and _pm_check(p, main, tip=None) consult it, and train/big pass their merged commit. likely outcome: a fixture trunk with a conflict record on class X lands a lane that turns X green and holds one that leaves X red, on all three paths; costs one scoped class run per merge only while a record is red. Option 2: use-what-exists: reuse the settle pass (_pm_settle, 'fixed forward') by running it on the lane tip first; likely outcome: reuses _pm_cmd_green_at and the class command but settle writes the record to settled for the whole trunk, wrong for a pre-merge trial that may not land, so only its command-building is reused. Option 3: do-less: only add the retry and the output tail to the settle pass. fails if: a fix lane still cannot land, which is the defect (T-8892 needed a hand commit). Option 4: drop the hold for fix lanes by task id (the capture names the lane). fails if: a fix lane that leaves the class red lands anyway and trunk gets worse. Choice 1 (75%): it is the only option that answers both halves of the test; the run before the lock keeps the pm lock short, the stored verdict keeps the under-lock recheck cheap, and a record with no class named (suite exit N) keeps the full hold because no scoped run can judge it.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/lanepilot.py, docs/map/ops-1.md, plugin/tests/test_lanes.py; past FIXes T-6677, T-6698, T-6896, T-8282.
## Execution prompt
## Steps
1. [ ] Red tests first in test_lane_land.py and test_train.py: a fixture trunk with a conflict record on class X; a lane that turns X green lands, one that leaves X red is held, on merge, train (serial and stack) and big paths; no-class record holds; settle keeps the output tail and retries a flaky red once
2. [x] lanes.py: _pm_hold_clear (merge-tree + commit-tree, pm_rerun_cmd, _pm_cmd_green_at in a scratch worktree, a verdict file keyed by HEAD, tip and record shas, a postmerge_hold_passed log line); pm_wait and _pm_check take tip=None and consult it; merge() passes its tip; _pm_cmd_green_at returns or records the red class names and tail; _pm_settle stores them and retries a flaky-looking red once
3. [x] train.py (serial pm_wait at the run's merged tree, _Stack.land) and big.py stage 4 pass their merged commit to the same helper; docs/map entry and CHANGELOG line
4. [ ] Green: python3 plugin/tests/run.py test_lane_land test_train whole, then sampo check --affected  <- CURRENT
## Resume here
<!-- auto -->
- 2026-12-03T18:53:53Z step 2/4: lanes.py: _pm_hold_clear (merge-tree + commit-tree, pm_rerun_cmd, _pm_cmd_green_at in a scratch worktree, a verdict file keyed by HEAD, tip and record shas, a postmerge_hold_passed log line); pm_wait and _pm_check take tip=None and consult it; merge() passes its tip; _pm_cmd_green_at returns or records the red class names and tail; _pm_settle stores them and retries a flaky-looking red once
- git: worktree-wf_9d2a4fda-4f5-75; 3 uncommitted: plugin/lib/sampo/lanes.py, plugin/tests/test_lane_land.py, plugin/tests/test_train.py
- touched since last checkpoint: plugin/tests/test_lane_land.py, plugin/tests/test_train.py, plugin/lib/sampo/lanes.py
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k PmHoldMergedTree` → ✗ exit 1 · run.py: no test matches test_lane_land with -k PmHoldMergedTree [ran] [world c30dcdb9a4] (2026-12-03T18:29:14Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k PmHoldMergedTree` → ✗ exit 1 · run.py: no test matches test_train with -k PmHoldMergedTree [ran] [world c30dcdb9a4] (2026-12-03T18:29:14Z)
- (ac 3) `python3 plugin/tests/run.py test_lane_land -k PmHoldNoClasses` → ✗ exit 1 · run.py: no test matches test_lane_land with -k PmHoldNoClasses [ran] [world c30dcdb9a4] (2026-12-03T18:29:14Z)
- (ac 4) `python3 plugin/tests/run.py test_lane_land -k PmSettleTail` → ✗ exit 1 · run.py: no test matches test_lane_land with -k PmSettleTail [ran] [world c30dcdb9a4] (2026-12-03T18:29:14Z)
- (ac 4) `nice -n 15 python3 plugin/tests/run.py test_lane_land -k PmSettleTail` → exit 0 · Ran 5 tests in 11.2s (1 jobs, 16 at a time; slowest: PmSettleTail 2s; cpu 2.4 s; waited 7 s of 11 s wall for a slot (59%), 7 s summed over jobs) / OK [ran] [tree 1bce03e6c522] [world c30dcdb9a4] (2026-12-03T18:55:18Z)
- (step 2) `nice -n 15 python3 plugin/tests/run.py test_lane_land -k PmSettleTail` → exit 0 · Ran 5 tests in 11.2s (1 jobs, 16 at a time; slowest: PmSettleTail 2s; cpu 2.4 s; waited 7 s of 11 s wall for a slot (59%), 7 s summed over jobs) / OK [ran] [tree 1bce03e6c522] [world c30dcdb9a4] (2026-12-03T18:55:18Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k PmHoldMergedTree` → ✗ exit 1 · run.py: no test matches test_lane_land with -k PmHoldMergedTree [ran] [world c30dcdb9a4] (2026-12-03T19:00:19Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k PmHoldMergedTree` → ✗ exit 1 · run.py: no test matches test_train with -k PmHoldMergedTree [ran] [world c30dcdb9a4] (2026-12-03T19:00:19Z)
- (ac 3) `python3 plugin/tests/run.py test_lane_land -k PmHoldNoClasses` → ✗ exit 1 · run.py: no test matches test_lane_land with -k PmHoldNoClasses [ran] [world c30dcdb9a4] (2026-12-03T19:00:19Z)
- (ac 4) `python3 plugin/tests/run.py test_lane_land -k PmSettleTail` → ✗ exit 1 · run.py: no test matches test_lane_land with -k PmSettleTail [ran] [world c30dcdb9a4] (2026-12-03T19:00:19Z)
- (ac 2) `nice -n 15 python3 plugin/tests/run.py test_train -k PmHoldMergedTree 2>&1 | tail -40` → exit 0 · Ran 11 tests in 32.1s (2 jobs, 16 at a time; slowest: PmHoldMergedTree 16s, PmHoldMergedTreeBig 9s; cpu 7.9 s; waited 20 s of 32 s wall for a slot (63%), 34 s summed over jobs) / OK [ran] [tree e1ce88498869] [world c30dcdb9a4] (2026-12-03T19:04:20Z)
- (step 3) `nice -n 15 python3 plugin/tests/run.py test_train -k PmHoldMergedTree 2>&1 | tail -40` → exit 0 · Ran 11 tests in 32.1s (2 jobs, 16 at a time; slowest: PmHoldMergedTree 16s, PmHoldMergedTreeBig 9s; cpu 7.9 s; waited 20 s of 32 s wall for a slot (63%), 34 s summed over jobs) / OK [ran] [tree e1ce88498869] [world c30dcdb9a4] (2026-12-03T19:04:20Z)
- `python3 plugin/tests/run.py test_lane_land -k PmHoldMergedTree` → ✗ exit 1 · Ran 8 tests in 8.7s (8 jobs, 16 at a time; slowest: PmHoldMergedTree.test_a_merge_that_turns_the_class_green_lands 1s, PmHoldMergedTree.test_a_merge_t … / FAILED (7 classes: test_lane_land.PmHoldMergedTree.test_a_red_record_is_judged_the_same_way, test_lane_land.PmHoldMergedTree.test_a_merge_that_turns_the_class_green_lands, test_lane_land.PmHoldMergedTree.test_a_trunk_that_moved_after_the_verdict_is_judged_again_not_trusted, test_lane_land.PmHoldMergedTree.test_the_same_merged_tree_is_judged_once, test_lane_land.PmHoldMergedTree.test_a_record_that_changes_after_the_verdict_voids_it, +2 more) (start tree + this task's tests) [ran] [tree 99d0423e64e7] [world c30dcdb9a4] (2026-12-03T19:41:16Z)
- `python3 plugin/tests/run.py test_lane_land -k PmHoldMergedTree` → exit 0 · Ran 8 tests in 6.0s (8 jobs, 16 at a time; slowest: PmHoldMergedTree.test_a_merge_that_turns_the_class_green_lands 2s, PmHoldMergedTree.test_a_red_record_is_judged_the_same_way 2s, PmHoldMergedTree.test_the_same_merged_tree_is_judged_once 1s; cpu 6.7 s) / OK [ran] [tree 99d0423e64e7] [world c30dcdb9a4] (2026-12-03T19:41:16Z)
- (audit intent) `builder self-review at tip 29c45998fc; lead check: trunk merged (up to date), criteria re-run in the lane` → PmHoldMergedTree lane_land 8 OK, train 11 OK; PmHoldNoClasses 4 OK; PmSettleTail 5 OK; task prove: fails without, passes with [tree 99d0423e64e7] (2026-12-03T19:41:22Z)
- (audit adversary) `read lanes.py diff at tip 29c45998fc; criteria re-run in the lane` → class names pass fullmatch before the rerun command; hold verdict read-only under lock keyed by HEAD/tip/record shas; conflicting tip or no named classes keeps full hold; no guard files touched [tree 99d0423e64e7] (2026-12-03T19:41:22Z)
- (audit edge) `builder self-review at tip 29c45998fc; lead check: criteria re-run in the lane` → moved trunk re-judged, unreadable tip falls back to full hold; 28 tests pass [tree 99d0423e64e7] (2026-12-03T19:41:23Z)
## Log
- 2026-11-30T23:58:43Z created
- 2026-12-01T00:33:29Z steer: also seen 18:2x: the settle pass ran T-3923's classes on a839afdf9a and kept the conflict, while the same classes pass in the main checkout (one flaky: test_live_page.Page); _pm_cmd_green_at drops the run output, so nobody can see why, and settle_head stops any retry until trunk moves: keep the red classes' names/tail on the record and retry a flaky-looking red once
- 2026-12-03T18:29:25Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9133.builder.md
- 2026-12-03T18:45:05Z focused
- 2026-12-03T18:45:05Z predicted from its closes: 57 min, 1 attempt(s)
- 2026-12-03T18:45:21Z focused
- 2026-12-03T19:00:01Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_9d2a4fda-4f5-75 (branch worktree-wf_9d2a4fda-4f5-75 kept: not merged)
- 2026-12-03T19:00:32Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9133.builder.md
- 2026-12-03T19:00:51Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_9d2a4fda-4f5-91: its start point is now this checkout's (was edfdf46c8); work done in the other is not in this diff
- 2026-12-03T19:00:51Z focused
- 2026-12-03T19:01:04Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-9049 [FIX M, blocked, 9 steps] Bottlenecks round 2: union-file leases, merged-not-done closes, L briefs, andon brief check, trunk-red auto-fixer, ando… — lesson: A rat…
- T-6673 [FIX M, active, 8 steps] Batch: Sampo lane merge (single lane) has no f…; A merge train's 'criterion N is red in …; Sampo check --affected cuts … — lesson: A flak…
- T-4349 [FEATURE M, active, 4 steps] FEATURE: sampo lane sync ID [--onto BRANCH]: a finished lane that conflicts with main…
- decision 2026-11-30: Conflicting behind-verify revert captures one FIX naming each red class and its turning commit; a merge holds only when it touches that red class's …
