**Verdict:** changes needed (2 MEDIUM, no HIGH). I had no exec tool, so `run.py test_panel_kinds test_panels` was not run. Findings come from reading the code.

## lens: intent
- MEDIUM — plugin/cards/_lib/panelkit.py:2672,2706 — the y scale ignores `goal`, so a goal above max(cores, tallest stack) lands above the plot over the legend row, or off the panel past about 1.08× top. The goal line and its GOAL label disappear with no error. Repro: cores 8, goal 12, bars totalling ≤8. — Fix: `top = max([d["cores"], d["goal"]] + totals)`, plus a test that a goal above capacity stays inside the viewBox. — high — siblings: none found (grepped `top = max\(|\bgoal\b|\blimit\b` in panelkit.py)

## lens: adversary
- Destructive sinks cleared:
  - callcards.py:977 — root is realpath (1485). rel comes from `_diff` relpath with symlinks refused (917-921) and new paths checked by `_new_ok` (923, 960). Pre-existing files are restored, not unlinked.
  - callcards.py:983 — rmdir only on directories this write created, empty-only. The ancestor walk stops at the existing root, never at "/" or "".
  - callcards.py:1360 — unlinks scandir entries of state_dir/callcards/cache. Symlinks are unlinked as links, and a directory raises OSError, which is caught.
  - No stub, None, "" or "/" target reaches these, and the listed tests stub no Popen.
- ok: goal and legend text is escaped (panelkit.py:121-125 txt, 1558-1561 _tag).

## lens: edge
- MEDIUM — plugin/cards/_lib/panelkit.py:2685-2686 — the legend stops silently at the first entry that doesn't fit, and colours repeat every 6 kinds (panelkit.py:82, `i % len`). The schema caps parts per bar at 8 but not distinct labels across 60 bars. Repro: minimum size 420×260 (draw width 392), four 12-char part labels. Room is 280.5 and the third entry needs 323, so only 2 of 4 kinds are named. — Fix: refuse more than 6 distinct labels, or draw "+N more", and test legend completeness at MIN size (test_panel_kinds.py:94-99 checks only the default-size sample). — high — siblings: none found (grepped `room\b` in panelkit.py)

**Acceptance criteria**
- Schema, sample and calling card: met (panelkit.py:2645-2702; card.json; check.py; gen.py). card.json data.properties matches the kind schema by hand-check, and test_panels.py:50 enforces it. check.py and gen.py serve the card contract the AC requires.
- Dark and light, three styles, min and default size: met by code (test_panel_kinds.py:56-64). The test checks SVG validity and a dasharray, not that the goal is visible.
- test_panels lists load: met (test_panels.py:22, 24). The verify command was not run.

**Implicit decisions**
- The y scale comes from cores and stacks only; the goal is excluded.
- A CAPACITY line, a NOW readout and a pulsing dot were added; the request didn't ask for them.
- Values are unitless; "30 minutes" is only the sample's labels.
- Colour follows first appearance and cycles every 6.
- Card defaults: style board, 640×400, minimum 420×260.
- No CHANGELOG entry, unlike earlier kind rounds.

**Not checked:** tests not run; no screenshot review (design lens not named); reduced-motion behaviour of the new goal dash animation.

Noticed:
- CHANGELOG.md and plugin/lib/sampo/panels.py:4 kind lists omit load.
- callcards.py:1351-1362: a subdirectory in the cache dir makes every prune stop early (pre-existing, not in this diff).
