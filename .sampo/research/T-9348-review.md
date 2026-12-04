**Verdict:** approve with nits. No CRITICAL or HIGH findings. AC1 and AC2 were not run (no shell in this review); the code paths read as passing.

## intent: changes needed
- LOW — test_serve.py:976–978 — the 1 KB test passes vacuously: `holders_to_wait` returns 1 whenever T-0017 is never batched, so a stub `_batch` returning [] still passes — fix: assert T-0017 is batched at zero holders before the loop — high — siblings: none found
- LOW — serve.py:494–495 — "the same measure holds" for 64–256 KB is unmeasured (T-8225 covered only ≥256 KB files), so the 64 KB floor and the 8 cap are judgement — fix: measure 64–256 KB held and conflict counts, or label the tier as a guess — medium — siblings: none found
- LOW — serve.py:489–490; test_serve.py:987 — stale "at least SHARE_BYTES" text contradicts the 64 KB tier — fix: say "the smallest SHARE_TIERS size" — high — siblings: none found

## adversary: ok
Sinks cleared: serve.py:1817 and :1821 kill a real Popen, and killpg refuses non-int or pid ≤1, so Mock, None, 0, 1 and -1 do nothing. :2103 unlinks a fixed name under p.dir and catches OSError. :2679 is pre-existing and not in the diff (see Noticed). `_big_file` (serve.py:768–777) refuses glob characters, `..`, absolute paths and NUL, and returns 0 (exclusive) on any stat error.

## edge: changes needed
- LOW — serve.py:777 — the `>=` tier boundaries at 64 KB and 256 KB have no tests at 63, 64, 255 or 256 KB — fix: add those four sizes to the holders test — high — siblings: none found

**Acceptance criteria:** AC1 not run. Read-trace: 100 KB gives 8, 300 KB gives 16, 1 KB gives 1, but the 1 KB result is vacuous (see above). AC2 not run; the non-big path of `_hits` is unchanged, so it should stay green.

**Implicit decisions:** 64 KB floor and 8-holder tier; size read from the main checkout (serve.py:772, `p.root`), so a lane that grows a file past 64 KB is judged by main's size; boundaries inclusive; a file that shrinks below 64 KB goes exclusive for new picks.

**Not checked:** test runs; land-time conflict handling on shared files; real lanepilot.py and serve.py runs and the 37-idle-slot claim; performance (one memoised stat per scope per pick, no subprocess added, unmeasured); two-session races.

**Noticed:** serve.py:2678–2679 `_stop(proc, signal)` ignores `signal` and always SIGKILLs via `c.kill_group(proc)`, against the TERM-first rule at serve.py:1817; callers at serve.py:2248, 2433, 2611, 3202 (pre-existing).
