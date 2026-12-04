---
id: T-4912
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-17T17:45:24Z
updated: 2026-11-17T17:45:24Z
---
# FIX: sampo usage says 'Last 30 day(s)' but reads only state/events.jsonl, which rotation…
## Raw request
> FIX: sampo usage says 'Last 30 day(s)' but reads only state/events.jsonl, which rotation keeps to ~36 h (first event 2026-11-16 05:57 on 11-17): it printed 'skills: none' and 'task show 100' for a month of use. Keep a small per-day rollup (skills, playbooks, commands, named-not-loaded) that survives rotation, read the window from it, and print the window actually covered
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
- 2026-11-17T17:45:24Z created
## Follow-ups captured
