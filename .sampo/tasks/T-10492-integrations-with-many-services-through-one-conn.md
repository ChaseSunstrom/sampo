---
id: T-10492
type: FEATURE
tier: XL
status: captured
priority: normal
scope: []
depends_on: [T-10529, T-10530, T-10531, T-10532, T-10533, T-10534, T-10535, T-10536, T-10537, T-10538, T-10539, T-10540, T-10541]
source: user
created: 2026-12-03T19:01:12Z
updated: 2026-12-04T00:44:15Z
asked: verbatim
big_branch: big/T-10492
big_cut: 52d370569bfbd8255ba6fb6153b03fd5a2ef6b4e
---
# Integrations with many services through one connector layer (chat and messaging, email,…
## Raw request
> FEATURE: Integrations with many services through one connector layer (chat and messaging, email, calendar, issue trackers, docs, storage, CI, webhooks in and out, MCP servers): each connector registered, permissioned and testable, usable by any task
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a connector is registered with its kind, its actions (each marked read, act or send) and its config, listed and shown by sampo connect, and no secret value is ever stored: only the name of where to read it
- [ ] who may call which action is set per connector, per action and per task or role; deny wins and a read grant never gives act or send
- [ ] every call goes through one gateway that checks permission, applies the action's mode (auto, ask first, notify after, off), redacts secrets, enforces a timeout and writes one ledger event
- [ ] messages to people (chat, email) are drafts until a human sends them, unless the action's mode is auto
- [ ] a task finish or block is delivered to a chat or webhook connector, not only to a shell command
- [ ] generic HTTP and webhook-out, MCP servers, and ready definitions for chat, issue trackers, mail, calendar, docs, storage and CI exist as connectors, each tested against a fake and never a real service
- [ ] an inbound webhook, authenticated and replay-safe, becomes a captured task
- [ ] any task or agent can use a granted connector (CLI and MCP tool), a connector can be tested in dry-run, and its recent calls are listed
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:01:12Z created
- 2026-12-03T19:05:07Z set tier=XL
- 2026-12-03T19:05:08Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-12-03T19:06:50Z big expand: c1=T-10529, c2=T-10530, c3=T-10531, c8=T-10532, c4=T-10533, c6=T-10534, c7=T-10535, c13=T-10536, c5=T-10537, c9=T-10538, c10=T-10539, c11=T-10540, c12=T-10541
## Follow-ups captured
## Design
Goal: one connector layer so Sampo can reach many services (chat and messaging, email, calendar, issue trackers, docs, storage, CI, webhooks in and out, MCP servers) without code-specific assumptions. Every connector is registered, permissioned and testable, and any task can use one. The user can set each action to run by itself, ask first, or notify after.

What exists and is reused (not rebuilt): plugins.py (find and install Claude Code plugins; stays the way to add a whole plugin), mcp.py (Sampo as a read-only MCP server; the new layer is the client side and adds one guarded tool), serve.py _notify (the one user command for run messages, with its delivery result in meta and the doctor check; kept working, then also routed through connectors), orders.py (standing orders that capture tasks; inbound events end in the same capture call), grants.py and the guard categories (the ask path for outward actions), secrets.py (scan and redaction; connectors reuse it), doors.py (one-way versus two-way steps), ledger (events per call), settings.py (settings page; connector settings are named so it can show them). Sampo has no connector layer of its own today (research-general.md section 3).

Package: plugin/lib/sampo/connectors/ (new). One verb: sampo connect, with subcommands. The verb is registered once, in c1; every later child adds its subcommands from its own module, which c1's cmd.py lists in MODULES up front and skips when the module is not there yet, so no later child edits cli.py or cmd.py.

interface: Connector (registry.py): name, kind, actions (name -> Action(access in read|act|send, params)), config (plain values), secret_refs (names of env vars or secrets.env keys; never values). call(action, args, cfg, env) -> dict is the only thing a kind implements.
interface: registry.register(kind_cls), registry.get(project, name), registry.add(project, name, kind, config), registry.list(project). Stored in connectors.json in the project state dir.
interface: perms.allowed(project, connector, action, actor) -> allow, ask or deny; deny wins; a read grant never gives act or send; actor is a task id, a role name or "user".
interface: gateway.call(project, connector, action, args, actor, dry_run=False) -> Result(status in done|pending|denied|draft|failed, data, event_id). The only door to a service: permission, then the action's mode, then redaction, timeout, ledger event.
interface: modes per action: auto, ask, notify (run, then tell), off. Default for read is auto, for act is ask, for send is draft.
interface: outbox (outbox.py): a send action in draft mode is stored as a draft; a human sends or discards it with sampo connect outbox; only then does the service see it.
decision: connectors are tested against fakes only (a local http.server or a stdio script under plugin/tests/fixtures/); no test uses the network or a real service.
decision: a secret value is never written to connectors.json, the ledger, a brief or a log; only the name of where to read it. A missing secret is a named, refused call.
decision: outbound hosts are an allowlist per connector; loopback and private addresses are refused unless the connector says so, so a task cannot turn a connector into a way into the local network.
decision: a connector has one definition and one test: adding a service means a small module with a kind, its actions and its fake, not edits to the gateway.

