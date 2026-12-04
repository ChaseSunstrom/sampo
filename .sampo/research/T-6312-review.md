**Verdict:** changes needed, two LOW findings, analytics only. `_strip_hash` is not a guard input. I traced these by hand because this session has no shell, so nothing was executed.

## lens: adversary and edge (`_strip_hash` / `strip_comments`)

- LOW — plugin/lib/sampo/core.py:4697 — `strip_comments` scans each line with a fresh quote state, so a quote that spans a newline is lost. Inputs: `git commit -m "Title\n# Notes" && sampo lane land T-1` gives `turn_waste_verb` "" (bash runs `sampo lane land`, so it should be "lane"). `git commit -m "Title\nbody" # sampo lane land T-1` gives "lane" (bash: a comment, so ""). Also a CRLF or `\u2028` variant hides the call, because `splitlines()` splits on `\r` and `\u2028`. — fix: scan the whole text as one stream, ending only unquoted comments at a newline, as fmguard.py:3002 does — confidence high (traced) — siblings: core.py:4697 is the only `splitlines()` feeding `_strip_hash`; callers inheriting it: cost.py:2181, hooks.py:7363, hooks.py:7322/7328/7346 (via turn_waste_verb). fmguard.py:3002 is the correct version.
- LOW — plugin/lib/sampo/core.py:4720 — `prev.isspace()` is not bash's blank set, and the list omits `<`, `>`, `)`. Input: `echo a\u3000#; sampo lane land T-1` (or `\xa0`) gives "" (bash: `#` is mid-word, so `sampo lane land` runs, so "lane"). The reverse, `(cd x)#; sampo lane land`, gives "lane" (bash: a comment). — fix: `prev in " \t;&|()<>"`, as fmguard.py:3032 does — confidence high (traced) — siblings: none found (grepped `prev.isspace()` and the `";&|("` set; fmguard.py:3032 is the correct set).

Cleared: the apostrophe rule matches bash within a line, `$'…'` escapes, `\#`, `""#`, and `${#x}`/`$#`. The guard (fmguard.py) has its own `_strip_comments`, so this code gates nothing (hooks.py:5120 only logs).

## Acceptance criteria

Not in scope for this focused ask. The 41-function review, the Destructive sinks and the other lenses were not run.

## Implicit decisions

- A `#` after a Unicode blank starts a comment (`isspace()`).
- Quote state resets per line.

## Not checked

- Destructive sinks and the other six lenses.
- Performance: `_strip_hash` is a per-character Python loop on every Bash PostToolUse (`_retry_waste`) and on whole scratch Write bodies (`_script_waste`). Not measured.

**Noticed:**
- hooks.py:7363 strips twice (`turn_waste_verb` strips again). Harmless, since the second pass is idempotent.
- test_cost.py:2152–2189 (`TurnWasteFixes`) has no multi-line case, so the per-line defect is untested. Add one with a quote spanning `\n`.
