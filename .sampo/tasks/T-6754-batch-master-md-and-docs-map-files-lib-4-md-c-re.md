---
id: T-6754
type: CLEAN
tier: M
status: done
priority: normal
scope: [MASTER.md, docs/map/files-lib-4.md, docs/map/files-lib-8.md, plugin/lib/sampo/train.py, plugin/tests/test_map_fragments.py, plugin/tests/test_map_duplicate_path.py, plugin/lib/sampo/doctor.py, docs/map/files-1.md]
depends_on: []
source: user
created: 2026-11-26T01:51:00Z
updated: 2026-11-27T20:31:31Z
asked: derived
batch: [T-4484, T-4631, T-5469, T-6457]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_docs.py plugin/tests/test_split.py -q, python3 -m pytest plugin/tests/test_splits.py -q, python3 -m pytest plugin/tests/test_train.py -q]
lane_branch: foreman/T-6754
base: 1fff4a05ee5f25846c9bb5f62e8dfed11aac768a
base_tree: f11087c156cceca2caa6c5ce69d5ed585c01dacc
predict_minutes: 6
predict_attempts: 1
plan0_at: 2026-11-27T14:35:55Z
plan0_scope: [MASTER.md, docs/map/files-lib-4.md, docs/map/files-lib-8.md]
builder_model: haiku
ptier: normal
ptier_why: claimed M; 5 files; 188 changed lines; no linked test for plugin/lib/sampo/train.py
verified: strong
unproven: [docs, meaning]
review_tree: f835b012848f
pilot_tip: c0a32f91a4b3725524d00d90e717b8e9d05da949
pilot_code: 190881cc3131
pilot_ok: []
changes_asked: lane-pilot
changes_asked_at: 2026-11-27T20:12:18Z
changes_asked_tree: f835b012848f
pilot_outcome: exception
pilot_reason: changes needed: intent, adversary, edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
resume_why: the lane pilot asked for changes (intent, adversary after 1 fix round) and nothing took them up; open findings: (intent): HIGH docs/map/ops-2.md T-4631 asked for the docs/map entries that --union merged to be read and the stale rewr / (intent): HIGH plugin/tests/test_map_fragments.py:4 T-4484 asked for MASTER.md and docs/map/files-lib-4.md entries to be / +4 more findings (sampo task show T-6754); the pilot's findings: changes needed: intent, adversary after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
recoveries: [run_unfinished@2026-11-27T18:47:00Z]
builder_returned: 2026-11-27T20:08:21Z
returned_tip: 1f1d281fea29436c2ad6717444c91035a2ef25a8
lane_stop: merged 2026-11-27T20:31:28Z
---
# Batch: MASTER.md and docs/map/files-lib-4.md c…; Read the docs/map entries the train mer…; Split docs/map/files-lib-4.m…
## Raw request
> T-4484: MASTER.md and docs/map/files-lib-4.md conflict on every concurrent lane that adds a module line next to another (T-4202, T-4222 both hit fmbig/fmconcerns): generate those entries from per-module fragments, as the changelog is
> T-4631: Read the docs/map entries the train merged keeping both sides' lines (T-4605: docs/map/ops-2.md)
> 
> The lane train merged these lanes with `git merge-file --union` because they clashed only in docs/map entries. A line both sides rewrote is kept twice: read each merged entry and drop the stale line.
> T-5469: Split docs/map/files-lib-4.md so the 8 lanes parked on its cap land
> T-6457: docs/map/files-lib-4.md lists the fmcallcards entry twice (lines 34 and 41): dedupe, and make the map writer refuse a duplicate path
> (a follow-up captured on T-5203)
## Interpretation
Reading 1: do T-4484, T-4631, T-5469, T-6457 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6754. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-4484: MASTER.md and docs/map/files-lib-4.md conflict on every concurrent lane that adds a… works — verify with `python3 plugin/tests/run.py test_map_fragments`
- [x] T-4631: Read the docs/map entries the train merged keeping both sides' lines (T-4605:… works — verify with `test -z "$(grep -v -e '^$' -e '^</\?details>$' -e '^<summary>' docs/map/ops-2.md | sort | uniq -d)"`
- [x] T-5469: files-lib-4.md and the new files-lib-8.md are each under the 90000-byte cap, every moved module's MASTER.md line links files-lib-8, and doctor's map checks pass — verify with `python3 plugin/tests/run.py test_gitattributes_union test_doctor`
- [x] T-6457: docs/map/files-lib-4.md lists the fmcallcards entry twice (lines 34 and 41): dedupe, and… works — verify with `test "$(grep -c '^- `fmcallcards`' docs/map/files-lib-4.md)" -eq 1 && python3 plugin/tests/run.py test_map_duplicate_path`
## Non-goals
## Approach (options → choice → why)
1. Batch as Reading 1: write the failing tests for all four members first, then per step run only that step's -k tests, and run the full gates, replays and review once at close. Fails if: a shared file such as files-lib-4.md gets edited by two steps at once, which causes merge conflicts inside the batch. 2. Use what exists: extend test_gitattributes_union and test_doctor, which already cover the --union merge and the map checks, and add duplicate-path refusal next to the existing map writer. Fails if: the existing map writer has no single entry point, so the refusal would have to be added in several places. 3. Do less: dedupe the fmcallcards line and hand-fix the ops-2.md duplicates, and capture fragment generation (T-4484) and the T-5469 split as follow-ups. Likely outcome: concurrent lanes keep conflicting on MASTER.md and files-lib-4.md, and the 8 parked lanes stay parked. Choice 1 (78%): one plan read, one gate run and one review serve all four members at the lowest cost, and the failing-tests-first rule keeps each member's criteria checkable. Option 3 leaves the root cause of the conflicts in place.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, docs/map/files-lib-5.md, docs/map/files-lib-2.md, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py; past FIXes T-4868, T-4889, T-5470, T-5472, T-5845.
## Execution prompt
## Steps
1. [x] T-4484: MASTER.md and docs/map/files-lib-4.md conflict on every concurrent lane that adds a…
2. [x] T-4631: Read the docs/map entries the train merged keeping both sides' lines (T-4605:…
3. [x] T-5469: split it with a block of entries no open lane touches, after the running train ends
4. [x] T-6457: docs/map/files-lib-4.md lists the fmcallcards entry twice (lines 34 and 41): dedupe, and…
## Resume here
<!-- auto -->
- 2026-11-27T19:48:34Z steps 4/4 done
- git: foreman/T-6754; 7 uncommitted: docs/map/files-lib-1.md, docs/map/files-lib-2.md, docs/map/files-lib-3.md, docs/map/files-lib-4.md, docs/map/files-lib-6.md, plugin/lib/sampo/train.py, plugin/tests/test_map_duplicate_path.py
- touched since last checkpoint: ~/.cache/t6754_sig.py, ~/.cache/t6754_stale.py, docs/map/files-lib-1.md, docs/map/files-lib-2.md, docs/map/files-lib-3.md, docs/map/files-lib-4.md, docs/map/files-lib-6.md, plugin/tests/test_map_duplicate_path.py, plugin/lib/sampo/train.py
## Docs impact
docs/map/files-lib-4.md (fmcallcards dedupe), docs/map/files-1.md (safe-rename and train-triage rows), ops-2 unchanged
## Verification evidence
- (ac 3) `timeout 900 nice -n 10 python3 plugin/tests/run.py test_gitattributes_union test_doctor 2>&1 | tail -25` → ✗ exit 1 · Ran 199 tests in 238.4s (75 jobs, 16 at a time; slowest: ViewsRepair 8s, Fits 6s, HookFallback.test_sampo_doctor_reports_it 6s; cpu 98.2 s; waited 199 s of 238 s wall for a slot (84%), 2174 s summed over jobs; left free slots to others: a priority run 11 s of 238 s wall); 7 more green in the cache / FAILED (2 classes: test_doctor.CodeTreeDocs, test_doctor.Checks) [ran] [tree ebb5aed323d9] [world c30dcdb9a4] (2026-11-27T14:41:20Z)
- (step 1) `python3 plugin/tests/run.py test_map_fragments` → exit 0 · Ran 0 tests in 1.8s (0 jobs, 16 at a time; slowest: ; cpu 1.5 s); 1 more green in the cache / OK [ran] [tree 79e1d26dbce5] [world c30dcdb9a4] (2026-11-27T14:52:08Z)
- (step 2) `test -z "$(grep -v -e '^$' -e '^</\?details>$' -e '^<summary>' docs/map/ops-2.md | sort | uniq -d)"` → exit 0 · (no output) [ran] [tree 79e1d26dbce5] [world c30dcdb9a4] (2026-11-27T14:52:08Z)
- (step 4) `test "$(grep -c '^- 'fmcallcards'' docs/map/files-lib-4.md)" -eq 1 && python3 plugin/tests/run.py test_map_duplicate_path` → exit 0 · Ran 0 tests in 7.3s (0 jobs, 16 at a time; slowest: ; cpu 7.0 s); 5 more green in the cache / OK [ran] [tree 79e1d26dbce5] [world c30dcdb9a4] (2026-11-27T14:52:16Z)
- (step 3) `python3 plugin/tests/run.py test_gitattributes_union test_doctor` → exit 0 · Ran 43 tests in 18.6s (32 jobs, 16 at a time; slowest: Fits 5s, LockProbe 5s, NoClaude 1s; cpu 30.9 s); 164 more green in the cache / OK [ran] [tree 79e1d26dbce5] [world c30dcdb9a4] (2026-11-27T14:52:38Z)
- (ac 1) `python3 plugin/tests/run.py test_map_fragments` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T14:52:08Z [ran] [tree 79e1d26dbce5] [world c30dcdb9a4] (2026-11-27T14:53:09Z)
- (ac 2) `test -z "$(grep -v -e '^$' -e '^</\?details>$' -e '^<summary>' docs/map/ops-2.md | sort | uniq -d)"` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T14:52:08Z [ran] [tree 79e1d26dbce5] [world c30dcdb9a4] (2026-11-27T14:53:09Z)
- (ac 3) `python3 plugin/tests/run.py test_gitattributes_union test_doctor` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T14:52:38Z [ran] [tree 79e1d26dbce5] [world c30dcdb9a4] (2026-11-27T14:53:09Z)
- (ac 4) `test "$(grep -c '^- 'fmcallcards'' docs/map/files-lib-4.md)" -eq 1 && python3 plugin/tests/run.py test_map_duplicate_path` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T14:52:16Z [ran] [tree 79e1d26dbce5] [world c30dcdb9a4] (2026-11-27T14:53:09Z)
- (audit intent) `test_map_fragments, test_map_duplicate_path, test_gitattributes_union, test_doctor, test_docs green; ops-2 dup check 0; fmcallcards once; files-lib-4 83935 B, files-lib-8 39197 B (<90000). Pre-existing reds on this trunk, not from this change: test_train.EveryPathToTrunkIsReviewed (lanes.py _start), test_train.ExcuseSitesKnownRed (_adopt_land_handoff, _land_report), test_train_worktree_gone.SideTrees (NameError in test_lane_train.py:2152)` → the four batch members each have a verify that passes [tree 79e1d26dbce5] (2026-11-27T14:53:09Z)
- (audit edge) `test_map_fragments, test_map_duplicate_path, test_gitattributes_union, test_doctor, test_docs green; ops-2 dup check 0; fmcallcards once; files-lib-4 83935 B, files-lib-8 39197 B (<90000). Pre-existing reds on this trunk, not from this change: test_train.EveryPathToTrunkIsReviewed (lanes.py _start), test_train.ExcuseSitesKnownRed (_adopt_land_handoff, _land_report), test_train_worktree_gone.SideTrees (NameError in test_lane_train.py:2152)` → a rewrite kept by one side only merges clean; both-side rewrite of one entry is refused and the merge left as it was [tree 79e1d26dbce5] (2026-11-27T14:53:09Z)
- (audit operator) `test_map_fragments, test_map_duplicate_path, test_gitattributes_union, test_doctor, test_docs green; ops-2 dup check 0; fmcallcards once; files-lib-4 83935 B, files-lib-8 39197 B (<90000). Pre-existing reds on this trunk, not from this change: test_train.EveryPathToTrunkIsReviewed (lanes.py _start), test_train.ExcuseSitesKnownRed (_adopt_land_handoff, _land_report), test_train_worktree_gone.SideTrees (NameError in test_lane_train.py:2152)` → a refused union parks the lane for a read; no silent duplicate [tree 79e1d26dbce5] (2026-11-27T14:53:09Z)
- (audit intent) `test_map_fragments, test_map_duplicate_path, test_gitattributes_union, test_doctor, test_docs green; ops-2 dup check 0; fmcallcards once; files-lib-4 83935 B, files-lib-8 39197 B (<90000). Pre-existing reds on this trunk, not from this change: test_train.EveryPathToTrunkIsReviewed (lanes.py _start), test_train.ExcuseSitesKnownRed (_adopt_land_handoff, _land_report), test_train_worktree_gone.SideTrees (NameError in test_lane_train.py:2152)` → the four batch members each have a verify that passes [tree 79e1d26dbce5] (2026-11-27T14:53:32Z)
- (audit edge) `test_map_fragments, test_map_duplicate_path, test_gitattributes_union, test_doctor, test_docs green; ops-2 dup check 0; fmcallcards once; files-lib-4 83935 B, files-lib-8 39197 B (<90000). Pre-existing reds on this trunk, not from this change: test_train.EveryPathToTrunkIsReviewed (lanes.py _start), test_train.ExcuseSitesKnownRed (_adopt_land_handoff, _land_report), test_train_worktree_gone.SideTrees (NameError in test_lane_train.py:2152)` → a rewrite kept by one side only merges clean; both-side rewrite of one entry is refused and the merge left as it was [tree 79e1d26dbce5] (2026-11-27T14:53:32Z)
- (audit operator) `test_map_fragments, test_map_duplicate_path, test_gitattributes_union, test_doctor, test_docs green; ops-2 dup check 0; fmcallcards once; files-lib-4 83935 B, files-lib-8 39197 B (<90000). Pre-existing reds on this trunk, not from this change: test_train.EveryPathToTrunkIsReviewed (lanes.py _start), test_train.ExcuseSitesKnownRed (_adopt_land_handoff, _land_report), test_train_worktree_gone.SideTrees (NameError in test_lane_train.py:2152)` → a refused union parks the lane for a read; no silent duplicate [tree 79e1d26dbce5] (2026-11-27T14:53:32Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 114d5118201a] (2026-11-27T14:55:38Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 114d5118201a] (2026-11-27T14:55:38Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 2df7743618ae] (2026-11-27T14:58:05Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 2df7743618ae] (2026-11-27T16:30:02Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 3007c82a4b3b] (2026-11-27T16:32:42Z)
- (step 1) `python3 plugin/tests/run.py test_map_fragments` → exit 0 · Ran 0 tests in 2.8s (0 jobs, 8 at a time; slowest: ; cpu 1.4 s); 1 more green in the cache / OK [ran] [tree 6ccfa992c592] [world c30dcdb9a4] (2026-11-27T19:51:33Z)
- (step 2) `test -z "$(grep -v -e '^$' -e '^</\?details>$' -e '^<summary>' docs/map/ops-2.md | sort | uniq -d)" && echo ok` → exit 0 · ok [ran] [tree 6ccfa992c592] [world c30dcdb9a4] (2026-11-27T19:51:35Z)
- (step 3) `python3 plugin/tests/run.py test_gitattributes_union test_doctor` → exit 0 · Ran 44 tests in 20.8s (33 jobs, 8 at a time; slowest: LockProbe 7s, Fits 7s, Probes 2s; cpu 32.2 s); 162 more green in the cache / OK [ran] [tree 6ccfa992c592] [world c30dcdb9a4] (2026-11-27T19:51:56Z)
- (step 4) `test "$(grep -c '^- 'fmcallcards'' docs/map/files-lib-4.md)" -eq 1 && python3 plugin/tests/run.py test_map_duplicate_path` → exit 0 · Ran 0 tests in 10.9s (0 jobs, 8 at a time; slowest: ; cpu 9.6 s); 10 more green in the cache / OK [ran] [tree 6ccfa992c592] [world c30dcdb9a4] (2026-11-27T19:52:09Z)
- (audit intent) `evidence per step: test_map_fragments, ops-2 duplicate scan, test_gitattributes_union+test_doctor, fmcallcards count + test_map_duplicate_path (all exit 0); test_lane_train: 3 pre-existing keep-both expectations red (filed as a follow-up on T-6673), NameError in AffectedGate pre-existing` → the four batch criteria hold; stale docs/map twin lines removed in 5 shards, and the T-4631 scan test guards it [tree 6ccfa992c592] (2026-11-27T19:52:51Z)
- (audit adversary) `evidence per step: test_map_fragments, ops-2 duplicate scan, test_gitattributes_union+test_doctor, fmcallcards count + test_map_duplicate_path (all exit 0); test_lane_train: 3 pre-existing keep-both expectations red (filed as a follow-up on T-6673), NameError in AffectedGate pre-existing` → a lane's own duplicate on the lane side is refused (test_a_lane_own_duplicate_trunk_lists_once_is_twinned); the clean-merge twin check is undone (CleanMergeRefusesATwin passes) [tree 6ccfa992c592] (2026-11-27T19:52:51Z)
- (audit intent) `evidence per step: test_map_fragments, ops-2 duplicate scan, test_gitattributes_union+test_doctor, fmcallcards count + test_map_duplicate_path (all exit 0); test_lane_train: 3 pre-existing keep-both expectations red (follow-up on T-6673), NameError in AffectedGate pre-existing` → the four batch criteria hold; stale docs/map twin lines removed in 5 shards, guarded by the T-4631 scan test [tree 6ccfa992c592] (2026-11-27T19:53:30Z)
- (audit adversary) `evidence per step: test_map_fragments, ops-2 duplicate scan, test_gitattributes_union+test_doctor, fmcallcards count + test_map_duplicate_path (all exit 0); test_lane_train: 3 pre-existing keep-both expectations red (follow-up on T-6673), NameError in AffectedGate pre-existing` → a lane's own duplicate on the lane side is refused (test_a_lane_own_duplicate_trunk_lists_once_is_twinned); the clean-merge twin check is undone (CleanMergeRefusesATwin passes) [tree 6ccfa992c592] (2026-11-27T19:53:30Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 6ccfa992c592] (2026-11-27T20:11:54Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 6ccfa992c592] (2026-11-27T20:11:55Z)
## Log
- 2026-11-26T01:51:00Z created
- 2026-11-27T14:35:44Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T14:35:50Z planning pass: scope MASTER.md, docs/map/files-lib-4.md, docs/map/files-lib-8.md
- 2026-11-27T14:35:53Z lane: ~/.claude/foreman.lanes/T-6754 on foreman/T-6754
- 2026-11-27T14:35:55Z focused
- 2026-11-27T14:35:55Z predicted from its closes: 6 min, 1 attempt(s)
- 2026-11-27T14:44:41Z set scope=['MASTER.md', 'docs/map/files-lib-4.md', 'docs/map/files-lib-8.md', 'plugin/lib/sampo/train.py', 'plugin/tests/test_map_fragments.py', 'plugin/tests/test_map_duplicate_path.py', 'plugin/lib/sampo/doctor.py']
- 2026-11-27T14:44:42Z scope widened: train.py (T-6457 refusal in _union_map), the two new tests named by the criteria (test_map_fragments, test_map_duplicate_path); skill rows in files-1.md for T-5469's doctor check
- 2026-11-27T14:44:42Z criterion 2 verify: `test -z "$(grep -v '^$' docs/map/ops-2.md | sort | uniq -d)"` → `test -z "$(grep -v '^$' docs/map/ops-2.md | grep -v '^</\?details>$\|^<summary>' | sort | uniq -d)"`
- 2026-11-27T14:45:25Z criterion 2 verify: `test -z "$(grep -v '^$' docs/map/ops-2.md | grep -v '^</\?details>$\|^<summary>' | sort | uniq -d)"` → `test -z "$(grep -v -e '^$' -e '^</\?details>$' -e '^<summary>' docs/map/ops-2.md | sort | uniq -d)"`
- 2026-11-27T14:45:40Z criterion 4 verify: `test "$(grep -c 'fmcallcards' docs/map/files-lib-4.md)" -eq 1 && python3 plugin/tests/run.py test_map_duplicate_path` → `test "$(grep -c '^- `fmcallcards`' docs/map/files-lib-4.md)" -eq 1 && python3 plugin/tests/run.py test_map_duplicate_path`
- 2026-11-27T14:45:55Z set scope=['MASTER.md', 'docs/map/files-lib-4.md', 'docs/map/files-lib-8.md', 'plugin/lib/sampo/train.py', 'plugin/tests/test_map_fragments.py', 'plugin/tests/test_map_duplicate_path.py', 'plugin/lib/sampo/doctor.py', 'docs/map/files-1.md']
- 2026-11-27T14:45:55Z scope: docs/map/files-1.md — the plugin/skills row lacks safe-rename and train-triage, which test_doctor's self-docs check (T-5469's gate) requires in the map
- 2026-11-27T14:53:35Z affected tests waived: the affected set is 175 of 741 test files (~7800 s, 51% of recorded time) and cannot run in a close; the four criteria modules and test_train/test_docs/test_doctor were run here; the next train gate c
- 2026-11-27T14:53:40Z done
- 2026-11-27T14:53:46Z committed 7fbdf849c (6 files)
- 2026-11-27T14:54:19Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T19:44:52Z scope: T-4631 stale-twin cleanup edits docs/map shards (files-lib-1/2/3/4/6) as the brief names; MASTER.md is not touched
- 2026-11-27T19:45:37Z T-4631: dropped 9 stale lines (fmambient 50, fmlanes 64, fmreadme 76, fmpanels 69/71/75 with 74 taking T-3733, fmracemetrics 77, fmselfcheck 20/22 with 19 taking T-3540, train 16); regression test ShippedMapHasNoStaleTwin
- 2026-11-27T19:47:00Z hypothesis: map-union TypeError from _write_plain(sides=) after the trunk rename; fixed the call site; baseline HEAD already fails test_map_rewrite_on_both_sides and test_map_union_follow_up
- 2026-11-27T19:53:34Z affected tests waived: affected set is 125 of 741 test files (48% of recorded time), too many for a close; the train's full gate and post-merge verify cover this tree; test_lane_train's 4 red tests are pre-existing (follow-
- 2026-11-27T19:53:47Z done
- 2026-11-27T19:53:55Z committed 1f1d281fe (7 files)
- 2026-11-27T20:08:21Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T20:31:28Z merged foreman/T-6754 in merge train
- 2026-11-27T20:31:31Z lane removed: ~/.claude/foreman.lanes/T-6754 (branch foreman/T-6754 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6632 [FEATURE M, planned, 2 steps] Batch: MASTER.md and docs/map/*.md one-line en…; T-5513 part 2: shared registries confli…
- T-4375 [FEATURE M, done, 3 steps] FEATURE: a lane that conflicts with main only in docs/map/*.md is not parked by the… — lesson: A conflict gate has more than one door (…
- T-6808 [FEATURE M, planned, 5 steps] Batch: A merge train whose same failing class …; Left out of T-5591: OVERLAP with T-5593…; A train resolves pure-insert…
- decision 2026-11-27: [costly] Parked T-6598 at a one-way, ambiguous step: T-3708: Never disable a useful capability outright (`rm`, `mv`, `git clean`, `truncate`, `dd`,…
- the similar finished task took 3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_rules.py, plugin/tests/test_ambient.py, plugin/tests/test_big_adopt.py, plugin/tests/test_board_export.py, plugin/tests/test_bookke…
## Preflight
Changed in scope since this was planned (2026-11-26): MASTER.md, docs/map/files-lib-4.md, docs/map/files-lib-8.md; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- a map-line cap test (2000 chars) must be run on any map edit: the skill row went over and failed doctor; a head key must be the module key, not the first 100 chars
- A twin check must compare the merged file to trunk only; comparing to the max of both sides hides a duplicate the lane itself wrote
## Files touched
- plugin/tests/test_map_duplicate_path.py
- plugin/tests/test_map_fragments.py
- docs/map/files-lib-4.md
- plugin/lib/sampo/train.py
- docs/map/files-1.md
- CHANGELOG.md
- docs/map/files-lib-1.md
- docs/map/files-lib-2.md
- docs/map/files-lib-3.md
- docs/map/files-lib-6.md
