**Verdict: changes needed.** The fixes are small, but several cached collectors miss an input, and some now run on a longer TTL than before.

## lens: edge (staleness, per collector)
- MEDIUM — live.py:215-231 (`_live_keyed`) — The TTL shortcut `t - hit[3] < LIVE_S` runs before any sig check. Brief-driven lane fields (step, stage, waiting, since) lag up to 10 s, where before they lagged about 1.5 s. They also disagree with focus and queue in the same snapshot, and the 2 s hot-file guard in `_brief_sig` is bypassed. — Check the shared `_brief_sig` first, and use the TTL only when the sig is None or unchanged. — high
- MEDIUM — live.py:192-212 (`_live_sig`) — `bus._leases()` reads leases.json, and `part_lanes` (board.py:62-98) shows its "files" and "hot" fields. leases.json is not in the sig, so those fields lag up to FULL_S (30 s) instead of about 1.5 s. Worktree dirtiness has the same gap. — Stat leases.json in `_live_sig`. — high
- MEDIUM — board.py:323-337 (`collect`) — Parts outside `SLOW` (cpu, loop) now cache for `LIVE_S` (10 s). They were uncached before. The docstring "as the board always did" is false. `part_loop` is brief-derived. — Key `part_loop` with `live._keyed` on the brief sig, and run `part_cpu` uncached since `cpu_tick` is already paced by TICK_S. — high
- MEDIUM — live.py:613-645 (`stats`, `_moon_sig`) — The sig stats only candidates and the funnel file. `smallcards.coverage()` (cards store, grid fill) is also read and is not in the sig. `moonscale.pace()` also depends on `now`, so `per_hour` and the finish dates drift with no file change. With a 600 s ceiling this can be 10 min stale, against 30 s before. — Add the cards store files to `_moon_sig`, or cut `STATS_MAX_S` to `SLOW_S`. — medium; the cards-store read is confirmed, the grid's source files were not traced.
- LOW — live.py:133-145 (`_brief_sig`) — The autonomy trigger goes through `_ttl` (10 s). PANIC, risk.slowed and outcomes.misses changes therefore lag up to 10 s. The collectors themselves recompute fresh values when they do run. — Accept, or stat the PANIC file. — medium.

## lens: adversary
- LOW — board.py:34-38 (`_t`) — The pre-slice `[:n+512]` is safe for any token that starts in the first n characters and is under about 512 characters. Text past the window is dropped by `c.fit(n)`. A secret over 512 characters, or a pattern that needs trailing context, could leave a prefix. — No change needed beyond a comment. — medium.
- ok — plugin/tests/test_board.py:150-155: `token = "[REDACTED]" + "A" * 36` is a synthetic fixture, not a real credential. The diff showed it as "[REDACTED]" only because the tooling scrubbed it.

## lens: operator
- LOW — live.py: `_KEYED` is never evicted and holds Brief stubs per project. During the 2 s hot window every `_briefs()` call runs `load_briefs`, about 5-6 per snapshot against 1 before. — Evict by project, and share one load per snapshot inside `_sig_scope`. — medium.
- ok — plugin/web/live/live.js: only a hidden tab changes. The stream pace is 30 s (`?hidden=1`), the machine poll is 60 s, and the page reconnects at once on visibilitychange. A visible tab shows the same data, apart from a possible brief "reconnecting" flash.

## lens: maintainer
- LOW — plugin/tests/test_live_page.py — The hidden-stream test is a source-string match, so it passes even if the behaviour breaks. — Test the `hidden=1` handler pace directly. — medium.

## lens: intent / adversary
No further findings.

## Acceptance criteria
- Idle CPU under 0.02 cores: not verifiable from the code. I did not run the plugin/tests/idle_cpu.py measurement, and I did not read diff lines 392-587 of the idle_cpu and live_profile changes.
- Rebuild only what changed: partly met. The input gaps above are the exceptions.
- Slower stream when hidden: met (live.js and the live.py handler).
- Never stale because of a missing key: not met. See the four MEDIUM findings.

## Implicit decisions
- `LIVE_S` is 10 s and `FULL_S` is 30 s as ceilings.
- `BRIEF_HOT_S` is 2 s.
- `STATS_MAX_S` is 600 s.
- The hidden stream pace is 30 s and the hidden machine poll is 60 s.
- `_t` reads 512 extra characters before redacting.
- Cache entries are never evicted.

## Not checked
- Measured CPU.
- Diff lines 392-587 (idle_cpu.py and live_profile.py).
- The test runs.
- The contents of `smallcards._grid`.

**Noticed:** the board.collect docstring "as the board always did" is false. The `_KEYED` cache has no eviction. The hidden-stream test is string-match only.
