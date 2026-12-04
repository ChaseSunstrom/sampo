---
id: T-6307
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-25T07:56:06Z
updated: 2026-11-25T09:05:58Z
asked: derived
builder_model: haiku
base: 6752a4efca848ba741883058ed534893c1c561b9
base_tree: 3c69d291e2fb4988c2ce50af89d4ea8284c3fccd
predict_minutes: 26
predict_attempts: 1
plan0_at: 2026-11-25T08:06:53Z
plan0_scope: []
builder_returned: 2026-11-25T08:23:47Z
pilot_for: 2026-11-25T08:23:47Z
review_tree: 98a55780cbb1
reviewed_tip: 08ee32179d9201485723309634b5e5ce438956fd
ptier: small
ptier_why: claimed S
accepted_tip: 08ee32179d9201485723309634b5e5ce438956fd
accepted_at: 1795595155.1
pilot_outcome: accepted
pilot_done_for: 2026-11-25T08:23:47Z
pilot_done_tip: 08ee32179d9201485723309634b5e5ce438956fd
lane_stop: merged 2026-11-25T08:37:06Z
verified: strong
unproven: [docs, perf-typed]
---
# Express lanes ready at a train boundary ride one train together, ahead of the ordinary lanes, bisecting only on red: on 2026-11-25 07:28-07:55 four urgent or performance lanes rode four one-lane trains of ~9 min of gate each (36 min serial)
## Raw request
> Express lanes ready at a train boundary ride one train together, ahead of the ordinary lanes, bisecting only on red: on 2026-11-25 07:28-07:55 four urgent or performance lanes rode four one-lane trains of ~9 min of gate each (36 min serial)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] two express lanes ready at one boundary land in one train with one gate run — verify with `python3 plugin/tests/run.py test_train -k ExpressBatch`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: ExpressBatch red on trunk
2. [x] the land's express pick takes every ready express lane (up to the train size) into the next train; bisect on red as for ordinary trains
## Resume here
<!-- auto -->
- 2026-11-25T08:20:24Z step 1/2: test-first: ExpressBatch red on trunk
- git: worktree-agent-ac12e797724c21031; 3 uncommitted: plugin/lib/sampo/train.py, plugin/tests/test_express_lane.py, plugin/tests/test_train.py
- touched since last checkpoint: plugin/tests/test_train.py, plugin/tests/test_express_lane.py
## Docs impact
docs/map/files-lib-6.md (lane land --first express paragraph)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_train -k ExpressBatch` → ✗ exit 1 · Ran 2 tests in 64.6s (1 jobs, 16 at a time; slowest: ExpressBatch 37s; cpu 20.1 s) / FAILED (1 classes: test_train.ExpressBatch) [ran] [tree a6b140ad6ad0] [world c30dcdb9a4] (2026-11-25T08:09:49Z)
- (step 2) `python3 plugin/tests/run.py test_train -k ExpressBatch` → ✗ exit 1 · Ran 2 tests in 59.4s (1 jobs, 16 at a time; slowest: ExpressBatch 30s; cpu 16.0 s) / FAILED (1 classes: test_train.ExpressBatch) [ran] [tree 17e709eea03e] [world c30dcdb9a4] (2026-11-25T08:11:19Z)
- (step 2) `python3 plugin/tests/run.py test_train test_express_lane -k Express` → ✗ exit 1 · Ran 27 tests in 192.1s (26 jobs, 16 at a time; slowest: ExpressLand.test_t5848_live_express_lanes_past_the_default_batch_train_as_one_train 27s, Expre … n 64 s of 192 s wall) / FAILED (4 classes: test_train.ExpressTrainsTogether.test_express_gated_lanes_still_train_alone, test_express_lane.ExpressLand.test_an_express_lane_held_by_the_recheck_and_readmitted_still_trains_alone_ahead_of_the_rest, test_express_lane.ExpressLand.test_security_and_urgent_lanes_each_train_alone_before_the_ordinary_ones, test_express_lane.ExpressLand.test_t5848_gated_express_lanes_still_train_alone_with_no_batch_given) [ran] [tree 3123dfddf024] [world c30dcdb9a4] (2026-11-25T08:15:08Z)
- (step 2) `python3 plugin/tests/run.py test_train test_express_lane -k Express` → exit 0 · Ran 27 tests in 138.0s (26 jobs, 16 at a time; slowest: ExpressLand.test_t5848_live_express_lanes_past_the_default_batch_train_as_one_train 39s, ExpressBatch 36s, ExpressTrainsTogether.test_express_live_default_batch_does_not_cap_the_train 32s; cpu 183.9 s; waited 105 s of 138 s wall for a slot (76%), 878 s summed over jobs) / OK [ran] [tree 75c66987b6c5] [world c30dcdb9a4] (2026-11-25T08:20:24Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k ExpressBatch` → exit 0 · Ran 2 tests in 41.8s (1 jobs, 16 at a time; slowest: ExpressBatch 40s; cpu 16.0 s) / OK [ran] [tree 75c66987b6c5] [world c30dcdb9a4] (2026-11-25T08:21:40Z)
- (step 2) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 145 tests in 58.5s (41 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 11s, DocsProof 5s, DocsImpactResolve 4s; cpu 44.1 s; waited 28 s of 59 s wall for a slot (47%), 233 s summed over jobs); 7 more green in the cache / OK [ran] [tree 98a55780cbb1] [world c30dcdb9a4] (2026-11-25T08:23:01Z)
- (step 2) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 1.3 s) / OK [ran] [tree 98a55780cbb1] [world c30dcdb9a4] (2026-11-25T08:23:04Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 98a55780cbb1] (2026-11-25T08:25:44Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 98a55780cbb1] (2026-11-25T08:25:45Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k ExpressBatch` → exit 0 · Ran 2 tests in 36.4s (1 jobs, 16 at a time; slowest: ExpressBatch 33s; cpu 15.9 s) / OK [ran] [tree 88ed5b3d2ea4] [world c30dcdb9a4] (2026-11-25T09:05:27Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 08ee32179)` → as recorded before the merge, after lane tip 08ee32179 [tree 88ed5b3d2ea4] (2026-11-25T09:05:27Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 08ee32179)` → as recorded before the merge, after lane tip 08ee32179 [tree 88ed5b3d2ea4] (2026-11-25T09:05:27Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 08ee32179)` → as recorded before the merge, after lane tip 08ee32179 [tree 88ed5b3d2ea4] (2026-11-25T09:05:27Z)
## Log
- 2026-11-25T07:56:06Z created
- 2026-11-25T08:05:37Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6307.builder.md
- 2026-11-25T08:06:53Z focused
- 2026-11-25T08:06:53Z predicted from its closes: 26 min, 1 attempt(s)
- 2026-11-25T08:23:48Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-25T08:37:06Z merged worktree-agent-ac12e797724c21031 in merge train
- 2026-11-25T09:05:38Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-25T09:05:44Z done
- 2026-11-25T09:05:44Z land: close commit pending
- 2026-11-25T09:05:55Z committed 7209b2fcf (1 file)
- 2026-11-25T09:05:57Z land: close committed
- 2026-11-25T09:05:58Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ac12e797724c21031
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5534 [PERFORMANCE S, dropped, 3 steps] Express lanes at the head of a land train together as one batch, not one train each: six…
- T-5857 [PERFORMANCE M, dropped, 2 steps] Live land: express lanes lead one train with the ordinary lanes instead of a train of their own (ordinary lanes starved behind s…
- T-5726 [PERFORMANCE M, done, 2 steps] In live landing mode, express lanes (performance, security, urgent) train together in… — lesson: "Goes first" and "goes alone" are …
- decision 2026-11-06: Post-merge suite back on (supersedes the pause): a close runs only its criteria and affected tests, not the full suite, so the post-merge run is the…
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: Gated express lanes ready at one train boundary now train together in one train with one gate run, ahead of the ordinary lanes, instead of one train each (T-6307).
TITLE: Gated express lanes ready at one boundary train together (T-6307)
LESSON: An ordering rule that also isolates multiplies the per-train fixed cost by the queue length: batch the express lanes ready together and bisect on red.
NUMBERS: none: the one-gate-run property is pinned by the ExpressBatch tests; no live queue was timed.
DOCS: docs/map/files-lib-6.md (lane land --first express paragraph)
LENSES: cost: one gate run per express train instead of one per lane; error: a red gate bisects the batch and fails closed; races: none new, all changes are inside the `_land_trains` loop; test: test_two_express_lanes_ready_at_one_boundary_land_in_one_train_with_one_gate_run (red on trunk, four trains); input: lane ids and type/priority come from briefs, not outside text.
## Measurements
none: the one-gate-run property is pinned by the ExpressBatch tests; no live queue was timed.
## Lessons
- An ordering rule that also isolates multiplies the per-train fixed cost by the queue length: batch the express lanes ready together and bisect on red.
## Plan gaps
- failed first: step 1 test-first: ExpressBatch red on trunk
- failed first: step 2 the land's express pick takes every ready express lane (up to the train size) into the next train; …
## Files touched
- plugin/tests/test_train.py
- plugin/lib/sampo/train.py
- plugin/tests/test_express_lane.py
- docs/map/files-lib-6.md
