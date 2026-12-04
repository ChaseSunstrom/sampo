---
id: T-7736
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-28T18:37:02Z
updated: 2026-11-29T23:27:08Z
asked: derived
inferred_deps: [T-5379, T-7678]
inferred_why: T-5379: named in its request; T-7678: named in its request
batched_in: T-8381
---
# Guard: a planted .pyc in a lane's plugin/lib __pycache__ passes _same_runner, so a lane…
## Raw request
> guard: a planted .pyc in a lane's plugin/lib __pycache__ passes _same_runner, so a lane can run altered bytecode as the trusted runner (reopens T-5379; T-7678 review LOW at :1056)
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
- 2026-11-28T18:37:02Z created
- 2026-11-29T23:27:08Z batched into T-8381
## Follow-ups captured
