---
id: T-10548
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/orders.py, plugin/lib/sampo/cli.py, plugin/tests/test_orders_kind.py]
depends_on: [T-10545, T-10546]
source: user
created: 2026-12-03T19:07:04Z
updated: 2026-12-03T19:07:04Z
asked: derived
parent: T-10491
big_key: c7
big_sig: 7b94c946
harness_plan: big
---
# Scheduled non-code jobs and the test run
## Raw request
> Child c7 of T-10491 (Sampo works beyond code: a request that is not a code change (research, a document, an…): Scheduled non-code jobs and the test run
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10491's Design, the interfaces this child touches:
- Already built, reused (children build only what is missing): the task loop and brief (core.py), RESEARCH type and its cited-note close need (core.py _need_research, `sampo research`), office asserters (office.py, `sampo check office`), standing orders (orders.py), the notify command (serve.py cmd_notify), door sorting of one-way steps (doors.py), guard categories and grants (hooks.py, grants.py), autonomy levels (core.py effective_autonomy), lanes (lanes.py), the read-only MCP server (mcp.py), plugin find and install (plugins.py).
## Assumptions (confidence)
## Acceptance criteria
- [ ] an order of kind DOCUMENT fires on its period into a task, a test run makes the draft and the files but sends nothing, and an order message is always a draft — verify with `python3 -m pytest plugin/tests/test_orders_kind.py::KindOrders -q`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] add the kind field to an order and to sampo order add, let run() capture the task with the kind's brief, then orders.test_run  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:07:04Z created
## Follow-ups captured
