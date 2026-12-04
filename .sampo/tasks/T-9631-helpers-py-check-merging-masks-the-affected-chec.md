---
id: T-9631
type: FIX
tier: S
status: active
priority: normal
scope: [plugin/tests/helpers.py, plugin/tests/test_check_merging_hold.py]
depends_on: []
source: discovered
created: 2026-12-01T18:28:56Z
updated: 2026-12-03T13:05:55Z
asked: derived
builder: 2026-12-01T18:35:25Z
builder_model: haiku
builder_local: jarvis
lane: ~/.claude/foreman.lanes/T-9631
lane_branch: foreman/T-9631
base: 908979dc4053452603a4148857e4c503b3f830df
base_tree: 63e26186246df5ff246401aae9dd0fe7540c606b
lane_born: 2026-12-02T17:40:18Z
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-12-02T17:40:23Z
plan0_scope: [plugin/tests/helpers.py]
lane_started: 2026-12-02T17:40:35Z
recoveries: [run_unfinished@2026-12-02T17:49:15Z]
run_kept: ~/.claude/foreman.lanes/T-9631
pilot_for: tip:a324206be4f46bcf1e6b0f50845b897a4d113bef
review_tree: 7ef4649bbd19
pilot_tip: a324206be4f46bcf1e6b0f50845b897a4d113bef
pilot_inputs: d6392cd94906517780813ada70b717ce67d59b5053c62279f7a1d282ab12613b
pilot_code: 0c63fbcdabda
pilot_ok: [intent:a324206be4f46bcf1e6b0f50845b897a4d113bef, adversary:a324206be4f46bcf1e6b0f50845b897a4d113bef]
pilot_escalated: 1 fix round made no commit: intent, adversary
pilot_outcome: exception
pilot_reason: changes needed: intent, adversary after 1 fix round (the fix session made no commit (it changed nothing): No edits made. The one review finding is a missing red→green proof, and no file change in this worktree can supply it.- **Why no edit fixes it:** The brief says `test_check_merging_hold.py` is n
pilot_done_for: tip:a324206be4f46bcf1e6b0f50845b897a4d113bef
pilot_done_tip: a324206be4f46bcf1e6b0f50845b897a4d113bef
pilot_done_at: 2026-12-02T19:31:14Z
pilot_exc_tip: a324206be4f46bcf1e6b0f50845b897a4d113bef
pilot_exc_tries: 1
pilot_exc_code: 0c63fbcdabda
pilot_exc_at: 2026-12-02T19:31:14Z
lane_stop: merged 2026-12-02T21:02:12Z
---
# helpers.py _check_merging masks the affected-check hold, so a test of the hold passes whatever the hold does
## Raw request
> helpers.py _check_merging masks the affected-check hold, so a test of the hold passes whatever the hold does
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a test that breaks the affected-check hold goes red — verify with `python3 plugin/tests/run.py test_check -k MergingHold`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Failing test MergingHold; narrow _check_merging so it no longer stubs the hold
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_check -k MergingHold` → ✗ exit 1 · run.py: no test matches test_check with -k MergingHold [ran] [world c30dcdb9a4] (2026-12-01T18:35:10Z)
- (step 1) `python3 plugin/tests/run.py test_check -k MergingHold` → exit 0 · Ran 2 tests in 13.0s (2 jobs, 14 at a time; slowest: MergingHold.test_a_clean_affected_run_at_the_tip_lets_the_same_lane_land 9s, MergingHold.test_a_reviewed_lane_with_no_affected_run_is_held_and_nothing_lands 2s; cpu 4.3 s) / OK [ran] [tree 7ef4649bbd19] [world c30dcdb9a4] (2026-12-02T17:48:29Z)
- (step 1) `python3 plugin/tests/run.py test_check -k MergingHold` → exit 0 · Ran 2 tests in 34.9s (2 jobs, 14 at a time; slowest: MergingHold.test_a_clean_affected_run_at_the_tip_lets_the_same_lane_land 16s, MergingHold.test_a_reviewed_lane_with_no_affected_run_is_held_and_nothing_lands 4s; cpu 4.7 s; waited 11 s of 35 s wall for a slot (31%), 12 s summed over jobs) / OK [ran] [tree 7ef4649bbd19] [world c30dcdb9a4] (2026-12-02T17:52:33Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 7ef4649bbd19] (2026-12-02T19:29:41Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7ef4649bbd19] (2026-12-02T19:29:42Z)
## Log
- 2026-12-01T18:28:56Z created
- 2026-12-01T18:35:25Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9631.builder.md
- 2026-12-02T17:40:18Z lane: ~/.claude/foreman.lanes/T-9631 on foreman/T-9631
- 2026-12-02T17:40:23Z focused
- 2026-12-02T17:40:23Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-12-02T17:41:04Z focused
- 2026-12-02T17:48:39Z set scope=['plugin/tests/helpers.py', 'plugin/tests/test_check_merging_hold.py']
- 2026-12-02T17:48:40Z scope widened: the hold's test is a new module (plugin/tests/test_check_merging_hold.py); helpers.py's _review_merging stubs only the review hold, so it is left as is
- 2026-12-02T19:31:14Z lane pilot: changes needed: intent, adversary after 1 fix round (the fix session made no commit (it changed nothing): No edits made. The one review finding is a missing red→green proof, and no file change in this worktree can supply it.- **Why no edit fixes it:** The brief says `test_check_merging_hold.py` is n
- 2026-12-02T21:02:12Z merged foreman/T-9631 in merge train
- 2026-12-02T21:02:31Z land: close refused: T-9631 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-9631, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lane … @ 04d05c8e8070 a324206be4 9e8ea7ebf0d7
- 2026-12-03T02:33:27Z land: close refused: T-9631 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-9631, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lane … @ 04d05c8e8070 a324206be4 658827d7068b
- 2026-12-03T04:09:03Z land: close refused: T-9631 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-9631, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lane … @ 04d05c8e8070 a324206be4 d58d8f6f420a
- 2026-12-03T07:05:55Z land: close refused: T-9631 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-9631, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lane … @ 04d05c8e8070 a324206be4 9a0e20653e24
- 2026-12-03T13:05:55Z land: close refused: T-9631 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-9631, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lane … @ 04d05c8e8070 a324206be4 367993d7fef6
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6711 [FIX M, active, 6 steps] Batch: Breakage ahead: plugin/lib/sampo/budget…; Breakage ahead: plugin/lib/sampo/models…; Breakage ahead: plugin/tests… — lesson: none: …
- T-4865 [FIX M, blocked, 3 steps] Hand sampo lane train IDS and sampo lane merge still take a lane with no passing check…
- T-5365 [PERFORMANCE M, done, 2 steps] PERF: a merge train's confirm stage dominates its time: train 7 (2026-11-19, 37 lanes)… — lesson: A rerun that guards against a mas…
- decision 2026-11-29: [check: python3 plugin/tests/run.py test_guard_sampo] [confidence: 80%] T-7852: leave the close for the next full gate instead of waiving the affect…
- similar past tasks were M: consider --tier M
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
