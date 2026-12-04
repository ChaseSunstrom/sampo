**Verdict: return to builder.**

I did not run anything. Diff lines 466-966 (the rest of the `risk.py` hunks, `test_risk.py` and the docs/CHANGELOG hunks) were not read in full.

## lens: adversarial review of the risk-budget change

- **blocker** — `risk.py:352-369` (`pick`) — Excusal rests on the same first word and 45% text similarity, and ignores the recorded `rule` and `detail`. It cannot tell a rewrite from an unrelated call.
  - The old code (diff line 297) forgave only `rm-outside`, `git-destructive` and `pipe-shell`. The new `EXCUSABLE` adds `system`, `credentials` and `confine`.
  - Trigger: `cd ~/proj && cat ~/.ssh/id_ed25519` is blocked (credentials, budget 1). `cd ~/proj && ls` then passes. The first word is `cd` and the shared prefix gives a ratio of about 0.67, so the block is forgiven (budget 0).
  - `rm -rf /outside/x` followed by `rm -rf ./tmp/x` (ratio about 0.65) is forgiven the same way. So is a respelled variant that slips past the guard (`rm -r -f`), because `cosmetic_key` only strips wrappers, whitespace, quotes and `;`.
  - Fix: strip leading `cd X &&` and `VAR=` words before comparing. Require that the passing call no longer names the block's `detail` target. Use a stricter threshold on the blocked segment. Make `credentials` and `system` non-excusable, or require the same `rule` to be gone.
- **blocker** — `risk.py:306` — `FORGIVE_DAY` goes from 3 to 12 per session, and `CAP` is 6.
  - A session that alternates a block with a similar pass can take 12 free blocks plus 6 before any step-down. Before this change it could take 3 free.
  - N sessions multiply that by N. The code comment says subagents share the parent's session id, which I could not verify.
  - Fix: cap excusals per project per day, at most half of `CAP`.
- **should-fix** — `hooks.py:2756` — `forgive` runs before the later deny paths: user rules (~2769), `_second_refusal`, `bus.conflict`, `_ask_prompt`, `_taint_check`, `_rm_var`, `_self_match` and `_stdin_hang` (~2817).
  - Trigger: `rm -rf ~/a` is blocked, then `rm -rf ./a $UNSET` is denied by `_rm_var`. The first block is already forgiven, though the second call never ran.
  - Replay credits only executed `tool` events, so live and replay disagree.
  - Fix: forgive after the final allow, or on the PostToolUse event.
- **should-fix** — `risk.py:378-401` (`announce`) and `selfcheck.py:483-503` — `announce` calls `notify` synchronously from `note_block`, which runs inside the PreToolUse refusal path. `notify-send` has a 10 s timeout and the user's notify command has 30 s.
  - The day marker is written before the notify. A hook killed mid-notify leaves the day marked as told but never told.
  - Fix: spawn it detached, or tell the user from the SessionStart or Stop hook, and write the marker after the notify starts.
- **should-fix** — `risk.py:390-407` and `411-451` — `note_block` and `forgive` read, modify and write `risk_pending.json` with no lock.
  - Parallel subagents sharing a session id can resurrect an already-forgiven entry, or lose the `forgiven` counter. The result is a double excusal and an undercounted daily cap.
  - Fix: take a lock, or use one append-only log.
- **should-fix** — Blocks already logged are not retroactively excused. Kith's 10 blocks on 2026-11-15 still count, because only new `guard_forgiven` events subtract. It stays stepped down until 00:00 UTC, while replay reports those days as "no longer stepping down". Either say so in the output or reset the day.
- **nit** — `risk.py:411-416` — `forgive` does not do "one stat" per call. After the first block ever, `risk_pending.json` exists, so every allowed call loads the JSON.
  - `SequenceMatcher(autojunk=False)` on 400-character strings is O(n²), up to 4 times per call, and the hook budget is 150 ms. Pre-filter with `real_quick_ratio()` and `quick_ratio()`.
  - `import difflib` runs inside the hot path.
- **nit** — `risk_pending.json` stores up to 4 raw, unredacted commands per session for 10 minutes.
- **nit** — `windowed=True` in replay skips the program check for stored commands of 150+ characters and credits the excuse to the day of the passing call. "Days no longer stepping down" can be overstated.
- **nit** — Tests are missing for an unrelated allowed command with a shared prefix, for forgive-then-later-deny, and for concurrency.
- **nit** — `_cargo_assigned` is sound for symlinks, `..`, sibling or prefix names, a command-set `CARGO_TARGET_DIR` and non-cargo writers. A residual lead I did not verify: a rustc-built artifact planted in the target folder that a later cargo run trusts.

## Acceptance criteria

- **Excusal of a rewritten, passed block:** met in shape, but too loose to be safe (blockers 1 and 2).
- **Step-down notice once a day, carrying the held count:** met, but the notify is synchronous (should-fix above).
- **Cargo target exempt from `state-direct`:** met. The path must be absolute, without `..`, and under the realpath of the folder Sampo assigned.
- **`ward mine -p` limited to one project:** met. A test covers it.
- **Replay lists changed days:** met, with the caveats above.
- **Agent cannot move the brake:** met. `risk set` and `risk off` stay user-only, and `replay` only reads.
- **Tests:** `python3 plugin/tests/run.py test_risk_collisions` exists, but I did not run it.

## Implicit decisions

- Similarity is 0.45 over the first 400 characters, with the first word as the program.
- Pending entries are kept per session id, 4 at a time, for 600 s.
- `self-authorize` is the only category never excused.
- Excusal is credited at hook time live, and to the passing call's day in replay.

## Not checked

- Diff lines 466-966, the `test_guard_mine.py` helpers, and the internals of `core.needs_approval` and `core.project_autonomy`.
- No tests or timings were run.
- Whether subagents share the parent's session id.

**Noticed:**
- `announce` is a side effect inside the read function `core.state_dict`, so reading state can send a notification.
- `_pending`'s "one stat" docstring is wrong.
- Replay's `windowed` mode is looser than live and deserves its own test.
