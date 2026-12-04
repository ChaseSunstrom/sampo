---
id: T-6407
type: FEATURE
tier: HUGE
status: captured
priority: normal
scope: []
depends_on: [T-10505, T-10506, T-10507, T-10508, T-10509, T-10510, T-10511, T-10512, T-10513, T-10514, T-10515, T-10516, T-10517, T-10518, T-10519, T-10520]
source: user
created: 2026-11-25T13:58:53Z
updated: 2026-12-04T00:45:53Z
asked: verbatim
inferred_deps: [T-6403, T-6404, T-6405]
inferred_why: T-6403: named in its request; T-6404: named in its request; T-6405: named in its request
batched_in: T-6640
base_note: Calibration: this plan states Choice 70% where all closes (only 0 FEATURE HUGE) held on the first finish 94% of the time: 24 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
big_branch: big/T-6407
big_cut: 52d370569bfbd8255ba6fb6153b03fd5a2ef6b4e
---
# Sampo Factory, self-hosted in one Docker container: organizations, teams, members and…
## Raw request
> FEATURE: Sampo Factory, self-hosted in one Docker container: organizations, teams, members and roles; projects and repos; sessions and agents across machines (each machine runs a small agent that registers and streams state); agents collaborating across machines over git (claims on refs, T-3321) and the cross-project threads (T-6404); application deployments (build, deploy, roll back, environments, logs) as tasks with gates; a versioned REST + event-stream API with tokens and scopes; and a modern web UI that views and manages all of it (tasks, lanes, trains, sessions, costs, usage per account T-6403, deployments). One image, one volume, one port; auth and audit on every action; security review before any network exposure. Builds on the live page, T-3022/T-3023/T-3024, T-3730, T-6404, T-6405. Plan first (L): a complete-version list and 3+ architectures, then slices.
> CONTEXT: the user, 2026-11-25: "Can we also have full organization management, application deployments, APIs and a beautiful modern web UI that can manage/view everything, sessions across machines, agents able to collaborate and do stuff across machines/git, etc. self hostable in one docker container, basically a code factory"
## Interpretation
Reading 1 (chosen): the user wants a self-hostable code factory: one container holding a hub (organizations, teams, roles, projects, a REST and event API, deployments, provider routing, a web UI) and a small agent each machine runs, so many machines and agents work as one organization; it is a new subsystem built beside the live page, not a rewrite of Sampo. Reading 2 (ruled out): only widen sampo watch --web to list remote boxes over ssh (the conductor remotes): that covers the machines view but none of the organization, API, deployment or container asks the request names. Reading 3 (ruled out): a hosted SaaS: the request says self-hosted in one container.
The steer of 2026-11-25 (integrations with organization accounts, Claude, Codex, OpenRouter, LiteLLM, local, basically everything) makes provider and harness integrations first-class children, not an afterthought.
This was an L capture batched into T-6640 with the phone reply and restyle work; those members landed or parked there. This task is now a HUGE plan split into M children (sampo big expand).
## Assumptions (confidence)
## Acceptance criteria
- [ ] organizations, teams, members, roles, projects and repos live in one SQLite file on one volume, survive a restart, and every write adds a hash-chained audit row
- [ ] every request carries a scoped token; a role maps to scopes; a call outside its scope is refused and the refusal is audited
- [ ] a versioned REST API (/api/v1) and a replayable server-sent event stream expose all of it
- [ ] a small agent on each machine registers with an enrollment token and streams that machine's sessions, lanes and task counts; a silent machine shows offline within 90 s
- [ ] agents on different machines collaborate: git-ref claims (T-3321) are visible per project, and a message sent to a session on another machine reaches its bus
- [ ] application deployments (build, deploy, roll back, environments, logs) run as tasks behind a gate, on docker, compose or systemd targets
- [ ] provider and harness integrations (Anthropic, OpenAI, OpenRouter, LiteLLM, local servers, a generic compatible one) keep keys server-side, report usage and cost per org and project, and route with failover
- [ ] a web UI (phone width and desktop, dark and light) views and manages orgs, machines, sessions, tasks, lanes, trains, costs, usage per account (T-6403), deployments and providers
- [ ] one Docker image, one volume, one port: the container starts, answers a health check and keeps its state across a restart
- [ ] a bind to anything but loopback is refused until a security review record for the current code exists and TLS or a trusted proxy is configured
## Non-goals
## Approach (options → choice → why)
What a complete version has: org model and roles, tokens and audit, REST and event stream, machine agents and registry, cross-machine claims and message relay, deployments with gates and rollback, provider keys and usage and routing, a web UI over all of it, one image, a security review gate before any exposure.
Option 1: a stdlib Python hub (http.server threads, SQLite in WAL mode, one package sampo.factory) plus the same package as the machine agent. Likely outcome: matches the repo (stdlib only, tests run here, one image is python plus git), reuses live.py's host check, claims.py, the bus and models profiles; slower than a compiled server but the load is tens of machines.
Option 2: use what exists: widen sampo watch --web and conductor remotes (ssh) to list many boxes. Likely outcome: cheap, gives a machines view only; no org model, no API tokens, no deployments, no container; ssh fan-out does not stream.
Option 3: do less: ship the API and schema first and the UI later. Fails if the UI is judged part of done: the request names a beautiful web UI that manages everything.
Option 4: an external stack (Postgres, a Node or Go service, a SPA build). Fails if tests must run offline here: no toolchain, large new dependency surface, and the project is stdlib only.
Choice 1 (70%): a stdlib package under plugin/lib/sampo/factory/ (a package, not top-level modules: test_rename_aliases and test_docs demand a shim and a MASTER.md bullet per top-level module), SQLite on the volume, a route table each child extends, a vanilla JS UI in plugin/web/factory/ sharing the live page's tokens.
## Risks and rollback
risk: a network-facing service that holds provider keys and can deploy code: auth, audit and the exposure gate (c14) land before the container (c15) can bind anything but loopback; provider keys are write-only over the API and never logged. Rollback: the whole feature is a new package and web folder; removing them and the factory verb in cli.py restores today's behaviour.
risk: SQLite under many writers: one writer connection, WAL, short transactions; the agent batches state posts.
risk: T-6404 (cross-project threads) is blocked: c7 builds the machine-to-machine message relay and leaves a thread id field, so T-6404 can sit on it later; nothing here waits on it.
risk: T-6640 holds a parked lane for its other members; this plan touches none of its files except cli.py (c15) and the live restyle tokens it only reads.
risk: docker is not available to every gate run: tests use a fake docker (SAMPO_DOCKER, as dockershim does) and parse the Dockerfile; a real image build is one manual proof recorded at close.
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-25T13:58:53Z created
- 2026-11-25T14:02:00Z steer (user 2026-11-25): "and integrations with organizations, claude, codex, openrouter, litellm, local, basically everything": provider and harness integrations are first-class: org accounts (Anthropic/OpenAI org keys, members, spend limits), Claude (Code + API), Codex, OpenRouter, LiteLLM, local servers (Ollama, llama.cpp, vLLM), plus a generic OpenAI/Anthropic-compatible adapter; each with keys stored server-side, usage and cost per org/project, routing and failover between them
- 2026-11-26T01:49:56Z batched into T-6640
- 2026-12-03T19:01:02Z set tier=XL
- 2026-12-03T19:01:06Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-12-03T19:03:51Z set tier=HUGE
- 2026-12-03T19:04:10Z big expand: c1=T-10505, c2=T-10506, c3=T-10507, c4=T-10508, c14=T-10509, c5=T-10510, c8=T-10511, c10=T-10512, c6=T-10513, c11=T-10514, c12=T-10515, c7=T-10516, c9=T-10517, c13=T-10518, c15=T-10519, c16=T-10520
## Follow-ups captured
## Design
note: Done = one container runs the hub (orgs, tokens, API, events, machines, collaboration, deployments, providers, UI) on one port with state in one SQLite file on one volume; each machine runs the same package as an agent; nothing is reachable beyond loopback until the security gate passes.
note: existing, reused and not copied: live.py (host and Forwarded checks, one-time token to cookie, strict CSP, machine() the per-machine snapshot the agent sends), claims.py (T-3321 git-ref claims: Claims.take, release, renew, list, fleet), bus.py (conductor sessions, remotes, send), models.py (provider profiles), cost.py (usage and the T-6403 account pool), dockershim.py (docker via SAMPO_DOCKER, tests point it at a fake).
note: the code is a PACKAGE, plugin/lib/sampo/factory/ with an __init__.py that imports nothing: test_rename_aliases and test_docs demand an fm shim and a MASTER.md bullet for every top-level module of plugin/lib/sampo, and a package avoids both. Tests are plugin/tests/test_factory_*.py. Stdlib only, no new dependency.
note: companions: the web page is plugin/web/factory/ (index.html, factory.css, factory.js), served by the hub under the same strict CSP as the live page; it reads the live page's color tokens and changes nothing in plugin/web/live. The docker files live in docker/factory/.
note: later children never edit an earlier child's file: they reach it through the interfaces below (route tables, Store.ensure, agent hooks). One owner per file.
interface: store.Store(path): sqlite3 in WAL mode, foreign keys on, one writer lock; Store.ensure(module, version, sql) applies a module's schema once and records it; Store.tx() is a context manager; Store.audit(actor, action, target, detail) appends a row whose hash covers the previous row; Store.verify_chain() returns (ok, first_bad_row); ids are 12-character lowercase base32 strings from secrets.
interface: authz.ROLES = owner, admin, maintainer, member, viewer, each a set of scope strings of the form resource:verb (orgs:read, orgs:write, projects:write, machines:report, deploy:run, providers:write, tokens:admin); authz.issue(store, member_id, scopes, ttl) returns the secret once, stored as an scrypt hash; authz.authenticate(store, authorization_header) returns an Actor(member_id, org_id, scopes) or raises Denied; Actor.can(scope, org_id=None).
interface: api route tables: every module under sampo.factory that serves HTTP defines routes() -> list of (method, pattern, scope, handler); pattern like /api/v1/orgs/{org}/projects; handler(ctx, params, body) -> (status, json-able body); ctx has store, actor, audit(action, target, detail) and emit(event_type, data). api.MODULES names the route modules in order (orgs, machines, collab, deploy, providers, usage); a name whose module is not there yet is skipped, so children land in any order.
interface: events: table events(seq integer primary key, at, org_id, type, data) in events.py; emit() writes and wakes the stream; GET /api/v1/events is server-sent events with Last-Event-ID replay, scoped to the actor's orgs; types are dotted (machine.online, deploy.finished, task.updated).
interface: errors are {"error": {"code": "scope_missing", "message": "..."}} with the right status; every response carries X-Sampo-Api: 1; a request over 1 MiB is refused.
interface: machines: POST /api/v1/enroll {enrollment_token, name} returns a machine token with only machines:report; POST /api/v1/machines/{id}/report {sessions, lanes, tasks, usage, at} stores the latest state per machine; a machine with no report for 90 s is offline (computed on read, an event on the change).
interface: agent hooks: agent.py runs a tick every 15 s and, for each of the names in agent.HOOKS (collab, deploy), imports sampo.factory.<name> when it exists and calls agent_tick(client, snapshot); a hook never raises into the loop.
interface: collab: POST /api/v1/threads/{id}/messages {to_machine, to_session, text}; an agent pulls GET /api/v1/machines/{id}/inbox?after=SEQ and delivers each line to its local bus (bus send); claims are read through claims.Claims.list against the project repo remote and shown per project, never taken by the hub.
interface: deploy: environments(project, name, target_kind, target_ref), deployments(id, project, env, ref, status, gate, log); status moves queued, gating, building, deploying, live, failed, rolled_back and nothing else; a Runner has build(spec), deploy(spec), rollback(spec), logs(spec, since) and kinds docker, compose, systemd; tests use FakeRunner and SAMPO_DOCKER pointed at a fake binary.
interface: providers: write-only keys, stored 0600 in the volume's keys/ folder by key id and never returned, logged or put in the database; kinds anthropic, openai, openrouter, litellm, ollama, llamacpp, vllm, compatible; usage rows (org, project, provider, model, tokens_in, tokens_out, cost_usd, at); routing.choose(org, project, need) returns an ordered list and routing.failover(chain, failed) the next.
interface: security: security.gate(bind, config, root) returns ok or the list of reasons; a non-loopback bind needs tls or a trusted proxy setting and a review record docs/factory-security.md whose recorded code id equals the current factory tree id; security.headers() and a per-token rate limit apply to every response.
decision: SQLite and the standard library http.server, not a web framework or Postgres: the repo is stdlib only and the load is tens of machines; revisit when a measure says otherwise.
decision: a role grants scopes; a token carries a subset of its member's scopes; a machine token carries only machines:report. No sessions in a cookie for the API; the UI keeps its token in memory plus an HttpOnly cookie swap as the live page does.
decision: the hub never takes git claims and never runs a member's commands: it shows claims and relays messages, and an agent acts on its own machine only. Deployment steps run on the machine a target names (an agent hook) or in the hub container for docker targets it owns.
decision: key material at rest is the 0600 file; encrypting it is a non-goal, named in the security review.
## Breakdown
[c1] Store: one SQLite file, schema registry, hash-chained audit
type: FEATURE
tier: M
files: plugin/lib/sampo/factory/__init__.py, plugin/lib/sampo/factory/store.py, plugin/tests/test_factory_store.py
covers: 1
criterion: Store reopens the file with its rows, ensure() applies a module schema once, and audit rows chain so a changed row is named by verify_chain :: python3 plugin/tests/run.py test_factory_store
step: write the failing tests: persistence across reopen, ensure idempotent, audit chain intact then broken by editing one row
step: write store.py (Store, ensure, tx, audit, verify_chain, id helper) and an empty-importing __init__.py
step: run the tests and the package import check

