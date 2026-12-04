---
id: T-10562
type: FEATURE
tier: M
status: active
priority: normal
scope: [plugin/lib/sampo/knobs/__init__.py, plugin/lib/sampo/knobs/registry.py, plugin/tests/test_knobs_registry.py]
depends_on: []
source: user
created: 2026-12-03T19:07:50Z
updated: 2026-12-04T01:05:19Z
asked: derived
parent: T-10493
big_key: k1
big_sig: 1ef5f46d
harness_plan: big
builder: 2026-12-04T00:45:45Z
builder_model: haiku
big_base: 52d370569bfbd8255ba6fb6153b03fd5a2ef6b4e
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_6d4234eb-e87-121
lane_branch: worktree-wf_6d4234eb-e87-121
base: 52d370569bfbd8255ba6fb6153b03fd5a2ef6b4e
base_tree: 241c7cf1b43de099d5a28e5842588c15fa7dbaed
predict_minutes: 43
predict_attempts: 1
plan0_at: 2026-12-04T01:00:41Z
plan0_scope: [plugin/lib/sampo/knobs/__init__.py, plugin/lib/sampo/knobs/registry.py, plugin/tests/test_knobs_registry.py]
lane_started: 2026-12-04T01:00:57Z
---
# Setting registry: key, type, default, what it changes
## Raw request
> Child k1 of T-10493 (Granular configuration of everything: every stage, gate, model route, budget, cap,…): Setting registry: key, type, default, what it changes
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10493's Design, the interfaces this child touches:
- note: the code is a PACKAGE, plugin/lib/sampo/knobs/ with an __init__.py that imports nothing (test_docs and test_rename_aliases demand a shim and a MASTER.md bullet for every top-level module of plugin/lib/sampo; a package needs neither). Tests are plugin/tests/test_knobs_*.py, run as python3 plugin/tests/run.py NAME. Stdlib only. Catalogue modules are named cat_*.py in the package and are imported by registry.load_catalog().
## Assumptions (confidence)
## Acceptance criteria
- [ ] the registry registers a key once, refuses a clashing second definition, validates and cleans a value by type (bool, int range, choice, list, secret_ref), names the key and the choices on a bad one, lists keys by area, and loads a sibling module listed in EXTRA_MODULES — verify with `python3 plugin/tests/run.py test_knobs_registry`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing tests: register twice, clash, validate each type, secret_ref accepts a name and refuses a literal that looks like a token, areas(), EXTRA_MODULES load
2. [x] write registry.py (Knob, register, get, all, areas, validate, BadValue, load_catalog, EXTRA_MODULES) and an empty-importing __init__.py
3. [ ] run the tests and the import check  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_knobs_registry` → ✗ exit 1 (never ran: no tests ran) · Ran 0 tests in 7.3s (1 jobs, 16 at a time; slowest: loader._FailedTest 0s; cpu 5.9 s) / FAILED (1 classes: unittest.loader._FailedTest) [ran] [tree d830cf47bede] [world c30dcdb9a4] (2026-12-04T01:02:05Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_knobs_registry` → ✗ exit 1 · Ran 32 tests in 136.1s (5 jobs, 16 at a time; slowest: Register 0s, Areas 0s, Package 0s; cpu 2.7 s; waited 131 s of 136 s wall for a slot (96%), 210 s summed over jobs) / FAILED (5 classes: test_knobs_registry.Validate, test_knobs_registry.Catalog, test_knobs_registry.Register, test_knobs_registry.Areas, test_knobs_registry.Package) [ran] [tree 07db88aebc1c] [world c30dcdb9a4] (2026-12-04T01:05:05Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_knobs_registry` → exit 0 · Ran 32 tests in 7.5s (5 jobs, 16 at a time; slowest: Areas 1s, Register 0s, Validate 0s; cpu 3.6 s) / OK [ran] [tree c6247054563f] [world c30dcdb9a4] (2026-12-04T01:05:19Z)
- (step 2) `nice -n 15 python3 plugin/tests/run.py test_knobs_registry` → exit 0 · Ran 32 tests in 7.5s (5 jobs, 16 at a time; slowest: Areas 1s, Register 0s, Validate 0s; cpu 3.6 s) / OK [ran] [tree c6247054563f] [world c30dcdb9a4] (2026-12-04T01:05:19Z)
## Log
- 2026-12-03T19:07:50Z created
- 2026-12-04T00:45:45Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10562.builder.md
- 2026-12-04T01:00:41Z focused
- 2026-12-04T01:00:41Z predicted from its closes: 43 min, 1 attempt(s)
- 2026-12-04T01:00:51Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-10566 [FEATURE M, planned, 3 steps] The sampo config verb: list, get, set, unset, explain, diff, check
- T-10569 [FEATURE M, planned, 3 steps] The settings page: every setting, its default, what it changes, who wins
- T-10564 [FEATURE M, planned, 3 steps] Catalogue: spend, autonomy, drive and pause
- decision 2026-12-01: T-6625: keep the run-folder import refusal (a python -c or heredoc importing a non-stdlib module the run folder holds, or any cd into it)
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
