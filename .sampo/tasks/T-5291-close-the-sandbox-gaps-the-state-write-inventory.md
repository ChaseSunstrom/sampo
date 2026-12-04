---
id: T-5291
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/setup.py, plugin/lib/sampo/modelup.py, plugin/tests/helpers.py, plugin/tests/test_sandbox_home.py, plugin/tests/test_state_write_inventory.py, plugin/tests/state_write_pins.json]
depends_on: [T-5036, T-4198, T-4935, T-4867, T-5094, T-5137]
source: user
created: 2026-11-19T06:13:37Z
updated: 2026-11-26T01:51:20Z
parent: T-4333
big_key: gaps
big_sig: ed38f26b
harness_plan: big
batched_in: T-6793
---
# Close the sandbox gaps the state-write inventory named
## Raw request
> Child gaps of T-4333 (Inventories as tests): Close the sandbox gaps the state-write inventory named
## Interpretation
T-4333's Design, the interfaces this child touches:
- relies on: T-5036 (real-home derivation inventory, plugin/tests/test_state_write_inventory.py with state_write_pins.json; 123 derivations reviewed, two open GAP writes named: setup.paths and modelup.codex_newest; in a lane, built)
- relies on: T-4867 (in a lane: changes setup.py link ownership and uninstall, not paths itself); the gaps child waits for it so the two setup.py edits do not collide
- note: the gaps child keeps its six files together: the state-write inventory pins the code it checks (state_write_pins.json, ROUTED_NAMES), so a setup.py or modelup.py change without the inventory update turns the tree red; each file change is small
- note: setup.paths is also planned for T-4334 child c4 (session start links) and modelup.py for its c1; whichever lands second rebases over the other
## Assumptions (confidence)
## Acceptance criteria
- [ ] under the test sandbox setup.paths names a Claude folder and bin links inside the test folder and modelup.codex_newest defaults to a Codex folder there, so sampo models newest on, setup.fix_model and modelup.codex_newest change only the settings.json and Codex config.toml inside the test folder — verify with `python3 plugin/tests/run.py test_sandbox_home`
- [ ] the state-write inventory holds no reviewed entry whose reason starts with GAP, and a synthetic GAP entry fails it — verify with `python3 plugin/tests/run.py test_state_write_inventory`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write plugin/tests/test_sandbox_home.py first: it asserts setup.paths() and the Codex default resolve under self.tmp before it calls any writer, so a red run fails without touching the real home; then it seeds settings.json and config.toml in the test folder and checks fix_model and codex_newest change only those  <- CURRENT
2. [ ] setup.paths takes its Claude folder and bin links from a Sampo-named env, modelup.codex_newest defaults to CODEX_HOME as agents._config_dirs reads it, and helpers.SampoTestCase.setUp points both into the test tmp with the other saved env names
3. [ ] in test_state_write_inventory.py add the env names setUp now sets to ROUTED_NAMES, drop the entries and pins the routing makes stale (the two GAP writes among them) from REVIEWED and state_write_pins.json, and add a test that fails any REVIEWED reason starting with GAP
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:37Z created
- 2026-11-19T06:19:59Z set depends_on=['T-5036', 'T-4198', 'T-4935', 'T-4867', 'T-5094', 'T-5137']
- 2026-11-26T01:51:20Z batched into T-6793
## Follow-ups captured
- [ ] PERFORMANCE: share one site build across the site test modules (test_site_commands, test_site_build, test_site_shell and test_site_claims each build the site into a temp folder; BuiltOnce in helpers.py could serve them all) (f-923dc68f discovered)
