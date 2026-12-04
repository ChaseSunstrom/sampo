---
id: T-10517
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/factory/targets.py, plugin/tests/test_factory_targets.py]
depends_on: [T-10511, T-10513]
source: user
created: 2026-12-03T19:04:10Z
updated: 2026-12-03T19:04:10Z
asked: derived
parent: T-6407
big_key: c9
big_sig: 62508b65
harness_plan: big
---
# Deployment targets: docker, compose and systemd runners
## Raw request
> Child c9 of T-6407 (Sampo Factory, self-hosted in one Docker container: organizations, teams, members and…): Deployment targets: docker, compose and systemd runners
> CONTEXT: the user, 2026-11-25: "Can we also have full organization management, application deployments, APIs and a beautiful modern web UI that can manage/view everything, sessions across machines, agents able to collaborate and do stuff across machines/git, etc. self hostable in one docker container, basically a code factory"
## Interpretation
T-6407's Design, the interfaces this child touches:
- none names its files: read T-6407's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] each runner builds the exact docker, docker compose or systemctl command lines for build, deploy, rollback and logs, runs them through SAMPO_DOCKER or a fake, and the agent hook runs a queued deployment on its machine — verify with `python3 plugin/tests/run.py test_factory_targets`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing tests that record the command lines of a fake docker and systemctl  <- CURRENT
2. [ ] write targets.py (Runner kinds, command builders, agent_tick for deploy jobs)
3. [ ] run the tests
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:04:10Z created
## Follow-ups captured
