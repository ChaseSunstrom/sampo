---
id: T-5179
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/moonground.py, plugin/lib/fmmoonground.py, plugin/tests/test_moons_ground.py]
depends_on: []
source: user
created: 2026-11-19T06:11:36Z
updated: 2026-11-22T23:05:22Z
parent: T-4338
big_key: k3
big_sig: a9eb14b6
harness_plan: big
builder_model: sonnet
big_base: 8bbc2c773aaad5bc92b7c65a7b1d3967c86ba4cf
base: b522e91d67e8397b16b0fc42ca5d9733626781d5
base_tree: 7c86cbe986dfcce436fc9aaa4803a4527edc3448
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-22T08:31:46Z
plan0_scope: [plugin/lib/sampo/moonground.py, plugin/lib/fmmoonground.py, plugin/tests/test_moons_ground.py]
builder_returned: 2026-11-22T08:39:39Z
pilot_for: 2026-11-22T08:39:39Z
review_tree: 8442961ea041
reviewed_tip: 68b096247025aa69ff496bd0cd502d7664f4d948
accepted_at: 1795337608.4
lane_stop: merged 2026-11-22T19:08:28Z
ptier: risky
ptier_why: sensitive: sha1(
verified: strong
unproven: [docs]
---
# Every kept moon graded new, partial or built against tasks, verbs and modules
## Raw request
> Child k3 of T-4338 (Moons at scale): Every kept moon graded new, partial or built against tasks, verbs and modules
## Interpretation
T-4338's Design, the interfaces this child touches:
- interface: moonground.py: ground(p) grades every kept moon not yet graded at its current text digest and ledger mark, appends {id, state new|partial|built, evidence, digest, at} to moons/grounding.jsonl, logs moons_ground {kept, grounded, new, partial, built}; state(p) -> {id: row}; model-free; briefs load once per run, never once per moon
## Assumptions (confidence)
## Acceptance criteria
- [x] on a fixture project a kept moon a done task restates is built with that task id, one a verb's help restates is built with the verb, one near an open task or a module's map line is partial with that evidence, the rest new; briefs load once per run; a moon is regraded only when its text digest or the newest closed task changed; a run completes while another process holds moonscale.store_lock; moons_ground logs the counts; no model is called — verify with `python3 plugin/tests/run.py test_moons_ground`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] tests first with fixture briefs, verb docs and a map file
2. [x] moonground.ground and state over moons/grounding.jsonl, reusing recall.nearest_done, recall.covered and recall.near_share; reads rows and fates without store_lock
## Resume here
## Docs impact
MASTER.md bullet and docs/map/files-lib-3.md line for fmmoonground
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_moons_ground` → ✗ exit 1 · Ran 8 tests in 23.4s (2 jobs, 16 at a time; slowest: Cost 1s, Grade 1s; cpu 8.2 s; waited 10 s of 23 s wall for a slot (44%), 11 s summed over jobs) / FAILED (2 classes: test_moons_ground.Cost, test_moons_ground.Grade) [ran] [tree e497504a6669] [world c30dcdb9a4] (2026-11-22T08:35:03Z)
- (step 2) `python3 plugin/tests/run.py test_moons_ground test_memory` → exit 0 · Ran 3 tests in 21.3s (1 jobs, 16 at a time; slowest: Grade 1s; cpu 11.0 s); 15 more green in the cache / OK [ran] [tree 8442961ea041] [world c30dcdb9a4] (2026-11-22T08:39:02Z)
- (ac 1) `python3 plugin/tests/run.py test_moons_ground` → exit 0 · Ran 0 tests in 5.4s (0 jobs, 16 at a time; slowest: ; cpu 3.9 s); 8 more green in the cache / OK [ran] [tree 8442961ea041] [world c30dcdb9a4] (2026-11-22T08:39:08Z)
- (audit intent) `fm-reviewer (sonnet) checked each AC clause` → all grading clauses met: done/verb/open/module/new with evidence, one brief load, regrade on digest or mark, no store lock, counts logged, no model [tree 8442961ea041] (2026-11-22T08:53:25Z)
- (audit adversary) `fm-reviewer checked sha1 use and inputs` → sha1 is a change digest, not security; no sink [tree 8442961ea041] (2026-11-22T08:53:25Z)
- (audit edge) `fm-reviewer traced torn rows and regrade` → no findings [tree 8442961ea041] (2026-11-22T08:53:26Z)
- (audit operator) `fm-reviewer estimated growth at 10k moons` → MEDIUM: every close appends a row per kept moon (~3 MB/close at 10k) and covered() re-tokenizes help per call; no caller yet, so captured before it runs [tree 8442961ea041] (2026-11-22T08:53:26Z)
- (audit maintainer) `fm-reviewer read tests and docs` → LOW: mark not in row-shape assert; ordering nit (captured) [tree 8442961ea041] (2026-11-22T08:53:26Z)
- (ac 1) `python3 plugin/tests/run.py test_moons_ground` → ✗ exit 1 · Ran 8 tests in 2.8s (2 jobs, 16 at a time; slowest: Cost 0s, Grade 0s; cpu 2.7 s) / FAILED (2 classes: test_moons_ground.Cost, test_moons_ground.Grade) [ran] [tree 097fdef8a464] [world c30dcdb9a4] (2026-11-22T19:14:42Z)
- (ac 1) `python3 plugin/tests/run.py test_moons_ground` → ✗ exit 1 · Ran 8 tests in 5.2s (2 jobs, 16 at a time; slowest: Cost 0s, Grade 0s; cpu 4.3 s) / FAILED (2 classes: test_moons_ground.Cost, test_moons_ground.Grade) [ran] [tree 588705f86700] [world c30dcdb9a4] (2026-11-22T20:16:06Z)
- (ac 1) `python3 plugin/tests/run.py test_moons_ground` → ✗ exit 1 · Ran 8 tests in 4.7s (2 jobs, 16 at a time; slowest: Cost 0s, Grade 0s; cpu 3.5 s) / FAILED (2 classes: test_moons_ground.Cost, test_moons_ground.Grade) [ran] [tree a25281a829c6] [world c30dcdb9a4] (2026-11-22T20:58:48Z)
- (ac 1) `python3 plugin/tests/run.py test_moons_ground` → ✗ exit 1 · Ran 8 tests in 3.1s (2 jobs, 16 at a time; slowest: Cost 0s, Grade 0s; cpu 2.5 s) / FAILED (2 classes: test_moons_ground.Cost, test_moons_ground.Grade) [ran] [tree ae44133e94ac] [world c30dcdb9a4] (2026-11-22T21:32:09Z)
- (ac 1) `python3 plugin/tests/run.py test_moons_ground` → exit 0 · Ran 8 tests in 10.2s (2 jobs, 16 at a time; slowest: Cost 1s, Grade 1s; cpu 8.5 s) / OK [ran] [tree 6dcdb13f7509] [world c30dcdb9a4] (2026-11-22T22:55:53Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 68b096247)` → as recorded before the merge, after lane tip 68b096247 [tree 6dcdb13f7509] (2026-11-22T22:55:53Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 68b096247)` → as recorded before the merge, after lane tip 68b096247 [tree 6dcdb13f7509] (2026-11-22T22:55:53Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 68b096247)` → as recorded before the merge, after lane tip 68b096247 [tree 6dcdb13f7509] (2026-11-22T22:55:53Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 68b096247)` → as recorded before the merge, after lane tip 68b096247 [tree 6dcdb13f7509] (2026-11-22T22:55:53Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 68b096247)` → as recorded before the merge, after lane tip 68b096247 [tree 6dcdb13f7509] (2026-11-22T22:55:53Z)
## Log
- 2026-11-19T06:11:36Z created
- 2026-11-22T08:30:28Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5179.builder.md
- 2026-11-22T08:31:46Z focused
- 2026-11-22T08:31:46Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-22T08:39:39Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T19:08:28Z merged worktree-agent-a5b2c444f0cd9bfaa in merge train
- 2026-11-22T19:14:18Z scope: widened by the lane diff reviewed and merged at tip 68b096247 (land)
- 2026-11-22T19:14:43Z land: close refused: T-5179 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_moons_ground → ✗ exit 1 · Ran 8 tests in 2.8s (2 jobs, 16 at a time; slowest: Cost 0s, Grade 0s; cpu 2.7 s) / FAILED (2 classes: test_moons_ground.Cost, test_moons_ground.Grade); test_moons_ground.Cost; test_moons_ground.Grade; its lane is kept @ 62d4c5fae88a 68b096247 87bce364e083
- 2026-11-22T20:16:06Z land: close refused: T-5179 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_moons_ground → ✗ exit 1 · Ran 8 tests in 5.2s (2 jobs, 16 at a time; slowest: Cost 0s, Grade 0s; cpu 4.3 s) / FAILED (2 classes: test_moons_ground.Cost, test_moons_ground.Grade); test_moons_ground.Cost; test_moons_ground.Grade; its lane is kept @ 01e8a4c0a79c 68b096247 f5b8d4d4d56b
- 2026-11-22T20:58:48Z land: close refused: T-5179 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_moons_ground → ✗ exit 1 · Ran 8 tests in 4.7s (2 jobs, 16 at a time; slowest: Cost 0s, Grade 0s; cpu 3.5 s) / FAILED (2 classes: test_moons_ground.Cost, test_moons_ground.Grade); test_moons_ground.Cost; test_moons_ground.Grade; its lane is kept @ 2f4d5a2c4198 68b096247 97dd67cf1279
- 2026-11-22T21:32:09Z land: close refused: T-5179 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_moons_ground → ✗ exit 1 · Ran 8 tests in 3.1s (2 jobs, 16 at a time; slowest: Cost 0s, Grade 0s; cpu 2.5 s) / FAILED (2 classes: test_moons_ground.Cost, test_moons_ground.Grade); test_moons_ground.Cost; test_moons_ground.Grade; its lane is kept @ cb5ea2730105 68b096247 3a59f3ca8839
- 2026-11-22T22:55:57Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T22:56:17Z done
- 2026-11-22T22:56:17Z land: close commit pending
- 2026-11-22T23:05:19Z committed a266edbea (1 file)
- 2026-11-22T23:05:21Z land: close committed
- 2026-11-22T23:05:22Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a5b2c444f0cd9bfaa
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5183 [PERFORMANCE M, planned, 3 steps] Moon vectors in a compact cache with a bucketed nearest search
- T-5178 [FEATURE M, planned, 3 steps] The moons store reads only what was appended
- T-5180 [FEATURE S, planned, 1 steps] The bar held: a sampled blind re-judge of kept moons
- decision 2026-11-04: [cites: user steer 2026-11-04: MOON CATALOGUE AT SCALE: grow the Moons catalogue to 10,000 candidate moons, all about what Sampo can do for its user…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Close fields
CHANGELOG: Every kept moon is graded new, partial or built against the done and open tasks, fm's verbs and the modules' map lines into moons/grounding.jsonl, model-free, with one brief load per run, regrading only on a changed moon or a newly closed task, and no store lock (T-5179).
TITLE: Every kept moon graded new, partial or built (T-5179)
LESSON: a bulk grader takes the caller's one load of briefs and verb docs (an optional argument on the shared helpers), so its cost never scales with the moons.
NUMBERS: none: a new grader; the test asserts one load_briefs call per run
DOCS: MASTER.md bullet and docs/map/files-lib-3.md line for fmmoonground
## Measurements
none: a new grader; the test asserts one load_briefs call per run
## Lessons
- a bulk grader takes the caller's one load of briefs and verb docs (an optional argument on the shared helpers), so its cost never scales with the moons.
## Files touched
- plugin/lib/sampo/recall.py
- plugin/tests/test_moons_ground.py
- plugin/lib/sampo/moonground.py
- plugin/lib/fmmoonground.py
- MASTER.md
- docs/map/files-lib-3.md
