---
id: T-6155
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T03:56:20Z
updated: 2026-11-26T01:08:14Z
asked: derived
builder_model: sonnet
base: 7209b2fcf6764d189316c6b46ceae633daddd92e
base_tree: e5d66c5e9e7a308caf8ec51b74715aad25ac4c7b
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-23T04:36:21Z
plan0_scope: []
base_note: Calibration: this plan states Choice 70% where FEATURE M closes (862) held on the first finish 96% of the time: 26 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
pilot_for: 2026-11-25T09:06:13Z
pilot_done_for: 2026-11-25T09:06:13Z
pilot_done_tip: aeacda4b5968e4c4d67b69070a25364a75774fb0
pilot_outcome: exception
review_tree: ad26c1f3c8ef
pilot_tip: aeacda4b5968e4c4d67b69070a25364a75774fb0
pilot_ok: [adversary:aeacda4b5968e4c4d67b69070a25364a75774fb0]
changes_asked: lane-pilot
changes_asked_at: 2026-11-25T09:10:49Z
changes_asked_tree: ad26c1f3c8ef
pilot_code: 4d48e814c599
builder_returned: 2026-11-25T09:06:13Z
reviewed_tip: aeacda4b5968e4c4d67b69070a25364a75774fb0
ptier: normal
ptier_why: claimed M; 12 files; 1561 changed lines; no linked test for plugin/lib/fmredfirst.py, plugin/lib/sampo/callcards.py, plugin/lib/sampo/cli.py, 3 left out
accepted_tip: aeacda4b5968e4c4d67b69070a25364a75774fb0
accepted_at: 1795597935.9
lane_stop: merged 2026-11-25T09:24:05Z
verified: strong
unproven: [docs]
---
# Every S/M lane starts from red tests: at brief time the local model turns each criterion into a failing test, checked red on the base, and the builder's brief carries them and their failure output
## Raw request
> Every S/M lane starts from red tests: at brief time the local model turns each criterion into a failing test, checked red on the base, and the builder's brief carries them and their failure output
## Interpretation
A builder spends its first turns writing the failing tests its criteria name (step 1 of every S/M plan is 'test-first: … red on trunk'). Most criteria name a -k class that does not exist yet. Reading 1 (chosen): Sampo writes those tests ahead of time, off the critical path. When a task is planned (sampo task plan), a detached job asks the local model, through callcards._ask under workset's slot rules with a Haiku fallback and no call on a sensitive project, to turn each criterion whose -k class has no test into a failing test. The job runs it red on the base in a scratch tree (the T-6103 pattern) and stores the passing-red tests as a patch in the task's state. At brief time, a ready patch is embedded in the brief with its failure lines, and the builder starts from red tests. A test that passes on the base, fails to import, or arrives after the brief is dropped, and the criterion is left to the builder. The brief never waits for the writer. The lane records whether it started red-first. sampo cost --per-lane compares builder turns and first-pass rate for red-first and plain lanes of a class, and the class turns red-first off when its first-pass rate falls more than 5 points over 20 lanes (workset.gate's shape). T-6158 already records the brief-time red run of existing criteria; this task adds the tests that don't exist yet. Reading 2: write the tests at brief time. Ruled out as the main path because a local call of 30-120 s at brief time delays every builder's start, which the user's speed rule forbids.
## Assumptions (confidence)
## Acceptance criteria
- [x] a stub task with two criteria whose -k classes do not exist gets, at plan time and in a detached job, two tests from the stub local writer, run red on the base in a scratch tree and stored as a patch; its brief embeds them with their failure lines; a test that passes on the base, fails to import or arrives after the brief is dropped and the criterion is left to the builder; the brief call never waits for the writer — verify with `python3 plugin/tests/run.py test_lanes -k RedFirst`
- [x] the lane records whether it started red-first, sampo cost --per-lane compares builder turns and first-pass rate for red-first and plain lanes of a class, and the class turns red-first off when its first-pass rate falls more than 5 points over 20 lanes — verify with `python3 plugin/tests/run.py test_lanes -k RedFirstGate`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: callcards._ask and the slot rules, lanes._return_shape's scratch-tree run, verify_at_head's base run, T-6158's evidence recording, workset.gate for the per-class switch, and cost --per-lane for the readout. It fails if the local writer's tests are wrong or trivial: only tests that fail on the base for an assertion (not an import or syntax error) are kept, and the class gate turns it off when first-pass drops. 2) A Haiku reproducer agent per task (fm-reproducer). It fails because it is an agent run per lane, the cost this task removes. 3) Do less: embed only the criterion's exact failing command output. It fails because most criteria name a test that does not exist, so there is no output. Choice 1 (70%).
## Risks and rollback
Risk: a wrong or trivial generated test misleads the builder; only assertion failures on the base are kept, and the per-class gate turns it off when first-pass drops. Risk: the writer competes for the local server's 2 slots; it runs under workset's slot rules, niced, and is skipped when the slots are busy. Risk: the brief waits; it never does, and a late patch is dropped. Rollback: revert; stored patches are ignored by the old brief.
## Execution prompt
## Steps
1. [x] test-first: RedFirst and RedFirstGate red on trunk
2. [x] plan-time detached writer on the local client (callcards._ask, slot rules, Haiku fallback, static skip on a sensitive project), red check on the base in a scratch tree, patch stored in state; brief embeds a ready patch, never waits
3. [x] per-lane record, per-class gate in workset.gate's shape, cost readout; docs/map line
## Resume here
<!-- auto -->
- 2026-11-25T09:00:15Z step 1/3: test-first: RedFirst and RedFirstGate red on trunk
- git: worktree-agent-ab3bca29ef5fda0fc; 1 uncommitted: plugin/lib/sampo/redfirst.py
- touched since last checkpoint: plugin/lib/sampo/redfirst.py
## Docs impact
MASTER.md fmredfirst bullet; docs/map/files-lib-8.md fmredfirst line
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k RedFirst` → ✗ exit 1 · Ran 8 tests in 7.1s (2 jobs, 16 at a time; slowest: RedFirst 1s, RedFirstGate 0s; cpu 5.7 s) / FAILED (2 classes: test_lanes.RedFirst, test_lanes.RedFirstGate) [ran] [tree eebaa5900fe1] [world c30dcdb9a4] (2026-11-23T04:38:12Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k RedFirst` → ✗ exit 1 · Ran 8 tests in 3.6s (2 jobs, 16 at a time; slowest: RedFirst 2s, RedFirstGate 0s; cpu 2.6 s) / FAILED (1 classes: test_lanes.RedFirst) [ran] [tree 30a3f2c78f16] [world c30dcdb9a4] (2026-11-23T04:39:20Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k RedFirst` → ✗ exit 1 · Ran 8 tests in 3.1s (2 jobs, 16 at a time; slowest: RedFirst 2s, RedFirstGate 0s; cpu 2.6 s) / FAILED (1 classes: test_lanes.RedFirst) [ran] [tree b54b22405a00] [world c30dcdb9a4] (2026-11-23T04:39:48Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k RedFirst` → exit 0 · Ran 8 tests in 3.9s (2 jobs, 16 at a time; slowest: RedFirst 2s, RedFirstGate 0s; cpu 2.6 s) / OK [ran] [tree c4479bdedf16] [world c30dcdb9a4] (2026-11-23T04:40:02Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k RedFirst` → ✗ exit 1 · Ran 9 tests in 4.6s (2 jobs, 16 at a time; slowest: RedFirst 1s, RedFirstGate 0s; cpu 2.3 s) / FAILED (1 classes: test_lanes.RedFirst) [ran] [tree 2da7baaf058d] [world c30dcdb9a4] (2026-11-23T04:41:43Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k RedFirst` → exit 0 · Ran 9 tests in 12.0s (2 jobs, 16 at a time; slowest: RedFirst 2s, RedFirstGate 0s; cpu 2.7 s; waited 10 s of 12 s wall for a slot (84%), 10 s summed over jobs) / OK [ran] [tree 552bf2ac5a70] [world c30dcdb9a4] (2026-11-23T04:42:04Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k RedFirstGate` → exit 0 · Ran 2 tests in 1.7s (1 jobs, 16 at a time; slowest: RedFirstGate 0s; cpu 1.3 s) / OK [ran] [tree 29926347ceb3] [world c30dcdb9a4] (2026-11-23T04:42:39Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k RedFirst` → exit 0 · Ran 9 tests in 8.5s (2 jobs, 16 at a time; slowest: RedFirst 2s, RedFirstGate 0s; cpu 6.4 s) / OK [ran] [tree dd9e5302fe61] [world c30dcdb9a4] (2026-11-25T07:36:32Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k RedFirst` → ✗ exit 1 · Ran 22 tests in 10.9s (2 jobs, 16 at a time; slowest: RedFirst 5s, RedFirstGate 0s; cpu 4.7 s) / FAILED (1 classes: test_lanes.RedFirst) [ran] [tree b5fb17684486] [world c30dcdb9a4] (2026-11-25T07:44:08Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_lanes -k RedFirst 2>&1 | tail -150` → ✗ exit 1 · Ran 22 tests in 13.3s (2 jobs, 16 at a time; slowest: RedFirst 6s, RedFirstGate 0s; cpu 5.4 s) / FAILED (1 classes: test_lanes.RedFirst) [ran] [tree deb0f9af0295] [world c30dcdb9a4] (2026-11-25T07:48:09Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k RedFirst` → ✗ exit 1 · Ran 22 tests in 12.8s (2 jobs, 16 at a time; slowest: RedFirst 6s, RedFirstGate 0s; cpu 5.2 s) / FAILED (1 classes: test_lanes.RedFirst) [ran] [tree deb0f9af0295] [world c30dcdb9a4] (2026-11-25T07:48:26Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k RedFirst` → ✗ exit 1 · Ran 24 tests in 18.9s (2 jobs, 16 at a time; slowest: RedFirst 7s, RedFirstGate 0s; cpu 9.9 s) / FAILED (1 classes: test_lanes.RedFirst) [ran] [tree f11601caaf86] [world c30dcdb9a4] (2026-11-25T07:55:59Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k RedFirst` → exit 0 · Ran 24 tests in 14.5s (2 jobs, 16 at a time; slowest: RedFirst 7s, RedFirstGate 0s; cpu 10.2 s; waited 8 s of 14 s wall for a slot (52%), 8 s summed over jobs) / OK [ran] [tree ca39ae67f891] [world c30dcdb9a4] (2026-11-25T07:56:51Z)
- (step 5) `python3 plugin/tests/run.py test_left_out test_docs` → ✗ exit 1 · Ran 147 tests in 68.4s (43 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 7s, DocsProof 3s, DocsImpactResolve 3s; cpu 40.5 s; waited 50 s of 68 s wall for a slot (73%), 572 s summed over jobs; left free slots to others: a priority run 25 s of 68 s wall) / FAILED (1 classes: test_docs.MapShards) [ran] [tree 8e01a573b898] [world c30dcdb9a4] (2026-11-25T07:58:22Z)
- (step 6) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 1.1 s) / OK [ran] [tree 8e01a573b898] [world c30dcdb9a4] (2026-11-25T07:58:24Z)
- (step 7) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 85 tests in 111.5s (22 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 11s, DocsProof 4s, DocsImpactResolve 4s; cpu 40.0 s; waited 90 s of 112 s wall for a slot (80%), 727 s summed over jobs; left free slots to others: a priority run 20 s of 112 s wall); 62 more green in the cache / OK [ran] [tree ecbb31ea2bf5] [world c30dcdb9a4] (2026-11-25T08:00:27Z)
- `python3 plugin/tests/run.py test_lanes -k RedFirst` → ✗ exit 1 · Ran 24 tests in 11.0s (2 jobs, 16 at a time; slowest: RedFirst 2s, RedFirstGate 0s; cpu 7.5 s) / FAILED (2 classes: test_lanes.RedFirst, test_lanes.RedFirstGate) (start tree + this task's tests) [ran] [tree ecbb31ea2bf5] [world c30dcdb9a4] (2026-11-25T08:00:51Z)
- `python3 plugin/tests/run.py test_lanes -k RedFirst` → exit 0 · Ran 24 tests in 7.8s (2 jobs, 16 at a time; slowest: RedFirst 6s, RedFirstGate 0s; cpu 5.7 s; waited 6 s of 8 s wall for a slot (79%), 6 s summed over jobs) / OK [ran] [tree ecbb31ea2bf5] [world c30dcdb9a4] (2026-11-25T08:00:51Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k RedFirst` → ✗ exit 1 · Ran 33 tests in 23.8s (2 jobs, 16 at a time; slowest: RedFirst 8s, RedFirstGate 0s; cpu 10.4 s) / FAILED (1 classes: test_lanes.RedFirst) [ran] [tree 619702d1fc29] [world c30dcdb9a4] (2026-11-25T08:17:54Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k RedFirst` → ✗ exit 1 · Ran 39 tests in 21.8s (2 jobs, 16 at a time; slowest: RedFirst 10s, RedFirstGate 0s; cpu 7.3 s) / FAILED (1 classes: test_lanes.RedFirst) [ran] [tree e215e40414d9] [world c30dcdb9a4] (2026-11-25T08:21:15Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k RedFirst` → exit 0 · Ran 39 tests in 16.6s (2 jobs, 16 at a time; slowest: RedFirst 11s, RedFirstGate 0s; cpu 7.3 s; waited 15 s of 17 s wall for a slot (88%), 17 s summed over jobs) / OK [ran] [tree 9503a50e9669] [world c30dcdb9a4] (2026-11-25T08:21:37Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k RedFirst` → exit 0 · Ran 39 tests in 13.2s (2 jobs, 16 at a time; slowest: RedFirst 12s, RedFirstGate 0s; cpu 7.3 s) / OK [ran] [tree 9503a50e9669] [world c30dcdb9a4] (2026-11-25T08:23:08Z)
- (step 3) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 27 tests in 24.9s (8 jobs, 16 at a time; slowest: DocsProof 5s, TaskLifecycle 2s, DocTrace 1s; cpu 18.7 s); 120 more green in the cache / OK [ran] [tree 9503a50e9669] [world c30dcdb9a4] (2026-11-25T08:23:36Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 9503a50e9669] (2026-11-25T08:26:25Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k RedFirst` → exit 0 · Ran 40 tests in 15.6s (2 jobs, 16 at a time; slowest: RedFirst 9s, RedFirstGate 0s; cpu 11.1 s) / OK [ran] [tree 0a889d41022a] [world c30dcdb9a4] (2026-11-25T08:33:26Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k RedFirst` → ✗ exit 1 · Ran 44 tests in 64.2s (2 jobs, 16 at a time; slowest: RedFirst 33s, RedFirstGate 0s; cpu 18.3 s) / FAILED (1 classes: test_lanes.RedFirst) [ran] [tree 6b1897c6adf6] [world c30dcdb9a4] (2026-11-25T08:35:56Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k RedFirst` → exit 0 · Ran 44 tests in 6.8s (2 jobs, 16 at a time; slowest: RedFirst 5s, RedFirstGate 0s; cpu 5.7 s) / OK [ran] [tree 586cedbb818b] [world c30dcdb9a4] (2026-11-25T08:36:51Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k RedFirst` → exit 0 · Ran 44 tests in 6.8s (2 jobs, 16 at a time; slowest: RedFirst 6s, RedFirstGate 0s; cpu 5.7 s) / OK [ran] [tree 586cedbb818b] [world c30dcdb9a4] (2026-11-25T08:37:01Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k RedFirst` → exit 0 · Ran 44 tests in 10.5s (2 jobs, 16 at a time; slowest: RedFirst 10s, RedFirstGate 0s; cpu 6.7 s) / OK [ran] [tree 064f5835c133] [world c30dcdb9a4] (2026-11-25T08:37:51Z)
- (step 3) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 86 tests in 90.9s (22 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 21s, DocsImpactResolve 4s, DocsProof 4s; cpu 44.3 s; waited 69 s of 91 s wall for a slot (76%), 381 s summed over jobs); 61 more green in the cache / OK [ran] [tree e358a712dca1] [world c30dcdb9a4] (2026-11-25T08:39:53Z)
- (step 3) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 3.4s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 1.2 s) / OK [ran] [tree e358a712dca1] [world c30dcdb9a4] (2026-11-25T08:39:59Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e358a712dca1] (2026-11-25T08:42:15Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e358a712dca1] (2026-11-25T08:42:16Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 2e1576c69fad] (2026-11-25T08:47:30Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 2e1576c69fad] (2026-11-25T08:47:32Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k RedFirst` → ✗ exit 1 · Ran 46 tests in 14.9s (2 jobs, 16 at a time; slowest: RedFirst 9s, RedFirstGate 0s; cpu 11.6 s) / FAILED (1 classes: test_lanes.RedFirstGate) [ran] [tree 667b5f82620e] [world c30dcdb9a4] (2026-11-25T08:57:36Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k RedFirstGate` → ✗ exit 1 · Ran 3 tests in 2.1s (1 jobs, 16 at a time; slowest: RedFirstGate 0s; cpu 1.3 s) / FAILED (1 classes: test_lanes.RedFirstGate) [ran] [tree 667b5f82620e] [world c30dcdb9a4] (2026-11-25T08:58:41Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k RedFirstGate` → exit 0 · Ran 3 tests in 2.0s (1 jobs, 16 at a time; slowest: RedFirstGate 0s; cpu 1.5 s) / OK [ran] [tree 5bf064cea201] [world c30dcdb9a4] (2026-11-25T09:01:19Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k RedFirstGate` → exit 0 · Ran 3 tests in 1.6s (1 jobs, 16 at a time; slowest: RedFirstGate 0s; cpu 1.3 s) / OK [ran] [tree 5bf064cea201] [world c30dcdb9a4] (2026-11-25T09:01:23Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k RedFirst` → exit 0 · Ran 46 tests in 9.7s (2 jobs, 16 at a time; slowest: RedFirst 8s, RedFirstGate 0s; cpu 7.5 s) / OK [ran] [tree 5bf064cea201] [world c30dcdb9a4] (2026-11-25T09:01:34Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k RedFirst` → exit 0 · Ran 52 tests in 12.0s (2 jobs, 16 at a time; slowest: RedFirst 10s, RedFirstGate 0s; cpu 8.7 s) / OK [ran] [tree 8dc3f9d1cd65] [world c30dcdb9a4] (2026-11-25T09:02:43Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k RedFirst` → exit 0 · Ran 52 tests in 12.7s (2 jobs, 16 at a time; slowest: RedFirst 11s, RedFirstGate 0s; cpu 8.6 s) / OK [ran] [tree e03559413a85] [world c30dcdb9a4] (2026-11-25T09:04:33Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k RedFirstGate` → exit 0 · Ran 3 tests in 1.8s (1 jobs, 16 at a time; slowest: RedFirstGate 0s; cpu 1.3 s) / OK [ran] [tree e03559413a85] [world c30dcdb9a4] (2026-11-25T09:04:38Z)
- (step 3) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 27 tests in 32.1s (8 jobs, 16 at a time; slowest: DocsProof 4s, TaskLifecycle 1s, BoardClose 1s; cpu 18.4 s; waited 13 s of 32 s wall for a slot (42%), 91 s summed over jobs); 120 more green in the cache / OK [ran] [tree e03559413a85] [world c30dcdb9a4] (2026-11-25T09:05:13Z)
- (step 3) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 1.2 s) / OK [ran] [tree e03559413a85] [world c30dcdb9a4] (2026-11-25T09:05:18Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree e03559413a85] (2026-11-25T09:08:51Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree ad26c1f3c8ef] (2026-11-25T09:11:36Z)
- (audit intent) `read the open intent finding (gate needs RED_MIN lanes before it can switch off) against the criteria after 3 builder rounds and 2 pilot fix rounds` → real but a threshold choice, not a broken criterion; moved to T-6348 with the two edge/adversary MEDIUMs [tree ad26c1f3c8ef] (2026-11-25T09:12:12Z)
- (audit edge) `read the edge finding (re-planned task keeps the old lane_redfirst record)` → real, narrow (re-plan after a brief); moved to T-6348 [tree ad26c1f3c8ef] (2026-11-25T09:12:13Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k RedFirst` → ✗ exit 1 · Ran 53 tests in 27.2s (2 jobs, 16 at a time; slowest: RedFirst 13s, RedFirstGate 0s; cpu 8.9 s) / FAILED (1 classes: test_lanes.RedFirst) [ran] [tree 186fa77a26af] [world c30dcdb9a4] (2026-11-25T10:18:27Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k RedFirstGate` → exit 0 · Ran 3 tests in 1.8s (1 jobs, 16 at a time; slowest: RedFirstGate 0s; cpu 1.3 s) / OK [ran] [tree 186fa77a26af] [world c30dcdb9a4] (2026-11-25T10:18:27Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k RedFirst` → ✗ exit 1 · Ran 53 tests in 6.1s (51 jobs, 16 at a time; slowest: RedFirst.test_a_base_move_that_removes_the_module_drops_the_red_test 1s, RedFirst.test_a_record_for_criteria_that_changed_after_a_failed_spawn_is_not_embedded 1s, RedFirst.test_each_criterion_without_a_red_test_says_why_in_the_brief 1s; cpu 22.5 s) / FAILED (1 classes: test_lanes.RedFirst.test_a_test_that_arrives_after_the_brief_is_dropped) [ran] [tree a06342c28d79] [world c30dcdb9a4] (2026-11-25T12:41:00Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k RedFirst` → ✗ exit 1 · Ran 53 tests in 10.9s (51 jobs, 16 at a time; slowest: RedFirst.test_a_lowercase_word_after_k_gets_a_red_test_like_any_class 1s, RedFirst.test_a_base_move_unpacks_the_base_once_for_all_its_patches 1s, RedFirst.test_a_base_move_that_removes_the_module_drops_the_red_test 1s; cpu 21.9 s; waited 8 s of 11 s wall for a slot (70%), 88 s summed over jobs; left free slots to others: fair share 5 s of 11 s wall) / FAILED (1 classes: test_lanes.RedFirst.test_a_test_that_arrives_after_the_brief_is_dropped) [ran] [tree e835a3e9e4fd] [world c30dcdb9a4] (2026-11-25T15:28:49Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k RedFirst` → ✗ exit 1 · Ran 53 tests in 5.0s (51 jobs, 16 at a time; slowest: RedFirst.test_each_criterion_without_a_red_test_says_why_in_the_brief 1s, RedFirst.test_a_base_move_that_keeps_the_red_test_red_still_embeds_it 1s, RedFirst.test_a_resumed_lane_keeps_the_flag_of_its_first_brief 1s; cpu 22.9 s) / FAILED (1 classes: test_lanes.RedFirst.test_a_test_that_arrives_after_the_brief_is_dropped) [ran] [tree 7c42f6fc0333] [world c30dcdb9a4] (2026-11-25T17:00:41Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k RedFirst` → ✗ exit 1 · Ran 53 tests in 7.2s (51 jobs, 16 at a time; slowest: RedFirst.test_a_base_move_that_removes_the_module_drops_the_red_test 1s, RedFirst.test_a_base_move_that_keeps_the_red_test_red_still_embeds_it 1s, RedFirst.test_each_criterion_without_a_red_test_says_why_in_the_brief 1s; cpu 21.6 s; left free slots to others: fair share 3 s of 7 s wall) / FAILED (1 classes: test_lanes.RedFirst.test_a_test_that_arrives_after_the_brief_is_dropped) [ran] [tree 6a5e68c93e49] [world c30dcdb9a4] (2026-11-25T19:47:25Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k RedFirst` → ✗ exit 1 · Ran 53 tests in 2.4s (51 jobs, 16 at a time; slowest: RedFirst.test_each_criterion_without_a_red_test_says_why_in_the_brief 1s, RedFirst.test_a_base_move_that_removes_the_module_drops_the_red_test 1s, RedFirst.test_a_base_move_unpacks_the_base_once_for_all_its_patches 1s; cpu 20.1 s) / FAILED (1 classes: test_lanes.RedFirst.test_a_test_that_arrives_after_the_brief_is_dropped) [ran] [tree 093d5c567aca] [world c30dcdb9a4] (2026-11-25T20:38:05Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k RedFirst` → ✗ exit 1 · Ran 53 tests in 4.9s (51 jobs, 16 at a time; slowest: RedFirst.test_each_criterion_without_a_red_test_says_why_in_the_brief 1s, RedFirst.test_a_base_move_that_keeps_the_red_test_red_still_embeds_it 1s, RedFirst.test_a_base_move_that_removes_the_module_drops_the_red_test 1s; cpu 21.6 s) / FAILED (1 classes: test_lanes.RedFirst.test_a_test_that_arrives_after_the_brief_is_dropped) [ran] [tree d38768502c66] [world c30dcdb9a4] (2026-11-25T21:12:00Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k RedFirst` → ✗ exit 1 · Ran 53 tests in 4.9s (51 jobs, 16 at a time; slowest: RedFirst.test_each_criterion_without_a_red_test_says_why_in_the_brief 1s, RedFirst.test_a_base_move_that_keeps_the_red_test_red_still_embeds_it 1s, RedFirst.test_a_base_move_that_removes_the_module_drops_the_red_test 1s; cpu 21.6 s) / FAILED (1 classes: test_lanes.RedFirst.test_a_test_that_arrives_after_the_brief_is_dropped) [ran] [tree 00947a2732b0] [world c30dcdb9a4] (2026-11-25T21:32:57Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k RedFirst` → ✗ exit 1 · Ran 53 tests in 5.9s (51 jobs, 16 at a time; slowest: RedFirst.test_a_base_move_unpacks_the_base_once_for_all_its_patches 1s, RedFirst.test_each_criterion_without_a_red_test_says_why_in_the_brief 1s, RedFirst.test_a_base_move_that_removes_the_module_drops_the_red_test 1s; cpu 22.0 s) / FAILED (1 classes: test_lanes.RedFirst.test_a_test_that_arrives_after_the_brief_is_dropped) [ran] [tree 0a3a3fb165cb] [world c30dcdb9a4] (2026-11-25T23:43:50Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k RedFirst` → exit 0 · Ran 53 tests in 3.6s (51 jobs, 16 at a time; slowest: RedFirst.test_each_criterion_without_a_red_test_says_why_in_the_brief 1s, RedFirst.test_a_base_move_that_removes_the_module_drops_the_red_test 1s, RedFirst.test_a_base_move_that_keeps_the_red_test_red_still_embeds_it 1s; cpu 20.7 s) / OK [ran] [tree 387fc60850c7] [world c30dcdb9a4] (2026-11-26T01:07:48Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip aeacda4b5)` → as recorded before the merge, after lane tip aeacda4b5 [tree 387fc60850c7] (2026-11-26T01:07:48Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip aeacda4b5)` → as recorded before the merge, after lane tip aeacda4b5 [tree 387fc60850c7] (2026-11-26T01:07:48Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip aeacda4b5)` → as recorded before the merge, after lane tip aeacda4b5 [tree 387fc60850c7] (2026-11-26T01:07:48Z)
## Log
- 2026-11-23T03:56:20Z created
- 2026-11-23T04:36:07Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6155.builder.md
- 2026-11-23T04:36:21Z focused
- 2026-11-23T04:36:21Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-23T04:45:54Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-23T04:45:55Z lane pilot: a git attributes file names a driver: .gitattributes sets merge=sampo-map, which the git config defines (git would run it in the pilot's own calls)
- 2026-11-25T07:34:37Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-ab71600bdda2e845f removed, work kept on worktree-agent-ab71600bdda2e845f
- 2026-11-25T07:34:40Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6155.builder.md
- 2026-11-25T07:35:15Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-aa9baa7cb6ee069f3: its start point is now this checkout's (was ac31fc85a); work done in the other is not in this diff
- 2026-11-25T07:35:15Z focused
- 2026-11-25T07:40:10Z lead: dropped T-6155's builder_brief lease for T-6158's pilot fix round (T-6158 lands first); T-6155 merges trunk after it
- 2026-11-25T07:46:09Z lane pilot: its builder has not returned
- 2026-11-25T07:51:45Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-25T07:56:15Z lane pilot: its builder has not returned
- 2026-11-25T08:01:30Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-25T08:15:36Z lane pilot: changes needed: intent, adversary, edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-25T08:16:11Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-aa9baa7cb6ee069f3 removed, work kept on worktree-agent-aa9baa7cb6ee069f3 (forced: builder agent returned (its notification arrived); the alive process is this lead session)
- 2026-11-25T08:16:15Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6155.builder.md
- 2026-11-25T08:16:55Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a7c08716adff5c6ab: its start point is now this checkout's (was 78c5bc21e); work done in the other is not in this diff
- 2026-11-25T08:16:55Z focused
- 2026-11-25T08:24:04Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-25T08:31:22Z lane pilot: changes needed: intent, adversary, edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-25T08:32:34Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a7c08716adff5c6ab removed, work kept on worktree-agent-a7c08716adff5c6ab (forced: pilot fix round blocked by a stale pilot session's leases; builder applies its ANDON)
- 2026-11-25T08:32:38Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6155.builder.md
- 2026-11-25T08:32:52Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a5f0c92c15ba01c27: its start point is now this checkout's (was dd5c82727); work done in the other is not in this diff
- 2026-11-25T08:32:52Z focused
- 2026-11-25T08:40:15Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-25T08:47:37Z lane pilot: changes needed: edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-25T08:52:20Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a5f0c92c15ba01c27 removed, work kept on worktree-agent-a5f0c92c15ba01c27 (forced: builder returned (in-process builders share the lead's session, so it reads as alive); the pilot ended changes_asked and holds nothing)
- 2026-11-25T08:52:23Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6155.builder.md
- 2026-11-25T08:55:27Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-ab3bca29ef5fda0fc: its start point is now this checkout's (was 6752a4efc); work done in the other is not in this diff
- 2026-11-25T08:55:27Z focused
- 2026-11-25T09:06:13Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-25T09:11:37Z lane pilot: changes needed: intent, edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-25T09:24:05Z merged worktree-agent-ab3bca29ef5fda0fc in merge train
- 2026-11-25T10:18:28Z land: close refused: T-6155 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_lanes -k RedFirst → ✗ exit 1 · Ran 53 tests in 27.2s (2 jobs, 16 at a time; slowest: RedFirst 13s, RedFirstGate 0s; cpu 8.9 s) / FAILED (1 classes: test_lanes.RedFirst); test_lanes.RedFirst; its lane is kept @ 43ae1f6291c1 aeacda4b5 bfd6e0494c38
- 2026-11-25T12:41:01Z land: close refused: T-6155 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_lanes -k RedFirst → ✗ exit 1 · Ran 53 tests in 6.1s (51 jobs, 16 at a time; slowest: RedFirst.test_a_base_move_that_removes_the_module_drops_the_red_test 1s, RedFirst.test_a_record_for_criteria_that_changed_after_a_failed_spawn_is_not_embedded 1s, RedFirst.test_each_criterion_without_a_red_test_says_why_in_the_brief … @ 2f63c7ad1cb6 aeacda4b5 74d7f6e7e626
- 2026-11-25T15:28:50Z land: close refused: T-6155 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_lanes -k RedFirst → ✗ exit 1 · Ran 53 tests in 10.9s (51 jobs, 16 at a time; slowest: RedFirst.test_a_lowercase_word_after_k_gets_a_red_test_like_any_class 1s, RedFirst.test_a_base_move_unpacks_the_base_once_for_all_its_patches 1s, RedFirst.test_a_base_move_that_removes_the_module_drops_the_red_test 1s; cpu 21.9 s; w… @ e5174183a61a aeacda4b5 484eab598f2e
- 2026-11-25T17:00:41Z land: close refused: T-6155 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_lanes -k RedFirst → ✗ exit 1 · Ran 53 tests in 5.0s (51 jobs, 16 at a time; slowest: RedFirst.test_each_criterion_without_a_red_test_says_why_in_the_brief 1s, RedFirst.test_a_base_move_that_keeps_the_red_test_red_still_embeds_it 1s, RedFirst.test_a_resumed_lane_keeps_the_flag_of_its_first_brief 1s; cpu 22.9 s) / FAIL… @ ea7f61cc978a aeacda4b5 41f3fa7ccf8c
- 2026-11-25T19:47:25Z land: close refused: T-6155 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_lanes -k RedFirst → ✗ exit 1 · Ran 53 tests in 7.2s (51 jobs, 16 at a time; slowest: RedFirst.test_a_base_move_that_removes_the_module_drops_the_red_test 1s, RedFirst.test_a_base_move_that_keeps_the_red_test_red_still_embeds_it 1s, RedFirst.test_each_criterion_without_a_red_test_says_why_in_the_brief 1s; cpu 21.6 s; … @ 4bfda5d39104 aeacda4b5 e8365f825d75
- 2026-11-25T20:38:05Z land: close refused: T-6155 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_lanes -k RedFirst → ✗ exit 1 · Ran 53 tests in 2.4s (51 jobs, 16 at a time; slowest: RedFirst.test_each_criterion_without_a_red_test_says_why_in_the_brief 1s, RedFirst.test_a_base_move_that_removes_the_module_drops_the_red_test 1s, RedFirst.test_a_base_move_unpacks_the_base_once_for_all_its_patches 1s; cpu 20.1 s) / … @ 230583444d1a aeacda4b5 2fd6c7c18ae5
- 2026-11-25T21:12:00Z land: close refused: T-6155 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_lanes -k RedFirst → ✗ exit 1 · Ran 53 tests in 4.9s (51 jobs, 16 at a time; slowest: RedFirst.test_each_criterion_without_a_red_test_says_why_in_the_brief 1s, RedFirst.test_a_base_move_that_keeps_the_red_test_red_still_embeds_it 1s, RedFirst.test_a_base_move_that_removes_the_module_drops_the_red_test 1s; cpu 21.6 s) … @ 2efded405d9f aeacda4b5 54ce33c4ff8d
- 2026-11-25T21:32:57Z land: close refused: T-6155 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_lanes -k RedFirst → ✗ exit 1 · Ran 53 tests in 4.9s (51 jobs, 16 at a time; slowest: RedFirst.test_each_criterion_without_a_red_test_says_why_in_the_brief 1s, RedFirst.test_a_base_move_that_keeps_the_red_test_red_still_embeds_it 1s, RedFirst.test_a_base_move_that_removes_the_module_drops_the_red_test 1s; cpu 21.6 s) … @ 50ce7e5e0386 aeacda4b5 41dcb8eb5511
- 2026-11-25T23:43:51Z land: close refused: T-6155 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_lanes -k RedFirst → ✗ exit 1 · Ran 53 tests in 5.9s (51 jobs, 16 at a time; slowest: RedFirst.test_a_base_move_unpacks_the_base_once_for_all_its_patches 1s, RedFirst.test_each_criterion_without_a_red_test_says_why_in_the_brief 1s, RedFirst.test_a_base_move_that_removes_the_module_drops_the_red_test 1s; cpu 22.0 s) / … @ ecf4ed9d68a7 aeacda4b5 bdf0247cafc6
- 2026-11-26T01:07:56Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-26T01:08:05Z done
- 2026-11-26T01:08:05Z land: close commit pending
- 2026-11-26T01:08:13Z committed a186b5b2e (1 file)
- 2026-11-26T01:08:14Z land: close committed
- 2026-11-26T01:08:14Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ab3bca29ef5fda0fc
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6062 [PERFORMANCE M, done, 2 steps] Builder explore/edit split: a cheap explorer (Haiku or local) writes a working-set note… — lesson: A model's note is data: re-deriv…
- T-6160 [FIX M, active, 3 steps] Trunk red is stopped at the train, not found by the ship. A train runs, on its merged…
- T-6109 [FEATURE M, done, 2 steps] Every failure becomes an automation without a steer: at each land end and nightly, the… — lesson: A background observer hung on a land …
- decision 2026-11-16: [outward] Ship trunk to the public main (22nd renewal of the publish grant on T-4581, under the user's standing full-auto request): it carries the C…
- similar finished tasks took 2–2 steps
## Close fields
CHANGELOG: Plan-time red tests: each S or M task gets a failing test per criterion, checked red on the base and embedded in the builder brief (T-6155)
TITLE: Red tests written ahead for S and M lanes (T-6155)
LESSON: A slow writer belongs in a detached job at plan time; the brief reads what the job stored and never waits for it.
NUMBERS: sampo lane brief call, median of 30 on the RedFirst fixture: 49.0 ms before (hook stubbed) → 58.2 ms after (min 38.3 → 41.4 ms), scratch timing script
DOCS: MASTER.md fmredfirst bullet; docs/map/files-lib-8.md fmredfirst line
LENSES: cost: one spawn per S/M task at plan time, one writer call per criterion, bounded by workset slot rules; error: spawn OSError is printed and the plan goes on, job failures leave no patches and the brief omits the section (fails closed); races: the brief reads the stored record only, a late test is dropped; test: test_the_brief_never_waits_for_the_writer fails if the brief calls the writer; input: criteria text and writer output are untrusted, the patch is applied only after a red check on the base and the failure lines are embedded as data.
## Measurements
sampo lane brief call, median of 30 on the RedFirst fixture: 49.0 ms before (hook stubbed) → 58.2 ms after (min 38.3 → 41.4 ms), scratch timing script
## Lessons
- A slow writer belongs in a detached job at plan time; the brief reads what the job stored and never waits for it.
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/redfirst.py
- plugin/lib/sampo/lanes.py
- plugin/lib/fmredfirst.py
- plugin/lib/sampo/cost.py
- plugin/lib/sampo/cli.py
- plugin/tests/helpers.py
- docs/map/files-lib-8.md
- MASTER.md
- .fm-scratch/brief_time.py
- plugin/tests/run.py
- plugin/lib/sampo/callcards.py
- plugin/lib/sampo/fleet.py
- ANDON.md
- plugin/tests/test_callcards.py
