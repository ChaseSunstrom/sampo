---
id: T-5800
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: steer-recur
created: 2026-11-22T09:55:53Z
updated: 2026-11-26T01:51:27Z
trigger: steer-recur
trigger_key: 56ece38b7c457adb
batched_in: T-6805
---
# Why did the guard not catch the 'assumed state' root? (4 steers in 7 days)
## Raw request
> Why did the guard not catch the 'assumed state' root? (4 steers in 7 days)
> CONTEXT: steer-recur R4 2026-W47: 4 avoidable steers of the 'assumed state' root between 2026-11-18T03:11:59Z and 2026-11-22T08:18:43Z; the mechanism that should have caught it is the guard that blocks an action taken on state it never read (PreToolUse guard).
> CONTEXT: its last 3 firings in the ledger (kinds guard_block, guard_unread): 2026-11-22T09:26:28Z guard_block {"category": "credentials", "detail": "$t/wchan (read) (not known before it runs: it could be /proc/4046586/fd/wchan)", "rule": "credentials:read-not-known-before"}; 2026-11-22T09:35:23Z guard_block {"category": "core", "detail": "interpreter code driving Sampo's modules: shell text it can't read as python names Sampo's modules (a heredoc not fed to python, a fil…; 2026-11-22T09:51:39Z guard_block {"category": "system", "detail": "sh reads its program from a pipe, which the guard can't read: put it in a heredoc (sh <<'EOF' … EOF), which it reads, or in a file",…
> CONTEXT: the thoughts the agent skipped, as the meter read them: audit the queue and the blocker logic to explain the stale state before reporting progress | Reconcile the previous 'slow to start' claim with the current fast delivery status before reporting | Scope the script to the Sampo system rather than just Claude Code sessions
> CONTEXT: the fix is to that mechanism (why it did not act, or acted on the wrong thing), never a new one beside it.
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
- 2026-11-22T09:55:53Z created
- 2026-11-26T01:51:27Z batched into T-6805
## Follow-ups captured
