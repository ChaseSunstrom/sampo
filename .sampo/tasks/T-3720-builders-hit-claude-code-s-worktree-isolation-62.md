---
id: T-3720
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-07T20:40:12Z
updated: 2026-11-30T12:20:32Z
done_in: T-6668
---
# Builders hit Claude Code's worktree isolation 62x today (sampo task evidence --run 'bash…
## Raw request
> FIX: builders hit Claude Code's worktree isolation 62x today (sampo task evidence --run 'bash /tmp/…', nice -n 19 sampo …, ~/.cache venv python, ~/.claude/settings.json reads): Sampo's guard still treats /tmp and the scratchpad as a confined builder's scratch (hooks.py ~2745, fmguard.py ~811) and the brief (fm-builder.md 41-53) misses the nice wrapper and ~/.cache/~/.claude forms; when ctx.confine is set, PreToolUse names the harness rule first and points to .fm-scratch/ (self-improvement pass 2026-11-07)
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
- 2026-11-07T20:40:12Z created
- 2026-11-26T01:50:15Z batched into T-6668
- 2026-11-30T12:20:32Z done in T-6668 (batch)
## Follow-ups captured
