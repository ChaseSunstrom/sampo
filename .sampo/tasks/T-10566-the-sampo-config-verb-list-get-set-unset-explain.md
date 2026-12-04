---
id: T-10566
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/knobs/cli.py, plugin/lib/sampo/cli.py, docs/config.md, MASTER.md, plugin/tests/test_knobs_cli.py]
depends_on: [T-10563, T-10564]
source: user
created: 2026-12-03T19:07:51Z
updated: 2026-12-03T19:07:51Z
asked: derived
parent: T-10493
big_key: k4
big_sig: e464d8ea
harness_plan: big
---
# The sampo config verb: list, get, set, unset, explain, diff, check
## Raw request
> Child k4 of T-10493 (Granular configuration of everything: every stage, gate, model route, budget, cap,…): The sampo config verb: list, get, set, unset, explain, diff, check
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10493's Design, the interfaces this child touches:
- note: the code is a PACKAGE, plugin/lib/sampo/knobs/ with an __init__.py that imports nothing (test_docs and test_rename_aliases demand a shim and a MASTER.md bullet for every top-level module of plugin/lib/sampo; a package needs neither). Tests are plugin/tests/test_knobs_*.py, run as python3 plugin/tests/run.py NAME. Stdlib only. Catalogue modules are named cat_*.py in the package and are imported by registry.load_catalog().
- interface: cli: knobs/cli.py main(args) behind one verb sampo config (list [AREA], get KEY, set KEY VALUE --layer L, unset, explain KEY, diff, check) with --json; later children add subcommands by adding to cli.COMMANDS in their own file and wait on the one that owns cli.py.
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo config list shows each key with value, default and layer; set at project and task layers then explain shows both and the winner; diff lists only keys that differ from the default; a bad value exits non-zero naming the choices; a secret_ref prints its name only — verify with `python3 plugin/tests/run.py test_knobs_cli`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing tests that run the verb in a scratch home (bin/fm as the helpers do) for each subcommand and --json  <- CURRENT
2. [ ] write knobs/cli.py (COMMANDS table, main) and register the verb in cli.py in one small hunk; add docs/config.md and the MASTER.md bullet
3. [ ] run the tests and test_docs
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:07:51Z created
## Follow-ups captured
