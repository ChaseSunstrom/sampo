---
id: T-10511
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/factory/deploy.py, plugin/tests/test_factory_deploy.py]
depends_on: [T-10508]
source: user
created: 2026-12-03T19:04:10Z
updated: 2026-12-03T19:04:10Z
asked: derived
parent: T-6407
big_key: c8
big_sig: eaa91fb9
harness_plan: big
---
# Deployments: environments, gate, state machine, rollback, logs
## Raw request
> Child c8 of T-6407 (Sampo Factory, self-hosted in one Docker container: organizations, teams, members and…): Deployments: environments, gate, state machine, rollback, logs
> CONTEXT: the user, 2026-11-25: "Can we also have full organization management, application deployments, APIs and a beautiful modern web UI that can manage/view everything, sessions across machines, agents able to collaborate and do stuff across machines/git, etc. self hostable in one docker container, basically a code factory"
## Interpretation
T-6407's Design, the interfaces this child touches:
- none names its files: read T-6407's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] a deployment moves queued, gating, building, deploying, live through a FakeRunner, a red gate stops it before build, rollback redeploys the previous live ref, and only the listed status moves are allowed — verify with `python3 plugin/tests/run.py test_factory_deploy`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing tests for each status move, the gate, rollback and the log read with since  <- CURRENT
2. [ ] write deploy.py (schema, state machine, gate hook, routes(), events)
3. [ ] run the tests
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:04:10Z created
## Follow-ups captured
