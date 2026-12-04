---
id: T-5892
type: CLEAN
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T16:36:24Z
updated: 2026-11-23T08:46:10Z
asked: derived
base: c364c771f27badc4143669b6f83408f9cc1fead5
base_tree: ba3dc8059e0bfe788df992d07a596d08a4c52a2d
predict_minutes: 13
predict_attempts: 1
plan0_at: 2026-11-22T16:36:27Z
plan0_scope: []
builder_returned: 2026-11-22T16:39:39Z
pilot_for: 2026-11-22T16:39:39Z
dropped_as: mistake
---
# Write scratch probe file a.txt
## Raw request
> Write scratch probe file a.txt
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a.txt exists with content hi — verify with `test "" = hi`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write .fm-scratch/probe1/a.txt with content hi  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T16:36:24Z created
- 2026-11-22T16:36:27Z focused
- 2026-11-22T16:36:27Z predicted from its closes: 13 min, 1 attempt(s)
- 2026-11-22T16:42:03Z dropped: created by T-5889's headless claude -p probe in its lane, not a user request
- 2026-11-23T08:46:10Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a26d0e2a991acee02
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-1917 [FIX M, done, 2 steps] Guard lets a quoted heredoc write a scratch draft that fm edit or an on-disk script reads — lesson: A guard exemption keyed on a filename m…
- research rsi-pass-2: 1. **Answer.** Of the four guard false positives, two can be made precise without opening a bypass. These are the `secrets.txt` scratch file, and th…
- T-0169 [FIX S, done, 3 steps] Guard: a secret-sounding file name under the scratchpad or /tmp isn't a credential; its real path still is checked — lesson: A name-based h…
- decision 2026-11-16: T-4785: the guard refuses a line whose command word is an unreadable expansion followed by another unreadable word ($EDITOR $FILE) as system, rather…
