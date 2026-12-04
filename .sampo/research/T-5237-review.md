**Verdict:** changes needed. Two MEDIUM findings: a `;`-chained test command records a false green, and glob scope entries escape the render gate. Findings below are from code reading only; I could not run `test_seen_terminal` or the close path. The builder's lens pass is missing, so that review is a gap.

## lens: intent
- MEDIUM — plugin/lib/sampo/concerns.py:1288 — `not any(ch in f for ch in "*?[")` drops glob scope entries from the render gate, and `_paths_gap` excludes terminal files too, so a glob terminal entry is refused by neither. Scenario: scope `["mods/*/hooks/*.ts"]`, no attributed edits, close without `claude plugin test` gives `[]`. Fix: expand globs against the worktree before the terminal test. — CONFIRMED (code reading) — siblings: not swept
- LOW — plugin/tests/test_concerns_seen.py:145-154 — changes an existing assertion (a surface run no longer clears TUI edits). No step names this file; it follows from step 2, so the plan should name it.
- LOW — plugin/tests/test_seen_terminal.py (AC1 verify command) — calls `surface_gaps` directly, not the close path (cli.py:2001 `safe_gaps`), so "refused at close" is not checked. Fix: add a close-level test.

## lens: adversary
- MEDIUM — plugin/lib/sampo/concerns.py:1277 — `re.split(r"&&|;|\n", cmd)` lets a tail mask the test's exit. Input: `python3 plugin/tests/run.py test_fmcodetui; true` with a failing test runs under `bash -o pipefail -c`, exits 0, records green, and clears the TUI gate. Fix: disqualify `;` and bare `&` like `||`. — CONFIRMED (code reading) — siblings: concerns.py:1187; cost.py:406 and cost.py:3100 use the same split (check whether they gate)
- LOW — plugin/lib/sampo/concerns.py:1279 — `stem in seg` is a substring match. `git diff -- plugin/lib/sampo/watch.py` clears a watch.py edit (stem "watch"); `python3 plugin/tests/run.py test_watch_nothing` does too. Fix: match the stem as a whole token; require `sampo watch` for watch.py. — CONFIRMED (code reading) — siblings: core.py:9886 (inherited rule)
- Destructive sinks: none in this diff; the new code only reads the ledger and evidence.

## lens: edge
- LOW — plugin/lib/sampo/concerns.py:1239 — the `_WATCH` branch ignores `design.SKIP_DIRS` (design.py:73). Scope `vendor/foo/watch.py` or `node_modules/x/watch.py` forces refusal until a `sampo watch --once` run. Fix: apply SKIP_DIRS there. — CONFIRMED — siblings: not swept
- LOW — plugin/lib/sampo/concerns.py:1292 — the since-check compares against recording time (core.py:5274). A `claude plugin test` started at T0, with the hook edited at T0+5m and the run recorded at T0+10m, passes though it rendered the old hook. Fix: record the start time. — PLAUSIBLE

## Acceptance criteria
- AC1 (refusal, green render run, waiver closes): met for the listed test cases; not met in general, because the `;`, glob and substring cases clear or escape the gate. The verify command was not run, and close-path refusal is not verifiable from code alone.

## Implicit decisions
- Stem = basename without extension, substring-matched anywhere in a command.
- Any `claude plugin test` clears any mod hook.
- Any path ending in watch.py is terminal, whatever its directory.
- Surface runs no longer clear TUI edits.
- The `since` check uses the newest terminal edit across all terminal files.
- A waiver closes the render gate outright.
- PATHS_GATE_FROM grandfathers older closed tasks (ahead.py:99).

## Not checked
Running the verify command or the full suite; cli.py close path; real rendering; design lens (not named); missing `claude` CLI; the `_TOUCHES` cache under concurrent sessions. Past nits at concerns.py:338, 857 and 1069 are not in the diff; no regression found.

Noticed: a `;`/glob/stem-boundary test set for test_seen_terminal (none exists); cost.py:406 and cost.py:3100 share the `;` split.
