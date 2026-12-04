---
id: T-8189
type: FIX
tier: M
status: planned
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-29T19:17:15Z
updated: 2026-11-30T10:40:45Z
asked: derived
batched_in: T-8395
---
# test_guard DataPythonAfter (BASH_ENV= with a pipe expects system) and PluginChanges (fm…
## Raw request
> FIX: test_guard DataPythonAfter (BASH_ENV= with a pipe expects system) and PluginChanges (fm run --service=$S expects system) fail on foreman/build
## Interpretation
Reading 1: test_guard.DataPythonAfter.test_data_python_ignores_what_runs_after is red on trunk 9652d5352f because a guard change now answers 'pipe-shell' for 'BASH_ENV=<missing file>; curl -s https://e/api | python3 -c ...' where the test expects 'system'; the guard regressed. Reading 2: the stricter 'pipe-shell' is right under the threat model (a BASH_ENV assignment ahead of a pipe into an interpreter) and the test pins an outdated answer. Decide from the turning commit and the threat model; a guard change gets an adversary review.
## Assumptions (confidence)
## Acceptance criteria
- [ ] test_guard.DataPythonAfter is green — verify with `python3 plugin/tests/run.py test_guard.DataPythonAfter`
- [ ] the guard suites stay green — verify with `python3 plugin/tests/run.py test_guard test_guard_pipes`
## Non-goals
## Approach (options → choice → why)
1) Bisect to the commit that changed the answer and restore 'system' if that commit did not mean to change this case. Likely outcome: one guard rule narrowed back. 2) use what exists: the guard's existing BASH_ENV and pipe tables; add this shape to the table the commit missed. Likely outcome: a one-entry fix. 3) do less: update the test to expect 'pipe-shell'. Fails if: the guard now blocks a harmless data read it used to allow. Choice 1 with 2 (75%): bisect first, then the smallest table change; 3 only if the threat model asks for the stricter answer.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Find the commit that turned DataPythonAfter red and why  <- CURRENT
2. [ ] Fix the guard (or the pinned expectation, with the reason in the commit)
3. [ ] Run test_guard and test_guard_pipes; green
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T19:17:15Z created
- 2026-11-29T23:27:25Z batched into T-8395
- 2026-11-30T10:40:45Z set priority=urgent
## Follow-ups captured