[c2] Roles, scopes and scoped tokens
type: FEATURE
tier: M
files: plugin/lib/sampo/factory/authz.py, plugin/tests/test_factory_authz.py
after: c1
covers: 2
criterion: a token issued for a member authenticates, a wrong or expired one is refused, a call outside the role's scopes is denied, and every denial adds an audit row :: python3 plugin/tests/run.py test_factory_authz
step: write the failing tests for issue, authenticate, expiry, role-to-scope table, Actor.can and the audited denial
step: write authz.py with the scrypt-hashed token table (ensure) and the ROLES table
step: run the tests

[c3] HTTP server, route tables, errors and the event stream
type: FEATURE
tier: M
files: plugin/lib/sampo/factory/api.py, plugin/lib/sampo/factory/events.py, plugin/tests/test_factory_api.py
after: c2
covers: 3
criterion: a server on port 0 answers /api/v1/health, refuses a request without a token or outside its scope with the error shape, and replays missed events by Last-Event-ID over server-sent events :: python3 plugin/tests/run.py test_factory_api
step: write the failing tests over a real socket: health, 401 and 403 shapes, X-Sampo-Api header, 1 MiB limit, SSE replay and org scoping
step: write events.py (events table, emit, stream) and api.py (ThreadingHTTPServer, route table from MODULES, ctx, audit on each write)
step: run the tests

