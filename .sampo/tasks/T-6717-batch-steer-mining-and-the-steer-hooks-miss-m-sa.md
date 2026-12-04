---
id: T-6717
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/steer.py, plugin/lib/sampo/steermeter.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/session.py, plugin/tests/test_until_conditions.py]
depends_on: []
source: user
created: 2026-11-26T01:50:41Z
updated: 2026-12-02T16:30:21Z
asked: derived
batch: [T-4161, T-4165]
planned_by: run-plan
plan_verify: [python3 -m pytest -q plugin/tests/test_steer.py, python3 -m pytest -q plugin/tests/test_until_conditions.py]
rival_at: 2026-12-02T11:15:26Z
rival_split: true
---
# Batch: Steer mining and the steer hooks miss m…; Sampo pause --until TIME lifts itself: …
## Raw request
> T-4161: FIX: steer mining and the steer hooks miss messages typed mid-turn (they arrive as queued_command attachments): 56% of the long session's 390 human messages and 64% of JARVIS's 183 were never counted (T-4157); every reader of the user's words (steer audit, T-4124's pass, prompt detectors) must read them
> T-4165: FIX: sampo pause --until TIME lifts itself: on 2026-11-10 'pause until 1 am' needed the user to lift it, the scripts built around it were refused, and the session sat idle about 10.5 h (T-4157)
## Interpretation
Reading 1: do T-4161, T-4165 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6717. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-4161: Steer mining and the steer hooks miss messages typed mid-turn (they arrive as… works — verify with `pytest -q -k "queued_command"`
- [ ] T-4165: Sampo pause --until TIME lifts itself: on 2026-11-10 'pause until 1 am' needed the user… works — verify with `pytest -q -k "pause_until and lifts"`
## Non-goals
## Approach (options → choice → why)
1. use what exists: have the steer readers and hooks read queued_command attachments alongside human messages, and reuse the existing pause store for the timed lift; fails if: queued attachments do not carry the message text in the stored transcript format. 2. do less: count queued_command messages only in the steer audit and leave the hooks and prompt detectors unchanged; likely outcome: mid-turn messages are still missed by hooks and detectors. 3. give each reader its own parser for queued messages; fails if: the readers diverge again, as they do now. 4. schedule the timed lift inside the pause record itself so it fires without a user action; fails if: nothing runs the scheduler while the session is idle. Choice 1 (70%): one shared reader fixes every consumer at once, and the pause record already persists across idle time, so the timed lift can live there with the same store.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-4161: Steer mining and the steer hooks miss messages typed mid-turn (they arrive as…  <- CURRENT
2. [ ] T-4165: Sampo pause --until TIME lifts itself: on 2026-11-10 'pause until 1 am' needed the user…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:50:41Z created
- 2026-11-27T21:02:28Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T21:02:34Z planning pass: scope plugin/lib/sampo/steer.py, plugin/lib/sampo/steermeter.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/session.py, plugin/tests/test_until_conditions.py
- 2026-12-02T16:30:21Z planning pass: wrote dissent from one model call
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Two independent fixes. T-4161: every consumer of the user's words (steer mining in `plugin/lib/sampo/hooks.py`, steer hooks, steer audit, T-4124's pass, prompt detectors) must treat transcript `queued_command` attachments as human messages alongside normal `user` entries. T-4165: `sampo pause --unt…
- T-4161 narrower reading: fix only the shared transcript reader so one change covers all consumers. Whether that reader exists is unknown. If each consumer parses the JSONL itself, the fix is per-consumer.
- T-4165 narrower reading: the bug is time parsing. "1 am" is ambiguous about date and timezone, so the stored deadline may be wrong (past, or next day) rather than the expiry check being absent.
- T-4165 alternate reading: the expiry is checked only in some paths (e.g. the CLI status view) but not in the hook that refuses scripts, so the pause stays enforced there after TIME.
Approaches:
- T-4161: add one helper (e.g. `iter_human_messages(transcript)`) in a shared module, probably `plugin/lib/sampo/core.py`. It yields `type=user` non-tool-result entries plus `attachment.type=queued_command` entries, with the prompt text extracted. Then migrate each consumer to it. Grep for `"type") =…
- T-4165: centralize "is paused now?" in one function in `core.py` that compares the stored `until` against the current time and clears or ignores an expired pause. Route the CLI, `hooks.py`, and `lanes.py` through it. Store the deadline as absolute UTC at pause time, with explicit rules for resolvin…
- T-4165 alternative: lazy expiry on read (delete the pause file when found expired) versus a timer or daemon. Lazy is cheaper but needs every enforcement point to read through the same function.
- Both: add regression tests under `plugin/tests/` (replaying the 2026-11-10 case with a fake clock; a transcript fixture with queued_command entries). Run `python3 plugin/tests/run.py`, `python3 -m pytest -q`, `fm doctor` and `bench_hooks.py`, since hooks are on the hot path.
Failure modes:
- T-4161: the `queued_command` payload shape varies. The text may be in `attachment.prompt`, or in content blocks, or carry a `commandMode` marker, and system-injected queued commands (task notifications, hook output) may be counted as human words. This inflates the counts and pollutes steer detectio…
- T-4161: a consumer that dedups or indexes by `parentUuid` or position breaks when queued attachments are added. The steer-audit ordering and the "turn" boundaries (mid-turn messages belong to the running turn) may shift, so existing steer-audit baselines in `.sampo/research/` and `fm replay` output…
- T-4165: timezone and DST. "1 am" resolved in UTC versus local time, or a naive datetime compared against an aware one, reproduces the 10.5 h idle. Resolving "1 am" after 1 am has already passed that day must roll to tomorrow, not to a past time that lifts immediately.
- T-4165: the lift is fixed in the CLI but the refusal of scripts comes from a separate guard (`plugin/lib/fmguard.py` or hook code) that keeps its own copy of the pause state or caches it. The pause then still blocks after expiry, and the hook bench regresses if the check does disk I/O on every call.
## Dissent
- [x] rival reading: Two independent fixes. T-4161: every consumer of the user's words (steer mining in `plugin/lib/sampo/hooks.py`, steer hooks, steer audit, T-4124's pass, prompt detectors) must treat transcript `queued_command` attachments as human messages alongside normal `user` entries. T-4165: `sampo pause --unt… — answered: adopted: treat the two as independent changes inside one batch, each with its own criterion. They share no code path, so they are reviewed together but kept separate.
- [x] rival reading: T-4161 narrower reading: fix only the shared transcript reader so one change covers all consumers. Whether that reader exists is unknown. If each consumer parses the JSONL itself, the fix is per-consumer. — answered: adopted: create the shared transcript helper and migrate each consumer to it. Whether consumers already share a reader is unknown, so the helper is introduced rather than assumed.
- [x] rival reading: T-4165 narrower reading: the bug is time parsing. "1 am" is ambiguous about date and timezone, so the stored deadline may be wrong (past, or next day) rather than the expiry check being absent. — answered: adopted: check the deadline parse with a fake clock in the replay. An ambiguous '1 am' is verified to resolve to the next future occurrence in the stored record.
- [x] rival reading: T-4165 alternate reading: the expiry is checked only in some paths (e.g. the CLI status view) but not in the hook that refuses scripts, so the pause stays enforced there after TIME. — answered: adopted: the expiry is likely checked only in some paths, such as the CLI status view, so the test drives the script-refusing hook through an expired pause too.
- [x] rival approach: T-4161: add one helper (e.g. `iter_human_messages(transcript)`) in a shared module, probably `plugin/lib/sampo/core.py`. It yields `type=user` non-tool-result entries plus `attachment.type=queued_command` entries, with the prompt text extracted. Then migrate each consumer to it. Grep for `"type") =… — answered: adopted: add one helper, iter_human_messages, in the shared module. It yields user entries that are not tool results and queued_command attachments, with the prompt text extracted.
- [x] rival approach: T-4165: centralize "is paused now?" in one function in `core.py` that compares the stored `until` against the current time and clears or ignores an expired pause. Route the CLI, `hooks.py`, and `lanes.py` through it. Store the deadline as absolute UTC at pause time, with explicit rules for resolvin… — answered: adopted: route every 'is paused now' check through one function that compares the stored absolute UTC deadline with the current time and ignores an expired pause.
- [x] rival approach: T-4165 alternative: lazy expiry on read (delete the pause file when found expired) versus a timer or daemon. Lazy is cheaper but needs every enforcement point to read through the same function. — answered: adopted: lazy expiry on read. Nothing runs while the session is idle, so every enforcement point must read through the same function, and the expired pause file is cleared when found.
- [x] rival approach: Both: add regression tests under `plugin/tests/` (replaying the 2026-11-10 case with a fake clock; a transcript fixture with queued_command entries). Run `python3 plugin/tests/run.py`, `python3 -m pytest -q`, `fm doctor` and `bench_hooks.py`, since hooks are on the hot path. — answered: adopted: regression tests go under plugin/tests/, with the 2026-11-10 replay on a fake clock and a queued_command transcript fixture. The full gates and bench_hooks run once, at close.
