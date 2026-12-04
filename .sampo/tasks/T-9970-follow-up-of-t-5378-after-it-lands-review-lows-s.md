---
id: T-9970
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T08:37:41Z
updated: 2026-12-02T08:37:41Z
asked: derived
inferred_deps: [T-5378]
inferred_why: T-5378: named in its request
---
# Follow-up of T-5378 (after it lands), review LOWs: set_panic records by=user for an…
## Raw request
> Follow-up of T-5378 (after it lands), review LOWs: set_panic records by=user for an unstamped pause under a state override (core.py def set_panic ~1916), so a session's own pause reads as the user's; consent_note calls a fresh install a moved state (state_unreal_reason 'does not exist yet'); harness_guard fixtures should refuse a home that resolves to the real state. From the T-5378 adversary review, findings 1-3.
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
- 2026-12-02T08:37:41Z created
## Follow-ups captured
