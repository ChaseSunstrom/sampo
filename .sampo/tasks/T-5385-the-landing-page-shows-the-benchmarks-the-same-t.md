---
id: T-5385
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-19T19:22:23Z
updated: 2026-11-29T11:27:08Z
done_in: T-7026
---
# The landing page shows the benchmarks: the same tasks with and without Sampo, a local model's climb in Smith, false done claims, cost, and where local models still trail, from the exam's graded records
## Raw request
"can you make the github pages website showcase the benchmarks on the main page with the improvements sampo does with local models and what not? also yea, keep making improvements to sampo no matter what to keep improving the local models performance in anything" (user, 2026-11-19)
## Interpretation
Reading 1 (chosen): a benchmarks section on the landing page itself (not only the existing features/benchmarks.html), near the top, showing what Sampo adds on the same tasks: Claude models alone vs inside Sampo, a free local model's climb in Smith with Claude's scores as reference lines, false "done" claims, cost per run, and where local models still trail (the held-out defect exam, the fresh unseen-seed run). Every figure comes from the exam's graded records at build time, refreshed with the site's data, so it updates as Smith improves.
Reading 2: a link or teaser on the landing page pointing to the existing benchmarks page. Rejected: the user asked for the main page to showcase them.
Reading 3: hand-written figures in index.html. Rejected: stale at the next run, and the site's rule (T-4842) is that the landing page holds no figure the build can fill.
## Assumptions (confidence)
- The headline task set is the goal-kind set with both a Claude-alone and a Claude-in-Sampo arm graded (today the seed-8 set: 12 requests, 48 checks). (high)
- Local model names publish only as family and size (e.g. "Qwen 27B"), never a profile or host name; unknown families fail closed to "a local model". (high)
- exam.jsonl's "at" is the grade time; a re-grade adds a row, so arms collapse per (run, agent, model, mode) and the earliest grade time stands for when it ran. (high)
- Single graded runs, shown with that caveat on the page. (high)
## Acceptance criteria
- [ ] stats.py exports the exam's graded goal-set runs as stats.json proving: one row per arm per run, models only as family and size labels — verify with `placeholder`
- [ ] build.py draws the landing page's benchmarks section from that data, and leaves it out cleanly when there is none — verify with `placeholder`
- [ ] the built page shows it at desktop and phone width with nothing cut or overlapping, in both themes, checked from screenshots — verify with `placeholder`
## Non-goals
- Running new Claude reference arms (costs Claude usage while kith finishes); the section uses what is graded.
- Reworking the features/benchmarks.html page.
- "also yea, keep making improvements to sampo no matter what to keep improving the local models performance in anything": a standing direction, not this task's criterion; it is worked as its own loop (T-5384: measure, fix Smith's top failure classes, re-measure), whose results this section then shows.
## Approach (options → choice → why)
A complete version has: real figures from the exam's records; with/without Sampo pairs per Claude model; the local model's run-by-run climb against Claude reference lines; false done claims; cost; an honest "where it trails" panel (held-out defect exam, fresh unseen tasks); caveats in plain words; animation on reveal matching the forge page (bars grow, the line draws), reduced-motion respected; works at phone width and in both themes; refreshed by the daily data refresh; tests that pin the export and the render, and that no host or profile name ships.

1) Hand-written figures in index.html. Likely outcome: fastest to ship; fails because it is stale at the next exam run and breaks T-4842's rule that the landing page holds no figure the build can fill.

2) Client-side JS fetching data/stats.json and drawing at runtime. Likely outcome: flexible animation; fails for readers without JS and adds a second rendering path beside record.py.

3) Build-time SVG from stats.json: extend site/stats.py with a proving export and add a site/proving.py renderer like site/record.py behind a {{proving}} placeholder, animated by forge.js's existing reveal observer and CSS. Likely outcome: one data path, readable without JS, testable like RecordFromData; fails only if the exam records lack a comparable set, which the renderer handles by leaving the section out.

4) A separate site/data/proving.json beside stats.json. Likely outcome: works the same; fails the simplicity test, since stats.json is already the one file the refresh writes and the build reads.

5) do less: a link from the landing page to the existing features/benchmarks.html page, adding its Smith rows there. Likely outcome: half a day less work; fails the request, which asks for the main page itself to show the benchmarks.

Choice 3 (85%): build-time SVG from stats.json through a site/proving.py renderer, the record section's pattern: one data path, readable without JS, testable like RecordFromData.
## Risks and rollback
- Leaking a host or profile name onto a public page: labels from the profile's model id family and size, fail closed, and a test that the built page holds no profile name.
- Overclaiming: single runs on a set tuned on; the page says so and shows the held-out and fresh-seed rows beside it.
- Rollback: the section is one placeholder and one module; reverting the commit removes it.
## Execution prompt
## Steps
1. [ ] stats.py: proving export from research/genesis/exam.jsonl, re-grades collapsed, public model labels, tests first  <- CURRENT
2. [ ] site/proving.py renders the section (pairs, the climb, false done, cost, where local trails), index.html gets the section after the hero, forge.css styles and reveal
3. [ ] refresh stats.json, build, screenshot desktop and phone in both themes, fix what the shots show
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T19:22:23Z created
- 2026-11-26T01:49:32Z batched into T-6610
- 2026-11-27T00:06:16Z unbatched: T-6610 was dropped
- 2026-11-27T00:06:17Z batched into T-7026
- 2026-11-29T11:27:08Z done in T-7026 (batch)
## Follow-ups captured
