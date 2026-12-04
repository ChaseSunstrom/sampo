---
id: T-3388
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: [T-3330]
source: discovered
created: 2026-11-06T06:54:33Z
updated: 2026-11-19T14:22:18Z
---
# Fleet claims are never renewed outside edit hooks: claims.renew has no caller in…
## Raw request
> FEATURE: fleet claims are never renewed outside edit hooks: claims.renew has no caller in plugin/lib, so a task claim lapses after 30 min of Bash-only work and a tower claim mid-job; wire renewal into SessionStart/Stop and long-job heartbeats, and release on finish (T-3330, T-3333 reviews)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] Every close path (task finish, cli close, rune, train and lane landing, eco) releases the task's fleet claim through one shared call, and an offline release's kept entry is retried on the next fleet call (from T-5370) — verify with `python3 plugin/tests/run.py test_fleet_focus test_claims_remote`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-06T06:54:33Z created
- 2026-11-19T14:22:18Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_fleet_focus test_claims_remote`
- 2026-11-19T14:22:18Z set depends_on=['T-3330']
## Follow-ups captured