Boundaries with the sibling features (this task names them and depends on them, it does not build them):
- T-10494 (a human in the loop at any point): owns how an ask reaches a person (terminal, page, phone, chat) and the stage-by-stage auto, ask, notify and off settings. Here only the per-action mode of a connector call exists, and the gateway takes an asker function; the default asker queues a grant-style row in the brief, which T-10494 later replaces with its delivery. Messages to chat are sent through the connectors built here.
- T-10493 (granular configuration of everything): owns layering (global, organization, project, task) and the one settings page. Here connector settings sit in one file with named keys and defaults so that page can list them; no layering is built here.
- T-10491 (Sampo beyond code): owns non-code task types and their proofs. Here a task can call a granted connector; what a research or document task must prove is T-10491's.
- T-6407 (Sampo Factory) and T-4311 (other machines): own organizations, roles across machines, LLM provider and harness integrations (Anthropic, OpenAI, OpenRouter, LiteLLM, local) and getting a change to other boxes. Service connectors here are per project and per machine; an organization tier that only tightens them is T-6407's. LLM providers are not connectors in this feature.
## Breakdown
[c1] Connector registry, sampo connect verb and a fake connector
type: FEATURE
tier: M
files: plugin/lib/sampo/connectors/__init__.py, plugin/lib/sampo/connectors/registry.py, plugin/lib/sampo/connectors/cmd.py, plugin/lib/sampo/connectors/fake.py, plugin/lib/sampo/cli.py, plugin/tests/test_connectors_registry.py
covers: 1
criterion: a connector kind registers with read, act and send actions, add stores it in connectors.json with secret names and no secret value, sampo connect list and show print it, and an unknown kind or action is refused by name :: python3 plugin/tests/run.py test_connectors_registry
step: write the failing tests: register the fake kind, add a connector with a secret ref, list and show it, check the stored file holds no secret value, refuse an unknown kind
step: write registry.py (Connector, Action, register, add, get, list), fake.py (an in-memory kind that records its calls) and cmd.py with MODULES and the connect verb
step: register the verb in cli.py once, beside notify, and run the tests

[c2] Per-connector, per-action permissions with read and act split
type: FEATURE
tier: M
files: plugin/lib/sampo/connectors/perms.py, plugin/tests/test_connectors_perms.py
after: c1
covers: 2
criterion: allowed() answers allow, ask or deny per connector, action and actor; deny wins over allow; a read grant never lets act or send through; a missing secret is a named refusal :: python3 plugin/tests/run.py test_connectors_perms
step: write the failing tests for the rule table: read-only grant, act denied, deny over allow, a role and a task id, missing secret
step: write perms.py (rules stored under the connector in connectors.json, allowed, grant, revoke) and the sampo connect allow, deny and who subcommands
step: run the tests

[c3] The call gateway: modes, redaction, timeout and ledger event
type: FEATURE
tier: M
files: plugin/lib/sampo/connectors/gateway.py, plugin/tests/test_connectors_gateway.py
after: c2
covers: 3
criterion: gateway.call runs an allowed read at once, holds an act in ask mode as pending and runs it after a yes, runs and then notifies in notify mode, refuses in off mode and when denied, redacts secrets in every result and log line, kills a call past its timeout, and writes one ledger event per call :: python3 plugin/tests/run.py test_connectors_gateway
step: write the failing tests with the fake connector for each mode, the denial, a secret in a result, a hung call and the ledger event
step: write gateway.py (call, Result, the asker hook with a default that queues a grant-style row, timeout, redaction through secrets.py) and sampo connect call
step: run the tests

