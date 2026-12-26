# Sampo Factory

The **hub** serves the dashboard and stores reports. An **agent** on each connected machine sends the work it sees about every 15 seconds. A browser can sign in to an empty hub before any agent has reported.

[Open the Factory](#open-the-factory) · [Find active work](#finding-active-work) · [Troubleshoot missing work](#if-the-factory-looks-empty) · [Security and review](factory-security.md)

## Open the Factory

Install [Sampo](../README.md#quick-start) first. Run the following steps as the user who runs Sampo, with the same home and data settings. On a new hub, replace the example names and create the organization **once**. Save the printed owner token privately. For an existing store, use `sampo factory org list` to check the organization.

```bash
sampo factory token new --org Acme --member Sam
```

### Linux with systemd user services

```bash
sampo factory install
sampo factory open
```

For a local loopback hub with one organization, install can enroll the current machine from the local store. Use `sampo factory install --org Acme` to choose between organizations. Check **Machines** for a recent report, then **Overview** for active work.

### Without systemd

On macOS or a machine without systemd user services, keep both processes running. In the first terminal, start the local hub.

```bash
sampo factory serve
```

In a second terminal, open the browser and start the agent. The Bash example uses a hidden prompt for the **machine enrollment token** printed by `token enroll`. Keep the owner token for signing in. The parentheses limit the environment variable to the subshell.

```bash
sampo factory open
sampo factory token enroll --org Acme
(
  read -r -s -p "Machine enrollment token " SAMPO_FACTORY_ENROLLMENT_TOKEN
  printf '\n'
  export SAMPO_FACTORY_ENROLLMENT_TOKEN
  sampo factory agent --hub http://127.0.0.1:8080
)
```

On subsequent starts, run `sampo factory serve` and `sampo factory agent --hub http://127.0.0.1:8080` in separate terminals. The agent reuses its saved machine token. Ctrl-C stops the foreground process in each terminal.

### Sign in and navigate

`sampo factory open` opens a one-time sign-in link. On the local hub you can also open `http://127.0.0.1:8080/` and sign in with your owner token. Keep sign-in links and tokens out of screenshots and logs.

**Overview**, **Projects**, **Tasks** and **Machines** are always close at hand. The desktop sidebar also shows **Sessions** and **Costs**. Open **More views** (**More** on a phone) for the other tools. Each has a description and a link you can bookmark.

Options:

- `--port N` picks the port (`0` picks a free one and prints it). `--data DIR` (or `$SAMPO_FACTORY_DATA`) sets the state
  folder; the default is `$XDG_STATE_HOME/sampo-factory`, else `~/.local/state/sampo-factory`. `token new` takes the same `--data`.
  `install` makes that folder private to your account (0700) and writes the folder a link leads to into the unit. It refuses
  one that belongs to another account, or that others can open and that holds other files.
- The server listens on `127.0.0.1` only. Any other `--host` is refused unless the security gate passes (a `trusted_proxy`
  setting and the review record in factory-security.md); `serve` prints the reasons and exits 2. A hub on `127.0.0.1` needs
  the same record once `trusted_proxy`, `allowed_hosts` or `--allow-host` says that a proxy brings other machines to it.
- `token new` runs once per state folder: it refuses after the first token exists. Later tokens come from an owner
  through the API: `POST /api/v1/orgs/{org}/tokens` with `{"member": "<member id>"}` (tokens:admin; the answer carries the
  token once), and `DELETE /api/v1/orgs/{org}/tokens/{id}` revokes one and the tokens it issued.
- Lost the owner token? `sampo factory token recover --org Acme --member Sam` prints a new one for an existing owner,
  on the same state folder (whoever can read it can run it, like `token new` and `token enroll`). The old tokens stay
  valid: revoke them through the API if they may have leaked. The audit records it as `authz.recover` with the number
  of live tokens the store held.
- `sampo factory open` prints a one-time sign-in link for the page on this machine, valid 60 seconds and usable once, and
  opens it. The browser is handed a private file that leads to the link, not the link itself, so no other account of the
  machine can read it in the process list; the command waits until you are signed in, at most 60 seconds, and removes the file. It signs the browser in with the owner's live token (`--port N` for another port; `--org NAME --member NAME`
  when the store has more than one owner).
- A hub on another machine: run `ssh -N -L 8080:127.0.0.1:8080 you@hub` on the computer with your browser, then
  `sampo factory open` on the hub over SSH, and open the printed link in your browser. Your SSH login is the sign-in: no
  token is copied and the hub stays on `127.0.0.1`. There is no password or passkey sign-in.
- `sampo factory bootstrap arm` prints the one first-owner token, once; it is refused once any was armed, and nothing else
  arms it. `sampo factory bootstrap rotate` replaces an unused one, `sampo factory bootstrap revoke` ends it for good.
- On the Machines page an owner renews a machine's token (the new one is shown once, with where to put it) or revokes the machine.
- `sampo factory machine revoke MACHINE_ID --org NAME` ends a machine's token at once, too. Its usage rows still count in Costs; an owner
  removes them there (only a member with `tokens:admin` sees the button), or with
  `DELETE /api/v1/orgs/{org}/machines/{id}/usage`. `sampo factory machine rotate
  MACHINE_ID --org NAME` prints a new token for the same machine, once, and ends the old one.
- `sampo factory link PROJECT ROOT --org NAME` names the local clone a project's git claims are read from (its remote
  `origin`, or `--remote`). After it, the Claims page and `GET /api/v1/projects/ID/claims` show who holds which task, to
  everyone who may read the org. ROOT is the repository's own root; it may have no commit yet. A repository another org's project is linked
  to is refused unless you add `--shared`. This verb is yours to run too: the guard refuses it to an agent.
