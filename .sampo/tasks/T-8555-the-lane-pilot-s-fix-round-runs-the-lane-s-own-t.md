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
> FIX!: the lane pilot's fix round runs the lane's own tests: today fix_argv gives it only Read, Grep, Glob, Edit and Write (lanepilot.py FIX_TOOLS), so it edits blind and the next review finds the same file wrong again (blocking findings repeated on the same file 1041 times, a new file 562 times). Give the fix session the repo's test and check commands (sampo check --affected, the language adapter's test command, git diff and git status) through a harness-enforced allowlist in dontAsk mode, confined to the lane the way pilotsig._headless confines a headless builder (HEADLESS_ENV, PILOT_LANE_ENV, --add-dir on the lane). Never bare Bash, and never bounded by the guard hook alone (T-6237: the hook fails open on a timeout). Works for any repo's test command, not only foreman's.
> CONTEXT: the user, 2026-11-29: "How can we make it so fix rounds dont need as much, and everything gets one shot more, etc. and how can we have more builders running? Etc." Ledger since 2026-11-22: 558 lanes landed, 59% in one shot; 605 of 691 pilot fix rounds were followed by another changes request (88%); 835 of 930 fix answers said "no shell, nothing run"; 68 lanes that took 3+ review rounds cost USD 185 in review against USD 43 for 380 one-shot lanes; review spend about USD 187 a day.
> MUST: a command outside the allowlist, or a path outside the lane, is refused by the harness, shown by a test; an adversary review before it lands.
> DONE-WHEN: the fix prompt names the tests to run and the fix answer quotes their result; a ledger probe shows the share of fix rounds followed by another changes request before and after (88% today).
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
1) do less: run the tests in the pilot before and after the fix and paste the result into the prompt; likely outcome: the fix sees one red but cannot rerun, the repeat rate barely moves. 2) use what exists: pilotsig._headless already confines a headless builder (HEADLESS_ENV, PILOT_LANE_ENV, --add-dir lane, a Bash allowlist); reuse it for the fix argv with an allowlist of sampo check --affected, the adapter's test command, git diff and git status in dontAsk mode; likely outcome: the fix proves its edit, fails if the allowlist is too wide. 3) bare Bash bounded by the guard hook; fails if the hook times out, it fails open (T-6237). Choice 2 (75%): one harness-enforced allowlist, works for any repo through the language adapter, and the fix can iterate.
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
