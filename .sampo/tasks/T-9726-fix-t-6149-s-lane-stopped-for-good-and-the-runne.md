---
id: T-9726
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T22:57:44Z
updated: 2026-12-03T17:41:39Z
asked: derived
trigger: lane-stuck
trigger_key: ea6a80bc9813d294
inferred_deps: [T-6149]
inferred_why: T-6149: named in its request
---
# FIX: T-6149's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-6149's lane stopped for good, and the runner won't resume it
> lane stuck: T-6149
> CONTEXT: lane ~/.claude/foreman/.claude/worktrees/agent-ae25c4a4b39867cf7 at 4760b62ca99d holds its work. Its last reasons: the lane pilot gave up resolving its park; open findings: (edge): MEDIUM plugin/hooks/compact:77 For a Bash output over SAVE_MAX (2,000,000 characters), save() at lines 635-637 keeps only the first and last 1,000,000 character / (edge): LOW plugin/lib/sampo/outfetch.py:74 If state/outputs is a symlink, outfetch.record() returns without writing, so fetches are never counted while the hook (linke /…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-6149: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T22:57:44Z created
- 2026-12-03T17:41:39Z dropped: stale: T-6149 is active again, moved to a fresh lane and focused 2026-12-03T07:14Z
## Follow-ups captured
