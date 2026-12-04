---
id: T-5823
type: PERFORMANCE
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-22T11:31:42Z
updated: 2026-11-22T22:31:10Z
asked: derived
builder_model: sonnet
base: 1ce75892a9b9d77405c96702792a1b08b0813156
base_tree: 61dcd1fdca7758ec0f790ac7efbca80060bb5351
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-22T11:32:08Z
plan0_scope: []
base_note: Calibration: this plan states Choice 80% where PERFORMANCE S closes (75) held on the first finish 100% of the time: 20 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
builder_returned: 2026-11-22T11:37:02Z
pilot_for: 2026-11-22T11:37:02Z
reviewed_tip: 5c3439abbcd2cd28aee9737b255f47948f3afc3c
accepted_at: 1795347437.3
lane_stop: merged 2026-11-22T12:46:15Z
ptier: small
ptier_why: claimed S
verified: strong
unproven: [meaning, perf-typed]
---
# The land retries every hand-close leftover after every train: _retry_due (train.py:3501)…
## Raw request
> The land retries every hand-close leftover after every train: _retry_due (train.py:3501) keys the refusal on _code_id(), the whole Sampo tree, and every train changes it, so the same 8 refusals (T-3265 24 times, T-3300 23, T-2878 22, T-3364 16 ...) cost about 1 min each, about 8 min per train boundary, before the next train starts. Retry an unchanged refusal only when the brief or lane tip changed, or the code of the gate that refused it changed, else back off (doubling per identical refusal, capped at REFUSAL_TTL_S); and run what's left after the next train, not before it
## Interpretation
Reading 1: _retry_due keeps T-4080's rule that a code change can change a close's answer, but stops treating every Sampo commit as that change: an identical refusal (same reason text, brief hash and lane tip) backs off, doubling the wait per identical refusal (10 min, 20, 40 ... capped at REFUSAL_TTL_S), and a refusal whose reason names a gate retries at once when the files of that gate changed. Reading 2: drop the code id from the key entirely. Chosen: Reading 1, because T-4080's case (a gate rule fixed on main) is real; the backoff bounds its cost instead of removing it.
## Assumptions (confidence)
## Acceptance criteria
- [x] An identical refusal with only the Sampo code changed backs off instead of retrying at every train boundary, while a brief or lane change, or a landed FIX, retries at once — verify with `python3 plugin/tests/run.py test_lane_land -k leftover_backoff`
## Non-goals
## Approach (options → choice → why)
1) count consecutive identical refusals in the brief's Log (the existing 'land: close refused: why @ hash tip code' lines) and require the wait to have passed before a code-only change retries. Outcome: 8 leftovers cost about 8 min once, then rarely. Fails if a real gate fix waits up to the backoff (bounded by REFUSAL_TTL_S, and QUEUED_AGAIN still releases a FIX's waiters at once). 2) key on the hash of the gate files (cli.py finish, core gates) instead of the whole tree. Outcome: fewer retries. Fails: those files change in most trains too. 3) run the leftover pass after the next train instead of before. Outcome: trains start sooner. Fails alone: the pass still runs every boundary. Choice 1 (80%), with the pass also moved after the train where the loop allows it.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red test in test_lane_land: a leftover refused 3 times with the same reason, brief and tip, and only the code id changed, is not retried until its backoff passes; a brief change retries at once; QUEUED_AGAIN still retries
2. [x] Implement the backoff in _retry_due/_refused_before reading the Log lines
3. [x] Run test_lane_land, test_train and test_left_out
## Resume here
## Docs impact
none: an internal land rule, no doc names it
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k leftover_backoff 2>&1 | tail -30` → ✗ exit 1 · Ran 5 tests in 6.6s (1 jobs, 16 at a time; slowest: LeftoverBackoff 2s; cpu 5.4 s) / FAILED (1 classes: test_lane_land.LeftoverBackoff) [ran] [tree 32cecb275533] [world c30dcdb9a4] (2026-11-22T11:33:25Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k leftover_backoff 2>&1 | tail -30` → exit 0 · Ran 5 tests in 3.8s (1 jobs, 16 at a time; slowest: LeftoverBackoff 2s; cpu 2.7 s) / OK [ran] [tree 64092f711421] [world c30dcdb9a4] (2026-11-22T11:33:41Z)
- (step 1) `python3 plugin/tests/run.py test_lane_land -k leftover_backoff 2>&1 | tail -30` → exit 0 · Ran 5 tests in 3.8s (1 jobs, 16 at a time; slowest: LeftoverBackoff 2s; cpu 2.7 s) / OK [ran] [tree 64092f711421] [world c30dcdb9a4] (2026-11-22T11:33:41Z)
- (step 1) `python3 plugin/tests/run.py test_lane_land -k leftover_backoff` → exit 0 · Ran 5 tests in 3.9s (1 jobs, 16 at a time; slowest: LeftoverBackoff 3s; cpu 2.7 s) / OK [ran] [tree 5ccdd5bcaef1] [world c30dcdb9a4] (2026-11-22T11:33:50Z)
- (step 2) `python3 plugin/tests/run.py test_postmerge` → exit 0 · Ran 34 tests in 18.0s (16 jobs, 16 at a time; slowest: PmShapeFirst 2s, PmRespawn 1s, PmSemanticRed.test_semantic_red_partners_whose_files_the_red_class_reads_are_named_first 1s; cpu 20.6 s) / OK [ran] [tree 5ccdd5bcaef1] [world c30dcdb9a4] (2026-11-22T11:34:09Z)
- (step 3) `python3 plugin/tests/run.py test_lane_land test_train test_left_out --deadline 500` → ✗ exit 1 · Ran 255 tests in 43.8s (183 jobs, 16 at a time; slowest: TrunkMoves 32s, ExpressTrainsTogether.test_express_live_lanes_train_together_ahead_of_the_ordinary_ones 14s, Land.test_ships_after_each_train 13s; cpu 322.6 s; waited 33 s of 44 s wall for a slot (75%), 37 s summed over jobs) / FAILED (2 classes: test_lane_land.Land.test_a_refused_close_is_remembered, test_lane_land.CloseFields.test_only_a_building_agents_trailing_lines_for_an_open_lane_with_commits_are_recorded) [ran] [tree 5ccdd5bcaef1] [world c30dcdb9a4] (2026-11-22T11:34:56Z)
- (step 3) `python3 plugin/tests/run.py test_lane_land test_train test_left_out test_postmerge --deadline 500` → ✗ exit 1 · Ran 248 tests in 57.4s (156 jobs, 16 at a time; slowest: TrunkMoves 31s, ExpressTrainsTogether.test_express_live_lanes_train_together_ahead_of_the_ordinary_ones 10s, Land.test_ships_after_each_train 10s; cpu 313.7 s; waited 37 s of 57 s wall for a slot (64%), 171 s summed over jobs; left free slots to others: a priority run 5 s of 57 s wall); 41 more green in the cache / FAILED (1 classes: test_lane_land.CloseFields) [ran] [tree 98888b89139a] [world c30dcdb9a4] (2026-11-22T11:36:18Z)
- (audit intent) `read the report and _refused_before change; leftover_backoff 5 tests red then green` → pass: identical refusal with only the code changed backs off 10 min doubling to REFUSAL_TTL_S [tree 98888b89139a] (2026-11-22T11:37:15Z)
- (audit adversary) `checked a real gate fix on main (T-4080's case)` → pass: waits at most the backoff; a landed FIX (QUEUED_AGAIN), a brief or tip change retry at once [tree 98888b89139a] (2026-11-22T11:37:16Z)
- (audit edge) `checked old Log lines without a code field` → pass: parse and count as code changed, a 10-minute backoff [tree 98888b89139a] (2026-11-22T11:37:16Z)
- (audit operator) `checked growth and the end-of-land closes` → pass: one Log line per retry, bounded by the 6 h cap; _close uses the same check [tree 98888b89139a] (2026-11-22T11:37:16Z)
- (audit maintainer) `read the changed T-4080 test` → pass: now asserts the backoff then a retry after the wait; CloseFields red is the known trunk red T-5774 fixes [tree 98888b89139a] (2026-11-22T11:37:16Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k leftover_backoff` → exit 0 · Ran 5 tests in 3.3s (1 jobs, 16 at a time; slowest: LeftoverBackoff 2s; cpu 2.5 s) / OK [ran] [tree a42f1fde24f3] [world c30dcdb9a4] (2026-11-22T19:33:06Z)
- (step 3) `python3 plugin/tests/run.py test_lane_land test_train test_left_out test_postmerge --deadline 500` → ✗ exit 1 · Ran 342 tests in 87.9s (223 jobs, 16 at a time; slowest: PipelineLanesTrainFirst.test_live_default_batch_takes_one_express_and_twenty_ordinary_lanes_a … LED (4 classes: test_lane_land.CloseFields.test_every_editing_agents_trailing_lines_are_recorded_for_an_open_lane_with_commits, test_lane_land.StaleCheckStart.test_stale_lane_whose_check_did_not_start_is_not_tried_again_on_every_poll, test_lane_land.StaleCheckStart.test_stale_lane_with_a_red_check_is_reported_and_does_not_train, test_lane_land.StaleCheckStart.test_stale_lane_wait_releases_a_close_whose_fix_landed_without_waiting_out_the_check) [ran] [tree a42f1fde24f3] [world c30dcdb9a4] (2026-11-22T19:33:06Z)
- (step 3) `python3 plugin/tests/run.py test_lane_land test_train test_left_out test_postmerge --deadline 500` → ✗ exit 1 · Ran 344 tests in 127.3s (182 jobs, 16 at a time; slowest: PipelineLanesTrainFirst 93s, TrunkMoves 31s, LeftoverKnownRed 15s; cpu 362.2 s; waited 27 s … LED (4 classes: test_lane_land.CloseFields.test_every_editing_agents_trailing_lines_are_recorded_for_an_open_lane_with_commits, test_lane_land.StaleCheckStart.test_stale_lane_whose_check_did_not_start_is_not_tried_again_on_every_poll, test_lane_land.StaleCheckStart.test_stale_lane_wait_releases_a_close_whose_fix_landed_without_waiting_out_the_check, test_lane_land.StaleCheckStart.test_stale_lane_with_a_red_check_is_reported_and_does_not_train) [ran] [tree d1fb7431bb02] [world c30dcdb9a4] (2026-11-22T20:27:10Z)
- (step 3) `python3 plugin/tests/run.py test_lane_land test_train test_left_out test_postmerge --deadline 500` → ✗ exit 1 · Ran 371 tests in 75.1s (207 jobs, 16 at a time; slowest: PipelineLanesTrainFirst.test_live_default_batch_takes_one_express_and_twenty_ordinary_lanes_a … LED (4 classes: test_lane_land.StaleCheckStart.test_stale_lane_wait_releases_a_close_whose_fix_landed_without_waiting_out_the_check, test_lane_land.StaleCheckStart.test_stale_lane_whose_check_did_not_start_is_not_tried_again_on_every_poll, test_lane_land.CloseFields.test_every_editing_agents_trailing_lines_are_recorded_for_an_open_lane_with_commits, test_lane_land.StaleCheckStart.test_stale_lane_with_a_red_check_is_reported_and_does_not_train) [ran] [tree cc0c79a47e0a] [world c30dcdb9a4] (2026-11-22T21:18:17Z)
- (step 3) `python3 plugin/tests/run.py test_lane_land test_train test_left_out test_postmerge --deadline 500` → exit 0 · Ran 463 tests in 236.7s (300 jobs, 16 at a time; slowest: PipelineLanesTrainFirst 150s, TrunkMoves 31s, RestartClose.test_restart_close_a_new_land_queues_every_leftover_after_its_first_train_not_before_it 27s; cpu 637.6 s; waited 69 s of 237 s wall for a slot (29%), 407 s summed over jobs; left free slots to others: fair share 32 s of 237 s wall); 4 more green in the cache / OK [ran] [tree 0018d016ea45] [world c30dcdb9a4] (2026-11-22T22:00:01Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5c3439abb)` → as recorded before the merge, after lane tip 5c3439abb [tree 0018d016ea45] (2026-11-22T22:00:01Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5c3439abb)` → as recorded before the merge, after lane tip 5c3439abb [tree 0018d016ea45] (2026-11-22T22:00:01Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5c3439abb)` → as recorded before the merge, after lane tip 5c3439abb [tree 0018d016ea45] (2026-11-22T22:00:01Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5c3439abb)` → as recorded before the merge, after lane tip 5c3439abb [tree 0018d016ea45] (2026-11-22T22:00:01Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5c3439abb)` → as recorded before the merge, after lane tip 5c3439abb [tree 0018d016ea45] (2026-11-22T22:00:01Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5c3439abb)` → as recorded before the merge, after lane tip 5c3439abb [tree 0018d016ea45] (2026-11-22T22:00:01Z)
## Log
- 2026-11-22T11:31:42Z created
- 2026-11-22T11:31:56Z set priority=urgent
- 2026-11-22T11:31:58Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5823.builder.md
- 2026-11-22T11:32:08Z focused
- 2026-11-22T11:32:08Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-22T11:37:03Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T12:46:15Z merged worktree-agent-a4c6f623c6e52e0ea in merge train
- 2026-11-22T19:33:07Z land: close refused: T-5823 not finished; failing (recorded):; step 3: python3 plugin/tests/run.py test_lane_land test_train test_left_out test_postmerge --deadline 500 → ✗ exit 1 · Ran 342 tests in 87.9s (223 jobs, 16 at a time; slowest: PipelineLanesTrainFirst.test_live_default_batch_takes_one_express_and_twenty_ordinary_lanes_a … LED (4 classes: test_lane_land.CloseFields.test_every_editing_agents_trailing_lines_a… @ af8d243d39fa 5c3439abb 7f781c51c5fa
- 2026-11-22T20:27:11Z land: close refused: T-5823 not finished; failing (recorded):; step 3: python3 plugin/tests/run.py test_lane_land test_train test_left_out test_postmerge --deadline 500 → ✗ exit 1 · Ran 344 tests in 127.3s (182 jobs, 16 at a time; slowest: PipelineLanesTrainFirst 93s, TrunkMoves 31s, LeftoverKnownRed 15s; cpu 362.2 s; waited 27 s … LED (4 classes: test_lane_land.CloseFields.test_every_editing_agents_trailing_lines_ar… @ f2476fdd0428 5c3439abb 43dedc7f8b7d
- 2026-11-22T21:18:18Z land: close refused: T-5823 not finished; failing (recorded):; step 3: python3 plugin/tests/run.py test_lane_land test_train test_left_out test_postmerge --deadline 500 → ✗ exit 1 · Ran 371 tests in 75.1s (207 jobs, 16 at a time; slowest: PipelineLanesTrainFirst.test_live_default_batch_takes_one_express_and_twenty_ordinary_lanes_a … LED (4 classes: test_lane_land.StaleCheckStart.test_stale_lane_wait_releases_a_close_… @ 89bac82918be 5c3439abb 1b55ee0c5f21
- 2026-11-22T22:00:08Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T22:00:14Z done
- 2026-11-22T22:00:14Z land: close commit pending
- 2026-11-22T22:31:08Z committed 46e392e75 (1 file)
- 2026-11-22T22:31:10Z land: close committed
- 2026-11-22T22:31:10Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a4c6f623c6e52e0ea
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3884 [PERFORMANCE M, done, 5 steps] The land's close pass retries every merged-open task on every land: 2026-11-08 01:01, 37… — lesson: A cache of refusals needs an ex…
- T-3969 [FIX S, active, 5 steps] The land's leftover pass: retry changed merged-open closes at each train boundary, and remove merged lanes of closed ta…
- T-4596 [FIX M, done, 2 steps] FIX: 55 lanes hold tasks still 'active' though their work is on the trunk: a hand train… — lesson: A step that lands work must close its ta…
- decision 2026-10-31: [costly] Tower filing waits for the user's call on the cold-read rule: Missions 5-8's files and the Mission 3-4 critiques stay unfiled after 4-12 pu…
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: The land no longer retries every hand-close leftover's identical refusal at each train boundary: a code-only change backs off 10 minutes, doubling per identical refusal up to 6 hours, while a brief or tip change or a landed FIX retries at once (T-5823).
TITLE: Leftover refusals back off on code-only changes (T-5823)
LESSON: A cache keyed on something every cycle changes (the whole tree) never hits: key it on what can change the answer, or bound the retry by a doubling wait.
NUMBERS: none: the saving (about 8 min per train boundary) is a land-time effect no test measures
DOCS: none: an internal land rule, no doc names it
## Measurements
none: the saving (about 8 min per train boundary) is a land-time effect no test measures
## Lessons
- A cache keyed on something every cycle changes (the whole tree) never hits: key it on what can change the answer, or bound the retry by a doubling wait.
## Plan gaps
- failed first: step 3 Run test_lane_land, test_train and test_left_out
## Files touched
- plugin/tests/test_lane_land.py
- plugin/lib/sampo/train.py
