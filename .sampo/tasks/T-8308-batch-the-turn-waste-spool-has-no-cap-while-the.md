---
id: T-8308
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: [T-5731]
source: discovered
created: 2026-11-29T23:25:40Z
updated: 2026-11-29T23:25:40Z
asked: derived
batch: [T-6344, T-7182, T-7958, T-8188]
---
# Batch: The turn-waste spool has no cap: while …; The strict unclassified check is a coun…; FIX: a hollow dead end waits…
## Raw request
> T-6344: The turn-waste spool has no cap: while the ledger stays busy every hook call adds one spool file; cap the spool's file count and bytes and count what it drops
> T-7182: FIX: the strict unclassified check is a count ratchet, so a new unplaceable write passes while the count stays under it. Compare (file, function) names against a set (T-5033 intent)
> T-7958: FIX: a hollow dead end waits for the sweep, and a sweep that already passed its lane when rereview ran misses the re-read: rereview's _start_pilot_sweep returns False while a sweep runs, so the wait ends only at the next land or recover (lanepilot.rereview ~2226; T-7797 pass 4 review, MEDIUM)
> T-8188: FIX: busy() takes the higher of the 1- and 5-minute load, so wait_while (600 s) waits up to 10 min per call (T-3982 review, operator lens)
## Interpretation
Reading 1: do T-6344, T-7182, T-7958, T-8188 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8308. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-6344: past the spool cap a new turn-waste row is dropped and counted, never written — verify with `python3 plugin/tests/run.py test_cost -k TurnWasteSpoolCap`
- [ ] T-7182: The strict unclassified check is a count ratchet, so a new unplaceable write passes… works
- [ ] T-7958: FIX: a hollow dead end waits for the sweep, and a sweep that already passed its lane… works
- [ ] T-8188: busy() takes the higher of the 1- and 5-minute load, so wait_while (600 s) waits up to… works
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-6344: test-first: TurnWasteSpoolCap red  <- CURRENT
2. [ ] T-6344: a file-count and byte cap in core._spool_turn_waste; the drop count in the next flushed row
3. [ ] T-7182: The strict unclassified check is a count ratchet, so a new unplaceable write passes…
4. [ ] T-7958: FIX: a hollow dead end waits for the sweep, and a sweep that already passed its lane…
5. [ ] T-8188: busy() takes the higher of the 1- and 5-minute load, so wait_while (600 s) waits up to…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:25:40Z created
## Follow-ups captured
