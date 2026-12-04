---
id: T-10465
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T16:59:12Z
updated: 2026-12-03T16:59:13Z
asked: derived
---
# A routine step can run a chain card, and one routine chains doctor, builder, check, accept
## Raw request
> A routine step can run a chain card, and one routine chains doctor, builder, check, accept
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] A routine with a card step runs a two-step chain card and stops at the first failing step, naming it — verify with `python3 plugin/tests/run.py test_macros -k RoutineChainCard`
- [ ] The new routine's chain steps (doctor, builder, check, accept) each write a ledger event and run through the guard — verify with `python3 plugin/tests/run.py test_macros -k RoutineLedger`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Red tests first in plugin/tests/test_macros.py: RoutineChainCard (two-step chain, second fails, the refusal names it) and RoutineLedger (each step writes a ledger event)  <- CURRENT
2. [ ] macros.py: let a step be {card, inputs}; _check validates it, run_text runs it through callcards.call and prints the chain's failing step line; keep 1-3 steps and 5 lines
3. [ ] Add the chain card and its routine under plugin/cards and plugin/macros: one owner chosen against the Workflow scripts, each step guarded and ledger-writing; run the gates
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T16:59:12Z created
## Follow-ups captured
