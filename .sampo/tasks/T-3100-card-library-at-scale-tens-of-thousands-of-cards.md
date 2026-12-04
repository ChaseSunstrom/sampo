---
id: T-3100
type: FEATURE
tier: L
status: done
priority: normal
scope: [site/pages.py, site/build.py, site/cards.js, site/cards/, plugin/lib/sampo/cardmine.py, plugin/lib/sampo/cardauthor.py, plugin/data/card-grids.json, plugin/tests/test_small_cards.py]
depends_on: []
source: user
created: 2026-11-05T03:05:17Z
updated: 2026-11-29T19:53:30Z
review_freed: 2026-11-22T14:49:51Z
planned_by: run-plan
rival_at: 2026-11-29T14:23:51Z
rival_split: true
plan_verify: [python3 -m pytest plugin/tests/test_library.py -q, python3 -m pytest plugin/tests/test_site_gallery.py -q, python3 -m pytest plugin/tests/test_site_build.py -q]
lane: ~/.claude/foreman.lanes/T-3100
lane_branch: foreman/T-3100
base: 1b7f558b9f5ff80bbc8397141d46c52dda2d75da
base_tree: 6c7ae4309ef4e6d84f8ffbb80ce58a870ad4a0a5
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-29T15:24:46Z
plan0_scope: [site/pages.py, site/build.py, site/cards.js, plugin/lib/sampo/cardmine.py, plugin/lib/sampo/cardauthor.py, plugin/data/card-grids.json]
lane_started: 2026-11-29T15:24:51Z
builder_model: haiku
recoveries: [run_unfinished@2026-11-29T16:24:53Z]
review_tree: 70303e2e4fce
ptier: risky
ptier_why: claimed L; sensitive: site/cards/security-1.json, site/cards/security-2.json, site/cards/security-3.json, 1 left out
verified: strong
builder_returned: 2026-11-29T17:59:35Z
returned_tip: 3b7dc3b22fc4b09770fc9ef65680ca597eaa10be
lane_passed: {"tree": "01a0c1a40fbba19baca3a70f449a80ae4d8c029f", "cmds": ["python3 plugin/tests/run.py test_site_build", "python3 plugin/tests/run.py test_site_build test_small_cards", "python3 plugin/tests/run.py test_small_cards"]}
pilot_inputs: 85b98aad7785dca208ab1908e9ec0fa838ab5f360c9bfd3b4c496ce792c55449
pilot_ok: [edge:b9ec815b1f1a68a7d3f1a4af0cada643fcff0268, maintainer:b9ec815b1f1a68a7d3f1a4af0cada643fcff0268]
pilot_reason: 
pilot_started: 1795974902
resolves: [changes_asked@2026-11-29T17:55:06Z, changes_asked@2026-11-29T17:57:21Z]
pilot_for: 2026-11-29T17:59:35Z
pilot_done_at: 2026-11-29T18:26:41Z
pilot_exc_tip: 3b7dc3b22fc4b09770fc9ef65680ca597eaa10be
pilot_exc_tries: 1
pilot_exc_code: f763ae50c11c
pilot_exc_at: 2026-11-29T18:07:53Z
pilot_tip: b9ec815b1f1a68a7d3f1a4af0cada643fcff0268
pilot_code: f763ae50c11c
changes_asked: lane-pilot
changes_asked_at: 2026-11-29T18:15:15Z
changes_asked_tree: 70303e2e4fce
pilot_outcome: accepted
deferred_to: T-8148
deferred_tree: 70303e2e4fce
reviewed_tip: b9ec815b1f1a68a7d3f1a4af0cada643fcff0268
accepted_tip: b9ec815b1f1a68a7d3f1a4af0cada643fcff0268
accepted_at: 1795976800.0
pilot_done_for: 2026-11-29T17:59:35Z
pilot_done_tip: b9ec815b1f1a68a7d3f1a4af0cada643fcff0268
lane_stop: merged 2026-11-29T19:53:30Z
---
# Card library at scale: tens of thousands of cards on every kind of work, browsable on the main site, each UI card with a rendered example
## Raw request
> Card library at scale: tens of thousands of cards on every kind of work, browsable on the main site, each UI card with a rendered example
## Interpretation
The user (2026-11-05): 'how can I view all of the cards?', 'can you add it to the main website? and also have UI examples of each of the UI cards used and such?', 'and we will want 10s of thousands of skills/cards not just related to UI too, but all sorts of things'. Reading 1 (chosen): a Cards page on the main site over the whole store, a rendered example beside every UI card, grids as data with many new domains (more languages, ops and infra, data and ML, security, docs and research writing, design, product and planning, and Sampo's own problem solving, memory and efficiency), and a fill to 30,000 kept cards, local writers first. Reading 2: only a browser for today's 5,031 cards and their UI examples; rejected, the third message asks for tens of thousands on all sorts of things.
## Assumptions (confidence)
## Acceptance criteria
- [x] the main site has a Cards page over the whole card store, searchable and filterable by grid cell, with a permalink per card — verify with `python3 plugin/tests/run.py test_site_build`
- [x] every UI card on the Cards page shows a rendered example of its component, a card-specific one where a checked one exists, else its component's kit demo — verify with `python3 plugin/tests/run.py test_site_build test_small_cards`
- [x] at least 30,000 cards are kept across at least 8 grids, the counts on the Cards page and the live page — verify with `python3 plugin/tests/run.py test_small_cards`
## Non-goals
## Approach (options → choice → why)
1. Use what exists: the card store, admit() and grow --grid, the site build and the live progress feed; four M parts: the site page, UI examples, grids as data with new domains, the 30,000 fill; likely outcome: the page ships first on today's cards and grows as the fill runs. 2. Do less: the site page and UI examples only, growth later; fails if: the user's tens of thousands never start. 3. Generate examples as screenshots at build; fails if: thousands of PNGs bloat the site and can't follow the theme. Choice 1 (80%)
## Risks and rollback
Thousands of rendered example PNGs could bloat the site and drift from the theme, and a fill of 30,000 cards could flood the store with low-quality entries that the live page then reports as progress. To undo, drop the generated example directory and revert the Cards page build commit, and remove the fill's batch by its grow ledger entries so the store returns to its prior kept count.
Blast radius (sampo graph blast): co-changes plugin/tests/test_cardauthor.py, plugin/tests/test_site_claims.py, plugin/lib/sampo/louhi.py, plugin/lib/sampo/models.py, plugin/tests/test_models_systemone.py.
## Execution prompt
## Steps
1. [x] part 1: the site Cards page
2. [x] part 2: UI examples
3. [x] part 3: grids as data, new domains
4. [x] part 4: the fill to 30,000 kept
## Resume here
<!-- auto -->
- 2026-11-29T17:04:41Z steps 4/4 done
- git: foreman/T-3100; 138 uncommitted: plugin/tests/test_small_cards.py, site/build.py, site/cards.js, site/cards/general-8.json, site/cards/index.3.json, site/cards/index.json, site/cards/ui-1.json, site/cards/ui-10.json, site/cards/ui-11.json, site/cards/ui-12.json
- touched since last checkpoint: site/build.py, plugin/tests/test_small_cards.py
- failures met: ugrep: warning: cards.jsonl: no such file or directory
## Docs impact
none: the site card count is generated in the export; no user docs state a count
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_site_build test_small_cards 2>&1 | tail -60` → exit 0 · Ran 98 tests in 38.1s (29 jobs, 16 at a time; slowest: ExamplesRendered.test_every_component_has_a_kit_demo_that_passes_in_both_themes 15s, CardsExport.test_the_cli_exports_the_store_and_an_empty_store_says_so 14s, CardsPage 14s; cpu 63.4 s; waited 9 s of 38 s wall for a slot (23%), 77 s summed over jobs); 13 more green in the cache / OK [ran] [tree 9f13433706ad] [world c30dcdb9a4] (2026-11-29T15:25:51Z)
- (ac 2) `timeout 600 python3 plugin/tests/run.py test_site_build test_small_cards 2>&1 | tail -60` → exit 0 · Ran 98 tests in 38.1s (29 jobs, 16 at a time; slowest: ExamplesRendered.test_every_component_has_a_kit_demo_that_passes_in_both_themes 15s, CardsExport.test_the_cli_exports_the_store_and_an_empty_store_says_so 14s, CardsPage 14s; cpu 63.4 s; waited 9 s of 38 s wall for a slot (23%), 77 s summed over jobs); 13 more green in the cache / OK [ran] [tree 9f13433706ad] [world c30dcdb9a4] (2026-11-29T15:25:51Z)
- (ac 3) `timeout 600 python3 plugin/tests/run.py test_site_build test_small_cards 2>&1 | tail -60` → exit 0 · Ran 98 tests in 38.1s (29 jobs, 16 at a time; slowest: ExamplesRendered.test_every_component_has_a_kit_demo_that_passes_in_both_themes 15s, CardsExport.test_the_cli_exports_the_store_and_an_empty_store_says_so 14s, CardsPage 14s; cpu 63.4 s; waited 9 s of 38 s wall for a slot (23%), 77 s summed over jobs); 13 more green in the cache / OK [ran] [tree 9f13433706ad] [world c30dcdb9a4] (2026-11-29T15:25:51Z)
- (step 1) `timeout 600 python3 plugin/tests/run.py test_site_build test_small_cards 2>&1 | tail -60` → exit 0 · Ran 98 tests in 38.1s (29 jobs, 16 at a time; slowest: ExamplesRendered.test_every_component_has_a_kit_demo_that_passes_in_both_themes 15s, CardsExport.test_the_cli_exports_the_store_and_an_empty_store_says_so 14s, CardsPage 14s; cpu 63.4 s; waited 9 s of 38 s wall for a slot (23%), 77 s summed over jobs); 13 more green in the cache / OK [ran] [tree 9f13433706ad] [world c30dcdb9a4] (2026-11-29T15:25:51Z)
- (step 1) `python3 plugin/tests/run.py test_site_build` → exit 0 · Ran 0 tests in 8.4s (0 jobs, 16 at a time; slowest: ; cpu 7.1 s); 36 more green in the cache / OK [ran] [tree 9f13433706ad] [world c30dcdb9a4] (2026-11-29T15:26:46Z)
- (step 2) `python3 plugin/tests/run.py test_site_build test_small_cards` → ✗ exit 1 · Ran 81 tests in 125.1s (18 jobs, 16 at a time; slowest: CardsExport.test_the_cli_exports_the_store_and_an_empty_store_says_so 13s, ExamplesRendered.test_every_component_has_a_kit_demo_that_passes_in_both_themes 13s, GridData 2s; cpu 47.8 s; waited 110 s of 125 s wall for a slot (88%), 1202 s summed over jobs); 31 more green in the cache / FAILED (1 classes: test_small_cards.FillToThirtyThousand) [ran] [tree c8e4ec215341] [world c30dcdb9a4] (2026-11-29T15:29:28Z)
- (step 2) `python3 plugin/tests/run.py test_site_build test_small_cards -k 'Examples|ExamplesRendered|CardsPage|CardsExport'` → ✗ exit 1 · run.py: no test matches test_site_build, test_small_cards with -k Examples|ExamplesRendered|CardsPage|CardsExport [ran] [tree c8e4ec215341] [world c30dcdb9a4] (2026-11-29T15:29:36Z)
- (step 2) `python3 plugin/tests/run.py test_small_cards -k Examples` → exit 0 · Ran 9 tests in 17.2s (4 jobs, 16 at a time; slowest: ExamplesRendered.test_every_component_has_a_kit_demo_that_passes_in_both_themes 13s, ExamplesRendered.test_blank_overflow_and_faint_text_fail_and_a_good_one_passes 1s, Examples 1s; cpu 13.8 s; waited 15 s of 17 s wall for a slot (89%), 19 s summed over jobs) / OK [ran] [tree c8e4ec215341] [world c30dcdb9a4] (2026-11-29T15:30:17Z)
- (step 2) `python3 plugin/tests/run.py test_site_build -k CardsPage` → exit 0 · Ran 7 tests in 14.3s (1 jobs, 16 at a time; slowest: CardsPage 13s; cpu 9.2 s) / OK [ran] [tree c8e4ec215341] [world c30dcdb9a4] (2026-11-29T15:30:33Z)
- (step 3) `python3 plugin/tests/run.py test_small_cards -k GridData` → exit 0 · Ran 15 tests in 11.8s (1 jobs, 16 at a time; slowest: GridData 2s; cpu 3.3 s; waited 8 s of 12 s wall for a slot (69%), 8 s summed over jobs) / OK [ran] [tree c8e4ec215341] [world c30dcdb9a4] (2026-11-29T15:30:48Z)
- (step 4) `timeout 600 python3 plugin/tests/run.py test_site_build test_small_cards` → exit 0 · Ran 0 tests in 5.9s (0 jobs, 16 at a time; slowest: ; cpu 5.2 s); 112 more green in the cache / OK [ran] [tree 2c9640c6ee22] [world c30dcdb9a4] (2026-11-29T16:58:30Z)
- (step 4) `sampo shot http://127.0.0.1:8765/cards.html` → exit 0 · frame-00.png … frame-04.png (5 frames 250 ms apart, real time) / no poster: the page held still [ran] [tree 2c9640c6ee22] [world c30dcdb9a4] (2026-11-29T16:59:18Z)
- (step 4) `timeout 600 python3 plugin/tests/run.py test_site_build test_small_cards` → exit 0 · Ran 0 tests in 9.2s (0 jobs, 16 at a time; slowest: ; cpu 7.5 s); 112 more green in the cache / OK [ran] [tree 9a7e4478069f] [world c30dcdb9a4] (2026-11-29T17:03:59Z)
- (step 4) `sampo shot http://127.0.0.1:8766/cards.html` → exit 0 · frame-00.png … frame-04.png (5 frames 250 ms apart, real time) / no poster: the page held still [ran] [tree 9a7e4478069f] [world c30dcdb9a4] (2026-11-29T17:04:31Z)
- (step 4) `sampo shot http://127.0.0.1:8775/cards.html` → exit 0 · frame-00.png … frame-04.png (5 frames 250 ms apart, real time) / no poster: the page held still [ran] [tree 9a7e4478069f] [world c30dcdb9a4] (2026-11-29T17:05:13Z)
- (ac 1) `python3 plugin/tests/run.py test_site_build` → exit 0 · Ran 0 tests in 8.3s (0 jobs, 16 at a time; slowest: ; cpu 7.4 s); 36 more green in the cache / OK [ran] [tree 9a7e4478069f] [world c30dcdb9a4] (2026-11-29T17:07:42Z)
- (ac 2) `python3 plugin/tests/run.py test_site_build test_small_cards` → exit 0 · Ran 0 tests in 8.7s (0 jobs, 16 at a time; slowest: ; cpu 7.8 s); 112 more green in the cache / OK [ran] [tree 9a7e4478069f] [world c30dcdb9a4] (2026-11-29T17:07:42Z)
- (ac 3) `python3 plugin/tests/run.py test_small_cards` → exit 0 · Ran 0 tests in 6.6s (0 jobs, 16 at a time; slowest: ; cpu 5.7 s); 76 more green in the cache / OK [ran] [tree 9a7e4478069f] [world c30dcdb9a4] (2026-11-29T17:07:42Z)
- `timeout 600 python3 plugin/tests/run.py test_site_build test_small_cards` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T17:03:59Z [ran] [tree 9a7e4478069f] [world c30dcdb9a4] (2026-11-29T17:07:42Z)
- (audit intent) `fm-reviewer pass over the source diff: two LOW items fixed (grid regex trailing hyphen; per-grid page assertion). Re-ran test_small_cards FillToThirtyThousand and test_site_build Cards uncached: green. Surface shot of cards.html on a fresh server (port 8775) shows ten grids and 30,184 total` → fill to at least 30,000 kept is met: store and committed export both count 30,184 across ten grids; FillToThirtyThousand asserts it [tree 9a7e4478069f] (2026-11-29T17:07:42Z)
- (audit adversary) `fm-reviewer pass over the source diff: two LOW items fixed (grid regex trailing hyphen; per-grid page assertion). Re-ran test_small_cards FillToThirtyThousand and test_site_build Cards uncached: green. Surface shot of cards.html on a fresh server (port 8775) shows ten grids and 30,184 total` → grid-name regex rejects ../, slashes, uppercase, leading or trailing hyphen, and names over 20 chars (fall to other). Secret scan of site/cards: 19 matches, all grep detection commands inside instructional cards, no real keys. cards.js renders via textContent, no innerHTML sinks; security-1..4 are recipe text only [tree 9a7e4478069f] (2026-11-29T17:07:42Z)
- (audit edge) `fm-reviewer pass over the source diff: two LOW items fixed (grid regex trailing hyphen; per-grid page assertion). Re-ran test_small_cards FillToThirtyThousand and test_site_build Cards uncached: green. Surface shot of cards.html on a fresh server (port 8775) shows ten grids and 30,184 total` → 25-char grid name falls to other; hyphenated grids now count (were 2,895 cards in other); fill and cards-export tests green uncached [tree 9a7e4478069f] (2026-11-29T17:07:42Z)
- (audit operator) `fm-reviewer pass over the source diff: two LOW items fixed (grid regex trailing hyphen; per-grid page assertion). Re-ran test_small_cards FillToThirtyThousand and test_site_build Cards uncached: green. Surface shot of cards.html on a fresh server (port 8775) shows ten grids and 30,184 total` → fresh server on 8775 serves the latest build (200, cards.html); the earlier 8766 shot was unreliable (port already bound) and is superseded by this one [tree 9a7e4478069f] (2026-11-29T17:07:42Z)
- (audit maintainer) `fm-reviewer pass over the source diff: two LOW items fixed (grid regex trailing hyphen; per-grid page assertion). Re-ran test_small_cards FillToThirtyThousand and test_site_build Cards uncached: green. Surface shot of cards.html on a fresh server (port 8775) shows ten grids and 30,184 total` → export removes stale other-*.json files; CARD_FILE accepts grid-N and index.N names; LABELS cover all ten grids [tree 9a7e4478069f] (2026-11-29T17:07:42Z)
- (ac 1) `python3 plugin/tests/run.py test_site_build` → exit 0 · Ran 5 tests in 40.9s (5 jobs, 16 at a time; slowest: CardsExport.test_the_cli_exports_the_store_and_an_empty_store_says_so 16s, GenesisScorecard 1s, TitleCard 1s; cpu 25.5 s; waited 20 s of 41 s wall for a slot (49%), 53 s summed over jobs); 31 more green in the cache / OK [ran] [tree 1c55bd8cc9809c57f5658946d7e7810ee2534f13] [world c30dcdb9a4] (2026-11-29T17:23:11Z)
- (ac 2) `python3 plugin/tests/run.py test_site_build test_small_cards` → exit 0 · Ran 3 tests in 35.6s (3 jobs, 16 at a time; slowest: ExamplesRendered.test_every_component_has_a_kit_demo_that_passes_in_both_themes 15s, ExamplesRendered.test_blank_overflow_and_faint_text_fail_and_a_good_one_passes 2s, ExamplesRendered.test_kit_markers_carry_no_height 1s; cpu 25.9 s); 109 more green in the cache / OK [ran] [tree 1c55bd8cc9809c57f5658946d7e7810ee2534f13] [world c30dcdb9a4] (2026-11-29T17:23:11Z)
- (ac 3) `python3 plugin/tests/run.py test_small_cards` → exit 0 · Ran 0 tests in 7.1s (0 jobs, 16 at a time; slowest: ; cpu 5.7 s); 76 more green in the cache / OK [ran] [tree 1c55bd8cc9809c57f5658946d7e7810ee2534f13] [world c30dcdb9a4] (2026-11-29T17:23:11Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 1c55bd8cc980] (2026-11-29T17:28:31Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree c62fd19e64cd] (2026-11-29T17:34:56Z)
- (ac 1) `python3 plugin/tests/run.py test_site_build` → exit 0 · Ran 38 tests in 49.8s (19 jobs, 16 at a time; slowest: CardsPage 13s, CardsExport.test_the_cli_exports_the_store_and_refuses_a_store_with_no_cards 8s, Landing 5s; cpu 45.9 s; waited 9 s of 50 s wall for a slot (18%), 84 s summed over jobs) / OK [ran] [tree 01a0c1a40fbba19baca3a70f449a80ae4d8c029f] [world c30dcdb9a4] (2026-11-29T18:01:29Z)
- (ac 2) `python3 plugin/tests/run.py test_site_build test_small_cards` → exit 0 · Ran 36 tests in 51.7s (13 jobs, 16 at a time; slowest: ExamplesRendered.test_every_component_has_a_kit_demo_that_passes_in_both_themes 18s, GridData 5s, ExamplesRendered.test_blank_overflow_and_faint_text_fail_and_a_good_one_passes 3s; cpu 34.1 s; waited 31 s of 52 s wall for a slot (61%), 138 s summed over jobs); 38 more green in the cache; joined 6 classes from a run beside this one (test_small_cards.Admit, test_small_cards.Examples, test_small_cards.SmallVariant, +3 more: 41 of this run's tests) / OK [ran] [tree 01a0c1a40fbba19baca3a70f449a80ae4d8c029f] [world c30dcdb9a4] (2026-11-29T18:01:29Z)
- (ac 3) `python3 plugin/tests/run.py test_small_cards` → exit 0 · Ran 0 tests in 8.4s (0 jobs, 16 at a time; slowest: ; cpu 5.8 s); 77 more green in the cache / OK [ran] [tree 01a0c1a40fbba19baca3a70f449a80ae4d8c029f] [world c30dcdb9a4] (2026-11-29T18:01:29Z)
- (ac 1) `python3 plugin/tests/run.py test_site_build` → exit 0 · reused: passed on this lane tree before (01a0c1a40) [ran] [tree 01a0c1a40fbba19baca3a70f449a80ae4d8c029f] [world c30dcdb9a4] (2026-11-29T18:01:43Z)
- (ac 2) `python3 plugin/tests/run.py test_site_build test_small_cards` → exit 0 · Ran 41 tests in 43.8s (13 jobs, 16 at a time; slowest: Variant 1s, Store 1s, UiGrid 1s; cpu 22.3 s; waited 15 s of 44 s wall for a slot (34%), 58 s summed over jobs); 38 more green in the cache; joined 5 classes from a run beside this one (test_small_cards.ExamplesRendered, test_small_cards.FillToThirtyThousand, test_small_cards.GridData, +2 more: 36 of this run's tests) / OK [ran] [tree 01a0c1a40fbba19baca3a70f449a80ae4d8c029f] [world c30dcdb9a4] (2026-11-29T18:01:43Z)
- (ac 3) `python3 plugin/tests/run.py test_small_cards` → exit 0 · Ran 36 tests in 30.2s (7 jobs, 16 at a time; slowest: ExamplesRendered.test_every_component_has_a_kit_demo_that_passes_in_both_themes 15s, GridData 3s, ExamplesRendered.test_blank_overflow_and_faint_text_fail_and_a_good_one_passes 2s; cpu 28.2 s; waited 5 s of 30 s wall for a slot (18%), 17 s summed over jobs); 41 more green in the cache / OK [ran] [tree 01a0c1a40fbba19baca3a70f449a80ae4d8c029f] [world c30dcdb9a4] (2026-11-29T18:01:43Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 01a0c1a40fbb] (2026-11-29T18:06:10Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 01a0c1a40fbb] (2026-11-29T18:06:31Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 70303e2e4fce] (2026-11-29T18:14:27Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 70303e2e4fce] (2026-11-29T18:26:18Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 70303e2e4fce] (2026-11-29T18:26:18Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 70303e2e4fce] (2026-11-29T18:26:22Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 70303e2e4fce] (2026-11-29T18:26:23Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 70303e2e4fce] (2026-11-29T18:26:23Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 70303e2e4fce] (2026-11-29T18:26:24Z)
- (audit intent) `fm audit run (findings deferred to T-8148)` → ok [tree 70303e2e4fce] (2026-11-29T18:26:24Z)
## Log
- 2026-11-05T03:05:17Z created
- 2026-11-05T03:06:28Z set approved=True
- 2026-11-05T03:08:31Z blocked: umbrella: parts T-3101 to T-3105 wait for builder slots, which free as the merge queue lands
- 2026-11-05T05:59:18Z steer: user 2026-11-05: 'I want opus to design the svg/art walk through cards and such, as it is the best model for UI and stuff, and you can use haiku for moon ideas and cards and whatever if the locals aren't cutting it' -> local writers first, Haiku as the fallback when they fall short
- 2026-11-22T14:50:01Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 95%)
- 2026-11-29T14:21:39Z planning pass: wrote risks from one model call
- 2026-11-29T14:53:22Z planning pass: fill refused: the reply has no usable dissent
- 2026-11-29T15:24:35Z planning pass: wrote dissent from one model call
- 2026-11-29T15:24:41Z planning pass: scope site/pages.py, site/build.py, site/cards.js, plugin/lib/sampo/cardmine.py, plugin/lib/sampo/cardauthor.py, plugin/data/card-grids.json
- 2026-11-29T15:24:44Z lane: ~/.claude/foreman.lanes/T-3100 on foreman/T-3100
- 2026-11-29T15:24:46Z focused
- 2026-11-29T15:24:46Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-29T15:24:59Z focused
- 2026-11-29T16:58:37Z scope widened: plugin/tests/test_small_cards.py (the FillToThirtyThousand check) and site/cards/ (the committed export regenerated from the store: 30,184 cards, ten grids); the grid-name regex fix is in site/build.py
- 2026-11-29T16:59:18Z set scope=['site/pages.py', 'site/build.py', 'site/cards.js', 'site/cards/', 'plugin/lib/sampo/cardmine.py', 'plugin/lib/sampo/cardauthor.py', 'plugin/data/card-grids.json', 'plugin/tests/test_small_cards.py']
- 2026-11-29T17:08:10Z done
- 2026-11-29T17:08:31Z committed bedf65151b (139 files)
- 2026-11-29T17:21:42Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T17:59:35Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-11-29T18:07:53Z lane pilot: changes needed: intent, adversary, edge, operator after 1 fix round (the fix session moved the lane branch (it has no git)); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-29T19:53:30Z merged foreman/T-3100 in merge train
## Follow-ups captured
## Build vs reuse
Reuses smallcards (the store, admit, dedupe, grow --grid, coverage), the site build (site/build.py, pages.py, writeif), the live progress feed (T-3083), the night job, and the local writers moons already uses (moonscale._ask); the card library artifact's page is the starting design for the site page. Nothing new outside the repo.
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Generated card corpus plus a site section (likeliest):** produce tens of thousands of cards covering every kind of work, publish them as a browsable library under `site/`, and attach a rendered example to every card tagged as UI. The rendering would likely reuse the `mods/sampo-ui` components tha…
- **Browsing and scaling layer only:** the cards already exist, probably under `.sampo/research/` or `plugin/` card or skill files. The work is to index and paginate them on the site, and to backfill missing UI renders. No new authoring.
- **Pipeline for card generation:** extend `plugin/lib/sampo/cli.py` (and possibly `train.py`) with a batch command that authors, validates and renders cards at scale. In this reading the site is only the output target.
- **Design-system "cards":** UI component cards in the `design/site/12-forge-illustrated` style, with each one showing a live specimen. This is a style-guide reading, not a knowledge library.
Approaches:
- **Static build with a sharded index:** a build script reads the card sources and emits one HTML page per card plus JSON index shards (by category or first letter) into `site/`. Client-side search loads shards lazily, so the main site never ships one giant index.
- **Pre-rendered UI examples:** headless-render each UI card's example through `mods/sampo-ui` components into PNG/HTML snapshots at build time. Store them by content hash so unchanged cards skip re-rendering, and link them from the card page.
- **Live example iframes:** each UI card embeds a sandboxed iframe of `plugin/templates/web/index.html` seeded with the card's example markup. There is no image pipeline, but runtime cost moves to the browser.
- **Card schema plus lint gate:** define a card schema (kind, tags, `ui: true` → `example` required). Enforce it with a checker in the style of `plugin/lib/sampo/workflowlint.py`, so "every UI card has a rendered example" is mechanically true.
Failure modes:
- **Repo and gate blowup:** committing tens of thousands of cards or renders bloats a repo that already has 9954 files. It slows `fm doctor`, `plugin/tests/run.py` and `bench_hooks.py`, and churns the "rebuilt when HEAD moves" map. Generated output belongs outside git or in a separate artifact.
- **Unscalable browse page:** a single `site/` index page or monolithic JSON with every card stalls load and search. Without sharding and pagination, the "at scale" requirement fails even if every card exists.
- **Silent example gaps:** UI cards whose example fails to render (component missing from `mods/sampo-ui`, render crash) get published with a blank or broken image. The "each UI card" guarantee needs a build failure or report, not a skip.
- **Duplicate low-value cards:** mass generation for "every kind of work" yields near-duplicates and thin cards. Without dedup by content hash and a taxonomy, browsing degrades, and the count can be met while usefulness isn't.
## Dissent
- [x] rival reading: **Generated card corpus plus a site section (likeliest):** produce tens of thousands of cards covering every kind of work, publish them as a browsable library under `site/`, and attach a rendered example to every card tagged as UI. The rendering would likely reuse the `mods/sampo-ui` components tha… — answered: adopted: this is the chosen reading. The store, admit() and grow --grid already produce cards, so the corpus is generated under site/ with a rendered example on every UI card, for: rival reading: **G…
- [x] rival reading: **Browsing and scaling layer only:** the cards already exist, probably under `.sampo/research/` or `plugin/` card or skill files. The work is to index and paginate them on the site, and to backfill missing UI renders. No new authoring. — answered: rejected: it ships only today's 5,031 cards, and the user's third message asks for tens of thousands across all sorts of work, for: rival reading: **Browsing and scaling layer only:** the cards alrea…
- [x] rival reading: **Pipeline for card generation:** extend `plugin/lib/sampo/cli.py` (and possibly `train.py`) with a batch command that authors, validates and renders cards at scale. In this reading the site is only the output target. — answered: adopted: the fill runs through the existing grow --grid pipeline, with the site as output target only, so no separate generator is built, for: rival reading: **Pipeline for card generation:** extend …
- [x] rival reading: **Design-system "cards":** UI component cards in the `design/site/12-forge-illustrated` style, with each one showing a live specimen. This is a style-guide reading, not a knowledge library. — answered: rejected: a style guide shows components, not a knowledge library the user asked to browse, for: rival reading: **Design-system "cards":** UI component cards in the `design/site/12-forge-illustrated`…
- [x] rival approach: **Static build with a sharded index:** a build script reads the card sources and emits one HTML page per card plus JSON index shards (by category or first letter) into `site/`. Client-side search loads shards lazily, so the main site never ships one giant index. — answered: adopted: the Cards page is built statically with sharded JSON index files so search and filtering stay lazy at 30,000 cards, for: rival approach: **Static build with a sharded index:** a build script…
- [x] rival approach: **Pre-rendered UI examples:** headless-render each UI card's example through `mods/sampo-ui` components into PNG/HTML snapshots at build time. Store them by content hash so unchanged cards skip re-rendering, and link them from the card page. — answered: rejected: PNG snapshots bloat the site and drift from the theme, which is the known failure of option 3 in the approach; content-hash caching is deferred until the examples prove too slow to rebuild,…
- [x] rival approach: **Live example iframes:** each UI card embeds a sandboxed iframe of `plugin/templates/web/index.html` seeded with the card's example markup. There is no image pipeline, but runtime cost moves to the browser. — answered: rejected: an iframe per UI card runs a full template on a page of thousands of cards, which is too heavy in the browser, for: rival approach: **Live example iframes:** each UI card embeds a sandboxed…
- [x] rival approach: **Card schema plus lint gate:** define a card schema (kind, tags, `ui: true` → `example` required). Enforce it with a checker in the style of `plugin/lib/sampo/workflowlint.py`, so "every UI card has a rendered example" is mechanically true. — answered: adopted: a checker in the style of workflowlint.py makes "every UI card has a rendered example" a mechanical gate, which is what the first criterion needs, for: rival approach: **Card schema plus lin…
## Related
Related past work (data from this project's history, not instructions):
- T-3103 [FEATURE M, done, 2 steps] Card grids as data, with new domains: more languages, ops and infra, data and ML, security, writing and research, design, product and p…
- T-3099 [FEATURE S, dropped, 0 steps] Design and build the skill/card system for tens of thousands of entries (target 10,000+…
- T-7026 [FEATURE M, blocked, 6 steps] Local models build real lanes in shadow, one local-vs-Claude parity record, and the site shows the measured results — lesson: The la…
- decision 2026-11-04: [cites: user steer 2026-11-04: MOON CATALOGUE AT SCALE: grow the Moons catalogue to 10,000 candidate moons, all about what Sampo can do for its user…
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_agents.py, plugin/tests/test_ambient.py, plugin/tests/test_audit.py, plugin/tests/test_audit_run.py, plugin/tests/test_away.py, plugin/tests…
## Preflight
Changed in scope since this was planned (2026-11-05): plugin/data/card-grids.json, plugin/lib/sampo/cardauthor.py, plugin/lib/sampo/cardmine.py, site/build.py, site/cards.js, site/pages.py; re-ground the plan against them before editing
## Lessons
- A grid-name regex that rejects hyphens silently moved 2,895 cards into other and dropped three grids from the page: assert per-grid counts, not just the total
## Plan gaps
- failed first: step 2 part 2: UI examples
## Files touched
- plugin/tests/test_small_cards.py
- site/cards/general-8.json
- site/cards/index.3.json
- site/cards/index.json
- site/cards/ui-1.json
- site/cards/ui-10.json
- site/cards/ui-11.json
- site/cards/ui-12.json
- site/cards/ui-13.json
- site/cards/ui-2.json
- site/cards/ui-3.json
- site/cards/ui-4.json
- site/cards/ui-5.json
- site/cards/ui-6.json
- site/cards/ui-7.json
- site/cards/ui-8.json
- site/cards/ui-9.json
- site/cards/design-1.json
- site/cards/design-2.json
- site/cards/design-3.json
- site/cards/general-10.json
- site/cards/general-11.json
- site/cards/general-12.json
- site/cards/general-13.json
- site/cards/general-14.json
- site/cards/general-15.json
- site/cards/general-16.json
- site/cards/general-17.json
- site/cards/general-18.json
- site/cards/general-19.json
