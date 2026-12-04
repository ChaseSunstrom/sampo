---
id: T-4771
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-16T01:31:00Z
updated: 2026-11-16T08:38:00Z
builder_model: haiku
base: c8befc40ecb46f5017698fea96376bfa3a8883fe
base_tree: 2a19cd72bb8a104b00b36aea25194270d570b8d9
predict_minutes: 52
predict_attempts: 1
plan0_at: 2026-11-16T01:31:36Z
plan0_scope: []
builder_returned: 2026-11-16T02:37:55Z
lane_stop: merged 2026-11-16T04:36:15Z
verified: strong
lane_verified: aafb5caa1d332923e8ef9b97319c3c9ef2509897
---
# README figures: demo/readme_figures.py draws every README table as a themed light/dark SVG pair, with --check (part 1 of T-3245, the user's README ask of 2026-11-05)
## Raw request
> README figures: demo/readme_figures.py draws every README table as a themed light/dark SVG pair, with --check (part 1 of T-3245, the user's README ask of 2026-11-05)
## Interpretation
Part 1 of T-3245, the user's ask of 2026-11-05 ('completely update the readme to match the Sampo look with the charts and such; for all tables and such, turn them into pictures too'), which was planned and approved then and never started. T-3245 is tier L and stays in the main thread; this part is what a builder can do alone: the generator and the table pictures. Read T-3245's Interpretation, Approach and Dissent sections first (sampo task show T-3245): its choices stand. Wanted here: demo/readme_figures.py, beside demo/record.py, draws each README pipe table (and table-like block) as an SVG pair in the live page's modern look and the mod's colour tokens (find them in live.css and the mod; reuse, do not invent a palette), light and dark, sized for GitHub's README column, text as real SVG text in a system font stack (GitHub strips external fonts), no animation; the README shows each as a <picture> with prefers-color-scheme sources, alt text that names the content, and the table's own text in a collapsed <details> block so search, copy and screen readers keep it; --check redraws in memory and exits 1 naming stale figures; every figure passes sampo works check (contrast, safe, size). The user's taste (their words over time): crafted, detailed, realistic, never cartoonish; dense dark numbered panels with neon accents for boards; compact, not oversized; no empty slots, cut text, dead space or overlap at any size. Look at every figure rendered (rasterise and read the image) in both themes before reporting, like a designer would. Charts, diagrams, the crest header and the video are later parts: leave them. Reading two (ruled out): PNG screenshots; heavy and theme-blind.
## Assumptions (confidence)
## Acceptance criteria
- [x] every pipe table in README.md has a light and a dark SVG drawn by demo/readme_figures.py from data kept in the script, each passing sampo works check, and the README shows each as a picture with alt text and the table's text in a collapsed details block — verify with `python3 plugin/tests/run.py test_readme`
- [x] python3 demo/readme_figures.py --check exits 0 when every figure is current and 1 naming the stale ones — verify with `python3 demo/readme_figures.py --check`
## Non-goals
No charts, diagrams, header or video here; no change to README prose beyond replacing tables; no new dependency.
## Approach (options → choice → why)
Option A: use what exists: live.css tokens, the mod's tokens, charts.js shapes for style reference, sampo works check, demo/record.py's layout as the model for a demo script, the README's own tables as the data (moved into the script as rows so the picture and the details text come from one source). Failing tests first in plugin/tests/test_readme.py. Likely outcome: one script of 300 to 500 lines, 2 SVGs per table, README edits. fails if: a table is too wide for the column at a readable size (then split it into two figures or turn rows into cards, and say which). Option B: hand-draw each SVG. fails if: every README edit means redrawing. Option C: do less: restyle Markdown tables. fails if: the user asked for pictures. Choice A (80%).
## Risks and rollback
Risk: text in SVG is cut or overlaps at GitHub's widths (render at 2 widths and look); a figure drifts from the data (the details text and the picture come from the same rows; --check gates it). Rollback: revert the commit.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/hooks.py, plugin/lib/sampo/readme.py, plugin/lib/sampo/core.py, README.md, plugin/lib/sampo/scout.py; past FIXes T-3989.
## Execution prompt
## Steps
1. [x] failing tests (no pipe tables, every figure in both themes, works check, --check); the generator; the table figures; README tables replaced by pictures; screenshots of the README in light and dark looked at
## Resume here
<!-- auto -->
- 2026-11-16T02:30:59Z step 1/1: failing tests (no pipe tables, every figure in both themes, works check, --check); the generator; the table figures; README tables replaced by pictures; screenshots of the README in light and dark looked at
- git: worktree-agent-a290f13a2b33fa46d; 19 uncommitted: demo/figures/documentation-dark.svg, demo/figures/documentation-light.svg, demo/figures/features-dark.svg, demo/figures/features-light.svg, demo/figures/headless-on-a-server-dark.svg, demo/figures/headless-on-a-server-light.svg, demo/figures/quick-start-dark.svg, demo/figures/quick-start-light.svg, demo/figures/talking-to-it-dark.svg, demo/figures/talking-to-it-light.svg
- touched since last checkpoint: .fm-scratch/chrome_shots.py, ANDON.md, README.md, plugin/tests/test_readme_figures.py, demo/readme_figures.py, demo/figures/documentation-dark.svg, demo/figures/documentation-light.svg, demo/figures/features-dark.svg, demo/figures/features-light.svg, demo/figures/headless-on-a-server-dark.svg, demo/figures/headless-on-a-server-light.svg, demo/figures/quick-start-dark.svg, demo/figures/quick-start-light.svg, demo/figures/talking-to-it-dark.svg, demo/figures/talking-to-it-light.svg
## Docs impact
none: README alt text and the collapsed copies are unchanged; only generated figures moved
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_readme_figures -k BoardLook` → ✗ exit 1 · Ran 6 tests in 1.1s (1 jobs, 8 at a time; slowest: BoardLook 0s; cpu 1.0 s) / FAILED (1 classes: test_readme_figures.BoardLook) [ran] [tree 6064dc8cff02] [world c30dcdb9a4] (2026-11-16T01:37:54Z)
- (step 1) `python3 plugin/tests/run.py test_readme test_readme_figures` → exit 0 · Ran 44 tests in 396.3s (16 jobs, 8 at a time; slowest: Rendered 66s, Shots 12s, Diagram 5s; cpu 91.4 s; waited 391 s of 396 s wall for a slot (99%), 2272 s summed over jobs) / OK [ran] [tree 45edef647ecc] [world c30dcdb9a4] (2026-11-16T01:52:11Z)
- (step 1) `python3 demo/readme_figures.py --check` → exit 0 · all 24 figures are current [ran] [tree 45edef647ecc] [world c30dcdb9a4] (2026-11-16T01:52:18Z)
- (step 1) `python3 plugin/tests/run.py test_readme_figures -k test_no_chip_touches_the_text_beside_it` → ✗ exit 1 · Ran 1 tests in 0.9s (1 jobs, 8 at a time; slowest: BoardLook 0s; cpu 0.8 s) / FAILED (1 classes: test_readme_figures.BoardLook) [ran] [tree c9ca63172af2] [world c30dcdb9a4] (2026-11-16T02:30:20Z)
- (step 1) `python3 plugin/tests/run.py test_readme test_readme_figures` → exit 0 · Ran 34 tests in 55.5s (11 jobs, 8 at a time; slowest: Rendered 53s, Diagram 4s, Check 1s; cpu 82.6 s); 11 more green in the cache / OK [ran] [tree 96aa036c6031] [world c30dcdb9a4] (2026-11-16T02:31:48Z)
- (step 1) `python3 plugin/tests/run.py test_readme_figures -k word_by_word` → ✗ exit 1 · Ran 1 tests in 1.0s (1 jobs, 8 at a time; slowest: BoardLook 0s; cpu 0.9 s) / FAILED (1 classes: test_readme_figures.BoardLook) [ran] [tree 5ff829289bb0] [world c30dcdb9a4] (2026-11-16T02:32:52Z)
- (step 1) `python3 plugin/tests/run.py test_readme_figures -k ends_just_short` → ✗ exit 1 · Ran 1 tests in 1.0s (1 jobs, 8 at a time; slowest: BoardLook 0s; cpu 0.9 s) / FAILED (1 classes: test_readme_figures.BoardLook) [ran] [tree 8dc8f81d131e] [world c30dcdb9a4] (2026-11-16T02:35:27Z)
- (step 1) `python3 plugin/tests/run.py test_readme_figures -k ends_just_short` → ✗ exit 1 · Ran 1 tests in 0.9s (1 jobs, 8 at a time; slowest: BoardLook 0s; cpu 0.8 s) / FAILED (1 classes: test_readme_figures.BoardLook) [ran] [tree f6d1b56149fb] [world c30dcdb9a4] (2026-11-16T02:35:38Z)
- (step 1) `python3 plugin/tests/run.py test_readme test_readme_figures` → exit 0 · Ran 31 tests in 65.9s (8 jobs, 8 at a time; slowest: Rendered 63s, Diagram 4s, Check 1s; cpu 81.6 s); 17 more green in the cache / OK [ran] [tree ae5835a54af0] [world c30dcdb9a4] (2026-11-16T02:37:28Z)
- (step 1) `python3 demo/readme_figures.py --check` → exit 0 · all 24 figures are current [ran] [tree ae5835a54af0] [world c30dcdb9a4] (2026-11-16T02:37:29Z)
- `python3 plugin/tests/run.py test_readme_figures` → ✗ exit 1 · Ran 25 tests in 86.6s (7 jobs, 8 at a time; slowest: Rendered 75s, Check 1s, Refresh 1s; cpu 79.3 s) / FAILED (1 classes: test_readme_figures.BoardLook) (start tree + this task's tests) [ran] [tree c0ba14215626] [world c30dcdb9a4] (2026-11-16T04:40:13Z)
- `python3 plugin/tests/run.py test_readme_figures` → exit 0 · Ran 12 tests in 94.3s (5 jobs, 8 at a time; slowest: Rendered 76s, Check 1s, Tables 0s; cpu 90.2 s; waited 21 s of 94 s wall for a slot (23%), 66 s summed over jobs); 13 more green in the cache / OK [ran] [tree c0ba14215626] [world c30dcdb9a4] (2026-11-16T04:40:13Z)
- (ac 1) `python3 plugin/tests/run.py test_readme` → exit 0 · Ran 12 tests in 37.9s (4 jobs, 8 at a time; slowest: Shots 11s, Diagram 5s, Refresh 1s; cpu 10.4 s; waited 20 s of 38 s wall for a slot (52%), 49 s summed over jobs); 34 more green in the cache / OK [ran] [tree c0ba14215626] [world c30dcdb9a4] (2026-11-16T04:41:10Z)
- (ac 2) `python3 demo/readme_figures.py --check` → exit 0 · all 24 figures are current [ran] [tree c0ba14215626] [world c30dcdb9a4] (2026-11-16T04:41:10Z)
- (audit intent) `self (design): rasterised the changed table figures with librsvg at 900 px in both themes and read them as a designer; found chips touching the text beside them in three figures, sent back; after the builder measured text with the real font's widths I re-read quick-start-dark and when-not-to-use-sampo-light: even gaps, no cut text, no overlap; the builder read all 16; train 1115n's gate passed with it merged` → the README's table figures are drawn as the Board's numbered panels from the README's own rows, one source for the picture and the collapsed text [tree c0ba14215626] (2026-11-16T04:41:10Z)
- (audit design) `self (design): rasterised the changed table figures with librsvg at 900 px in both themes and read them as a designer; found chips touching the text beside them in three figures, sent back; after the builder measured text with the real font's widths I re-read quick-start-dark and when-not-to-use-sampo-light: even gaps, no cut text, no overlap; the builder read all 16; train 1115n's gate passed with it merged` → numbered rows, panel header with a row count, command chips with even gaps in both themes; the charts still use the older palette (noticed, captured) [tree c0ba14215626] (2026-11-16T04:41:10Z)
- (audit edge) `self (design): rasterised the changed table figures with librsvg at 900 px in both themes and read them as a designer; found chips touching the text beside them in three figures, sent back; after the builder measured text with the real font's widths I re-read quick-start-dark and when-not-to-use-sampo-light: even gaps, no cut text, no overlap; the builder read all 16; train 1115n's gate passed with it merged` → a browser whose font is narrower than Noto spaces text before a chip a few percent wider, never overlapping; a character missing from the width table falls back to 0.75 em [tree c0ba14215626] (2026-11-16T04:41:10Z)
- (audit adversary) `self (design): rasterised the changed table figures with librsvg at 900 px in both themes and read them as a designer; found chips touching the text beside them in three figures, sent back; after the builder measured text with the real font's widths I re-read quick-start-dark and when-not-to-use-sampo-light: even gaps, no cut text, no overlap; the builder read all 16; train 1115n's gate passed with it merged` → static SVG written by a script; nothing executes [tree c0ba14215626] (2026-11-16T04:41:10Z)
- (audit maintainer) `self (design): rasterised the changed table figures with librsvg at 900 px in both themes and read them as a designer; found chips touching the text beside them in three figures, sent back; after the builder measured text with the real font's widths I re-read quick-start-dark and when-not-to-use-sampo-light: even gaps, no cut text, no overlap; the builder read all 16; train 1115n's gate passed with it merged` → --check fails the suite when a figure is stale; the real-font test skips without PIL or the font [tree c0ba14215626] (2026-11-16T04:41:10Z)
## Log
- 2026-11-16T01:31:00Z created
- 2026-11-16T01:31:20Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4771.builder.md
- 2026-11-16T01:31:36Z focused
- 2026-11-16T01:31:36Z predicted from its closes: 52 min, 1 attempt(s)
- 2026-11-16T02:00:41Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-16T02:37:56Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-16T04:36:15Z merged worktree-agent-a290f13a2b33fa46d in merge train
- 2026-11-16T04:41:25Z done
- 2026-11-16T04:47:14Z verified: the full suite is green on aafb5caa1, which contains aafb5caa1
- 2026-11-16T08:38:00Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a290f13a2b33fa46d
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3245 [FEATURE L, planned, 6 steps] Completely update the README to the Sampo look with the charts and such; turn every…
- playbook Type and colour that read as chosen (fm playbooks show ui/type-and-colour)
- T-3247 [FEATURE M, done, 5 steps] README figures (T-3245 part 1): demo/readme_figures.py draws every README table and four real-data charts as light and dark SVGs in Sam…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
- the similar finished task took 5 steps
## Close fields
CHANGELOG: The README's tables are drawn as numbered Board panels in the Board's own colours, with commands on chips that never split across lines and alt text naming each row (T-4771).
TITLE: README tables as numbered Board panels (T-4771)
LESSON: Without real font metrics, pin each run's position to its estimated width and check the result in a real browser, because the SVG preview tool ignores that pinning.
NUMBERS: none: a visual redesign; the figure count stays 24 and `--check` stays green.
DOCS: README.md (alt text regenerated by the script)
## Measurements
worst gap error before a chip +35 px / -3 px (overlap) to 0 to 2 px
## Lessons
- guessed text widths are not enough for SVG layout: librsvg ignores textLength, so measure with the font it draws and look at the raster, not the markup
## Plan gaps
- failed first: step 1 failing tests (no pipe tables, every figure in both themes, works check, --check); the generator; t…
## Files touched
- ANDON.md
- .fm-scratch/calib.py
- plugin/tests/test_readme_figures.py
- demo/readme_figures.py
- README.md
- demo/figures/documentation-dark.svg
- demo/figures/documentation-light.svg
- demo/figures/features-dark.svg
- demo/figures/features-light.svg
- demo/figures/headless-on-a-server-dark.svg
- demo/figures/headless-on-a-server-light.svg
- demo/figures/quick-start-dark.svg
- demo/figures/quick-start-light.svg
- demo/figures/talking-to-it-dark.svg
- demo/figures/talking-to-it-light.svg
- demo/figures/the-ward-dark.svg
- demo/figures/the-ward-light.svg
- demo/figures/what-it-does-dark.svg
- demo/figures/what-it-does-light.svg
- demo/figures/when-not-to-use-sampo-dark.svg
- demo/figures/when-not-to-use-sampo-light.svg
- .fm-scratch/chrome_shots.py
- .fm-scratch/note.txt
- .fm-scratch/fontprobe.svg
- .fm-scratch/metrics.py
- demo/figures/chart-closed-dark.svg
- demo/figures/chart-closed-light.svg
- demo/figures/chart-models-dark.svg
- demo/figures/chart-models-light.svg
