---
id: T-5283
type: FEATURE
tier: S
status: done
priority: normal
scope: [plugin/tests/test_face_media.py, site/assets/foreman.svg, site/assets/poster.jpg, plugin/tests/test_docs.py]
depends_on: []
source: user
created: 2026-11-19T06:13:26Z
updated: 2026-11-27T04:48:17Z
parent: T-4331
big_key: c3
big_sig: 72aa1d9d
harness_plan: big
builder_model: haiku
big_base: 3331b32be420208b344fc9058f7c63b7c1e19bef
base: d590945f5837807253ce5c9905137112cd9aa3ff
base_tree: 6bd785f3625b817559c8af737d0c6a225ff439b5
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-25T17:22:01Z
plan0_scope: [plugin/tests/test_face_media.py, site/assets/foreman.svg, site/assets/poster.jpg]
recoveries: [run_unfinished@2026-11-25T17:29:02Z, run_unfinished@2026-11-25T18:33:36Z]
run_kept: ~/.claude/foreman.lanes/T-5283
pilot_for: tip:ba99472886e00e14550d9fd9477ad8d14793dc26
review_tree: e5f5983aa7e4
deferred_to: T-7016
deferred_tree: e5f5983aa7e4
reviewed_tip: be2e6518e10b972b3c0932802634ba41e0b6087f
ptier: small
ptier_why: claimed S
accepted_tip: be2e6518e10b972b3c0932802634ba41e0b6087f
accepted_at: 1795737076.8
pilot_outcome: accepted
pilot_done_for: tip:ba99472886e00e14550d9fd9477ad8d14793dc26
pilot_done_tip: ba99472886e00e14550d9fd9477ad8d14793dc26
pilot_done_at: 2026-11-26T23:51:19Z
lane_stop: merged 2026-11-27T00:52:54Z
verified: strong
unproven: [meaning]
---
# Logo and media claims current
## Raw request
> Child c3 of T-4331 (The face): Logo and media claims current
## Interpretation
T-4331's Design, the interfaces this child touches:
- decision: site/assets/foreman.svg keeps its path for old pointers but becomes a link to design/sampo/logo/icon-16.svg, the file sampo.svg links to, instead of being deleted: T-4334 (Always current) keeps that path in its test_old_names inventory as the old-URL copy, and a symlink to its Sampo twin satisfies both plans; build.py line 808 still writes the same mark into the output
- decision: a site/assets file is kept when it is a link into design/sampo/logo, a font licence beside its font (fonts/OFL-*.txt), or named by its path (assets/NAME or site/assets/NAME) in a site source, README.md, MASTER.md or a test under plugin/tests; a bare file name in a fixture string does not count (test_docs.py line 698 names a made-up poster.jpg URL)
- note: T-4005 (captured: site/assets/poster.jpg orphaned) is delivered by c3; drop it when c3 lands
## Assumptions (confidence)
## Acceptance criteria
- [x] the mod paneMark and the statusline MARK use pane-glyph.txt glyphs, every svg in site/assets outside diagrams/ is a link into design/sampo/logo, every other site/assets file is kept by the Design rule (a logo link, a font licence beside its font, or named by its path), and each N-second length README.md states for live.mp4 and the tour is within 5 s of live.cast and the tour length — verify with `python3 plugin/tests/run.py test_face_media`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] write plugin/tests/test_face_media.py: the mod (mods/sampo-ui when present, else mods/foreman-ui) hooks/kit.ts paneMark and plugin/hooks/statusline MARK against pane-glyph.txt rest and turn; the site/assets rules; README length claims (the whole N-second run, an N-second guided run) against the last event of demo/live.cast and len(TOUR_RUN) times TOUR_GAP plus TOUR_HOLD in plugin/lib/sampo/smithtui.py; red today on foreman.svg (the hard-hat mark) and poster.jpg
2. [x] replace site/assets/foreman.svg with a link to ../../design/sampo/logo/icon-16.svg (as sampo.svg is) and delete site/assets/poster.jpg (orphan since 2026-10-16, T-4005); check the build still writes assets/foreman.svg
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_face_media 2>&1 | tail -80` → ✗ exit 1 · Ran 6 tests in 22.4s (3 jobs, 16 at a time; slowest: SiteAssets 1s, PaneGlyph 0s, ReadmeLengths 0s; cpu 19.2 s) / FAILED (1 classes: test_face_media.SiteAssets) [ran] [tree f51bd8c1f450] [world c30dcdb9a4] (2026-11-25T17:24:01Z)
- (step 1) `python3 plugin/tests/run.py test_face_media` → ✗ exit 1 · Ran 2 tests in 15.5s (1 jobs, 16 at a time; slowest: SiteAssets 1s; cpu 11.9 s); 4 more green in the cache / FAILED (1 classes: test_face_media.SiteAssets) [ran] [tree f51bd8c1f450] [world c30dcdb9a4] (2026-11-25T17:24:20Z)
- (step 2) `python3 plugin/tests/run.py test_face_media` → exit 0 · Ran 2 tests in 19.2s (1 jobs, 16 at a time; slowest: SiteAssets 0s; cpu 17.0 s); 4 more green in the cache / OK [ran] [tree 25c92073c3f7] [world c30dcdb9a4] (2026-11-25T17:24:46Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_docs test_face_media test_site_sampo test_site_hero 2>&1 | tail -8` → exit 0 · Ran 90 tests in 60.1s (24 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 12s, DocsProof 4s, DocsImpactResolve 3s; cpu 44.6 s; waited 36 s of 60 s wall for a slot (59%), 347 s summed over jobs); 91 more green in the cache / OK [ran] [tree 4e0ee207e4ae] [world c30dcdb9a4] (2026-11-25T17:27:39Z)
- (step 2) `python3 plugin/tests/run.py test_docs test_face_media test_site_sampo test_site_hero` → exit 0 · Ran 27 tests in 35.6s (8 jobs, 16 at a time; slowest: DocsProof 4s, TaskLifecycle 1s, BuilderChores 1s; cpu 20.2 s; waited 17 s of 36 s wall for a slot (47%), 70 s summed over jobs); 154 more green in the cache / OK [ran] [tree 4e0ee207e4ae] [world c30dcdb9a4] (2026-11-25T17:28:21Z)
- (step 1) `python3 plugin/tests/run.py test_face_media` → exit 0 · Ran 0 tests in 14.2s (0 jobs, 16 at a time; slowest: ; cpu 11.3 s); 6 more green in the cache / OK [ran] [tree 4e0ee207e4ae] [world c30dcdb9a4] (2026-11-25T17:30:35Z)
- (step 2) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 86 tests in 56.7s (22 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 17s, DocsProof 4s, DocsImpactResolve 3s; cpu 44.3 s; waited 28 s of 57 s wall for a slot (49%), 323 s summed over jobs; left free slots to others: a priority run 11 s of 57 s wall); 68 more green in the cache / OK [ran] [tree 4e0ee207e4ae] [world c30dcdb9a4] (2026-11-25T17:31:33Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 4e0ee207e4ae] (2026-11-26T23:48:15Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree e5f5983aa7e4] (2026-11-26T23:50:58Z)
- (audit adversary) `fm audit run (findings deferred to T-7016)` → ok [tree e5f5983aa7e4] (2026-11-26T23:51:01Z)
- (ac 1) `python3 plugin/tests/run.py test_face_media` → exit 0 · Ran 2 tests in 12.0s (1 jobs, 16 at a time; slowest: SiteAssets 0s; cpu 11.4 s); 4 more green in the cache / OK [ran] [tree 6c96c74b796a] [world c30dcdb9a4] (2026-11-27T04:36:16Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip be2e6518e)` → as recorded before the merge, after lane tip be2e6518e [tree 6c96c74b796a] (2026-11-27T04:36:16Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip be2e6518e)` → as recorded before the merge, after lane tip be2e6518e [tree 6c96c74b796a] (2026-11-27T04:36:16Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip be2e6518e)` → as recorded before the merge, after lane tip be2e6518e [tree 6c96c74b796a] (2026-11-27T04:36:16Z)
## Log
- 2026-11-19T06:13:26Z created
- 2026-11-22T08:35:46Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5283.builder.md
- 2026-11-25T17:21:51Z lane: ~/.claude/foreman.lanes/T-5283 on foreman/T-5283
- 2026-11-25T17:22:01Z focused
- 2026-11-25T17:22:01Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-25T17:22:06Z focused
- 2026-11-25T17:26:32Z set scope=['plugin/tests/test_face_media.py', 'site/assets/foreman.svg', 'site/assets/poster.jpg', 'plugin/tests/test_docs.py']
- 2026-11-25T17:26:32Z scope widened to plugin/tests/test_docs.py: its Logo test pins the old hard-hat mark (viewBox 64, title Foreman) that foreman.svg no longer is; the test now follows the link to icon-16 (T-5283 step 2)
- 2026-11-25T17:28:32Z includes T-4005: CLEAN: site/assets/poster.jpg (a 2026-10-16 shot of the Claude Code panel) is orphaned…
- 2026-11-25T17:28:51Z audit self (after the last change): the svg rule and design rule read the files and the names they hold; the glyph and README length checks pass on the live values; the Logo test follows the link (scope widened to test_docs.py, logged above)
- 2026-11-25T18:28:42Z lane pilot: its builder has not returned
- 2026-11-25T18:51:09Z lane pilot: its builder has not returned
- 2026-11-25T19:04:53Z lane pilot: its builder has not returned
- 2026-11-25T20:20:24Z lane pilot: its builder has not returned
- 2026-11-25T20:31:52Z lane pilot: its builder has not returned
- 2026-11-25T20:45:53Z lane pilot: its builder has not returned
- 2026-11-25T21:19:16Z lane pilot: its builder has not returned
- 2026-11-25T21:35:58Z lane pilot: its builder has not returned
- 2026-11-25T23:28:30Z lane pilot: its builder has not returned
- 2026-11-25T23:56:40Z lane pilot: its builder has not returned
- 2026-11-26T00:24:01Z lane pilot: its builder has not returned
- 2026-11-26T00:58:38Z lane pilot: its builder has not returned
- 2026-11-26T01:39:15Z lane pilot: its builder has not returned
- 2026-11-26T02:09:41Z lane pilot: its builder has not returned
- 2026-11-26T02:39:42Z lane pilot: its builder has not returned
- 2026-11-26T03:00:33Z lane pilot: its builder has not returned
- 2026-11-26T03:58:19Z lane pilot: its builder has not returned
- 2026-11-26T04:11:08Z lane pilot: its builder has not returned
- 2026-11-26T04:26:25Z lane pilot: its builder has not returned
- 2026-11-26T07:01:05Z lane pilot: its builder has not returned
- 2026-11-26T08:01:04Z lane pilot: its builder has not returned
- 2026-11-26T09:00:16Z lane pilot: its builder has not returned
- 2026-11-26T19:00:06Z lane pilot: its builder has not returned
- 2026-11-26T19:30:35Z lane pilot: its builder has not returned
- 2026-11-26T20:00:08Z lane pilot: its builder has not returned
- 2026-11-26T20:38:00Z lane pilot: its builder has not returned
- 2026-11-26T21:00:08Z lane pilot: its builder has not returned
- 2026-11-26T22:10:05Z lane pilot: its builder has not returned
- 2026-11-26T22:47:47Z lane pilot: its builder has not returned
- 2026-11-26T23:15:01Z lane pilot: its builder has not returned
- 2026-11-26T23:20:58Z lane pilot: its builder has not returned
- 2026-11-26T23:40:08Z lane pilot: its builder has not returned
- 2026-11-27T00:52:54Z merged foreman/T-5283 in merge train
- 2026-11-27T04:36:23Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-27T04:36:27Z done
- 2026-11-27T04:36:27Z land: close commit pending
- 2026-11-27T04:48:15Z committed e846d54ad (1 file)
- 2026-11-27T04:48:16Z land: close committed
- 2026-11-27T04:48:17Z lane removed: ~/.claude/foreman.lanes/T-5283
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5294 [FEATURE M, planned, 2 steps] The design plugin folder is plugins/sampo-design and the old folder a link to it
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- T-5298 [FEATURE M, planned, 2 steps] Every tracked path naming foreman is a link to its Sampo twin or a listed reason, proved by an inventory
- decision 2026-11-03: [cites: user steer: read SAMPO.md (RENAME, NOW)] [check: python3 plugin/tests/run.py test_rename_scan] Rename Foreman to Sampo per SAMPO.md: aliases…
- similar past tasks were L: consider --tier L
- the similar finished task took 9 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_bench_hooks.py, plugin/tests/test_design_gates.py, plugin/tests/test_design_lint.py, plugin/tests/test_design_sprint.py, plugin/tests/test_d…
## Files touched
- plugin/tests/test_docs.py
- plugin/tests/test_face_media.py
- site/assets/foreman.svg
- site/assets/poster.jpg
