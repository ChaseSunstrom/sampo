---
id: T-5672
type: FEATURE
tier: M
status: captured
priority: normal
scope: [plugin/cards/_lib/cardkit.py, plugin/cards/py-callers]
depends_on: []
source: user
created: 2026-11-22T06:08:46Z
updated: 2026-11-26T01:51:35Z
batched_in: T-6818
---
# Read cards return what they searched (files scanned and a canary name found), so an…
## Raw request
> FEATURE: Read cards return what they searched (files scanned and a canary name found), so an empty answer is accepted in one call @plugin/cards/_lib/cardkit.py @plugin/cards/py-callers
> CONTEXT: (C49, saving 2) py-callers returns only definitions, calls, imports and references (plugin/cards/py-callers/gen.py:7-12), so "no callers" cannot be told from "searched nothing" and the lead re-greps to confirm; repro-first, adversary and pre-mortem exist (hooks.py:3672, core.py:4301 and :4984, second.py:20, modmutate.py:1). Tier hint: S.
> DONE-WHEN: py-callers on a name nothing uses returns the scanned file count and empty lists :: python3 plugin/tests/run.py test_callcards -k read_cards_report_scope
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
- 2026-11-26T01:51:35Z batched into T-6818
## Follow-ups captured
