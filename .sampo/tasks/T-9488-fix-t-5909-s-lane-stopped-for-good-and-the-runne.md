---
id: T-9488
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:44:06Z
updated: 2026-12-03T17:40:13Z
asked: derived
trigger: lane-stuck
trigger_key: 8b638ce1b97a9b55
inferred_deps: [T-5909, T-5924]
inferred_why: T-5909: named in its request; T-5924: named in its request
---
# FIX: T-5909's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-5909's lane stopped for good, and the runner won't resume it
> lane stuck: T-5909
> CONTEXT: lane ~/.claude/foreman.lanes/T-5909 at 3ea8e668a4b2 holds its work. Its last reasons: - 2026-11-29T09:42:31Z blocked: AC 1 is met for linked lanes only: a plain checkout's tree grant covers .git/refs, so a confined worker there can still move trunk and refs_undo reports a forged commit instead of undoing it (T-7978, the fix is a design change). objects/ stays writable (T-5924). The two shared logs (events.jsonl, spend.jsonl) keep AC 2 from being met as written (T-7979). Evidence: …
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-5909: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:44:06Z created
- 2026-12-03T17:40:13Z dropped: stale: T-5909's lane was removed 2026-12-03; T-5909 is blocked on design change T-7978, nothing left in the lane to fix
## Follow-ups captured
