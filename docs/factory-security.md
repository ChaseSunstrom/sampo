# Factory security review (T-10509)

Code id: 5fd393c47243a2b2a239fb14563f795ec03207b0f75badc0e5ddb201189126b0
Hub code id: c993c31bc2b2f133b6709db132b7fd7fa7344a640af4d31b721328858b126704

What the hub exposes, what protects it and what does not. File names are under `plugin/lib/sampo/factory/` unless a path is
given. A sentence here that the code no longer bears out is a fault: correct it with the change that made it false.

## What the code id covers

- `security.tree_id()` is a sha256 over every file under `plugin/lib/sampo/` and `plugin/web/factory/`, `plugin/bin/sampo`,
  `plugin/cards/_lib/panelkit.py` (the drawing kit of the live map) and every `plugin/lib/fm*.py`, by path and content
  (`SERVE_DIRS`, `SERVE_FILES`, `SERVE_LIB` in security.py). A change to any of them changes the id, and an exposed hub is
  refused until this review is done again and the `Code id:` line names the new code.
- `security.hub_id()` is the same digest over the hub's own files alone: `plugin/lib/sampo/factory/` and `plugin/web/factory/`
  (`HUB_DIRS`). `test_factory_security.ShippedReviewRecord` holds the `Hub code id:` line to it, so a change to the hub is
  reviewed when it is made. The suite does not hold the `Code id:`: most merges change a file it covers, so it can be older than
  the code: an exposed hub then refuses to start, `sampo release` refuses and `sampo ship` says so. Review what changed in the
  rest of the package and renew the `Code id:` with a dated entry below. The hub line decides nothing at the start of a hub.
- A review of a hub change alone renews the `Hub code id:` only. The `Code id:` says that everything it covers was read: renew it
  only when what changed since it was last set was reviewed too, never along with the hub line by habit.
- A symlink, a file that is not a regular one, an empty folder, a loose `.pyc` or `.pyo`, and a `__pycache__` that the process
  could read are errors, never skipped.
- Not covered: `docker/factory/`, this file, `plugin/skills/routing.json` (read as data: word lists), Python and what is
  installed beside it, and commands outside the checkout: `git` in a clone that `sampo factory link` named (collab.py), the
  commands of the user's own panels (web.py `_panels`), and, once when `sampo factory serve` starts as with every sampo
  command, `docker` and `git` to clear up after a sandboxed job whose Sampo was killed (sandbox.py `finish_killed`). No API
  request and no `config.json` setting names a command that the hub runs. Deploy jobs run on a machine, not in the hub
  (below).
- `test_factory_security`: `HubStart` watches a running hub's own Python over its start and every GET route and fails on a file
  of the checkout that runs outside the id; `ServePathClosure` compares the imports.

## When the hub starts

- On loopback, reached by this machine alone, it needs nothing.
- It is *exposed* when it binds elsewhere, when `trusted_proxy` is set, or when `allowed_hosts` or `--allow-host` names a host
  that is not this machine's own (`security.exposed`): a proxy on the same machine connects from 127.0.0.1, so the hub can't
  tell its clients from local ones. A proxy set up in front of it with none of these settings is not detected.
- An exposed hub starts only when the `Code id:` above equals the tree id. A bind off loopback also needs `trusted_proxy`: the hub
  speaks plain HTTP and has no TLS of its own, so a `tls` setting alone is refused (`security.serve_reasons`).
  `trusted_proxy` takes addresses or networks as text; a network that would trust most clients counts as none (`_proxy_on`).
- `plugin/bin/sampo` starts an exposed hub a second time, before it imports anything of `plugin/lib`, with a new, empty bytecode
  folder of mode 0700, so no cached bytecode of the checkout runs. `security.pin_imports` then holds every later import to the
  hashed bytes, and refuses to start beside a module in `plugin/lib` or `plugin/bin` that the id does not cover.
- The container (`docker/factory/`) always binds 127.0.0.1 inside itself: `entrypoint.sh` pins it, so a published port reaches
  nothing.

## Who can talk to it

- Connections: loopback and `trusted_proxy` only; any other peer is closed before a byte is read (api.py `verify_request`). 512 are
  open at once at most (fewer when the process may open few files), and the last 16 of those are for loopback.
- A client is *counted* by the last address of `X-Forwarded-For` that is no trusted proxy's own, an IPv6 one by its /64, else by its
  own address (security.py `client_key`). It is for limits only, never for what a request may do.
- Host names: the hub answers `localhost`, `127.0.0.1`, `::1` and the names of `allowed_hosts` and `--allow-host`; anything else gets
  421, so a DNS name pointed at this machine can't read it. A bind off loopback needs at least one name, and an entry that is no host
  name stops the start, on any hub (security.py `_host_reasons`; api.py `host_names`).
- With no token: the page and its static files (`/`, `/static/NAME`, `/design/NAME`: flat names, listed extensions), the health
  route, the session routes, the one-time link, the first-owner bootstrap, and the machine routes, which check their own token
  (`ANONYMOUS` in web.py, orgs.py, machines.py and collab.py). Every other route needs a scope for the org in its path.
  `/design/` serves the design system's own files: its notes, which name tasks of this repository, and a gallery filled with sample data.
- Requests: headers and body together have 30 s from the moment the connection is taken; a body is at most 1 MiB, nested at most 32
  deep, `Content-Length` only (api.py). An event stream has its own end (below). Every answer carries the headers of
  `security.headers()`; the page has its own policy with a fresh nonce (web.py `_page_csp`).

## Sign-in and tokens

- Tokens (authz.py): 256 random bits, stored as a SHA-256 hash (nothing guesses 256 bits, so a slow hash would add only its cost),
  shown once, at most a year, bound to one org. A token never outlives the one that issued it, and a revoke takes what it issued with
  it. An org's last live owner token can't be revoked through the route that revokes tokens.
- A token row of an older build holds a salted scrypt hash. Its next good use replaces it. Until then a check of that row costs a
  scrypt (16 MiB): 4 run at once, outside the store's lock, and a request that gets none of them in 3 s is answered 503 with `Retry-After`,
  which is no refusal and writes no audit row (`authz.authenticate`, `Busy`).
- Roles: a token acts with the scopes of its issue that its member's role grants *now* (`authz._scopes_now`). Every route is asked
  before its body is read, again when the body is in, and a write once more inside its own transaction, where the token, those that
  issued it and the role are read again: a token revoked or a role lowered while a request is on its way ends that request (api.py
  `_respond`). A handler that works outside the transaction (`outside_lock`) is asked before that work and again at its writes.
- Lowering a role also revokes the member's tokens and sessions above the new one, and what those issued,
  in the same transaction; removing a member revokes all of them (orgs.py `_update_member`, `_delete_member`), however many there are:
  the revoke is one statement and holds no list of them (authz.py `revoke_under`). If the caller's own
  token was issued by one of those, it ends too. Roles are granted and changed at or below the caller's own, and an org keeps an
  owner. The writes in orgs.py also refuse a viewer whatever its token says.
