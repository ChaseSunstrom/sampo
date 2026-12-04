---
id: T-6344
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: [T-5731]
source: discovered
created: 2026-11-25T09:07:09Z
updated: 2026-11-29T23:25:40Z
asked: derived
batched_in: T-8308
---
# The turn-waste spool has no cap: while the ledger stays busy every hook call adds one spool file; cap the spool's file count and bytes and count what it drops
## Raw request
> The turn-waste spool has no cap: while the ledger stays busy every hook call adds one spool file; cap the spool's file count and bytes and count what it drops
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] past the spool cap a new turn-waste row is dropped and counted, never written — verify with `python3 plugin/tests/run.py test_cost -k TurnWasteSpoolCap`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first: TurnWasteSpoolCap red  <- CURRENT
2. [ ] a file-count and byte cap in core._spool_turn_waste; the drop count in the next flushed row
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-25T09:07:09Z created
- 2026-11-25T09:07:10Z set depends_on=['T-5731']
- 2026-11-25T09:22:16Z steer: 2026-11-25 T-5731 accepted under the round-cap rule (4 reviews, MEDIUM/LOW only). This task now carries its review follow-ups too: (1) cli.py:13642 a refused command raising UsageError/LoggedRefusal exits 1 with no turn_waste row; (2) hooks.py:6537 _retry_waste compares only with the previous Bash event, so check-fail, Edit, check-pass is booked as a lost retried_command turn and three such loops a day file a FIX: count a retry only when no edit came between; (3) hooks.py:6557 workaround_script books any scratch Write naming a sampo verb: only count a script that re-implements a verb that was just refused; (4) hooks.py:6581 events row stores target[:120] so a verb past 120 chars is lost: store the verb separately; LOWs: _mark_watch open() follows symlinks (O_NOFOLLOW), per-session split in cost --turns, UTC-day vs rolling-24h mismatch, no cap on status/misses lines, turn_waste in HEAVY (6 h) though it reads only ledger rows, one label helper for 'behind <verb>', one claim-by-rename helper (3 copies), CHANGELOG and docs/map/files-lib-5.md lines, stale docstrings (cost.turn_waste top, _script_waste 'four causes', _hook_killed)
- 2026-11-25T09:22:17Z set tier=M
- 2026-11-29T23:25:40Z batched into T-8308
## Follow-ups captured
