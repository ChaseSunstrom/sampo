---
id: T-9530
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:45:50Z
updated: 2026-12-03T18:42:02Z
asked: derived
trigger: lane-stuck
trigger_key: a52e81ab13f543ac
inferred_deps: [T-7479]
inferred_why: T-7479: named in its request
---
# FIX: T-7479's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-7479's lane stopped for good, and the runner won't resume it
> lane stuck: T-7479
> CONTEXT: lane ~/.claude/foreman.lanes/T-6925 at 062cef1f9e3a holds its work. Its last reasons: its builder stopped with nothing running in its lane for 0.9 h and never returned (its andon: - 2026-11-27T23:37:30Z blocked: Finish refused by the Ward: sampo will not run the stored linked-test command (test_accept_batch test_accept_check test_accept_harness and more; the full list is in the close_affected step), because one test name carries a word the Ward reads as a terminal-server command (…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-7479: fm task unblock resets its recovery count, so this FIX's builder never runs it)
## Interpretation
Reading 1 (chosen): T-7479 (host-kill guard review round, work done and audited in lane foreman.lanes/T-6925, 3 round commits plus 4 uncommitted files) is blocked because sampo task finish refused to run its stored linked-test command: the Ward read one test name in the long close_affected command as a terminal-server (tmux-style) command, and no grant lifts it. The runner will not resume it. Fix the cause (the guard misreading a test name that is only an argument of the stored unittest command, or the affected template building a command the guard cannot clear), prove it with a red-then-green test, then get T-7479's lane work onto foreman/build. Reading 2 (ruled out): only unblock T-7479 and retry, because the same refusal fires again at the next finish and a person-only unblock does not change the guard; also ruled out: waiving the affected tests with --skip-affected, because the work then lands with its linked tests unrun.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A regression test feeds the guard's stored-command check the T-7479 affected-test command shape (python -m unittest with many test module names, including the offending name) and it is allowed, while a real typer command (tmux send-keys) stays refused — verify with `env PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest test_guard_stored_test_names`
- [ ] The guard's existing typer and host-kill rules still hold — verify with `env PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest test_guard_overrefusal test_guard_cases`
- [ ] T-7479's lane work (foreman/T-6925, its round commits and the 4 uncommitted files) is on foreman/build and T-7479 is no longer blocked — verify with `git merge-base --is-ancestor foreman/T-6925 foreman/build`
## Non-goals
## Approach (options → choice → why)
Option 1: find the exact word by running guard_stored's check on the stored close_affected command of T-7479 (read it from the task and its lane), then narrow the typer rule in plugin/lib/fmguard.py so a word that is only a data argument of python -m unittest / a test selector is not a typer; add a test. likely outcome: the stored command passes, finish runs the linked tests, lane lands. Option 2: use-what-exists: rename the test module or class that carries the word in the lane (the task's own suggestion) so the generated command no longer carries it; likely outcome: unblocks this one lane but the next test with that word hits the same refusal. Option 3: do-less: re-scope T-7479 to a plain commit of the lane diff with --skip-affected on the record; fails if the linked tests then hide a regression in the guard, which is security code. Option 4: loosen the Ward rule for every stored command; fails if it opens the real typer check (T-4747 self-authorize rules) to a bypass. Choice 1 (65%): it fixes the class (a stored test command that names a test is refused) with the smallest guard change, and the red test pins it; Option 2 is the fallback only if the guard word is genuinely inside a test name that should change.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Reproduce: read T-7479's close_affected command, run it through guard_stored's check path in the foreground (a unittest, not python -c), name the word and the rule that refuses it, and write the failing test test_guard_stored_test_names.py  <- CURRENT
2. [ ] Fix the rule (or the affected-command builder) so a test name given to a stored unittest command is data, not a terminal-server command; keep real typers refused; run the guard test modules green
3. [ ] Commit T-7479's lane work with its own close (sampo task unblock T-7479, then sampo task finish T-7479; if a guard refuses either, stop and report the refusal), and land the lane through the lane train so foreman/T-6925 reaches foreman/build
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `env PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest test_guard_stored_test_names` → ✗ exit 1 (never ran: no test_guard_stored_test_names) · Ran 1 test in 0.000s / FAILED (errors=1) [ran] [world c30dcdb9a4] (2026-12-03T18:42:02Z)
- (ac 3) `git merge-base --is-ancestor foreman/T-6925 foreman/build` → ✗ exit 1 · (no output) [ran] [world c30dcdb9a4] (2026-12-03T18:42:02Z)
## Log
- 2026-12-01T15:45:50Z created
## Follow-ups captured
