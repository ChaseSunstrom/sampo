---
id: T-9367
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/callcards.py]
depends_on: []
source: discovered
created: 2026-12-01T10:01:56Z
updated: 2026-12-01T10:01:56Z
asked: derived
inferred_deps: [T-6817]
inferred_why: T-6817: named in its request
---
# PERF: task new builds the whole card deck in-process on every call (cli.py cards note…
## Raw request
> PERF: task new builds the whole card deck in-process on every call (cli.py cards note via callcards.plan_gap); cache the ranked deck by card-folder stats (T-6817 review)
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
- 2026-12-01T10:01:56Z created
## Follow-ups captured
