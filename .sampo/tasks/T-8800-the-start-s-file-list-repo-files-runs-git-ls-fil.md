---
id: T-8800
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T11:24:21Z
updated: 2026-11-30T11:24:21Z
asked: derived
---
# The start's file list (repo_files) runs git ls-files on every SubagentStart; cache per…
## Raw request
> PERF: the start's file list (repo_files) runs git ls-files on every SubagentStart; cache per root on the git index, and give shortlist.json a key per root (worktrees thrash the one file)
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
- 2026-11-30T11:24:21Z created
## Follow-ups captured
