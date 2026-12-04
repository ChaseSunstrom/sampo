**Verdict: changes needed.** Two MEDIUM bugs (a `deps --docs` crash and a failover path that can pick an unusable profile) and a few LOW items. Read-only, no tests run.

## lens: adversary
- LOW — plugin/lib/sampo/modmutate.py:76 — `ref` goes to git unguarded, so `--since=--output=PATH` makes `git diff` write its output to PATH — fix: reject refs starting with `-` (or pass `--end-of-options`) — confidence medium — siblings: cli.py:13053 (`--since` source), replay.py:291
- Destructive sinks: test_serve.py:536 cleared (Popen stubbed, pid 4242; the refused path asserts it is never called). Remaining sinks not cleared; see Not checked.

## lens: edge
- MEDIUM — plugin/lib/sampo/outside.py:445 — `_in_body` (407-408) can return an `ast.Assign`, and `ast.get_docstring` raises TypeError on anything that is not a def, class or module, so `sampo deps --docs <pkg>.<assigned name>` (e.g. a package-level `__version__`) crashes instead of saying "not read" as the docstring at 416 promises — fix: guard with `isinstance(doc_node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))`, else `""` — confidence high (TypeError), medium (the specific package) — siblings: none found (grepped get_docstring; wired.py:296 passes a Module)

## lens: operator
- MEDIUM — plugin/lib/sampo/serve.py:477-479 — `_code_profile` takes the first local-or-own registry entry with no kind check, so a loopback systemone profile (sorted first; models.py:1643 says it writes no text) can be chosen for `sampo code`; `callcards._ask` excludes it (callcards.py:1252) — fix: skip kinds `systemone` and `cli` here as `usable()` does — confidence medium — siblings: none found (grepped `systemone`; lanepilot.py:791 already excludes it)
- MEDIUM — plugin/lib/sampo/serve.py:499 — the handoff packet travels as one argv string with no size bound (cli.py:1577-1615 does not truncate), and Linux rejects a single argument over 128 KiB with E2BIG; `_code_failover` does not catch the OSError, so the failover raises out of `fm run` instead of stopping with the usage message — fix: write the packet to a file and pass its path, or cap it and wrap Popen in `except OSError` returning None — confidence medium — siblings: not swept beyond serve.py

## lens: maintainer
- LOW — plugin/lib/sampo/hooks.py:4018 — the SKILL.md frontmatter regex `---\n(.*?)\n---` misses CRLF and BOM files, so the description cap is skipped (fails open at 4020) — fix: `---\r?\n(.*?)\r?\n---` and read with `utf-8-sig` — confidence high — siblings: not swept
- LOW — CHANGELOG.md:9 — claims a failed call says whether a retry is safe, but `text()` prints only `next:` (callcards.py:2126-2127); `retry_safe` shows only in the --json dict — fix: reword the entry or print retry_safe in `text()` — confidence high — siblings: none found
- LOW — plugin/lib/sampo/mapmerge.py:567 — a comment-only edit leaves the LINE_CHARS literal duplicated — fix: reference core.MAP_LINE_CHARS — confidence high — siblings: none found

## Acceptance criteria
- T-5627 (caps checked at write): met. hooks.py:4000-4015 checks MASTER.md and map shards against core caps.
- T-5629 (`deps --docs`, ast only): not met for assigned names (outside.py:445).
- T-5630 (changed-lines scoping): met, with the ref issue above.
- T-5632 (next step never cut): met (callcards.py:2126).
- T-5636 (retired-card gate): read-side met (callcards.py:17-21); the 50-call guard for prune was not verified.
- T-5646 (code failover): partly met; see the two serve.py MEDIUMs.
- T-5653 (sensitive projects stay on loopback): met for `_ask` (callcards.py:38-39) and `_code_profile` (serve.py:478).
- T-5635: not verifiable from what I read.

## Implicit decisions
- The whole handoff packet is passed as one argv string.
- Failover prefers loopback, then the user's own servers, then clouds (registry order).
- The SKILL description cap is a fixed 125 characters.
- `text()` shows only the `next:` line for a failure.

## Not checked
- Performance lens: no before/after numbers recorded (speed NUMBERS line empty); `cards()` stat cost on the hook path unmeasured.
- Destructive sinks not cleared: callcards.py:996, 1208/1214 (rollback targets built from writer paths, validated upstream and not read), 1609, 2621; cardauthor.py:392, 394, 505; serve.py:212, 399, 2032, 2828.
- Dropped candidate: call_stats counting environment failures (environment and confinement map to class "machine", excluded from fresh at callcards.py:1625 and 1877).
- Checklist lines 251-349 unread; touched-function bodies only partly read.

Noticed: add a test for `deps --docs` on an assigned name (none found). Dedupe the LINE_CHARS literal in mapmerge.py.
