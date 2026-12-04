---
id: T-3365
type: FEATURE
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/bench.py, plugin/tests/test_bench.py]
depends_on: []
source: followup
created: 2026-11-06T05:55:18Z
updated: 2026-11-19T16:29:21Z
builder_model: haiku
base: fdf50b3b0d21fdb1db6d19c8e42cf4a5f22654ba
base_tree: 5594a56bf9146ca87688e933fa36dfbf583832d4
predict_minutes: 3
predict_attempts: 1
plan0_at: 2026-11-18T03:11:17Z
plan0_scope: [plugin/lib/sampo/bench.py, plugin/tests/test_bench.py]
builder_returned: 2026-11-18T05:53:28Z
lane_stop: merged 2026-11-19T12:23:31Z
verified: strong
lane_verified: d43457888002e3bea6f178854837ff10b45099b5
---
# Benchmark sessions run unattended on a time budget: a session that stops early without claiming done gets a fixed 'I'm away, use your defaults' nudge at most 3 times (each counted), and each run records questions (AskUserQuestion plus replies ending in a question), stalls and interventions
## Raw request
> Benchmark sessions run unattended on a time budget: a session that stops early without claiming done gets a fixed 'I'm away, use your defaults' nudge at most 3 times (each counted), and each run records questions (AskUserQuestion plus replies ending in a question), stalls and interventions
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] with a fake claude that stops early twice, the session gets two nudges and the run records questions, stalls and interventions — verify with `python3 plugin/tests/run.py test_bench`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] fake-claude test, red
2. [x] nudge loop and counts in _session
## Resume here
<!-- auto -->
- 2026-11-18T04:58:46Z steps 2/2 done
- git: worktree-agent-a0352656820624e0d; 3 uncommitted: plugin/lib/sampo/bench.py, plugin/lib/sampo/cli.py, plugin/tests/test_bench.py
- touched since last checkpoint: .fm-scratch/edit1.json, .fm-scratch/edit2.json, plugin/tests/test_bench.py, .fm-scratch/edit3.json, plugin/lib/sampo/bench.py, .fm-scratch/edit4.json, plugin/lib/sampo/cli.py
## Docs impact
none: the --nudges flag help text is the documentation.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_bench -k unattended` → exit 0 · Ran 8 tests in 11.5s (8 jobs, 8 at a time; slowest: Bench.test_unattended_at_most_three_nudges 2s, Bench.test_unattended_a_session_that_stops_early_twice_gets_two_nudges_and_the_run_records_them 2s, Bench.test_unattended_a_session_that_claims_done_is_not_nudged 2s; cpu 8.2 s; waited 10 s of 12 s wall for a slot (85%), 36 s summed over jobs) / OK [ran] [tree 13750b017e33] [world c30dcdb9a4] (2026-11-18T03:22:40Z)
- (step 2) `python3 plugin/tests/run.py test_bench` → exit 0 · Ran 13 tests in 260.2s (11 jobs, 8 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 26s, SoakStorm 7s, StageBench.test_the_bench_counts_only_calls_made_while_the_test_run_lived 6s; cpu 123.9 s; waited 241 s of 260 s wall for a slot (92%), 1311 s summed over jobs); 113 more green in the cache / OK [ran] [tree 13750b017e33] [world c30dcdb9a4] (2026-11-18T03:27:05Z)
- (audit intent) `fm-reviewer pass on 126b4c9e1, six findings re-read in df600f4c2 (bench.py _session, claims_done, _compactions)` → early stop nudged at most N times inside one timeout; questions, stalls and interventions recorded and shown in run, show, compare and gate; repro reuses the recorded count [tree 21b52b2073ae] (2026-11-18T05:49:50Z)
- (audit edge) `a reply ending in a question, a negated done, a timed-out last turn, a budget spent mid-run, a hostile session id` → question or negation is not done; a nudge needs max(60 s, 10 pct of timeout) left; a timed-out turn keeps the last result and session id; no nudge past the budget; ids fullmatch a 1-80 char word class before any glob [tree 21b52b2073ae] (2026-11-18T05:49:50Z)
- (audit self) `read the bench.py diff of both commits myself after the review round` → nudge loop bounded by count, time floor and budget; overshoot at most one turn, caught by the budget check; tests cover the claim table and two-nudge fake claude [tree 21b52b2073ae] (2026-11-18T05:49:56Z)
- (audit adversary) `session ids and transcript paths from claude's output, the nudge text sent back` → ids fullmatched before glob with the home path escaped; the nudge is a fixed string, never built from reply text [tree 21b52b2073ae] (2026-11-18T05:49:56Z)
- (ac 1) `python3 plugin/tests/run.py test_bench` → exit 0 · Ran 73 tests in 74.4s (23 jobs, 8 at a time; slowest: Bench 53s, StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 28s, SweBench 5s; cpu 182.6 s; waited 31 s of 74 s wall for a slot (42%), 102 s summed over jobs); 86 more green in the cache / OK [ran] [tree 8f8d0dadaeeb] [world c30dcdb9a4] (2026-11-19T12:29:48Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip df600f4c2)` → as recorded before the merge, after lane tip df600f4c2 [tree 8f8d0dadaeeb] (2026-11-19T12:29:48Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip df600f4c2)` → as recorded before the merge, after lane tip df600f4c2 [tree 8f8d0dadaeeb] (2026-11-19T12:29:48Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip df600f4c2)` → as recorded before the merge, after lane tip df600f4c2 [tree 8f8d0dadaeeb] (2026-11-19T12:29:48Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip df600f4c2)` → as recorded before the merge, after lane tip df600f4c2 [tree 8f8d0dadaeeb] (2026-11-19T12:29:48Z)
## Log
- 2026-11-06T05:55:18Z created
- 2026-11-18T03:10:33Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3365.builder.md
- 2026-11-18T03:11:17Z focused
- 2026-11-18T03:11:17Z predicted from its closes: 3 min, 1 attempt(s)
- 2026-11-18T04:41:32Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-18T05:46:55Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-18T05:50:01Z scope: cli.py gains the --nudges flag on bench run, duel and versions; the flag belongs beside the harness it drives
- 2026-11-18T06:59:42Z merge clash with T-3364 (bench.py; train 2): merge trunk into the lane once train 2 lands, then train 3
- 2026-11-19T12:23:31Z merged worktree-agent-a0352656820624e0d in merge train
- 2026-11-19T12:30:03Z done
- 2026-11-19T12:30:08Z committed aaf23d9db (1 file)
- 2026-11-19T12:30:17Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a0352656820624e0d
- 2026-11-19T16:29:21Z verified: the full suite is green on 787233b4a, which contains d43457888
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-1242 [FEATURE L, done, 3 steps] Marathon showcase: a long unattended run that keeps finishing work across forced compactions, Foreman vs plain Claude Code, cheap (Haik…
- T-3340 [FEATURE M, done, 2 steps] Benchmark queue fixture: bench/spec-suite/queue.py (make.py --suite queue) builds 12 candidate tasks on hard's invoicing package (keep-…
- research T-4380-review: Approve with nits. Items 1 and 2 are the ones worth fixing before merge. [stale: plugin/lib/sampo/smith.py changed since it was written]
- decision 2026-11-04: [revisited: No mid-run questions] [cites: user steer 2026-11-04T00:02Z: stop asking me for stuff, keep going] [check: fm outcomes --questions --none…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_bench.py, plugin/tests/test_core.py, plugin/tests/test_rename_scan.py
## Preflight
Changed in scope since this was planned (2026-11-06): plugin/lib/sampo/bench.py, plugin/tests/test_bench.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: Benchmark sessions run unattended on a time budget: an early stop is nudged up to 3 times (`--nudges N`, 0 for an un-nudged baseline) only while enough time is left, and each run records questions, stalls and interventions, shown in compare and the gate (T-3365).
TITLE: Benchmark sessions run unattended: bounded nudges, recorded questions, stalls and interventions (T-3365)
LESSON: Measure whether a tool's cost figure is per call or cumulative before summing it across resumed turns.
NUMBERS: none: behavior change in the bench harness, no metric moved.
DOCS: none: the --nudges flag help text is the documentation.
## Measurements
none: behavior change in the bench harness, no metric moved.
## Lessons
- Measure whether a tool's cost figure is per call or cumulative before summing it across resumed turns.
## Files touched
- plugin/tests/test_bench.py
- plugin/lib/sampo/bench.py
- .fm-scratch/edit1.json
- .fm-scratch/edit2.json
- .fm-scratch/edit3.json
- .fm-scratch/edit4.json
- plugin/lib/sampo/cli.py
