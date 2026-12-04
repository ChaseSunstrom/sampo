---
id: T-7158
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-27T05:41:28Z
updated: 2026-11-30T04:26:24Z
asked: derived
done_in: T-8316
---
# A task finished inside its lane commits only the files its hooks saw edited after its…
## Raw request
> FIX: a task finished inside its lane commits only the files its hooks saw edited after its focus: the lead's close of T-7153 committed CHANGELOG.md alone and left the seven code files uncommitted (audit prep's diff had the same hole), so a land would have merged a changelog line with no code. In a lane every change is the lane's task's: commit and diff the whole lane tree against its base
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
- 2026-11-27T05:41:28Z created
- 2026-11-29T23:25:49Z batched into T-8316
- 2026-11-30T04:26:24Z done in T-8316 (batch)
## Follow-ups captured
