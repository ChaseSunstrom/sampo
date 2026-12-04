---
id: T-7395
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T16:07:42Z
updated: 2026-11-27T16:07:42Z
asked: derived
---
# Sampo panes: every Claude Code (and other agent CLI) tmux pane on the machine with its…
## Raw request
> FEATURE: sampo panes: every Claude Code (and other agent CLI) tmux pane on the machine with its state from tmuxpane.state (idle, typed, dialog, busy, gone) and since when, shown on the board and the live map; a pane in a dialog past a per-project limit raises an alert (bus + push), and an opt-in per-project approve policy (approve permission dialogs, Enter on question dialogs, hold wipe patterns, stuck after 3 presses, masked log) replaces the hand scripts kith_approve.sh and jarvis_idle.sh. CONTEXT: idea taken from herdr (terminal workspace manager that marks each agent pane working/blocked/idle by foreground process + screen heuristics, 300-500 ms poll); Sampo already has the detector (plugin/lib/sampo/tmuxpane.py state()) but only keeper.py uses it; the machine-wide view and the approver are ad-hoc scripts outside the repo. Generic: any repo, any agent CLI with a known screen (claude first; codex/gemini as adapters). Not herdr as a dependency. T-5453/T-5460 (sessions refresh) are the sibling for session_refresh.sh.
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
- 2026-11-27T16:07:42Z created
## Follow-ups captured
