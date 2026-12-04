---
id: T-5042
type: FEATURE
tier: M
status: done
priority: normal
scope: [.github/workflows/test.yml, plugin/lib/sampo/train.py, plugin/tests/test_train_hooksmoke.py, docs/map/files-lib-6.md, CHANGELOG.md, plugin/lib/sampo/hooksmoke.py]
depends_on: [T-5040]
source: user
created: 2026-11-18T21:00:52Z
updated: 2026-11-27T07:53:07Z
inferred_veto: [T-4308]
plan_verify: [python3 -m pytest -q]
builder_model: haiku
base: 2784a310432bacc590b5d78f3a32956353ec1948
base_tree: 77b5374d59fdfc4cdefd1db603f321ff342d788b
predict_minutes: 26
predict_attempts: 1
plan0_at: 2026-11-27T04:54:37Z
plan0_scope: [.github/workflows/test.yml]
review_tree: aac471116034
changes_asked: a2c6822dc3099b9e4
changes_asked_at: 2026-11-27T06:42:58Z
changes_asked_tree: aac471116034
ptier: normal
ptier_why: claimed M; 82 changed lines
verified: strong
unproven: [docs]
builder_returned: 2026-11-27T05:08:43Z
reviewed_tip: 62999ba658af6012917396a76d771d2789cc15dc
accepted_tip: 62999ba658af6012917396a76d771d2789cc15dc
accepted_at: 1795756445.8
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-27T07:52:19Z
lane_stop_tip: 62999ba658af6012917396a76d771d2789cc15dc
run_kept: ~/.claude/foreman.lanes/T-5042
resume_why: the land parked the lane: red_after_merge
recoveries: [run_unfinished@2026-11-27T05:47:00Z, run_unfinished@2026-11-27T06:24:49Z]
---
# Train runs the hook smoke on the merged tree before the fast-forward (slice of T-4308)
## Raw request
> Train runs the hook smoke on the merged tree before the fast-forward (slice of T-4308)
## Interpretation
Reading 1 (chosen): in train._run, after build(base,cands) and before the gate, call hooksmoke.run on the scratch tree wt; a failure raises PolicyError naming the smoke failure so nothing is fast-forwarded. Reading 2 (ruled out): a post-fast-forward smoke with auto revert, because a bricked hook on trunk is already live for every session by then; the full-suite revert path (lanes._pm_revert) stays the behind-proof.
## Assumptions (confidence)
## Acceptance criteria
- [x] a train whose merged tree fails hooksmoke.run lands nothing and names the smoke failure; a green smoke adds no gate run — verify with `python3 plugin/tests/run.py test_train_hooksmoke`
## Non-goals
## Approach (options → choice → why)
1) use what exists: hooksmoke.run from T-5040 called next to _affected_gate in train._run; likely outcome: about 15 lines and one test with hooksmoke monkeypatched. 2) do less: run smoke only when a lane touches plugin/; fails if a merge interaction between two lanes bricks hooks without either touching a hook file. 3) run in selfgate at lane merge only; fails because it judges lanes alone, not the merged tree. Choice 1 (85%): the merged tree is what lands, and the smoke is seconds. Skip the run when no merged file is under plugin/ is rejected as in option 2.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_macos_portable.py, docs/map/ops-3.md, plugin/lib/sampo/ci.py, plugin/tests/test_ci_matrix.py, plugin/tests/test_ci_shards.py.
## Execution prompt
## Steps
1. [x] wire hooksmoke.run(wt) into train._run after build(), before gate(), as a refusal naming lane or tree
## Resume here
<!-- auto -->
- 2026-11-27T06:39:16Z steps 1/1 done
- git: foreman/T-5042; 3 uncommitted: docs/map/files-lib-6.md, plugin/lib/sampo/train.py, plugin/tests/test_train_hooksmoke.py
- touched since last checkpoint: ~/.cache/claude-ops/t5042-smoke-time.py, plugin/tests/test_train_hooksmoke.py, plugin/lib/sampo/train.py
## Docs impact
docs/map/files-lib-6.md: the _hook_smoke bullet (T-5042, train.py)
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_train_hooksmoke 2>&1 | tail -40` → ✗ exit 1 · Ran 3 tests in 12.0s (1 jobs, 16 at a time; slowest: HookSmoke 3s; cpu 8.2 s) / FAILED (1 classes: test_train_hooksmoke.HookSmoke) [ran] [tree 5f27649cd204] [world c30dcdb9a4] (2026-11-27T04:56:00Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_train_hooksmoke 2>&1 | grep -v ResourceWarning | tail -30` → exit 0 · Ran 3 tests in 20.1s (1 jobs, 16 at a time; slowest: HookSmoke 2s; cpu 19.1 s) / OK [ran] [tree 8a382446462c] [world c30dcdb9a4] (2026-11-27T04:56:30Z)
- (step 1) `timeout 600 python3 plugin/tests/run.py test_train_hooksmoke 2>&1 | grep -v ResourceWarning | tail -30` → exit 0 · Ran 3 tests in 20.1s (1 jobs, 16 at a time; slowest: HookSmoke 2s; cpu 19.1 s) / OK [ran] [tree 8a382446462c] [world c30dcdb9a4] (2026-11-27T04:56:30Z)
- (step 1) `python3 plugin/tests/run.py test_train_hooksmoke` → exit 0 · Ran 0 tests in 12.2s (0 jobs, 16 at a time; slowest: ; cpu 11.5 s); 3 more green in the cache / OK [ran] [tree 8a382446462c] [world c30dcdb9a4] (2026-11-27T04:56:46Z)
- (ac 1) `python3 plugin/tests/run.py test_train_hooksmoke` → exit 0 · Ran 0 tests in 8.1s (0 jobs, 16 at a time; slowest: ; cpu 7.8 s); 3 more green in the cache / OK [ran] [tree 8a382446462c] [world c30dcdb9a4] (2026-11-27T05:00:55Z)
- (ac 1) `python3 plugin/tests/run.py test_train_hooksmoke` → exit 0 · Ran 0 tests in 7.6s (0 jobs, 16 at a time; slowest: ; cpu 7.3 s); 4 more green in the cache / OK [ran] [tree 3e9c5abadc17] [world c30dcdb9a4] (2026-11-27T05:06:44Z)
- (step 1) `python3 plugin/tests/run.py test_train_hooksmoke test_lane_train` → exit 0 · Ran 2 tests in 12.4s (2 jobs, 16 at a time; slowest: ReviewBeforeTrain 1s, LandNice 0s; cpu 11.7 s); 208 more green in the cache / OK [ran] [tree 3e9c5abadc17] [world c30dcdb9a4] (2026-11-27T05:06:58Z)
- (audit intent) `reviewer pass (intent, adversary, edge, performance): intent found the landing tree was not smoked after gate blame rebuilds; fixed with a smoke at the tip before any lane is marked, test_the_tree_that_lands_is_smoked_after_the_gate_blame_drops_a_lane red then green; edge found a state-fallback refusal worded as a broken tree, reworded to 'did not pass'; adversary ok (no new trust boundary; hook runs under the probe env with a 60 s cap)` → landing tree smoked at the tip, blame-drop test red then green [tree e3323679cc1b] (2026-11-27T05:07:54Z)
- (audit adversary) `reviewer pass (intent, adversary, edge, performance): intent found the landing tree was not smoked after gate blame rebuilds; fixed with a smoke at the tip before any lane is marked, test_the_tree_that_lands_is_smoked_after_the_gate_blame_drops_a_lane red then green; edge found a state-fallback refusal worded as a broken tree, reworded to 'did not pass'; adversary ok (no new trust boundary; hook runs under the probe env with a 60 s cap)` → ok, no new trust boundary; hook runs under _probe_env with a 60 s cap [tree e3323679cc1b] (2026-11-27T05:07:54Z)
- (audit edge) `reviewer pass (intent, adversary, edge, performance): intent found the landing tree was not smoked after gate blame rebuilds; fixed with a smoke at the tip before any lane is marked, test_the_tree_that_lands_is_smoked_after_the_gate_blame_drops_a_lane red then green; edge found a state-fallback refusal worded as a broken tree, reworded to 'did not pass'; adversary ok (no new trust boundary; hook runs under the probe env with a 60 s cap)` → state-fallback refusal reworded to 'did not pass'; no hooks tree returns ''; scratch folder removed in finally [tree e3323679cc1b] (2026-11-27T05:07:54Z)
- (audit intent) `reviewer pass (intent, adversary, edge, performance): intent found the landing tree was not smoked after gate blame rebuilds; fixed with a smoke at the tip before any lane is marked, test_the_tree_that_lands_is_smoked_after_the_gate_blame_drops_a_lane red then green; edge found a state-fallback refusal worded as a broken tree, reworded to 'did not pass'; adversary ok (no new trust boundary; hook runs under the probe env with a 60 s cap)` → landing tree smoked at the tip, blame-drop test red then green [tree e3323679cc1b] (2026-11-27T05:08:15Z)
- (audit adversary) `reviewer pass (intent, adversary, edge, performance): intent found the landing tree was not smoked after gate blame rebuilds; fixed with a smoke at the tip before any lane is marked, test_the_tree_that_lands_is_smoked_after_the_gate_blame_drops_a_lane red then green; edge found a state-fallback refusal worded as a broken tree, reworded to 'did not pass'; adversary ok (no new trust boundary; hook runs under the probe env with a 60 s cap)` → ok, no new trust boundary; hook runs under _probe_env with a 60 s cap [tree e3323679cc1b] (2026-11-27T05:08:15Z)
- (audit edge) `reviewer pass (intent, adversary, edge, performance): intent found the landing tree was not smoked after gate blame rebuilds; fixed with a smoke at the tip before any lane is marked, test_the_tree_that_lands_is_smoked_after_the_gate_blame_drops_a_lane red then green; edge found a state-fallback refusal worded as a broken tree, reworded to 'did not pass'; adversary ok (no new trust boundary; hook runs under the probe env with a 60 s cap)` → state-fallback refusal reworded to 'did not pass'; no hooks tree returns ''; scratch folder removed in finally [tree e3323679cc1b] (2026-11-27T05:08:15Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree d53b26ba5eaf] (2026-11-27T05:09:57Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree d53b26ba5eaf] (2026-11-27T05:09:58Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 7fae32d5807d] (2026-11-27T05:12:45Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 0e295d352d44] (2026-11-27T05:14:03Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 0e295d352d44] (2026-11-27T05:14:03Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 0e295d352d44] (2026-11-27T05:14:04Z)
- (step 1) `python3 plugin/tests/run.py test_docs test_train_hooksmoke` → exit 0 · Ran 27 tests in 18.0s (8 jobs, 16 at a time; slowest: DocsProof 3s, TaskLifecycle 1s, BuilderChores 1s; cpu 19.1 s); 137 more green in the cache / OK [ran] [tree 701da017f52f] [world c30dcdb9a4] (2026-11-27T06:18:08Z)
- (step 1) `python3 plugin/tests/run.py test_train_hooksmoke test_docs` → exit 0 · Ran 26 tests in 20.2s (8 jobs, 16 at a time; slowest: DocsProof 3s, TaskLifecycle 1s, BuilderChores 1s; cpu 19.4 s; waited 5 s of 20 s wall for a slot (25%), 19 s summed over jobs); 140 more green in the cache; joined 1 (1 tests green in a run beside this one) / OK [ran] [tree 1d356ee473b4] [world c30dcdb9a4] (2026-11-27T06:31:43Z)
- (step 1) `python3 plugin/tests/run.py test_train_hooksmoke test_lane_train test_docs` → exit 0 · Ran 116 tests in 74.4s (27 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 16s, DocsProof 3s, DocsImpactResolve 3s; cpu 47.3 s; waited 42 s of 74 s wall for a slot (57%), 544 s summed over jobs); 259 more green in the cache / OK [ran] [tree aac471116034] [world c30dcdb9a4] (2026-11-27T06:39:08Z)
- (step 1) `python3 plugin/tests/run.py test_train_hooksmoke test_lane_train test_docs` → exit 0 · Ran 29 tests in 82.4s (10 jobs, 16 at a time; slowest: DocsProof 4s, ReviewBeforeTrain 1s, TaskLifecycle 1s; cpu 22.3 s; waited 66 s of 82 s wall for a slot (80%), 357 s summed over jobs); 348 more green in the cache / OK [ran] [tree 3afb3a2ac71f] [world c30dcdb9a4] (2026-11-27T06:47:09Z)
- (audit intent) `sampo:fm-reviewer on intent, adversary, edge (one pass before the last fixes); fixes re-tested with test_train_hooksmoke, test_lane_train, test_docs (276 OK)` → the smoke runs on the merged tree and on the landing tree as specified; the map line and the changelog line describe it; the serve path is deliberately not smoked and is captured as T-7196; the serve test checks source text, not behaviour (LOW, left) [tree 3afb3a2ac71f] (2026-11-27T06:47:49Z)
- (audit adversary) `sampo:fm-reviewer on intent, adversary, edge (one pass before the last fixes); fixes re-tested with test_train_hooksmoke, test_lane_train, test_docs (276 OK)` → fixed two MEDIUM findings: reset/clean results are checked and clean is -x (a gate's gitignored leftover no longer reaches the smoke); a symlinked hook or folder is refused; control sequences are stripped from the refusal [tree 3afb3a2ac71f] (2026-11-27T06:47:49Z)
- (audit edge) `sampo:fm-reviewer on intent, adversary, edge (one pass before the last fixes); fixes re-tested with test_train_hooksmoke, test_lane_train, test_docs (276 OK)` → a failing git cat-file still reads as no hook at base or trunk (LOW, not fixed here: git exits 128 for a missing path, so a fix needs ls-tree; left for a follow-up) [tree 3afb3a2ac71f] (2026-11-27T06:47:49Z)
- (audit intent) `sampo:fm-reviewer on intent, adversary, edge; fixes re-tested with test_train_hooksmoke, test_lane_train, test_docs (276 OK)` → the smoke runs on the merged tree and on the landing tree as specified; the serve path is deliberately not smoked (T-7196) [tree 3afb3a2ac71f] (2026-11-27T06:48:37Z)
- (audit adversary) `sampo:fm-reviewer on intent, adversary, edge; fixes re-tested with test_train_hooksmoke, test_lane_train, test_docs (276 OK)` → fixed two MEDIUM findings: reset/clean results checked and clean is -x; symlinked hook or folder refused; control sequences stripped [tree 3afb3a2ac71f] (2026-11-27T06:48:37Z)
- (audit edge) `sampo:fm-reviewer on intent, adversary, edge; fixes re-tested with test_train_hooksmoke, test_lane_train, test_docs (276 OK)` → a failing git cat-file still reads as no hook (LOW, left for a follow-up) [tree 3afb3a2ac71f] (2026-11-27T06:48:37Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip cc0f5fefd)` → as recorded before the merge, after lane tip cc0f5fefd [tree 60cba3699d1b] (2026-11-27T07:52:28Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip cc0f5fefd)` → as recorded before the merge, after lane tip cc0f5fefd [tree 60cba3699d1b] (2026-11-27T07:52:28Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip cc0f5fefd)` → as recorded before the merge, after lane tip cc0f5fefd [tree 60cba3699d1b] (2026-11-27T07:52:28Z)
## Log
- 2026-11-18T21:00:52Z created
- 2026-11-18T21:01:32Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_train_hooksmoke`
- 2026-11-19T07:03:58Z set depends_on=['T-5040']
- 2026-11-27T04:52:03Z planning pass: scope .github/workflows/test.yml
- 2026-11-27T04:54:29Z lane: ~/.claude/foreman.lanes/T-5042 on foreman/T-5042
- 2026-11-27T04:54:37Z focused
- 2026-11-27T04:54:37Z predicted from its closes: 26 min, 1 attempt(s)
- 2026-11-27T04:54:43Z focused
- 2026-11-27T04:55:27Z set scope=['.github/workflows/test.yml', 'plugin/lib/sampo/train.py', 'plugin/tests/test_train_hooksmoke.py']
- 2026-11-27T04:55:28Z scope widened: the smoke call is in plugin/lib/sampo/train.py (_run), its test is a new plugin/tests/test_train_hooksmoke.py; .github/workflows/test.yml was the planning pass's guess
- 2026-11-27T05:01:38Z set scope=['.github/workflows/test.yml', 'plugin/lib/sampo/train.py', 'plugin/tests/test_train_hooksmoke.py', 'docs/map/files-lib-6.md']
- 2026-11-27T05:01:38Z scope: docs/map/files-lib-6.md: the train map line gets the hook smoke's one sentence (Docs impact)
- 2026-11-27T05:06:33Z review: intent found the landing tree was not smoked after the gate blame rebuilds (fixed: smoke at tip before any lane is marked, test_the_tree_that_lands...); edge found a state-fallback refusal worded as a broken tree (fixed wording); adversary ok; perf NUMBERS given; lane naming captured
- 2026-11-27T05:07:50Z follow-ups settled: f-ff60b227 dropped
- 2026-11-27T05:08:19Z affected tests waived: the affected set is 65% of recorded seconds and a run worker does not run the full check in the lane; the train's full gate runs on this tree at merge, and the own tests (test_train_hooksmoke, test_la
- 2026-11-27T05:08:22Z done
- 2026-11-27T05:08:27Z committed 6e4e0c3f0 (4 files)
- 2026-11-27T05:08:43Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T05:17:31Z left out of a merge train: its merge turns the repo-shape classes red (test_docs.MapShards)
- 2026-11-27T05:17:32Z land: parked: its merge turns the repo-shape classes red (test_docs.MapShards)
- 2026-11-27T06:37:45Z set scope=['.github/workflows/test.yml', 'plugin/lib/sampo/train.py', 'plugin/tests/test_train_hooksmoke.py', 'docs/map/files-lib-6.md', 'CHANGELOG.md', 'plugin/lib/sampo/hooksmoke.py']
- 2026-11-27T06:37:49Z scope: CHANGELOG.md carries this task's one changelog line; plugin/lib/sampo/hooksmoke.py is the smoke module train._hook_smoke calls (read by the audit, not edited here)
- 2026-11-27T06:48:55Z committed cc0f5fefd; close refused in a run worker (the full gate is barred here): the runner's train runs the full gate on merge, then finish again
- 2026-11-27T07:52:19Z merged foreman/T-5042 in merge train
- 2026-11-27T07:52:36Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-27T07:52:45Z done
- 2026-11-27T07:52:45Z land: close commit pending
- 2026-11-27T07:53:06Z land: close committed
- 2026-11-27T07:53:07Z lane removed: ~/.claude/foreman.lanes/T-5042
## Follow-ups captured
- [dropped: already filed as T-7147 (pre-existing ExcuseSitesKnownRed failure, not in this diff)] FIX: FIX: test_train ExcuseSitesKnownRed fails on trunk: _adopt_land_handoff and _land_report (and 8 other flagged train.py/lanes.py/cli.py excuse sites) have no ALLOW entry; the same set is flagged at base 920421295 (T-5042 did not change them) (f-ff60b227 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-5444 [FIX M, active, 2 steps] NOW: FIX!: land 100+ finished lanes in under 30 minutes, not days (the user, 2026-11-21:… — lesson: When a later safety net (the behind s…
- T-6168 [FEATURE M, done, 3 steps] Speed is a standing criterion of every lane. (1) builder_brief names the hot path the… — lesson: A timing flag must compare like with l…
- T-5935 [PERFORMANCE M, done, 1 steps] Slim the live front gate: the hook timing bench runs only when a lane in the train changes a file the hooks load, and the repo-shap…
- decision 2026-11-19: T-5365: a train's confirm after a lane is left out reruns only the red names (and flaky ones) and the other gates whole, no longer every test the le…
- likely tests for the scope: plugin/tests/test_ci_matrix.py, plugin/tests/test_ci_shards.py, plugin/tests/test_docs.py, plugin/tests/test_exam.py, plugin/tests/test_macos_portable.py, plugin/tests/test_scene.py, plugin/tests/tes…
## Lessons
- A gate that checks a tree before a fast-forward has to check the tree that lands: a gate that runs before blame rebuilds sees a bigger tree than the one that lands, so it runs again at the tip. Fixture: one base hook plus a lane whose hook needs another lane's file.
## Files touched
- CHANGELOG.md
- docs/map/files-lib-6.md
- plugin/lib/sampo/train.py
- plugin/tests/test_train_hooksmoke.py
## Measurements
hook smoke per Sampo-tree train: 2 smokes, ~0.58 s → 1 smoke, ~0.29 s when no blame rebuilt the tree (hooksmoke.run measured here)
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
