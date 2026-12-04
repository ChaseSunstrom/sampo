---
id: T-6289
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: foresight
created: 2026-11-25T06:00:10Z
updated: 2026-11-26T01:51:23Z
asked: derived
trigger: foresight-date
trigger_key: de650eef8d4086de
batched_in: T-6798
---
# Breakage ahead: plugin/tests/test_site.py:478 holds the date 2026-12-07, which passes in…
## Raw request
> Breakage ahead: plugin/tests/test_site.py:478 holds the date 2026-12-07, which passes in 12 days
> foresight-date plugin/tests/test_site.py:478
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
- 2026-11-25T06:00:10Z created
- 2026-11-26T01:51:23Z batched into T-6798
## Follow-ups captured
