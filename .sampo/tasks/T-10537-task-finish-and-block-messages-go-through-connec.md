---
id: T-10537
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_connectors_notify.py]
depends_on: [T-10533]
source: user
created: 2026-12-03T19:06:49Z
updated: 2026-12-03T19:06:49Z
asked: derived
parent: T-10492
big_key: c5
big_sig: 1ad43bba
harness_plan: big
---
# Task finish and block messages go through connectors
## Raw request
> Child c5 of T-10492 (Integrations with many services through one connector layer (chat and messaging, email,…): Task finish and block messages go through connectors
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10492's Design, the interfaces this child touches:
- What exists and is reused (not rebuilt): plugins.py (find and install Claude Code plugins; stays the way to add a whole plugin), mcp.py (Sampo as a read-only MCP server; the new layer is the client side and adds one guarded tool), serve.py _notify (the one user command for run messages, with its delivery result in meta and the doctor check; kept working, then also routed through connectors), orders.py (standing orders that capture tasks; inbound events end in the same capture call), grants.py and the guard categories (the ask path for outward actions), secrets.py (scan and redaction; connectors reuse it), doors.py (one-way versus two-way steps), ledger (events per call), settings.py (settings page; connector settings are named so it can show them). Sampo has no connector layer of its own today (research-general.md section 3).
## Assumptions (confidence)
## Acceptance criteria
- [ ] a task finish or block is delivered through the connectors set as notify targets in addition to the notify command, a failing connector is recorded in meta for the doctor and never stops the run, and with no targets the old command path is unchanged — verify with `python3 plugin/tests/run.py test_connectors_notify`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing tests: a target connector on the fake http service receives the message, a dead one is counted and the run goes on, the old notify test still passes  <- CURRENT
2. [ ] extend serve._notify to call the gateway for each target (sampo connect notify-to NAME, kept in meta) without changing its signature
3. [ ] run this test and test_notify_delivery
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:06:49Z created
## Follow-ups captured
