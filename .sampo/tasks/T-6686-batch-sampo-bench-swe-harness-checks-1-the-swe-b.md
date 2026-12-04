---
id: T-6686
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/bench_swe.py, plugin/lib/sampo/bench.py, plugin/tests/test_bench_swe.py, plugin/tests/test_bench.py, plugin/lib/sampo/dockershim.py, plugin/lib/sampo/doctor.py, plugin/tests/test_doctor.py, plugin/tests/test_speed_promises.py, plugin/lib/sampo/smith.py, plugin/tests/test_smith_verify.py, plugin/lib/sampo/core.py, plugin/tests/test_core.py, plugin/lib/sampo/map.py, plugin/lib/sampo/cost.py, plugin/tests/test_cost.py]
depends_on: [T-6299]
source: discovered
created: 2026-11-26T01:50:25Z
updated: 2026-11-28T07:50:45Z
asked: derived
batch: [T-3775, T-3860, T-3861, T-3892, T-4101, T-4580, T-6341, T-6459]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_bench_swe.py -q, python3 -m pytest plugin/tests/test_bench.py -q]
base: 793e38abe5fb4866a0c95c52db3d8a1ad6bdb9f9
base_tree: 245edb8b9e0c7f249e8459811ebbb2182a7f3a15
predict_minutes: 33
predict_attempts: 1
plan0_at: 2026-11-28T06:27:31Z
plan0_scope: [plugin/lib/sampo/bench_swe.py, plugin/lib/sampo/bench.py, plugin/tests/test_bench_swe.py, plugin/tests/test_bench.py]
base_note: Calibration: this plan states Choice 60% where FIX M closes (374) held on the first finish 91% of the time: 31 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
builder_model: haiku
review_tree: 8d8bcaad0198
changes_asked: a98d9d3a9c6cffe7e
changes_asked_at: 2026-11-28T06:47:33Z
changes_asked_tree: 8d8bcaad0198
ptier: risky
ptier_why: sensitive: exec(, fetch(
verified: strong
unproven: [meaning]
builder_returned: 2026-11-28T06:56:29Z
returned_tip: 3f858c2d68897fb3c233b8bfa39e2407b5222728
lane_stop: merged 2026-11-28T07:50:43Z
---
# Batch: Sampo bench swe harness checks: (1) the…; SWE-bench django-16100: Smith's run los…; Sampo bench swe: a model's g…
## Raw request
> T-3775: FIX: sampo bench swe harness checks: (1) the django-16100 sampo-harness run ended with 'cannot import name VERSION from django' after the agent's edits; find whether Smith's write/edit tools can clobber a package file (an edit applied to the wrong file or a truncating write); (2) matplotlib P2P 736/764 identical under both harnesses: check the image's own baseline and exclude tests that fail before any edit; (3) a model's git add -A puts its scratch files in the patch: diff only tracked source changes
> T-3860: SWE-bench django-16100: Smith's run lost 'from django import VERSION' after the agent's edits; check whether Smith's write or edit tools can clobber a package file (T-3746 builder)
> T-3861: sampo bench swe: a model's git add -A puts its scratch files in the patch; grade only the tracked source diff (T-3746 builder)
> T-3892: fm doctor's git hygiene judges a staged file whole: any staged edit of hooks.py, core.py or the files map reads as 'secret-like content staged', because lines already in HEAD redact (a docstring naming a secret note); judge only the lines the staged diff adds
> T-4101: CI's test_speed_promises.Live hook bench went red on e72ecc727 (hook default p95 184 ms > 150 on the 3.14 runner, green on 3.12): one 5-run p95 decides it, the same noise T-4098 fixed in fm doctor; re-measure an over-budget fixture with more runs before failing, as doctor now does
> T-4580: FIX: Smith's check runs (verify, keep, the plan check's before run) let python write .pyc files into the worked tree's __pycache__; a source file rewritten with the same size in the same second is then served stale (seen in a test fixture, T-4571, 3 of 8 runs), and the cache folders are noise in the tree: run them with PYTHONDONTWRITEBYTECODE=1
> T-6341: Scope map reads on the hook path: core._map_links json.loads map.json with no size cap, and in_scope cannot tell a map from another HEAD after a branch switch (a stale map allows or refuses a test edit until the map is rebuilt)
> T-6459: cost.py splits commands on ; like concerns._renders did before T-5237 (cost.py:406, cost.py:3100): check whether a tail after ; can mask a failure there
> (a follow-up captured on T-5237)
## Interpretation
Reading 1: do T-3775, T-3860, T-3861, T-3892, T-4101, T-4580, T-6341, T-6459 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6686. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3775: Sampo bench swe harness checks: (1) the django-16100 sampo-harness run ended with… works — verify with `python3 plugin/tests/run.py test_bench_swe -k DjangoClobber`
- [x] T-3860: SWE-bench django-16100: Smith's run lost 'from django import VERSION' after the agent's… works — verify with `python3 plugin/tests/run.py test_bench_swe -k VersionImport`
- [x] T-3861: Sampo bench swe: a model's git add -A puts its scratch files in the patch; grade only… works — verify with `python3 plugin/tests/run.py test_bench_swe -k TrackedDiffOnly`
- [x] T-3892: fm doctor's git hygiene judges a staged file whole: any staged edit of hooks.py, core.py… works — verify with `python3 plugin/tests/run.py test_doctor -k StagedHunkHygiene`
- [x] T-4101: CI's test_speed_promises.Live hook bench went red on e72ecc727 (hook default p95 184 ms… works — verify with `python3 plugin/tests/run.py test_speed_promises -k LiveRetryMoreRuns`
- [x] T-4580: FIX: Smith's check runs (verify, keep, the plan check's before run) let python write… works — verify with `python3 plugin/tests/run.py test_smith -k NoPycWrites`
- [x] T-6341: an oversized map.json yields no links (scope globs decide), and a map stamped with another HEAD is not used for links — verify with `python3 plugin/tests/run.py test_core -k MapLinksBounded`
- [x] T-6459: cost.py splits commands on ; like concerns._renders did before T-5237 (cost.py:406,… works — verify with `python3 plugin/tests/run.py test_cost -k SemicolonTail`
## Non-goals
## Approach (options → choice → why)
1. One test-first pass over all eight members, then per-item fixes in one tree: fails if a fix for one member changes another member's test outcome, so the shared gate cannot tell which change broke; likely outcome: a red gate that needs bisecting across eight members. 2. use what exists: reuse plugin/tests/run.py with -k filters and each module's current test helpers, one new test per criterion, no new harness: fails if a member's bug is not reachable through the existing helpers, in which case add a minimal helper in that module only. 3. do less: close only T-6341 and T-6459 now (small, isolated) and leave the bench, doctor and smith items for a later batch: likely outcome: two batches instead of one, more review cost, lower risk. Choice 1 (60%): one batch with per-step -k runs, because the brief asks for one gate and one review, and per-step -k runs localize any failure to its member, so the shared gate costs little extra.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, plugin/lib/sampo/benchtb.py, plugin/lib/sampo/models.py, README.md, docs/map/ops-2.md.
## Execution prompt
## Steps
1. [x] T-3775: Sampo bench swe harness checks: (1) the django-16100 sampo-harness run ended with…
2. [x] T-3860: SWE-bench django-16100: Smith's run lost 'from django import VERSION' after the agent's…
3. [x] T-3861: Sampo bench swe: a model's git add -A puts its scratch files in the patch; grade only…
4. [x] T-3892: fm doctor's git hygiene judges a staged file whole: any staged edit of hooks.py, core.py…
5. [x] T-4101: CI's test_speed_promises.Live hook bench went red on e72ecc727 (hook default p95 184 ms…
6. [x] T-4580: FIX: Smith's check runs (verify, keep, the plan check's before run) let python write…
7. [x] T-6341: test-first: MapLinksBounded red on trunk
8. [x] T-6341: size cap before json.load; compare the map's recorded HEAD with .git/HEAD read as a file (no git subprocess on the hook path)
9. [x] T-6459: cost.py splits commands on ; like concerns._renders did before T-5237 (cost.py:406,…
## Resume here
<!-- auto -->
- 2026-11-28T06:46:39Z steps 9/9 done
- git: foreman/T-6686; 13 uncommitted: plugin/lib/sampo/bench_swe.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/dockershim.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/map.py, plugin/lib/sampo/smith.py, plugin/tests/test_bench_swe.py, plugin/tests/test_core.py, plugin/tests/test_cost.py
## Docs impact
none: internal fixes, no user-facing docs changed
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_bench_swe -k DjangoClobber` → exit 0 · Ran 3 tests in 1.5s (1 jobs, 16 at a time; slowest: DjangoClobber 0s; cpu 1.3 s) / OK [ran] [tree 506e2ba69cf4] [world c30dcdb9a4] (2026-11-28T06:30:21Z)
- (step 2) `python3 plugin/tests/run.py test_bench_swe -k VersionImport` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: VersionImport 0s; cpu 1.2 s) / OK [ran] [tree 506e2ba69cf4] [world c30dcdb9a4] (2026-11-28T06:30:23Z)
- (step 3) `python3 plugin/tests/run.py test_bench_swe -k TrackedDiffOnly` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: TrackedDiffOnly 1s; cpu 1.8 s) / OK [ran] [tree 506e2ba69cf4] [world c30dcdb9a4] (2026-11-28T06:30:26Z)
- (step 4) `python3 plugin/tests/run.py test_doctor -k StagedHunkHygiene` → exit 0 · Ran 2 tests in 1.9s (1 jobs, 16 at a time; slowest: StagedHunkHygiene 0s; cpu 1.3 s) / OK [ran] [tree 743fe0964b6e] [world c30dcdb9a4] (2026-11-28T06:31:05Z)
- (step 5) `python3 plugin/tests/run.py test_speed_promises -k LiveRetryMoreRuns` → exit 0 · Ran 2 tests in 1.6s (1 jobs, 16 at a time; slowest: LiveRetryMoreRuns 0s; cpu 1.3 s) / OK [ran] [tree 757bfd62c2ce] [world c30dcdb9a4] (2026-11-28T06:31:41Z)
- (step 6) `python3 plugin/tests/run.py test_smith -k NoPycWrites` → exit 0 · Ran 1 tests in 2.6s (1 jobs, 16 at a time; slowest: NoPycWrites 2s; cpu 2.4 s) / OK [ran] [tree 3e0117a42934] [world c30dcdb9a4] (2026-11-28T06:33:17Z)
- (step 1) `python3 plugin/tests/run.py test_swe -k DjangoClobber` → ✗ exit 1 · run.py: no test matches test_swe with -k DjangoClobber [ran] [tree 3e0117a42934] [world c30dcdb9a4] (2026-11-28T06:33:19Z)
- (step 1) `python3 plugin/tests/run.py test_bench_swe -k DjangoClobber` → exit 0 · Ran 3 tests in 1.2s (1 jobs, 16 at a time; slowest: DjangoClobber 0s; cpu 1.0 s) / OK [ran] [tree 3e0117a42934] [world c30dcdb9a4] (2026-11-28T06:33:25Z)
- (step 2) `python3 plugin/tests/run.py test_bench_swe -k VersionImport` → exit 0 · Ran 1 tests in 1.1s (1 jobs, 16 at a time; slowest: VersionImport 0s; cpu 0.9 s) / OK [ran] [tree 3e0117a42934] [world c30dcdb9a4] (2026-11-28T06:33:28Z)
- (step 3) `python3 plugin/tests/run.py test_bench_swe -k TrackedDiffOnly` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: TrackedDiffOnly 1s; cpu 1.4 s) / OK [ran] [tree 3e0117a42934] [world c30dcdb9a4] (2026-11-28T06:33:32Z)
- (step 4) `python3 plugin/tests/run.py test_doctor -k StagedHunkHygiene` → exit 0 · Ran 2 tests in 1.0s (1 jobs, 16 at a time; slowest: StagedHunkHygiene 0s; cpu 0.9 s) / OK [ran] [tree 3e0117a42934] [world c30dcdb9a4] (2026-11-28T06:33:35Z)
- (step 5) `python3 plugin/tests/run.py test_speed_promises -k LiveRetryMoreRuns` → exit 0 · Ran 2 tests in 1.0s (1 jobs, 16 at a time; slowest: LiveRetryMoreRuns 0s; cpu 0.8 s) / OK [ran] [tree 3e0117a42934] [world c30dcdb9a4] (2026-11-28T06:33:38Z)
- (step 7) `cd plugin/tests && python3 -m unittest test_core.MapLinksBounded test_core.ScopeCoversOwnTests` → exit 0 · Ran 16 tests in 0.667s / OK [ran] [tree 8d8bcaad0198] [world c30dcdb9a4] (2026-11-28T06:40:10Z)
- (step 8) `cd plugin/tests && python3 -m unittest test_core.MapLinksBounded test_core.ScopeCoversOwnTests` → exit 0 · Ran 16 tests in 0.683s / OK [ran] [tree 8d8bcaad0198] [world c30dcdb9a4] (2026-11-28T06:40:12Z)
- (step 9) `python3 plugin/tests/run.py test_cost -k SemicolonTail` → exit 0 · Ran 2 tests in 1.5s (1 jobs, 16 at a time; slowest: SemicolonTail 0s; cpu 1.3 s) / OK [ran] [tree 8d8bcaad0198] [world c30dcdb9a4] (2026-11-28T06:40:14Z)
- (step 1) `cd plugin/tests && python3 -m unittest test_bench_swe.DjangoClobber` → exit 0 · Ran 4 tests in 0.450s / OK [ran] [tree e2176d7eb329] [world c30dcdb9a4] (2026-11-28T06:50:59Z)
- (audit intent) `the reviewer's report` → clean [tree e2176d7eb329] (2026-11-28T06:53:00Z)
- (audit adversary) `the reviewer's report` → clean [tree e2176d7eb329] (2026-11-28T06:53:00Z)
- (audit edge) `the reviewer's report` → clean [tree e2176d7eb329] (2026-11-28T06:53:01Z)
- (audit operator) `the reviewer's report` → clean [tree e2176d7eb329] (2026-11-28T06:53:01Z)
- (audit maintainer) `the reviewer's report` → clean [tree e2176d7eb329] (2026-11-28T06:53:01Z)
- (audit intent) `reviewer pass on the batch diff` → changes needed: T-3775 item 2 not in the batch, split to T-7604; git add -u drops new source files, trade-off decided, follow-up T-7605 [tree e2176d7eb329] (2026-11-28T06:53:13Z)
- (audit adversary) `reviewer pass; security-review sinks checked` → one HIGH fixed: dockershim _sh wrote container stderr into edited files (test DjangoClobber stderr case, red then green); one MEDIUM follow-up T-7602 (map freshness uses the map's root HEAD) [tree e2176d7eb329] (2026-11-28T06:53:14Z)
- (audit edge) `reviewer pass` → LOW follow-up T-7603: _sh has no in-container timeout [tree e2176d7eb329] (2026-11-28T06:53:14Z)
- (audit maintainer) `reviewer pass` → LOW fixed: map.py gates spacing [tree e2176d7eb329] (2026-11-28T06:53:15Z)
- `cd plugin/tests && python3 -m unittest test_bench_swe.DjangoClobber` → ✗ exit 1 · Ran 4 tests in 0.460s / FAILED (failures=3) (start tree + this task's tests) [ran] [tree e2176d7eb329] [world c30dcdb9a4] (2026-11-28T06:53:37Z)
- `cd plugin/tests && python3 -m unittest test_bench_swe.DjangoClobber` → exit 0 · Ran 4 tests in 0.440s / OK [ran] [tree e2176d7eb329] [world c30dcdb9a4] (2026-11-28T06:53:37Z)
- (ac 1) `python3 plugin/tests/run.py test_swe -k DjangoClobber` → ✗ exit 1 · run.py: no test matches test_swe with -k DjangoClobber [ran] [tree e2176d7eb329] [world c30dcdb9a4] (2026-11-28T06:54:05Z)
- (ac 2) `python3 plugin/tests/run.py test_swe -k VersionImport` → ✗ exit 1 · run.py: no test matches test_swe with -k VersionImport [ran] [tree e2176d7eb329] [world c30dcdb9a4] (2026-11-28T06:54:05Z)
- (ac 3) `python3 plugin/tests/run.py test_swe -k TrackedDiffOnly` → ✗ exit 1 · run.py: no test matches test_swe with -k TrackedDiffOnly [ran] [tree e2176d7eb329] [world c30dcdb9a4] (2026-11-28T06:54:05Z)
- (ac 4) `python3 plugin/tests/run.py test_doctor -k StagedHunkHygiene` → exit 0 · Ran 2 tests in 1.5s (1 jobs, 16 at a time; slowest: StagedHunkHygiene 0s; cpu 1.3 s) / OK [ran] [tree e2176d7eb329] [world c30dcdb9a4] (2026-11-28T06:54:05Z)
- (ac 5) `python3 plugin/tests/run.py test_speed_promises -k LiveRetryMoreRuns` → exit 0 · Ran 2 tests in 1.5s (1 jobs, 16 at a time; slowest: LiveRetryMoreRuns 0s; cpu 1.3 s) / OK [ran] [tree e2176d7eb329] [world c30dcdb9a4] (2026-11-28T06:54:05Z)
- (ac 6) `python3 plugin/tests/run.py test_smith -k NoPycWrites` → exit 0 · Ran 1 tests in 4.2s (1 jobs, 16 at a time; slowest: NoPycWrites 3s; cpu 3.6 s) / OK [ran] [tree e2176d7eb329] [world c30dcdb9a4] (2026-11-28T06:54:05Z)
- (ac 7) `python3 plugin/tests/run.py test_core -k MapLinksBounded` → exit 0 · Ran 2 tests in 1.5s (1 jobs, 16 at a time; slowest: MapLinksBounded 0s; cpu 1.3 s) / OK [ran] [tree e2176d7eb329] [world c30dcdb9a4] (2026-11-28T06:54:05Z)
- (ac 8) `python3 plugin/tests/run.py test_cost -k SemicolonTail` → exit 0 · Ran 2 tests in 1.6s (1 jobs, 16 at a time; slowest: SemicolonTail 0s; cpu 1.3 s) / OK [ran] [tree e2176d7eb329] [world c30dcdb9a4] (2026-11-28T06:54:05Z)
- (ac 1) `python3 plugin/tests/run.py test_bench_swe -k DjangoClobber` → exit 0 · Ran 4 tests in 2.4s (1 jobs, 16 at a time; slowest: DjangoClobber 1s; cpu 1.8 s) / OK [ran] [tree e2176d7eb329] [world c30dcdb9a4] (2026-11-28T06:54:35Z)
- (ac 2) `python3 plugin/tests/run.py test_bench_swe -k VersionImport` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: VersionImport 0s; cpu 1.4 s) / OK [ran] [tree e2176d7eb329] [world c30dcdb9a4] (2026-11-28T06:54:40Z)
- (ac 3) `python3 plugin/tests/run.py test_bench_swe -k TrackedDiffOnly` → exit 0 · Ran 1 tests in 3.0s (1 jobs, 16 at a time; slowest: TrackedDiffOnly 1s; cpu 2.1 s) / OK [ran] [tree e2176d7eb329] [world c30dcdb9a4] (2026-11-28T06:54:44Z)
- (ac 1) `python3 plugin/tests/run.py test_bench_swe -k DjangoClobber` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T06:54:35Z [ran] [tree e2176d7eb329] [world c30dcdb9a4] (2026-11-28T06:54:52Z)
- (ac 2) `python3 plugin/tests/run.py test_bench_swe -k VersionImport` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T06:54:40Z [ran] [tree e2176d7eb329] [world c30dcdb9a4] (2026-11-28T06:54:52Z)
- (ac 3) `python3 plugin/tests/run.py test_bench_swe -k TrackedDiffOnly` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T06:54:44Z [ran] [tree e2176d7eb329] [world c30dcdb9a4] (2026-11-28T06:54:52Z)
- (audit intent) `one sampo:fm-reviewer pass over the batch diff; dockershim stderr fix test-first (red then green, proved on the start tree); module runs: test_bench_swe 18 OK, test_bench 54 OK, test_doctor 142 OK, test_cost 137 OK, test_smith_verify 30 OK; test_core 205 with 1 failure and test_speed_promises 26 with 2 failures, all three also failing at HEAD` → T-3775 item 2 split to T-7604; git add -u trade-off decided, follow-up T-7605 [tree e2176d7eb329] (2026-11-28T06:54:52Z)
- (audit adversary) `one sampo:fm-reviewer pass over the batch diff; dockershim stderr fix test-first (red then green, proved on the start tree); module runs: test_bench_swe 18 OK, test_bench 54 OK, test_doctor 142 OK, test_cost 137 OK, test_smith_verify 30 OK; test_core 205 with 1 failure and test_speed_promises 26 with 2 failures, all three also failing at HEAD` → one HIGH fixed (dockershim stderr written back into edited files), one MEDIUM follow-up T-7602 [tree e2176d7eb329] (2026-11-28T06:54:52Z)
- (audit edge) `one sampo:fm-reviewer pass over the batch diff; dockershim stderr fix test-first (red then green, proved on the start tree); module runs: test_bench_swe 18 OK, test_bench 54 OK, test_doctor 142 OK, test_cost 137 OK, test_smith_verify 30 OK; test_core 205 with 1 failure and test_speed_promises 26 with 2 failures, all three also failing at HEAD` → LOW follow-up T-7603 (no in-container timeout) [tree e2176d7eb329] (2026-11-28T06:54:52Z)
- (audit operator) `one sampo:fm-reviewer pass over the batch diff; dockershim stderr fix test-first (red then green, proved on the start tree); module runs: test_bench_swe 18 OK, test_bench 54 OK, test_doctor 142 OK, test_cost 137 OK, test_smith_verify 30 OK; test_core 205 with 1 failure and test_speed_promises 26 with 2 failures, all three also failing at HEAD` → clean [tree e2176d7eb329] (2026-11-28T06:54:52Z)
- (audit maintainer) `one sampo:fm-reviewer pass over the batch diff; dockershim stderr fix test-first (red then green, proved on the start tree); module runs: test_bench_swe 18 OK, test_bench 54 OK, test_doctor 142 OK, test_cost 137 OK, test_smith_verify 30 OK; test_core 205 with 1 failure and test_speed_promises 26 with 2 failures, all three also failing at HEAD` → map.py spacing fixed [tree e2176d7eb329] (2026-11-28T06:54:52Z)
- (ac 1) `python3 plugin/tests/run.py test_bench_swe -k DjangoClobber` → exit 0 · Ran 4 tests in 2.4s (1 jobs, 16 at a time; slowest: DjangoClobber 1s; cpu 1.8 s) / OK [ran] [tree e2176d7eb3291f42510aa5a2b4675f121f5cce47] [world c30dcdb9a4] (2026-11-28T06:56:56Z)
- (ac 2) `python3 plugin/tests/run.py test_bench_swe -k VersionImport` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: VersionImport 0s; cpu 1.5 s) / OK [ran] [tree e2176d7eb3291f42510aa5a2b4675f121f5cce47] [world c30dcdb9a4] (2026-11-28T06:56:56Z)
- (ac 3) `python3 plugin/tests/run.py test_bench_swe -k TrackedDiffOnly` → exit 0 · Ran 1 tests in 2.7s (1 jobs, 16 at a time; slowest: TrackedDiffOnly 1s; cpu 2.1 s) / OK [ran] [tree e2176d7eb3291f42510aa5a2b4675f121f5cce47] [world c30dcdb9a4] (2026-11-28T06:56:56Z)
- (ac 4) `python3 plugin/tests/run.py test_doctor -k StagedHunkHygiene` → exit 0 · Ran 2 tests in 1.7s (1 jobs, 16 at a time; slowest: StagedHunkHygiene 0s; cpu 1.3 s) / OK [ran] [tree e2176d7eb3291f42510aa5a2b4675f121f5cce47] [world c30dcdb9a4] (2026-11-28T06:56:56Z)
- (ac 5) `python3 plugin/tests/run.py test_speed_promises -k LiveRetryMoreRuns` → exit 0 · Ran 2 tests in 1.7s (1 jobs, 16 at a time; slowest: LiveRetryMoreRuns 0s; cpu 1.3 s) / OK [ran] [tree e2176d7eb3291f42510aa5a2b4675f121f5cce47] [world c30dcdb9a4] (2026-11-28T06:56:56Z)
- (ac 6) `python3 plugin/tests/run.py test_smith -k NoPycWrites` → exit 0 · Ran 1 tests in 4.8s (1 jobs, 16 at a time; slowest: NoPycWrites 3s; cpu 3.7 s) / OK [ran] [tree e2176d7eb3291f42510aa5a2b4675f121f5cce47] [world c30dcdb9a4] (2026-11-28T06:56:56Z)
- (ac 7) `python3 plugin/tests/run.py test_core -k MapLinksBounded` → exit 0 · Ran 2 tests in 1.7s (1 jobs, 16 at a time; slowest: MapLinksBounded 0s; cpu 1.3 s) / OK [ran] [tree e2176d7eb3291f42510aa5a2b4675f121f5cce47] [world c30dcdb9a4] (2026-11-28T06:56:56Z)
- (ac 8) `python3 plugin/tests/run.py test_cost -k SemicolonTail` → exit 0 · Ran 2 tests in 1.7s (1 jobs, 16 at a time; slowest: SemicolonTail 0s; cpu 1.3 s) / OK [ran] [tree e2176d7eb3291f42510aa5a2b4675f121f5cce47] [world c30dcdb9a4] (2026-11-28T06:56:56Z)
## Log
- 2026-11-26T01:50:25Z created
- 2026-11-27T14:07:13Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T14:07:28Z planning pass: scope plugin/lib/sampo/bench_swe.py, plugin/lib/sampo/bench.py, plugin/tests/test_bench_swe.py, plugin/tests/test_bench.py
- 2026-11-28T06:27:28Z lane: ~/.claude/foreman.lanes/T-6686 on foreman/T-6686
- 2026-11-28T06:27:31Z focused
- 2026-11-28T06:27:31Z predicted from its closes: 33 min, 1 attempt(s)
- 2026-11-28T06:27:41Z focused
- 2026-11-28T06:31:08Z set scope=['plugin/lib/sampo/bench_swe.py', 'plugin/lib/sampo/bench.py', 'plugin/tests/test_bench_swe.py', 'plugin/tests/test_bench.py', 'plugin/lib/sampo/dockershim.py', 'plugin/lib/sampo/doctor.py', 'plugin/tests/test_doctor.py']
- 2026-11-28T06:31:11Z scope widened to dockershim.py, doctor.py, test_doctor.py: each is a member's own bug site (T-3775/T-3860, T-3892)
- 2026-11-28T06:31:44Z set scope=['plugin/lib/sampo/bench_swe.py', 'plugin/lib/sampo/bench.py', 'plugin/tests/test_bench_swe.py', 'plugin/tests/test_bench.py', 'plugin/lib/sampo/dockershim.py', 'plugin/lib/sampo/doctor.py', 'plugin/tests/test_doctor.py', 'plugin/tests/test_speed_promises.py', 'plugin/lib/sampo/smith.py', 'plugin/tests/test_smith_verify.py']
- 2026-11-28T06:34:57Z set scope=['plugin/lib/sampo/bench_swe.py', 'plugin/lib/sampo/bench.py', 'plugin/tests/test_bench_swe.py', 'plugin/tests/test_bench.py', 'plugin/lib/sampo/dockershim.py', 'plugin/lib/sampo/doctor.py', 'plugin/tests/test_doctor.py', 'plugin/tests/test_speed_promises.py', 'plugin/lib/sampo/smith.py', 'plugin/tests/test_smith_verify.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_core.py', 'plugin/lib/sampo/map.py']
- 2026-11-28T06:34:57Z scope widened: core.py (T-6341 map cap + HEAD check), test_core.py (MapLinksBounded), map.py (map stores its root; VERSION 14 so existing maps are rebuilt), smith.py + test_smith_verify.py (T-4580 PYTHONDONTWRITEBYTECODE in Run.env, NoPycWrites)
- 2026-11-28T06:36:37Z set scope=['plugin/lib/sampo/bench_swe.py', 'plugin/lib/sampo/bench.py', 'plugin/tests/test_bench_swe.py', 'plugin/tests/test_bench.py', 'plugin/lib/sampo/dockershim.py', 'plugin/lib/sampo/doctor.py', 'plugin/tests/test_doctor.py', 'plugin/tests/test_speed_promises.py', 'plugin/lib/sampo/smith.py', 'plugin/tests/test_smith_verify.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_core.py', 'plugin/lib/sampo/map.py', 'plugin/lib/sampo/cost.py', 'plugin/tests/test_cost.py']
- 2026-11-28T06:36:38Z scope widened: cost.py + test_cost.py (T-6459: _bash_kind's ';' split now keeps a test run after a leading echo; SemicolonTail)
- 2026-11-28T06:53:33Z follow-ups settled: f-10b57229 x
- 2026-11-28T06:53:34Z follow-ups settled: f-179dc570 x
- 2026-11-28T06:53:34Z follow-ups settled: f-9cd0c736 x
- 2026-11-28T06:55:26Z done
- 2026-11-28T06:55:43Z done
- 2026-11-28T06:56:29Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T07:50:43Z merged foreman/T-6686 in merge train
- 2026-11-28T07:50:45Z lane removed: ~/.claude/foreman.lanes/T-6686
## Follow-ups captured
- [x] FIX: bench swe: T-3775 item 2 (matplotlib P2P 736/764 identical under both harnesses): check the image's own baseline and exclude tests that fail before any edit; not in T-6686 (f-10b57229 folded)
- [x] FIX: bench swe: git add -u drops new untracked source files a model creates from the graded patch; stage new files under source paths, excluding scratch (T-3861 asked for tracked-only, T-6686 review) (f-179dc570 folded)
- [x] FIX: test_core.LazyPatterns and test_speed_promises.SharedRunner fail at HEAD too (lazy-pattern: core.py _NO_FINDING at module level; speed budgets 150 vs 450 ms under load 27): red on trunk, not from T-6686 (f-9cd0c736 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-6626 [FIX M, blocked, 8 steps] Batch: Guard over-refusal: a fed python heredo…; The edit guard reads a comparison insid…; FIX: the guard calls a read-… — lesson: a pro…
- T-6797 [CLEAN M, active, 2 steps] Batch: Wrapper sets outside the guard drift fr…; fastbuild.corpus and test_fast_equiv ke… — lesson: a flag after any wrapper hides the …
- T-6831 [PERFORMANCE M, blocked, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesso…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_bench.py, plugin/tests/test_bench_swe.py, plugin/tests/test_core.py, plugin/tests/test_rename_scan.py
## Why not caught
a test where the container shell writes to stderr on a successful read (added: DjangoClobber stderr case, red before the fix)
## Lessons
- a fake docker must keep container stderr apart from stdout as real docker does; merging them hid the stderr path
- a fake docker must keep container stderr apart from stdout as real docker does; merging them hid the stderr path
## Files touched
- plugin/tests/test_bench_swe.py
- plugin/lib/sampo/dockershim.py
- plugin/lib/sampo/bench_swe.py
- plugin/tests/test_doctor.py
- plugin/lib/sampo/doctor.py
- plugin/tests/test_speed_promises.py
- plugin/tests/test_smith_verify.py
- plugin/lib/sampo/smith.py
- plugin/tests/test_core.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/map.py
- plugin/tests/test_cost.py
- plugin/lib/sampo/cost.py
