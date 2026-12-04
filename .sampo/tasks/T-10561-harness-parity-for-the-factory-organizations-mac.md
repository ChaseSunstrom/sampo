---
id: T-10561
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/data/harness_parity.json, plugin/tests/test_harness_parity.py]
depends_on: [T-10560]
source: discovered
created: 2026-12-03T19:07:37Z
updated: 2026-12-03T19:07:38Z
asked: derived
---
# Harness parity for the Factory: organizations, machines, providers, deployments, usage and cross-machine relay rows, plus one gap task per cluster (child of T-6405)
## Raw request
> Child of T-6405, after T-10560. CONTEXT: the user asked about multi machine and organization features and everything: the Factory (T-6407, children T-10505..T-10520: organizations, teams, members, machines and presence, providers with server-side keys, deployments, usage and cost per org and project, routing and failover, cross-machine claims and message relay) and provider integrations (Claude, Codex, OpenRouter, LiteLLM, local servers, generic OpenAI or Anthropic compatible) must each have a per-harness status, and the test must fail when a file lands under plugin/lib/sampo/factory/ with no row.
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] the registry has a row for each Factory module (T-10505..T-10520) and each provider integration kind, and a new file under plugin/lib/sampo/factory/ with no row fails the test — verify with `python3 plugin/tests/run.py test_harness_parity.HarnessParity.test_factory_and_provider_rows_exist`
- [ ] every partial or missing cell names an existing task id, and one gap-cluster task is filed per cluster — verify with `python3 plugin/tests/run.py test_harness_parity.HarnessParity.test_every_gap_has_a_task`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing tests: factory module files and the provider kinds table need rows; a gap cell needs an existing task id  <- CURRENT
2. [ ] add the Factory and provider-integration rows to plugin/data/harness_parity.json, with each cell's status and reason
3. [ ] file one task per gap cluster with sampo task new --source discovered, put the ids in the registry, run the tests green
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:07:37Z created
## Follow-ups captured
