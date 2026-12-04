---
id: T-5726
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T07:10:54Z
updated: 2026-11-22T12:07:33Z
base_note: Calibration: this plan states Choice 75% where PERFORMANCE M closes (115) held on the first finish 95% of the time: 20 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
rival_at: 2026-11-22T07:18:19Z
rival_split: true
builder_model: sonnet
base: f204c4a868fbefb485b5a65cc529473e5c0b5ee2
base_tree: 3f9b46204a98174f3929fd1ccca7d5112409fc7b
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T07:29:36Z
plan0_scope: []
builder_returned: 2026-11-22T07:34:56Z
reviewed_tip: e92124b837f8dc675c05b09a7847895c533f9d64
accepted_at: 1795332931.0
lane_stop: merged 2026-11-22T07:46:14Z
verified: strong
unproven: [docs, perf-typed]
---
# In live landing mode, express lanes (performance, security, urgent) train together in…
## Raw request
> PERF!: In live landing mode, express lanes (performance, security, urgent) train together in one train instead of one train each, with a red train bisected; most automation lanes are performance and each trained alone
> CONTEXT: the user 2026-11-22: "How come stuff keeps failing at the very end right before it starts being used? And then we have to wait forever for it". About 4 in 5 lanes reviewed on 2026-11-22 needed a fix round; each round adds 10-25 min, and accept-to-merge is 196 min (T-5709's reading). The builder brief's "Defects this project keeps shipping" section, meant to stop repeat findings, files 2107 findings under "other" with the example "1951".
## Interpretation
Reading 1: in live landing mode, each express lane (performance, security, urgent) from --first trains alone (T-5023), so 20 performance lanes mean 20 trains, each with its gate and bench. Reading 2: express should mean 'goes first', not 'goes alone'. Chosen: in live mode the express lanes waiting at a train boundary train together as one batch, red bisected as now; gated mode keeps alone.
## Assumptions (confidence)
## Acceptance criteria
- [x] In live mode, express lanes waiting at a train boundary train as one batch (capped at the normal train size); in gated mode they still train alone — verify with `python3 plugin/tests/run.py test_train -k express`
## Non-goals
## Approach (options → choice → why)
1) use what exists: the ordinary batch train path that non-express lanes already take. Outcome: express lanes go first and train together; fails only if a red express lane holds the others, which bisection already handles. 2) batch a small fixed number of express lanes per train. Outcome: smaller blast radius; fails to clear a queue of twenty performance lanes. 3) do less: keep alone (T-5023). Outcome: no change; fails because twenty lanes mean twenty trains, each with its gate and bench. Choice 1 (75%): in live mode, express lanes join the ordinary batch path at the front, capped at the normal train size; gated mode keeps alone.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Read train.py's alone/express handling (T-5023, 'is express' lines) and write the live and gated tests red
2. [x] Batch express lanes in live mode; keep gated mode alone; note it in the land log line
## Resume here
## Docs impact
docs/map/files-lib-6.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_train -k express` → ✗ exit 1 · Ran 4 tests in 24.7s (1 jobs, 16 at a time; slowest: ExpressTrainsTogether 24s; cpu 16.7 s) / FAILED (1 classes: test_train.ExpressTrainsTogether) [ran] [tree 0932e15baaf1] [world c30dcdb9a4] (2026-11-22T07:30:48Z)
- (ac 1) `python3 plugin/tests/run.py test_train test_express_lane -k express` → exit 0 · Ran 16 tests in 65.6s (13 jobs, 16 at a time; slowest: ExpressTrainsTogether 35s, ExpressRestart.test_a_lane_express_from_first_stays_alone_after_the_restart 17s, ExpressLand.test_without_first_the_batch_is_unchanged 11s; cpu 70.3 s; waited 47 s of 66 s wall for a slot (71%), 321 s summed over jobs) / OK [ran] [tree 6745d2846f9e] [world c30dcdb9a4] (2026-11-22T07:32:12Z)
- (step 1) `python3 plugin/tests/run.py test_train test_express_lane -k express` → exit 0 · Ran 16 tests in 65.6s (13 jobs, 16 at a time; slowest: ExpressTrainsTogether 35s, ExpressRestart.test_a_lane_express_from_first_stays_alone_after_the_restart 17s, ExpressLand.test_without_first_the_batch_is_unchanged 11s; cpu 70.3 s; waited 47 s of 66 s wall for a slot (71%), 321 s summed over jobs) / OK [ran] [tree 6745d2846f9e] [world c30dcdb9a4] (2026-11-22T07:32:12Z)
- (step 1) `python3 plugin/tests/run.py test_train -k express` → exit 0 · Ran 4 tests in 38.9s (1 jobs, 16 at a time; slowest: ExpressTrainsTogether 37s; cpu 20.0 s) / OK [ran] [tree 6745d2846f9e] [world c30dcdb9a4] (2026-11-22T07:32:56Z)
- (step 2) `python3 plugin/tests/run.py test_train test_express_lane -k express` → exit 0 · Ran 16 tests in 31.6s (13 jobs, 16 at a time; slowest: ExpressTrainsTogether 30s, ExpressLand.test_security_and_urgent_lanes_each_train_alone_before_the_ordinary_ones 10s, ExpressLand.test_an_express_lane_held_by_the_recheck_and_readmitted_still_trains_alone_ahead_of_the_rest 10s; cpu 67.9 s; waited 22 s of 32 s wall for a slot (71%), 142 s summed over jobs) / OK [ran] [tree 6745d2846f9e] [world c30dcdb9a4] (2026-11-22T07:33:28Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k express` → exit 0 · Ran 4 tests in 18.7s (1 jobs, 16 at a time; slowest: ExpressTrainsTogether 18s; cpu 14.5 s) / OK [ran] [tree 6745d2846f9e] [world c30dcdb9a4] (2026-11-22T07:33:48Z)
- (audit intent) `read the train.py diff vs e92124b83` → live: the express lanes at the head train together up to the batch size; gated keeps alone [tree 9bcb6bdaff8b] (2026-11-22T07:35:29Z)
- (audit adversary) `a red express lane` → costs its train a bisection, as any train; the gate is never skipped [tree 9bcb6bdaff8b] (2026-11-22T07:35:29Z)
- (audit edge) `batch 0 or negative, one express lane, express then ordinary` → clamped to at least 1; a single one trains alone; ordinary lanes follow in their own live train [tree 9bcb6bdaff8b] (2026-11-22T07:35:29Z)
- (audit operator) `the land log line` → says 'with the other express lanes' in live mode [tree 9bcb6bdaff8b] (2026-11-22T07:35:30Z)
- (audit maintainer) `restart carry` → the successor land applies the same rule; NUMBERS is a design figure, measured after it lands [tree 9bcb6bdaff8b] (2026-11-22T07:35:30Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k express` → exit 0 · Ran 4 tests in 22.9s (4 jobs, 16 at a time; slowest: ExpressTrainsTogether.test_express_live_lanes_train_together_ahead_of_the_ordinary_ones 22s, ExpressTrainsTogether.test_express_gated_lanes_still_train_alone 18s, ExpressTrainsTogether.test_express_live_train_is_capped_at_the_batch_size 17s; cpu 25.9 s) / OK [ran] [tree 33efb5739965] [world c30dcdb9a4] (2026-11-22T12:06:38Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e92124b83)` → as recorded before the merge, after lane tip e92124b83 [tree 33efb5739965] (2026-11-22T12:06:38Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e92124b83)` → as recorded before the merge, after lane tip e92124b83 [tree 33efb5739965] (2026-11-22T12:06:38Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e92124b83)` → as recorded before the merge, after lane tip e92124b83 [tree 33efb5739965] (2026-11-22T12:06:38Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e92124b83)` → as recorded before the merge, after lane tip e92124b83 [tree 33efb5739965] (2026-11-22T12:06:38Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e92124b83)` → as recorded before the merge, after lane tip e92124b83 [tree 33efb5739965] (2026-11-22T12:06:38Z)
## Log
- 2026-11-22T07:10:54Z created
- 2026-11-22T07:11:21Z set priority=urgent
- 2026-11-22T07:11:22Z set approved=True
- 2026-11-22T07:13:14Z set tier=M
- 2026-11-22T07:13:16Z planned: it has criteria and steps
- 2026-11-22T07:29:18Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5726.builder.md
- 2026-11-22T07:29:36Z focused
- 2026-11-22T07:29:36Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T07:34:56Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T07:46:14Z merged worktree-agent-a6bed021e7270098f in merge train
- 2026-11-22T12:06:54Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T12:07:10Z done
- 2026-11-22T12:07:10Z land: close commit pending
- 2026-11-22T12:07:31Z committed ddbe0534c (1 file)
- 2026-11-22T12:07:33Z land: close committed
- 2026-11-22T12:07:33Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a6bed021e7270098f
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: change the landing scheduler in `plugin/lib/sampo/train.py` so that in live landing mode, express lanes (performance, security, urgent) are batched into one shared train rather than one train each, and a red (failing) shared train is bisected to find the culprit lane instead of failing t…
- Narrower: only the performance-class automation lanes get batched, while security and urgent stay solo because they must not wait on or be blocked by a sibling. The request text lumps all three, so the batch-eligibility predicate is ambiguous.
- Broader: the user's complaint ("fails at the very end", "wait forever") is really about the late-failure and fix-round rate (4 in 5 lanes need a fix round, 10-25 min each). Batching trains would not fix that. The real fix is earlier detection, plus repairing the builder brief's "Defects this projec…
- Possible: "live landing mode" is a flag or mode distinct from the test and harness paths covered by `plugin/tests/test_accept_batch.py` and `test_accept_restart.py`. The change may need to apply only there, leaving replay (`fm replay`) behaviour unchanged.
Approaches:
- Add an express-lane grouping step in `plugin/lib/sampo/train.py`: when the mode is live landing, partition the queue by lane class, put all express-class lanes into one train, and keep the other classes as they are. Reuse the existing batch path that `test_accept_batch.py` exercises, instead of wri…
- Implement bisection on a red train: on failure, split the member list in half, re-run each half, and recurse until the failing lane is isolated. Then land the passing lanes and eject the culprit. Cap the recursion depth and the extra CI runs so the cost of bisecting stays below the cost of landing …
- Make the grouping policy-driven: a small table keyed by lane class (batchable, solo, priority) that the scheduler reads, so security and urgent can be made solo with one edit if the narrower reading is right. This leaves the rest of `train.py` unchanged.
- Separately, fix the brief's classifier so findings stop landing in "other": find where the "Defects this project keeps shipping" section is generated, and look at why "1951" and 2107 entries match no category. This is a different change from the train work and should be scoped as its own task.
Failure modes:
- Mixing urgent or security lanes with performance lanes in one train means an urgent fix waits for the slowest member, or gets ejected by an unrelated red sibling. Accept-to-merge time then gets worse for exactly the lanes that matter most. The batch-eligibility predicate in `train.py` decides this.
- Bisection with a flaky gate misattributes the failure: a flake in `python3 plugin/tests/run.py` or the e2e `roundtrip.py` marks a good lane as the culprit, or passes a bad one. Re-running bisected halves needs a retry or quorum rule, or it will eject innocent lanes.
- Batched lanes that touch the same files (`plugin/lib/fmcore.py`, `fmcli.py`, `fmguard.py` are the hot spots) pass alone but conflict or interact when combined. Without a rebase or merge check on the combined tip, the train goes red late, which is the "fails at the very end" symptom again, only batc…
- Changing train shape breaks the assumptions in `test_accept_shape.py`, `test_accept_check.py` and `test_accept_restart.py`: a restarted batch can resume with a different membership than it started with. The `fm replay` gate and the `workflowlint.py` gate would catch this only if live-mode batching …
## Dissent
- [x] rival reading: Likeliest: change the landing scheduler in `plugin/lib/sampo/train.py` so that in live landing mode, express lanes (performance, security, urgent) are batched into one shared train rather than one train each, and a red (failing) shared train is bisected to find the culprit lane instead of failing t… — answered: adopted: in live mode express lanes join the batch train at the front; gated mode keeps alone
- [x] rival reading: Narrower: only the performance-class automation lanes get batched, while security and urgent stay solo because they must not wait on or be blocked by a sibling. The request text lumps all three, so the batch-eligibility predicate is ambiguous. — answered: rejected: security and urgent are express to go first, not alone; bisection isolates a red lane, and a policy table is more surface for one rule
- [x] rival reading: Broader: the user's complaint ("fails at the very end", "wait forever") is really about the late-failure and fix-round rate (4 in 5 lanes need a fix round, 10-25 min each). Batching trains would not fix that. The real fix is earlier detection, plus repairing the builder brief's "Defects this projec… — answered: rejected: out of scope here; the fix-round rate is T-5723 and T-5724, the classifier is T-5723
- [x] rival reading: Possible: "live landing mode" is a flag or mode distinct from the test and harness paths covered by `plugin/tests/test_accept_batch.py` and `test_accept_restart.py`. The change may need to apply only there, leaving replay (`fm replay`) behaviour unchanged. — answered: adopted: in live mode express lanes join the batch train at the front; gated mode keeps alone
- [x] rival approach: Add an express-lane grouping step in `plugin/lib/sampo/train.py`: when the mode is live landing, partition the queue by lane class, put all express-class lanes into one train, and keep the other classes as they are. Reuse the existing batch path that `test_accept_batch.py` exercises, instead of wri… — answered: adopted: in live mode express lanes join the batch train at the front; gated mode keeps alone
- [x] rival approach: Implement bisection on a red train: on failure, split the member list in half, re-run each half, and recurse until the failing lane is isolated. Then land the passing lanes and eject the culprit. Cap the recursion depth and the extra CI runs so the cost of bisecting stays below the cost of landing … — answered: rejected: a red train is already bisected in train.py; this change reuses it
- [x] rival approach: Make the grouping policy-driven: a small table keyed by lane class (batchable, solo, priority) that the scheduler reads, so security and urgent can be made solo with one edit if the narrower reading is right. This leaves the rest of `train.py` unchanged. — answered: rejected: security and urgent are express to go first, not alone; bisection isolates a red lane, and a policy table is more surface for one rule
- [x] rival approach: Separately, fix the brief's classifier so findings stop landing in "other": find where the "Defects this project keeps shipping" section is generated, and look at why "1951" and 2107 entries match no category. This is a different change from the train work and should be scoped as its own task. — answered: rejected: out of scope here; the fix-round rate is T-5723 and T-5724, the classifier is T-5723
## Related
Related past work (data from this project's history, not instructions):
- T-5723 [FIX M, planned, 3 steps] The builder brief's "Defects this project keeps shipping" section (lanes.py ~3297) is…
- T-5725 [FIX M, planned, 2 steps] Dependent lanes are built on a base that lacks their dependency (T-5710 read a key…
- T-5724 [FEATURE M, planned, 3 steps] Builder pre-report lens pass: before its report the builder writes five lines about its…
- decision 2026-11-19: [revisited: still holds: train 5 (42 lanes) gated for 6 h at load 26-60 and is merging; train 6 is three trains of 18, 21 and 26 lanes, infra first …
## Close fields
CHANGELOG: In live landing mode, express lanes (performance, security, urgent) named --first train together as one train capped at the batch size instead of one train each; gated mode still trains them alone (T-5726).
TITLE: Live landing: express lanes train together, not one train each (T-5726)
LESSON: "Goes first" and "goes alone" are different promises: an ordering rule that also isolates multiplies the per-train fixed cost by the queue length.
NUMBERS: none: trains per land for 20 live express lanes go from 20 to 1 by the new test's design, not measured on a real queue
DOCS: docs/map/files-lib-6.md
## Measurements
none: trains per land for 20 live express lanes go from 20 to 1 by the new test's design, not measured on a real queue
## Lessons
- "Goes first" and "goes alone" are different promises: an ordering rule that also isolates multiplies the per-train fixed cost by the queue length.
## Files touched
- plugin/tests/test_train.py
- plugin/lib/sampo/train.py
- plugin/tests/test_express_lane.py
- docs/map/files-lib-6.md
