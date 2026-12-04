---
id: T-10507
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/factory/api.py, plugin/lib/sampo/factory/events.py, plugin/tests/test_factory_api.py]
depends_on: [T-10506]
source: user
created: 2026-12-03T19:04:09Z
updated: 2026-12-03T19:04:09Z
asked: derived
parent: T-6407
big_key: c3
big_sig: f7cedbb9
harness_plan: big
---
# HTTP server, route tables, errors and the event stream
## Raw request
> Child c3 of T-6407 (Sampo Factory, self-hosted in one Docker container: organizations, teams, members and…): HTTP server, route tables, errors and the event stream
> CONTEXT: the user, 2026-11-25: "Can we also have full organization management, application deployments, APIs and a beautiful modern web UI that can manage/view everything, sessions across machines, agents able to collaborate and do stuff across machines/git, etc. self hostable in one docker container, basically a code factory"
## Interpretation
T-6407's Design, the interfaces this child touches:
- interface: events: table events(seq integer primary key, at, org_id, type, data) in events.py; emit() writes and wakes the stream; GET /api/v1/events is server-sent events with Last-Event-ID replay, scoped to the actor's orgs; types are dotted (machine.online, deploy.finished, task.updated).
## Assumptions (confidence)
## Acceptance criteria
- [ ] a server on port 0 answers /api/v1/health, refuses a request without a token or outside its scope with the error shape, and replays missed events by Last-Event-ID over server-sent events — verify with `python3 plugin/tests/run.py test_factory_api`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing tests over a real socket: health, 401 and 403 shapes, X-Sampo-Api header, 1 MiB limit, SSE replay and org scoping  <- CURRENT
2. [ ] write events.py (events table, emit, stream) and api.py (ThreadingHTTPServer, route table from MODULES, ctx, audit on each write)
3. [ ] run the tests
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:04:09Z created
## Follow-ups captured
