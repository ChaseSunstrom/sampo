---
id: T-9786
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T00:30:22Z
updated: 2026-12-02T00:30:22Z
asked: derived
trigger: lane-stuck
trigger_key: 0981e2ef448455b9
inferred_deps: [T-8591]
inferred_why: T-8591: named in its request
---
# FIX: T-8591's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8591's lane stopped for good, and the runner won't resume it
> lane stuck: T-8591
> CONTEXT: lane ~/.claude/foreman.lanes/T-8274 at da11acfe5083 holds its work. Its last reasons: its builder stopped with nothing running in its lane for 26.8 h and never returned (its andon: # ANDON: T-8274 review finding (friction ls no_such) not wired); its uncommitted work, if any, is still in the lane: read `git status` and continue from it its builder stopped with nothing running in its lane for 26.8 h and never returned (its andon: - 2026-12-02T00:30:20Z blocked: its builder stopped w…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8591: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T00:30:22Z created
## Follow-ups captured
