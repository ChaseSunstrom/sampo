---
id: T-7128
type: CLEAN
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T04:29:49Z
updated: 2026-11-27T04:29:49Z
asked: derived
---
# train._start_pilot_sweep calls subprocess.Popen directly beside the pilotsig._start…
## Raw request
> CLEAN: train._start_pilot_sweep calls subprocess.Popen directly beside the pilotsig._start seam; route it through the seam so every headless start shares one place (stdin, stderr, new session, load gate)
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
- 2026-11-27T04:29:49Z created
## Follow-ups captured
