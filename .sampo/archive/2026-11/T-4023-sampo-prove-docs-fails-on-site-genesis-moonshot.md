---
id: T-4023
type: CLEAN
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-09T02:05:53Z
updated: 2026-11-09T03:34:14Z
---
# Sampo prove --docs fails on site/genesis/moonshot.md: it documents a 'sampo demo'…
## Raw request
> sampo prove --docs fails on site/genesis/moonshot.md: it documents a 'sampo demo' subcommand that isn't proven (no such verb, or it needs --yes-run); fix the doc or prove it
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
- 2026-11-09T02:05:53Z created
- 2026-11-09T03:34:14Z dropped: premise no longer holds: sampo prove --docs site/genesis/moonshot.md exits 0 with 0 failed (2 proven, 69 unproven); the moonshot catalogue names proposed verbs on purpose, unproven is not a failure, and sampo demo --help exists
## Follow-ups captured