[c4] Organizations, teams, members, roles, projects and repos
type: FEATURE
tier: M
files: plugin/lib/sampo/factory/orgs.py, plugin/tests/test_factory_orgs.py
after: c3
covers: 1
criterion: through the API an owner creates an org, a team, a member with a role, a project and a repo; a viewer cannot write; every write is in the audit chain and in the event stream :: python3 plugin/tests/run.py test_factory_orgs
step: write the failing tests for the CRUD routes, role limits, the first-owner bootstrap token and the audit and event rows
step: write orgs.py (schema through Store.ensure, routes())
step: run the tests

[c5] Machines: enrollment, reports and presence
type: FEATURE
tier: M
files: plugin/lib/sampo/factory/machines.py, plugin/tests/test_factory_machines.py
after: c4
covers: 4
criterion: an enrollment token gives a machine token that can only report; its report lists sessions, lanes and task counts; a machine silent for 90 s reads offline and the change is an event :: python3 plugin/tests/run.py test_factory_machines
step: write the failing tests with an injected clock: enroll, report, offline, wrong-scope report refused
step: write machines.py (schema, enroll, report, list, presence, routes())
step: run the tests

[c6] The machine agent
type: FEATURE
tier: M
files: plugin/lib/sampo/factory/agent.py, plugin/tests/test_factory_agent.py
after: c5
covers: 4
criterion: the agent enrolls once, sends a snapshot built from live.machine() every tick, keeps posting after the hub is down and back, and calls each hook in HOOKS without raising :: python3 plugin/tests/run.py test_factory_agent
step: write the failing tests against an in-process hub: enroll, tick, hub outage then recovery, a raising hook
step: write agent.py (client over urllib with timeouts, state file for the machine token, tick loop, HOOKS)
step: run the tests

