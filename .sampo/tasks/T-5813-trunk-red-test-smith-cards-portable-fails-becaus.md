---
id: T-5813
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T10:24:52Z
updated: 2026-11-22T19:13:23Z
builder_model: haiku
base: b522e91d67e8397b16b0fc42ca5d9733626781d5
base_tree: 7c86cbe986dfcce436fc9aaa4803a4527edc3448
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T10:25:16Z
plan0_scope: []
builder_returned: 2026-11-22T10:27:18Z
pilot_for: 2026-11-22T10:27:18Z
reviewed_tip: 8b0829a2483352640f75b8255e02952da61df197
accepted_at: 1795343254.6
lane_stop: merged 2026-11-22T19:08:27Z
ptier: trivial
ptier_why: tests only
verified: strong
---
# Trunk red: test_smith_cards.Portable fails because test_callcards.Compact calls a card where Landlock can't confine it (no skip)
## Raw request
> Trunk red: test_smith_cards.Portable fails because test_callcards.Compact calls a card where Landlock can't confine it (no skip)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] test_callcards.Compact skips (like the other card tests) where calls cannot be confined, so test_smith_cards.Portable passes — verify with `python3 plugin/tests/run.py test_smith_cards -k Portable`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Give test_callcards.Compact the same confinement skip the other card-calling tests use (T-5613/T-56xx added it without one)
## Resume here
## Docs impact
none: test-only change, no docs describe the decorator
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_smith_cards -k Portable` → ✗ exit 1 · Ran 154 tests in 11.9s (1 jobs, 16 at a time; slowest: Portable 3s; cpu 5.1 s) / FAILED (1 classes: test_smith_cards.Portable) [ran] [tree f59bb76fdade] [world c30dcdb9a4] (2026-11-22T10:25:44Z)
- (step 1) `python3 plugin/tests/run.py test_smith_cards -k Portable` → exit 0 · Ran 1 tests in 4.8s (1 jobs, 16 at a time; slowest: Portable 3s; cpu 1.9 s) / OK [ran] [tree 7cc7166469d1] [world c30dcdb9a4] (2026-11-22T10:25:58Z)
- `python3 plugin/tests/run.py test_smith_cards -k Portable` → exit 0 · Ran 1 tests in 11.1s (1 jobs, 16 at a time; slowest: Portable 3s; cpu 5.9 s) / OK (start tree + this task's tests) [ran] [tree 7cc7166469d1] [world c30dcdb9a4] (2026-11-22T10:26:19Z)
- `python3 plugin/tests/run.py test_smith_cards -k Portable` → exit 0 · Ran 1 tests in 4.9s (1 jobs, 16 at a time; slowest: Portable 3s; cpu 1.9 s) / OK [ran] [tree 7cc7166469d1] [world c30dcdb9a4] (2026-11-22T10:26:19Z)
- (audit intent) `read the one-decorator diff; Portable red before, green after` → pass: the Compact card-run test skips where calls cannot be confined [tree 7cc7166469d1] (2026-11-22T10:27:32Z)
- (audit adversary) `checked the sibling test stays unskipped` → pass: only the card-running test is skipped; the pure one still runs on macOS [tree 7cc7166469d1] (2026-11-22T10:27:32Z)
- (audit edge) `ran test_callcards -k Compact` → pass: 3 tests OK on Linux, Portable boot run 0 failures [tree 7cc7166469d1] (2026-11-22T10:27:32Z)
- (audit operator) `read the change` → pass: test-only, no behaviour change [tree 7cc7166469d1] (2026-11-22T10:27:32Z)
- (audit maintainer) `checked it uses the shared @confined decorator` → pass: same skip as the other card-run tests [tree 7cc7166469d1] (2026-11-22T10:27:33Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_cards -k Portable` → exit 0 · Ran 1 tests in 5.4s (1 jobs, 16 at a time; slowest: Portable 4s; cpu 1.9 s) / OK [ran] [tree 715ab802d16f] [world c30dcdb9a4] (2026-11-22T19:13:05Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8b0829a24)` → as recorded before the merge, after lane tip 8b0829a24 [tree 715ab802d16f] (2026-11-22T19:13:05Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8b0829a24)` → as recorded before the merge, after lane tip 8b0829a24 [tree 715ab802d16f] (2026-11-22T19:13:05Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8b0829a24)` → as recorded before the merge, after lane tip 8b0829a24 [tree 715ab802d16f] (2026-11-22T19:13:05Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8b0829a24)` → as recorded before the merge, after lane tip 8b0829a24 [tree 715ab802d16f] (2026-11-22T19:13:05Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8b0829a24)` → as recorded before the merge, after lane tip 8b0829a24 [tree 715ab802d16f] (2026-11-22T19:13:05Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8b0829a24)` → as recorded before the merge, after lane tip 8b0829a24 [tree 715ab802d16f] (2026-11-22T19:13:05Z)
## Log
- 2026-11-22T10:24:52Z created
- 2026-11-22T10:24:53Z set priority=urgent
- 2026-11-22T10:25:01Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5813.builder.md
- 2026-11-22T10:25:16Z focused
- 2026-11-22T10:25:16Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T10:27:18Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T19:08:27Z merged worktree-agent-a056de1ff0314e3da in merge train
- 2026-11-22T19:13:07Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:13:13Z done
- 2026-11-22T19:13:13Z land: close commit pending
- 2026-11-22T19:13:22Z committed c1a858833 (1 file)
- 2026-11-22T19:13:23Z land: close committed
- 2026-11-22T19:13:23Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a056de1ff0314e3da
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5506 [FIX M, done, 3 steps] Trunk is red in five places, which makes every lane's run noisy and starts bisects:… — lesson: A red trunk class that every builder notices…
- T-3238 [FIX S, done, 2 steps] CI failed on main: run 42086502367 — lesson: a feature that refuses off Linux needs every test that exercises it behind the same availabili…
- T-5774 [FIX S, active, 2 steps] Trunk red after the 02:00 train: (1)…
- decision 2026-11-13: [confidence: 90%] Snapshot before a one-way step: failing tests in plugin/tests/test_disk_pressure.py (doctor thresholds with a patched disk reading…
- similar finished tasks took 2–3 steps
## Close fields
CHANGELOG: Trunk's Portable check passes again: the Compact test that runs a card for real skips where calls cannot be confined, as the other card-run tests do (T-5813).
TITLE: Compact card test skips where calls cannot be confined (T-5813)
LESSON: a test that runs a card for real carries the confined skip on that test itself, so a new class copying the card-run pattern cannot run unconfined on macOS.
NUMBERS: none: a skip decorator on one test, no metric moves
DOCS: none: test-only change, no docs describe the decorator
## Measurements
none: a skip decorator on one test, no metric moves
## Lessons
- a test that runs a card for real carries the confined skip on that test itself, so a new class copying the card-run pattern cannot run unconfined on macOS.
## Files touched
- plugin/tests/test_callcards.py
