---
id: T-10510
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/factory/machines.py, plugin/tests/test_factory_machines.py]
depends_on: [T-10508]
source: user
created: 2026-12-03T19:04:09Z
updated: 2026-12-03T19:04:09Z
asked: derived
parent: T-6407
big_key: c5
big_sig: 17bebf07
harness_plan: big
---
# Machines: enrollment, reports and presence
## Raw request
> Child c5 of T-6407 (Sampo Factory, self-hosted in one Docker container: organizations, teams, members and…): Machines: enrollment, reports and presence
> CONTEXT: the user, 2026-11-25: "Can we also have full organization management, application deployments, APIs and a beautiful modern web UI that can manage/view everything, sessions across machines, agents able to collaborate and do stuff across machines/git, etc. self hostable in one docker container, basically a code factory"
## Interpretation
T-6407's Design, the interfaces this child touches:
- none names its files: read T-6407's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] an enrollment token gives a machine token that can only report; its report lists sessions, lanes and task counts; a machine silent for 90 s reads offline and the change is an event — verify with `python3 plugin/tests/run.py test_factory_machines`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing tests with an injected clock: enroll, report, offline, wrong-scope report refused  <- CURRENT
2. [ ] write machines.py (schema, enroll, report, list, presence, routes())
3. [ ] run the tests
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:04:09Z created
## Follow-ups captured