[c7] Cross-machine collaboration: claims view and message relay
type: FEATURE
tier: M
files: plugin/lib/sampo/factory/collab.py, plugin/tests/test_factory_collab.py
after: c6
covers: 5
criterion: a message posted for a session on machine B is pulled by B's agent and sent to its bus once, and a project's git-ref claims are listed through claims.Claims.list :: python3 plugin/tests/run.py test_factory_collab
step: write the failing tests with a fake bus sender and a temporary git repo holding a claim ref
step: write collab.py (threads and inbox tables, routes(), agent_tick)
step: run the tests

[c8] Deployments: environments, gate, state machine, rollback, logs
type: FEATURE
tier: M
files: plugin/lib/sampo/factory/deploy.py, plugin/tests/test_factory_deploy.py
after: c4
covers: 6
criterion: a deployment moves queued, gating, building, deploying, live through a FakeRunner, a red gate stops it before build, rollback redeploys the previous live ref, and only the listed status moves are allowed :: python3 plugin/tests/run.py test_factory_deploy
step: write the failing tests for each status move, the gate, rollback and the log read with since
step: write deploy.py (schema, state machine, gate hook, routes(), events)
step: run the tests

[c9] Deployment targets: docker, compose and systemd runners
type: FEATURE
tier: M
files: plugin/lib/sampo/factory/targets.py, plugin/tests/test_factory_targets.py
after: c8, c6
covers: 6
criterion: each runner builds the exact docker, docker compose or systemctl command lines for build, deploy, rollback and logs, runs them through SAMPO_DOCKER or a fake, and the agent hook runs a queued deployment on its machine :: python3 plugin/tests/run.py test_factory_targets
step: write the failing tests that record the command lines of a fake docker and systemctl
step: write targets.py (Runner kinds, command builders, agent_tick for deploy jobs)
step: run the tests

