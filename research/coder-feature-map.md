# Coder-style orchestration and organization features, mapped to Sampo (T-6501)

The user asked what Sampo has and lacks against a Coder-style platform (coder.com) and its peers, multi-machine and
organization features included. This map has one row per feature. The "Coder and peers" column says what the feature
is on those platforms; that side is from the recon logged on T-6501 and general knowledge, and no web page was fetched
for this pass, so treat it as unverified and re-check before a build quotes it. The Sampo side is read from this repo:
a built or partial row cites the file that proves it, and a gap row cites a task in the queue.

Status words: built (does the job here), partial (a real piece exists, the rest is a task), gap (nothing here, a task
exists), unverified (no source found either way).

## Feature map

| Area | Coder and peers | Status | Sampo evidence | Task |
|---|---|---|---|---|
| Workspaces | a per-user dev environment provisioned from a template | built | a lane is a linked git worktree with its own active task: `plugin/lib/sampo/lanes.py` | T-10544 (task workspace and worker role) |
| Templates | versioned Terraform templates an admin publishes, users start from | partial | `sampo new` scaffolds strict templates and `plugin/templates/brief.md` shapes every lane brief, but a lane has no named, versioned setup recipe: `plugin/lib/sampo/new.py` | T-10596 |
| Tasks for AI agents | a task handed to an agent in its own workspace, results reviewed | built | a brief, a builder lane, a headless review and a merge train with no lead turn: `plugin/lib/sampo/lanepilot.py`, `plugin/lib/sampo/train.py` | - |
| Prebuilds | a warm pool of ready workspaces so a start takes seconds | gap | none: every lane creates its worktree cold | T-6502 |
| Agent boundaries and egress | a per-agent firewall and an allowed-host list | partial | a job can run with no network or only a proxy allowlist (link-local always refused): `plugin/lib/sampo/sandbox.py`; the per-lane allowlist for `sampo run` sessions is not built | T-6503 |
| Organizations | orgs with their own members, templates and provisioners | gap | none: one machine-local profile and one project registry | T-10508 |
| RBAC | roles (owner, template admin, member, auditor) and scoped tokens | gap | none: a grant is per command and per session, not per person: `plugin/lib/sampo/grants.py` | T-10506 |
| Quotas | a per-user or per-group cap on workspaces or spend | partial | `sampo lane max` and an unmerged-lanes cap (`unmerged_max`) refuse a new brief: `plugin/lib/sampo/lanes.py`; no per-group quota | T-6504 |
| Audit logs | an append-only record of who did what, queryable | built | a hash-chained ledger of every event, with `sampo verify-ledger` proving no line was edited or cut: `plugin/lib/sampo/ledger.py`; the Coder side was a 404 in the recon | - |
| Multi-machine claims | one workspace or task owned by one place at a time | built | a task claim is a git ref pushed atomically, so one machine wins and the edit hook refuses the rest: `plugin/lib/sampo/claims.py`, `plugin/lib/sampo/fleet.py` | - |
| Remote runners | provisioners on other machines run the workspaces | gap | none: all lanes run on the machine that launched them | T-6505 |
| Spend budgets | cost limits per group and period, checked before a start | partial | a global ledger with a per-command and a per-day cap, halved near the weekly limit: `plugin/lib/sampo/budget.py`; none per group, project or period | T-6504 |
| Devcontainers | a repo's devcontainer.json defines its workspace image | gap | none: Sampo can run a job in a docker image (`plugin/lib/sampo/sandbox.py`) but never reads devcontainer.json | T-10595 |
| MCP | tools and servers an agent can reach, centrally managed | built | Sampo serves its state as read-only MCP tools and ships a server template: `plugin/lib/sampo/mcp.py`, `plugin/templates/mcp-server/server.py` | - |
| Self-hosted control plane | one server that schedules workspaces across machines | gap | none: no node daemon, no scheduler across machines | T-6506 |
| Shared memory across machines | shared templates and settings for a team | partial | an opt-in repo mirror carries briefs, decisions and research to another clone; grants and the ledger stay local: `plugin/lib/sampo/sync.py` | T-10563 |
| Machine identity | a named agent or runner a server knows | partial | a claim body names its machine, clone and host: `plugin/lib/sampo/claims.py`; the profile is machine-local: `plugin/lib/sampo/profile.py` | T-10561 |

Peers (GitHub Codespaces, Gitpod, DevPod, Daytona, Devin and similar hosted agents) were not researched row by row.
Their features fall in the same rows: Codespaces and DevPod are the devcontainer row, Gitpod and Daytona the prebuild and
runner rows, hosted agents the Tasks row. This is unverified until a `sampo research ask` run cites a page for each.

## Multi-machine and organization, in one paragraph

Today Sampo is one user on one machine with a fleet layer on top of git: a claim ref lets two machines share a queue
without double work, the edit hook reads a cache of that claim and refuses the loser, and an opt-in `.sampo/` mirror
carries briefs, decisions and research. Identity is a claim body (machine, clone, host, session) and a machine-local
profile; lessons and standing rules stay on the machine. What the Coder model adds is a second tier above that: runners
that other machines offer (T-6505), a control plane that schedules onto them (T-6506), and, above the machines, orgs
(T-10508), roles with scoped tokens (T-10506), and quotas and spend budgets by group (T-6504). The queue already holds
the Factory work (T-10563, T-10561, T-10572) that layers machine, organization, project and task; this map found no
orchestration feature that task set misses except devcontainers and named lane templates, filed here.

## Ranked gaps

1. Remote runners (T-6505): the one feature that turns the existing claims into more throughput; every lane is bound to
   one machine's CPU today.
2. Spend budgets and quotas by group (T-6504): the existing ledger already records cost, so the check before a launch
   is the missing half.
3. Per-lane egress allowlist (T-6503): the proxy exists; the lane launch does not use it.
4. Roles and organizations (T-10506, T-10508): needed only once more than one person shares a control plane.
5. Warm lane pool (T-6502): a latency win, small next to the first three.
6. Devcontainer support (T-10595) and named lane templates (T-10596): new here, filed from this map.
7. Self-hosted control plane (T-6506): the largest item; it waits on 1 and 4.