- First owner: `sampo factory token new` on the hub, or the bootstrap token that only `sampo factory bootstrap arm` makes. A wrong
  guess, an unarmed store and a revoked token get one answer at the same cost, a scrypt with 4 slots of its own. Guesses: 10 for a client
  and 200 for all in 15 minutes (orgs.py). A client is counted as above: behind a proxy that sends no `X-Forwarded-For` all clients
  are one, and 10 bad guesses then shut out everyone for that time.
- Anonymous writes: 240 a minute for a client, counted before its token is looked at. A good sign-in is counted by its member instead,
  20 a minute, since each leaves rows in the audit (api.py `_before_write`). Signing out is not counted by
  member, so only its address's 240 can refuse it. A sign-out that ends no session leaves no row.
- One-time link (authn.py, web.py `_open`): `sampo factory open` stores the hash of a code of 256 random bits that works once, for
  60 s, while the owner's token lives. Only a request made on this machine may use it: a loopback peer and none of the headers a
  proxy adds (`FORWARDED_HEADERS`).
- Sessions: the cookie `sampo_factory` holds a token of its own, for at most 30 days and no longer than the token that signed in. A
  member has 50 live ones at most: one more ends the oldest that issued no live token, or, when each has, the oldest with its tokens
  (authn.py `start_session`).
  It is `HttpOnly` and `SameSite=Strict`. It is `Secure` when the request came with a header that a proxy adds or from another machine,
  unless that proxy says `X-Forwarded-Proto: http` (api.py `_over_tls`). It is not `Secure` for a request the hub takes for one of its
  own machine: the hub is plain HTTP there, and some browsers drop a `Secure` cookie then. **A proxy on the hub's machine that adds none
  of `FORWARDED_HEADERS` looks like that too, and its clients' cookies are not `Secure`.**
- CSRF: a write signed in by the cookie needs an `X-Requested-With` header (403 without), which a form of another site can't
  send. A bearer token needs none: no browser adds it on its own.
- Handouts: whoever can write the hub's state folder can make an owner. The guard refuses an agent the verbs that hand out a
  sign-in or a machine's token, and `link` (handouts.py; `plugin/lib/fmguard.py`). `token enroll` is open to an agent.

## Orgs

- Every org route is checked against the org the token is bound to (api.py `Route`, authz.py `can`), and the handlers read and
  write with that org in the query. Routes with no org in their path check the row's own org.
- Not separate: an admin or owner of one org can make another org, and learns by the refusal of
  a name that some org may have it (orgs.py `_create_org`). Orgs share one database file, one lock and one process.
- Slow work holds no lock: a provider's name lookup and probe run before the transaction (`outside_lock`
  in api.py). An org gets 20 provider lookups and probes a minute, and 2 name lookups in flight (providers.py). The deploy routes would
  hold it for a whole deploy if a runner were wired in; none is.

## Machines

- A machine trades a one-use enrollment token (24 h) for its own token (30 days, sha256 of 256 random bits), which can report,
  read its inbox and nothing else (machines.py, collab.py `inbox`). `tokens:admin` revokes or rotates it.
- The agent sends neither token before the server proves by an HMAC that it holds the token's hash, follows no redirect, uses
  plain HTTP only to loopback, and keeps its state file 0600 (agent.py).
- A report is the machine's word about itself, shown to its org. The hub rebuilds it from a fixed list of fields (report.py
  `rebuild`), when it comes in and again when a stored one is read: each field has its type, a length or a range, each list a cap (300
  sessions, 1,000 lanes, 60 trains, fewer for the feeds), a stage the hub does not know is `other`, and a report nested deeper than 8 is
  refused. Text holds no terminal controls, no direction marks and none of the characters that hide text (collab.py `_CONTROL`, U+200E,
  U+200F and U+061C among them); a whole number has a range too, so none reaches a browser as Infinity.
- What is left out is counted on the machine's row of the Machines page, with the first 8 places by name. The fields of `report.UNKEPT`
  (`projects`, `replies`, `commitments`, `verify_store` and others that the agent sends for another use) are left out without a count.
- A time of something past that is more than a day ahead of the hub's clock is left out like any other wrong value (`report.too_far`); a usage
  row that carries one is taken as of now. A usage row's time is stored as UTC in one format, and the daily round puts right
  what an older build stored otherwise (store.py `usage_time`).
- Usage rows go their own way (usage.py): at most 1,000 in a report, each checked when it comes in, and one that is wrong refuses the
  report. They are kept as rows, so names that an older build stored are cleaned and cut each time they are read. The usage
  answer groups by project, provider and account. With `?models=1`, it also groups by the reported model label.
  Both forms require the same org read access and have separate cache entries. Each keeps the 1,000 most expensive
  groups separate and sums the rest under `other`. The map
  tells the 1,000 dearest pairs of machine and project of the last day apart, and gives each machine that has more one `other`.
  Both are read on a connection of their own, so no other request waits, and an answer that took 0.05 s of work
  or more (some 20,000 rows) serves an org for 30 s (`usage.shared`). Removing a machine's usage ends that answer once the removal
  is committed, and one that was begun before is not kept. 500,000 rows took 1.7 s for the one and 2.5 s for the other.
- The pages do not rest on that alone: each look, view and panel reads a report as data that may be wrong, and one that can't
  be drawn says so and tries again with the next report (`plugin/web/factory/pages.js`, `views.js`; livemap.py `_drawable`).
  `test_factory_hostile` sends hostile values through the report route: one for each field alone, each of them in all fields at once, and
  each of them in each field of a usage row. It then draws every page and the map in a browser, with that filter and without it.
- A machine says nothing of another's lane (livemap.py `_owned`, `_runs`). A train belongs to the first machine that names it: ids
  are not reserved, so a machine that names a train first keeps the others' word about it off the map.
- Limits: 10 reports a minute for a machine; 240 anonymous writes a minute for a known machine's reports and inbox, and for each other
  client. A challenge names a machine but proves nothing, so challenges are counted by client, 2,400 a minute (api.py
  `limit_key`, `limit_name`).
- Commits (commits.py): the agent sends the new commits of the lanes it reported, each with its subject and diff, redacted and cut at 20,000
  characters. **That is source code.** It goes to no hub, not even one on this machine, until the machine's owner wrote
  `{"diffs": true}` in `factory-share.json`: a local address may be a tunnel. Everyone who may read the org sees them. The hub
  takes a commit only for a lane in that machine's last report, and 60 an hour from one machine.
- Notes (commits.py, `/api/v1/machines/{id}/notes`): with the same word of the owner, the checks, reviews and open findings in the brief of such a
  lane, redacted, on one line and cut at 300 characters each. The same machine and lane checks hold; 600 an hour from one machine.
- The inbox carries a member's text to a session on a machine. A maintainer and above may send; an agent there reads it (collab.py).

## Orders to a machine

- From the Pipeline page a maintainer and above (`deploy:run`) can raise, lower, hold or release a task, and pause or resume a machine;
  merging a lane needs `orgs:write` too (orders.py). A task's order also needs a role on its project that may merge there: a machine
  names a project by its folder, so every registered project or repo of that name is asked, and one that is registered under another
  name has no say. The hub keeps the order and runs nothing: the agent fetches its own machine's orders
  with the machine's token, over the route for deploy jobs, and posts what came of them.
- **The machine has the last word.** It takes only the orders its owner listed in `factory-orders.json` in Sampo's state folder, and
  none without that file. So a hub that was taken over, or a stolen owner's token, can do to a machine what that list says and no more.
