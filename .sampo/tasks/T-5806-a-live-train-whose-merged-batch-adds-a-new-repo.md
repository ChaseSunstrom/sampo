---
id: T-5806
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T09:58:50Z
updated: 2026-11-22T12:08:56Z
rival_at: 2026-11-22T09:59:33Z
rival_split: true
builder_model: sonnet
base: c2758a942fa86752ed9f3862e06659f3678b33b2
base_tree: f59bb76fdade39c2850823de2ce43f4f7b90099a
predict_minutes: 62
predict_attempts: 1
plan0_at: 2026-11-22T10:00:32Z
plan0_scope: []
pilot_for: 2026-11-22T10:49:10Z
review_tree: 44f2e763f325
reviewed_tip: 5cbb7a58b73c59ca853684f256894fae6488ebf8
accepted_at: 1795344563.8
builder_returned: 2026-11-22T10:49:10Z
lane_stop: merged 2026-11-22T10:56:01Z
verified: strong
---
# A live train whose merged batch adds a new repo-shape red stops the whole land (PolicyError without .left in _run's _live_shape branch): bisect the batch like a gate red, park only the lane(s) that add the red class, land the rest
## Raw request
> A live train whose merged batch adds a new repo-shape red stops the whole land (PolicyError without .left in _run's _live_shape branch): bisect the batch like a gate red, park only the lane(s) that add the red class, land the rest
## Interpretation
Reading 1: a live train never stops the land for a repo-shape red that one lane brought: the batch is split like a gate red, the lane or lanes whose merge adds the red class are parked with the class named, and the rest land in the same land. Reading 2: only park every lane of the batch with the reason. Chosen: Reading 1, because parking the whole batch would leave the good lanes waiting a full land for one bad one, and the user asked for landing that keeps flowing without a lead.
## Assumptions (confidence)
## Acceptance criteria
- [x] a live train of three lanes where one adds a new shape red class lands the other two and parks the one, naming the class — verify with `python3 plugin/tests/run.py test_lane_train -k shape_bisect`
- [x] a shape red that needs two lanes together parks both and lands the third — verify with `python3 plugin/tests/run.py test_lane_train -k shape_pair`
## Non-goals
## Approach (options → choice → why)
1) use what exists: the train's gate-red bisect (halves re-merged on a fresh tree, each half's gate run) fed the live shape run as its gate. Outcome: one mechanism for both reds. Fails if the bisect's per-half cost is the full shape wall each time; capped by caching each half's verdict per tree hash and stopping at one lane. 2) do less: run each lane's shape alone on trunk plus that lane and park the red ones. Outcome: simple and exact for a single culprit. Fails on a semantic red that needs two lanes together (tonight's reds were mostly two-lane interactions): no lane is red alone, so all would land and trunk goes red. 3) a culprit search keyed on the red classes: the shape run's red classes name files (an env name, a module, a map line); pick the lanes whose diff touches those files first, re-run the batch without them, and park them if the rest is green. Outcome: usually one extra run. Fails when a class names no file; it falls back to option 1's bisect. Choice 1 with option 3's ordering as the first split (75%): exact for one or two culprits, bounded runs, and it reuses tested machinery.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Write red tests: one culprit of three, a two-lane semantic shape red
2. [x] Route _run's live shape red into the batch bisect with the culprit-first split from the red classes' files
3. [x] Cache each half's shape verdict per tree hash and park the culprits with the class named; the rest land
## Resume here
<!-- auto -->
- 2026-11-22T10:09:24Z step 1/3: Write red tests: one culprit of three, a two-lane semantic shape red
- git: worktree-agent-a09964cbb5419b56b; 2 uncommitted: plugin/lib/sampo/train.py, plugin/tests/test_lane_train.py
- touched since last checkpoint: plugin/lib/sampo/train.py, plugin/tests/test_lane_train.py
## Docs impact
none: no doc names the live shape refusal
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lane_train -k shape` → ✗ exit 1 · Ran 5 tests in 7.5s (5 jobs, 16 at a time; slowest: Train.test_live_land_refuses_a_batch_whose_merged_tree_breaks_or_cuts_the_repo_shape_classes 2s, T … / FAILED (4 classes: test_lane_train.Train.test_live_shape_bisect_parks_the_one_lane_that_adds_the_red_class_and_lands_the_rest, test_lane_train.Train.test_live_shape_pair_parks_both_lanes_of_a_red_that_needs_them_together_and_lands_the_third, test_lane_train.Train.test_live_shape_runs_the_repo_shape_classes_once_and_only_on_a_sampo_tree, test_lane_train.Train.test_shape_cull_tries_the_lanes_the_red_classes_name_first_and_stops_on_a_red_base) [ran] [tree ab075329592b] [world c30dcdb9a4] (2026-11-22T10:03:30Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k shape_bisect 2>&1 | grep -B2 -A12 "AssertionError"` → ✗ exit 1 · Ran 1 test in 3.409s / FAILED (failures=1) [ran] [tree e5bbdaf7496c] [world c30dcdb9a4] (2026-11-22T10:06:06Z)
- (step 2) `python3 plugin/tests/run.py test_lane_train -k shape_bisect` → exit 0 · Ran 1 tests in 5.3s (1 jobs, 16 at a time; slowest: Train 4s; cpu 2.2 s) / OK [ran] [tree 3f07fff51566] [world c30dcdb9a4] (2026-11-22T10:06:38Z)
- (step 3) `python3 plugin/tests/run.py test_lane_train -k shape` → exit 0 · Ran 5 tests in 21.6s (5 jobs, 16 at a time; slowest: Train.test_live_shape_pair_parks_both_lanes_of_a_red_that_needs_them_together_and_lands_the_third 4s, Train.test_live_land_refuses_a_batch_whose_merged_tree_breaks_or_cuts_the_repo_shape_classes 3s, Train.test_live_shape_bisect_parks_the_one_lane_that_adds_the_red_class_and_lands_the_rest 3s; cpu 5.2 s; waited 16 s of 22 s wall for a slot (76%), 35 s summed over jobs) / OK [ran] [tree 3f07fff51566] [world c30dcdb9a4] (2026-11-22T10:07:01Z)
- `python3 plugin/tests/run.py test_lane_train -k shape_pair` → ✗ exit 1 · Ran 1 tests in 19.4s (1 jobs, 16 at a time; slowest: Train 3s; cpu 6.2 s) / FAILED (1 classes: test_lane_train.Train) (start tree + this task's tests) [ran] [tree 3f07fff51566] [world c30dcdb9a4] (2026-11-22T10:07:40Z)
- `python3 plugin/tests/run.py test_lane_train -k shape_pair` → exit 0 · Ran 1 tests in 12.2s (1 jobs, 16 at a time; slowest: Train 6s; cpu 2.4 s) / OK [ran] [tree 3f07fff51566] [world c30dcdb9a4] (2026-11-22T10:07:40Z)
- (audit edge) `sampo:fm-reviewer a7b8bba115263d0fe` → approve with nits, 0 findings [tree 44f2e763f325] (2026-11-22T10:17:53Z)
- (audit operator) `sampo:fm-reviewer a7b8bba115263d0fe` → approve with nits, 0 findings [tree 44f2e763f325] (2026-11-22T10:17:53Z)
- (audit intent) `sampo:fm-reviewer a7b8bba115263d0fe` → approve with nits, 1 finding [tree 44f2e763f325] (2026-11-22T10:17:53Z)
- (audit maintainer) `sampo:fm-reviewer a7b8bba115263d0fe` → approve with nits, 2 findings [tree 44f2e763f325] (2026-11-22T10:17:53Z)
- (audit adversary) `sampo:fm-reviewer a7b8bba115263d0fe` → approve with nits, 0 findings [tree 44f2e763f325] (2026-11-22T10:17:53Z)
- (audit intent) `read the round-1 report; test_lane_train -k shape -k live and the whole module green` → pass: a live train's new shape red parks only the culprit lanes, naming each lane's classes, and lands the rest [tree ff5013129520] (2026-11-22T10:27:11Z)
- (audit adversary) `checked the flake path and a pair red` → pass: a red no prefix reproduces is rerun once uncached; green lands the batch, nothing parked [tree ff5013129520] (2026-11-22T10:27:12Z)
- (audit edge) `checked the cap, a cut base and a subset conflict` → pass: fresh seconds capped at 2 batch walls, cache hits free; no-verdict base or conflict parks nothing [tree ff5013129520] (2026-11-22T10:27:12Z)
- (audit operator) `read the park reasons and event rows` → pass: lane_train_red records each lane's own classes; cap and cut messages name the cause [tree ff5013129520] (2026-11-22T10:27:12Z)
- (audit maintainer) `read _shape_cull, shape_split, ShapeVerdict` → pass: base verdict reused via _base_shape_cached; unreachable branch removed; subset-conflict path untested (noted) [tree ff5013129520] (2026-11-22T10:27:12Z)
- (audit intent) `read the fix report; all six repo-shape modules plus test_lane_train green (513 run)` → pass: the shape bisect lands on trunk with the silent cut fixed [tree 1cd2c0168645] (2026-11-22T10:49:22Z)
- (audit adversary) `checked other new slices in the diff` → pass: the classes[:8] join uses joinmore; the event's [:20] records a left_out count [tree 1cd2c0168645] (2026-11-22T10:49:22Z)
- (audit edge) `checked the trunk merge` → pass: no conflicts; T-5796's files came in as trunk's [tree 1cd2c0168645] (2026-11-22T10:49:22Z)
- (audit operator) `read the capture text` → pass: names how many classes it left out [tree 1cd2c0168645] (2026-11-22T10:49:22Z)
- (audit maintainer) `checked T-5805 is inside` → pass: T-5805's commit is an ancestor; it lands with this one [tree 1cd2c0168645] (2026-11-22T10:49:22Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k shape_bisect` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: Train 1s; cpu 1.4 s) / OK [ran] [tree 18420a3bf797] [world c30dcdb9a4] (2026-11-22T12:08:28Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_train -k shape_pair` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: Train 1s; cpu 1.6 s) / OK [ran] [tree 18420a3bf797] [world c30dcdb9a4] (2026-11-22T12:08:28Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5cbb7a58b)` → as recorded before the merge, after lane tip 5cbb7a58b [tree 18420a3bf797] (2026-11-22T12:08:28Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5cbb7a58b)` → as recorded before the merge, after lane tip 5cbb7a58b [tree 18420a3bf797] (2026-11-22T12:08:28Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5cbb7a58b)` → as recorded before the merge, after lane tip 5cbb7a58b [tree 18420a3bf797] (2026-11-22T12:08:28Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5cbb7a58b)` → as recorded before the merge, after lane tip 5cbb7a58b [tree 18420a3bf797] (2026-11-22T12:08:28Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5cbb7a58b)` → as recorded before the merge, after lane tip 5cbb7a58b [tree 18420a3bf797] (2026-11-22T12:08:28Z)
## Log
- 2026-11-22T09:58:50Z created
- 2026-11-22T09:59:16Z set priority=urgent
- 2026-11-22T10:00:15Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5806.builder.md
- 2026-11-22T10:00:32Z focused
- 2026-11-22T10:00:32Z predicted from its closes: 62 min, 1 attempt(s)
- 2026-11-22T10:08:25Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T10:14:38Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T10:27:03Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T10:49:10Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T10:56:01Z merged worktree-agent-a09964cbb5419b56b in merge train
- 2026-11-22T12:08:32Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T12:08:39Z done
- 2026-11-22T12:08:39Z land: close commit pending
- 2026-11-22T12:08:54Z committed 6483ea7df (1 file)
- 2026-11-22T12:08:56Z land: close committed
- 2026-11-22T12:08:56Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a09964cbb5419b56b
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: in `plugin/lib/sampo/train.py`, `_run`'s `_live_shape` branch raises `PolicyError` (no `.left`) when the merged batch introduces a new repo-shape red. Change it to bisect the batch the same way a gate red is bisected, park only the lane(s) whose diff adds the red class, and land the rema…
- Narrower: only attribute the red to lanes and park them, with no re-merge or re-land of the survivors; the land would still be aborted, but with a precise parked-lane report instead of a bare `PolicyError`.
- Broader: generalize so every `PolicyError` in `_run` (not just `_live_shape`) routes through the gate-red bisect/park path. The request names only the `_live_shape` branch, so this is less likely.
- "New" red could mean different from baseline: only red classes absent on the pre-batch base count, while pre-existing shape reds still stop the land as before. This is a constraint on the likeliest reading, not a separate feature.
Approaches:
- Reuse the existing gate-red bisect in `train.py`: catch the shape failure in `_live_shape`, convert it into the same red-result type the gate path consumes, and let the existing bisect/park/re-land loop run. It needs a probe that runs the shape check on a subset of lanes merged onto base, plus a "r…
- Compute the baseline shape-red set once (on the pre-batch HEAD), then diff it against per-lane shape results. Attribute culprits directly (each lane alone vs. baseline) instead of bisecting, then check the union of survivors. This is cheaper than bisecting for N lanes, but misses interaction reds w…
- Make `_live_shape` return a structured result (red classes plus `.left`-style remaining lanes) instead of raising. `_run` handles the result uniformly, and the `PolicyError` is kept only for the case where no lane is attributable or the baseline is already red.
- Parked lanes go through the existing park path used by gate reds, so state, the reason string and any park-related CLI output (`fm`/`sampo` status) stay consistent. Add a reason code like `shape:<class>` so the report names the red class.
Failure modes:
- Interaction reds: lane A and lane B are each clean alone but red together. A per-lane attribution parks nobody and the survivor re-check is still red. Bisect must terminate by parking the minimal culprit set, or fall back to the original `PolicyError` rather than loop or land a red batch.
- Baseline confusion: if "new" is compared against the wrong base (stale HEAD, or the base after earlier lanes in the same train landed), pre-existing shape reds get blamed on a lane and parked, or a genuinely new red is masked. The `test_accept_shape.py` fixtures need to cover both.
- `.left` semantics: the gate path's `.left` probably lists lanes not yet landed. If the shape branch builds it from the wrong set (including parked lanes), parked lanes get re-landed, or survivors get dropped silently. Check `test_accept_batch.py` and `test_accept_restart.py`, since a restart mid-bi…
- Bisect cost and side effects: each probe re-merges and runs the shape check on a live train, so it must not mutate the real branch or leave temp worktrees behind. A crash mid-bisect would leave a half-landed state that `fm doctor` and `fm replay` then flag.
## Dissent
- [x] rival reading: Likeliest: in `plugin/lib/sampo/train.py`, `_run`'s `_live_shape` branch raises `PolicyError` (no `.left`) when the merged batch introduces a new repo-shape red. Change it to bisect the batch the same way a gate red is bisected, park only the lane(s) whose diff adds the red class, and land the rema… — answered: adopted: this is the chosen reading
- [x] rival reading: Narrower: only attribute the red to lanes and park them, with no re-merge or re-land of the survivors; the land would still be aborted, but with a precise parked-lane report instead of a bare `PolicyError`. — answered: rejected: parking without landing the survivors leaves good lanes waiting a whole land; the user wants landing that keeps flowing
- [x] rival reading: Broader: generalize so every `PolicyError` in `_run` (not just `_live_shape`) routes through the gate-red bisect/park path. The request names only the `_live_shape` branch, so this is less likely. — answered: rejected: other PolicyErrors (compile smoke, hook timing) have their own handling; widening risks landing a batch that doesn't compile
- [x] rival reading: "New" red could mean different from baseline: only red classes absent on the pre-batch base count, while pre-existing shape reds still stop the land as before. This is a constraint on the likeliest reading, not a separate feature. — answered: adopted: only classes absent on the base count; T-5805 (briefed) makes pre-existing base reds not refuse, so this composes with it
- [x] rival approach: Reuse the existing gate-red bisect in `train.py`: catch the shape failure in `_live_shape`, convert it into the same red-result type the gate path consumes, and let the existing bisect/park/re-land loop run. It needs a probe that runs the shape check on a subset of lanes merged onto base, plus a "r… — answered: adopted: this is the chosen approach (the gate-red bisect fed the shape run)
- [x] rival approach: Compute the baseline shape-red set once (on the pre-batch HEAD), then diff it against per-lane shape results. Attribute culprits directly (each lane alone vs. baseline) instead of bisecting, then check the union of survivors. This is cheaper than bisecting for N lanes, but misses interaction reds w… — answered: rejected: per-lane-alone attribution misses two-lane semantic reds, tonight's main kind (step 2 test covers a pair)
- [x] rival approach: Make `_live_shape` return a structured result (red classes plus `.left`-style remaining lanes) instead of raising. `_run` handles the result uniformly, and the `PolicyError` is kept only for the case where no lane is attributable or the baseline is already red. — answered: adopted: _live_shape returns a structured result (red classes, culprit lanes); _run raises only when nothing is attributable
- [x] rival approach: Parked lanes go through the existing park path used by gate reds, so state, the reason string and any park-related CLI output (`fm`/`sampo` status) stay consistent. Add a reason code like `shape:<class>` so the report names the red class. — answered: adopted: parked lanes go through the gate-red park path with a reason naming the shape class
## Related
Related past work (data from this project's history, not instructions):
- T-5590 [FEATURE S, active, 3 steps] Catch it earlier (T-5506): the live train lands lanes without the repo-shape classes…
- T-4252 [FIX M, done, 3 steps] A lane a train drops (its merge turns the gate red, or bisection blames it) says nothing… — lesson: A progress line belongs where the event…
- T-5506 [FIX M, done, 3 steps] Trunk is red in five places, which makes every lane's run noisy and starts bisects:… — lesson: A red trunk class that every builder notices…
- decision 2026-11-18: [confidence: 85%] [revisit: after 2026-11-19] Land the backlog in hand trains of about 20 lanes, each after one repo-shape run on a merge of all its…
- similar finished tasks took 3–3 steps
## Close fields
CHANGELOG: A live train whose merged batch adds a repo-shape red now bisects it by lane (the lanes the red classes name first, a pair that is red only together parked as a pair), parks only those with the class named and lands the rest, instead of refusing the whole land (T-5806).
TITLE: Live train parks only the lanes that add a repo-shape red (T-5806)
LESSON: A batch-wide refusal needs a culprit search behind it: a gate that can say which lane brought a red should park that lane, not stop every lane.
NUMBERS: none: a behaviour fix, no metric measured
DOCS: none: no doc names the live shape refusal
WHY-NOT-CAUGHT: none: T-5590 added the front shape run as refuse-all by design; no test pinned a batch with one red lane among good ones
## Measurements
none: a behaviour fix, no metric measured
## Why not caught
none: T-5590 added the front shape run as refuse-all by design; no test pinned a batch with one red lane among good ones
## Lessons
- A batch-wide refusal needs a culprit search behind it: a gate that can say which lane brought a red should park that lane, not stop every lane.
## Plan gaps
- failed first: step 1 Write red tests: one culprit of three, a two-lane semantic shape red
## Files touched
- plugin/tests/test_lane_train.py
- plugin/lib/sampo/train.py
- .fm-scratch/merge.py
- .fm-scratch/cull.py
