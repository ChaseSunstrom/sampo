---
id: T-9782
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T00:30:10Z
updated: 2026-12-02T00:30:10Z
asked: derived
trigger: lane-stuck
trigger_key: 1e405f3fab72cd0e
inferred_deps: [T-8436]
inferred_why: T-8436: named in its request
---
# FIX: T-8436's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8436's lane stopped for good, and the runner won't resume it
> lane stuck: T-8436
> CONTEXT: lane ~/.claude/foreman.lanes/T-8436 at dcff462a443b holds its work. Its last reasons: - 2026-12-01T09:33:35Z blocked: Step 1 done (T-7661: VsNative pin passes at HEAD, no code change; evidence recorded; test_cost 165 green). Step 2 (T-7686) must land after T-6840, which is blocked: its close is refused because system python3 has no pytest (capability gate), though its work is green per its notes. Unblock T-6840 (make 'python3 -m pytest' resolve, then finish it), then resume T-8436…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8436: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T00:30:10Z created
## Follow-ups captured