- An order is one fixed `sampo` verb, with no shell. The task must be in the machine's last report, and the machine asks again that the
  project is one of its own and not marked sensitive. The verb's gates and audits stand: "Merge now" skips none.
- When the machine fetches an order the hub asks again: the token it was given with lives, the member still has the scopes and the
  project role. If not it is withdrawn, or, once fetched, not given again.
- "Go on" lifts only the pause that the Factory set, and nothing when another one took its place meanwhile (compared under the pause's
  lock). An emergency stop always stays, and so does a person's pause, also one that a session sets for them. Only an ordinary pause that
  an agent sets of its own while the Factory's is on keeps the Factory's record, and goes with it (core.set_panic).
- A merge outlives a restart of the agent where systemd gives it a scope of its own; elsewhere its order says that it does not. Its order
  is `started` until the machine posts the real end, and one that was cut short is a failure. While the machine is offline the order says so.
- The machine's four lists (`factory-orders.json`, `factory-share.json`, `factory-units.json`, `factory-docker.json`) are read only when
  they are files of the agent's own user or of root that nobody else may write; a link is refused (targets.py `_open_owned`).
- An order runs at most once (the agent's journal), and not at all when nobody fetched it within 10 minutes. A member gives at most 30
  a minute. Who gave which order, and its result, are in the audit's changes chain. What an order printed is redacted on the machine,
  cut to 500 characters and cleaned like any reported text.

## Deploy jobs

- The hub runs no deployment itself (503 `no_runner` for an environment of no machine). One that belongs to a machine is queued for it (T-12211,
  deploy_jobs.py): the job names a target of that machine's own list (`factory-deploys.json`, read like the four lists above) and a ref, never
  a path, an image or a command. Each target names its project, and only an environment of that project can belong to it. The machine runs the target's own check first and refuses a target without one. It keeps its own
  record: no ref is built or deployed that its check did not pass, and none is put back that was not live there, whatever the hub says; the kinds' other lists
  still hold. Whoever started it is asked again before each step: a role that was lowered, a token that ended or a member who left stops it.
  A step runs at most once, one machine can't answer for another, and what no machine fetched in 10 minutes has failed.
- A roll back names the deployment its reader was shown and is refused when another one
  serves by then (409 `not_live`, checked in the transaction that starts it).
- The agent also runs a job that names a kind and a spec itself (this hub sends none). A hub that sent one could, on that machine (targets.py): start a container from any image under a
  name that is free, its own, or an unlabelled container's that runs an image the job names (it replaces that one), with any
  published port, named volume and environment; build, start or read a compose project,
  build a folder, restart or read a unit, only where the machine's owner listed it (`factory-docker.json`, `factory-units.json`);
  bind a host folder only under `SAMPO_FACTORY_BIND_ROOTS`; and read the logs of containers it started. All three lists are empty
  until the owner fills them. Commands are argument lists, with no shell, and output is redacted.
- A bind mount is judged by the folder its path leads to, links followed; it is looked at again right before `docker run`, and a job
  is refused while a running container that Sampo started mounts a folder above it, since that one could put a link in its place. Docker resolves the
  path itself afterwards: **another process on the machine that may write above that folder can still win that moment**, so list
  roots only their owner can write to.

## Other routes

- Event streams (events.py, api.py): one org's events. 64 for the hub, 8 for a member, one hour each; the token and the role are read
  again every 2 s.
- Panels (web.py `_panels`): runs the user's own panel commands and shows this machine's files. It answers only a request made on this
  machine, from the member the hub was set up for, with an owner's scopes. Anyone else is told `hidden`.
- The live map (livemap.py; `plugin/web/factory/map.js`) is drawn on the hub as SVG and put into its page as markup, unlike every other
  value, which reaches a page as text. What keeps a report's text from becoming markup there is panelkit's `esc()` on each label and,
  behind it, the page's policy, which runs no inline script without the nonce.
- Provider keys (providers.py): one 0600 file each, never returned or logged. A probe dials only addresses it has just checked;
  link-local, metadata and unspecified ones are refused. A private address, the hub's own machine included, is allowed, and then only
  "ok or not" is told, always after the same time: an admin can still learn that something there answers. With `"probe_loopback": true`
  in config.json the HTTP status and the time of the hub's own machine's services are told too.
- Settings and proposals (config.py, agentapi.py): a proposed change needs the asker's own session to approve it. The audit log
  holds the values of settings.

## The store

- `factory.db` and its two side files are 0600 (store.py). Every verb that opens the store looks at its folder first (serve.py
  `open_store`, `data_folder`): it must belong to the account that runs the verb, and it is made or closed to 0700. One that is open to
  others and holds other files, but no store yet, is refused. Nothing in it is encrypted.
- Audit rows are in two chains: changes, and routine rows (refusals, writes that were refused, usage). An edit or a gap in the middle
  of either shows in `verify_chain()`, and so does the end of one chain cut from under later rows of the other: by the gap in
  their one numbering or, where a prune may have left that gap, by the prune's own row, which names the other chain's last row. The
  prune rows of an older build do not name it: until the next prune such a cut does not show, and after it only a cut made since does.
  Each prune checks both chains first and writes what it found into its row, and the check goes on reporting a row that found a break,
  since the prune takes away what showed it. The daily round prints a break to the hub's log. A chain has no key, and the newest rows of both can be cut: whoever can write the file can rewrite it.
- Refusals: a request with no token, or with one that is none of ours by its shape, writes no row. Every other refusal is on a budget of
  100 rows an hour: one for each known token and reason, one for all unknown tokens together, and so for the machines' tokens. A refused
  or failed write of a signed-in member is counted by token, status and route, and a refused issue or revoke by token and reason; a
  session counts as the token that started it. A later row says how many more there were (store.py `audit_refusal`).
- The routine chain keeps its newest 200,000 rows and never pushes out a change's row. It is one for the hub, so new
  rows of any org push out older refusals of all: usage rows at the pace of the reports (one for each that brought new usage), a
  member's refusals at that of these budgets.
- Kept: audit 90 days (`audit_keep_days`), events 30 days, messages, empty threads and presence changes 30 days, spent enrollment
  tokens and codes 30 days, usage rows 400 days by the time they carry;
  and for each org the newest 500,000 usage rows, 200,000 events, 50,000 messages, 50,000 presence changes
  and 10,000 threads (store.py). An org's machines share its caps of usage, events and presence changes by fair parts: past the cap
  the machines that hold more than their part lose their oldest rows, the others none (`fair_level`). Messages and threads have one cap
  for the whole org. A thread that still holds messages stays, so threads can pass their 10,000.
- The token row of a dead session goes at the member's next sign-in or once a day, unless it issued a token. No other token row is deleted.
- A revoked machine's usage rows count on until they age, or until `DELETE /api/v1/orgs/{org}/machines/{id}/usage` (`tokens:admin`).

## Known limits

- In front of an exposed hub the proxy must limit each client: its requests, its open connections and the time a request may take
  ([factory.md](factory.md) shows one). The hub's own caps keep it up; they do not share it out fairly, and a flood from many addresses can
  take all connections but the ones kept for loopback. A proxy on the hub's own machine connects from loopback, so nothing is kept from
  its clients there.
- The proxy must set or extend `X-Forwarded-For`: one that passes the client's own on lets it choose who it is counted as, and one that
  sends none makes all clients one.
- The proxy is trusted, and certificates are its own. It must add at least one of `FORWARDED_HEADERS`: without any, a client it brings to
  a hub on its own machine counts as local for the one-time link and the panels.
- What a repository URL names is never fetched. It may name an internal host; code that fetches one must check that.
- The record is text that whoever changes the code can also change. `record_edit_reason` (run by
  `test_factory_security.RecordEditsAreReviewed`) lets the id move only to the code as the change leaves it, with a dated entry
  below. That shows the shape, not who approved it: `.github/CODEOWNERS` names the owner, where the branch asks for that approval.
- Who can write to the checkout before a start is trusted with the hub.

## Re-stamps

- 2026-12-09 (T-12034): Code id re-stamped by the lead, not by a lane's author, after the factory lanes merged that
  day (T-10507, T-10510, T-10511, T-10513, T-10514, T-10516, T-10518) each passed a headless adversary review at its
  own tip before landing. The hash covers `plugin/lib/sampo/factory/` only; the serve path outside it
  (`plugin/bin/sampo`, the cli dispatch) and a separate-reviewer step for this record are T-12196. Until then
  `sampo factory serve` refuses non-loopback binds (T-10519).
- 2026-12-09 (T-12034): re-stamped again after T-10506 (roles, scopes, scoped tokens) merged; it passed three headless
  adversary rounds at its own tip (forged Actor, replaced store, gateless mint and unaudited bad input fixed).
- 2026-12-09 (T-12034): re-stamped after T-10519 (one container: serve verb, Dockerfile, health check) merged; its
  adversary audit at its own tip was ok (intent findings deferred to T-12222).
- 2026-12-09 (T-12034): re-stamped after T-11199 (the hub serves the web page's routes; cookie sessions on authz
  tokens) merged; its adversary audit at its own tip was ok after the security review's HIGH/MEDIUM findings were fixed.
- 2026-12-10 (T-12580): re-stamped after T-11208 (the live map, factory/livemap.py, read-only views) merged; its two
  adversary passes fixed huge-int overflow, non-string focus, hostile event types and escaped server SVG (poll cost
  filed as T-11285). Re-checked at this stamp by a fresh adversary audit of livemap.py: ok, and no hub route reaches
  it yet (api.py and serve.py MODULES leave it out); T-11281's wiring must put `route()` behind the hub's auth.
- 2026-12-13 (T-12024): re-stamped (209e33d65f22) after the factory source changed by about 1,450 lines since the
  T-12580 stamp: the T-12236 install and agent (serve.py, agent.py), the deploy runners (targets.py, deploy.py), the
  machine challenge (T-12748), the machine routes without authz (B10), the Host allow-list (B14), `token recover` (B1),
  the token verbs' store guard (T-12771), the bool/int/str-only `_on` (T-11301), the `::/96` and `*.localhost` provider
  rules (T-11364) and the record-edit check (T-11290). Re-read at this stamp: api, machines, authn, authz, agent,
  providers and security as diffs; targets.py runs argv lists only (no shell, a scrubbed child environment, the journal
  under a lock); the hub still serves no non-loopback bind (`sampo factory serve` refuses it until T-12196). Checked on
  a hub served from this lane: every response carries the security headers and the page's own nonce CSP (T-12158), a
  foreign Host gets 421, a recovered owner token signs in. The stamp was moved to the code as the lane's review round
  left it (T-13551; the five-lens review's findings, each fixed test-first and re-read as a diff): the agent's hooks
  and its 404 note, the state file's types, the challenge MAC written once (`machines._mac`), `recover_token` in one
  transaction, `serve --allow-host` for a named hub URL, the unrouted-write rule (`authz.looks_like_token`, B10), and
  the check's skip rule and `.github/CODEOWNERS`. The approval stays the merge's and the code owner's (see the
  residual above): this entry is the author's.
- 2026-12-16 (T-12766): local source review for 2d8120ee59d3 at 3a6f7dd250. The previous id f06c817af87c
  had no matching entry here. The review therefore covered all eleven changed files since 502b1c114d
  (209e33d65f22). A second Astra reviewer checked the source and tests independently and supported the
  local candidate after the changes below. This entry records the author’s review. Code-owner approval
  for a protected merge is outstanding.
  * Checked the CLI dispatch and loopback restriction, install units and notes, org settings and role scopes,
    project role changes on deploy and rollback, stream accounting and cursor progress, presence reports,
    retention and the audit anchor. CLI dispatch and the entry script remain outside this hash. T-12196 remains open.
  * Installer notes now name the exact folder settings captured in both units. The report size check includes
    optional OS and version fields. The downgrade test covers an existing deployment with no runner.
    Settings audit details may contain accepted values and reasons. A local retention anchor cannot independently
    establish removed history.
  * The provider reader, publisher and cleanup share a pinned directory. Managed keys require a dedicated
    directory, original service ownership, mode 0600 and a filesystem supporting hard links for publication.
    Record and file commits can still be interrupted separately. Recovery must preserve any ambiguous material.
  * Combined offline tests at the candidate covered 244 checks including providers, report limits, install notes
    and project roles. No running installation, owner identity or non-loopback release was approved here.
- 2026-12-17 (T-11209): Local author review of bac26508496b. The covered changes since bffe9fa22c
  are agentapi.py and config.py. A second Astra reviewer examined the preceding version and found that
  the proposal check allowed an extra organization permission. A fixture reproduced that acceptance.
  The corrected path requires exactly the two documented permissions when submitting and approving.
  * Reviewed typed settings, revision checks, pin conflicts, bounded history and undo, organization and
    actor identity, parent revocation, role changes, session approval and the list of built-in views.
    Tests exercise a revoked parent independently of the approving session and a demoted proposer.
  * Direct writes without a revision keep their existing administrative semantics. The schema excludes
    restricted values. Check treatment of reference names in legacy reads and audit entries before
    registering new secret references. API and browser behavior outside this package still needs review
    when changing the listener or deploying. Protected merge approval remains with the designated owner.
- 2026-12-17 (T-12254): Local technical review of 6bb01e0a6c8e. The pre-merge record check in security.py
  now confines review entries to the named section and checks calendar dates on every newly appended entry.
  Fixtures covered later headings, fenced examples, invalid leap days and a valid entry following an invalid one.
  * Also reviewed the changes in authz.py and authn.py from ae06f2c041 since bac26508496b. Token issuance
    uses the checked instant through insertion. A session checks its direct parent after hashing inside the
    write transaction. Verified expiry boundaries, revocation during hashing, scope checks and session creation.
  * The review check handles this record's fixed format. It cannot establish reviewer identity. The protected
    merge still needs its designated owner. No listener settings, deployment permissions or approvals changed.
- 2026-12-17 (T-14680): Local technical review of 2db2456e1a1b against 6bb01e0a6c8e.
  * Reviewed machines.py and serve.py plus the CLI dispatch and live report supplied from outside the package.
    Remote installation uses HTTPS, a bounded session probe and a challenge without credentials before reporting
    with a saved token. The explicit local proxy option preserves listener ownership and allowed Host checks.
  * Storage confirmation follows the authenticated write. It checks the reporting machine in its organization,
    excludes revoked machines and compares its live fields and usage IDs. No stored data is returned. An old
    hub that acknowledges without confirmation leaves the live page running. The remote hub remains trusted
    to answer honestly. A concurrent change can leave the page running until the next successful install.
  * Review covers the local source and fixture paths only. Deployment and protected merge approval remain
    with the designated owner. No real installation, credential or listener changed.
- 2026-12-18 (T-14680): Local technical review of cc9eef8ce5d5 against 2db2456e1a1b.
  * Checked failure during local store setup. The constructor releases its SQLite connection before propagating
    an error. The PRAGMAs, transaction scope, schema, file selection and error on a damaged database are unchanged.
    The regression retains a reference and checks closure before garbage collection. No access, deployment
    or approval settings changed. Protected integration still requires the designated owner.
- 2026-12-18 (T-14680): Local technical review of e29da13c2a62 against cc9eef8ce5d5.
  * Reviewed the report client and session probe. A refused HTTP response is closed before the caller retries
    or reports an error. Its body is never consumed for diagnostics. A status failure is still refused and the
    probe does not send a bearer token. Destination, authentication, timeout and fallback decisions are unchanged.
    The local test covers both 401 paths. Deployment and protected integration remain with the designated owner.
- 2026-12-19 (T-10510): Local technical review of b8dc682a7cea against e29da13c2a62.
  * Reviewed api.py, machines.py and web.py. The first peer review found that a refused reporter could
    change a peer's presence and that HTTP dispatch could silently empty a report. A second review
    confirmed the fixes on this package. Only the report route preserves absent and null input for refusal.
    An explicit empty object is a valid report. New reports reject invalid rows and unsafe display text.
  * The transaction rechecks machine identity, organization, token, revocation and expiry before any sweep.
    Presence, usage and both event logs commit together. Web reads keep their organization check and
    revoked-row filter. Transitions emit only the organization and machine IDs to that organization's stream.
    Presence remains demand-driven. The first authorized read or accepted report observes silence.
  * The package excludes browser assets and the CLI. The loopback restriction and separate designated
    owner review still apply. This record grants no approval and changes no deployment.
- 2026-12-20 (T-14680): Local technical review of 67d8b46dcd8c against b8dc682a7cea.
  * Reviewed machines.py and serve.py, by an independent read-only reviewer and by the lead. The stored report must
    equal the posted one as JSON before the old live page is retired: `true` no longer passes for 1 nor `{}` for `[]`.
    The hub always stores the four keys, and a stored value that is no object is refused before the comparison.
  * A first install against a hub that is not exactly localhost, 127.0.0.1 or ::1 is refused before any write and names
    the enrollment command for the hub machine. No token, address with credentials or personal data is in the text. The
    local enrollment is minted for loopback hubs only, after the listener check, for the named or only org.
  * `machines` is imported where it is used; web.py still loads it at start, so a broken module shows before a write.
  * Two low points stay open. The loopback read-back does not look at `presence`, so a machine revoked between the
    commit and the read-back still retires the old page. With `--local-hub` the refusal still says "on the hub machine".
  * The loopback restriction and the separate designated owner review still apply. This record grants no approval and
    changes no deployment.
- 2026-12-21 (T-13761): the looks lane's own two stamps of 2026-12-14 follow, moved here unchanged when trunk merged in,
  so the trunk's entries keep their order. Their ids (efed2e05a255, a8665236e010) named the lane's source before that
  merge.
  * efed2e05a255: re-stamped after the factory source changed since the 22944c62bd stamp
  (f06c817a): the T-12696 hub code in livemap.py, machines.py, web.py, events.py, api.py, usage.py and serve.py (about
  470 lines). The lead delegated the review to the author's lane run and recorded that call with `sampo decide`. One
  read-only sampo:fm-reviewer pass ran with the adversary and operator lenses on the diff since 22944c62bd. Its
  findings, each fixed test-first in test_factory_api, test_factory_usage, test_factory_machines or test_factory_serve:
  MEDIUM, a refused machine write (bad token, unknown machine, revoked) wrote one audit row each, so a guess loop grew the
  chain without bound: now at most `machines.REFUSAL_AUDIT_PER_HOUR` (100) rows an hour, every refusal still refused;
  MEDIUM, the lane events of every report grew the event log without bound (a stage flipped on each report):
  `store.prune_events` cuts events older than `EVENT_KEEP_DAYS` (30) and never the newest `EVENT_KEEP_MIN` (5000), run
  in the retention loop with the audit chain; LOW, a stored report holding NaN was read back into the lane list (the
  hub's list and the web machine list both read it through `machines._stored_report` now: a stored NaN reads as no
  report). Earlier passes on this diff, fixed before this stamp: request bodies naming NaN, Infinity, -Infinity, 1e999
  or -1e999 are a 400 (`api._no_constant`, `api._finite_float`), and every JSON the hub stores or re-serves is encoded
  with `allow_nan=False`; a usage row's cost is capped at 1e6 per row and its tokens at 1e12 per row, and a group's token
  totals are summed as floats (`TOTAL()`) because SUM over 64-bit integers overflowed past 2**63; a lane stage that is
  not a string, or a task or train id past 64 characters, no longer refuses the whole report (`machines._stage`,
  `MAX_NAME`). Still open, not fixed here: LOW, the lane path and when lists in livemap.py (lines 304-305, 316-317,
  353-354) are not capped like the commits and notes; LOW, token totals above 2**53 are inexact (TOTAL is a double);
  LOW, a usage row above 1e6 USD is refused, which a report's spend feed in live.py does not mirror. The hub still
  serves no non-loopback bind (`sampo factory serve` refuses it until T-12196).
  * a8665236e010: re-stamped after the refusal audit budget changed the machines code. The
  security pass's MEDIUM was that one global hourly cap of machine.refused rows let anonymous junk tokens use it up and
  hide a real token's refusal. Now the budget is per bucket: a refusal whose token belongs to a real machine or
  enrollment row (revoked, expired, used, another machine's) is "matched" and has its own budget, so junk cannot spend
  it; each bucket is also split by reason and by the known machine (or one shared unknown bucket); the count (the
  refusal_budget table, its own registry module) and the audit row are written in one store.tx(); the first refusal of
  a later UTC hour writes one machine.refused.suppressed row with the count dropped in the window before it. One
  read-only sampo:fm-reviewer adversary pass on this commit found no HIGH or MEDIUM. Its LOWs, recorded here and not
  fixed: the suppressed row is written lazily, on the next refusal of that bucket, so a flood that stops leaves its
  count in refusal_budget until then; and an unknown token sent with a known machine id lands in that machine's
  unmatched bucket, so it can spend that bucket (real tokens are in the matched buckets, so they are not hidden). The
  lead's call on this re-stamp is recorded with sampo decide.
- 2026-12-21 (T-13761): Lead review of 6b7cd511c78c against 67d8b46dcd8c, after trunk a315b0e11a merged into the
  looks lane (7932063a72).
  * Covered: the lane's live machine and lane feeds (api.py, events.py, livemap.py, machines.py, serve.py, store.py,
    usage.py, web.py; about 550 lines) and the merge resolutions. machines.py keeps trunk's live-token check and
    presence-event shape, adds the lane's refusal audit budget and its machine and lane events, and lists through
    trunk's report_rows with the lane's NaN-safe stored report. web.py's machines view reads report_rows with
    visible_only and overlays the lane's feeds. Read by an independent read-only adversary reviewer and by the lead.
  * No route lost its organization check, token check or revoked-row filter. Feeds carry no token, path or project
    name, and the per-session project redaction (T-14681) stays in live.py. Values reach pages as text.
  * Open, filed: T-14785 (a first report's lane.new events are cut at 200, and lanes past that never reach the work
    tree) and T-14786 (the tree and changes reads fold up to 20000 events on each request, unmeasured). The anonymous
    /design route serves only repo files from web/factory/design, not hub data.
  * The loopback restriction and the separate designated owner review still apply. This record grants no approval and
    changes no deployment.
- 2026-12-22 (T-14837): Independent read-only review of 8529e544ec67 against 6b7cd511c78c, at 5b8e973dc4, by a Claude
  agent that wrote none of the code.
  * Range: 485 covered files differ from the last stamp's commit 31d2d527ba. 134 of them are the Factory's own package and
    pages. This reviewer read their changes in rounds, up to 59adeadf23; they have not changed since.
  * Also read whole: the library changes of ed2045e7a6..5b8e973dc4 (23 files) and the last two lines of panelkit.py. None
    adds a route, a listener or a command to the hub, and none loosens a check on addresses, tokens or organizations.
    Prompts that may now leave this machine when its own model is busy go only to a server the user marked as own, and
    never for a sensitive project.
  * The other library files were not read again here. They rest on the readings of others, by branch, and of the joined
    tree for its guard and gate code: guard3-*.json (to 0e84a6daae), delta.txt (ae04173510), delta-2.txt (56cffa3b33),
    delta-3.txt (e3258a74f7), JOINT-3.json, timer-172ab88af6.json, rename8-guard.json (b4fd5acc05), THEN-guard.json
    (2da0eef18c), repair-1-guard.json, repair-1-guard-2.json, repair-4-lanecall.json, repair-5-archives.json,
    repair-5-guard.json, repair-5-lfs.json, repair-7-markers.json and, for T-15133 to T-15180, ASTRA-post-4.json.
    guard-review.json was the first round, before those repairs. The last commits of some branches were read by the lead
    alone.
  * Two branch readings that ended in a refusal were followed up here, and their repairs are in this tree. S-A6-2
    (hitl.py): 5f1e1dcab4. S-B6-3 (train.py, core.py): 948e68b739, and for what S-B6-4 and S-B6-5 then found, cae972afd7
    and e88d058fd7.
  * Open, all low: a home that is a link and lies outside /home and /Users is masked only in its real spelling
    (`redact_local`); the marker of the state fallback compares paths as text; a token shown once on the Members page is
    lost when the stream drops twice; a request under a heading such as "Don't do these" can open the intake stage
    (hitl.py, no part of the hub).
  * The loopback restriction and the separate designated owner review still apply. This record grants no approval and
    changes no deployment.
- 2026-12-23 (T-14837): Independent read-only review of d7048a7583fd against 8529e544ec67, at e0b0c2aaac, by the same Claude
  agent. It wrote none of the code.
  * Range: 94 covered files differ from 5b8e973dc4, 17 of them the Factory's own (12 of code, 5 pictures). Their changes
    were read whole.
  * New in the hub: deployments that a machine runs (deploy_jobs.py). The hub names a target of the list that the
    machine's owner keeps, and a ref. The machine holds the ref to its own check and to its own record. New too: a
    lane's checks and review findings (commits.py, only with the owner's {"diffs": true} and never from a sensitive
    project), and the Projects page over routes that existed.
  * The first round refused deployments and notes for four mediums: a starter who lost the right was not asked before
    each step, the check's output was cut before it was masked, a project could take another one's target, and a finding
    read as passed when its builder came back. 001e6e6230 and 9094a7291e repair them; eaafce832f and 50a17c76f3 follow.
  * The other library changes add no route, listener or command to the hub. The guard's rules were judged by its own
    readers: late-lows-guard.json, late-left-a-guard-2.json, late-sec-git-guard-3.json, late-join-sec-git-guard.json,
    late-rescue-guard-2.json, late-fsync-guard.json, late-own-ui-guard.json, tree-run-guard.json,
    late-own-hunks-guard-2.json, late-disallow-guard.json, late-disallow-guard-2.json, guard-read-2.json,
    late-false-2-guard.json, late-evidence-guard-2.json, late-join-guard.json, late-py-heal-guard-2.json,
    guard-holes-guard.json, late-red-g-guard.json, late-red-b-guard.json and late-red-i-guard.json. The seven
    commits of ASTRA-LATE7 (8ea745512c to a7e8da7b52) were approved by another independent reader: ASTRA-late5.json.
  * Closed of the lows above: the home behind a link (6e3f36ac30), the token shown once (30405e2bfd, 6f82508d9f) and the
    request under a negative heading (ee93598966, 4a33978152, ad9ac761a0).
  * Open, all low: the marker of the state fallback compares paths as text; an environment can be neither removed nor
    given to another machine; a roll back goes by a ref's name, so a branch or tag that moved puts back what it names
    now; a project that turns sensitive after it joined a joint plan still shows its task's id and status through the
    plan's other projects.
  * Not seen: a live agent that deploys on a real machine.
  * The loopback restriction and the separate designated owner review still apply. This record grants no approval and
    changes no deployment.