[c10] Providers and harness integrations with server-side keys
type: FEATURE
tier: M
files: plugin/lib/sampo/factory/providers.py, plugin/tests/test_factory_providers.py
after: c4
covers: 7
criterion: a provider of each kind is created per org, its key is stored 0600 outside the database, no API response or log line ever shows it, and a health probe uses a stand-in server :: python3 plugin/tests/run.py test_factory_providers
step: write the failing tests including a scan of responses, the audit rows and the database for the key text
step: write providers.py (schema, key files, kinds table, probe, routes())
step: run the tests

[c11] Usage, cost per org and project, routing and failover
type: FEATURE
tier: M
files: plugin/lib/sampo/factory/usage.py, plugin/lib/sampo/factory/routing.py, plugin/tests/test_factory_usage.py
after: c10, c5
covers: 7
criterion: usage rows from machine reports roll up per org, project, provider and account, and routing.failover moves to the next provider when one fails and respects a spend cap :: python3 plugin/tests/run.py test_factory_usage
step: write the failing tests for rollups, the T-6403 account field, choose order and failover with a cap
step: write usage.py (schema, record from reports, rollups, routes()) and routing.py
step: run the tests

[c12] Web UI shell: sign-in, navigation, organizations and machines
type: FEATURE
tier: M
files: plugin/web/factory/index.html, plugin/web/factory/factory.css, plugin/web/factory/factory.js, plugin/tests/test_factory_ui.py
after: c4, c5
covers: 8
criterion: the page loads under the strict CSP with no console error at 1280 and 390 wide in both themes, signs in with a token, and shows an org tree and the machine list from a stand-in API :: python3 plugin/tests/run.py test_factory_ui
step: write the failing page tests with headless_chrome from helpers, against a stand-in API and the live page's tokens
step: write index.html, factory.css and factory.js (token sign-in, router, orgs and machines views, event stream with reconnect)
step: check screenshots in both themes at both widths and fix what looks wrong

[c13] Web UI views: sessions, tasks, lanes, trains, costs, deployments, providers
type: FEATURE
tier: M
files: plugin/web/factory/views.js, plugin/web/factory/charts.js, plugin/tests/test_factory_ui_views.py
after: c12, c7, c9, c11
covers: 8
criterion: each view renders from a stand-in API with real-shaped data, deployments can be started and rolled back and a provider added from the page, with no console error at both widths :: python3 plugin/tests/run.py test_factory_ui_views
step: write the failing page tests for each view and each action
step: write views.js and charts.js (the cost chart from usage rollups) and register them from factory.js through its view table
step: check screenshots in both themes at both widths

