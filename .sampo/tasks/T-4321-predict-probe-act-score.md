---
id: T-4321
type: FEATURE
tier: XL
status: planned
priority: normal
scope: []
depends_on: [T-4319, T-5232, T-5233, T-5234, T-5235]
source: user
created: 2026-11-11T16:55:58Z
updated: 2026-11-26T01:50:48Z
parent: T-4234
batched_in: T-6731
---
# Predict, probe, act, score
## Raw request
> Milestone m2 of T-4234 (PROGRAMME 3 Foresight: the user never has to say it): Predict, probe, act, score. Outcome: before each stop Sampo predicts the user's next steer, runs its probe, acts on a hit and scores the prediction against what the user then says (T-4185)
## Interpretation
before each stop Sampo predicts the user's next steer, runs its probe, acts on a hit and scores the prediction against what the user then says (T-4185)
This milestone is part of T-4234's Design: its own full plan (Design, Breakdown, Integration) is written when it starts: sampo big plan T-4321.
## Assumptions (confidence)
## Acceptance criteria
- [ ] before each stop Sampo predicts the user's next steer, runs its probe, acts on a hit and scores the prediction against what the user then says (T-4185)
- [ ] a confirmed hit predicted at a session's last stop wakes that idle session once, before the user types; never with the drive off, paused, a muted class, a user message after the reply or a row already acted on — verify with `python3 plugin/tests/run.py test_ahead_wake`
- [ ] a prediction whose own session stays silent is scored against the user's next message in another session of the project, so most predictions reach an outcome — verify with `python3 plugin/tests/run.py test_ahead_elsewhere`
- [ ] sampo measure reads the foresight numbers: foresight-acted, foresight-right and foresight-scored, each a share over --window days that exits 1 under --min — verify with `python3 plugin/tests/run.py test_measure_foresight`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the full plan: sampo big plan T-4321, then sampo big check T-4321  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T16:55:58Z created
- 2026-11-19T05:14:32Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-11-19T06:12:48Z big expand: c1=T-5232, c4=T-5233, c3=T-5234, c2=T-5235
- 2026-11-19T06:23:14Z expanded by the milestone planner workflow: c1=T-5232 c4=T-5233 c3=T-5234 c2=T-5235; cross-milestone file clashes ordered T-4336 first (owns the measure registry), then by milestone number
- 2026-11-26T01:50:48Z batched into T-6731
## Follow-ups captured
## Design
note: Done = before each stop a local model predicts the user's next steer, a closed-set probe checks it, a hit is acted on while the session is still idle at that stop, every prediction is scored against what the user says next, and the loop's numbers are read by sampo measure.
note: done: T-4185 (parts T-4662, T-4664, T-4665). plugin/lib/sampo/ahead.py predicts and probes (PROBES ahead.py:138, _tick 415), books ahead.jsonl rows, acts (hooks._ahead_hold plugin/lib/sampo/hooks.py:6419, called at 5542 on the drive path; sampo next leads with ahead.for_next, plugin/lib/sampo/cli.py:8367; act_captures ahead.py:754), scores (ahead.score 880, called from plugin/lib/sampo/steermeter.py:580), mutes per (probe, root) (classes, muted_keys) and shows (status line cli.py:142, the Board row plugin/lib/sampo/board.py:191). The Stop hook spawns the tick detached (hooks.py:5481, ahead.spawn_detached 992).
note: gap, measured on this project's rows 2026-11-15 to 2026-11-19: 306 predictions, 191 confirmed do rows, 1 continued a session, 177 went stale (108 false now, 69 old); review recount 2026-11-19: 310 rows, 193 confirmed do, acted 177 stale, 5 captured, 1 continued; score events 215 stale, 37 miss, 5 prevented, 0 hit. The tick ends after the stop that spawned it, so the synchronous hold only sees a row at the session's next stop, which comes after the user typed.
note: gap: of 107 rows booked with a session since T-4665, 52 closed stale because their own session got no message in 6 h; the user often answers in another session of the project, so precision and muting see half the rows (_next_message ahead.py:833 matches only the row's own session).
note: gap: no foresight number is in sampo measure (programme decision: a milestone that adds a measure registers it there; every measure is a number from the ledger).
note: gap (review): the rows file cannot hold a week. ahead.jsonl here is 251,932 bytes for 2026-11-15T20:09 to 2026-11-19T05:32 (3.4 days); trim cuts it past ROWS_MAX 262144 to its last ROWS_KEEP 128 KB (ahead.py:60, trim 517), and ahead.tally keeps all-time per-class counts with no dates (_fold 578). A 7-day measure over ahead.rows would read under 2 days after the first trim, so each act and each score also books a ledger event and the measures read those (c2).
note: gap (review): plugin/tests/test_docs.py:503-508 asserts exactly one asyncRewake Stop hook and that it is wait-timer: a second waker must change that rule in the same change (c4).
note: gap (review): score books said_anyway only when the row's how is continued or captured (ahead.py:939): a woke row the user then says must count the same (c3).
note: gap (review): the appended acted event is no claim. _ahead_hold takes ahead.top, the oldest open row of any session of the project, and only then appends; another session's hold and this session's wake can both read a row open and both act on it. act needs an exclusive per-row claim (c1).
note: no duplicate (review): no task names ahead-wake, ahead.wake, the foresight measures or cross-session scoring. T-4320 (m3, planned) wakes idle sessions for stalled builders and long waits through wait-timer (hooks.wait_timer), not for a foresight row, and adds no Stop hook. T-4532 (captured research) is the live check of the asyncRewake wake itself.
note: in flight: T-5005 sampo measure (plugin/lib/sampo/measure.py, the MEASURES registry, lane; its readers take ledger events and return seconds); T-4319 c1 (milestone m1, planned) lets a MEASURES entry read the project in its own unit, (p, since, until) -> a value. External deps: c2 waits on T-5005 and T-4319. Risk: T-4532 (captured) is the live check that Claude Code wakes an idle session when an asyncRewake Stop hook exits 2; c4 relies on it as T-4525 wait-timer does; the live Integration measure shows whether it holds.
note: shared files: the docs/map rows are one line each; T-3516 (parked) renames every docs/map bullet, so they rebase onto whichever lands first. T-5026 (lane) changes 7 lines of ahead.py and T-3360 (lane) one line of hooks.json; no lane rewrites ahead.py, hooks.py or hooks.json heavily (61 lines of hooks.py at most).
interface: the turn a row answers is the id spawn_detached writes: the session id, a colon, h, then the first 12 hex of the sha1 of the reply (ahead.py:1005); the wake recomputes it from its own Stop payload and acts only on rows of that turn.
interface: ahead.wake(raw) -> 0 or 2 (the lead line on stderr) in plugin/lib/sampo/ahead.py (c1) is the body of plugin/hooks/ahead-wake (c4), a second asyncRewake Stop hook in plugin/hooks/hooks.json listed after wait-timer, exec form, empty args, timeout above WAKE_S; it books ahead.act(p, row_id, woke, session=sid).
interface: the claim: ahead.act(p, row_id, how, ...) first takes an exclusive per-row claim (an O_EXCL create in a folder under the project dir, as hooks._wait_claim) and returns False with no event when another path holds it; _ahead_hold continues the session only when its act returns True.
interface: a row scored against another session's message carries elsewhere true on its score event; the outcomes stay hit, miss, said_anyway, prevented, and a woke row said anyway counts as said_anyway like continued.
interface: ledger events (c2, through c.log_event): ahead_acted with row, probe, root, verdict, action kind, how and session on each acted event; ahead_score with row, probe, root, outcome and elsewhere on each score event.
interface: the measures this milestone registers in MEASURES, each read from those ledger events over --window days, a share from 0 to 1, held by --min: foresight-acted (among confirmed do rows closed in the window as continued, woke or stale, the share continued or woke; captured and dropped left out), foresight-right (among score events with an outcome in OUTCOMES, the share in RIGHT), foresight-scored (among score events, the share whose outcome is not stale or unread).
decision: the wake calls no model; cheap checks first (no rows file, ahead.say not naming this turn after a short settle, paused, headless) before it imports hooks; it waits for its turn's tick at most WAKE_S (about 240 s, an environment override for tests) or until the tick's memo names its turn, runs the row's own probe once more, and exits 0 on any error, while paused, with the drive off, headless, on a reply that asks the user, a user message after the reply (ahead.user_waiting), a muted class, a row already claimed, or a session already continued or woken by foresight since the user's last message. One wake process per session: a newer Stop's wake ends the older one.
decision: the synchronous hold stays; a row is acted on once, by whichever path takes its claim first.
decision: ELSE_S is about 30 minutes, a module constant: a row's own session gets that long to answer before the earliest message of another session of the project inside the same 30 minutes is read.
decision: an elsewhere miss is left out of the class precision that mutes (classes and _fold): a message in another session may be about that session's work, weak evidence that a project-state prediction was wrong; an elsewhere hit, prevented or said_anyway counts. foresight-right counts every outcome.
decision: the measures read ledger events only: no model, no probe, nothing on a hook path but one ledger append per act.
note: rows closed before c2 lands book no ledger events: the live Integration measure reads a full week a week after c2 lands.
## Breakdown
[c1] ahead.wake: a foresight hit booked after the stop wakes that idle session once
type: FEATURE
tier: M
files: plugin/lib/sampo/ahead.py, plugin/lib/sampo/hooks.py, plugin/tests/test_ahead_wake.py, docs/map/files-lib-1.md
covers: 2
criterion: ahead.wake(raw) on a Stop payload returns 2, prints the lead on stderr and books one woke acted event when a confirmed do row of that payload's turn is booked within WAKE_S, its probe still holds and its class is not muted; it returns 0 with no event for no row in time, a dropped, unchecked or invalid row, a muted class, the drive off, paused, headless, a reply that asks the user, a user message after the reply, a row whose claim another path took, or a session already continued or woken since the user's last message; it returns 0 without waiting when ahead.say names another turn; ahead.act claims a row once, so a hold and a wake racing on one row act once :: python3 plugin/tests/run.py test_ahead_wake
step: red tests in plugin/tests/test_ahead_wake.py on a seeded say file, rows file, drive record and transcript, the wait set short by the environment, no model: each exit above, the woke event, one act per row under a race of two callers, one wake per user turn, and no wait for a turn the Stop hook handed no tick
step: ahead.act takes an exclusive per-row claim and returns whether it acted; hooks._ahead_hold continues only on True (one line in plugin/lib/sampo/hooks.py); ahead.wake in plugin/lib/sampo/ahead.py with the cheap checks first, the turn recomputed as spawn_detached does, the wait up to WAKE_S or the tick's memo, the probe once more, ahead.user_waiting, precision_ok and the drive record; the fmahead row in docs/map/files-lib-1.md

[c4] The ahead-wake Stop hook runs ahead.wake beside wait-timer
type: FEATURE
tier: S
files: plugin/hooks/ahead-wake, plugin/hooks/hooks.json, plugin/tests/test_docs.py, plugin/tests/test_ahead_wake.py, docs/map/files-1.md
after: c1
covers: 2
criterion: hooks.json lists hooks/ahead-wake as a second asyncRewake Stop hook after wait-timer, exec form with empty args and a timeout above WAKE_S, and test_docs' waker rule names both; the script exits 0 at once on an empty or broken payload or any error, exits 2 with the lead on stderr for a seeded confirmed do row of its turn, and a newer Stop's wake of the same session ends the older one :: python3 plugin/tests/run.py test_ahead_wake test_docs
step: red tests: the script on a broken payload exits 0 quickly; on a seeded project with a short wait it exits 2 with the lead; two Stops of one session leave one wake running; the test_docs waker rule counts wait-timer and ahead-wake by name
step: plugin/hooks/ahead-wake built as wait-timer is (any error exits 0, SIGTERM exits 0, one pid file per session), the hooks.json entry, the test_docs waker rule, a row in docs/map/files-1.md

[c3] A prediction is scored against the next message in any session
type: FEATURE
tier: S
files: plugin/lib/sampo/ahead.py, plugin/tests/test_ahead_elsewhere.py, docs/map/files-lib-1.md
after: c1
covers: 3
criterion: a row whose own session stayed silent ELSE_S after its reply is scored against the earliest message from another session of the project inside ELSE_S, its score event marked elsewhere; a row whose own session answered is scored there; with no message anywhere it closes stale as before; a woke row the user then says scores said_anyway; an elsewhere miss does not count toward muting its class (classes and the trim's tally) while an elsewhere hit does :: python3 plugin/tests/run.py test_ahead_elsewhere
step: red tests on seeded steers.jsonl and ahead.jsonl with a fake local model: own session first, another session's message, none in the window, a woke row said anyway, ten elsewhere misses that leave a class unmuted
step: _next_message falls back to another session's message once ELSE_S passed; score marks the event elsewhere and counts woke with continued and captured; classes and _fold skip elsewhere misses; the fmahead scoring row in docs/map/files-lib-1.md

[c2] Foresight numbers in sampo measure, from ledger events that outlive the rows file
type: FEATURE
tier: S
files: plugin/lib/sampo/ahead.py, plugin/lib/sampo/measure.py, plugin/tests/test_measure_foresight.py, docs/map/files-lib-3.md
after: c3
covers: 4
criterion: each acted event and each score event also books one ledger event (ahead_acted, ahead_score, fields as the Design says); sampo measure foresight-acted, foresight-right and foresight-scored read those events over --window days, print the share and exit 1 under --min; events outside the window are left out; the window still reads after the rows file was trimmed; with no events they say so and exit 1 only under a bound :: python3 plugin/tests/run.py test_measure_foresight
step: red tests on seeded ledger events and a rows file trimmed past ROWS_MAX: continued, woke, captured and stale acted events, scored hit, miss, prevented, said_anyway, stale and unread, and events older than the window
step: the two c.log_event calls in ahead.act and ahead.score; register the three in MEASURES as project readers in the shape T-4319 c1 adds; the fmmeasure row in docs/map/files-lib-3.md
## Integration
criterion: the wake, its hook, the claim, the cross-session score and the measures work with the existing predict, probe, act and score loop on seeded projects :: python3 plugin/tests/run.py test_ahead test_ahead_wake test_ahead_elsewhere test_measure_foresight test_measure test_wait_deadline test_hooks test_docs
covers: 1
criterion: on the live rows, at least half of the fresh hits are acted on before they go stale over a week, read a week after c2 lands :: sampo measure foresight-acted --min 0.5 --window 7
covers: 1
## Children
c1 → T-5232  ahead.wake: a foresight hit booked after the stop wakes tha…  (block d0403d25)
c4 → T-5233  The ahead-wake Stop hook runs ahead.wake beside wait-timer  (block 20cc66d7)
c3 → T-5234  A prediction is scored against the next message in any sess…  (block f7608f8d)
c2 → T-5235  Foresight numbers in sampo measure, from ledger events that…  (block 5f87bbae)
