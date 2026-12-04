---
id: T-3996
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T19:39:18Z
updated: 2026-11-15T14:53:57Z
base: b9fd56321c020770d4b43da7b03b7e0352921934
verified: strong
base_tree: 54305b6155c1cbe56fcb3b10aac91c8bf04c98b9
lane_stop: merged 2026-11-08T21:27:56Z
lane_verified: cf8a3ec6a78f73a9f7bee5164511cfe7697ef688
---
# Sampo site: clean up the navbar; the features page cleaner, matching the home page and…
## Raw request
> Sampo site: clean up the navbar; the features page cleaner, matching the home page and up to date (user 2026-11-08: 'again, why do I even need to say this')
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] every built page (landing, features, cards, case studies, gallery-free) carries the landing's one header, the trimmed nav, and loads the site fonts — verify with `python3 plugin/tests/run.py test_site_shell`
- [x] the features index reads like the home page: grouped stations, display serif heads, no duplicate side list; the panel page shows the Board pane; Kalevala has a page — verify with `python3 plugin/tests/run.py test_site_shell`
## Non-goals
Redrawing the landing; new charts on the feature pages.
## Approach (options → choice → why)
1) body class forge on every page: one stylesheet, but forge.css also styles .proof, .chart, .side and .moons, which the feature pages use for other things. 2) copy the landing header into layout(): drifts again the next time either changes (the cause this time). 3) move the font faces and the header rules out of forge.css into style.css, unscoped, and build every header from one bar() function the landing template takes too. Choice: 3, one source for the header and the fonts, and a test that every built page has it, so the pages can't drift apart silently again.
## Risks and rollback
## Execution prompt
## Steps
1. [x] move the font faces and the header styles to style.css; one bar() for every page
2. [x] trim NAV to how it works, features, benchmarks, rune, cards, install
3. [x] features index: grouped station rows like the home; feature pages keep the side list
4. [x] update the panel page to the Board pane, add a Kalevala page
5. [x] test_site_shell: header, nav and fonts on every page; every README feature heading has a page
6. [x] screenshots: home, features index, a feature page, phone width, light and dark; self-QA
7. [x] Look at the real surface first (K-C7CA9E): open the real thing the user looks at (the reactor and Jarvis) and record what you see (sampo smoke, sampo shot URL, curl); the earlier cause was wrong or incomplete, so find the cause there before changing anything
## Resume here
## Docs impact
CHANGELOG.md: the site entry; the README and docs need no change, the site reads them
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_site_shell` → exit 0 · Ran 0 tests in 1.0s (0 jobs, 16 at a time; slowest: ; cpu 0.8 s); 6 more green in the cache / OK [ran] [tree eb1174fe72e2] [world 3c28630d6b] (2026-11-08T20:05:53Z)
- (step 2) `python3 plugin/tests/run.py test_site_shell` → exit 0 · Ran 4 tests in 1.7s (1 jobs, 16 at a time; slowest: OneShell 1s; cpu 1.5 s); 2 more green in the cache / OK [ran] [tree eb1174fe72e2] [world 3c28630d6b] (2026-11-08T20:05:55Z)
- (step 3) `python3 plugin/tests/run.py test_site_shell` → exit 0 · Ran 0 tests in 1.0s (0 jobs, 16 at a time; slowest: ; cpu 0.8 s); 6 more green in the cache / OK [ran] [tree eb1174fe72e2] [world 3c28630d6b] (2026-11-08T20:05:56Z)
- (step 4) `python3 plugin/tests/run.py test_site_shell` → exit 0 · Ran 0 tests in 1.0s (0 jobs, 16 at a time; slowest: ; cpu 0.8 s); 6 more green in the cache / OK [ran] [tree eb1174fe72e2] [world 3c28630d6b] (2026-11-08T20:05:57Z)
- (step 5) `python3 plugin/tests/run.py test_site_shell` → exit 0 · Ran 2 tests in 1.2s (1 jobs, 16 at a time; slowest: Features 0s; cpu 0.9 s); 4 more green in the cache / OK [ran] [tree eb1174fe72e2] [world 3c28630d6b] (2026-11-08T20:05:59Z)
- (ac 1) `python3 plugin/tests/run.py test_site_shell` → exit 0 · Ran 4 tests in 1.6s (1 jobs, 16 at a time; slowest: OneShell 1s; cpu 1.4 s); 2 more green in the cache / OK [ran] [tree eb1174fe72e2] [world 3c28630d6b] (2026-11-08T20:06:01Z)
- (ac 2) `python3 plugin/tests/run.py test_site_shell` → exit 0 · Ran 0 tests in 1.0s (0 jobs, 16 at a time; slowest: ; cpu 0.8 s); 6 more green in the cache / OK [ran] [tree eb1174fe72e2] [world 3c28630d6b] (2026-11-08T20:06:02Z)
- (step 6) `sampo shot --frames 1 --width 390,1280 --scheme both --out /tmp/claude-1000/-home-~--claude-foreman/46d2c60e-5e7f-5a7c-8611-d13c130ac8c2/scratchpad/qa7 /tmp/claude-1000/-home-~--claude-foreman/46d2c60e-5e7f-5a7c-8611-d13c130ac8c2/scratchpad/site4/index.html /tmp/claude-1000/-home-~--claude-foreman/46d2c60e-5e7f-5a7c-8611-d13c130ac8c2/scratchpad/site4/features/index.html /tmp/claude-1000/-home-~--claude-foreman/46d2c60e-5e7f-5a7c-8611-d13c130ac8c2/scratchpad/site4/features/kalevala.html /tmp/claude-1000/-home-~--claude-foreman/46d2c60e-5e7f-5a7c-8611-d13c130ac8c2/scratchpad/site4/features/panel.html` → exit 0 · viewport.png / frame-00.png (1 frames 250 ms apart, real time) [ran] [tree eb1174fe72e2] [world 3c28630d6b] (2026-11-08T20:06:27Z)
- `python3 plugin/tests/run.py test_site_shell` → ✗ exit 1 · Ran 6 tests in 3.2s (2 jobs, 16 at a time; slowest: OneShell 1s, Features 0s; cpu 2.9 s) / FAILED (2 classes: test_site_shell.OneShell, test_site_shell.Features) (start tree + this task's tests) [ran] [tree eb1174fe72e2] [world 3c28630d6b] (2026-11-08T20:06:36Z)
- `python3 plugin/tests/run.py test_site_shell` → exit 0 · Ran 0 tests in 1.0s (0 jobs, 16 at a time; slowest: ; cpu 0.8 s); 6 more green in the cache / OK [ran] [tree eb1174fe72e2] [world 3c28630d6b] (2026-11-08T20:06:36Z)
- (step 1) `python3 plugin/tests/run.py test_site_shell test_site test_site_build test_site_sections test_site_landing test_site_hero test_genesis test_site_gallery` → exit 0 · Ran 98 tests in 15.7s (16 jobs, 16 at a time; slowest: GenerationReview 14s, ProofBeforePresentation 13s, Built 10s; cpu 79.6 s); 240 more green in the cache / OK [ran] [tree 110b47c635b5] [world 3c28630d6b] (2026-11-08T20:08:13Z)
- (step 2) `python3 plugin/tests/run.py test_site_shell test_site` → exit 0 · Ran 20 tests in 8.7s (5 jobs, 16 at a time; slowest: Landing 7s, Landing 2s, Built 1s; cpu 36.9 s); 97 more green in the cache / OK [ran] [tree 110b47c635b5] [world 3c28630d6b] (2026-11-08T20:08:26Z)
- (step 3) `python3 plugin/tests/run.py test_site_shell test_site_gallery` → exit 0 · Ran 0 tests in 1.0s (0 jobs, 16 at a time; slowest: ; cpu 0.9 s); 10 more green in the cache / OK [ran] [tree 110b47c635b5] [world 3c28630d6b] (2026-11-08T20:08:28Z)
- (step 4) `python3 plugin/tests/run.py test_site_shell test_site_sections` → exit 0 · Ran 0 tests in 1.0s (0 jobs, 16 at a time; slowest: ; cpu 0.9 s); 26 more green in the cache / OK [ran] [tree 110b47c635b5] [world 3c28630d6b] (2026-11-08T20:08:29Z)
- (step 5) `python3 plugin/tests/run.py test_site_shell` → exit 0 · Ran 0 tests in 0.9s (0 jobs, 16 at a time; slowest: ; cpu 0.8 s); 6 more green in the cache / OK [ran] [tree 110b47c635b5] [world 3c28630d6b] (2026-11-08T20:08:30Z)
- (ac 1) `python3 plugin/tests/run.py test_site_shell` → exit 0 · Ran 4 tests in 1.7s (1 jobs, 16 at a time; slowest: OneShell 1s; cpu 1.5 s); 2 more green in the cache / OK [ran] [tree 110b47c635b5] [world 3c28630d6b] (2026-11-08T20:08:32Z)
- (ac 2) `python3 plugin/tests/run.py test_site_shell` → exit 0 · Ran 0 tests in 1.0s (0 jobs, 16 at a time; slowest: ; cpu 0.8 s); 6 more green in the cache / OK [ran] [tree 110b47c635b5] [world 3c28630d6b] (2026-11-08T20:08:33Z)
- (step 6) `sampo shot --frames 2 --every 600 --width 390,1280 --scheme both --out /tmp/claude-1000/-home-~--claude-foreman/46d2c60e-5e7f-5a7c-8611-d13c130ac8c2/scratchpad/qa9 /tmp/claude-1000/-home-~--claude-foreman/46d2c60e-5e7f-5a7c-8611-d13c130ac8c2/scratchpad/site4/index.html /tmp/claude-1000/-home-~--claude-foreman/46d2c60e-5e7f-5a7c-8611-d13c130ac8c2/scratchpad/site4/features/index.html /tmp/claude-1000/-home-~--claude-foreman/46d2c60e-5e7f-5a7c-8611-d13c130ac8c2/scratchpad/site4/features/kalevala.html /tmp/claude-1000/-home-~--claude-foreman/46d2c60e-5e7f-5a7c-8611-d13c130ac8c2/scratchpad/site4/features/panel.html` → exit 0 · frame-00.png … frame-01.png (2 frames 600 ms apart, real time) / no poster: the page held still [ran] [tree 110b47c635b5] [world 3c28630d6b] (2026-11-08T20:09:15Z)
- (ac 1) `python3 plugin/tests/run.py test_site_shell` → exit 0 · reused: the same command passed on this tree and world at 2026-11-08T20:08:33Z [ran] [tree 110b47c635b5] [world 3c28630d6b] (2026-11-08T20:09:38Z)
- (ac 2) `python3 plugin/tests/run.py test_site_shell` → exit 0 · reused: the same command passed on this tree and world at 2026-11-08T20:08:33Z [ran] [tree 110b47c635b5] [world 3c28630d6b] (2026-11-08T20:09:38Z)
- (audit intent) `self review in the main thread (the budget gate refused a reviewer subagent): read the whole diff per lens, rebuilt the site, shot index, features index, Kalevala, panel and benchmarks at 390 and 1280 in light and dark, design lint clean` → the request was a cleaner navbar and a features page that matches the home page and is current; the nav went from 11 links to 6 plus GitHub, every page now carries the landing's one header and its fonts, the index uses the landing's engraved head and numbered stations, Kalevala got a page and the panel page shows the Board, the pane and Smith as they are now [tree 110b47c635b5] (2026-11-08T20:09:38Z)
- (audit edge) `self review in the main thread (the budget gate refused a reviewer subagent): read the whole diff per lens, rebuilt the site, shot index, features index, Kalevala, panel and benchmarks at 390 and 1280 in light and dark, design lint clean` → 320, 360 and 390 px headers measured with no overlap (test_site.Header); a closed Sections menu kept its list's boxes and read as overlapping, fixed with display none; the side list opened short under its sticky parent, fixed with rects; README pictures carry no content hash, accepted at the host's 600 s cache [tree 110b47c635b5] (2026-11-08T20:09:38Z)
- (audit maintainer) `self review in the main thread (the budget gate refused a reviewer subagent): read the whole diff per lens, rebuilt the site, shot index, features index, Kalevala, panel and benchmarks at 390 and 1280 in light and dark, design lint clean` → GROUPS moved to build.py so pages.py imports it and layout needs no late import (the tests load build by path); test_site_shell fails on a second site header, a font token with no face, a page in no group or two, and a README feature with no page [tree 110b47c635b5] (2026-11-08T20:09:38Z)
- (audit design) `self review in the main thread (the budget gate refused a reviewer subagent): read the whole diff per lens, rebuilt the site, shot index, features index, Kalevala, panel and benchmarks at 390 and 1280 in light and dark, design lint clean` → one left edge per group (the numeral hangs in its own column), the side strip fades at its cut ends and centres the current page, the menu's drop animation uses the stage duration token inside the motion block [tree 110b47c635b5] (2026-11-08T20:09:38Z)
- (audit design) `rebuilt and shot at 390 and 1280, light and dark` → one header on every page, grouped index, no overlap [tree 110b47c635b5] (2026-11-08T20:14:08Z)
- (audit design) `rebuilt and shot at 390 and 1280, light and dark` → one header on every page, grouped index, no overlap [tree 110b47c635b5] (2026-11-08T20:16:26Z)
- (step 1) `python3 plugin/tests/run.py test_site_shell` → exit 0 · Ran 2 tests in 8.5s (1 jobs, 8 at a time; slowest: Features 0s; cpu 4.8 s); 4 more green in the cache / OK [ran] [tree 7789770d9a6c] [world c30dcdb9a4] (2026-11-15T14:34:18Z)
- (step 7) `sampo shot --frames 1 --width 390,1280 --scheme dark --out /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/shot3996 /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/site3996/index.html /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/site3996/features/index.html /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/site3996/features/guard.html` → exit 0 · viewport.png / frame-00.png (1 frames 250 ms apart, real time) [ran] [tree 7789770d9a6c] [world c30dcdb9a4] (2026-11-15T14:37:09Z)
- (audit intent) `self: merged by a train on 2026-11-08 after intent, edge, maintainer and design audits; today rebuilt the site from trunk and shot the home page, the features index and the Ward page at 390 and 1280 in dark, and looked at three of the shots: one header and the trimmed nav on each, serif heads, grouped index, nothing cut or overlapping outside the home page's entrance animation at its first frame; test_site_shell green` → the ask was one consistent shell across the site's pages; the shots show it on the real built pages. The concern linked to this task (K-C7CA9E, 'consistent, updated UI') names the reactor and Jarvis as its surface, which is another project's UI: this task does not answer it and the concern stays open [tree 7789770d9a6c] (2026-11-15T14:38:02Z)
- (audit edge) `self: merged by a train on 2026-11-08 after intent, edge, maintainer and design audits; today rebuilt the site from trunk and shot the home page, the features index and the Ward page at 390 and 1280 in dark, and looked at three of the shots: one header and the trimmed nav on each, serif heads, grouped index, nothing cut or overlapping outside the home page's entrance animation at its first frame; test_site_shell green` → phone width keeps the header in one row with a Sections menu; the features index at 1280 is three columns with no duplicate side list [tree 7789770d9a6c] (2026-11-15T14:38:02Z)
## Log
- 2026-11-08T19:39:18Z created
- 2026-11-08T19:44:48Z set tier=M
- 2026-11-08T19:44:52Z planned: it has criteria and steps
- 2026-11-08T19:45:12Z lane: ~/.claude/foreman.lanes/T-3996 on foreman/T-3996
- 2026-11-08T20:05:53Z start point recorded late (no focus had kept one): its diff starts at 5498b80
- 2026-11-08T20:09:15Z scope: plugin/tests/test_docs.py, test_genesis.py, test_site_gallery.py and test_site_hero.py change because the build now reads docs/assets pictures and every page uses the one header placeholder; CHANGELOG.md for the release notes
- 2026-11-08T20:14:00Z done
- 2026-11-08T20:14:03Z committed fc80cfde8 (19 files)
- 2026-11-08T21:27:56Z merged foreman/T-3996 in merge train
- 2026-11-08T21:27:59Z lane removed: ~/.claude/foreman.lanes/T-3996
- 2026-11-08T21:31:57Z verified: the full suite is green on ef69471fa, which contains cf8a3ec6a
- 2026-11-14T22:49:58Z reported again on 2026-11-08T21:50:17Z (K-C7CA9E, said 3x: consistent, updated UI); the earlier cause was wrong or incomplete; earlier fix: none found in git log
- 2026-11-15T14:53:57Z done
## Follow-ups captured
## Why not caught
no test compared the built pages' headers or fonts to the landing's; test_site_shell does now
## Lessons
- A site with two page shells drifts: the feature pages had their own header and never loaded the landing's fonts for months; one header function and a test comparing every built page's header to the landing's keep it one site
## Files touched
- plugin/tests/test_docs.py
- plugin/tests/test_site.py
- plugin/tests/test_site_build.py
- plugin/tests/test_site_gallery.py
- plugin/tests/test_site_hero.py
- site/forge.css
- site/forge.js
- site/genesis/genesis.css
- site/genesis/genesis.js
- site/genesis/index.html
- site/index.html
- site/sections.css
- site/site.js
- site/style.css