- 2026-12-23 (T-14837): Independent read-only review of f113614c1d10 against d7048a7583fd, at 927182f504, by the same Claude
  agent. It wrote none of the code.
  * Range: 59 covered files differ from 0b1982addd, all of them library files. None is the Factory's own: its package, its
    pages and the container did not change. The changes were read whole for what reaches the hub.
  * No route, listener or command is added to the hub, and no check on addresses, tokens or organizations changes. The
    guard's rules were judged by its own reader: next-tip-guard.json.
  * Two changes reach the hub. What a machine sends is searched for secrets once more on its way out (`redact_local` in
    core.py, called by agent.py). The Settings page lists 23 more settings (knobs/cat_project.py): it shows their type,
    default and text, not a project's own value, and an organization's value for them changes nothing yet.
  * Open, new and low: none of these 23 is marked as an owner's (`Knob.owner`), though some say how much runs unasked, such
    as project.sandbox. An admin can set or pin them for the organization.
  * Open as before, all low: the marker of the state fallback compares paths as text; an environment can be neither
    removed nor given to another machine; a roll back goes by a ref's name; a project that turns sensitive after it
    joined a joint plan still shows its task's id and status through the plan's other projects.
  * Not seen: a live agent that deploys on a real machine.
  * The loopback restriction and the separate designated owner review still apply. This record grants no approval and
    changes no deployment.
