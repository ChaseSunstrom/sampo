---
id: T-10529
type: FEATURE
tier: M
status: active
priority: normal
scope: [plugin/lib/sampo/connectors/__init__.py, plugin/lib/sampo/connectors/registry.py, plugin/lib/sampo/connectors/cmd.py, plugin/lib/sampo/connectors/fake.py, plugin/lib/sampo/cli.py, plugin/tests/test_connectors_registry.py]
depends_on: []
source: user
created: 2026-12-03T19:06:49Z
updated: 2026-12-04T01:04:49Z
asked: derived
parent: T-10492
big_key: c1
big_sig: 23da45c2
harness_plan: big
builder: 2026-12-04T00:44:40Z
builder_model: haiku
big_base: 52d370569bfbd8255ba6fb6153b03fd5a2ef6b4e
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_6d4234eb-e87-118
lane_branch: worktree-wf_6d4234eb-e87-118
base: 52d370569bfbd8255ba6fb6153b03fd5a2ef6b4e
base_tree: 241c7cf1b43de099d5a28e5842588c15fa7dbaed
predict_minutes: 43
predict_attempts: 1
plan0_at: 2026-12-04T00:58:42Z
plan0_scope: [plugin/lib/sampo/connectors/__init__.py, plugin/lib/sampo/connectors/registry.py, plugin/lib/sampo/connectors/cmd.py, plugin/lib/sampo/connectors/fake.py, plugin/lib/sampo/cli.py, plugin/tests/test_connectors_registry.py]
lane_started: 2026-12-04T00:59:00Z
---
# Connector registry, sampo connect verb and a fake connector
## Raw request
> Child c1 of T-10492 (Integrations with many services through one connector layer (chat and messaging, email,…): Connector registry, sampo connect verb and a fake connector
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10492's Design, the interfaces this child touches:
- Package: plugin/lib/sampo/connectors/ (new). One verb: sampo connect, with subcommands. The verb is registered once, in c1; every later child adds its subcommands from its own module, which c1's cmd.py lists in MODULES up front and skips when the module is not there yet, so no later child edits cli.py or cmd.py.
- interface: Connector (registry.py): name, kind, actions (name -> Action(access in read|act|send, params)), config (plain values), secret_refs (names of env vars or secrets.env keys; never values). call(action, args, cfg, env) -> dict is the only thing a kind implements.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a connector kind registers with read, act and send actions, add stores it in connectors.json with secret names and no secret value, sampo connect list and show print it, and an unknown kind or action is refused by name — verify with `python3 plugin/tests/run.py test_connectors_registry`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_audit.py, plugin/lib/sampo/lanes.py, CHANGELOG.md, plugin/lib/sampo/core.py, plugin/tests/test_lanes.py; past FIXes T-6188, T-6677, T-6723, T-6768, T-6845.
## Execution prompt
## Steps
1. [ ] write the failing tests: register the fake kind, add a connector with a secret ref, list and show it, check the stored file holds no secret value, refuse an unknown kind
2. [ ] write registry.py (Connector, Action, register, add, get, list), fake.py (an in-memory kind that records its calls) and cmd.py with MODULES and the connect verb  <- CURRENT
3. [ ] register the verb in cli.py once, beside notify, and run the tests
## Resume here
<!-- auto -->
- 2026-12-04T01:03:25Z step 2/3: write registry.py (Connector, Action, register, add, get, list), fake.py (an in-memory kind that records its calls) and cmd.py with MODULES and the connect verb
- git: worktree-wf_6d4234eb-e87-118; 2 uncommitted: plugin/lib/sampo/connectors/, plugin/tests/test_connectors_registry.py
- touched since last checkpoint: plugin/tests/test_connectors_registry.py, plugin/lib/sampo/connectors/__init__.py, plugin/lib/sampo/connectors/registry.py, plugin/lib/sampo/connectors/fake.py, plugin/lib/sampo/connectors/cmd.py
## Docs impact
## Verification evidence
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_connectors_registry` → ✗ exit 1 · Ran 26 tests in 10.5s (3 jobs, 16 at a time; slowest: Verb 2s, Store 0s, Modules 0s; cpu 4.3 s) / FAILED (2 classes: test_connectors_registry.Store, test_connectors_registry.Verb) [ran] [tree 1a58232d78d2] [world c30dcdb9a4] (2026-12-04T01:04:49Z)
## Log
- 2026-12-03T19:06:49Z created
- 2026-12-04T00:44:40Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10529.builder.md
- 2026-12-04T00:58:42Z focused
- 2026-12-04T00:58:42Z predicted from its closes: 43 min, 1 attempt(s)
- 2026-12-04T00:58:55Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-10530 [FEATURE M, planned, 3 steps] Per-connector, per-action permissions with read and act split
- T-10534 [FEATURE M, planned, 3 steps] Outbox: sends are drafts until a human sends them
- T-10533 [FEATURE M, planned, 3 steps] Generic HTTP and webhook-out connector kind
- decision 2026-12-02: [cites: T-8055 review: a computed word is refused where it can choose what runs] [check: python3 plugin/tests/run.py test_guard_sampo] T-8423 module…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-12-03): plugin/lib/sampo/cli.py; re-ground the plan against them before editing
