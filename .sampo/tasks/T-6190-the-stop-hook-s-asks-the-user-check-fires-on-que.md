---
id: T-6190
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T05:21:09Z
updated: 2026-11-30T02:25:07Z
asked: derived
done_in: T-6685
---
# The Stop hook's asks-the-user check fires on question marks inside a quoted or listed description (lens names glossed as 'does it do what the task asked?'), costing a turn and a repeated reply
## Raw request
> The Stop hook's asks-the-user check fires on question marks inside a quoted or listed description (lens names glossed as 'does it do what the task asked?'), costing a turn and a repeated reply
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a reply whose only question marks sit inside list items that gloss a term, quotes or code is not flagged; a closing sentence that asks the user still is — verify with `python3 plugin/tests/run.py test_hooks -k AsksUserGloss`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first: AsksUserGloss red on trunk; the Stop hook's ask detector reads only the reply's own sentences outside list glosses, quotes and code  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-23T05:21:09Z created
- 2026-11-26T01:50:25Z batched into T-6685
- 2026-11-30T02:25:07Z done in T-6685 (batch)
## Follow-ups captured
