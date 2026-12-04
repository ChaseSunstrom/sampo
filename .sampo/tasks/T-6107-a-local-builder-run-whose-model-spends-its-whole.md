---
id: T-6107
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-23T03:02:05Z
updated: 2026-11-23T03:40:11Z
asked: verbatim
builder_model: haiku
base: 5e4478142650ee1dfa14585029d3f11ed0facdd4
base_tree: b2dcfc7c3a66970ed9094b1f5059e9acff322704
predict_minutes: 48
predict_attempts: 1
plan0_at: 2026-11-23T03:13:34Z
plan0_scope: []
base_note: Calibration: this plan states Choice 70% where FIX M closes (331) held on the first finish 91% of the time: 21 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
builder_returned: 2026-11-23T03:20:09Z
pilot_for: 2026-11-23T03:20:09Z
reviewed_tip: 7ded844a131401912071af513f8f41dffe02379c
ptier: normal
ptier_why: claimed M; 163 changed lines; no linked test for plugin/lib/sampo/smith.py
accepted_tip: 7ded844a131401912071af513f8f41dffe02379c
accepted_at: 1795404095.4
review_tree: 4495d1337da2
pilot_done_for: 2026-11-23T03:20:09Z
pilot_done_tip: 7ded844a131401912071af513f8f41dffe02379c
pilot_outcome: accepted
lane_stop: merged 2026-11-23T03:34:56Z
verified: strong
---
# A local builder run whose model spends its whole output budget thinking (no text) twice…
## Raw request
> FIX: a local builder run whose model spends its whole output budget thinking (no text) twice runs the rest of that run with thinking off, and the profile learns it per model (T-6088: 3 empty replies, deadline before step 1).
> CONTEXT: the user (2026-11-22 21:0x): "try to use haiku for everything instead of sonnet, so we can get more done with the little usage we have left, and for every single failure/possible failure, have automations or something in place so stuff like that doesn't happen again, and cost is saved, and performance, and its faster".
> CONTEXT: failures seen this evening, each needing a lead turn: T-6090 parked on a lanes.py conflict twice, T-5707 and T-6061 parked (lanepilot.py, test_child_launch.py, lanes.py); T-6048 and T-6062 each grew a docs/map line past 2000 chars (test_docs.MapShards red at land); sampo lane recover refused T-6090 "builder's process is alive" after its agent had returned; sampo lane brief refused T-6089 "waits on T-6044: still building" after T-6044's merge 0ec3dc293 was in foreman/build; four builders lost a turn when the harness refused their .fm-scratch/report.md write ("Subagents should return findings as text"); T-6088's local run spent its output budget thinking 3 times and hit the deadline before step 1; sampo task prove refuses a test-only repair of a trunk red.
> DONE-WHEN: a stub endpoint that returns only reasoning twice makes the run switch thinking off and record it on the profile :: python3 plugin/tests/run.py test_localruns -k ThinkingBudget
## Interpretation
Reading 1 (chosen): the retry is per call and forgets. smith.complete_retrying (smith.py 2198) answers one reasoning-only reply with thinking off (the T-4210 retry, message near 2245) and keeps the size through think_record (smith.py 2119, which writes the THINK_FILE record through _think_update, 2065). But the 'off' flag is local to that call, so the next call starts with thinking on again, and a run whose model spent two empty replies goes on thinking until its deadline (the T-6088 run did, before step 1). The change: count reasoning-only replies per model on the Run (kept beside think_floor and decide_floor, smith.py near 2298); from the second one, every later call of that model in the run is sent with thinking off, and the profile's record (THINK_FILE, read by _think_rec at 2044 under think_key at 2004) takes arm 'off' so the next run starts off too. Reading 2: lower the output budget instead of turning thinking off: ruled out, because a smaller budget cuts the text the model still owes, and the thinking that spends the budget is the problem.
## Assumptions (confidence)
## Acceptance criteria
- [x] a stub endpoint that returns only reasoning twice makes the run switch thinking off and record it on the profile — verify with `python3 plugin/tests/run.py test_localruns -k ThinkingBudget`
## Non-goals
## Approach (options → choice → why)
1) Reuse Run.think_floor and decide_floor (smith.py near 2298), think_record and _think_update (2119, 2065) and the THINK_FILE record the exam already writes (arm fields, 2044). fails if: an 'off' arm written for a model sticks after the model is fixed and a healthy model runs without thinking for days: the THINK_LAPSE_DAYS rule (smith.py 251) must lapse it. 2) Turn thinking off for the whole run at the first empty reply. fails if: one reasoning-only reply is normal for a hard step, the T-4358 case. 3) Switch to another local profile after two empty replies. fails if: no other profile answers, which is the common case here. Choice 1 (70%). Never let a stubbed Popen's pid reach os.kill/os.killpg; never write real home paths, user names or hosts into tests or commits. 4) Do less: raise the local run's output token cap. fails if: the model thinks through any budget.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: ThinkingBudget red on trunk (a stub local endpoint answering only reasoning for two calls: the third call is sent with thinking off, the profile record in a temp state dir carries arm off for that model, a second model's record is untouched, and the arm lapses after THINK_LAPSE_DAYS)
2. [x] implementation in smith.complete_retrying (2198) and think_record (2119); no docs/map line
## Resume here
## Docs impact
none: the code comments and the ThinkingBudget docstring say it; no docs/map line
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_localruns -k ThinkingBudget` → ✗ exit 1 · Ran 7 tests in 4.2s (1 jobs, 16 at a time; slowest: ThinkingBudget 0s; cpu 3.8 s) / FAILED (1 classes: test_localruns.ThinkingBudget) [ran] [tree 76d064fde7dc] [world c30dcdb9a4] (2026-11-23T03:16:30Z)
- (step 2) `python3 plugin/tests/run.py test_localruns -k ThinkingBudget` → exit 0 · Ran 7 tests in 1.3s (1 jobs, 16 at a time; slowest: ThinkingBudget 0s; cpu 1.1 s) / OK [ran] [tree 4495d1337da2] [world c30dcdb9a4] (2026-11-23T03:17:12Z)
- (step 2) `python3 plugin/tests/run.py test_smith_think test_code_retry test_exam_think test_localruns test_plan_clock test_code_reason` → exit 0 · Ran 215 tests in 97.0s (43 jobs, 16 at a time; slowest: KeptArmPairs 83s, KeptArmSameArm 67s, KeptArmPick 61s; cpu 271.4 s; waited 62 s of 97 s wall for a slot (64%), 326 s summed over jobs; left free slots to others: a priority run 3 s of 97 s wall) / OK [ran] [tree 4495d1337da2] [world c30dcdb9a4] (2026-11-23T03:18:53Z)
- (step 2) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 89 tests in 21.1s (24 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 7s, DocsProof 3s, DocsImpactResolve 3s; cpu 31.5 s); 53 more green in the cache / OK [ran] [tree 4495d1337da2] [world c30dcdb9a4] (2026-11-23T03:19:27Z)
- (step 2) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 1.1s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 0.8 s) / OK [ran] [tree 4495d1337da2] [world c30dcdb9a4] (2026-11-23T03:19:29Z)
- `python3 plugin/tests/run.py test_localruns -k ThinkingBudget` → ✗ exit 1 · Ran 7 tests in 4.5s (1 jobs, 16 at a time; slowest: ThinkingBudget 0s; cpu 4.2 s) / FAILED (1 classes: test_localruns.ThinkingBudget) (start tree + this task's tests) [ran] [tree 4495d1337da2] [world c30dcdb9a4] (2026-11-23T03:19:52Z)
- `python3 plugin/tests/run.py test_localruns -k ThinkingBudget` → exit 0 · Ran 7 tests in 1.1s (1 jobs, 16 at a time; slowest: ThinkingBudget 0s; cpu 0.9 s) / OK [ran] [tree 4495d1337da2] [world c30dcdb9a4] (2026-11-23T03:19:52Z)
- (audit intent) `7ded844a1: two reasoning-only replies in one local run switch that model's later calls of the run to thinking off; the profile record arms off for THINK_LAPSE_DAYS and an exam grade replaces it; ThinkingBudget 7 ok (proved red->green), test_smith_think/test_code_retry/test_exam_think/test_localruns/test_plan_clock/test_code_reason 215 ok` → ok [tree 4495d1337da2] (2026-11-23T03:20:15Z)
- (audit edge) `a healthy model with two hard steps in one run is switched off for 14 days (lapses, exam regrades); plan calls keep T-4588's bound; --reason native ignores the record arm; a failed record write fails open to the per-call retry` → ok [tree 4495d1337da2] (2026-11-23T03:20:16Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 4495d1337da2] (2026-11-23T03:21:34Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 4495d1337da2] (2026-11-23T03:21:34Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 4495d1337da2] (2026-11-23T03:21:34Z)
- (ac 1) `python3 plugin/tests/run.py test_localruns -k ThinkingBudget` → exit 0 · Ran 7 tests in 1.5s (1 jobs, 16 at a time; slowest: ThinkingBudget 0s; cpu 1.1 s) / OK [ran] [tree 5c317a44a446] [world c30dcdb9a4] (2026-11-23T03:35:33Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7ded844a1)` → as recorded before the merge, after lane tip 7ded844a1 [tree 5c317a44a446] (2026-11-23T03:35:33Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7ded844a1)` → as recorded before the merge, after lane tip 7ded844a1 [tree 5c317a44a446] (2026-11-23T03:35:33Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7ded844a1)` → as recorded before the merge, after lane tip 7ded844a1 [tree 5c317a44a446] (2026-11-23T03:35:33Z)
## Log
- 2026-11-23T03:02:05Z created
- 2026-11-23T03:12:44Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6107.builder.md
- 2026-11-23T03:13:34Z focused
- 2026-11-23T03:13:34Z predicted from its closes: 48 min, 1 attempt(s)
- 2026-11-23T03:20:10Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-23T03:34:56Z merged worktree-agent-a085af91b07618944 in merge train
- 2026-11-23T03:35:36Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T03:35:40Z done
- 2026-11-23T03:35:40Z land: close commit pending
- 2026-11-23T03:40:10Z committed a0074c8f4 (1 file)
- 2026-11-23T03:40:11Z land: close committed
- 2026-11-23T03:40:11Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a085af91b07618944
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6108 [FIX M, planned, 2 steps] Sampo task prove accepts a test-only repair of a trunk red: red on the start tree's HEAD…
- T-6103 [FIX M, planned, 2 steps] A builder returns a lane that would pass the land's repo-shape gate: its finish check…
- T-6105 [FIX M, planned, 2 steps] A dependency whose merge is already in the integration branch counts as met at brief…
- decision 2026-11-05: [costly] Parked T-3006 at a one-way, ambiguous step: failing tests with a fake model: the state message, the deliberate trigger, the check-before-ed…
## Close fields
CHANGELOG: A local model that spends two calls of one run on thinking with no text now runs the rest of that run with thinking off, and its profile record says so (T-6107).
TITLE: Two reasoning-only replies turn a local model's thinking off for the run (T-6107)
LESSON: A per-call retry that answers one empty reply does not stop the next call from repeating the failure: a count across the run decides the rest of it.
NUMBERS: none: unit tests on a stub endpoint; no timing measured
DOCS: none: the code comments and the ThinkingBudget docstring say it; no docs/map line
WHY-NOT-CAUGHT: none: the per-call retry tests in test_code_retry pass one reasoning-only reply each and never check a second call of one run; ThinkingBudget now does
LENSES: cost: no extra model calls; at most one note and one record write per local model per run; error: a failed record write is caught and the in-run switch still applies, so it fails open to the old per-call behaviour; races: the record write runs under core.lock inside _think_update, counts are per Run; test: ThinkingBudget.test_two_reasoning_only_replies_turn_thinking_off_for_the_rest_of_the_run; input: only model replies are untrusted, and the record key is the profile name through think_key, never a path.
## Measurements
none: unit tests on a stub endpoint; no timing measured
## Why not caught
none: the per-call retry tests in test_code_retry pass one reasoning-only reply each and never check a second call of one run; ThinkingBudget now does
## Lessons
- A per-call retry that answers one empty reply does not stop the next call from repeating the failure: a count across the run decides the rest of it.
## Plan gaps
- failed first: step 1 test-first: ThinkingBudget red on trunk (a stub local endpoint answering only reasoning for two cal…
## Files touched
- plugin/tests/test_localruns.py
- plugin/lib/sampo/smith.py
