---
id: T-7039
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T00:55:39Z
updated: 2026-11-27T00:55:39Z
asked: derived
---
# The self-change gate leaks its temp copy when its process is killed: selfgate.gate makes…
## Raw request
> FIX: the self-change gate leaks its temp copy when its process is killed: selfgate.gate makes /tmp/fm-selfgate-* (~80 MB each, a full plugin copy) and removes it only in a finally, so a killed or restarted land/pilot leaves it behind; 7 were found from 06:30 the day before to 03:00 (~560 MB of RAM, since /tmp is tmpfs here). Make the gate sweep stale fm-selfgate-* dirs whose owner pid is gone (a pid marker in the dir), and put the copy under the project's scratch dir instead of /tmp. Separately, one lane pilot spent 70+ minutes in the gate's guard-verdict replay, spawning one python per batch; measure the replay's wall time per lane and cut it (cache base verdicts across lanes keyed on the base sha, one warm process).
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
- 2026-11-27T00:55:39Z created
## Follow-ups captured
