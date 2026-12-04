**Verdict: approve with nits.** The T-7581 hunk is sound by reading. Nothing was run: this review has no shell, so the two acceptance commands are unverified.

## lens: intent: changes needed
- LOW — plugin/tests/test_smith_budget.py:36 — T-7583 (test_code_loop_break ForcedEdit) is in this batch but no hunk touches its test or code. Reading suggests it is already met: the forced turn keeps only edit/write/done (plugin/lib/sampo/smith.py:4561), and the test accepts card on turn 1 (plugin/tests/test_code_loop_break.py:145). Nothing here shows it passes. — fix: run `python3 plugin/tests/run.py test_code_loop_break -k ForcedEdit` and record the result, or split T-7583 out of this task — confidence: medium — siblings: none found (grepped ForcedEdit in plugin/tests)

## lens: adversary: ok
Test-only diff. No product code, subprocess, path, or destructive sink changes. Fixture change cannot weaken production: smith.py:1489 counts content chars, and the fixture reports a larger full-body count, so it never trips the guard.

## Acceptance criteria
- T-7581 (`test_smith_budget -k Looking`): not verifiable (not run). By reading, the new test should fail without the fixture change: once the prompt passes the 2000-token floor (smith.py:1490), the fake's default `in` of 5 trips the truncation error. With the change, the fake reports len(body)//4, which is at least the guard's count.
- T-7583 (`test_code_loop_break -k ForcedEdit`): no evidence in this change; see finding above.

## Implicit decisions
- Fix lives in the test fixture, not in smith.py's truncation check.
- Override applies to every Budget subclass; other Fake users keep the 5-token default.
- Reported tokens are len(json of the whole request)//4, not the guard's content-only count.
- Truncation is asserted by string match on "truncated" in output.

## Not checked
- Nothing run: no test execution, no git commands.
- The T-7583 ForcedEdit suite beyond the forced-turn filter.
- Other commits on the branch (the diff file covers only this lane's test file).
- Byte-level comparison of the lane copy and the main checkout copy.

**Noticed:**
- test_smith_budget.py:43-46 — `read_whole` also sets `in` for judge and aside replies from the previous run body (`f.seen[-1]`). Harmless today.
- The start-of-session git status shows plugin/tests/test_smith_budget.py modified unstaged on foreman/T-8429 in the main checkout. Confirm it matches the lane copy before landing.
- Lane log shows T-8484 and T-8258 merges that the one-file diff does not cover. Confirm they are not part of this lane's land.
