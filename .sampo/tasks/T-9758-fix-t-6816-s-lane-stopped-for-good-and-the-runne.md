---
id: T-9758
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T00:28:55Z
updated: 2026-12-03T17:44:14Z
asked: derived
trigger: lane-stuck
trigger_key: 04068ba9c0350efa
inferred_deps: [T-6816]
inferred_why: T-6816: named in its request
---
# FIX: T-6816's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-6816's lane stopped for good, and the runner won't resume it
> lane stuck: T-6816
> CONTEXT: lane ~/.claude/foreman.lanes/T-6816 at 968cb0bc5756 holds its work. Its last reasons: - 2026-12-01T05:13:40Z blocked: criterion 6 (T-5632, 'sampo card call py-outline path=nofile.py --json | grep -c "retry_safe"') cannot pass its own check: the card call exits 1 by design for a missing file, and the finish gate's pipefail carries that exit through the pipe (grep counts 1, exit 1). The fix is a check that reads the output, not the exit code (a redo of the batch, since criterion 6 h…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-6816: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T00:28:55Z created
- 2026-12-03T17:44:14Z dropped: stale: T-6816 was unblocked 2026-12-03T06:07:32Z and a builder brief issued (status planned)
## Follow-ups captured