[c4] Generic HTTP and webhook-out connector kind
type: FEATURE
tier: M
files: plugin/lib/sampo/connectors/http.py, plugin/tests/fixtures/fake_http_service.py, plugin/tests/test_connectors_http.py
after: c3
covers: 6
criterion: an http connector sends a GET or POST with a header token read from its secret ref to an allowlisted host on a local fake, refuses a host off the list and a loopback or private address unless allowed, caps the body and redirects, and never puts the token in a log or result :: python3 plugin/tests/run.py test_connectors_http
step: write the failing tests against the local fake: allowed call, off-list host, private address, token never echoed, oversize body
step: write http.py (kind, actions get as read and post as send, allowlist, size caps, no cross-host redirect) and the fake service fixture
step: run the tests

[c5] Task finish and block messages go through connectors
type: FEATURE
tier: M
files: plugin/lib/sampo/serve.py, plugin/tests/test_connectors_notify.py
after: c4
covers: 5
criterion: a task finish or block is delivered through the connectors set as notify targets in addition to the notify command, a failing connector is recorded in meta for the doctor and never stops the run, and with no targets the old command path is unchanged :: python3 plugin/tests/run.py test_connectors_notify
step: write the failing tests: a target connector on the fake http service receives the message, a dead one is counted and the run goes on, the old notify test still passes
step: extend serve._notify to call the gateway for each target (sampo connect notify-to NAME, kept in meta) without changing its signature
step: run this test and test_notify_delivery

