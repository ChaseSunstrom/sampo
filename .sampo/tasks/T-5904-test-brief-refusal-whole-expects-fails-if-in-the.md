---
id: T-5904
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T17:37:39Z
updated: 2026-11-22T20:00:16Z
asked: derived
builder_model: haiku
base: c6d9369e8df03bf21b145c66d60ff4c18a7da3be
base_tree: 41d53b355d33c473426472a5122d71f2bb20a3bd
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T19:41:39Z
plan0_scope: []
builder_returned: 2026-11-22T19:43:57Z
pilot_for: 2026-11-22T19:43:57Z
review_tree: 93259bab7a7e
reviewed_tip: 60e6dbefb07010778ad8161c25033e909989c219
ptier: small
ptier_why: claimed S
accepted_at: 1795376797.6
lane_stop: merged 2026-11-22T19:56:18Z
verified: strong
---
# test_brief_refusal_whole expects 'fails if' in the empty-M-brief refusal that T-5728 shortened
## Raw request
> test_brief_refusal_whole expects 'fails if' in the empty-M-brief refusal that T-5728 shortened
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the test matches the short gap wording and passes — verify with `python3 plugin/tests/run.py test_brief_refusal_whole`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Read T-5728's gap lines, update the test's expected text (or restore 'fails if' if the shorter text lost meaning)
## Resume here
## Docs impact
none: refusal text only
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_brief_refusal_whole` → ✗ exit 1 · Ran 5 tests in 14.7s (1 jobs, 16 at a time; slowest: WholeRefusal 1s; cpu 12.2 s) / FAILED (1 classes: test_brief_refusal_whole.WholeRefusal) [ran] [tree 87ee164b5c68] [world c30dcdb9a4] (2026-11-22T19:42:06Z)
- (step 1) `python3 plugin/tests/run.py test_brief_refusal_whole` → exit 0 · Ran 5 tests in 8.0s (1 jobs, 16 at a time; slowest: WholeRefusal 1s; cpu 7.6 s) / OK [ran] [tree 93259bab7a7e] [world c30dcdb9a4] (2026-11-22T19:42:59Z)
- `python3 plugin/tests/run.py test_brief_refusal_whole` → ✗ exit 1 · Ran 5 tests in 9.6s (1 jobs, 16 at a time; slowest: WholeRefusal 1s; cpu 8.8 s) / FAILED (1 classes: test_brief_refusal_whole.WholeRefusal) (start tree + this task's tests) [ran] [tree 93259bab7a7e] [world c30dcdb9a4] (2026-11-22T19:43:18Z)
- `python3 plugin/tests/run.py test_brief_refusal_whole` → exit 0 · Ran 0 tests in 5.8s (0 jobs, 16 at a time; slowest: ; cpu 5.5 s); 5 more green in the cache / OK [ran] [tree 93259bab7a7e] [world c30dcdb9a4] (2026-11-22T19:43:18Z)
- (audit intent) `sampo:fm-reviewer a3e5429d206024328` → approve with nits, 2 findings [tree 93259bab7a7e] (2026-11-22T19:46:13Z)
- (audit adversary) `sampo:fm-reviewer a3e5429d206024328` → approve with nits, 0 findings [tree 93259bab7a7e] (2026-11-22T19:46:13Z)
- (audit edge) `sampo:fm-reviewer a3e5429d206024328` → approve with nits, 0 findings [tree 93259bab7a7e] (2026-11-22T19:46:13Z)
- (audit intent) `haiku fm-reviewer on 60e6dbefb (core.py _GAP_SHORT, test_brief_refusal_whole)` → kept the core.py hunk on purpose: the T-5728 short line dropped the literal 'fails if'/'likely outcome' the plan parser needs, so builders retried (I hit it this session); rival start stays covered by test_plan_gate:120-144; the test comment's rival reason is slightly off (LOW, left) [tree 93259bab7a7e] (2026-11-22T19:46:35Z)
- (audit adversary) `reviewer: constant string only` → clean: no untrusted input reaches it [tree 93259bab7a7e] (2026-11-22T19:46:36Z)
- (audit edge) `reviewer: 112-char line vs gap_line's 116 width and callers` → clean: fits, no caller truncates [tree 93259bab7a7e] (2026-11-22T19:46:36Z)
- (ac 1) `python3 plugin/tests/run.py test_brief_refusal_whole` → exit 0 · Ran 5 tests in 8.8s (1 jobs, 16 at a time; slowest: WholeRefusal 1s; cpu 8.3 s) / OK [ran] [tree 68409d29cc54] [world c30dcdb9a4] (2026-11-22T19:57:02Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 60e6dbefb)` → as recorded before the merge, after lane tip 60e6dbefb [tree 68409d29cc54] (2026-11-22T19:57:02Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 60e6dbefb)` → as recorded before the merge, after lane tip 60e6dbefb [tree 68409d29cc54] (2026-11-22T19:57:02Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 60e6dbefb)` → as recorded before the merge, after lane tip 60e6dbefb [tree 68409d29cc54] (2026-11-22T19:57:02Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 60e6dbefb)` → as recorded before the merge, after lane tip 60e6dbefb [tree 68409d29cc54] (2026-11-22T19:57:02Z)
## Log
- 2026-11-22T17:37:39Z created
- 2026-11-22T19:37:11Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5904.builder.md
- 2026-11-22T19:41:39Z focused
- 2026-11-22T19:41:39Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T19:43:58Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-22T19:56:18Z merged worktree-agent-af393b8309278e315 in merge train
- 2026-11-22T19:57:05Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:57:09Z done
- 2026-11-22T19:57:09Z land: close commit pending
- 2026-11-22T20:00:15Z committed 0e425f26f (1 file)
- 2026-11-22T20:00:16Z land: close committed
- 2026-11-22T20:00:16Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-af393b8309278e315
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-1893 [FIX S, done, 3 steps] fm task finish counts --expect-fail evidence as the red half of red-to-green proof — lesson: Red-to-green proof must read every way a red r…
- T-2433 [FIX M, done, 1 steps] Baseline red: `python3 plugin/tests/run.py` fails… — lesson: A lane that changes a refusal's reason must grep the suite for the old message…
- T-5386 [FIX M, done, 2 steps] A busy model endpoint (HTTP 429, concurrency limit) ends Smith's run after two short retries, and the exam grades it as the model failing —…
- decision 2026-10-30: [revisited: coverage by grid] [cites: user steer 2026-10-29: COVERAGE BY GRID, NOT BY LUCK] [check: python3 plugin/tests/run.py test_genesis.Genesis…
## Close fields
CHANGELOG: The Approach plan gap in a refusal names 'fails if' and 'likely outcome' again, so the short line teaches the form the parser accepts (T-5904).
TITLE: Plan gap for Approach names the fails-if marker again (T-5904)
LESSON: a shortened refusal line must keep the literal template words the parser accepts, or the builder retries the refusal.
NUMBERS: none: a wording change, no metric measured
DOCS: none: refusal text only
LENSES: cost: none per call, one constant string; error: fails closed, a gap still refuses; races: none, static text; test: test_an_empty_m_brief_lists_every_missing_piece_in_one_refusal fails without the change ('fails if' not found); input: no untrusted text reaches the constant.
## Measurements
none: a wording change, no metric measured
## Lessons
- a shortened refusal line must keep the literal template words the parser accepts, or the builder retries the refusal.
## Files touched
- plugin/lib/sampo/core.py
- plugin/tests/test_brief_refusal_whole.py
