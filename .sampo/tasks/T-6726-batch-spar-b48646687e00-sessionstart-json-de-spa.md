---
id: T-6726
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/session.py]
depends_on: []
source: spar
created: 2026-11-26T01:50:45Z
updated: 2026-12-02T16:30:24Z
asked: derived
batch: [T-4211, T-4214, T-4550, T-4620, T-4623, T-4884, T-4970, T-4973]
planned_by: run-plan
plan_verify: [python3 -I -m pytest -q plugin/tests/test_session.py, python3 -I -m pytest -q plugin/tests/test_board_hooks.py, python3 -I plugin/tests/run.py]
rival_at: 2026-12-02T11:15:32Z
rival_split: true
---
# Batch: Spar:b48646687e00 SessionStart: json.de…; Spar:7f5bea1947f6 UserPromptSubmit: jso…; Spar:2fd28618b617 PostToolUs…
## Raw request
> T-4211: spar:b48646687e00 SessionStart: json.decoder.JSONDecodeError: Unterminated string starting at: line 1 column 16 (char 15)
> 
> A hook crashed on mutant 1 of seed 616088332. Replay it in a sandboxed temp home:
>   sampo spar --seed 616088332 --replay 1
> 
> stderr tail:
> w.strip() else {}
>               ~~~~~~~~~~^^^^^
>   File "/usr/lib/python3.14/json/__init__.py", line 352, in loads
>     return _default_decoder.decode(s)
>            ~~~~~~~~~~~~~~~~~~~~~~~^^^
>   File "/usr/lib/python3.14/json/decoder.py", line 345, in decode
>     obj, end = self.raw_decode(s, idx=_w(s, 0).end())
>                ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
>   File "/usr/lib/python3.14/json/decoder.py", line 361, in raw_decode
>     obj, end = self.scan_once(s, idx)
>                ~~~~~~~~~~~~~~^^^^^^^^
> json.decoder.JSONDecodeError: Unterminated string starting at: line 1 column 16 (char 15)
> T-4214: spar:7f5bea1947f6 UserPromptSubmit: json.decoder.JSONDecodeError: Unterminated string starting at: line 1 column 24 (char 23)
> 
> A hook crashed on mutant 8 of seed 616088332. Replay it in a sandboxed temp home:
>   sampo spar --seed 616088332 --replay 8
> 
> stderr tail:
> w.strip() else {}
>               ~~~~~~~~~~^^^^^
>   File "/usr/lib/python3.14/json/__init__.py", line 352, in loads
>     return _default_decoder.decode(s)
>            ~~~~~~~~~~~~~~~~~~~~~~~^^^
>   File "/usr/lib/python3.14/json/decoder.py", line 345, in decode
>     obj, end = self.raw_decode(s, idx=_w(s, 0).end())
>                ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
>   File "/usr/lib/python3.14/json/decoder.py", line 361, in raw_decode
>     obj, end = self.scan_once(s, idx)
>                ~~~~~~~~~~~~~~^^^^^^^^
> json.decoder.JSONDecodeError: Unterminated string starting at: line 1 column 24 (char 23)
> T-4550: spar:2fd28618b617 PostToolUse: json.decoder.JSONDecodeError: Unterminated string starting at: line 1 column 2 (char 1)
> 
> A hook crashed on mutant 22 of seed 862356802. Replay it in a sandboxed temp home:
>   sampo spar --seed 862356802 --replay 22
> 
> stderr tail:
> raw.strip() else {}
>               ~~~~~~~~~~^^^^^
>   File "/usr/lib/python3.14/json/__init__.py", line 352, in loads
>     return _default_decoder.decode(s)
>            ~~~~~~~~~~~~~~~~~~~~~~~^^^
>   File "/usr/lib/python3.14/json/decoder.py", line 345, in decode
>     obj, end = self.raw_decode(s, idx=_w(s, 0).end())
>                ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
>   File "/usr/lib/python3.14/json/decoder.py", line 361, in raw_decode
>     obj, end = self.scan_once(s, idx)
>                ~~~~~~~~~~~~~~^^^^^^^^
> json.decoder.JSONDecodeError: Unterminated string starting at: line 1 column 2 (char 1)
> T-4620: spar:9ae839c770f4 PostToolUseValidate: json.decoder.JSONDecodeError: Unterminated string starting at: line 1 column 73 (char 72)
> 
> A hook crashed on mutant 29 of seed 1418114555. Replay it in a sandboxed temp home:
>   sampo spar --seed 1418114555 --replay 29
> 
> stderr tail:
> w.strip() else {}
>               ~~~~~~~~~~^^^^^
>   File "/usr/lib/python3.14/json/__init__.py", line 352, in loads
>     return _default_decoder.decode(s)
>            ~~~~~~~~~~~~~~~~~~~~~~~^^^
>   File "/usr/lib/python3.14/json/decoder.py", line 345, in decode
>     obj, end = self.raw_decode(s, idx=_w(s, 0).end())
>                ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
>   File "/usr/lib/python3.14/json/decoder.py", line 361, in raw_decode
>     obj, end = self.scan_once(s, idx)
>                ~~~~~~~~~~~~~~^^^^^^^^
> json.decoder.JSONDecodeError: Unterminated string starting at: line 1 column 73 (char 72)
> T-4623: spar:9b24963d0df3 PostToolUseFailure: json.decoder.JSONDecodeError: Unterminated string starting at: line 1 column 37 (char 36)
> 
> A hook crashed on mutant 36 of seed 1418114555. Replay it in a sandboxed temp home:
>   sampo spar --seed 1418114555 --replay 36
> 
> stderr tail:
> w.strip() else {}
>               ~~~~~~~~~~^^^^^
>   File "/usr/lib/python3.14/json/__init__.py", line 352, in loads
>     return _default_decoder.decode(s)
>            ~~~~~~~~~~~~~~~~~~~~~~~^^^
>   File "/usr/lib/python3.14/json/decoder.py", line 345, in decode
>     obj, end = self.raw_decode(s, idx=_w(s, 0).end())
>                ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
>   File "/usr/lib/python3.14/json/decoder.py", line 361, in raw_decode
>     obj, end = self.scan_once(s, idx)
>                ~~~~~~~~~~~~~~^^^^^^^^
> json.decoder.JSONDecodeError: Unterminated string starting at: line 1 column 37 (char 36)
> T-4884: spar:30184a656d29 PostModelSwitch: json.decoder.JSONDecodeError: Unterminated string starting at: line 1 column 24 (char 23)
> 
> A hook crashed on mutant 50 of seed 1161101248. Replay it in a sandboxed temp home:
>   sampo spar --seed 1161101248 --replay 50
> 
> stderr tail:
> w.strip() else {}
>               ~~~~~~~~~~^^^^^
>   File "/usr/lib/python3.14/json/__init__.py", line 352, in loads
>     return _default_decoder.decode(s)
>            ~~~~~~~~~~~~~~~~~~~~~~~^^^
>   File "/usr/lib/python3.14/json/decoder.py", line 345, in decode
>     obj, end = self.raw_decode(s, idx=_w(s, 0).end())
>                ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
>   File "/usr/lib/python3.14/json/decoder.py", line 361, in raw_decode
>     obj, end = self.scan_once(s, idx)
>                ~~~~~~~~~~~~~~^^^^^^^^
> json.decoder.JSONDecodeError: Unterminated string starting at: line 1 column 24 (char 23)
> T-4970: spar:8f8aaad89c31 PreModelSwitch: json.decoder.JSONDecodeError: Unterminated string starting at: line 1 column 24 (char 23)
> 
> A hook crashed on mutant 57 of seed 100198209. Replay it in a sandboxed temp home:
>   sampo spar --seed 100198209 --replay 57
> 
> stderr tail:
> w.strip() else {}
>               ~~~~~~~~~~^^^^^
>   File "/usr/lib/python3.14/json/__init__.py", line 352, in loads
>     return _default_decoder.decode(s)
>            ~~~~~~~~~~~~~~~~~~~~~~~^^^
>   File "/usr/lib/python3.14/json/decoder.py", line 345, in decode
>     obj, end = self.raw_decode(s, idx=_w(s, 0).end())
>                ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
>   File "/usr/lib/python3.14/json/decoder.py", line 361, in raw_decode
>     obj, end = self.scan_once(s, idx)
>                ~~~~~~~~~~~~~~^^^^^^^^
> json.decoder.JSONDecodeError: Unterminated string starting at: line 1 column 24 (char 23)
> T-4973: spar:a873e59f5274 Stop: json.decoder.JSONDecodeError: Unterminated string starting at: line 1 column 2 (char 1)
> 
> A hook crashed on mutant 64 of seed 100198209. Replay it in a sandboxed temp home:
>   sampo spar --seed 100198209 --replay 64
> 
> stderr tail:
> raw.strip() else {}
>               ~~~~~~~~~~^^^^^
>   File "/usr/lib/python3.14/json/__init__.py", line 352, in loads
>     return _default_decoder.decode(s)
>            ~~~~~~~~~~~~~~~~~~~~~~~^^^
>   File "/usr/lib/python3.14/json/decoder.py", line 345, in decode
>     obj, end = self.raw_decode(s, idx=_w(s, 0).end())
>                ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
>   File "/usr/lib/python3.14/json/decoder.py", line 361, in raw_decode
>     obj, end = self.scan_once(s, idx)
>                ~~~~~~~~~~~~~~^^^^^^^^
> json.decoder.JSONDecodeError: Unterminated string starting at: line 1 column 2 (char 1)
## Interpretation
Reading 1: do T-4211, T-4214, T-4550, T-4620, T-4623, T-4884, T-4970, T-4973 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6726. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-4211: Spar:b48646687e00 SessionStart: json.decoder.JSONDecodeError: Unterminated string… works — verify with `python3 plugin/tests/run.py test_hooks -k T4211`
- [ ] T-4214: Spar:7f5bea1947f6 UserPromptSubmit: json.decoder.JSONDecodeError: Unterminated string… works — verify with `python3 plugin/tests/run.py test_hooks -k T4214`
- [ ] T-4550: Spar:2fd28618b617 PostToolUse: json.decoder.JSONDecodeError: Unterminated string… works — verify with `python3 plugin/tests/run.py test_hooks -k T4550`
- [ ] T-4620: Spar:9ae839c770f4 PostToolUseValidate: json.decoder.JSONDecodeError: Unterminated string… works — verify with `python3 plugin/tests/run.py test_hooks -k T4620`
- [ ] T-4623: Spar:9b24963d0df3 PostToolUseFailure: json.decoder.JSONDecodeError: Unterminated string… works — verify with `python3 plugin/tests/run.py test_hooks -k T4623`
- [ ] T-4884: Spar:30184a656d29 PostModelSwitch: json.decoder.JSONDecodeError: Unterminated string… works — verify with `python3 plugin/tests/run.py test_hooks -k T4884`
- [ ] T-4970: Spar:8f8aaad89c31 PreModelSwitch: json.decoder.JSONDecodeError: Unterminated string… works — verify with `python3 plugin/tests/run.py test_hooks -k T4970`
- [ ] T-4973: Spar:a873e59f5274 Stop: json.decoder.JSONDecodeError: Unterminated string starting at:… works — verify with `python3 plugin/tests/run.py test_hooks -k T4973`
## Non-goals
## Approach (options → choice → why)
1) use what exists: fix the decode once in the shared hooks._run path in plugin/lib/sampo/hooks.py, so all eight hooks get the fix; likely outcome: the eight unterminated-string crashes stop and the replays pass. 2) do less: wrap only the json.loads call in try/except and return {}; fails if: malformed stdin is silently treated as an empty payload, which hides the real input bug. 3) fix the writer: make the sampo spar mutants send well-formed stdin; fails if: the mutants are meant to send malformed input, so the reader is the real defect. Choice 1 (60%): one shared decode path covers all eight hooks, though the exact malformed input is unconfirmed until the replay runs.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-4211: Spar:b48646687e00 SessionStart: json.decoder.JSONDecodeError: Unterminated string…  <- CURRENT
2. [ ] T-4214: Spar:7f5bea1947f6 UserPromptSubmit: json.decoder.JSONDecodeError: Unterminated string…
3. [ ] T-4550: Spar:2fd28618b617 PostToolUse: json.decoder.JSONDecodeError: Unterminated string…
4. [ ] T-4620: Spar:9ae839c770f4 PostToolUseValidate: json.decoder.JSONDecodeError: Unterminated string…
5. [ ] T-4623: Spar:9b24963d0df3 PostToolUseFailure: json.decoder.JSONDecodeError: Unterminated string…
6. [ ] T-4884: Spar:30184a656d29 PostModelSwitch: json.decoder.JSONDecodeError: Unterminated string…
7. [ ] T-4970: Spar:8f8aaad89c31 PreModelSwitch: json.decoder.JSONDecodeError: Unterminated string…
8. [ ] T-4973: Spar:a873e59f5274 Stop: json.decoder.JSONDecodeError: Unterminated string starting at:…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:50:45Z created
- 2026-11-27T14:08:34Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T14:08:53Z planning pass: scope plugin/lib/sampo/hooks.py, plugin/lib/sampo/session.py
- 2026-12-02T16:30:24Z planning pass: wrote dissent from one model call
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Hooks in `plugin/lib/sampo/hooks.py` (and `plugin/hooks/`) parse stdin with `json.loads(raw) if raw.strip() else {}` and crash on truncated or malformed payloads. The spar fuzzer mutates the payloads, so the fix is to make every hook entry point tolerate invalid JSON: fail open, emit a diagnostic, …
- The bug is in the fuzzer, not the hooks. `sampo spar` may produce mutants that are invalid JSON at the transport level (truncated mid-string, e.g. char 15, 23, 1, 72, 36), which a real Claude Code host would never send. The fix would be to constrain the mutator to emit well-formed JSON, or to count…
- Both: hooks must be robust, and spar's crash classifier must separate "uncaught traceback" from "clean rejection". The T-ticket filer in `.sampo/tasks/` currently files a task for any non-zero exit with a traceback, which is why there are many near-duplicate tickets.
- The tickets are duplicates of one root cause and should be deduplicated or closed after a single fix. This is a triage reading, with no code change beyond the grouping key.
Approaches:
- Add one shared helper, e.g. `read_payload()` in `plugin/lib/sampo/hooks.py` or `core.py`, that reads stdin, catches `json.JSONDecodeError`, and returns `{}` plus a stderr warning (or a structured `{"decision": ...}` per hook contract). Replace every inline `json.loads(raw) if raw.strip() else {}` w…
- Fix at the dispatcher: wrap handler invocation in `hooks.py` so that no handler ever sees unparsed input. This is a single choke point, but it won't cover hooks in `plugin/hooks/*` that are standalone scripts and run without the dispatcher.
- Replay first to pin down the contract: run `sampo spar --seed 616088332 --replay 1` (and 8, 22, 29, 36) to see what the mutator emits, and check whether any hook currently has a deliberate fail-closed policy (e.g. `fmguard.py` blocking on unreadable input). Then pick fail-open or fail-closed per ev…
- Change the spar triage side: normalize the traceback signature (exception type, with the char offset stripped) so the tickets collapse into one, and add a regression seed list to `plugin/tests/` replaying the five seeds.
Failure modes:
- Failing open in a guard hook (`fmguard.py`, PreToolUse-style policy) silently disables the guard on a corrupted payload. That is a security regression, so such hooks need to fail closed (deny) while observational hooks fail open.
- A fix in `hooks.py` leaves the standalone scripts in `plugin/hooks/` and the Rust `sampo-fast` fast path (`plugin/native/crates/sampo-fast/src/main.rs`) with their own parsers. The Python path passes replay while the native path still crashes or diverges, and `plugin/tests/bench_hooks.py` may not c…
- The replays only cover the five listed seeds. The ticket list is truncated (T-4623 is cut off), so more crash sites likely exist. Other mutation classes, such as valid JSON of the wrong type (a list or a string where a dict is expected), will then crash at the next `.get()` call after the parse is …
- Swallowing the error changes the output contract. Hooks that must print JSON on stdout (e.g. SessionStart context injection) may emit empty or non-JSON output on the fallback path, which the host then rejects, so the crash moves from the hook to the host. The `plugin/tests/e2e/roundtrip.py` gate sh…
## Dissent
- [x] rival reading: Hooks in `plugin/lib/sampo/hooks.py` (and `plugin/hooks/`) parse stdin with `json.loads(raw) if raw.strip() else {}` and crash on truncated or malformed payloads. The spar fuzzer mutates the payloads, so the fix is to make every hook entry point tolerate invalid JSON: fail open, emit a diagnostic, … — answered: adopted: a shared read_payload helper returns {} with a stderr diagnostic on invalid JSON. Guard hooks such as fmguard stay fail-closed, so malformed input never turns a block into a pass.
- [x] rival reading: The bug is in the fuzzer, not the hooks. `sampo spar` may produce mutants that are invalid JSON at the transport level (truncated mid-string, e.g. char 15, 23, 1, 72, 36), which a real Claude Code host would never send. The fix would be to constrain the mutator to emit well-formed JSON, or to count… — answered: rejected: the hooks crash on truncated payloads, and a host can send those too. Constraining the fuzzer may still help, but it cannot be the only fix for a hook traceback.
- [x] rival reading: Both: hooks must be robust, and spar's crash classifier must separate "uncaught traceback" from "clean rejection". The T-ticket filer in `.sampo/tasks/` currently files a task for any non-zero exit with a traceback, which is why there are many near-duplicate tickets. — answered: adopted: hooks must tolerate bad input, and spar's classifier must separate an uncaught traceback from a clean rejection, so the tickets stop duplicating.
- [x] rival reading: The tickets are duplicates of one root cause and should be deduplicated or closed after a single fix. This is a triage reading, with no code change beyond the grouping key. — answered: rejected: grouping the tickets does not stop the crash in eight hooks. Duplicates are closed only after the shared fix runs green on the replays.
- [x] rival approach: Add one shared helper, e.g. `read_payload()` in `plugin/lib/sampo/hooks.py` or `core.py`, that reads stdin, catches `json.JSONDecodeError`, and returns `{}` plus a stderr warning (or a structured `{"decision": ...}` per hook contract). Replace every inline `json.loads(raw) if raw.strip() else {}` w… — answered: adopted: add one shared read_payload in hooks.py or core.py that catches json.JSONDecodeError and replaces each inline json.loads call.
- [x] rival approach: Fix at the dispatcher: wrap handler invocation in `hooks.py` so that no handler ever sees unparsed input. This is a single choke point, but it won't cover hooks in `plugin/hooks/*` that are standalone scripts and run without the dispatcher. — answered: rejected: wrapping the dispatcher misses the standalone scripts under plugin/hooks/, which run without it, as the rival itself notes.
- [x] rival approach: Replay first to pin down the contract: run `sampo spar --seed 616088332 --replay 1` (and 8, 22, 29, 36) to see what the mutator emits, and check whether any hook currently has a deliberate fail-closed policy (e.g. `fmguard.py` blocking on unreadable input). Then pick fail-open or fail-closed per ev… — answered: adopted: replay the seeds first (616088332 mutants 1, 8 and 22, plus the others) to pin what the mutator emits, and check fail-closed policy in fmguard before choosing the fallback.
- [x] rival approach: Change the spar triage side: normalize the traceback signature (exception type, with the char offset stripped) so the tickets collapse into one, and add a regression seed list to `plugin/tests/` replaying the five seeds. — answered: adopted: add the five seeds as regression cases under plugin/tests/. Normalising the traceback signature in spar triage is a separate follow-up.
