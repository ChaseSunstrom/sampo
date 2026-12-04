---
id: T-5926
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-22T18:30:00Z
updated: 2026-11-30T12:06:55Z
asked: derived
carried_from: T-5605
carried_line: no subagentstart line here: the payload carries no task text, and the repo-fit cards: line at subagentstart is t-5611's (its subagent_card_line test also closes this request's second done-when). no ledger via tag (t-5613), no ranker change (t-5609), no change to agent definitions in plugin/agents.
inferred_deps: [T-5611]
inferred_why: T-5611: named in its request
batched_in: T-6714
review_freed: 2026-11-30T12:06:55Z
---
# Left out of T-5605: No SubagentStart line here: the payload carries no task text, and…
## Raw request
> Left out of T-5605 (Every builder brief and non-builder subagent start names the top 3 fitting calling cards…): No SubagentStart line here: the payload carries no task text, and the repo-fit Cards: line at SubagentStart is T-5611's (its subagent_card_line test also closes this request's second DONE-WHEN). No ledger via tag (T-5613), no ranker change (T-5609), no change to agent definitions in plugin/agents.
> 
> The request asked for this: "DONE-WHEN: the SubagentStart context of a scout or reviewer carries the same line within the 300-character start-line budget :: python3 plugin/tests/run.py test_hooks -k subagent_card_line"
> The plan put it under Non-goals, so T-5605 closed without it. Build it, or drop it on purpose.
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
- 2026-11-22T18:30:00Z created
- 2026-11-26T01:50:39Z batched into T-6714
- 2026-11-27T04:13:36Z blocked: Not built here: its DONE-WHEN test (test_hooks -k subagent_card_line) is the Cards: line T-5611 owns, and T-5611 is not in this batch; the line would add a git ls-files walk (callcards.repo_files) to every scout and reviewer start on the hook path. Needs T-5611 first, with the cache decided there.
- 2026-11-30T12:06:55Z unblocked: blocked review: every task it waited on is closed (T-5611); the reason read as tasks only
## Follow-ups captured
