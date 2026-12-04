---
id: T-6566
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: [plugin/tests/test_art_card_pair.py]
depends_on: []
source: user
created: 2026-11-26T00:23:25Z
updated: 2026-11-26T00:38:36Z
asked: verbatim
builder_model: haiku
base: 715b13004e456b1ee52d0f66f129e82328de677c
base_tree: 4cde3200ce8bf98b9b7391a9e711e38a24280faf
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-26T00:26:49Z
plan0_scope: [plugin/tests/test_art_card_pair.py]
base_note: Calibration: this plan states Choice 75% where PERFORMANCE M closes (170) held on the first finish 95% of the time: 20 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
review_tree: e27bf232eb4c
changes_asked: ad2b4fbf03e3db3e2
changes_asked_at: 2026-11-26T00:31:26Z
changes_asked_tree: cfdf0f36dd89
ptier: trivial
ptier_why: tests only
verified: strong
unproven: [perf-typed]
builder_returned: 2026-11-26T00:34:18Z
reviewed_tip: 24f37a636584dcfc35350fd5ed56ad7381ca1dfd
accepted_tip: 24f37a636584dcfc35350fd5ed56ad7381ca1dfd
accepted_at: 1795653317.8
pilot_outcome: accepted
lane_stop: merged 2026-11-26T00:38:30Z
---
# Slim test_art_card_pair.Check (605 s, Chrome swiftshader renders) under 30 s: render…
## Raw request
> PERF: Slim test_art_card_pair.Check (605 s, Chrome swiftshader renders) under 30 s: render once per module (setUpClass) or stub the renderer for logic tests, keep one real render. @plugin/tests/test_art_card_pair.py DONE-WHEN: the class runs under 30 s and stays green :: python3 plugin/tests/run.py test_art_card_pair
## Interpretation
Reading 1 (chosen): test_art_card_pair.Check takes ~605 s because each test renders through headless Chrome (swiftshader). Keep one real render per module and test the rest of the logic on its inputs (the card HTML, sizes, the pair check) without a browser. Reading 2 (rejected): delete the render tests; rejected, the real render is what catches broken cards.
## Assumptions (confidence)
## Acceptance criteria
- [x] test_art_card_pair runs under 30 s wall and stays green, with at least one real Chrome render kept — verify with `python3 plugin/tests/run.py test_art_card_pair`
## Non-goals
## Approach (options → choice → why)
1. Use what exists: setUpClass renders the cards once and the tests read the shared result; logic-only tests call the pure functions; likely outcome: <30 s; fails if: tests mutate per-test state before rendering (then split those into a small class). 2. Do less: Mock Chrome entirely; fails if: no test proves a real render. 3. Lower resolution only; fails if: still minutes. Choice 1 (75%).
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/run.py, plugin/tests/runcover.py, plugin/tests/test_run_cache.py, plugin/cards/_lib/artkit.py, plugin/cards/art-abstract/card.json.
## Execution prompt
## Steps
1. [x] profile the class, share renders in setUpClass, move logic checks off the browser
## Resume here
## Docs impact
none: a test-only change; the file's comment records the render split
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_art_card_pair` → exit 0 · Ran 0 tests in 6.7s (0 jobs, 16 at a time; slowest: ; cpu 6.4 s); 11 more green in the cache / OK [ran] [tree cfdf0f36dd89] [world c30dcdb9a4] (2026-11-26T00:29:30Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_art_card_pair` → exit 0 · Ran 11 tests in 5.1s (7 jobs, 16 at a time; slowest: Check.test_render_art_abstract_default 4s, Check.test_render_art_landscape_default 4s, Draw 1s; cpu 21.1 s) / OK [ran] [tree cfdf0f36dd89] [world c30dcdb9a4] (2026-11-26T00:29:42Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_art_card_pair 2>&1 | tail -2` → exit 0 · OK [ran] [tree a13e79255240] [world c30dcdb9a4] (2026-11-26T00:31:53Z)
- (ac 1) `python3 plugin/tests/run.py test_art_card_pair` → exit 0 · Ran 2 tests in 10.6s (1 jobs, 16 at a time; slowest: Confined 1s; cpu 10.2 s); 9 more green in the cache / OK [ran] [tree a13e79255240] [world c30dcdb9a4] (2026-11-26T00:32:20Z)
- `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_art_card_pair` → exit 0 · Ran 11 tests in 5.0s (7 jobs, 16 at a time; slowest: Check.test_render_art_abstract_default 4s, Check.test_render_art_landscape_default 4s, Draw 1s; cpu 20.8 s) / OK [ran] [tree a13e79255240] [world c30dcdb9a4] (2026-11-26T00:32:20Z)
- (audit intent) `intent + adversary via sampo:fm-reviewer (read-only, one pass); adversary sinks in callcards checked, none touched` → changes needed → render count measured (5.1 s wall, 6.2 s on -j 2); Chromium skip is repo-wide, captured to T-5151 [tree a13e79255240] (2026-11-26T00:32:20Z)
- (audit adversary) `intent + adversary via sampo:fm-reviewer (read-only, one pass); adversary sinks in callcards checked, none touched` → ok, no sink changed by the diff [tree a13e79255240] (2026-11-26T00:32:20Z)
- (audit self) `intent + adversary via sampo:fm-reviewer (read-only, one pass); adversary sinks in callcards checked, none touched` → no findings [tree a13e79255240] (2026-11-26T00:32:20Z)
- `python3 plugin/tests/run.py test_art_card_pair` → python3 plugin/tests/run.py test_art_card_pair: 7.301s → 6.896s (5 runs each) [ran] [tree e225567544ef] [world c30dcdb9a4] (2026-11-26T00:34:08Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e225567544ef] (2026-11-26T00:34:36Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree e27bf232eb4c] (2026-11-26T00:35:15Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e27bf232eb4c] (2026-11-26T00:35:16Z)
## Log
- 2026-11-26T00:23:25Z created
- 2026-11-26T00:26:44Z lane: ~/.claude/foreman.lanes/T-6566 on foreman/T-6566
- 2026-11-26T00:26:49Z focused
- 2026-11-26T00:26:49Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-26T00:26:52Z focused
- 2026-11-26T00:32:22Z done
- 2026-11-26T00:32:26Z committed 26967417f (2 files)
- 2026-11-26T00:34:18Z fm run: its session returned; the lane pilot reviews it
- 2026-11-26T00:38:30Z merged foreman/T-6566 in merge train
- 2026-11-26T00:38:36Z lane removed: ~/.claude/foreman.lanes/T-6566
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3252 [PERFORMANCE L, dropped, 4 steps] PERF: Sampo's work shouldn't eat the whole CPU, and should get faster. Measured…
- T-6567 [PERFORMANCE M, planned, 1 steps] Slim the exam KeptArm classes (test_exam_think.KeptArm 523 s,…
- T-6568 [PERFORMANCE M, planned, 1 steps] Slim test_live_page.Page (357 s), test_smith_small.PlanForm (289 s) and…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Measurements
test_art_card_pair wall: 605 s render CPU across 17 renders (63 s wall, 21 tests, loaded box) → 5.1 s wall, 11 tests, uncached (6.2 s with -j 2)
python3 plugin/tests/run.py test_art_card_pair: 7.301s → 6.896s (5 runs each)
## Lessons
- Renders under the runner cost about 10× standalone CPU; one per card keeps a real render at a fraction of the wall
## Files touched
- plugin/tests/test_art_card_pair.py
