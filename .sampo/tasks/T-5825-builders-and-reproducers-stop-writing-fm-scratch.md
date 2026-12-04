---
id: T-5825
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: [plugin/agents/fm-builder.md, plugin/agents/fm-reproducer.md, plugin/lib/sampo/agents.py]
depends_on: [T-5724]
source: user
created: 2026-11-22T11:36:59Z
updated: 2026-11-27T22:10:26Z
asked: derived
plan_verify: [python3 -m pytest -q plugin/tests/test_agent_report_cap.py plugin/tests/test_agents.py]
base: 90868b8fd4d30fc9ea2ac3dd56b67a358a3673db
base_tree: 59f7857bb1a3b270fd3f8a27d2d377b4c65f402b
predict_minutes: 25
predict_attempts: 1
plan0_at: 2026-11-27T21:31:15Z
plan0_scope: [plugin/agents/fm-builder.md, plugin/agents/fm-reproducer.md, plugin/lib/sampo/agents.py]
builder_model: haiku
review_tree: 094422cbf6fb
ptier: normal
ptier_why: agent-driving prose: plugin/agents/fm-builder.md
verified: strong
unproven: [perf-typed]
builder_returned: 2026-11-27T21:44:17Z
returned_tip: 8a3086ccd6ffe6d0bb41bbd6cdc26965a899f5fb
deferred_to: T-7491
deferred_tree: 094422cbf6fb
reviewed_tip: c4a16e772a4867c482f87a7bc5a560db7c146cc5
accepted_tip: c4a16e772a4867c482f87a7bc5a560db7c146cc5
accepted_at: 1795816004.1
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-27T22:10:24Z
---
# Builders and reproducers stop writing .fm-scratch/report.md: Claude Code refuses a subagent's report file, so every builder tonight spent 1-3 tool calls on a refused Write and then put the full report in its final message anyway; the contract says the report goes in the final message (cap kept as the target, evidence lines compact) and test_agent_report_cap follows
## Raw request
> Builders and reproducers stop writing .fm-scratch/report.md: Claude Code refuses a subagent's report file, so every builder tonight spent 1-3 tool calls on a refused Write and then put the full report in its final message anyway; the contract says the report goes in the final message (cap kept as the target, evidence lines compact) and test_agent_report_cap follows
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] fm-builder.md and fm-reproducer.md no longer ask for a report file and the report-cap test checks the in-message report form — verify with `python3 plugin/tests/run.py test_agent_report_cap test_roles test_docs`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red: test_agent_report_cap expects no .fm-scratch/report.md instruction
2. [x] Edit both agent files' report lines; keep the 1500-character target and the close lines
3. [x] Run test_agent_report_cap, test_roles, test_docs, test_left_out
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_agent_report_cap test_roles test_docs 2>&1 | tail -60` → ✗ exit 1 · Ran 106 tests in 32.3s (34 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 10s, DocsProof 3s, DocsImpactResolve 2s; cpu 45.1 s); 65 more green in the cache; joined 1 (2 tests green in a run beside this one) / FAILED (1 classes: test_roles.Lean) [ran] [tree 8b76f5109e56] [world c30dcdb9a4] (2026-11-27T21:32:10Z)
- (step 1) `python3 plugin/tests/run.py test_roles -k Lean` → ✗ exit 1 · Ran 4 tests in 1.5s (1 jobs, 16 at a time; slowest: Lean 0s; cpu 1.2 s) / FAILED (1 classes: test_roles.Lean) [ran] [tree 8b76f5109e56] [world c30dcdb9a4] (2026-11-27T21:33:05Z)
- (step 2) `python3 plugin/tests/run.py test_roles -k Lean` → exit 0 · Ran 4 tests in 1.5s (1 jobs, 16 at a time; slowest: Lean 0s; cpu 1.2 s) / OK [ran] [tree d4f77f99e00b] [world c30dcdb9a4] (2026-11-27T21:33:12Z)
- (step 3) `python3 plugin/tests/run.py test_agent_report_cap test_roles test_docs test_left_out` → exit 0 · Ran 101 tests in 28.6s (28 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 7s, DocsProof 3s, DocsImpactResolve 2s; cpu 39.3 s; waited 9 s of 29 s wall for a slot (30%), 86 s summed over jobs); 76 more green in the cache / OK [ran] [tree d4f77f99e00b] [world c30dcdb9a4] (2026-11-27T21:34:08Z)
- `python3 plugin/tests/run.py test_agent_report_cap test_roles test_docs` → exit 0 · Ran 28 tests in 20.1s (9 jobs, 16 at a time; slowest: DocsProof 3s, TaskLifecycle 1s, BuilderChores 1s; cpu 19.6 s); 145 more green in the cache / OK [ran] [tree d4f77f99e00b] [world c30dcdb9a4] (2026-11-27T21:34:29Z)
- (audit intent) `self: the builder and reproducer files name no .fm-scratch report file (grep: none); the builder keeps 3000, reproducer 1500` → the change is one test assertion; fixer and resolver already say 1500 characters; a change to 3000 there fails the test as intended [tree d4f77f99e00b] (2026-11-27T21:34:50Z)
- (audit adversary) `self: no auth, exec, secrets or deserialization in the diff, so no security-review needed` → no input reaches the test [tree d4f77f99e00b] (2026-11-27T21:34:50Z)
- (ac 1) `python3 plugin/tests/run.py test_agent_report_cap test_roles test_docs` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T21:34:29Z [ran] [tree d4f77f99e00b] [world c30dcdb9a4] (2026-11-27T21:35:17Z)
- (audit edge) `self + intent + adversary recorded: builder and reproducer name no report file (grep), fixer and resolver keep 1500 per 5f4f5f3af; test_roles now asserts that; four target modules 177 tests green uncached` → a change of fixer or resolver to 3000 fails test_roles, as intended; the 1500 check is a substring match so it cannot pass on a 3000 line [tree d4f77f99e00b] (2026-11-27T21:35:17Z)
- (audit self) `self + intent + adversary recorded: builder and reproducer name no report file (grep), fixer and resolver keep 1500 per 5f4f5f3af; test_roles now asserts that; four target modules 177 tests green uncached` → no findings [tree d4f77f99e00b] (2026-11-27T21:35:17Z)
- `python3 plugin/tests/run.py test_agent_report_cap test_roles test_docs` → ✗ exit 1 · python3 plugin/tests/run.py test_agent_report_cap test_roles test_docs: failed on the start tree after 5 runs asked [ran] [tree 5262adcd2c03] [world c30dcdb9a4] (2026-11-27T21:37:45Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5262adcd2c03] (2026-11-27T21:45:11Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 5262adcd2c03] (2026-11-27T21:45:11Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 094422cbf6fb] (2026-11-27T21:46:36Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 094422cbf6fb] (2026-11-27T21:46:36Z)
- (audit intent) `fm audit run (findings deferred to T-7491)` → ok [tree 094422cbf6fb] (2026-11-27T21:46:37Z)
## Log
- 2026-11-22T11:36:59Z created
- 2026-11-22T11:37:04Z set depends_on=['T-5724']
- 2026-11-22T11:37:04Z brief after T-5724 and T-5593 land (both edit fm-builder.md); T-5598 introduced the file report
- 2026-11-27T12:25:04Z planning pass: scope plugin/agents/fm-builder.md, plugin/agents/fm-reproducer.md, plugin/lib/sampo/agents.py
- 2026-11-27T21:31:12Z lane: ~/.claude/foreman.lanes/T-5825 on foreman/T-5825
- 2026-11-27T21:31:15Z focused
- 2026-11-27T21:31:15Z predicted from its closes: 25 min, 1 attempt(s)
- 2026-11-27T21:31:27Z focused
- 2026-11-27T21:34:56Z scope: plugin/tests/test_roles.py is the one red check in the brief's verify command (test_roles), so its stale fixer/resolver cap assertion is in scope
- 2026-11-27T21:35:40Z done
- 2026-11-27T21:35:48Z committed 8a3086ccd (2 files)
- 2026-11-27T21:44:17Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T22:10:24Z merged foreman/T-5825 in merge train
- 2026-11-27T22:10:26Z lane removed: ~/.claude/foreman.lanes/T-5825
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6162 [FIX S, done, 2 steps] Builders still try to write .fm-scratch/report.md (95 refused writes in 48 h, one wasted… — lesson: a cap a builder can't meet pushes its r…
- T-6158 [FEATURE M, done, 3 steps] Sampo does a builder's bookkeeping, so the builder only reads, edits and runs tests. (1)… — lesson: Bookkeeping a builder does by hand …
- T-6161 [FIX M, active, 3 steps] Reviewers and scouts can search. The agent files list Grep and Glob, which this Claude…
- decision 2026-10-31: [costly] Tower filing waits for the user's call on the cold-read rule: Missions 5-8's files and the Mission 3-4 critiques stay unfiled after 4-12 pu…
- similar finished tasks took 2–3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_accept_shape.py, plugin/tests/test_affected_rules.py, plugin/tests/test_agent_report_cap.py, plugin/tests…
## Preflight
Changed in scope since this was planned (2026-11-22): plugin/agents/fm-builder.md, plugin/agents/fm-reproducer.md; re-ground the plan against them before editing
## Measurements
failing tests in the four verify modules 1 → 0 (177 run); report-file instruction lines in plugin/agents 0 → 0
## Plan gaps
- failed first: step 1 Red: test_agent_report_cap expects no .fm-scratch/report.md instruction
## Files touched
- plugin/tests/test_roles.py
