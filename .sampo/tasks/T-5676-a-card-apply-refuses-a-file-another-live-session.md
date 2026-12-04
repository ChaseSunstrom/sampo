---
id: T-5676
type: FEATURE
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/callcards.py, plugin/lib/sampo/bus.py]
depends_on: []
source: user
created: 2026-11-22T06:08:46Z
updated: 2026-11-26T01:51:35Z
batched_in: T-6819
---
# A card apply refuses a file another live session has leased, naming the holder
## Raw request
> FEATURE: A card apply refuses a file another live session has leased, naming the holder @plugin/lib/sampo/callcards.py @plugin/lib/sampo/bus.py
> CONTEXT: (C63, saving 1) leases exist per function or file (bus.py:1-5, claim_overlaps :504, preclaim :529, conflict :649) but only the PreToolUse hook checks them, for edit tools (hooks.py:3447), so a card write via Bash passes unseen; _apply (callcards.py:810) notes that a lock shared with editors would close its check-to-replace window; the budget is one global ledger with no owner (budget.py:1-8) and load gates are per feature (core.py:1230, train.py:3343). Tier hint: M.
> DONE-WHEN: with a lease held by another session on a card's target file, `sampo card call` returns refused naming the holder and writes nothing :: python3 plugin/tests/run.py test_callcards -k apply_refuses_leased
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
- 2026-11-22T06:08:46Z created
- 2026-11-26T01:51:35Z batched into T-6819
## Follow-ups captured
