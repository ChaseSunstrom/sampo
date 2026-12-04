---
id: T-4319
type: FEATURE
tier: XL
status: planned
priority: normal
scope: []
depends_on: [T-5222, T-5223, T-5224, T-5225]
source: user
created: 2026-11-11T16:55:58Z
updated: 2026-11-26T01:50:48Z
parent: T-4234
inferred_deps: [T-4193]
inferred_why: T-4193: named in its request
batched_in: T-6731
---
# The holds
## Raw request
> Milestone m1 of T-4234 (PROGRAMME 3 Foresight: the user never has to say it): The holds. Outcome: a session cannot stop on an unanswered concern (T-4202), a repeated report reopens the cause (T-4189), and T-4191 to T-4193 are in
## Interpretation
a session cannot stop on an unanswered concern (T-4202), a repeated report reopens the cause (T-4189), and T-4191 to T-4193 are in
This milestone is part of T-4234's Design: its own full plan (Design, Breakdown, Integration) is written when it starts: sampo big plan T-4319.
## Assumptions (confidence)
## Acceptance criteria
- [ ] avoidable steers per day fall week over week on the steer meter — verify with `sampo steers --json`
- [ ] sampo measure avoidable-steers gives avoidable steer rows per day from the steer meter over --window days, avoidable-steers-change gives that figure minus the window before, and a measure holds --max and --min in its own unit — verify with `python3 plugin/tests/run.py test_measure_steers test_measure`
- [ ] every concern hold is booked in the project ledger and scored an hour on as acted, ignored or false, and an open concern no hold named is counted unheld — verify with `python3 plugin/tests/run.py test_holdscore`
- [ ] the hold gauge is read: sampo measure false-holds and ignored-holds answer from the scored holds, and sampo status prints one Holds line for the week — verify with `python3 plugin/tests/run.py test_holds_measure`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the full plan: sampo big plan T-4319, then sampo big check T-4319  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T16:55:58Z created
- 2026-11-18T21:03:12Z slice: T-4191 three steers of one class file a meta-task (planned; lane brief refused by host load, retry later)
- 2026-11-19T05:04:35Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-11-19T06:12:24Z big expand: c1=T-5222, c2=T-5223, c3=T-5224, c4=T-5225
- 2026-11-19T06:23:11Z expanded by the milestone planner workflow: c1=T-5222 c2=T-5223 c3=T-5224 c4=T-5225; cross-milestone file clashes ordered T-4336 first (owns the measure registry), then by milestone number
- 2026-11-26T01:50:48Z batched into T-6731
## Follow-ups captured
## Design
note: Done = a session cannot stop on an unanswered concern, a repeated report reopens the cause, T-4191 to T-4193 are in, and the holds and the steers they serve are numbers sampo measure reads (the programme Integration runs sampo measure avoidable-steers).
note: done: T-4202 the stop hold: hooks._concern_hold (plugin/lib/sampo/hooks.py:6386, called at 5536 on the drive path) over concerns.hold and hold_reason (plugin/lib/sampo/concerns.py:467, 499); capped once per saying and five concerns, off with the drive or a pause. Today it books only a machine-wide _event (hooks.py:6415), never the project ledger.
note: done: T-4189 a repeated report reopens the cause: concerns.repeated, act and tick (plugin/lib/sampo/concerns.py:953-1111), run by sampo steers --tick from the Stop hook detached spawn (steermeter.spawn_detached); the finish gate concerns.safe_gaps in plugin/lib/sampo/cli.py:1087.
note: in flight (lanes): T-4191 three steers of one class file a meta-task (plugin/lib/sampo/steerrecur.py, plugin/tests/test_steer_recur.py, one call in steermeter.cmd_steers); T-4218 the hold skips a steer already applied to the active task (concerns fold carries kind; edits hooks._concern_hold and test_concerns_hold). T-4218 lane is dormant (its builder stopped): only c2, the one child that edits hooks._concern_hold, waits on it; the scorer (c3) and the readers (c1, c4) do not.
note: the Integration first criterion runs test_steer_recur, which lands with T-4191: the Integration waits on T-4191 merging, as the outcome (T-4191 is in) asks.
note: adopted, never copied (captured; each is planned when it starts): T-4306 the hold misses a concern behind a stale backlog of the book (after T-4218 and after c2: same function); T-4192 local best-of-N with a hard verifier (check T-4316 and T-3010 verifier-guided search first, so it is not built twice); T-4193 cut thinking mechanisms on evidence (reads the steer meter and this gauge). No child and no criterion here builds or verifies T-4192 or T-4193: the orchestrator links them as this milestone depends_on (no big adopt verb exists).
note: related, left where they sit: T-4217 (lane) sampo next leads with the top open concern; T-4516 surface proof for device projects (beside T-4322 and T-5026); T-4483 the cost of the hold full-fold fallback.
note: shared files: T-5005 (lane) creates plugin/lib/sampo/measure.py, plugin/tests/test_measure.py and the fmmeasure rows in MASTER.md and docs/map/files-lib-3.md, so c1 and c4 wait on it. T-3516 (parked, rework) renames every MASTER.md and docs/map bullet from fmX to sampo/X.py; the one-line rows here rebase onto whichever lands first.
interface: sampo measure NAME (T-5005, plugin/lib/sampo/measure.py) is the one reader of a number; c1 lets a MEASURES entry read the project itself, (p, since, until) -> a value in its own unit, beside the lane-seconds readers, and --max and --min hold that unit. Other milestones reuse this shape rather than add their own (T-4325 f4 says so, T-4321 relies on it); T-4337, T-4310 and T-4314 also plan unit or statistic fields in measure.py: whichever lands first sets the shape and the rest build on it.
interface: measure names this milestone registers in measure.py: avoidable-steers (avoidable steer rows per day over the window, from steermeter.rows and rate), avoidable-steers-change (that figure minus the window before), false-holds (share of scored holds that were false), ignored-holds (scored holds whose concern was still open with no task an hour on).
interface: c2: the Stop hook concern hold also books c.log_event(p, "concern_hold", session=sid, data={"concerns": ids}) in the project ledger beside its global event (plugin/lib/sampo/hooks.py), so a report reads it with c.ledger_events(p, kinds) and never the machine-wide events file. c3 tests on ledger events of this exact shape, so it needs no wait on c2.
interface: c3: holdscore.score(p, days, now=None) -> {"held", "acted", "ignored", "false", "unheld", "pending", "rows"} in plugin/lib/sampo/holdscore.py: each held concern an hour after its hold is acted (a task linked, shown or answered after the hold), ignored (still open with no task) or false (split after the hold, or linked, shown or answered before it); pending under an hour; unheld counts open concerns over an hour old with no task that no hold named. concerns.fold gives the tasks and state but no times: the show, answer and split times come from concerns._events (or a small public reader beside it), a linked task time from its brief created field.
decision: no model and no hook-path read for the gauge: sampo measure and sampo status read it; a reader that breaks prints nothing and never stops the status.
decision: the cap stays once per saying (T-4202); a wrong hold is seen through the gauge, not a new hold; a false share above 0.2 over a week is the cue to read its rows (sampo measure false-holds --max 0.2 --window 7).
decision: ignored-holds is the direct number for a session that stopped on an unanswered concern; its bound is 0.
decision: the booking (c2) and the scorer (c3) are two children, so the scorer is not held by the dormant T-4218 lane and the Stop hook change stays one small diff in a function T-4218 and T-4306 also edit.
## Breakdown
[c1] sampo measure reads the steer meter: avoidable steers per day
type: FEATURE
tier: M
files: plugin/lib/sampo/measure.py, plugin/tests/test_measure_steers.py, docs/map/files-lib-3.md
covers: 2
criterion: sampo measure avoidable-steers --window 7 gives avoidable rows per day from a seeded book and exits 1 past --max; avoidable-steers-change is below 0 when the week fell; the lane measures still read minutes :: python3 plugin/tests/run.py test_measure_steers test_measure
step: red tests over a seeded steers.jsonl (avoidable and not, unread rows, two weeks): the per-day value, the change, exit 1 past --max, the unit in the JSON and the line
step: a MEASURES entry may read the project with its own unit; register avoidable-steers and avoidable-steers-change from steermeter.rows and rate; update the fmmeasure row in docs/map/files-lib-3.md

