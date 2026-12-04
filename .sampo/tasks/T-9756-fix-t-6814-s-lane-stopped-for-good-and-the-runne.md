---
id: T-9756
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T00:28:49Z
updated: 2026-12-02T00:28:49Z
asked: derived
trigger: lane-stuck
trigger_key: 08d259e8b8a5ccd3
inferred_deps: [T-6814]
inferred_why: T-6814: named in its request
---
# FIX: T-6814's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-6814's lane stopped for good, and the runner won't resume it
> lane stuck: T-6814
> CONTEXT: lane ~/.claude/foreman.lanes/T-6814 at dc2b5e1edc8e holds its work. Its last reasons: - 2026-11-30T17:33:50Z blocked: criterion 9's stored verify (sampo card grow --help | grep -c -- --drain) runs the promoted sampo, which has no --drain until this lands; the lane's own plugin gives 2 (recorded, exit 0). All other criteria and gates green: full test_callcards 236 OK, test_cardauthor OK, test_cardmine 48 OK, test_night 82 OK, test_scaffold OK, test_card_kinds 8/8 OK, test_rename_cl…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-6814: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T00:28:49Z created
## Follow-ups captured
