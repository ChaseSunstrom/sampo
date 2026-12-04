---
id: T-7451
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T19:48:13Z
updated: 2026-11-30T20:38:49Z
asked: derived
inferred_deps: [T-6342]
inferred_why: T-6342: named in its request
done_in: T-8347
---
# test_hooks SessionStart.test_leads_given_a_room_are_cut_to_whole_rows_that_fit_it is red…
## Raw request
> FIX: test_hooks SessionStart.test_leads_given_a_room_are_cut_to_whole_rows_that_fit_it is red on T-6342's own branch (also red at HEAD 5c43f4a5e). Its half-size room gets no lead row: the rules head plus the count line (~365 bytes) fills it. Settle it: a smaller head for a small room (keeping the rules), or the test's expectation changed by decision.
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-27T19:48:13Z created
- 2026-11-29T23:26:26Z batched into T-8347
- 2026-11-30T20:38:49Z done in T-8347 (batch)
## Follow-ups captured
