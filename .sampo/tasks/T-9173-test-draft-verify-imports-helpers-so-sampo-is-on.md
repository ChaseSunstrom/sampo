---
id: T-9173
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/tests/test_draft_verify.py]
depends_on: []
source: user
created: 2026-12-01T00:43:56Z
updated: 2026-12-01T02:20:20Z
asked: derived
base: 69f6243d4edb2abb78c7c89095d9d44c4468ade8
base_tree: d816532e6aa6f57e71e98841d8040689f039779f
reviewed_tip: 5207640b9937add8a7592e4c20f09427a2c9a773
ptier: trivial
ptier_why: tests only
accepted_tip: 5207640b9937add8a7592e4c20f09427a2c9a773
accepted_at: 1796085902.4
lane_stop: merged 2026-12-01T02:19:17Z
verified: strong
---
# test_draft_verify imports helpers so sampo is on the path: red alone on trunk, it refuses the ship
## Raw request
> test_draft_verify imports helpers so sampo is on the path: red alone on trunk, it refuses the ship
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] test_draft_verify passes alone on its own worker — verify with `python3 plugin/tests/run.py test_draft_verify`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] import helpers at the top of test_draft_verify, as its 19 siblings do
## Resume here
## Docs impact
## Verification evidence
- `python3 plugin/tests/run.py test_draft_verify` → ✗ exit 1 · Ran 1 tests in 8.1s (1 jobs, 14 at a time; slowest: DraftVerify 0s; cpu 6.9 s) / FAILED (1 classes: test_draft_verify.DraftVerify) (start tree + this task's tests) [ran] [tree 8a935081048c] [world c30dcdb9a4] (2026-12-01T00:44:21Z)
- `python3 plugin/tests/run.py test_draft_verify` → ✗ exit 1 · Ran 1 tests in 6.7s (1 jobs, 14 at a time; slowest: DraftVerify 0s; cpu 5.8 s) / FAILED (1 classes: test_draft_verify.DraftVerify) [ran] [tree 8a935081048c] [world c30dcdb9a4] (2026-12-01T00:44:21Z)
- `python3 plugin/tests/run.py test_draft_verify` → ✗ exit 1 · Ran 1 tests in 6.4s (1 jobs, 14 at a time; slowest: DraftVerify 0s; cpu 5.6 s) / FAILED (1 classes: test_draft_verify.DraftVerify) (start tree: baseline, a test-only repair of a trunk red) [ran] [tree f0c87227765d] [world c30dcdb9a4] (2026-12-01T00:44:45Z)
- `python3 plugin/tests/run.py test_draft_verify` → exit 0 · Ran 7 tests in 8.0s (1 jobs, 14 at a time; slowest: DraftVerify 0s; cpu 7.0 s) / OK [ran] [tree f0c87227765d] [world c30dcdb9a4] (2026-12-01T00:44:45Z)
- (step 1) `python3 plugin/tests/run.py test_draft_verify` → exit 0 · Ran 0 tests in 3.0s (0 jobs, 14 at a time; slowest: ; cpu 2.6 s); 7 more green in the cache / OK · ran in lane ../foreman.lanes/T-9173 [ran] [tree f0c87227765d] [world c30dcdb9a4] (2026-12-01T00:44:54Z)
- (audit self) `read the one-line diff against its 19 siblings' import helpers line; prove ran red on the start tree (ModuleNotFoundError: sampo) and green after, 7 tests` → no findings: test-only import, no behaviour change [tree f0c87227765d] (2026-12-01T00:44:59Z)
- (ac 1) `python3 plugin/tests/run.py test_draft_verify` → exit 0 · Ran 7 tests in 11.0s (1 jobs, 14 at a time; slowest: DraftVerify 0s; cpu 9.1 s) / OK [ran] [tree b80031449e4b] [world c30dcdb9a4] (2026-12-01T02:19:48Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5207640b99)` → as recorded before the merge, after lane tip 5207640b99 [tree b80031449e4b] (2026-12-01T02:19:48Z)
## Log
- 2026-12-01T00:43:56Z created
- 2026-12-01T00:44:00Z set scope=['plugin/tests/test_draft_verify.py']
- 2026-12-01T00:44:01Z lane: ~/.claude/foreman.lanes/T-9173 on foreman/T-9173
- 2026-12-01T02:19:17Z merged foreman/T-9173 in merge train
- 2026-12-01T02:19:55Z done
- 2026-12-01T02:19:55Z land: close commit pending
- 2026-12-01T02:20:17Z committed cf3e79618a (1 file)
- 2026-12-01T02:20:19Z land: close committed
- 2026-12-01T02:20:20Z lane removed: ~/.claude/foreman.lanes/T-9173
## Follow-ups captured
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Files touched
- plugin/tests/test_draft_verify.py
