---
id: T-5872
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T15:39:42Z
updated: 2026-11-22T20:31:00Z
asked: derived
builder_model: haiku
base: 002c17ee6a259722d9276825117c17a3a79232d7
base_tree: d120bc06eb7caa60101e6a02475d453e7d8445fe
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T15:40:04Z
plan0_scope: []
builder_returned: 2026-11-22T15:43:05Z
pilot_for: 2026-11-22T15:43:05Z
reviewed_tip: 8f9e20dddbeae1efbbcdeb9feba6944dc86d9516
ptier: trivial
ptier_why: tests only
accepted_at: 1795362201.8
lane_stop: merged 2026-11-22T16:13:51Z
verified: strong
---
# test_roles.SeedReview red on trunk: test_seeded_bugs_score_a_reviewer_by_whether_it_names_them fails because claude_bench is off for this project; its setUp should set the project flag (or the test skip when the gate is off by design)
## Raw request
> test_roles.SeedReview red on trunk: test_seeded_bugs_score_a_reviewer_by_whether_it_names_them fails because claude_bench is off for this project; its setUp should set the project flag (or the test skip when the gate is off by design)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] test_roles -k SeedReview green on trunk with claude_bench off — verify with `python3 plugin/tests/run.py test_roles -k SeedReview`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] reproduce; set the flag in the fixture project, never call a real Claude model
## Resume here
## Docs impact
none: the change is a test fixture and a comment, no docs touched
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_roles -k SeedReview` → ✗ exit 1 · Ran 1 tests in 6.8s (1 jobs, 16 at a time; slowest: SeedReview 0s; cpu 4.7 s) / FAILED (1 classes: test_roles.SeedReview) [ran] [tree 7f89d805590e] [world c30dcdb9a4] (2026-11-22T15:40:22Z)
- (ac 1) `python3 plugin/tests/run.py test_roles -k SeedReview` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: SeedReview 1s; cpu 1.4 s) / OK [ran] [tree 43605f2034fb] [world c30dcdb9a4] (2026-11-22T15:41:22Z)
- (step 1) `python3 plugin/tests/run.py test_roles -k SeedReview` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: SeedReview 1s; cpu 1.4 s) / OK [ran] [tree 43605f2034fb] [world c30dcdb9a4] (2026-11-22T15:41:22Z)
- (step 1) `python3 plugin/tests/run.py test_roles -k SeedReview` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: SeedReview 1s; cpu 1.3 s) / OK [ran] [tree 43605f2034fb] [world c30dcdb9a4] (2026-11-22T15:41:30Z)
- (ac 1) `python3 plugin/tests/run.py test_roles -k SeedReview` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: SeedReview 1s; cpu 1.4 s) / OK [ran] [tree 43605f2034fb] [world c30dcdb9a4] (2026-11-22T15:41:34Z)
- `python3 plugin/tests/run.py test_roles -k SeedReview` → exit 0 · Ran 1 tests in 6.6s (1 jobs, 16 at a time; slowest: SeedReview 0s; cpu 5.5 s) / OK (start tree + this task's tests) [ran] [tree 43605f2034fb] [world c30dcdb9a4] (2026-11-22T15:41:57Z)
- `python3 plugin/tests/run.py test_roles -k SeedReview` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: SeedReview 0s; cpu 1.3 s) / OK [ran] [tree 43605f2034fb] [world c30dcdb9a4] (2026-11-22T15:41:57Z)
- (audit intent) `builder: test_roles -k SeedReview red before (claude_bench off refusal), OK after (evidence ac 1, step 1); test_left_out test_docs OK; EnvClassified OK; task prove refused as test-only (overlay passes on the start tree)` → pass: the SeedReview fixture turns claude_bench on in its own temp project, as test_exam.ExamGen does [tree 43605f2034fb] (2026-11-22T15:43:20Z)
- (audit adversary) `read both calls` → pass: both pass --reviewer with a local stub, so no model runs; the real project's claude_bench stays off [tree 43605f2034fb] (2026-11-22T15:43:20Z)
- (audit edge) `checked a call without --reviewer` → pass: none in the test; a later edit dropping --reviewer would reach Claude, noted [tree 43605f2034fb] (2026-11-22T15:43:20Z)
- (audit operator) `checked cost` → pass: test fixture only [tree 43605f2034fb] (2026-11-22T15:43:20Z)
- (audit maintainer) `read the comment` → pass: says why the gate is on in the fixture [tree 43605f2034fb] (2026-11-22T15:43:20Z)
- (ac 1) `python3 plugin/tests/run.py test_roles -k SeedReview` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: SeedReview 0s; cpu 1.1 s) / OK [ran] [tree 68409d29cc54] [world c30dcdb9a4] (2026-11-22T19:58:29Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8f9e20ddd)` → as recorded before the merge, after lane tip 8f9e20ddd [tree 68409d29cc54] (2026-11-22T19:58:29Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8f9e20ddd)` → as recorded before the merge, after lane tip 8f9e20ddd [tree 68409d29cc54] (2026-11-22T19:58:29Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8f9e20ddd)` → as recorded before the merge, after lane tip 8f9e20ddd [tree 68409d29cc54] (2026-11-22T19:58:29Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8f9e20ddd)` → as recorded before the merge, after lane tip 8f9e20ddd [tree 68409d29cc54] (2026-11-22T19:58:29Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8f9e20ddd)` → as recorded before the merge, after lane tip 8f9e20ddd [tree 68409d29cc54] (2026-11-22T19:58:29Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8f9e20ddd)` → as recorded before the merge, after lane tip 8f9e20ddd [tree 68409d29cc54] (2026-11-22T19:58:29Z)
## Log
- 2026-11-22T15:39:42Z created
- 2026-11-22T15:39:48Z set priority=urgent
- 2026-11-22T15:39:50Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5872.builder.md
- 2026-11-22T15:40:04Z focused
- 2026-11-22T15:40:04Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T15:43:05Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T16:13:51Z merged worktree-agent-a6f8615d7a2a9f76b in merge train
- 2026-11-22T19:58:30Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:58:33Z done
- 2026-11-22T19:58:33Z land: close commit pending
- 2026-11-22T20:30:59Z committed dbaf0bc2c (1 file)
- 2026-11-22T20:31:00Z land: close committed
- 2026-11-22T20:31:00Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a6f8615d7a2a9f76b
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5506 [FIX M, done, 3 steps] Trunk is red in five places, which makes every lane's run noisy and starts bisects:… — lesson: A red trunk class that every builder notices…
- T-5856 [CLEAN S, active, 1 steps] Trunk red: test_night NightLong, Stranger and StrangerGuards fail on the claude_bench gate (T-5584): their fixtures call exam long cycl…
- T-5813 [FIX S, active, 1 steps] Trunk red: test_smith_cards.Portable fails because test_callcards.Compact calls a card where Landlock can't confine it (no skip)
- decision 2026-11-17: JARVIS box synced from the T-4910 lane (trunk 47e01ca53 merged with T-4910's README rules) on the user's 'update sampo on the jarvis machine and hav…
## Close fields
CHANGELOG: test_roles.SeedReview no longer goes red on trunk when claude_bench is off, since its fixture project turns the switch on for its own run (T-5872).
TITLE: test_roles.SeedReview: the fixture turns its own claude_bench on (T-5872)
LESSON: a test that runs a gated verb sets the gate in its own fixture project, and the stub it uses must be local, so no model runs.
NUMBERS: none: a test fixture fix, no measured quantity
DOCS: none: the change is a test fixture and a comment, no docs touched
WHY-NOT-CAUGHT: none for the test itself; the T-5584 gate change landed without a rerun of every verb test that the gate covers.
## Measurements
none: a test fixture fix, no measured quantity
## Why not caught
none for the test itself; the T-5584 gate change landed without a rerun of every verb test that the gate covers.
## Lessons
- a test that runs a gated verb sets the gate in its own fixture project, and the stub it uses must be local, so no model runs.
## Files touched
- plugin/tests/test_roles.py
