---
id: T-10384
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T13:41:16Z
updated: 2026-12-03T18:01:32Z
asked: derived
done_in: T-8705
---
# The long-running land leaves its fire-and-forget children unreaped: land 2209130 holds 6…
## Raw request
> The long-running land leaves its fire-and-forget children unreaped: land 2209130 holds 6 defunct python3 children (oldest 2 h 8 min) from Popen calls never waited on (lanes.py:5333 classify, :6978 rival, :9576 verify; train.py:4066, :4162 ship). Reap them, e.g. a SIGCHLD-safe reaper or proc.wait in a daemon thread, so a land that lives for hours keeps no zombies. Done when a test starts a land-style fire-and-forget child, lets it exit, and finds no defunct child of the parent :: python3 plugin/tests/run.py test_lanes
> (a follow-up captured on T-4349)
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
- 2026-12-03T13:41:16Z created
- 2026-12-03T18:01:32Z done in T-8705: done on trunk: core.reap_later (core.py:2311) wraps each fire-and-forget Popen (lanes.py:5774, 7730, 10430; train.py:4205, 5000, 5015, 7130); test_lanes.py:13676
## Follow-ups captured
