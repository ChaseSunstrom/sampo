---
id: T-3702
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T19:25:18Z
updated: 2026-12-02T23:02:01Z
done_in: T-6653
---
# Sampo init (and the first lane in a repo) adds .claude/worktrees/ to the repo's…
## Raw request
> sampo init (and the first lane in a repo) adds .claude/worktrees/ to the repo's .git/info/exclude, so builder worktrees never show as untracked files in the main checkout: a yeerr session had to edit .git/info/exclude by hand and Sampo refused it for having no task (2026-11-07 19:25)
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
- 2026-11-07T19:25:18Z created
- 2026-11-26T01:50:07Z batched into T-6653
- 2026-12-02T23:02:01Z done in T-6653 (batch)
## Follow-ups captured
