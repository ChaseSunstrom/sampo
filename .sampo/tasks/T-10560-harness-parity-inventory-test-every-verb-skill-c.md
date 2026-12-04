---
id: T-10560
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/tests/test_harness_parity.py, plugin/data/harness_parity.json]
depends_on: []
source: discovered
created: 2026-12-03T19:07:28Z
updated: 2026-12-03T19:08:04Z
asked: derived
---
# Harness parity inventory test: every verb, skill, command, hook, agent and provider kind has a per-harness status (child of T-6405)
## Raw request
> Child of T-6405 (harness parity, every feature). CONTEXT: the user, 2026-11-25: sampo working with any harness like codex, any API, etc., every feature, not just a few things. Reuse agents.matrix() and test_plugin_parity route tables for cells.
## Interpretation
Reading 1 (chosen): a data registry plus a discovery test: plugin/data/harness_parity.json lists nine harnesses and one row per feature (sampo verb, skill, command, hook event, agent, provider kind) with works/partial/missing/na and a reason per cell, and the test finds the features from the code and fails on any that has no row or on a gap cell with no existing task id. Reading 2 (ruled out): building the missing harness adapters here, because the request is the inventory and the test; the adapters are the gap tasks (T-0335, T-0336, T-1366 already cover codex, gemini, opencode).
## Assumptions (confidence)
## Acceptance criteria
- [ ] a harness parity registry plus discovery test: every sampo verb, skill, command, hook event, agent and provider kind found in the code has a registry row with works/partial/missing/na and a reason for each of the nine harnesses; an unregistered feature fails, a partial or missing cell with no existing gap task id fails — verify with `python3 plugin/tests/run.py test_harness_parity`
## Non-goals
## Approach (options → choice → why)
Option 1: registry file plus discovery test reading cli.build_parser, plugin/skills, plugin/commands, plugin/agents, hooks.json and the models.py provider table; likely outcome: a CC-only feature fails CI the day it lands. Option 2: use-what-exists: extend test_plugin_parity.py (fm code command to Claude Code route) and agents.matrix(); likely outcome: covers only app commands and hook events, not skills, agents or providers; used as a cell source only. Option 3: do-less: a markdown matrix and no test; fails if a new feature ships CC-only, the exact failure named. Option 4: probe each feature against each real harness; fails if no live codex, gemini, opencode or aider is installed here (T-0336 is blocked on that), so live checks stay a gap task. Choice 1 (80%): it is the only option that covers every feature family and fails on drift, with the cells seeded from agents.matrix() and the existing route tables.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing test plugin/tests/test_harness_parity.py: discover verbs (cli.build_parser), skills, commands, agents, hooks.json events and the models.py provider table, diff against plugin/data/harness_parity.json; include a case that an unregistered feature and a gap cell with no task id both fail  <- CURRENT
2. [ ] write plugin/data/harness_parity.json: nine harnesses, one row per feature, cells seeded from agents.matrix(), test_plugin_parity routes and the smith.py harness table; mark unverifiable live cells partial with the live-check task T-0336
3. [ ] run the test red then green; docs: one short section naming the registry and the rule that a new feature adds a row
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_harness_parity` → ✗ exit 1 · run.py: no test matches test_harness_parity [ran] [world c30dcdb9a4] (2026-12-03T19:08:04Z)
## Log
- 2026-12-03T19:07:28Z created
## Follow-ups captured
