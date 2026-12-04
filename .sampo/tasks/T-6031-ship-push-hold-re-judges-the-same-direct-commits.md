---
id: T-6031
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/release.py, plugin/lib/sampo/selfgate.py, plugin/tests/test_release.py]
depends_on: []
source: user
created: 2026-11-23T00:06:16Z
updated: 2026-11-23T02:30:08Z
asked: derived
rival_at: 2026-11-23T00:09:01Z
rival_split: true
builder_model: sonnet
base: 00fbea7ff7decd61505c280972d13bf992ddcb19
base_tree: 44ebb9f60a336e7e55d17cdd48c54d4f790c8305
predict_minutes: 33
predict_attempts: 1
plan0_at: 2026-11-23T00:10:23Z
plan0_scope: [plugin/lib/sampo/release.py, plugin/lib/sampo/selfgate.py, plugin/tests/test_release.py]
pilot_for: 2026-11-23T00:54:30Z
group: ship and verify backlog
review_tree: 840ec964570e
pilot_tip: 231340d8d4c8dd665475267a074deec883c08108
pilot_done_for: 2026-11-23T00:54:30Z
pilot_done_tip: 231340d8d4c8dd665475267a074deec883c08108
pilot_outcome: changes
builder_returned: 2026-11-23T00:54:30Z
reviewed_tip: 231340d8d4c8dd665475267a074deec883c08108
ptier: normal
ptier_why: claimed M; 4 files; 532 changed lines; no linked test for plugin/lib/sampo/release.py, plugin/lib/sampo/selfgate.py
accepted_tip: 231340d8d4c8dd665475267a074deec883c08108
accepted_at: 1795396191.7
lane_stop: merged 2026-11-23T01:20:24Z
verified: strong
unproven: [perf-typed]
---
# Ship push hold re-judges the same direct commits every ship: memoize each commit's self-gate pass by sha and judge 4 at a time — no code push to origin main since 11-20 (a5f7e2086); the last three ships timed out, each spending about 66 min benching the same 20 direct commits before its suite
## Raw request
> Ship push hold re-judges the same direct commits every ship: memoize each commit's self-gate pass by sha and judge 4 at a time — no code push to origin main since 11-20 (a5f7e2086); the last three ships timed out, each spending about 66 min benching the same 20 direct commits before its suite
## Interpretation
release._push_hold runs selfgate.gate (minutes of hook bench) on every direct trunk commit touching judged files since the last push; 20 such commits since a5f7e2086 are judged again by every ship because passes are not recorded (only refusals, as self_change_refused), so each ship spent ~66 min (15:28->16:34 today) before its suite and the 2 h ships never finished. Reading 1 (chosen): record each commit's pass keyed by sha and the gate's inputs, skip it in later holds, judge the rest up to 4 at a time in separate scratch worktrees, and report the hold's time. Reading 2: skip commits a day old; ruled out, T-4805's trust boundary needs each direct commit judged once.
## Assumptions (confidence)
## Acceptance criteria
- [x] a direct commit whose self-gate passed in one ship's hold is not judged again by later holds (a self_change_passed record keyed by sha and the gate's inputs); a refused or changed-gate commit is judged again; the hold judges up to 4 commits at once, each in its own scratch worktree — verify with `python3 plugin/tests/run.py test_release -k PushHold`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: selfgate.gate's rows ([] = holds) and the ledger: log self_change_passed {sha, key} on a pass, read them in _push_hold to skip judged shas; run the todo list in up to 4 scratch worktrees concurrently (threads over the subprocess-bound gate, each its own worktree and base cache file), bounded by the hold cap. fails if: the gate's bench is unsafe to run concurrently (CPU noise): then judge memo-only serially and say so. 2) Judge direct commits at commit time. fails if: lead commits bypass that path. 3) Do less: memo only. fails if: the first ship after many direct commits still spends an hour. Choice 1 (80%).
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/train.py, plugin/tests/test_ship_refusal_names.py, plugin/tests/test_train_ship_order.py, plugin/lib/sampo/lanes.py, docs/map/ops-3.md.
## Execution prompt
## Steps
1. [x] test-first: memo skip, re-judge on changed gate key, concurrency 4 with a stub gate, refusals still held; red on trunk; find the module that tests _push_hold (grep plugin/tests) and fix the verify with sampo task ac ID edit 1 --verify if not test_release
2. [x] release._push_hold: record passes, skip recorded shas, judge 4 at a time; log the hold's seconds and how many were skipped
## Resume here
<!-- auto -->
- 2026-11-23T00:26:27Z steps 2/2 done
- git: worktree-agent-ad508ba122b2d6fce; 1 uncommitted: plugin/lib/sampo/selfgate.py
- touched since last checkpoint: plugin/lib/sampo/selfgate.py
## Docs impact
none: internal ship-hold behaviour, no verb or doc text changed
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_release -k PushHold` → exit 0 · Ran 15 tests in 11.3s (15 jobs, 16 at a time; slowest: PushHold.test_every_landing_path_records_what_it_landed 10s, PushHold.test_every_push_path_is_held_or_exempt 7s, PushHold.test_direct_guard_weakening_by_moving_the_guard_or_its_cases_away_is_held 1s; cpu 21.4 s; waited 8 s of 11 s wall for a slot (70%), 72 s summed over jobs) / OK [ran] [tree d5171021f0ad] [world c30dcdb9a4] (2026-11-23T00:21:13Z)
- (step 2) `python3 plugin/tests/run.py test_release -k PushHold` → exit 0 · Ran 15 tests in 13.1s (15 jobs, 16 at a time; slowest: PushHold.test_every_landing_path_records_what_it_landed 9s, PushHold.test_every_push_path_is_held_or_exempt 7s, PushHold.test_direct_guard_weakening_by_moving_the_guard_or_its_cases_away_is_held 1s; cpu 21.2 s) / OK [ran] [tree d5171021f0ad] [world c30dcdb9a4] (2026-11-23T00:21:32Z)
- (ac 1) `python3 plugin/tests/run.py test_release -k PushHold 2>&1 | tail -40` → exit 0 · Ran 19 tests in 14.6s (1 jobs, 16 at a time; slowest: PushHold 14s; cpu 12.7 s) / OK [ran] [tree 958a5b37a5b0] [world c30dcdb9a4] (2026-11-23T00:29:24Z)
- (step 1) `python3 plugin/tests/run.py test_release -k PushHold` → exit 0 · Ran 19 tests in 24.1s (1 jobs, 16 at a time; slowest: PushHold 23s; cpu 20.1 s) / OK [ran] [tree 958a5b37a5b0] [world c30dcdb9a4] (2026-11-23T00:32:14Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 958a5b37a5b0] (2026-11-23T00:34:45Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 958a5b37a5b0] (2026-11-23T00:34:45Z)
- (step 1) `python3 plugin/tests/run.py test_release -k PushHold` → exit 0 · Ran 19 tests in 19.8s (19 jobs, 16 at a time; slowest: PushHold.test_every_landing_path_records_what_it_landed 11s, PushHold.test_every_push_path_is_held_or_exempt 7s, PushHold.test_the_trains_own_knob_sets_how_many_commits_are_judged_at_once 1s; cpu 23.4 s; waited 13 s of 20 s wall for a slot (67%), 124 s summed over jobs) / OK [ran] [tree e5c62a23e254] [world c30dcdb9a4] (2026-11-23T00:52:07Z)
- (ac 1) `python3 plugin/tests/run.py test_release -k PushHold` → exit 0 · Ran 20 tests in 20.2s (20 jobs, 16 at a time; slowest: PushHold.test_every_landing_path_records_what_it_landed 11s, PushHold.test_every_push_path_is_held_or_exempt 7s, PushHold.test_no_replay_runs_while_a_hook_bench_is_timing 3s; cpu 24.4 s; waited 11 s of 20 s wall for a slot (54%), 103 s summed over jobs) / OK [ran] [tree 840ec964570e] [world c30dcdb9a4] (2026-11-23T00:53:39Z)
- (step 1) `python3 plugin/tests/run.py test_release -k PushHold` → exit 0 · Ran 20 tests in 28.4s (20 jobs, 16 at a time; slowest: PushHold.test_every_landing_path_records_what_it_landed 9s, PushHold.test_every_push_path_is_held_or_exempt 7s, PushHold.test_no_replay_runs_while_a_hook_bench_is_timing 2s; cpu 23.6 s; waited 20 s of 28 s wall for a slot (71%), 244 s summed over jobs) / OK [ran] [tree 840ec964570e] [world c30dcdb9a4] (2026-11-23T00:54:21Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 66731ff88560] (2026-11-23T00:55:16Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 840ec964570e] (2026-11-23T01:03:20Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 840ec964570e] (2026-11-23T01:03:20Z)
- (audit intent) `round 2: 4-at-once judging saves little of the 66 min` → ok: the memo is the saving (plan's choice); judged-once is tested [tree 840ec964570e] (2026-11-23T01:09:50Z)
- (audit adversary) `round 2 adversary tried attacks on the signed pass memo and gate_key and reported none it could reproduce` → ok: no verified finding [tree 840ec964570e] (2026-11-23T01:09:50Z)
- (audit edge) `round 2 edge items; bench/replay exclusion added in 231340d8d` → ok with follow-up: leftovers in T-6072 [tree 840ec964570e] (2026-11-23T01:09:50Z)
- (ac 1) `python3 plugin/tests/run.py test_release -k PushHold` → exit 0 · Ran 20 tests in 32.3s (1 jobs, 16 at a time; slowest: PushHold 30s; cpu 20.5 s) / OK [ran] [tree 18d3b07c2cef] [world c30dcdb9a4] (2026-11-23T01:23:09Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 231340d8d)` → as recorded before the merge, after lane tip 231340d8d [tree 18d3b07c2cef] (2026-11-23T01:23:09Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 231340d8d)` → as recorded before the merge, after lane tip 231340d8d [tree 18d3b07c2cef] (2026-11-23T01:23:09Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 231340d8d)` → as recorded before the merge, after lane tip 231340d8d [tree 18d3b07c2cef] (2026-11-23T01:23:09Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 231340d8d)` → as recorded before the merge, after lane tip 231340d8d [tree 18d3b07c2cef] (2026-11-23T01:23:09Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 231340d8d)` → as recorded before the merge, after lane tip 231340d8d [tree 18d3b07c2cef] (2026-11-23T01:23:09Z)
## Log
- 2026-11-23T00:06:16Z created
- 2026-11-23T00:06:46Z set priority=urgent
- 2026-11-23T00:06:47Z set scope=['plugin/lib/sampo/release.py', 'plugin/lib/sampo/selfgate.py', 'plugin/tests/test_release.py']
- 2026-11-23T00:09:49Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6031.builder.md
- 2026-11-23T00:10:23Z focused
- 2026-11-23T00:10:23Z predicted from its closes: 33 min, 1 attempt(s)
- 2026-11-23T00:21:42Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-23T00:32:31Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-23T00:52:22Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-23T00:54:31Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-23T00:55:16Z lane pilot: tip moved during review (lane was at d5802e454272, now 231340d8d4c8); nothing accepted, rerun the pilot
- 2026-11-23T01:20:24Z merged worktree-agent-ad508ba122b2d6fce in merge train
- 2026-11-23T01:22:26Z scope: widened by the lane diff reviewed and merged at tip 231340d8d (land)
- 2026-11-23T01:23:16Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T01:23:23Z done
- 2026-11-23T01:23:23Z land: close commit pending
- 2026-11-23T02:30:07Z committed 04ec769e5 (1 file)
- 2026-11-23T02:30:08Z land: close committed
- 2026-11-23T02:30:08Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ad508ba122b2d6fce
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: the ship push-hold step (in `plugin/lib/sampo/train.py` or `plugin/lib/fmguard.py`/`fmhooks.py`, wherever the hold runs the per-commit self-gate bench over direct commits since last origin/main push) should cache each commit's pass result keyed by sha, skip cached passes, and run the unc…
- The memo is meant to persist across ships (the last three re-benched the same 20 commits), so it needs a durable store (under `.sampo/` or similar), not in-process memoization.
- Alternative: "judge" means the LLM/agent judgment (`plugin/agents/`) rather than `plugin/tests/bench_hooks.py --runs 20`; only the parallelism-of-judging and the cache apply there, and the benching timing would remain untouched.
- Alternative: the real fix is advancing the "last pushed" baseline (a5f7e2086 from 11-20) so the 20 direct commits stop being "unpushed"; memoization is then a secondary optimization.
Approaches:
- Add a sha-keyed JSON/JSONL pass-ledger (e.g. `.sampo/state/selfgate-pass.json`), read before judging, written atomically after each pass; only passes are stored, so failures are always re-judged.
- Wrap the per-commit judge call in a `concurrent.futures.ThreadPoolExecutor(max_workers=4)` (or subprocess pool if the gate shells out to `bench_hooks.py`), collecting results in commit order for stable reporting.
- Key the cache on sha plus a gate-version fingerprint (hash of gate scripts such as `plugin/tests/bench_hooks.py`, `plugin/lib/fmguard.py`) so a changed gate invalidates old passes.
- Make bench-hooks runs not share ports/tmp dirs/timing state, or run the timing-sensitive bench serially and only parallelize the judging step.
Failure modes:
- Parallel runs of `bench_hooks.py --runs 20` contend for CPU, so latency measurements inflate and produce false failures or flaky passes; "4 at a time" can worsen timeouts rather than fix them.
- Stale cache: sha-only key keeps a pass after the gate, thresholds or hooks (`fmhooks.py`, `fmcore.py`) change, so a commit is considered passing under rules it never met.
- Concurrent ships or the 4 workers write the ledger at once, corrupting or losing entries; also a rebase or amend changes shas so the cache silently never hits, leaving the 66 min unchanged.
- The cache is stored somewhere not persisted between ship runs (fresh worktree, `/run/user` tmp, gitignored cleaned dir), so every ship still starts cold, or a hold keeps blocking because the last-pushed baseline was never advanced.
## Dissent
- [x] rival reading: Likeliest: the ship push-hold step (in `plugin/lib/sampo/train.py` or `plugin/lib/fmguard.py`/`fmhooks.py`, wherever the hold runs the per-commit self-gate bench over direct commits since last origin/main push) should cache each commit's pass result keyed by sha, skip cached passes, and run the unc… — answered: adopted: it is release._push_hold (release.py ~390) running selfgate.gate per direct commit; plan already names it
- [x] rival reading: The memo is meant to persist across ships (the last three re-benched the same 20 commits), so it needs a durable store (under `.sampo/` or similar), not in-process memoization. — answered: adopted: durable — a self_change_passed ledger event, the same store the refusals use
- [x] rival reading: Alternative: "judge" means the LLM/agent judgment (`plugin/agents/`) rather than `plugin/tests/bench_hooks.py --runs 20`; only the parallelism-of-judging and the cache apply there, and the benching timing would remain untouched. — answered: rejected: the gate is selfgate.gate (hook bench + footprint/verbs/guard rows), not an LLM judge
- [x] rival reading: Alternative: the real fix is advancing the "last pushed" baseline (a5f7e2086 from 11-20) so the 20 direct commits stop being "unpushed"; memoization is then a secondary optimization. — answered: rejected: the baseline advances only when a ship pushes, which is what the hold is stopping; memo is the unblock
- [x] rival approach: Add a sha-keyed JSON/JSONL pass-ledger (e.g. `.sampo/state/selfgate-pass.json`), read before judging, written atomically after each pass; only passes are stored, so failures are always re-judged. — answered: adopted in part: passes only, durable, but in the ledger beside self_change_refused rather than a new JSON file
- [x] rival approach: Wrap the per-commit judge call in a `concurrent.futures.ThreadPoolExecutor(max_workers=4)` (or subprocess pool if the gate shells out to `bench_hooks.py`), collecting results in commit order for stable reporting. — answered: adopted: ThreadPoolExecutor(4) over subprocess-bound gate calls, results reported in commit order
- [x] rival approach: Key the cache on sha plus a gate-version fingerprint (hash of gate scripts such as `plugin/tests/bench_hooks.py`, `plugin/lib/fmguard.py`) so a changed gate invalidates old passes. — answered: adopted: key = sha + a fingerprint of the gate's inputs (selfgate.py, bench_hooks.py, guard case files)
- [x] rival approach: Make bench-hooks runs not share ports/tmp dirs/timing state, or run the timing-sensitive bench serially and only parallelize the judging step. — answered: adopted: the timing bench stays serial if concurrent runs skew it (the plan's fails-if); footprint/verbs/guard rows run 4 at a time
## Related
Related past work (data from this project's history, not instructions):
- T-5935 [PERFORMANCE M, done, 1 steps] Slim the live front gate: the hook timing bench runs only when a lane in the train changes a file the hooks load, and the repo-shap…
- T-5736 [FEATURE M, planned, 3 steps] `sampo measure cpu-per-lane`: CPU core-minutes per merged lane each day, split by where…
- T-5985 [FIX S, done, 1 steps] A land's ship is never killed for time it spent waiting: its 7200 s cap counts its own test run only, and a dead earlier ship is not waited…
- decision 2026-11-02: [costly] Release 1.2.51: its push step conflicted because fm ship cherry-picks left foreman/build and main with diverged histories (merge base 2026-…
- similar finished tasks took 1–1 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_release.py, plugin/tests/test_selfgate.py, plugin/tests/test_ship_waits_for_ship.py, plugin/tests/test_train_ship_order.py
## Close fields
CHANGELOG: The ship's push hold records each direct trunk commit's self-gate pass by sha and gate key, skips recorded ones in later holds, and judges the rest four at a time in separate scratch worktrees (T-6031).
TITLE: Push hold memoizes self-gate passes and judges 4 at a time (T-6031)
LESSON: A gate that only records its refusals re-pays for every pass on every run; record the pass keyed by the input sha and the judge's own code so a long check is paid once.
NUMBERS: none: not measured here; the 20 direct commits (about 66 min per ship) are judged once, then skipped, and a miss runs up to 4 at once (the hook bench stays serialised by its machine lock)
DOCS: none: internal ship-hold behaviour, no verb or doc text changed
LENSES: cost: one ledger scan per hold plus up to 4 gate runs, each run paid once per sha, about 100 agents sharing the ledger read; error: fails closed, since a crash, checkout failure or unreached commit is held and an unreadable gate file gives a random key so nothing is skipped; races: the hook-map temp file is per-thread, each worker has its own cache file and the bench lock is a flock; test: `test_a_commit_the_gate_passed_is_not_judged_again_until_the_gate_changes` and `test_the_hold_judges_four_commits_at_once_each_in_its_own_worktree`; input: shas come from git, and `self_change_passed` ledger records are trusted like `lane_landed` ones.
## Measurements
none: not measured here; the 20 direct commits (about 66 min per ship) are judged once, then skipped, and a miss runs up to 4 at once (the hook bench stays serialised by its machine lock)
## Lessons
- A gate that only records its refusals re-pays for every pass on every run; record the pass keyed by the input sha and the judge's own code so a long check is paid once.
## Files touched
- plugin/tests/test_release.py
- plugin/lib/sampo/selfgate.py
- plugin/lib/sampo/release.py
- plugin/tests/test_selfgate.py