[c14] Security: exposure gate, headers, rate limit, review record
type: SECURITY
tier: M
files: plugin/lib/sampo/factory/security.py, docs/factory-security.md, plugin/tests/test_factory_security.py
after: c3
covers: 10, 2
criterion: gate() refuses a non-loopback bind without tls or a trusted proxy and without a review record matching the current factory tree id, passes with both, and the headers and per-token rate limit hold :: python3 plugin/tests/run.py test_factory_security
step: write the failing tests: refusal reasons, pass case, header set, rate limit, audit chain tamper detected
step: write security.py and the review record docs/factory-security.md (threat model, checks run, code id)
step: run the tests

[c15] One container: serve verb, Dockerfile, health check
type: FEATURE
tier: M
files: plugin/lib/sampo/factory/serve.py, plugin/lib/sampo/cli.py, docker/factory/Dockerfile, docker/factory/entrypoint.sh, plugin/tests/test_factory_container.py
after: c14, c13, c9
covers: 9
criterion: sampo factory serve starts the hub on one port with state under one data folder and exits cleanly on SIGTERM; the Dockerfile exposes one port and one volume and runs the entrypoint; a restart keeps the data :: python3 plugin/tests/run.py test_factory_container
step: write the failing tests: serve in a subprocess on port 0 with a temporary data folder, restart keeps the org, Dockerfile lines (EXPOSE once, VOLUME once, HEALTHCHECK), refusal from security.gate
step: write serve.py, the factory verb in cli.py (serve, agent, token, org list) and docker/factory files
step: run the tests, then sampo prove --infra on the Dockerfile and one real docker build if docker is present

[c16] Docs and the container end-to-end test
type: FEATURE
tier: S
files: docs/factory.md, MASTER.md, plugin/tests/test_factory_e2e.py
after: c15
covers: 9
criterion: a hub on a real socket, an agent, a deployment on a fake runner and a provider with usage run end to end, and the docs name every verb and port :: python3 plugin/tests/run.py test_factory_e2e
step: write the end-to-end test from the children's own helpers
step: write docs/factory.md and the one MASTER.md line for the package
## Integration
criterion: the whole factory runs end to end over a real socket: org, token, enrolled agent, report, deployment, provider usage, event replay :: python3 plugin/tests/run.py test_factory_e2e
covers: 1, 4, 9
criterion: the repo's doc and alias tests still pass with the new package and web folder :: python3 plugin/tests/run.py test_docs test_rename_aliases
## Children
c1 → T-10505  Store: one SQLite file, schema registry, hash-chained audit  (block 24312df9)
c2 → T-10506  Roles, scopes and scoped tokens  (block e78738b9)
c3 → T-10507  HTTP server, route tables, errors and the event stream  (block f7cedbb9)
c4 → T-10508  Organizations, teams, members, roles, projects and repos  (block 4949d813)
c14 → T-10509  Security: exposure gate, headers, rate limit, review record  (block 52376889)
c5 → T-10510  Machines: enrollment, reports and presence  (block 17bebf07)
c8 → T-10511  Deployments: environments, gate, state machine, rollback, l…  (block eaa91fb9)
c10 → T-10512  Providers and harness integrations with server-side keys  (block 80ea856b)
c6 → T-10513  The machine agent  (block 6537b5ba)
c11 → T-10514  Usage, cost per org and project, routing and failover  (block 8d480f7a)
c12 → T-10515  Web UI shell: sign-in, navigation, organizations and machin…  (block f24f013e)
c7 → T-10516  Cross-machine collaboration: claims view and message relay  (block 75a6d8d4)
c9 → T-10517  Deployment targets: docker, compose and systemd runners  (block 62508b65)
c13 → T-10518  Web UI views: sessions, tasks, lanes, trains, costs, deploy…  (block da3bd4c5)
c15 → T-10519  One container: serve verb, Dockerfile, health check  (block ed63f234)
c16 → T-10520  Docs and the container end-to-end test  (block 07da11ce)
