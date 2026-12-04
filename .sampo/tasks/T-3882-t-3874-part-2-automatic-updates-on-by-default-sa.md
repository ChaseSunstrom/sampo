---
id: T-3882
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T07:00:06Z
updated: 2026-11-26T01:50:28Z
inferred_deps: [T-3874]
inferred_why: T-3874: named in its request
batched_in: T-6691
---
# T-3874 part 2: automatic updates (on by default, sampo update --auto off turns them off,…
## Raw request
> T-3874 part 2: automatic updates (on by default, sampo update --auto off turns them off, SAMPO_NO_AUTOUPDATE too): a check at most daily from SessionStart or the drive's idle tick runs sampo update in the background; running sessions carry on: hooks and skills run from the repo so the next call uses the new code; a change Claude Code only applies on /reload-plugins (hooks.json, MCP, LSP) or a restart (monitors) ends the turn on purpose with resume_after_reload and the task resumes, and a session in tmux gets /reload-plugins typed by sampo bus --wake. Recon: research/T-3874-recon.md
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
- 2026-11-08T07:00:06Z created
- 2026-11-26T01:50:28Z batched into T-6691
## Follow-ups captured
