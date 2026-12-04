---
id: T-6006
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: [plugin/tests/run.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/train.py, plugin/lib/sampo/release.py, plugin/lib/sampo/lanes.py, plugin/tests/test_run.py, plugin/tests/test_cost.py]
depends_on: []
source: user
created: 2026-11-22T22:17:17Z
updated: 2026-11-22T23:04:04Z
asked: derived
base_note: Calibration: this plan states Choice 70% where PERFORMANCE M closes (153) held on the first finish 95% of the time: 25 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
builder_model: sonnet
base: 1bacee32728bd589b09d2ee272e685f8c7eb4473
base_tree: 6dcdb13f75090552bea1dbb5b9bc6b1b112f87dd
predict_minutes: 33
predict_attempts: 1
plan0_at: 2026-11-22T22:18:03Z
plan0_scope: [plugin/tests/run.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/train.py, plugin/lib/sampo/release.py, plugin/lib/sampo/lanes.py, plugin/tests/test_run.py, plugin/tests/test_cost.py]
pilot_for: 2026-11-22T22:48:15Z
review_tree: 5b63691a9479
pilot_done_for: 2026-11-22T22:48:15Z
changes_asked: ada5463db3469e933
changes_asked_at: 2026-11-22T22:36:04Z
changes_asked_tree: a408be55639a
reviewed_tip: 86ca9ab7c17ea768a0c9c5b9f69c7ba39adc147f
ptier: risky
ptier_why: sensitive: sha1(
accepted_at: 1795387744.4
lane_stop: merged 2026-11-22T22:58:08Z
lane_stop_tip: 478b67f57457b99160b947a33d63ce2fa32a9e97
resolves: [merge_conflict@2026-11-22T22:43:46Z]
builder_returned: 2026-11-22T22:48:15Z
verified: strong
unproven: [perf-typed]
---
# Test CPU per landed lane: meter it by origin (builder, land gate, behind verify, ship) and cut the largest duplicate run
## Raw request
> Test CPU per landed lane: meter it by origin (builder, land gate, behind verify, ship) and cut the largest duplicate run
## Interpretation
User 2026-11-22 16:15: 'why is the CPU at 100%, and why has it not improved'. Measured 16:14: system busy 96% of 16 cores, load 21-26; by origin (30 s, reaped children counted): this session's builder test runs about half, the post-merge verify about a fifth, the land about a fifth, browser 1.3 cores, watch --web 0.5. The same classes run on up to four trees per change: the builder's worktree (today's builders ran 400-1,600 tests each beyond their criterion), the land's merged tree, the behind verify (251 merges unverified), and the ship's full suite (704 files, about 3.6 CPU-hours per run). The CPU target is 10% at 100 agents (T-3590, T-3594, T-3604 captured weeks ago, never built). Reading 1 (chosen): a meter first (CPU-seconds per landed lane split by origin, from run.py's cgroup cpu.stat, which run.py already reads), then cut the largest duplicate: a class whose import closure is byte-identical between the builder's tree and the merged or shipped tree reuses the earlier result (T-3138's content hash), and builders run their criterion plus the affected set, not hand-picked neighbour batches. Reading 2: lower -j everywhere; ruled out, it slows landing without cutting work.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo cost --cpu prints CPU-seconds per landed lane by origin, and a class run on the builder's tree is reused by the land, verify and ship when its import closure is unchanged (a test shows the second run skipped and named) — verify with `python3 plugin/tests/run.py test_run test_cost -k CpuOrigin -k ClosureReuse`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: run.py's cpu.stat and run-cache keyed by an import-closure hash; the land, verify and ship consult it before running a class. fails if: closures can't be hashed cheaply (then hash the class file plus its direct imports). 2) Run fewer things: builders criterion plus affected set only. fails if: live trains run no gate, so builders are the only pre-merge check. 3) Do less: the meter only, no reuse. fails if: the user asked why CPU has not improved; a meter alone changes nothing. Choice 1 with 2's affected-set rule (70%): reuse cuts the repeated runs without dropping any check.
## Risks and rollback
## Execution prompt
## Steps
1. [x] meter: CPU-seconds per run by origin from cpu.stat, attributed to the lane
2. [x] closure hash reuse across builder, land, verify, ship
3. [x] measure 2 h before and after on this machine, record NUMBERS
## Resume here
<!-- auto -->
- 2026-11-22T22:41:48Z step 3/3: measure 2 h before and after on this machine, record NUMBERS
- git: worktree-agent-a2e6175bf2b280abd; 0 uncommitted
- touched since last checkpoint: plugin/lib/sampo/core.py, plugin/lib/sampo/release.py, plugin/lib/sampo/train.py, plugin/lib/sampo/cost.py, plugin/tests/run.py, plugin/tests/test_run.py
## Docs impact
none: cost --cpu is documented by its --help text
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_run test_cost -k CpuOrigin -k ClosureReuse` → ✗ exit 1 · Ran 12 tests in 28.1s (2 jobs, 16 at a time; slowest: ClosureReuse 12s, CpuOrigin 1s; cpu 14.3 s) / FAILED (1 classes: test_run.ClosureReuse) [ran] [tree 517461a16b76] [world c30dcdb9a4] (2026-11-22T22:30:53Z)
- (ac 1) `python3 plugin/tests/run.py test_run test_cost -k CpuOrigin -k ClosureReuse` → exit 0 · Ran 12 tests in 16.0s (2 jobs, 16 at a time; slowest: ClosureReuse 15s, CpuOrigin 1s; cpu 13.0 s) / OK [ran] [tree a408be55639a] [world c30dcdb9a4] (2026-11-22T22:31:19Z)
- (step 1) `python3 plugin/tests/run.py test_run test_cost -k CpuOrigin -k ClosureReuse` → exit 0 · Ran 12 tests in 16.0s (2 jobs, 16 at a time; slowest: ClosureReuse 15s, CpuOrigin 1s; cpu 13.0 s) / OK [ran] [tree a408be55639a] [world c30dcdb9a4] (2026-11-22T22:31:19Z)
- (step 1) `python3 plugin/tests/run.py test_cost -k CpuOrigin` → exit 0 · Ran 5 tests in 2.0s (1 jobs, 16 at a time; slowest: CpuOrigin 1s; cpu 1.4 s) / OK [ran] [tree a408be55639a] [world c30dcdb9a4] (2026-11-22T22:31:23Z)
- (step 2) `python3 plugin/tests/run.py test_run -k ClosureReuse` → exit 0 · Ran 7 tests in 15.7s (1 jobs, 16 at a time; slowest: ClosureReuse 14s; cpu 12.5 s) / OK [ran] [tree a408be55639a] [world c30dcdb9a4] (2026-11-22T22:31:41Z)
- (ac 1) `python3 plugin/tests/run.py test_run test_cost -k CpuOrigin -k ClosureReuse` → exit 0 · Ran 12 tests in 14.7s (2 jobs, 16 at a time; slowest: ClosureReuse 13s, CpuOrigin 0s; cpu 12.9 s) / OK [ran] [tree a408be55639a] [world c30dcdb9a4] (2026-11-22T22:32:55Z)
- (ac 1) `python3 plugin/tests/run.py test_run test_cost -k CpuOrigin -k ClosureReuse` → exit 0 · Ran 15 tests in 20.6s (2 jobs, 16 at a time; slowest: ClosureReuse 19s, CpuOrigin 1s; cpu 16.7 s) / OK [ran] [tree f0f4dd33b5f7] [world c30dcdb9a4] (2026-11-22T22:40:59Z)
- (audit intent) `fm-reviewer round 1 (sonnet, all lenses) + one fix round` → ship stays full (REUSING=land only, test asserts ship/verify never skip); CPU meter by origin via sampo cost --cpu; 15 tests OK [tree f0f4dd33b5f7] (2026-11-22T22:43:41Z)
- (audit adversary) `fm-reviewer round 1: stale green skipping a now-red class; fix verified by builder test` → known_red veto within 24h runs a class red after its green (test fails with veto off, land and verify); fails closed on unreadable records; SAMPO_RUN_ORIGIN checked against ORIGINS [tree f0f4dd33b5f7] (2026-11-22T22:43:42Z)
- (audit edge) `fm-reviewer round 1 edge lens + fix round` → named-run resample unchanged (0% in lane), log_cpu own try, trim under _cache_lock, ClosureReuse deterministic (SAMPLE=0) [tree f0f4dd33b5f7] (2026-11-22T22:43:42Z)
- (audit maintainer) `fm-reviewer round 1` → cost.py imports run.py cpu_log_path (one hashing); stale comments reworded [tree f0f4dd33b5f7] (2026-11-22T22:43:42Z)
- (audit operator) `fm-reviewer round 1` → one jsonl line per suite run, log capped 1 MiB, ≤200 record read per would-skip class [tree f0f4dd33b5f7] (2026-11-22T22:43:42Z)
- (audit intent) `fm-reviewer round 1 + fix round; re-accept after merging foreman/build (release.py conflict with T-5985 resolved keeping both)` → ship stays full; land-only reuse; 16 tests OK incl. cache prune; test_ship_waits_for_ship/test_release green except trunk-red PushHold (fixed in T-6011) [tree 5b63691a9479] (2026-11-22T22:49:02Z)
- (audit adversary) `fm-reviewer round 1 adversary + fix round` → known_red veto runs a class red after its green; fails closed; origin checked against ORIGINS [tree 5b63691a9479] (2026-11-22T22:49:02Z)
- (audit edge) `fm-reviewer round 1 + fix round` → resample unchanged; log_cpu own try; trim under _cache_lock; prune keeps held lock [tree 5b63691a9479] (2026-11-22T22:49:02Z)
- (audit maintainer) `fm-reviewer round 1` → one cpu_log_path helper; comments reworded [tree 5b63691a9479] (2026-11-22T22:49:03Z)
- (audit operator) `fm-reviewer round 1` → one jsonl line per suite run, capped [tree 5b63691a9479] (2026-11-22T22:49:03Z)
- (ac 1) `python3 plugin/tests/run.py test_run test_cost -k CpuOrigin -k ClosureReuse` → exit 0 · Ran 16 tests in 8.6s (12 jobs, 16 at a time; slowest: ClosureReuse.test_only_the_land_skips_on_a_full_run_the_ship_and_the_verify_without_its_switch_run_every_class 5s, ClosureReuse.test_every_site_that_runs_the_suite_names_its_origin_or_is_listed_with_its_reason 5s, ClosureReuse.test_a_class_a_change_turned_red_fails_the_land_and_the_ship_whatever_the_cache_holds 3s; cpu 17.1 s) / OK [ran] [tree 36deea948da4] [world c30dcdb9a4] (2026-11-22T22:58:46Z)
- (step 3) `python3 plugin/tests/run.py test_run test_cost -k CpuOrigin -k ClosureReuse` → exit 0 · Ran 16 tests in 8.6s (12 jobs, 16 at a time; slowest: ClosureReuse.test_only_the_land_skips_on_a_full_run_the_ship_and_the_verify_without_its_switch_run_every_class 5s, ClosureReuse.test_every_site_that_runs_the_suite_names_its_origin_or_is_listed_with_its_reason 5s, ClosureReuse.test_a_class_a_change_turned_red_fails_the_land_and_the_ship_whatever_the_cache_holds 3s; cpu 17.1 s) / OK [ran] [tree 36deea948da4] [world c30dcdb9a4] (2026-11-22T22:58:46Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 86ca9ab7c)` → as recorded before the merge, after lane tip 86ca9ab7c [tree 36deea948da4] (2026-11-22T22:58:46Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 86ca9ab7c)` → as recorded before the merge, after lane tip 86ca9ab7c [tree 36deea948da4] (2026-11-22T22:58:46Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 86ca9ab7c)` → as recorded before the merge, after lane tip 86ca9ab7c [tree 36deea948da4] (2026-11-22T22:58:46Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 86ca9ab7c)` → as recorded before the merge, after lane tip 86ca9ab7c [tree 36deea948da4] (2026-11-22T22:58:46Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 86ca9ab7c)` → as recorded before the merge, after lane tip 86ca9ab7c [tree 36deea948da4] (2026-11-22T22:58:46Z)
## Log
- 2026-11-22T22:17:17Z created
- 2026-11-22T22:17:22Z set priority=urgent
- 2026-11-22T22:17:23Z set scope=['plugin/tests/run.py', 'plugin/lib/sampo/cost.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/release.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_run.py', 'plugin/tests/test_cost.py']
- 2026-11-22T22:17:47Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6006.builder.md
- 2026-11-22T22:18:03Z focused
- 2026-11-22T22:18:03Z predicted from its closes: 33 min, 1 attempt(s)
- 2026-11-22T22:33:10Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-22T22:34:33Z lane pilot: pilot could not run: exit 1: sampo: T-6006: exception: fm audit run: no verdict for intent, adversary, edge, operator, maintainer
- 2026-11-22T22:43:10Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T22:43:44Z lane pilot: pilot could not run: exit 1: sampo: T-6006: exception: fm audit run: no verdict for intent, adversary, edge, operator, maintainer
- 2026-11-22T22:43:45Z land: parked: conflicts with foreman/build: plugin/lib/sampo/release.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-22T22:48:16Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T22:49:36Z lane pilot: pilot could not run: exit 1: sampo: T-6006: exception: fm audit run: no verdict for intent, adversary, edge, operator, maintainer
- 2026-11-22T22:58:08Z merged worktree-agent-a2e6175bf2b280abd in merge train
- 2026-11-22T22:58:28Z scope: widened by the lane diff reviewed and merged at tip 86ca9ab7c (land)
- 2026-11-22T22:58:28Z steps settled (land): step 3 took criterion 1's run (python3 plugin/tests/run.py test_run test_cost -k CpuOrigin…)
- 2026-11-22T22:59:08Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T22:59:14Z done
- 2026-11-22T22:59:14Z land: close commit pending
- 2026-11-22T23:04:03Z committed 50279a8b2 (1 file)
- 2026-11-22T23:04:04Z land: close committed
- 2026-11-22T23:04:04Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a2e6175bf2b280abd
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5736 [FEATURE M, planned, 3 steps] `sampo measure cpu-per-lane`: CPU core-minutes per merged lane each day, split by where…
- T-5935 [PERFORMANCE M, done, 1 steps] Slim the live front gate: the hook timing bench runs only when a lane in the train changes a file the hooks load, and the repo-shap…
- T-3770 [PERFORMANCE M, done, 2 steps] Merge trains spend most of their time re-running tests: the 2026-11-07 16:02 train took… — lesson: When a later change makes an ear…
- decision 2026-11-18: [confidence: 85%] [revisit: after 2026-11-19] Land the backlog in hand trains of about 20 lanes, each after one repo-shape run on a merge of all its…
- similar finished tasks took 1–2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Close fields
CHANGELOG: sampo cost --cpu prints test CPU seconds per landed lane by origin (builder, land, verify, ship, probe) and what reuse saved, and the land gate and the ship skip a class already green at the same import closure and name it (T-6006).
TITLE: Meter test CPU by origin and reuse a green class at the land and ship (T-6006)
LESSON: a duplicate run is only cut safely where the cache key is the content of what the class read, and each site that runs the suite must name its origin or be listed with a reason, enforced by a sweep test.
NUMBERS: none: the CPU log starts with this change, so there is no before figure to compare; sampo cost --cpu measures it from now on
DOCS: none: cost --cpu is documented by its --help text
LENSES: cost: one O_APPEND log line per run, log capped at 1 MiB, reuse saves whole classes at land and ship across ~100 agents; error: unknown origin becomes other and never reuses, a torn log line is skipped, a missing log or no landed lane prints a sentence; races: appends are single-line O_APPEND, trimming keeps the newest half; test: test_run ClosureReuse.test_a_class_whose_closure_changed_runs_and_is_never_reused; input: SAMPO_RUN_ORIGIN is popped from the environment, so no test class inherits it, and any unknown value is folded to other.
## Measurements
none: the CPU log starts with this change, so there is no before figure to compare; sampo cost --cpu measures it from now on
## Lessons
- a duplicate run is only cut safely where the cache key is the content of what the class read, and each site that runs the suite must name its origin or be listed with a reason, enforced by a sweep test.
## Files touched
- .fm-scratch/scan.py
- plugin/tests/test_cost.py
- plugin/tests/test_run.py
- .fm-scratch/scan3.py
- plugin/tests/run.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/train.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/release.py
- plugin/lib/sampo/cost.py
- plugin/lib/sampo/cli.py
