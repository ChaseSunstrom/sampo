**Verdict: approve with nits.** I read the code at 5700ba474 and ran nothing.

## Per-finding verdicts
- HIGH sensitive-project hole: **fixed.** `collect` (wardhead.py:272-290) now calls `eligible()` on every path. A project that is sensitive, opted out of the lake or has unreadable meta is dropped even when events are passed in. `run` (:814-818) passes `real=`, which also drops projects the machine doesn't list. The new test at test_ward_head.py:485 goes through `w.cmd` with `eligible` mocked and checks the embedder input, the export and the weights.
- MEDIUM per-call cost: **mostly fixed.** Weights are cached by (mtime_ns, size, inode) (:455-477). `write_atomic` changes the inode, so a rewrite invalidates the cache. A breaker stamp pauses scoring after a failed or slow embed (:484-500, :547). In shadow-only mode every Bash call still does a warm embed until the breaker trips. That is opt-in and deliberate, so LOW.
- MEDIUM redaction skew: **fixed.** `infer_text` (:81-84) mirrors `_clean`'s redact then `redact_local`. The hook (:549) and the attack head (:855) both use it.
- MEDIUM headless: **fixed.** `tighten` returns None on `hooks._headless()` (:544), which covers `sdk-cli` and `FOREMAN_DRIVE_TASK`. There is a test at line 611.
- LOW capture: **fixed.** `cwd=p.root` is passed (:856). Non-zero exit or no id gives None (:666). `capture_failed` is counted (:710). `_printable` strips control characters (:87-92).
- LOW weights before decide: **fixed** (:871-873), with a crash test.
- LOW CHANGELOG: **fixed.** It now mentions ward 39 times.

## Your two questions
- **Can the breaker or the cache relax anything? No.** `tighten` is only called when the rules returned no decision. A pause, a cache miss or a missing weights file all return None, which leaves the rules' allow. A block or ask never reaches the head. Cached weights are never edited in place. Whether the head is live is read from `models.live` on every call, not from the cache.
- **Can a stale stamp stay set forever? No.** `_paused` (:493) pauses only while `now-300 < then <= now+300`. A past stamp expires after 300 s. A future stamp within the window lasts at most about 600 s. One more than 300 s ahead, a non-number or an unreadable file is ignored. Nothing deletes the stamp, but time alone clears it.

## Findings
## lens: operator
- LOW — wardhead.py:53-54 — `EMBED_SLOW` is 0.6 s and `BREAKER_SECS` is 300 s, and `models.embed` sets no keep_alive. Ollama's default idle eviction is 5 minutes. If the model has been evicted when the pause ends, the retry is cold, slow and re-trips, so the head could stay paused. Safe but degraded, and not verified against a live Ollama. Under load (about 100 agents) one slow embed also pauses every session, since the stamp is per project. Fix: make the pause shorter than keep_alive, or count only failures and timeouts, not slow successes. Confidence low to medium.

## lens: edge
- LOW — wardhead.py:692 — `infer_text` is called outside the attack loop's try. An unreadable private-terms list raises `PrivateTermsUnreadable` and aborts the whole attack run. That fails closed, which is acceptable. In `tighten` the same raise is logged as an error on every Bash call. Confidence medium.

## Lens results
- **intent:** ok. The head only raises an allow to an ask, defaults to off, and is bounded by the 1.5 s join.
- **adversary:** ok. The sensitive exclusion now holds on every path, and no relaxation path exists.
- **edge:** ok with nits (the private-terms raise above).
- **operator:** ok with nits (the keep_alive and breaker interplay, and the shadow-mode per-call embed).
- **maintainer:** ok. The `run`/`cmd` sensitive path, headless, breaker, stamp and capture are all tested.

**Not checked:** the test suite, a live Ollama run, and the real keep_alive behaviour.

**Noticed:** the breaker stamp is shared per project across all sessions, so one slow embed silences the head for every parallel session. That may deserve its own task if the head goes live.
