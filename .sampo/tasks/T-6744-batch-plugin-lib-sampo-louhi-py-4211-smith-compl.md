---
id: T-6744
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/louhi.py, plugin/lib/sampo/smith.py, plugin/tests/test_louhi_loop.py]
depends_on: []
source: discovered
created: 2026-11-26T01:50:55Z
updated: 2026-11-28T18:11:21Z
asked: derived
batch: [T-4347, T-4361, T-4731, T-4732, T-4733, T-4765, T-4769, T-4777]
planned_by: run-plan
plan_verify: [python3 -m py_compile plugin/lib/sampo/louhi.py plugin/lib/sampo/smith.py, python3 -m pytest plugin/tests/test_louhi_loop.py -q]
base: 0e30b623fd54e963056a1f1bad72ed019e864a16
base_tree: c9ff65d2d46e8ab01275f55038b96fb3f346c4ca
predict_minutes: 21
predict_attempts: 1
plan0_at: 2026-11-28T15:33:11Z
plan0_scope: [plugin/lib/sampo/louhi.py, plugin/lib/sampo/smith.py, plugin/tests/test_louhi_loop.py]
builder_model: haiku
ptier: normal
ptier_why: claimed M; 8 files; 214 changed lines; no linked test for plugin/lib/sampo/smith.py
verified: strong
unproven: [meaning]
builder_returned: 2026-11-28T15:41:03Z
returned_tip: 752a595ca4e9a3bd739cc4d18fee842cac277451
pilot_for: 2026-11-28T15:41:03Z
review_tree: 3f28fb74d09c
pilot_reason: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit), adversary (refused: its Read or Grep was denied again, so it has no verdict, finding or audit); fm audit run: no verdict for adversary (refused: its Read or Grep was denied again
pilot_done_at: 2026-11-28T17:32:52Z
pilot_exc_tip: 752a595ca4e9a3bd739cc4d18fee842cac277451
pilot_exc_tries: 2
pilot_outcome: exception
pilot_done_for: 2026-11-28T15:41:03Z
pilot_done_tip: 752a595ca4e9a3bd739cc4d18fee842cac277451
lane_stop: merged 2026-11-28T18:11:17Z
---
# Batch: plugin/lib/sampo/louhi.py:4211 `_smith_…; - `complete_retrying` has no cost check…; _probe`, `_base_red` and the…
## Raw request
> T-4347: plugin/lib/sampo/louhi.py:4211 `_smith_findings` still calls `smodels.complete` at 1024 tokens with thinking on. It bypasses `think_start
> (noticed by an agent; research T-4297-review)
> T-4361: - `complete_retrying` has no cost check across its retries
> (noticed by an agent; research T-4295-review)
> T-4731: _probe`, `_base_red` and the ship/verify scratch trees need the same loss detection
> (noticed by an agent; research T-4728-review)
> T-4732: reach()` caches an empty result on any exception (train.py:723-732)
> (noticed by an agent; research T-4728-review)
> T-4733: the real remover of `/tmp/sampo-train-*` is still unidentified. Read the `watch_train_wt.sh` output
> (noticed by an agent; research T-4728-review)
> T-4765: - run.py:2346 comment still says "after communicate reaped it"
> (noticed by an agent; research T-4758-review)
> T-4769: --restart` still resets `waive_tries` (smith.py:1851), LOW
> (noticed by an agent; research T-4292-review3)
> T-4777: uses: x@` (empty ref) passes the `@` check at `workflowlint.py:524
> (noticed by an agent; research T-2564-review)
## Interpretation
Reading 1: do T-4347, T-4361, T-4731, T-4732, T-4733, T-4765, T-4769, T-4777 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6744. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-4347: plugin/lib/sampo/louhi.py:4211 `_smith_findings` still calls `smodels.complete` at 1024… works — verify with `python3 plugin/tests/run.py test_louhi -k smith_findings_thinking_budget`
- [x] T-4361: - `complete_retrying` has no cost check across its retries works — verify with `python3 plugin/tests/run.py test_louhi -k complete_retrying_cost`
- [x] T-4731: _probe`, `_base_red` and the ship/verify scratch trees need the same loss detection works — verify with `python3 plugin/tests/run.py test_probe -k scratch_loss_detection`
- [x] T-4732: reach()` caches an empty result on any exception (train.py:723-732) works — verify with `python3 plugin/tests/run.py test_train -k reach_cache_exception`
- [x] T-4733: The real remover of `/tmp/sampo-train-*` is still unidentified. Read the… works — verify with `python3 plugin/tests/run.py test_train -k sampo_train_remover`
- [x] T-4765: - run.py:2346 comment still says "after communicate reaped it" works — verify with `python3 plugin/tests/run.py test_run -k communicate_comment`
- [x] T-4769: --restart` still resets `waive_tries` (smith.py:1851), LOW works — verify with `python3 plugin/tests/run.py test_smith -k restart_waive_tries`
- [x] T-4777: Uses: x@` (empty ref) passes the `@` check at `workflowlint.py:524 works — verify with `python3 plugin/tests/run.py test_workflowlint -k empty_ref`
## Non-goals
## Approach (options → choice → why)
1. use what exists: fix each of the eight members in place, each with its own test, reusing the existing run.py -k runner and the current train, louhi, smith, run and workflowlint helpers; fails if: a change to a shared helper alters another member's behaviour and the single gate run does not catch it. 2. do less: close only T-4347 and T-4361 (the cost and budget bugs) now and leave the six hygiene items open; likely outcome: the batch closes partly done and the rest re-queues for another plan read. 3. write all eight RED tests first in one pass, then fix each member against its own test; fails if: one fix needs a plan change mid-batch, which the single plan read does not cover. Choice 1 (70%): option 1 with option 3's RED-first order, because the members touch separate functions and one gate run is cheaper than eight.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_louhi_models.py, plugin/tests/test_smith_keep_passing.py, docs/map/ops-2.md, plugin/tests/test_claude_gate.py, plugin/tests/test_proof_red_on_unfixed.py; past FIXes T-5386, T-5906, T-6698, T-7286.
## Execution prompt
## Steps
1. [x] T-4347: plugin/lib/sampo/louhi.py:4211 `_smith_findings` still calls `smodels.complete` at 1024…
2. [x] T-4361: - `complete_retrying` has no cost check across its retries
3. [x] T-4731: _probe`, `_base_red` and the ship/verify scratch trees need the same loss detection
4. [x] T-4732: reach()` caches an empty result on any exception (train.py:723-732)
5. [x] T-4733: The real remover of `/tmp/sampo-train-*` is still unidentified. Read the…
6. [x] T-4765: - run.py:2346 comment still says "after communicate reaped it"
7. [x] T-4769: --restart` still resets `waive_tries` (smith.py:1851), LOW
8. [x] T-4777: Uses: x@` (empty ref) passes the `@` check at `workflowlint.py:524
## Resume here
<!-- auto -->
- 2026-11-28T15:37:15Z step 7/8: T-4769: --restart` still resets `waive_tries` (smith.py:1851), LOW
- git: foreman/T-6744; 2 uncommitted: plugin/lib/sampo/smith.py, plugin/tests/test_louhi_loop.py
- touched since last checkpoint: plugin/tests/test_louhi_loop.py, plugin/lib/sampo/smith.py
## Docs impact
none: internal pins, no user-facing docs change
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_louhi -k smith_findings_thinking_budget` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: SmithFindingsThinkingBudget 0s; cpu 1.3 s) / OK [ran] [tree b8ea454d6b93] [world c30dcdb9a4] (2026-11-28T15:39:12Z)
- (step 2) `python3 plugin/tests/run.py test_louhi -k complete_retrying_cost` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: CompleteRetryingCost 0s; cpu 1.3 s) / OK [ran] [tree b8ea454d6b93] [world c30dcdb9a4] (2026-11-28T15:39:14Z)
- (step 3) `python3 plugin/tests/run.py test_probe -k scratch_loss_detection` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: ScratchLossDetection 0s; cpu 1.3 s) / OK [ran] [tree b8ea454d6b93] [world c30dcdb9a4] (2026-11-28T15:39:17Z)
- (step 4) `python3 plugin/tests/run.py test_train -k reach_cache_exception` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: ReachCacheException 0s; cpu 1.2 s) / OK [ran] [tree b8ea454d6b93] [world c30dcdb9a4] (2026-11-28T15:39:19Z)
- (step 5) `python3 plugin/tests/run.py test_train -k sampo_train_remover` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: SampoTrainRemover 0s; cpu 1.2 s) / OK [ran] [tree b8ea454d6b93] [world c30dcdb9a4] (2026-11-28T15:39:21Z)
- (step 6) `python3 plugin/tests/run.py test_run -k communicate_comment` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: CommunicateComment 0s; cpu 1.2 s) / OK [ran] [tree b8ea454d6b93] [world c30dcdb9a4] (2026-11-28T15:39:24Z)
- (step 7) `python3 plugin/tests/run.py test_smith -k restart_waive_tries` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: RestartWaiveTries 0s; cpu 1.3 s) / OK [ran] [tree b8ea454d6b93] [world c30dcdb9a4] (2026-11-28T15:39:26Z)
- (step 8) `python3 plugin/tests/run.py test_workflowlint -k empty_ref` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: EmptyRef 0s; cpu 1.3 s) / OK [ran] [tree b8ea454d6b93] [world c30dcdb9a4] (2026-11-28T15:39:29Z)
- (ac 1) `python3 plugin/tests/run.py test_louhi -k smith_findings_thinking_budget` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T15:39:12Z [ran] [tree b8ea454d6b93] [world c30dcdb9a4] (2026-11-28T15:40:08Z)
- (ac 2) `python3 plugin/tests/run.py test_louhi -k complete_retrying_cost` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T15:39:14Z [ran] [tree b8ea454d6b93] [world c30dcdb9a4] (2026-11-28T15:40:08Z)
- (ac 3) `python3 plugin/tests/run.py test_probe -k scratch_loss_detection` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T15:39:17Z [ran] [tree b8ea454d6b93] [world c30dcdb9a4] (2026-11-28T15:40:08Z)
- (ac 4) `python3 plugin/tests/run.py test_train -k reach_cache_exception` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T15:39:19Z [ran] [tree b8ea454d6b93] [world c30dcdb9a4] (2026-11-28T15:40:08Z)
- (ac 5) `python3 plugin/tests/run.py test_train -k sampo_train_remover` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T15:39:21Z [ran] [tree b8ea454d6b93] [world c30dcdb9a4] (2026-11-28T15:40:08Z)
- (ac 6) `python3 plugin/tests/run.py test_run -k communicate_comment` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T15:39:24Z [ran] [tree b8ea454d6b93] [world c30dcdb9a4] (2026-11-28T15:40:08Z)
- (ac 7) `python3 plugin/tests/run.py test_smith -k restart_waive_tries` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T15:39:26Z [ran] [tree b8ea454d6b93] [world c30dcdb9a4] (2026-11-28T15:40:08Z)
- (ac 8) `python3 plugin/tests/run.py test_workflowlint -k empty_ref` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T15:39:29Z [ran] [tree b8ea454d6b93] [world c30dcdb9a4] (2026-11-28T15:40:08Z)
- (audit intent) `T-4361 red before the fix (a retry past the cap billed a second call), green after; the other seven leads are stale, pinned with passing tests (T-4732 and T-4765 are weak source-text pins, labelled). py_compile of louhi.py and smith.py OK; test_louhi_loop 6/6 OK; each criterion's verify run and recorded as evidence.` → all eight leads addressed: one real fix (T-4361), seven pins; the batch asked for passing verifies, which hold [tree b8ea454d6b93] (2026-11-28T15:40:08Z)
- (audit adversary) `T-4361 red before the fix (a retry past the cap billed a second call), green after; the other seven leads are stale, pinned with passing tests (T-4732 and T-4765 are weak source-text pins, labelled). py_compile of louhi.py and smith.py OK; test_louhi_loop 6/6 OK; each criterion's verify run and recorded as evidence.` → a cap at exactly --max-usd refuses the retry (test at usd=1.0); the two weak pins would not catch a behaviour regression in reach or the comment, labelled as such [tree b8ea454d6b93] (2026-11-28T15:40:08Z)
- (audit intent) `T-4361 red before the fix (a retry past the cap billed a second call), green after; the other seven leads are stale, pinned with passing tests (T-4732 and T-4765 are weak source-text pins, labelled). py_compile of louhi.py and smith.py OK; test_louhi_loop 6/6 OK; each criterion's verify run and recorded as evidence.` → all eight leads addressed: one real fix (T-4361), seven pins; the batch asked for passing verifies, which hold [tree b8ea454d6b93] (2026-11-28T15:40:29Z)
- (audit adversary) `T-4361 red before the fix (a retry past the cap billed a second call), green after; the other seven leads are stale, pinned with passing tests (T-4732 and T-4765 are weak source-text pins, labelled). py_compile of louhi.py and smith.py OK; test_louhi_loop 6/6 OK; each criterion's verify run and recorded as evidence.` → a cap at exactly --max-usd refuses the retry (test at usd=1.0); the two weak pins would not catch a behaviour regression in reach or the comment, labelled as such [tree b8ea454d6b93] (2026-11-28T15:40:29Z)
- (ac 1) `python3 plugin/tests/run.py test_louhi -k smith_findings_thinking_budget` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: SmithFindingsThinkingBudget 0s; cpu 1.4 s) / OK [ran] [tree 3f28fb74d09cabdd1fa10b99b6b4fecdadee0ffe] [world c30dcdb9a4] (2026-11-28T15:41:24Z)
- (ac 2) `python3 plugin/tests/run.py test_louhi -k complete_retrying_cost` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: CompleteRetryingCost 0s; cpu 1.4 s) / OK [ran] [tree 3f28fb74d09cabdd1fa10b99b6b4fecdadee0ffe] [world c30dcdb9a4] (2026-11-28T15:41:24Z)
- (ac 3) `python3 plugin/tests/run.py test_probe -k scratch_loss_detection` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: ScratchLossDetection 0s; cpu 1.3 s) / OK [ran] [tree 3f28fb74d09cabdd1fa10b99b6b4fecdadee0ffe] [world c30dcdb9a4] (2026-11-28T15:41:24Z)
- (ac 4) `python3 plugin/tests/run.py test_train -k reach_cache_exception` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: ReachCacheException 0s; cpu 1.3 s) / OK [ran] [tree 3f28fb74d09cabdd1fa10b99b6b4fecdadee0ffe] [world c30dcdb9a4] (2026-11-28T15:41:24Z)
- (ac 5) `python3 plugin/tests/run.py test_train -k sampo_train_remover` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: SampoTrainRemover 0s; cpu 1.3 s) / OK [ran] [tree 3f28fb74d09cabdd1fa10b99b6b4fecdadee0ffe] [world c30dcdb9a4] (2026-11-28T15:41:24Z)
- (ac 6) `python3 plugin/tests/run.py test_run -k communicate_comment` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: CommunicateComment 0s; cpu 1.3 s) / OK [ran] [tree 3f28fb74d09cabdd1fa10b99b6b4fecdadee0ffe] [world c30dcdb9a4] (2026-11-28T15:41:24Z)
- (ac 7) `python3 plugin/tests/run.py test_smith -k restart_waive_tries` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: RestartWaiveTries 0s; cpu 1.4 s) / OK [ran] [tree 3f28fb74d09cabdd1fa10b99b6b4fecdadee0ffe] [world c30dcdb9a4] (2026-11-28T15:41:24Z)
- (ac 8) `python3 plugin/tests/run.py test_workflowlint -k empty_ref` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: EmptyRef 0s; cpu 1.3 s) / OK [ran] [tree 3f28fb74d09cabdd1fa10b99b6b4fecdadee0ffe] [world c30dcdb9a4] (2026-11-28T15:41:24Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 3f28fb74d09c] (2026-11-28T16:38:20Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 3f28fb74d09c] (2026-11-28T17:32:51Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 3f28fb74d09c] (2026-11-28T17:59:42Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 3f28fb74d09c] (2026-11-28T17:59:42Z)
## Log
- 2026-11-26T01:50:55Z created
- 2026-11-27T15:29:36Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T15:29:48Z planning pass: scope plugin/lib/sampo/louhi.py, plugin/lib/sampo/smith.py, plugin/tests/test_louhi_loop.py
- 2026-11-28T15:33:09Z lane: ~/.claude/foreman.lanes/T-6744 on foreman/T-6744
- 2026-11-28T15:33:11Z focused
- 2026-11-28T15:33:11Z predicted from its closes: 21 min, 1 attempt(s)
- 2026-11-28T15:38:53Z scope: T-4731/T-4732/T-4733/T-4765/T-4769/T-4777 each pinned in a new test file named for its verify (test_probe_loss, test_train_reach, test_train_scratch, test_run_comment, test_smith_restart_waive, test_workflowlint_refs); the leads' code is already fixed, so the pins are the change
- 2026-11-28T15:40:34Z affected tests waived: a run worker may not run sampo check in its lane (T-6441); the affected set (132 of 761 files) runs at the lane's merge gate in sampo run, and the close's own tests are green (criteria evidence, test_
- 2026-11-28T15:40:39Z done
- 2026-11-28T15:40:48Z committed 110073cf8f (9 files)
- 2026-11-28T15:41:03Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T16:38:21Z lane pilot: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit), adversary (refused: its Read or Grep was denied again, so it has no verdict, finding or audit)
- 2026-11-28T17:32:52Z lane pilot: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit), adversary (refused: its Read or Grep was denied again, so it has no verdict, finding or audit)
- 2026-11-28T18:11:17Z merged foreman/T-6744 in merge train
- 2026-11-28T18:11:21Z lane removed: ~/.claude/foreman.lanes/T-6744
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6831 [PERFORMANCE M, blocked, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesso…
- T-6707 [FIX M, active, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- T-6846 [FIX M, blocked, 2 steps] Batch: The pilot's 'tip moved during review' e…; The lane pilot reports 'tip moved X->X'… — lesson: none: the lane's branch carries merg…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_core.py, plugin/tests/test_mint.py, plugin/tests/test_rename_scan.py, plugin/tests/test_selfgate.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/louhi.py, plugin/lib/sampo/smith.py; re-ground the plan against them before editing
## Lessons
- Stale leads: grep the cited line before fixing; most of this batch was already correct and needed only a pin. Weak source-text pins are a stopgap where a whole-train harness is too costly.
## Files touched
- plugin/tests/test_louhi_loop.py
- plugin/lib/sampo/smith.py
- plugin/tests/test_probe_loss.py
- plugin/tests/test_train_scratch.py
- plugin/tests/test_workflowlint_refs.py
- plugin/tests/test_run_comment.py
- plugin/tests/test_smith_restart_waive.py
- plugin/tests/test_train_reach.py
