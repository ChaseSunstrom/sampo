---
id: T-7306
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/works.py, plugin/tests/test_design_works.py]
depends_on: []
source: discovered
created: 2026-11-27T10:47:56Z
updated: 2026-11-28T06:58:09Z
asked: derived
plan_verify: [python3 -m pytest plugin/tests/test_design_works.py -q]
base: a1f413e4c9fa57a108e997c169376a3d99109427
base_tree: 3316cc167cc97be93033f188e03b8e79a840e601
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-28T05:03:27Z
plan0_scope: [plugin/lib/sampo/works.py, plugin/tests/test_design_works.py]
builder_model: haiku
review_tree: ec0d046f1743
changes_asked: abd6cea81a7fbfb66
changes_asked_at: 2026-11-28T05:12:10Z
changes_asked_tree: 8b15332a024a
ptier: small
ptier_why: claimed S
verified: strong
builder_returned: 2026-11-28T05:40:17Z
returned_tip: e34cc8bf16c9a8172d07eca75c7cee39a0c61f70
pilot_for: 2026-11-28T05:40:17Z
reviewed_tip: 7b1bcd2adc135686107df2b9149e1ee4029da78c
accepted_tip: 7b1bcd2adc135686107df2b9149e1ee4029da78c
accepted_at: 1795847993.1
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-11-28T05:40:17Z
pilot_done_tip: e34cc8bf16c9a8172d07eca75c7cee39a0c61f70
pilot_done_at: 2026-11-28T06:39:57Z
lane_stop: merged 2026-11-28T06:58:03Z
---
# Finish the works sanitiser check: image() and feImage/SMIL coverage in works.inspect before site SVGs open with no CSP
## Raw request
> Finish the works sanitiser check: image() and feImage/SMIL coverage in works.inspect before site SVGs open with no CSP
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] feImage and SMIL href/on targets are refused by inspect — verify with `python3 plugin/tests/run.py test_design_works`
- [x] image() in a style rule or an attribute is refused by inspect — verify with `python3 plugin/tests/run.py test_design_works`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] add the missing element and attribute refusals with tests
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_design_works` → exit 0 · Ran 0 tests in 5.3s (0 jobs, 16 at a time; slowest: ; cpu 4.4 s); 32 more green in the cache / OK [ran] [tree 8b15332a024a] [world c30dcdb9a4] (2026-11-28T05:09:25Z)
- (ac 1) `python3 plugin/tests/run.py test_design_works` → exit 0 · Ran 0 tests in 5.4s (0 jobs, 16 at a time; slowest: ; cpu 4.4 s); 32 more green in the cache / OK [ran] [tree 8b15332a024a] [world c30dcdb9a4] (2026-11-28T05:09:35Z)
- (step 1) `python3 plugin/tests/run.py test_design_works` → ✗ exit 1 · Ran 18 tests in 19.8s (1 jobs, 16 at a time; slowest: StaticGates 4s; cpu 12.9 s); 14 more green in the cache / FAILED (1 classes: test_design_works.StaticGates) (start tree + this task's tests) [ran] [tree 8b15332a024a] [world c30dcdb9a4] (2026-11-28T05:09:56Z)
- (step 1) `python3 plugin/tests/run.py test_design_works` → exit 0 · Ran 0 tests in 5.8s (0 jobs, 16 at a time; slowest: ; cpu 4.3 s); 32 more green in the cache / OK [ran] [tree 8b15332a024a] [world c30dcdb9a4] (2026-11-28T05:09:56Z)
- (step 1) `python3 plugin/tests/run.py test_design_works` → exit 0 · Ran 32 tests in 44.8s (12 jobs, 16 at a time; slowest: Rendered.test_a_document_figure_renders_near_its_size_and_is_told_apart_by_its_text 11s, StaticGates 3s, Rendered.test_icons_blank_clipped_still_and_duplicate_fail_their_gates 3s; cpu 29.5 s; waited 34 s of 45 s wall for a slot (75%), 82 s summed over jobs) / OK [ran] [tree acf2a3f3bda0] [world c30dcdb9a4] (2026-11-28T05:14:20Z)
- (ac 1) `python3 plugin/tests/run.py test_design_works` → exit 0 · Ran 0 tests in 5.4s (0 jobs, 16 at a time; slowest: ; cpu 4.3 s); 32 more green in the cache / OK [ran] [tree acf2a3f3bda0] [world c30dcdb9a4] (2026-11-28T05:14:30Z)
- (ac 2) `python3 plugin/tests/run.py test_design_works` → exit 0 · Ran 0 tests in 6.3s (0 jobs, 16 at a time; slowest: ; cpu 4.8 s); 32 more green in the cache / OK [ran] [tree acf2a3f3bda0] [world c30dcdb9a4] (2026-11-28T05:14:31Z)
- (step 1) `python3 plugin/tests/run.py test_design_works` → ✗ exit 1 · Ran 25 tests in 43.6s (8 jobs, 16 at a time; slowest: Rendered.test_a_document_figure_renders_near_its_size_and_is_told_apart_by_its_text 10s, StaticGates 3s, Rendered.test_icons_blank_clipped_still_and_duplicate_fail_their_gates 3s; cpu 33.4 s; waited 16 s of 44 s wall for a slot (36%), 70 s summed over jobs); 7 more green in the cache / FAILED (1 classes: test_design_works.StaticGates) (start tree + this task's tests) [ran] [tree acf2a3f3bda0] [world c30dcdb9a4] (2026-11-28T05:15:15Z)
- (step 1) `python3 plugin/tests/run.py test_design_works` → exit 0 · Ran 0 tests in 5.1s (0 jobs, 16 at a time; slowest: ; cpu 4.4 s); 32 more green in the cache / OK [ran] [tree acf2a3f3bda0] [world c30dcdb9a4] (2026-11-28T05:15:15Z)
- (audit self) `self review of the final works.py diff` → clean: _plain, SMIL_LOWER, URL_LEAD and CSS_URL only tighten refusals; valid '#' refs and data:image/ img src still pass; inspect and sanitise_html use the same helper; 108 tests OK without cache [tree acf2a3f3bda0] (2026-11-28T05:15:32Z)
- (audit adversary) `fm-reviewer pass on the pre-fix diff` → 2 findings fixed (element-name case; NBSP-led href and url()) with red->green cases; intent finding added as criterion 2; not re-reviewed after the fix [tree acf2a3f3bda0] (2026-11-28T05:15:33Z)
- (ac 1) `python3 plugin/tests/run.py test_design_works` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T05:15:15Z [ran] [tree acf2a3f3bda0] [world c30dcdb9a4] (2026-11-28T05:15:51Z)
- (ac 2) `python3 plugin/tests/run.py test_design_works` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T05:15:15Z [ran] [tree acf2a3f3bda0] [world c30dcdb9a4] (2026-11-28T05:15:51Z)
- (audit edge) `self + adversary (fm-reviewer on pre-fix diff; two findings fixed, red->green covered)` → NBSP-led href/url() and uppercase SMIL/script/style names now refused, covered by tests [tree acf2a3f3bda0] (2026-11-28T05:15:51Z)
- (audit intent) `self + adversary (fm-reviewer on pre-fix diff; two findings fixed, red->green covered)` → image() criterion added and covered [tree acf2a3f3bda0] (2026-11-28T05:15:51Z)
- (audit self) `self + adversary (fm-reviewer on pre-fix diff; two findings fixed, red->green covered)` → no findings [tree acf2a3f3bda0] (2026-11-28T05:15:51Z)
- `python3 plugin/tests/run.py test_design_works` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T05:15:51Z [ran] [tree acf2a3f3bda0] [world c30dcdb9a4] (2026-11-28T05:16:16Z)
- (audit edge) `self + adversary (fm-reviewer on pre-fix diff; two findings fixed, red->green covered)` → NBSP-led href/url() and uppercase SMIL/script/style names now refused, covered by tests [tree acf2a3f3bda0] (2026-11-28T05:16:16Z)
- (audit intent) `self + adversary (fm-reviewer on pre-fix diff; two findings fixed, red->green covered)` → image() criterion added and covered [tree acf2a3f3bda0] (2026-11-28T05:16:16Z)
- (audit self) `self + adversary (fm-reviewer on pre-fix diff; two findings fixed, red->green covered)` → no findings [tree acf2a3f3bda0] (2026-11-28T05:16:16Z)
- (ac 1) `python3 plugin/tests/run.py test_design_works` → exit 0 · Ran 7 tests in 32.0s (7 jobs, 16 at a time; slowest: Rendered.test_a_document_figure_renders_near_its_size_and_is_told_apart_by_its_text 11s, Rendered.test_icons_blank_clipped_still_and_duplicate_fail_their_gates 3s, Rendered.test_a_faint_badge_or_a_faint_line_fails_beside_clear_body_text 3s; cpu 24.8 s; waited 18 s of 32 s wall for a slot (56%), 43 s summed over jobs); 25 more green in the cache / OK [ran] [tree ff11406e8b3b50a345eacbfae7e441065052a62c] [world c30dcdb9a4] (2026-11-28T05:40:58Z)
- (ac 2) `python3 plugin/tests/run.py test_design_works` → exit 0 · Ran 0 tests in 5.9s (0 jobs, 16 at a time; slowest: ; cpu 4.4 s); 32 more green in the cache / OK [ran] [tree ff11406e8b3b50a345eacbfae7e441065052a62c] [world c30dcdb9a4] (2026-11-28T05:40:58Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree ff11406e8b3b] (2026-11-28T06:33:44Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree ff11406e8b3b] (2026-11-28T06:33:44Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree ec0d046f1743] (2026-11-28T06:39:31Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree ec0d046f1743] (2026-11-28T06:39:33Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree ec0d046f1743] (2026-11-28T06:39:34Z)
## Log
- 2026-11-27T10:47:56Z created
- 2026-11-27T12:29:35Z planning pass: scope plugin/lib/sampo/works.py, plugin/tests/test_design_works.py
- 2026-11-28T05:03:24Z lane: ~/.claude/foreman.lanes/T-7306 on foreman/T-7306
- 2026-11-28T05:03:27Z focused
- 2026-11-28T05:03:27Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-28T05:03:53Z focused
- 2026-11-28T05:09:16Z criterion 1 verify: `python3 plugin/tests/run.py test_works_gallery` → `python3 plugin/tests/run.py test_design_works`
- 2026-11-28T05:12:58Z hypothesis: works.inspect keeps SMIL/script/style and NBSP-led href/url() that browsers read as outside refs; fix = case-fold element names, URL_LEAD for href, CSS-space-only url(); testing with the full works modules
- 2026-11-28T05:16:21Z affected tests waived: run worker may not run the full check; the affected set is 75 of 749 test files, and sampo run runs the gates when it merges this lane
- 2026-11-28T05:16:29Z done
- 2026-11-28T05:16:37Z committed 347bd0d71 (3 files)
- 2026-11-28T05:16:46Z scope/verify: criterion 1 verify named test_works_gallery, a module that does not exist; pointed at test_design_works, the module holding the sanitiser tests (the task's own plan_verify)
- 2026-11-28T05:40:17Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T06:58:03Z merged foreman/T-7306 in merge train
- 2026-11-28T06:58:09Z lane removed: ~/.claude/foreman.lanes/T-7306
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3111 [FEATURE M, blocked, 2 steps] Design works part 3: a gallery on the main site by type, with the user's picks and vetoes as the labels that set the bar (T-3104)
- T-3247 [FEATURE M, done, 5 steps] README figures (T-3245 part 1): demo/readme_figures.py draws every README table and four real-data charts as light and dark SVGs in Sam…
- T-5155 [FEATURE M, planned, 1 steps] The page plays the kit SMIL; the old marks retired
- decision 2026-11-25: [check: python3 plugin/tests/run.py test_panel_motion] panelmotion.frame evaluates the SMIL subset at phase 0 before the terminal draws
- similar past tasks were M: consider --tier M
- the similar finished task took 5 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_svgcards.py, plugin/tests/test_works_grow.py
## Files touched
- plugin/tests/test_design_works.py
- plugin/lib/sampo/works.py
