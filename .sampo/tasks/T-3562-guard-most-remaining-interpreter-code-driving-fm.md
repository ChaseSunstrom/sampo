---
id: T-3562
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T00:49:51Z
updated: 2026-11-29T23:24:58Z
inferred_deps: [T-3538]
inferred_why: T-3538: named in its request
batched_in: T-8271
---
# Guard: most remaining interpreter-code-driving-fm refusals after T-3538 come from a…
## Raw request
> guard: most remaining interpreter-code-driving-fm refusals after T-3538 come from a grep/rg pattern such as grep '^from sampo import' elsewhere in the same command (a search pattern is data, not code): treat quoted arguments of read-only search tools as data for this rule (T-3538 builder's replay, scratchpad T-3538/new.txt)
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
- 2026-11-07T00:49:51Z created
- 2026-11-29T23:24:58Z batched into T-8271
## Follow-ups captured
