---
id: T-4333
type: FEATURE
tier: XL
status: planned
priority: normal
scope: []
depends_on: [T-5288, T-5289, T-5290, T-5291, T-5292]
source: user
created: 2026-11-11T16:55:59Z
updated: 2026-11-26T01:50:49Z
parent: T-4237
inferred_deps: [T-4199, T-4203]
inferred_why: T-4199: named in its request; T-4203: named in its request
big_branch: big/T-4333
big_cut: 3331b32be420208b344fc9058f7c63b7c1e19bef
batched_in: T-6733
---
# Inventories as tests
## Raw request
> Milestone m2 of T-4237 (PROGRAMME 6 Ward and ops: safe without friction, private, always current): Inventories as tests. Outcome: a test finds every option that runs its value, every state write a test could make outside its sandbox and every private-string sink; a new one fails the build until the guard or the sweep covers it (T-4240, T-4198, T-4199, T-4203)
## Interpretation
a test finds every option that runs its value, every state write a test could make outside its sandbox and every private-string sink; a new one fails the build until the guard or the sweep covers it (T-4240, T-4198, T-4199, T-4203)
This milestone is part of T-4237's Design: its own full plan (Design, Breakdown, Integration) is written when it starts: sampo big plan T-4333.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a test finds every option that runs its value, every state write a test could make outside its sandbox and every private-string sink; a new one fails the build until the guard or the sweep covers it (T-4240, T-4198, T-4199, T-4203)
- [ ] every outside request that carries text (an HTTP body or query, a gh or glab write, a tracker post) and every model prompt site is found by a test and is routed through redact_local or reviewed with a reason; a new one fails the build
- [ ] every --out write of task or machine text and the close line a train or a close writes to CHANGELOG are in the private-sink inventory, routed through redact_local or reviewed, and the count of writes the walk cannot place does not grow
- [ ] the state-write inventory carries no open gap: under the test sandbox setup.paths and modelup.codex_newest write into the test folder, and a reviewed entry whose reason is a GAP fails the build
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the full plan: sampo big plan T-4333, then sampo big check T-4333  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T16:55:59Z created
- 2026-11-18T21:01:05Z slice: T-5033 private-string sink inventory
- 2026-11-18T21:01:07Z slice: T-5036 state-write inventory
- 2026-11-18T21:01:08Z slice: T-4240 option-to-subprocess inventory (existing), T-4198 cleanup env order (existing)
- 2026-11-19T05:19:32Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-11-19T06:13:37Z big expand: outward=T-5288, prompts=T-5289, outroute=T-5290, gaps=T-5291, out=T-5292
- 2026-11-19T06:23:52Z expanded by the milestone planner workflow: outward=T-5288 prompts=T-5289 outroute=T-5290 gaps=T-5291 out=T-5292; cross-milestone file clashes ordered T-4336 first (owns the measure registry), then by milestone number
- 2026-11-26T01:50:49Z batched into T-6733
## Follow-ups captured
## Design
outcome: three inventories walk plugin/lib with ast and fail the build on a new item until it is covered: an option whose value reaches a subprocess until the guard reads it, a real-home write until the test sandbox moves it, a private-string sink until redact_local routes it; each keeps a reviewed list with one reason per entry, a negative control (a synthetic new item is caught) and a stale-entry check
relies on: T-4240 (option-to-subprocess inventory, plugin/tests/test_guard_option_inventory.py; fmguard reads ship --test, bench --tests, exam --test-cmd, code --worker and sandbox run; in a lane, built)
relies on: T-5036 (real-home derivation inventory, plugin/tests/test_state_write_inventory.py with state_write_pins.json; 123 derivations reviewed, two open GAP writes named: setup.paths and modelup.codex_newest; in a lane, built)
relies on: T-5033 (repo-bound write and commit-message inventory, plugin/tests/test_private_sink_inventory.py; fm export, the lessons rule files, the CHANGELOG write in cli._changelog_line and the commit message in cli._commit_task route through redact_local strictly; change.py cmd_spec is already reviewed there as the user own wish; its audit left --out targets and lanes.close_line uninventoried; in a lane, built)
relies on: T-4198 (the env restore registered first in helpers setUp, so a cleanup never writes the real state; in a lane, built) and T-4935 (a test doctor --repair or --fix runs with a HOME of its own and builds no native binary; in a lane)
relies on: T-4867 (in a lane: changes setup.py link ownership and uninstall, not paths itself); the gaps child waits for it so the two setup.py edits do not collide
relies on: T-4941 (captured: the state-fallback marker a test leaked into the real XDG folder, and a run.py check that fails a run which changes it): adopt it rather than re-plan it; the static walk cannot see that leak
decision: an inventory is a test module under plugin/tests that parses plugin/lib with ast, never imports a handler to run it, calls no model and reads no real home; a gap found is fixed at its source, never by loosening the guard or the sandbox
decision: a reviewed entry is keyed (file, function) with its reason; a reason may not name a real path, user or host; an entry whose reason starts with GAP is an open hole and fails the build once the gaps child lands
decision: the sandbox moves a real-home write by an env name helpers setUp points into the test tmp, as FOREMAN_NO_LINK keeps the links out, never by patching HOME caller by caller; CODEX_HOME moves the Codex folder as agents._config_dirs already reads it; settings.claude_dir refuses a CLAUDE_CONFIG_DIR outside the home, so the Claude folder and bin links of setup.paths take a Sampo-named env the sandbox sets
decision: a prompt to the model the user configured (claude -p, models.complete) is one reviewed class, listed site by site in its own module so a new one is seen; every other outward text (an HTTP body or query string, a gh or glab write subcommand, a Jira or Linear post) routes through redact_local strictly or is reviewed with a reason
decision: an --out target counts as bound for the repo (the user may point it there); an image or binary write is reviewed as no text; a task-text --out writer is routed, not reviewed
interface: core.redact_local(text, terms) strict (raises on an unreadable list) for anything that leaves the machine; core.redact_display and private_terms_lenient only for local output
interface: helpers.SampoTestCase.setUp is the one place the sandbox env is set; the inventories read helpers.LIB
note: review found a live unrouted outward sink: cost.cmd_pr builds the PR comment body with c.redact only and pr.post sends it through ci._gh pr comment, so a home path or a private term in a task reaches GitHub; the outward child routes it in pr.post before the publish grant is spent
note: gh writes never appear as a bare gh argv at the call site: ci._gh, eco._gh and the pr module import of ci._gh run gh plus their parameters, so the outward walk follows such a wrapper to its callers (pr.post comment, eco._post issue comment, ci rerun)
note: task-text --out writers outside the T-5033 walk: cli handoff --out (task sections, c.redact only), cli.write_card (the title in an SVG) and cost.eval_case (task evidence, c.redact only, meant to be copied into a plugin evals folder); the outroute child routes them before the out child extends the inventory, so the inventory never holds a placeholder entry
note: the gaps child keeps its six files together: the state-write inventory pins the code it checks (state_write_pins.json, ROUTED_NAMES), so a setup.py or modelup.py change without the inventory update turns the tree red; each file change is small
note: a red sandbox test must not write the real home: test_sandbox_home asserts the resolved paths sit under the test folder before it calls any writer
note: setup.paths is also planned for T-4334 child c4 (session start links) and modelup.py for its c1; whichever lands second rebases over the other
note: T-4199 (verb aliases) and T-4203 (failing names last in check --affected) are named in the programme outcome but inventory nothing; they stay queue items, not children
note: fm map does not link the inventories to the lib files they walk, so check --affected misses them; the full sampo check and lane accept run them; widening affected selection is T-4309 work
## Breakdown
[outward] Outside-request sink inventory
type: FEATURE
tier: M
files: plugin/tests/test_outward_sink_inventory.py, plugin/lib/sampo/pr.py
covers: 2
criterion: a test walks plugin/lib with ast and finds every outside request carrying text (a urllib Request or urlopen with data or a query built from a value, a gh or glab write subcommand run directly or through a wrapper such as ci._gh or eco._gh, a Jira or Linear post through eco._tracker) and fails for one neither routed through redact_local nor reviewed with a reason; pr.post sends its body through c.redact_local strictly; a synthetic unrouted POST, a synthetic gh issue create through a wrapper and a stale entry each fail :: python3 plugin/tests/run.py test_outward_sink_inventory
step: write plugin/tests/test_outward_sink_inventory.py: its own AST walk (import aliases, a name assigned from a call) over urllib Request and urlopen with data or a built query; a function whose argv is gh or glab followed by its parameters is a wrapper, and each caller that passes a write subcommand (issue or pr comment or create, api with -f or -F, release create) is a sink; eco._tracker posts; the models.py transport requests are reviewed as the model prompt class that test_prompt_site_inventory lists; REVIEWED keyed (file, function) with a reason
step: run it and classify each site (fixed text, model transport, routed); pr.post routes body through c.redact_local strictly before the publish grant is spent (an unreadable list refuses the post), with a test in the module; any other real unrouted sink is routed in its own module with the scope widening logged

