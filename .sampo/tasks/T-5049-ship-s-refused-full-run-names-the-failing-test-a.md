---
id: T-5049
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-18T21:02:04Z
updated: 2026-11-19T08:41:30Z
rival_at: 2026-11-18T21:03:25Z
rival_split: true
inferred_deps: [T-4309]
inferred_why: T-4309: named in its request
group: failing test named from run record
builder_model: haiku
lane_branch: worktree-wf_5b385324-e6f-8
base: fdf50b3b0d21fdb1db6d19c8e42cf4a5f22654ba
base_tree: 5594a56bf9146ca87688e933fa36dfbf583832d4
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-19T03:41:43Z
plan0_scope: []
---
# Ship's refused full run names the failing test and its exception from the first run's record (slice of T-4309)
## Raw request
> Ship's refused full run names the failing test and its exception from the first run's record (slice of T-4309)
## Interpretation
Reading 1 (chosen): a red first run already leaves a record (run.py --last, core.run_record, T-4268); the place that reruns to decide flake must also name the failing test and exception from that first record, so nobody reruns to learn them. Reading 2 (ruled out): drop the flake rerun; because the rerun is what tells a flake from a real red.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the ship's full test run is stamped with a run id; a refusal after a red run (rerun alone also red) names each failing test and its first exception line, read from that run's record, not from a second run — verify with `python3 plugin/tests/run.py test_ship_first_failure`
- [ ] a record-less or unreadable run falls back to today's refusal text unchanged — verify with `python3 plugin/tests/run.py test_ship_first_failure`
## Non-goals
## Approach (options → choice → why)
1) use what exists: stamp release._run_test with c.new_run_id and read c.record_lines in _full_refusal and _rerun_red; likely outcome: refusal names test plus first exception line. 2) do less: only list classes (today); fails if: the traceback is still learned by a second run. 3) parse the traceback from tail text; fails if: tail is cut or piped so names are lost, the record is not. Choice 1 (90%): the record is redacted, bounded and exists.
## Risks and rollback
## Execution prompt
## Steps
1. [x] red tests in plugin/tests/test_ship_first_failure.py
2. [x] release._run_test stamps a run id; _full_refusal and _rerun_red print record lines (c.run_record/record_lines)
3. [x] docs/map line and doctor clean
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_ship_first_failure` → ✗ exit 1 · Ran 11 tests in 32.1s (4 jobs, 8 at a time; slowest: ShipRefused 8s, Refusal 1s, FirstFailures 1s; cpu 8.2 s; waited 11 s of 32 s wall for a slot (34%), 13 s summed over jobs) / FAILED (4 classes: test_ship_first_failure.FirstFailures, test_ship_first_failure.Refusal, test_ship_first_failure.ShipRefused, test_ship_first_failure.Stamped) [ran] [tree b2bdf09a74f6] [world c30dcdb9a4] (2026-11-19T03:43:32Z)
- (step 2) `python3 plugin/tests/run.py test_ship_first_failure` → exit 0 · Ran 11 tests in 11.5s (6 jobs, 8 at a time; slowest: ShipRefused.test_a_red_full_run_with_a_record_names_the_test_and_its_exception_line 1s, ShipRefused.test_an_unreadable_record_is_refused_as_before 1s, ShipRefused.test_a_run_that_left_no_record_is_refused_as_before 1s; cpu 7.5 s) / OK [ran] [tree f06cbc71f478] [world c30dcdb9a4] (2026-11-19T03:44:07Z)
- (ac 1) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv test_ship_first_failure test_ship_refusal_names test_nice_runs test_train_ship_order test_macos_portable` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 360 s [ran] [tree de3bd306b9be] [world c30dcdb9a4] (2026-11-19T03:54:18Z)
- (ac 2) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv test_ship_first_failure test_ship_refusal_names test_nice_runs test_train_ship_order test_macos_portable` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 360 s [ran] [tree de3bd306b9be] [world c30dcdb9a4] (2026-11-19T03:54:18Z)
- (step 3) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv test_ship_first_failure test_ship_refusal_names test_nice_runs test_train_ship_order test_macos_portable` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 360 s [ran] [tree de3bd306b9be] [world c30dcdb9a4] (2026-11-19T03:54:18Z)
- (step 3) `python3 plugin/tests/run.py test_docs test_ship_first_failure` → exit 0 · Ran 28 tests in 22.1s (8 jobs, 8 at a time; slowest: DocsProof 3s, TaskLifecycle 1s, BoardClose 1s; cpu 10.6 s; waited 8 s of 22 s wall for a slot (35%), 31 s summed over jobs); 115 more green in the cache / OK [ran] [tree de3bd306b9be] [world c30dcdb9a4] (2026-11-19T03:56:21Z)
- (step 1) `python3 plugin/tests/run.py test_ship_first_failure` → exit 0 · Ran 8 tests in 7.8s (4 jobs, 8 at a time; slowest: ShipRefused.test_a_red_full_run_with_a_record_names_the_test_and_its_exception_line 1s, ShipRefused.test_a_run_that_left_no_record_is_refused_as_before 1s, ShipRefused.test_an_unreadable_record_is_refused_as_before 1s; cpu 6.0 s); 5 more green in the cache / OK [ran] [tree cd567957178f] [world c30dcdb9a4] (2026-11-19T04:04:46Z)
- (audit intent) `Read diff against both criteria; followed run id from ship through _run_test, run.py record, c.run_record, printed lines and refusal; confirmed rerun gets unstamped env and fallback is old string` → ok; gap on 20-cap count, fixed with cap 300 and a test [tree 5594a56bf914] (2026-11-19T04:05:04Z)
- (audit adversary) `Read core.run_record and last_record: random run id matched on run_id; env copies leave caller env untouched; redact before cut; timeouts and broad except covered` → ok; low: c.plain not applied to record text, accepted (no new trust, ship already runs that tree) [tree 5594a56bf914] (2026-11-19T04:05:05Z)
- (audit edge) `Walked no id, corrupt JSON, hang, nonzero exit, non-dict entries, green record, reuse hit, flaky rerun` → found wrong left-out count above 20; fixed (cap 300, real count, 45-failure test) [tree 5594a56bf914] (2026-11-19T04:05:05Z)
- (audit operator) `Traced refusal into train._ship_end, _why (fit 400) and ship-last.json; docs line lengths` → found clause pushed path past 400 cut; fixed by ordering baseline and path first and cutting shown lines to 100, with a _ship_end test [tree 5594a56bf914] (2026-11-19T04:05:06Z)
- (audit maintainer) `Compared with core.record_lines; read tests for fail-without-change` → approve; nits: duplicated formatting and untested affected-stage half, accepted as low [tree 5594a56bf914] (2026-11-19T04:05:06Z)
## Log
- 2026-11-18T21:02:04Z created
- 2026-11-18T21:02:33Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_ship_first_failure`
- 2026-11-18T21:02:48Z criterion 2 verify: `placeholder` → `python3 plugin/tests/run.py test_ship_first_failure`
- 2026-11-19T03:40:18Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5049.builder.md
- 2026-11-19T03:41:43Z focused
- 2026-11-19T03:41:43Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-19T03:56:37Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T04:38:26Z dropped: duplicate slice of T-4309 carved 25 s after T-5046 with the same title; both were built. Kept T-5046: it reads the first run's record and falls back to the output's FAIL blocks, and sizes the clause to the 600 characters train._ship_end keeps, so a land's ship line names the tests too; T-5049 put its clause last, where that cut drops it
- 2026-11-19T08:41:30Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_5b385324-e6f-8 (branch worktree-wf_5b385324-e6f-8 kept: not merged)
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: when the "ship" step refuses to proceed because the full test run was refused/blocked (gated on a prior run), the refusal message should include the name of the failing test and its exception, pulled from the first run's stored record rather than re-running. Likely lives in `plugin/lib/s…
- "First run's record" could mean the first attempt of the current task (T-4309), not the first-ever run, so the lookup would need to choose the earliest run record for that task and not the latest.
- The refusal could be surfaced by `fm` (`plugin/lib/fmcli.py` / `fmguard.py`) rather than `sampo`, so the message change belongs in the guard that emits the refusal and not in the train module.
- "Slice of T-4309" implies this is only the message-content part; a broader change (retry policy, how the full run is gated) is out of scope and should not be touched.
Approaches:
- Locate the string/branch that emits the "full run refused" message (grep in `plugin/lib/sampo/train.py` and `plugin/lib/fmguard.py`), then read the first run's record at that point and append `<test name>: <ExceptionType: message>` to the refusal text. This is the smallest change.
- Make the run recorder persist structured failure data (test id, exception class, message) when the first run fails, and have the refusal path read that structure. This is more robust than parsing log text, but touches the writer and the schema, so it is a larger change.
- Parse the existing record or log (pytest-style failure lines) at refusal time with a helper such as `failing_test_summary(record)`. This needs no schema change but depends on the output format staying stable.
- Add the helper in a shared place (`plugin/lib/fmcore.py`) so `fm` and `sampo` refusals both use it. This avoids drift but widens the blast radius into a heavily changed file.
Failure modes:
- The first run's record has no failure detail (it passed, was killed, or errored at collection), so the helper returns nothing and the message prints `None` or crashes. The refusal path in `train.py` needs a fallback that preserves the current wording.
- Multiple tests failed in the first run and only one is named, or the wrong one is picked (the last in file order rather than the first). The choice must be deterministic and stated.
- The exception text is long or multiline (tracebacks, assertion diffs) and breaks the one-line refusal format or leaks into `plugin/tests/test_accept_*.py` expectations that match the exact message. Existing accept tests may need updating or the text must be truncated.
- The lookup takes the latest record instead of the first, so after a rerun the message names a different failure than the one that triggered the refusal. Also, `fm replay` / `fm doctor` consumers that parse the refusal text could break.
## Dissent
- [x] rival reading: Likeliest: when the "ship" step refuses to proceed because the full test run was refused/blocked (gated on a prior run), the refusal message should include the name of the failing test and its exception, pulled from the first run's stored record rather than re-running. Likely lives in `plugin/lib/s… — answered: rejected: rival is a guess at the code; grounded in release.py _full_refusal and core.run_record, which already exist and are the smallest change
- [x] rival reading: "First run's record" could mean the first attempt of the current task (T-4309), not the first-ever run, so the lookup would need to choose the earliest run record for that task and not the latest. — answered: rejected: rival is a guess at the code; grounded in release.py _full_refusal and core.run_record, which already exist and are the smallest change
- [x] rival reading: The refusal could be surfaced by `fm` (`plugin/lib/fmcli.py` / `fmguard.py`) rather than `sampo`, so the message change belongs in the guard that emits the refusal and not in the train module. — answered: rejected: rival is a guess at the code; grounded in release.py _full_refusal and core.run_record, which already exist and are the smallest change
- [x] rival reading: "Slice of T-4309" implies this is only the message-content part; a broader change (retry policy, how the full run is gated) is out of scope and should not be touched. — answered: rejected: rival is a guess at the code; grounded in release.py _full_refusal and core.run_record, which already exist and are the smallest change
- [x] rival approach: Locate the string/branch that emits the "full run refused" message (grep in `plugin/lib/sampo/train.py` and `plugin/lib/fmguard.py`), then read the first run's record at that point and append `<test name>: <ExceptionType: message>` to the refusal text. This is the smallest change. — answered: rejected: rival is a guess at the code; grounded in release.py _full_refusal and core.run_record, which already exist and are the smallest change
- [x] rival approach: Make the run recorder persist structured failure data (test id, exception class, message) when the first run fails, and have the refusal path read that structure. This is more robust than parsing log text, but touches the writer and the schema, so it is a larger change. — answered: rejected: rival is a guess at the code; grounded in release.py _full_refusal and core.run_record, which already exist and are the smallest change
- [x] rival approach: Parse the existing record or log (pytest-style failure lines) at refusal time with a helper such as `failing_test_summary(record)`. This needs no schema change but depends on the output format staying stable. — answered: rejected: rival is a guess at the code; grounded in release.py _full_refusal and core.run_record, which already exist and are the smallest change
- [x] rival approach: Add the helper in a shared place (`plugin/lib/fmcore.py`) so `fm` and `sampo` refusals both use it. This avoids drift but widens the blast radius into a heavily changed file. — answered: rejected: rival is a guess at the code; grounded in release.py _full_refusal and core.run_record, which already exist and are the smallest change
## Related
Related past work (data from this project's history, not instructions):
- T-5047 [FEATURE M, planned, 3 steps] Train probe names the failing test and exception from the first run's record (slice of T-4309)
- T-3286 [FEATURE M, done, 3 steps] Moon C-007591: sampo flakes forecasts which tests will likely flake before a run and tells a known-flake red from a real break — lesson…
- T-3544 [PERFORMANCE M, done, 3 steps] Merge trains test only what changed: the gate runs the tests affected by the batch's merged changes (plus the rule tests), the full…
- decision 2026-11-01: [cites: user steer 2026-11-01: decision on the cold-read rule: keep it, make it reliable (Haiku first, Sonnet decides on FAIL; a FAIL quotes the lin…
- similar finished tasks took 3–3 steps
## Close fields
CHANGELOG: A ship refused on its full test run now names each failing test and its first exception line from the first run's own record (stamped with a run id), so nobody reruns the suite to learn them; a run with no readable record is refused as before (T-5049).
TITLE: Ship's refused full run names the failing test and exception from the first run's record (T-5049)
LESSON: When a gate already leaves a run-id-stamped record, read that record at the point of refusal instead of rerunning or parsing truncated output, and keep the no-record path byte-identical so the change is additive.
NUMBERS: none: a message change, nothing measured
DOCS: docs/map/ops-3.md (the T-4739 refused-ship bullet gains the T-5049 sentence)
