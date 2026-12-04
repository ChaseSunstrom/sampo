---
id: T-10542
type: FEATURE
tier: M
status: active
priority: normal
scope: [plugin/lib/sampo/kinds.py, plugin/tests/test_kinds.py, plugin/lib/sampo/core.py]
depends_on: []
source: user
created: 2026-12-03T19:07:04Z
updated: 2026-12-04T01:00:07Z
asked: derived
parent: T-10491
big_key: c1
big_sig: dee98712
harness_plan: big
builder: 2026-12-04T00:45:08Z
builder_model: haiku
big_base: 52d370569bfbd8255ba6fb6153b03fd5a2ef6b4e
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_6d4234eb-e87-119
lane_branch: worktree-wf_6d4234eb-e87-119
base: 52d370569bfbd8255ba6fb6153b03fd5a2ef6b4e
base_tree: 241c7cf1b43de099d5a28e5842588c15fa7dbaed
predict_minutes: 43
predict_attempts: 1
plan0_at: 2026-12-04T00:59:51Z
plan0_scope: [plugin/lib/sampo/kinds.py, plugin/tests/test_kinds.py, plugin/lib/sampo/core.py]
lane_started: 2026-12-04T01:00:07Z
---
# Non-code kinds, tags and per-kind policy
## Raw request
> Child c1 of T-10491 (Sampo works beyond code: a request that is not a code change (research, a document, an…): Non-code kinds, tags and per-kind policy
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10491's Design, the interfaces this child touches:
- Already built, reused (children build only what is missing): the task loop and brief (core.py), RESEARCH type and its cited-note close need (core.py _need_research, `sampo research`), office asserters (office.py, `sampo check office`), standing orders (orders.py), the notify command (serve.py cmd_notify), door sorting of one-way steps (doors.py), guard categories and grants (hooks.py, grants.py), autonomy levels (core.py effective_autonomy), lanes (lanes.py), the read-only MCP server (mcp.py), plugin find and install (plugins.py).
## Assumptions (confidence)
## Acceptance criteria
- [ ] DOCUMENT:, ANALYSIS:, OPS: and MESSAGE: lines intake as tasks of that kind with a done-when and verify filled, and policy() gives outward kinds ask and the rest auto, overridable by meta — verify with `python3 -m pytest plugin/tests/test_kinds.py::KindsRegistry -q`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_evidence_quality.py, plugin/tests/test_core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py; past FIXes T-10254, T-6677, T-6745, T-6756, T-6768.
## Execution prompt
## Steps
1. [ ] write kinds.py with the Kind table (name, tag, done_when, verify, policy, outward, lens), then add the tags to core.WORK_TAGS and TYPES and let intake fill the brief from the kind  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:07:04Z created
- 2026-12-04T00:45:08Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10542.builder.md
- 2026-12-04T00:59:51Z focused
- 2026-12-04T00:59:51Z predicted from its closes: 43 min, 1 attempt(s)
- 2026-12-04T01:00:01Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-10547 [FEATURE M, planned, 1 steps] Guard for non-code work
- T-10546 [FEATURE M, planned, 1 steps] Close gates and audit lens for non-code tasks
- T-10548 [FEATURE M, planned, 1 steps] Scheduled non-code jobs and the test run
- decision 2026-11-05: [costly] Parked T-3222 at a one-way, ambiguous step: the session tier: sampo sandbox status\|on\|off\|allow writing Claude Code's sandbox settings w…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_builder_wide_check.py, plugin/tests/test_close_one_view.py, plugin/tests/test_close_own_change.py, plugin/tests/test_core.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-12-03): plugin/lib/sampo/core.py; re-ground the plan against them before editing
