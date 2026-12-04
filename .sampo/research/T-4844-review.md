**Verdict:** changes needed. One MEDIUM finding, confirmed by reading the code. Nothing was run.

## lens: intent
- MEDIUM — `plugin/lib/sampo/core.py:3041-3050` (new `genuine_prompts`; the same code is at `core.py:3024-3046` in the worktree) — A verbatim copy of a genuine prompt line is a hand-appended line, but it verifies.
  - Nothing dedupes by MAC, and `_prompt_body` (`core.py:26` in the diff) signs only text, session and ts, not the project.
  - Scenario: an agent copies a genuine line, e.g. `{"ts":"…","session_id":"s","event":"prompt","data":{"text":"yes, push","mac":"<64 hex>"}}`, from `ledger.jsonl` and appends it unchanged. `genuine_prompts` returns it twice. The same copy placed in another project's ledger also verifies, since `project` is unsigned.
  - AC2 says a hand-appended line is left out. The tests cover edited fields (`test_core.py:151-162`) but never an exact copy.
  - Judgment on (a): fix it here, not in T-4845. It is about three lines, and T-4845 would otherwise build on a verifier that already misses AC2. Do it before any prompt is signed in the wild.
  - Fix: add `"project": rec.get("project")` to `_prompt_body`. In `genuine_prompts`, keep a `seen` set of MACs and skip repeats, first occurrence wins. Add a test that appends an exact copy and expects one result.
  - Reproducer: sign a prompt with `_signed_prompt`, append `ledger.jsonl`'s last line again, and `genuine_prompts(p)` returns two.
  - `mode` and `task` are also unsigned. Neither matters yet; keep them out of any T-4845 trust decision.

## lens: adversary
- Same finding as above: replay and cross-project copy.
- No other bypass found. An unmarked or wrong-type MAC is dropped. `compare_digest` is guarded for non-ASCII input. An unusable key gives `[]`, so it fails closed. `log_event` seals over the ts the line lands with, after `cap_payload`. The `FOREMAN_NO_PROMPT_MAC` switch can only make events less trusted.

## lens: edge
- ok. The seal sees the final redacted and capped text, and a raising key leaves the event unmarked.
- Ts resolution is one second, so two identical prompts in one session within a second share a MAC. The dedupe fix would collapse them, which does no harm.

## lens: operator
- ok on correctness. In-process tests use the test's own key through the `_keyfile` patch at `helpers.py:402`, and hook subprocesses set `FOREMAN_NO_PROMPT_MAC`.
- Judgment on (b): accept. The diff does not touch `bench_hooks.py` or `test_bench_hooks.py`. The bench runs the real hook against the account key, which is the real path to measure. Setting the switch there would hide the seal's cost.

## lens: maintainer
- LOW — `plugin/tests/test_core.py:191` — The structural test `log_event\([^()]*?["']prompt["']` misses a call with parentheses before `"prompt"`, such as `log_event(p, f(x), "prompt")`. It also misses a kind passed as a variable. The real guarantee is the MAC, which `test_core.py:142` already tests. Fix: either drop the regex test or add a behavioural test that writes a prompt through a verb and checks it is not genuine.
- LOW — `plugin/lib/sampo/core.py:3073-3079` (the `if seal:` block inside the flock) — `prompt_seal` imports `selfgate` (platform, shutil, tempfile) and opens or creates the key file while holding the exclusive ledger lock, on every prompt. Fix: read the key before taking the lock, and have the seal only compute the HMAC under it.
- LOW — `core.py:20-21` — An unusable key fails silently. The hook records the event unmarked and logs nothing, so T-4845's gate would refuse with no reason. Fix: call `log_error` once, or add a doctor line.

## Acceptance criteria
- AC1 (MAC over text, session and time; unusable key records the event unmarked): met. The `PromptMac` tests at `test_hooks.py:217-262` cover it. Not run.
- AC2 (`genuine_prompts` yields only verified events): partly met. Edited, unmarked and wrong-key lines are left out, but a verbatim copy is kept (the MEDIUM finding). "No verb can write a prompt" holds, since an unmarked kind never verifies.

## Implicit decisions
- The MAC is sha256 HMAC over canonical JSON of `{text, session, ts}`, reusing `selfgate._mac`.
- The key is created if missing, with no diagnostic.
- Verified events come back oldest first.

## Not checked
- Cost of the hook's new `selfgate` import (`bench_hooks` before and after).
- `fm tidy`'s monthly roll, to confirm it leaves lines byte-identical so MACs survive archiving.
- The full test run.

**Noticed:**
- T-4845 should read `genuine_prompts` only, never raw `ledger_events(["prompt"])`; `away.py:20-24`, `selfaware.py:113` and `steer.py:297` read raw prompts, which is fine for stats but not for authorization.
