---
id: T-10319
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/control.py, plugin/lib/sampo/live.py, plugin/lib/sampo/serve.py, plugin/web/live/index.html, plugin/web/live/live.js, plugin/tests/test_control.py, plugin/lib/sampo/events.py, plugin/lib/sampo/say.py, plugin/lib/sampo/bus.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/models.py, plugin/tests/test_sampo_say.py, plugin/tests/test_live_map_coverage.py, plugin/lib/fmevents.py, plugin/lib/fmsay.py, MASTER.md, plugin/tests/test_run.py, plugin/tests/test_fast_equiv.py, plugin/native/crates/sampo-fast/src/main.rs, plugin/lib/sampo/fastbuild.py, plugin/native/crates/sampo-fast/build.rs]
depends_on: []
source: discovered
created: 2026-12-03T06:46:59Z
updated: 2026-12-03T06:46:59Z
asked: derived
deferred_from: T-8398
---
# Review findings left on T-8398 after its fix rounds
## Raw request
> The lane pilot accepted T-8398 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM plugin/lib/sampo/say.py:53 T-7192 asks that a decision message (requirement or question) start an on-demand conductor session, but runner_tick only emits a row with outcome 'decision' and starts nothing, so a requirement posted with sampo say never reaches a conductor or a model.
> - intent: MEDIUM plugin/lib/sampo/cli.py:12221 T-7192 names three entry points (CLI, web console, phone) for the one steering inbox, but only the CLI 'sampo say' verb is registered and the web console and phone entries are not built.
> - intent: MEDIUM plugin/lib/sampo/say.py:39 T-7192 says the runner and the pilot both read the inbox each tick, but runner_read keeps only broadcasts (to == 'all') and no pilot code reads the inbox; the pilot read is a listed captured follow-up (say.py:7).
> - intent: MEDIUM plugin/lib/sampo/say.py:29 T-7192 asks that a steer for a live lane reach its builder, but post() refuses a task id (T-\d+) and only accepts a session id or 6+ char prefix, so the user cannot steer a lane by its task name.
> - intent: MEDIUM plugin/lib/sampo/say.py:54 T-7193 asks that every runner slot, pilot review, train and gate emit one event, but the runner tick emits a row only when a steering message is read, so a tick with an empty inbox (or any slot) produces no row, and pilot and train rows appear only when the 
> - intent: MEDIUM plugin/lib/sampo/events.py:109 T-7193 asks for a live map with zoom levels, a time scrubber and replay, but project() and read(until=) have no caller outside events.py and no verb or page exposes a zoom, scrub or replay, so the user sees no map and only a JSONL file.
> - intent: MEDIUM plugin/lib/sampo/events.py:92 The scrubber replays to a seq, and seq is the line number in the current file, so after a rotation to events.jsonl.1 the new file restarts at seq 1 and two different rows share the same seq, which breaks replay to a seq.
> - intent: LOW plugin/lib/fmevents.py:1 New modules plugin/lib/fmevents.py and plugin/lib/fmsay.py are legacy import shims 'kept for two releases (T-2742)', but these modules are brand-new and never had an old import path, so the user gets files they did not ask for.
> - intent: LOW plugin/lib/sampo/say.py:61 sampo say without --to is refused with a usage error, so the natural form 'sampo say "stop"' fails even though --kind defaults to steer; this is a deliberate choice, but the user would not expect a required flag on the main inbox verb.
> - adversary: MEDIUM plugin/lib/sampo/bus.py:132 _num keeps any finite t, so one mail row with t=1e308 makes unread write seen=1e+308; every later message (t about 1.8e9) fails t > seen and that session never gets mail again, even after the row ages out of KEEP, and watch's since is pinned the same way
> - adversary: LOW plugin/lib/sampo/say.py:28 post checks the raw to length and T-pattern but bus.send stores _sid(to), so --to '------' passes validation, is stored with to "", is read by no session, and is reported as sent with an events row.
> - adversary: LOW plugin/lib/sampo/say.py:18 post has no sender or scope check beyond the worker guard, so any non-worker Claude session can send --to all of any kind (including requirement, which carries no apply-it wrapper) that lands as model context in every live session across every project.
> - edge: MEDIUM plugin/lib/sampo/say.py:25 An empty --to (for example a shell variable that is unset, as in sampo say --to "$SID" --kind stop halt) becomes all in `to = to or "all"`; cmd_say only checks `args.to is None`, so the stop is broadcast to every live session on the machine across every projec
> - edge: MEDIUM plugin/lib/sampo/bus.py:132 _num keeps a finite future-dated t (a clock stepped ahead, or a hand-edited row such as t=4102444800), and unread then stores that value as the seen mark at line 152, so every later message with a current t is silently dropped for that session until the clock
> - edge: LOW plugin/lib/sampo/bus.py:106 A --to with non-word characters passes say.post's raw-length and task checks (say.py:26-27) but bus.send stores _sid(to), so "!!!!!!" is stored as "" and "T-1234 " as "T1234"; _addressed never matches either, so the message is reported as Said with an events row
> - edge: LOW plugin/lib/sampo/bus.py:112 send keeps only the last 499 rows, so a steer to an idle live session is gone once 499 newer messages from other senders have been written, and that session's next tool call shows nothing.
> - edge: LOW plugin/lib/sampo/say.py:14 RUNNER's seen mark is one file, seen-runner, in the machine-wide bus folder (bus.py:28-29), so two runners sharing a state dir take turns: the first runner_tick marks the broadcasts read and the other runner's tick returns nothing and writes no runner row.
> - edge: LOW plugin/lib/sampo/events.py:60 Two emitters can both see the log above LOG_CAP and both run os.replace; the second then moves the first emitter's new one-row file over events.jsonl.1, so the rotated history is lost. The Rust event_row (main.rs) does the same check-then-rename.
> - edge: LOW plugin/lib/sampo/bus.py:107 A steer longer than 2000 characters is cut at 2000 by send with no error, and the verb still prints Said (steer), so the end of a long instruction never reaches the builder.
> - operator: MEDIUM CHANGELOG.md:13 The CHANGELOG entry promises one events row per runner tick, but say.py runner_tick (plugin/lib/sampo/say.py:52-55) emits a runner row only for each steering message it reads, so an idle tick writes nothing and the map gets no runner-slot rows, which AC2 names.
> - operator: LOW plugin/lib/sampo/events.py:92 seq is the line count of the current file, and rotation at events.py:59-60 restarts that count, so after a rotation seq 1 exists both in events.jsonl.1 and in the new file, and read(until=N) cannot reach the rotated rows, so a scrubber replay to a seq is a
> - operator: LOW plugin/lib/sampo/events.py:59 The rotation check and rename are not atomic: two emitters both see the file over LOG_CAP, the first renames it to events.jsonl.1 and writes a row to a fresh file, then the second renames that fresh file over .1, deleting the rotated history.
> - operator: LOW plugin/lib/sampo/events.py:29 The new log lives at state/events/events.jsonl, but the existing global log is state/events.jsonl (core.py:5436, read by cost.py:3015, doctor.py:218 and board.py:679), and the fast path's existing log() writes that one too, so two different files share the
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
- 2026-12-03T06:46:59Z created
## Follow-ups captured
