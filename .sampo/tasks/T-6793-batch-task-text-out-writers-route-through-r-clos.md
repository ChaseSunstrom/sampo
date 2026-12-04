---
id: T-6793
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/modelup.py, plugin/lib/sampo/setup.py, plugin/tests/helpers.py, plugin/tests/state_write_pins.json, plugin/tests/test_out_redact.py, plugin/tests/test_sandbox_home.py, plugin/tests/test_state_write_inventory.py]
depends_on: [T-4198, T-4867, T-4935, T-5033, T-5036, T-5094, T-5137, T-5286]
source: user
created: 2026-11-26T01:51:20Z
updated: 2026-11-26T01:51:20Z
asked: derived
batch: [T-5290, T-5291]
---
# Batch: Task-text --out writers route through r…; Close the sandbox gaps the state-write …
## Raw request
> T-5290: Child outroute of T-4333 (Inventories as tests): Task-text --out writers route through redact_local
> T-5291: Child gaps of T-4333 (Inventories as tests): Close the sandbox gaps the state-write inventory named
## Interpretation
Reading 1: do T-5290, T-5291 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6793. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5290: a handoff written with --out, a title card written with --out and an eval case folder written with --out carry no home path and no private term from the task text, and an unreadable private-terms list refuses each --out write instead of writing raw text — verify with `python3 plugin/tests/run.py test_out_redact`
- [ ] T-5291: under the test sandbox setup.paths names a Claude folder and bin links inside the test folder and modelup.codex_newest defaults to a Codex folder there, so sampo models newest on, setup.fix_model and modelup.codex_newest change only the settings.json and Codex config.toml inside the test folder — verify with `python3 plugin/tests/run.py test_sandbox_home`
- [ ] T-5291: the state-write inventory holds no reviewed entry whose reason starts with GAP, and a synthetic GAP entry fails it — verify with `python3 plugin/tests/run.py test_state_write_inventory`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-5290: write plugin/tests/test_out_redact.py first: a task whose title, steps and evidence hold a home-shaped path and a private term (the helpers private-term setup), then sampo handoff --out, the title card and evals add --out; each file is free of both, and an unreadable list refuses (red before the fix)  <- CURRENT
2. [ ] T-5290: route each write through c.redact_local strictly when the target is an --out path: the cli handoff text, cli.write_card title card and the cost.eval_case files; the default state-folder writes may stay lenient
3. [ ] T-5291: write plugin/tests/test_sandbox_home.py first: it asserts setup.paths() and the Codex default resolve under self.tmp before it calls any writer, so a red run fails without touching the real home; then it seeds settings.json and config.toml in the test folder and checks fix_model and codex_newest change only those
4. [ ] T-5291: setup.paths takes its Claude folder and bin links from a Sampo-named env, modelup.codex_newest defaults to CODEX_HOME as agents._config_dirs reads it, and helpers.SampoTestCase.setUp points both into the test tmp with the other saved env names
5. [ ] T-5291: in test_state_write_inventory.py add the env names setUp now sets to ROUTED_NAMES, drop the entries and pins the routing makes stale (the two GAP writes among them) from REVIEWED and state_write_pins.json, and add a test that fails any REVIEWED reason starting with GAP
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:20Z created
## Follow-ups captured
