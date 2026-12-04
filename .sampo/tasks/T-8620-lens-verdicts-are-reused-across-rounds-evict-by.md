---
id: T-8620
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/critique.py, plugin/lib/sampo/editverdict.py]
depends_on: []
source: user
created: 2026-11-30T05:47:06Z
updated: 2026-12-03T06:38:28Z
asked: derived
batch: [T-8607, T-6094]
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_lanepilot_trigger -k BriefInLane, python3 -m unittest plugin.tests.test_lanepilot_trigger, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*']
lane_branch: foreman/T-8620
base: bd3f3c2a07769a0b8a2f02a35a1690ad0486fdbf
base_tree: d274528be06d552b0573a4c4060aed61664df888
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-30T08:02:16Z
plan0_scope: [plugin/lib/sampo/critique.py, plugin/lib/sampo/editverdict.py]
builder_model: haiku
review_tree: ad1a2fa0d62d
changes_asked: a2ac1fbd83b3f764c
changes_asked_at: 2026-11-30T08:21:30Z
changes_asked_tree: ad1a2fa0d62d
paused_tree: 7ba59b80e5012b852205d631282f72ab562cbc27
run_kept: ~/.claude/foreman.lanes/T-8620
inferred_deps: [T-8420]
inferred_why: T-8420: named in its request
parked_tip: bd3f3c2a07769a0b8a2f02a35a1690ad0486fdbf
parked_for: T-9556
---
# Lens verdicts are reused across rounds: evict by last use, key by tree, and re-run only the lenses that asked for chang…
## Raw request
> T-8607: FIX: Lens verdicts are reused across rounds: evict by last use, key by tree, and re-run only the lenses that asked for changes
>   2,417 pilot_lens runs, 2,174 uncached; 522 same-tip repeats: 151 blank first verdicts (rightly not stored), 139 evicted, 124 fix-round misses logged under the same tip, 14 brief changes, 94 unexplained.
>   Cause: lanepilot.py:55 CACHE_MAX 200 with _store (lanepilot.py:324-332) evicting by write time and no refresh on a hit; pilot_lens logs the tip, not the tree; review_cached skips the lookup when worktree_tree (core.py:903) returns None; every lens re-runs each fix round (lanepilot.py:2535).
>   Fix: evict by last use and refresh on a hit; log the tree id; derive the tree from git when worktree_tree is None; a fix round re-runs only the lenses that asked for changes, plus a delta check of the new commits.
>   Member: T-6094. Overlaps: T-8420 T-7438.
> CONTEXT: The user asked on 2026-11-29: "Can all coand failures, agent failures, review failures, be entirely mined in detail and have batch task fixes so stuff like them stops happening, but not 1-1, just genuinely all issues." Mined: the ledger since 2026-11-22 (23,386 lens findings, 4,713 tripwire flags, every command, agent and review failure event), grouped by root cause. Each item below is one class: fix the class, not the instance, and fold the overlapping tasks it names into it.
> DONE-WHEN: a cache hit refreshes its entry, and a fix round re-runs only the asking lenses :: python3 plugin/tests/run.py test_lanepilot
> T-6094: T-6044 follow-up: the verdict cache key leaves out the review context (touched callee bodies, threat model) that comes from trunk, so a cached ok survives a trunk change that alters what the unchanged lane diff calls; add the merge-base sha (or a hash of the context file) to the key for the adversary lens at least; and test an all-cache-hit ok review through sampo lane accept (prep stamps)
## Interpretation
Reading 1: do T-8607, T-6094 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8620. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-8607: a cache hit refreshes its entry, and a fix round re-runs only the asking lenses — verify with `python3 plugin/tests/run.py test_lanepilot`
- [x] T-6094: T-6044 follow-up: the verdict cache key leaves out the review context (touched callee… works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger`
## Non-goals
## Approach (options → choice → why)
1. Evict by last use and refresh on a hit, log the tree id, derive the tree from git when worktree_tree returns None, and re-run only the lenses that asked for changes plus a delta check of new commits: fails if a cache hit returns a stale verdict after a trunk change. 2. use what exists: keep the current cache and key, and add the merge-base to the key only: fails if a fix round still re-runs every lens. 3. do less: change eviction to last use only and leave the fix-round rerun rule as it is: likely outcome: the 94 unexplained misses persist. Choice 1 (60%): the brief names five causes in one module, and options that leave the key or the rerun rule untouched keep the named misses.
## Risks and rollback
Blast radius (sampo graph blast): unknown, no co-change history for plugin/lib/sampo/critique.py, plugin/lib/sampo/editverdict.py.
## Execution prompt
## Steps
1. [x] T-8607: Lens verdicts are reused across rounds: evict by last use, key by tree, and re-run only…
2. [x] T-6094: T-6044 follow-up: the verdict cache key leaves out the review context (touched callee…
## Resume here
<!-- auto -->
- 2026-11-30T08:20:27Z steps 2/2 done
- git: foreman/T-8620; 3 uncommitted: plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanepilot 2>&1 | tail -40` → ✗ exit 1 · FAILED (1 classes: test_lanepilot.ExceptionLines) / ✗ exit 1 (116.0 s; last 19 of 19 lines) [ran] [tree d274528be06d] [world c30dcdb9a4] (2026-11-30T08:05:13Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot -k VerdictCache` → exit 0 · Ran 18 tests in 20.1s (18 jobs, 16 at a time; slowest: VerdictCache.test_a_hit_refreshes_its_entry_so_the_least_recently_used_goes_first 2s, VerdictCache.test_the_store_is_bounded 2s, VerdictCache.test_a_pilot_rerun_on_the_same_tip_costs_no_launch 2s; cpu 18.0 s; waited 17 s of 20 s wall for a slot (85%), 145 s summed over jobs) / OK [ran] [tree ad1a2fa0d62d] [world c30dcdb9a4] (2026-11-30T08:17:30Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot_fix -k Rereview` → exit 0 · Ran 4 tests in 12.0s (4 jobs, 16 at a time; slowest: Rereview.test_a_lens_clean_before_the_fix_round_reads_only_the_fix_and_the_one_that_asked_reads_whole 3s, Rereview.test_the_re_review_is_scoped_to_the_fix_delta_with_the_prior_findings_fed_in 3s, Rereview.test_a_lens_that_was_clean_before_is_read_again_at_the_new_tip 3s; cpu 8.7 s; waited 7 s of 12 s wall for a slot (61%), 17 s summed over jobs) / OK [ran] [tree ad1a2fa0d62d] [world c30dcdb9a4] (2026-11-30T08:17:45Z)
- (step 2) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 0 tests in 13.2s (0 jobs, 16 at a time; slowest: ; cpu 12.4 s); 101 more green in the cache / OK [ran] [tree ad1a2fa0d62d] [world c30dcdb9a4] (2026-11-30T08:17:59Z)
- (audit intent) `fresh-eyes reviewer (fm-reviewer) on the cache and fix-round diff; AC1 and AC2 checked against the code and the planning verify command` → HIGH resolved by decision: clean lenses keep the fix-delta read, so the literal 'only asking lenses re-run' is not met; T-5707 every-lens-at-tip kept (decision recorded). MEDIUM (accept-path test for T-6094) captured as T-8712. No other intent finding. [tree 7ba59b80e501] (2026-11-30T08:22:54Z)
- (audit edge) `reviewer code-read of the all-hit refresh path under lock contention` → LOW fixed: a refresh-only store is one non-blocking try (timeout 0); the other paths keep the default wait. VerdictCache OK after the change (23.4 s). [tree 7ba59b80e501] (2026-11-30T08:22:54Z)
- `python3 plugin/tests/run.py test_lanepilot -k VerdictCache` → ✗ exit 1 · Ran 18 tests in 22.7s (18 jobs, 16 at a time; slowest: VerdictCache.test_the_store_is_bounded 2s, VerdictCache.test_a_hit_refreshes_its_entry_so_the_l … s of 23 s wall for a slot (44%), 76 s summed over jobs) / FAILED (4 classes: test_lanepilot.VerdictCache.test_a_hit_refreshes_its_entry_so_the_least_recently_used_goes_first, test_lanepilot.VerdictCache.test_an_adversary_verdict_is_read_again_when_trunk_moves, test_lanepilot.VerdictCache.test_a_review_with_no_content_id_still_caches_on_the_committed_tree, test_lanepilot.VerdictCache.test_a_pilot_lens_line_logs_the_tree_its_verdict_was_read_at) (start tree + this task's tests) [ran] [tree 7ba59b80e501] [world c30dcdb9a4] (2026-11-30T08:23:39Z)
- `python3 plugin/tests/run.py test_lanepilot -k VerdictCache` → exit 0 · Ran 18 tests in 19.5s (18 jobs, 16 at a time; slowest: VerdictCache.test_the_store_is_bounded 2s, VerdictCache.test_a_hit_refreshes_its_entry_so_the_least_recently_used_goes_first 2s, VerdictCache.test_a_pilot_rerun_on_the_same_tip_costs_no_launch 1s; cpu 17.6 s; waited 17 s of 19 s wall for a slot (88%), 129 s summed over jobs) / OK [ran] [tree 7ba59b80e501] [world c30dcdb9a4] (2026-11-30T08:23:39Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot` → ✗ exit 1 · Ran 481 tests in 144.3s (393 jobs, 16 at a time; slowest: Unparsed 8s, LastLineReaders 8s, LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s; cpu 476.7 s; waited 113 s of 144 s wall for a slot (79%), 1219 s summed over jobs; left free slots to others: a priority run 17 s of 144 s wall); 61 more green in the cache / FAILED (1 classes: test_lanepilot.ExceptionLines) [ran] [tree 7ba59b80e501] [world c30dcdb9a4] (2026-11-30T08:27:02Z)
- (ac 2) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 0 tests in 13.5s (0 jobs, 16 at a time; slowest: ; cpu 12.8 s); 101 more green in the cache / OK [ran] [tree 7ba59b80e501] [world c30dcdb9a4] (2026-11-30T08:27:02Z)
## Log
- 2026-11-30T05:47:06Z created
- 2026-11-30T05:48:36Z set type=FIX
- 2026-11-30T06:39:41Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T06:39:55Z planning pass: scope plugin/lib/sampo/critique.py, plugin/lib/sampo/editverdict.py
- 2026-11-30T06:40:59Z data: 2,174 of 2,417 lens runs uncached, 522 same-tip repeats; the saving assumes same-tree reruns, measure them first (brainstorm T-8623)
- 2026-11-30T08:02:14Z lane: ~/.claude/foreman.lanes/T-8620 on foreman/T-8620
- 2026-11-30T08:02:16Z focused
- 2026-11-30T08:02:16Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-30T08:07:28Z scope: the verdict cache, its key and the fix round live in plugin/lib/sampo/lanepilot.py and its tests in plugin/tests/test_lanepilot.py and test_lanepilot_fix.py; the brief's scope (critique.py, editverdict.py) does not hold them
- 2026-11-30T08:24:11Z follow-ups settled: f-e3d39ce4 captured T-8714
- 2026-11-30T08:24:12Z scope: lanepilot.py: the T-8607 fix-round scope, the all-hit refresh's one lock try and _store's timeout argument (the cache's own write path); test_lanepilot_fix.py: the Rereview test and the LoopExits mock that the fix-round change needs
- 2026-11-30T08:27:26Z blocked: Done in the lane, gate red on a pre-existing failure outside this diff: test_lanepilot.ExceptionLines expects one line from a CLI usage error, but trunk prints a second 'e.g.: sampo lane new' hint line (T-4151 commit 8b55555bd0). The diff touches only lanepilot.py and its tests. Not finished: AC1's gate needs that test green. Fix captured as its own task.
- 2026-12-03T06:35:53Z lane removed: ~/.claude/foreman.lanes/T-8620 (branch foreman/T-8620 kept: not merged)
- 2026-12-03T06:38:28Z unblocked
## Follow-ups captured
- [captured T-8714] FIX: lanepilot.py:2577 still cuts the local reviewer's finding text at 300 characters (T-8517 class; leased by T-8620 when T-8619 closed) (f-e3d39ce4 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-8670 [FIX L, planned, 4 steps] Batch: review and close judged by tree, paid only when it can change the outcome
- T-8619 [FIX M, active, 2 steps] Finding parser keeps whole findings: no bare-number bodies, no fragments, no prose read as a severity, no task-less fin…
- T-6846 [FIX M, blocked, 2 steps] Batch: The pilot's 'tip moved during review' e…; The lane pilot reports 'tip moved X->X'… — lesson: none: the lane's branch carries merg…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_critique.py, plugin/tests/test_editverdict.py
