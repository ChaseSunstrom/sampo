---
id: T-6405
type: RESEARCH
tier: L
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-25T13:45:03Z
updated: 2026-12-03T19:07:07Z
asked: verbatim
inferred_deps: [T-0335, T-0336, T-1366]
inferred_why: T-0335: named in its request; T-0336: named in its request; T-1366: named in its request
rival_at: 2026-12-03T19:07:07Z
rival_split: true
---
# Harness parity, every feature: inventory every Sampo feature (verbs, hooks, skills,…
## Raw request
> RESEARCH: Harness parity, every feature: inventory every Sampo feature (verbs, hooks, skills, lanes, builders, reviewers, cards, gates, pacing, ask/grants, live page) and mark for each harness (Claude Code plugin, sampo code headless, Codex CLI, Gemini CLI, opencode, aider, any OpenAI-compatible or Anthropic API, local models) whether it works, is partial or missing, as an inventory test (like T-4333) that fails when a new feature ships CC-only; then file one task per gap cluster. Builds on T-1214, T-0335, T-0336, T-1366, T-2176, T-4449.
> CONTEXT: the user, 2026-11-25: "I have another account who's usage resets Saturday 9 am, also is everything being automated? Etc? Also can we have the ability for multiple sampo sessions to collaborate and work together on features for their own projects and planning/communicating? For example, kith being able to work with you, parlor, and Jarvis to implement features that make those things compatible with kith, stuff like that, dont launch those sessions yet though. And also sampo working with any harness like codex, any API, etc. Every feature, not just a few things"
## Interpretation
Reading 1 (chosen): one inventory-as-test (like T-4333's inventories) that lists every Sampo feature family, including the Factory family (organizations, teams, members, machines and presence, providers with server-side keys, deployments, usage and cost per org, cross-machine claims and message relay: T-6407 and its children T-10505..T-10520) and the provider/harness integrations (Claude, Codex, OpenRouter, LiteLLM, local servers, generic OpenAI/Anthropic-compatible), and marks each feature works/partial/missing/na for each harness (Claude Code plugin, sampo code headless, Codex CLI, Gemini CLI, opencode, aider, OpenAI-compatible API, Anthropic API, local models); the test fails when a verb, skill, command, hook event, agent or Factory module is not in the registry or a partial/missing cell has no gap-cluster task; then one task is filed per gap cluster. Reading 2 (ruled out): building the missing harness adapters themselves in this task, because the request says inventory + test, then file one task per gap cluster, and the adapters are those follow-up tasks (T-0335, T-0336, T-1366 already exist for codex/gemini/opencode).
## Assumptions (confidence)
## Acceptance criteria
- [ ] the harness parity inventory test passes: every sampo verb, skill, command, hook event, agent, Factory module and provider kind found in the code has a registry row with a status for each harness (works/partial/missing/na with a reason), and a new unregistered feature or a partial/missing cell with no gap task fails it — verify with `python3 plugin/tests/run.py test_harness_parity`
- [ ] the registry has rows for the Factory family (organizations, members, machines, providers, deployments, usage and cost, cross-machine relay) and the provider integrations (Claude, Codex, OpenRouter, LiteLLM, local servers, generic OpenAI-compatible and Anthropic-compatible) — verify with `python3 plugin/tests/run.py test_harness_parity.HarnessParity.test_factory_and_provider_rows_exist`
- [ ] every partial or missing cell names an open or done task id that exists, and the gap-cluster tasks are filed — verify with `python3 plugin/tests/run.py test_harness_parity.HarnessParity.test_every_gap_has_a_task`
## Non-goals
## Approach (options → choice → why)
Option 1: one data registry (plugin/data/harness_parity.json: harness list, feature rows with per-harness status, reason and gap task id) plus plugin/tests/test_harness_parity.py that discovers features from the code (cli.build_parser verbs, plugin/skills, plugin/commands, plugin/agents, hooks.json events, plugin/lib/sampo/factory/*.py, models.py provider table, agents.NAMES, smith.py harness table) and diffs them against the registry; likely outcome: a CC-only feature fails CI the day it lands, and the matrix is reviewable data. Option 2: use-what-exists: extend test_plugin_parity.py (app command to Claude Code route, T-1822) and agents.matrix() (the hook-event matrix for codex/gemini/opencode); likely outcome: covers only fm code commands and hook events, not skills, lanes, reviewers, cards, gates, pacing, grants or the Factory, so it misses most of the request; use it as a source of cells, not the whole answer. Option 3: do-less: only a written markdown inventory with no test; fails if a new feature ships CC-only, which is the exact failure the request names. Option 4: derive each cell by running every verb under each real harness; fails if no live codex/gemini/opencode/aider is installed here (T-0336 is blocked on exactly that), so cells are decided from code and adapter tables and live checks are left to a gap task. Choice 1 (80%): the data registry plus a discovery test, reusing agents.matrix() and the test_plugin_parity route tables for cells, because it is the only option that both answers 'every feature' and fails on drift.
## Risks and rollback
Risk: the discovery walk is too strict and fails on every verb at once; start the registry from the walk output and keep a per-family wildcard row only with a reason. Risk: cells guessed without a live harness; mark those partial with the live-check task (T-0336) rather than works. Rollback: the change adds one test, one data file and filed tasks; revert the commit.
## Execution prompt
## Steps
1. [ ] write the failing test plugin/tests/test_harness_parity.py: discovery of verbs (cli.build_parser), skills, commands, agents, hook events, Factory module files and provider kinds, diffed against plugin/data/harness_parity.json; include a case proving an unregistered feature and a gap with no task id both fail  <- CURRENT
2. [ ] write plugin/data/harness_parity.json: the nine harnesses and one row per feature family and feature, each cell works/partial/missing/na with a reason; seed cells from agents.matrix(), test_plugin_parity routes, smith.py harness table and models.py provider table, and add the Factory rows (T-10505..T-10520) and provider-integration rows (org keys, spend limits, routing and failover)
3. [ ] run the test red then green; for each cluster of partial/missing cells file one task with sampo task new --source discovered (adapter gaps for codex/gemini/opencode/aider, API and local harnesses, Factory features per harness) and put its id in the registry
4. [ ] docs: one short section in the docs that names the registry and the rule (a new feature adds a row or the test fails), then run sampo check --affected
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-25T13:45:03Z created
- 2026-11-25T14:02:01Z steer (user 2026-11-25): "and integrations with organizations, claude, codex, openrouter, litellm, local, basically everything": provider and harness integrations are first-class: org accounts (Anthropic/OpenAI org keys, members, spend limits), Claude (Code + API), Codex, OpenRouter, LiteLLM, local servers (Ollama, llama.cpp, vLLM), plus a generic OpenAI/Anthropic-compatible adapter; each with keys stored server-side, usage and cost per org/project, routing and failover between them
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Build a feature × harness inventory as an executable test, in the style of T-4333, that fails when a new verb, hook, skill, lane, builder, reviewer, card, gate, pacing rule, ask/grant or live-page feature has no parity row. Each cell is works, partial or missing, backed by evidence. Then file one `…
- A research write-up in `.sampo/research/` only: a hand-audited matrix plus gap tasks, with the inventory test filed as a follow-up. The "RESEARCH:" prefix allows this, but the request explicitly asks for a test that fails.
- Close the gaps themselves so every feature works on every harness, which is the user's "Every feature, not just a few things". That is the program this task feeds, not this task.
- Include the other asks in CONTEXT (second account, automation status, multi-session collaboration). These are separate requests, and "dont launch those sessions yet" means nothing here should start a session.
Approaches:
- **Derived feature list plus declared matrix.** Enumerate features from the sources of truth: the verb parsers in `plugin/lib/sampo/cli.py` and `plugin/lib/fmcli.py`, the hook registrations in `plugin/hooks/`, `plugin/agents/`, the skills directory, the lanes in `lanes.py`, `mods/` cards and the `pl…
- **Capability-based matrix.** Each feature declares what it needs from a host (pre-tool hook, stop hook, subagent spawn, UI surface, usage meter), and each harness declares what it provides, so status is computed with per-cell overrides. It has fewer cells to maintain, but a wrong capability claim s…
- **Probe-driven.** Run each feature against each harness adapter with stub CLIs or a fake API server and record the pass or fail. The evidence is the strongest, but it is expensive, many harnesses aren't available offline, and it goes well beyond research.
- **Registry-at-definition.** Annotate each verb, hook and agent where it is defined with its harness support, and have the test collect the annotations. This touches the most-churned files (`cli.py`, `hooks.py`, `lanes.py`).
Failure modes:
- **The enumeration misses CC-only features.** Pacing, ask/grants, gates, cards and live-page behaviours are not verbs or files. A hand list for them lets a new one ship without the test failing, as does a new hook branch inside `hooks.py` or `fmguard.py` under an already-listed event, or a new subve…
- **"Works" is asserted without evidence.** Cells for Codex, Gemini, opencode, aider and local models get filled from memory or from what T-1214, T-0335, T-0336, T-1366, T-2176 and T-4449 intended rather than what landed. Each "works" needs a code path or test reference, and external harness hook and…
- **Harness axis conflation.** "Any OpenAI-compatible or Anthropic API" and "local models" are model backends under `sampo code`, while Codex, Gemini, opencode and aider are hosts. Collapsing them marks guards or gates as working where nothing enforces them. Advisory instructions in a host without bl…
- **The test or the tasks go hollow.** A default or wildcard row, or auto-filled "missing", lets a CC-only feature pass silently. A "partial" or "missing" cell should require an existing open gap task id. Filing should check the existing tasks first to avoid duplicates, and cluster by the missing hos…
## Dissent
- [ ] rival reading: A research write-up in `.sampo/research/` only: a hand-audited matrix plus gap tasks, with the inventory test filed as a follow-up. The "RESEARCH:" prefix allows this, but the request explicitly asks for a test that fails.
- [ ] rival reading: Close the gaps themselves so every feature works on every harness, which is the user's "Every feature, not just a few things". That is the program this task feeds, not this task.
- [ ] rival reading: Include the other asks in CONTEXT (second account, automation status, multi-session collaboration). These are separate requests, and "dont launch those sessions yet" means nothing here should start a session.
- [ ] rival approach: **Capability-based matrix.** Each feature declares what it needs from a host (pre-tool hook, stop hook, subagent spawn, UI surface, usage meter), and each harness declares what it provides, so status is computed with per-cell overrides. It has fewer cells to maintain, but a wrong capability claim s…
- [ ] rival approach: **Probe-driven.** Run each feature against each harness adapter with stub CLIs or a fake API server and record the pass or fail. The evidence is the strongest, but it is expensive, many harnesses aren't available offline, and it goes well beyond research.
- [ ] rival approach: **Registry-at-definition.** Annotate each verb, hook and agent where it is defined with its harness support, and have the test collect the annotations. This touches the most-churned files (`cli.py`, `hooks.py`, `lanes.py`).
