---
id: T-6288
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: foresight
created: 2026-11-25T06:00:09Z
updated: 2026-11-26T01:51:23Z
asked: derived
trigger: foresight-date
trigger_key: 60c69d72aab1dd3e
batched_in: T-6798
---
# Breakage ahead: plugin/tests/test_site.py:475 holds the date 2026-12-09, which passes in…
## Raw request
> Breakage ahead: plugin/tests/test_site.py:475 holds the date 2026-12-09, which passes in 14 days
> foresight-date plugin/tests/test_site.py:475
> Probe: site/build.py compares the clock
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
- 2026-11-25T06:00:09Z created
- 2026-11-26T01:51:23Z batched into T-6798
## Follow-ups captured
