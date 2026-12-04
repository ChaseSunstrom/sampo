---
id: T-3673
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-07T17:03:38Z
updated: 2026-11-08T20:32:10Z
base: a7ac301f5a210f9b7339f051510577746820d51a
base_tree: c8e1ff26b9ceede1087f9ed6441002251c66001b
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-07T17:04:00Z
plan0_scope: []
builder_returned: 2026-11-07T17:05:22Z
lane_stop: merged 2026-11-07T17:22:04Z
group: pipe-to-python data exception
verified: strong
---
# Ward: when curl … | python3 -c CODE is refused only because other commands on the line write (mkdir, docker run), the refusal says to run the pipeline as its own command, instead of asking for a task and a pipe-shell grant (a yeerr session, 2026-11-07, parsing its own localhost API's JSON)
## Raw request
> Ward: when curl … | python3 -c CODE is refused only because other commands on the line write (mkdir, docker run), the refusal says to run the pipeline as its own command, instead of asking for a task and a pipe-shell grant (a yeerr session, 2026-11-07, parsing its own localhost API's JSON)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the pipe-shell refusal for a proved python -c CODE beside writing commands names the split, and the decision itself is unchanged — verify with `python3 plugin/tests/run.py test_guard`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test: the refusal text names the split
2. [x] hint when _reads_pipe_as_data fails only on the other commands
## Resume here
## Docs impact
none: refusal text only; no README, MASTER.md or docs/ file changed
## Verification evidence
- (step 1) `nice -n 19 python3 plugin/tests/run.py test_guard` → exit 0 · Ran 376 tests in 24.2s (104 jobs, 16 at a time; slowest: Mutation 19s, GuardAgainstBash 11s, Latency 8s) / OK [ran] [tree 45147b071339] [world 2f1906870a] (2026-11-07T17:05:06Z)
- (audit self) `Read the diff of plugin/lib/fmguard.py (_reads_pipe_as_data ignore_writes, check_bash pipe-shell branch) and test_guard.py against the brief: the refusal text gains a split hint only when the same proof passes with the writers set aside; the found.append(pipe-shell) is unconditional as before so the decision is unchanged; edge: exec(stdin), bare python3 and a writer before an exec(stdin) pipe all stay blocked without the hint (asserted in the new test); operator: the message says what to do; maintainer: one keyword argument, commented with the task id` → no issues [tree 281b9f00f686] (2026-11-08T04:22:37Z)
- (audit adversary) `The diff touches the guard (plugin/lib/fmguard.py): checked that ignore_writes=True only skips the _writes_nothing check on the other commands, every other safety check in _reads_pipe_as_data (proved -c CODE, no stdin-as-code, loose env assignments, paren balance) still runs; the second call has no side effects and its result only picks the message text; the advice (run the pipeline as its own command) leads to a command the guard allows on its merits, and a writer that could plant a module is still refused when chained` → no issues [tree 281b9f00f686] (2026-11-08T04:22:38Z)
- `python3 plugin/tests/run.py test_guard` → ✗ exit 1 · Ran 395 tests in 330.0s (106 jobs, 16 at a time; slowest: Mutation 21s, GuardAgainstBash 11s, Latency 7s) / FAILED (11 classes: test_guard_exec_vectors.Review, test_guard.KnownVars, test_guard.Scratch (start tree + this task's tests) [ran] [tree 2e10ced241f2] [world 3c28630d6b] (2026-11-08T15:51:56Z)
- `python3 plugin/tests/run.py test_guard` → exit 0 · Ran 95 tests in 422.7s (24 jobs, 16 at a time; slowest: GuardAgainstBash 152s, Mutation 88s, Oracle 39s; cpu 49.7 s); 302 more green in the cache / OK [ran] [tree 2e10ced241f2] [world 3c28630d6b] (2026-11-08T15:51:56Z)
- `python3 plugin/tests/run.py test_guard` → ✗ exit 1 · Ran 395 tests in 70.9s (106 jobs, 16 at a time; slowest: Mutation 27s, GuardAgainstBash 20s, Latency 11s) / FAILED (11 classes: test_guard_exec_vectors.Review, test_guard.KnownVars, test_guard.Scratch (start tree + this task's tests) [ran] [tree 5c36e2e359fd] [world 3c28630d6b] (2026-11-08T17:57:26Z)
- `python3 plugin/tests/run.py test_guard` → exit 0 · Ran 62 tests in 22.3s (16 jobs, 16 at a time; slowest: Mutation 16s, Oracle 6s, Hook 3s; cpu 26.9 s); 392 more green in the cache / OK [ran] [tree 5c36e2e359fd] [world 3c28630d6b] (2026-11-08T17:57:26Z)
- (ac 1) `python3 plugin/tests/run.py test_guard` → exit 0 · Ran 74 tests in 13.6s (32 jobs, 16 at a time; slowest: Mutation 10s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 3s, GuardAgainstBash.test_every_form_that_runs_a_dangerous_ [ran] [tree 1c5059154abf] [world 3c28630d6b] (2026-11-08T20:31:53Z)
- (step 2) `python3 plugin/tests/run.py test_guard` → exit 0 · Ran 74 tests in 13.6s (32 jobs, 16 at a time; slowest: Mutation 10s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 3s, GuardAgainstBash.test_every_form_that_runs_a_dangerous_ [ran] [tree 1c5059154abf] [world 3c28630d6b] (2026-11-08T20:31:53Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree 1c5059154abf] [world 3c28630d6b] (2026-11-08T20:31:53Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7e620bb2e)` → as recorded before the merge, after lane tip 7e620bb2e [tree 1c5059154abf] (2026-11-08T20:31:53Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7e620bb2e)` → as recorded before the merge, after lane tip 7e620bb2e [tree 1c5059154abf] (2026-11-08T20:31:53Z)
## Log
- 2026-11-07T17:03:38Z created
- 2026-11-07T17:04:00Z focused
- 2026-11-07T17:04:00Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-07T17:04:10Z set approved=True
- 2026-11-07T17:22:04Z merged worktree-agent-abf48b9a0f4f281f2 in merge train
- 2026-11-07T17:53:17Z not reverted: test_board_verbs.BoardVerbs already fail on 86fc5dcd0's first parent
- 2026-11-08T17:59:02Z close-prep: red-green proof recorded via test_guard
- 2026-11-08T20:32:00Z done
- 2026-11-08T20:32:10Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-abf48b9a0f4f281f2
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-0369 [FIX M, done, 2 steps] Guard: pin the pipe proof's strictness (premise of a self-improvement finding was false) — lesson: Before widening a guard from a friction …
- T-0414 [FIX M, done, 3 steps] Guard: a data-reading python -c is judged by what runs before it — lesson: A parser that drops quoting can't be trusted about structure the…
- T-2779 [CLEAN M, done, 5 steps] Hook notes and library messages say Sampo (T-2742 step 5a): every user-visible 'Foreman' string in plugin/lib/sampo/*.py, plugin/hooks/co…
- decision 2026-10-30: [cites: user steer 2026-10-29: push to main without asking] Push grant (the user's own words, after gen-0): "feel free to push to main at any time w…
## Close fields
CHANGELOG: when the guard refuses a curl piped into python3 -c only because other commands on the same line write files, the message now tells you to run that pipeline as its own command instead of leaving you to ask for a pipe-shell grant (T-3673)
TITLE: Ward: pipe-shell refusal names the split when writers are the cause (T-3673)
LESSON: When a guard refusal has a cheap fix the user controls, have the check say which part of the line caused it, but never let the hint path change the decision.
NUMBERS: none: a message-only change, not measured
DOCS: none: refusal text only; no README, MASTER.md or docs/ file changed
## Measurements
none: a message-only change, not measured
## Lessons
- When a guard refusal has a cheap fix the user controls, have the check say which part of the line caused it, but never let the hint path change the decision.
## Files touched
- plugin/lib/fmguard.py
- plugin/tests/test_guard.py
