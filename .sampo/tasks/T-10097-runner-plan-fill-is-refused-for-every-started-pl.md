---
id: T-10097
type: FIX
tier: S
status: dropped
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/tests/test_task_plan.py, plugin/tests/test_serve.py]
depends_on: []
source: discovered
created: 2026-12-02T16:34:07Z
updated: 2026-12-02T16:35:54Z
asked: derived
base: 411e87d4ae7393ee55d0b9d3c58b2e741c69f9d2
base_tree: 5ad6a2e0d8b3b09578d1b263a20bef22cfc69166
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-12-02T16:34:23Z
plan0_scope: [plugin/lib/sampo/cli.py, plugin/tests/test_task_plan.py, plugin/tests/test_serve.py]
---
# Runner plan fill is refused for every started planned task: 64 tasks with a base stamp and an empty Interpretation/Approach never fill, and each 30-min pass spends a model call it throws away
## Raw request
> Runner plan fill is refused for every started planned task: 64 tasks with a base stamp and an empty Interpretation/Approach never fill, and each 30-min pass spends a model call it throws away
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] cli._plan_into writes an empty Interpretation/Approach/Risks section (and criteria or steps when the brief has none) into a planned brief that carries a base stamp, and still refuses to overwrite a non-empty section or existing criteria of a started brief — verify with `python3 plugin/tests/run.py test_task_plan -k started`
- [ ] the runner's fill pass writes the plan of a planned head with a base stamp whose only gap is an empty Approach (no 'fill refused' line) — verify with `python3 plugin/tests/run.py test_serve -k PlanHeadsFill`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Red first: in plugin/tests/test_task_plan.py add a test: a planned M brief with meta base=<sha> and base_tree, empty Interpretation and Approach, has criteria and steps; cli._plan_into(x, {'interpretation':'I','approach':'A'}, None, None) writes both sections (today it raises PolicyError 'not captured or planned and never started'). A second test: the same brief with a non-empty Approach still raises PolicyError when the entry writes approach.  <- CURRENT
2. [ ] plugin/lib/sampo/cli.py _plan_into (about line 5594): a planned brief with a base (c._started true) is accepted when every field the entry writes lands in an empty section: interpretation/approach/risks only when that section is empty; criteria only when x.acceptance() is empty; steps only when x.steps() is empty; otherwise the existing PolicyError text stays. Captured and never-started planned briefs keep today's path. Keep the replan rule.
3. [ ] plugin/tests/test_serve.py near test_PlanHeadsFill_a_fill_the_gate_refuses_logs_its_reason_on_the_task_and_names_it_once_in_the_gap (line 2668): a head with a base stamp whose only gap is the empty Approach gets its fill written; run test_task_plan, test_serve -k PlanHeads, test_plan_gate green.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-02T16:34:07Z created
- 2026-12-02T16:34:23Z focused
- 2026-12-02T16:34:23Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-12-02T16:35:54Z dropped: duplicate of T-9177, whose lane already holds this fix (built, reviewed twice) but sits blocked unlanded
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-9177 [FIX M, blocked, 3 steps] Runner plan fill leaves heads gapped: missing reply entries never re-asked, a once-started planned task never filled, the idle tally hid…
- T-9049 [FIX M, blocked, 9 steps] Bottlenecks round 2: union-file leases, merged-not-done closes, L briefs, andon brief check, trunk-red auto-fixer, ando… — lesson: A rat…
- T-8398 [FEATURE L, done, 2 steps] Batch: Leadless steering for Sampo Control: on…; Live map for Sampo Control: every verb,… — lesson: An emitter on a hook or model path …
- decision 2026-12-02: T-9691: _lane_gap_admitted lets a scoped task into a plan group when a fill holds its gaps or the only gap is a cold rival read; approval and Undo g…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