[c2] The Stop hook concern hold books its project ledger event
type: FEATURE
tier: S
files: plugin/lib/sampo/hooks.py, plugin/tests/test_concern_hold_ledger.py
covers: 3
criterion: a Stop whose concern hold fires books one concern_hold event in the project ledger with the session and the held concern ids, and a Stop that holds nothing books none :: python3 plugin/tests/run.py test_concern_hold_ledger
step: red tests: a seeded book with an unanswered concern and a Stop run that holds it, read back with c.ledger_events(p, kinds=("concern_hold",)); a second Stop on the same saying and a Stop with no concern book nothing
step: one c.log_event line in hooks._concern_hold beside its _event, on the branch that returns the reason

[c3] Every concern hold is scored an hour on
type: FEATURE
tier: M
files: plugin/lib/sampo/holdscore.py, plugin/lib/fmholdscore.py, plugin/tests/test_holdscore.py, docs/map/files-lib-2.md, MASTER.md
covers: 3
criterion: a booked hold an hour on scores acted, ignored or false as the Design says, one under an hour is pending, and an open concern no hold named counts as unheld :: python3 plugin/tests/run.py test_holdscore
step: red tests on a seeded concerns ledger, book, briefs and concern_hold ledger events of the Design shape, one hold per class, plus pending and unheld
step: holdscore.score over c.ledger_events(p, kinds=("concern_hold",)), concerns.fold and the concern show, answer and split times; the fmholdscore shim, its bullet in MASTER.md and its row in docs/map/files-lib-2.md (test_rename_aliases and test_docs require both)

