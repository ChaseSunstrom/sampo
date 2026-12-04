---
id: T-8842
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T14:12:32Z
updated: 2026-12-03T18:40:16Z
asked: derived
---
# Turns lost to refused_command behind 30 sampo verbs, most check: 839 in a day
## Raw request
> Turns lost to refused_command behind 30 sampo verbs, most check: 839 in a day
## Interpretation
Reading 1 (chosen): the refused_command ledger rows behind check are mostly one avoidable refusal plus test pollution, so fix the cause. The ambient runner (ambient.after_edit) starts `fm check ambient run` with cwd in the lane, and _cmd_check refuses every `ambient` call that has words when p.lane is set, so the detached run is refused every time (910 of the last 4000 refused_command rows say 'sampo check ambient: project config is the main session's to change, not a lane's'), ambient tests never run in lanes, and the read-only `ambient edits` is refused too. Also tests/test_docs.py parse() runs cli.build_parser().parse_args on a made-up flag in-process without silent_refusals(), so every test run writes a real refused_command row into the live ledger (358 rows 'unrecognized arguments: --made-up-flag'). Reading 2 (ruled out): lower the count by changing the ledger's grouping or the cost --turns report; it hides the cause and the lead loses nothing it could use. Reading 3 (ruled out): chase the 30-verb long tail (lane accept, task subverbs) in this task; each is a distinct true refusal with its own Next line, so they are separate captures.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a lane may run the read-only `sampo check ambient edits` and the detached `sampo check ambient run`, while `ambient on` and `ambient off` stay refused there — verify with `python3 plugin/tests/run.py test_cli -k lane_runs_ambient`
- [ ] parsing a made-up flag in test_docs writes no refused_command row into the real ledger — verify with `python3 plugin/tests/run.py test_docs -k made_up_flag_logs_nothing`
- [ ] the existing lane config guard still refuses every other change from a lane — verify with `python3 plugin/tests/run.py test_cli -k lane_cannot_change_project_gates`
## Non-goals
## Approach (options → choice → why)
Option 1: in _cmd_check allow `ambient run` and `ambient edits` in a lane (only on/off, add, rm, paths, onwrite, affected-with-words stay refused), and wrap test_docs parse() in cli.silent_refusals(); likely outcome: the top bucket stops being written, lane ambient runs start working, tests stop polluting the ledger. Option 2: use-what-exists: reuse silent_refusals (T-8320) for the test and the existing p.lane gate shape, changing only the condition list, no new mechanism; this is Option 1's code path; likely outcome: same result as Option 1 with no new code. Option 3: do-less: only silence the test pollution; fails if: the 910 real lane refusals remain and the ambient run never works in lanes. Option 4: have ambient.after_edit stop launching the run inside lanes; fails if: it removes ambient verification from lanes (the intended T-0705 behaviour) and hides the bug instead of fixing it. Choice 1 (80%): smallest change that removes the real cause and the pollution, with a test red first for each.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write the failing tests first: test_cli Checks.test_lane_runs_ambient_edits_and_run_but_not_on_off (worktree, as test_lane_cannot_change_project_gates) and test_docs test_made_up_flag_logs_nothing (count refused_command rows in the ledger before and after parse)  <- CURRENT
2. [ ] In plugin/lib/sampo/cli.py _cmd_check narrow the lane refusal so ambient with words ['run'] or ['edits'] passes; keep on/off refused; update the PolicyError text only if it names ambient
3. [ ] In plugin/tests/test_docs.py parse() wrap parse_args in cli.silent_refusals(); run test_cli, test_docs, test_ambient and test_cost -k turn_waste in the foreground and read the result
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_cli -k lane_runs_ambient` → ✗ exit 1 · run.py: no test matches test_cli with -k lane_runs_ambient [ran] [world c30dcdb9a4] (2026-12-03T18:40:16Z)
- (ac 2) `python3 plugin/tests/run.py test_docs -k made_up_flag_logs_nothing` → ✗ exit 1 · run.py: no test matches test_docs with -k made_up_flag_logs_nothing [ran] [world c30dcdb9a4] (2026-12-03T18:40:16Z)
## Log
- 2026-11-30T14:12:32Z created
## Follow-ups captured
