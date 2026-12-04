---
id: T-10516
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/factory/collab.py, plugin/tests/test_factory_collab.py]
depends_on: [T-10513]
source: user
created: 2026-12-03T19:04:10Z
updated: 2026-12-03T19:04:10Z
asked: derived
parent: T-6407
big_key: c7
big_sig: 75a6d8d4
harness_plan: big
---
# Cross-machine collaboration: claims view and message relay
## Raw request
> Child c7 of T-6407 (Sampo Factory, self-hosted in one Docker container: organizations, teams, members and…): Cross-machine collaboration: claims view and message relay
> CONTEXT: the user, 2026-11-25: "Can we also have full organization management, application deployments, APIs and a beautiful modern web UI that can manage/view everything, sessions across machines, agents able to collaborate and do stuff across machines/git, etc. self hostable in one docker container, basically a code factory"
## Interpretation
T-6407's Design, the interfaces this child touches:
- none names its files: read T-6407's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] a message posted for a session on machine B is pulled by B's agent and sent to its bus once, and a project's git-ref claims are listed through claims.Claims.list — verify with `python3 plugin/tests/run.py test_factory_collab`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing tests with a fake bus sender and a temporary git repo holding a claim ref  <- CURRENT
2. [ ] write collab.py (threads and inbox tables, routes(), agent_tick)
3. [ ] run the tests
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:04:10Z created
## Follow-ups captured
