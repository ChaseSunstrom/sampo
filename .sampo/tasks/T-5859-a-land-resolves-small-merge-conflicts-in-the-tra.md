---
id: T-5859
type: PERFORMANCE
tier: M
status: planned
priority: urgent
scope: [.sampo/README.md, .github/workflows/test.yml, plugin/lib/sampo/train.py, plugin/lib/sampo/hunkmerge.py, plugin/lib/fmhunkmerge.py, plugin/tests/run.py, plugin/tests/test_train.py, MASTER.md, docs/map/files-lib-8.md]
depends_on: []
source: user
created: 2026-11-22T14:33:38Z
updated: 2026-12-03T05:43:23Z
asked: derived
base_note: 
rival_at: 2026-11-22T14:34:03Z
rival_split: true
builder_model: haiku
predict_minutes: 42
predict_attempts: 1
plan0_at: 2026-11-22T14:35:21Z
plan0_scope: []
pilot_for: 2026-11-29T17:14:08Z
review_tree: 9e56a14b2c33
changes_asked: ad41e69149c14edc8
changes_asked_tree: 8cef8a427690
ptier: normal
ptier_why: claimed M; 7 files; 1054 changed lines; no linked test for plugin/lib/fmhunkmerge.py, plugin/lib/sampo/hunkmerge.py, plugin/lib/sampo/train.py
resolves: [merge_conflict@2026-11-22T16:19:29Z, merge_conflict@2026-11-22T18:14:52Z, uncommitted@2026-11-27T02:49:46Z, uncommitted@2026-11-27T02:59:46Z]
plan_verify: [python3 -m pytest -q, grep -q 'local model' .sampo/README.md]
base: fae255c50b6c691c0605ebdf6b3b6085562b79ca
base_tree: 2108cd43ecd4500e520dee667f585c2716f5a30b
pilot_started: 1795747785
pilot_tip: fa09b75d3a17181859e3cb34ac17b097e18e58db
pilot_code: 23c226cd2c60
pilot_ok: [intent:fa09b75d3a17181859e3cb34ac17b097e18e58db]
pilot_outcome: accepted
pilot_done_for: 2026-11-29T17:14:08Z
pilot_done_tip: 0642abea585f9aad50e0fcf64528f40ec201816a
pilot_done_at: 2026-11-29T17:24:58Z
pilot_exc_tip: fa09b75d3a17181859e3cb34ac17b097e18e58db
pilot_exc_tries: 1
resolve_reported: cap
run_kept: ~/.claude/foreman/.claude/worktrees/agent-a5209d16bf5404bfa
resume_why: the land parked the lane: merge_conflict
lane_branch: foreman/T-5859
reviewed_tip: 7c90e19372dd841c0cf9617e478b0ad19aab9669
accepted_tip: 7c90e19372dd841c0cf9617e478b0ad19aab9669
accepted_at: 1795973094.6
pilot_reason: 
parked_tip: 183039aff9be9aacd59b74c303cfb67ad14376ae
parked_for: T-9724
lane_born: 2026-12-03T05:27:09Z
start_refused: your HEAD fae255c50b6c691c0605ebdf6b3b6085562b79ca and the brief's base 1a281cb199b842b6fae8d52480a5f3647ffb6b71 have diverged: stop and report both commits (nothing was focused)
builder: 2026-12-03T05:43:23Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# A land resolves small merge conflicts in the train with a local model instead of parking the lane
## Raw request
> A land resolves small merge conflicts in the train with a local model instead of parking the lane
## Interpretation
1. A land that hits a small merge conflict resolves it in the train with a local model instead of parking the lane: tonight 25+ lanes parked on conflicts, and each park cost a resume, a Sonnet builder (about 35k tokens, T-5852's took 34k to keep both sides of one 4-line hunk), a re-accept and a later train (20-60 min). Measured on the ten 08:24 parks: 22 conflict hunks, 2 pure insertions (T-5824's union already covers tests), 15 small edits of 6 lines or fewer on both sides. Done when such a conflict merges in the train with the model's hunk, the merged files parse and keep every name either side binds, the lane's own tests pass on the merged tree, and anything else parks as before.
2. A narrower reading, only widen T-5824's insertion union to plugin/lib: rejected, it would have saved 1 of the 10 lanes (core.py in T-5714); the rest change the same lines on both sides.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a train merge whose conflicts are small diff3 hunks takes the local model's hunks when the result parses, keeps both sides' names and the lane's tests pass — verify with `python3 plugin/tests/run.py test_train -k hunk_resolve`
- [ ] a model answer with a marker line, a parse error, a lost name or a red lane test aborts and parks the lane as before, and no reachable local profile parks as before — verify with `python3 plugin/tests/run.py test_train -k hunk_resolve_declines`
- [ ] SAMPO_HUNK_RESOLVER=off and a Claude-only model config never call a model — verify with `python3 plugin/tests/run.py test_train -k hunk_resolve_off`
## Non-goals
## Approach (options → choice → why)
1) In-train hunk resolver on a local model: in train._merge_in, after the map union and T-5824's test union decline, when every conflicted file is a text file with at most HUNKS_MAX (6) diff3 hunks of at most LINES_MAX (40) lines per side, ask a local code profile (models.for_purpose / role, never a Claude profile; none reachable: park as now) for each hunk's merged lines, given the path, 20 lines of context each side, the base/trunk/lane parts and the lane's title. Accept only when no marker line remains, a .py file parses and binds every top-level name either side binds, and the lane's own test modules (its diff's plugin/tests files plus the conflicted modules' tests) pass on the merged scratch tree; otherwise abort and park with the reason. Recorded under kept[id + MODEL_KEY] and a hunk_resolve ledger event (model, hunks, seconds, outcome) the train summary and the close name. Switch SAMPO_HUNK_RESOLVER=off. Likely outcome: most small parks land in the same train for free in about a minute. Failure mode: a merge that parses and passes the tests but drops one side's intent; the lane's own tests, the train gate and live behind-verify are the nets, and the event lets a person audit it.
2) use what exists: T-5766's pilot already starts a headless Claude fm-resolver per park after the land; raise its MAX_LIVE and let it run. Likely outcome: parks resolve unattended. Failure mode: each still costs a Claude run (30-40k tokens), a re-accept and a later train, so the cascade keeps its delay and cost.
3) do less: widen T-5824's insertion union to plugin/lib only. Likely outcome: one lane in ten saved. Failure mode: same-line edits, the common case, still park.
4) Prevent instead: refuse to brief lanes whose files overlap an open lane (T-5513's rule). Likely outcome: fewer conflicts. Failure mode: hot files (train.py, lanes.py, cli.py) serialise the queue, cutting parallelism, and lanes already in flight still conflict.
Choice 1 (75%): it removes the common case at its source for no Claude tokens; the pilot (2) stays as the fallback for what the model declines, and T-5513 (4) keeps working on prevention.
Rival read taken: the model call lives in its own module (plugin/lib/sampo/hunkmerge.py, a stubbable backend as test_accept_harness does) so train.py stays testable; the resolution runs in the train's scratch tree only (a bad one is aborted there); the deterministic unions (docs/map, CHANGELOG's union driver, T-5824's test union) run first and the model sees only what they leave; the size cap is a hard hunk/line threshold. Default on in live mode (the user wants lanes to land unattended), off with SAMPO_HUNK_RESOLVER=off; the event records model, hunks and a prompt hash for audit.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_macos_portable.py, docs/map/ops-3.md, plugin/lib/sampo/ci.py, plugin/tests/test_ci_matrix.py, plugin/tests/test_ci_shards.py.
## Execution prompt
## Steps
1. [x] failing tests with a stub model for the three criteria
2. [x] _model_union in train._merge_in: diff3 hunks, local profile call, checks, lane tests, kept MODEL_KEY, hunk_resolve event
3. [x] train summary and close name model-merged files; docs map and CHANGELOG
## Resume here
<!-- auto -->
- 2026-11-27T03:53:46Z steps 3/3 done
- git: foreman/T-5859; 5 uncommitted: CHANGELOG.md, docs/map/files-lib-8.md, plugin/lib/sampo/hunkmerge.py, plugin/lib/sampo/train.py, plugin/tests/test_train.py
- touched since last checkpoint: plugin/tests/test_train.py, plugin/lib/sampo/hunkmerge.py
- failures met: main-in-head; 0 merge t-0: a reviewer's reply records its audits itself in the usual cases: bind by the…; syntaxerror: invalid decimal literal
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_train -k hunk_resolve 2>&1 | tail -60` → ✗ exit 1 · Ran 19 tests in 6.6s (1 jobs, 16 at a time; slowest: HunkResolve 2s; cpu 2.3 s) / FAILED (1 classes: test_train.HunkResolve) [ran] [tree 88abf2a38624] [world c30dcdb9a4] (2026-11-22T14:49:42Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k hunk_resolve 2>&1 | tail -40` → exit 0 · Ran 19 tests in 3.5s (1 jobs, 16 at a time; slowest: HunkResolve 2s; cpu 2.2 s) / OK [ran] [tree 2228f2d68d5a] [world c30dcdb9a4] (2026-11-22T14:49:56Z)
- (step 1) `python3 plugin/tests/run.py test_train -k hunk_resolve 2>&1 | tail -40` → exit 0 · Ran 19 tests in 3.5s (1 jobs, 16 at a time; slowest: HunkResolve 2s; cpu 2.2 s) / OK [ran] [tree 2228f2d68d5a] [world c30dcdb9a4] (2026-11-22T14:49:56Z)
- (step 1) `python3 plugin/tests/run.py test_train -k hunk_resolve` → exit 0 · Ran 19 tests in 3.7s (1 jobs, 16 at a time; slowest: HunkResolve 2s; cpu 2.2 s) / OK [ran] [tree 2228f2d68d5a] [world c30dcdb9a4] (2026-11-22T14:50:04Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k hunk_resolve` → exit 0 · Ran 19 tests in 4.0s (1 jobs, 16 at a time; slowest: HunkResolve 3s; cpu 2.3 s) / OK [ran] [tree 124f3b47d56e] [world c30dcdb9a4] (2026-11-22T14:54:37Z)
- (step 2) `python3 plugin/tests/run.py test_train -k hunk_resolve` → exit 0 · Ran 19 tests in 4.0s (1 jobs, 16 at a time; slowest: HunkResolve 3s; cpu 2.3 s) / OK [ran] [tree 124f3b47d56e] [world c30dcdb9a4] (2026-11-22T14:54:37Z)
- (step 2) `python3 plugin/tests/run.py test_train -k hunk_resolve` → exit 0 · Ran 19 tests in 3.6s (1 jobs, 16 at a time; slowest: HunkResolve 2s; cpu 2.2 s) / OK [ran] [tree 124f3b47d56e] [world c30dcdb9a4] (2026-11-22T14:58:29Z)
- (step 3) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 1.2 s) / OK [ran] [tree 124f3b47d56e] [world c30dcdb9a4] (2026-11-22T14:58:31Z)
- (step 1) `python3 plugin/tests/run.py test_train -k hunk_resolve` → exit 0 · Ran 35 tests in 6.9s (1 jobs, 16 at a time; slowest: HunkResolve 5s; cpu 3.2 s) / OK [ran] [tree 0a51372d8935] [world c30dcdb9a4] (2026-11-22T15:15:51Z)
- (step 2) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 29 tests in 30.1s (9 jobs, 16 at a time; slowest: DocsProof 4s, TaskLifecycle 2s, BoardClose 1s; cpu 20.8 s; waited 10 s of 30 s wall for a slot (32%), 46 s summed over jobs); 106 more green in the cache / OK [ran] [tree 0a51372d8935] [world c30dcdb9a4] (2026-11-22T15:16:27Z)
- (audit intent) `builder: test_train -k hunk_resolve 35 OK (16 new HunkResolve), test_train test_left_out test_docs OK, test_run -k EnvClassified OK` → pass: a train merge whose conflicts are small same-line hunks asks a free local model for the merge, checks it line for line, under the parse, name and lane-test gates, and parks only when the model declines [tree 0a51372d8935] (2026-11-22T15:17:14Z)
- (audit adversary) `sonnet fm-reviewer (2 HIGH, 2 MEDIUM, 1 LOW) plus the automated security review (sensitive projects); round 1 fixed all` → pass: a dropped or invented line declines (content_why); Claude refused by id words, is_claude and claude_gate; sensitive projects use loopback only, unreadable flag counts as sensitive; lane tests run scrubbed with secret-named vars dropped [tree 0a51372d8935] (2026-11-22T15:17:15Z)
- (audit edge) `checked an unreachable box, a spent budget, a transient red` → pass: an unreachable box is probed once per train; past 600 s later lanes park with 'model time spent'; only final verdicts cached [tree 0a51372d8935] (2026-11-22T15:17:15Z)
- (audit operator) `multiplied model and test time per train` → pass: one 600 s budget per train, each call cut to what is left; free local model, no Claude tokens [tree 0a51372d8935] (2026-11-22T15:17:15Z)
- (audit maintainer) `read HunkRun, _model_verdict, _model_union, hunkmerge.candidates/content_why` → pass: hunk_resolve event carries the three sides per hunk, merge body names the model role; map entry updated; test_lane_land.StaleCheckStart red on trunk 5d98f2aaf is pre-existing (filed) [tree 0a51372d8935] (2026-11-22T15:17:15Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_train -k hunk_resolve 2>&1 | tail -80` → ✗ exit 1 · Ran 35 tests in 2.6s (1 jobs, 16 at a time; slowest: HunkResolve 2s; cpu 1.9 s) / FAILED (1 classes: test_train.HunkResolve) [ran] [tree f40df62d918d] [world c30dcdb9a4] (2026-11-27T02:50:27Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_train -k hunk_resolve 2>&1 | tail -30` → exit 0 · Ran 35 tests in 4.9s (1 jobs, 16 at a time; slowest: HunkResolve 4s; cpu 3.4 s) / OK [ran] [tree 9ab314b43046] [world c30dcdb9a4] (2026-11-27T02:54:20Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k hunk_resolve` → exit 0 · Ran 35 tests in 4.5s (1 jobs, 16 at a time; slowest: HunkResolve 3s; cpu 3.3 s) / OK [ran] [tree 9ab314b43046] [world c30dcdb9a4] (2026-11-27T02:58:25Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k hunk_resolve_declines` → exit 0 · Ran 12 tests in 2.3s (1 jobs, 16 at a time; slowest: HunkResolve 1s; cpu 1.9 s) / OK [ran] [tree 9ab314b43046] [world c30dcdb9a4] (2026-11-27T02:58:30Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k hunk_resolve_off` → exit 0 · Ran 3 tests in 1.8s (1 jobs, 16 at a time; slowest: HunkResolve 0s; cpu 1.3 s) / OK [ran] [tree 9ab314b43046] [world c30dcdb9a4] (2026-11-27T02:58:33Z)
- (step 1) `python3 plugin/tests/run.py test_train -k hunk_resolve` → exit 0 · Ran 35 tests in 4.5s (1 jobs, 16 at a time; slowest: HunkResolve 3s; cpu 3.3 s) / OK [ran] [tree 9ab314b43046] [world c30dcdb9a4] (2026-11-27T02:58:47Z)
- (step 2) `python3 -m py_compile plugin/lib/sampo/train.py plugin/lib/sampo/hunkmerge.py && python3 plugin/tests/run.py test_train -k hunk_resolve_declines` → exit 0 · Ran 12 tests in 2.2s (1 jobs, 16 at a time; slowest: HunkResolve 1s; cpu 1.9 s) / OK [ran] [tree 9ab314b43046] [world c30dcdb9a4] (2026-11-27T02:58:50Z)
- (step 3) `grep -q model_merged plugin/lib/sampo/train.py && grep -q fmhunkmerge MASTER.md docs/map/files-lib-8.md && echo summary-and-docs-present` → exit 0 · summary-and-docs-present [ran] [tree 9ab314b43046] [world c30dcdb9a4] (2026-11-27T02:58:51Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 20c3f3235f50] (2026-11-27T03:05:01Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 20c3f3235f50] (2026-11-27T03:06:37Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_train -k hunk_resolve 2>&1 | tail -2` → exit 0 · OK [ran] [tree 315759383368] [world c30dcdb9a4] (2026-11-27T03:09:52Z)
- (ac 3) `timeout 900 python3 plugin/tests/run.py test_train -k hunk_resolve_off 2>&1 | tail -1` → exit 0 · OK [ran] [tree 315759383368] [world c30dcdb9a4] (2026-11-27T03:10:06Z)
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_train -k hunk_resolve 2>&1 | tail -40` → exit 0 · Ran 40 tests in 6.4s (1 jobs, 16 at a time; slowest: HunkResolve 5s; cpu 3.6 s) / OK [ran] [tree fb0ad76524ff] [world c30dcdb9a4] (2026-11-27T03:35:34Z)
- (step 2) `python3 plugin/tests/run.py test_train -k hunk_resolve` → exit 0 · Ran 40 tests in 6.9s (1 jobs, 16 at a time; slowest: HunkResolve 5s; cpu 3.7 s) / OK [ran] [tree fb0ad76524ff] [world c30dcdb9a4] (2026-11-27T03:38:02Z)
- (step 1) `python3 plugin/tests/run.py test_train -k hunk_resolve_declines` → exit 0 · Ran 12 tests in 3.3s (1 jobs, 16 at a time; slowest: HunkResolve 2s; cpu 2.1 s) / OK [ran] [tree fb0ad76524ff] [world c30dcdb9a4] (2026-11-27T03:38:07Z)
- (step 3) `python3 plugin/tests/run.py test_train -k hunk_resolve_off` → exit 0 · Ran 3 tests in 2.0s (1 jobs, 16 at a time; slowest: HunkResolve 1s; cpu 1.5 s) / OK [ran] [tree fb0ad76524ff] [world c30dcdb9a4] (2026-11-27T03:38:10Z)
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_train -k hunk_resolve 2>&1 | grep -E "^(FAIL:|ERROR:|AssertionError|Ran|OK|FAILED)" | head -20` → exit 0 · Ran 43 tests in 10.2s (43 jobs, 16 at a time; slowest: HunkResolve.test_hunk_resolve_through_a_loopback_openai_stub_server_and_the_candidate_filter 1s, HunkResolve.test_hunk_resolve_a_model_that_did_not_answer_is_probed_once_for_the_train 1s, HunkResolve.test_hunk_resolve_a_red_lane_test_or_one_that_did_not_finish_is_not_remembered 0s; cpu 13.4 s; waited 8 s of 10 s wall for a slot (82%), 86 s summed over jobs) / OK [ran] [tree 77d3e38eb928] [world c30dcdb9a4] (2026-11-27T03:45:16Z)
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_train -k hunk_resolve 2>&1 | grep -E "^(FAIL:|ERROR:|AssertionError|Ran|OK|FAILED)" | head -20` → exit 0 · Ran 43 tests in 6.5s (1 jobs, 16 at a time; slowest: HunkResolve 5s; cpu 3.7 s) / OK [ran] [tree 2108cd43ecd4] [world c30dcdb9a4] (2026-11-27T03:50:29Z)
- (step 2) `python3 plugin/tests/run.py test_train -k hunk_resolve` → exit 0 · Ran 43 tests in 5.9s (1 jobs, 16 at a time; slowest: HunkResolve 4s; cpu 3.7 s) / OK [ran] [tree 2108cd43ecd4] [world c30dcdb9a4] (2026-11-27T03:50:49Z)
- (step 1) `python3 plugin/tests/run.py test_train -k hunk_resolve_declines` → exit 0 · Ran 12 tests in 7.3s (1 jobs, 16 at a time; slowest: HunkResolve 1s; cpu 2.0 s) / OK [ran] [tree 2108cd43ecd4] [world c30dcdb9a4] (2026-11-27T03:50:57Z)
- (step 3) `python3 plugin/tests/run.py test_train -k hunk_resolve_off` → exit 0 · Ran 3 tests in 1.7s (1 jobs, 16 at a time; slowest: HunkResolve 0s; cpu 1.4 s) / OK [ran] [tree 2108cd43ecd4] [world c30dcdb9a4] (2026-11-27T03:50:59Z)
- (ac 1) `timeout 590 python3 plugin/tests/run.py test_train -k hunk_resolve` → exit 0 · Ran 43 tests in 12.3s (1 jobs, 16 at a time; slowest: HunkResolve 6s; cpu 8.2 s) / OK [ran] [tree b9099f0d2f5f] [world c30dcdb9a4] (2026-11-29T17:01:10Z)
- (ac 2) `timeout 590 python3 plugin/tests/run.py test_train -k hunk_resolve_declines` → exit 0 · Ran 12 tests in 4.1s (1 jobs, 16 at a time; slowest: HunkResolve 2s; cpu 2.2 s) / OK [ran] [tree b9099f0d2f5f] [world c30dcdb9a4] (2026-11-29T17:01:18Z)
- (ac 3) `timeout 590 python3 plugin/tests/run.py test_train -k hunk_resolve_off` → exit 0 · Ran 3 tests in 5.7s (1 jobs, 16 at a time; slowest: HunkResolve 1s; cpu 1.5 s) / OK [ran] [tree b9099f0d2f5f] [world c30dcdb9a4] (2026-11-29T17:01:25Z)
- (ac 1) `timeout 590 python3 plugin/tests/run.py test_train -k hunk_resolve` → exit 0 · Ran 43 tests in 26.6s (43 jobs, 16 at a time; slowest: HunkResolve.test_hunk_resolve_through_a_loopback_openai_stub_server_and_the_candidate_filter 1s, HunkResolve.test_hunk_resolve_a_model_that_did_not_answer_is_probed_once_for_the_train 1s, HunkResolve.test_hunk_resolve_cuts_a_recorded_side_at_two_kilobytes 1s; cpu 13.6 s; waited 24 s of 27 s wall for a slot (92%), 313 s summed over jobs) / OK [ran] [tree a7ac12f444e9] [world c30dcdb9a4] (2026-11-29T17:13:41Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k hunk_resolve` → exit 0 · Ran 43 tests in 30.2s (43 jobs, 16 at a time; slowest: HunkResolve.test_hunk_resolve_through_a_loopback_openai_stub_server_and_the_candidate_filter 1s, HunkResolve.test_hunk_resolve_a_sensitive_project_with_only_a_lan_profile_parks_as_before 1s, HunkResolve.test_hunk_resolve_a_merge_out_of_time_is_retried_not_parked_for_the_whole_train 1s; cpu 14.2 s; waited 26 s of 30 s wall for a slot (86%), 284 s summed over jobs) / OK [ran] [tree a7ac12f444e9637c3a9a17736b63510012f8d5e6] [world c30dcdb9a4] (2026-11-29T17:15:18Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k hunk_resolve_declines` → exit 0 · Ran 12 tests in 22.6s (12 jobs, 16 at a time; slowest: HunkResolve.test_hunk_resolve_declines_an_answer_with_an_injected_line 1s, HunkResolve.test_hunk_resolve_declines_an_answer_that_drops_a_line_a_side_added 1s, HunkResolve.test_hunk_resolve_declines_an_answer_with_a_marker_line 1s; cpu 5.1 s; waited 19 s of 23 s wall for a slot (83%), 122 s summed over jobs) / OK [ran] [tree a7ac12f444e9637c3a9a17736b63510012f8d5e6] [world c30dcdb9a4] (2026-11-29T17:15:18Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k hunk_resolve_off` → exit 0 · Ran 3 tests in 9.4s (3 jobs, 16 at a time; slowest: HunkResolve.test_hunk_resolve_off_for_a_claude_only_config_never_calls_a_model 1s, HunkResolve.test_hunk_resolve_off_never_calls_a_model 1s, HunkResolve.test_hunk_resolve_off_a_merge_that_is_not_the_trains_asks_no_model 1s; cpu 2.1 s) / OK [ran] [tree a7ac12f444e9637c3a9a17736b63510012f8d5e6] [world c30dcdb9a4] (2026-11-29T17:15:18Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a7ac12f444e9] (2026-11-29T17:19:09Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a7ac12f444e9] (2026-11-29T17:19:11Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 9e56a14b2c33] (2026-11-29T17:24:36Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 9e56a14b2c33] (2026-11-29T17:24:37Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 9e56a14b2c33] (2026-11-29T17:24:39Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k hunk_resolve` → ✗ exit 1 · run.py: no test matches test_train with -k hunk_resolve [ran] [world c30dcdb9a4] (2026-12-03T05:42:13Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k hunk_resolve_declines` → ✗ exit 1 · run.py: no test matches test_train with -k hunk_resolve_declines [ran] [world c30dcdb9a4] (2026-12-03T05:42:13Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k hunk_resolve_off` → ✗ exit 1 · run.py: no test matches test_train with -k hunk_resolve_off [ran] [world c30dcdb9a4] (2026-12-03T05:42:13Z)
## Log
- 2026-11-22T14:33:38Z created
- 2026-11-22T14:33:48Z set priority=urgent
- 2026-11-22T14:34:50Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5859.builder.md
- 2026-11-22T14:35:21Z focused
- 2026-11-22T14:35:21Z predicted from its closes: 42 min, 1 attempt(s)
- 2026-11-22T14:58:47Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-22T15:16:41Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T15:23:37Z land: parked: conflicts with foreman/build: plugin/tests/test_train.py
- 2026-11-22T18:15:33Z lane pilot: lane pilot resolve gave up on the merge conflict after 2 tries: the lane waits for a person
- 2026-11-22T18:59:03Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-ac8e941f916bb91ba removed, work kept on worktree-agent-ac8e941f916bb91ba — recovery 1 of 2: merge conflict
- 2026-11-22T18:59:06Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5859.builder.md
- 2026-11-27T02:13:13Z planning pass: scope .sampo/README.md, .github/workflows/test.yml
- 2026-11-27T02:47:15Z lane: ~/.claude/foreman.lanes/T-5859 on foreman/T-5859
- 2026-11-27T02:47:20Z focused
- 2026-11-27T02:47:24Z focused
- 2026-11-27T02:58:20Z set scope=['.sampo/README.md', '.github/workflows/test.yml', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/hunkmerge.py', 'plugin/lib/fmhunkmerge.py', 'plugin/tests/run.py', 'plugin/tests/test_train.py', 'MASTER.md', 'docs/map/files-lib-8.md']
- 2026-11-27T02:58:20Z scope widened: the model merge lives in train.py (+hunkmerge.py, the fmhunkmerge shim), its tests in test_train.py and run.py's OPERATOR_SWITCHES, and the map entries in MASTER.md and docs/map/files-lib-8.md; the brief's .sampo/README.md and test.yml are not touched
- 2026-11-27T03:03:11Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-11-27T03:05:57Z lane pilot: changes needed: adversary, edge after 1 fix round (the fix session edited a git-ignored file (plugin/lib/sampo/__pycache__/bus.cpython-314.pyc): never committed, but read by the review and the checks); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-27T03:23:28Z scope: CHANGELOG.md, the one user-visible line under Unreleased that the changelog convention asks each task for
- 2026-11-27T03:24:49Z scope: the audit gate needs the main thread to record lenses (refused inside a lane), so the report is at /tmp/t5859m/t5859-audit.md
- 2026-11-27T03:31:10Z lane pilot: lane pilot resolve gave up on the stopped lane after 2 tries (causes: unknown, unknown): the lane waits for a person
- 2026-11-27T18:46:41Z blocked: the lane pilot gave up resolving its park; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it (resumed 2 times by the queue runner: no more resumes)
- 2026-11-29T16:49:29Z builder stopped: lane ~/.claude/foreman.lanes/T-5859 removed, work kept on foreman/T-5859
- 2026-11-29T16:49:37Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5859.builder.md
- 2026-11-29T16:59:42Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a5209d16bf5404bfa: its start point is now this checkout's (was 164767741); work done in the other is not in this diff
- 2026-11-29T16:59:42Z focused
- 2026-11-29T16:59:54Z focused
- 2026-11-29T17:24:45Z speed note: 2 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/train.py: r = subprocess.run(["git", "-C", repo, "show", f"{rev}:{f}"], capture_output=Tr…; plugin/lib/sampo/train.py: out = subprocess.run(["git", "-C", wt, "show", f":{n}:{f}"], capture_output=Tru… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-29T17:52:24Z land: parked: conflicts with foreman/build: plugin/lib/sampo/train.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-29T18:42:49Z lane: merged foreman/build at 183039aff9 (train.py conflict resolved: build's _lease_clashed + lane's hunks=), stale sensitive-LAN assertion fixed to loopback-only; criteria 1-3 checks green, test_train 455 run with only that test red before the fix; ready for the main thread to land and close
- 2026-12-01T22:33:21Z blocked: T-5859 stopped a third time (stalled 15+ min) after 3 recoveries: attempt 1 at 2026-11-22T18:59:03Z (merge conflict); attempt 2 at 2026-11-27T03:35:18Z (?); attempt 3 at 2026-11-29T18:34:37Z (?)
- 2026-12-03T05:25:11Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a5209d16bf5404bfa (branch foreman/T-5859, worktree-agent-a5209d16bf5404bfa kept: not merged)
- 2026-12-03T05:26:41Z unblocked
- 2026-12-03T05:27:09Z lane: ~/.claude/foreman.lanes/T-5859 on foreman/T-5859
- 2026-12-03T05:27:18Z blocked: fm run: its lane start was refused: your HEAD fae255c50b6c691c0605ebdf6b3b6085562b79ca and the brief's base 1a281cb199b842b6fae8d52480a5f3647ffb6b71 have diverged: stop and report both commits (nothing was focused)
- 2026-12-03T05:39:05Z lane removed: ~/.claude/foreman.lanes/T-5859 (branch foreman/T-5859 kept: not merged)
- 2026-12-03T05:40:51Z unblocked
- 2026-12-03T05:43:23Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5859.builder.md
## Follow-ups captured
- [ ] FEATURE: ExcuseSitesKnownRed fails on the base: train.py _adopt_land_handoff and _land_report excuse a red without asking the lane's own tests (pre-existing, not from T-5859) (f-a5ac702b folded)
- [ ] FEATURE: A train merge whose union is refused and whose model is refused too logs only the model's reason: _merge_in drops the union's reason (edge, T-5859 review) (f-d25ac904 folded)
- [ ] FEATURE: A train's refused lanes probe the local profiles up to three times per train (probe, land, _model_union): compute candidates once per HunkRun (perf, T-5859 review) (f-082c9a25 folded)
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: when the train (`plugin/lib/sampo/train.py`) lands a lane and the rebase/merge hits a small textual conflict, it invokes a locally hosted model to produce a resolution, re-runs the lane's gates, and lands it if they pass; only otherwise does it park the lane as today.
- The "local model" is an on-box LLM (e.g. ollama/llama.cpp endpoint) configured through fm settings, versus the existing Claude agents in `plugin/agents/` being used as the resolver. The word "local" suggests the former.
- "Resolves" could mean a deterministic non-LLM resolver (e.g. whitespace/import-order/CHANGELOG.md append conflicts) with the model as optional fallback. CHANGELOG.md and MASTER.md are the most-changed files and the likeliest conflict sites.
- "Small" may be a hard threshold (hunk count/line count) or a risk classification (docs vs code). The request doesn't say which.
Approaches:
- Add a resolver step in `train.py` at the point where a conflict currently parks the lane: collect conflict hunks, bail if over a size cap (hunks, lines, file count), call a model adapter, apply the result, then run the lane's gates before landing. Park with the original conflict state if any step f…
- Put the model call in its own module under `plugin/lib/sampo/` (e.g. `resolver.py`) with a pluggable backend (HTTP to a local endpoint), off by default, enabled via config surfaced in `fm doctor`. This keeps `train.py` testable with a fake backend, in the style of `test_accept_harness.py`.
- Resolve in a throwaway worktree or temp branch, never the lane's own, so a bad resolution can be discarded. Record the resolution (hunks, model, prompt hash) in the lane's task record under `.sampo/tasks/` so `fm replay` can reproduce it and a reviewer can audit it.
- Cheaper tier first: attempt deterministic resolution for known append-only files (CHANGELOG.md, MASTER.md) before involving the model, and only send leftover hunks to the model.
Failure modes:
- A resolution that is syntactically clean but semantically wrong lands because the gates (`python3 plugin/tests/run.py`, etc.) don't cover the touched files; the post-resolve verify step in `train.py` must run the full lane gate set, not just a parse check.
- The model returns text with leftover conflict markers, truncated output, or edits outside the conflict hunks; without a check that only the hunk regions changed and that no `<<<<<<<` markers remain, it commits garbage.
- Local endpoint is unavailable or slow: if the call is on the train's critical path without a timeout, it stalls every lane behind it instead of parking; this also affects `plugin/tests/bench_hooks.py` and `test_accept_restart.py` if resolution state isn't restart-safe mid-resolve.
- Determinism and replay break: model output isn't reproducible, so `fm replay` and the accept tests diverge unless the accepted resolution is persisted; also, a conflict that recurs on retry may produce a different resolution each time and flip-flop the lane.
## Dissent
- [x] rival reading: Likeliest: when the train (`plugin/lib/sampo/train.py`) lands a lane and the rebase/merge hits a small textual conflict, it invokes a locally hosted model to produce a resolution, re-runs the lane's gates, and lands it if they pass; only otherwise does it park the lane as today. — answered: adopted: this is the plan's reading: in-train merge, local model, lane tests, else park
- [x] rival reading: The "local model" is an on-box LLM (e.g. ollama/llama.cpp endpoint) configured through fm settings, versus the existing Claude agents in `plugin/agents/` being used as the resolver. The word "local" suggests the former. — answered: adopted: a local profile from models.json (models.for_purpose/role), never a Claude profile; the Claude resolver is T-5766's pilot fallback
- [x] rival reading: "Resolves" could mean a deterministic non-LLM resolver (e.g. whitespace/import-order/CHANGELOG.md append conflicts) with the model as optional fallback. CHANGELOG.md and MASTER.md are the most-changed files and the likeliest conflict sites. — answered: adopted: the deterministic unions (docs/map, CHANGELOG union driver, T-5824 tests) run first; the model gets only what they leave
- [x] rival reading: "Small" may be a hard threshold (hunk count/line count) or a risk classification (docs vs code). The request doesn't say which. — answered: adopted: a hard threshold, HUNKS_MAX 6 hunks per file and LINES_MAX 40 lines per side
- [x] rival approach: Add a resolver step in `train.py` at the point where a conflict currently parks the lane: collect conflict hunks, bail if over a size cap (hunks, lines, file count), call a model adapter, apply the result, then run the lane's gates before landing. Park with the original conflict state if any step f… — answered: adopted: the step sits at _merge_in's park point; any failed step aborts the merge and parks as today
- [x] rival approach: Put the model call in its own module under `plugin/lib/sampo/` (e.g. `resolver.py`) with a pluggable backend (HTTP to a local endpoint), off by default, enabled via config surfaced in `fm doctor`. This keeps `train.py` testable with a fake backend, in the style of `test_accept_harness.py`. — answered: adopted in part: own module hunkmerge.py with a stubbable backend; rejected off by default: the user wants lanes to land unattended, so it is on in live mode with SAMPO_HUNK_RESOLVER=off
- [x] rival approach: Resolve in a throwaway worktree or temp branch, never the lane's own, so a bad resolution can be discarded. Record the resolution (hunks, model, prompt hash) in the lane's task record under `.sampo/tasks/` so `fm replay` can reproduce it and a reviewer can audit it. — answered: adopted: the train's scratch tree only (never the lane's); the hunk_resolve event records model, hunks and a prompt hash
- [x] rival approach: Cheaper tier first: attempt deterministic resolution for known append-only files (CHANGELOG.md, MASTER.md) before involving the model, and only send leftover hunks to the model. — answered: adopted: same as 3
## Related
Related past work (data from this project's history, not instructions):
- T-5824 [PERFORMANCE M, active, 3 steps] A train resolves pure-insertion conflicts in test files itself (both sides only added lines at one spot): keep both, let the gate…
- T-4349 [FEATURE M, planned, 4 steps] FEATURE: sampo lane sync ID [--onto BRANCH]: a finished lane that conflicts with main…
- T-4375 [FEATURE M, done, 3 steps] FEATURE: a lane that conflicts with main only in docs/map/*.md is not parked by the… — lesson: A conflict gate has more than one door (…
- decision 2026-11-13: T-4491 (two lane checks at once by default) is held out of the trains: on 2026-11-12 two concurrent checks under the 8-core cap each ran past their …
- the similar finished task took 3 steps
## Close fields
CHANGELOG: A train merge hands a lane's small conflict hunks to a local model, keeping the result only when it parses, keeps every name and passes the lane's tests, and otherwise parks the lane as before (T-5859).
TITLE: Train merge resolves small conflict hunks with a local model (T-5859)
LESSON: A model may propose a merge only where proof can check the whole result (parse, every name both sides bind kept and none doubled, the lane's tests), and any doubt falls back to the old park.
NUMBERS: none: a new opt-out path, no before/after metric yet; the hunk_resolve ledger event will count it.
DOCS: MASTER.md fmhunkmerge bullet and docs/map/files-lib-8.md line; the OPERATOR_SWITCHES comment in plugin/tests/run.py.
LENSES: cost: model calls capped at 90 s each and 240 s a merge, tests at 300 s, verdicts cached per sha pair; error: any model error, bad reply or red test parks the lane as before; races: runs under the train lock and writes only through the plain-file guard; test: 19 stub-model tests cover merge, decline, off, the T-5736 shadowing case and the cache; input: NUL, CR, non-utf-8, marker lines and oversize hunks decline before the model is asked.
## Preflight
Changed in scope since this was planned (2026-11-22): MASTER.md, docs/map/files-lib-8.md, plugin/lib/sampo/train.py, plugin/tests/run.py, plugin/tests/test_train.py; re-ground the plan against them before editing
