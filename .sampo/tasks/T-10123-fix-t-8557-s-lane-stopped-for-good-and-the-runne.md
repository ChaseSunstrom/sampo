---
id: T-10123
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T17:11:48Z
updated: 2026-12-02T17:11:48Z
asked: derived
trigger: lane-stuck
trigger_key: b4145705f4522347
inferred_deps: [T-8557]
inferred_why: T-8557: named in its request
group: stuck lanes need a recovery route
---
# FIX: T-8557's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8557's lane stopped for good, and the runner won't resume it
> lane stuck: T-8557
> CONTEXT: lane ~/.claude/foreman.lanes/T-8557 at 905de0c0ab79 holds its work. Its last reasons: - 2026-12-02T04:37:09Z blocked: The 40 refusals name no path, so no folder grant can fix them: the ledger's 36 'no path named' refusals record only a count (auditrun._denied drops the tool name and input). An outside-lane Read already gets a verdict (T-7730); IntentOutsideRead pins it and passes. Next: have auditrun's refusal reason name the denied tool and input (auditrun.py is outside this task…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8557: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T17:11:48Z created
## Follow-ups captured
