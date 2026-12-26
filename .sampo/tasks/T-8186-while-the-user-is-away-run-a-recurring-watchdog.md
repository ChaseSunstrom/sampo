---
id: T-8186
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-29T19:13:08Z
updated: 2026-11-30T08:51:46Z
asked: derived
steer_method_rate: 0.218
done_in: T-8460
---
# While the user is away, run a recurring watchdog in `~/.claude/foreman` whose…
## Raw request
## Interpretation
- While the user is away, run a recurring watchdog in `~/.claude/foreman` whose goal is to land the whole queue by morning. Never leave work idle, and never break trunk, lanes or running processes. Batch each tick's checks into one or two Bash calls.
- **Land:** each tick, read `tail -8 state/projects/foreman-4a056f/land.log` and check whether an `fm lane land` process is running. If none is running and any lane is accepted, start `timeout 60 ./plugin/bin/fm lane land --bg`. Never start a second land while one runs.
- **Trunk health:** each tick, inspect the last 3 trunk commits and the head of `sampo next`. If trunk is red because of a landed merge, fix it in a lane, or revert that single merge. Never push a fix directly onto trunk, and never edit trunk while a train is running.
- **Disk:** each tick, check `df -h /home`. If free space is under 9 GB, free lane caches and build targets before any train starts. Look at each target before deleting it. Delete only regenerable build output, never source, branches or state.
- **Stuck lanes:** each tick, find lanes that are parked, or whose status is "waiting for the builder's next commit", and have no fixer running. Launch one `sampo:fm-fixer` agent per stuck lane, all in a single message. Each fixer uses worktree isolation and adopts branch `foreman/<id>`. Never launch…
- **Builders and CPU:** each tick, confirm that builders are busy and CPU load is sane. If builders are idle while queued work exists, start the next queued work.
- Act only on what is actually broken or idle. Leave healthy state untouched.
- End each tick quietly: output a single line, and send no message unless something changed. When something did change, say what was done and what it fixed.
- **Hard constraints, every tick:**
- Never set `FOREMAN_PILOT_*` environment variables.
- Never call `sampo ask`.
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
- 2026-11-29T19:13:08Z created
- 2026-11-29T23:28:40Z batched into T-8460
- 2026-11-30T08:51:46Z done in T-8460 (batch)
## Follow-ups captured
