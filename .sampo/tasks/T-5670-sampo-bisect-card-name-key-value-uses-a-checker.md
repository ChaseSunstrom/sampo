---
id: T-5670
type: FEATURE
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/cli.py]
depends_on: []
source: user
created: 2026-11-22T06:08:46Z
updated: 2026-11-26T01:51:19Z
batched_in: T-6791
---
# `sampo bisect --card NAME key=value...` uses a checker card as the pass or fail predicate
## Raw request
> FEATURE: `sampo bisect --card NAME key=value...` uses a checker card as the pass or fail predicate @plugin/lib/sampo/cli.py
> CONTEXT: (C45, saving 3) bisect takes --run CMD only (cli.py:7294, first_bad :7175, bisecthunk.py:1); red trunk is already bisected and the culprit's task named (cli.py:7143-7171, nightly sentinel --bisect, train.py:1407); history is read by sampo why (map.py:1058). Cards cannot read .git (callcards.py:69), so only the predicate is missing. Tier hint: S.
> DONE-WHEN: a card predicate finds the same first bad commit as the equivalent --run command in a scratch repo :: python3 plugin/tests/run.py test_bisect_hunks -k card_predicate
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
- 2026-11-26T01:51:19Z batched into T-6791
## Follow-ups captured
