All four findings are fixed. I read the worktree files at the fix commit directly, because I have no git or shell here. I did not run `git diff be7162c47 f2566c850` or the tests.

**Per finding**
1. Replay and copy (MEDIUM): fixed. `_prompt_body` now signs the project (`core.py:3023-3026`). `genuine_prompts` skips a line whose project is not `p.slug` and keeps the first line for each MAC (`core.py:3044-3052`). The new tests cover an exact copy in the same ledger (`test_core.py:385`) and a line copied into another project's ledger (`test_core.py:394`).
2. Fragile structural regex test (LOW): fixed. It is replaced by `test_core.py:374`, which writes a prompt through plain `log_event` with the kind built at run time, with another task, with a copied MAC, and with a copy of the genuine data at a new time. None of these come back as genuine.
3. Key read under the ledger lock (LOW): fixed. `prompt_sealer` reads the key before `log_event` locks (`core.py:3013-3020`), so only the HMAC runs under the lock. `test_core.py:406` spies on `_secret` to guard this.
4. Silent unusable key (LOW): fixed. The hook calls `log_error("UserPromptSubmit", why)` when the sealer returns a reason (`hooks.py:2128-2130`). `log_error` dedupes identical lines within a minute. The `FOREMAN_NO_PROMPT_MAC` test switch returns an empty reason, so it stays quiet. `test_hooks.py:200` asserts the `hooks.log` line.

**What the fix broke:** nothing found. There are no remaining references to the old `prompt_seal` name. The `log_event` seal block has the same `try/except`. Adding the project to the MAC is safe because no prompt had been signed yet.

**One new nit**
- LOW — `plugin/tests/test_core.py:340-344` — The three raw-appended lines have no `project` field. The new project check excludes them before the MAC comparison runs, so the "wrong MAC" and "non-string MAC" cases (`"0"*64`, `7`) no longer exercise the comparison. The edited-field and other-key tests still cover the comparison, so nothing is unprotected. Fix: add `"project": p.slug` to those three dicts.

**Lens lines**
- **intent:** ok. A hand-appended or copied line is now left out, which meets AC2 as written.
- **adversary:** ok. An exact copy, a copy into another project's ledger, and edited text, session, project or time are all rejected. An unmarked kind built at run time, or one reusing a genuine MAC, does not verify.
- **edge:** ok. `p.slug` is stable for lanes and a one-second timestamp collision collapses to one entry. A raising or `None` key leaves the event unmarked and the prompt goes through.
- **operator:** ok. The lock hold is now just the HMAC. An unusable key shows in `hooks.log` at most once a minute. Cost of the per-prompt `selfgate` import is still unmeasured (a `bench_hooks` before/after would settle it).
- **maintainer:** approve with the one nit above. The behavioural tests replace the regex test.

**Verdict:** approve with nits.

**Noticed:** T-4845 should read `genuine_prompts` only for any authorization decision. `away.py:20-24`, `selfaware.py:113` and `steer.py:297` read raw prompts, which is fine for statistics but not for trust.
