---
id: T-7766
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-28T22:22:16Z
updated: 2026-12-01T22:30:39Z
asked: derived
done_in: T-8403
---
# FIX: pipeline jobs (land, pilot, run, check) started from a Claude session inherit that…
## Raw request
> FIX: pipeline jobs (land, pilot, run, check) started from a Claude session inherit that session's cgroup CPU quota, so capping the session throttles the whole pipeline; long background verbs start in their own scope unit (systemd-run --user --scope, or a no-op where systemd is absent), general for any harness
## Interpretation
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
- 2026-11-28T22:22:16Z created
- 2026-11-29T23:27:35Z batched into T-8403
- 2026-12-01T22:30:39Z done in T-8403 (batch)
## Follow-ups captured
