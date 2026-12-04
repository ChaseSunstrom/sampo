---
id: T-3729
type: FIX
tier: L
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T22:03:42Z
updated: 2026-11-07T22:03:42Z
---
# Claude Code's bypass-immune 'could not be checked for dangerous rm operations' stop…
## Raw request
> FIX: Claude Code's bypass-immune 'could not be checked for dangerous rm operations' stop fires on commands with no rm at all: when its bash parser yields an ERROR node (the too-complex path, z6e in 2.1.319) it asks, or in a session with no one to ask, denies. A yeerr session's python3 - <<'EOF' edit of docker-compose.yml (body holding $$(…), \\" and $${s#…}) was denied 2026-11-07 22:03. Pre-empt it: collect every such refusal from session transcripts as a corpus, find the shapes CC can't parse (heredoc bodies with $$( or escaped quotes, …), confirm each with a headless claude -p probe (haiku, bypass, --setting-sources project), and have PreToolUse deny those shapes first with the rewrite (write the program with the Write tool, then run the file); a test per confirmed shape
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
- 2026-11-07T22:03:42Z created
## Follow-ups captured
