---
id: T-5914
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: [T-5900]
source: discovered
created: 2026-11-22T17:57:18Z
updated: 2026-11-30T02:48:11Z
asked: derived
done_in: T-6827
---
# Signal-0 liveness checks never read pid 0 or -1 as alive (int(x or 0) -> kill(0,0) succeeds): ten sites judge a missing pid a live holder
## Raw request
> Signal-0 liveness checks never read pid 0 or -1 as alive (int(x or 0) -> kill(0,0) succeeds): ten sites judge a missing pid a live holder
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] killsafe.alive(pid) is False for a non-int, 0, 1 or negative pid and True only for a live plain pid; lanes.py:6212, core.py:3244, hooks.py:7362/7981, cli.py:12725, lib.py:829, doctor.py:3139, bus.py:189, cpu.py:415 and ambient.py:55 use it — verify with `python3 plugin/tests/run.py test_killguard -k Alive`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Add killsafe.alive; route the ten signal-0 sites through it; extend the shape test to signal-0 calls  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T17:57:18Z created
- 2026-11-26T01:51:40Z batched into T-6827
- 2026-11-30T02:48:11Z done in T-6827 (batch)
## Follow-ups captured
