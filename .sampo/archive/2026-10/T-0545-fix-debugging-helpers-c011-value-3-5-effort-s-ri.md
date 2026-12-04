---
id: T-0545
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: user
created: 2026-10-09T14:30:18Z
updated: 2026-10-09T14:30:40Z
dropped_as: mistake
---
# FIX debugging helpers (C011, value 3/5, effort S, risk low)
## Raw request
> FEATURE: FIX debugging helpers (C011, value 3/5, effort S, risk low)
>   first version: fm check --repeat N to run a failing gate N times and report pass rate for intermittent bugs; suspect-line ranking later.
>   what it is: Help fix bugs with ranked suspect lines, hypothesis ledgers, runtime traces, statistical and deterministic reproduction of flaky bugs.
>   from the Foreman brainstorm 2026-10-09 (research brainstorm-foreman-20261009, 7 ideas; checklist https://claude.ai/artifact/8BJe58veAsKApSjgC3muSW)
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
- 2026-10-09T14:30:18Z created
- 2026-10-09T14:30:40Z dropped: duplicate: the intake block ran twice by mistake; the first batch (T-0433..T-0502) carries these
## Follow-ups captured
