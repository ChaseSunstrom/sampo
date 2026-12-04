---
id: T-4064
type: FEATURE
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-09T10:02:00Z
updated: 2026-11-09T10:02:26Z
---
# Catch it earlier (T-4060): test_gatemap's base was always a fresh local main; nothing…
## Raw request
> T-4060 (FIX: sampo gatemap plugin/lib/sampo/core.py tells an edit to an existing module to 'add…) wasn't caught before it shipped: test_gatemap's base was always a fresh local main; nothing modelled a clone whose main stays put while ship pushes the work branch; the new test does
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
- 2026-11-09T10:02:00Z created
- 2026-11-09T10:02:26Z dropped: duplicate: T-4060's catch landed with it (test_gatemap's stale-main test)
## Follow-ups captured
