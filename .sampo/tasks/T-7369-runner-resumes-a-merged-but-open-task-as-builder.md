---
id: T-7369
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
depends_on: []
source: discovered
created: 2026-11-27T14:05:25Z
updated: 2026-11-28T08:51:51Z
asked: derived
inferred_deps: [T-5731]
inferred_why: T-5731: named in its request
lane_branch: foreman/T-7369
base: cb3554e03411f8183c3b260883297470e44ce293
base_tree: c32a3e62ca2fea4b0d022a7c9f3689e10c446b26
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-28T03:44:35Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
builder_model: haiku
review_tree: e78e619e9959
changes_asked: a97fc1e5d369df210
changes_asked_at: 2026-11-28T03:56:21Z
changes_asked_tree: 60fe4f5f0a66
ptier: small
ptier_why: claimed S
verified: strong
builder_returned: 2026-11-28T04:28:42Z
returned_tip: eecbc3987845e98d1b5100d9c4327025ca7feed7
pilot_for: 2026-11-28T04:28:42Z
pilot_reason: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit), adversary (refused: its Read or Grep was denied again, so it has no verdict, finding or audit); fm audit run: no verdict for intent (refused: its Read or Grep was denied again, s
pilot_done_at: 2026-11-28T06:40:09Z
pilot_exc_tip: eecbc3987845e98d1b5100d9c4327025ca7feed7
pilot_exc_tries: 3
pilot_outcome: exception
pilot_done_for: 2026-11-28T04:28:42Z
pilot_done_tip: eecbc3987845e98d1b5100d9c4327025ca7feed7
---
# Runner resumes a merged-but-open task as builder work: T-5731 (merged 12:33, its close refused on self docs) was resumed in its kept lane at the 07:55 restart, the session changed nothing, the runner removed the lane and blocked it, and the blocked review unblocked it to planned, so a merged task is queued for a fresh build
## Raw request
> Runner resumes a merged-but-open task as builder work: T-5731 (merged 12:33, its close refused on self docs) was resumed in its kept lane at the 07:55 restart, the session changed nothing, the runner removed the lane and blocked it, and the blocked review unblocked it to planned, so a merged task is queued for a fresh build
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a task whose lane tip is already in trunk is never resumed or rebuilt by the runner: it goes to the close retry (the land's left-merged-and-open close), and never back to planned — verify with `python3 plugin/tests/run.py test_serve -k merged`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test: a run_kept task whose lane tip is an ancestor of trunk is not picked as builder work (serve.py around 1560-1600 and the resume pick); then route it to the close retry
## Resume here
<!-- auto -->
- 2026-11-28T04:02:21Z steps 1/1 done
- git: foreman/T-7369; 2 uncommitted: plugin/lib/sampo/serve.py, plugin/tests/test_serve.py
- touched since last checkpoint: plugin/tests/test_serve.py, plugin/lib/sampo/serve.py
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_serve -k merged` → exit 0 · Ran 3 tests in 2.0s (2 jobs, 16 at a time; slowest: MergedLane 1s, MergeHubs 0s; cpu 1.8 s) / OK [ran] [tree 436a662b952e] [world c30dcdb9a4] (2026-11-28T03:49:47Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_serve -k merged 2>&1 | grep -E "^FAIL|^ERROR|Ran |^OK|FAILED"` → exit 0 · Ran 3 tests in 10.3s (2 jobs, 16 at a time; slowest: MergedLane 1s, MergeHubs 0s; cpu 1.8 s; waited 8 s of 10 s wall for a slot (80%), 13 s summed over jobs) / OK [ran] [tree 60fe4f5f0a66] [world c30dcdb9a4] (2026-11-28T03:52:11Z)
- `python3 plugin/tests/run.py test_serve -k merged` → ✗ exit 1 · Ran 3 tests in 8.0s (2 jobs, 16 at a time; slowest: MergedLane 1s, MergeHubs 0s; cpu 6.8 s) / FAILED (1 classes: test_serve.MergedLane) (start tree + this task's tests) [ran] [tree 60fe4f5f0a66] [world c30dcdb9a4] (2026-11-28T03:52:36Z)
- `python3 plugin/tests/run.py test_serve -k merged` → exit 0 · Ran 3 tests in 2.4s (2 jobs, 16 at a time; slowest: MergedLane 1s, MergeHubs 0s; cpu 1.7 s) / OK [ran] [tree 60fe4f5f0a66] [world c30dcdb9a4] (2026-11-28T03:52:36Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k merged` → exit 0 · Ran 4 tests in 2.6s (2 jobs, 16 at a time; slowest: MergedLane 1s, MergeHubs 0s; cpu 1.9 s) / OK [ran] [tree f64f347d9644] [world c30dcdb9a4] (2026-11-28T03:57:44Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k merged` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T03:57:44Z [ran] [tree f64f347d9644] [world c30dcdb9a4] (2026-11-28T04:04:05Z)
- (audit intent) `self + reviewer lenses (intent, adversary, edge, operator); fixed HIGH (lane removal fail-open), MEDIUM (_batch.free, git timeout), LOW (main_worktree root); test_serve -k merged 4/4 green, both removal and kept-lane tests red on base; full test_serve green on revised code in consolidated run (936 tests); 3 failing classes are pre-existing on base: test_train.EveryPathToTrunkIsReviewed, ExcuseSitesKnownRed, test_train_worktree_gone.SideTrees (not in this diff)` → merged-open task never resumed or built [tree f64f347d9644] (2026-11-28T04:04:05Z)
- (audit adversary) `self + reviewer lenses (intent, adversary, edge, operator); fixed HIGH (lane removal fail-open), MEDIUM (_batch.free, git timeout), LOW (main_worktree root); test_serve -k merged 4/4 green, both removal and kept-lane tests red on base; full test_serve green on revised code in consolidated run (936 tests); 3 failing classes are pre-existing on base: test_train.EveryPathToTrunkIsReviewed, ExcuseSitesKnownRed, test_train_worktree_gone.SideTrees (not in this diff)` → lane removal path closed by reviewed_tip and merged stop [tree f64f347d9644] (2026-11-28T04:04:05Z)
- (audit edge) `self + reviewer lenses (intent, adversary, edge, operator); fixed HIGH (lane removal fail-open), MEDIUM (_batch.free, git timeout), LOW (main_worktree root); test_serve -k merged 4/4 green, both removal and kept-lane tests red on base; full test_serve green on revised code in consolidated run (936 tests); 3 failing classes are pre-existing on base: test_train.EveryPathToTrunkIsReviewed, ExcuseSitesKnownRed, test_train_worktree_gone.SideTrees (not in this diff)` → git timeout and missing branch fail closed [tree f64f347d9644] (2026-11-28T04:04:05Z)
- (audit operator) `self + reviewer lenses (intent, adversary, edge, operator); fixed HIGH (lane removal fail-open), MEDIUM (_batch.free, git timeout), LOW (main_worktree root); test_serve -k merged 4/4 green, both removal and kept-lane tests red on base; full test_serve green on revised code in consolidated run (936 tests); 3 failing classes are pre-existing on base: test_train.EveryPathToTrunkIsReviewed, ExcuseSitesKnownRed, test_train_worktree_gone.SideTrees (not in this diff)` → per-pass git call only on meta-filtered candidates [tree f64f347d9644] (2026-11-28T04:04:05Z)
- (audit self) `self + reviewer lenses (intent, adversary, edge, operator); fixed HIGH (lane removal fail-open), MEDIUM (_batch.free, git timeout), LOW (main_worktree root); test_serve -k merged 4/4 green, both removal and kept-lane tests red on base; full test_serve green on revised code in consolidated run (936 tests); 3 failing classes are pre-existing on base: test_train.EveryPathToTrunkIsReviewed, ExcuseSitesKnownRed, test_train_worktree_gone.SideTrees (not in this diff)` → no findings [tree f64f347d9644] (2026-11-28T04:04:05Z)
- (audit intent) `self + reviewer lenses (intent, adversary, edge, operator); fixed HIGH (lane removal fail-open), MEDIUM (_batch.free, git timeout), LOW (main_worktree root); test_serve -k merged 4/4 green, both removal and kept-lane tests red on base; consolidated run 936 tests with test_serve green on revised code; 3 failing classes pre-existing on base: test_train.EveryPathToTrunkIsReviewed, ExcuseSitesKnownRed, test_train_worktree_gone.SideTrees (not in this diff)` → merged-open task never resumed or built [tree f64f347d9644] (2026-11-28T04:04:22Z)
- (audit adversary) `self + reviewer lenses (intent, adversary, edge, operator); fixed HIGH (lane removal fail-open), MEDIUM (_batch.free, git timeout), LOW (main_worktree root); test_serve -k merged 4/4 green, both removal and kept-lane tests red on base; consolidated run 936 tests with test_serve green on revised code; 3 failing classes pre-existing on base: test_train.EveryPathToTrunkIsReviewed, ExcuseSitesKnownRed, test_train_worktree_gone.SideTrees (not in this diff)` → lane removal path closed by reviewed_tip and merged stop [tree f64f347d9644] (2026-11-28T04:04:22Z)
- (audit edge) `self + reviewer lenses (intent, adversary, edge, operator); fixed HIGH (lane removal fail-open), MEDIUM (_batch.free, git timeout), LOW (main_worktree root); test_serve -k merged 4/4 green, both removal and kept-lane tests red on base; consolidated run 936 tests with test_serve green on revised code; 3 failing classes pre-existing on base: test_train.EveryPathToTrunkIsReviewed, ExcuseSitesKnownRed, test_train_worktree_gone.SideTrees (not in this diff)` → git timeout and missing branch fail closed [tree f64f347d9644] (2026-11-28T04:04:22Z)
- (audit operator) `self + reviewer lenses (intent, adversary, edge, operator); fixed HIGH (lane removal fail-open), MEDIUM (_batch.free, git timeout), LOW (main_worktree root); test_serve -k merged 4/4 green, both removal and kept-lane tests red on base; consolidated run 936 tests with test_serve green on revised code; 3 failing classes pre-existing on base: test_train.EveryPathToTrunkIsReviewed, ExcuseSitesKnownRed, test_train_worktree_gone.SideTrees (not in this diff)` → per-pass git call only on meta-filtered candidates [tree f64f347d9644] (2026-11-28T04:04:22Z)
- (audit self) `self + reviewer lenses (intent, adversary, edge, operator); fixed HIGH (lane removal fail-open), MEDIUM (_batch.free, git timeout), LOW (main_worktree root); test_serve -k merged 4/4 green, both removal and kept-lane tests red on base; consolidated run 936 tests with test_serve green on revised code; 3 failing classes pre-existing on base: test_train.EveryPathToTrunkIsReviewed, ExcuseSitesKnownRed, test_train_worktree_gone.SideTrees (not in this diff)` → no findings [tree f64f347d9644] (2026-11-28T04:04:22Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k merged` → exit 0 · Ran 4 tests in 1.7s (2 jobs, 16 at a time; slowest: MergedLane 1s, MergeHubs 0s; cpu 1.6 s) / OK [ran] [tree e78e619e9959c4dab506fc51a09d34357baea134] [world c30dcdb9a4] (2026-11-28T04:28:44Z)
## Log
- 2026-11-27T14:05:25Z created
- 2026-11-27T14:05:33Z set priority=urgent
- 2026-11-28T03:44:32Z lane: ~/.claude/foreman.lanes/T-7369 on foreman/T-7369
- 2026-11-28T03:44:35Z focused
- 2026-11-28T03:44:35Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-28T03:44:43Z focused
- 2026-11-28T04:03:46Z follow-ups settled: f-aa9835b9 captured T-7578, f-59c21204 captured T-7579
- 2026-11-28T04:04:26Z affected tests waived: the close's affected set is 77 test files (39% of the suite): the consolidated run covered the related modules on this tree (test_serve, test_parallel, test_run_slots, test_unattended, test_train, tes
- 2026-11-28T04:04:30Z done
- 2026-11-28T04:04:36Z committed 6f02bdad4 (3 files)
- 2026-11-28T04:28:42Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T05:01:28Z lane pilot: budget: audit would spend about $0.59; today $131.25 of $130.00 is spent; or raise it: fm budget set --day N --because "<why>"
- 2026-11-28T05:47:31Z lane pilot: budget: audit would spend about $0.59; today $131.25 of $130.00 is spent; or raise it: fm budget set --day N --because "<why>"
- 2026-11-28T06:40:09Z lane pilot: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit), adversary (refused: its Read or Grep was denied again, so it has no verdict, finding or audit); fm audit run: no verdict for intent (refused: its Read or Grep was denied again, s
- 2026-11-28T08:51:51Z lane removed: ~/.claude/foreman.lanes/T-7369 (branch foreman/T-7369 kept: not merged)
## Follow-ups captured
- [captured T-7578] FIX: a blocked task whose lane landed is unblocked to planned (the blocked review's retry): it should go to the close retry, never back to a fresh build; T-7369 guards the pool, not the unblock (f-aa9835b9 folded)
- [captured T-7579] CLEAN: _held_back counts a landed (on-trunk) task as free in its held-back tally; the pool skips it now (T-7369 _on_trunk) (f-59c21204 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-6620 [FIX M, active, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py…
- T-6707 [FIX M, active, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- T-3969 [FIX S, blocked, 5 steps] The land's leftover pass: retry changed merged-open closes at each train boundary, and remove merged lanes of closed ta… — lesson: A ret…
- decision 2026-11-25: [revisit: when plugin/lib/sampo/bus.py changes @b58ced158291] T-6238 lease rule: a builder's return drops only builder-made leases (tags scope, edit…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_serve.py
## Preflight
Changed in scope since this was planned (2026-11-27): plugin/lib/sampo/serve.py, plugin/tests/test_serve.py; re-ground the plan against them before editing
## Files touched
- plugin/tests/test_serve.py
- plugin/lib/sampo/serve.py
