---
id: T-7001
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-26T23:21:58Z
updated: 2026-11-29T23:26:56Z
asked: derived
inferred_deps: [T-6707]
inferred_why: T-6707: named in its request
batched_in: T-8371
---
# Lane brief hands a builder a plan that focus then refuses: T-6707 was briefed (sampo…
## Raw request
> lane brief hands a builder a plan that focus then refuses: T-6707 was briefed (sampo lane brief passed) but the builder's sampo focus refused it for a one-way door on step 5 (missing cold rival read + Undo line), wasting a builder launch. lane brief must run the same plan_gaps focus runs (cli._focus_refusal) and refuse first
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
- 2026-11-26T23:21:58Z created
- 2026-11-29T23:26:56Z batched into T-8371
## Follow-ups captured
