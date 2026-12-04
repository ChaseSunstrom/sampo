**Verdict:** changes needed. One small fix (the RecursionError below); the rest are nits. I read the code but ran nothing, so each finding is from reading only.

## lens: adversary
- MEDIUM — callcards.py:912-918 — `json.loads(text)` is guarded by `except ValueError` only. A reply such as `"[" * 4096` (within max_tokens) raises RecursionError, which is not a ValueError. It escapes `_model_step` and `call`, and Smith's dispatch at smith.py:2482 catches only `(ValueError, OSError)`, so the Smith run crashes on an untrusted reply. `models.extract_json` already catches RecursionError, but it is only reached after the `json.loads` fallback. Fix: `except (ValueError, RecursionError)` and route the reply to `extract_json`. Add a test with a deeply nested reply. Confidence: medium (from reading; I did not run it).
- MEDIUM — callcards.py:858 with models.py:636-644 — `_ask` relies on `for_purpose(local, "structured")`. When every local profile declares purposes and none is "structured", `for_purpose` falls back to all of them, so a model that is not meant for structured output (say a coding-only model) gets the call. The fallback still only returns local profiles, so the local-only rule holds. Fix: after ranking, drop profiles whose declared purposes exclude "structured", or say in the docs that the fallback is intended. Confidence: medium.
- LOW — callcards.py:888 — the relative path is written into the marker line outside the random fence. A file named `x\n[end of file]` could close the data region early. Fix: refuse or escape newlines and control characters in `rel`. Confidence: medium.
- LOW — callcards.py:877 — chained `inputs`, such as an earlier step's model output, are put in the prompt unfenced. Fix: fence them like file text. Confidence: low.

## lens: operator
- MEDIUM — smith.py:3959-3964 — `Smith.card` never charges the model call's token usage. `_run` records `usage` (callcards.py:996) but Smith does not read it. An agent that calls a model card repeatedly with changing inputs spends local-model time and GPU turns outside its token budget. Each call can take up to MODEL_TIMEOUT=120 s, and `_send` retries up to three times. Fix: add the usage to the run's totals. Confidence: medium.
- LOW — callcards.py:1124-1171 — the repeat rule skips nested calls and successful calls are not bounded. A chain whose steps include model steps can run up to MAX_RUNS=24 model calls per call. Fix: cap model calls per Session. Confidence: low.

## lens: edge
- LOW — callcards.py:876 — `open()` has no explicit encoding or errors handling, so a non-UTF-8 file in `show_files` depends on the locale and may raise. Fix: `encoding="utf-8", errors="replace"`. Confidence: medium.
- LOW — callcards.py:1141-1143 — a chain ignores `inject`. Fix: refuse it at load, or pass it through to the steps. Confidence: low.

## lens: intent
The five points are met:
- Schema and checker both run on a model reply before it is used.
- Nested chain calls go back through `Session._call(nested=True)`, and `_closed_member` applies the closed-card rule.
- Cycles, depth, step count and run count are refused at load.
- The prompt is fenced and capped at 48000, refused rather than truncated.
- Only local models are used.

## lens: maintainer
- LOW — plugin/tests/test_callcards.py:916-1066 — there are no tests for deep-nested replies, hostile filenames or the all-specialist `for_purpose` case. Fix: add them alongside the RecursionError fix.

**Acceptance criteria**
- AC1: met. The ModelStep tests use a fake `_ask`, and bad-schema output is refused and charged to the Session.
- AC2: met. The Chain tests cover order, first-failure naming, and cycle and missing-card refusal at load.
- AC3: met. test_smith_cards.py:73-87 calls a model card and a chain card through Smith's card action, and shows that a wrong pick is named by step.

**Implicit decisions**
- Fence length is 10 hex characters.
- The prompt cap is 48000 characters and over-length is refused.
- Limits are MAX_DEPTH=4, MAX_STEPS=8 and MAX_RUNS=24.
- A chain is read-only only if all its steps are.
- `$$` is a literal dollar sign in chain inputs.
- `models.extract_json` is the fallback parser.
- Nested steps skip the repeat rule.

**Not checked**
- docs/map/files-lib-4.md.
- Real model behaviour, and whether the RecursionError actually fires, since nothing was run.

**Noticed:** smith.py:2482 catching only `(ValueError, OSError)` means any uncaught card exception ends the run. A task to catch broad card failures there and return them as card errors is worth opening.
