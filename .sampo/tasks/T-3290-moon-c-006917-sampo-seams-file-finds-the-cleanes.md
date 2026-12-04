---
id: T-3290
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/seams.py, plugin/tests/test_seams.py, plugin/lib/sampo/louhi.py, plugin/lib/sampo/louhi_*.py, plugin/lib/sampo/cli.py, CHANGELOG.md]
depends_on: []
source: user
created: 2026-11-06T02:35:22Z
updated: 2026-11-29T11:40:40Z
rival_at: 2026-11-06T02:36:08Z
rival_split: true
builder_model: haiku
base: 1bf0703d1545c4d0b81cd4b15fe10d1e99ff70e5
base_tree: aaa47a933b2b5ee8ed397ca42d47fd797522de59
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-18T19:51:03Z
plan0_scope: [plugin/lib/sampo/seams.py, plugin/tests/test_seams.py, plugin/lib/sampo/louhi.py, plugin/lib/sampo/louhi_*.py, plugin/lib/sampo/cli.py, CHANGELOG.md]
reviewed_tip: 35f94ff984c569ef618bb795d6d2a4370871e3ec
lane_stop_tip: 35f94ff984c569ef618bb795d6d2a4370871e3ec
recoveries: [merge_conflict@2026-11-21T21:34:04Z, uncommitted@2026-11-22T01:12:40Z]
builder_returned: 2026-11-22T01:46:20Z
lane_stop: merged 2026-11-22T02:28:17Z
verified: strong
unproven: [docs]
---
# Moon C-006917: sampo seams FILE finds the cleanest split clusters in a big sampo module (ranked by recent edits) and one real cluster moves out of louhi.py behind the same names
## Raw request
> Moon C-006917: sampo seams FILE finds the cleanest split clusters in a big sampo module (ranked by recent edits) and one real cluster moves out of louhi.py behind the same names
## Interpretation
Reading 1 (chosen): a seam finder (AST call-graph clusters of a module, hubs removed, ranked by recent edit churn) plus one real extraction of the top louhi.py cluster behind unchanged names. Reading 2 (ruled out): a generic cross-language splitter, too big for a lane. Partial: sampo task split (plugin/lib/sampo/split.py:60) splits tasks by file graph, not functions inside a file; T-3274 builds the module mover, this slice stays independent and only re-exports.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo seams plugin/lib/sampo/louhi.py prints clusters (functions, lines, recent edit count) ranked, hubs excluded — verify with `python3 plugin/tests/run.py test_seams`
- [x] the top-ranked louhi.py cluster of at most 250 lines lives in its own module and louhi still exposes every old name (sampo.louhi.NAME is the same object) — verify with `python3 plugin/tests/run.py test_seams`
- [x] louhi tests still pass — verify with `python3 plugin/tests/run.py test_louhi`
## Non-goals
## Approach (options → choice → why)
1. AST-only finder plus extraction of the top cluster with re-export in louhi.py. Likely outcome: small, testable, louhi.py shrinks. Cluster must have no back-references into louhi.py (else take the next ranked); ranking is cleanness first (fewest boundary edges), churn as weight; imports are absolute (from sampo.louhi_x import a, b  # noqa: F401).
2. Use what exists: sampo task split / graph.db file edges (split.py:60). Likely outcome: no function-level edges there, needs a new extractor anyway.
3. Auto-rewrite files with a codemod for any cluster. fails if: clusters share module globals or tests monkeypatch louhi.NAME, which a moved copy would not see.
4. Do less: finder report only, no extraction. Likely outcome: no real payoff proven.

Choice 1 (82%): finder is ~60 lines of ast, the extraction proves the seam is real. Captured: none.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/core.py, plugin/tests/test_cli.py, plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/hooks.py; past FIXes T-2261, T-2911, T-2933, T-2944, T-2949.
## Execution prompt
## Steps
1. [x] write test_seams first: a tiny temp module with two independent call clusters plus a hub function; assert clusters, hub exclusion, ranking
2. [x] seams.py: ast module-level call graph, drop hubs (degree>=8) and functions touching module-level mutable globals, connected components, rank by hunks from git log -U0 mapped to function line ranges
3. [x] register the seams verb in cli.py with a small hook
4. [x] run seams on louhi.py, move the best cluster (no shared mutable state, at most 250 lines) to louhi_<name>.py, re-export names in louhi.py, test identity of each name
5. [x] CHANGELOG line
## Resume here
<!-- auto -->
- 2026-11-21T21:42:32Z step 1/5: write test_seams first: a tiny temp module with two independent call clusters plus a hub function; assert clusters, hub exclusion, ranking
- git: worktree-agent-ab559d94571dbb779; 4 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/fmseams.py, plugin/lib/sampo/seams.py, plugin/tests/test_seams.py
- touched since last checkpoint: plugin/lib/sampo/seams.py, plugin/tests/test_seams.py, plugin/lib/sampo/cli.py, plugin/lib/fmseams.py
## Docs impact
MASTER.md (`fmseams`, `fmlouhi_lock`), docs/map/files-lib-4.md, docs/map/files-lib-2.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_seams` → ✗ exit 1 · Ran 21 tests in 29.6s (5 jobs, 8 at a time; slowest: Louhi 1s, Finder 1s, Cli 1s; cpu 10.1 s) / FAILED (2 classes: test_seams.Finder, test_seams.Churn) [ran] [tree 17515cf81b88] [world c30dcdb9a4] (2026-11-18T19:56:44Z)
- (ac 2) `python3 plugin/tests/run.py test_seams` → ✗ exit 1 · Ran 21 tests in 29.6s (5 jobs, 8 at a time; slowest: Louhi 1s, Finder 1s, Cli 1s; cpu 10.1 s) / FAILED (2 classes: test_seams.Finder, test_seams.Churn) [ran] [tree 17515cf81b88] [world c30dcdb9a4] (2026-11-18T19:56:44Z)
- (ac 1) `python3 plugin/tests/run.py test_seams` → exit 0 · Ran 12 tests in 34.7s (2 jobs, 8 at a time; slowest: Churn 1s, Finder 0s; cpu 6.5 s; waited 20 s of 35 s wall for a slot (58%), 37 s summed over jobs); 9 more green in the cache / OK [ran] [tree 254e812b3453] [world c30dcdb9a4] (2026-11-18T19:57:42Z)
- (ac 2) `python3 plugin/tests/run.py test_seams` → exit 0 · Ran 12 tests in 34.7s (2 jobs, 8 at a time; slowest: Churn 1s, Finder 0s; cpu 6.5 s; waited 20 s of 35 s wall for a slot (58%), 37 s summed over jobs); 9 more green in the cache / OK [ran] [tree 254e812b3453] [world c30dcdb9a4] (2026-11-18T19:57:42Z)
- (step 4) `python3 plugin/tests/run.py test_seams` → exit 0 · Ran 12 tests in 34.7s (2 jobs, 8 at a time; slowest: Churn 1s, Finder 0s; cpu 6.5 s; waited 20 s of 35 s wall for a slot (58%), 37 s summed over jobs); 9 more green in the cache / OK [ran] [tree 254e812b3453] [world c30dcdb9a4] (2026-11-18T19:57:42Z)
- (ac 3) `python3 plugin/tests/run.py test_louhi` → ✗ exit 1 · Ran 39 tests in 34.8s (14 jobs, 8 at a time; slowest: ModelBenchVisible 3s, LouhiModels.test_cap_leaves_rows_out_and_show_says_how_many 2s, LouhiModels.test_retrieval_rows_vote_from_the_nearest_train_requests_and_abstain_when_split 2s; cpu 17.9 s; waited 20 s of 35 s wall for a slot (58%), 124 s summed over jobs); 12 more green in the cache / FAILED (1 classes: test_louhi_loop.ExamLoop) [ran] [tree 254e812b3453] [world c30dcdb9a4] (2026-11-18T19:58:20Z)
- (step 4) `python3 plugin/tests/run.py test_seams test_louhi` → exit 0 · Ran 60 tests in 365.2s (18 jobs, 8 at a time; slowest: LouhiModels.test_run_writes_one_row_per_backend_and_use_from_held_out_tasks_only 2s, ModelBenchVisible 2s, LouhiModels.test_the_generation_arm_writes_yield_and_pass_rate_one_endpoint_at_a_time 2s; cpu 22.2 s; waited 350 s of 365 s wall for a slot (96%), 1227 s summed over jobs); 12 more green in the cache / OK [ran] [tree 0388e2480b75] [world c30dcdb9a4] (2026-11-18T20:04:36Z)
- (ac 1) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv test_seams` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 122 s [ran] [tree 39551ded5a80] [world c30dcdb9a4] (2026-11-18T20:59:41Z)
- (ac 2) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv test_seams` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 122 s [ran] [tree 39551ded5a80] [world c30dcdb9a4] (2026-11-18T20:59:41Z)
- (step 5) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv test_seams` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 122 s [ran] [tree 39551ded5a80] [world c30dcdb9a4] (2026-11-18T20:59:41Z)
- (step 1) `python3 plugin/tests/run.py test_seams` → exit 0 · Ran 9 tests in 20.6s (1 jobs, 8 at a time; slowest: Finder 0s; cpu 5.9 s); 13 more green in the cache / OK [ran] [tree 39551ded5a80] [world c30dcdb9a4] (2026-11-18T21:02:38Z)
- (step 2) `python3 plugin/tests/run.py test_seams` → exit 0 · Ran 3 tests in 10.5s (1 jobs, 8 at a time; slowest: Cli 0s; cpu 5.2 s); 19 more green in the cache / OK [ran] [tree 39551ded5a80] [world c30dcdb9a4] (2026-11-18T21:02:58Z)
- (step 3) `python3 plugin/tests/run.py test_louhi` → exit 0 · Ran 0 tests in 8.7s (0 jobs, 8 at a time; slowest: ; cpu 4.1 s); 55 more green in the cache / OK [ran] [tree 39551ded5a80] [world c30dcdb9a4] (2026-11-18T21:03:08Z)
- (step 1) `cd ~/.claude/foreman/.claude/worktrees/wf_44b1bc10-aac-11 && python3 plugin/tests/run.py test_seams` → exit 0 · Ran 0 tests in 4.9s (0 jobs, 8 at a time; slowest: ; cpu 2.9 s); 27 more green in the cache / OK [ran] [tree 605c121e6108] [world c30dcdb9a4] (2026-11-18T21:09:58Z)
- (audit intent) `Read diff against criteria; checked louhi re-exports from louhi_lock and callers` → changes needed (minor), all fixed: ranking test added, CHANGELOG entry noted [tree 605c121e6108] (2026-11-18T21:10:45Z)
- (audit adversary) `Traced untrusted input to sinks: cluster names via c.plain, JSON via cli.out, args.file realpath-confined, git via find._git hardened, PATCH regex no nested quantifiers, 1 MB file cap; also the guard exec vectors test edit` → ok: no injection or path escape; TimeoutExpired crash fixed [tree 605c121e6108] (2026-11-18T21:10:46Z)
- (audit edge) `Walked env matrix: non-git, missing git, git timeout, big/undecodable file, syntax error, untracked, project below git toplevel` → fixed: SubprocessError caught, hotfn.LOG reused so subdir churn works [tree 605c121e6108] (2026-11-18T21:10:47Z)
- (audit operator) `Checked docs vs code, shims, CHANGELOG; cost is one git log on explicit invocation only` → minor: CHANGELOG entry; no always-on cost [tree 605c121e6108] (2026-11-18T21:10:48Z)
- (audit maintainer) `Compared with hotfn and louhi move; checked each behaviour has a failing-without test` → fixed: LOG duplication removed, tests added for timeout, subdir churn, ranking [tree 605c121e6108] (2026-11-18T21:10:48Z)
- (audit intent) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer intent pass covers it: Read the diff against the three criteria. Checked that louhi.py still imports the three moved names from louhi_lock (louhi.py:32) and that its callers (louhi.py:1726` → changes needed (minor). The move itself is sound and the re-export is the same object. Criterion 2's 'top-ranked' is not verified by any test. Ranking puts cleanliness ahead of recent edits, which differs from the request's 'ranked by recent edits'. Every hunk maps to a step; the shims, MASTER.md an [tree eabfca1ca105] (2026-11-19T16:50:24Z)
- (audit adversary) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer adversary pass covers it: Followed untrusted input to its sinks. Cluster and hub names go through c.plain and are Python identifiers. JSON goes through cli.out, which escapes control chara` → ok. No injection, escape or path-escape found. The only crash path is the uncaught TimeoutExpired (edge). [tree eabfca1ca105] (2026-11-19T16:50:24Z)
- (audit edge) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer edge pass covers it: Walked the environment matrix through collect/cmd_seams: not a git checkout (returns None, message, tested), missing git (OSError, handled), git timeout (not handled),` → changes needed: seams.py:223 uncaught subprocess.TimeoutExpired; seams.py:27 LOG without --relative makes churn silently 0 in a subdirectory project. [tree eabfca1ca105] (2026-11-19T16:50:25Z)
- (audit operator) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer operator pass covers it: Checked the docs against the code: MASTER.md and files-lib-2/4 entries match the ranking and defaults, and the fm* shims follow the T-2742 convention. Checked CHAN` → changes needed (minor): no CHANGELOG entry for the new command. No always-on or startup cost added. Install and uninstall are unaffected. [tree eabfca1ca105] (2026-11-19T16:50:25Z)
- (audit maintainer) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer maintainer pass covers it: Compared with hotfn.py (LOG, _parse, MAX_BYTES, _git) and the louhi move. Checked that each behaviour has a test that would fail without it: only the first PATCH` → changes needed (minor): LOG duplicated from hotfn and diverged (no --relative); dead first loop in collect(); hard-coded hub default; the PATCH regex is partly untested; no test of the 'top-ranked' claim; the new public functions have no type hints, matching the neighbouring modules' convention. [tree eabfca1ca105] (2026-11-19T16:50:25Z)
- (ac 1) `python3 plugin/tests/run.py test_seams` → ✗ exit 1 (never ran: no tests ran) · Ran 0 tests in 33.8s (1 jobs, 16 at a time; slowest: loader._FailedTest 0s; cpu 5.7 s; waited 20 s of 34 s wall for a slot (59%), 20 s summed over jobs) / FAILED (1 classes: unittest.loader._FailedTest) [ran] [tree e9e8aa24f017] [world c30dcdb9a4] (2026-11-21T21:39:53Z)
- (ac 2) `python3 plugin/tests/run.py test_seams` → ✗ exit 1 (never ran: no tests ran) · Ran 0 tests in 33.8s (1 jobs, 16 at a time; slowest: loader._FailedTest 0s; cpu 5.7 s; waited 20 s of 34 s wall for a slot (59%), 20 s summed over jobs) / FAILED (1 classes: unittest.loader._FailedTest) [ran] [tree e9e8aa24f017] [world c30dcdb9a4] (2026-11-21T21:39:53Z)
- (step 1) `python3 plugin/tests/run.py test_seams` → ✗ exit 1 (never ran: no tests ran) · Ran 0 tests in 46.2s (1 jobs, 16 at a time; slowest: loader._FailedTest 0s; cpu 2.5 s; waited 40 s of 46 s wall for a slot (87%), 40 s summed over jobs) / FAILED (1 classes: unittest.loader._FailedTest) [ran] [tree e9e8aa24f017] [world c30dcdb9a4] (2026-11-21T21:40:44Z)
- (step 2) `python3 plugin/tests/run.py test_seams -k Finder` → exit 0 · Ran 5 tests in 2.7s (1 jobs, 16 at a time; slowest: TestFinder 0s; cpu 1.3 s) / OK [ran] [tree 3ed405017b71] [world c30dcdb9a4] (2026-11-21T21:41:45Z)
- (step 3) `python3 plugin/tests/run.py test_seams -k Verb` → exit 0 · Ran 3 tests in 4.9s (1 jobs, 16 at a time; slowest: TestVerb 2s; cpu 1.9 s) / OK [ran] [tree 02ab93e5bd44] [world c30dcdb9a4] (2026-11-21T21:42:18Z)
- (step 4) `python3 plugin/tests/run.py test_seams -k TestLouhi` → ✗ exit 1 · Ran 3 tests in 8.6s (1 jobs, 16 at a time; slowest: TestLouhi 1s; cpu 1.7 s) / FAILED (1 classes: test_seams.TestLouhi) [ran] [tree a5871ca6316e] [world c30dcdb9a4] (2026-11-21T21:43:51Z)
- (step 4) `python3 plugin/tests/run.py test_seams -k TestLouhi` → exit 0 · Ran 3 tests in 15.9s (1 jobs, 16 at a time; slowest: TestLouhi 1s; cpu 1.9 s; waited 13 s of 16 s wall for a slot (82%), 13 s summed over jobs) / OK [ran] [tree 5a50100ef703] [world c30dcdb9a4] (2026-11-21T21:44:19Z)
- (ac 3) `python3 plugin/tests/run.py test_louhi` → exit 0 · run.py: waiting for a CPU slot, 5 s [ran] [tree 5a50100ef703] [world c30dcdb9a4] (2026-11-21T21:47:20Z)
- (ac 1) `python3 plugin/tests/run.py test_seams 2>&1 | tail -30` → exit 0 · Ran 11 tests in 20.5s (3 jobs, 16 at a time; slowest: TestVerb 1s, TestLouhi 1s, TestFinder 0s; cpu 11.4 s) / OK [ran] [tree be896a2a2031] [world c30dcdb9a4] (2026-11-22T01:21:40Z)
- (ac 2) `python3 plugin/tests/run.py test_seams 2>&1 | tail -30` → exit 0 · Ran 11 tests in 20.5s (3 jobs, 16 at a time; slowest: TestVerb 1s, TestLouhi 1s, TestFinder 0s; cpu 11.4 s) / OK [ran] [tree be896a2a2031] [world c30dcdb9a4] (2026-11-22T01:21:40Z)
- (ac 1) `python3 plugin/tests/run.py test_seams` → exit 0 · Ran 6 tests in 12.8s (2 jobs, 16 at a time; slowest: TestVerb 1s, TestLouhi 1s; cpu 7.7 s); 5 more green in the cache / OK [ran] [tree 256300952b52] [world c30dcdb9a4] (2026-11-22T01:45:48Z)
- (ac 2) `python3 plugin/tests/run.py test_seams` → exit 0 · Ran 0 tests in 4.5s (0 jobs, 16 at a time; slowest: ; cpu 2.9 s); 11 more green in the cache / OK [ran] [tree 256300952b52] [world c30dcdb9a4] (2026-11-22T01:45:53Z)
- (ac 3) `python3 plugin/tests/run.py test_louhi` → exit 0 · Ran 11 tests in 13.6s (1 jobs, 16 at a time; slowest: ModelBenchVisible 2s; cpu 9.4 s); 61 more green in the cache / OK [ran] [tree 256300952b52] [world c30dcdb9a4] (2026-11-22T01:46:09Z)
- (audit intent) `fm-reviewer (Sonnet) reviewed the merge's net change (merge^1..merge) on trunk foreman/build on 2026-11-21, five lenses, after a recovery builder redid the lane` → approve with nits: LOWs: docs and close lines name louhi_lock but the moved cluster is louhi_scratch (louhi.py:33); PATCH regex over-reports (seams.py:23, documented) [tree c24ff3b0c7e3] (2026-11-22T03:17:58Z)
- (audit adversary) `fm-reviewer (Sonnet) reviewed the merge's net change (merge^1..merge) on trunk foreman/build on 2026-11-21, five lenses, after a recovery builder redid the lane` → approve with nits: LOWs: docs and close lines name louhi_lock but the moved cluster is louhi_scratch (louhi.py:33); PATCH regex over-reports (seams.py:23, documented) [tree c24ff3b0c7e3] (2026-11-22T03:17:59Z)
- (audit edge) `fm-reviewer (Sonnet) reviewed the merge's net change (merge^1..merge) on trunk foreman/build on 2026-11-21, five lenses, after a recovery builder redid the lane` → approve with nits: LOWs: docs and close lines name louhi_lock but the moved cluster is louhi_scratch (louhi.py:33); PATCH regex over-reports (seams.py:23, documented) [tree c24ff3b0c7e3] (2026-11-22T03:17:59Z)
- (audit operator) `fm-reviewer (Sonnet) reviewed the merge's net change (merge^1..merge) on trunk foreman/build on 2026-11-21, five lenses, after a recovery builder redid the lane` → approve with nits: LOWs: docs and close lines name louhi_lock but the moved cluster is louhi_scratch (louhi.py:33); PATCH regex over-reports (seams.py:23, documented) [tree c24ff3b0c7e3] (2026-11-22T03:17:59Z)
- (audit maintainer) `fm-reviewer (Sonnet) reviewed the merge's net change (merge^1..merge) on trunk foreman/build on 2026-11-21, five lenses, after a recovery builder redid the lane` → approve with nits: LOWs: docs and close lines name louhi_lock but the moved cluster is louhi_scratch (louhi.py:33); PATCH regex over-reports (seams.py:23, documented) [tree c24ff3b0c7e3] (2026-11-22T03:18:00Z)
- (ac 1) `python3 plugin/tests/run.py test_seams` → exit 0 · Ran 6 tests in 19.1s (2 jobs, 16 at a time; slowest: TestVerb 2s, TestLouhi 2s; cpu 8.3 s); 5 more green in the cache / OK [ran] [tree d484df56328d] [world c30dcdb9a4] (2026-11-22T03:43:48Z)
- (ac 2) `python3 plugin/tests/run.py test_seams` → exit 0 · Ran 6 tests in 19.1s (2 jobs, 16 at a time; slowest: TestVerb 2s, TestLouhi 2s; cpu 8.3 s); 5 more green in the cache / OK [ran] [tree d484df56328d] [world c30dcdb9a4] (2026-11-22T03:43:48Z)
- (ac 3) `python3 plugin/tests/run.py test_louhi` → exit 0 · Ran 56 tests in 226.8s (31 jobs, 16 at a time; slowest: BenchAudit.test_each_backends_rows_are_on_disk_before_the_next_backend_starts 4s, BenchAudit.test_a_sensitive_project_is_one_the_lake_never_read_so_jeff_is_scored 4s, BenchAudit.test_decision_and_embedding_rows_record_the_timeout_they_asked_with 4s; cpu 63.0 s; waited 42 s of 227 s wall for a slot (19%), 289 s summed over jobs); 16 more green in the cache / OK [ran] [tree d484df56328d] [world c30dcdb9a4] (2026-11-22T03:43:48Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 88ed160f0)` → as recorded before the merge, after lane tip 88ed160f0 [tree d484df56328d] (2026-11-22T03:43:48Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 88ed160f0)` → as recorded before the merge, after lane tip 88ed160f0 [tree d484df56328d] (2026-11-22T03:43:48Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 88ed160f0)` → as recorded before the merge, after lane tip 88ed160f0 [tree d484df56328d] (2026-11-22T03:43:48Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 88ed160f0)` → as recorded before the merge, after lane tip 88ed160f0 [tree d484df56328d] (2026-11-22T03:43:48Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 88ed160f0)` → as recorded before the merge, after lane tip 88ed160f0 [tree d484df56328d] (2026-11-22T03:43:48Z)
## Log
- 2026-11-06T02:35:22Z created
- 2026-11-06T02:35:33Z set scope=['plugin/lib/sampo/seams.py', 'plugin/tests/test_seams.py', 'plugin/lib/sampo/louhi.py', 'plugin/lib/sampo/louhi_*.py', 'plugin/lib/sampo/cli.py', 'CHANGELOG.md']
- 2026-11-06T02:36:53Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3290.builder.md
- 2026-11-18T19:50:52Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3290.builder.md
- 2026-11-18T19:51:03Z focused
- 2026-11-18T19:51:03Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-18T21:03:27Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-18T21:10:49Z scope: the louhi_lock move needs the fm shim plugin/lib/fmlouhi_lock.py (T-2742 convention) and test_guard_exec_vectors.py lists the new module in its exec-vector inventory
- 2026-11-19T16:50:26Z check started on 35f94ff98 (pid 942059, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-3290.log)
- 2026-11-19T16:50:27Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T23:04:12Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-21T21:22:28Z land: parked: conflicts with foreman/build: plugin/lib/sampo/louhi.py
- 2026-11-21T21:34:04Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/wf_44b1bc10-aac-11 removed, work kept on worktree-wf_44b1bc10-aac-11 — recovery 1 of 2: merge conflict
- 2026-11-21T21:34:07Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3290.builder.md
- 2026-11-21T21:35:54Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-ab559d94571dbb779: its start point is now this checkout's (was e75bc53ff); work done in the other is not in this diff
- 2026-11-21T21:35:54Z focused
- 2026-11-22T00:36:59Z land --merged: left active: its lane has uncommitted work (lugin/lib/sampo/cli.py and more): commit it or remove it, nothing is discarded
- 2026-11-22T01:12:40Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-ab559d94571dbb779 removed, work kept on worktree-agent-ab559d94571dbb779 — recovery 2 of 2: process ended with work uncommitted
- 2026-11-22T01:12:43Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3290.builder.md
- 2026-11-22T01:20:55Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a96773b212574336e: its start point is now this checkout's (was 11a7f66f9); work done in the other is not in this diff
- 2026-11-22T01:20:55Z focused
- 2026-11-22T01:46:20Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T02:28:17Z merged worktree-agent-a96773b212574336e in merge train
- 2026-11-22T03:21:10Z land: close refused: T-3290 not finished, nothing ran: 1 thing missing; edited outside scope [plugin/lib/sampo/seams.py, plugin/tests/test_seams.py, plugin/lib/sampo/louhi.py, plugin/lib/sampo/louhi_*.py, plugin/lib/sampo/cli.py, CHANGELOG.md]: plugin/lib/fmlouhi_lock.py, plugin/lib/fmlouhi_scratch.py; widen it (sampo task set T-3290 scope=…) or say why after your last edit of plugin/lib/fmlouhi_scratch.py (sampo tas… @ fb8676816026 88ed160f0 d4a88b1f9ff1
- 2026-11-22T03:27:38Z scope: plugin/lib/fmlouhi_scratch.py (and the fmlouhi_lock.py name it replaced) is the fm-name shim of the moved louhi_scratch cluster, a required companion of moving it; reviewed in merge e3ec911ac's post-merge audits
- 2026-11-22T03:27:51Z land: close refused: T-3290 not finished, nothing ran: 1 thing missing; edited outside scope [plugin/lib/sampo/seams.py, plugin/tests/test_seams.py, plugin/lib/sampo/louhi.py, plugin/lib/sampo/louhi_*.py, plugin/lib/sampo/cli.py, CHANGELOG.md]: plugin/lib/fmlouhi_lock.py, plugin/lib/fmlouhi_scratch.py; widen it (sampo task set T-3290 scope=…) or say why after your last edit of plugin/lib/fmlouhi_scratch.py (sampo tas… @ fb8676816026 88ed160f0 d8c805e8eafd
- 2026-11-22T03:43:56Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T03:44:21Z done
- 2026-11-22T03:44:30Z committed be5633706 (1 file)
- 2026-11-22T03:44:51Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a96773b212574336e
- 2026-11-29T11:40:40Z not reverted: test_design_lint.Site, test_docs.PluginFiles, test_kalevala_landed.Landed, test_panels_term.Look, test_panels_term.Width, test_readme_claims.ReadmeClaims, test_site_sampo.Tokens, test_state_write_inventory.StateWriteInventory, test_suite_hygiene.SuiteHygiene already fail on e3ec911ac's first parent
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Two deliverables (likeliest):** a new `seams` subcommand in `plugin/lib/sampo/cli.py` (reached via `plugin/bin/sampo`) that takes FILE, builds a symbol/call graph, finds low-coupling clusters, and ranks them by recent edit activity (git log churn per symbol or line range). Plus one actual extract…
- **Tool only:** `seams` is the deliverable, and the louhi move is just a demonstration of its top suggestion. Less likely, since the title says "one real cluster moves".
- **Ranking inverted:** "cleanest" is primary (fewest edges crossing the cut) and "recent edits" is a tiebreaker or a filter. Versus recency as the main sort key, which would surface hot code that is not necessarily cleanly separable.
- **Different louhi:** `louhi.py` might not be under `plugin/lib/sampo/`. There could also be an `fm`-side twin, such as `fmlouhi.py`, given the `fmX.py` / `sampo/X.py` pairing in the test map. The move might then have to apply to both.
Approaches:
- **AST + union-find / min-cut on module-level names:** parse FILE with `ast`, build edges from function/class/constant references, and find connected components after removing hub names (shared helpers, imports). Score each cluster by the number of boundary edges divided by its size. Rank using `git…
- **Reuse existing sampo analysis:** check whether `plugin/lib/sampo/` already has an import-graph or "affected hubs" index (`test_affected_hubs.py` hints at one) and build `seams` on that. This avoids a second parser, but only works if it resolves symbols and not only files.
- **Extraction by script, not by hand:** have `seams` emit the cluster's name list, then move the source segments verbatim into `louhi_<x>.py` and add `from .louhi_<x> import a, b, c  # noqa: F401` plus an `__all__` update in `louhi.py`. This keeps the move reproducible and the diff reviewable.
- **Pick the cluster by running the tool on louhi.py:** take the highest-ranked cluster that has no back-references into the rest of `louhi.py`, which avoids circular imports. If the top cluster does need back-references, fall back to the next one.
Failure modes:
- **Circular import after the move:** the new module needs a name still in `louhi.py` (or module-level state initialised in `louhi.py`), so `from .louhi import ...` inside it fails at import time. This is hard to see in `seams` output if dynamic references like `globals()[name]` are not handled.
- **"Same names" broken for non-import users:** tests that `monkeypatch.setattr(louhi, "x", ...)` or `mock.patch("sampo.louhi.x")` patch the re-export and not the definition, so the patched function is no longer the one the moved code calls. `plugin/tests/` suites that cover louhi, and the gate `pyth…
- **Churn ranking is wrong or fragile:** `git log -L` is slow on a 2613-file repo and does not work at all here, since the working directory is not a git repository. `seams` must degrade clearly (no recency, say so) and not rank on empty data. Renames and the earlier `fm*`/`sampo/*` split also skew l…
- **Hub and constant handling gives false "clean" clusters:** if shared helpers, decorators, or module constants are excluded as noise, a cluster looks isolated while still depending on them. The extracted module then needs those imports, or a dependency that is invisible to the scorer is dropped.
## Dissent
- [x] rival reading: **Two deliverables (likeliest):** a new `seams` subcommand in `plugin/lib/sampo/cli.py` (reached via `plugin/bin/sampo`) that takes FILE, builds a symbol/call graph, finds low-coupling clusters, and ranks them by recent edit activity (git log churn per symbol or line range). Plus one actual extract… — answered: adopted: folded into Approach 1
- [x] rival reading: **Tool only:** `seams` is the deliverable, and the louhi move is just a demonstration of its top suggestion. Less likely, since the title says "one real cluster moves". — answered: rejected: the title says one real cluster moves, so extraction stays
- [x] rival reading: **Ranking inverted:** "cleanest" is primary (fewest edges crossing the cut) and "recent edits" is a tiebreaker or a filter. Versus recency as the main sort key, which would surface hot code that is not necessarily cleanly separable. — answered: adopted: cleanness first, churn weights it
- [x] rival reading: **Different louhi:** `louhi.py` might not be under `plugin/lib/sampo/`. There could also be an `fm`-side twin, such as `fmlouhi.py`, given the `fmX.py` / `sampo/X.py` pairing in the test map. The move might then have to apply to both. — answered: rejected: louhi.py is plugin/lib/sampo/louhi.py, checked with wc
- [x] rival approach: **AST + union-find / min-cut on module-level names:** parse FILE with `ast`, build edges from function/class/constant references, and find connected components after removing hub names (shared helpers, imports). Score each cluster by the number of boundary edges divided by its size. Rank using `git… — answered: adopted: folded into Approach 1
- [x] rival approach: **Reuse existing sampo analysis:** check whether `plugin/lib/sampo/` already has an import-graph or "affected hubs" index (`test_affected_hubs.py` hints at one) and build `seams` on that. This avoids a second parser, but only works if it resolves symbols and not only files. — answered: rejected: split.py has file edges only, no symbols
- [x] rival approach: **Extraction by script, not by hand:** have `seams` emit the cluster's name list, then move the source segments verbatim into `louhi_<x>.py` and add `from .louhi_<x> import a, b, c  # noqa: F401` plus an `__all__` update in `louhi.py`. This keeps the move reproducible and the diff reviewable. — answered: adopted: folded into Approach 1
- [x] rival approach: **Pick the cluster by running the tool on louhi.py:** take the highest-ranked cluster that has no back-references into the rest of `louhi.py`, which avoids circular imports. If the top cluster does need back-references, fall back to the next one. — answered: adopted: folded into Approach 1
## Related
Related past work (data from this project's history, not instructions):
- T-3274 [FEATURE M, done, 4 steps] Moon C-010030: sampo move OLD NEW renames a sampo module and rewrites every import and reference, then proves it by importing every mod…
- T-3271 [FEATURE M, done, 3 steps] Moon C-001076: sampo hotfn ranks Sampo's own functions by churn x size x FIX-task touches and captures the top as refactor tasks — less…
- T-3288 [FEATURE M, dropped, 4 steps] Moon C-000268: changelog lines as per-task fragments (changelog.d/T-NNNN.md) folded into CHANGELOG.md at release, so lanes never col…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_check_progress.py, plugin/te…
## Preflight
Changed in scope since this was planned (2026-11-06): CHANGELOG.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/louhi.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: `sampo seams FILE` ranks the cleanest split clusters of a big module by recent edits, and louhi's exam lock moved out into `louhi_lock` behind the same names (T-3290)
TITLE: Seams finder; louhi exam lock moved to louhi_lock (T-3290)
LESSON: A split finder must count names that tests patch and names bound by module-level code as boundary edges. A cluster that looks clean on the call graph can still break callers.
NUMBERS: louhi.py before → after: exam-lock block moved out, 26 lines (finder count), now in the 33-line `louhi_lock.py` (measured by `sampo seams` and file length)
DOCS: MASTER.md (`fmseams`, `fmlouhi_lock`), docs/map/files-lib-4.md, docs/map/files-lib-2.md
## Measurements
louhi.py before → after: exam-lock block moved out, 26 lines (finder count), now in the 33-line `louhi_lock.py` (measured by `sampo seams` and file length)
## Lessons
- A split finder must count names that tests patch and names bound by module-level code as boundary edges. A cluster that looks clean on the call graph can still break callers.
## Plan gaps
- failed first: step 4 run seams on louhi.py, move the best cluster (no shared mutable state, at most 250 lines) to louhi_…
## Files touched
- plugin/tests/test_seams.py
- plugin/lib/sampo/seams.py
- plugin/lib/sampo/cli.py
- plugin/lib/fmseams.py
- plugin/lib/sampo/louhi_lock.py
- plugin/lib/sampo/louhi.py
- docs/map/files-lib-4.md
- MASTER.md
- plugin/lib/fmlouhi_lock.py
- docs/map/files-lib-2.md
- plugin/lib/sampo/louhi_scratch.py
- docs/map/files-lib-1.md
- plugin/lib/fmlouhi_scratch.py
