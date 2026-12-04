---
id: T-5234
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/ahead.py, plugin/tests/test_ahead_elsewhere.py, docs/map/files-lib-1.md]
depends_on: [T-5232]
source: user
created: 2026-11-19T06:12:48Z
updated: 2026-11-26T01:51:18Z
parent: T-4321
big_key: c3
big_sig: f7608f8d
harness_plan: big
batched_in: T-6789
---
# A prediction is scored against the next message in any session
## Raw request
> Child c3 of T-4321 (Predict, probe, act, score): A prediction is scored against the next message in any session
## Interpretation
T-4321's Design, the interfaces this child touches:
- note: done: T-4185 (parts T-4662, T-4664, T-4665). plugin/lib/sampo/ahead.py predicts and probes (PROBES ahead.py:138, _tick 415), books ahead.jsonl rows, acts (hooks._ahead_hold plugin/lib/sampo/hooks.py:6419, called at 5542 on the drive path; sampo next leads with ahead.for_next, plugin/lib/sampo/cli.py:8367; act_captures ahead.py:754), scores (ahead.score 880, called from plugin/lib/sampo/steermeter.py:580), mutes per (probe, root) (classes, muted_keys) and shows (status line cli.py:142, the Board row plugin/lib/sampo/board.py:191). The Stop hook spawns the tick detached (hooks.py:5481, ahead.spawn_detached 992).
- note: gap: of 107 rows booked with a session since T-4665, 52 closed stale because their own session got no message in 6 h; the user often answers in another session of the project, so precision and muting see half the rows (_next_message ahead.py:833 matches only the row's own session).
- note: gap (review): the rows file cannot hold a week. ahead.jsonl here is 251,932 bytes for 2026-11-15T20:09 to 2026-11-19T05:32 (3.4 days); trim cuts it past ROWS_MAX 262144 to its last ROWS_KEEP 128 KB (ahead.py:60, trim 517), and ahead.tally keeps all-time per-class counts with no dates (_fold 578). A 7-day measure over ahead.rows would read under 2 days after the first trim, so each act and each score also books a ledger event and the measures read those (c2).
- note: gap (review): score books said_anyway only when the row's how is continued or captured (ahead.py:939): a woke row the user then says must count the same (c3).
- note: shared files: the docs/map rows are one line each; T-3516 (parked) renames every docs/map bullet, so they rebase onto whichever lands first. T-5026 (lane) changes 7 lines of ahead.py and T-3360 (lane) one line of hooks.json; no lane rewrites ahead.py, hooks.py or hooks.json heavily (61 lines of hooks.py at most).
- interface: the turn a row answers is the id spawn_detached writes: the session id, a colon, h, then the first 12 hex of the sha1 of the reply (ahead.py:1005); the wake recomputes it from its own Stop payload and acts only on rows of that turn.
- interface: ahead.wake(raw) -> 0 or 2 (the lead line on stderr) in plugin/lib/sampo/ahead.py (c1) is the body of plugin/hooks/ahead-wake (c4), a second asyncRewake Stop hook in plugin/hooks/hooks.json listed after wait-timer, exec form, empty args, timeout above WAKE_S; it books ahead.act(p, row_id, woke, session=sid).
## Assumptions (confidence)
## Acceptance criteria
- [ ] a row whose own session stayed silent ELSE_S after its reply is scored against the earliest message from another session of the project inside ELSE_S, its score event marked elsewhere; a row whose own session answered is scored there; with no message anywhere it closes stale as before; a woke row the user then says scores said_anyway; an elsewhere miss does not count toward muting its class (classes and the trim's tally) while an elsewhere hit does — verify with `python3 plugin/tests/run.py test_ahead_elsewhere`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] red tests on seeded steers.jsonl and ahead.jsonl with a fake local model: own session first, another session's message, none in the window, a woke row said anyway, ten elsewhere misses that leave a class unmuted  <- CURRENT
2. [ ] _next_message falls back to another session's message once ELSE_S passed; score marks the event elsewhere and counts woke with continued and captured; classes and _fold skip elsewhere misses; the fmahead scoring row in docs/map/files-lib-1.md
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:12:48Z created
- 2026-11-26T01:51:18Z batched into T-6789
## Follow-ups captured
