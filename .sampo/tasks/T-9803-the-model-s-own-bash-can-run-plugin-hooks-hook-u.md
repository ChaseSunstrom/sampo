---
id: T-9803
type: SECURITY
tier: M
status: captured
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-12-02T00:44:06Z
updated: 2026-12-02T00:44:06Z
asked: derived
---
# The model's own Bash can run plugin/hooks/hook UserPromptSubmit with a crafted stdin…
## Raw request
> SECURITY: the model's own Bash can run plugin/hooks/hook UserPromptSubmit with a crafted stdin prompt: _hook_claude takes the tool shell as Claude Code with no name check, so the prompt is signed headless=False and a steer can quote it (T-4845 review adversary HIGH, hooks.py:2949-3624; reviewer did not run a repro, so prove it first). Fix: refuse a hook whose process chain is not a named claude and a payload session that does not match; siblings: _fm_switch /fm-risk off at hooks.py:3450-3463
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
- 2026-12-02T00:44:06Z created
## Follow-ups captured
