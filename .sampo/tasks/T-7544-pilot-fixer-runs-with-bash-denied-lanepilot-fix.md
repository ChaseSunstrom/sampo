---
id: T-7544
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-28T01:25:28Z
updated: 2026-11-30T06:05:18Z
asked: derived
batched_in: T-8427
---
# Pilot fixer runs with Bash denied (lanepilot.fix_rules), so it edits blind and can…
## Raw request
> Pilot fixer runs with Bash denied (lanepilot.fix_rules), so it edits blind and can answer an intent finding by rewording: on T-6495 the review found the child verb unused, the fixer changed only the docstring to call it advice, and the low-effort re-review accepted. Give the fixer a confined test runner (the lane's own test command only), and make a re-review fail an intent finding answered by comments or docs alone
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
- 2026-11-28T01:25:28Z created
- 2026-11-29T23:28:02Z batched into T-8427
- 2026-11-30T06:05:18Z data: 913 of 941 fix rounds ran no test (FIX_TOOLS at lanepilot.py:839 has no shell) (mine 2026-11-30)
## Follow-ups captured
