---
id: T-9727
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T22:57:48Z
updated: 2026-12-03T17:41:43Z
asked: derived
trigger: lane-stuck
trigger_key: 6fba4e008e564789
inferred_deps: [T-6343]
inferred_why: T-6343: named in its request
---
# FIX: T-6343's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-6343's lane stopped for good, and the runner won't resume it
> lane stuck: T-6343
> CONTEXT: lane ~/.claude/foreman/.claude/worktrees/agent-a63421468a355fa1b at 6588c764c99c holds its work. Its last reasons: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; open findings: (intent): MEDIUM plugin/lib/sampo/pilotsig.py:233 The `-m sampo.pilotsig` spawns at pilotsig.py:233 and :750 still run without -I from cwd=_cwd(p), the main checkout, so / (intent): MEDIUM plugin/tests/test_security.py:33 The request names three exempt sites (prove.py, relproof.py, infra.py), but EXE…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-6343: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T22:57:48Z created
- 2026-12-03T17:41:43Z dropped: stale: T-6343 is active again, focused in a fresh lane 2026-12-03, follow-ups settled 13:18Z
## Follow-ups captured
