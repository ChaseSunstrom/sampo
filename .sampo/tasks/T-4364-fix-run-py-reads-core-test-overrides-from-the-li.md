---
id: T-4364
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T18:50:05Z
updated: 2026-11-26T01:50:56Z
batched_in: T-6746
---
# FIX: run.py reads core.TEST_OVERRIDES from the lib's source with a regex and falls back…
## Raw request
> FIX: run.py reads core.TEST_OVERRIDES from the lib's source with a regex and falls back silently when it cannot parse it (T-4289's builder noticed; no test): a reformatted tuple would stop the scrub with no word. Make the fallback loud (a line on stderr and a failing test_run case) or have core write the list where run.py can read it without a parse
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
- 2026-11-11T18:50:05Z created
- 2026-11-26T01:50:56Z batched into T-6746
## Follow-ups captured