- The verbs that print an owner's sign-in or a machine's token (`token new`, `token recover`, `open`, `bootstrap arm`,
  `bootstrap rotate`, `machine rotate`) are yours to run: the guard refuses them to an agent.
- The hub answers only the Host names `localhost`, `127.0.0.1` and `::1`; any other Host gets 421, so a DNS name
  that an attacker points at this machine cannot read the hub. Add names with `"allowed_hosts": ["factory.example"]`
  in `config.json`, or `sampo factory serve --allow-host factory.example` (repeatable), each a bare
  name with no `https://` and no path. A hub bound off loopback does not start without one ([Behind a proxy](#behind-a-proxy)). `sampo factory install --local-hub --hub https://factory.example` passes the URL's
  name to the hub unit itself.
- Removing a member (`DELETE /api/v1/orgs/{org}/members/{id}`) revokes their tokens and their sessions in the same step.
- Lowering a member's role revokes their tokens and sessions that hold more than the new role, and every token those
  issued. If that was your own token too, `sampo factory token recover` on the hub makes you a new one.
- A cookie session dies with the API token that started it, and with anything above that token.
- `sampo factory org list` prints the orgs the state folder holds (`--json` for an object).
- `sampo factory token enroll --org NAME` prints a machine enrollment token for the org, once, valid 24 hours. A
  machine trades it for its own report-only token: set it as `SAMPO_FACTORY_ENROLLMENT_TOKEN` for `sampo factory agent`
  or `sampo factory install`. The machine's own token stays in its state file.
- A systemd deploy or rollback runs only for a unit the machine's owner lists in `factory-units.json` in Sampo's state
  folder: `{"app.service": "/srv/app"}` (T-14211). The folder holds `releases/TAG/`, and the unit runs from `current`, a
  link Sampo points at the deployed tag. The release before it stays as `previous`: a rollback returns to it, and so does
  a deploy whose unit is not active 5 seconds later. `{"app.service": null}` allows a plain restart, with no rollback. A
  unit that is not listed (`sshd.service`) is refused.
- A compose job runs only for a project and file, and a docker build only for a folder, that the machine's owner lists in
  `factory-docker.json` beside it: `{"compose": {"shop": "/srv/shop/compose.yaml"}, "build": ["/srv/app"]}`. With no file
  every such job is refused. A docker logs job reads only a container a Factory deploy started.
- `sampo factory install` (T-12236) defaults to two local user units, `sampo-factory-hub.service` (the hub) and
  `sampo-factory-agent.service` (this machine's agent), reloads systemd and starts them. It needs `systemctl --user`.
  A fresh local agent can enroll from the hub store. For a remote hub, provide an enrollment token on the first run.
  Install stops and disables the
  old live page service (`sampo-live.service`) only after the Factory's store holds this machine's live rows.
- For a hub on another machine, use `sampo factory install --hub https://factory.example`. This installs
  only the agent. Upgrade the hub first. Installation checks its HTTPS session and verifies its identity before
  sending a saved machine token. The hub checks storage of the live rows and usage IDs. A missing confirmation
  leaves the old page running. For a local hub behind a named HTTPS proxy, include `--local-hub` so the
  installer also manages the loopback hub and checks its listener. Local enrollment from the store requires
  a loopback URL.
- `sampo uninstall` stops and removes both units, brings back the live page service that install disabled, and
  removes the recorded hub URL and this machine's agent token from the state folder.
- `sampo factory agent` runs this machine's agent in the foreground: it enrolls once with the token, then posts the
  machine's live report (sessions, lanes, trains, task counts, usage, and the overview feeds below) to the hub every 15
  seconds. Before each report it
  asks the hub a challenge that carries no token, and sends the machine token only when the answer is the hub's proof
  (an HMAC keyed by the token's hash): a process that binds the hub's port while the hub is down never receives it.
  The check is one extra small POST per tick: 2.95 ms each on a loopback hub (300 in a row, a new connection each),
  so 17 s of hub time a day for one machine and about 28 minutes a day, 2% of one core, for 100. A hub built before
  this check answers 404 to it: upgrade the hub first, then the agents (an agent ahead of its hub sends no report and
  logs that once an hour).
- With no `SAMPO_FACTORY_ENROLLMENT_TOKEN` in the shell, `sampo factory install` for a hub on this machine mints the
  token itself from the store in the data folder: the store's only org, or the one `--org NAME` names. One command
  starts the hub and the agent. A hub on another machine still needs the token from its owner (`token enroll`).
- `sampo watch --web` prints the Factory's address: the hub URL in the environment, else the address install recorded.

Verbs, all under `sampo factory`: `serve`, `agent`, `install`, `org list`, `token new`, `token enroll`, `token
recover`, `open`, `bootstrap arm`, `bootstrap rotate`, `bootstrap revoke`, `machine rotate`, `machine revoke`, `link`; `sampo
uninstall` removes what `install` wrote. The hub's one port is 8080 by default (`--port`), on `127.0.0.1`; the container
exposes the same port. The agent posts to `http://127.0.0.1:8080` unless `SAMPO_FACTORY_HUB_URL` or `--hub` says another.

Roles and scopes are T-10506's (authz.py): viewer reads, member adds projects, maintainer deploys, admin and owner
manage tokens and members. Viewers, members and maintainers also read the org's settings (`config:read`); admins and
owners write them (`config:write`).

**Project roles** (T-10617). Per project a member holds one of viewer, developer, reviewer, maintainer, owner; each holds
what the one below does and one thing more: developer files, reviewer approves, maintainer merges and deploys, owner
changes settings (a repo counts as a setting). An org owner or admin owns every project; anyone else holds the role
given on the project, else the default of their org role (member: developer, maintainer: maintainer, viewer: viewer).
`GET /api/v1/orgs/{org}/projects/{project}/roles` lists everyone's role and what the caller may; `PUT` and `DELETE`
`.../roles/{member}` give and take back a role (a project owner only). The overview's project tree shows your role on
each project and who holds a role given on it. Adding a repo and starting or rolling back a deploy are checked against
the project role; filing, approving and merging are Sampo's own and not Factory routes yet.

**Organization settings** (T-10572). `GET` and `PUT /api/v1/orgs/{org}/config` read and write an org's layer of the
settings (the knobs registry): one change per PUT, a value (cleaned by its setting's type), an unset, or a pin with its
reason. `config.install(store)` makes the store the organization layer of `sampo.knobs.layers`, in place of the file under
Sampo's state. Every write is an audit row and a `config.changed` event.

**Audit retention** (T-11171). The hub cuts audit rows older than `audit_keep_days` in `config.json` (default 90, the
newest 1000 rows always kept) at start and once a day. The cut keeps the chain checkable: the last row cut is kept as the
anchor the chain is verified from, and one `audit.prune` row records the cut. Presence events and every other table are
kept.

The Members page adds and removes members and changes their roles (admins and owners), and makes a sign-in token for one (owners).
Such a token works for 7 days and ends when the owner who made it signs out. One made over the API with the owner's own token
(`POST /api/v1/orgs/{org}/tokens`) ends with that token instead.

Known gap: an environment that belongs to no machine has nothing to run its deploys, so one answers 503 (see "Deploying to a machine").

## Finding active work

These are real browser captures of the **Glass** interface with a fictional organization. The [tour](https://chasesunstrom.github.io/sampo/#factory) also shows **Lanes**. Open a screenshot at full size to read the smaller labels.

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="../plugin/web/factory/design/shots/served/org-390-dark.png">
  <source media="(max-width: 600px)" srcset="../plugin/web/factory/design/shots/served/org-390-light.png">
  <source media="(prefers-color-scheme: dark)" srcset="../plugin/web/factory/design/shots/served/org-1440-dark.png">
  <img src="../plugin/web/factory/design/shots/served/org-1440-light.png" width="960" alt="Overview shows three projects, six sessions and two blocked lanes in the Northwind Labs fixture">
</picture>

The Glass overview starts with **Current work**. Select a project to see the tasks in focus, sessions, jobs,
upcoming tasks and lanes that its machines reported. A session in the main checkout can appear before a
builder creates a lane or makes a commit. The same task number can exist in several projects. Following
a lane or queue link keeps the project key when the report supplies one.

**Projects** lists activity by project key, including projects without a registration. **Registered projects**
are the organization's records for repository access. When there is work and the registry is empty, open
**Set up projects and teams** to manage access. Viewing a report never creates a registration. An unavailable
feed is identified separately so you can still see the records from the other one.

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="../plugin/web/factory/design/shots/served/projects-390-dark.png">
  <source media="(max-width: 600px)" srcset="../plugin/web/factory/design/shots/served/projects-390-light.png">
  <source media="(prefers-color-scheme: dark)" srcset="../plugin/web/factory/design/shots/served/projects-1440-dark.png">
  <img src="../plugin/web/factory/design/shots/served/projects-1440-light.png" width="960" alt="The three projects reporting work and the two registered projects are counted separately">
</picture>

**Tasks** groups counts by status. A task can contribute to more than one count. Active counts lanes in
working stages, while Sessions counts live sessions on connected machines. **Queue** shows the backlog
total and previews up to 12 tasks per machine. Each machine takes one task at a time from each project,
keeping each project's own order. The preview doesn't change what builders run.

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="../plugin/web/factory/design/shots/served/queue-390-dark.png">
  <source media="(max-width: 600px)" srcset="../plugin/web/factory/design/shots/served/queue-390-light.png">
  <source media="(prefers-color-scheme: dark)" srcset="../plugin/web/factory/design/shots/served/queue-1440-dark.png">
  <img src="../plugin/web/factory/design/shots/served/queue-1440-light.png" width="960" alt="Queue shows 20 tasks waiting with a shorter preview of upcoming work">
</picture>

In **Needs attention**, pending decisions come first. A machine at 90% memory or disk use, a reached
daily cap, failing tests and blocked lanes also appear here. A CPU warning means the one-minute load has
reached the machine's CPU count. Selecting a finding opens the relevant report. Decisions still happen on
the reporting machine. An offline machine contributes its last report but its old tests, load and questions
do not raise live alerts.

**Lane activity** shows up to five lanes. Each bar measures time since the task brief was updated.
**Moving** requires a working stage, an online machine and no known update older than a day.
**Held** includes idle and offline lanes. **Older** groups lanes last edited over a day ago. If all
lanes are older, **Last lane updates** shows the latest three and the attention list groups old blockers
into one entry. Select a row to see its step, model and machine. Use **All lanes** to clear the selection.

Press **Ctrl+K** or **⌘K**, or select the magnifying glass, to find a view. Pages with machine reports
also search the reported projects, lanes, focus tasks and queue previews. Use the arrow keys to move between matches,
Enter to open one and Escape to close. Search runs in the browser and clears when you leave the view.

In **Spend today**, point at an hour or focus the chart and use the arrow keys, Home and End. The selected
hour uses your browser's local time. The chart lines up machine reports by timestamp. The daily total uses
the day of the newest spend report and lists how many reports were from a different day. Estimated charges
count toward the cap and are disclosed separately. After a failed refresh, **Retry** reads the failed feed
again while the last report stays visible.

## If the Factory looks empty

| Symptom | Check |
|---|---|
| **Machines** is empty | Check the selected organization and run `sampo factory org list` on the hub. Start a reporting agent or use the local install above. A browser sign-in only connects the browser. |
| Machine offline or last report stale | Allow a reporting interval. On Linux run `systemctl --user status sampo-factory-hub.service sampo-factory-agent.service` on the relevant machines. With foreground processes check both terminals. Upgrade the hub before its agents. |
| A repo appears under **Projects** but has no registration | **Current work** comes from machine reports. Use **Set up projects and teams** to manage repository access. |
| A local session appears in Sampo but no project is visible | Check that the agent runs as the same user with the same Sampo home. Check the hub URL and state folder. Clear any search or project filter. |
| Sessions are active but **Lanes** is empty | Start with **Overview → Current work** or **Sessions**. A main-checkout session can run without a parallel builder. |
| **Queue** shows fewer rows than the total | The preview is capped per machine. Open the relevant project and compare with `sampo` in its checkout. |

For the local services, `journalctl --user -u sampo-factory-agent.service -n 40` shows recent agent messages. Keep private paths and sign-in details out of shared logs.

## The pipeline, and steering it (T-12761)

The Pipeline page shows every lane under its stage, the merge trains with their gates, the queue preview, and each machine
with its test slots. A machine that lets it can also be steered from there:

| Button | What runs on the machine |
|---|---|
| Move up, Move down | `sampo task set T-N priority=urgent`, or `normal` |
| Hold, Release | `sampo task block T-N`, `sampo task unblock T-N` |
| Merge now | `sampo lane merge T-N`, with all its gates; for admins and owners. It says started, then done or why not |
| Pause, Go on | Sampo's machine-wide pause; Go on lifts only a pause that was set from here |

A machine takes no orders until you say which. On that machine, write `factory-orders.json` beside `factory-agent.json` in Sampo's
state folder (`~/.claude/sampo/state`, or `~/.claude/foreman/state` for an older install), with the ones you want:

```json
{"take": ["raise", "lower", "hold", "release", "merge", "pause", "resume"]}
```

The buttons show after its next report. The machine fetches an order at its next report too, every 15 seconds; one that
nobody fetched within 10 minutes is dropped, not run later. "Orders given" lists who gave which, and what the machine answered.
Maintainers and above may give orders, unless their role on that project is lower. An order is withdrawn when whoever gave it has
left, was given a lower role or signed out before the machine fetched it. A held task that has no lane stays on the page under
"Held", with its Release button.

Sampo reads this file, `factory-units.json`, `factory-docker.json` and `factory-share.json` only when they are yours alone to write:
a link, another user's file, or one that a group or others may write counts as an error, and nothing on it is allowed.

## Deploying to a machine (T-12211)

The hub never runs a deploy itself. An environment belongs to one machine and to one of the targets that machine's owner lists;
the machine checks the ref, builds it and puts it live, and the Deployments page shows each step.

On the machine, write `factory-deploys.json` in Sampo's state folder, yours alone to write (`chmod 600`):

```json
{"web-prod": {"project": "web", "kind": "compose", "spec": {"project": "web", "file": "/srv/web/compose.yml"},
              "build": true, "gate": ["/srv/web/check.sh"]}}
```

| Field | What it is |
|---|---|
| `project` | The project of the hub that this target belongs to, by its name or its id. No other project can use it, and it serves one environment. The id is safer: a project can be renamed |
| `kind`, `spec` | `compose` with `project` and `file`, `docker` with `name` and `image` (no tag: the ref is the tag; `ports`, `env`, `volumes` and a build `context` too), or `systemd` with `unit` |
| `gate` | The check that says a ref may go live, as a program and its arguments. It gets `SAMPO_DEPLOY_REF` and `SAMPO_DEPLOY_TARGET`. A target without one takes no deployment |
| `build` | `true` when this machine builds the ref first. Without it, the image or release must be there already |

The target must also stand in `factory-docker.json` or `factory-units.json`, as before. After the machine's next report, pick the target
under "Runs on" when you add an environment. The hub sees a target's name, project and kind, never its paths. Each step may take 10 minutes
and runs at most once. A deployment that no machine fetched in 10 minutes has failed, and so has one whose starter may no longer deploy. A roll back
puts the ref back that was live before, without the gate or a build; the machine takes only a ref that it had put live itself; for `systemd` that needs a release folder.

## What the hub records and the work tree

Every change a viewer would see lands in the hub's event log (the `events` table the live stream and the views read): a
machine going online, offline or revoked (`machine.online`, `machine.offline`, `machine.revoked`), a report whose
sessions, lane stages or task counts moved (`machine.report`, never a heartbeat that only moved clocks), and a lane's
moves (`lane.new`, `lane.stage` with the train it is on, `lane.land` once a lane that was in its train is gone;
`lane.commit` and `train.gate` come from a producer that names them). The page's event stream replays from any
`Last-Event-ID`; each pull reads each org by its `(org_id, seq)` index and merges the runs, so a replay from the start
sorts nothing. After a reconnect the page reads its view again, so a replaced store cannot leave the old view up.

The **Work tree** (nav item, `GET /api/v1/orgs/{org}/tree`, scope `orgs:read`) folds the org's lane and train events into a
tree: one request, its tasks, their lanes, each lane's commits and train, and the trunk the landed lanes join. A node's
colour is its state (queued, running, review, train, landed, failed). `GET /api/v1/orgs/{org}/tree/{n}` is the same tree
after the first `n` events, which the page's scrubber and Replay button use; the zoom control scales the drawing. A lane
with no `lane.commit` event has no commit node: the page says none was recorded, and draws none.

## Changes (T-10618)

Every change has a page: a task, a lane, a commit or a train. The **Changes** nav item lists the work tree's tasks, lanes and
trains; each is a link (`#/orgs/<org>/changes?kind=lane&id=T-1`), and the Lanes list and each train card link to theirs.
`GET /api/v1/orgs/{org}/changes/{kind}/{id}` (scope `orgs:read`, 404 for a change the recorded events do not hold) answers
the page: where the change sits (task, lane), its lanes, its commits, a train's gates, and the evidence, review findings and
tests noted on its lanes. A lane's or commit's page draws each commit's unified diff, one folded card per file with
a syntax highlight for common languages, as unified rows or side by side (the choice is kept in this browser's localStorage).
The page shows only what was recorded: a `lane.commit` event may carry `diff` (a unified diff, cut at 20,000 characters and
said to be cut), and a `lane.note` event `{lane, note: evidence|finding|test, text, result: pass|fail|open}` adds a note.
A commit with no recorded diff says so. The hub keeps a diff apart from its event, for as long as the event: only a lane's or
commit's page reads it, never the tree, the map or the event stream.

A machine's agent can send each new commit of a lane with its diff, secrets masked. A diff is source code, so no hub gets one,
this machine's own included, until you write `{"diffs": true}` in `factory-share.json`, beside `factory-agent.json` in Sampo's
state folder on that machine. **The same word also sends text from the lane's brief:** the commands of its checks with the end of their
output, the reviewers' words and their findings, secrets masked. A finding is shown as open until its reviewer has passed the lane.

## The Floor and its looks

The look is one choice for the whole page (T-12696, T-13761): the **Look** switcher in the sidebar lists ten looks (Glass,
Signal board, Manifest plate, Night floor, Current, Orrery, Flow, Pneumatic, Braid, Metro), each in light and dark. The pick is html[data-look]
(`plugin/web/factory/looks.js` and `looks.css` re-token the whole app for it), kept per browser in localStorage, and a switch
needs no reload. The Overview is the picked look's own page (`page-<look>.js`, mounted by `pages.js`), edge to edge beside the
sidebar, drawn from the hub's real lanes, trains and spend.

Those pages also read the **overview feeds** each machine's report carries (`live.feeds`, T-13761), every one read from the
project state on that machine and rebuilt at most once a minute: `landed` (the ledger's `lane_landed` and `land_train` rows of
the last 24 hours: each landing's time and tasks, the trains among them, how many lanes the newest train left out, the median
minutes from a lane's birth to its landing), `spend_day` (today's dollars from `state/spend.jsonl`, each hour of the last day,
and the budget's day cap with the number of pooled accounts), `allowance` (the statusline's weekly reading through
`budget.forecast`: used, the share of the week gone, the projection at the reset, when it fills, this week's samples; the newest
10-minute sample stands in while no snapshot carries one), `focus` (the active brief: stage, steps, criteria), `guard` (the
guard's last hour: allowed, refused, top rules) and `queue` (up to twelve runnable tasks across reported projects). A sensitive project adds to none of
them. The hub rebuilds each feed, like the rest of the report, from the fields it knows (`plugin/lib/sampo/factory/report.py`) and leaves
out a value that is not one of them, without refusing the report; the machine's row on the Machines page says how much was left out.
`GET /api/v1/orgs/{org}/machines` gives 100 machines at a time (`next` names the one to ask on from with `?after=`), each field once in
the machine's row, null when it was not sent, and a
page names a feed no machine sent instead of guessing it.

The **Floor** (nav item, `plugin/web/factory/floor-looks.js`) draws the lanes the machines report, grouped by stage, as one of
four mechanisms the page's look maps to: **Orrery** (a ring per stage, a bead per lane that travels its ring and moves out or in
when the lane changes stage; also Glass and Orrery), **Current** (a liquid tank per stage on one scale; also Current, Braid, Flow,
Pneumatic), **Manifest plate** (an engineering sheet: title block and a hatched bar per stage; also Manifest plate and Signal board)
and **Night floor** (a room per stage, lanes as numbered squares that walk between rooms, a numbered ledger). Every mechanism reads the
same machines answer (`GET /api/v1/orgs/{org}/machines`: each lane's stage, step, train and start) through one fetch loop,
invents no number, and wears the page's light or dark scheme. A mechanism is a module `{id, name, blurb, mount(root, ctx), update(state, prev, ctx), theme(ctx), unmount()}`;
`SampoFactory.looks.register` adds one to the Floor table.

The design gallery and its notes are served flat under `/design/` (`/design/gallery.html`, `/design/DESIGN.md`), with no
sign-in: they are the repo's own files, and the gallery's rows are sample data.

## After this update

A hub on `127.0.0.1` with a folder of its own starts as before: tokens, sessions and machines go on. What another install may meet at its
first start, each told in one message that says what to do:

- **A hub off loopback** needs the names its proxy serves it under: `"allowed_hosts": ["factory.example"]` in `config.json`, or
  `--allow-host`. A name with `https://` or a path stops the start, on any hub. One behind a proxy also needs the matching review record.
- **The data folder** must belong to the account that runs the hub: `chown -R` it, or run the hub as its owner. One that others can open
  is closed to `0700`, and the hub says so once.
- **Deploy jobs** for a compose project or a docker build are refused until the machine's owner lists them in `factory-docker.json`; the
  refusal prints the line to add.
- **A probe** of a service on the hub's own machine says only "ok or not", unless `config.json` has `"probe_loopback": true`.
- Usage rows older than 400 days go, and a member's 51st live session ends the oldest.
- **Going back** to the version before: a token that was used since then no longer signs in there (its stored hash is of the new kind), and
  the audit check of that version reports a break. The rows it then writes follow the last row of either chain, so after the next update
  the check of this version reports a break too, until those rows age out (90 days). `sampo factory token recover` makes a new owner token; the machines' own tokens go on.

## Behind a proxy

An exposed hub sits behind a proxy that ends TLS and limits each client: the hub's own caps keep it up, they do not share it out
fairly. In the hub's `config.json` name what the proxy serves it as (`trusted_proxy` too, the proxy's address, when it runs on another
machine and the hub listens for it with `--host`):

```json
{"allowed_hosts": ["factory.example"]}
```

An nginx on the hub's machine:

```nginx
limit_req_zone  $binary_remote_addr zone=factory_requests:10m rate=10r/s;
limit_conn_zone $binary_remote_addr zone=factory_connections:10m;

server {
    listen 443 ssl;
    server_name factory.example;
    ssl_certificate     /etc/ssl/factory.example.pem;
    ssl_certificate_key /etc/ssl/factory.example.key;

    limit_req  zone=factory_requests burst=80 nodelay;   # a page is some forty small files
    limit_conn factory_connections 32;                   # the event streams of a few open tabs
    client_max_body_size  1m;
    client_header_timeout 10s;
    client_body_timeout   10s;                           # nginx takes the whole body before it asks the hub

    location / {
        proxy_pass http://127.0.0.1:8080;
        proxy_set_header Host              $host;
        proxy_set_header X-Forwarded-For   $remote_addr; # set, never passed on: the hub counts its clients by it
        proxy_set_header X-Forwarded-Proto https;
        proxy_buffering    off;                          # event streams
        proxy_read_timeout 1h;
    }
}
```

The hub starts so only with a matching review record ([factory-security.md](factory-security.md)). Try it from another machine:
`curl -sS https://factory.example/api/v1/health` answers, and the same address with another `Host` gets 421.

A machine's agent makes up to 16 requests a minute. When more than some 35 machines reach the hub from one address, raise the `rate` for
that address; the hub itself takes the challenges of 600 machines from one.

## Container

`docker/factory/Dockerfile` builds the same hub into one image (port 8080, state on the `/data` volume). The entrypoint
binds `127.0.0.1` inside the container, whatever arguments it is given, so a published port reaches nothing: what runs in
the container's own network can use it. A folder mounted at `/data` must be owned by uid 10001, and by no one else writable.

## What runs together

`plugin/tests/test_factory_e2e.py` (T-10520) runs the pieces as one: a hub on a real socket, a machine agent that
enrolls and posts a report with a usage row, a provider probed over its stand-in server with its usage read back, and a
deployment on a fake runner (deploy, deploy again, roll back). It also checks that this page names every
`sampo factory` verb the CLI parses and the port the Dockerfile exposes. Run it with
`python3 plugin/tests/run.py test_factory_e2e`.
