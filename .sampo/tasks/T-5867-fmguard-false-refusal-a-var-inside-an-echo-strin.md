---
id: T-5867
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T15:18:28Z
updated: 2026-11-22T20:00:14Z
asked: derived
builder_model: sonnet
base: 002c17ee6a259722d9276825117c17a3a79232d7
base_tree: d120bc06eb7caa60101e6a02475d453e7d8445fe
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T15:19:41Z
plan0_scope: []
pilot_for: 2026-11-22T15:36:09Z
reviewed_tip: fc444f60a78162de3c774edc5fa9bf1f34e321f4
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard_overrefusal.py; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard_overrefusal.py
accepted_at: 1795361786.5
builder_returned: 2026-11-22T15:36:09Z
lane_stop: merged 2026-11-22T16:13:51Z
verified: strong
---
# fmguard false refusal: a $var inside an echo string or a for-loop body after $( ) reads as a command word that may be sampo (refused 'for d in …; do echo "$(du …)M $d"' and a while-read loop with git merge-base "$b" three times tonight)
## Raw request
> fmguard false refusal: a $var inside an echo string or a for-loop body after $( ) reads as a command word that may be sampo (refused 'for d in …; do echo "$(du …)M $d"' and a while-read loop with git merge-base "$b" three times tonight)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the loop forms from tonight pass; a $var in command position before a sampo verb still refuses — verify with `python3 plugin/tests/run.py test_guard_overrefusal -k LoopVar`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red cases from the three refusals, narrow the command-word test to real command positions
## Resume here
## Docs impact
none: no user-facing doc or map line names this check
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_guard_overrefusal -k LoopVar 2>&1 | tail -40` → ✗ exit 1 · Ran 2 tests in 2.1s (1 jobs, 16 at a time; slowest: LoopVar 0s; cpu 1.2 s) / FAILED (1 classes: test_guard_overrefusal.LoopVar) [ran] [tree d7943198db8f] [world c30dcdb9a4] (2026-11-22T15:21:43Z)
- (step 1) `python3 plugin/tests/run.py test_guard_overrefusal -k LoopVar` → exit 0 · Ran 2 tests in 1.6s (1 jobs, 16 at a time; slowest: LoopVar 0s; cpu 1.2 s) / OK [ran] [tree 2db337dc11bf] [world c30dcdb9a4] (2026-11-22T15:25:25Z)
- `python3 plugin/tests/run.py test_guard_overrefusal -k LoopVar` → ✗ exit 1 · Ran 2 tests in 7.2s (1 jobs, 16 at a time; slowest: LoopVar 0s; cpu 5.4 s) / FAILED (1 classes: test_guard_overrefusal.LoopVar) (start tree + this task's tests) [ran] [tree 2db337dc11bf] [world c30dcdb9a4] (2026-11-22T15:25:36Z)
- `python3 plugin/tests/run.py test_guard_overrefusal -k LoopVar` → exit 0 · Ran 2 tests in 1.8s (1 jobs, 16 at a time; slowest: LoopVar 0s; cpu 1.2 s) / OK [ran] [tree 2db337dc11bf] [world c30dcdb9a4] (2026-11-22T15:25:36Z)
- (step 1) `python3 plugin/tests/run.py test_guard_overrefusal -k LoopVar` → exit 0 · Ran 3 tests in 1.6s (1 jobs, 16 at a time; slowest: LoopVar 1s; cpu 1.3 s) / OK [ran] [tree 48e1eb78b21b] [world c30dcdb9a4] (2026-11-22T15:30:47Z)
- `python3 plugin/tests/run.py test_guard_overrefusal -k LoopVar` → ✗ exit 1 · Ran 3 tests in 4.8s (1 jobs, 16 at a time; slowest: LoopVar 0s; cpu 4.1 s) / FAILED (1 classes: test_guard_overrefusal.LoopVar) (start tree + this task's tests) [ran] [tree 48e1eb78b21b] [world c30dcdb9a4] (2026-11-22T15:30:55Z)
- `python3 plugin/tests/run.py test_guard_overrefusal -k LoopVar` → exit 0 · Ran 3 tests in 1.4s (1 jobs, 16 at a time; slowest: LoopVar 1s; cpu 1.2 s) / OK [ran] [tree 48e1eb78b21b] [world c30dcdb9a4] (2026-11-22T15:30:55Z)
- (audit intent) `builder: test_guard_overrefusal -k LoopVar 3 OK (task prove red then green), with tonight's three live refusals verbatim (paths generalized); guard suites 802 OK; test_left_out test_docs OK` → pass: a loop whose echo string holds a $var after a $( ) pipeline is no longer refused [tree 48e1eb78b21b] (2026-11-22T15:33:18Z)
- (audit adversary) `my round 1 sent the two live forms that still refused; checked that the main read still sees real commands` → pass: only the supplementary tail read skips words after a stray ); the main parse still refuses '; $v serve' after the same loop, $X $Y, x=sampo; $x serve, and a case pattern's $v serve [tree 48e1eb78b21b] (2026-11-22T15:33:19Z)
- (audit edge) `checked case patterns and comment-closed bodies` → pass: a case word earlier re-enables the read; newline-closed bodies unaffected [tree 48e1eb78b21b] (2026-11-22T15:33:19Z)
- (audit operator) `checked cost` → pass: one position test per tail slice [tree 48e1eb78b21b] (2026-11-22T15:33:19Z)
- (audit maintainer) `read _after_stray_close` → pass: one gate over the whole computed-command-word block; residual over-refusal echo "$(a) $v serve" noted [tree 48e1eb78b21b] (2026-11-22T15:33:19Z)
- (step 1) `python3 plugin/tests/run.py test_guard_overrefusal -k LoopVar` → exit 0 · Ran 3 tests in 1.6s (1 jobs, 16 at a time; slowest: LoopVar 1s; cpu 1.3 s) / OK [ran] [tree c7af5e440795] [world c30dcdb9a4] (2026-11-22T15:36:00Z)
- (audit intent) `builder: test_guard_overrefusal -k LoopVar 3 OK (task prove red then green), with tonight's three live refusals verbatim (paths generalized); guard suites 802 OK; test_left_out test_docs OK` → pass: a loop whose echo string holds a $var after a $( ) pipeline is no longer refused [tree c7af5e440795] (2026-11-22T15:36:24Z)
- (audit adversary) `my round 1 sent the two live forms that still refused; checked that the main read still sees real commands` → pass (round 2 pinned five full-command twins from the automated review, all refused): only the supplementary tail read skips words after a stray ); the main parse still refuses '; $v serve' after the same loop, $X $Y, x=sampo; $x serve, and a case pattern's $v serve [tree c7af5e440795] (2026-11-22T15:36:25Z)
- (audit edge) `checked case patterns and comment-closed bodies` → pass: a case word earlier re-enables the read; newline-closed bodies unaffected [tree c7af5e440795] (2026-11-22T15:36:25Z)
- (audit operator) `checked cost` → pass: one position test per tail slice [tree c7af5e440795] (2026-11-22T15:36:25Z)
- (audit maintainer) `read _after_stray_close` → pass: one gate over the whole computed-command-word block; residual over-refusal echo "$(a) $v serve" noted [tree c7af5e440795] (2026-11-22T15:36:25Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_overrefusal -k LoopVar` → exit 0 · Ran 3 tests in 1.3s (1 jobs, 16 at a time; slowest: LoopVar 1s; cpu 1.1 s) / OK [ran] [tree 41d53b355d33] [world c30dcdb9a4] (2026-11-22T19:56:16Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fc444f60a)` → as recorded before the merge, after lane tip fc444f60a [tree 41d53b355d33] (2026-11-22T19:56:16Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fc444f60a)` → as recorded before the merge, after lane tip fc444f60a [tree 41d53b355d33] (2026-11-22T19:56:16Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fc444f60a)` → as recorded before the merge, after lane tip fc444f60a [tree 41d53b355d33] (2026-11-22T19:56:16Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fc444f60a)` → as recorded before the merge, after lane tip fc444f60a [tree 41d53b355d33] (2026-11-22T19:56:16Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fc444f60a)` → as recorded before the merge, after lane tip fc444f60a [tree 41d53b355d33] (2026-11-22T19:56:16Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fc444f60a)` → as recorded before the merge, after lane tip fc444f60a [tree 41d53b355d33] (2026-11-22T19:56:16Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fc444f60a)` → as recorded before the merge, after lane tip fc444f60a [tree 68409d29cc54] (2026-11-22T19:56:29Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fc444f60a)` → as recorded before the merge, after lane tip fc444f60a [tree 68409d29cc54] (2026-11-22T19:56:29Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fc444f60a)` → as recorded before the merge, after lane tip fc444f60a [tree 68409d29cc54] (2026-11-22T19:56:29Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fc444f60a)` → as recorded before the merge, after lane tip fc444f60a [tree 68409d29cc54] (2026-11-22T19:56:29Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fc444f60a)` → as recorded before the merge, after lane tip fc444f60a [tree 68409d29cc54] (2026-11-22T19:56:29Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fc444f60a)` → as recorded before the merge, after lane tip fc444f60a [tree 68409d29cc54] (2026-11-22T19:56:29Z)
## Log
- 2026-11-22T15:18:28Z created
- 2026-11-22T15:19:17Z set priority=urgent
- 2026-11-22T15:19:19Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5867.builder.md
- 2026-11-22T15:19:41Z focused
- 2026-11-22T15:19:41Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T15:29:13Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T15:32:56Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T15:36:09Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T16:13:51Z merged worktree-agent-a014a5f663748ce2e in merge train
- 2026-11-22T19:56:20Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:56:36Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:56:39Z done
- 2026-11-22T19:56:39Z land: close commit pending
- 2026-11-22T20:00:13Z committed 7ce40ce8e (1 file)
- 2026-11-22T20:00:14Z land: close committed
- 2026-11-22T20:00:14Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a014a5f663748ce2e
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-3799-review: HIGH — `~/.claude/foreman.lanes/T-3799/plugin/lib/fmguard.py:3330-3356` (`_subst_end`), used at 3370 — `_subst_end` misses the end of a…
- T-3799 [FIX M, done, 1 steps] The Ward refuses a sampo command whose quoted --text merely names the field-separator… — lesson: A parser that gives up on a construct (ret…
- T-4931 [FIX S, done, 3 steps] Ward: a closed $((…)) arithmetic is no subshell tail, and a sampo/ folder in a path inside $(…) is not the binary — lesson: A captured diag…
- decision 2026-11-22: T-5547 round 6 converges on two variable classes: a Sampo-specific state variable set in assignment shape anywhere in the command text (quotes, bodi…
## Close fields
CHANGELOG: The guard no longer refuses a loop whose echo string holds a $var after a $( … ) pipeline (a for over a glob with du/ls substitutions): a $var after a stray ) in a substitution's tail read is text, not a command word; $v serve and $X $Y still refuse (T-5867).
TITLE: fmguard: a $var after a stray ) in a substitution's tail is text, not a command word (T-5867)
LESSON: A fail-closed tail read (every $( read to end of line) makes words that follow a real inner `)` look like commands; narrow the "command word" test by the position facts the tokenizer already has (operator and depth), not by the word's shape.
NUMBERS: none: a false-refusal fix, pinned by LoopVar's two tests
DOCS: none: no user-facing doc or map line names this check
WHY-NOT-CAUGHT: none: no test pinned a glob loop with a nested-quote $( ) pipeline in an echo string; the over-refusal suite only had literal-word loops.
## Measurements
none: a false-refusal fix, pinned by LoopVar's two tests
## Why not caught
none: no test pinned a glob loop with a nested-quote $( ) pipeline in an echo string; the over-refusal suite only had literal-word loops.
## Lessons
- A fail-closed tail read (every $( read to end of line) makes words that follow a real inner `)` look like commands; narrow the "command word" test by the position facts the tokenizer already has (operator and depth), not by the word's shape.
## Files touched
- plugin/tests/test_guard_overrefusal.py
- .fm-scratch/probe.py
- plugin/lib/fmguard.py