- 2026-12-23 (T-14837): Independent read-only review of 94f367e5d852 against f113614c1d10, at 20d528a01f, by the same Claude
  agent. It wrote none of the code.
  * Range: 19 covered files differ from 3fa2aa1c5a, all of them library files. None is the Factory's own: its package, its
    pages and the container did not change. The changes were read whole for what reaches the hub.
  * No route, listener or command is added to the hub, and no check on addresses, tokens or organizations is loosened. The
    guard's rules were judged by its own reader: third-tip-guard.json.
  * Closed of the lows above: the 23 settings of knobs/cat_project.py are an owner's now (`Knob.owner`). The hub refuses
    an admin who sets or pins one, also through an agent's proposal (config.py `_put`).
  * What reviewers, builders and fix sessions are told changed (auditrun.py, big.py, lanepilot.py). None of it is in what a
    machine sends to the hub.
  * Open as before, all low: the marker of the state fallback compares paths as text; an environment can be neither
    removed nor given to another machine; a roll back goes by a ref's name; a project that turns sensitive after it
    joined a joint plan still shows its task's id and status through the plan's other projects.
  * Not seen: a live agent that deploys on a real machine.
  * The loopback restriction and the separate designated owner review still apply. This record grants no approval and
    changes no deployment.
- 2026-12-24 (T-14837): Independent read-only review of e8426f8853c2 against 94f367e5d852, at 98af170a9c, by the same Claude agent. It
  wrote none of the code.
  * Range: 4 covered files differ from d709916dc4: doctor.py, fmguard.py, replay.py and oracle.py. None is the Factory's
    own, and neither the hub nor a machine's agent uses doctor.py, replay.py or oracle.py.
  * Nothing changes in the hub: no route, listener or command, and no check on addresses, tokens or organizations. The
    guard's part was judged by its own reader: guard-4-guard.json.
  * Open as before, all low: the marker of the state fallback compares paths as text; an environment can be neither
    removed nor given to another machine; a roll back goes by a ref's name; a project that turns sensitive after it
    joined a joint plan still shows its task's id and status through the plan's other projects.
  * Not seen: a live agent that deploys on a real machine.
  * The loopback restriction and the separate designated owner review still apply. This record grants no approval and
    changes no deployment.
