---
id: T-5200
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/update.py, plugin/lib/sampo/cli.py, plugin/tests/test_update_from.py]
depends_on: [T-5198, T-3881, T-5196]
source: user
created: 2026-11-19T06:11:46Z
updated: 2026-11-26T01:51:16Z
parent: T-4311
big_key: c6
big_sig: ebbdd9eb
harness_plan: big
batched_in: T-6784
---
# A box takes a head this machine pushed
## Raw request
> Child c6 of T-4311 (Other machines within a minute): A box takes a head this machine pushed
## Interpretation
T-4311's Design, the interfaces this child touches:
- note: existing, in flight: T-3881 sampo update in plugin/lib/sampo/update.py (fetch origin, refuse a dirty tree, a branch other than main and a history ahead of or diverged from origin main, fast-forward, migrations, sampo-fast sum check, record and undo, an update ledger event; built, lane dormant). On the T-3895 box (not main, ahead of origin) an update from origin would refuse or find nothing at every merge, so the box path needs c6
- note: external deps for expand: c2 waits on T-5004 and T-5007 (both edit the fast-forward block of train._run that c2 calls from); c5 waits on T-5005 (measure.py); c6 waits on T-3881 (update.py and its parser)
- decision: the mail monitor (plugin/monitors/monitors.json runs bin/fm bus watch) re-execs at a poll boundary when reach.code_id moves, checked at most every 30 s, carrying its mail cursor (the since timestamp of bus.watch) through the exec in its environment, so no line is lost or printed twice and the bus parser in cli.py gains no flag; FOREMAN_NO_BACKGROUND turns the exec off in tests
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo update --from REF --json in a fixture clone fast-forwards the checked-out branch, whatever its name, to REF without fetching origin, writes the update record and event, refuses a dirty tree, a diverged history and a missing REF with one line each and changes nothing, and after a move calls reach.tell for the old head to REF — verify with `python3 plugin/tests/run.py test_update_from`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests over a fixture clone holding a sampo-latest ref, with a dirty case, a diverged case and a stand-in reach.tell  <- CURRENT
2. [ ] a --from REF source in update.py beside origin main (no fetch, no branch rule; the dirty, diverged, lock, record and undo rules kept), the flag in the update parser in cli.py, and reach.tell after a move
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:46Z created
- 2026-11-19T06:19:08Z set depends_on=['T-5198', 'T-3881', 'T-5196']
- 2026-11-26T01:51:16Z batched into T-6784
## Follow-ups captured
