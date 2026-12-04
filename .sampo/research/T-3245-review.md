**Verdict:** approve with nits. All five criteria are met or substantially met. I found no high or critical issues; the main fix is the hook-time figure in README.md:459.

## lens: intent
- LOW — ~/.claude/foreman/demo/live.cast:1 — the header title still reads "Foreman in Claude Code". It comes from ~/.claude/foreman/demo/record_live.py:230 — change it to "Sampo in Claude Code" there and re-emit the header — high
- LOW — ~/.claude/foreman/README.md:172 — says "tested on 2.1.304", but the new recording is from Claude Code v2.1.319 — bump it to 2.1.319 — high

## lens: design
- LOW — ~/.claude/foreman/demo/readme_figures.py:447 — `NAMES` maps only majority, bm25 and jeff-sampo-decide. The models chart therefore shows raw ids (kev:4b-q8_0, tev1:4b, d3:4b, jeff-triage), and "jeff" appears next to "Sampo's own (Jeff)" (data.json:285-335) — add plain names for every backend, or group the rest as "local 4B models" — high
- LOW — ~/.claude/foreman/README.md:456-467 — the hooks chart sits inside a collapsed `<details>`, so only three of the four charts show on first view — move it above the fold, or accept this knowingly — medium

## lens: edge
- MEDIUM — ~/.claude/foreman/README.md:459 — "about 20 ms here" contradicts the hooks chart right below it: p95 runs from 27 to 248.6 ms (data.json:191-270). The 20 ms could be a median, but the text doesn't say so — drop the number, or say "p95 under budget, see the chart" — medium
- LOW — ~/.claude/foreman/demo/readme_figures.py:317, 333 and 469, plus the json.loads at :437 — with empty points, no backend at n>=500, or a failed bench, `--refresh` dies with a traceback instead of naming the failure. No test covers this — guard each case with a named error and exit 1, and add one test — high
- LOW — ~/.claude/foreman/demo/figures/data.json:125-127 — the last column is 2026-11-08 = 0, because the measurement ran at 06:23Z, partway through the day. It reads as a zero day — end the window at yesterday — high

## lens: operator
- LOW — ~/.claude/foreman/README.md:804-815 — the Development section never names `python3 demo/readme_figures.py [--check|--refresh]`; only line 97 mentions `--refresh` — add it to the command block — high

## lens: maintainer
- LOW — ~/.claude/foreman/demo/readme_figures.py:490 and :289 — two parameters are never used: `root` in `figures()` and `th` in `_chart_top()`. Also `c["source"]` (:485) is read only by the test — drop the parameters — high

## lens: adversary
- No findings. All text goes through `esc()` (html.escape with quote=True, :122), and the SVGs load no external resources.

**Per lens:**
- intent: pass (the cast title is stale)
- design: pass with nits (raw model labels, hooks chart hidden)
- edge: fail on README.md:459 (the claim doesn't match the chart); nits on crashes with empty data
- operator: pass (one nit)
- maintainer: pass (one nit)
- adversary: pass

**Acceptance criteria**
1. Met. Every pipe table is inside an "As text" `<details>` next to its picture (README.md lines 43-53, 132-137, 224-229, 263-270, 322-337, 595-600, 734-741, 760-766).
2. Met. There are four charts, each dated (closed, tests, hooks, models).
3. Mostly met. The crest header is used, and the Ward, loop and architecture diagrams carry no "Foreman" apart from accurate branch names and "formerly Foreman". The figures use the live page's colour tokens; I did not check them against the mod's.
4. Met, per your run and test_readme_figures.py.
5. Largely met. The cast is v2.1.319 and about 34.5 s long, and the caption is updated. The cast title is stale, and I did not inspect the mp4.

**Implicit decisions**
- Text width is estimated per glyph, not measured.
- The tests chart samples every 4 days.
- A model needs n>=500 to appear on the chart.
- A task's first commit counts as its close date.
- The `<img>` fallback is the dark figure.
- Hook data dated 2026-11-05 and model data dated 2026-11-04 are kept beside closed and tests data from 11-08.

**Not checked:** what is in live.mp4 and live.svg; how the figures render in a browser or on GitHub; the loop and Kalevala diagrams' visuals.

**Noticed:**
- ~/.claude/foreman/demo/record_live.py lines 2, 5, 52, 58 and 170 still say Foreman / foreman-ui.
- Nothing ties README.md:172's "tested on" version to the recorded Claude Code version, so the two will drift again.
