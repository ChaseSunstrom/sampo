---
id: T-10508
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/factory/orgs.py, plugin/tests/test_factory_orgs.py]
depends_on: [T-10507]
source: user
created: 2026-12-03T19:04:09Z
updated: 2026-12-03T19:04:09Z
asked: derived
parent: T-6407
big_key: c4
big_sig: 4949d813
harness_plan: big
---
# Organizations, teams, members, roles, projects and repos
## Raw request
> Child c4 of T-6407 (Sampo Factory, self-hosted in one Docker container: organizations, teams, members and…): Organizations, teams, members, roles, projects and repos
> CONTEXT: the user, 2026-11-25: "Can we also have full organization management, application deployments, APIs and a beautiful modern web UI that can manage/view everything, sessions across machines, agents able to collaborate and do stuff across machines/git, etc. self hostable in one docker container, basically a code factory"
## Interpretation
T-6407's Design, the interfaces this child touches:
- none names its files: read T-6407's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] through the API an owner creates an org, a team, a member with a role, a project and a repo; a viewer cannot write; every write is in the audit chain and in the event stream — verify with `python3 plugin/tests/run.py test_factory_orgs`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing tests for the CRUD routes, role limits, the first-owner bootstrap token and the audit and event rows  <- CURRENT
2. [ ] write orgs.py (schema through Store.ensure, routes())
3. [ ] run the tests
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:04:09Z created
## Follow-ups captured
