---
id: T-9489
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:44:08Z
updated: 2026-12-03T17:40:40Z
asked: derived
trigger: lane-stuck
trigger_key: ba1ac6255873be8f
inferred_deps: [T-6159]
inferred_why: T-6159: named in its request
---
# FIX: T-6159's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-6159's lane stopped for good, and the runner won't resume it
> lane stuck: T-6159
> CONTEXT: lane ~/.claude/foreman/.claude/worktrees/agent-a03bb6aa16d588695 at 5087351c5d26 holds its work. Its last reasons: the lane pilot asked for changes (intent with no fix round run) and nothing took them up; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; its andon: - 2026-11-28T02:09:04Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/workset.py: raw = subprocess.run(["git", "-C", root, "show", f"{bas…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-6159: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:44:08Z created
- 2026-12-03T17:40:40Z dropped: stale: T-6159 is active now, no longer stopped for good
## Follow-ups captured
