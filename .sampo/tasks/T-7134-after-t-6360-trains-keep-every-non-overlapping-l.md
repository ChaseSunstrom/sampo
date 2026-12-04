---
id: T-7134
type: FEATURE
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/train.py, plugin/tests/test_train.py]
depends_on: []
source: followup
created: 2026-11-27T04:38:28Z
updated: 2026-11-29T22:17:22Z
asked: derived
inferred_deps: [T-6808]
inferred_why: T-6808: named in its request
builder_model: haiku
base: 9e1583e2e19438060e29d86c1077f33087bc5dc6
base_tree: 3b991c0e3a8a2d4257ceafd80f44099b709a454d
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-29T21:12:45Z
plan0_scope: [plugin/lib/sampo/train.py, plugin/tests/test_train.py]
builder_returned: 2026-11-29T21:23:02Z
returned_tip: 7414bdec901a334764d61831864e82cbc3c1ac11
pilot_for: 2026-11-29T21:23:02Z
review_tree: bff58cdd402e
changes_asked: a454b0ac59c43b777
changes_asked_at: 2026-11-29T21:27:44Z
changes_asked_tree: bff58cdd402e
reviewed_tip: 7414bdec901a334764d61831864e82cbc3c1ac11
ptier: normal
ptier_why: claimed M; 190 changed lines
accepted_tip: 7414bdec901a334764d61831864e82cbc3c1ac11
accepted_at: 1795987775.6
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-11-29T21:23:02Z
pilot_done_tip: 974932a63880b4afe57e961cd85ab849bcca52d9
pilot_done_at: 2026-11-29T21:29:38Z
lane_stop: merged 2026-11-29T22:14:05Z
verified: strong
unproven: [meaning]
---
# After T-6360 (trains keep every non-overlapping lane), lanes that overlap only by file…
## Raw request
> after T-6360 (trains keep every non-overlapping lane), lanes that overlap only by file still wait a whole train. Test-merge each deferred lane onto the running train tip with git merge-tree --write-tree and keep it in the same train when the merge is clean; defer only on a real conflict. Measure lanes per train from land.log before (123 of 233 trains carried one lane) and after. Related, not duplicates: T-5788, T-6808.
> (a follow-up captured on T-6360)
## Interpretation
train._overlap_split (train.py ~4449) defers every lane that shares a non-hub file or an added def with a lane already kept, so lanes on a hot file land one per train. File-only overlaps almost never conflict. NUMBERS (2026-11-29): 0 of 70 unlanded lane pairs sharing cli.py, lanes.py, core.py or train.py conflict under git merge-tree; train 1 at 14:51 deferred 5 of 7 lanes (T-8126 T-6676 T-6311 T-6707 T-6696) for OVERLAP; landing is ~5 lanes/h with one ~25 min gate run per train.
Reading A (chosen): a lane whose overlap with the kept lanes is files only stays in the train when its tip merges onto the running train tip (main plus the kept lanes) without a conflict the train can't resolve itself; a shared added def, a real conflict, or any git error still defers, in batch order.
Reading B (ruled out): drop the overlap split and let the train's merge step sort out conflicts. Ruled out: a shared added def is a semantic clash git merges silently (the later def wins), and a mid-train conflict costs a re-merge or a park.
## Assumptions (confidence)
## Acceptance criteria
- [x] 1. A file-only overlap that merges clean onto the running tip stays in the train; a file overlap that conflicts, a def overlap, and a git error each defer, in order — verify with `python3 plugin/tests/run.py test_train -k OverlapSplit`
- [x] 2. The rest of test_train stays green — verify with `python3 plugin/tests/run.py test_train`
## Non-goals
No change to lane_overlap.overlap, the pool's holds (serve.py), hub rules, or the def-overlap deferral.
## Approach (options → choice → why)
1) use what exists: train._clash(repo, a, b) (train.py:703, T-5937) already answers whether merging commit b into a conflicts beyond what the train unions itself (map files, insertion-only .py hunks); call it from _overlap_split for file-only overlaps against the running train tip. Fails if: _clash returns None on a git error (exit > 1), so used bare it fails open; the caller must check merge-tree's exit and treat an error as a conflict. Likely outcome: no new merge parser; the core of the chosen option.
2) Running train tip with option 1: R = main HEAD; for each kept lane, R = git commit-tree (git merge-tree --write-tree R tip) -p R -p tip; a file-only candidate is kept iff it merges onto R with no conflict _clash can't union and no git error, then R advances. Fails if: the git calls slow the split (about 3 calls x ~30 ms per lane, ~3 s for 30 lanes). Likely outcome: deferred file-only lanes ride the same train, exact against the combined tip.
3) do less: pairwise _clash of the candidate against each overlapping kept lane's tip, no running tip. Fails if: a three-way conflict visible only on the combined tip parks a lane mid-train. Likely outcome: same as 2 almost always, a little cheaper and smaller.
4) Drop the split (reading B). Fails if: def clashes merge silently and mid-train conflicts park lanes. Likely outcome: more parks and reds.
5) Symbol-level overlap (T-7477). Fails if: L-sized, lands much later. Likely outcome: the long-term answer; stays its own task.
Choice 2 (85%): exact against what the train will actually merge, reuses _clash (option 1), fails closed on git errors; a def overlap still defers. Lane tips: git -C <meta lane path> rev-parse HEAD (lanes are not on foreman/<id> branches).
## Risks and rollback
A clean textual merge that breaks semantically is caught by the train's gate run, as for non-overlapping lanes today. Rollback: revert the commit.
Blast radius (sampo graph blast): co-changes plugin/tests/test_lane_train.py, plugin/lib/sampo/lanes.py, docs/map/files-lib-6.md, plugin/tests/test_lane_land.py, plugin/lib/sampo/cli.py; past FIXes T-5444, T-5472, T-6896, T-6950, T-7189.
## Execution prompt
## Steps
1. [x] Red test in test_train.py OverlapSplitKeepsOthers: a file-only overlap that merges clean is kept; a conflicting one, a def overlap and a git error defer (a real temp git repo fixture, or mock the merge helper)
2. [x] Implement the running-tip merge-tree check in train._overlap_split with a small helper; fail closed on any git error
3. [x] Run test_train whole; record evidence
## Resume here
## Docs impact
none: not stated by the builder
## Verification evidence
- (ac 2) `python3 plugin/tests/run.py test_train` → ✗ exit 124 · not run class: test_train_reach.ReachCacheException / run.py: stopped at its deadline [ran] [world c30dcdb9a4] (2026-11-29T21:07:55Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k OverlapSplit` → ✗ exit 1 · Ran 19 tests in 6.7s (2 jobs, 16 at a time; slowest: OverlapSplitMergeStatus 0s, OverlapSplitKeepsOthers 0s; cpu 6.0 s) / FAILED (2 classes: test_train.OverlapSplitMergeStatus, test_train.OverlapSplitKeepsOthers) [ran] [tree ef0622cfc1df] [world c30dcdb9a4] (2026-11-29T21:13:22Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k OverlapSplit` → ✗ exit 1 · Ran 19 tests in 2.4s (2 jobs, 16 at a time; slowest: OverlapSplitMergeStatus 0s, OverlapSplitKeepsOthers 0s; cpu 1.8 s) / FAILED (1 classes: test_train.OverlapSplitMergeStatus) [ran] [tree e033829005c8] [world c30dcdb9a4] (2026-11-29T21:14:14Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k OverlapSplit` → exit 0 · Ran 19 tests in 4.8s (2 jobs, 16 at a time; slowest: OverlapSplitMergeStatus 0s, OverlapSplitKeepsOthers 0s; cpu 1.8 s) / OK [ran] [tree bff58cdd402e] [world c30dcdb9a4] (2026-11-29T21:14:28Z)
- (step 1) `python3 plugin/tests/run.py test_train -k OverlapSplit` → exit 0 · Ran 19 tests in 4.8s (2 jobs, 16 at a time; slowest: OverlapSplitMergeStatus 0s, OverlapSplitKeepsOthers 0s; cpu 1.8 s) / OK [ran] [tree bff58cdd402e] [world c30dcdb9a4] (2026-11-29T21:14:28Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k OverlapSplit` → exit 0 · Ran 19 tests in 2.4s (2 jobs, 16 at a time; slowest: OverlapSplitMergeStatus 1s, OverlapSplitKeepsOthers 0s; cpu 1.7 s) / OK [ran] [tree bff58cdd402ea22418eb8b56798f3dfea2824fa0] [world c30dcdb9a4] (2026-11-29T21:25:12Z)
- (ac 2) `python3 plugin/tests/run.py test_train` → exit 0 · Ran 286 tests in 125.6s (202 jobs, 16 at a time; slowest: PipelineLanesTrainFirst.test_live_default_batch_takes_one_express_and_twenty_ordinary_lanes_as_one_train 90s, PipelineLanesTrainFirst.test_pipeline_lane_among_20_feature_lanes_trains_first_when_live 48s, TrunkMoves 32s; cpu 543.2 s; waited 90 s of 126 s wall for a slot (72%), 630 s summed over jobs); 140 more green in the cache / OK [ran] [tree bff58cdd402ea22418eb8b56798f3dfea2824fa0] [world c30dcdb9a4] (2026-11-29T21:25:12Z)
- (audit intent) `fm-reviewer (Sonnet) read the diff at 7414bdec90; findings in research T-7134-review` → → changes needed: 3 MEDIUM (NUMBERS missing, double merge-tree, no real-git split test), 3 LOW [tree bff58cdd402e] (2026-11-29T21:28:43Z)
- (audit adversary) `fm-reviewer (Sonnet) read the diff at 7414bdec90; findings in research T-7134-review` → → changes needed: 3 MEDIUM (NUMBERS missing, double merge-tree, no real-git split test), 3 LOW [tree bff58cdd402e] (2026-11-29T21:28:43Z)
- (audit edge) `fm-reviewer (Sonnet) read the diff at 7414bdec90; findings in research T-7134-review` → → changes needed: 3 MEDIUM (NUMBERS missing, double merge-tree, no real-git split test), 3 LOW [tree bff58cdd402e] (2026-11-29T21:28:44Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree bff58cdd402e] (2026-11-29T21:29:18Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree bff58cdd402e] (2026-11-29T21:29:19Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree bff58cdd402e] (2026-11-29T21:29:20Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k OverlapSplit` → exit 0 · Ran 19 tests in 1.5s (2 jobs, 16 at a time; slowest: OverlapSplitMergeStatus 0s, OverlapSplitKeepsOthers 0s; cpu 1.5 s) / OK [ran] [tree a24c5bc4462e] [world c30dcdb9a4] (2026-11-29T22:16:52Z)
- (ac 2) `python3 plugin/tests/run.py test_train` → exit 0 · Ran 426 tests in 150.7s (218 jobs, 16 at a time; slowest: PipelineLanesTrainFirst 88s, TrunkMoves 31s, LeftoverKnownRed 23s; cpu 540.4 s; waited 52 s of 151 s wall for a slot (35%), 380 s summed over jobs) / OK [ran] [tree a24c5bc4462e] [world c30dcdb9a4] (2026-11-29T22:16:52Z)
- (step 2) `python3 plugin/tests/run.py test_train -k OverlapSplit` → exit 0 · Ran 19 tests in 1.5s (2 jobs, 16 at a time; slowest: OverlapSplitMergeStatus 0s, OverlapSplitKeepsOthers 0s; cpu 1.5 s) / OK [ran] [tree a24c5bc4462e] [world c30dcdb9a4] (2026-11-29T22:16:52Z)
- (step 3) `python3 plugin/tests/run.py test_train -k OverlapSplit` → exit 0 · Ran 19 tests in 1.5s (2 jobs, 16 at a time; slowest: OverlapSplitMergeStatus 0s, OverlapSplitKeepsOthers 0s; cpu 1.5 s) / OK [ran] [tree a24c5bc4462e] [world c30dcdb9a4] (2026-11-29T22:16:52Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7414bdec90)` → as recorded before the merge, after lane tip 7414bdec90 [tree a24c5bc4462e] (2026-11-29T22:16:52Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7414bdec90)` → as recorded before the merge, after lane tip 7414bdec90 [tree a24c5bc4462e] (2026-11-29T22:16:52Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7414bdec90)` → as recorded before the merge, after lane tip 7414bdec90 [tree a24c5bc4462e] (2026-11-29T22:16:52Z)
## Log
- 2026-11-27T04:38:28Z created
- 2026-11-29T21:02:37Z set priority=urgent, tier=M, status=planned, scope=['plugin/lib/sampo/train.py', 'plugin/tests/test_train.py']
- 2026-11-29T21:03:44Z plan autofill: Approach: wrote the choice's percent as 'Choice N (85%)', as you worded it
- 2026-11-29T21:08:06Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-7134.builder.md
- 2026-11-29T21:12:45Z focused
- 2026-11-29T21:12:45Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-29T21:12:59Z focused
- 2026-11-29T21:29:27Z speed note: 4 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/train.py: r = subprocess.run(["git", "-C", lane, "rev-parse", "--verify", "-q", "HEAD^{co…; plugin/lib/sampo/train.py: r = subprocess.run(["git", "-C", repo, "merge-tree", "--write-tree", "-z", "--n…; plugin/lib/sampo/train.py: tree = subprocess.run(["git", "-C", main, "merge-tree", "--write-tree", "-z", "… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-29T22:14:05Z merged worktree-agent-a1546889fdc4ba809 in merge train
- 2026-11-29T22:14:08Z steps settled (land): step 2 took criterion 1's run (python3 plugin/tests/run.py test_train -k OverlapSplit)
- 2026-11-29T22:14:08Z steps settled (land): step 3 took criterion 1's run (python3 plugin/tests/run.py test_train -k OverlapSplit)
- 2026-11-29T22:17:01Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-29T22:17:07Z done
- 2026-11-29T22:17:07Z land: close commit pending
- 2026-11-29T22:17:21Z committed 6f55c5dc8d (1 file)
- 2026-11-29T22:17:22Z land: close committed
- 2026-11-29T22:17:22Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a1546889fdc4ba809
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6620 [FIX M, active, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py…
- T-5859 [PERFORMANCE M, active, 3 steps] A land resolves small merge conflicts in the train with a local model instead of parking the lane
- T-6807 [FEATURE L, blocked, 4 steps] Batch: Unknown verbs keep costing calls: 'samp…; core.py:7220` — `finished_lanes` reads …; A builder's lane lands befor… — lesson: A…
- decision 2026-11-28: T-6745 review round 2: stop_causes is {} in a lane, so _unlanded still counts conflicted lanes (awaiting_merge includes them) and parked() covers th…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-27): plugin/lib/sampo/train.py, plugin/tests/test_train.py; re-ground the plan against them before editing
## Measurements
none: not measured by the builder
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- none: not stated by the builder
## Files touched
- plugin/tests/test_train.py
- plugin/lib/sampo/train.py
