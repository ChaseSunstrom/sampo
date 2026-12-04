---
id: T-7107
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/budget.py, plugin/lib/sampo/hooks.py, plugin/tests/test_budget.py, plugin/tests/test_hooks.py]
depends_on: []
source: followup
created: 2026-11-27T03:37:19Z
updated: 2026-11-29T23:27:15Z
asked: derived
planned_by: run-plan
plan_verify: [python3 -m pytest -q plugin/tests/test_budget.py, python3 -m pytest -q plugin/tests/test_hooks.py]
batched_in: T-8387
---
# Remove the 5-hour usage window from Claude Code paths (T-3848): budget.py (WINDOWS five_hour; subagent_pause; the 90% cap halving and 5-hour note), hooks.py (subagent pause on the 5-hour window; lean note ~9285), watch.py (five_hour read ~191-194), board.py (~601 window display), cost.py (~928), louhi.py (~3755 fake five_hour snapshot). Gate other providers' 5-hour logic off CC, don't delete it. Leave weekly caps, token and USD budgets alone. Update tests and docs.
## Raw request
> Remove the 5-hour usage window from Claude Code paths (T-3848): budget.py (WINDOWS five_hour; subagent_pause; the 90% cap halving and 5-hour note), hooks.py (subagent pause on the 5-hour window; lean note ~9285), watch.py (five_hour read ~191-194), board.py (~601 window display), cost.py (~928), louhi.py (~3755 fake five_hour snapshot). Gate other providers' 5-hour logic off CC, don't delete it. Leave weekly caps, token and USD budgets alone. Update tests and docs.
## Interpretation
Reading 1: remove the five_hour window from every Claude Code path listed in the brief, and gate the other providers' five_hour logic off for Claude Code instead of deleting it. Reading 2: delete the five_hour window from all providers. Reading 1 holds, because the brief says to gate other providers off Claude Code and not to delete their logic, and to leave weekly, token and USD budgets alone.
## Assumptions (confidence)
## Acceptance criteria
- [ ] no CC path reads or enforces a five_hour window — verify with `python3 plugin/tests/run.py test_budget`
## Non-goals
## Approach (options → choice → why)
1. use what exists: wrap the existing five_hour branches in budget.py, hooks.py, watch.py, board.py, cost.py and louhi.py in a Claude Code check. fails if: a reader bypasses the check, for example the louhi fake snapshot is still populated, or test_budget still asserts the window. 2. do less: remove only the WINDOWS five_hour entry in budget.py and leave the other modules alone. likely outcome: hooks, watch and board still read five_hour on Claude Code, so the criterion fails. 3. central switch: drop the five_hour key from WINDOWS for Claude Code in one place and let consumers handle a missing window. fails if: consumers assume the key exists and raise KeyError. Choice 1 (70%): a check at each call site is traceable against the brief's list and keeps other providers intact; option 3 is cleaner but risks crashes in consumers I have not read.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write a failing test in test_budget that asserts no Claude Code path reads a five_hour window  <- CURRENT
2. [ ] Gate the five_hour branches in budget.py off for Claude Code: WINDOWS, subagent_pause, the 90% cap halving and the note
3. [ ] Gate the five_hour reads in hooks.py, watch.py, board.py, cost.py and louhi.py off for Claude Code
4. [ ] Update the tests and docs to match, leaving weekly, token and USD budgets unchanged
5. [ ] Run python3 plugin/tests/run.py test_budget and confirm it passes
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-27T03:37:19Z created
- 2026-11-27T14:13:43Z planning pass: wrote interpretation, approach, steps from one model call
- 2026-11-27T14:13:51Z planning pass: scope plugin/lib/sampo/budget.py, plugin/lib/sampo/hooks.py, plugin/tests/test_budget.py, plugin/tests/test_hooks.py
- 2026-11-29T23:27:15Z batched into T-8387
## Follow-ups captured
