---
id: T-10519
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/factory/serve.py, plugin/lib/sampo/cli.py, docker/factory/Dockerfile, docker/factory/entrypoint.sh, plugin/tests/test_factory_container.py]
depends_on: [T-10509, T-10517, T-10518]
source: user
created: 2026-12-03T19:04:10Z
updated: 2026-12-03T19:04:10Z
asked: derived
parent: T-6407
big_key: c15
big_sig: ed63f234
harness_plan: big
---
# One container: serve verb, Dockerfile, health check
## Raw request
> Child c15 of T-6407 (Sampo Factory, self-hosted in one Docker container: organizations, teams, members and…): One container: serve verb, Dockerfile, health check
> CONTEXT: the user, 2026-11-25: "Can we also have full organization management, application deployments, APIs and a beautiful modern web UI that can manage/view everything, sessions across machines, agents able to collaborate and do stuff across machines/git, etc. self hostable in one docker container, basically a code factory"
## Interpretation
T-6407's Design, the interfaces this child touches:
- none names its files: read T-6407's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo factory serve starts the hub on one port with state under one data folder and exits cleanly on SIGTERM; the Dockerfile exposes one port and one volume and runs the entrypoint; a restart keeps the data — verify with `python3 plugin/tests/run.py test_factory_container`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing tests: serve in a subprocess on port 0 with a temporary data folder, restart keeps the org, Dockerfile lines (EXPOSE once, VOLUME once, HEALTHCHECK), refusal from security.gate  <- CURRENT
2. [ ] write serve.py, the factory verb in cli.py (serve, agent, token, org list) and docker/factory files
3. [ ] run the tests, then sampo prove --infra on the Dockerfile and one real docker build if docker is present
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:04:10Z created
## Follow-ups captured
