**Verdict:** approve with nits. I found no HIGH or MEDIUM issues; the three LOW findings below are worth a follow-up. All three findings are confirmed in the code.

## intent: ok
- LOW: The "stats regenerated each build" goal is only partly met. CI (`.github/workflows/pages.yml:25`) runs `build.py _site` without `--refresh-stats`, so it publishes the committed stats.json and only prints a stale warning to stderr. Fix: run with `--refresh-stats` in CI, or record this as a decision.

## adversary: ok
- Every text value is escaped or numeric: kinds labels, gauge big/text/aria, ledger dates and numbers.
- The genesis mapping is word-bounded, and in rune.py it only touches the export's "next" command (`rune.py:1270`). "fm genesis init --file -" becomes "sampo rune init --file -", which runs through RENAMES (`cli.py:10840`).
- I saw no private detail in the diff.

## edge: changes needed (LOW)
- LOW — `site/record.py:135` — mx4 ignores the Ward budget — use `_nice(max(ward["p50"], ward["budget"]), …)` — high.
  - short_summary: "Ward gauge scale ignores budget"
  - failure_scenario: bench has budget 300 and p50 58, so mx4 is 200. The hot zone starts at x=900, outside the 600-wide viewBox, so no red is drawn while the caption at line 146 says "red is over its 300 ms budget".
  - category: correctness · verdict: verified
- LOW — `site/build.py:759-760` — `totals.get(...) or 0` hides missing data — use `record.need(stats, "totals", "lanes_merged")` and the same for guard_blocks — high.
  - short_summary: "Missing totals render as 0, not an error"
  - failure_scenario: a stats.json without `lanes_merged` builds a page that says "0 lanes merged". This goes against criterion (c), "fail clearly".
  - category: silent-failure · verdict: verified
- LOW — `site/record.py:129` — reads `t["tasks_done"]`, `t["evidence"]` and `t["proofs"]` directly — use `need()` — high.
  - short_summary: "Gauges KeyError instead of need() message"
  - failure_scenario: a stats.json without `proofs` gives a bare KeyError traceback. The build still aborts before writing, so no broken page ships.
  - category: error-handling · verdict: verified

## operator: ok
- The build cost is one JSON read and string work. `--refresh-stats` is opt-in, so nothing new runs on every build.

## maintainer: ok
- The x135–x142 and x169–x172 rules in forge.css may now be orphaned. Those classes are reused elsewhere, so I can't tell.

## design: ok (no render seen)
- Structure, classes, the kinds, gauges and ledger ids, and the `.in` animation hooks all match the old markup. Inline `--v`, `--i` and `--d` values replace the x-classes.
- Visible differences:
  - Gauge 1's fill is 266.8 wide against 264 before; gauge 3's is 194.2 against 194.
  - The kinds tail reads "{N} more blocks are of rarer kinds or have no kind recorded."
  - Seeded flake positions may move.

**Acceptance criteria**
- AC1 (counts_from_data): met in the code. `{{lanes}}`, `{{blocks}}`, `{{kinds}}`, `{{moons}}`, `{{asof}}`, `{{gauges}}` and `{{ledger}}` are filled, and `build()` raises SystemExit if any `{{` is left. I did not run the test.
- AC2 (current_names): met for the export, genesis.js and the genesis page. I did not read the SVG contents themselves; the test covers all six variants.
- AC3 (test_site and test_docs green): can't be verified from the code; I did not run them.

**Implicit decisions**
- Inline custom properties replace the generated x-classes.
- Gauge widths are exact rather than rounded.
- Data older than 7 days only warns; it doesn't fail the build.
- `--refresh-stats` is opt-in.
- Flake positions use `random.Random(i)`.
- The top 8 guard kinds are listed and the rest are summed into the tail line.

## Not checked
- The full site/index.html diff (left out of the diff file as too long).
- The SVG contents.
- A screenshot or render.
- Running any tests.

**Fixes before closing:** none required. Optionally fix the three LOWs: put the budget in mx4, and use `need()` at `build.py:759-760` and `record.py:129`.

Noticed: genesis.js `say()` only rewrites "fm genesis", not "sampo genesis", in fields the export doesn't already rewrite.
Noticed: forge.css x135–x142 and x169–x172 may be orphaned rules.
