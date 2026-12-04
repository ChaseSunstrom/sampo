## Verdict
Changes needed. I had no shell, so I could not run any command. Each finding below comes from tracing the regexes in `~/.claude/foreman.lanes/T-4893/plugin/lib/fmguard.py` by hand, against the `_drives_fm` flow (lines 2583 and 2625). Please confirm each with `fmguard.check_bash` before you rely on it.

## lens: adversary

- HIGH — fmguard.py:2086 and :2079 — `from sampo import(cli)` is refused before the change and allowed after it. The new leaf rule and `_FROM_FM` both need `import\s+`. Python accepts `import(` and `import\<newline>` with no whitespace. The old `from\s+{_FM_ENTRY}\s+import\b` only needed a word boundary, so it caught both. — Reproducer: `python3 -c 'from sampo import(cli); cli.main(["task","done","T-1"])'`. Trace: no writer word, `cli.main(` is not `ENTRY.fn(`, `from sampo` is not in `_FM_ENTRY_NAMED`, and the leaf rule fails on `(`. `_FM_MUTATORS` stays silent, so `_drives_fm` returns "". Also `python3 -c $'from sampo import\\\ncli\ncli.main([])'`. — Fix: use `import\b\s*` in both `_FROM_FM` and the leaf rule. — Confidence: high (regex trace).

- HIGH — fmguard.py:2086 and :2080 — A `)` inside a comment in a parenthesized list hides an entry leaf. `\([^)]*` stops at the comment's `)`. The fallback `[^\n;\\]*` stops at the newline, so `cli` is never reached. — Reproducer: `python3 -c $'from sampo import (landlock,  # )\ncli)\ncli.main(["task","done"])'`. Before the change the bare `from sampo import` was refused. Now `_FM_MUTATORS` doesn't match and the command passes. — Fix: don't scan the import by regex. Use the AST (`ImportFrom.names`) already available at :2620. Refuse when a name is an entry leaf, `main`, or `*`, or is a writer. — Confidence: high.

- HIGH — fmguard.py:2081-2090 — Any from-imported module that is not an entry leaf can now call writers outside `_FM_WRITERS`. Before, the bare `from sampo import` refused all of them. Plain `import sampo.core as c` already had this gap, but the change makes it reachable through from-imports. — Reproducers, none of which contain a listed writer word:
  - `python3 -c 'from sampo import profile; profile.set_standing_autonomy("full")'` (profile.py:409 writes the machine's standing autonomy)
  - `python3 -c 'from sampo import core; core.set_panic(False)'` (core.py:1196; with no stamp it removes PANIC and records `by: user`)
  - `python3 -c 'from sampo import core; core.lift_project_pauses()'`
  - `python3 -c 'from sampo import smithtui; smithtui.main([],[])'`

  Fix: for a from-import of Sampo, refuse unless the whole code provably only reads. For example, allow only an allowlist of read-only modules (landlock and so on), or refuse any call on an imported module whose name isn't `read_*`, `get_*`, `available`, and similar. — Confidence: high on the regex trace.

- HIGH — fmguard.py:2081 — Python NFKC-normalizes identifiers, but `_FM_MUTATORS` searches raw text. A fullwidth letter hides a listed writer, and the bare from-import no longer catches it. The AST-based `_DYNAMIC` check does see normalized names, but the writer regex doesn't. — Reproducer: `python3 -c 'from sampo import core; core.ｗrite_meta(p, {})'` (U+FF57). Before: refused as core. After: passes. — Fix: normalize `code` with `unicodedata.normalize("NFKC", code)` before `_FM_MUTATORS.search`, or match on AST names. — Confidence: high.

- MEDIUM, PLAUSIBLE — fmguard.py:2080 and :2086, :2090 — Quadratic scan on a long single-line command. The two scans are `from sampo import ` followed by `(?:[^\n;\\]|\\[\s\S])*` and then `\b(?:…)`. The alternation branches are disjoint, so a single start is linear. But a line of `from sampo import ` repeated k times with no `;` or newline scans to the line's end from each start and backtracks. That is O(k·n), run twice (leaf rule and writer rule), through a per-character group that is slower than the old `[^\n;]*`. The old T-0170 regex had the same quadratic shape, so this is a constant-factor increase, not a new class. I found no length cap in fmguard.py. A 200 KB command is roughly 10^4 starts × 10^5 characters. I did not time it. — Reproducer: `python3 -c "print('from sampo import '*10000)"` piped into `fmguard.check_bash`, then time it. — Fix: bound the scan, for example `[^\n;\\]{0,500}`, or use the AST. — Confidence: low.

## Acceptance criteria
- Read-only `from sampo import landlock` passes the bare and wrapped FORMS cases: met by the code at :2086 and :2625. I could not run the tests.
- Writer calls and references (attribute, from-import list, parenthesized list, star, entry leaf) are refused for both import forms: not met for the spellings above (`import(`, a comment-`)`, NFKC, unlisted writers).
- Guard suites stay green: not verifiable without a shell.

## Implicit decisions
- The writer list `_FM_WRITERS` is treated as complete for from-imports.
- `_FM_ENTRY_LEAVES` is derived from the seven fm entry modules plus `main`.
- Matching runs on raw code text, not on AST names.
- `.\s*WRITER\b` is added to the regex, which can over-refuse read-only code such as `x.checkpoint`.

## Not checked
Test execution, timing, the intent, edge, operator and maintainer lenses, and `$(( ))` handling.

**Noticed:** `from sampo.core import(write_meta as w); w(p,1)` and `from sampo.core import set_panic` already passed before this change (the `import\s+` requirement and the bare-`sampo` lookahead), so the guard has a pre-existing hole for unlisted or parenthesized named imports. It needs its own task.
