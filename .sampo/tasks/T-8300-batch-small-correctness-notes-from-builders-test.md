---
id: T-8300
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/verifier.py, plugin/tests/test_verifying.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/tests/test_postmerge.py]
depends_on: []
source: discovered
created: 2026-11-29T23:25:30Z
updated: 2026-12-01T03:20:32Z
asked: derived
batch: [T-6039, T-8007]
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_verifying]
base: cf3e79618ab20b8626c38939343e62e6405e23af
base_tree: e80888cd6be227f1f47d730a88f2ee0a7034fa3a
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-11-30T17:41:07Z
plan0_scope: [plugin/lib/sampo/verifier.py, plugin/tests/test_verifying.py]
builder_model: sonnet
review_tree: 32e6ea1e5ce3
changes_asked: a2911ab03adc67b09
changes_asked_at: 2026-11-30T18:27:23Z
changes_asked_tree: 01e7820e3bc6
ptier: normal
ptier_why: claimed M; 4 files; 106 changed lines; no linked test for plugin/lib/sampo/lanes.py
verified: strong
unproven: [meaning]
deferred_to: T-9182
deferred_tree: 32e6ea1e5ce3
reviewed_tip: d7fff44b5ee165f9193c2890f2b42059f825f519
accepted_tip: d7fff44b5ee165f9193c2890f2b42059f825f519
accepted_at: 1796089694.5
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-12-01T03:20:24Z
lane_stop_tip: 41e17ef03152019f69ecd56515eeaa99c8072cad
recoveries: [run_unfinished@2026-11-30T21:21:39Z, run_unfinished@2026-12-01T00:03:11Z, run_unfinished@2026-12-01T01:09:39Z]
builder_returned: 2026-12-01T01:44:29Z
returned_tip: 1e106c4524b5751430a9a932496f329618396011
---
# Batch: Small correctness notes from builders: …; test_verifying.Independent red on trunk…
## Raw request
> T-6039: Small correctness notes from builders: lanes._pm_judge treats a timeout (124) in the alone-rerun as red alone (T-6032); train._refused_clash returns None for both a clean merge and a unionable clash (T-6014); docs-impact resolve (T-6026) LOWs: non-ASCII doc names can't resolve, .md matched inside a longer token, duplicated test helpers
> T-8007: FIX: test_verifying.Independent red on trunk: lanes.contract no longer names 'weakest link' (test_findings_need_a_reproducer_and_builders_name_their_weakest_link)
## Interpretation
Reading 1: do T-6039, T-8007 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8300. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-6039: Small correctness notes from builders: lanes._pm_judge treats a timeout (124) in the… works — verify with `python3 plugin/tests/run.py test_lanes -k pm_judge_timeout`
- [x] T-8007: test_verifying.Independent red on trunk: lanes.contract no longer names 'weakest link'… works — verify with `python3 plugin/tests/run.py test_verifying -k test_findings_need_a_reproducer_and_builders_name_their_weakest_link`
## Non-goals
## Approach (options → choice → why)
1. use what exists: treat exit 124 in the alone-rerun as an unknown outcome in lanes._pm_judge where the existing branch lives, and restore the 'weakest link' phrase in lanes.contract; fails if: 124 is also used for a real hang that should stay red. 2. do less: fix only the T-8007 test failure and leave the T-6039 notes open; likely outcome: the timeout and refused-clash notes stay wrong. 3. change the test's expected phrase instead of lanes.contract; fails if: the phrase was removed on purpose and the test then encodes a regression. Choice 1 (60%): the timeout branch and the contract text are both in code that already exists, and restoring the phrase keeps the test expectation unchanged.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_evidence_quality.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/sandbox.py, plugin/lib/sampo/ambient.py.
## Execution prompt
## Steps
1. [x] T-6039: Small correctness notes from builders: lanes._pm_judge treats a timeout (124) in the…
2. [x] T-8007: test_verifying.Independent red on trunk: lanes.contract no longer names 'weakest link'…
## Resume here
<!-- auto -->
- 2026-11-30T18:26:42Z steps 2/2 done
- git: foreman/T-8300; 4 uncommitted: plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/tests/test_postmerge.py, plugin/tests/test_verifying.py
- ruled out: 'red' after the tries (pm_run reverts any red record); a single pass stays pending (pm_run retries within one pass). Next: full test_postmerge and test_lanes o…
## Docs impact
none: CHANGELOG line already in the lane; no doc names this behaviour
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k pm_judge_timeout` → exit 0 · Ran 1 tests in 2.5s (1 jobs, 16 at a time; slowest: PmJudgeTimeout 0s; cpu 1.5 s) / OK [ran] [tree 5bc2a15461e6] [world c30dcdb9a4] (2026-11-30T17:44:06Z)
- (step 2) `python3 plugin/tests/run.py test_verifying -k test_findings_need_a_reproducer_and_builders_name_their_weakest_link` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: Independent 0s; cpu 1.5 s) / OK [ran] [tree 306247355123] [world c30dcdb9a4] (2026-11-30T17:45:02Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k pm_judge_timeout` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: PmJudgeTimeout 0s; cpu 1.4 s) / OK [ran] [tree 50727b248187] [world c30dcdb9a4] (2026-11-30T18:06:47Z)
- (step 2) `python3 plugin/tests/run.py test_verifying -k test_findings_need_a_reproducer_and_builders_name_their_weakest_link` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: Independent 0s; cpu 1.4 s) / OK [ran] [tree 50727b248187] [world c30dcdb9a4] (2026-11-30T18:06:52Z)
- `python3 plugin/tests/run.py test_lanes -k pm_judge_timeout` → ✗ exit 1 · Ran 1 tests in 7.3s (1 jobs, 16 at a time; slowest: PmJudgeTimeout 0s; cpu 6.8 s) / FAILED (1 classes: test_lanes.PmJudgeTimeout) (start tree + this task's tests) [ran] [tree 01e7820e3bc6] [world c30dcdb9a4] (2026-11-30T18:24:12Z)
- `python3 plugin/tests/run.py test_lanes -k pm_judge_timeout` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: PmJudgeTimeout 0s; cpu 1.4 s) / OK [ran] [tree 01e7820e3bc6] [world c30dcdb9a4] (2026-11-30T18:24:12Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k pm_judge_timeout` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: PmJudgeTimeout 0s; cpu 1.4 s) / OK [ran] [tree 01e7820e3bc6] [world c30dcdb9a4] (2026-11-30T18:25:09Z)
- (step 2) `python3 plugin/tests/run.py test_verifying -k test_findings_need_a_reproducer_and_builders_name_their_weakest_link` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: Independent 0s; cpu 1.4 s) / OK [ran] [tree 01e7820e3bc6] [world c30dcdb9a4] (2026-11-30T18:25:14Z)
- (audit intent) `fm-reviewer pass on the final delta` → the T-6039 and T-8007 decisions match the diff; no findings [tree 7753f8f36574] (2026-11-30T18:33:36Z)
- (audit adversary) `fm-reviewer pass on the final delta` → no findings: os.remove at release.py:2334 is unchanged and only under --abandon; _pm_judge's two callers sit inside pm_verify's try, so _PmTimedOut cannot escape to the runner [tree 7753f8f36574] (2026-11-30T18:33:37Z)
- (audit edge) `fm-reviewer pass on the final delta; fixed` → one MEDIUM found and fixed: a shape-pass red whose alone rerun timed out skipped the full suite in pm_verify (lanes.py:10338). The new test fails on the old code (['shape']) and passes on the fix; full test_postmerge 69 OK [tree 7753f8f36574] (2026-11-30T18:33:37Z)
- `python3 plugin/tests/run.py test_lanes -k pm_judge_timeout` → ✗ exit 1 · Ran 1 tests in 7.3s (1 jobs, 16 at a time; slowest: PmJudgeTimeout 0s; cpu 6.7 s) / FAILED (1 classes: test_lanes.PmJudgeTimeout) (start tree + this task's tests) [ran] [tree 7753f8f36574] [world c30dcdb9a4] (2026-11-30T18:39:43Z)
- `python3 plugin/tests/run.py test_lanes -k pm_judge_timeout` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: PmJudgeTimeout 0s; cpu 1.4 s) / OK [ran] [tree 7753f8f36574] [world c30dcdb9a4] (2026-11-30T18:39:43Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k pm_judge_timeout` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: PmJudgeTimeout 0s; cpu 1.4 s) / OK [ran] [tree 7753f8f36574] [world c30dcdb9a4] (2026-11-30T18:39:48Z)
- (step 2) `python3 plugin/tests/run.py test_verifying -k test_findings_need_a_reproducer_and_builders_name_their_weakest_link` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: Independent 0s; cpu 1.3 s) / OK [ran] [tree 7753f8f36574] [world c30dcdb9a4] (2026-11-30T18:39:52Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k pm_judge_timeout` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T18:39:48Z [ran] [tree 7753f8f36574] [world c30dcdb9a4] (2026-11-30T18:40:11Z)
- (ac 2) `python3 plugin/tests/run.py test_verifying -k test_findings_need_a_reproducer_and_builders_name_their_weakest_link` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T18:39:52Z [ran] [tree 7753f8f36574] [world c30dcdb9a4] (2026-11-30T18:40:11Z)
- (audit edge) `fm-reviewer pass on the final delta (intent, adversary, edge); test_lanes 1010 OK, test_postmerge 69 OK, test_verifying 12 OK on the final code; red→green proved for criterion 1` → one MEDIUM found and fixed: a shape-pass red whose alone rerun timed out skipped the full suite in pm_verify; a direct pm_verify test fails on the old code (['shape']) and passes on the fix [tree 7753f8f36574] (2026-11-30T18:40:11Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k pm_judge_timeout` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: PmJudgeTimeout 0s; cpu 1.4 s) / OK [ran] [tree 535cf09f4329ca695142eb95d6b2f60f9a48f870] [world c30dcdb9a4] (2026-11-30T18:48:33Z)
- (ac 2) `python3 plugin/tests/run.py test_verifying -k test_findings_need_a_reproducer_and_builders_name_their_weakest_link` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: Independent 0s; cpu 1.4 s) / OK [ran] [tree 535cf09f4329ca695142eb95d6b2f60f9a48f870] [world c30dcdb9a4] (2026-11-30T18:48:33Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 535cf09f4329] (2026-11-30T18:50:15Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 0c821d1c2548] (2026-11-30T18:52:18Z)
- (audit intent) `fm audit run (findings deferred to T-9003)` → ok [tree 0c821d1c2548] (2026-11-30T18:52:18Z)
- (audit adversary) `fm audit run (findings deferred to T-9003)` → ok [tree 0c821d1c2548] (2026-11-30T18:52:19Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k pm_judge_timeout` → exit 0 · Ran 1 tests in 7.6s (1 jobs, 16 at a time; slowest: PmJudgeTimeout 0s; cpu 1.6 s) / OK [ran] [tree 0c821d1c2548] [world c30dcdb9a4] (2026-11-30T21:28:43Z)
- (step 2) `python3 plugin/tests/run.py test_verifying -k test_findings_need_a_reproducer_and_builders_name_their_weakest_link` → exit 0 · Ran 1 tests in 22.6s (1 jobs, 16 at a time; slowest: Independent 1s; cpu 1.5 s; waited 20 s of 23 s wall for a slot (89%), 20 s summed over jobs) / OK [ran] [tree 0c821d1c2548] [world c30dcdb9a4] (2026-11-30T21:29:08Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k pm_judge_timeout` → exit 0 · Ran 1 tests in 3.9s (1 jobs, 16 at a time; slowest: PmJudgeTimeout 0s; cpu 1.6 s) / OK [ran] [tree 0c821d1c25482ef1349c9a3bd4f1fda6ca732f7f] [world c30dcdb9a4] (2026-11-30T21:31:07Z)
- (ac 2) `python3 plugin/tests/run.py test_verifying -k test_findings_need_a_reproducer_and_builders_name_their_weakest_link` → exit 0 · Ran 1 tests in 14.5s (1 jobs, 16 at a time; slowest: Independent 0s; cpu 1.5 s; waited 12 s of 14 s wall for a slot (80%), 12 s summed over jobs) / OK [ran] [tree 0c821d1c25482ef1349c9a3bd4f1fda6ca732f7f] [world c30dcdb9a4] (2026-11-30T21:31:07Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k pm_judge_timeout` → exit 0 · Ran 1 tests in 3.7s (1 jobs, 14 at a time; slowest: PmJudgeTimeout 0s; cpu 2.4 s) / OK [ran] [tree bc05ea618a7b] [world c30dcdb9a4] (2026-12-01T01:10:55Z)
- (step 2) `python3 plugin/tests/run.py test_verifying test_postmerge` → exit 0 · Ran 81 tests in 42.2s (39 jobs, 14 at a time; slowest: PmShapeFirst 4s, PmOneRunner 3s, CatchRate 2s; cpu 44.2 s; waited 18 s of 42 s wall for a slot (42%), 137 s summed over jobs; left free slots to others: a priority run 1 s of 42 s wall); 1 more green in the cache / OK [ran] [tree bc05ea618a7b] [world c30dcdb9a4] (2026-12-01T01:11:39Z)
- (audit intent) `the only change since the 18:52 fm-reviewer audits is a clean merge of foreman/build; the task's own +/- lines vs trunk are byte-identical to the audited 41e17ef0 delta (diff of diffs empty); pm_judge_timeout, test_verifying and test_postmerge green on the merged tree` → unchanged delta; T-6039 timed-out alone rerun gives no verdict and T-8007 contract test still match the criteria, both green after the merge [tree bc05ea618a7b] (2026-12-01T01:18:02Z)
- (audit edge) `the only change since the 18:52 fm-reviewer audits is a clean merge of foreman/build; the task's own +/- lines vs trunk are byte-identical to the audited 41e17ef0 delta (diff of diffs empty); pm_judge_timeout, test_verifying and test_postmerge green on the merged tree` → full test_lanes on the merged tree: 1013 tests, only LaneReexec red under 89% slot wait (30 s subprocess timeout), green alone in 2 s; unrelated to _pm_judge, filed as T-9178 [tree bc05ea618a7b] (2026-12-01T01:18:02Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k pm_judge_timeout` → exit 0 · Ran 1 tests in 2.4s (1 jobs, 14 at a time; slowest: PmJudgeTimeout 0s; cpu 1.4 s) / OK [ran] [tree bc05ea618a7bc05abfbcffa4c1f11e415a4928de] [world c30dcdb9a4] (2026-12-01T01:44:35Z)
- (ac 2) `python3 plugin/tests/run.py test_verifying -k test_findings_need_a_reproducer_and_builders_name_their_weakest_link` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 14 at a time; slowest: Independent 0s; cpu 1.3 s) / OK [ran] [tree bc05ea618a7bc05abfbcffa4c1f11e415a4928de] [world c30dcdb9a4] (2026-12-01T01:44:35Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree bc05ea618a7b] (2026-12-01T01:46:25Z)
- (audit intent) `fm audit run (findings deferred to T-9182)` → ok [tree 32e6ea1e5ce3] (2026-12-01T01:48:11Z)
- (audit adversary) `fm audit run (findings deferred to T-9182)` → ok [tree 32e6ea1e5ce3] (2026-12-01T01:48:11Z)
- (audit edge) `fm audit run (findings deferred to T-9182)` → ok [tree 32e6ea1e5ce3] (2026-12-01T01:48:12Z)
## Log
- 2026-11-29T23:25:30Z created
- 2026-11-30T02:54:10Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T02:54:25Z planning pass: scope plugin/lib/sampo/verifier.py, plugin/tests/test_verifying.py
- 2026-11-30T17:41:04Z lane: ~/.claude/foreman.lanes/T-8300 on foreman/T-8300
- 2026-11-30T17:41:07Z focused
- 2026-11-30T17:41:07Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-11-30T17:43:43Z set scope=['plugin/lib/sampo/verifier.py', 'plugin/tests/test_verifying.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py']
- 2026-11-30T17:43:46Z scope widened: lanes.py (_pm_judge's alone-rerun branch holds T-6039) and test_lanes.py (its red test); T-8007 stays in test_verifying
- 2026-11-30T17:58:34Z follow-ups settled: f-869773b7 captured T-8975
- 2026-11-30T17:58:36Z follow-ups settled: f-b4c4b7eb captured T-8976
- 2026-11-30T17:58:37Z decision: timed-out alone rerun raises _PmTimedOut (no verdict: pending, then timeout after the tries, no revert), not a blame; the shape pass falls through to the full suite on 124; T-8007 retargeted to agent_text() since contract() cuts the report paragraph by design
- 2026-11-30T18:03:44Z set scope=['plugin/lib/sampo/verifier.py', 'plugin/tests/test_verifying.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_postmerge.py']
- 2026-11-30T18:03:45Z scope widened: plugin/tests/test_postmerge.py holds the T-6039 shape-pass and pm_verify timeout tests (PmShapeFirst), next to the code they cover
- 2026-11-30T18:06:56Z NUMBERS: none: a branch condition and an exception path, no new run or call on the hot path
- 2026-11-30T18:06:56Z audit prep: reviewer pass on the T-6039 change and the T-8007 retarget running; test_postmerge OK (65+2 tests), test_verifying OK (11), test_lanes -k PmJudgeTimeout OK
- 2026-11-30T18:22:33Z hypothesis: a timed-out alone rerun, after its tries, records state timeout with timeout_classes and never reverts; a red state would revert in pm_run (line ~10896), so 'red' is ruled out; running test_postmerge -k timed_out tests it
- 2026-11-30T18:22:53Z result: hypothesis holds: the 3 timed_out tests pass; after the tries the state is timeout with timeout_classes [m.B] and no revert. Ruled out: 'red' after the tries (pm_run reverts any red record); a single pass stays pending (pm_run retries within one pass). Next: full test_postmerge and test_lanes on this code
- 2026-11-30T18:24:25Z NUMBERS: none: a branch condition and an exception path in the pm verify judge; no new run or call on the hot path
- 2026-11-30T18:27:33Z hypothesis: a shape-pass red whose alone rerun times out raises _PmTimedOut out of pm_verify's shape block, skipping the full suite; fix: catch it there and fall through to the full suite like an excused red
- 2026-11-30T18:29:38Z hypothesis: pm_verify's shape block drops a timed-out alone rerun's shape red straight to a pending/timeout record (no full suite); the HEAD probe in pm_run covered it in my earlier test, so a direct pm_verify call is the discriminator; fix: catch _PmTimedOut in the shape block and fall through
- 2026-11-30T18:40:33Z done
- 2026-11-30T18:40:52Z committed 5ae810164f (5 files)
- 2026-11-30T18:48:26Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T19:13:26Z land: parked: its change lands in CHANGELOG.md::* (task T-9010 (session bc38e64d)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-11-30T21:29:29Z scope: CHANGELOG.md holds this batch's own line (T-6039, T-8007) from commit 425755b43f; no edit this session
- 2026-11-30T21:30:08Z done
- 2026-11-30T21:30:44Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T00:11:17Z done
- 2026-12-01T00:12:19Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T01:17:29Z follow-ups settled: f-9e003186 x
- 2026-12-01T01:18:21Z done
- 2026-12-01T01:44:29Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T02:19:16Z merged foreman/T-8300 in merge train
- 2026-12-01T03:20:24Z merged foreman/T-8300 in merge train
- 2026-12-01T03:20:32Z lane removed: ~/.claude/foreman.lanes/T-8300
## Follow-ups captured
- [captured T-8975] FIX: FIX: train._refused_clash returns None for a unionable clash as well as a clean merge (T-6014, split from T-8300's batch) (f-869773b7 folded)
- [captured T-8976] FIX: FIX: docs-impact resolve LOWs (T-6026): non-ASCII doc names can't resolve, .md matched inside a longer token, duplicated test helpers (split from T-8300's batch) (f-b4c4b7eb folded)
- [x] FEATURE: test_lanes.LaneReexec red in a full test_lanes run under load (89% slot wait), green alone in 2 s: its 30 s subprocess timeout on plugin/bin/<name> likely too tight when the run is loaded; seen in T-8300's lane after merging foreman/build (f-9e003186 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-6831 [PERFORMANCE M, active, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesson…
- T-6632 [FEATURE M, done, 2 steps] Batch: MASTER.md and docs/map/*.md one-line en…; T-5513 part 2: shared registries confli… — lesson: A batch criterion that passes on th…
- T-6675 [FIX M, active, 9 steps] Batch: The Ward resolves a relative path writt…; Ward: a builder in another project's la…; FIX: the coordinator can't m…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_verifier.py
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
none: the red was a land-side lease clash; PmJudgeTimeout and PmShapeFirst cover the timeout path the fix changed
## Lessons
- Test a verify path by calling it directly: through pm_run the HEAD probe ran the full suite first and hid the shape-block bug
- A red_after_merge can be a land-side lease clash mislabelled as red: read the lease record and the red test's real verdict before changing code
- A red_after_merge park names the lane tip; a resume that finds no code fault must still move the tip (merge trunk and re-test) or the runner retakes the lane forever
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
- plugin/tests/test_verifying.py
- plugin/tests/test_postmerge.py
- CHANGELOG.md
