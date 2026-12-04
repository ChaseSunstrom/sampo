---
id: T-6840
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/cost.py, plugin/tests/test_cost.py, plugin/tests/test_cost_sources.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py, plugin/lib/sampo/map.py, plugin/tests/test_affected_hubs.py, docs/map/ops-2.md]
depends_on: [T-6313]
source: discovered
created: 2026-11-26T01:51:46Z
updated: 2026-12-02T17:09:26Z
asked: derived
batch: [T-6077, T-6345]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_cost.py -q, python3 -m pytest plugin/tests/test_cost_sources.py -q]
base: 411e87d4ae7393ee55d0b9d3c58b2e741c69f9d2
base_tree: 5ad6a2e0d8b3b09578d1b263a20bef22cfc69166
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-28T11:46:48Z
plan0_scope: [plugin/lib/sampo/cost.py, plugin/tests/test_cost.py, plugin/tests/test_cost_sources.py, plugin/lib/sampo/lanes.py]
builder_model: haiku
review_tree: 503ee0e6df47
changes_asked: a694c20a0e6bbf8d9
changes_asked_at: 2026-12-02T16:08:56Z
changes_asked_tree: 503ee0e6df47
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/lib/sampo/cardauthor.py, plugin/lib/sampo/setup.py, 2 left out; hook, guard, schema or migration path: plugin/hooks/compact, plugin/lib/fmguard.py, plugin/tests/fixtures/harness_guard.py, 8 left out
recoveries: [run_unfinished@2026-12-02T00:30:47Z, run_unfinished@2026-12-02T15:55:49Z]
verified: strong
unproven: [docs, infra, tui-unshot, ui-unshot]
reviewed_tip: 44c7e8e241b8ea6545a94ebc6aa055b4964fce64
accepted_tip: 44c7e8e241b8ea6545a94ebc6aa055b4964fce64
accepted_at: 1796228099.4
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-12-02T17:09:03Z
lane_stop_tip: b627661f79e8b98d8b9bc90cc8753399fb9ac688
builder_returned: 2026-12-02T16:35:58Z
returned_tip: 44c7e8e241b8ea6545a94ebc6aa055b4964fce64
---
# Batch: cost.usd divides by turns: a share whos…; Squash landings are attributed by any '…
## Raw request
> T-6077: cost.usd divides by turns: a share whose models map holds only zero counts raises ZeroDivisionError
> T-6345: Squash landings are attributed by any '(T-ID)' in a subject with no ledger check in map.py:236 and are not counted at all by cost.py TRUNK_MERGE (Merge T- only); use core.merged_in's ledger-checked attribution in both
## Interpretation
Reading 1: do T-6077, T-6345 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6840. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-6077: cost.usd divides by turns: a share whose models map holds only zero counts raises… works — verify with `python3 plugin/tests/run.py test_cost -k ZeroCount`
- [x] T-6345: a squash landing counts in trunk-merge cost and is attributed only when the named task's ledger touched the file — verify with `python3 plugin/tests/run.py test_cost -k SquashLanding`
## Non-goals
## Approach (options → choice → why)
1. use what exists: route both attribution sites through core.merged_in's ledger-checked attribution (cost.py TRUNK_MERGE and map.py:236), and guard the cost.usd division against an all-zero models map. Likely outcome: the squash-landing and zero-count tests go green with no new helper. 2. do less: patch only the ZeroDivisionError guard and leave map.py:236 attributing by any '(T-ID)'. Fails if: the SquashLanding tests still count squash landings without a ledger check. 3. write a new squash parser in cost.py. Fails if: it diverges from core.merged_in and existing trunk-merge tests break. Choice 1 (80%): it is the change the brief names, touches the fewest files, and reuses the ledger check. Test names are unconfirmed; check them against plugin/tests before the first red run.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/core.py, plugin/lib/sampo/train.py; past FIXes T-5444, T-5471, T-5472, T-5475, T-5906.
## Execution prompt
## Steps
1. [x] T-6077: cost.usd divides by turns: a share whose models map holds only zero counts raises…
2. [x] T-6345: test-first: SquashLanding red
3. [x] T-6345: both readers call core.merged_in / landing
## Resume here
<!-- auto -->
- 2026-12-02T16:07:00Z steps 3/3 done
- git: foreman/T-6840; 0 uncommitted
- touched since last checkpoint: plugin/tests/test_cost.py
- failures met: tail: cannot open 'bg0z0qmrw.output' for reading: no such file or directory
## Docs impact
docs/map/ops-2.md: a landing is a squash commit too, named only through core.squash_task
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_cost -k ZeroCount` → exit 0 · Ran 3 tests in 1.7s (1 jobs, 16 at a time; slowest: ZeroCountShare 0s; cpu 1.3 s) / OK [ran] [tree 623b9e6bab61] [world c30dcdb9a4] (2026-11-28T11:49:03Z)
- (step 2) `python3 plugin/tests/run.py test_cost -k SquashLanding` → exit 0 · Ran 2 tests in 1.3s (1 jobs, 16 at a time; slowest: SquashLanding 0s; cpu 1.1 s) / OK [ran] [tree 042409ed4601] [world c30dcdb9a4] (2026-11-28T11:50:37Z)
- (step 3) `python3 plugin/tests/run.py test_affected_hubs test_cost -k SquashLanding` → ✗ exit 1 · run.py: no test matches test_affected_hubs with -k SquashLanding [ran] [tree 042409ed4601] [world c30dcdb9a4] (2026-11-28T11:50:39Z)
- (step 3) `python3 plugin/tests/run.py test_affected_hubs -k squash` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: AffectedHubs 0s; cpu 1.2 s) / OK [ran] [tree 042409ed4601] [world c30dcdb9a4] (2026-11-28T11:50:45Z)
- (audit intent) `Reviewed by sampo:fm-reviewer on the diff: ZeroCount and squash attribution meet the brief. The brief's 'merged_in ledger-checked attribution' does not exist: merged_in matches the subject only; the ledger check is the new core.squash_task. Recorded here, not changed. The cost wording was corrected to 'landing(s)' after the review; test_cost updated to match.` → verified: no finding left open; 'Merge T-' wording fixed (cost.py) and its assertion updated (test_cost.py) [tree de10b0a9feea] (2026-11-28T11:58:50Z)
- (audit edge) `Reviewer (read-only, traced not run): one MEDIUM, all_touches reads only the last TASK_WINDOW ledger lines, so an old squash landing gets no task name (still counted). The baseline map already read the same window, so the limit is shared, not new. Captured as a follow-up task (ledger_events, performance trade-off); not changed here. The reviewer's low finding on a missing positive map test was wrong: test_affected_hubs' hub test asserts src/count.py is attributed when its ledger touched it.` → captured: window follow-up; positive map case exists at test_affected_hubs.py:87 [tree de10b0a9feea] (2026-11-28T11:58:50Z)
- (audit adversary) `Reviewer: the destructive sink serve.py:188 is cleared (guarded by a non-empty path from units()); new subprocess calls use argv lists with no shell, sha from git log. Subject spoofing is limited to reporting and the baseline map, and the diff narrows the old any-(T-ID) rule. No finding.` → cleared: no shell, argv lists; serve.py guarded [tree de10b0a9feea] (2026-11-28T11:58:51Z)
- `python3 plugin/tests/run.py test_cost -k SquashLanding` → ✗ exit 1 · Ran 3 tests in 6.4s (1 jobs, 16 at a time; slowest: SquashLanding 0s; cpu 6.2 s) / FAILED (1 classes: test_cost.SquashLanding) (start tree + this task's tests) [ran] [tree de10b0a9feea] [world c30dcdb9a4] (2026-11-28T11:59:03Z)
- `python3 plugin/tests/run.py test_cost -k SquashLanding` → exit 0 · Ran 3 tests in 1.3s (1 jobs, 16 at a time; slowest: SquashLanding 0s; cpu 1.2 s) / OK [ran] [tree de10b0a9feea] [world c30dcdb9a4] (2026-11-28T11:59:03Z)
- (ac 1) `python3 plugin/tests/run.py test_cost -k ZeroCount` → exit 0 · Ran 3 tests in 1.1s (1 jobs, 16 at a time; slowest: ZeroCountShare 0s; cpu 0.9 s) / OK [ran] [tree de10b0a9feea] [world c30dcdb9a4] (2026-11-28T11:59:24Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k SquashLanding` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T11:59:03Z [ran] [tree de10b0a9feea] [world c30dcdb9a4] (2026-11-28T11:59:24Z)
- (audit edge) `intent, edge, adversary via sampo:fm-reviewer; ZeroCount and SquashLanding named checks ran green; test_cost and test_affected_hubs modules green; broad run's 9 red classes also red on clean HEAD (pre-existing)` → all_touches window limit: captured as a follow-up task [tree de10b0a9feea] (2026-11-28T11:59:24Z)
- (audit adversary) `intent, edge, adversary via sampo:fm-reviewer; ZeroCount and SquashLanding named checks ran green; test_cost and test_affected_hubs modules green; broad run's 9 red classes also red on clean HEAD (pre-existing)` → no shell, argv lists; serve.py guarded: cleared [tree de10b0a9feea] (2026-11-28T11:59:24Z)
- (step 1) `python3 plugin/tests/run.py test_cost -k ZeroCount` → exit 0 · Ran 3 tests in 5.8s (1 jobs, 16 at a time; slowest: ZeroCountShare 0s; cpu 1.6 s) / OK [ran] [tree 6ed411ef123a] [world c30dcdb9a4] (2026-11-30T16:48:21Z)
- (step 2) `python3 plugin/tests/run.py test_cost -k SquashLanding` → exit 0 · Ran 3 tests in 3.9s (1 jobs, 16 at a time; slowest: SquashLanding 1s; cpu 1.6 s) / OK [ran] [tree 6ed411ef123a] [world c30dcdb9a4] (2026-11-30T16:48:27Z)
- (step 3) `python3 plugin/tests/run.py test_affected_hubs -k squash` → exit 0 · Ran 1 tests in 26.2s (1 jobs, 16 at a time; slowest: AffectedHubs 3s; cpu 2.1 s; waited 20 s of 26 s wall for a slot (77%), 20 s summed over jobs) / OK [ran] [tree 6ed411ef123a] [world c30dcdb9a4] (2026-11-30T16:48:55Z)
- `python3 -m pytest plugin/tests/test_cost.py -q` → ✗ exit 1 · /usr/bin/python3: No module named pytest [ran] [tree 6ed411ef123a] [world c30dcdb9a4] (2026-11-30T16:48:57Z)
- `~/.local/bin/pytest plugin/tests/test_cost.py -q` → exit 0 · ....................................................................     [100%] / 130 passed, 10 subtests passed in 26.13s [ran] [tree 6ed411ef123a] [world c30dcdb9a4] (2026-11-30T16:49:28Z)
- `~/.local/bin/pytest plugin/tests/test_cost_sources.py -q` → exit 0 · .......................                                                  [100%] / 23 passed in 0.84s [ran] [tree 6ed411ef123a] [world c30dcdb9a4] (2026-11-30T16:49:30Z)
- (audit intent) `sampo:fm-reviewer, read-only, on the current diff` → ZeroCount and SquashLanding meet the brief. Squash attribution goes through core.squash_task (the brief's 'merged_in ledger check' is not in merged_in, recorded earlier). The 20-file cap stays in map only (a bulk change fixes no hub); cost counts those landings. Direct '(T-ID)' commits to main count as landings, as the SquashLanding test requires. Only change this pass: the squash_task docstring. [tree 6ed411ef123a] (2026-11-30T16:49:42Z)
- (audit edge) `sampo:fm-reviewer, traced not run` → all_touches' 50000-line window drops old touches, so an old squash names no task (counted): captured as T-7686, shared with the baseline map. diff-tree failing (fail='') leaves a landing unattributed, as a file no ledger touched does: accepted. A zero-count local model with tokens and no turns is priced as the assumed Claude reply (the unnamed-reply convention): accepted, low reachability. [tree 6ed411ef123a] (2026-11-30T16:49:43Z)
- (audit adversary) `sampo:fm-reviewer, read-only` → serve.py:188 destructive sink is guarded (path from units(), never None or /); argv lists with hex shas, no shell; a squash name is spoofable only by a trunk commit that already touches the task's files; the diff narrows the old any-(T-ID) rule. No finding. [tree 6ed411ef123a] (2026-11-30T16:49:44Z)
- `python3 plugin/tests/run.py test_cost test_cost_sources` → exit 0 · Ran 7 tests in 36.8s (6 jobs, 16 at a time; slowest: LocalReviewParity 1s, Speed 1s, Readers 0s; cpu 29.0 s); 164 more green in the cache / OK [ran] [tree 6ed411ef123a] [world c30dcdb9a4] (2026-11-30T17:19:47Z)
- (step 1) `python3 plugin/tests/run.py test_cost` → exit 0 · Ran 7 tests in 49.6s (6 jobs, 14 at a time; slowest: LocalReviewParity 1s, Speed 1s, Readers 0s; cpu 28.0 s); 164 more green in the cache / OK [ran] [tree 6ed411ef123a] [world c30dcdb9a4] (2026-12-02T00:59:25Z)
- (step 2) `python3 plugin/tests/run.py test_cost_sources` → exit 0 · Ran 0 tests in 8.0s (0 jobs, 14 at a time; slowest: ; cpu 4.5 s); 23 more green in the cache / OK [ran] [tree 6ed411ef123a] [world c30dcdb9a4] (2026-12-02T00:59:40Z)
- (step 1) `~/.local/bin/pytest plugin/tests/test_cost_sources.py -q` → exit 0 · .......................                                                  [100%] / 23 passed in 1.07s [ran] [tree 6ed411ef123a] [world c30dcdb9a4] (2026-12-02T01:00:00Z)
- (step 1) `~/.local/bin/pytest plugin/tests/test_cost.py -q` → exit 0 · ....................................................................     [100%] / 130 passed, 10 subtests passed in 23.74s [ran] [tree 6ed411ef123a] [world c30dcdb9a4] (2026-12-02T01:00:29Z)
- (step 1) `python3 -m pytest plugin/tests/test_cost.py -q` → exit 0 · ....................................................................     [100%] / 130 passed, 10 subtests passed in 20.65s [ran] [tree 6ed411ef123a] [world c30dcdb9a4] (2026-12-02T01:01:13Z)
- (step 2) `python3 -m pytest plugin/tests/test_cost_sources.py -q` → exit 0 · .......................                                                  [100%] / 23 passed in 1.28s [ran] [tree 6ed411ef123a] [world c30dcdb9a4] (2026-12-02T01:01:21Z)
- (audit edge) `ZeroCount and SquashLanding tests green; test_cost (130), test_cost_sources (23), test_affected_hubs pass; cost.py and map.py share core.squash_task` → zero-count models map with tokens priced as one assumed reply, no ZeroDivisionError; a squash subject alone never attributes (the ledger must touch a file) [tree 6ed411ef123a] (2026-12-02T01:01:36Z)
- (audit edge) `ZeroCount and SquashLanding tests green; test_cost (130), test_cost_sources (23), test_affected_hubs pass; cost.py and map.py share core.squash_task` → zero-count models map with tokens priced as one assumed reply, no ZeroDivisionError; a squash subject alone never attributes (the ledger must touch a file) [tree 6ed411ef123a] (2026-12-02T01:02:18Z)
- (ac 1) `python3 plugin/tests/run.py test_cost -k ZeroCount` → exit 0 · Ran 3 tests in 5.7s (1 jobs, 14 at a time; slowest: ZeroCountShare 1s; cpu 1.5 s) / OK [ran] [tree e294943b690b9175bf3d3bd5afaaa9d10a7bd47e] [world c30dcdb9a4] (2026-12-02T01:50:56Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k SquashLanding` → exit 0 · Ran 3 tests in 4.6s (1 jobs, 14 at a time; slowest: SquashLanding 1s; cpu 1.5 s) / OK [ran] [tree e294943b690b9175bf3d3bd5afaaa9d10a7bd47e] [world c30dcdb9a4] (2026-12-02T01:50:56Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree e294943b690b] (2026-12-02T01:53:25Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e294943b690b] (2026-12-02T01:53:26Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e294943b690b] (2026-12-02T01:53:26Z)
- (step 1) `python3 -m pytest plugin/tests/test_cost.py -q` → exit 0 · .............................                                            [100%] / 158 passed, 15 subtests passed in 34.09s [ran] [tree 503ee0e6df47] [world c30dcdb9a4] (2026-12-02T16:01:39Z)
- (step 2) `python3 -m pytest plugin/tests/test_cost_sources.py -q` → exit 0 · .......................                                                  [100%] / 23 passed in 1.02s [ran] [tree 503ee0e6df47] [world c30dcdb9a4] (2026-12-02T16:01:41Z)
- (audit intent) `run worker: trunk merged in; test_cost 158 passed, test_cost_sources 23 passed, test_affected_hubs 5 passed; fm-reviewer pass (intent, adversary, edge) read the lane diff; MEDIUM ledger-window finding captured as T-10085; LOW findings captured or logged` → premise mismatch recorded: merged_in has no ledger check, attribution uses core.squash_task; trailing-only (T-ID) subject narrowing is in the map and cost readers [tree 503ee0e6df47] (2026-12-02T16:10:15Z)
- (audit adversary) `run worker: trunk merged in; test_cost 158 passed, test_cost_sources 23 passed, test_affected_hubs 5 passed; fm-reviewer pass (intent, adversary, edge) read the lane diff; MEDIUM ledger-window finding captured as T-10085; LOW findings captured or logged` → a shared file counts as overlap (CHANGELOG.md is in most ledgers) so 'Fix typo (T-0002)' can credit T-0002; captured to the T-6702 follow-ups; no shell, path or flag injection found in the squash reader [tree 503ee0e6df47] (2026-12-02T16:10:15Z)
- (audit edge) `run worker: trunk merged in; test_cost 158 passed, test_cost_sources 23 passed, test_affected_hubs 5 passed; fm-reviewer pass (intent, adversary, edge) read the lane diff; MEDIUM ledger-window finding captured as T-10085; LOW findings captured or logged` → the 50000-line ledger window drops squash credit for old landings (a regression vs the pre-change map credit): captured as T-10085; an empty squash commit counts as a landing with no task: captured [tree 503ee0e6df47] (2026-12-02T16:10:15Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 503ee0e6df47] (2026-12-02T16:13:29Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 503ee0e6df47] (2026-12-02T16:13:30Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 503ee0e6df47] (2026-12-02T16:13:31Z)
- (ac 1) `python3 plugin/tests/run.py test_cost -k ZeroCount` → exit 0 · Ran 3 tests in 20.2s (1 jobs, 14 at a time; slowest: ZeroCountShare 0s; cpu 1.4 s; waited 17 s of 20 s wall for a slot (84%), 17 s summed over jobs) / OK [ran] [tree 503ee0e6df470b56fc48218109cdde6e99a0d63f] [world c30dcdb9a4] (2026-12-02T16:36:45Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k SquashLanding` → exit 0 · Ran 3 tests in 23.3s (1 jobs, 14 at a time; slowest: SquashLanding 1s; cpu 1.6 s; waited 20 s of 23 s wall for a slot (86%), 20 s summed over jobs) / OK [ran] [tree 503ee0e6df470b56fc48218109cdde6e99a0d63f] [world c30dcdb9a4] (2026-12-02T16:36:45Z)
## Log
- 2026-11-26T01:51:46Z created
- 2026-11-27T14:12:59Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T14:13:20Z planning pass: scope plugin/lib/sampo/cost.py, plugin/tests/test_cost.py, plugin/tests/test_cost_sources.py, plugin/lib/sampo/lanes.py
- 2026-11-28T11:46:46Z lane: ~/.claude/foreman.lanes/T-6840 on foreman/T-6840
- 2026-11-28T11:46:48Z focused
- 2026-11-28T11:46:48Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-28T11:47:03Z focused
- 2026-11-28T11:49:51Z set scope=['plugin/lib/sampo/cost.py', 'plugin/tests/test_cost.py', 'plugin/tests/test_cost_sources.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/map.py']
- 2026-11-28T11:49:51Z scope widened to core.py and map.py: T-6345 names map.py:236 as the second squash reader and the squash_task helper that both readers share lives in core.py beside landed_change (T-6345 step 3)
- 2026-11-28T11:50:43Z set scope=['plugin/lib/sampo/cost.py', 'plugin/tests/test_cost.py', 'plugin/tests/test_cost_sources.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/map.py', 'plugin/tests/test_affected_hubs.py']
- 2026-11-28T11:50:43Z scope widened to plugin/tests/test_affected_hubs.py: the baseline-fix test's squash commits had no ledger touches, so the map reader's new ledger check needs them recorded (T-6345 step 3)
- 2026-11-28T11:54:03Z set scope=['plugin/lib/sampo/cost.py', 'plugin/tests/test_cost.py', 'plugin/tests/test_cost_sources.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/map.py', 'plugin/tests/test_affected_hubs.py', 'docs/map/ops-2.md']
- 2026-11-28T11:54:03Z scope: docs/map/ops-2.md, the per-lane landing description that the squash rule changes (T-6345 docs impact)
- 2026-11-28T11:59:16Z follow-ups settled: f-e1cbe34d captured T-7686
- 2026-11-28T11:59:50Z blocked: Work done and verified; close waits on the train's full gate. Run workers may not run sampo check (affected set 155 of 755 test files), so finish refused: re-run 'sampo task finish T-6840 ...' after the train's gate. Known red on the tree: 9 classes (test_lanes LaneStart, BuilderChores, DerivedChangelog, RecoverAfterStop, Lanes.test_a_lane_without_edit..., test_lane_train Train.test_map_union_follow_up and test_map_rewrite_on_both_sides..., test_perf_cost DegradeOnPace, test_map_room MapRoom) also red on clean HEAD, so not from this change. Follow-up T-7686 captures the all_touches window limit.
- 2026-11-30T04:00:30Z reopened: its dependencies are closed
- 2026-11-30T16:43:15Z focused
- 2026-11-30T17:20:18Z blocked: Work done and green: test_cost + test_cost_sources pass (repo runner OK; pytest binary 130 + 23 passed); reviewed (intent, edge, adversary recorded). Close refused only by the capability gate: planned verify 'python3 -m pytest' fails here because /usr/bin/python3 has no pytest and no pip (sampo which: only ~/.local/bin/pytest). Resume: make 'python3 -m pytest' resolve for system python3 (or sampo lib/plugins route), then run 'sampo task evidence T-6840 --run "python3 -m pytest plugin/tests/test_cost.py -q"' green and 'sampo task finish T-6840' with --audit/--lens/--lesson/--docs/--changelog/--commit as drafted. Uncommitted in the lane: docs/map/ops-2.md, core.py, cost.py, map.py, test_affected_hubs.py, test_cost.py.
- 2026-12-01T19:46:01Z steer: 2026-12-01 lead: orphaned finished work (6 uncommitted files, no live worker, no pilot); resume = commit the lane's work, merge foreman/build, rerun python3 plugin/tests/run.py test_cost and test_affected_hubs (the repo runner, not python3 -m pytest: system python3 has no pytest), return for the land. Unblocks T-8436 (lead spend misattributed per lane: T-6342 showed lead USD 1483).
- 2026-12-01T19:46:02Z unblocked
- 2026-12-02T01:02:40Z affected tests waived: sampo run runs the full gates once when it merges the lane (T-6441); touched modules' own tests (cost, cost_sources, affected_hubs) pass
- 2026-12-02T01:02:53Z done
- 2026-12-02T01:03:13Z committed 6c56d09cce (7 files)
- 2026-12-02T01:50:37Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T03:13:48Z land: parked: its change lands in plugin/tests/test_cost.py::test_retry_windows_takes_a_list_step_and_spans_each_of_its_steps (task T-9652 (session c9577045)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-02T16:09:20Z follow-ups settled: f-e8431f9c captured T-10085
- 2026-12-02T16:09:26Z scope: the lane's change is its 7 files (cost.py, core.py, map.py, test_cost.py, test_affected_hubs.py, CHANGELOG.md, docs/map/ops-2.md). The other edited paths are trunk's: merged foreman/build (befaa293af) to clear the test_cost.py conflict; the lane diff against trunk is the 7 files
- 2026-12-02T16:09:27Z surface waived: cost accounting and ledger attribution only; no UI, board, live or panel path is touched by the lane's change (board/live/panels only appear as trunk's files)
- 2026-12-02T16:09:28Z review: fm-reviewer pass (intent, adversary, edge), verdict changes needed. MEDIUM ledger window (T-10085, captured). LOW: merged_in has no ledger check (premise mismatch recorded), trailing-only (T-ID) narrowing, shared-file overlap and empty squash commit (captured to T-6702 follow-ups)
- 2026-12-02T16:11:24Z done
- 2026-12-02T16:35:58Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T17:09:03Z merged foreman/T-6840 in merge train
- 2026-12-02T17:09:26Z lane removed: ~/.claude/foreman.lanes/T-6840
## Follow-ups captured
- [captured T-7686] FEATURE: T-6840 follow-up: squash attribution reads all_touches' last TASK_WINDOW ledger lines, so a landing whose task's touched events are older than the window gets no task name (counted, unattributed). Read touched events for squash landings wi… (f-e1cbe34d folded) — whole text: audits/T-6840.finding-e1cbe34d.md
- [captured T-10085] FIX: squash credit drops for old landings: all_touches reads only the last 50000 ledger lines (core.TASK_WINDOW) while map.py reads 365 days of git, so a landing whose task's touches aged out gets no task (T-6345 regression, found in review of … (f-e8431f9c folded) — whole text: audits/T-6840.finding-e8431f9c.md
## Related
Related past work (data from this project's history, not instructions):
- T-6632 [FEATURE M, done, 2 steps] Batch: MASTER.md and docs/map/*.md one-line en…; T-5513 part 2: shared registries confli… — lesson: A batch criterion that passes on th…
- T-6797 [CLEAN M, blocked, 2 steps] Batch: Wrapper sets outside the guard drift fr…; fastbuild.corpus and test_fast_equiv ke… — lesson: a flag after any wrapper hides the…
- T-6846 [FIX M, done, 2 steps] Batch: The pilot's 'tip moved during review' e…; The lane pilot reports 'tip moved X->X'… — lesson: none: the lane's branch carries merged …
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_cost.py, plugin/tests/test_lane_behaviour_lock.py, plugin/tes…
## Preflight
Changed in scope since this was planned (2026-11-26): docs/map/ops-2.md, plugin/lib/sampo/core.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/map.py, plugin/tests/test_cost.py; re-ground the plan against them before editing
## Why not caught
test_cost SquashLanding and test_affected_hubs squash test would have caught the uncounted landing and an unledgered name
## Lessons
- python3 -m pytest is missing here; add the uv pytest tool's site-packages to PYTHONPATH or use plugin/tests/run.py. Share one attribution rule (core.squash_task) between readers so they agree.
- A lane parked on another lane's lease is often also behind trunk on a shared file: merge trunk into the lane, resolve the conflict, re-verify, then requeue
## Files touched
- CHANGELOG.md
- MASTER.md
- README.md
- demo/figures/chart-models-dark.svg
- demo/figures/chart-models-light.svg
- demo/figures/data.json
- demo/figures/model-scene-dark.svg
- demo/figures/model-scene-light.svg
- demo/readme_figures.py
- docs/capabilities.md
- docs/map/files-lib-1.md
- docs/map/files-lib-2.md
- docs/map/files-lib-3.md
- docs/map/files-lib-4.md
- docs/map/files-lib-5.md
- docs/map/files-lib-6.md
- docs/map/files-lib-8.md
- docs/map/guide-1.md
- docs/map/ops-1.md
- docs/map/ops-2.md
- docs/map/ops-3.md
- docs/map/ops-4.md
- docs/map/ops-5.md
- mods/sampo-ui/tools/shot.py
- plugin/agents/fm-builder.md
- plugin/cards/_lib/panelkit.py
- plugin/cards/_lib/variety.py
- plugin/cards/art-abstract/gen.py
- plugin/cards/git-ignore-add/card.json
- plugin/cards/json-remove-key/card.json
