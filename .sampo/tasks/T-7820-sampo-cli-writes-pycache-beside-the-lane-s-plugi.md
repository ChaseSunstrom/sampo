---
id: T-7820
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T02:31:02Z
updated: 2026-11-29T23:27:08Z
asked: derived
batched_in: T-8381
---
# Sampo CLI writes __pycache__ beside the lane's plugin (sampo gates and sampo evidence…
## Raw request
> sampo CLI writes __pycache__ beside the lane's plugin (sampo gates and sampo evidence import plugin/lib in-process): the T-5379 guard then judges the tree as no runner and blocks direct runs of the test runner; the CLI should not write bytecode into the tree it runs (sys.dont_write_bytecode or PYTHONDONTWRITEBYTECODE)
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
- 2026-11-29T02:31:02Z created
- 2026-11-29T23:27:08Z batched into T-8381
## Follow-ups captured
