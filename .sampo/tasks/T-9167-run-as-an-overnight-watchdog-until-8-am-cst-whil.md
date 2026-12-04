---
id: T-9167
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-12-01T00:31:13Z
updated: 2026-12-01T00:31:13Z
asked: derived
steer_method_rate: 0.218
inferred_deps: [T-8474]
inferred_why: T-8474: named in its request
---
# Run as an overnight watchdog until 8 am CST while the user is asleep: each tick, inspect…
## Raw request
> Overnight watchdog (user asleep; goal: as much of the queue landed by 8 am CST as possible; never idle, never break things). In ~/.claude/foreman, check, in one or two Bash calls: (1) land: `tail -8 state/projects/foreman-4a056f/land.log` and whether an `fm lane land` process runs; no land running and lanes accepted → `timeout 60 ./plugin/bin/fm lane land --bg --batch 16`; (2) runner: `pgrep -af '[s]ampo run|[f]m run'`; no runner → start it the way ~/.cache/claude-ops/scripts/runner_after.sh does; once T-8474 is on trunk and the live run's log shows it still at 6 lanes, hand it width with `timeout 60 sampo run --parallel 24` (only while run.lock is held: `flock -n state/projects/foreman-4a056f/run.lock true` exits 1); (3) trunk health: last 3 commits, `sampo next` head; a red trunk from a landed merge → fix it in a lane, or revert that merge; (4) disk `df -h /home` (under 9 GB: free lane caches/targets before any train); (5) stuck lanes: lanes parked or 'waiting for the builder's next commit' with no fixer running → launch sampo:fm-fixer agents (worktree isolation, adopt branch foreman/<id>) in one message; (6) no land running and 'left for a hand close' lines since the last land → work them per /sampo:hand-close (several at once: sampo lane land --merged); (7) builders busy, CPU sane. Act on what's broken, then end the turn quietly (one line, no message unless something changed). Respect all standing constraints (no FOREMAN_PILOT_* env, no sampo ask, no kill of land/runner/pilots, trunk frozen during trains, no side closes while a land runs, kith untouched, local models off, never raise the USD 130 daily cap).
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Run as an overnight watchdog until 8 am CST while the user is asleep: each tick, inspect `~/.claude/foreman` in at most two Bash calls, fix only what is broken, and end the tick with a single quiet line (a message only when something changed). The goal is to land as much of the queue as p…
- **Land:** read `tail -8 state/projects/foreman-4a056f/land.log` and check for a running `fm lane land` process. If none runs and accepted lanes exist, start `timeout 60 ./plugin/bin/fm lane land --bg --batch 16`.
- **Runner:** check `pgrep -af '[s]ampo run|[f]m run'`. If no runner exists, start one exactly as `~/.cache/claude-ops/scripts/runner_after.sh` does.
- **Widening the runner:**
- Widen only when T-8474 is on trunk and the live run's log still shows 6 lanes.
- Run `timeout 60 sampo run --parallel 24`.
- Do this only while `run.lock` is held, meaning `flock -n state/projects/foreman-4a056f/run.lock true` exits 1.
- Widen once; do not repeat it.
- **Trunk health:** check the last 3 commits and the head of `sampo next`. If trunk is red because of a landed merge, fix it in a lane or revert that one merge. Never commit to trunk directly while a train is running.
- **Disk:** check `df -h /home`. Below 9 GB free, free lane caches and build targets (only ones not in use by a live lane or builder) before any train starts.
- **Stuck lanes:** find lanes that are parked or show "waiting for the builder's next commit" with no fixer running. Launch `sampo:fm-fixer` agents for them in one message, each with worktree isolation, adopting branch `foreman/<id>`. Never start a second fixer on a lane that already has one.
- **Hand closes:** when no land is running, work the "left for a hand close" lines logged since the last land, following `/sampo:hand-close`. Batch several at once with `sampo lane land --merged`. Never do a side close while a land is running.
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
- 2026-12-01T00:31:13Z created
## Follow-ups captured
