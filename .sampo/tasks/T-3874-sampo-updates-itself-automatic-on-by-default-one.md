---
id: T-3874
type: FEATURE
tier: L
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T06:53:20Z
updated: 2026-11-26T01:50:28Z
batched_in: T-6691
---
# Sampo updates itself: automatic (on by default, one switch turns it off), and on demand…
## Raw request
> Sampo updates itself: automatic (on by default, one switch turns it off), and on demand (sampo update): fetch and verify the new version, run every migration it needs (including the automatic one from a foreman install: plugin ids, marketplace, folders, settings, state; backups and --undo), reload the Claude Code plugins, and carry the running session on (it resumes its task without a restart where Claude Code allows, else says the one step); plus a cleaned-up install.sh with clear, short, styled output (what it did, what it skipped, what to do next). User 2026-11-08: 'add a way for sampo to update itself (automatically, can be turned off, and manually updated too), and reload the claude plugins, and continue the running session, etc. also cleanup the installs script, better output, and an automatic migration that runs from foreman etc.'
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
- 2026-11-08T06:53:20Z created
- 2026-11-08T07:00:14Z split 2026-11-08 into T-3881 (sampo update + migrations + fast-path sum), T-3882 (auto-update switch + carry-on: hooks pick up new code, resume_after_reload, bus --wake /reload-plugins), T-3883 (install.sh cleanup + output + automatic foreman migration); recon in research/T-3874-recon.md
- 2026-11-26T01:50:28Z batched into T-6691
## Follow-ups captured
