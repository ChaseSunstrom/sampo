---
id: T-8584
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-30T04:53:08Z
updated: 2026-11-30T04:53:08Z
asked: derived
steer_method_rate: 0.218
---
# Overnight, while the user is asleep, act as a watchdog over the foreman harness in…
## Raw request
> Overnight watchdog (user asleep; goal: the whole queue landed by morning; never idle, never break things). In ~/.claude/foreman, check, in one or two Bash calls: (1) land: `tail -8 state/projects/foreman-4a056f/land.log` and whether an `fm lane land` process runs; no land running and lanes accepted → `timeout 60 ./plugin/bin/fm lane land --bg`; (2) runner: `pgrep -af '[s]ampo run|[f]m run'`; T-7801 on trunk (`git log --oneline -300 foreman/build | grep -c T-7801`) and no runner → start it the way ~/.cache/claude-ops/scripts/runner_after.sh does; (3) trunk health: last 3 commits, `sampo next` head; a red trunk from a landed merge → fix it in a lane, or revert that merge; (4) disk `df -h /home` (under 9 GB: free lane caches/targets before any train); (5) stuck lanes: lanes parked or 'waiting for the builder's next commit' with no fixer running → launch sampo:fm-fixer agents (worktree isolation, adopt branch foreman/<id>) in one message; (6) builders busy, CPU sane. Act on what's broken, then end the turn quietly (one line, no message unless something changed). Respect all standing constraints (no FOREMAN_PILOT_* env, no sampo ask, no kill of land/runner/pilots, trunk frozen during trains, kith untouched, local models off).
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Overnight, while the user is asleep, act as a watchdog over the foreman harness in ~/.claude/foreman. The goal is that the whole queue has landed on trunk by morning. Never leave the session idle, and never leave trunk, lanes or the machine worse than you found them.
- Each check is one or two batched Bash calls covering every item below. Act only on what is actually broken or stalled. Then end the turn with one quiet line, and add a message only when something changed.
- **Land:** read `tail -8 state/projects/foreman-4a056f/land.log` and check whether an `fm lane land` process is running. If no land is running and accepted lanes are waiting, start one with `timeout 60 ./plugin/bin/fm lane land --bg`. Never start a second land alongside a running one.
- **Runner:** check `pgrep -af '[s]ampo run|[f]m run'`. If T-7801 is on trunk (`git log --oneline -300 foreman/build | grep -c T-7801` is greater than 0) and no runner is alive, start the runner exactly as ~/.cache/claude-ops/scripts/runner_after.sh does. Do not invent a different invocatio…
- **Trunk health:** inspect the last 3 commits on foreman/build and the head of `sampo next`. If trunk is red and the cause is a landed merge, fix it in a lane, or revert that merge if a fix isn't quick. Confirm trunk is green afterward with the project's own build and test checks. Never commit to tr…
- **Disk:** check `df -h /home`. If free space is under 9 GB, free lane caches and build targets before any train or land starts. Only delete regenerable artifacts, never worktrees with unlanded commits or state files.
- **Stuck lanes:** a lane is stuck if it is parked, or shows "waiting for the builder's next commit", and has no fixer running. Launch one sampo:fm-fixer agent per stuck lane, all in a single message. Each agent gets worktree isolation and adopts the branch foreman/<id>.
- **Capacity:** confirm the builders are busy and CPU load is sane. Note any idle builders or runaway processes and correct them using the harness's own commands.
- Standing constraints hold on every check:
- Never set FOREMAN_PILOT_* environment variables.
- Never use `sampo ask`.
- Never kill land, runner or pilot processes.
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
- 2026-11-30T04:53:08Z created
## Follow-ups captured
