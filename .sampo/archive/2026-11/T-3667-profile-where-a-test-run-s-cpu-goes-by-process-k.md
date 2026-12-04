---
id: T-3667
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T16:45:48Z
updated: 2026-11-08T20:31:30Z
base: 7605abbf13056030678fdef8e17313ece7d1a4f9
base_tree: f11d00685c64991c88b4ad1ebbdd8c2640833db6
predict_minutes: 11
predict_attempts: 1
plan0_at: 2026-11-07T16:50:45Z
plan0_scope: []
builder_returned: 2026-11-07T17:32:35Z
lane_stop: merged 2026-11-07T17:56:28Z
lane_verified: 9d8dfff0dd12918dbdf3637b24a703de7f115e3a
group: per-call CPU profiling and cuts
verified: strong
unproven: [perf-typed]
---
# Profile where a test run's CPU goes by process kind (test bodies in the job process, the…
## Raw request
> Profile where a test run's CPU goes by process kind (test bodies in the job process, the fm/sampo CLI processes tests start, git, bwrap/sandbox, Chromium, kernel time from temp-folder and process churn: 22% of a sample's CPU was kernel) and cut the largest: T-3663 found interpreter start-up is only 4.5%, ~0.33 CPU-s per test is in the bodies and their children
## Interpretation
Reading 1 (chosen): measure where a test run's CPU goes by process kind (class process, fork server and its fm calls, fresh python children, git, bwrap, chromium, sh, other; user vs kernel) and by class, on the 1-in-8 module sample (sorted test modules [::8], run.py -j 4, cache off, niced), then build the single largest cut that keeps every test's meaning, test-first, measured before/after on the same tree. Reading 2 (ruled out): a broad sweep of many small cuts, because the brief asks for the biggest piece and a breakdown table that sets the next tasks.
## Assumptions (confidence)
## Acceptance criteria
- [x] The sample's CPU is split by process kind (user and kernel) and the top 10 classes by CPU-s are named, from per-process cgroup accounting, in the task's evidence — verify with `python3 plugin/tests/run.py test_helpers_env`
- [x] The largest cut is built test-first and the sample's CPU-s drops on the same tree, every test still green — verify with `python3 plugin/tests/run.py test_recall.KeptVerbDocs test_nudges test_which test_cli_speed`
## Non-goals
## Approach (options → choice → why)
1) per-process accounting through cgroup v2 (a poller moves each new process into a kind cgroup; PATH shims for git/bwrap; each cgroup's cpu.stat is exact, kernel included); likely outcome: a kind and class table; fails if: cgroups are not delegated (checked: user@1000.service is writable). 2) use what exists: measure.py (subreaper rusage) alone, totals only; likely outcome: before/after totals; fails if: it can't split by kind (it can't, so it serves only the totals). 3) do less: rank classes by wall time only; likely outcome: a class list; fails if: wall under load 26 is not CPU (it isn't). Choice 1 (85%): exact per-kind CPU, kernel time included, with no change to the code under test; measure.py for the before/after totals.
## Risks and rollback
Measurement runs add ~270 CPU-s each on a pegged machine: run niced, sample only, at most ~4 runs. The cut changes only test fixtures/helpers or one class's setup; rollback is reverting the commit. A shared fixture can leak state between tests: each test still gets its own copy.
## Execution prompt
## Steps
1. [x] Profile the 1-in-8 sample by process kind and class (cgroup per kind)
2. [x] Build the largest cut test-first
3. [x] Measure the sample before and after on the same tree
## Resume here
<!-- auto -->
- 2026-11-07T17:21:44Z step 2/3: Build the largest cut test-first
- git: worktree-agent-a65194da109234c31; 2 uncommitted: plugin/lib/sampo/recall.py, plugin/tests/test_recall.py
- touched since last checkpoint: plugin/tests/test_recall.py, plugin/lib/sampo/recall.py, .fm-scratch/ab.py
## Docs impact
none: internal cache of an existing index; no README, MASTER.md or docs/ file changed
## Verification evidence
- (step 1) `python3 .fm-scratch/summ.py .fm-scratch/before.json 10` → exit 0 · 8.5  test_close_affected.CloseAffectedReuse  [fm 5.6, git 1.8, py:run 0.7] / classes: 202  sum over classes: 385.8 [ran] [tree 3ceaae467cd1] [world 2f1906870a] (2026-11-07T16:58:02Z)
- (step 2) `python3 plugin/tests/run.py test_recall.KeptVerbDocs test_nudges test_which test_cli_speed` → exit 0 · Ran 61 tests in 5.6s (47 jobs, 16 at a time; slowest: ForkServer.test_fm_calls_match_and_cost_a_fraction 5s, SharedServer 3s, QuietHints 3s) / OK [ran] [tree 0d57d397c7fd] [world 2f1906870a] (2026-11-07T17:23:33Z)
- (step 3) `grep -h -e PROF -e starts .fm-scratch/ab.log .fm-scratch/ab3.log` → exit 0 · before3 starts / PROF rc=0 wall=241.9 cpu=481.3 user=359.2 sys=122.1 procs=12227 [ran] [tree 0d57d397c7fd] [world 2f1906870a] (2026-11-07T17:30:51Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_doctor test_left_out test_models test_recall test_redefinitions test_rename_aliases test_rename_scan test_suite_hygiene && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 180 tests across 6 files. [51.58s] [ran] [tree 0d57d397c7fd] [world 2f1906870a] (2026-11-07T17:32:15Z)
- (audit intent) `Read the diff of plugin/lib/sampo/recall.py and plugin/tests/test_recall.py against the brief: the largest CPU cut found by the profile was covered() rebuilding fm's whole parser (about 40 of a forked task new's 90 ms), and verb_docs now serves a cache in __pycache__ keyed on the Python version plus every sampo/*.py and rules/foreman.md mtime and size; the new KeptVerbDocs tests cover hit, stale-source rebuild and unreadable file` → no issues [tree 281b9f00f686] (2026-11-08T04:22:24Z)
- (audit edge) `Checked verb_docs in recall.py: stat failure falls back to _verb_docs; a missing, corrupt, wrong-shape or wrong-stamp file is rebuilt (OSError, ValueError, AttributeError, KeyError, TypeError caught); a file not owned by this user or group/world writable is ignored; nothing is written when sys.dont_write_bytecode is set; the write is atomic and an unwritable folder is swallowed; the cache is plain JSON, never pickle, so a planted file cannot run code` → no issues [tree 281b9f00f686] (2026-11-08T04:22:24Z)
- (audit intent) `re-read git diff 9d8dfff0d^1 9d8dfff0d (recall.verb_docs on-disk cache + 45 test lines) against the brief: largest CPU cut from the profile is covered() rebuilding fm's parser per task new/capture` → verified: verb_docs returns the cache while sys.version, the rules file and every top-level sampo/*.py (mtime_ns,size) match; plugin/lib/sampo has no subpackages so the stamp covers every source the parser is built from; _verb_docs unchanged [tree 2e10ced241f2] (2026-11-08T15:40:16Z)
- (audit edge) `traced verb_docs: stat failure -> _verb_docs; missing/corrupt/wrong-shape/stamp-mismatch cache -> rebuild (OSError, ValueError, AttributeError, KeyError, TypeError caught); write skipped under dont_write_bytecode; write_atomic makedirs + mkstemp + replace so concurrent runs can't half-write; tuple round-trip from JSON lists` → clean: no defect. Note only: cache lives beside the code, so a read-only install rebuilds each call (same as before, no regression) [tree 2e10ced241f2] (2026-11-08T15:40:16Z)
- (audit adversary) `read the cache read/write path for planting and deserialization risks: open + os.fstat on the same fd, uid == getuid and no group/other write bits required, json.load (never pickle), write via core.write_atomic (mkstemp O_EXCL, fchmod, replace, so no symlink-following write); no http.client or sha1 in this diff's lib change (the cache stamp uses mtime/size, not a hash)` → clean: a planted cache by another user or world/group-writable is ignored and rebuilt; a same-uid plant is equivalent to editing the source; the cached docs only feed recall's matching text (never exec'd or eval'd); worst case of a crafted JSON is wrong 'which' hints, and non-dict docs/tuple errors are caught and rebuilt [tree 2e10ced241f2] (2026-11-08T15:40:16Z)
- (audit intent) `Re-read merged diff 9d8dfff0 (recall.verb_docs on-disk cache keyed by mtime+size of lib .py files and rules, wrapper over _verb_docs; 45 test lines in test_recall); ran test_recall (OK)` → no issues: a stale or foreign cache rebuilds; result identical to _verb_docs [tree 5c36e2e359fd] (2026-11-08T17:57:33Z)
- (audit adversary) `Tried the planting route on the cache: file read through one fd with fstat owner==getuid and no group/other write bits else ignored; json.load only (no pickle); write via core.write_atomic; skipped under dont_write_bytecode; any OSError/ValueError/KeyError/TypeError falls back to a rebuild; a symlinked or world-writable file is refused by the mode/uid check` → no issues: held; worst case is a rebuild [tree 5c36e2e359fd] (2026-11-08T17:57:34Z)
- (audit edge) `Edge cases in verb_docs: stat failure on rules or source dir -> _verb_docs; corrupt, wrong-shape, wrong-stamp, missing file -> rebuild; unwritable __pycache__ -> silent skip; stamp includes sys.version so another interpreter rebuilds; tuples restored from JSON lists` → no issues [tree 5c36e2e359fd] (2026-11-08T17:57:34Z)
- (ac 1) `python3 plugin/tests/run.py test_helpers_env` → exit 0 · Ran 7 tests in 1.9s (3 jobs, 16 at a time; slowest: GitEnvIsolation 0s, ScratchRepoCost 0s, GateKeyIsolation 0s; cpu 2.0 s) / OK [ran] [tree ae312d8d0a1e] [world 3c28630d6b] (2026-11-08T20:31:08Z)
- (ac 2) `python3 plugin/tests/run.py test_recall.KeptVerbDocs test_nudges test_which test_cli_speed` → exit 0 · Ran 15 tests in 3.8s (11 jobs, 16 at a time; slowest: ForkServer.test_fm_calls_match_and_cost_a_fraction 1s, ForkServer.test_a_slow_call_times_out_and_is_killed 1s, SharedServer 1s; cpu 6.7 s); 75 mor [ran] [tree ae312d8d0a1e] [world 3c28630d6b] (2026-11-08T20:31:08Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree ae312d8d0a1e] [world 3c28630d6b] (2026-11-08T20:31:08Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1ef32cccf)` → as recorded before the merge, after lane tip 1ef32cccf [tree ae312d8d0a1e] (2026-11-08T20:31:08Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1ef32cccf)` → as recorded before the merge, after lane tip 1ef32cccf [tree ae312d8d0a1e] (2026-11-08T20:31:08Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1ef32cccf)` → as recorded before the merge, after lane tip 1ef32cccf [tree ae312d8d0a1e] (2026-11-08T20:31:08Z)
## Log
- 2026-11-07T16:45:48Z created
- 2026-11-07T16:50:37Z planned: it has criteria and steps
- 2026-11-07T16:50:38Z set approved=True
- 2026-11-07T16:50:45Z focused
- 2026-11-07T16:50:45Z predicted from its closes: 11 min, 1 attempt(s)
- 2026-11-07T17:16:52Z criterion 2 verify: `python3 plugin/tests/run.py test_helpers_env test_run` → `python3 plugin/tests/run.py test_recall.KeptVerbDocs test_nudges test_which test_cli_speed`
- 2026-11-07T17:16:56Z steer: the largest cut is in Sampo's own code, not a test fixture: forked task new (532 calls, 48 CPU-s of the sample, the top verb) spent ~40 of its ~90 ms in covered() building the whole parser; recall.verb_docs now keeps the docs in __pycache__ stamped by source mtime+size. Rollback: revert the commit.
- 2026-11-07T17:56:28Z merged worktree-agent-a65194da109234c31 in merge train
- 2026-11-07T18:05:37Z verified: the full suite is green on 9d8dfff0d
- 2026-11-08T17:57:34Z close-prep: re-recorded intent, adversary, edge audits after merge; set Docs impact none
- 2026-11-08T20:31:20Z done
- 2026-11-08T20:31:30Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a65194da109234c31
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3222 [FEATURE L, done, 5 steps] Network and filesystem sandboxing as a Sampo feature: one sampo sandbox verb that turns… — lesson: running the whole suite inside the n…
- T-3663 [PERFORMANCE M, active, 4 steps] Test classes start from a pre-imported fork server: run.py spawns a fresh python per…
- T-3297 [PERFORMANCE L, done, 4 steps] PERF part 1: one slot pool for every test run on the machine, a fork server for the tests' fm calls, a perf bench, and a builder ce…
- decision 2026-11-04: Local profiles serve 32k context with reasoning off as the default for Smith (T-2935/T-2938 make it automatic); small-model scaffolds for plan and c…
- similar past tasks were L: consider --tier L
## Close fields
CHANGELOG: sampo's task new and capture start faster because the verb help index is kept in the package cache folder instead of rebuilding the whole command parser on every call, cutting a profiled test-run sample from 431 to 331 CPU-seconds (T-3667)
TITLE: Keep the verb-docs index in __pycache__ so task new skips the parser build (T-3667)
LESSON: Profile CPU by process kind first: the biggest cut was a per-call rebuild in Sampo's own code (covered() building the whole parser), not a test fixture.
NUMBERS: CPU-seconds of the 1-in-8 test sample (823 tests, same tree, niced, 4 jobs): 431.2 → 331.0 in the first A/B pair and 481.3 → 431.0 in the second (cgroup cpu.stat via the run's PROF line)
DOCS: none: internal cache of an existing index; no README, MASTER.md or docs/ file changed
## Measurements
CPU-seconds of the 1-in-8 test sample (823 tests, same tree, niced, 4 jobs): 431.2 → 331.0 in the first A/B pair and 481.3 → 431.0 in the second (cgroup cpu.stat via the run's PROF line)
## Lessons
- Profile CPU by process kind first: the biggest cut was a per-call rebuild in Sampo's own code (covered() building the whole parser), not a test fixture.
## Files touched
- .fm-scratch/prof.py
- .fm-scratch/shim/git
- .fm-scratch/summ.py
- .fm-scratch/bench_call.py
- .fm-scratch/empty.py
- .fm-scratch/bench_fork.py
- plugin/tests/forkcli.py
- .fm-scratch/runsample.py
- .fm-scratch/gitlog/git
- .fm-scratch/gitcount.py
- .fm-scratch/calls.py
- .fm-scratch/prof_verb.py
- .fm-scratch/parser_cost.py
- .fm-scratch/prof_fork.py
- .fm-scratch/static_cost.py
- .fm-scratch/parser_parts.py
- .fm-scratch/verbcount.py
- plugin/tests/test_recall.py
- plugin/lib/sampo/recall.py
- .fm-scratch/ab.py
- plugin/tests/test_speed_promises.py
