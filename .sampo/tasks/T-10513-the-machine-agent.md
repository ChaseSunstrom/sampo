---
id: T-10513
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/factory/agent.py, plugin/tests/test_factory_agent.py]
depends_on: [T-10510]
source: user
created: 2026-12-03T19:04:10Z
updated: 2026-12-03T19:04:10Z
asked: derived
parent: T-6407
big_key: c6
big_sig: 6537b5ba
harness_plan: big
---
# The machine agent
## Raw request
> Child c6 of T-6407 (Sampo Factory, self-hosted in one Docker container: organizations, teams, members and…): The machine agent
> CONTEXT: the user, 2026-11-25: "Can we also have full organization management, application deployments, APIs and a beautiful modern web UI that can manage/view everything, sessions across machines, agents able to collaborate and do stuff across machines/git, etc. self hostable in one docker container, basically a code factory"
## Interpretation
T-6407's Design, the interfaces this child touches:
- interface: agent hooks: agent.py runs a tick every 15 s and, for each of the names in agent.HOOKS (collab, deploy), imports sampo.factory.<name> when it exists and calls agent_tick(client, snapshot); a hook never raises into the loop.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the agent enrolls once, sends a snapshot built from live.machine() every tick, keeps posting after the hub is down and back, and calls each hook in HOOKS without raising — verify with `python3 plugin/tests/run.py test_factory_agent`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing tests against an in-process hub: enroll, tick, hub outage then recovery, a raising hook  <- CURRENT
2. [ ] write agent.py (client over urllib with timeouts, state file for the machine token, tick loop, HOOKS)
3. [ ] run the tests
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:04:10Z created
## Follow-ups captured
