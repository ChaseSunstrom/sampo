---
id: T-4958
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-18T07:57:30Z
updated: 2026-11-29T23:25:16Z
batched_in: T-8287
---
# callcards.rank scores only the query words some card knows, so one shared common word…
## Raw request
> callcards.rank scores only the query words some card knows, so one shared common word ('fix', 'file', 'bug') lifts a long request over LEXICAL_FLOOR (0.1501 seen for 'bug loop' against pick-function): pick offers a card that doesn't fit and files no miss; weigh the unknown words into the query norm or use the embedding ranker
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
- 2026-11-18T07:57:30Z created
- 2026-11-29T23:25:16Z batched into T-8287
## Follow-ups captured
