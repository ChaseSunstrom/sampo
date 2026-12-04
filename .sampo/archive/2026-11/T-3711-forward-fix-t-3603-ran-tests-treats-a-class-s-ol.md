---
id: T-3711
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-07T19:48:22Z
updated: 2026-11-08T20:40:21Z
base: 1d69bffb5fdb740cd15adbf7dc8f1efc0840d400
base_tree: 41e38abc7b6d9aadb5bf73057640c77ff82e81db
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-07T19:48:36Z
plan0_scope: []
lane_stop: merged 2026-11-07T20:46:52Z
inferred_deps: [T-3603]
inferred_why: T-3603: named in its request
group: run cache and test-class coverage
lane_verified: e2e57833abc1dbc49156cd5c50dfde6447622196
verified: strong
---
# Forward fix T-3603: ran_tests treats a class's old-format run-cache record (from before function keys, every imported module read whole) as a fresh read set, so until a full re-record nearly every change selects all ~416 test modules (the 13:29 train's probe ran the whole suite for one lane, load 66); skip classes with no function-keyed record, as T-3603 'only adds' intends, so they add nothing until re-recorded
## Raw request
> Forward fix T-3603: ran_tests treats a class's old-format run-cache record (from before function keys, every imported module read whole) as a fresh read set, so until a full re-record nearly every change selects all ~416 test modules (the 13:29 train's probe ran the whole suite for one lane, load 66); skip classes with no function-keyed record, as T-3603 'only adds' intends, so they add nothing until re-recorded
## Interpretation
Reading 1 (chosen): ran_tests' fallback 'or recs' uses old-format records (every imported module read whole) when a class has no function-keyed record, which selects nearly every class for any change until a full re-record; skipping such classes restores the pre-T-3603 selection for them (the static map still applies). Reading 2 (ruled out): force a full re-record now: it costs a full uncached run under load 66 and the next format change repeats it.
## Assumptions (confidence)
## Acceptance criteria
- [x] a class whose only records are old-format adds nothing; a function-keyed one still selects by function — verify with `python3 plugin/tests/run.py test_affected_symbols`
## Non-goals
## Approach (options → choice → why)
1) skip classes with no function-keyed record; likely outcome: probes back to tens of modules; fails if: a class only old records cover was the one that catches a break (the static map and the full verify still catch it). 2) use what exists: wait for the post-merge verify's uncached run to re-record; fails if: every train until then runs the suite. 3) do less: revert T-3603; fails if: the T-3670-style miss returns. Choice 1 (85%)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test then the one-line skip
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_affected_symbols` → red as expected (exit 1) · Ran 26 tests in 27.2s (1 jobs, 16 at a time; slowest: AffectedSymbols 23s) / FAILED (1 classes: test_affected_symbols.AffectedSymbols) [ran] [tree 9b1caaa2e289] [world 2f1906870a] (2026-11-07T19:49:22Z)
- (step 1) `python3 plugin/tests/run.py test_affected_symbols test_affected_rules test_affected_hubs` → exit 0 · Ran 31 tests in 8.1s (28 jobs, 16 at a time; slowest: AffectedHubs 4s, AffectedSymbols.test_a_lazy_handler_change_selects_the_tests_calling_its_verb 1s, AffectedSymbols.test_a_file_few_tests_link_stay [ran] [tree c62615aea93f] [world 2f1906870a] (2026-11-07T19:49:36Z)
- (audit self) `wrote it in the main thread; the diff only narrows ran_tests to function-keyed records, and its test asserts an old record adds nothing` → no issues [tree 673f04ab6c3f] (2026-11-07T21:47:01Z)
- (audit intent) `wrote it in the main thread; the diff only narrows ran_tests to function-keyed records, and its test asserts an old record adds nothing` → no issues [tree 673f04ab6c3f] (2026-11-07T21:47:01Z)
- (audit adversary) `Read git diff M^1 M (map.ran_tests)` → clean: logic-only change to which classes a record selects; no exec/http/paths/secrets [tree 2e10ced241f2] (2026-11-08T15:37:59Z)
- `python3 plugin/tests/run.py test_affected_symbols` → ✗ exit 1 · Ran 26 tests in 20.0s (1 jobs, 16 at a time; slowest: AffectedSymbols 15s) / FAILED (1 classes: test_affected_symbols.AffectedSymbols) (start tree + this task's tests) [ran] [tree 5c36e2e359fd] [world 3c28630d6b] (2026-11-08T17:57:12Z)
- `python3 plugin/tests/run.py test_affected_symbols` → exit 0 · Ran 26 tests in 71.3s (1 jobs, 16 at a time; slowest: AffectedSymbols 16s; cpu 11.3 s) / OK [ran] [tree 5c36e2e359fd] [world 3c28630d6b] (2026-11-08T17:57:12Z)
- (audit self) `Read git diff of map.ran_tests and test_affected_symbols: old-format records are no longer a fallback; a class with no function-keyed record is skipped so the static map decides; flipped assertion pinned; prove red on start tree, green now` → no issues [tree 5c36e2e359fd] (2026-11-08T17:57:16Z)
- (audit adversary) `Searched the diff for exec, fetch, http, sha1, shell=True: the matches the gate flagged are in surrounding map.py, not in the 10 changed lines; the change only filters which cached records select a test class, takes no external input, runs nothing, reads no paths. Tried: class with only an old record (skipped, falls to static map), empty idx (continue), no hits (loop never runs)` → no issues; a skipped class costs at worst a missed cached selection, never a wrong exec [tree 5c36e2e359fd] (2026-11-08T17:57:16Z)
- (ac 1) `python3 plugin/tests/run.py test_affected_symbols` → exit 0 · Ran 26 tests in 109.0s (26 jobs, 16 at a time; slowest: AffectedSymbols.test_a_method_change_names_the_method_and_its_class 1s, AffectedSymbols.test_a_lazy_handler_change_selects_the_tests_calling_its [ran] [tree 9b24a48f25fa] [world 3c28630d6b] (2026-11-08T20:39:42Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree 9b24a48f25fa] [world 3c28630d6b] (2026-11-08T20:39:42Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b9bb5912f)` → as recorded before the merge, after lane tip b9bb5912f [tree 9b24a48f25fa] (2026-11-08T20:39:42Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b9bb5912f)` → as recorded before the merge, after lane tip b9bb5912f [tree 9b24a48f25fa] (2026-11-08T20:39:42Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b9bb5912f)` → as recorded before the merge, after lane tip b9bb5912f [tree 9b24a48f25fa] (2026-11-08T20:39:42Z)
## Log
- 2026-11-07T19:48:22Z created
- 2026-11-07T19:48:30Z set approved=True
- 2026-11-07T19:48:31Z lane: ~/.claude/foreman.lanes/T-3711 on foreman/T-3711
- 2026-11-07T19:48:36Z focused
- 2026-11-07T19:48:36Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-07T20:46:52Z merged foreman/T-3711 in merge train
- 2026-11-08T00:16:35Z verified: the full suite is green on e2e57833a
- 2026-11-08T17:57:17Z close-prep: self + adversary re-recorded, red-to-green proved via test_affected_symbols
- 2026-11-08T20:40:10Z done
- 2026-11-08T20:40:21Z lane removed: ~/.claude/foreman.lanes/T-3711
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3603 [PERFORMANCE M, active, 4 steps] T-3593 phase 2: line-level coverage for the run cache: runcover.py records files, so an…
- T-3593 [FEATURE M, done, 5 steps] PERFORMANCE tests at the 10% target: run only the tests a change can affect — select by… — lesson: Coverage-based test selection is onl…
- T-3502 [PERFORMANCE M, done, 3 steps] A test result cache: run.py skips a class already green at the same content of its test file and the sources the affected map ties …
- decision 2026-11-05: T-3140's test cache is not merged now: the branch (c5970e7a) is kept and the task blocked; the speed goes after the slowest classes instead (T-3166 …
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: Affected-test selection ignores a class's old-format run-cache records when it has no newer one: T-3603 fell back to them, and since they name every module a class imported as read whole, nearly every change selected all ~416 test modules until a full re-record; only function-keyed records add tests now (T-3711)
TITLE: Affected selection ignores old-format run-cache records alone (T-3711)
LESSON: A coarse old record used as a fallback is worse than no record: when a data format changes, let old entries add nothing until they're rewritten.
## Lessons
- A coarse old record used as a fallback is worse than no record: when a data format changes, let old entries add nothing until they're rewritten.
## Files touched
- plugin/lib/sampo/map.py
- plugin/tests/test_affected_symbols.py
