---
id: T-8555
type: FIX
tier: M
status: planned
priority: urgent
scope: [plugin/lib/sampo/lanepilot.py]
depends_on: []
source: user
created: 2026-11-30T03:55:34Z
updated: 2026-11-30T19:45:14Z
asked: verbatim
plan_verify: [python3 plugin/tests/run.py test_lanepilot_trigger -k BriefInLane, python3 -m unittest plugin.tests.test_lanepilot_trigger]
batched_in: T-9032
---
# The lane pilot's fix round runs the lane's own tests: today fix_argv gives it only Read,…
## Raw request
## Interpretation
Reading 1: give the fix round a shell so it can run the lane's tests and checks before it returns. Reading 2: run the tests for it in the pilot and paste the output: ruled out because the round cannot iterate on a red result.
## Assumptions (confidence)
## Acceptance criteria
- [ ] fix_argv grants only the allowlisted check, test and git diff/status commands in dontAsk mode with --add-dir on the lane, and a command outside the allowlist or a path outside the lane is refused — verify with `python3 plugin/tests/run.py test_lanepilot_fix -k FixShell`
- [ ] the fix prompt names the tests to run and asks the answer to quote their result — verify with `python3 plugin/tests/run.py test_lanepilot_fix -k FixPromptTests`
- [ ] the pilot tests stay green — verify with `python3 plugin/tests/run.py test_lanepilot_fix test_lanepilot test_pilotsig`
- [ ] never bare Bash, and never bounded by the guard hook alone: the fix argv's allowlist is enforced by the harness in dontAsk mode with no hook needed — verify with `python3 plugin/tests/run.py test_lanepilot_fix -k FixShell`
- [ ] works for any repo's test command, not only foreman's: a fixture repo in another language gets its adapter's test command allowlisted — verify with `python3 plugin/tests/run.py test_lanepilot_fix -k FixShellAnyRepo`
- [ ] an adversary review before it lands: an adversary lens audit is recorded on the lane tip and the gates accept the close — verify with `sampo gates T-8555`
- [ ] the share of fix rounds followed by another changes request (88% since 2026-11-22) is reported before and after by the fix-round ledger summary — verify with `python3 plugin/tests/run.py test_lanepilot_fix -k RepeatRate`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing FixShell and FixPromptTests tests, then add the allowlisted check/test verb and its argv entries to fix_argv, confined like pilotsig._headless  <- CURRENT
2. [ ] adversary review of the allowlist (command injection through task ids, paths outside the lane, env leaks) and a ledger probe of the repeat rate before and after
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-30T03:55:34Z created
- 2026-11-30T05:24:35Z planning pass: scope plugin/lib/sampo/lanepilot.py
- 2026-11-30T19:45:14Z batched into T-9032
## Follow-ups captured
