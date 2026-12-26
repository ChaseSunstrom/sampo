---
id: T-8576
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-30T04:33:09Z
updated: 2026-11-30T04:33:09Z
asked: derived
steer_method_rate: 0.218
---
# While the user is away overnight, run a recurring watchdog toward one goal: every queued…
## Raw request
## Interpretation
- While the user is away overnight, run a recurring watchdog toward one goal: every queued task landed on trunk by morning. Never leave the pipeline idle, and never take an action that could break trunk or lose work.
- Each watchdog pass runs from `~/.claude/foreman` and gathers all its checks in one or two batched Bash calls, not many small ones.
- **Landing:** read `tail -8 state/projects/foreman-4a056f/land.log` and check whether an `fm lane land` process is running. If no land is running and any lanes are accepted, start one with `timeout 60 ./plugin/bin/fm lane land --bg`. Never start a second land alongside a running one.
- **Trunk health:** inspect the last 3 trunk commits and the head of `sampo next`. If a landed merge turned trunk red, either fix it in a lane (test reproduced, fix landed through the normal land path) or revert that specific merge. Never leave trunk red at the end of a pass. Never commit to trunk wh…
- **Disk:** check `df -h /home`. If free space is under 9 GB, free lane caches and build targets (`target/` and similar regenerable artifacts only) before any train starts. Never delete source, branches, worktrees with unlanded commits, or logs.
- **Stuck lanes:** find lanes that are parked, or that report "waiting for the builder's next commit," and have no fixer attached. Launch one `sampo:fm-fixer` agent per stuck lane, all in a single message. Each agent uses worktree isolation and adopts branch `foreman/<id>`. Never launch a duplicate f…
- **Load:** confirm builders are actually busy and CPU load is sane. Treat idle builders while work is queued, or runaway CPU, as something broken that this pass must act on.
- **Hard constraints, at all times:**
- never set any `FOREMAN_PILOT_*` env var
- never call `sampo ask`
- never kill a land, runner, or pilot process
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
- 2026-11-30T04:33:09Z created
## Follow-ups captured
