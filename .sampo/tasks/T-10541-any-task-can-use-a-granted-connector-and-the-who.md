---
id: T-10541
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/mcp.py, plugin/lib/sampo/connectors/taskuse.py, plugin/tests/test_connectors_taskuse.py, plugin/tests/test_connectors_flow.py]
depends_on: [T-10531, T-10532, T-10534]
source: user
created: 2026-12-03T19:06:50Z
updated: 2026-12-03T19:06:50Z
asked: derived
parent: T-10492
big_key: c12
big_sig: 2da17911
harness_plan: big
---
# Any task can use a granted connector, and the whole flow works
## Raw request
> Child c12 of T-10492 (Integrations with many services through one connector layer (chat and messaging, email,…): Any task can use a granted connector, and the whole flow works
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10492's Design, the interfaces this child touches:
- What exists and is reused (not rebuilt): plugins.py (find and install Claude Code plugins; stays the way to add a whole plugin), mcp.py (Sampo as a read-only MCP server; the new layer is the client side and adds one guarded tool), serve.py _notify (the one user command for run messages, with its delivery result in meta and the doctor check; kept working, then also routed through connectors), orders.py (standing orders that capture tasks; inbound events end in the same capture call), grants.py and the guard categories (the ask path for outward actions), secrets.py (scan and redaction; connectors reuse it), doors.py (one-way versus two-way steps), ledger (events per call), settings.py (settings page; connector settings are named so it can show them). Sampo has no connector layer of its own today (research-general.md section 3).
## Assumptions (confidence)
## Acceptance criteria
- [ ] a task whose brief has a connectors line can call those connectors through the connector_call tool of sampo mcp and through sampo connect call, a connector not on the line is refused, and a sensitive project serves nothing — verify with `python3 plugin/tests/run.py test_connectors_taskuse`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing tests: tool listed, call allowed for a named connector, refused for another, refused in a sensitive project, the argument caps  <- CURRENT
2. [ ] write taskuse.py (the connectors line of a brief as the task's actor grants) and add the connector_call tool to mcp.py, guarded as the other tools are
3. [ ] run the tests, then write test_connectors_flow.py (the Integration criterion) and run it
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:06:50Z created
## Follow-ups captured
