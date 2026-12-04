**Verdict: changes needed.** The accept path is fixed as asked, but the close path still judges the main checkout's MASTER.md, so the reported refusal can recur on close. Nothing was run: Bash is unavailable in this session, so the test commands and the reproducer were not executed. Everything below is from code reading.

## lens: self
- self: ok. The diff serves the three planned steps (cli.py, train.py, test_close_gates.py) and no hunk is stray. Pre-audit "speed" line: NUMBERS: none, since the change adds no call and only changes which tree is judged.

## lens: intent
- HIGH — plugin/lib/sampo/cli.py:2093 — the close still calls `_self_docs_gaps(p, b)` with no tree, so it judges `p.root`. The land runs `sampo task finish` through `_sampo` (train.py:6876, train.py:3959), which inherits the main checkout as cwd, so `p.root` is main (the train.py:6806 docstring says the same). A dirty main MASTER.md line therefore still refuses a lane's close, which the request names explicitly. Fix: pass `tree=task_root(p, b)` at cli.py:2093. Confidence: high by code path, not executed. Siblings: none found for the `_self_docs_gaps(` call (grepped `_self_docs_gaps\(`). `check_self_docs(` at cli.py:9825 also uses `p.root`; whether that path is judged was not checked.
- MEDIUM — plugin/tests/test_close_gates.py:969-982 — both new tests assert mock call arguments. No test covers the stated scenario (a dirty main MASTER.md naming a fake command must not refuse a clean lane's close). Fix: add a test with no mock that writes `fm frobnicate` into main's MASTER.md and asserts `cli._self_docs_gaps(lp, b, tree=lp.root) == []`. Confidence: high. Siblings: none found (grepped `check_self_docs\(`).

## lens: adversary
- ok on the sinks. The `tree` value comes from the caller's lane path, not from untrusted input, and it reaches no shell. The one live problem is the close path in the intent finding above.

## lens: edge
- MEDIUM — plugin/lib/sampo/doctor.py:2028-2032 and doctor.py:2132 — `_fm_commands()` reads the running process's parser, but docs come from the checked tree. On accept with `tree=LANE`, a lane that adds a verb and documents it fails with "`fm X` isn't an fm command" because the running parser is main's. Fix: take the command set from the checked tree, or pass it in. Confidence: plausible, not reproduced. Siblings: doctor.py:2160 reads `cli.HELP_TIERS` from the same running process (not grepped further).

## Acceptance criteria
- AC1 (`_self_docs_gaps(p, b, view, tree=LANE)` asks `check_self_docs` for LANE and LANE/plugin): met by reading, cli.py:3513-3514, asserted by test_close_gates.py:969-974. Not run.
- AC2 (train passes the lane path; the close passes p.root): literally met, train.py:8004 and cli.py:2093. In the land flow, though, p.root is main, so the close does not judge the lane (see the HIGH finding). Not run.

## Implicit decisions
- The close judges `p.root`, which is main in the land flow.
- `tree or p.root` silently falls back to main when a caller passes no tree.
- The command list comes from the running process, not the judged tree.

## Not checked
- No test or command run (no shell). No reproducer executed.
- Repo-wide callers beyond the two grepped patterns. The dirty-main scenario was not run.
- Past findings and checklists were not re-verified.

Noticed: cli.py:9825 `_self_docs_affected` reads `p.root` with no tree; check whether a lane's affected path reads main's docs.
