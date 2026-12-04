---
id: T-9090
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/watchdog.py, plugin/lib/sampo/away.py, plugin/tests/test_watchdog.py, plugin/tests/test_away.py]
depends_on: []
source: discovered
created: 2026-11-30T21:52:20Z
updated: 2026-11-30T21:52:20Z
asked: derived
deferred_from: T-8460
---
# Review findings left on T-8460 after its fix rounds
## Raw request
> The lane pilot accepted T-8460 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - adversary: MEDIUM plugin/lib/sampo/watchdog.py:289 _is_run only recognises a runner whose program is sampo/fm directly (or behind python/bash/sh/zsh/node), so a runner started behind a launcher such as nohup, timeout, env, setsid or bash -c is not seen by runner_alive (line 292); with a queued task 
> - edge: MEDIUM plugin/lib/sampo/watchdog.py:393 Two ticks that run at once (the Stop hook and the hourly timer can overlap) each load watchdog.json with launched={} before either writes it, so both see the land or runner gate as open and both start `fm lane land --bg` or the runner; tick writes the st
> - edge: LOW plugin/lib/sampo/watchdog.py:294 runner_alive() only reads /proc/[0-9]*/cmdline, so on a host without /proc the glob is empty and it returns False; with tasks queued and T-7801 on trunk, every 30 min the tick then starts a second fm run even while a runner is alive.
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
- 2026-11-30T21:52:20Z created
## Follow-ups captured
