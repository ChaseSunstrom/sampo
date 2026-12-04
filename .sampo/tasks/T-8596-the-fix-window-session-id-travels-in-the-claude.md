---
id: T-8596
type: SECURITY
tier: M
status: captured
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-30T05:32:06Z
updated: 2026-11-30T05:32:06Z
asked: derived
inferred_deps: [T-8319]
inferred_why: T-8319: named in its request
---
# The fix-window session id travels in the claude argv (lanepilot.py:1000, serve.py:1604,…
## Raw request
> SECURITY: the fix-window session id travels in the claude argv (lanepilot.py:1000, serve.py:1604, bench.py:608), readable from /proc by any same-uid process; hand it over through a 0600 file or stdin and key the digest with a state-dir secret (found by T-8319 review)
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
- 2026-11-30T05:32:06Z created
## Follow-ups captured
