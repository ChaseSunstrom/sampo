---
id: T-4553
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-13T08:34:22Z
updated: 2026-11-14T03:38:42Z
builder_model: haiku
base: b6484e4decf3df12e4c9c5b7bb9a5b25293d7337
base_tree: 821d408fedf3264115c2f82d87c65ddfd1a61e16
predict_minutes: 35
predict_attempts: 1
plan0_at: 2026-11-13T14:50:00Z
plan0_scope: []
builder_returned: 2026-11-13T15:10:34Z
lane_stop: merged 2026-11-13T16:55:06Z
lane_verified: 107a6a81b1c8269dad24786603265a5e578b7b7e
inferred_deps: [T-4514]
inferred_why: T-4514: named in its request
group: T-4511 revert and missed gate
verified: strong
---
# FIX: T-4511 was reverted after its merge (2026-11-13): its piped-gate refusal names the…
## Raw request
> FIX: T-4511 was reverted after its merge (2026-11-13): its piped-gate refusal names the command to run instead by echoing the user's own text, so 'fm check | tail' is answered with 'fm check' and test_sampo_spelling.Spelling goes red (refusals say sampo). Re-land it: revert the revert, spell the named command sampo whatever the user typed, and write the brief line to T-4514's contract (a builder's own evidence command unpiped, never the wide check)
## Interpretation
Reading 1 (chosen): re-land T-4511's refusal change only: the piped-gate refusal names the command to run instead, spelled sampo whatever the user typed (fm check | tail is answered with sampo check), so test_sampo_spelling stays green. The brief line T-4511 also added is already settled by T-4514 (a builder's own evidence command unpiped) and is not touched. Reading 2 (ruled out): echo the user's own spelling; that is what was reverted.
## Assumptions (confidence)
## Acceptance criteria
- [x] a piped sampo or fm check is refused with the same command unpiped, spelled sampo in command position and unchanged inside arguments; test_sampo_spelling stays green — verify with `python3 plugin/tests/run.py test_piped_gate_hint test_sampo_spelling`
## Non-goals
No change to the builder contract or the brief text (T-4514's stands); no revert-of-revert commit that brings back T-4511's contract line; T-4511's own task is closed by this one.
## Approach (options → choice → why)
1) use what exists: T-4511's commit b58282bb5 has the code and tests; take its hooks._gate_pipe_deny change and its RefusalNamesTheCommand tests (git show of that merge's diff for plugin/lib/sampo/hooks.py), spell a leading fm or fm after a wrapper as sampo in the named command, and add the cases to plugin/tests/test_piped_gate_hint.py beside the class that is there. Likely outcome: the refusal names a runnable sampo command; fails if: a command has fm in an argument, so only command positions are respelled and a test covers an argument holding fm. 2) drop the named command for commands typed as fm. Likely outcome: no spelling issue; fails if: those are the legacy callers who most need the hint. 3) do less: leave T-4511 reverted. Likely outcome: no risk; fails if: 23 of 146 refusals on the JARVIS box were this one and it stays unexplained. Choice 1 (85%): the code exists and the fault was one spelling rule.
## Risks and rollback
Risk: respelling inside a quoted argument changes what the user ran; tested. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] failing tests in plugin/tests/test_piped_gate_hint.py (RefusalNamesTheCommand with sampo spelling, fm inside an argument kept), then hooks._gate_pipe_deny from b58282bb5 with the spelling rule; run test_hooks too
## Resume here
## Docs impact
none: no docs changed; the brief text and builder contract stay as T-4514 left them.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_piped_gate_hint -k RefusalNamesTheCommand` → ✗ exit 1 · Ran 2 tests in 5.3s (1 jobs, 8 at a time; slowest: RefusalNamesTheCommand 0s; cpu 2.7 s) / FAILED (1 classes: test_piped_gate_hint.RefusalNamesTheCommand) [ran] [tree b07d30a8c32e] [world c30dcdb9a4] (2026-11-13T14:51:06Z)
- (step 1) `python3 plugin/tests/run.py test_piped_gate_hint test_sampo_spelling test_hooks` → exit 0 · Ran 317 tests in 973.6s (162 jobs, 8 at a time; slowest: Stop 59s, NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s 8s, SessionStart.test_budget_holds_ [ran] [tree 7eccf289c565] [world c30dcdb9a4] (2026-11-13T15:07:39Z)
- (audit intent) `read the builder's report for commit ce0df2751 against the criterion and the reason T-4511 was reverted` → the piped-gate refusal names the same command unpiped with the command head spelled sampo (an env prefix, a leading fm, the command a quiet wrapper runs) and arguments left as typed; the builder contract and brief are untouched [tree d8b8c0e40e7f] (2026-11-13T15:16:51Z)
- (audit edge) `asked about fm inside a quoted argument and a very long command` → an argument keeps its text (tested); a gate over 240 characters gets no named command, so the refusal cannot echo unbounded text [tree d8b8c0e40e7f] (2026-11-13T15:16:51Z)
- (audit adversary) `asked what shapes are not covered` → wrappers the gate pattern does not match never reach this code; an unterminated quote is not masked, which predates this and is captured. The builder ran test_piped_gate_hint, test_sampo_spelling, test_hooks, test_builder_wide_check, test_suite_hygiene, test_selfcheck and the shape modules at ce0df2751: 510 tests, OK; red before the fix [tree d8b8c0e40e7f] (2026-11-13T15:16:52Z)
- (audit intent) `the train left the lane out on test_core.LazyPatterns; I fixed it in the lane and merged trunk 686e4ba10` → the refusal of a piped gate names the same command unpiped, spelled sampo in command position; the new head pattern is now lazy like the module's others, so importing the hooks compiles nothing [tree 36184d2a8995] (2026-11-13T15:59:38Z)
- (audit edge) `asked about fm inside an argument and an unterminated quote` → an argument holding fm is unchanged (tested); an unterminated quote in the mask is captured as T-4565 [tree 36184d2a8995] (2026-11-13T15:59:39Z)
- (audit adversary) `asked what I ran after my change` → I ran test_core.LazyPatterns, test_piped_gate_hint and test_sampo_spelling at the fixed commit before the trunk merge: 8 tests, OK; the builder's wider run was at ce0df2751 [tree 36184d2a8995] (2026-11-13T15:59:39Z)
- `python3 plugin/tests/run.py test_piped_gate_hint` → ✗ exit 1 · Ran 3 tests in 6.5s (2 jobs, 8 at a time; slowest: BriefShowsTheUnpipedGate 0s, RefusalNamesTheCommand 0s; cpu 5.5 s) / FAILED (1 classes: test_piped_gate_hint.RefusalNamesTheCommand) (start tree + this task's tests) [ran] [tree d8da91d85ab7] [world c30dcdb9a4] (2026-11-14T03:01:38Z)
- `python3 plugin/tests/run.py test_piped_gate_hint` → exit 0 · Ran 0 tests in 1.5s (0 jobs, 8 at a time; slowest: ; cpu 1.3 s); 3 more green in the cache / OK [ran] [tree d8da91d85ab7] [world c30dcdb9a4] (2026-11-14T03:01:38Z)
- (ac 1) `python3 plugin/tests/run.py test_piped_gate_hint test_sampo_spelling` → exit 0 · Ran 2 tests in 7.7s (1 jobs, 8 at a time; slowest: Spelling 2s; cpu 4.7 s); 3 more green in the cache / OK [ran] [tree 214484714b4f] [world c30dcdb9a4] (2026-11-14T03:38:04Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b52df2fad)` → as recorded before the merge, after lane tip b52df2fad [tree 214484714b4f] (2026-11-14T03:38:04Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b52df2fad)` → as recorded before the merge, after lane tip b52df2fad [tree 214484714b4f] (2026-11-14T03:38:04Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b52df2fad)` → as recorded before the merge, after lane tip b52df2fad [tree 214484714b4f] (2026-11-14T03:38:04Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b52df2fad)` → as recorded before the merge, after lane tip b52df2fad [tree 214484714b4f] (2026-11-14T03:38:04Z)
## Log
- 2026-11-13T08:34:22Z created
- 2026-11-13T14:48:38Z planned: it has criteria and steps
- 2026-11-13T14:49:07Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4553.builder.md
- 2026-11-13T14:50:00Z focused
- 2026-11-13T14:50:00Z predicted from its closes: 35 min, 1 attempt(s)
- 2026-11-13T15:39:12Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 326 affected test module(s), failing test_core.LazyPatterns; blamed: bisection, 2 probe(s) of only test_core.LazyPatterns
    AssertionError: "['hooks.py:3024']" != '[]'
    - ['hooks.py:3024']
    + []
     : 
    
    ----------------------------------------------------------------------
    Ran 3 tests in 0.088s
    
    FAILED (failures=1)
    
      failed class: test_core.LazyPatterns
    
    Ran 5717 tests in 908.2s (3025 jobs, 8 at a time; slowest: Rendered 119s, Worker 110s, Land 76s; cpu 3995.1 s; waited 228 s for a slot); 2409 more green in the cache
    
    FAILED (1 classes: test_core.LazyPatterns)
- 2026-11-13T16:55:06Z merged worktree-agent-a4f12e11eea4f0a26 in merge train
- 2026-11-13T17:06:02Z verified: the full suite is green on 2e1ade8da, which contains 107a6a81b
- 2026-11-14T01:09:36Z land --merged: left active: no close fields on its brief (its builder's report had no CHANGELOG line)
- 2026-11-14T02:42:24Z land: close refused: T-4553 not finished, nothing ran:; no red→green proof: sampo task prove T-4553 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4553 --run "<test cmd>", both times), or say why there is none (sampo task set T-4553 --section "Regression test" --text "none: <why>"); its lane is kept @ 738f8bc06b25 b52df2fad 7ce9d49ea61d
- 2026-11-14T02:53:37Z land --merged: left active: T-4553 not finished, nothing ran:; no red→green proof: sampo task prove T-4553 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4553 --run "<test cmd>", both times), or say why there is none…
- 2026-11-14T03:38:29Z done
- 2026-11-14T03:38:37Z committed 924db88dd (1 file)
- 2026-11-14T03:38:42Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a4f12e11eea4f0a26
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4152 [FIX M, active, 3 steps] FIX: the budget gate denied subagents 'while usage is ahead of pace' 9 times against the…
- T-2768 [CLEAN M, done, 3 steps] The skills, commands and output style say Sampo (T-2742 step 5b): every prose Foreman in plugin/skills, plugin/commands and plugin/output…
- T-3704 [FIX M, done, 1 steps] Agents never need rm for Sampo's own bookkeeping, and doctor names the prompts Claude Code itself will raise: a hook allow can't override C…
- decision 2026-11-06: Post-merge suite paused for the serial landing run: its auto-revert reverted T-3410 (0cad059e5, a MASTER.md bullet) on load-only failures (CheckSkip…
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: Piped-gate refusals name the same command unpiped, spelled sampo, so a builder's piped gate run gets a runnable command back (T-4553).
TITLE: Piped-gate refusal names the unpiped command spelled sampo (T-4553)
LESSON: A refusal that echoes the user's own spelling teaches the wrong name; spell the command the way the tool runs it and bound any echoed text.
NUMBERS: none: the fix is a refusal text change with tests, no measured metric.
DOCS: none: no docs changed; the brief text and builder contract stay as T-4514 left them.
## Measurements
none: the fix is a refusal text change with tests, no measured metric.
## Lessons
- A refusal that echoes the user's own spelling teaches the wrong name; spell the command the way the tool runs it and bound any echoed text.
## Plan gaps
- failed first: step 1 failing tests in plugin/tests/test_piped_gate_hint.py (RefusalNamesTheCommand with sampo spelling, …
## Files touched
- plugin/tests/test_piped_gate_hint.py
- plugin/lib/sampo/hooks.py
