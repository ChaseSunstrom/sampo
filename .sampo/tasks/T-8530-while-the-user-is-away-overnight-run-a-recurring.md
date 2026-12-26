---
id: T-8530
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-30T02:53:07Z
updated: 2026-11-30T02:53:07Z
asked: derived
steer_method_rate: 0.218
---
# While the user is away overnight, run a recurring watchdog pass in…
## Raw request
## Interpretation
- While the user is away overnight, run a recurring watchdog pass in ~/.claude/foreman whose goal is the whole queue landed on trunk by morning. Each pass inspects state in one or two batched Bash calls, acts only on what is broken or idle, and never leaves lanes, runner or land idle when w…
- **Land:** read `tail -8 state/projects/foreman-4a056f/land.log` and check for a running `fm lane land` process. If no land is running and accepted lanes are waiting, start `timeout 60 ./plugin/bin/fm lane land --bg`. Never start a second land while one runs.
- **Trunk health:** inspect the last 3 commits on `foreman/build` and the head of `sampo next`. If a landed merge turned trunk red, fix it in a lane, or revert that specific merge. Verify trunk is green again before continuing. Never push fixes directly onto a frozen trunk during a train.
- **Disk:** check `df -h /home`. If free space is under 9 GB, free lane caches and build targets (`target/` dirs of finished or idle lanes) before any train starts. Look at what each path is before deleting it, and never delete source, branches or kith data.
- **Stuck lanes:** find lanes that are parked or report "waiting for the builder's next commit" with no fixer attached. Launch `sampo:fm-fixer` agents for all of them in a single message. Each fixer uses worktree isolation and adopts branch `foreman/<id>`, with one fixer per lane and no duplicates.
- **Builders and CPU:** confirm builders are actively working and CPU load is sane. If a builder is idle while work is queued, or a process is runaway, take the least-destructive corrective action within the constraints below.
- Act on what you find; don't just advise. Fix broken pieces in the same pass, then re-check the item you touched.
- **Never:**
- set any `FOREMAN_PILOT_*` env var
- call `sampo ask`
- kill a land, runner or pilot process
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
- 2026-11-30T02:53:07Z created
## Follow-ups captured
