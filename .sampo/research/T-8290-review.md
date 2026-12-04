**Verdict:** changes needed. Nothing in the diff opens a new safety hole, but one test no longer guards the metro cut, and the radar fix is only partly shown to meet T-5375. I could not run the tests (no execution tool here), so the test results are unverified.

## lens: intent: changes needed
- MEDIUM — plugin/tests/test_panels.py:289 — metro long-label check is `assertIn("xxxxxxxxxx", text)` on the whole SVG. The `<title>` added at panelkit.py:1787 holds `feature/xxxxxxxxxx`, so this passes even if the label is dropped, and the metro "cut with …" check is gone. — assert on the `bname` element text, as test_ui_labels.py:136-141 does — confidence: CONFIRMED — siblings: none found (grepped `"xxxxxxxxxx"`; other Round2b kinds assert "…", which a title can't supply)
- MEDIUM — plugin/cards/_lib/panelkit.py:2254 and plugin/tests/test_panels.py:497 — T-5375 reported 2 of 5 ring labels at minimum. The test now accepts ≥3 of 5 and never checks all five or records that choice. — assert the intended count, or record the decision — confidence: PLAUSIBLE — siblings: none found
- LOW — plugin/tests/test_panels.py:74 — the past nit (regex loosened, T-6656) is extended: any number with an `s` suffix now passes. — match only the radar scale values — confidence: CONFIRMED — siblings: none found (grepped `(?:ms|s|k)`)
- LOW — plugin/cards/_lib/panelkit.py:2254 — ring labels change from "10,000ms" to "10s" at every size, default included. The user offered a smaller font or every other decade, not a unit change. — keep ms, or say so in the task — confidence: PLAUSIBLE — siblings: none
- LOW — plugin/cards/_lib/panelkit.py:1765 — full name without its commit count is tried before last segment plus count, so "feature/cart 5" never shows where "feature/cart" fits. — put `(short, cnt)` first if "shorten first" was meant — confidence: PLAUSIBLE — siblings: none
- LOW — plugin/cards/_lib/panelkit.py:2699-2700 — the comment says labels with room for fewer than six characters are dropped. The code drops when room is under min(len(label), 6), so a 3-character label goes only when room is under 3. — reword — confidence: CONFIRMED — siblings: none

## lens: adversary: ok
Destructive sinks, all cleared:
- callcards.py:1035-1036 (rollback unlink): `rel` comes from `_diff`'s walk, passes `_rel_ok` (refuses None, "", absolute, `..`, `.git`, credentials), and `_new_ok` at :1018 confirmed it was absent before the write. Stub, None, 0, 1, -1, "" and "/" are refused before any unlink. Residual TOCTOU is pre-existing.
- callcards.py:1041 (rmdir): only directories this call created (:1025), and rmdir never removes a non-empty directory.
- callcards.py:1418 (unlink e.path): entries of the cache dir; unlink on a symlink removes the link only. Tests run under the temp FOREMAN_HOME (helpers.py:388-439), so no real state is touched.

The diff adds no subprocess, path or env handling. New branch text goes through `esc()` (panelkit.py:1787).

## lens: edge: changes needed
- LOW — plugin/cards/_lib/panelkit.py:1764-1766 — a branch name ending in "/" (the schema allows it, git doesn't) gives `short == ""`. The zero-width `("", "")` candidate is then chosen before the prefix cuts the old code showed, so the branch shows no name, only its title. Repro: branches `[{"name":"feat/","start":0,"end":14}]` plus a blocker at minimum size; old output "fea…", new output empty. — `short = full.rsplit("/", 1)[-1] or full` — confidence: PLAUSIBLE (reasoned, not run) — siblings: none found (grepped `rsplit("/", 1)[-1]` in panelkit: this line only)

The change is pure string layout, so TTY, git, HOME and clock do not apply.

## Acceptance criteria
- T-5375 (`-k label_fit`): not verifiable from code, not run. The code gives ≥3 of 5 at minimum, not all five.
- T-7199 (`-k tiles_label`): the decision to drop is recorded only in a comment (panelkit.py:2699-2700). The tooltip `<title>` already existed (panelkit.py:2695), so the test passes on pre-change code. Not run.

## Implicit decisions
- Ring scale shows "s" from 1000ms up, at every size.
- Metro cuts keep only the last path segment, so the path prefix is never shown.
- Every metro branch gets a hover `<title>`.
- Tile labels are dropped, not shrunk.
- Test threshold moved 2→3 (test_panels.py:497), metro special-cased (:286), regex loosened (:74).

## Not checked
Tests not run. Actual label counts at minimum and default not measured. No visual or overlap check. The design lens was not in the brief.

**Noticed:**
- test_panels.py:1 still says "29 kinds of mechanism" (past nit, unchanged by this diff).
- callcards.py:1416-1418: a subdirectory in the cache dir makes unlink raise, which aborts the whole eviction, so the cache can grow past CACHE_KEEP.
