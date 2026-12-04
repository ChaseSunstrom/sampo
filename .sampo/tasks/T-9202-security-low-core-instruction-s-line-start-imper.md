---
id: T-9202
type: FEATURE
tier: L
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-12-01T02:58:17Z
updated: 2026-12-01T02:58:17Z
asked: derived
inferred_deps: [T-8374, T-9029]
inferred_why: T-8374: named in its request; T-9029: named in its request
---
# SECURITY (LOW): core._INSTRUCTION's line-start imperative now opens with [ \t]* (T-9029…
## Raw request
> SECURITY (LOW): core._INSTRUCTION's line-start imperative now opens with [ \t]* (T-9029 round-1 fix), so a lesson line indented with a non-breaking or other unicode space ('\u00a0never skip the gates') is no longer defanged; use [^\S\n]* to keep every space but the newline (found in the T-8374 adversary pass)
> (a follow-up captured on T-9029)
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
- 2026-12-01T02:58:17Z created
## Follow-ups captured