- 2026-12-26 (T-10509): Author review of the Factory overview and Sampo hooks for 5cd31ecc30fe against e8426f8853c2.
  * I reviewed the changes since 98af170a9c to the shell, Glass, the report adapter, the view links and the four
    fixture screenshots. Find searches the mounted view in the browser and clears its results when the view ends.
    Report text uses text nodes. Links encode the organization and task IDs and open the existing views. Retry
    repeats the same reads. No new hub endpoint, external resource or write action was added.
  * The project list only uses the current organization’s machine reports. The registry and reports have separate
    failure states. In live.py the queue preview samples the same visible projects in rounds and the lane title
    respects the existing field limit. No new report field, data source or permission is involved.
  * In core.py only a comment about observed commit timing changed.
  * The other covered changes affect hooks.py, scorecard.py and selfcheck.py. They change local admission, routing
    notices, worktree guidance and automatic task filing. They leave the hub's listeners, session handling, CSP,
    scopes and deployment controls unchanged.
  * I tested the UI against local fixtures, verified the public files on the local hub and checked a fresh local
    agent report. Existing residuals and the separate designated owner review still apply. This entry records
    the author's checks and grants no approval for a merge or deployment.
- 2026-12-26 (T-10509): Author review of the Projects refresh and figure rendering fixes for 5fb456ee632a against 5cd31ecc30fe.
  * A rename of the same project ID keeps the mounted controls. Labels are updated as text. The form still
    submits to the same project ID in this organization. No new data source, storage or permission was added.
  * The works.py renderer requests grayscale text coverage so LCD color fringes cannot distort the contrast
    reading. The isolated browser keeps its existing environment and network restrictions. The threshold is unchanged.
  * I checked the rename and draft in Chromium and reproduced the LCD contrast problem. Existing residuals
    and the separate owner review still apply.
