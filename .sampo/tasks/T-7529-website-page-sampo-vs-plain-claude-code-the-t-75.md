---
id: T-7529
type: FEATURE
tier: M
status: active
priority: normal
scope: [site/pages.py, site/build.py, site/data]
depends_on: [T-7521]
source: user
created: 2026-11-28T00:19:58Z
updated: 2026-12-04T00:22:41Z
asked: verbatim
builder: 2026-12-03T06:05:49Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/wf_315d858f-8c5-115
lane_branch: worktree-wf_315d858f-8c5-115
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
predict_minutes: 43
predict_attempts: 1
plan0_at: 2026-12-03T08:02:50Z
plan0_scope: [site/pages.py, site/build.py, site/data]
lane_started: 2026-12-03T08:06:55Z
reviewed_tip: db7d0c380da0f772a64814087a967a9195d6ee24
ptier: normal
ptier_why: claimed M; 4 files; 430 changed lines; no linked test for site/build.py, site/data/native-bench.json, site/pages.py
accepted_tip: db7d0c380da0f772a64814087a967a9195d6ee24
accepted_at: 1796343761.9
---
# Website page "Sampo vs plain Claude Code": the T-7521 benchmark (5 landed tasks, runner…
## Raw request
> FEATURE: Website page "Sampo vs plain Claude Code": the T-7521 benchmark (5 landed tasks, runner + pilot vs plain Claude Code on Opus 5.5 high) per task: cost in USD both arms with Sampo split into builder, fixer, reviewer; active minutes and elapsed hours; landed tests passed (fail-to-pass, pass-to-pass); the blind judge's scores and winner with its one-line why; totals and the cost ratio. Data from ~/.cache/claude-ops/native2/priced.json copied to site/data/native-bench.json at build, never typed into the page. Honest: where plain Claude Code won on quality it says so, plus the method and caveats (prices, judge, hidden tests). Charts per the data-viz reference, both themes, phone width. @site/pages.py @site/build.py @site/data
> CONTEXT: the user's words (2026-11-27): "can you compare against regular claude code without sampo for actual tasks sampo has done? so we know the exact difference? not including you or your subagents, only the runner and pilot, since that's what sampo is now, and only do about 5, etc.and put it on the website, and actually, redo the entire website to match the modern glass look of the platform that will be built, and update every single doc page and everything to be accurate, and concise, etc. beautiful diagrams, etc."
> MUST: every number on the page comes from site/data/native-bench.json; a test fails the build when a figure on the page differs from the file
> MUST: model names appear only as family and size, no user, host or path strings
> DONE-WHEN: the page builds and its numbers match the data file :: python3 plugin/tests/run.py test_site
## Interpretation
Reading 1 (chosen): add ONE new feature page, slug 'native-bench', titled 'Sampo vs plain Claude Code', in site/pages.py PAGES (and in a GROUPS entry in site/build.py, group 'The record'), whose charts read a committed copy site/data/native-bench.json (copied from the public-safe T-7521 file; build.py loads it into stats['native_bench'] the way it loads bench.json); a new test class NativeBenchPage in plugin/tests/test_site.py fails when any figure on the rendered page differs from the file. Reading 2 (ruled out): also redo the whole site's glass look and update every doc page; that is the user's separate request in the same quote, cross-cutting and not in this task's @site/pages.py @site/build.py @site/data scope or DONE-WHEN. Reading 3 (ruled out): copy from ~/.cache at build time; CI and other machines have no such path, so the file is committed (it holds no paths or user strings) and a refresh is one cp.
## Assumptions (confidence)
## Acceptance criteria
- [ ] Honest: where plain Claude Code won on quality the page says so (4 of 5 judge wins, mean score 8.0 against 5.8), and it shows the method and every caveat from the data file — verify with `python3 plugin/tests/run.py test_site -k NativeBenchPage.test_page_says_plain_claude_code_won_and_shows_method_and_caveats`
- [ ] The landed tests passed row of every task shows fail-to-pass and pass-to-pass green over total from the data file (for example 8 of 10 and 229 of 229 for T-6239) — verify with `python3 plugin/tests/run.py test_site -k NativeBenchPage.test_landed_tests_passed_figures_match_data`
- [ ] The page 'native-bench' builds and every per-task and total figure on it (USD both arms, builder/fixer/reviewer split, minutes, hours, tests, scores, ratio, winners) equals site/data/native-bench.json, and a changed figure in the data changes the page — verify with `python3 plugin/tests/run.py test_site -k NativeBenchPage`
- [ ] The page names no user, host or path strings and shows models only as family and size, the page sits in a features-index group, and the full site build passes — verify with `python3 plugin/tests/run.py test_site_shell test_site_build`
## Non-goals
## Approach (options → choice → why)
Option 1: hand-write HTML with the numbers typed in pages.py. likely outcome: drifts from the data and breaks the MUST. Option 2: use-what-exists: build.py helpers pairs() (two bars per row, Sampo vs Claude Code), tiles(), table(), hbars() plus the page-dict shape (slug, nav, title, desc, lede, blocks of ('text'|'chart', ...)) with chart functions taking the stats dict, exactly how the benchmarks page does it; the chart function _native_bench(s) reads s['native_bench'] and renders tiles (total USD both arms, ratio, judge wins, mean scores), a pairs() cost chart per task, a table (task, Sampo builder/fixer/reviewer USD, native USD, active min, elapsed h, f2p/p2p green over total, judge scores, winner, one-line why via esc), a plain-words honesty text derived from judge_wins (plain Claude Code won 4 of 5 on quality, mean 8.0 vs 5.8), then method and caveats rendered from the file's own method and caveats lists. likely outcome: small, both themes and phone width inherited from existing helpers. Option 3: do-less: link to the research note only. fails if: the page and per-task figures do not exist. Option 4: new bespoke SVG charts. fails if: more code than needed, off the data-viz reference that pairs()/hbars() already follow. Choice 2 (85%): reuses proven helpers, keeps every figure data-driven and testable.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_site_build.py, plugin/tests/test_small_cards.py, CHANGELOG.md, site/style.css, plugin/tests/test_site_sections.py; past FIXes T-7302.
## Execution prompt
## Steps
1. [x] Test first: add class NativeBenchPage to plugin/tests/test_site.py: load site/data/native-bench.json; render pages.PAGES' 'native-bench' page with build.render_page(page, {'native_bench': data}, pages.PAGES); assert each case's usd, builder/fixer/reviewer usd, active_min, elapsed_h, f2p/p2p counts, scores, winner, totals.ratio and judge_wins appear in the html; mutate one figure in a copy and assert the html changes; assert no '/home', '~/' or host strings; assert the page text says plain Claude Code won on quality when judge_wins.native > judge_wins.sampo. Run it red.
2. [ ] Copy ~/.cache/claude-ops/native2/native-bench.json to site/data/native-bench.json (grep it for paths first: none today). In site/build.py build(): load it into stats['native_bench'] when the file exists (like bench.json), and add 'native-bench' to the 'The record' tuple in GROUPS.  <- CURRENT
3. [x] In site/pages.py add _native_bench(s) using tiles, pairs, table and the file's method and caveats lists, and the PAGES entry {slug 'native-bench', nav 'Sampo vs Claude Code', title, desc, lede, blocks: text honesty summary, chart, text method and caveats}; say plainly where plain Claude Code won on quality. Run test_site -k NativeBenchPage green, then test_site_shell, test_site_build and test_site_claims; fix any count or nav test the new page shifts (page counts, README/docs mentions the claims tests require).
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_site -k NativeBenchPage.test_page_says_plain_claude_code_won_and_shows_method_and_caveats` → ✗ exit 1 · run.py: no test matches test_site with -k NativeBenchPage.test_page_says_plain_claude_code_won_and_shows_method_and_caveats [ran] [world c30dcdb9a4] (2026-12-03T06:05:00Z)
- (ac 2) `python3 plugin/tests/run.py test_site -k NativeBenchPage.test_landed_tests_passed_figures_match_data` → ✗ exit 1 · run.py: no test matches test_site with -k NativeBenchPage.test_landed_tests_passed_figures_match_data [ran] [world c30dcdb9a4] (2026-12-03T06:05:00Z)
- (ac 3) `python3 plugin/tests/run.py test_site -k NativeBenchPage` → ✗ exit 1 · run.py: no test matches test_site with -k NativeBenchPage [ran] [world c30dcdb9a4] (2026-12-03T06:05:00Z)
- (ac 3) `cd ~/.claude/foreman/.claude/worktrees/wf_315d858f-8c5-115 && nice -n 15 python3 plugin/tests/run.py test_site -k NativeBenchPage 2>&1 | tail -15` → exit 0 · Ran 7 tests in 5.5s (1 jobs, 16 at a time; slowest: NativeBenchPage 0s; cpu 1.9 s) / OK [ran] [tree 4a0e2028ce60] [world c30dcdb9a4] (2026-12-03T14:14:32Z)
- (step 3) `cd ~/.claude/foreman/.claude/worktrees/wf_315d858f-8c5-115 && nice -n 15 python3 plugin/tests/run.py test_site -k NativeBenchPage 2>&1 | tail -15` → exit 0 · Ran 7 tests in 5.5s (1 jobs, 16 at a time; slowest: NativeBenchPage 0s; cpu 1.9 s) / OK [ran] [tree 4a0e2028ce60] [world c30dcdb9a4] (2026-12-03T14:14:32Z)
- (ac 4) `cd ~/.claude/foreman/.claude/worktrees/wf_315d858f-8c5-115 && nice -n 15 python3 plugin/tests/run.py test_site_shell test_site_build 2>&1 | tail -15` → exit 0 · Ran 58 tests in 101.2s (23 jobs, 16 at a time; slowest: CardsPage 17s, CardsExport.test_the_cli_exports_the_store_and_refuses_a_store_with_no_cards 11s, Landing 5s; cpu 44.2 s; waited 67 s of 101 s wall for a slot (66%), 635 s summed over jobs; left free slots to others: a priority run 6 s of 101 s wall) / OK [ran] [tree 4a0e2028ce60] [world c30dcdb9a4] (2026-12-03T14:16:15Z)
- (step 1) `cd ~/.claude/foreman/.claude/worktrees/wf_315d858f-8c5-115 && nice -n 15 python3 plugin/tests/run.py test_site_shell test_site_build 2>&1 | tail -15` → exit 0 · Ran 58 tests in 101.2s (23 jobs, 16 at a time; slowest: CardsPage 17s, CardsExport.test_the_cli_exports_the_store_and_refuses_a_store_with_no_cards 11s, Landing 5s; cpu 44.2 s; waited 67 s of 101 s wall for a slot (66%), 635 s summed over jobs; left free slots to others: a priority run 6 s of 101 s wall) / OK [ran] [tree 4a0e2028ce60] [world c30dcdb9a4] (2026-12-03T14:16:15Z)
- (audit intent) `builder self-review at tip db7d0c380d; lead check: trunk merged, criteria and repo-shape re-run in the lane` → NativeBenchPage 7 ok; test_site_shell test_site_build 58 ok; page and wiring match all four criteria [tree 4a0e2028ce60] (2026-12-03T14:16:30Z)
- (audit adversary) `builder self-review at tip db7d0c380d; lead check: trunk merged, criteria re-run in the lane` → adversary: read diff of site/pages.py and build.py: static page, every data string passes esc(), no guard code touched, no paths or hosts in data file; no secfindings section [tree 4a0e2028ce60] (2026-12-03T14:16:30Z)
- (audit edge) `builder self-review at tip db7d0c380d; lead check: trunk merged, criteria re-run in the lane` → edge: missing data file yields empty page without error, None figures print not recorded, changed figure changes page (tested) [tree 4a0e2028ce60] (2026-12-03T14:16:31Z)
- (audit intent) `builder self-review at tip db7d0c380d; lead check: trunk merged (already up to date), criteria and repo-shape re-run in the lane` → NativeBenchPage 7 tests OK; test_site_shell+test_site_build 58 OK; test_docs test_left_out test_fast_equiv 167 OK; page numbers read from site/data/native-bench.json, honest about plain Claude Code winning [tree 4a0e2028ce60] (2026-12-04T00:22:32Z)
- (audit adversary) `builder self-review at tip db7d0c380d; lead check: trunk merged, criteria and repo-shape re-run in the lane` → diff touches only site/pages.py, site/build.py, site/data/native-bench.json, test_site.py; no guard code; data file grepped clean of paths, hosts, names; all strings html-escaped via esc() [tree 4a0e2028ce60] (2026-12-04T00:22:32Z)
- (audit edge) `builder self-review at tip db7d0c380d; lead check: trunk merged, criteria and repo-shape re-run in the lane` → missing data file leaves page empty via _native() None; None values render as not recorded; a mutated figure changes the page (tested) [tree 4a0e2028ce60] (2026-12-04T00:22:32Z)
## Log
- 2026-11-28T00:19:58Z created
- 2026-11-28T00:20:19Z set depends_on=['T-7521']
- 2026-11-28T00:38:50Z data: ~/.cache/claude-ops/native2/native-bench.json (public-safe: family+size model names, no paths) is the page's data; copy it to site/data/native-bench.json. Research note native-bench-2026-11-27 has the table, judge notes and caveats
- 2026-12-03T06:05:49Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-7529.builder.md
- 2026-12-03T08:02:50Z focused
- 2026-12-03T08:02:50Z predicted from its closes: 43 min, 1 attempt(s)
- 2026-12-03T08:04:36Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8426 [FEATURE L, planned, 3 steps] Batch: Redo every page of the website (site/: …; Every doc page accurate and concise, wi…; More UI like the user's reel…
- T-6814 [FEATURE L, blocked, 8 steps] Batch: `sampo card why-not "<task>" NAME` expl…; `sampo codemod rename` is symbol-aware …; A "wrap" card is a manifest …
- research native-bench-2026-11-27: Five tasks Sampo landed. Sampo arm: the runner's headless builder plus the pilot's reviewer and fixer, as they ran (lane transcripts an…
- decision 2026-11-28: [costly] Native arm of the 5-task benchmark: plain Claude Code on Opus 5.5 at high effort (the user's own default), safe mode, given the same pre-wo…
- likely tests for the scope: plugin/tests/test_bench_hooks.py, plugin/tests/test_design_gates.py, plugin/tests/test_design_lint.py, plugin/tests/test_design_sprint.py, plugin/tests/test_docs.py, plugin/tests/test_doctor.py, plug…
