---
id: T-5038
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-18T21:00:37Z
updated: 2026-11-25T19:31:05Z
inferred_deps: [T-4336]
inferred_why: T-4336: named in its request
builder_model: haiku
base: 205e66afab19a63c750bab4349bd5f7506e66da1
base_tree: 8c125ce0ca237184f19641553680c296ff6fbbd7
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-19T03:40:33Z
plan0_scope: []
reviewed_tip: 95633d53cdc29b3c52d9c25418630799d6185d71
lane_stop: merged 2026-11-21T21:03:01Z
verified: strong
unproven: [docs]
---
# Night tick runs the long-horizon exam on a schedule when due and in budget (slice of T-4336)
## Raw request
> Night tick runs the long-horizon exam on a schedule when due and in budget (slice of T-4336)
## Interpretation
Reading 1 (chosen): a long.due(p) helper plus one night.py candidate that runs the long-horizon exam weekly under the budget guard. Reading 2 (ruled out): hooking it into kalevala.step, because the night tick already owns scheduling of exams (gap, model bench) and its budget and sensitivity checks.
## Assumptions (confidence)
## Acceptance criteria
- [x] night.candidates lists a long-horizon exam step only when long.due says no graded long line in 7 days, not sensitive, budget not degraded — verify with `nice -n 10 python3 plugin/tests/run.py test_night`
## Non-goals
## Approach (options → choice → why)
1) use what exists: copy the gap_pending/bench_due pattern: long.due(p) true when no graded long line in 7 days; night.py appends the step with budget.estimate, skipped when sensitive or budget.degrade. likely outcome: about 40 lines. 2) do less: document a cron line. fails if: nothing runs unattended. 3) run it inside kalevala step. fails if: it spends outside the night budget. Choice 1 (85%): same pattern as the existing exam steps.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/night.py, docs/map/ops-3.md, plugin/lib/sampo/kalevala.py, plugin/tests/test_kalevala.py, plugin/lib/sampo/moonscale.py.
## Execution prompt
## Steps
1. [x] failing tests first in plugin/tests/test_night.py
2. [x] long.due(p) helper plus the night.py step with a budget.estimate
## Resume here
## Docs impact
docs/map/files-lib-2.md (the fmlong line gains the cycle verb and the night schedule)
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_night -k NightLong` → exit 0 · Ran 6 tests in 19.4s (1 jobs, 8 at a time; slowest: NightLong 2s; cpu 1.6 s) / OK [ran] [tree c8020aa64ca6] [world c30dcdb9a4] (2026-11-19T03:43:23Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_night` → exit 0 · Ran 67 tests in 459.7s (27 jobs, 8 at a time; slowest: Night.test_a_night_records_the_tasks_the_queue_closed_and_the_digest_says_so 11s, Night.test_a_night_runs_its_jobs_and_the_digest_says_so 9s, NightTimers 4s; cpu 33.6 s; waited 446 s of 460 s wall for a slot (97%), 1412 s summed over jobs) / OK [ran] [tree c8020aa64ca6] [world c30dcdb9a4] (2026-11-19T03:51:08Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_night -k NightLong` → exit 0 · Ran 6 tests in 2.5s (1 jobs, 8 at a time; slowest: NightLong 0s; cpu 1.2 s) / OK [ran] [tree c8020aa64ca6] [world c30dcdb9a4] (2026-11-19T04:07:37Z)
- (step 2) `python3 plugin/tests/run.py test_night test_long` → exit 0 · Ran 19 tests in 56.2s (19 jobs, 8 at a time; slowest: Night.test_a_night_records_the_tasks_the_queue_closed_and_the_digest_says_so 16s, Night.test_a_night_runs_its_jobs_and_the_digest_says_so 9s, Approvals 3s; cpu 28.8 s; waited 24 s of 56 s wall for a slot (43%), 117 s summed over jobs); 125 more green in the cache / OK [ran] [tree 23bd073d430b] [world c30dcdb9a4] (2026-11-19T04:17:38Z)
- (audit intent) `traced night.jobs through cycle to long.run and long.grade against the criterion` → Changes needed (per-arm due, stale run); fixed in b5e07621e [tree 5594a56bf914] (2026-11-19T04:18:05Z)
- (audit adversary) `checked argv construction, run id shape, where trust is enforced` → No argv injection; trust now pre-flighted before spend in cycle; fixed [tree 5594a56bf914] (2026-11-19T04:18:05Z)
- (audit edge) `read newest_run, due, load, grade for corrupt and failed inputs` → corrupt run.json, all-errored session, future-dated at: all fixed with tests [tree 5594a56bf914] (2026-11-19T04:18:08Z)
- (audit operator) `multiplied out two-arm cost vs default budget and retry loop` → per-arm due plus cycle-failed cooldown fixed; weekly rerun of newest run documented [tree 5594a56bf914] (2026-11-19T04:18:09Z)
- (audit maintainer) `read tests, help text, docs hunk against the diff` → failure-path tests added; cli help noted as low [tree 5594a56bf914] (2026-11-19T04:18:10Z)
- (audit intent) `fm-reviewer 2026-11-19: Read the single criterion against night.jobs, long.due and the merged NAMES tuple, and checked that NightLong has tests for due, per-arm, sensitive, degraded and no-run cases.` → Met: jobs() lists "long exam <arm>" only when not sensitive, budget.degrade is clear and the arm has no graded long line in 7 days, and the merge kept both "long exam" and trunk's "headroom" in NAMES (night.py:33); I could not run the tests. [tree 332b49601fa0] (2026-11-19T15:13:07Z)
- (audit edge) `fm-reviewer 2026-11-19: Read long.due, newest_run, the cycle verb and grade for corrupt exam.jsonl lines, wrong-shape run.json, future-dated lines, a missing run, an untrusted source and an all-errored run.` → Handled with tests, except a crash inside run() after spend that is not a trust, no-answer or grade failure leaves no cooldown, so the arm retries the next night. [tree 332b49601fa0] (2026-11-19T15:13:07Z)
- (audit adversary) `fm-reviewer 2026-11-19: Traced argv construction (run id from the RUN regex, arm from SESSIONS), the trust check before spend (_may_run) and the Haiku-smoke exclusion.` → No injection or guard bypass: argv is a fixed list with a regex-matched id, and an untrusted src is refused before any session spends; the change does not touch the guard, hooks, secrets or redaction. [tree 332b49601fa0] (2026-11-19T15:13:07Z)
- (audit operator) `fm-reviewer 2026-11-19: Multiplied out cost: 2 session arms x 3 goals x about $0.5 per estimate at most once a week, each arm gated by budget.estimate, budget.degrade and the per-command cap, and checked where jobs() is called.` → About $3 a week at the fallback estimate, serial inside the night; night.jobs also runs from outcomes.py:1339, where due() adds up to three whole-file reads of exam.jsonl plus a run listing on each call. [tree 332b49601fa0] (2026-11-19T15:13:07Z)
- (audit intent) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer intent pass covers it: Read the single criterion against night.jobs, long.due and the merged NAMES tuple, and checked that NightLong has tests for due, per-arm, sen` → Met: jobs() lists "long exam <arm>" only when not sensitive, budget.degrade is clear and the arm has no graded long line in 7 days, and the merge kept both "long exam" and trunk's "headroom" in NAMES (night.py:33); I could not run the tests. [tree 054d491f5f54] (2026-11-19T16:53:03Z)
- (audit adversary) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer adversary pass covers it: Traced argv construction (run id from the RUN regex, arm from SESSIONS), the trust check before spend (_may_run) and the Haiku-smoke exclu` → No injection or guard bypass: argv is a fixed list with a regex-matched id, and an untrusted src is refused before any session spends; the change does not touch the guard, hooks, secrets or redaction. [tree 054d491f5f54] (2026-11-19T16:53:03Z)
- (audit edge) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer edge pass covers it: Read long.due, newest_run, the cycle verb and grade for corrupt exam.jsonl lines, wrong-shape run.json, future-dated lines, a missing run, an u` → Handled with tests, except a crash inside run() after spend that is not a trust, no-answer or grade failure leaves no cooldown, so the arm retries the next night. [tree 054d491f5f54] (2026-11-19T16:53:03Z)
- (audit operator) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer operator pass covers it: Multiplied out cost: 2 session arms x 3 goals x about $0.5 per estimate at most once a week, each arm gated by budget.estimate, budget.degr` → About $3 a week at the fallback estimate, serial inside the night; night.jobs also runs from outcomes.py:1339, where due() adds up to three whole-file reads of exam.jsonl plus a run listing on each call. [tree 054d491f5f54] (2026-11-19T16:53:03Z)
- (audit maintainer) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer maintainer pass covers it: Read the NightLong tests, help text, docs hunk and the Python card against the diff.` → Changes needed. No failure-path test for newest_run, the cycle test mocks both run and grade, help text omits cycle in cli.py, and the docs hunk serves no plan step. New functions lack type hints, as does the surrounding file. test_night.py needs no further edit beyond these additions. No mutable de [tree 054d491f5f54] (2026-11-19T16:53:04Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_night` → ✗ exit 1 · Ran 82 tests in 31.7s (27 jobs, 16 at a time; slowest: Night.test_a_night_records_the_tasks_the_queue_closed_and_the_digest_says_so 10s, Night.test_a_night_runs_its_jobs_and_the_digest_says_so 10s, NightTimers 4s; cpu 36.8 s); 12 more green in the cache / FAILED (1 classes: test_night.KalevalaNight) [ran] [tree e6103fce75a0] [world c30dcdb9a4] (2026-11-21T21:16:33Z)
- `fm prove --infra` → ✗ exit 1 · fail     install.sh [shellcheck]: exit 1: In install.sh line 109: | mkdir -p -m 700 "$SAMPO_HOME/state"   # T-2282: private when new (an existing folder keeps its mode): prove's trust reads it | ^-- SC2174 (warning): When used with -p, -m only applies to the deepest directory. / infra: 0 passed, 1 failed, 0 unproven [ran] [tree e6103fce75a0] [world c30dcdb9a4] (2026-11-21T21:16:33Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_night` → ✗ exit 1 · Ran 44 tests in 53.0s (11 jobs, 16 at a time; slowest: KalevalaNight 4s, NightTimers 4s, NightInstall 3s; cpu 22.5 s; waited 34 s of 53 s wall for a slot (63%), 166 s summed over jobs; left free slots to others: a priority run 4 s of 53 s wall); 54 more green in the cache / FAILED (1 classes: test_night.KalevalaNight) [ran] [tree 334d6f06066b] [world c30dcdb9a4] (2026-11-22T02:08:41Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 334d6f06066b] [world c30dcdb9a4] (2026-11-22T02:08:41Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_night` → exit 0 · Ran 59 tests in 29.2s (33 jobs, 16 at a time; slowest: Night.test_a_night_runs_its_jobs_and_the_digest_says_so 5s, Night.test_a_night_records_the_tasks_the_queue_closed_and_the_digest_says_so 5s, NightInstall 4s; cpu 38.4 s; waited 8 s of 29 s wall for a slot (28%), 80 s summed over jobs); 25 more green in the cache / OK [ran] [tree fde86782024e] [world c30dcdb9a4] (2026-11-22T02:46:26Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree fde86782024e] [world c30dcdb9a4] (2026-11-22T02:46:26Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 95633d53c)` → as recorded before the merge, after lane tip 95633d53c [tree fde86782024e] (2026-11-22T02:46:26Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 95633d53c)` → as recorded before the merge, after lane tip 95633d53c [tree fde86782024e] (2026-11-22T02:46:26Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 95633d53c)` → as recorded before the merge, after lane tip 95633d53c [tree fde86782024e] (2026-11-22T02:46:26Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 95633d53c)` → as recorded before the merge, after lane tip 95633d53c [tree fde86782024e] (2026-11-22T02:46:26Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 95633d53c)` → as recorded before the merge, after lane tip 95633d53c [tree fde86782024e] (2026-11-22T02:46:26Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree cee9961689ce] [world c30dcdb9a4] (2026-11-22T05:25:18Z)
- (audit intent) `fm-reviewer (Sonnet) read each task's merge diff on trunk foreman/build on 2026-11-22, read-only, findings verified against the code; LOW findings captured or noted in the lens` → approve: criterion met; tests cover due, per-arm, sensitive, degraded and no-run [tree cee9961689ce] (2026-11-22T05:25:18Z)
- (audit adversary) `fm-reviewer (Sonnet) read each task's merge diff on trunk foreman/build on 2026-11-22, read-only, findings verified against the code; LOW findings captured or noted in the lens` → approve: fixed argv with a regex-matched run id; _may_run before spend; no hashing [tree cee9961689ce] (2026-11-22T05:25:18Z)
- (audit edge) `fm-reviewer (Sonnet) read each task's merge diff on trunk foreman/build on 2026-11-22, read-only, findings verified against the code; LOW findings captured or noted in the lens` → approve with nits: LOW a crash in run() after spend writes no cooldown (captured); exam.jsonl read up to 3 times per jobs() [tree cee9961689ce] (2026-11-22T05:25:18Z)
## Log
- 2026-11-18T21:00:37Z created
- 2026-11-18T21:00:55Z criterion 1 verify: `placeholder` → `nice -n 10 python3 plugin/tests/run.py test_night`
- 2026-11-19T03:40:17Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5038.builder.md
- 2026-11-19T03:40:33Z focused
- 2026-11-19T03:40:33Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-19T04:07:47Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T15:13:04Z review nit (LOW) plugin/lib/sampo/long.py:1299: The cycle verb records _cycle_failed only for a trust refusal, an all-errored run or a grade ValueError. If run() raises partway through, for example a session thread's exception out of pool.map after some goals were billed, no cooldown is written and the exam is retried the next night. Fix: Wrap the run() call in the cycle branch in try/except Exception, call _cycle_failed(p, agent) and re-raise. Leave BudgetError out, since nothing was spent.
- 2026-11-19T15:13:05Z review nit (LOW) plugin/lib/sampo/night.py:133: jobs() calls long.due(p), then long.due(p, a) per arm, and each call re-reads and parses all of exam.jsonl. night.jobs is also called from outcomes.py:1339, so the file is read up to three times per call. The file grows with every exam line. Fix: Compute the due arms once, for example due_arms = [a for a in long.SESSIONS if long.due(p, a)], and drop the redundant long.due(p) call.
- 2026-11-19T15:13:05Z review nit (LOW) plugin/lib/sampo/night.py:33: Cosmetic: the long-exam job names are "long exam foreman" and "long exam plain", and only the prefix "long exam" is in NAMES. fm night --only "long exam" works through the startswith match at line 695, but --only "long exam foreman" is refused as an unknown job. Fix: Optionally add the two arm names to NAMES, or note in the help text that --only takes the prefix.
- 2026-11-19T16:53:04Z check started on 95633d53c (pid 1017875, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5038.log)
- 2026-11-19T16:53:04Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T19:25:21Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-21T21:03:01Z merged worktree-wf_317f4bfd-770-7 in merge train
- 2026-11-21T21:16:34Z land: close refused: T-5038 not finished; failing (recorded):; ac 1: nice -n 10 python3 plugin/tests/run.py test_night → ✗ exit 1 · Ran 82 tests in 31.7s (27 jobs, 16 at a time; slowest: Night.test_a_night_records_the_tasks_the_queue_closed_and_the_digest_says_so 10s, Night.test_a_night_runs_its_jobs_and_the_digest_says_so 10s, NightTimers 4s; cpu 36.8 s); 12 more green in the cache / FAILED (1 classes: test_night.Ka… @ 243f9412dffc 95633d53c 5655358fee6c
- 2026-11-22T00:37:00Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T02:08:41Z land: close refused: T-5038 not finished; failing (recorded):; ac 1: nice -n 10 python3 plugin/tests/run.py test_night → ✗ exit 1 · Ran 44 tests in 53.0s (11 jobs, 16 at a time; slowest: KalevalaNight 4s, NightTimers 4s, NightInstall 3s; cpu 22.5 s; waited 34 s of 53 s wall for a slot (63%), 166 s summed over jobs; left free slots to others: a priority run 4 s of 53 s wall); 54 more green in the cache / FAILED (1 cla… @ 771f7f1ff389 95633d53c c17377dad809
- 2026-11-22T02:46:30Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T02:46:39Z done
- 2026-11-22T02:46:47Z committed 1172232dd (1 file)
- 2026-11-22T02:46:51Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_317f4bfd-770-7
- 2026-11-25T19:31:05Z not reverted: test_art_card_pair.Check, test_cli.HelpRegistrations, test_docs.PluginFiles, test_guard.KnownVars, test_kalevala_landed.Landed, test_map_room.MapRoom, test_panels_term.Look, test_panels_term.Width, test_readme_claims.ReadmeClaims, test_run.EnvClassified, test_selfcheck.SelfCheck, test_state_write_inventory.StateWriteInventory, test_suite_hygiene.SuiteHygiene already fail on d6cc22322's first parent
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5037 [FEATURE M, active, 2 steps] Kalevala gen records the held-out scorecard and long-horizon row and feeds them into the next pack (slice of T-4336)
- T-5025 [FEATURE M, active, 1 steps] kalevala select records what landed and each item's measured effect (slice of T-4337)
- T-5043 [FEATURE M, active, 1 steps] Kalevala result cache and geometric level budget (slice of T-4339)
- decision 2026-11-06: T-3082 closes with the drive's Stop hook not running Kalevala rounds; night runs them. Wiring the drive (and handing gen-1 seeds to sessions) is T-3…
## Close fields
CHANGELOG: The night tick now runs the long-horizon exam's foreman and plain arms weekly on the newest long run, when no graded long line is under 7 days old, the project is not sensitive and the budget guard is clear (T-5038).
TITLE: Night tick runs the long-horizon exam weekly when due and in budget (T-5038)
LESSON: A scheduled job that must leave a "done" record has to be one command that both does the work and writes the record. Otherwise "due" never clears and the job repeats every night.
NUMBERS: none: a scheduling feature, no metric moves
DOCS: docs/map/files-lib-2.md (the fmlong line gains the cycle verb and the night schedule)
## Measurements
none: a scheduling feature, no metric moves
## Lessons
- A scheduled job that must leave a "done" record has to be one command that both does the work and writes the record. Otherwise "due" never clears and the job repeats every night.
## Files touched
- plugin/tests/test_night.py
- plugin/lib/sampo/long.py
- plugin/lib/sampo/night.py
- docs/map/files-lib-2.md
