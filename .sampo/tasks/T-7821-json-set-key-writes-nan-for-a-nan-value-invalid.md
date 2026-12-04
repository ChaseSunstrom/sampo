---
id: T-7821
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T02:33:42Z
updated: 2026-11-29T02:33:42Z
asked: derived
inferred_deps: [T-3157]
inferred_why: T-3157: named in its request
---
# Json-set-key writes NaN for a NaN value (invalid JSON; its checker re-parses leniently)…
## Raw request
> json-set-key writes NaN for a NaN value (invalid JSON; its checker re-parses leniently) and reflows tab-indented JSON to two spaces: parse strictly and keep the file's indent (from T-3157's audit)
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
- 2026-11-29T02:33:42Z created
## Follow-ups captured
