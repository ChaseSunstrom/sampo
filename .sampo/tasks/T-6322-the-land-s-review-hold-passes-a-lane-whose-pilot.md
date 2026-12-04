---
id: T-6322
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-25T08:31:37Z
updated: 2026-11-25T09:02:43Z
asked: derived
builder_model: haiku
base: 44c6b73cd00f48e141d613d211df5bf45fdab0ad
base_tree: 2c64f01df15fb2fb0b2f4a74fdd7751b1ed2ba13
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-25T08:32:08Z
plan0_scope: []
builder_returned: 2026-11-25T08:47:42Z
pilot_for: 2026-11-25T08:47:42Z
review_tree: ec9ee3393f40
reviewed_tip: 561813f185c9118cc340644fd1916b719f74204c
ptier: small
ptier_why: claimed S
accepted_tip: 561813f185c9118cc340644fd1916b719f74204c
accepted_at: 1795596673.7
pilot_outcome: accepted
pilot_done_for: 2026-11-25T08:47:42Z
pilot_done_tip: 561813f185c9118cc340644fd1916b719f74204c
lane_stop: merged 2026-11-25T08:58:48Z
verified: strong
unproven: [docs]
---
# The land's review hold passes a lane whose pilot asked for changes: lanes.py review_held counts any audit on the lane's tree, so one lens's 'ok' audit releases the lane while another lens of the same round said changes needed, and meta changes_asked is never read (2026-11-25 08:23: train 1 took T-6241 a minute after its adversary 'ok', before its intent lens's changes_asked; T-6297 trained after its changes_asked). A lane is held while changes_asked is set for its tree or any lens of the latest round at this tip asked for changes
## Raw request
> The land's review hold passes a lane whose pilot asked for changes: lanes.py review_held counts any audit on the lane's tree, so one lens's 'ok' audit releases the lane while another lens of the same round said changes needed, and meta changes_asked is never read (2026-11-25 08:23: train 1 took T-6241 a minute after its adversary 'ok', before its intent lens's changes_asked; T-6297 trained after its changes_asked). A lane is held while changes_asked is set for its tree or any lens of the latest round at this tip asked for changes
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a lane with changes_asked set, or a lens at this tip that asked for changes, is held by the land even when another lens recorded ok — verify with `python3 plugin/tests/run.py test_lanes -k HoldOnChangesAsked`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: HoldOnChangesAsked red on trunk (both cases)
2. [x] review_held refuses while changes_asked is set for the tree or a pilot_lens at this tip says changes needed; the pilot writes its audits only after the round's outcome; docs/map line
## Resume here
<!-- auto -->
- 2026-11-25T08:43:47Z step 1/2: test-first: HoldOnChangesAsked red on trunk (both cases)
- git: worktree-agent-ad62911afecddde5a; 5 uncommitted: docs/map/files-lib-2.md, plugin/lib/sampo/auditrun.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py
- touched since last checkpoint: plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanes.py, docs/map/files-lib-2.md, plugin/lib/sampo/auditrun.py
## Docs impact
docs/map/files-lib-2.md (the fmlanes review hold line)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k HoldOnChangesAsked` → ✗ exit 1 · Ran 2 tests in 7.6s (1 jobs, 16 at a time; slowest: HoldOnChangesAsked 1s; cpu 5.6 s) / FAILED (1 classes: test_lanes.HoldOnChangesAsked) [ran] [tree 75c4cb2e2d39] [world c30dcdb9a4] (2026-11-25T08:36:04Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k HoldOnChangesAsked` → exit 0 · Ran 2 tests in 1.6s (1 jobs, 16 at a time; slowest: HoldOnChangesAsked 1s; cpu 1.4 s) / OK [ran] [tree 887fef4c9d54] [world c30dcdb9a4] (2026-11-25T08:36:52Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot test_lanepilot_fix test_lanes -k HoldOnChangesAsked` → ✗ exit 1 · run.py: no test matches test_lanepilot, test_lanepilot_fix with -k HoldOnChangesAsked [ran] [tree 8256a6579188] [world c30dcdb9a4] (2026-11-25T08:38:05Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · Ran 397 tests in 141.0s (301 jobs, 16 at a time; slowest: LocalReviewParity 10s, LastLineReaders 7s, Exhausted 7s; cpu 320.9 s; waited 118 s of 141 s wall for a slot (84%), 1452 s summed over jobs) / OK [ran] [tree 8256a6579188] [world c30dcdb9a4] (2026-11-25T08:40:30Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_fix` → exit 0 · Ran 0 tests in 14.0s (0 jobs, 16 at a time; slowest: ; cpu 12.9 s); 141 more green in the cache / OK [ran] [tree 8256a6579188] [world c30dcdb9a4] (2026-11-25T08:40:50Z)
- (step 2) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_lanepilot_fix` → exit 0 · Ran 141 tests in 23.2s (113 jobs, 16 at a time; slowest: Rereview 5s, DriverNames 4s, SpendCap 4s; cpu 123.0 s; waited 19 s of 23 s wall for a slot (82%), 135 s summed over jobs) / OK [ran] [tree 8256a6579188] [world c30dcdb9a4] (2026-11-25T08:41:18Z)
- (step 2) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_audit_run` → exit 0 · Ran 80 tests in 9.0s (78 jobs, 16 at a time; slowest: Replay 3s, AuditRun.test_a_spilled_briefs_context_and_checklists_are_in_each_reviewers_prompt 2s, AuditRun.test_depth_map_an_explicit_lens_or_model_wins 2s; cpu 54.7 s; waited 7 s of 9 s wall for a slot (77%), 35 s summed over jobs) / OK [ran] [tree 8256a6579188] [world c30dcdb9a4] (2026-11-25T08:41:31Z)
- (step 2) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_lanes -k HoldOnChangesAsked` → exit 0 · Ran 2 tests in 1.7s (1 jobs, 16 at a time; slowest: HoldOnChangesAsked 1s; cpu 1.4 s) / OK [ran] [tree 8256a6579188] [world c30dcdb9a4] (2026-11-25T08:41:36Z)
- (step 2) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_lanes -k HoldOnChangesAsked` → exit 0 · Ran 3 tests in 3.2s (1 jobs, 16 at a time; slowest: HoldOnChangesAsked 2s; cpu 2.3 s) / OK [ran] [tree 9abf706a320a] [world c30dcdb9a4] (2026-11-25T08:41:49Z)
- (step 2) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 147 tests in 16.5s (43 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 11s, DocsProof 4s, DocsImpactResolve 3s; cpu 23.9 s; waited 9 s of 17 s wall for a slot (57%), 96 s summed over jobs) / OK [ran] [tree a2b5328c78b8] [world c30dcdb9a4] (2026-11-25T08:42:30Z)
- (step 2) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 12.3s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 1.3 s; waited 11 s of 12 s wall for a slot (86%), 11 s summed over jobs) / OK [ran] [tree a2b5328c78b8] [world c30dcdb9a4] (2026-11-25T08:42:46Z)
- (step 2) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_train -k ReviewBeforeTrain` → exit 0 · Ran 12 tests in 14.6s (1 jobs, 16 at a time; slowest: ReviewBeforeTrain 10s; cpu 6.2 s) / OK [ran] [tree a2b5328c78b8] [world c30dcdb9a4] (2026-11-25T08:43:04Z)
- `python3 plugin/tests/run.py test_lanes -k HoldOnChangesAsked` → ✗ exit 1 · Ran 3 tests in 13.1s (1 jobs, 16 at a time; slowest: HoldOnChangesAsked 2s; cpu 6.9 s) / FAILED (1 classes: test_lanes.HoldOnChangesAsked) (start tree + this task's tests) [ran] [tree a2b5328c78b8] [world c30dcdb9a4] (2026-11-25T08:43:28Z)
- `python3 plugin/tests/run.py test_lanes -k HoldOnChangesAsked` → exit 0 · Ran 3 tests in 6.2s (1 jobs, 16 at a time; slowest: HoldOnChangesAsked 2s; cpu 2.2 s) / OK [ran] [tree a2b5328c78b8] [world c30dcdb9a4] (2026-11-25T08:43:28Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k HoldOnChangesAsked` → exit 0 · Ran 3 tests in 2.6s (1 jobs, 16 at a time; slowest: HoldOnChangesAsked 1s; cpu 2.1 s) / OK [ran] [tree ff55429eb5d2] [world c30dcdb9a4] (2026-11-25T08:44:25Z)
- `python3 plugin/tests/run.py test_lanes -k HoldOnChangesAsked` → ✗ exit 1 · Ran 3 tests in 9.0s (1 jobs, 16 at a time; slowest: HoldOnChangesAsked 2s; cpu 6.1 s) / FAILED (1 classes: test_lanes.HoldOnChangesAsked) (start tree + this task's tests) [ran] [tree 160546d0a506] [world c30dcdb9a4] (2026-11-25T08:47:21Z)
- `python3 plugin/tests/run.py test_lanes -k HoldOnChangesAsked` → exit 0 · Ran 3 tests in 3.6s (1 jobs, 16 at a time; slowest: HoldOnChangesAsked 2s; cpu 2.1 s) / OK [ran] [tree 160546d0a506] [world c30dcdb9a4] (2026-11-25T08:47:21Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 160546d0a506] (2026-11-25T08:49:13Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree ec9ee3393f40] (2026-11-25T08:51:07Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree ec9ee3393f40] (2026-11-25T08:51:07Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k HoldOnChangesAsked` → exit 0 · Ran 3 tests in 3.9s (1 jobs, 16 at a time; slowest: HoldOnChangesAsked 2s; cpu 2.4 s) / OK [ran] [tree 6cad7e70adb7] [world c30dcdb9a4] (2026-11-25T09:02:11Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 561813f18)` → as recorded before the merge, after lane tip 561813f18 [tree 6cad7e70adb7] (2026-11-25T09:02:11Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 561813f18)` → as recorded before the merge, after lane tip 561813f18 [tree 6cad7e70adb7] (2026-11-25T09:02:11Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 561813f18)` → as recorded before the merge, after lane tip 561813f18 [tree 6cad7e70adb7] (2026-11-25T09:02:11Z)
## Log
- 2026-11-25T08:31:37Z created
- 2026-11-25T08:31:42Z set priority=urgent
- 2026-11-25T08:31:57Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6322.builder.md
- 2026-11-25T08:32:08Z focused
- 2026-11-25T08:32:08Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-25T08:47:42Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-25T08:58:48Z merged worktree-agent-ad62911afecddde5a in merge train
- 2026-11-25T09:02:23Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-25T09:02:28Z done
- 2026-11-25T09:02:28Z land: close commit pending
- 2026-11-25T09:02:41Z committed a7d52031e (1 file)
- 2026-11-25T09:02:42Z land: close committed
- 2026-11-25T09:02:43Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ad62911afecddde5a
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-4767-review: Verdict:** approve with nits. I read the code and tests but had no Bash tool, so none of the tests were run. [stale: docs/map/files-lib-4.md, plu…
- T-6226 [PERFORMANCE S, done, 2 steps] Pilot retries a round its own bug spent: a lane stamped changes_asked after a fix round… — lesson: A retry must spend itself before…
- T-5968 [SECURITY M, done, 1 steps] Live trains merge a lane before any review: once the pilot reviews headlessly, a lane trains only after its review is recorded — lesso…
- decision 2026-11-13: T-4491 (two lane checks at once by default) is held out of the trains: on 2026-11-12 two concurrent checks under the 8-core cap each ran past their …
## Close fields
CHANGELOG: The land's review hold now holds a lane the lane pilot asked for changes, even when another lens recorded ok on its tree (T-6322).
TITLE: Hold the land while the pilot asked for changes (T-6322)
LESSON: A gate that reads one signal must check every signal that can refuse, not stop at the first that clears: one lens's ok audit cannot release a lane another lens of the same round refused.
NUMBERS: none: a hold-correctness fix; no timing or rate changed.
DOCS: docs/map/files-lib-2.md (the fmlanes review hold line)
WHY-NOT-CAUGHT: the hold tests covered a lane with no audit at its tip and a lane with only ok audits, never a changes-asked lane that also carried another lens's ok audit; HoldOnChangesAsked now covers that pair.
LENSES: cost: one ledger scan per `_review_hold` call, per lane check; error: a refused deferred write drops that ok audit, so the land holds (fails closed); races: `_DEFER` is global, ok audits land after the round's flush; test: test_changes_asked_for_the_tree_holds_it_though_another_lens_recorded_ok; input: pilot verdicts and lens names come from the ledger and brief meta, matched by tip[:12].
## Measurements
none: a hold-correctness fix; no timing or rate changed.
## Why not caught
the hold tests covered a lane with no audit at its tip and a lane with only ok audits, never a changes-asked lane that also carried another lens's ok audit; HoldOnChangesAsked now covers that pair.
## Lessons
- A gate that reads one signal must check every signal that can refuse, not stop at the first that clears: one lens's ok audit cannot release a lane another lens of the same round refused.
## Plan gaps
- failed first: step 1 test-first: HoldOnChangesAsked red on trunk (both cases)
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/auditrun.py
- plugin/lib/sampo/lanepilot.py
- docs/map/files-lib-2.md
- plugin/tests/test_lanepilot.py
