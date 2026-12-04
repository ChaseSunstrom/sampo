---
id: T-5878
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: steer-recur
created: 2026-11-22T15:58:08Z
updated: 2026-11-26T01:51:27Z
asked: derived
trigger: steer-recur
trigger_key: 2d3afbc9b6b58683
inferred_deps: [T-5610, T-5782]
inferred_why: T-5610: named in its request; T-5782: named in its request
batched_in: T-6805
---
# Why did the ship gate not catch the 'not visible' root? (3 steers in 7 days)
## Raw request
> Why did the ship gate not catch the 'not visible' root? (3 steers in 7 days)
> CONTEXT: steer-recur R8 2026-W47: 3 avoidable steers of the 'not visible' root between 2026-11-19T17:36:30Z and 2026-11-22T15:57:02Z; the mechanism that should have caught it is the ship gate that checks the work is reachable by the user (merge, push, release).
> CONTEXT: its last 3 firings in the ledger (kinds ship_done, enforce): 2026-11-22T15:15:08Z enforce T-5610 {"file": "~/.claude/foreman/.claude/worktrees/agent-a8206fc46a46ea5fb/plugin/tests/test_callcards.py", "kind": "validator_block", "problem": "Sampo: test…; 2026-11-22T15:15:09Z enforce T-5610 {"file": "~/.claude/foreman/.claude/worktrees/agent-a8206fc46a46ea5fb/plugin/tests/test_callcards.py", "kind": "validator_block", "problem": "Sampo: test…; 2026-11-22T15:23:44Z enforce T-5782 {"card": "python", "file": "plugin/tests/test_claims.py", "kind": "card_injected"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: proactively provide a status summary of recent work before or with the next step | report the concrete improvements or status of the Sampo enhancements unasked, rather than waiting for a status query | summarize the changes and improvements made so far, not just the queue status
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
- 2026-11-22T15:58:08Z created
- 2026-11-26T01:51:27Z batched into T-6805
## Follow-ups captured