[c6] Outbox: sends are drafts until a human sends them
type: FEATURE
tier: M
files: plugin/lib/sampo/connectors/outbox.py, plugin/tests/test_connectors_outbox.py
after: c3
covers: 4
criterion: a send action in draft mode lands in the outbox and nothing reaches the fake service; sampo connect outbox list shows it, send delivers it once, discard drops it, and a send action set to auto delivers at once :: python3 plugin/tests/run.py test_connectors_outbox
step: write the failing tests: draft held, list, send once and not twice, discard, auto mode, a draft edited before sending
step: write outbox.py (store under the project state dir, hook for the gateway's send path, the outbox subcommands)
step: run the tests

[c7] MCP servers as connectors (stdio client)
type: FEATURE
tier: M
files: plugin/lib/sampo/connectors/mcpclient.py, plugin/tests/fixtures/fake_mcp_server.py, plugin/tests/test_connectors_mcpclient.py
after: c3
covers: 6
criterion: an mcp connector starts a stdio server from its configured command, lists its tools as actions, treats an unclassified tool as act, runs a tool through the gateway, and stops the server on timeout :: python3 plugin/tests/run.py test_connectors_mcpclient
step: write the failing tests against the fake server script: tools listed, read and act classes from the config map, a call, a hung server killed
step: write mcpclient.py (JSON-RPC over stdio, initialize, tools/list, tools/call, kind registration) and the fake server fixture
step: run the tests

[c8] Inbound webhooks become captured tasks
type: FEATURE
tier: M
files: plugin/lib/sampo/connectors/inbound.py, plugin/tests/test_connectors_inbound.py
after: c2
covers: 7
criterion: sampo connect listen on port 0 accepts a POST with a valid HMAC signature and a fresh timestamp and captures a task from the mapped fields, and refuses a bad signature, a replayed or old request and a body over the cap, each with a ledger line :: python3 plugin/tests/run.py test_connectors_inbound
step: write the failing tests over a real socket: valid, bad signature, replay, stale time, oversize, an unmapped route
step: write inbound.py (loopback server, HMAC check with the secret ref, replay window, route-to-capture map, rate cap) calling the same capture the orders use
step: run the tests

[c9] Chat and issue tracker connector definitions
type: FEATURE
tier: M
files: plugin/lib/sampo/connectors/chat.py, plugin/lib/sampo/connectors/issues.py, plugin/tests/fixtures/fake_chat_issues.py, plugin/tests/test_connectors_chat_issues.py
after: c4, c6
covers: 6
criterion: a chat connector lists channels and reads messages (read) and posts one (send, a draft by default); an issue connector lists, reads, creates and comments (create and comment are act); all against one local fake :: python3 plugin/tests/run.py test_connectors_chat_issues
step: write the failing tests with the fake: each action's access class, a post held as a draft, an issue created after a yes
step: write chat.py and issues.py as thin kinds over http.py with their action tables
step: run the tests

[c10] Mail and calendar connector definitions
type: FEATURE
tier: M
files: plugin/lib/sampo/connectors/mail.py, plugin/lib/sampo/connectors/calendar.py, plugin/tests/fixtures/fake_mail_calendar.py, plugin/tests/test_connectors_mail_calendar.py
after: c4, c6
covers: 6
criterion: a mail connector searches and reads (read), saves a reply as a draft and sends only after a human sends the draft; a calendar connector lists events (read) and creates one (act); all against a local fake :: python3 plugin/tests/run.py test_connectors_mail_calendar
step: write the failing tests: search, read, draft held in the outbox, event created only after a yes
step: write mail.py and calendar.py as kinds over http.py (a JSON mail API shape) with their action tables and the fake
step: run the tests

[c11] Docs, storage and CI connector definitions
type: FEATURE
tier: M
files: plugin/lib/sampo/connectors/docs.py, plugin/lib/sampo/connectors/storage.py, plugin/lib/sampo/connectors/cipipeline.py, plugin/tests/fixtures/fake_docs_storage_ci.py, plugin/tests/test_connectors_docs_storage_ci.py
after: c4
covers: 6
criterion: a docs connector reads and searches pages and writes one (act); a storage connector lists, downloads and uploads (upload is act); a CI connector lists runs, reads a run's status and triggers one (act); all against a local fake :: python3 plugin/tests/run.py test_connectors_docs_storage_ci
step: write the failing tests with the fake: the access class of each action, an upload and a trigger held until a yes
step: write the three kinds over http.py with their action tables and the fake
step: run the tests

[c12] Any task can use a granted connector, and the whole flow works
type: FEATURE
tier: M
files: plugin/lib/sampo/mcp.py, plugin/lib/sampo/connectors/taskuse.py, plugin/tests/test_connectors_taskuse.py, plugin/tests/test_connectors_flow.py
after: c3, c6, c8
covers: 8
criterion: a task whose brief has a connectors line can call those connectors through the connector_call tool of sampo mcp and through sampo connect call, a connector not on the line is refused, and a sensitive project serves nothing :: python3 plugin/tests/run.py test_connectors_taskuse
step: write the failing tests: tool listed, call allowed for a named connector, refused for another, refused in a sensitive project, the argument caps
step: write taskuse.py (the connectors line of a brief as the task's actor grants) and add the connector_call tool to mcp.py, guarded as the other tools are
step: run the tests, then write test_connectors_flow.py (the Integration criterion) and run it

[c13] Test mode, call history and a doctor check
type: FEATURE
tier: M
files: plugin/lib/sampo/connectors/health.py, plugin/lib/sampo/doctor.py, plugin/tests/test_connectors_health.py
after: c3
covers: 8
criterion: sampo connect test NAME runs a connector's safe probe through the gateway in dry-run (no write reaches the service), sampo connect history lists recent calls with status and reason, and doctor warns on a connector whose last three calls failed :: python3 plugin/tests/run.py test_connectors_health
step: write the failing tests: dry-run send does not reach the fake, history rows, three failures warn and one success resets
step: write health.py (probe per kind, history read from the ledger events) and a check in doctor.py beside check_notify
step: run the tests
## Integration
criterion: a signed inbound webhook from a fake chat captures a task, the task's finish message becomes a draft in the outbox, a human sends it and the fake receives it exactly once, with a ledger event for each call and no secret value in any file written :: python3 plugin/tests/run.py test_connectors_flow
covers: 4
## Children
c1 → T-10529  Connector registry, sampo connect verb and a fake connector  (block 23da45c2)
c2 → T-10530  Per-connector, per-action permissions with read and act spl…  (block d03db7f6)
c3 → T-10531  The call gateway: modes, redaction, timeout and ledger event  (block 58d97a25)
c8 → T-10532  Inbound webhooks become captured tasks  (block d37c6331)
c4 → T-10533  Generic HTTP and webhook-out connector kind  (block ac500f9e)
c6 → T-10534  Outbox: sends are drafts until a human sends them  (block 54566e13)
c7 → T-10535  MCP servers as connectors (stdio client)  (block 3c728780)
c13 → T-10536  Test mode, call history and a doctor check  (block 52663ba9)
c5 → T-10537  Task finish and block messages go through connectors  (block 1ad43bba)
c9 → T-10538  Chat and issue tracker connector definitions  (block e28d2778)
c10 → T-10539  Mail and calendar connector definitions  (block 1bc36274)
c11 → T-10540  Docs, storage and CI connector definitions  (block 587c6c9b)
c12 → T-10541  Any task can use a granted connector, and the whole flow wo…  (block 2da17911)
