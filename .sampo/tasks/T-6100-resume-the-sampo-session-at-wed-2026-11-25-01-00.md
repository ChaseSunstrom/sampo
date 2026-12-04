---
id: T-6100
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-23T02:59:24Z
updated: 2026-11-23T03:00:05Z
asked: derived
base: 82b1a559515a63e798462aeee928fdfd3fdd30ab
base_tree: 8ab687e4b38a45b4e6040b0580e28fd1d01ad3db
predict_minutes: 10
predict_attempts: 1
plan0_at: 2026-11-23T02:59:27Z
plan0_scope: []
ptier: small
ptier_why: claimed S
verified: strong
---
# Resume the Sampo session at Wed 2026-11-25 01:00 CST when the user's usage resets (user request)
## Raw request
> Resume the Sampo session at Wed 2026-11-25 01:00 CST when the user's usage resets (user request)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a persistent user timer fires resume_at_reset.sh at 2026-11-25 01:00 America/Chicago — verify with `systemctl --user list-timers sampo-resume-reset.timer`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] script + service + timer, enabled, syntax-checked
## Resume here
## Docs impact
## Verification evidence
- (step 1) `systemctl --user list-timers sampo-resume-reset.timer` → exit 0 · 1 timers listed. / Pass --all to see loaded but inactive timers, too. [ran] [tree 8ab687e4b38a] [world c30dcdb9a4] (2026-11-23T02:59:59Z)
- (ac 1) `systemctl --user list-timers sampo-resume-reset.timer` → exit 0 · reused: the same command passed on this tree and world at 2026-11-23T02:59:59Z [ran] [tree 8ab687e4b38a] [world c30dcdb9a4] (2026-11-23T03:00:02Z)
- (audit edge) `timer listed for Wed 2026-11-25 01:00 CST, Persistent=true, linger on; script syntax-checked; alive() matches the running session; typing waits for an idle empty pane, a gone session is restarted with --resume in tmux sampo` → a usage-limit menu in the pane blocks typing (logged after 3 h); a reboot before then still fires (Persistent, script in ~/.cache) [tree 8ab687e4b38a] (2026-11-23T03:00:02Z)
- (audit self) `timer listed for Wed 2026-11-25 01:00 CST, Persistent=true, linger on; script syntax-checked; alive() matches the running session; typing waits for an idle empty pane, a gone session is restarted with --resume in tmux sampo` → no findings [tree 8ab687e4b38a] (2026-11-23T03:00:02Z)
## Log
- 2026-11-23T02:59:24Z created
- 2026-11-23T02:59:27Z focused
- 2026-11-23T02:59:27Z predicted from its closes: 10 min, 1 attempt(s)
- 2026-11-23T02:59:34Z guard authorization added: system
- 2026-11-23T03:00:05Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5562 [PERFORMANCE M, done, 2 steps] Every session's Claude subagents follow the weekly usage horizon: while sampo budget's pace holds (recent rate over 1.5x the allowa…
- T-5449 [FEATURE M, done, 1 steps] Restart or continue the Claude sessions (this one, kith, JARVIS's) at a good stopping… — lesson: /effort saves its level as the user de…
- decision 2026-11-08: [costly] [confidence: 75%] Pace new subagents to the Wednesday 07:00 UTC horizon (budget set --until 2026-11-11T07:00Z): in-flight builders finish, …
- T-1356 [FEATURE M, done, 3 steps] fm code limits and failover: a worker turn's failure is sorted (usage limit with its reset, sign-in, crash, timeout); a limit within th…
