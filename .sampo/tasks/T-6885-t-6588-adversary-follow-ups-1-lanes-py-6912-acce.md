---
id: T-6885
type: SECURITY
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-26T03:24:03Z
updated: 2026-11-26T03:24:03Z
asked: derived
---
# T-6588 adversary follow-ups: (1) lanes.py:6912 accepted_tip/reviewed_tip shortcut…
## Raw request
> T-6588 adversary follow-ups: (1) lanes.py:6912 accepted_tip/reviewed_tip shortcut returns before _pilot_says_changes (6921), so a pilot changes request at an accepted tip no longer holds the land: check it first; (2) auditrun.py:584 and :218 take the reviewer's leading severity token, a steered reviewer line 'MEDIUM ... HIGH' is deferred: defer only when the worst severity on the line is MEDIUM/LOW; (3) _defer_rest files the follow-up before the tip recheck (lanepilot 2096), orphan on a moved tip; (4) refuse sampo task finding from lane callers (cli.py:943); (5) _settle_plan docstring says adversary never MEDIUM, deferrable allows it off sensitive lanes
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
- 2026-11-26T03:24:03Z created
## Follow-ups captured
