---
id: T-8737
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-30T08:51:13Z
updated: 2026-11-30T08:51:13Z
asked: derived
steer_method_rate: 0.218
inferred_deps: [T-8474]
inferred_why: T-8474: named in its request
---
# Run as an overnight watchdog in `~/.claude/foreman` until 8 am CST. The goal…
## Raw request
> Overnight watchdog (user asleep; goal: as much of the queue landed by 8 am CST as possible; never idle, never break things). In ~/.claude/foreman, check, in one or two Bash calls: (1) land: `tail -8 state/projects/foreman-4a056f/land.log` and whether an `fm lane land` process runs; no land running and lanes accepted → `timeout 60 ./plugin/bin/fm lane land --bg --batch 16`; (2) runner: `pgrep -af '[s]ampo run|[f]m run'`; no runner → start it the way ~/.cache/claude-ops/scripts/runner_after.sh does; once T-8474 is on trunk and the live run's log shows it still at 6 lanes, hand it width with `timeout 60 sampo run --parallel 24` (only while run.lock is held: `flock -n state/projects/foreman-4a056f/run.lock true` exits 1); (3) trunk health: last 3 commits, `sampo next` head; a red trunk from a landed merge → fix it in a lane, or revert that merge; (4) disk `df -h /home` (under 9 GB: free lane caches/targets before any train); (5) stuck lanes: lanes parked or 'waiting for the builder's next commit' with no fixer running → launch sampo:fm-fixer agents (worktree isolation, adopt branch foreman/<id>) in one message; (6) no land running and 'left for a hand close' lines since the last land → work them per /sampo:hand-close (several at once: sampo lane land --merged); (7) builders busy, CPU sane. Act on what's broken, then end the turn quietly (one line, no message unless something changed). Respect all standing constraints (no FOREMAN_PILOT_* env, no sampo ask, no kill of land/runner/pilots, trunk frozen during trains, no side closes while a land runs, kith untouched, local models off, never raise the USD 130 daily cap).
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Run as an overnight watchdog in `~/.claude/foreman` until 8 am CST. The goal is to land as much of the queue as possible without leaving the pipeline idle or breaking trunk. Each tick uses one or two batched Bash calls for the checks below.
- **Land:** read `tail -8 state/projects/foreman-4a056f/land.log` and check for a running `fm lane land` process. If no land is running and accepted lanes exist, run `timeout 60 ./plugin/bin/fm lane land --bg --batch 16`.
- **Runner:** check `pgrep -af '[s]ampo run|[f]m run'`. If no runner is alive, start one exactly as `~/.cache/claude-ops/scripts/runner_after.sh` does.
- **Widening:** once T-8474 is on trunk and the live run's log still shows 6 lanes, run `timeout 60 sampo run --parallel 24`. Only do this while `run.lock` is held, meaning `flock -n state/projects/foreman-4a056f/run.lock true` exits 1. Never widen past what the daily cap allows.
- **Trunk health:** check the last 3 commits and the head of `sampo next`. If a landed merge turned trunk red, fix it in a lane or revert that merge. Never commit directly to a frozen trunk during a train.
- **Disk:** check `df -h /home`. If free space is under 9 GB, free lane caches and build targets before any train starts. Never touch kith or live lane worktrees.
- **Stuck lanes:** find lanes that are parked or show "waiting for the builder's next commit" and have no fixer running. Launch all needed `sampo:fm-fixer` agents in a single message, each with worktree isolation and adopting branch `foreman/<id>`.
- **Hand closes:** if no land is running and "left for a hand close" lines have appeared since the last land, work them per `/sampo:hand-close`. Batch several at once with `sampo lane land --merged`. Never do side closes while a land runs.
- **Builders and CPU:** confirm builders are busy and CPU load is sane. Investigate idle builders or runaway load.
- **Standing constraints:**
- Never set `FOREMAN_PILOT_*` env vars.
- Never use `sampo ask`.
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-30T08:51:13Z created
## Follow-ups captured
