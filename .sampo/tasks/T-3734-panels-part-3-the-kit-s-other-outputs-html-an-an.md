---
id: T-3734
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: [T-3662]
source: user
created: 2026-11-07T22:15:18Z
updated: 2026-11-22T23:47:36Z
base_note: Calibration: this plan states Choice 75% where FEATURE M closes (760) held on the first finish 95% of the time: 20 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
rival_at: 2026-11-18T20:14:05Z
rival_split: true
builder_model: haiku
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-18T20:14:40Z
plan0_scope: []
lane_stop: merged 2026-11-22T08:00:17Z
reviewed_tip: 64f1320139c5df5f93c80d44b2294597865e8ffd
accepted_at: 1795322405.2
verified: strong
unproven: [docs]
---
# panels part 3: the kit's other outputs: --html, an animated board page (packets along flows, drifting clusters, a globe that turns; reduced motion still; an optional JSON feed for live data), and --term, the same panels for terminals as true-colour half-block and braille ANSI for TUIs and panes
## Raw request
> panels part 3: the kit's other outputs: --html, an animated board page (packets along flows, drifting clusters, a globe that turns; reduced motion still; an optional JSON feed for live data), and --term, the same panels for terminals as true-colour half-block and braille ANSI for TUIs and panes
## Interpretation
Reading 1 (chosen): two output modes of sampo panels render, --html (one self-contained animated page) and --term (ANSI at a given width), both from the kit SVG. Reading 2 (ruled out): redraw all 13 kinds in JS and a cell canvas, because three drawing sources drift.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo panels render SPEC --html writes one self-contained page whose panels animate at 30 fps or less and stop under reduced motion, and takes a feed URL for live numbers — verify with `python3 plugin/tests/run.py test_panels_html test_panels`
- [x] sampo panels render SPEC --term writes ANSI for a given width, half-block fills and braille dots and lines, readable at 80 and 160 columns — verify with `python3 plugin/tests/run.py test_panels_term test_panels`
## Non-goals
## Approach (options → choice → why)
1) use what exists: new modules plugin/lib/sampo/panelhtml.py and panelterm.py (T-3733 owns panels.py/test_panels.py, so only a few-line dispatch is added to cmd_panels for --html/--term); packet() in plugin/cards/_lib/panelkit.py (line 161) gains data attributes so one script moves packets along their bezier (30 fps cap, none under prefers-reduced-motion, optional --feed URL polled for numbers); globe and cluster get a marked group the script rotates or drifts; --term rasterizes the kit SVG shapes (rect, circle, line, path, ellipse) to a pixel grid, packs to half-block and braille cells through smithterm colour_depth, text printed as real text. likely outcome: one drawing source, tests in new test_panels_html.py and test_panels_term.py; fails if: the shape rasterizer misses an SVG element the kinds emit, so every kind is rendered in a test and any unknown element fails loudly. 2) do less: --html as the static SVG sheet in a page with CSS-only motion and --term as a text table; likely outcome: tiny, no kit change; fails if: no packets along flows, no feed, and --term loses the pictures the request asks for. 3) rewrite each kind in JS and a cell canvas; fails if: 13 kinds in three codebases drift from the cards. Choice 1 (75%): new modules keep T-3733 conflict-free, one source for pictures.
## Risks and rollback
Blast radius (sampo graph blast): unknown, no co-change history for plugin/cards/_lib/panelkit.py.
## Execution prompt
## Steps
1. [x] failing tests for html and term
2. [x] html: the SVG panels plus a small animation script
3. [x] term: a pixel canvas to half-block and braille cells
4. [x] QA screenshots of both outputs
## Resume here
<!-- auto -->
- 2026-11-18T20:53:35Z step 4/4: QA screenshots of both outputs
- git: worktree-wf_43a69be9-7e0-2; 7 uncommitted: plugin/cards/_lib/panelkit.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/panels.py, plugin/lib/sampo/panelhtml.py, plugin/lib/sampo/panelterm.py, plugin/tests/test_panels_html.py, plugin/tests/test_panels_term.py
- touched since last checkpoint: plugin/lib/sampo/panelterm.py, plugin/lib/sampo/panelhtml.py, .fm-scratch/qa.sh
## Docs impact
MASTER.md (fmpanelhtml and fmpanelterm bullets); docs/map/files-lib-3.md (two new lines).
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_panels_html test_panels_term` → ✗ exit 1 (never ran: no tests ran) · Ran 0 tests in 5.4s (1 jobs, 8 at a time; slowest: loader._FailedTest 0s; cpu 4.3 s) / FAILED (1 classes: unittest.loader._FailedTest) [ran] [tree e94566f0f0a5] [world c30dcdb9a4] (2026-11-18T20:23:36Z)
- (ac 1) `python3 plugin/tests/run.py test_panels_term test_panels_html test_panels` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 570 s [ran] [tree c98ae311f27e] [world c30dcdb9a4] (2026-11-18T20:43:13Z)
- (ac 2) `python3 plugin/tests/run.py test_panels_term test_panels_html test_panels` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 570 s [ran] [tree c98ae311f27e] [world c30dcdb9a4] (2026-11-18T20:43:13Z)
- (step 2) `python3 plugin/tests/run.py test_panels_html` → exit 0 · Ran 14 tests in 415.5s (3 jobs, 8 at a time; slowest: Browser 15s, Cli 1s, Page 0s; cpu 20.9 s; waited 404 s of 416 s wall for a slot (97%), 705 s summed over jobs; left free slots to others: a priority run 1 s of 416 s wall) / OK [ran] [tree 3f5abf2ef7bb] [world c30dcdb9a4] (2026-11-18T20:52:50Z)
- (step 3) `python3 plugin/tests/run.py test_panels_term` → exit 0 · Ran 2 tests in 12.7s (1 jobs, 8 at a time; slowest: Cli 1s; cpu 6.9 s); 11 more green in the cache / OK [ran] [tree 3f5abf2ef7bb] [world c30dcdb9a4] (2026-11-18T20:53:06Z)
- (step 4) `bash .fm-scratch/shots.sh` → exit 0 · -rw-r--r-- 1 chase chase 260561 Nov 18 14:55 .fm-scratch/page.png / -rw-r--r-- 1 chase chase 249967 Nov 18 14:55 .fm-scratch/term160.png [ran] [tree 3f5abf2ef7bb] [world c30dcdb9a4] (2026-11-18T20:55:27Z)
- (ac 1) `python3 plugin/tests/run.py test_panels_html test_panels` → exit 0 · Ran 13 tests in 893.2s (10 jobs, 8 at a time; slowest: Project.test_both_pass_works_check_rendered 35s, Browser 16s, Cards 2s; cpu 44.2 s; waited 865 s of 893 s wall for a slot (97%), 4092 s summed over jobs); 34 more green in the cache / OK [ran] [tree 21cb94a17f32] [world c30dcdb9a4] (2026-11-18T21:10:56Z)
- (ac 2) `python3 plugin/tests/run.py test_panels_term test_panels` → exit 0 · Ran 8 tests in 483.5s (4 jobs, 8 at a time; slowest: Browser 15s, Cards 9s, Cli 1s; cpu 23.1 s; waited 460 s of 484 s wall for a slot (95%), 883 s summed over jobs); 39 more green in the cache / OK [ran] [tree 21cb94a17f32] [world c30dcdb9a4] (2026-11-18T21:19:07Z)
- (step 2) `cd ~/.claude/foreman/.claude/worktrees/wf_43a69be9-7e0-2 && python3 plugin/tests/run.py test_panels_html test_panels_term` → exit 0 · Ran 0 tests in 4.1s (0 jobs, 8 at a time; slowest: ; cpu 2.4 s); 32 more green in the cache / OK [ran] [tree 5594a56bf914] [world c30dcdb9a4] (2026-11-18T22:44:37Z)
- (audit intent) `Read the diff and both criteria against panelhtml.py, panelterm.py, panels dispatch and cli flags` → ok: both criteria met (hashed-CSP page, 30 fps cap, still under reduced motion, --feed, --term widths 20-400 with half blocks, braille, text); nits only [tree 5594a56bf914] (2026-11-18T22:45:19Z)
- (audit adversary) `Followed spec text to the terminal (_cells), page (escape, CSP, feed_url regex, json.dumps), fetch (redirect error, credentials omit), file write (write_atomic, private_hits); tests added for private text, control chars, DOCTYPE, markup stat, oversize, 302` → ok: no input escaped script or CSP; ESC/C1/bidi become '?'; DOCTYPE refused; remaining lows (1 MB cap after read, hidden-tab polling) are not security breaks [tree 5594a56bf914] (2026-11-18T22:45:20Z)
- (audit edge) `Walked width 0/neg/over 400, piped/TERM unset, file:// feed, hidden tab, feed failures, concurrent writes` → low only: --width 0 means unset, colour to pipes, hidden-tab polling, sheet ignores new flags; none blocks landing [tree 5594a56bf914] (2026-11-18T22:45:21Z)
- (audit operator) `Checked MASTER.md, docs map, shims, no install or hook path touched, feed poll cost` → ok: no further doc edit; feed poll 12 req/min per open page noted [tree 5594a56bf914] (2026-11-18T22:45:21Z)
- (audit maintainer) `Compared tests to behaviours, dupes, dead code` → gaps found (private-text, sanitiser, feed limits tests) fixed in commit 156b9b8e2; backoff escalation to 60 s untested [tree 5594a56bf914] (2026-11-18T22:45:21Z)
- (ac 1) `python3 plugin/tests/run.py test_panels_html test_panels` → ✗ exit 1 · Ran 49 tests in 28.9s (16 jobs, 16 at a time; slowest: Browser 24s, Project.test_both_pass_works_check_rendered 13s, Cards 4s; cpu 66.4 s); 28 more green in the cache / FAILED (2 classes: test_panels_term.Look, test_panels_term.Width) [ran] [tree fa17f31e4dbd] [world c30dcdb9a4] (2026-11-22T01:48:06Z)
- (ac 2) `python3 plugin/tests/run.py test_panels_term test_panels` → ✗ exit 1 · Ran 13 tests in 6.1s (3 jobs, 16 at a time; slowest: Look 1s, Render 1s, Width 1s; cpu 7.6 s); 89 more green in the cache / FAILED (2 classes: test_panels_term.Look, test_panels_term.Width) [ran] [tree fa17f31e4dbd] [world c30dcdb9a4] (2026-11-22T01:48:06Z)
- (step 1) `python3 plugin/tests/run.py test_panels_html test_panels_term` → ✗ exit 1 · Ran 8 tests in 3.1s (2 jobs, 16 at a time; slowest: Look 1s, Width 1s; cpu 3.7 s); 24 more green in the cache / FAILED (2 classes: test_panels_term.Look, test_panels_term.Width) [ran] [tree fa17f31e4dbd] [world c30dcdb9a4] (2026-11-22T01:48:06Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree fa17f31e4dbd] [world c30dcdb9a4] (2026-11-22T01:48:06Z)
- (ac 1) `python3 plugin/tests/run.py test_panels_html test_panels` → ✗ exit 1 · Ran 90 tests in 47.5s (24 jobs, 16 at a time; slowest: Browser 24s, Project.test_both_pass_works_check_rendered 23s, Cards.test_a_card_draws_the_pair_and_its_generator_names_a_deep_bad_field 7s; cpu 58.7 s; waited 12 s of 47 s wall for a slot (25%), 115 s summed over jobs) / FAILED (2 classes: test_panels_term.Look, test_panels_term.Width) [ran] [tree fde86782024e] [world c30dcdb9a4] (2026-11-22T02:39:47Z)
- (ac 2) `python3 plugin/tests/run.py test_panels_term test_panels` → ✗ exit 1 · Ran 10 tests in 18.7s (4 jobs, 16 at a time; slowest: Look 2s, Width 2s, Seam 1s; cpu 13.3 s); 80 more green in the cache / FAILED (2 classes: test_panels_term.Look, test_panels_term.Width) [ran] [tree fde86782024e] [world c30dcdb9a4] (2026-11-22T02:39:47Z)
- (step 1) `python3 plugin/tests/run.py test_panels_html test_panels_term` → ✗ exit 1 · Ran 13 tests in 17.1s (3 jobs, 16 at a time; slowest: Look 3s, Cli 3s, Width 2s; cpu 12.2 s); 19 more green in the cache / FAILED (2 classes: test_panels_term.Look, test_panels_term.Width) [ran] [tree fde86782024e] [world c30dcdb9a4] (2026-11-22T02:39:47Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree fde86782024e] [world c30dcdb9a4] (2026-11-22T02:39:47Z)
- (audit adversary) `fm-reviewer (Sonnet) read each merge's net change on trunk foreman/build on 2026-11-21 (read-only; no test runs), lenses as named per task` → approve: panel html escapes all text, the feed URL is pattern-checked and JSON-embedded, script and style pinned by sha256 under default-src none, fetch limited to the feed origin with credentials omit and redirect error, feed text written via textContent [tree 7f18b1f144a7] (2026-11-22T03:50:39Z)
- (ac 1) `python3 plugin/tests/run.py test_panels_html test_panels` → ✗ exit 1 · Ran 90 tests in 38.2s (24 jobs, 16 at a time; slowest: Browser 24s, Project.test_both_pass_works_check_rendered 17s, Cards.test_a_card_draws_the_pair_and_its_generator_names_a_deep_bad_field 5s; cpu 60.9 s) / FAILED (2 classes: test_panels_term.Look, test_panels_term.Width) [ran] [tree 7f18b1f144a7] [world c30dcdb9a4] (2026-11-22T03:56:49Z)
- (ac 2) `python3 plugin/tests/run.py test_panels_term test_panels` → ✗ exit 1 · Ran 28 tests in 16.5s (6 jobs, 16 at a time; slowest: Cards.test_a_card_draws_the_pair_and_its_generator_names_a_deep_bad_field 6s, Look 2s, Width 2s; cpu 15.3 s); 62 more green in the cache / FAILED (2 classes: test_panels_term.Look, test_panels_term.Width) [ran] [tree 7f18b1f144a7] [world c30dcdb9a4] (2026-11-22T03:56:49Z)
- (step 1) `python3 plugin/tests/run.py test_panels_html test_panels_term` → ✗ exit 1 · Ran 14 tests in 9.8s (4 jobs, 16 at a time; slowest: Look 1s, Width 1s, Cli 1s; cpu 8.5 s); 18 more green in the cache / FAILED (2 classes: test_panels_term.Look, test_panels_term.Width) [ran] [tree 7f18b1f144a7] [world c30dcdb9a4] (2026-11-22T03:56:49Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 7f18b1f144a7] [world c30dcdb9a4] (2026-11-22T03:56:49Z)
- (ac 1) `python3 plugin/tests/run.py test_panels_html test_panels` → ✗ exit 1 · Ran 65 tests in 55.4s (24 jobs, 16 at a time; slowest: Project.test_both_pass_works_check_rendered 31s, Browser 25s, Cards.test_a_card_draws_the_pair_ … s of 55 s wall for a slot (14%), 74 s summed over jobs); 25 more green in the cache / FAILED (5 classes: test_panels_term.Look.test_fills_are_true_colour_half_blocks_and_thin_lines_braille, test_panels_term.Width.test_every_kind_fills_exactly_the_width_at_80_and_160, test_panels_term.Look.test_titles_labels_and_stats_are_real_text, test_panels_term.Width.test_a_second_run_is_identical, test_panels_term.Look.test_the_depth_follows_the_terminal) [ran] [tree e0d9dc26db2b] [world c30dcdb9a4] (2026-11-22T04:36:38Z)
- (ac 2) `python3 plugin/tests/run.py test_panels_term test_panels` → ✗ exit 1 · Ran 21 tests in 20.4s (5 jobs, 16 at a time; slowest: Cli 3s, Look 2s, Width 2s; cpu 14.6 s); 69 more green in the cache / FAILED (2 classes: test_panels_term.Look, test_panels_term.Width) [ran] [tree e0d9dc26db2b] [world c30dcdb9a4] (2026-11-22T04:36:38Z)
- (step 1) `python3 plugin/tests/run.py test_panels_html test_panels_term` → ✗ exit 1 · Ran 17 tests in 15.3s (4 jobs, 16 at a time; slowest: Look 2s, Width 2s, Cli 1s; cpu 11.8 s); 15 more green in the cache / FAILED (2 classes: test_panels_term.Look, test_panels_term.Width) [ran] [tree e0d9dc26db2b] [world c30dcdb9a4] (2026-11-22T04:36:38Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree e0d9dc26db2b] [world c30dcdb9a4] (2026-11-22T04:36:38Z)
- (audit intent) `main thread read fix commit 64f132013 (panelhtml.py play and poll, the new Page and Browser tests) against the 2026-11-22 close review` → approve: SMIL panels pause and rewind with the rAF motion under reduced motion or a hidden tab; the terminal crash is T-5552's, landing next [tree e47008fd62fd] (2026-11-22T04:40:03Z)
- (audit adversary) `main thread read fix commit 64f132013 (panelhtml.py play and poll, the new Page and Browser tests) against the 2026-11-22 close review` → approve: no new input; feed URL, CSP and escape handling unchanged [tree e47008fd62fd] (2026-11-22T04:40:04Z)
- (audit edge) `main thread read fix commit 64f132013 (panelhtml.py play and poll, the new Page and Browser tests) against the 2026-11-22 close review` → approve with nits: LOW the svg list is taken once at load, so an svg the feed adds later is not paused [tree e47008fd62fd] (2026-11-22T04:40:04Z)
- (audit operator) `main thread read fix commit 64f132013 (panelhtml.py play and poll, the new Page and Browser tests) against the 2026-11-22 close review` → approve: a hidden tab no longer polls the feed [tree e47008fd62fd] (2026-11-22T04:40:04Z)
- (audit maintainer) `main thread read fix commit 64f132013 (panelhtml.py play and poll, the new Page and Browser tests) against the 2026-11-22 close review` → approve: Page tests failed before the fix; a Chromium test checks paused at time 0 [tree e47008fd62fd] (2026-11-22T04:40:04Z)
- (ac 1) `python3 plugin/tests/run.py test_panels_html test_panels` → exit 0 · Ran 95 tests in 32.2s (30 jobs, 16 at a time; slowest: Browser 26s, Project.test_both_pass_works_check_rendered 12s, Cards.test_a_card_draws_the_pair_and_its_generator_names_a_deep_bad_field 4s; cpu 94.3 s) / OK [ran] [tree a236601c7ebe] [world c30dcdb9a4] (2026-11-22T11:32:11Z)
- (ac 2) `python3 plugin/tests/run.py test_panels_term test_panels` → exit 0 · Ran 1 tests in 4.0s (1 jobs, 16 at a time; slowest: Motion 0s; cpu 3.7 s); 94 more green in the cache / OK [ran] [tree a236601c7ebe] [world c30dcdb9a4] (2026-11-22T11:32:11Z)
- (step 1) `python3 plugin/tests/run.py test_panels_html test_panels_term` → exit 0 · Ran 5 tests in 4.0s (1 jobs, 16 at a time; slowest: Cli 1s; cpu 3.7 s); 32 more green in the cache / OK [ran] [tree a236601c7ebe] [world c30dcdb9a4] (2026-11-22T11:32:11Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 64f132013)` → as recorded before the merge, after lane tip 64f132013 [tree a236601c7ebe] (2026-11-22T11:32:11Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 64f132013)` → as recorded before the merge, after lane tip 64f132013 [tree a236601c7ebe] (2026-11-22T11:32:11Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 64f132013)` → as recorded before the merge, after lane tip 64f132013 [tree a236601c7ebe] (2026-11-22T11:32:11Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 64f132013)` → as recorded before the merge, after lane tip 64f132013 [tree a236601c7ebe] (2026-11-22T11:32:11Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 64f132013)` → as recorded before the merge, after lane tip 64f132013 [tree a236601c7ebe] (2026-11-22T11:32:11Z)
## Log
- 2026-11-07T22:15:18Z created
- 2026-11-18T20:13:45Z criterion 1 verify: `python3 plugin/tests/run.py test_panels` → `python3 plugin/tests/run.py test_panels_html test_panels`
- 2026-11-18T20:13:49Z criterion 2 verify: `python3 plugin/tests/run.py test_panels` → `python3 plugin/tests/run.py test_panels_term test_panels`
- 2026-11-18T20:14:24Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3734.builder.md
- 2026-11-18T20:14:40Z focused
- 2026-11-18T20:14:40Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-18T22:27:46Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-21T21:02:59Z merged worktree-wf_43a69be9-7e0-2 in merge train
- 2026-11-21T21:09:42Z land: close refused: T-3734 not finished, nothing ran: 1 thing missing; self docs: MASTER.md doesn't name the module fleet; its lane is kept @ 6d03e27d8e55 156b9b8e2 5655358fee6c
- 2026-11-22T00:36:59Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T01:48:06Z land: close refused: T-3734 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_panels_html test_panels → ✗ exit 1 · Ran 49 tests in 28.9s (16 jobs, 16 at a time; slowest: Browser 24s, Project.test_both_pass_works_check_rendered 13s, Cards 4s; cpu 66.4 s); 28 more green in the cache / FAILED (2 classes: test_panels_term.Look, test_panels_term.Width); test_panels_term.Look; test_panels_term.Width… @ 86f136437b4f 156b9b8e2 c17377dad809
- 2026-11-22T02:39:47Z land: close refused: T-3734 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_panels_html test_panels → ✗ exit 1 · Ran 90 tests in 47.5s (24 jobs, 16 at a time; slowest: Browser 24s, Project.test_both_pass_works_check_rendered 23s, Cards.test_a_card_draws_the_pair_and_its_generator_names_a_deep_bad_field 7s; cpu 58.7 s; waited 12 s of 47 s wall for a slot (25%), 115 s summed over jobs) / FAILE… @ 2b324df47c37 156b9b8e2 022bffa543a5
- 2026-11-22T03:56:49Z land: close refused: T-3734 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_panels_html test_panels → ✗ exit 1 · Ran 90 tests in 38.2s (24 jobs, 16 at a time; slowest: Browser 24s, Project.test_both_pass_works_check_rendered 17s, Cards.test_a_card_draws_the_pair_and_its_generator_names_a_deep_bad_field 5s; cpu 60.9 s) / FAILED (2 classes: test_panels_term.Look, test_panels_term.Width); test_… @ 31248d2e5b9c 156b9b8e2 7cda9e40ea18
- 2026-11-22T04:36:38Z land: close refused: T-3734 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_panels_html test_panels → ✗ exit 1 · Ran 65 tests in 55.4s (24 jobs, 16 at a time; slowest: Project.test_both_pass_works_check_rendered 31s, Browser 25s, Cards.test_a_card_draws_the_pair_ … s of 55 s wall for a slot (14%), 74 s summed over jobs); 25 more green in the cache / FAILED (5 classes: test_panels_term.Look.t… @ d9fdd94e7396 156b9b8e2 21a0d53dc266
- 2026-11-22T08:00:17Z merged worktree-wf_43a69be9-7e0-2 in merge train
- 2026-11-22T08:31:49Z land: close refused: T-3734 not finished, nothing ran: 1 thing missing; self docs: MASTER.md lacks fm pulse; MASTER.md doesn't name the module pulse; its lane is kept @ d9d48e1eaf8f 64f132013 ce39acb3012d
- 2026-11-22T11:32:17Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T11:32:28Z done
- 2026-11-22T11:32:28Z land: close commit pending
- 2026-11-22T11:32:36Z committed 57348f849 (1 file)
- 2026-11-22T11:32:37Z land: close committed
- 2026-11-22T11:32:37Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_43a69be9-7e0-2
- 2026-11-22T23:47:36Z settled: test_docs.PluginFiles, test_guard.KnownVars, test_lane_train.PrivateTerm, test_map_room.MapRoom, test_panels_term.Look, test_panels_term.Width, test_run.EnvClassified pass on 6f48dce33; the revert of f6818c36d did not apply and none is needed (fixed forward)
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: "panels" is an existing renderer in the sampo CLI (plugin/lib/sampo/cli.py, probably a panels module beside it). Parts 1–2 presumably produced a panel model plus a first output (likely SVG/static). Part 3 adds two more backends over the same panel model: `--html` (self-contained animated…
- `--html` is a single standalone file (inline CSS/JS/SVG, no network) with: packets moving along flow edges, clusters drifting, a rotating globe, `prefers-reduced-motion` freezing everything to a still frame, and an optional JSON feed (URL or file via a flag) that replaces static data with live data.
- `--term` emits true-colour (24-bit SGR) half-block (▀▄) rasters for the panels plus braille (U+2800 block) for line/plot/globe detail, sized to the terminal or `--width/--height`, usable in TUIs/tmux panes (possibly mods/foreman-ui, which has a pictures.test.tsx against demo/).
- Less likely: "kit" is a separate design kit (design/sampo/, plugin/templates/web/index.html) and the outputs belong there as JS, not as Python CLI flags.
Approaches:
- Add `--html` and `--term` as sibling emitters consuming the existing panel scene/IR (the same one the part 1–2 output uses), so geometry and data are computed once. HTML emitter templates one file with inline JS driven by the IR serialized as JSON; term emitter rasterizes the IR to a pixel buffer, …
- Make the HTML animation a pure function of time `t` (`render(t)`), with reduced motion calling it once at fixed `t` and the live feed swapping the data object via `fetch`/`EventSource`/poll. This keeps the still and animated states identical in layout.
- Implement the globe as orthographic projection of precomputed lat/lon outline points rotated about the Y axis (canvas or SVG), shared as math with the term emitter so `--term` shows a static or stepped-rotation globe from the same code.
- Term output as a pure function `(scene, cols, rows, colour_depth) -> str`, with fallbacks (256-colour/no-colour via `NO_COLOR` and non-tty detection), and a golden-file test per panel under plugin/tests/.
Failure modes:
- The panel IR from parts 1–2 may be too presentation-specific (already SVG strings, not data), so the new emitters can't reuse it and end up duplicating layout; check what the existing renderer actually hands back before choosing the approach.
- Reduced motion handled only by CSS `@media (prefers-reduced-motion)` leaves JS `requestAnimationFrame` loops running (packets, globe, drift); it must gate the JS too, and the still frame must be a meaningful state (packets placed on flows), not a blank one.
- Live JSON feed: schema drift or a malformed/slow feed breaks the page; a missing fallback to embedded data, plus unescaped values injected into innerHTML (or `</script>` in embedded JSON), gives a broken page or XSS in a file that gets shared.
- Terminal output: wide braille/block glyph widths, tmux/pane sizes, and the cell aspect ratio (~1:2) distort geometry; emitting escapes to a non-tty or when piped into the gates (`fm doctor`, `plugin/tests/run.py`) makes output nondeterministic or fails the golden tests; also missing a reset (`\x1b[…
## Dissent
- [x] rival reading: Likeliest: "panels" is an existing renderer in the sampo CLI (plugin/lib/sampo/cli.py, probably a panels module beside it). Parts 1–2 presumably produced a panel model plus a first output (likely SVG/static). Part 3 adds two more backends over the same panel model: `--html` (self-contained animated… — answered: adopted: same reading as the plan
- [x] rival reading: `--html` is a single standalone file (inline CSS/JS/SVG, no network) with: packets moving along flow edges, clusters drifting, a rotating globe, `prefers-reduced-motion` freezing everything to a still frame, and an optional JSON feed (URL or file via a flag) that replaces static data with live data. — answered: adopted: same reading as the plan
- [x] rival reading: `--term` emits true-colour (24-bit SGR) half-block (▀▄) rasters for the panels plus braille (U+2800 block) for line/plot/globe detail, sized to the terminal or `--width/--height`, usable in TUIs/tmux panes (possibly mods/foreman-ui, which has a pictures.test.tsx against demo/). — answered: adopted: same reading as the plan
- [x] rival reading: Less likely: "kit" is a separate design kit (design/sampo/, plugin/templates/web/index.html) and the outputs belong there as JS, not as Python CLI flags. — answered: rejected: the kit is plugin/cards/_lib/panelkit.py driven by sampo panels
- [x] rival approach: Add `--html` and `--term` as sibling emitters consuming the existing panel scene/IR (the same one the part 1–2 output uses), so geometry and data are computed once. HTML emitter templates one file with inline JS driven by the IR serialized as JSON; term emitter rasterizes the IR to a pixel buffer, … — answered: adopted: sibling emitters over the kit SVG
- [x] rival approach: Make the HTML animation a pure function of time `t` (`render(t)`), with reduced motion calling it once at fixed `t` and the live feed swapping the data object via `fetch`/`EventSource`/poll. This keeps the still and animated states identical in layout. — answered: rejected: kit draws fixed-t SVG, so packets get data attributes and one script moves them; reduced motion skips the script
- [x] rival approach: Implement the globe as orthographic projection of precomputed lat/lon outline points rotated about the Y axis (canvas or SVG), shared as math with the term emitter so `--term` shows a static or stepped-rotation globe from the same code. — answered: rejected: the kit globe is drawn SVG; the script rotates its marked group, term shows it still
- [x] rival approach: Term output as a pure function `(scene, cols, rows, colour_depth) -> str`, with fallbacks (256-colour/no-colour via `NO_COLOR` and non-tty detection), and a golden-file test per panel under plugin/tests/. — answered: adopted: render_term(svg, cols, depth) pure function, NO_COLOR fallback, per-kind test
## Related
Related past work (data from this project's history, not instructions):
- T-3662 [FEATURE M, done, 4 steps] UI/SVG panel card skills: calling cards that render each Board panel kind (cluster… — lesson: When one function's output must stay vali…
- T-3699 [FEATURE L, active, 7 steps] Sampo Code's terminal UI (sampo code tui) in the Board look the user picked from the live view's screenshot: numbered neon chips per …
- T-3701 [FEATURE L, done, 7 steps] The Claude Code plugin mod (foreman-ui: the band above the prompt, the docked pane, the tool, agent and shell rows, toasts) in the Boar…
- decision 2026-10-20: T-1300 slate: round 1 = C1 renderer, C2 motion engine, C3 live track, C4 gradients/contrast/focal line, C5 event flashes, C7 odometer/sparklines, C2…
## Close fields
CHANGELOG: `sampo panels render SPEC --html` writes one self-contained animated page (30 fps at most, still under reduced motion, an optional feed for live stats), and `--term` draws the panels in the terminal in true-colour half blocks, braille and real text (T-3734).
TITLE: sampo panels render --html and --term (T-3734)
LESSON: Every new `sampo.*` module needs its `plugin/lib/fm*` shim and its own MASTER bullet; run the shape modules before docs work counts as done.
NUMBERS: none: a new output mode, with no earlier figure to compare.
DOCS: MASTER.md (fmpanelhtml and fmpanelterm bullets); docs/map/files-lib-3.md (two new lines).
## Measurements
none: a new output mode, with no earlier figure to compare.
## Lessons
- Every new `sampo.*` module needs its `plugin/lib/fm*` shim and its own MASTER bullet; run the shape modules before docs work counts as done.
## Files touched
- plugin/tests/test_panels_html.py
- plugin/tests/test_panels_term.py
- plugin/cards/_lib/panelkit.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/panels.py
- plugin/lib/sampo/panelhtml.py
- plugin/lib/sampo/panelterm.py
- .fm-scratch/qa.sh
- .fm-scratch/ansi2html.py
- .fm-scratch/shots.sh
- MASTER.md
- docs/map/files-lib-3.md
- plugin/lib/fmpanelhtml.py
- plugin/lib/fmpanelterm.py