- 2026-12-26 (T-12210): Author review of the screenshot and CLI changes for 0ccc40c742a3 against 5fb456ee632a.
  * I checked the desktop
    and phone captures in both themes against the fictional test hub, including Projects, Pipeline and Queue.
    The sign-in fields are empty. The capture run used no live organization, user session or enrollment token.
  * In the shared CLI, Smith now summarizes the first redacted compiler or test error for a failed check.
    It does not execute diagnostic text, change exit codes or affect Factory commands or enrollment.
  * No change to handlers, permissions, listeners, authentication or browser code in the Factory. Existing limits
    and the separate owner review still apply.
- 2026-12-26 (T-4670): Author review of worktree reminders, Smith and card input hints for eea2eb32912a against 0ccc40c742a3.
  * The Stop hook only suggests a return for a verified visiting lead. The project, main checkout and
    nested worktree must match. The path is shell-quoted. No command runs on behalf of the user.
    The existing confinement decision and builder permissions are unchanged.
  * Smith can ask for missing criteria once. Plan validation and the ordinary guard still apply.
    A warning about filtered commands does not change exit status or verification evidence.
  * Examples for invalid read-card inputs use fixed sample paths and values for bundled cards.
    They do not apply changes, infer targets, or cause retries. Factory handlers, access controls
    and network listeners are unchanged. Existing limits and the separate owner review still apply.
- 2026-12-27 (T-6090): Author review of Smith worker limits and test selection for 490f1101aa42 against eea2eb32912a.
  * A shell job has at most the remaining run time. Workspace waits count toward the deadline.
    A suggested project test can give feedback when only the recorder can access a generated check.
    The original criteria still require evidence. Worker filesystem permissions are unchanged.
- 2026-12-27 (T-4282): Author review of Smith plan repairs for 117b3cf21e32 against 490f1101aa42.
  * Extra criteria stay within the eight-check limit and pass through the ordinary plan checks.
    The worker still needs to verify them. The path question can only supply tracked names to
    a single incomplete step. Its answer cannot replace the step or issue a command.
  * Removing redundant headings and initial inline code formatting leaves the interpretation
    checks in place. No changes to Factory handlers, authentication, permissions or network
    listeners. The separate owner review still applies.
- 2026-12-27 (T-2878): Author review of Smith file arguments and local patch handling for c80b93d10f41 against 117b3cf21e32.
  * The local reader accepts a bounded single-file proposal only on an eligible turn. It checks
    project paths, links, hidden files and planned scope before loading text. A malformed patch
    cannot supply a nested command. Native tools take precedence.
  * Existing files need ordered, unique anchors and unchanged source at application. Additions
    use exclusive creation. Both actions still pass through the normal guards. Search checks
    the same file constraints and repeat notices omit the source loaded by the reader.
  * Missing write arguments stop before file access. Factory endpoints, authentication,
    network listeners and model routing are unchanged. The separate owner review still applies.
- 2026-12-27 (T-11373): Author review of calling-card selection for c35d1923271f against c80b93d10f41.
  * The picker applies the result limit after eligibility checks. Smith can retain additional
    read cards for a read-only phase. Each phase still shows at most five matches. Write cards
    stay out of read-only prompts. The extra choices use the same reach and backoff checks.
  * Selection runs no card code. Execution permissions, confinement, model routing and Factory
    endpoints are unchanged. The separate owner review still applies.
