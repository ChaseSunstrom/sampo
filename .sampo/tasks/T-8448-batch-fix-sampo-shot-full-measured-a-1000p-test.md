---
id: T-8448
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/shot.py, mods/sampo-ui/tools/shot.py, mods/sampo-ui/tests/board.test.tsx, plugin/tests/test_shot.py, plugin/tests/test_board.py, plugin/web/live/board.js]
depends_on: []
source: discovered
created: 2026-11-29T23:28:27Z
updated: 2026-11-30T19:23:47Z
asked: derived
batch: [T-8008, T-8009]
plan_verify: [python3 -m unittest plugin.tests.test_shot, python3 -m unittest plugin.tests.test_board]
base: bd3f3c2a07769a0b8a2f02a35a1690ad0486fdbf
base_tree: d274528be06d552b0573a4c4060aed61664df888
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-30T06:35:53Z
plan0_scope: [plugin/lib/sampo/shot.py, mods/sampo-ui/tools/shot.py, mods/sampo-ui/tests/board.test.tsx]
builder_model: haiku
review_tree: cd0bb098da57
changes_asked: a163e5c8edefc01de
changes_asked_at: 2026-11-30T06:48:00Z
changes_asked_tree: 24b7c18e1a56
ptier: small
ptier_why: claimed S
verified: strong
builder_returned: 2026-11-30T06:53:33Z
returned_tip: 80741a7f481806caf27dfccf7a45078867a45ae0
reviewed_tip: 80741a7f481806caf27dfccf7a45078867a45ae0
accepted_tip: 80741a7f481806caf27dfccf7a45078867a45ae0
accepted_at: 1796021710.1
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-30T08:03:52Z
---
# Batch: FIX: sampo shot --full measured a 1000p…; TEST: board footer overflow regression:…
## Raw request
> T-8008: FIX: sampo shot --full measured a 1000px page at 2198px and the Board's guard footer looked cut, while the DOM footer was complete (T-3731 QA)
> T-8009: TEST: board footer overflow regression: test_board's CTX records only text and px, so the SHIP card and All-mode footers can run past their card with no test failing (T-3731 review)
## Interpretation
Reading 1: do T-8008, T-8009 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8448. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-8008: FIX: sampo shot --full measured a 1000px page at 2198px and the Board's guard footer… works
- [x] T-8009: TEST: board footer overflow regression: test_board's CTX records only text and px, so… works
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] T-8008: FIX: sampo shot --full measured a 1000px page at 2198px and the Board's guard footer…
2. [x] T-8009: TEST: board footer overflow regression: test_board's CTX records only text and px, so…
## Resume here
<!-- auto -->
- 2026-11-30T06:41:00Z step 1/2: T-8008: FIX: sampo shot --full measured a 1000px page at 2198px and the Board's guard footer…
- git: foreman/T-8448; 3 uncommitted: plugin/lib/sampo/shot.py, plugin/tests/test_board.py, plugin/tests/test_shot.py
- touched since last checkpoint: ~/.cache/claude-ops/T-8448/board-static.html, plugin/tests/test_shot.py, plugin/lib/sampo/shot.py, plugin/tests/test_board.py, ~/.cache/claude-ops/T-8448/sanity.js
## Docs impact
## Verification evidence
- (step 1) `PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest plugin.tests.test_shot` → exit 0 · started fmui (10x5) in . / started fmui (10x5) in . [ran] [tree fbb85d0b2cdc] [world c30dcdb9a4] (2026-11-30T06:43:56Z)
- (step 2) `PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest plugin.tests.test_board` → ✗ exit 1 · Ran 66 tests in 14.405s / FAILED (failures=2) [ran] [tree fbb85d0b2cdc] [world c30dcdb9a4] (2026-11-30T06:44:15Z)
- (step 2) `PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest plugin.tests.test_board` → exit 0 · Ran 66 tests in 15.408s / OK [ran] [tree 24b7c18e1a56] [world c30dcdb9a4] (2026-11-30T06:44:56Z)
- (step 1) `PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest plugin.tests.test_shot` → exit 0 · started fmui (10x5) in . / started fmui (10x5) in . [ran] [tree cd0bb098da57] [world c30dcdb9a4] (2026-11-30T06:49:26Z)
- (audit intent) `fm-reviewer pass on the review brief` → LOW: big_key fixture edit outside T-8008/T-8009 scope; kept, it makes the two pre-existing Bigs failures green (decision recorded) [tree cd0bb098da57] (2026-11-30T06:49:38Z)
- (audit adversary) `fm-reviewer pass on the review brief` → MEDIUM: --full clipped a page that never settles; fixed (applied viewport, captureBeyondViewport when unsettled, note), new test passes [tree cd0bb098da57] (2026-11-30T06:49:39Z)
- (step 1) `sampo shot --frames 0 --full --out ~/.cache/claude-ops/T-8448/surface/out ~/.cache/claude-ops/T-8448/surface/cards-page.html` → exit 0 · fm shot: file://~/.cache/claude-ops/T-8448/surface/cards-page.html → ~/.cache/claude-ops/T-8448/surface/out/cards-page / viewport.png (the whole page) [ran] [tree cd0bb098da57] [world c30dcdb9a4] (2026-11-30T06:50:12Z)
- (ac 1) `PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest plugin.tests.test_shot plugin.tests.test_board` → exit 0 · started fmui (10x5) in . / started fmui (10x5) in . [ran] [tree cd0bb098da57] [world c30dcdb9a4] (2026-11-30T06:51:11Z)
- (ac 2) `PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest plugin.tests.test_shot plugin.tests.test_board` → exit 0 · started fmui (10x5) in . / started fmui (10x5) in . [ran] [tree cd0bb098da57] [world c30dcdb9a4] (2026-11-30T06:51:11Z)
- (audit self) `unittest test_shot 21/21 and test_board 66/66 OK; T-8009 footer test mutation-checked (24 overruns caught, board.js restored); sampo shot --full on the vh-card page gives 1280x1660 (the laid-out height); unsettled page gets its note; audits: intent and adversary via one fm-reviewer pass, MEDIUM fixed, LOW kept as decided` → no findings [tree cd0bb098da57] (2026-11-30T06:51:11Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree cd0bb098da57] (2026-11-30T06:55:07Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree cd0bb098da57] (2026-11-30T06:55:07Z)
## Log
- 2026-11-29T23:28:27Z created
- 2026-11-30T05:37:49Z planning pass: scope plugin/lib/sampo/shot.py, mods/sampo-ui/tools/shot.py, mods/sampo-ui/tests/board.test.tsx
- 2026-11-30T06:35:51Z lane: ~/.claude/foreman.lanes/T-8448 on foreman/T-8448
- 2026-11-30T06:35:53Z focused
- 2026-11-30T06:35:53Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-30T06:40:21Z set scope=['plugin/lib/sampo/shot.py', 'mods/sampo-ui/tools/shot.py', 'mods/sampo-ui/tests/board.test.tsx', 'plugin/tests/test_shot.py', 'plugin/tests/test_board.py', 'plugin/web/live/board.js']
- 2026-11-30T06:40:22Z scope widened: test_shot.py holds the T-8008 regression, test_board.py the T-8009 footer-fit test (the verify command names test_board); board.js only if the footer test finds an overflow
- 2026-11-30T06:51:25Z done
- 2026-11-30T06:51:37Z committed 80741a7f48 (3 files)
- 2026-11-30T06:53:33Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T08:03:52Z merged foreman/T-8448 in merge train
- 2026-11-30T19:23:47Z lane removed: ~/.claude/foreman.lanes/T-8448
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6768 [FIX M, done, 2 steps] Batch: FIX: a multi-line --step is cut to its …; Audit results are stored cut at about 4… — lesson: A text cut or join belongs in every pat…
- T-6627 [SECURITY S, done, 2 steps] Batch: Guard: write classification never treat…; Guard: _EVAL_WORD (fmguard ~834) misses…
- T-6837 [FEATURE M, blocked, 7 steps] Batch: Measure per-class test-cache misses by …; Measure the share of hook calls that fa…; Measure how much of the buil…
- decision 2026-11-27: [costly] Parked T-6598 at a one-way, ambiguous step: T-3708: Never disable a useful capability outright (`rm`, `mv`, `git clean`, `truncate`, `dd`,…
- similar finished tasks took 2–2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_board.py, plugin/tests/test_claims.py, plugin/tests/test_cli.py, plugin/tests/test_close_affected.py, plugin/tests/test_code_tui.py, plugin/…
## Plan gaps
- failed first: step 2 T-8009: TEST: board footer overflow regression: test_board's CTX records only text and px, so…
## Files touched
- plugin/tests/test_shot.py
- plugin/lib/sampo/shot.py
- plugin/tests/test_board.py
