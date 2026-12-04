---
id: T-9516
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:45:15Z
updated: 2026-12-01T15:45:15Z
asked: derived
trigger: lane-stuck
trigger_key: 36f130b2a48db3bc
inferred_deps: [T-6811]
inferred_why: T-6811: named in its request
---
# FIX: T-6811's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-6811's lane stopped for good, and the runner won't resume it
> lane stuck: T-6811
> CONTEXT: lane ~/.claude/foreman.lanes/T-6811 at 334865a07e62 holds its work. Its last reasons: - 2026-11-28T15:32:57Z blocked: Close refused: step 6 evidence is red (test_lanes: failures=5, errors=1). The same 5 failures and 1 error reproduce on base 334865a07e, so they predate this change (follow-up T-7708). The art-card fix is done and verified: FOREMAN_CHROME=none unittest test_art_card_pair -> OK (skipped=2); start tree -> failures=2; RenderGate pins it. Worker hook refuses sampo check…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-6811: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:45:15Z created
## Follow-ups captured
