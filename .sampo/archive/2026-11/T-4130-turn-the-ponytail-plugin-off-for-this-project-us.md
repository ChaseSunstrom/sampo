---
id: T-4130
type: CLEAN
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-10T14:50:30Z
updated: 2026-11-10T14:58:13Z
base: 5511e7864cc92f56afca2dc43ece4c0232cfeff7
base_tree: 80e9840c6abff352d568690322d8df0011789d72
predict_minutes: 1
predict_attempts: 1
plan0_at: 2026-11-10T14:50:31Z
plan0_scope: []
verified: strong
---
# Turn the ponytail plugin off for this project (user 2026-11-10: "you can turn ponytail off for this project")
## Raw request
> Turn the ponytail plugin off for this project (user 2026-11-10: "you can turn ponytail off for this project")
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the project's local Claude Code settings disable ponytail@ponytail — verify with `python3 -c "import json;assert json.load(open('.claude/settings.local.json'))['enabledPlugins']['ponytail@ponytail'] is False"`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] write .claude/settings.local.json with enabledPlugins ponytail@ponytail false
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 -c "import json;assert json.load(open('.claude/settings.local.json'))['enabledPlugins']['ponytail@ponytail'] is False"` → exit 0 · (no output) [ran] [tree 94af1e9eab97] [world c30dcdb9a4] (2026-11-10T14:50:36Z)
- (ac 1) `python3 -c "import json;assert json.load(open('.claude/settings.local.json'))['enabledPlugins']['ponytail@ponytail'] is False"` → exit 0 · (no output) [ran] [tree 103a69f3e44e] [world c30dcdb9a4] (2026-11-10T14:51:04Z)
- (audit intent) `self: .claude/settings.local.json (untracked, now ignored with the agent worktrees) sets enabledPlugins ponytail@ponytail false; Claude Code merges local over user settings, so the plugin and its SessionStart hook are off in this project from the next session; the user's global setting is untouched` → ponytail off here only, as asked; other projects keep it [tree 103a69f3e44e] (2026-11-10T14:51:04Z)
- (audit adversary) `self: .claude/settings.local.json (untracked, now ignored with the agent worktrees) sets enabledPlugins ponytail@ponytail false; Claude Code merges local over user settings, so the plugin and its SessionStart hook are off in this project from the next session; the user's global setting is untouched` → the file grants nothing: no permissions, hooks or env, only one plugin disabled; it is ignored so it can't reach the public repo; a disabled plugin can only remove behaviour [tree 103a69f3e44e] (2026-11-10T14:51:04Z)
- (audit self) `self: .claude/settings.local.json (untracked, now ignored with the agent worktrees) sets enabledPlugins ponytail@ponytail false; Claude Code merges local over user settings, so the plugin and its SessionStart hook are off in this project from the next session; the user's global setting is untouched` → no findings [tree 103a69f3e44e] (2026-11-10T14:51:04Z)
- (audit intent) `self: .claude/settings.local.json (untracked, now ignored with the agent worktrees) sets enabledPlugins ponytail@ponytail false; Claude Code merges local over user settings, so the plugin and its SessionStart hook are off in this project from the next session; the user's global setting is untouched` → ponytail off here only, as asked; other projects keep it [tree 103a69f3e44e] (2026-11-10T14:55:36Z)
- (audit adversary) `self: .claude/settings.local.json (untracked, now ignored with the agent worktrees) sets enabledPlugins ponytail@ponytail false; Claude Code merges local over user settings, so the plugin and its SessionStart hook are off in this project from the next session; the user's global setting is untouched` → the file grants nothing: no permissions, hooks or env, only one plugin disabled; it is ignored so it can't reach the public repo; a disabled plugin can only remove behaviour [tree 103a69f3e44e] (2026-11-10T14:55:36Z)
- (audit self) `self: .claude/settings.local.json (untracked, now ignored with the agent worktrees) sets enabledPlugins ponytail@ponytail false; Claude Code merges local over user settings, so the plugin and its SessionStart hook are off in this project from the next session; the user's global setting is untouched` → no findings [tree 103a69f3e44e] (2026-11-10T14:55:36Z)
- (audit intent) `self: .claude/settings.local.json (untracked, now ignored with the agent worktrees) sets enabledPlugins ponytail@ponytail false; Claude Code merges local over user settings, so the plugin and its SessionStart hook are off in this project from the next session; the user's global setting is untouched` → ponytail off here only, as asked; other projects keep it [tree 103a69f3e44e] (2026-11-10T14:56:58Z)
- (audit adversary) `self: .claude/settings.local.json (untracked, now ignored with the agent worktrees) sets enabledPlugins ponytail@ponytail false; Claude Code merges local over user settings, so the plugin and its SessionStart hook are off in this project from the next session; the user's global setting is untouched` → the file grants nothing: no permissions, hooks or env, only one plugin disabled; it is ignored so it can't reach the public repo; a disabled plugin can only remove behaviour [tree 103a69f3e44e] (2026-11-10T14:56:58Z)
- (audit self) `self: .claude/settings.local.json (untracked, now ignored with the agent worktrees) sets enabledPlugins ponytail@ponytail false; Claude Code merges local over user settings, so the plugin and its SessionStart hook are off in this project from the next session; the user's global setting is untouched` → no findings [tree 103a69f3e44e] (2026-11-10T14:56:58Z)
## Log
- 2026-11-10T14:50:30Z created
- 2026-11-10T14:50:31Z focused
- 2026-11-10T14:50:31Z predicted from its closes: 1 min, 1 attempt(s)
- 2026-11-10T14:58:06Z done
- 2026-11-10T14:58:13Z committed 2c947d026 (1 file)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3752 [FEATURE M, done, 4 steps] Risk budget off switch, global or per project, typed by the user: /fm-risk off|on [here] in the Claude Code mod (user-typed, like /fm-t…
- T-3222 [FEATURE L, done, 5 steps] Network and filesystem sandboxing as a Sampo feature: one sampo sandbox verb that turns… — lesson: running the whole suite inside the n…
- T-1351 [FEATURE M, done, 4 steps] fm code run-event hooks: code.toml [on] closed, blocked and needs-you commands get the event JSON on stdin past the guard; fm state --l…
- decision 2026-10-09: Added JARVIS (<host>) as a fm conductor remote so the Foreman pane shows its sessions as tiles: the user's own host over their own …
## Behaviour lock
none: no code changes; a local settings file and two ignore lines, checked by the criterion's own command
## Files touched
- .claude/settings.local.json
- .gitignore
