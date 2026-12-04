---
id: T-8759
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/cpu.py, plugin/lib/sampo/cli.py]
depends_on: []
source: discovered
created: 2026-11-30T09:31:17Z
updated: 2026-11-30T09:31:17Z
asked: derived
deferred_from: T-8475
---
# Review findings left on T-8475 after its fix rounds
## Raw request
> The lane pilot accepted T-8475 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM plugin/lib/sampo/cpu.py:487 With a 40% rule and only small units (fewer than 5 Sampo processes each), split() gives each unit at most a quarter core and drops the rest of the budget, so the cap is about 5% of the machine, not the 40% the user set; a 10% rule produces the same result.
> - intent: LOW plugin/lib/sampo/cpu.py:500 The watcher writes CPUWeight=idle on every capped unit, a second throttle the acceptance criteria never asked for and the request does not mention.
> - intent: LOW plugin/tests/test_cpu.py The acceptance check test_cpu verifies the systemctl argument lists the code emits through a stubbed systemctl, not the CPUQuota systemd actually applies or the game's observed CPU use, so it can pass while the cap does nothing on a real machine.
> - adversary: MEDIUM plugin/lib/fmguard.py:11314 The guard files `sampo cpu cap` and `sampo cpu idle` under system because they change the session scope's systemd CPU share, but `sampo cpu when APP PCT` passes unfiled: its words are neither "cap" nor "idle", so the check at line 11314 adds nothing. Tha
> - adversary: LOW plugin/lib/sampo/cpu.py:601 The `when off` check at line 601 and the state save at line 607 are a read-check-write with no lock: a `sampo cpu when off` that lands between them is overwritten by the watcher's stale `app` dict, which still has override None, so the caps come back on the
> - edge: MEDIUM plugin/lib/sampo/cpu.py:654 The watcher unit writes ExecStart unquoted (`ExecStart={exe} cpu watch`), so when sampo is found under a path with a space (for example a home folder such as ~ Smith/.local/bin/sampo) or a % in it, systemd splits or specifier-expands the path, the u
> - edge: LOW plugin/lib/sampo/cpu.py:588 Grace is measured with wall-clock time.time(), so a clock step backwards (NTP correction, manual change) makes now - seen negative and keeps the cap on for as long as the step lasts after the game has exited.
> - edge: LOW plugin/lib/sampo/cpu.py:598 After a reboot or a unit disappearing, applied still lists the vanished scope; _lift_one fails (systemctl exits nonzero), the entry stays in applied, and every 4-second tick spawns another `systemctl --user set-property` for it, forever, while the rule exists.
> - edge: LOW plugin/lib/sampo/cpu.py:607 app_tick works on a copy of cpu.json loaded at the start of the tick and rewrites the whole app dict at the end, so a `sampo cpu when APP PCT` saved during the tick's scan is overwritten and the new rule is lost, while `when` reported success.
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
- 2026-11-30T09:31:17Z created
## Follow-ups captured