- 2026-12-27 (T-14520): Author review of calling-card input checks for b57d4dab9305 against c35d1923271f.
  * Read cards check nested inputs against the declared schema before generation. Missing paths
    in lists use the existing path hint policy and one listing per call. No hint is applied as input.
  * The MCP description and read-card examples use fixed sample values. The change grants no
    new tool access or retry permission. Write checks, confinement, Factory routes and listeners
    are unchanged. The separate owner review still applies.
- 2026-12-27 (T-10518): Author review of the Tasks view for a5da61246cce against b57d4dab9305.
  * The view uses the same machine reports. Each column reads one known counter and uses only
    nonnegative safe integers to size its bars. Machine names stay in text nodes, titles and
    accessibility labels. Pagination uses the existing read path. The four screenshots show
    the fixture fleet. No route, permission, listener or model setting changed.
  * The separate owner review still applies.
- 2026-12-27 (T-12452): Author review of Queue and Pipeline for a8d022b32964 against a5da61246cce.
  * Both views combine the existing machine count and preview locally. The total uses
    nonnegative safe integers and row counts. Missing counters leave partial totals
    labeled. Selection and pagination still use the same machine reports. Names and
    titles stay in text nodes. The views add no request, order or permission.
  * The eight screenshots use the served fixture fleet. The separate owner review still applies.
- 2026-12-27 (T-2939): Author review of Smith's file selection for 29bcf477d386 against a8d022b32964.
  * Smith orders tracked paths for the existing fenced planner and closing prompts.
    One optional local Git log reads names only. Removed paths cannot enter the list.
    Search parses literal paths before checking visibility, ranks visible matches
    and counts overflow after filtering. No model choice, tool permission, endpoint
    or access to the Factory changed.
  * The separate owner review still applies.
- 2026-12-27 (T-2974): Author review of lake identity lookup for 4d5ebbc92569 against 29bcf477d386.
  * The lake and isolated Jeff intake evaluation use one local Git config read per
    distinct project root to find names to strip. The command uses fixed arguments,
    the existing Git runner and a five-second timeout. It no longer queues behind
    verification commands. Exclusion rules, exports and Factory routes are unchanged.
  * The separate owner review still applies.
- 2026-12-27 (T-4493): Author review of Smith's step handoff for d9344920aada against 4d5ebbc92569.
  * Smith keeps the requested line range in the run. It reads that range again through
    the normal path and visibility checks and includes it in the existing data envelope
    if it fits. Only the reader's own final continuation line can mark the end of a range.
    No change to Factory routes, permissions, model routing or prompt budgets.
  * The separate owner review still applies.
- 2026-12-27 (T-1398): Author review of Smith whitespace matching for d1812a1952d6 against d9344920aada.
  * Smith locates a unique normalized span in the supplied text. It preserves indentation
    preceding the selected text and consumes the requested boundary newlines only when
    present. Both the preview and editor still check the resulting edit with the guard.
    No change to routes, permissions, file access or model selection.
  * The separate owner review still applies.
- 2026-12-27 (T-10514): Author review of the Costs model breakdown for 649ee93e57d6 against d1812a1952d6.
  * The optional usage query returns model labels already in the selected org's usage rows. It uses
    fixed grouping columns and the existing group limit. Labels go through the same cleaning and
    64-character limit as other names. The browser displays them as text and filters in memory.
  * Checked the report through the hub, denial across organizations, separate cached answers,
    totals, missing labels, long names and rendering in Chromium. No new collection or write scope.
    The separate owner review still applies.
- 2026-12-27 (T-15210): Author review, by a Claude agent, of the self-check, usage and guard lane for 80405eccbf06 against 649ee93e57d6.
  * The concern names, the usage scan and the self-check lines are kept in the project's state folder between
    calls. Each file holds task and feature names already in that folder, is replaced in one step and is read
    again in full when it is missing, broken or old. The self-check may run as one detached process of the same
    user with fixed arguments and that user's own environment, in which only relative state, home and temp paths are
    made absolute.
  * The lane review waits no longer for a commit it recorded itself. Smith refuses .GIT in any letter case in a
    patch path. A hook note reads a script named like a GNU tool as the file it is.
  * fmsmith_context.py is the usual four-line old import name of sampo.smith_context. It runs nothing else.
  * The search for a repository's top folder passes over an empty .git in a shared temp folder, as git does. Any
    other .git, also one that can't be read, still counts.
  * No Factory route, permission, listener, credential or model setting changed. The separate owner review
    still applies.
- 2027-01-01 (T-15873): Review by Claude agents of the shared library for 2d5bf0e76446 against 80405eccbf06.
  * Who read it: a reviewer agent that wrote none of it followed the factory package's imports, with no diff at hand. The
    lead agent, which wrote parts of T-15847, T-15870 and T-15853, read the changes of cost, budget and models, and those
    that came after the reviewer: T-15597's in cli.py, a docstring of T-13957 in pr.py and two list entries of this lane.
  * No Python of the factory package, no start script and no page script changed. The Factory web folder got new pictures
    of the looks and three lines in its design notes.
  * New modules (the exams, sealed.py, libgrow.py, treerun.py, base/deniedfiles.py) are not imported by the factory
    package. treerun.py starts programs and ssh, and only from `sampo tree`.
  * What the hub reaches and what changed there: a merge order runs the same lane merge as before, with a stricter
    design check, tool check and criterion guard. The order still takes a fixed verb, a checked task id and a project that
    exists. cost.py prints settled design checks in the day's report, budget.py refuses a task cap to a runner's child,
    models.py reads streamed replies; the hub uses only its address checks and its settings reader.
  * A stored check whose script sets a temp folder runs again (T-15870). Its text comes from a task on this machine,
    never from a request to the hub.
  * Not read in full: the exam modules, handclose, concerns, cpu, steer, fits, louhi, the command guard and the write
    fence. None was found on a path from a request or from the start of the hub.
  * The separate owner review still applies.
- 2027-01-01 (T-15897): Review by Claude agents of the second id for 5fd393c47243 against 2d5bf0e76446, hub a35fd6991d39.
  * The lead agent wrote the change. Its readers are the two review agents of its lane, which wrote none of it; it merges only
    after both have passed it.
  * security.py: hub_id and recorded_hub_id are new, and tree_id's digest moved to a helper with the same bytes in the same
    order. The suite calls both new functions, and no route, gate or start check does. The start of an exposed hub reads the
    `Code id:` line alone, and a record with only the hub line is refused.
  * record_edit_reason, the check of an edit to this record, holds both lines to the same rules (_moved_id_reason). One rule
    went: a `Code id:` may now move in a change to the record alone, since code merges before its review. fmguard.py: a confined lane can't write the new line either, and
    lanes.py tells the builder so. release.py: a release refuses while the `Code id:` is older than the code, a ship says it.
  * No Factory route, permission, listener, credential or model setting changed. The separate owner review still applies.
- 2027-01-01 (T-16034): Review by a Claude agent of the hub alone for hub c993c31bc2b2 against a35fd6991d39.
  * The lead agent read the whole change, seven lines of orgs.py that a builder wrote for T-14015. Nothing else of the hub changed.
  * `_url_ok` now reads the port of a remote address as text and refuses one that is not all digits (`-p`, `-0`, `+1`): ssh could
    read it as an option. It only refuses more. The checks of the user, the host and the path are as they were.
  * The `Code id:` stays: the rest of the package was not read for this entry. The separate owner review still applies.
