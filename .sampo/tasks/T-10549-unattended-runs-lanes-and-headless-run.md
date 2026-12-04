---
id: T-10549
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lane_noncode.py]
depends_on: [T-10544, T-10546, T-10547]
source: user
created: 2026-12-03T19:07:04Z
updated: 2026-12-03T19:07:04Z
asked: derived
parent: T-10491
big_key: c8
big_sig: 58a6d923
harness_plan: big
---
# Unattended runs: lanes and headless run
## Raw request
> Child c8 of T-10491 (Sampo works beyond code: a request that is not a code change (research, a document, an…): Unattended runs: lanes and headless run
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10491's Design, the interfaces this child touches:
- Already built, reused (children build only what is missing): the task loop and brief (core.py), RESEARCH type and its cited-note close need (core.py _need_research, `sampo research`), office asserters (office.py, `sampo check office`), standing orders (orders.py), the notify command (serve.py cmd_notify), door sorting of one-way steps (doors.py), guard categories and grants (hooks.py, grants.py), autonomy levels (core.py effective_autonomy), lanes (lanes.py), the read-only MCP server (mcp.py), plugin find and install (plugins.py).
## Assumptions (confidence)
## Acceptance criteria
- [ ] a lane brief for a DOCUMENT task opens in the task workspace with the worker role instead of a code worktree, and an ask-first kind stops with a pending approval instead of sending — verify with `python3 -m pytest plugin/tests/test_lane_noncode.py::LaneNonCode -q`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] in lane brief, branch on the task's kind to the workspace and the fm-worker role, and carry the kind's policy into the lane's stop points  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:07:04Z created
## Follow-ups captured
