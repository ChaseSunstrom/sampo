---
id: T-10546
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/core.py, plugin/lib/sampo/kinds.py, plugin/tests/test_kind_close.py]
depends_on: [T-10543, T-10545]
source: user
created: 2026-12-03T19:07:04Z
updated: 2026-12-03T19:07:04Z
asked: derived
parent: T-10491
big_key: c5
big_sig: caea8142
harness_plan: big
---
# Close gates and audit lens for non-code tasks
## Raw request
> Child c5 of T-10491 (Sampo works beyond code: a request that is not a code change (research, a document, an…): Close gates and audit lens for non-code tasks
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10491's Design, the interfaces this child touches:
- Already built, reused (children build only what is missing): the task loop and brief (core.py), RESEARCH type and its cited-note close need (core.py _need_research, `sampo research`), office asserters (office.py, `sampo check office`), standing orders (orders.py), the notify command (serve.py cmd_notify), door sorting of one-way steps (doors.py), guard categories and grants (hooks.py, grants.py), autonomy levels (core.py effective_autonomy), lanes (lanes.py), the read-only MCP server (mcp.py), plugin find and install (plugins.py).
## Assumptions (confidence)
## Acceptance criteria
- [ ] a DOCUMENT task finishes only with fresh deliverable evidence and its kind's lens, a MESSAGE task only with a sent or discarded draft, and RESEARCH keeps its cited-note need — verify with `python3 -m pytest plugin/tests/test_kind_close.py::KindClose -q`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] add kinds.close_needs(brief) to the done-gap table in core.py and route sampo task finish's lens list through the kind's lens  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:07:04Z created
## Follow-ups captured
