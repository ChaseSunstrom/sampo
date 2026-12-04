---
id: T-6029
type: FEATURE
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/shot.py, plugin/tests/test_shot.py, plugin/lib/sampo/cli.py]
depends_on: []
source: user
created: 2026-11-22T23:54:50Z
updated: 2026-11-23T00:33:23Z
asked: derived
builder_model: sonnet
base: fe97c50ed7f2e7d239d718ee1a85c0847c964268
base_tree: e3e08150aac9d5500ca31688d949968fb94f68ac
predict_minutes: 6
predict_attempts: 1
plan0_at: 2026-11-22T23:55:16Z
plan0_scope: [plugin/lib/sampo/shot.py, plugin/tests/test_shot.py, plugin/lib/sampo/cli.py]
builder_returned: 2026-11-23T00:04:00Z
pilot_for: 2026-11-23T00:04:00Z
reviewed_tip: fdd64b008474eea83c7f61be3fca7eb7df33fbf6
ptier: small
ptier_why: claimed S
accepted_tip: fdd64b008474eea83c7f61be3fca7eb7df33fbf6
accepted_at: 1795392284.4
review_tree: a01b93aed047
pilot_done_for: 2026-11-23T00:04:00Z
pilot_done_tip: fdd64b008474eea83c7f61be3fca7eb7df33fbf6
pilot_outcome: exception
inferred_deps: [T-3731, T-3739]
inferred_why: T-3731: named in its request; T-3739: named in its request
lane_stop: merged 2026-11-23T00:22:15Z
verified: strong
---
# sampo shot --height H and --full: capture below the fold — the live Board's 14 panels show only 9 in shot's fixed 1280x800/--width viewport, and a raw headless --screenshot never settles on the animated page; T-3731's and T-3739's QA screenshot steps wait on it
## Raw request
> sampo shot --height H and --full: capture below the fold — the live Board's 14 panels show only 9 in shot's fixed 1280x800/--width viewport, and a raw headless --screenshot never settles on the animated page; T-3731's and T-3739's QA screenshot steps wait on it
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo shot URL --full captures the whole page height (Page.getLayoutMetrics contentSize, captureBeyondViewport) and --height H sets the viewport height (bounded like --width), both with --width/--scheme/frames; tests drive a page taller than the viewport and check the PNG height — verify with `python3 plugin/tests/run.py test_shot`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: a tall local file page; --full PNG height = content height; --height bounds and usage errors
2. [x] shot.py: --height in views()/view(), --full via getLayoutMetrics + captureBeyondViewport on every frame and the poster
## Resume here
## Docs impact
shot.py module docstring and the --height/--full help in cli.py
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_shot 2>&1 | tail -40` → ✗ exit 1 · Ran 15 tests in 59.8s (5 jobs, 16 at a time; slowest: FullPage 15s, Shots 12s, Harness 0s; cpu 14.9 s; waited 24 s of 60 s wall for a slot (40%), 69 s summed over jobs) / FAILED (1 classes: test_shot.FullPage) [ran] [tree 38945d19d689] [world c30dcdb9a4] (2026-11-22T23:58:47Z)
- (step 1) `python3 plugin/tests/run.py test_shot -k FullPage` → exit 0 · Ran 6 tests in 24.9s (6 jobs, 16 at a time; slowest: FullPage.test_full_shoots_every_frame_the_poster_and_every_view_whole 10s, FullPage.test_full_is_the_whole_page_whatever_the_viewport 5s, FullPage.test_the_viewport_stops_at_the_fold_and_height_moves_the_fold 3s; cpu 8.7 s; waited 20 s of 25 s wall for a slot (81%), 76 s summed over jobs) / OK [ran] [tree a01b93aed047] [world c30dcdb9a4] (2026-11-23T00:00:50Z)
- (step 2) `python3 plugin/tests/run.py test_shot test_fmshot` → exit 0 · Ran 8 tests in 36.1s (7 jobs, 16 at a time; slowest: FullPage.test_full_shoots_every_frame_the_poster_and_every_view_whole 11s, FullPage.test_full_is_the_whole_page_whatever_the_viewport 5s, FullPage.test_the_viewport_stops_at_the_fold_and_height_moves_the_fold 3s; cpu 16.6 s; waited 20 s of 36 s wall for a slot (56%), 89 s summed over jobs); 44 more green in the cache / OK [ran] [tree a01b93aed047] [world c30dcdb9a4] (2026-11-23T00:01:28Z)
- (audit intent) `lead read of the builder report + FullPage tests on real Chromium (6), bounds refused before launch` → --full captures whole page in every frame/poster/view; --height bounded 1..10000 [tree a01b93aed047] (2026-11-23T00:04:42Z)
- (audit adversary) `lead read of the builder report + FullPage tests on real Chromium (6), bounds refused before launch` → height digits-only, page height type-checked and clamped to decoder caps, echoed through _safe; nothing fails open [tree a01b93aed047] (2026-11-23T00:04:43Z)
- (ac 1) `python3 plugin/tests/run.py test_shot` → exit 0 · Ran 9 tests in 27.6s (8 jobs, 16 at a time; slowest: Shots 13s, FullPage.test_full_shoots_every_frame_the_poster_and_every_view_whole 11s, FullPage.test_full_is_the_whole_page_whatever_the_viewport 6s; cpu 18.4 s; left free slots to others: fair share 1 s of 28 s wall); 6 more green in the cache / OK [ran] [tree cb23658e5946] [world c30dcdb9a4] (2026-11-23T00:23:47Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fdd64b008)` → as recorded before the merge, after lane tip fdd64b008 [tree cb23658e5946] (2026-11-23T00:23:47Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fdd64b008)` → as recorded before the merge, after lane tip fdd64b008 [tree cb23658e5946] (2026-11-23T00:23:47Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fdd64b008)` → as recorded before the merge, after lane tip fdd64b008 [tree cb23658e5946] (2026-11-23T00:23:47Z)
## Log
- 2026-11-22T23:54:50Z created
- 2026-11-22T23:54:56Z set scope=['plugin/lib/sampo/shot.py', 'plugin/tests/test_shot.py', 'plugin/lib/sampo/cli.py']
- 2026-11-22T23:54:58Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6029.builder.md
- 2026-11-22T23:55:16Z focused
- 2026-11-22T23:55:16Z predicted from its closes: 6 min, 1 attempt(s)
- 2026-11-23T00:04:00Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-23T00:05:52Z lane pilot: fm audit run: no verdict for self (no '## <lens>: ok | changes needed' section in its reply (ended: ...*`sampo task audit` and `sampo log final_audit`:** not run. I have no shell. ## self: changes needed))
- 2026-11-23T00:22:15Z merged worktree-agent-a48651201597c4333 in merge train
- 2026-11-23T00:24:00Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T00:24:06Z done
- 2026-11-23T00:24:06Z land: close commit pending
- 2026-11-23T00:33:22Z committed 14c5a2f27 (1 file)
- 2026-11-23T00:33:22Z land: close committed
- 2026-11-23T00:33:23Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a48651201597c4333
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-1636 [FEATURE M, done, 3 steps] fm shot: viewport and frame captures and a poster frame per animated page, or a stated reason without a browser — lesson: Headless Chro…
- playbook Motion: choreography, timing and reduced motion (fm playbooks show ui/motion)
- T-3739 [FEATURE M, active, 5 steps] Board layouts: customize and resize the Board's panels, globally and per project: a layout (panel order, column span 1-3, height, hid…
- decision 2026-11-08: T-3699: keep the Board's 5-minute idle read (db79cedb9) and revert the key-press-only read (6ca186e20): an idle board frozen until a key press shows…
- similar past tasks were M: consider --tier M
- the similar finished task took 3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_check_progress.py, plugin/test…
## Close fields
CHANGELOG: sampo shot --height H sets the viewport's height and --full shoots the whole page below the fold (getLayoutMetrics + captureBeyondViewport, up to 16384 px) in the viewport shot, every frame and the poster (T-6029).
TITLE: sampo shot --height and --full: capture below the fold (T-6029)
LESSON: a screenshot tool's viewport is a hidden cap on what it can show; give every capture bound a flag and a stated limit, and clamp to the decoder's own caps so the output stays readable.
NUMBERS: none: a new capability, no metric moved
DOCS: shot.py module docstring and the --height/--full help in cli.py
LENSES: cost: one extra getLayoutMetrics call per shot, only under --full, times ~100 agents is negligible, but the poster decode of a tall page is about 1 s per megapixel per frame; error: a browser that gives no content size fails that page and the run exits 1, a bad --height is refused before a browser starts, nothing fails open; races: a page that grows between the metrics call and the capture is clipped to the height read; test: FullPage.test_full_is_the_whole_page_whatever_the_viewport fails without the change (--full and --height are unrecognized); input: --height is checked as ASCII digits 1 to 10000, the page's reported height is type-checked and clamped, and the value is passed through _safe when echoed.
## Measurements
none: a new capability, no metric moved
## Lessons
- a screenshot tool's viewport is a hidden cap on what it can show; give every capture bound a flag and a stated limit, and clamp to the decoder's own caps so the output stays readable.
## Files touched
- plugin/tests/test_shot.py
- plugin/lib/sampo/shot.py
- plugin/lib/sampo/cli.py
