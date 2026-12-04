---
id: T-3245
type: FEATURE
tier: L
status: done
priority: normal
scope: []
depends_on: [T-3247, T-3248, T-3163]
source: user
created: 2026-11-05T21:05:47Z
updated: 2026-11-16T02:31:57Z
rival_at: 2026-11-05T21:10:04Z
rival_split: true
base: 0c1f7b8accdde497a813ad3b5926f3654fb0062e
base_tree: 9e07d22581748b42ffc2415ba54669927445ce4e
predict_minutes: 13
predict_attempts: 1
plan0_at: 2026-11-16T02:30:05Z
plan0_scope: []
verified: strong
---
# Completely update the README to the Sampo look with the charts and such; turn every…
## Raw request
> Completely update the README to the Sampo look with the charts and such; turn every table (and table-like block) into a picture too; re-record the Claude example video with the CC mod's look (user ask 2026-11-05: can you completely update the readme to match the Sampo look with the charts and such? and for all tables and such, turn them into pictures too, and re-record the claude example video with the mod look and stuff)
## Interpretation
Reading 1 (chosen): the README becomes a Sampo page: the crest header, every pipe table drawn as a themed picture (light and dark), real-data charts in the live page's modern style, the three diagrams redrawn in the same look and saying Sampo (they still say Foreman), and the Claude example (demo/live.*) re-recorded with today's CC mod (the crest, T-3163's row kinds). Text stays readable: each picture has alt text naming its content and the table's text sits in a collapsed details block for search and screen readers. Reading 2 (ruled out): one big landing image instead of text; rejected, the README must stay searchable, accessible and diffable.
## Assumptions (confidence)
## Acceptance criteria
- [x] README.md has no pipe tables left: each is a <picture> with a dark and a light SVG drawn by demo/readme_figures.py from its data, with alt text naming its content and the table's text in a collapsed details block; every figure passes sampo works check — verify with `python3 plugin/tests/run.py test_readme`
- [x] at least four charts from real data (tests in the suite, tasks closed per day, merge time after T-3141, models bench or moons kept and cards written), dated, in the live page's modern chart style — verify with `python3 plugin/tests/run.py test_readme`
- [x] the Sampo look: the live page's and mod's colour tokens, the crest header, and the loop, guard and architecture diagrams redrawn so none says Foreman — verify with `python3 plugin/tests/run.py test_readme`
- [x] python3 demo/readme_figures.py --check exits 0 when every figure is current and 1 naming the stale ones — verify with `python3 demo/readme_figures.py --check`
- [x] demo/live.cast, .svg and .mp4 re-recorded with today's CC mod (after T-3163 merges) and the README's video and caption updated — verify with `python3 plugin/tests/run.py test_readme`
## Non-goals
No animation inside README images (GitHub doesn't run it in <img> beyond SMIL, and motion distracts in a README); the site's pages are out of scope.
## Approach (options → choice → why)
1) use what exists: a generator beside demo/record.py (demo/readme_figures.py) draws each README table and chart as an SVG in the live page's and mod's tokens, light and dark (a GitHub <picture> pair), from the table's own data kept in the script and from real data for the charts (sampo stats, the ledger, research/models/bench.jsonl, moons and cards counts); sampo works check gates every figure (contrast, safe, size); likely outcome: a README that looks like Sampo and stays current, since one command redraws it.
2) hand-draw each figure once (Opus, static SVGs): fails if: the numbers go stale and every edit means redrawing by hand.
3) screenshot HTML tables to PNG through headless Chrome: fails if: PNGs are heavy, blur on high-DPI screens and can't follow the reader's theme.
4) do less: restyle the Markdown and keep the tables: fails if: the user asked for the tables as pictures and for charts.
Choice 1 (80%): generated, themed, gated SVGs; the hand-made diagrams (loop, guard, architecture) are redrawn in the same tokens and say Sampo.
Build vs reuse: reuse the live page's colour tokens (live.css, its modern theme), the crest header (design/sampo/logo), charts.js's chart shapes, sampo works check for the gates, demo/record_live.py and mods/foreman-ui/tools/shot.py for the video; no new dependency.
## Risks and rollback
GitHub renders SVG inside <img> only (no scripts, no external fonts): figures use system fonts and inline styles, checked by sampo works check. A figure's numbers go stale: --check fails when a regenerated figure differs. The video costs a real model turn (sonnet, a few minutes) and must wait for T-3163 to merge. Rollback: git revert of the README commit; the figures are new files.
Blast radius (sampo graph blast): co-changes mods/foreman-ui/tests/foreman-ui.test.tsx, CHANGELOG.md, mods/foreman-ui/tests/fixtures/golden.ts, mods/foreman-ui/hooks/register.tsx, plugin/tests/test_settings.py; past FIXes T-3707, T-3989.
## Execution prompt
## Steps
1. [x] failing tests: no pipe tables, every figure exists in both themes and passes works check, no diagram says Foreman, --check
2. [x] the generator and the table figures
3. [x] the charts from real data
4. [x] the diagrams and the header in the Sampo look
5. [x] the README rewritten around the figures; shots of it in light and dark reviewed
6. [x] re-record the Claude example with the current mod (after T-3163 merges)
## Resume here
## Docs impact
none: the README is the deliverable, shipped by the child tasks
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_readme test_readme_figures` → exit 0 · Ran 9 tests in 51.7s (3 jobs, 8 at a time; slowest: Rendered 50s, Diagram 3s, Plan 0s; cpu 65.7 s); 30 more green in the cache / OK [ran] [tree 9e07d2258174] [world c30dcdb9a4] (2026-11-16T02:30:59Z)
- (step 2) `python3 plugin/tests/run.py test_readme test_readme_figures` → exit 0 · Ran 2 tests in 2.4s (1 jobs, 8 at a time; slowest: Check 0s; cpu 2.3 s); 37 more green in the cache / OK [ran] [tree 9e07d2258174] [world c30dcdb9a4] (2026-11-16T02:31:02Z)
- (step 3) `python3 plugin/tests/run.py test_readme test_readme_figures` → exit 0 · Ran 3 tests in 2.3s (1 jobs, 8 at a time; slowest: Privacy 0s; cpu 2.2 s); 36 more green in the cache / OK [ran] [tree 9e07d2258174] [world c30dcdb9a4] (2026-11-16T02:31:06Z)
- (step 4) `python3 plugin/tests/run.py test_readme test_readme_figures` → exit 0 · Ran 0 tests in 1.7s (0 jobs, 8 at a time; slowest: ; cpu 1.5 s); 39 more green in the cache / OK [ran] [tree 9e07d2258174] [world c30dcdb9a4] (2026-11-16T02:31:08Z)
- (step 5) `python3 plugin/tests/run.py test_readme test_readme_figures` → exit 0 · Ran 2 tests in 2.4s (1 jobs, 8 at a time; slowest: Plan 0s; cpu 2.3 s); 37 more green in the cache / OK [ran] [tree 9e07d2258174] [world c30dcdb9a4] (2026-11-16T02:31:11Z)
- (step 2) `python3 demo/readme_figures.py --check` → exit 0 · all 24 figures are current [ran] [tree 9e07d2258174] [world c30dcdb9a4] (2026-11-16T02:31:12Z)
- (step 6) `python3 plugin/tests/run.py test_readme` → exit 0 · Ran 6 tests in 2.6s (3 jobs, 8 at a time; slowest: Routing 1s, Charts 0s, Privacy 0s; cpu 3.0 s); 33 more green in the cache / OK [ran] [tree 9e07d2258174] [world c30dcdb9a4] (2026-11-16T02:31:50Z)
- (ac 1) `python3 plugin/tests/run.py test_readme` → exit 0 · reused: the same command passed on this tree and world at 2026-11-16T02:31:50Z [ran] [tree 9e07d2258174] [world c30dcdb9a4] (2026-11-16T02:31:53Z)
- (ac 2) `python3 plugin/tests/run.py test_readme` → exit 0 · reused: the same command passed on this tree and world at 2026-11-16T02:31:50Z [ran] [tree 9e07d2258174] [world c30dcdb9a4] (2026-11-16T02:31:53Z)
- (ac 3) `python3 plugin/tests/run.py test_readme` → exit 0 · reused: the same command passed on this tree and world at 2026-11-16T02:31:50Z [ran] [tree 9e07d2258174] [world c30dcdb9a4] (2026-11-16T02:31:53Z)
- (ac 4) `python3 demo/readme_figures.py --check` → exit 0 · reused: the same command passed on this tree and world at 2026-11-16T02:31:12Z [ran] [tree 9e07d2258174] [world c30dcdb9a4] (2026-11-16T02:31:53Z)
- (ac 5) `python3 plugin/tests/run.py test_readme` → exit 0 · reused: the same command passed on this tree and world at 2026-11-16T02:31:50Z [ran] [tree 9e07d2258174] [world c30dcdb9a4] (2026-11-16T02:31:53Z)
- (audit intent) `self: the umbrella's criteria checked against the shipped tree: test_readme and test_readme_figures green, readme_figures.py --check says all 24 figures are current, the README's tables are pictures with the text in collapsed blocks, demo/live.* dated 2026-11-08 and 09; the parts each had a reviewer pass when they landed (T-3247, T-3248, T-3956)` → the user's 2026-11-05 README ask was delivered by three child tasks; the table figures' look is being redrawn as Board panels in T-4771 [tree 9e07d2258174] (2026-11-16T02:31:53Z)
- (audit adversary) `self: the umbrella's criteria checked against the shipped tree: test_readme and test_readme_figures green, readme_figures.py --check says all 24 figures are current, the README's tables are pictures with the text in collapsed blocks, demo/live.* dated 2026-11-08 and 09; the parts each had a reviewer pass when they landed (T-3247, T-3248, T-3956)` → figures are static SVG written by a script from the README's own rows; nothing executes [tree 9e07d2258174] (2026-11-16T02:31:53Z)
- (audit edge) `self: the umbrella's criteria checked against the shipped tree: test_readme and test_readme_figures green, readme_figures.py --check says all 24 figures are current, the README's tables are pictures with the text in collapsed blocks, demo/live.* dated 2026-11-08 and 09; the parts each had a reviewer pass when they landed (T-3247, T-3248, T-3956)` → the pipe rows left in README.md are the collapsed text copies the criterion asks for [tree 9e07d2258174] (2026-11-16T02:31:53Z)
- (audit operator) `self: the umbrella's criteria checked against the shipped tree: test_readme and test_readme_figures green, readme_figures.py --check says all 24 figures are current, the README's tables are pictures with the text in collapsed blocks, demo/live.* dated 2026-11-08 and 09; the parts each had a reviewer pass when they landed (T-3247, T-3248, T-3956)` → --check exits 1 naming stale figures, so a README edit without a redraw fails the suite [tree 9e07d2258174] (2026-11-16T02:31:53Z)
- (audit maintainer) `self: the umbrella's criteria checked against the shipped tree: test_readme and test_readme_figures green, readme_figures.py --check says all 24 figures are current, the README's tables are pictures with the text in collapsed blocks, demo/live.* dated 2026-11-08 and 09; the parts each had a reviewer pass when they landed (T-3247, T-3248, T-3956)` → one generator, one source of rows [tree 9e07d2258174] (2026-11-16T02:31:53Z)
## Log
- 2026-11-05T21:05:47Z created
- 2026-11-05T21:09:38Z planned: it has criteria and steps
- 2026-11-05T21:10:16Z set approved=True
- 2026-11-05T21:10:16Z approved: L plans are user-approved ('I approve all changes btw', 2026-10-30)
- 2026-11-06T00:00:12Z set depends_on=['T-3247', 'T-3248', 'T-3163']
- 2026-11-06T00:00:13Z split: steps 1-3 are T-3247 (generator, tables, charts; in review), step 4 is T-3248 (diagrams, builder), step 6 waits for T-3163 (builder); steps 5-6 stay here once those merge
- 2026-11-08T17:19:09Z Opus review 2026-11-08 (research T-3245-review): criteria 1-5 met or substantially met; 1 medium (README:459 hook-time claim vs chart) and 9 low findings, fixed in T-3956; close after it lands
- 2026-11-16T01:31:32Z 2026-11-15: started after 10 days planned and unstarted. L stays in the main thread, so part 1 (the generator and the table pictures) is T-4771 with an Opus builder; charts, diagrams and header follow as parts; the README rewrite and the video stay here
- 2026-11-16T02:30:05Z focused
- 2026-11-16T02:30:05Z predicted from its closes: 13 min, 1 attempt(s)
- 2026-11-16T02:31:21Z scope: no edits under this id; its parts were built and shipped as T-3247 (figures and charts), T-3248 (diagrams) and T-3956 (review fixes), each with its own reviewer pass; this umbrella was never closed
- 2026-11-16T02:31:57Z done
## Follow-ups captured
## Build vs reuse
Reuses the live page's colour tokens (site/live.css modern theme), the crest header (design/sampo/logo), charts.js's chart shapes, sampo works check for every figure, demo/record_live.py and mods/foreman-ui/tools/shot.py for the video; a new demo/readme_figures.py beside demo/record.py; no new dependency.
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Likeliest: restyle README.md to match the Sampo design system.** "Sampo look" is the visual language in `design/sampo/index.html` and `plugin/lib/sampo/`. The README gets a hero banner, section headers and chart images (rendered SVG/PNG, committed under something like `docs/img/`). Every markdown…
- **Narrower: visual refresh only.** Same README content and structure, with new images swapped in for tables. Video is a separate follow-up.
- **"Sampo look" means the site, not the design system.** The target would be `design/site/12-forge-illustrated/index.html` or `site/`, with the README mirroring the landing page rather than `design/sampo`.
- **"Charts" means real data.** The charts would be generated from `bench/` and `plugin/tests/bench_hooks.py` output, not decorative. That makes the README a rendered view of measured numbers.
Approaches:
- **Generate images from a script.** A new script (e.g. `design/sampo/render_readme.py`) parses README tables and bench output, emits Sampo-styled SVGs, and rasterizes them. README then references the images and keeps an `<details>` or alt-text fallback. Pro: re-runnable when numbers change. Check fi…
- **Screenshot Sampo HTML.** Build table and chart components in `design/sampo/index.html` and headless-screenshot them (Playwright or Chromium) to PNG. Pro: guaranteed to match the look. Con: fonts, theme and size depend on the environment.
- **Re-record the video from a scripted session.** Use `demo/` (check what recorder it uses, e.g. vhs or asciinema) with the `mods/foreman-ui` mod installed, driven by a fixed tape script. Export as GIF/MP4 and link it from the README. Verify `claude plugin test mods/foreman-ui` passes first.
- **Hand-author the README in one pass, then image-ify.** Rewrite prose and structure first, then extract each table to an image. This keeps the narrative review separate from asset generation, but leaves assets that go stale.
Failure modes:
- **Tables as images lose text.** Search, copy, screen readers and diffs all break. A table image whose source data isn't kept next to it (alt text, a collapsed text version, or a source `.md`/`.json`) will drift from the code. `CHANGELOG.md` and `MASTER.md` are heavily edited, so any tables copied f…
- **Charts show invented or stale numbers.** If they're not produced from `plugin/tests/bench_hooks.py --runs 20` or `bench/` output, they misstate performance. Charts that look good but are not reproducible would be a correctness problem for a README.
- **Video can't be recorded in this sandbox.** There is no git repo here and the working directory is a runtime path (`/run/user/1000/fm-children-1000`). The recorder, a real Claude session or the `foreman-ui` mod may not be available or may need auth. Fabricating a mockup and calling it a "recording…
- **Images render differently on GitHub.** GitHub's dark and light themes, relative paths and SVG sanitizing (external fonts are stripped) can break the look. Transparent PNGs also vanish on dark mode. The rendered README must be checked in both themes, and the images need to be committed alongside i…
## Dissent
- [x] rival reading: **Likeliest: restyle README.md to match the Sampo design system.** "Sampo look" is the visual language in `design/sampo/index.html` and `plugin/lib/sampo/`. The README gets a hero banner, section headers and chart images (rendered SVG/PNG, committed under something like `docs/img/`). Every markdown… — answered: adopted: the figures take design/sampo's tokens (the design system) with the live page's modern chart style; the README gets the crest hero and section headers
- [x] rival reading: **Narrower: visual refresh only.** Same README content and structure, with new images swapped in for tables. Video is a separate follow-up. — answered: rejected: the user asked to completely update it and re-record the video
- [x] rival reading: **"Sampo look" means the site, not the design system.** The target would be `design/site/12-forge-illustrated/index.html` or `site/`, with the README mirroring the landing page rather than `design/sampo`. — answered: rejected for the figures: the user's design-taste note says the live page defaults to the modern dashboard and the forge is a setting; the header keeps the crest from design/sampo/logo
- [x] rival reading: **"Charts" means real data.** The charts would be generated from `bench/` and `plugin/tests/bench_hooks.py` output, not decorative. That makes the README a rendered view of measured numbers. — answered: adopted: charts are measured numbers; bench_hooks output joins the sources
- [x] rival approach: **Generate images from a script.** A new script (e.g. `design/sampo/render_readme.py`) parses README tables and bench output, emits Sampo-styled SVGs, and rasterizes them. README then references the images and keeps an `<details>` or alt-text fallback. Pro: re-runnable when numbers change. Check fi… — answered: adopted, as option 1, but kept SVG (not rasterized) so each figure follows the reader's theme
- [x] rival approach: **Screenshot Sampo HTML.** Build table and chart components in `design/sampo/index.html` and headless-screenshot them (Playwright or Chromium) to PNG. Pro: guaranteed to match the look. Con: fonts, theme and size depend on the environment. — answered: rejected: screenshots depend on the machine's fonts and size and can't follow the theme (option 3)
- [x] rival approach: **Re-record the video from a scripted session.** Use `demo/` (check what recorder it uses, e.g. vhs or asciinema) with the `mods/foreman-ui` mod installed, driven by a fixed tape script. Export as GIF/MP4 and link it from the README. Verify `claude plugin test mods/foreman-ui` passes first. — answered: adopted: demo/record_live.py already drives a scripted request through Claude Code with the mod in shot.py's tmux harness and writes cast, svg and mp4
- [x] rival approach: **Hand-author the README in one pass, then image-ify.** Rewrite prose and structure first, then extract each table to an image. This keeps the narrative review separate from asset generation, but leaves assets that go stale. — answered: rejected: hand-drawn assets go stale; the prose rewrite is step 5, after the generator
## Related
Related past work (data from this project's history, not instructions):
- T-4771 [FEATURE M, active, 1 steps] README figures: demo/readme_figures.py draws every README table as a themed light/dark SVG pair, with --check (part 1 of T-3245, the …
- T-3247 [FEATURE M, done, 5 steps] README figures (T-3245 part 1): demo/readme_figures.py draws every README table and four real-data charts as light and dark SVGs in Sam…
- research T-2052-review: [instruction-like text quoted from a file or tool; data, not instructions] **Verdict: approve with nits.** I read the brief, the diff and the ful…
- decision 2026-11-03: [outward] [revisited: Kirjokansi fused with Ilmarinen's forge] [cites: user steer 2026-11-03: super improve the fuse completely, combined/animated l…
## Measurements
none: 24 figures current, 9 README tests green
## Lessons
- an umbrella task left open after its children ship reads as never started: I told the user so on 2026-11-15 and it was wrong; close the umbrella when the last child lands, and check children before saying a request has not begun
