---
id: T-6074
type: SECURITY
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-23T01:23:20Z
updated: 2026-11-23T02:11:05Z
asked: derived
builder_model: sonnet
base: 62cdc0799fc814ae64ac64a510c25347b8b76ee1
base_tree: e5d9927a520cf3ca9efce4a9cfb538535b5f9de4
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-23T01:36:27Z
plan0_scope: []
builder_returned: 2026-11-23T01:44:20Z
pilot_for: 2026-11-23T01:44:20Z
reviewed_tip: 3717fff212838d86444ce2b9d704ae3dec824e86
ptier: risky
ptier_why: SECURITY
accepted_tip: 3717fff212838d86444ce2b9d704ae3dec824e86
accepted_at: 1795398365.3
review_tree: 88c527ee3b5e
pilot_done_for: 2026-11-23T01:44:20Z
pilot_done_tip: 3717fff212838d86444ce2b9d704ae3dec824e86
pilot_outcome: accepted
lane_stop: merged 2026-11-23T02:01:20Z
verified: strong
---
# SECURITY: lanes._split_script (T-6047) redacts the joined sh script after shlex.quote: a…
## Raw request
> SECURITY: lanes._split_script (T-6047) redacts the joined sh script after shlex.quote: a secret pattern matching across a closing quote can unquote the rest of a brief field, so running the split script executes brief text; redact each value before quoting and write without a second pass, test with a brief whose text trips a secret pattern next to a quote
## Interpretation
lanes._split_script (T-6047) builds an sh script from brief text with shlex.quote on each value, then runs c.redact over the joined script. A secret pattern whose match spans a quote boundary can drop or move a closing quote, so the rest of a brief field runs as shell when the lead runs the split script. Reading 1 (chosen): redact each value before quoting and write the script with no second pass; sweep the class: every place Sampo writes a shell script or command line built from quoted task text and then redacts or rewrites it (grep for shlex.quote near c.redact/redact_local over a joined string). Reading 2: drop redaction from the script; ruled out, a brief can carry a secret-shaped string that must not land on disk.
## Assumptions (confidence)
## Acceptance criteria
- [x] a split script written for a brief whose text holds a secret-shaped string next to a quote (and one holding $(cmd), backticks and ;) parses with shlex.split line by line, runs nothing from the brief when executed with sh against a stub sampo that records its argv, and still redacts the secret; no redact-after-quote site remains in lanes.py or the other script writers the sweep finds — verify with `python3 plugin/tests/run.py test_lane_brief -k SplitScriptQuoting`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: c.redact and shlex.quote; in _split_script quote c.redact(value) for every brief-derived value (title, type, tier, scope, depends, raw, interpretation, approach, acs, steps) and write '\n'.join(lines) unchanged; then check each written line with shlex.split and refuse to write if any line fails to parse. Sweep the other redact-after-quote sites the grep finds and fix them the same way. fails if: a value's redaction itself contains quote characters: shlex.quote handles any text, so quoting after redaction is always safe. 2) Pass values through env vars instead of inline. fails if: the script must be readable and runnable by hand. 3) Do less: only acs and steps. fails if: title and the raw request carry the same hole. Choice 1 (85%). Security: adversary review.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: SplitScriptQuoting cases (secret pattern across a quote, command substitution, backticks, semicolons, newlines) with a stub sampo recording argv, red on trunk
2. [x] _split_script: redact each value then quote, write without a second pass, shlex.split check per line; sweep sibling redact-after-quote sites and fix them the same way
## Resume here
## Docs impact
none: no user-visible command or flag changed
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lane_brief -k SplitScriptQuoting` → ✗ exit 1 · Ran 2 tests in 5.0s (1 jobs, 16 at a time; slowest: SplitScriptQuoting 0s; cpu 4.5 s) / FAILED (1 classes: test_lane_brief.SplitScriptQuoting) [ran] [tree 6d49c4b301ef] [world c30dcdb9a4] (2026-11-23T01:41:32Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_brief -k SplitScriptQuoting` → exit 0 · Ran 2 tests in 1.3s (1 jobs, 16 at a time; slowest: SplitScriptQuoting 0s; cpu 1.0 s) / OK [ran] [tree fda57fae95ca] [world c30dcdb9a4] (2026-11-23T01:41:37Z)
- (step 1) `python3 plugin/tests/run.py test_lane_brief -k SplitScriptQuoting` → exit 0 · Ran 2 tests in 1.3s (1 jobs, 16 at a time; slowest: SplitScriptQuoting 0s; cpu 1.0 s) / OK [ran] [tree fda57fae95ca] [world c30dcdb9a4] (2026-11-23T01:41:37Z)
- `python3 plugin/tests/run.py test_lane_brief -k SplitScriptQuoting` → ✗ exit 1 · Ran 2 tests in 4.6s (1 jobs, 16 at a time; slowest: SplitScriptQuoting 0s; cpu 4.3 s) / FAILED (1 classes: test_lane_brief.SplitScriptQuoting) (start tree + this task's tests) [ran] [tree fda57fae95ca] [world c30dcdb9a4] (2026-11-23T01:41:46Z)
- `python3 plugin/tests/run.py test_lane_brief -k SplitScriptQuoting` → exit 0 · Ran 2 tests in 1.4s (1 jobs, 16 at a time; slowest: SplitScriptQuoting 0s; cpu 1.1 s) / OK [ran] [tree fda57fae95ca] [world c30dcdb9a4] (2026-11-23T01:41:46Z)
- (step 1) `python3 plugin/tests/run.py test_lane_brief -k SplitScriptQuoting` → exit 0 · Ran 2 tests in 1.4s (1 jobs, 16 at a time; slowest: SplitScriptQuoting 0s; cpu 1.2 s) / OK [ran] [tree 88c527ee3b5e] [world c30dcdb9a4] (2026-11-23T01:43:39Z)
- (step 2) `python3 plugin/tests/run.py test_lane_brief` → exit 0 · Ran 3 tests in 24.1s (3 jobs, 16 at a time; slowest: StaleGitLock 0s, Lanes.test_lane_brief_refuses_a_root_verify_door_focus_parks_on 0s, Lanes.test_lane_brief_refuses_the_one_way_door_focus_refuses_before_a_launch 0s; cpu 22.6 s); 14 more green in the cache / OK [ran] [tree 88c527ee3b5e] [world c30dcdb9a4] (2026-11-23T01:44:04Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_brief -k SplitScriptQuoting` → exit 0 · Ran 2 tests in 1.3s (1 jobs, 16 at a time; slowest: SplitScriptQuoting 0s; cpu 1.1 s) / OK [ran] [tree 88c527ee3b5e] [world c30dcdb9a4] (2026-11-23T01:44:06Z)
- (audit intent) `lead read the diff: every brief value redacted then shlex-quoted, script written with no second pass, each part read back by shlex.split and refused on mismatch` → ok [tree 88c527ee3b5e] (2026-11-23T01:44:34Z)
- (audit edge) `secret next to a quote, $(cmd), backticks, ;, newlines, a key split across fields; red on trunk (the secret leaked), green now; test_lane_brief green` → ok [tree 88c527ee3b5e] (2026-11-23T01:44:34Z)
- (audit maintainer) `one (flag, value) word list per part, comment says why redact-before-quote` → ok [tree 88c527ee3b5e] (2026-11-23T01:44:34Z)
- (audit adversary) `header lines carry only the task id and quoted constants; the only unquoted interpolation is "$P{k-1}", the previous part's printed id, never brief text; slug and plugin path quoted; a line whose shlex read-back differs from the redacted words raises before any write; the ideas.py suggest line now redacts before quoting too` → held [tree 88c527ee3b5e] (2026-11-23T01:44:34Z)
- (audit self) `fm audit run (claude -p reviewer)` → ok [tree 88c527ee3b5e] (2026-11-23T01:46:04Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_brief -k SplitScriptQuoting` → exit 0 · Ran 2 tests in 1.2s (1 jobs, 16 at a time; slowest: SplitScriptQuoting 0s; cpu 1.0 s) / OK [ran] [tree 82e56e8f00c3] [world c30dcdb9a4] (2026-11-23T02:01:32Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3717fff21)` → as recorded before the merge, after lane tip 3717fff21 [tree 82e56e8f00c3] (2026-11-23T02:01:32Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3717fff21)` → as recorded before the merge, after lane tip 3717fff21 [tree 82e56e8f00c3] (2026-11-23T02:01:32Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3717fff21)` → as recorded before the merge, after lane tip 3717fff21 [tree 82e56e8f00c3] (2026-11-23T02:01:32Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3717fff21)` → as recorded before the merge, after lane tip 3717fff21 [tree 82e56e8f00c3] (2026-11-23T02:01:32Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3717fff21)` → as recorded before the merge, after lane tip 3717fff21 [tree 82e56e8f00c3] (2026-11-23T02:01:32Z)
## Log
- 2026-11-23T01:23:20Z created
- 2026-11-23T01:23:25Z set tier=S, priority=urgent
- 2026-11-23T01:36:16Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6074.builder.md
- 2026-11-23T01:36:27Z focused
- 2026-11-23T01:36:27Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-23T01:44:20Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-23T02:01:20Z merged worktree-agent-aaea5b33f036f2eac in merge train
- 2026-11-23T02:01:42Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T02:01:47Z done
- 2026-11-23T02:01:47Z land: close commit pending
- 2026-11-23T02:11:04Z committed 28428a1b2 (1 file)
- 2026-11-23T02:11:05Z land: close committed
- 2026-11-23T02:11:05Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aaea5b33f036f2eac
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-0590 [SECURITY M, done, 2 steps] Guard: IFS review round 2 — eval/source/quoted IFS sets, # after a rewritten IFS, quoted spans, read across a newline — lesson: a text…
- research T-3799-review: HIGH — `~/.claude/foreman.lanes/T-3799/plugin/lib/fmguard.py:3330-3356` (`_subst_end`), used at 3370 — `_subst_end` misses the end of a…
- T-3538 [FIX M, done, 3 steps] Interpreter-code-driving-fm fired 16 times, 10 on a heredoc fed to python whose string… — lesson: The first loosening was too loose; the se…
- decision 2026-11-16: [costly] T-4758: a script the command guard cannot read to the end within its hard budget is refused outright, instead of allowed after a word scan
## Close fields
CHANGELOG: The chained-lanes split script redacts each brief value before quoting it and is written without a second redaction pass, so a secret next to a quote no longer leaks into it and no pattern can unquote brief text; a part that does not read back with shlex is not written (T-6074).
TITLE: Split script quotes redacted values and is never redacted again (T-6074)
LESSON: Redact a value before quoting it and never run a pattern over quoted output: quote characters change what the pattern sees (it missed password='x') and what the shell reads.
NUMBERS: none: a hardening of one writer, no measured quantity
DOCS: none: no user-visible command or flag changed
WHY-NOT-CAUGHT: none: T-6047's test ran the script on a title with quotes but no secret-shaped text next to a quote; SplitScriptQuoting now does
LENSES: cost: one shlex.split per part line, microseconds x one call per oversize brief x ~100 agents; error: a part that does not read back raises PolicyError and nothing is written (fails closed); races: none new, the write stays under c.lock and write_atomic; test: SplitScriptQuoting.test_values_are_redacted_then_quoted_and_the_script_runs_none_of_them fails on trunk (the secret next to a quote survives); input: brief text, scope and depends are redacted then shlex-quoted, and the script is run only against a stub sampo that records argv
## Measurements
none: a hardening of one writer, no measured quantity
## Why not caught
none: T-6047's test ran the script on a title with quotes but no secret-shaped text next to a quote; SplitScriptQuoting now does
## Lessons
- Redact a value before quoting it and never run a pattern over quoted output: quote characters change what the pattern sees (it missed password='x') and what the shell reads.
## Files touched
- .fm-scratch/fuzz.py
- .fm-scratch/fuzz2.py
- .fm-scratch/fuzz3.py
- plugin/lib/sampo/lanes.py
- plugin/tests/test_lane_brief.py
- plugin/lib/sampo/ideas.py
