**Verdict:** changes needed. Two MEDIUM findings, no HIGH. Nothing was run; this is a read-only review of the diff.

## lens: intent
- MEDIUM — plugin/web/live/live.js:2303-2315 — T-3018 asks that a failure leave a trace, but only thrown errors reach `console.warn`. A non-OK answer (500, 503) becomes `null` with no log, so AC2 is only partly met. — Log `r.status` in the `.then` when `!r.ok`, and cover that path in test_live_page. — medium — siblings: live.js:1766-1768 (`/api/machine` uses `.catch(() => {})`)
- MEDIUM — plugin/lib/sampo/setup.py:40 and plugin/lib/sampo/bus.py:1171 — T-5543 asks for the current home to be named, but both hard-code `sampo`. Per the T-5060 rule (core.py:378-397), a real `~/.claude/foreman` directory makes the home `foreman`, so these point at a missing path. — Derive the name from `foreman_home()`. — medium, not run — siblings: none beyond the two T-5543 sites

## lens: adversary
- No findings. All 10 Destructive sink lines are unchanged context or test-only; none gained a new computed target in this diff.

## lens: edge
- No findings beyond the home-name case above (see intent).

## lens: operator
- No findings. `fm_links` is written at setup.py:380-381 in the `record_links` format (313-323), and `_our_links` (326-339) reads it back. The round-trip was not run.

## lens: maintainer
- LOW — plugin/tests/test_bus.py (`test_the_remote_fm_path_names_the_current_home`) — the test pins the literal `sampo` through its own helper, so it stays green if home resolution changes. — Assert against `core`'s resolved home. — low — siblings: none found

**Acceptance criteria**
- T-3015: met (live.py:1146-1149, 413 on overflow; test_live Static).
- T-3018: partly met (see the non-OK path above).
- T-4940: met (release.py:709-710, output-equivalent to base).
- T-4943: met on base (fmguard.py:3566); this branch adds only the test.
- T-4964: met by code; not run.
- T-5541: met by code; the CLI wiring is in place without a cli.py change.
- T-5543: partly met (hard-coded name, see above).
- T-5544: not verifiable without a run.

**Implicit decisions**
- Oversize static files return 413 with an error body.
- `STATE_MS` is 15 s (live.js:2293).
- Failures go to `console.warn`, not the UI or a server log.
- The name `sampo` is hard-coded in the CLAUDE.md pointer and `REMOTE_FM`.
- `fm_links` maps link to target.
- A marketplace link is removed on uninstall even with no manifest record.

**Not checked:** checklists past line 250; the tail of `examhard.py` `list_packs`/`cmd`; the uninstall test on base; no test run; no screenshots (no design lens).

**Noticed:**
- bus.py:1266 — `os.unlink` on `remote-<args.words[1]>.json` has no name check; validate it.
- live.py:78 — `_page` reads `index.html` with no size bound.
- examhard.py — a FIFO in `start/` raises a traceback (already in Past nits).
- cli.py:13711 — help text needs review.
