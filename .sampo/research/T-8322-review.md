# T-8322 review, round 1 (sampo:fm-reviewer)

Verdict: changes needed. The judge half (T-6861, T-6862) is sound. The T-8116 half wrote box files that nothing read, so AC3's reviewer part was unmet. Nothing was run.

## lens: intent
- HIGH — plugin/lib/smoke_web.cjs — boxes.json is written but nothing reads it. cli.py design branch passed the design reviewer only PNG paths. Fix: read the sibling boxes file in that branch and put it in the prompt, or the screenshot-only note when absent; test that prompt.

## lens: adversary
- LOW — plugin/lib/sampo/lanepilot.py judge_declines — PLAUSIBLE, pre-existing: the judge reads the builder's lane (--add-dir) and can uphold on "already handled" prose written by the builder. Fix: judge from the findings and the tip diff, not builder prose.
- Destructive sinks: 7 of 7 cleared.

## lens: edge
- MEDIUM — plugin/lib/smoke_web.cjs — fixed-position boxes get scrollY added, so a position:fixed top:0 bar on a page scrolled 500 px reports y=500 in document space. Fix: report viewport y with a fixed flag for fixed ancestors; add the case to the test.
- LOW — plugin/tests/test_lanes.py — the real-browser test skips when node, Playwright or Chromium is missing.

## lens: operator
- LOW — smoke_web.cjs — up to 800 boxes per view, about 20k tokens per screenshot (estimate). Fix: cap per-view boxes.

## lens: maintainer
- LOW — plugin/lib/sampo/lanepilot.py — the builder-marker list is hand-written in the judge and in test_lanepilot_trigger.py, while _fix_env sets the same set. Fix: one module tuple used by all three.

## Implicit decisions
- Boxes are CSS px with a dpr field, not device px.
- 400-box cap per list, silently truncated.
- Any extractBoxes error becomes null.
- Judge env drops four markers but not session._NESTED, which _fix_env drops.
- An unjudged judge moves to the next fix round, as a rejection did.
