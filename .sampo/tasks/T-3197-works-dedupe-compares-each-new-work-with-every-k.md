---
id: T-3197
type: PERFORMANCE
tier: S
status: blocked
priority: normal
scope: [plugin/lib/sampo/works.py, plugin/tests/test_design_works.py]
depends_on: []
source: discovered
created: 2026-11-05T11:33:20Z
updated: 2026-12-02T01:49:34Z
base: e6dead9ee54c05e134ab992639251080655773b3
base_tree: fce5fd5747e6e3dfa42b8ca4fac8c87dc3b28111
predict_minutes: 25
predict_attempts: 1
plan0_at: 2026-12-02T01:40:05Z
plan0_scope: [plugin/lib/sampo/works.py, plugin/tests/test_design_works.py]
builder_model: haiku
paused_tree: fce5fd5747e6e3dfa42b8ca4fac8c87dc3b28111
---
# Works dedupe compares each new work with every kept one (O(n^2)); index the 24x24 thumbs…
## Raw request
> works dedupe compares each new work with every kept one (O(n^2)); index the 24x24 thumbs (bucket by a coarse hash) before the design-works fill reaches thousands (T-3104/T-3110)
## Interpretation
- Reading 1 (chosen): works.duplicates compares each new work with every kept one (O(n^2) over the 24x24 thumbs, works.py ~404-415). Bucket the thumbs by a coarse hash (banding), so each new work compares only with its bucket. - Reading 2 (ruled out): raise BAR. Ruled out: BAR (4) is the match threshold, not the cost.
## Assumptions (confidence)
## Acceptance criteria
- [ ] pairs within BAR are still found after banding — verify with `python3 plugin/tests/run.py test_design_works`
- [ ] distant works are not compared (the bucket count drops) — verify with `python3 plugin/tests/run.py test_design_works`
## Non-goals
## Approach (options → choice → why)
- Option A (chosen, 80%): band each 576-cell hash into bands and compare only within shared buckets; BAR stays the match threshold. - Option B: sort by a summary value. Rejected: it misses near-duplicates. - Option C: cap the kept set. Rejected: it drops distinct works. - use-what-exists: duplicates() and the GRID constant (576). - do-less: skip the check above N works. Rejected: it changes results.
## Risks and rollback
Banding can miss a pair just above BAR; more bands lower the miss rate, so test a known duplicate set. Rollback: the O(n^2) loop.
## Execution prompt
## Steps
1. [ ] Red first: in plugin/tests/test_design_works.py add a case that counts comparisons over 200 works and asserts far fewer than n squared; it fails now because every pair is compared.
2. [ ] In plugin/lib/sampo/works.py bucket the thumbs by bands in duplicates() and compare only within buckets.  <- CURRENT
3. [ ] Run test_design_works and check a known duplicate pair is still reported.
4. [ ] Close with `sampo task finish` and the lens 'edge: a work identical to an earlier one is still a duplicate'.
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_design_works 2>&1 | tail -40` → ✗ exit 1 · Ran 34 tests in 169.1s (30 jobs, 14 at a time; slowest: Rendered.test_a_document_figure_renders_near_its_size_and_is_told_apart_by_its_text 16s, Rendered.test_cards_low_contrast_and_scripted_fail_their_gates 5s, Rendered.test_icons_blank_clipped_still_and_duplicate_fail_their_gates 5s; cpu 40.8 s; waited 151 s of 169 s wall for a slot (89%), 1750 s summed over jobs; left free slots to others: a priority run 8 s of 169 s wall) / FAILED (1 classes: test_design_works.Dedupe) [ran] [tree 1c9aaf95f9d0] [world c30dcdb9a4] (2026-12-02T01:44:19Z)
- (ac 2) `timeout 600 python3 plugin/tests/run.py test_design_works 2>&1 | tail -40` → ✗ exit 1 · Ran 34 tests in 169.1s (30 jobs, 14 at a time; slowest: Rendered.test_a_document_figure_renders_near_its_size_and_is_told_apart_by_its_text 16s, Rendered.test_cards_low_contrast_and_scripted_fail_their_gates 5s, Rendered.test_icons_blank_clipped_still_and_duplicate_fail_their_gates 5s; cpu 40.8 s; waited 151 s of 169 s wall for a slot (89%), 1750 s summed over jobs; left free slots to others: a priority run 8 s of 169 s wall) / FAILED (1 classes: test_design_works.Dedupe) [ran] [tree 1c9aaf95f9d0] [world c30dcdb9a4] (2026-12-02T01:44:19Z)
- (step 1) `python3 plugin/tests/run.py -k test_a_new_work_is_compared test_design_works` → ✗ exit 1 · Ran 1 tests in 4.9s (1 jobs, 14 at a time; slowest: Dedupe 1s; cpu 2.3 s) / FAILED (1 classes: test_design_works.Dedupe) [ran] [tree 1c9aaf95f9d0] [world c30dcdb9a4] (2026-12-02T01:44:28Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_design_works 2>&1 | tail -25` → ✗ exit 1 · Ran 35 tests in 132.8s (30 jobs, 14 at a time; slowest: Rendered.test_a_document_figure_renders_near_its_size_and_is_told_apart_by_its_text 12s, Rende … red.test_cards_low_contrast_and_scripted_fail_their_gates 3s; cpu 32.6 s; waited 120 s of 133 s wall for a slot (90%), 1111 s summed over jobs; left free slots to others: a priority run 10 s of 133 s wall) / FAILED (3 classes: test_design_works.Rendered.test_icons_blank_clipped_still_and_duplicate_fail_their_gates, test_design_works.Rendered.test_a_small_real_difference_is_an_original_and_a_hair_or_colour_copy_is_not, test_design_works.Dedupe) [ran] [tree a6051b9b3ced] [world c30dcdb9a4] (2026-12-02T01:47:07Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_design_works 2>&1 | tail -25` → ✗ exit 1 · Ran 35 tests in 132.8s (30 jobs, 14 at a time; slowest: Rendered.test_a_document_figure_renders_near_its_size_and_is_told_apart_by_its_text 12s, Rende … red.test_cards_low_contrast_and_scripted_fail_their_gates 3s; cpu 32.6 s; waited 120 s of 133 s wall for a slot (90%), 1111 s summed over jobs; left free slots to others: a priority run 10 s of 133 s wall) / FAILED (3 classes: test_design_works.Rendered.test_icons_blank_clipped_still_and_duplicate_fail_their_gates, test_design_works.Rendered.test_a_small_real_difference_is_an_original_and_a_hair_or_colour_copy_is_not, test_design_works.Dedupe) [ran] [tree a6051b9b3ced] [world c30dcdb9a4] (2026-12-02T01:47:07Z)
## Log
- 2026-11-05T11:33:20Z created
- 2026-12-01T03:52:29Z set scope=['plugin/lib/sampo/works.py', 'plugin/tests/test_design_works.py']
- 2026-12-02T01:40:02Z lane: ~/.claude/foreman.lanes/T-3197 on foreman/T-3197
- 2026-12-02T01:40:05Z focused
- 2026-12-02T01:40:05Z predicted from its closes: 25 min, 1 attempt(s)
- 2026-12-02T01:49:15Z blocked: Exact dedupe can't be made sub-quadratic by banding: distance() counts only cells off by more than LEVEL=96, so a match can differ in many small cells and exact or coarse band keys miss real pairs. Measured on random thumbs with 4 big cell changes plus per-cell jitter (recall of all pairs within BAR): jitter3 24 bands/width 32 = 300/300, jitter30 = 65% (24 bands/width 96) and 0% at 12 bands, jitter60 = 4%. Exact all-pairs costs 50 us per distance: 223 s at 3,000 kept, 2,476 s at 10,000 (the per-work near scan doubles it). Options for the owner: (a) accept lossy recall for speed, (b) add numpy for a vectorised exact pass (constant factor only, new dependency), (c) keep exact O(n^2) until the store nears the measured limit. Red test (comparison count over 200 works, 20,099 vs 1,990 bound) recorded as step 1 evidence; code reverted.
- 2026-12-02T01:49:34Z lane removed: ~/.claude/foreman.lanes/T-3197
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6609 [FEATURE L, blocked, 10 steps] Batch: Design works part 4: fill to 3,000 kept…; UI card examples: fill the other ~3,120…; Opus-written art cards that …
- T-3111 [FEATURE M, active, 2 steps] Design works part 3: a gallery on the main site by type, with the user's picks and vetoes as the labels that set the bar (T-3104)
- T-3100 [FEATURE L, done, 4 steps] Card library at scale: tens of thousands of cards on every kind of work, browsable on the main site, each UI card with a rendered examp…
- decision 2026-11-13: [confidence: 90%] Snapshot before a one-way step: failing tests in plugin/tests/test_disk_pressure.py (doctor thresholds with a patched disk reading…
- similar past tasks were L: consider --tier L
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_svgcards.py, plugin/tests/test_works_grow.py
## Preflight
Changed in scope since this was planned (2026-11-05): plugin/lib/sampo/works.py, plugin/tests/test_design_works.py; re-ground the plan against them before editing
