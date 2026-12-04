Reviewer verdict on T-9628 (before fixes): changes needed.

intent:
- MEDIUM serve.py fit=True sort ignored priority (confirmed). FIXED: key (priority != urgent, tier_rank); test added.
- MEDIUM plan() ignored a muted lane-stuck route (confirmed). FIXED: skip when triggers.row route is muted; test added.
- MEDIUM urgent ranks ahead of user asks. DECISION (costly, in sampo decide, for user review); not changed.
- LOW AC wording: "started" vs asserting only the pick. Not changed: the test asserts the pick and planned status; a lane start is not asserted.

adversary:
- Destructive sinks cleared (kill_group, killpg, unlink of fixed handoff name).
- MEDIUM block --why text reaches an urgent planned task unchanged (plausible). NOT changed: design trade-off (the planner reads raw request text). Flagged in the final report.

edge:
- LOW only LockTimeout caught; UsageError escapes. FIXED: catch cli.UsageError too.
- LOW plan() return value logged even when a racing session planned first. FIXED: report only when changed.
