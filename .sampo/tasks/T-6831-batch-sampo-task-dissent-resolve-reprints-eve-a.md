---
id: T-6831
type: PERFORMANCE
tier: M
status: active
priority: urgent
scope: [.sampo/README.md, .github/workflows/test.yml, plugin/lib/sampo/second.py, plugin/lib/sampo/release.py, plugin/lib/sampo/lanes.py, plugin/tests/test_sampo.py, plugin/tests/test_train.py, plugin/tests/test_lanes.py, plugin/tests/test_postmerge.py, plugin/tests/test_ship_waits_for_ship.py, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-26T01:51:42Z
updated: 2026-12-03T13:40:52Z
asked: derived
batch: [T-5925, T-6196, T-6573]
plan_verify: [test -f .sampo/README.md, grep -q 'dissent' .sampo/README.md, test -f .github/workflows/test.yml]
builder_model: haiku
review_freed: 2026-11-27T09:28:57Z
planned_by: run-plan
lane_branch: worktree-wf_26d65610-899-86
base: 6cb83238f2204ea6dea7cc00345ed47f287f7c07
base_tree: 9381bab070d3d04095d05110147c9a544f58992e
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-11-27T20:39:59Z
plan0_scope: [.sampo/README.md, .github/workflows/test.yml]
review_tree: 6918e5c8d596
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/lib/sampo/setup.py, plugin/tests/fixtures/guard_fuzz_escapes.txt, 2 left out; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_guard_diff.py, 4 left out
verified: strong
unproven: [docs, meaning, perf-typed, tui-unshot, ui-unshot]
pilot_tip: 635debf292d9c19794857bf333fc6d7299cde026
pilot_code: 726a5b58a5c8
pilot_ok: []
pilot_reason: reviewed at 635debf292d9, changes needed: waiting for the builder's next commit
pilot_for: 2026-11-29T21:16:52Z
pilot_done_at: 2026-11-30T16:25:31Z
pilot_exc_tip: 635debf292d9c19794857bf333fc6d7299cde026
pilot_exc_tries: 1
deferred_to: T-8205
deferred_tree: ecf73b5a2773
reviewed_tip: 1379560fa72011bd9c1c7602049268b02a0b3edd
accepted_tip: 1379560fa72011bd9c1c7602049268b02a0b3edd
accepted_at: 1795982389.6
pilot_started: 1795985464
resolves: [changes_asked@2026-11-29T18:20:11Z, changes_asked@2026-11-29T20:51:05Z]
pilot_inputs: ab061b404c1853de435541f30a6bcbc0e52094e8ee93f959fa3eae8163a76c4d
pilot_exc_code: a17b29229de6
pilot_exc_at: 2026-11-30T16:25:31Z
run_kept: ~/.claude/foreman.lanes/T-6831
changes_asked: a7ca3793581ce7f9b
changes_asked_at: 2026-11-30T16:54:44Z
changes_asked_tree: 6918e5c8d596
resolve_reported: cap
pilot_done_for: 2026-11-29T21:16:52Z
pilot_done_tip: 635debf292d9c19794857bf333fc6d7299cde026
pilot_outcome: exception
resume_why: the land parked the lane: merge_conflict; the pilot's findings: reviewed at 635debf292d9, changes needed: waiting for the builder's next commit
parked_tip: f6c1af9d6b519a8c6455fe822a012e8924273b29
parked_for: T-9760
builder: 2026-12-03T05:14:46Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-86
lane_started: 2026-12-03T06:24:57Z
dead_ask_said: be1709712eeabd557eaeda8408784fba70c42dc5
---
# Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while …
## Raw request
> T-5925: sampo task dissent resolve reprints every open objection after each resolve (about 2 KB per call, 9 calls to clear two tasks); print only the count left and accept every N in one call with one reason per group, so clearing a rival read costs one call
> T-6196: A ship reruns the whole suite after every land while trunk is known red (22:50 and 23:45 both refused on the same classes, about 15 min of full-suite CPU each at load 40): wait for a landed commit that touches a red class's files or its open baseline task
> T-6573: PERFORMANCE: a behind-verify sweep while trunk has known-red classes reruns only those classes until they go green, and ship does not fall back to its own full suite run while a known red stands (follow-up to T-6565)
## Interpretation
Reading 1: do T-5925, T-6196, T-6573 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6831. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-5925: Sampo task dissent resolve reprints every open objection after each resolve (about 2 KB… works — verify with `python3 plugin/tests/run.py test_sampo -k DissentResolveBatch`
- [x] T-6196: with an open baseline-red task whose failing classes are recorded, a ship request runs only those classes first (minutes, not the suite) and refuses at once if any is still red; the full suite runs only when they all pass — verify with `python3 plugin/tests/run.py test_train -k ShipRedFirst`
- [x] T-6573: A behind-verify sweep while trunk has known-red classes reruns only those classes until… works — verify with `python3 plugin/tests/run.py test_train -k BehindVerifyRedOnly`
## Non-goals
## Approach (options → choice → why)
1. use what exists: extend the existing sampo resolve path, the ship path in train._ship and the behind-verify sweep, reusing run.py -k selection and the current red-class record; fails if: the sampo resolve path has no count-only output or batch-accept entry point, so a small new flag is needed. 2. batch as one change: write the failing tests for all three together, run only each step's own -k tests, and run the full gates, replays and review once at close (T-0670); likely outcome: one plan read, one gate run, one review and one commit for three tasks. 3. do less: fix only the T-5925 dissent reprint now and defer T-6196 and T-6573; fails if: the batch goal is missed because the ship and sweep reruns stay at about 15 min of CPU each at load 40. Choice 1 (80%): options 1 and 2 combine, since the new behavior goes into existing code paths and the single gate run gives the cheapest verification; option 3 leaves the largest cost in place.
## Risks and rollback
Blast radius (sampo graph blast): unknown, no co-change history for .sampo/README.md, .github/workflows/test.yml.
## Execution prompt
## Steps
1. [x] T-5925: Sampo task dissent resolve reprints every open objection after each resolve (about 2 KB…
2. [x] T-6196: test-first: ShipRedFirst red on trunk; train._ship runs the recorded red classes before the full suite and refuses on the first red; NUMBERS: wall and CPU of a refused ship before and after
3. [ ] T-6573: A behind-verify sweep while trunk has known-red classes reruns only those classes until…  <- CURRENT
## Resume here
<!-- auto -->
- 2026-11-30T16:52:58Z steps 3/3 done
- git: foreman/T-6831; 0 uncommitted
- failures met: assertionerror: {} != {'test_a.a': 'trunk'}; resourcewarning: enable tracemalloc to get the object allocation traceback; modulenotfounderror: no module named 'helpers'
## Docs impact
none: no docs page describes the ship's red-first path
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_sampo -k DissentResolveBatch 2>&1 | tail -30` → ✗ exit 1 · Ran 4 tests in 4.4s (1 jobs, 16 at a time; slowest: DissentResolveBatch 1s; cpu 4.2 s) / FAILED (1 classes: test_sampo.DissentResolveBatch) [ran] [tree 63f19766ef19] [world c30dcdb9a4] (2026-11-27T20:41:03Z)
- (step 1) `python3 plugin/tests/run.py test_sampo -k DissentResolveBatch` → exit 0 · Ran 4 tests in 2.5s (1 jobs, 16 at a time; slowest: DissentResolveBatch 1s; cpu 2.2 s) / OK [ran] [tree 75cb01264227] [world c30dcdb9a4] (2026-11-27T20:50:23Z)
- (step 2) `python3 plugin/tests/run.py test_train -k ShipRedFirst` → exit 0 · Ran 3 tests in 3.1s (1 jobs, 16 at a time; slowest: ShipRedFirst 2s; cpu 2.6 s) / OK [ran] [tree 75cb01264227] [world c30dcdb9a4] (2026-11-27T20:50:29Z)
- (step 3) `python3 plugin/tests/run.py test_train -k BehindVerifyRedOnly` → exit 0 · Ran 4 tests in 2.5s (1 jobs, 16 at a time; slowest: BehindVerifyRedOnly 1s; cpu 2.2 s) / OK [ran] [tree 75cb01264227] [world c30dcdb9a4] (2026-11-27T20:50:33Z)
- (ac 1) `python3 plugin/tests/run.py test_sampo -k DissentResolveBatch` → exit 0 · Ran 4 tests in 2.5s (1 jobs, 16 at a time; slowest: DissentResolveBatch 1s; cpu 2.1 s) / OK [ran] [tree b6054b883140] [world c30dcdb9a4] (2026-11-27T21:24:03Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k ShipRedFirst` → exit 0 · Ran 4 tests in 4.5s (1 jobs, 16 at a time; slowest: ShipRedFirst 3s; cpu 3.6 s) / OK [ran] [tree b6054b883140] [world c30dcdb9a4] (2026-11-27T21:24:03Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k BehindVerifyRedOnly` → exit 0 · Ran 4 tests in 2.9s (1 jobs, 16 at a time; slowest: BehindVerifyRedOnly 2s; cpu 2.5 s) / OK [ran] [tree b6054b883140] [world c30dcdb9a4] (2026-11-27T21:24:03Z)
- (audit intent) `T-5925 python3 plugin/tests/run.py test_sampo -k DissentResolveBatch 4 OK; T-6196 test_train -k ShipRedFirst 4 OK; T-6573 test_train -k BehindVerifyRedOnly 4 OK; test_postmerge 60 OK; test_release 106 OK; test_dissent 6 OK; test_sampo 63 OK; full test_train 372+35 cached, 3 classes red, the same three red on base d68af7ea4` → the raw clause (wait for a landed commit touching a red class's files) is not built, reported as undone [tree b6054b883140] (2026-11-27T21:24:03Z)
- (audit edge) `T-5925 python3 plugin/tests/run.py test_sampo -k DissentResolveBatch 4 OK; T-6196 test_train -k ShipRedFirst 4 OK; T-6573 test_train -k BehindVerifyRedOnly 4 OK; test_postmerge 60 OK; test_release 106 OK; test_dissent 6 OK; test_sampo 63 OK; full test_train 372+35 cached, 3 classes red, the same three red on base d68af7ea4` → stale inherited records held merges forever: fixed by _pm_clear_inherited with a test; a class matching no test refused every ship: fixed with a test [tree b6054b883140] (2026-11-27T21:24:03Z)
- (audit intent) `T-5925 python3 plugin/tests/run.py test_sampo -k DissentResolveBatch 4 OK; T-6196 test_train -k ShipRedFirst 5 OK; T-6573 test_train -k BehindVerifyRedOnly 4 OK; test_postmerge 60 OK; test_release 106 OK; test_dissent 6 OK; test_sampo 63 OK; full test_train 372+35 cached, 3 classes red, the same three red on base d68af7ea4` → the raw clause (wait for a landed commit touching a red class's files) is not built, reported as undone [tree b6054b883140] (2026-11-27T21:24:27Z)
- (audit edge) `T-5925 python3 plugin/tests/run.py test_sampo -k DissentResolveBatch 4 OK; T-6196 test_train -k ShipRedFirst 5 OK; T-6573 test_train -k BehindVerifyRedOnly 4 OK; test_postmerge 60 OK; test_release 106 OK; test_dissent 6 OK; test_sampo 63 OK; full test_train 372+35 cached, 3 classes red, the same three red on base d68af7ea4` → stale inherited records held merges forever: fixed by _pm_clear_inherited with a test; a class matching no test refused every ship: fixed with a test [tree b6054b883140] (2026-11-27T21:24:27Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree ecf4a151c52c] (2026-11-27T21:27:59Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree a47bfd838570] (2026-11-27T21:44:46Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree a47bfd838570] (2026-11-27T22:54:32Z)
- (ac 2) `timeout 600 python3 plugin/tests/run.py test_train -k ShipRedFirst 2>&1 | tail -15` → exit 0 · Ran 5 tests in 13.6s (1 jobs, 16 at a time; slowest: ShipRedFirst 4s; cpu 8.5 s) / OK [ran] [tree a47bfd838570] [world c30dcdb9a4] (2026-11-27T23:00:42Z)
- (step 2) `python3 plugin/tests/run.py test_train -k ShipRedFirst` → exit 0 · Ran 5 tests in 5.4s (1 jobs, 16 at a time; slowest: ShipRedFirst 4s; cpu 3.9 s) / OK [ran] [tree a47bfd838570] [world c30dcdb9a4] (2026-11-27T23:01:38Z)
- (step 2) `python3 plugin/tests/run.py test_train -k ShipRedFirst` → exit 0 · Ran 7 tests in 6.6s (1 jobs, 16 at a time; slowest: ShipRedFirst 5s; cpu 4.4 s) / OK [ran] [tree 2045dd6f3562] [world c30dcdb9a4] (2026-11-27T23:21:08Z)
- (step 2) `python3 plugin/tests/run.py test_train -k ShipRedFirst` → exit 0 · Ran 7 tests in 6.3s (1 jobs, 16 at a time; slowest: ShipRedFirst 5s; cpu 4.5 s) / OK [ran] [tree e1110ffc98a2] [world c30dcdb9a4] (2026-11-27T23:26:15Z)
- (audit intent) `re-read the three asks against the diff; the wait clause (T-6196) deferred as T-7502 (decision recorded); unmatched dotted names dropped as run.py prints them, rest run first (ShipRedFirst 7 OK); re-audit after the last change (78861460b)` → clean: deferred wait is recorded and captured; the earlier intent MEDIUM (dotted name not dropped) is fixed and tested [tree e1110ffc98a2] (2026-11-27T23:26:27Z)
- (audit edge) `deadline stop (124, run.py's own line) is no verdict; no-match parse anchored to run.py's line; drop loop bounded by names; prefix match exact-token; re-audit after the last change (78861460b)` → clean after the anchored parse; LOW left as is: a run ended from outside (143) refuses as still red (fail-closed) [tree e1110ffc98a2] (2026-11-27T23:26:27Z)
- (audit intent) `intent + edge re-audited after the last change (78861460b): the deferred T-6196 wait is recorded (decision) and captured as T-7502; dotted no-match names dropped and tested; run.py deadline stop tested; ShipRedFirst 7 OK, test_release 97 OK, test_train: 3 classes red, the same three as trunk's baseline (T-7362, T-7365)` → deferred wait recorded as T-7502; the unmatched-name drop fixed for run.py's dotted output [tree e1110ffc98a2] (2026-11-27T23:28:41Z)
- (audit edge) `intent + edge re-audited after the last change (78861460b): the deferred T-6196 wait is recorded (decision) and captured as T-7502; dotted no-match names dropped and tested; run.py deadline stop tested; ShipRedFirst 7 OK, test_release 97 OK, test_train: 3 classes red, the same three as trunk's baseline (T-7362, T-7365)` → deadline stop no verdict; no-match parse anchored to run.py's own line; LOW 143 refusal left fail-closed [tree e1110ffc98a2] (2026-11-27T23:28:41Z)
- (audit intent) `intent + edge re-audited after the last change (78861460b): the deferred T-6196 wait is recorded (decision) and captured as T-7502; dotted no-match names dropped and tested; run.py deadline stop tested; ShipRedFirst 7 OK, test_release 97 OK, test_train: 3 classes red, the same three as trunk's baseline (T-7362, T-7365)` → deferred wait recorded as T-7502; the unmatched-name drop fixed for run.py's dotted output [tree e1110ffc98a2] (2026-11-27T23:29:09Z)
- (audit edge) `intent + edge re-audited after the last change (78861460b): the deferred T-6196 wait is recorded (decision) and captured as T-7502; dotted no-match names dropped and tested; run.py deadline stop tested; ShipRedFirst 7 OK, test_release 97 OK, test_train: 3 classes red, the same three as trunk's baseline (T-7362, T-7365)` → deadline stop no verdict; no-match parse anchored to run.py's own line; LOW 143 refusal left fail-closed [tree e1110ffc98a2] (2026-11-27T23:29:09Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e1110ffc98a2] (2026-11-27T23:33:58Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree f871898e9f85] (2026-11-27T23:36:17Z)
- (audit intent) `fm audit run (findings deferred to T-7515)` → ok [tree f871898e9f85] (2026-11-27T23:36:18Z)
- (audit edge) `fm audit run (findings deferred to T-7515)` → ok [tree f871898e9f85] (2026-11-27T23:36:18Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_sampo -k DissentResolveBatch 2>&1 | tail -3` → exit 0 · Ran 4 tests in 3.3s (1 jobs, 16 at a time; slowest: DissentResolveBatch 2s; cpu 2.3 s) / OK [ran] [tree f05bcfc51a76] [world c30dcdb9a4] (2026-11-28T04:56:28Z)
- (audit intent) `read the diff against the criteria: red-first, DissentResolveBatch, BehindVerifyRedOnly` → fm-reviewer: MEDIUM: T-6196's landed-commit wait is not in this diff; carried to T-7502 (captured, not changed) [tree 9bccb1e9a5d7] (2026-11-28T05:26:13Z)
- (audit adversary) `/security-review plus fm-reviewer adversary lens` → fm-reviewer HIGH fixed: a resumed ship skipped red-first (release.py _red_first now runs before the resume's classes); MEDIUM/LOW captured [tree 9bccb1e9a5d7] (2026-11-28T05:26:13Z)
- (audit edge) `fm-reviewer edge lens: fail-closed on a run.py import error` → LOW: a nonzero non-timeout exit names classes that may not be red; it fails closed and is captured, not changed [tree 9bccb1e9a5d7] (2026-11-28T05:26:14Z)
- (audit adversary) `fm-reviewer adversary lens (one read-only subagent pass; /security-review was not run)` → HIGH fixed: a resumed ship skipped red-first (release.py _red_first now runs before the resume's classes); MEDIUM/LOW captured [tree 9bccb1e9a5d7] (2026-11-28T05:26:17Z)
- (ac 1) `python3 plugin/tests/run.py test_sampo -k DissentResolveBatch` → exit 0 · Ran 4 tests in 2.0s (1 jobs, 16 at a time; slowest: DissentResolveBatch 1s; cpu 1.8 s) / OK [ran] [tree 6e37527f0648faee3b49760a90f9f60ba2533408] [world c30dcdb9a4] (2026-11-28T05:45:35Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k ShipRedFirst` → exit 0 · Ran 9 tests in 2.3s (9 jobs, 16 at a time; slowest: ShipRedFirst.test_no_open_baseline_runs_no_class_first 1s, ShipRedFirst.test_recorded_classes_green_then_the_suite_runs_as_before 1s, ShipRedFirst.test_a_recorded_class_that_matches_no_test_is_no_verdict_and_the_suite_decides 1s; cpu 6.3 s) / OK [ran] [tree 6e37527f0648faee3b49760a90f9f60ba2533408] [world c30dcdb9a4] (2026-11-28T05:45:35Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k BehindVerifyRedOnly` → exit 0 · Ran 4 tests in 2.4s (1 jobs, 16 at a time; slowest: BehindVerifyRedOnly 1s; cpu 2.2 s) / OK [ran] [tree 6e37527f0648faee3b49760a90f9f60ba2533408] [world c30dcdb9a4] (2026-11-28T05:45:35Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 6e37527f0648] (2026-11-28T10:12:11Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 6e37527f0648] (2026-11-28T10:12:12Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 6e37527f0648] (2026-11-28T13:25:13Z)
- (audit intent) `fm audit run (findings deferred to T-7693)` → ok [tree 6e37527f0648] (2026-11-28T13:25:13Z)
- (audit edge) `fm audit run (findings deferred to T-7693)` → ok [tree 6e37527f0648] (2026-11-28T13:25:14Z)
- (ac 1) `python3 plugin/tests/run.py test_sampo -k DissentResolveBatch` → exit 0 · Ran 4 tests in 12.7s (1 jobs, 16 at a time; slowest: DissentResolveBatch 6s; cpu 10.3 s) / OK [ran] [tree 556aef52da654e1c2f426ba983b6e3541d11721b] [world c30dcdb9a4] (2026-11-29T18:24:14Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k ShipRedFirst` → exit 0 · Ran 10 tests in 39.6s (10 jobs, 16 at a time; slowest: ShipRedFirst.test_recorded_classes_green_then_the_suite_runs_as_before 11s, ShipRedFirst.test_a_package_prefixed_recorded_name_runs_its_class_first 10s, ShipRedFirst.test_a_run_that_stops_at_its_own_deadline_refuses_and_the_suite_never_runs 10s; cpu 29.6 s; waited 20 s of 40 s wall for a slot (51%), 138 s summed over jobs) / OK [ran] [tree 556aef52da654e1c2f426ba983b6e3541d11721b] [world c30dcdb9a4] (2026-11-29T18:24:14Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k BehindVerifyRedOnly` → exit 0 · Ran 4 tests in 39.7s (1 jobs, 16 at a time; slowest: BehindVerifyRedOnly 8s; cpu 10.7 s) / OK [ran] [tree 556aef52da654e1c2f426ba983b6e3541d11721b] [world c30dcdb9a4] (2026-11-29T18:24:14Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 556aef52da65] (2026-11-29T18:27:08Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 556aef52da65] (2026-11-29T18:27:08Z)
- (ac 1) `python3 plugin/tests/run.py test_sampo -k DissentResolveBatch` → exit 0 · Ran 4 tests in 10.3s (1 jobs, 16 at a time; slowest: DissentResolveBatch 2s; cpu 6.7 s) / OK [ran] [tree 556aef52da65] [world c30dcdb9a4] (2026-11-29T18:51:55Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k ShipRedFirst` → exit 0 · Ran 10 tests in 5.7s (10 jobs, 16 at a time; slowest: ShipRedFirst.test_recorded_classes_green_then_the_suite_runs_as_before 1s, ShipRedFirst.test_a_recorded_class_that_matches_no_test_is_no_verdict_and_the_suite_decides 1s, ShipRedFirst.test_no_open_baseline_runs_no_class_first 1s; cpu 7.1 s) / OK [ran] [tree 556aef52da65] [world c30dcdb9a4] (2026-11-29T18:52:02Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k BehindVerifyRedOnly` → exit 0 · Ran 4 tests in 3.7s (1 jobs, 16 at a time; slowest: BehindVerifyRedOnly 2s; cpu 2.6 s) / OK [ran] [tree 556aef52da65] [world c30dcdb9a4] (2026-11-29T18:52:06Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_sampo -k DissentResolveBatch 2>&1 | tail -3` → exit 0 · Ran 4 tests in 8.4s (1 jobs, 16 at a time; slowest: DissentResolveBatch 2s; cpu 5.4 s) / OK [ran] [tree 7d074355ab77] [world c30dcdb9a4] (2026-11-29T18:58:11Z)
- (ac 3) `timeout 900 python3 plugin/tests/run.py test_train -k BehindVerifyRedOnly 2>&1 | tail -2` → exit 0 · OK [ran] [tree 5e3b6f0e3a41] [world c30dcdb9a4] (2026-11-29T18:59:25Z)
- (ac 1) `python3 plugin/tests/run.py test_sampo -k DissentResolveBatch` → exit 0 · Ran 4 tests in 3.2s (1 jobs, 16 at a time; slowest: DissentResolveBatch 1s; cpu 2.2 s) / OK [ran] [tree e1eba605ab01] [world c30dcdb9a4] (2026-11-29T19:08:26Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k ShipRedFirst` → exit 0 · Ran 11 tests in 7.9s (11 jobs, 16 at a time; slowest: ShipRedFirst.test_a_recorded_class_that_matches_no_test_is_no_verdict_and_the_suite_decides 1s, ShipRedFirst.test_recorded_classes_green_then_the_suite_runs_as_before 1s, ShipRedFirst.test_no_open_baseline_runs_no_class_first 1s; cpu 7.6 s; waited 6 s of 8 s wall for a slot (74%), 33 s summed over jobs; left free slots to others: a priority run 3 s of 8 s wall) / OK [ran] [tree e1eba605ab01] [world c30dcdb9a4] (2026-11-29T19:08:35Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k BehindVerifyRedOnly` → exit 0 · Ran 5 tests in 4.4s (1 jobs, 16 at a time; slowest: BehindVerifyRedOnly 3s; cpu 3.0 s) / OK [ran] [tree e1eba605ab01] [world c30dcdb9a4] (2026-11-29T19:08:40Z)
- (ac 2) `python3 plugin/tests/run.py test_ship_failfast` → exit 0 · Ran 0 tests in 12.2s (0 jobs, 16 at a time; slowest: ; cpu 11.5 s); 7 more green in the cache / OK [ran] [tree e1eba605ab01] [world c30dcdb9a4] (2026-11-29T19:08:54Z)
- (ac 2) `python3 plugin/tests/run.py test_run` → exit 0 · Ran 193 tests in 100.8s (138 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 33s, Bench.test_run_replays_in_isolation_and_grades_by_hidden_tests 7s, Looking 6s; cpu 406.1 s; waited 47 s of 101 s wall for a slot (46%), 527 s summed over jobs; left free slots to others: a priority run 10 s of 101 s wall); 373 more green in the cache / OK [ran] [tree e1eba605ab01] [world c30dcdb9a4] (2026-11-29T19:10:36Z)
- (step 1) `python3 plugin/tests/run.py test_sampo -k DissentResolveBatch` → exit 0 · Ran 4 tests in 2.9s (1 jobs, 16 at a time; slowest: DissentResolveBatch 1s; cpu 2.2 s) / OK [ran] [tree ecf73b5a2773] [world c30dcdb9a4] (2026-11-29T19:54:32Z)
- (step 2) `python3 plugin/tests/run.py test_train -k ShipRedFirst` → exit 0 · Ran 11 tests in 3.1s (11 jobs, 16 at a time; slowest: ShipRedFirst.test_a_recorded_class_that_matches_no_test_is_no_verdict_and_the_suite_decides 2s, ShipRedFirst.test_recorded_classes_green_then_the_suite_runs_as_before 1s, ShipRedFirst.test_no_open_baseline_runs_no_class_first 1s; cpu 7.7 s) / OK [ran] [tree ecf73b5a2773] [world c30dcdb9a4] (2026-11-29T19:54:36Z)
- (step 3) `python3 plugin/tests/run.py test_train -k BehindVerifyRedOnly` → exit 0 · Ran 7 tests in 5.4s (1 jobs, 16 at a time; slowest: BehindVerifyRedOnly 4s; cpu 3.7 s) / OK [ran] [tree ecf73b5a2773] [world c30dcdb9a4] (2026-11-29T19:54:42Z)
- (audit intent) `fm-reviewer pass on the review brief, after commit 1379560fa7` → T-6196 wait deferred to T-7502 (decided, criterion 2 as written met); T-5925 and T-6573 criteria met [tree ecf73b5a2773] (2026-11-29T19:58:32Z)
- (audit adversary) `fm-reviewer pass: destructive sinks checked (pilot kill helpers, release.py rm/kill, SIGTERM handler order)` → no-class nonzero rerun falls to the suite by design (pinned by a test): fails toward more checks, hides no red; sinks cleared [tree ecf73b5a2773] (2026-11-29T19:58:32Z)
- (audit edge) `fm-reviewer pass: hold cap two-pass path and the _pm_pass held branch` → two-pass cap tested in both pm_verify and _pm_pass; ship double-run of overlapping classes is pre-existing, captured as T-8203 [tree ecf73b5a2773] (2026-11-29T19:58:33Z)
- (audit intent) `fm-reviewer pass (intent, adversary, edge) on commit 1379560fa7; test_postmerge 65 OK, ExcuseSitesKnownRed OK, BehindVerifyRedOnly 7 OK, ShipRedFirst 11 OK, DissentResolveBatch 4 OK` → T-6196 wait deferred to T-7502 (decided); criteria 1-3 met as written [tree ecf73b5a2773] (2026-11-29T19:59:14Z)
- (audit adversary) `fm-reviewer pass (intent, adversary, edge) on commit 1379560fa7; test_postmerge 65 OK, ExcuseSitesKnownRed OK, BehindVerifyRedOnly 7 OK, ShipRedFirst 11 OK, DissentResolveBatch 4 OK` → no-class rerun falls to the suite by design (pinned); sinks cleared [tree ecf73b5a2773] (2026-11-29T19:59:14Z)
- (audit edge) `fm-reviewer pass (intent, adversary, edge) on commit 1379560fa7; test_postmerge 65 OK, ExcuseSitesKnownRed OK, BehindVerifyRedOnly 7 OK, ShipRedFirst 11 OK, DissentResolveBatch 4 OK` → two-pass hold cap tested in pm_verify and the held pass; ship double-run captured as T-8203 [tree ecf73b5a2773] (2026-11-29T19:59:14Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree ecf73b5a2773] (2026-11-29T19:59:43Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree ecf73b5a2773] (2026-11-29T19:59:44Z)
- (audit intent) `fm audit run (findings deferred to T-8205)` → ok [tree ecf73b5a2773] (2026-11-29T19:59:44Z)
- (ac 1) `python3 plugin/tests/run.py test_sampo -k DissentResolveBatch` → exit 0 · Ran 4 tests in 2.7s (1 jobs, 16 at a time; slowest: DissentResolveBatch 1s; cpu 2.2 s) / OK [ran] [tree a0dfc4acc29d4f35c3f5a598056df72f6081d5ff] [world c30dcdb9a4] (2026-11-29T20:00:41Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k ShipRedFirst` → exit 0 · Ran 11 tests in 12.6s (11 jobs, 16 at a time; slowest: ShipRedFirst.test_no_open_baseline_runs_no_class_first 2s, ShipRedFirst.test_a_package_prefixed_recorded_name_runs_its_class_first 1s, ShipRedFirst.test_recorded_classes_green_then_the_suite_runs_as_before 1s; cpu 8.1 s; waited 10 s of 13 s wall for a slot (83%), 61 s summed over jobs) / OK [ran] [tree a0dfc4acc29d4f35c3f5a598056df72f6081d5ff] [world c30dcdb9a4] (2026-11-29T20:00:41Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k BehindVerifyRedOnly` → exit 0 · Ran 7 tests in 5.1s (1 jobs, 16 at a time; slowest: BehindVerifyRedOnly 4s; cpu 3.9 s) / OK [ran] [tree a0dfc4acc29d4f35c3f5a598056df72f6081d5ff] [world c30dcdb9a4] (2026-11-29T20:00:41Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree a0dfc4acc29d] (2026-11-29T20:05:32Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 25e5a787af88] (2026-11-29T20:15:05Z)
- (ac 1) `python3 plugin/tests/run.py test_sampo -k DissentResolveBatch` → exit 0 · Ran 4 tests in 14.6s (1 jobs, 16 at a time; slowest: DissentResolveBatch 7s; cpu 10.8 s) / OK [ran] [tree 79c8a048598b33ac3e55d20757dcc0c8b7346b03] [world c30dcdb9a4] (2026-11-29T21:17:52Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k ShipRedFirst` → exit 0 · Ran 11 tests in 26.2s (11 jobs, 16 at a time; slowest: ShipRedFirst.test_no_open_baseline_runs_no_class_first 5s, ShipRedFirst.test_a_recorded_class_that_matches_no_test_is_no_verdict_and_the_suite_decides 4s, ShipRedFirst.test_a_package_prefixed_recorded_name_runs_its_class_first 4s; cpu 25.1 s; waited 16 s of 26 s wall for a slot (60%), 95 s summed over jobs; left free slots to others: a priority run 2 s of 26 s wall) / OK [ran] [tree 79c8a048598b33ac3e55d20757dcc0c8b7346b03] [world c30dcdb9a4] (2026-11-29T21:17:52Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k BehindVerifyRedOnly` → exit 0 · Ran 7 tests in 15.7s (1 jobs, 16 at a time; slowest: BehindVerifyRedOnly 10s; cpu 12.2 s) / OK [ran] [tree 79c8a048598b33ac3e55d20757dcc0c8b7346b03] [world c30dcdb9a4] (2026-11-29T21:17:52Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 79c8a048598b] (2026-11-29T21:25:39Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 79c8a048598b] (2026-11-29T21:25:40Z)
- (step 1) `python3 plugin/tests/run.py test_sampo -k DissentResolveBatch` → exit 0 · Ran 4 tests in 25.7s (1 jobs, 16 at a time; slowest: DissentResolveBatch 2s; cpu 2.7 s; waited 20 s of 26 s wall for a slot (78%), 20 s summed over jobs) / OK [ran] [tree 21578d286e09] [world c30dcdb9a4] (2026-11-30T17:13:24Z)
- (step 2) `python3 plugin/tests/run.py test_train -k ShipRedFirst` → exit 0 · Ran 11 tests in 25.2s (11 jobs, 16 at a time; slowest: ShipRedFirst.test_a_recorded_class_that_matches_no_test_is_no_verdict_and_the_suite_decides 3s, ShipRedFirst.test_no_open_baseline_runs_no_class_first 2s, ShipRedFirst.test_recorded_classes_green_then_the_suite_runs_as_before 2s; cpu 9.4 s; waited 20 s of 25 s wall for a slot (80%), 150 s summed over jobs) / OK [ran] [tree 21578d286e09] [world c30dcdb9a4] (2026-11-30T17:13:52Z)
- (step 3) `python3 plugin/tests/run.py test_train -k BehindVerifyRedOnly` → exit 0 · Ran 7 tests in 15.6s (7 jobs, 16 at a time; slowest: BehindVerifyRedOnly.test_the_probe_hold_twice_then_the_whole_suite_decides_so_newer_merges_are_not_wedged 2s, BehindVerifyRedOnly.test_once_the_known_class_goes_green_the_sweep_runs_the_whole_suite 1s, BehindVerifyRedOnly.test_a_known_class_rerun_that_names_no_red_class_does_not_hold_the_sweep 1s; cpu 5.9 s; waited 10 s of 16 s wall for a slot (67%), 30 s summed over jobs) / OK [ran] [tree 21578d286e09] [world c30dcdb9a4] (2026-11-30T17:14:09Z)
- (audit intent) `fm-reviewer five-lens pass on 62922c7d84, findings fixed in f6c1af9d6b` → MEDIUM PM_HOLDS whole-suite fallback: logged as a decision (a hold blocks newer claims); NUMBERS none: correctness fix [tree 21578d286e09] (2026-11-30T17:14:15Z)
- (audit adversary) `fm-reviewer five-lens pass on 62922c7d84, findings fixed in f6c1af9d6b` → sinks cleared (ambient unlinks fixed names, killsafe refuses bad pids, release.json removal only under --abandon, _RedCut kills the child group); no findings [tree 21578d286e09] (2026-11-30T17:14:15Z)
- (audit operator) `fm-reviewer five-lens pass on 62922c7d84, findings fixed in f6c1af9d6b` → MEDIUM uncapped known rerun: fixed, min(load_scaled(900), 2700) with a test; pre-existing uncapped post-merge reruns captured (T-5099 follow-up) [tree 21578d286e09] (2026-11-30T17:14:16Z)
- (audit maintainer) `fm-reviewer five-lens pass on 62922c7d84, findings fixed in f6c1af9d6b` → LOW refusal hid the exit code: fixed (still red …; exit N); rerun duplicated in pm_verify/_pm_green_at: one helper pair [tree 21578d286e09] (2026-11-30T17:14:17Z)
- (audit edge) `fm-reviewer five-lens pass on 62922c7d84, findings fixed in f6c1af9d6b` → two-hold cap now reached in pm_verify (test red before the fix); requeue resets holds (mutation-checked); load 40 bounds: red-first and known rerun 2700 s [tree 21578d286e09] (2026-11-30T17:14:18Z)
- (step 3) `python3 -m pytest plugin/tests/test_postmerge.py -q -k "KnownRed or known or inherited or red" 2>&1` → ✗ exit 1 · FAILED plugin/tests/test_postmerge.py::PmShapeFirst::test_shape_first_a_timed_out_alone_rerun_of_a_shape_red_falls_through_to_the_full_suite / 2 failed, 29 passed, 44 deselected, 3 subtests passed in 21.50s [ran] [tree d80ef616de23] [world c30dcdb9a4] (2026-12-03T13:38:38Z)
## Log
- 2026-11-26T01:51:42Z created
- 2026-11-27T04:55:35Z set priority=urgent
- 2026-11-27T07:23:51Z planning pass: scope .sampo/README.md, .github/workflows/test.yml
- 2026-11-27T08:08:19Z lane: ~/.claude/foreman.lanes/T-6831 on foreman/T-6831
- 2026-11-27T08:09:00Z lane removed: ~/.claude/foreman.lanes/T-6831
- 2026-11-27T08:09:08Z blocked: fm run: no progress in its lane (exit 0)
- 2026-11-27T09:29:13Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 95%)
- 2026-11-27T20:21:03Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T20:39:56Z lane: ~/.claude/foreman.lanes/T-6831 on foreman/T-6831
- 2026-11-27T20:39:59Z focused
- 2026-11-27T20:39:59Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-11-27T20:40:11Z focused
- 2026-11-27T20:50:16Z set scope=['.sampo/README.md', '.github/workflows/test.yml', 'plugin/lib/sampo/second.py', 'plugin/lib/sampo/release.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_sampo.py', 'plugin/tests/test_train.py']
- 2026-11-27T20:50:17Z scope widened: the three batched items live in second.py (T-5925), release.py (T-6196), lanes.py (T-6573) and their new tests in test_sampo.py and test_train.py
- 2026-11-27T21:24:37Z affected tests waived: the touched modules ran in full here (test_train, test_release, test_postmerge, test_sampo, test_dissent); the full gate runs at the lane merge (sampo run); the affected set of 61 files is 3985 s on 2
- 2026-11-27T21:24:41Z done
- 2026-11-27T21:24:53Z committed 435542a19 (6 files)
- 2026-11-27T21:25:11Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T21:44:54Z lane pilot: changes needed: intent, edge with no fix round run (the lane holds uncommitted work before the fix session (plugin/lib/sampo/release.py): the fix commit would take it); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-27T22:34:48Z lane pilot: reviewed at 435542a19f0f, changes needed: waiting for the builder's next commit
- 2026-11-27T23:01:26Z follow-ups settled: f-c7455465 captured T-7502
- 2026-11-27T23:06:09Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-27T23:28:33Z scope: CHANGELOG.md is the batch's own entry, written by the earlier batch commit 435542a19 (not this round)
- 2026-11-27T23:29:17Z affected tests waived: the close's affected set is 41% of the tree; the changed modules ran in full here (test_release 97 OK; test_train 410 run, the 3 classes red on trunk's baseline T-7362/T-7365); the lane train runs the
- 2026-11-27T23:29:23Z done
- 2026-11-27T23:31:12Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T23:42:37Z left out of a merge train: its merge turns the repo-shape classes red (test_run.ClosureReuse)
- 2026-11-27T23:42:38Z land: parked: its merge turns the repo-shape classes red (test_run.ClosureReuse)
- 2026-11-27T23:53:24Z left out of a merge train: its merge turns the repo-shape classes red (test_run.ClosureReuse)
- 2026-11-27T23:53:24Z land: parked: its merge turns the repo-shape classes red (test_run.ClosureReuse)
- 2026-11-28T04:46:14Z scope: widened to plugin/tests/test_run.py: the origin-site sweep needs _red_first_runs (this task's ship rerun, origin=ship) listed, else ClosureReuse fails and the land parks the lane red_after_merge
- 2026-11-28T05:01:44Z scope: CHANGELOG.md line for T-6831 rewritten as user-facing wording (the audit's work-log finding)
- 2026-11-28T05:15:48Z scope: plugin/tests/test_lane_train.py adds the missing 'from sampo import lanes' for the pm_records assertion (NameError from T-5365), needed for the red-first record check
- 2026-11-28T05:26:18Z NUMBERS: none: a correctness fix in the ship's red-first gate, no hot-path change
- 2026-11-28T05:27:09Z follow-ups settled: f-9ff450d3 captured T-7586
- 2026-11-28T05:28:06Z affected tests waived: affected set is 44% of the suite and a worker close cannot run the full gate; covered here by the full test_train (the ship and origin tables and the red-first gate), full test_run, ShipRedFirst and t
- 2026-11-28T05:28:13Z done
- 2026-11-28T05:28:26Z committed fbc7d49be (1 file)
- 2026-11-28T05:41:24Z lane pilot: changes needed: intent, adversary, edge after 2 fix rounds (budget: audit would spend about $0.59; today $131.25 of $130.00 is spent; or raise it: fm budget set --day N --because "<why>"); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-28T05:45:27Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T05:46:45Z lane pilot: reviewed at fbc7d49be6fd, changes needed: waiting for the builder's next commit
- 2026-11-28T05:54:29Z blocked: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; the pilot's findings: reviewed at fbc7d49be6fd, changes needed: waiting for the builder's next commit (resumed 2 times by the queue runner: no more resumes)
- 2026-11-28T06:34:08Z lane pilot: reviewed at fbc7d49be6fd, changes needed: waiting for the builder's next commit
- 2026-11-28T13:31:16Z land: parked: conflicts with foreman/build: plugin/tests/test_train.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-29T18:15:41Z unblocked
- 2026-11-29T18:16:04Z set priority=urgent
- 2026-11-29T18:20:12Z focused
- 2026-11-29T18:20:23Z land: parked: conflicts with foreman/build: plugin/lib/sampo/second.py, plugin/tests/test_run.py, plugin/tests/test_train.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-29T18:22:34Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-11-29T18:27:42Z lane pilot: changes needed: intent after 1 fix round (the fix session left a git-ignored file (ANDON.md): never committed, but read by the review and the checks); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-29T19:08:17Z scope: the trunk merge brings CHANGELOG.md, MASTER.md, README.md, docs/board.md, docs/map/*, research/kith-cost-postmortem.md and site/build.py into the lane; they are trunk's own content, not this task's edits
- 2026-11-29T19:10:54Z T-6196 wait: the landed-fix wait stays out of this task; a red ship refuses at once, and the wait is T-7502's captured clause (decided, sampo decide)
- 2026-11-29T19:10:55Z T-6573 timeout: a timed-out known-class rerun holds the sweep and runs no full suite (new test BehindVerifyRedOnly timeout case)
- 2026-11-29T19:59:01Z follow-ups settled: f-db9027a2 x
- 2026-11-29T19:59:01Z follow-ups settled: f-e409f2ac dropped
- 2026-11-29T19:59:02Z surface waived: this batch changes ship and post-merge verify logic only (lanes.py, release.py, second.py); the board/panels/css paths in the lane diff arrive from the merged foreman/build, and the lane has no live URL to reach
- 2026-11-29T19:59:43Z done
- 2026-11-29T19:59:58Z committed c32faee146 (1 file)
- 2026-11-29T20:00:18Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T21:16:52Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-11-29T21:40:07Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-29T21:52:21Z lane pilot: lane pilot resolve gave up on the changes the review asked for after 2 tries (causes: unknown, unknown): the lane waits for a person
- 2026-11-29T21:54:08Z lane pilot: reviewed at 635debf292d9, changes needed: waiting for the builder's next commit
- 2026-11-30T00:15:46Z lane pilot: reviewed at 635debf292d9, changes needed: waiting for the builder's next commit
- 2026-11-30T01:20:44Z lane pilot: reviewed at 635debf292d9, changes needed: waiting for the builder's next commit
- 2026-11-30T03:38:23Z lane pilot: reviewed at 635debf292d9, changes needed: waiting for the builder's next commit
- 2026-11-30T04:29:39Z lane pilot: reviewed at 635debf292d9, changes needed: waiting for the builder's next commit
- 2026-11-30T05:24:39Z lane pilot: reviewed at 635debf292d9, changes needed: waiting for the builder's next commit
- 2026-11-30T06:20:15Z lane pilot: reviewed at 635debf292d9, changes needed: waiting for the builder's next commit
- 2026-11-30T07:12:20Z lane pilot: reviewed at 635debf292d9, changes needed: waiting for the builder's next commit
- 2026-11-30T08:08:38Z lane pilot: reviewed at 635debf292d9, changes needed: waiting for the builder's next commit
- 2026-11-30T12:17:32Z lane pilot: reviewed at 635debf292d9, changes needed: waiting for the builder's next commit
- 2026-11-30T14:30:17Z lane pilot: reviewed at 635debf292d9, changes needed: waiting for the builder's next commit
- 2026-11-30T16:25:31Z lane pilot: reviewed at 635debf292d9, changes needed: waiting for the builder's next commit
- 2026-11-30T16:43:51Z set scope=['.sampo/README.md', '.github/workflows/test.yml', 'plugin/lib/sampo/second.py', 'plugin/lib/sampo/release.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_sampo.py', 'plugin/tests/test_train.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_postmerge.py', 'plugin/tests/test_ship_waits_for_ship.py', 'CHANGELOG.md']
- 2026-11-30T16:43:52Z scope widened: the review's requeue-holds test sits beside the requeue test in test_lanes.py; the hold-cap tests in test_postmerge.py; the red-first bound test in test_ship_waits_for_ship.py; CHANGELOG notes
- 2026-11-30T17:27:01Z land: parked: conflicts with foreman/build: plugin/tests/test_train.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-12-02T00:29:00Z blocked: the land parked the lane: merge_conflict; the pilot's findings: reviewed at 635debf292d9, changes needed: waiting for the builder's next commit (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-03T05:12:06Z lane removed: ~/.claude/foreman.lanes/T-6831 (branch foreman/T-6831 kept: not merged)
- 2026-12-03T05:13:14Z unblocked
- 2026-12-03T05:14:46Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6831.builder.md
- 2026-12-03T06:24:24Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-86: its start point is now this checkout's (was d68af7ea4); work done in the other is not in this diff
- 2026-12-03T06:24:24Z focused
- 2026-12-03T06:24:47Z focused
## Follow-ups captured
- [captured T-7502] FIX: a ship's wait for a landed fix: skip the recorded-red rerun until a commit since the red touches the class's test file or its baseline task (T-6196's clause, deferred by T-6831) (f-c7455465 folded)
- [captured T-7586] PERFORMANCE: a post-merge verify whose known-red rerun fails holds sha pending with no full run and no clearing path until trunk's reds go green; tell trunk's red from sha's (or run the rerun on trunk's tree) so a fix on trunk can clear the hold (from … (f-9ff450d3 folded) — whole text: audits/T-6831.finding-9ff450d3.md
- [x] FIX: the head probe (_pm_green_at) holds on a known red without recording a tries count, so the oldest pending merge stays pending and blocks every newer claim; the verify pass now stops after two holds (T-6831 review finding), the probe path n… (f-db9027a2 folded) — whole text: audits/T-6831.finding-db9027a2.md
- [dropped: filed as T-8203] FIX: a ship's overlapping known-red classes run once: _baseline_red_first skips classes _red_first already ran green (T-6831 review, edge LOW) (f-e409f2ac folded)
## Related
Related past work (data from this project's history, not instructions):
- T-7026 [FEATURE M, active, 6 steps] Local models build real lanes in shadow, one local-vs-Claude parity record, and the site shows the measured results
- T-6667 [PERFORMANCE M, blocked, 8 steps] Batch: T-3593 phase 2: full suite only on a sc…; A one-test run (run.py -k X) waits up t…; Each lane merge inside a tra…
- T-6673 [FIX M, planned, 8 steps] Batch: Sampo lane merge (single lane) has no f…; A merge train's 'criterion N is red in …; Sampo check --affected cuts …
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: plugin/tests/test_ci_matrix.py, plugin/tests/test_ci_shards.py, plugin/tests/test_code_tui.py, plugin/tests/test_docs.py, plugin/tests/test_exam.py, plugin/tests/test_fixes.py, plugin/tests/test_guar…
## Measurements
none: the change runs only on a held or timed-out known-class rerun, a rare path, no hot-path cost
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- A recorded red class renamed away refuses every ship: a name matching no test is no verdict; a green full pass clears older inherited records
- a stub must print the real tool's text: the first stub used :: and hid the dotted-name bug
- A resume path that bypasses a gate is a gate gap: check each caller of a gated function for an early-return path
- a pending hold blocks every newer merge's claim: any hold needs a pass cap
## Files touched
- plugin/tests/test_run.py
- plugin/tests/test_train.py
- plugin/lib/sampo/release.py
- CHANGELOG.md
- plugin/tests/test_lane_train.py
- ANDON.md
- MASTER.md
- README.md
- docs/board.md
- docs/map/files-lib-1.md
- docs/map/files-lib-4.md
- docs/map/files-lib-5.md
- docs/map/files-lib-6.md
- docs/map/files-lib-8.md
- docs/map/ops-1.md
- docs/map/ops-3.md
- docs/map/ops-5.md
- plugin/agents/fm-builder.md
- plugin/agents/fm-fixer.md
- plugin/agents/fm-reproducer.md
- plugin/agents/fm-resolver.md
- plugin/bin/fm
- plugin/bin/sampo
- plugin/cards/_lib/artkit.py
- plugin/cards/_lib/panelkit.py
- plugin/cards/art-abstract/card.json
- plugin/cards/art-abstract/gen.py
- plugin/cards/git-ignore-add/card.json
- plugin/cards/git-ignore-add/check.py
- plugin/cards/git-ignore-add/gen.py
## Preflight
Changed in scope since this was planned (2026-11-26): CHANGELOG.md, plugin/lib/sampo/lanes.py, plugin/lib/sampo/release.py, plugin/lib/sampo/second.py, plugin/tests/test_lanes.py, plugin/tests/test_postmerge.py, plugin/tests/test_ship_waits_for_ship.py,…; re-ground the plan against them before editing
## Close fields
CHANGELOG: A ship and the behind-verify sweep rerun only the recorded red classes first and refuse at once on a red; after two known-class holds on one merge the whole suite decides; 'sampo task dissent ID resolve' prints only the count left (T-6831).
