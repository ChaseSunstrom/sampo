---
id: T-5929
type: FEATURE
tier: L
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-22T18:32:00Z
updated: 2026-11-26T01:51:36Z
asked: derived
carried_from: T-5680
carried_line: the request's clause 't-5497 only warns today': there is no warning in the tree (t-5497 is still planned, hooks.py has no workflow or agent type check), so nothing is replaced; t-5497's own agent/task warning stays its work and is not built here. no agent/task-tool check (t-5497 warns on those, t-5681 adds sampo:fm-fixer and fm-resolver types: if t-5497 lands first this reuses its type table, else it defines the table in budget.py for t-5497 to reuse). no change to the shipped plugin/workflows/ideas.js and review.js beyond what the new check needs to pass (review.js:68 names agenttype 'general-purpose' with effort low and no maxturns: retype it to sampo:fm-scout). no new module (a new lib module trips the repo-shape classes). no per-stage maxturns in scripts: the workflow api has none.
batched_in: T-6821
---
# Left out of T-5680: The request's clause 'T-5497 only warns today': there is no warning…
## Raw request
> Left out of T-5680 (Workflow stages typed and capped: refuse a Workflow agent() stage with no agentType and…): The request's clause 'T-5497 only warns today': there is no warning in the tree (T-5497 is still planned, hooks.py has no Workflow or Agent type check), so nothing is replaced; T-5497's own Agent/Task warning stays its work and is not built here. No Agent/Task-tool check (T-5497 warns on those, T-5681 adds sampo:fm-fixer and fm-resolver types: if T-5497 lands first this reuses its type table, else it defines the table in budget.py for T-5497 to reuse). No change to the shipped plugin/workflows/ideas.js and review.js beyond what the new check needs to pass (review.js:68 names agentType 'general-purpose' with effort low and no maxTurns: retype it to sampo:fm-scout). No new module (a new lib module trips the repo-shape classes). No per-stage maxTurns in scripts: the Workflow API has none.
> 
> The request asked for this: "T-5497 only warns today"
> The plan put it under Non-goals, so T-5680 closed without it. Build it, or drop it on purpose.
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
- 2026-11-22T18:32:00Z created
- 2026-11-26T01:51:36Z batched into T-6821
## Follow-ups captured