[prompts] Model prompt site inventory
type: FEATURE
tier: M
files: plugin/tests/test_prompt_site_inventory.py
covers: 2
criterion: a test walks plugin/lib with ast and lists every model prompt site keyed (file, function): a call to models.complete or another models entry that sends messages, and a subprocess argv that runs claude with -p; a new site fails until it is listed with a reason, a synthetic new models.complete call and a synthetic claude -p argv are caught, and a stale entry fails :: python3 plugin/tests/run.py test_prompt_site_inventory
step: write plugin/tests/test_prompt_site_inventory.py: find the models entry points that send a prompt (models.complete and the functions that reach its transport), then every call to them through import aliases and every subprocess argv headed claude with -p, including a name bound to the argv list
step: run it, list each site with its reason (the model the user configured; a host named by its profile, never by address), and add the negative controls and the stale-entry check

[outroute] Task-text --out writers route through redact_local
type: FIX
tier: M
files: plugin/lib/sampo/cli.py, plugin/lib/sampo/cost.py, plugin/tests/test_out_redact.py
covers: 3
criterion: a handoff written with --out, a title card written with --out and an eval case folder written with --out carry no home path and no private term from the task text, and an unreadable private-terms list refuses each --out write instead of writing raw text :: python3 plugin/tests/run.py test_out_redact
step: write plugin/tests/test_out_redact.py first: a task whose title, steps and evidence hold a home-shaped path and a private term (the helpers private-term setup), then sampo handoff --out, the title card and evals add --out; each file is free of both, and an unreadable list refuses (red before the fix)
step: route each write through c.redact_local strictly when the target is an --out path: the cli handoff text, cli.write_card title card and the cost.eval_case files; the default state-folder writes may stay lenient