[c4] The hold gauge is read in sampo measure and sampo status
type: FEATURE
tier: M
files: plugin/lib/sampo/measure.py, plugin/lib/sampo/cli.py, plugin/tests/test_holds_measure.py, docs/map/files-lib-3.md
after: c1, c2, c3
covers: 4
criterion: sampo measure false-holds and ignored-holds answer from holdscore.score and exit 1 past --max; a hold a Stop run booked is scored by them an hour on; sampo status prints one Holds line for the week once a hold was booked, and none before :: python3 plugin/tests/run.py test_holds_measure
step: red tests with seeded holds: the two measures and their bounds; one end-to-end case from a Stop run hold to its score; the status line present with a hold and absent without
step: register false-holds and ignored-holds in measure.py from holdscore.score; one guarded line in cmd_status beside the steer meter line (plugin/lib/sampo/cli.py); add both names to the fmmeasure row in docs/map/files-lib-3.md
## Integration
criterion: the stop hold, its booking, the repeat, the recurrence pass and the hold gauge work together on seeded projects :: python3 plugin/tests/run.py test_concerns_hold test_concerns_repeat test_steer_recur test_measure_steers test_concern_hold_ledger test_holdscore test_holds_measure
criterion: avoidable steers per day fall week over week on the live steer meter :: sampo measure avoidable-steers-change --window 7 --max 0
covers: 1
## Children
c1 → T-5222  sampo measure reads the steer meter: avoidable steers per d…  (block bf533771)
c2 → T-5223  The Stop hook concern hold books its project ledger event  (block 9ae2f0b9)
c3 → T-5224  Every concern hold is scored an hour on  (block 4fe9c8f0)
c4 → T-5225  The hold gauge is read in sampo measure and sampo status  (block 1329170e)
