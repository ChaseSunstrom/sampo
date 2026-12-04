---
id: T-8546
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-30T03:33:07Z
updated: 2026-12-02T22:32:13Z
asked: derived
steer_method_rate: 0.218
---
# On each overnight watchdog tick in `~/.claude/foreman`, run all health checks…
## Raw request
> Overnight watchdog (user asleep; goal: the whole queue landed by morning; never idle, never break things). In ~/.claude/foreman, check, in one or two Bash calls: (1) land: `tail -8 state/projects/foreman-4a056f/land.log` and whether an `fm lane land` process runs; no land running and lanes accepted → `timeout 60 ./plugin/bin/fm lane land --bg`; (2) runner: `pgrep -af '[s]ampo run|[f]m run'`; T-7801 on trunk (`git log --oneline -300 foreman/build | grep -c T-7801`) and no runner → start it the way ~/.cache/claude-ops/scripts/runner_after.sh does; (3) trunk health: last 3 commits, `sampo next` head; a red trunk from a landed merge → fix it in a lane, or revert that merge; (4) disk `df -h /home` (under 9 GB: free lane caches/targets before any train); (5) stuck lanes: lanes parked or 'waiting for the builder's next commit' with no fixer running → launch sampo:fm-fixer agents (worktree isolation, adopt branch foreman/<id>) in one message; (6) builders busy, CPU sane. Act on what's broken, then end the turn quietly (one line, no message unless something changed). Respect all standing constraints (no FOREMAN_PILOT_* env, no sampo ask, no kill of land/runner/pilots, trunk frozen during trains, kith untouched, local models off).
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- On each overnight watchdog tick in `~/.claude/foreman`, run all health checks in one or two Bash calls, fix whatever is broken, and keep the queue moving so every queued task is landed on trunk by morning; never leave the pipeline idle and never break anything.
- **Land:** read `tail -8 state/projects/foreman-4a056f/land.log` and check for a running `fm lane land` process. If none is running and lanes are accepted, start one with `timeout 60 ./plugin/bin/fm lane land --bg`. Never start a second land alongside a running one.
- **Runner:** check `pgrep -af '[s]ampo run|[f]m run'`. If no runner is running and the gating commit is on trunk (`git log --oneline -300 foreman/build | grep -c T-7801` > 0), start the runner exactly the way `~/.cache/claude-ops/scripts/runner_after.sh` does, with no improvised variant.
- **Trunk health:** inspect the last 3 trunk commits and the head of `sampo next`. If a landed merge turned trunk red, fix it in a lane or revert that merge. Never leave trunk red, and never commit directly to trunk while a train is running, since trunk stays frozen during trains.
- **Disk:** check `df -h /home`. If free space is under 9 GB, free lane caches and build targets before any train starts. Only delete regenerable artifacts, never source, branches or state.
- **Stuck lanes:** find every lane that is parked or "waiting for the builder's next commit" with no fixer attached. Launch a `sampo:fm-fixer` agent for each one, all in a single message, each with worktree isolation and adopting branch `foreman/<id>`. Never launch a duplicate fixer for a lane that a…
- **Builders and CPU:** confirm the builders are busy and CPU load is sane. If builders are idle while work is queued, or load is runaway, address the cause rather than ignoring it.
- **Standing constraints:**
- Never set `FOREMAN_PILOT_*` env vars.
- Never use `sampo ask`; the user is asleep and won't answer.
- Never kill land, runner or pilot processes.
- Never touch kith.
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Look at the real surface first (K-25C87E): open the real thing the user looks at (the status report) and record what you see (sampo shot URL, curl); the earlier cause was wrong or incomplete, so find the cause there before changing anything  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-30T03:33:07Z created
- 2026-12-02T22:32:13Z reported again on 2026-12-02T01:49:44Z (K-25C87E, said 6x: clear status and timeline) while open; the work goes on
## Follow-ups captured
