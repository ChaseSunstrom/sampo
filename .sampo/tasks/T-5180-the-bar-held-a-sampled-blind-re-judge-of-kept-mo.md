---
id: T-5180
type: FEATURE
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/moonheld.py, plugin/lib/fmmoonheld.py, plugin/tests/test_moons_held.py]
depends_on: []
source: user
created: 2026-11-19T06:11:36Z
updated: 2026-11-22T20:19:43Z
parent: T-4338
big_key: k4
big_sig: 1e6fae7a
harness_plan: big
builder_model: haiku
big_base: 8bbc2c773aaad5bc92b7c65a7b1d3967c86ba4cf
base: 953bbaf407fc21d5517fe9e6d667b91e9fee2340
base_tree: 6d1802157e24683022a551e77d5349ae8d90cdb5
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-22T08:32:07Z
plan0_scope: [plugin/lib/sampo/moonheld.py, plugin/lib/fmmoonheld.py, plugin/tests/test_moons_held.py]
pilot_for: 2026-11-22T20:04:51Z
review_tree: 5a1699629327
lane_stop_tip: 5af2879b2c0df723f264fc12e484a4984e172709
recoveries: [red_after_merge@2026-11-22T19:15:12Z]
lane_branch: worktree-agent-aa083372667d1cf7c
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard.py; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard.py
accepted_at: 1795377931.3
reviewed_tip: a8449f137d541135db1e7e63ca177edf79118dd3
builder_returned: 2026-11-22T20:04:51Z
lane_stop: merged 2026-11-22T20:07:46Z
verified: strong
unproven: [docs]
---
# The bar held: a sampled blind re-judge of kept moons
## Raw request
> Child k4 of T-4338 (Moons at scale): The bar held: a sampled blind re-judge of kept moons
## Interpretation
T-4338's Design, the interfaces this child touches:
- interface: moonheld.py: held(p, n, local_only) re-judges a seeded sample of n kept moons with moonscale's kill and tier judges on a model other than each one's keeper, appends to moons/held.jsonl, logs moons_held {sample, held, rate}; a moon whose keeper is the only model that answers stays unsampled, never re-judged by its keeper; a moon is sampled again only after every kept one was; latest(p) -> the newest rate or None
## Assumptions (confidence)
## Acceptance criteria
- [x] held re-asks the kill and tier judges (faked) for a seeded sample of kept moons on a model other than each one's keeper, leaves a moon whose keeper is the only answering model unsampled, appends held.jsonl rows and a moons_held event with the rate, samples no moon twice until every kept one was sampled, runs while another process holds moonscale.store_lock, and latest returns the newest rate or None — verify with `python3 plugin/tests/run.py test_moons_held`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] tests first with a fake moonscale._ask; held reuses moonscale's kill and tier prompts read-only
## Resume here
## Docs impact
MASTER.md fmmoonheld bullet, docs/map/files-lib-3.md fmmoonheld entry
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_moons_held` → ✗ exit 1 · Ran 13 tests in 28.4s (3 jobs, 16 at a time; slowest: Rejudge 1s, Sampling 1s, Ledger 1s; cpu 12.4 s) / FAILED (1 classes: test_moons_held.Rejudge) [ran] [tree fbfaff2de004] [world c30dcdb9a4] (2026-11-22T08:36:01Z)
- (ac 1) `python3 plugin/tests/run.py test_moons_held` → exit 0 · Ran 9 tests in 31.8s (2 jobs, 16 at a time; slowest: Rejudge 2s, Ledger 1s; cpu 9.5 s; waited 11 s of 32 s wall for a slot (36%), 21 s summed over jobs); 4 more green in the cache / OK [ran] [tree 76bf6cb621f8] [world c30dcdb9a4] (2026-11-22T08:36:48Z)
- (step 1) `python3 plugin/tests/run.py test_moons_held` → exit 0 · Ran 9 tests in 31.8s (2 jobs, 16 at a time; slowest: Rejudge 2s, Ledger 1s; cpu 9.5 s; waited 11 s of 32 s wall for a slot (36%), 21 s summed over jobs); 4 more green in the cache / OK [ran] [tree 76bf6cb621f8] [world c30dcdb9a4] (2026-11-22T08:36:48Z)
- (step 1) `python3 plugin/tests/run.py test_moons_held` → exit 0 · Ran 0 tests in 5.9s (0 jobs, 16 at a time; slowest: ; cpu 4.5 s); 13 more green in the cache / OK [ran] [tree 5a1699629327] [world c30dcdb9a4] (2026-11-22T08:38:38Z)
- (audit intent) `fm-reviewer (sonnet) read diff vs brief` → blind re-judge on non-keeper models, rounds, held.jsonl rows and moons_held event match AC1 [tree 5a1699629327] (2026-11-22T08:52:54Z)
- (audit adversary) `fm-reviewer checked subprocess argv, sensitive/local_only paths` → no shell=True; sensitive projects stay local; no sink [tree 5a1699629327] (2026-11-22T08:52:54Z)
- (audit edge) `fm-reviewer traced rounds and lock` → LOW: an always-unanswered moon stalls the round; LOW: LockTimeout after judge calls drops the sample (captured) [tree 5a1699629327] (2026-11-22T08:52:54Z)
- (audit operator) `fm-reviewer checked docs and shim` → single MASTER.md and files-lib-3 lines; shim matches fmmoonscale; no verb yet (captured) [tree 5a1699629327] (2026-11-22T08:52:55Z)
- (audit maintainer) `fm-reviewer read tests` → LOW: the seeded-draw test does not prove repeatability (captured) [tree 5a1699629327] (2026-11-22T08:52:55Z)
- (ac 1) `python3 plugin/tests/run.py test_moons_held` → exit 0 · Ran 13 tests in 14.9s (3 jobs, 16 at a time; slowest: Rejudge 1s, Sampling 0s, Ledger 0s; cpu 8.5 s; waited 5 s of 15 s wall for a slot (34%), 14 s summed over jobs) / OK [ran] [tree ca2f5e8472d8] [world c30dcdb9a4] (2026-11-22T19:16:00Z)
- (ac 1) `python3 plugin/tests/run.py test_moons_held` → exit 0 · Ran 0 tests in 4.2s (0 jobs, 16 at a time; slowest: ; cpu 3.4 s); 13 more green in the cache / OK [ran] [tree ca2f5e8472d8] [world c30dcdb9a4] (2026-11-22T19:16:07Z)
- (ac 1) `python3 plugin/tests/run.py test_rename_aliases test_moons_held` → exit 0 · Ran 10 tests in 28.4s (10 jobs, 16 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 12s, RenameAliases.test_completion_and_help_teach_the_sampo_names 1s, RenameAliases.test_sampo_prints_its_own_name_not_fm 1s; cpu 23.9 s; waited 11 s of 28 s wall for a slot (40%), 76 s summed over jobs; left free slots to others: a priority run 7 s of 28 s wall); 13 more green in the cache / OK [ran] [tree 1f16f5d9c0bc] [world c30dcdb9a4] (2026-11-22T19:18:56Z)
- (audit self) `lead read of the recovery diff (shim docstring only)` → ok: the shim matches the T-2742 text test_rename_aliases expects; no behaviour change [tree 1f16f5d9c0bc] (2026-11-22T19:20:11Z)
- (ac 1) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_run test_moons_held 2>&1 | tail -30` → exit 0 · Ran 489 tests in 36.5s (183 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 27s, Stream.test_the_post_merge_verify_does_not_sit_at_zero_jobs_beside_a_stream_of_ordinary_runs 15s, PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 14s; cpu 294.9 s; waited 29 s of 37 s wall for a slot (78%), 30 s summed over jobs) / OK [ran] [tree 892d42d7c763] [world c30dcdb9a4] (2026-11-22T19:44:42Z)
- (audit adversary) `merge-only delta to 68d24e201: diff(merge-base with foreman/build, tip) vs the reviewed tip's own diff` → identical: 5 files, +367, no fmguard or test_guard change from the lane (those came from trunk); reviewed adversary result stands [tree 892d42d7c763] (2026-11-22T19:46:03Z)
- (audit intent) `same merge check; builder reran the full shape set (700 tests) on lane+trunk, uncached` → green; the 3 later parks were stale echoes of the 13:08 park, not runs [tree 892d42d7c763] (2026-11-22T19:46:04Z)
- (audit adversary) `earlier fm-reviewer adversary pass on the lane's diff; tip a8449f137 is a merge of foreman/build only (builder changed no file; lane diff from merge-base still 5 files +367)` → held: no change to the reviewed diff [tree 2fece238baad] (2026-11-22T20:05:29Z)
- (ac 1) `python3 plugin/tests/run.py test_moons_held` → exit 0 · Ran 13 tests in 4.1s (3 jobs, 16 at a time; slowest: Rejudge 0s, Sampling 0s, Ledger 0s; cpu 4.2 s) / OK [ran] [tree 5c09be40e421] [world c30dcdb9a4] (2026-11-22T20:09:32Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a8449f137)` → as recorded before the merge, after lane tip a8449f137 [tree 5c09be40e421] (2026-11-22T20:09:32Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a8449f137)` → as recorded before the merge, after lane tip a8449f137 [tree 5c09be40e421] (2026-11-22T20:09:32Z)
## Log
- 2026-11-19T06:11:36Z created
- 2026-11-22T08:30:31Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5180.builder.md
- 2026-11-22T08:32:07Z focused
- 2026-11-22T08:32:07Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-22T08:39:06Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T19:06:07Z left out of a merge train: its merge turns the repo-shape classes red (test_rename_aliases.RenameAliases)
- 2026-11-22T19:08:30Z land: parked: its merge turns the repo-shape classes red (test_rename_aliases.RenameAliases)
- 2026-11-22T19:15:12Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-ac2fa18491a3b0182 removed, work kept on worktree-agent-ac2fa18491a3b0182 — recovery 1 of 2: red after merge
- 2026-11-22T19:15:16Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5180.builder.md
- 2026-11-22T19:15:37Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-aa083372667d1cf7c: its start point is now this checkout's (was 8bbc2c773); work done in the other is not in this diff
- 2026-11-22T19:15:37Z focused
- 2026-11-22T19:17:17Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T19:31:57Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T19:45:36Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T20:07:46Z merged worktree-agent-aa083372667d1cf7c in merge train
- 2026-11-22T20:09:38Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T20:09:53Z done
- 2026-11-22T20:09:53Z land: close commit pending
- 2026-11-22T20:19:43Z committed 021272359 (1 file)
- 2026-11-22T20:19:43Z land: close committed
- 2026-11-22T20:19:43Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aa083372667d1cf7c (branch worktree-agent-aa083372667d1cf7c kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5179 [FEATURE M, active, 2 steps] Every kept moon graded new, partial or built against tasks, verbs and modules
- T-5178 [FEATURE M, planned, 3 steps] The moons store reads only what was appended
- T-5183 [PERFORMANCE M, planned, 3 steps] Moon vectors in a compact cache with a bucketed nearest search
- decision 2026-11-04: [cites: user steer 2026-11-04: MOON CATALOGUE AT SCALE: grow the Moons catalogue to 10,000 candidate moons, all about what Sampo can do for its user…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Close fields
CHANGELOG: A seeded sample of kept moons is re-judged blind by the kill and tier judges on a model other than the one that kept each, so the funnel's bar has a measured hold rate (T-5180).
TITLE: Moons held: sampled blind re-judge of kept moons (T-5180)
LESSON: a judge's own verdicts are no check on it: re-ask on a model outside the ones that kept the item, and drop a reply that falls back to a keeper.
NUMBERS: none: a new module with no run yet; the rate appears once a verb calls held
DOCS: MASTER.md fmmoonheld bullet, docs/map/files-lib-3.md fmmoonheld entry
## Measurements
none: a new module with no run yet; the rate appears once a verb calls held
## Lessons
- a judge's own verdicts are no check on it: re-ask on a model outside the ones that kept the item, and drop a reply that falls back to a keeper.
## Files touched
- plugin/lib/sampo/moonheld.py
- plugin/lib/fmmoonheld.py
- plugin/tests/test_moons_held.py
- MASTER.md
- docs/map/files-lib-3.md
