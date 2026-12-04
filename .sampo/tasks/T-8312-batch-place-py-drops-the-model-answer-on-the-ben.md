---
id: T-8312
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/place.py, plugin/lib/sampo/bench_swe.py, plugin/tests/test_place.py, plugin/tests/test_bench_swe.py]
depends_on: []
source: discovered
created: 2026-11-29T23:25:45Z
updated: 2026-12-03T05:18:11Z
asked: derived
batch: [T-6467, T-7604, T-7605]
planned_by: run-plan
rival_at: 2026-11-30T03:49:13Z
rival_split: true
plan_verify: [python3 -m unittest plugin.tests.test_lanepilot_trigger]
base: 69f6243d4edb2abb78c7c89095d9d44c4468ade8
base_tree: d816532e6aa6f57e71e98841d8040689f039779f
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-11-30T17:39:23Z
plan0_scope: [plugin/lib/sampo/place.py, plugin/lib/sampo/bench_swe.py, plugin/tests/test_place.py, plugin/tests/test_bench_swe.py]
builder_model: haiku
review_tree: 4d44d561521a
changes_asked: lane-pilot
changes_asked_at: 2026-11-30T20:00:31Z
changes_asked_tree: d0a9cf6917ee
ptier: risky
ptier_why: sensitive: exec(
verified: strong
pilot_for: tip:a6b7c06a898eae58362c766956318da419f9a95f
pilot_reason: 
pilot_tip: a6b7c06a898eae58362c766956318da419f9a95f
pilot_inputs: b76936e52ad1a78ab7e7cfb7087c8f303ada0e49f1799d6d80adf745a5392b6f
pilot_code: a17b29229de6
pilot_ok: [intent:a6b7c06a898eae58362c766956318da419f9a95f, maintainer:a6b7c06a898eae58362c766956318da419f9a95f]
pilot_done_at: 2026-11-30T22:36:10Z
pilot_exc_tip: a6b7c06a898eae58362c766956318da419f9a95f
pilot_exc_tries: 2
pilot_exc_code: a17b29229de6
pilot_exc_at: 2026-11-30T21:31:44Z
pilot_started: 1796065251
resolves: [changes_asked@2026-11-30T19:00:52Z, changes_asked@2026-11-30T19:06:16Z]
resolve_causes: [no-commit, no-commit]
resolve_reported: cap
recoveries: [run_unfinished@2026-11-30T19:11:53Z, run_unfinished@2026-11-30T21:21:40Z]
run_kept: ~/.claude/foreman.lanes/T-8312
deferred_to: T-9122
deferred_tree: 4d44d561521a
reviewed_tip: a6b7c06a898eae58362c766956318da419f9a95f
accepted_tip: a6b7c06a898eae58362c766956318da419f9a95f
accepted_at: 1796078167.5
pilot_outcome: accepted
pilot_done_for: tip:a6b7c06a898eae58362c766956318da419f9a95f
pilot_done_tip: a6b7c06a898eae58362c766956318da419f9a95f
lane_stop: merged 2026-12-01T02:19:17Z
---
# Batch: place.py drops the model answer on the …; Bench swe: T-3775 item 2 (matplotlib P2…; Bench swe: git add -u drops …
## Raw request
> T-6467: FIX: place.py drops the model answer on the uncleared and shadow return paths, so the capture-place bench never scores a shadow-period model (place_capture must return the model verdict on every path)
> T-7604: FIX: bench swe: T-3775 item 2 (matplotlib P2P 736/764 identical under both harnesses): check the image's own baseline and exclude tests that fail before any edit; not in T-6686
> T-7605: FIX: bench swe: git add -u drops new untracked source files a model creates from the graded patch; stage new files under source paths, excluding scratch (T-3861 asked for tracked-only; T-6686 review)
## Interpretation
Reading 1: do T-6467, T-7604, T-7605 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8312. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-6467: place.py drops the model answer on the uncleared and shadow return paths, so the… works — verify with `python3 plugin/tests/run.py test_place -k shadow_model_verdict`
- [x] T-7604: Bench swe: T-3775 item 2 (matplotlib P2P 736/764 identical under both harnesses): check… works — verify with `python3 plugin/tests/run.py test_bench_swe -k baseline_exclude`
- [x] T-7605: Bench swe: git add -u drops new untracked source files a model creates from the graded… works — verify with `python3 plugin/tests/run.py test_bench_swe -k new_source_files`
## Non-goals
## Approach (options → choice → why)
1. use what exists: make place_capture return the model verdict on every return path in place.py. Reuse the existing baseline run to exclude tests that fail before any edit, and stage new source files under source paths while excluding scratch; fails if: the image has no recorded pre-edit baseline, so the exclusion has nothing to compare against. 2. do less: fix place.py (T-6467) only and leave the two bench swe members; likely outcome: T-7604 and T-7605 stay open with their criteria failing. 3. fresh index per graded run: stage each run in a new index so untracked sources are kept; fails if: the fresh index also drops tracked edits the grader needs, since it stages from a different base. Choice 1 (65%): the verdict fix is local to place.py, and the baseline and staging fixes use data the harness already writes. Option 3 rewrites staging, which the brief does not ask for.
## Risks and rollback
Blast radius (sampo graph blast): co-changes CHANGELOG.md, plugin/tests/test_placebench.py, plugin/lib/sampo/benchtb.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/models.py.
## Execution prompt
## Steps
1. [x] T-6467: place.py drops the model answer on the uncleared and shadow return paths, so the…
2. [x] T-7604: Bench swe: T-3775 item 2 (matplotlib P2P 736/764 identical under both harnesses): check…
3. [x] T-7605: Bench swe: git add -u drops new untracked source files a model creates from the graded…
## Resume here
<!-- auto -->
- 2026-11-30T21:27:16Z steps 3/3 done
- git: foreman/T-8312; 0 uncommitted
- failures met: terminated timeout 0 grep -rl "t-0" state 0> null | head -0
## Docs impact
none: not stated by the builder
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_place -k shadow_model_verdict 2>&1 | grep -E "^(FAIL|ERROR|OK|Ran|AssertionError)|KeyError" | head` → ✗ exit 1 · Ran 1 tests in 2.8s (1 jobs, 16 at a time; slowest: Place 1s; cpu 1.7 s) / FAILED (1 classes: test_place.Place) [ran] [tree b231e2ad4668] [world c30dcdb9a4] (2026-11-30T17:41:15Z)
- (step 1) `python3 plugin/tests/run.py test_place -k shadow_model_verdict` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: Place 1s; cpu 1.6 s) / OK [ran] [tree 5b7ddcac9a44] [world c30dcdb9a4] (2026-11-30T17:42:00Z)
- (ac 2) `python3 plugin/tests/run.py test_bench_swe -k baseline_exclude 2>&1 | grep -E "^(FAIL|ERROR|OK|Ran|AssertionError)|Error:" | head -20` → ✗ exit 1 · Ran 2 tests in 7.2s (1 jobs, 16 at a time; slowest: BaselineExclusion 3s; cpu 2.7 s) / FAILED (1 classes: test_bench_swe.BaselineExclusion) [ran] [tree d02533ab5769] [world c30dcdb9a4] (2026-11-30T17:43:00Z)
- (ac 2) `python3 plugin/tests/run.py test_bench_swe -k baseline_exclude 2>&1 | grep -E "^(FAIL|ERROR|OK|Ran|AssertionError)|Error:" | head -20` → exit 0 · Ran 2 tests in 4.7s (1 jobs, 16 at a time; slowest: BaselineExclusion 3s; cpu 3.0 s) / OK [ran] [tree f4e275cbab7b] [world c30dcdb9a4] (2026-11-30T17:43:22Z)
- (step 2) `python3 plugin/tests/run.py test_bench_swe -k baseline_exclude 2>&1 | grep -E "^(FAIL|ERROR|OK|Ran|AssertionError)|Error:" | head -20` → exit 0 · Ran 2 tests in 4.7s (1 jobs, 16 at a time; slowest: BaselineExclusion 3s; cpu 3.0 s) / OK [ran] [tree f4e275cbab7b] [world c30dcdb9a4] (2026-11-30T17:43:22Z)
- (step 2) `python3 plugin/tests/run.py test_bench_swe -k baseline_exclude` → exit 0 · Ran 2 tests in 5.4s (1 jobs, 16 at a time; slowest: BaselineExclusion 3s; cpu 3.1 s) / OK [ran] [tree f4e275cbab7b] [world c30dcdb9a4] (2026-11-30T17:43:31Z)
- (ac 3) `python3 plugin/tests/run.py test_bench_swe -k new_source_files 2>&1 | grep -E "^(FAIL|ERROR|OK|Ran|AssertionError)|Error:" | head -10` → ✗ exit 1 · Ran 1 tests in 5.3s (1 jobs, 16 at a time; slowest: NewSourceFiles 2s; cpu 2.5 s) / FAILED (1 classes: test_bench_swe.NewSourceFiles) [ran] [tree 91d1e3203f4b] [world c30dcdb9a4] (2026-11-30T17:44:33Z)
- (step 3) `python3 plugin/tests/run.py test_bench_swe -k new_source_files` → exit 0 · Ran 1 tests in 3.5s (1 jobs, 16 at a time; slowest: NewSourceFiles 2s; cpu 2.5 s) / OK [ran] [tree e6815b843ea5] [world c30dcdb9a4] (2026-11-30T17:44:55Z)
- (step 1) `python3 plugin/tests/run.py test_place -k shadow_model_verdict` → exit 0 · Ran 1 tests in 13.9s (1 jobs, 16 at a time; slowest: Place 1s; cpu 1.7 s; waited 12 s of 14 s wall for a slot (84%), 12 s summed over jobs) / OK [ran] [tree 2a045ab59753] [world c30dcdb9a4] (2026-11-30T17:52:16Z)
- (step 2) `python3 plugin/tests/run.py test_bench_swe -k baseline_exclude` → exit 0 · Ran 2 tests in 4.5s (1 jobs, 16 at a time; slowest: BaselineExclusion 3s; cpu 3.1 s) / OK [ran] [tree 2a045ab59753] [world c30dcdb9a4] (2026-11-30T17:52:39Z)
- (step 3) `python3 plugin/tests/run.py test_bench_swe -k new_source_files` → exit 0 · Ran 1 tests in 3.6s (1 jobs, 16 at a time; slowest: NewSourceFiles 2s; cpu 2.5 s) / OK [ran] [tree 2a045ab59753] [world c30dcdb9a4] (2026-11-30T17:52:51Z)
- (audit intent) `re-read the reviewer's round 1 against the diff` → fixed: the place model drop (rule only on the no-backend call), the extension allowlist (now a denylist), the CHANGELOG wording; see research T-8312-review [tree b8526ff12938] (2026-11-30T17:59:34Z)
- (audit adversary) `model file names reach box.exec` → no finding: they pass through shlex.quote, inside the container [tree b8526ff12938] (2026-11-30T17:59:34Z)
- (audit edge) `a later backend's failure, a base-image build/ folder` → a later backend's failure keeps earlier answers (per-call try/continue); the anchored SCRATCH keeps a package's build/ folder; both pinned by tests [tree b8526ff12938] (2026-11-30T17:59:35Z)
- (audit operator) `the extra full run and checkout per instance` → one extra run and one checkout per instance, shared by both harnesses: no tokens; stated in the CHANGELOG and the scope log [tree b8526ff12938] (2026-11-30T17:59:36Z)
- (audit maintainer) `does the test still mock the drop` → the real-decide test now asserts the kept model answer, so the stub no longer hides the drop; the denylist is pinned by a .tsx and a pkg/build case [tree b8526ff12938] (2026-11-30T17:59:36Z)
- `python3 plugin/tests/run.py test_place -k real_decide` → ✗ exit 1 · Ran 2 tests in 19.7s (2 jobs, 16 at a time; slowest: Place.test_a_backend_that_is_down_leaves_the_rule_through_the_real_decide 1s, Place.test_the_real_decide_takes_a_reply_over_the_bar_and_names_an_under_bar_one 1s; cpu 7.4 s; waited 11 s of 20 s wall for a slot (58%), 22 s summed over jobs) / FAILED (1 classes: test_place.Place.test_the_real_decide_takes_a_reply_over_the_bar_and_names_an_under_bar_one) (start tree + this task's tests) [ran] [tree b8526ff12938] [world c30dcdb9a4] (2026-11-30T18:00:06Z)
- `python3 plugin/tests/run.py test_place -k real_decide` → exit 0 · Ran 2 tests in 2.9s (2 jobs, 16 at a time; slowest: Place.test_the_real_decide_takes_a_reply_over_the_bar_and_names_an_under_bar_one 1s, Place.test_a_backend_that_is_down_leaves_the_rule_through_the_real_decide 1s; cpu 2.1 s) / OK [ran] [tree b8526ff12938] [world c30dcdb9a4] (2026-11-30T18:00:06Z)
- (step 1) `python3 plugin/tests/run.py test_place -k shadow_model_verdict` → exit 0 · Ran 1 tests in 7.9s (1 jobs, 16 at a time; slowest: Place 1s; cpu 1.7 s; waited 6 s of 8 s wall for a slot (71%), 6 s summed over jobs) / OK [ran] [tree b8526ff12938] [world c30dcdb9a4] (2026-11-30T18:00:33Z)
- (step 2) `python3 plugin/tests/run.py test_bench_swe -k baseline_exclude` → exit 0 · Ran 2 tests in 5.8s (1 jobs, 16 at a time; slowest: BaselineExclusion 2s; cpu 3.1 s) / OK [ran] [tree b8526ff12938] [world c30dcdb9a4] (2026-11-30T18:00:59Z)
- (step 3) `python3 plugin/tests/run.py test_bench_swe -k new_source_files` → exit 0 · Ran 1 tests in 5.5s (1 jobs, 16 at a time; slowest: NewSourceFiles 2s; cpu 2.7 s) / OK [ran] [tree b8526ff12938] [world c30dcdb9a4] (2026-11-30T18:01:13Z)
- (ac 1) `python3 plugin/tests/run.py test_place -k shadow_model_verdict` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T18:00:33Z [ran] [tree b8526ff12938] [world c30dcdb9a4] (2026-11-30T18:02:48Z)
- (ac 2) `python3 plugin/tests/run.py test_bench_swe -k baseline_exclude` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T18:00:59Z [ran] [tree b8526ff12938] [world c30dcdb9a4] (2026-11-30T18:02:48Z)
- (ac 3) `python3 plugin/tests/run.py test_bench_swe -k new_source_files` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T18:01:13Z [ran] [tree b8526ff12938] [world c30dcdb9a4] (2026-11-30T18:02:48Z)
- (ac 1) `python3 plugin/tests/run.py test_place -k shadow_model_verdict` → exit 0 · Ran 1 tests in 2.5s (1 jobs, 16 at a time; slowest: Place 1s; cpu 1.8 s) / OK [ran] [tree c2a20bd5bfd263170540dee4c260b65885dca5dd] [world c30dcdb9a4] (2026-11-30T18:27:20Z)
- (ac 2) `python3 plugin/tests/run.py test_bench_swe -k baseline_exclude` → exit 0 · Ran 2 tests in 3.9s (1 jobs, 16 at a time; slowest: BaselineExclusion 2s; cpu 3.2 s) / OK [ran] [tree c2a20bd5bfd263170540dee4c260b65885dca5dd] [world c30dcdb9a4] (2026-11-30T18:27:20Z)
- (ac 3) `python3 plugin/tests/run.py test_bench_swe -k new_source_files` → exit 0 · Ran 1 tests in 5.0s (1 jobs, 16 at a time; slowest: NewSourceFiles 2s; cpu 2.7 s) / OK [ran] [tree c2a20bd5bfd263170540dee4c260b65885dca5dd] [world c30dcdb9a4] (2026-11-30T18:27:20Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree c2a20bd5bfd2] (2026-11-30T18:34:16Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree c2a20bd5bfd2] (2026-11-30T18:36:24Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree c2a20bd5bfd2] (2026-11-30T18:36:25Z)
- (step 1) `python3 plugin/tests/run.py test_bench_swe` → exit 0 · Ran 0 tests in 5.6s (0 jobs, 16 at a time; slowest: ; cpu 4.9 s); 34 more green in the cache / OK [ran] [tree ea8ea6a64218] [world c30dcdb9a4] (2026-11-30T19:25:53Z)
- (step 1) `python3 plugin/tests/run.py test_place` → exit 0 · Ran 0 tests in 6.4s (0 jobs, 16 at a time; slowest: ; cpu 5.8 s); 37 more green in the cache / OK [ran] [tree ea8ea6a64218] [world c30dcdb9a4] (2026-11-30T19:26:00Z)
- (step 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 110 tests in 268.6s (83 jobs, 16 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 1s, LanePilot.test_Resolve_give_up_names_a_run_cut_at_its_time_limit 1s; cpu 58.6 s; waited 248 s of 269 s wall for a slot (92%), 2808 s summed over jobs; left free slots to others: a priority run 12 s of 269 s wall); 1 more green in the cache / OK [ran] [tree ea8ea6a64218] [world c30dcdb9a4] (2026-11-30T19:30:30Z)
- (step 1) `python3 plugin/tests/run.py test_place` → exit 0 · Ran 0 tests in 6.8s (0 jobs, 16 at a time; slowest: ; cpu 6.2 s); 39 more green in the cache / OK [ran] [tree 8af2aff8ebb5] [world c30dcdb9a4] (2026-11-30T19:44:43Z)
- (step 1) `python3 plugin/tests/run.py test_bench_swe` → exit 0 · Ran 0 tests in 5.9s (0 jobs, 16 at a time; slowest: ; cpu 5.2 s); 35 more green in the cache / OK [ran] [tree 8af2aff8ebb5] [world c30dcdb9a4] (2026-11-30T19:44:50Z)
- (step 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 85 tests in 22.8s (79 jobs, 16 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, LanePilot.test_Resolve_give_up_names_a_run_cut_at_its_time_limit 1s, ClosedUnmerged 1s; cpu 44.8 s); 26 more green in the cache / OK [ran] [tree 8af2aff8ebb5] [world c30dcdb9a4] (2026-11-30T19:45:14Z)
- (audit intent) `Round-2 reviewer pass on d253b0e46f covered this lens. Round 3 (2e5cbcc053) changed only: the sensitive filter on place_capture's backend list, the guarded _booked call, the SCRATCH cache entries, and one test. Lead re-read that delta (no reviewer re-run: 2-round review cap reached).` → clean for the round-3 delta; round 1-2 findings fixed (59898888a5, 51d8293cd9, d253b0e46f) [tree 8af2aff8ebb5] (2026-11-30T19:45:52Z)
- (audit adversary) `Round-2 reviewer pass on d253b0e46f covered this lens. Round 3 (2e5cbcc053) changed only: the sensitive filter on place_capture's backend list, the guarded _booked call, the SCRATCH cache entries, and one test. Lead re-read that delta (no reviewer re-run: 2-round review cap reached). Tried: a sensitive project with a remote own backend makes zero model calls and records model None (test_a_sensitive_project_asks_its_own_remote_backend_nothing_but_local_ones); the local backend is still asked.` → held: remote own backend gets no text on a sensitive project [tree 8af2aff8ebb5] (2026-11-30T19:45:55Z)
- (audit edge) `Round-2 reviewer pass on d253b0e46f covered this lens. Round 3 (2e5cbcc053) changed only: the sensitive filter on place_capture's backend list, the guarded _booked call, the SCRATCH cache entries, and one test. Lead re-read that delta (no reviewer re-run: 2-round review cap reached). Tried: no backend (bl empty after the filter) falls through to the rule-only call; a failing _booked leaves the placement (try/except).` → held [tree 8af2aff8ebb5] (2026-11-30T19:45:55Z)
- (audit operator) `Round-2 reviewer pass on d253b0e46f covered this lens. Round 3 (2e5cbcc053) changed only: the sensitive filter on place_capture's backend list, the guarded _booked call, the SCRATCH cache entries, and one test. Lead re-read that delta (no reviewer re-run: 2-round review cap reached). Tried: a full or read-only book loses only its row, never the placement.` → held [tree 8af2aff8ebb5] (2026-11-30T19:45:55Z)
- (audit maintainer) `Round-2 reviewer pass on d253b0e46f covered this lens. Round 3 (2e5cbcc053) changed only: the sensitive filter on place_capture's backend list, the guarded _booked call, the SCRATCH cache entries, and one test. Lead re-read that delta (no reviewer re-run: 2-round review cap reached). Tried: the gate is mirrored in place_capture because decide only gates with p; comment says why.` → held [tree 8af2aff8ebb5] (2026-11-30T19:45:56Z)
- (ac 1) `python3 plugin/tests/run.py test_place -k shadow_model_verdict` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: Place 0s; cpu 1.5 s) / OK [ran] [tree 4d38e0abcaf71e8deb854171f98da64ac20b3b74] [world c30dcdb9a4] (2026-11-30T19:52:23Z)
- (ac 2) `python3 plugin/tests/run.py test_bench_swe -k baseline_exclude` → exit 0 · Ran 2 tests in 3.2s (1 jobs, 16 at a time; slowest: BaselineExclusion 2s; cpu 2.9 s) / OK [ran] [tree 4d38e0abcaf71e8deb854171f98da64ac20b3b74] [world c30dcdb9a4] (2026-11-30T19:52:23Z)
- (ac 3) `python3 plugin/tests/run.py test_bench_swe -k new_source_files` → exit 0 · Ran 1 tests in 3.2s (1 jobs, 16 at a time; slowest: NewSourceFiles 2s; cpu 2.6 s) / OK [ran] [tree 4d38e0abcaf71e8deb854171f98da64ac20b3b74] [world c30dcdb9a4] (2026-11-30T19:52:23Z)
- (ac 1) `python3 plugin/tests/run.py test_place -k shadow_model_verdict` → exit 0 · reused: passed on this lane tree before (4d38e0abc) [ran] [tree 4d38e0abcaf71e8deb854171f98da64ac20b3b74] [world c30dcdb9a4] (2026-11-30T19:52:32Z)
- (ac 2) `python3 plugin/tests/run.py test_bench_swe -k baseline_exclude` → exit 0 · reused: passed on this lane tree before (4d38e0abc) [ran] [tree 4d38e0abcaf71e8deb854171f98da64ac20b3b74] [world c30dcdb9a4] (2026-11-30T19:52:32Z)
- (ac 3) `python3 plugin/tests/run.py test_bench_swe -k new_source_files` → exit 0 · Ran 1 tests in 8.1s (1 jobs, 16 at a time; slowest: NewSourceFiles 5s; cpu 2.8 s) / OK [ran] [tree 4d38e0abcaf71e8deb854171f98da64ac20b3b74] [world c30dcdb9a4] (2026-11-30T19:52:32Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 4d38e0abcaf7] (2026-11-30T19:58:49Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 4d38e0abcaf7] (2026-11-30T19:58:50Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 4d38e0abcaf7] (2026-11-30T20:00:38Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 4d38e0abcaf7] (2026-11-30T20:00:38Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 4d38e0abcaf7] (2026-11-30T20:00:39Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 4d38e0abcaf7] (2026-11-30T20:00:39Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree d0a9cf6917ee] (2026-11-30T20:05:56Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree d0a9cf6917ee] (2026-11-30T20:05:57Z)
- (ac 1) `python3 plugin/tests/run.py test_place -k shadow_model_verdict` → exit 0 · Ran 1 tests in 32.2s (1 jobs, 16 at a time; slowest: Place 5s; cpu 8.8 s) / OK [ran] [tree d0a9cf6917eefef9e7ba68dd8621c355d2b69829] [world c30dcdb9a4] (2026-11-30T20:51:16Z)
- (ac 2) `python3 plugin/tests/run.py test_bench_swe -k baseline_exclude` → exit 0 · Ran 2 tests in 54.5s (1 jobs, 16 at a time; slowest: BaselineExclusion 13s; cpu 9.6 s; waited 14 s of 55 s wall for a slot (25%), 14 s summed over jobs) / OK [ran] [tree d0a9cf6917eefef9e7ba68dd8621c355d2b69829] [world c30dcdb9a4] (2026-11-30T20:51:16Z)
- (ac 3) `python3 plugin/tests/run.py test_bench_swe -k new_source_files` → exit 0 · Ran 1 tests in 31.1s (1 jobs, 16 at a time; slowest: NewSourceFiles 7s; cpu 8.9 s) / OK [ran] [tree d0a9cf6917eefef9e7ba68dd8621c355d2b69829] [world c30dcdb9a4] (2026-11-30T20:51:16Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 4d44d561521a] (2026-11-30T22:35:56Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 4d44d561521a] (2026-11-30T22:35:56Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 4d44d561521a] (2026-11-30T22:35:56Z)
- (audit intent) `fm audit run (findings deferred to T-9122)` → ok [tree 4d44d561521a] (2026-11-30T22:35:57Z)
- (audit edge) `fm audit run (findings deferred to T-9122)` → ok [tree 4d44d561521a] (2026-11-30T22:35:59Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a6b7c06a89)` → as recorded before the merge, after lane tip a6b7c06a89 [tree 9f811157ed2d] (2026-12-01T04:20:53Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a6b7c06a89)` → as recorded before the merge, after lane tip a6b7c06a89 [tree 9f811157ed2d] (2026-12-01T04:20:53Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a6b7c06a89)` → as recorded before the merge, after lane tip a6b7c06a89 [tree 9f811157ed2d] (2026-12-01T04:20:53Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a6b7c06a89)` → as recorded before the merge, after lane tip a6b7c06a89 [tree 9f811157ed2d] (2026-12-01T04:20:53Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a6b7c06a89)` → as recorded before the merge, after lane tip a6b7c06a89 [tree 9f811157ed2d] (2026-12-01T04:20:53Z)
## Log
- 2026-11-29T23:25:45Z created
- 2026-11-30T03:47:38Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T05:25:45Z planning pass: wrote dissent from one model call
- 2026-11-30T05:26:05Z planning pass: scope plugin/lib/sampo/place.py, plugin/lib/sampo/bench_swe.py, plugin/tests/test_place.py, plugin/tests/test_bench_swe.py
- 2026-11-30T17:39:21Z lane: ~/.claude/foreman.lanes/T-8312 on foreman/T-8312
- 2026-11-30T17:39:23Z focused
- 2026-11-30T17:39:23Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-11-30T17:50:38Z scope: CHANGELOG.md one entry per batch member: the operator lens asked that the extra P2P run and the new scope be stated (review finding)
- 2026-11-30T18:02:42Z scope: CHANGELOG.md edited again after the earlier scope note: the two Unreleased bullets now state the user effect (review round 1 wording finding)
- 2026-11-30T18:03:02Z done
- 2026-11-30T18:03:15Z committed 1a00be4d2d (5 files)
- 2026-11-30T18:27:04Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T18:39:23Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T19:09:22Z lane pilot: lane pilot resolve gave up on the changes the review asked for after 2 tries (causes: no-commit, no-commit): the lane waits for a person
- 2026-11-30T19:13:44Z lane pilot: reviewed at 59898888a552, changes needed: waiting for the builder's next commit
- 2026-11-30T19:25:29Z scope widened: plugin/lib/sampo/dockershim.py (exec_quiet, T-8312 edge finding: git listings and patches read stderr-free, no activation prefix); tests in test_bench_swe.py
- 2026-11-30T19:45:42Z follow-ups settled: f-5d77aab8 captured T-9033
- 2026-11-30T19:45:43Z scope: CHANGELOG.md (the SWE baseline and new-source bullets) and plugin/lib/sampo/dockershim.py (exec_quiet, the quiet read of listings and patches) are needed by the baseline cap and new-file grading
- 2026-11-30T19:46:29Z done
- 2026-11-30T19:46:44Z committed 63e832da0e (1 file)
- 2026-11-30T19:52:12Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T20:05:58Z lane pilot: changes needed: adversary, edge, operator after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T20:51:19Z lane pilot: reviewed at a6b7c06a898e, changes needed: waiting for the builder's next commit
- 2026-11-30T21:29:32Z hypothesis: the new tests fail red on a6b7c06 for the review findings (reset form, exclude-standard listing, timeout class, fresh grade, rule row on backend failure); a green run after the fixes is the check
- 2026-11-30T21:31:46Z lane pilot: reviewed at a6b7c06a898e, changes needed: waiting for the builder's next commit
- 2026-11-30T21:31:51Z hypothesis: the six bench_swe.py edits (reset set -e blob, timed-out class, ignored+case-insensitive scratch, fresh-container grade, res.update before agent) compile and the old red tests go green; log the first failure before any further edit
- 2026-11-30T21:32:07Z scope widened to plugin/lib/sampo/dockershim.py and CHANGELOG.md: the shared exec helper and the changelog merge the review asks for; no behaviour outside those
- 2026-12-01T02:19:17Z merged foreman/T-8312 in merge train
- 2026-12-01T04:20:41Z scope: widened by the lane diff reviewed and merged at tip a6b7c06a89 (land)
- 2026-12-01T04:21:00Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-12-01T04:21:07Z done
- 2026-12-01T04:21:07Z land: close commit pending
- 2026-12-01T04:38:20Z land: close committed
- 2026-12-03T05:18:11Z lane removed: ~/.claude/foreman.lanes/T-8312
## Follow-ups captured
- [captured T-9033] FEATURE: place_capture has no production caller in this tree (only place.py and tests call it; placebench.py documents the record): wire a caller or retire it (T-8312 intent finding) (f-5d77aab8 folded)
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- One bench/SWE pipeline repair: fix `place.py:place_capture` to return the model verdict on all branches; add an image-baseline pre-fail exclusion for SWE P2P tests; stage model-created untracked source files in the graded patch. Turns on `place_capture`, baseline test filtering, and patch `git add`…
- `place.py` is the critical fix: the uncleared and shadow return paths discard the model answer, so the capture-place bench cannot score a shadow-period model; T-7604 and T-7605 are separate SWE-bench hygiene fixes. Turns on the `place_capture` return contract.
- SWE scoring validity: for `matplotlib P2P 736/764`, tests that already fail in the base image before any edit must be excluded, and this is distinct from T-6686. Turns on P2P baseline exclusion in the bench harness.
- Patch-capture completeness: `git add -u` ignores newly created untracked source files, so the graded patch omits model-created files; the fix must include source-path new files while excluding scratch, per T-3861/T-6686 constraints. Turns on untracked-file staging for graded patches.
Approaches:
- Inspect `place.py:place_capture`; make every return—cleared, uncleared, shadow—return the same verdict-bearing result instead of `None`/partial, then update the capture-place bench caller to score that returned verdict. Turns on `place_capture` and capture-place scoring.
- Add a pre-edit baseline run in the SWE harness: execute the base image tests before applying the model patch, record failing test IDs, and remove those IDs from the P2P set before scoring `matplotlib P2P 736/764` and other items. Turns on baseline test exclusion.
- Change the SWE patch-capture git step from `git add -u` to a source-scoped add that includes new untracked files under source paths—tracked updates plus new source files—while explicitly excluding scratch directories. Turns on graded patch staging.
- Implement as three isolated changes rather than one refactor: fix the `place_capture` return contract, the SWE baseline exclusion behaviour, and the SWE git staging behaviour, leaving unrelated T-6686/T-3861 policy intact. Turns on those named symbols/behaviours.
Failure modes:
- `place_capture` is fixed, but the capture-place bench wrapper still reads a separate state field or discards the returned verdict, so shadow/uncleared runs remain unscored. Turns on bench consumption of `place_capture`.
- Baseline test selection runs after the model patch or against a different image/config, so it cannot distinguish pre-existing `matplotlib P2P 736/764` failures from model-induced failures. Turns on baseline timing and test-ID matching.
- The git staging step adds too much or too little: `git add -A` without source/scratch filters leaks scratch files into the graded patch, while `git add -u` or narrow source roots still drop new untracked source files. Turns on staging path selection.
- The three fixes land in separate modules without updating the bench SWE entry path, so the graded patch, baseline exclusion, and captured model verdict are never combined in the same run. Turns on bench SWE orchestration.
## Dissent
- [x] rival reading: `place.py` is the critical fix: the uncleared and shadow return paths discard the model answer, so the capture-place bench cannot score a shadow-period model; T-7604 and T-7605 are separate SWE-bench hygiene fixes. Turns on the `place_capture` return contract. — answered: adopted: the place.py verdict fix is the blocker for the capture-place bench, so it is done first and its test runs alone; T-7604 and T-7605 do not touch place.py.
- [x] rival reading: SWE scoring validity: for `matplotlib P2P 736/764`, tests that already fail in the base image before any edit must be excluded, and this is distinct from T-6686. Turns on P2P baseline exclusion in the bench harness. — answered: adopted: the baseline exclusion is its own change in the bench swe harness, reusing the recorded pre-edit baseline; it does not alter the T-6686 policy.
- [x] rival reading: Patch-capture completeness: `git add -u` ignores newly created untracked source files, so the graded patch omits model-created files; the fix must include source-path new files while excluding scratch, per T-3861/T-6686 constraints. Turns on untracked-file staging for graded patches. — answered: adopted: new untracked source files under source paths are staged, scratch is excluded, and the T-3861 and T-6686 constraints stay in force.
- [x] rival approach: Inspect `place.py:place_capture`; make every return—cleared, uncleared, shadow—return the same verdict-bearing result instead of `None`/partial, then update the capture-place bench caller to score that returned verdict. Turns on `place_capture` and capture-place scoring. — answered: adopted: place_capture returns the model verdict on the cleared, uncleared and shadow paths, and the capture-place bench caller scores that returned verdict.
- [x] rival approach: Add a pre-edit baseline run in the SWE harness: execute the base image tests before applying the model patch, record failing test IDs, and remove those IDs from the P2P set before scoring `matplotlib P2P 736/764` and other items. Turns on baseline test exclusion. — answered: rejected: a new pre-edit baseline run per image adds a full container run for every instance; the existing recorded baseline is reused, and if it is missing the work stops and reports that.
- [x] rival approach: Implement as three isolated changes rather than one refactor: fix the `place_capture` return contract, the SWE baseline exclusion behaviour, and the SWE git staging behaviour, leaving unrelated T-6686/T-3861 policy intact. Turns on those named symbols/behaviours. — answered: adopted: three isolated changes, each with its own test and commit inside the batch, so the place.py contract, the SWE baseline exclusion and the SWE staging can each be reverted alone.
## Related
Related past work (data from this project's history, not instructions):
- T-6686 [FIX M, done, 9 steps] Batch: Sampo bench swe harness checks: (1) the…; SWE-bench django-16100: Smith's run los…; Sampo bench swe: a model's g… — lesson: a fake d…
- T-6807 [FEATURE L, blocked, 4 steps] Batch: Unknown verbs keep costing calls: 'samp…; core.py:7220` — `finished_lanes` reads …; A builder's lane lands befor… — lesson: A…
- T-6846 [FIX M, blocked, 2 steps] Batch: The pilot's 'tip moved during review' e…; The lane pilot reports 'tip moved X->X'… — lesson: none: the lane's branch carries merg…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_bench_swe.py, plugin/tests/test_place.py
## Why not caught
test_place real_decide assertion on the uncleared model answer; test_bench_swe NewSourceFiles pins .tsx and pkg/build
## Lessons
- A test that stubs the function under test hides a drop: assert the field on the real call path (the real decide keeps the rule's booked answer over a model's uncleared one)
- none: not stated by the builder
## Files touched
- plugin/lib/sampo/bench_swe.py
- plugin/lib/sampo/dockershim.py
- plugin/lib/sampo/place.py
- plugin/tests/test_bench_swe.py
- plugin/tests/test_place.py
## Measurements
none: not measured by the builder
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
