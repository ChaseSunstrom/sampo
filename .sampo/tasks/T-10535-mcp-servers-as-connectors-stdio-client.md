---
id: T-10535
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/connectors/mcpclient.py, plugin/tests/fixtures/fake_mcp_server.py, plugin/tests/test_connectors_mcpclient.py]
depends_on: [T-10531]
source: user
created: 2026-12-03T19:06:49Z
updated: 2026-12-03T19:06:49Z
asked: derived
parent: T-10492
big_key: c7
big_sig: 3c728780
harness_plan: big
---
# MCP servers as connectors (stdio client)
## Raw request
> Child c7 of T-10492 (Integrations with many services through one connector layer (chat and messaging, email,…): MCP servers as connectors (stdio client)
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10492's Design, the interfaces this child touches:
- none names its files: read T-10492's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] an mcp connector starts a stdio server from its configured command, lists its tools as actions, treats an unclassified tool as act, runs a tool through the gateway, and stops the server on timeout — verify with `python3 plugin/tests/run.py test_connectors_mcpclient`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing tests against the fake server script: tools listed, read and act classes from the config map, a call, a hung server killed  <- CURRENT
2. [ ] write mcpclient.py (JSON-RPC over stdio, initialize, tools/list, tools/call, kind registration) and the fake server fixture
3. [ ] run the tests
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:06:49Z created
## Follow-ups captured
