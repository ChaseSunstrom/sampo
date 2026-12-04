---
id: T-5882
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T16:19:39Z
updated: 2026-11-26T00:04:55Z
asked: derived
builder_model: sonnet
base: b522e91d67e8397b16b0fc42ca5d9733626781d5
base_tree: 7c86cbe986dfcce436fc9aaa4803a4527edc3448
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T16:20:30Z
plan0_scope: []
pilot_for: 2026-11-22T16:44:55Z
builder_returned: 2026-11-22T16:44:55Z
lane_stop: merged 2026-11-22T19:08:27Z
review_tree: d93a2fb62e75
ptier: small
ptier_why: claimed S
verified: strong
---
# Bash guard reads > inside a single-quoted awk program as a redirect into Sampo state: awk '{if ($2>m)m=$2}' was refused as a write to state/m
## Raw request
> Bash guard reads > inside a single-quoted awk program as a redirect into Sampo state: awk '{if ($2>m)m=$2}' was refused as a write to state/m
## Interpretation
Ward state-direct refusal on 2026-11-22 10:18 for: grep ... | awk '{s+=$2; n++; if($2>m)m=$2} END {...}' with cwd the repo and L=state/logs/hooks.log. Text inside single quotes is an argument, not a redirect; each false refusal costs a turn and a scratch script.
## Assumptions (confidence)
## Acceptance criteria
- [x] a > inside a single-quoted (or double-quoted) argument is not a redirect target; a real > state/x outside quotes is still refused — verify with `python3 plugin/tests/run.py test_guard -k QuotedRedirect`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test with the exact awk line above plus a real unquoted redirect into state/ that must stay refused
2. [x] fix the redirect scan in the Ward state-direct check to skip quoted spans (reuse the quoted-text helper the pgrep check uses)
## Resume here
<!-- auto -->
- 2026-11-22T16:38:41Z steps 2/2 done
- git: worktree-agent-adbe792730ecc1a4d; 0 uncommitted
- touched since last checkpoint: plugin/lib/fmguard.py
## Docs impact
none: internal guard reading, no documented behaviour changed
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_guard -k QuotedRedirect 2>&1 | tail -30` → ✗ exit 1 · Ran 1 tests in 5.1s (1 jobs, 16 at a time; slowest: QuotedRedirect 0s; cpu 4.4 s) / FAILED (1 classes: test_guard.QuotedRedirect) [ran] [tree eb0d319251b6] [world c30dcdb9a4] (2026-11-22T16:20:55Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k QuotedRedirect 2>&1 | tail -30` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: QuotedRedirect 0s; cpu 1.2 s) / OK [ran] [tree e5254a95a68b] [world c30dcdb9a4] (2026-11-22T16:21:03Z)
- (step 1) `python3 plugin/tests/run.py test_guard -k QuotedRedirect 2>&1 | tail -30` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: QuotedRedirect 0s; cpu 1.2 s) / OK [ran] [tree e5254a95a68b] [world c30dcdb9a4] (2026-11-22T16:21:03Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k QuotedRedirect 2>&1 | tail -15` → ✗ exit 1 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: QuotedRedirect 0s; cpu 1.2 s) / FAILED (1 classes: test_guard.QuotedRedirect) [ran] [tree c81213f31adf] [world c30dcdb9a4] (2026-11-22T16:25:31Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k QuotedRedirect 2>&1 | tail -15` → ✗ exit 1 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: QuotedRedirect 0s; cpu 1.3 s) / FAILED (1 classes: test_guard.QuotedRedirect) [ran] [tree 2b9dd1b8fc91] [world c30dcdb9a4] (2026-11-22T16:25:51Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k QuotedRedirect 2>&1 | tail -15` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: QuotedRedirect 0s; cpu 1.3 s) / OK [ran] [tree 7372d33f0982] [world c30dcdb9a4] (2026-11-22T16:26:01Z)
- (step 2) `python3 plugin/tests/run.py test_guard -k QuotedRedirect 2>&1 | tail -15` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: QuotedRedirect 0s; cpu 1.3 s) / OK [ran] [tree 7372d33f0982] [world c30dcdb9a4] (2026-11-22T16:26:01Z)
- (step 1) `python3 plugin/tests/run.py test_guard -k QuotedRedirect` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: QuotedRedirect 0s; cpu 1.2 s) / OK [ran] [tree 290608b069bd] [world c30dcdb9a4] (2026-11-22T16:33:47Z)
- (step 2) `python3 plugin/tests/run.py test_guard -k TokenFallback` → exit 0 · Ran 12 tests in 5.6s (1 jobs, 16 at a time; slowest: TokenFallback 2s; cpu 2.7 s) / OK [ran] [tree 290608b069bd] [world c30dcdb9a4] (2026-11-22T16:33:54Z)
- `python3 plugin/tests/run.py test_guard -k QuotedRedirect` → ✗ exit 1 · Ran 1 tests in 8.9s (1 jobs, 16 at a time; slowest: QuotedRedirect 0s; cpu 5.2 s) / FAILED (1 classes: test_guard.QuotedRedirect) (start tree + this task's tests) [ran] [tree 290608b069bd] [world c30dcdb9a4] (2026-11-22T16:34:08Z)
- `python3 plugin/tests/run.py test_guard -k QuotedRedirect` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: QuotedRedirect 0s; cpu 1.2 s) / OK [ran] [tree 290608b069bd] [world c30dcdb9a4] (2026-11-22T16:34:08Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k QuotedRedirect 2>&1 | tail -40` → ✗ exit 1 · Ran 4 tests in 1.8s (1 jobs, 16 at a time; slowest: QuotedRedirect 0s; cpu 1.4 s) / FAILED (1 classes: test_guard.QuotedRedirect) [ran] [tree c9dac9614bf5] [world c30dcdb9a4] (2026-11-22T16:40:49Z)
- `python3 plugin/tests/run.py test_guard -k QuotedRedirect` → ✗ exit 1 · Ran 4 tests in 6.4s (1 jobs, 16 at a time; slowest: QuotedRedirect 0s; cpu 5.2 s) / FAILED (1 classes: test_guard.QuotedRedirect) (start tree + this task's tests) [ran] [tree d93a2fb62e75] [world c30dcdb9a4] (2026-11-22T16:43:36Z)
- `python3 plugin/tests/run.py test_guard -k QuotedRedirect` → exit 0 · Ran 4 tests in 1.5s (1 jobs, 16 at a time; slowest: QuotedRedirect 0s; cpu 1.2 s) / OK [ran] [tree d93a2fb62e75] [world c30dcdb9a4] (2026-11-22T16:43:36Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree d93a2fb62e75] (2026-11-25T23:51:01Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree d93a2fb62e75] (2026-11-25T23:51:01Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree d93a2fb62e75] (2026-11-25T23:51:01Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree d93a2fb62e75] (2026-11-25T23:51:01Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k QuotedRedirect` → exit 0 · Ran 4 tests in 1.7s (1 jobs, 16 at a time; slowest: QuotedRedirect 0s; cpu 1.2 s) / OK [ran] [tree 10d6d35494ff] [world c30dcdb9a4] (2026-11-26T00:04:38Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 72ed8fa25)` → as recorded before the merge, after lane tip 72ed8fa25 [tree 10d6d35494ff] (2026-11-26T00:04:38Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 72ed8fa25)` → as recorded before the merge, after lane tip 72ed8fa25 [tree 10d6d35494ff] (2026-11-26T00:04:38Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 72ed8fa25)` → as recorded before the merge, after lane tip 72ed8fa25 [tree 10d6d35494ff] (2026-11-26T00:04:38Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 72ed8fa25)` → as recorded before the merge, after lane tip 72ed8fa25 [tree 10d6d35494ff] (2026-11-26T00:04:38Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 72ed8fa25)` → as recorded before the merge, after lane tip 72ed8fa25 [tree 10d6d35494ff] (2026-11-26T00:04:38Z)
## Log
- 2026-11-22T16:19:39Z created
- 2026-11-22T16:19:46Z set priority=urgent
- 2026-11-22T16:20:06Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5882.builder.md
- 2026-11-22T16:20:30Z focused
- 2026-11-22T16:20:30Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T16:35:47Z close lines not stored: the sampo:fm-builder's report held changelog, title, lesson, numbers, docs lines that do not end it (quoted, in a fence, or followed by prose)
- 2026-11-22T16:44:55Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T19:08:27Z merged worktree-agent-adbe792730ecc1a4d in merge train
- 2026-11-26T00:04:45Z done
- 2026-11-26T00:04:45Z land: close commit pending
- 2026-11-26T00:04:54Z committed 3d9b299e6 (1 file)
- 2026-11-26T00:04:55Z land: close committed
- 2026-11-26T00:04:55Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-adbe792730ecc1a4d
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-4139-review: Changes needed. `--ac N` is sound. `--run-file` runs a file that can differ from the text the guard judged. PASSING_SHAPES is sent too broadly. I…
- T-4983 [FIX M, done, 3 steps] Ward false block: _line_literals (fmguard.py ~10240) drops a name set once… — lesson: A rule that drops a value on any mention must count e…
- T-3704 [FIX M, done, 1 steps] Agents never need rm for Sampo's own bookkeeping, and doctor names the prompts Claude Code itself will raise: a hook allow can't override C…
- decision 2026-11-22: T-5547 round 6 converges on two variable classes: a Sampo-specific state variable set in assignment shape anywhere in the command text (quotes, bodi…
## Close fields
CHANGELOG: Ward no longer lets a `'` inside double quotes, after a backslash, in a comment or never closed hide a real redirect from the quote-blind fallback, and an awk program's own `)` is no longer a tail cut (T-5882)
TITLE: Ward: stray apostrophes hide no redirect from the fallback (T-5882)
LESSON: A fix that hides text from a security reading must follow the shell's own quoting rules and hide nothing on any doubt; a naive "every `'` opens a span" reader is a bypass.
NUMBERS: QuotedRedirect tests 1 → 4; guard modules 724 → 734 tests green (run.py over the 17 guard modules)
DOCS: none: internal guard reading, no documented behaviour changed
WHY-NOT-CAUGHT: none: the round-1 tests pinned only awk programs and one real redirect, with no case where a `'` sat in double quotes, after a backslash, in a comment or unclosed; the security review found it
## Measurements
QuotedRedirect tests 1 → 4; guard modules 724 → 734 tests green (run.py over the 17 guard modules)
## Why not caught
none: the round-1 tests pinned only awk programs and one real redirect, with no case where a `'` sat in double quotes, after a backslash, in a comment or unclosed; the security review found it
## Lessons
- A fix that hides text from a security reading must follow the shell's own quoting rules and hide nothing on any doubt; a naive "every `'` opens a span" reader is a bypass.
