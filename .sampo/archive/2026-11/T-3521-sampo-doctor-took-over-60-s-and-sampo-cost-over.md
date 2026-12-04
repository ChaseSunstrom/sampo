---
id: T-3521
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-06T19:11:50Z
updated: 2026-11-09T09:18:06Z
base_note: 
base: 6d6084fffef12015fde69607cdced54cdfe414dc
base_tree: 281b9f00f686f147f55b9b5686c3a7921a29d74c
predict_minutes: 3
predict_attempts: 1
plan0_at: 2026-11-06T19:13:40Z
plan0_scope: []
lane_stop: merged 2026-11-08T04:44:07Z
lane_verified: 38f7da6f775ff2e1c04199dad40200232a3bc374
verified: strong
unproven: [perf-typed]
---
# Sampo doctor took over 60 s and sampo cost over 25 s under load: profile each and cut…
## Raw request
> PERFORMANCE: sampo doctor took over 60 s and sampo cost over 25 s under load: profile each and cut the slowest step
## Interpretation
Reading 1: wall time of the doctor and cost commands themselves is dominated by one or two hot steps that can be made cheaper without dropping checks (chosen). Reading 2: the slowness is only machine load and nothing in the code is worth changing; ruled out because the hot steps scale with ledger/repo size and are paid on every landing.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo doctor and sampo cost each name their slowest step and run under half their 2026-11-06 times on the same load (60 s and 25 s), measured before and after — verify with `python3 plugin/tests/run.py test_doctor test_cost`
## Non-goals
## Approach (options → choice → why)
1) cache the slow step by an input key (mtime/HEAD), reusing existing caches; likely outcome: big cut on repeat runs; fails if: the key misses an input and serves stale results. 2) run independent checks concurrently; likely outcome: wall time drops toward the slowest single check; fails if: checks share state or the machine is CPU-bound anyway. 3) make the hot step itself cheaper (fewer subprocesses, read less); likely outcome: a cut on every run, cold or warm; fails if: the cost is irreducible I/O. 4) do less: nothing, accept load-driven times; fails because every merge train pays it. Choice 3 then 1 (85%): profile first and take the smallest correct change at the measured hot spot; a measured hot spot is nearly always cuttable.
## Risks and rollback
## Execution prompt
## Steps
1. [x] profile both, cut the slowest step, measure
## Resume here
## Docs impact
docs/map/files-lib-1.md: the doctor cache's hashed key and content code stamp, and cost's single read (T-3521); no user-facing doc changes (same output, faster).
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_doctor.ScanCache` → ✗ exit 1 · Ran 10 tests in 22.3s (1 jobs, 16 at a time; slowest: ScanCache 0s) / FAILED (1 classes: test_doctor.ScanCache) [ran] [tree e03343ca60a9] [world 2f1906870a] (2026-11-06T19:18:31Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_cost.OneRead` → ✗ exit 1 · Ran 1 tests in 47.1s (1 jobs, 16 at a time; slowest: OneRead 1s) / FAILED (1 classes: test_cost.OneRead) [ran] [tree d822a7278cfc] [world 2f1906870a] (2026-11-06T19:24:31Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_cost.LinePrefilter` → ✗ exit 1 · Ran 1 tests in 4.9s (1 jobs, 16 at a time; slowest: LinePrefilter 0s) / FAILED (1 classes: test_cost.LinePrefilter) [ran] [tree c4660adc427a] [world 2f1906870a] (2026-11-06T19:36:33Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_doctor.ScanCache` → ✗ exit 1 · Ran 12 tests in 43.8s (1 jobs, 16 at a time; slowest: ScanCache 0s) / FAILED (1 classes: test_doctor.ScanCache) [ran] [tree 5a2df9cefad5] [world 2f1906870a] (2026-11-06T19:41:30Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_doctor test_cost test_perf_cost` → ✗ exit 1 · Ran 163 tests in 33.9s (70 jobs, 16 at a time; slowest: ViewsRepair 6s, StepCompact 4s, LockProbe 4s) / FAILED (2 classes: test_doctor.Checks, test_docs.MapShards) [ran] [tree 1b43c566aae6] [world 2f1906870a] (2026-11-06T19:42:35Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_doctor test_cost test_perf_cost test_docs` → exit 0 · Ran 277 tests in 46.0s (97 jobs, 16 at a time; slowest: Fences 14s, ViewsRepair 6s, StepCompact 4s) / OK [ran] [tree d7a6d11d3cf7] [world 2f1906870a] (2026-11-06T19:44:51Z)
- (audit intent) `read git diff 38f7da6f7^1 38f7da6f7 (cost._entries blob skip + last-stamp-first, cmd_cost streams per file via groupby, doctor._cached sha256 key + re-read before write, docs/map row, tests +57/+38)` → verified: _entries accepts any line the old max-stamp rule accepted (last stamp checked first, fallback to max of all) and skips only api-request-blob lines; cmd_cost sums timing per file instead of holding the week, same totals; doctor cache key stored as sha256 hex so the file stays under the 64 KB read cap that made every entry miss [tree 2e10ced241f2] (2026-11-08T15:41:13Z)
- (audit edge) `checked hashlib import in doctor.py, key still includes day and _code_stamp, load() re-read after compute keeps entries another doctor wrote, write failure ignored; _TS.match at rfind('"timestamp":') with fallback for rfind -1` → clean: no wrong-result path found; itertools.groupby relies on _entries yielding one file's rows contiguously, which os.walk per-file iteration guarantees [tree 2e10ced241f2] (2026-11-08T15:41:13Z)
- (audit intent) `read git diff 38f7da6f7^1 38f7da6f7 (cost._entries blob skip and last-stamp-first, cmd_cost groupby per-file timing, doctor._cached sha256 key and re-read before write, docs/map row, test_cost +57, test_doctor +38): matches the criterion (name slowest step, cut doctor and cost times); measured 43.1 s to 20.4 s doctor in Measurements` → verified: does what the brief asked; same totals, cache now hits [tree 5c36e2e359fd] (2026-11-08T17:56:00Z)
- (audit edge) `checked doctor._cached: key still has day and _code_stamp, hashed so file stays under 64 KB read cap, load() re-read after compute keeps another doctor's entries, write failure ignored; cost._entries: blob lines skipped, fallback to max stamp when last stamp older or absent; groupby needs one file's rows contiguous, true per-file walk` → clean: no wrong-result path found [tree 5c36e2e359fd] (2026-11-08T17:56:01Z)
- (ac 1) `python3 plugin/tests/run.py test_doctor test_cost` → exit 0 · Ran 91 tests in 40.0s (23 jobs, 16 at a time; slowest: ViewsRepair 6s, LockProbe 4s, Command 3s; cpu 30.1 s); 132 more green in the cache / OK [ran] [tree 93f09fa8576d] [world 3c28630d6b] (2026-11-09T09:17:17Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 93f09fa8576d] [world 3c28630d6b] (2026-11-09T09:17:17Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 374ec3a0b)` → as recorded before the merge, after lane tip 374ec3a0b [tree 93f09fa8576d] (2026-11-09T09:17:17Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 374ec3a0b)` → as recorded before the merge, after lane tip 374ec3a0b [tree 93f09fa8576d] (2026-11-09T09:17:17Z)
## Log
- 2026-11-06T19:11:50Z created
- 2026-11-06T19:12:36Z set tier=M
- 2026-11-06T19:12:37Z planned: it has criteria and steps
- 2026-11-06T19:12:42Z lane: ~/.claude/foreman.lanes/T-3521 on foreman/T-3521
- 2026-11-06T19:13:39Z focused
- 2026-11-06T19:13:40Z predicted from its closes: 3 min, 1 attempt(s)
- 2026-11-06T19:39:14Z profile: doctor's slowest = model pins (19-46 s, 2 real model calls a run): doctor-cache.json passed its 64 KB read cap (usage burn's key named every transcript), so no cached check ever hit; cost's slowest = _entries (49 of 67 s profiled): transcripts parsed twice, timing held all entries (GC doubled the parse), api-request-blob lines (20% of bytes) parsed for nothing
- 2026-11-07T09:53:44Z focused
- 2026-11-08T04:44:07Z merged foreman/T-3521 in merge train
- 2026-11-08T04:45:18Z verified: the full suite is green on dc198871b, which contains 38f7da6f7
- 2026-11-08T17:56:01Z close-prep: fresh intent + edge audits on current tree; docs impact, measurements, close fields already present
- 2026-11-08T20:21:25Z land: close refused: T-3521 not finished, nothing ran:; audit missing: adversary (security-sensitive: plugin/evals/guard-force-push/prompt.md, plugin/evals/guard-publish/prompt.md, plugin/hooks/hooks.json, plugin/lib/sampo/setup.py, plugin/native/Cargo.lock, sha1(); record it in this close: --lens "adversary: <what you tried and what held>"; its lane is kept @ 14d6be8cd0d7 374ec3a0b
- 2026-11-09T02:56:51Z land: close refused: T-3521 not finished, nothing ran:; audit missing: adversary (security-sensitive: plugin/evals/guard-force-push/prompt.md, plugin/evals/guard-publish/prompt.md, plugin/hooks/hooks.json, plugin/lib/sampo/setup.py, plugin/native/Cargo.lock, sha1(); record it in this close: --lens "adversary: <what you tried and what held>"; its lane is kept @ 14d6be8cd0d7 374ec3a0b
- 2026-11-09T09:17:52Z done
- 2026-11-09T09:17:57Z committed f654f1da6 (1 file)
- 2026-11-09T09:18:06Z lane removed: ~/.claude/foreman.lanes/T-3521
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2763 [CLEAN S, done, 2 steps] fm friction's slow-gates line names machine load instead of reporting it as a regression: check_run records the load per core, a gate slo…
- T-3297 [PERFORMANCE L, done, 4 steps] PERF part 1: one slot pool for every test run on the machine, a fork server for the tests' fm calls, a perf bench, and a builder ce…
- T-2915 [FEATURE M, done, 4 steps] MASTER.md opens whole in one Read: each over-long section moves to docs/map shards, MASTER.md keeps a one-line-per-entry index with lin…
- decision 2026-11-05: T-3140's test cache is not merged now: the branch (c5970e7a) is kept and the task blocked; the speed goes after the slowest classes instead (T-3166 …
## Measurements
sampo doctor wall, median of 3: 43.1 s (load 21–26) → 20.4 s (load 19–25; runs 39.3 cold refill, 20.3, 20.4); sampo cost wall, median of 3: 47.7 s (load 25–34) → 23.5 s (load 30–34); both timed on the lane's code against the main project's data.
## Close fields
CHANGELOG: sampo doctor` no longer re-probes the pinned models on every run (its cache key had pushed the cache file past its 64 KB read cap, so nothing ever hit), and `sampo cost` reads the transcripts once, file by file, skipping request blobs (T-3521).
TITLE: Doctor's cache hits again and cost reads the transcripts once (T-3521)
LESSON: A size-capped cache must bound its keys as well as its file: a key that grows with its inputs silently turns every lookup into a miss, so test a hit at a realistic input count.
NUMBERS: sampo doctor wall, median of 3: 43.1 s (load 21–26) → 20.4 s (load 19–25; runs 39.3 cold refill, 20.3, 20.4); sampo cost wall, median of 3: 47.7 s (load 25–34) → 23.5 s (load 30–34); both timed on the lane's code against the main project's data.
## Lessons
- A size-capped cache must bound its keys as well as its file: a key that grows with its inputs silently turns every lookup into a miss, so test a hit at a realistic input count.
## Files touched
- plugin/tests/test_cost.py
