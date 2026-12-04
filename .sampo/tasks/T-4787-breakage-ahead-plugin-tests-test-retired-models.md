---
id: T-4787
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: foresight
created: 2026-11-16T06:00:25Z
updated: 2026-11-29T23:50:01Z
trigger: foresight-date
trigger_key: dac4afcde36153eb
done_in: T-6711
---
# Breakage ahead: plugin/tests/test_retired_models.py:32 holds the date 2026-11-30, which…
## Raw request
> Breakage ahead: plugin/tests/test_retired_models.py:32 holds the date 2026-11-30, which passes in 14 days
> foresight-date plugin/tests/test_retired_models.py:32
> Probe: plugin/tests/helpers.py compares the clock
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
- 2026-11-16T06:00:25Z created
- 2026-11-26T01:50:38Z batched into T-6711
- 2026-11-29T23:50:01Z done in T-6711 (batch)
## Follow-ups captured