[out] --out targets and close lines in the private-sink inventory
type: FEATURE
tier: M
files: plugin/tests/test_private_sink_inventory.py, plugin/lib/sampo/lanes.py
after: outroute
covers: 3
criterion: the private-sink inventory counts a write to an --out target (args.out, a name bound from it, or a default joined under p.root) as bound for the repo and places the close line (the CHANGELOG write in cli._changelog_line and the commit message in cli._commit_task are seen as routed); every text --out writer is routed or reviewed with a reason, image, archive and binary writes are reviewed as no text, a synthetic unrouted --out write and a close line with its route removed are caught, and UNCLASSIFIED_MAX does not grow :: python3 plugin/tests/run.py test_private_sink_inventory
step: in test_private_sink_inventory.py treat args.out (and a name bound from it) and a default joined under p.root as repo-bound targets; review image, archive and binary writes as no text; add negative controls for an --out write and for a close line without its route
step: run it: the outroute writers show as routed; review each other text --out writer with a reason saying why its text is no task or machine text; one that carries task text is routed in its own module with the scope widening logged; lanes.close_line changes only if the walk cannot see the route at the write

[gaps] Close the sandbox gaps the state-write inventory named
type: FIX
tier: M
files: plugin/lib/sampo/setup.py, plugin/lib/sampo/modelup.py, plugin/tests/helpers.py, plugin/tests/test_sandbox_home.py, plugin/tests/test_state_write_inventory.py, plugin/tests/state_write_pins.json
covers: 4
criterion: under the test sandbox setup.paths names a Claude folder and bin links inside the test folder and modelup.codex_newest defaults to a Codex folder there, so sampo models newest on, setup.fix_model and modelup.codex_newest change only the settings.json and Codex config.toml inside the test folder :: python3 plugin/tests/run.py test_sandbox_home
criterion: the state-write inventory holds no reviewed entry whose reason starts with GAP, and a synthetic GAP entry fails it :: python3 plugin/tests/run.py test_state_write_inventory
step: write plugin/tests/test_sandbox_home.py first: it asserts setup.paths() and the Codex default resolve under self.tmp before it calls any writer, so a red run fails without touching the real home; then it seeds settings.json and config.toml in the test folder and checks fix_model and codex_newest change only those
step: setup.paths takes its Claude folder and bin links from a Sampo-named env, modelup.codex_newest defaults to CODEX_HOME as agents._config_dirs reads it, and helpers.SampoTestCase.setUp points both into the test tmp with the other saved env names
step: in test_state_write_inventory.py add the env names setUp now sets to ROUTED_NAMES, drop the entries and pins the routing makes stale (the two GAP writes among them) from REVIEWED and state_write_pins.json, and add a test that fails any REVIEWED reason starting with GAP
## Integration
criterion: the inventories, the out-writer redaction and the sandbox cleanup order hold together on the merged tree :: python3 plugin/tests/run.py test_guard_option_inventory test_state_write_inventory test_private_sink_inventory test_outward_sink_inventory test_prompt_site_inventory test_out_redact test_helpers_cleanup test_sandbox_home
covers: 1
criterion: the guard suites and the replay corpus stay green with the option inventory in :: python3 plugin/tests/run.py test_guard test_guard_evasions test_guard_exec_vectors
## Children
outward → T-5288  Outside-request sink inventory  (block f22fe409)
prompts → T-5289  Model prompt site inventory  (block 17edda0f)
outroute → T-5290  Task-text --out writers route through redact_local  (block 09221f25)
gaps → T-5291  Close the sandbox gaps the state-write inventory named  (block ed38f26b)
out → T-5292  --out targets and close lines in the private-sink inventory  (block 47598107)
