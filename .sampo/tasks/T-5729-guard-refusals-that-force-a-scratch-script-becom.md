---
id: T-5729
type: FIX
tier: M
status: dropped
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T07:18:26Z
updated: 2026-11-22T07:21:58Z
---
# Guard refusals that force a scratch script become rewrites or static resolution: a…
## Raw request
> FIX!: Guard refusals that force a scratch script become rewrites or static resolution: a pgrep/pkill whose pattern self-matches gets the pattern's first character bracketed (updatedInput in bypass mode, a one-line note otherwise) instead of a refusal, and a computed write target assigned a literal earlier in the same command resolves to that literal
> CONTEXT: the user 2026-11-22: "And also fixing stuff like that that costs extra turns, where you just failed a command, and keep having to create scripts that waste context and time, etc." and "And again, nothing should sacrifice quality, super super cheap, fast, efficient and performant, etc." Seen this hour: four plans took five lane-brief rounds (each refusal surfaced the next gap: Interpretation, confidence, use-what-exists, do-less, then a separate cold rival read), `sampo task plan --file` existed but `sampo which "fill a whole plan in one call"` did not find it, the guard's pgrep self-match and computed-target refusals forced scratch scripts, and a PreToolUse hook timed out under load 48 on 16 cores ("PreToolUse:Bash hook error: timed out; blocking because onFailure is block").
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
- 2026-11-22T07:18:26Z created
- 2026-11-22T07:21:58Z dropped: duplicate of T-5596 (pgrep rewrite and variable-literal resolution, queued after T-5593)
## Follow-ups captured
