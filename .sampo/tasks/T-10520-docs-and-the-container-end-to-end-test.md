---
id: T-10520
type: FEATURE
tier: S
status: planned
priority: normal
scope: [docs/factory.md, MASTER.md, plugin/tests/test_factory_e2e.py]
depends_on: [T-10519]
source: user
created: 2026-12-03T19:04:10Z
updated: 2026-12-03T19:04:10Z
asked: derived
parent: T-6407
big_key: c16
big_sig: 07da11ce
harness_plan: big
---
# Docs and the container end-to-end test
## Raw request
> Child c16 of T-6407 (Sampo Factory, self-hosted in one Docker container: organizations, teams, members and…): Docs and the container end-to-end test
> CONTEXT: the user, 2026-11-25: "Can we also have full organization management, application deployments, APIs and a beautiful modern web UI that can manage/view everything, sessions across machines, agents able to collaborate and do stuff across machines/git, etc. self hostable in one docker container, basically a code factory"
## Interpretation
T-6407's Design, the interfaces this child touches:
- note: the code is a PACKAGE, plugin/lib/sampo/factory/ with an __init__.py that imports nothing: test_rename_aliases and test_docs demand an fm shim and a MASTER.md bullet for every top-level module of plugin/lib/sampo, and a package avoids both. Tests are plugin/tests/test_factory_*.py. Stdlib only, no new dependency.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a hub on a real socket, an agent, a deployment on a fake runner and a provider with usage run end to end, and the docs name every verb and port — verify with `python3 plugin/tests/run.py test_factory_e2e`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the end-to-end test from the children's own helpers  <- CURRENT
2. [ ] write docs/factory.md and the one MASTER.md line for the package
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:04:10Z created
## Follow-ups captured
