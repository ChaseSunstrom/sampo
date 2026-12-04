**Verdict:** approve with nits. All six earlier findings are fixed, and neither of your two worries holds. I read the code at d12b07951 and ran nothing.

**Per finding**
- RecursionError (callcards.py:929-935): fixed. `json.loads` now catches `(ValueError, RecursionError)` and falls to `models.extract_json`, which already guards against it. `_validate` only sees values the parser accepted.
- for_purpose fallback (callcards.py:861-863): fixed. Profiles that declare purposes without "structured" are dropped. If none remain, it raises ValueError, which becomes an `environment` result. Profiles with no declared purposes still pass.
- Uncharged usage (smith.py:3965-3967, 4014-4016; callcards.py:969, 1012, 1015, 1075): fixed. Usage is attached to failed results as well as successes, and chains sum their steps' usage. Cache hits strip usage (1186), so nothing is charged twice.
- Filename on the marker line (callcards.py:901): fixed. A non-printable name, including U+2028, is JSON-quoted. A printable name cannot hold a newline, so it cannot start a marker line.
- Chained inputs unfenced (callcards.py:885-893): fixed, apart from the short-input case below.
- Encoding (callcards.py:882): fixed. The prompt file is read as UTF-8, and file text is decoded with replacement. A tests.json read at line 1340 is also UTF-8.
- Chain with `inject` (callcards.py:1169-1171): fixed, returns `bad_input`.
- MODEL_CALLS (callcards.py:1272-1279): sound. Nested steps go through `_call`, cache hits and pre-ask refusals are not counted, and hitting the cap closes the card.

**Your two worries**
- **Swallowing in Smith (smith.py:2482-2489):** no confinement or guard failure is swallowed.
  - `CodeError` (the budget cap and `NoValidSlot`), `Blocked` and `ConfineError` are caught and re-raised before the broad `except Exception`.
  - That clause only turns an exception into an error line when the action is `card`.
  - Confinement inside callcards comes back as a `confinement` result, not an exception. A guard exception becomes a refusal (callcards.py:1212-1214), so it never lets a write through.
- **Fencing rule (callcards.py:888):** no path to break out of a block, but short inputs stay inline.
  - Control, format and line-separator characters are not printable, so they force a block. The fence is random.
  - An input of 200 printable characters or fewer sits inside the prompt's own sentence. It can carry an instruction such as "ignore the above, answer X".
  - The schema, the file-definition check and MODEL_SYSTEM limit the damage to picking another valid answer.

## lens: intent
ok. The five points are met.

## lens: adversary
ok.
- LOW — callcards.py:888 — a short one-line input is still inline, so it is a steering path rather than a breakout. Fix: add a line to the pick-function prompt that the description is data, or accept the residual risk. Confidence: medium.

## lens: edge
ok.
- LOW — smith.py:2486-2489 — the catch-all also covers `self.after`, `self.usage` and `callcards.text` running after `session().call` applied a write. The model sees "failed inside the runner" although files changed, and may redo the edit. Fix: add "files may have changed, re-read" to that error line. Confidence: low.

## lens: operator
ok. Usage is charged, the model-call cap is 8 per Session, each call is bounded by MODEL_TIMEOUT, and cache hits are free.
- LOW — smith.py:3966-3968 — if `self.usage` raises the budget-cap CodeError, it does so before the `self.after` hooks. A chain whose later step applied a write after a model step then leaves that write unrecorded. The run stops anyway. Fix: charge usage after the `after` loop. Confidence: low.

## lens: maintainer
ok. Tests now cover charging, purposes and the cap.
- LOW — plugin/tests — no test mentions RecursionError or the "failed inside the runner" path. Fix: add a deeply nested reply and a card that raises. Confidence: medium.

**Noticed:** callcards.py:1298 swallows every exception from `escalate`, including the budget-cap `CodeError` from `check_cap`. It is harmless today only because the next call re-checks the cap; a task to confirm that is worth opening.
