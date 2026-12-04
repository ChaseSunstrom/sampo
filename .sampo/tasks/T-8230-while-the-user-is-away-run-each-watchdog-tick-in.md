---
id: T-8230
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-29T21:11:05Z
updated: 2026-11-30T08:51:46Z
asked: derived
steer_method_rate: 0.218
done_in: T-8460
---
# While the user is away, run each watchdog tick in `~/.claude/foreman` against…
## Raw request
> Overnight watchdog (user asleep; goal: the whole queue landed by morning; never idle, never break things). In ~/.claude/foreman, check, in one or two Bash calls: (1) land: `tail -8 state/projects/foreman-4a056f/land.log` and whether an `fm lane land` process runs; no land running and lanes accepted → `timeout 60 ./plugin/bin/fm lane land --bg`; (2) runner: `pgrep -af '[s]ampo run|[f]m run'`; T-7801 on trunk (`git log --oneline -300 foreman/build | grep -c T-7801`) and no runner → start it the way ~/.cache/claude-ops/scripts/runner_after.sh does; (3) trunk health: last 3 commits, `sampo next` head; a red trunk from a landed merge → fix it in a lane, or revert that merge; (4) disk `df -h /home` (under 9 GB: free lane caches/targets before any train); (5) stuck lanes: lanes parked or 'waiting for the builder's next commit' with no fixer running → launch sampo:fm-fixer agents (worktree isolation, adopt branch foreman/<id>) in one message; (6) builders busy, CPU sane. Act on what's broken, then end the turn quietly (one line, no message unless something changed). Respect all standing constraints (no FOREMAN_PILOT_* env, no sampo ask, no kill of land/runner/pilots, trunk frozen during trains, kith untouched, local models off).
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- While the user is away, run each watchdog tick in `~/.claude/foreman` against the morning goal: every queued task landed on trunk. Use at most one or two Bash calls to check. Fix only what is broken. Never leave the queue idle, and never take an action that could break trunk or a running …
- **Land.** Read `tail -8 state/projects/foreman-4a056f/land.log` and check whether an `fm lane land` process is running. If no land is running and any lane is accepted, start one with `timeout 60 ./plugin/bin/fm lane land --bg`. Never start a second land alongside a running one.
- **Runner.** Check `pgrep -af '[s]ampo run|[f]m run'`. If `git log --oneline -300 foreman/build | grep -c T-7801` is nonzero and no runner is alive, start the runner exactly as `~/.cache/claude-ops/scripts/runner_after.sh` does. Do not improvise other flags or env.
- **Trunk health.** Inspect the last 3 trunk commits and the head of `sampo next`. If a landed merge turned trunk red, either fix it in a lane (with a test that reproduces the failure) or revert that one merge. Do not touch trunk while a train is running.
- **Disk.** Check `df -h /home`. If less than 9 GB is free, free lane caches and build targets before any train starts. Only delete regenerable artifacts: never source, branches, state, or anything under kith.
- **Stuck lanes.** Find lanes that are parked or show "waiting for the builder's next commit" with no fixer attached. For each one, launch a `sampo:fm-fixer` agent with worktree isolation adopting branch `foreman/<id>`. Launch all of them in a single message, and never launch a duplicate fixer for a …
- **Builders and CPU.** Confirm builders are busy and CPU load is sane. If builders are idle while work is queued, or CPU is runaway, treat that as broken and act on it within the other constraints.
- **Hard limits, every tick:**
- Never set any `FOREMAN_PILOT_*` env var.
- Never call `sampo ask`.
- Never kill land, runner, or pilot processes.
- Leave trunk frozen during trains.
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
- 2026-11-29T21:11:05Z created
- 2026-11-29T23:28:40Z batched into T-8460
- 2026-11-30T08:51:46Z done in T-8460 (batch)
## Follow-ups captured
