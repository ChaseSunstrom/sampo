---
id: T-5224
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/holdscore.py, plugin/lib/fmholdscore.py, plugin/tests/test_holdscore.py, docs/map/files-lib-2.md, MASTER.md]
depends_on: [T-5216, T-5324]
source: user
created: 2026-11-19T06:12:24Z
updated: 2026-11-29T02:35:10Z
parent: T-4319
big_key: c3
big_sig: 4fe9c8f0
harness_plan: big
batched_in: T-6787
---
# Every concern hold is scored an hour on
## Raw request
> Child c3 of T-4319 (The holds): Every concern hold is scored an hour on
## Interpretation
T-4319's Design, the interfaces this child touches:
- note: shared files: T-5005 (lane) creates plugin/lib/sampo/measure.py, plugin/tests/test_measure.py and the fmmeasure rows in MASTER.md and docs/map/files-lib-3.md, so c1 and c4 wait on it. T-3516 (parked, rework) renames every MASTER.md and docs/map bullet from fmX to sampo/X.py; the one-line rows here rebase onto whichever lands first.
- interface: c3: holdscore.score(p, days, now=None) -> {"held", "acted", "ignored", "false", "unheld", "pending", "rows"} in plugin/lib/sampo/holdscore.py: each held concern an hour after its hold is acted (a task linked, shown or answered after the hold), ignored (still open with no task) or false (split after the hold, or linked, shown or answered before it); pending under an hour; unheld counts open concerns over an hour old with no task that no hold named. concerns.fold gives the tasks and state but no times: the show, answer and split times come from concerns._events (or a small public reader beside it), a linked task time from its brief created field.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a booked hold an hour on scores acted, ignored or false as the Design says, one under an hour is pending, and an open concern no hold named counts as unheld — verify with `python3 plugin/tests/run.py test_holdscore`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] red tests on a seeded concerns ledger, book, briefs and concern_hold ledger events of the Design shape, one hold per class, plus pending and unheld  <- CURRENT
2. [ ] holdscore.score over c.ledger_events(p, kinds=("concern_hold",)), concerns.fold and the concern show, answer and split times; the fmholdscore shim, its bullet in MASTER.md and its row in docs/map/files-lib-2.md (test_rename_aliases and test_docs require both)
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:12:24Z created
- 2026-11-19T06:19:22Z set depends_on=['T-5216', 'T-5324']
- 2026-11-26T01:51:17Z batched into T-6787
## Follow-ups captured
- [ ] FEATURE: docs: the map entries for lane close fields (docs/map/ops-1.md, docs/map/files-lib-2.md) do not describe the land's subject-derived CHANGELOG line (lanes._subject_changelog, T-6524); add it (from T-6524's docs impact) (f-d765c17f discovered)
