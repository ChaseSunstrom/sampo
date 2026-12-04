# T-3731 audit: fm-reviewer pass 2 (intent + adversary), on the footer-fit diff

Verdict: approve with nits. Pass 1 findings were fixed afterwards (see the lens lines).

## intent
- LOW board.js "+N more pushes not drawn": fit measured before the font was set. FIXED: font set first.
- LOW board.js narrow drawer: fitWords returns "" when its first word does not fit (failed-job line, empty-state line, unshipped warning). FIXED: `fitWords(...) || fit(...)`, the same fallback as the existing lines near 946 and 957.
- LOW test_board.py: no test covers the new truncation. CAPTURED as T-8009 (regression test for footer overflow); not fixed here.
- Acceptance: the five panels are committed on this branch (0ba31c3bda); this diff only touches the footer and label fits.

## adversary
- ok. Commit subjects and session names reach only fillText through string slicing in fitWords. No HTML, shell, path or env sink.
