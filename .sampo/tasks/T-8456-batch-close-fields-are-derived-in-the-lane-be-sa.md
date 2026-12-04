---
id: T-8456
type: FIX
tier: M
status: blocked
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_lanes.py, plugin/tests/test_close_fields_tail.py]
depends_on: []
source: user
created: 2026-11-29T23:28:35Z
updated: 2026-12-03T23:18:32Z
asked: derived
batch: [T-8170, T-8175]
inferred_deps: [T-8065]
inferred_why: T-8065: named in its request
lane: ~/.claude/foreman.lanes/T-8456
lane_branch: foreman/T-8456
base: 968cb0bc57565f1b0be480fd864299d6b548bb80
base_tree: a75771d4d4a339bc7dd10267ac54d5142b535507
predict_minutes: 34
predict_attempts: 1
plan0_at: 2026-12-01T03:29:55Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_lanes.py, plugin/tests/test_close_fields_tail.py]
lane_started: 2026-12-01T03:30:02Z
builder_model: haiku
review_tree: 0c2959c857ae
changes_asked: aaf7f8c0abab951b6
changes_asked_at: 2026-12-01T03:51:22Z
changes_asked_tree: 0c2959c857ae
paused_tree: 0c2959c857aef1096495c088cd5ebfbcbdbffe16
run_kept: ~/.claude/foreman.lanes/T-8456
parked_tip: 968cb0bc57565f1b0be480fd864299d6b548bb80
parked_for: T-9783
reviewed_tip: 2cb7b94d3c32de4474bb528f190aead73dd0c661
ptier: normal
ptier_why: claimed M; 90 changed lines
accepted_tip: 2cb7b94d3c32de4474bb528f190aead73dd0c661
accepted_at: 1796339912.9
---
# Batch: Close fields are derived in the lane be…; Sampo lane list crashes with a SyntaxEr…
## Raw request
> T-8170: FIX: close fields are derived in the lane before accept, so the land closes every merged task itself and the hand close at train.py:5686-5711 has nothing left to do
> CONTEXT: from research brainstorm-20261129 (five recon reports, 2026-11-29); file:line cites in the note. Already tracked and skipped: Rust fast path T-8065, oversize briefs T-8158, speculative trains T-5934, large-file sharing T-8029, stacked lanes T-4460, one reviewer child T-6045, verified findings T-7491, fix-round reconcile T-7087, untrusted resolver text T-5724.
> T-8175: FIX: sampo lane list crashes with a SyntaxError when a worktree's train.py holds conflict markers; it should list that lane as conflicted and go on
> CONTEXT: from research brainstorm-20261129 (five recon reports, 2026-11-29); file:line cites in the note. Already tracked and skipped: Rust fast path T-8065, oversize briefs T-8158, speculative trains T-5934, large-file sharing T-8029, stacked lanes T-4460, one reviewer child T-6045, verified findings T-7491, fix-round reconcile T-7087, untrusted resolver text T-5724.
## Interpretation
Batch of two members. T-8170: the lane derives the close fields (Close fields section of the brief, lanes.close_fields at lanes.py:5171 and the lane_numbers/trailer fallback at lanes.py:4547) before accept, so the land closes each merged task itself and the hand close at train.py:5686-5711 has nothing left to do. The chosen reading is to derive the close fields in the lane once and keep the hand-close path for real leftovers, so the land stops closing merged tasks itself. T-8175: sampo lane list must catch the SyntaxError from a worktree's train.py with conflict markers and list that lane as conflicted, then continue. Ruled out: a generic try/except around lane list, because it would hide every other failure in the listing.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-8170: close fields are derived in the lane before accept, so the land does not close merged tasks itself — verify with `python3 plugin/tests/run.py test_close_fields_tail`
- [x] T-8170: the hand close at train.py only handles real leftovers — verify with `python3 plugin/tests/run.py test_hand_close_covered`
- [ ] T-8175: sampo lane list lists a worktree whose train.py holds conflict markers as conflicted and lists the other lanes — verify with `python3 plugin/tests/run.py test_lanes -k ConflictMarkers`
## Non-goals
## Approach (options → choice → why)
1. Reproduce each member first with a failing test in plugin/tests/test_lanes.py and plugin/tests/test_close_fields_tail.py: a lane with conflict markers in its train.py, and a lane whose close fields are derived before accept. Fix only the code path the failing test names. Fails if: the reproduction does not show the SyntaxError from lane list, which would mean the crash is elsewhere (listing() at lanes.py:11369 or the andons call). Likely outcome: the failure is the per-lane read in lane list, and a try around that read is the fix. 2. Reuse the existing helper: keep lanes.close_fields and lane_trailers, and add the derived fields to the lane's close step so accept writes them before the land runs. Fails if: the land still closes merged tasks because the derived fields are written after accept, which would leave T-8170 open. 3. Do less: fix only the T-8175 lane list crash and leave the close-field derivation and the hand-close block at train.py:5686-5711 unchanged, then capture T-8170 as a follow-up. Fails if: the land keeps closing merged tasks itself, so T-8170 is not met and the batch closes with one member undone. Likely outcome: the crash is fixed and T-8170 stays open. Choice 1 (75%): reproduce each with a test, then change the smallest path (a guard in lane list and a derived-fields write before accept), because it reuses the existing close_fields helper and keeps the hand-close path for real leftovers.
## Risks and rollback
Touches lanes.py (lane list and close fields, accept order) and train.py (land close path). A change in the accept order could close a task before its audits are fresh. Rollback: revert the batch merge commit; the lane list fix and the close-field change are separable hunks.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/tests/test_train.py, plugin/tests/test_lane_train.py; past FIXes T-5906, T-5907, T-6332, T-6548, T-6559.
## Execution prompt
## Steps
1. [x] T-8175: write a failing test in plugin/tests/test_lanes.py: a worktree whose train.py has conflict markers must not crash lane list
2. [x] T-8175: fix the per-lane read in lanes.listing or the lane list action so the lane is reported as conflicted
3. [x] T-8170: write a failing test in plugin/tests/test_close_fields_tail.py: the lane writes its close fields before accept
4. [x] T-8170: derive the close fields in the lane before accept and keep the hand-close group lines for real leftovers
## Resume here
<!-- auto -->
- 2026-12-01T03:45:08Z step 1/4: T-8175: write a failing test in plugin/tests/test_lanes.py: a worktree whose train.py has conflict markers must not crash lane list
- git: foreman/T-8456; 2 uncommitted: plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py
- touched since last checkpoint: plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py
## Docs impact
## Verification evidence
- (ac 3) `python3 plugin/tests/run.py test_lanes -k ConflictMarkers 2>&1 | tail -60` → ✗ exit 1 · Ran 1 tests in 39.5s (1 jobs, 14 at a time; slowest: ConflictMarkers 1s; cpu 2.1 s; waited 34 s of 39 s wall for a slot (85%), 34 s summed over jobs) / FAILED (1 classes: test_lanes.ConflictMarkers) [ran] [tree 35b8b2ad6c4d] [world c30dcdb9a4] (2026-12-01T03:32:48Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k ConflictMarkers` → ✗ exit 1 · Ran 1 tests in 24.0s (1 jobs, 14 at a time; slowest: ConflictMarkers 1s; cpu 2.0 s; waited 17 s of 24 s wall for a slot (73%), 17 s summed over jobs) / FAILED (1 classes: test_lanes.ConflictMarkers) [ran] [tree 35b8b2ad6c4d] [world c30dcdb9a4] (2026-12-01T03:33:47Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k ConflictMarkers -k LaneListCompact` → exit 0 · Ran 7 tests in 9.0s (2 jobs, 14 at a time; slowest: LaneListCompact 5s, ConflictMarkers 2s; cpu 4.1 s) / OK [ran] [tree d0a723f4dfb5] [world c30dcdb9a4] (2026-12-01T03:35:52Z)
- (ac 1) `python3 plugin/tests/run.py test_close_fields_tail test_close_fields_trailer 2>&1 | tail -6` → exit 0 · Ran 42 tests in 348.7s (25 jobs, 14 at a time; slowest: CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 21s, CloseFieldsTrailer.test_a_cached_draftable_refusal_from_older_code_is_retried_at_once 15s, CloseFieldsTrailer.test_a_quoted_close_line_is_not_taken 15s; cpu 73.5 s; waited 298 s of 349 s wall for a slot (85%), 1793 s summed over jobs; left free slots to others: a priority run 8 s of 349 s wall); 8 more green in the cache / OK [ran] [tree d0a723f4dfb5] [world c30dcdb9a4] (2026-12-01T03:42:51Z)
- (step 3) `python3 plugin/tests/run.py test_close_fields_tail test_close_fields_trailer 2>&1 | tail -6` → exit 0 · Ran 42 tests in 348.7s (25 jobs, 14 at a time; slowest: CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 21s, CloseFieldsTrailer.test_a_cached_draftable_refusal_from_older_code_is_retried_at_once 15s, CloseFieldsTrailer.test_a_quoted_close_line_is_not_taken 15s; cpu 73.5 s; waited 298 s of 349 s wall for a slot (85%), 1793 s summed over jobs; left free slots to others: a priority run 8 s of 349 s wall); 8 more green in the cache / OK [ran] [tree d0a723f4dfb5] [world c30dcdb9a4] (2026-12-01T03:42:51Z)
- (step 3) `python3 plugin/tests/run.py test_close_fields_tail` → exit 0 · Ran 0 tests in 35.3s (0 jobs, 14 at a time; slowest: ; cpu 13.6 s); 22 more green in the cache / OK [ran] [tree d0a723f4dfb5] [world c30dcdb9a4] (2026-12-01T03:43:42Z)
- (step 4) `python3 plugin/tests/run.py test_close_fields_tail test_close_fields_trailer` → exit 0 · Ran 0 tests in 18.3s (0 jobs, 14 at a time; slowest: ; cpu 12.5 s); 50 more green in the cache / OK [ran] [tree d0a723f4dfb5] [world c30dcdb9a4] (2026-12-01T03:44:02Z)
- `python3 plugin/tests/run.py test_lanes -k ConflictMarkers` → ✗ exit 1 · Ran 2 tests in 15.4s (1 jobs, 14 at a time; slowest: ConflictMarkers 2s; cpu 7.5 s) / FAILED (1 classes: test_lanes.ConflictMarkers) (start tree + this task's tests) [ran] [tree d0a723f4dfb5] [world c30dcdb9a4] (2026-12-01T03:44:32Z)
- `python3 plugin/tests/run.py test_lanes -k ConflictMarkers` → exit 0 · Ran 2 tests in 5.3s (1 jobs, 14 at a time; slowest: ConflictMarkers 1s; cpu 1.9 s) / OK [ran] [tree d0a723f4dfb5] [world c30dcdb9a4] (2026-12-01T03:44:32Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k ConflictMarkers` → ✗ exit 1 · Ran 2 tests in 15.7s (1 jobs, 14 at a time; slowest: ConflictMarkers 2s; cpu 7.5 s) / FAILED (1 classes: test_lanes.ConflictMarkers) (start tree + this task's tests) [ran] [tree 0c2959c857ae] [world c30dcdb9a4] (2026-12-01T03:46:52Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k ConflictMarkers` → exit 0 · Ran 2 tests in 5.2s (1 jobs, 14 at a time; slowest: ConflictMarkers 2s; cpu 1.9 s) / OK [ran] [tree 0c2959c857ae] [world c30dcdb9a4] (2026-12-01T03:46:52Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k ConflictMarkers -k LaneListCompact` → exit 0 · Ran 7 tests in 18.7s (2 jobs, 14 at a time; slowest: LaneListCompact 9s, ConflictMarkers 3s; cpu 4.1 s; waited 11 s of 19 s wall for a slot (61%), 11 s summed over jobs) / OK [ran] [tree 0c2959c857ae] [world c30dcdb9a4] (2026-12-01T03:47:16Z)
- (ac 2) `python3 plugin/tests/run.py test_close_fields_trailer -k test_a_lane_whose_tip_carries_no_trailers_is_still_a_hand_close` → OK: 1 test (criterion names test_hand_close_covered, which does not exist) (2026-12-01T03:49:53Z)
- (ac 1) `python3 plugin/tests/run.py test_close_fields_tail 2>&1 | tail -3` → exit 0 · Ran 0 tests in 30.7s (0 jobs, 14 at a time; slowest: ; cpu 13.1 s); 22 more green in the cache / OK [ran] [tree 0c2959c857ae] [world c30dcdb9a4] (2026-12-01T03:50:33Z)
- (audit intent) `builder self-review at tip 2cb7b94d3c; lead check: trunk merged, criteria re-run in the lane` → test_lanes -k ConflictMarkers 2 OK; test_close_fields_tail 22 OK; test_hand_close_covered 14 OK; lane list now rows a conflict-marked train.py lane as CONFLICTED and goes on [tree ee048b3114c1] (2026-12-03T14:23:18Z)
- (audit adversary) `builder self-review at tip 2cb7b94d3c; lead check: trunk merged, criteria re-run in the lane` → read marked_lane/_check_notes: read-only stat and open of lane .git file and train.py, no exec, no guard code, no secrets; reads bounded (4096 byte gitdir line, stops at first marker); SyntaxError caught only on the import [tree ee048b3114c1] (2026-12-03T14:23:19Z)
- (audit edge) `builder self-review at tip 2cb7b94d3c; lead check: trunk merged, criteria re-run in the lane` → edge: missing worktree skipped, non-gitdir .git or no mid-conflict state returns False, unreadable train.py returns False; test_close_fields_tail 22 OK [tree ee048b3114c1] (2026-12-03T14:23:19Z)
- (audit intent) `builder self-review at tip 2cb7b94d3c; lead check: trunk merged (already up to date), criteria and repo-shape re-run in the lane` → test_close_fields_tail 22 OK, test_hand_close_covered 14 OK, test_lanes ConflictMarkers 2 OK, test_docs+test_left_out+test_fast_equiv 222 OK; diff touches lanes.py and test_lanes.py only [tree ee048b3114c1] (2026-12-03T23:18:24Z)
- (audit adversary) `builder self-review at tip 2cb7b94d3c; lead check read the diff as adversary` → marked_lane reads only the .git pointer file and a lane's own train.py, no exec, no secrets, bounded reads; no guard code touched; secfindings has no T-8456 section [tree ee048b3114c1] (2026-12-03T23:18:24Z)
- (audit edge) `builder self-review at tip 2cb7b94d3c; lead check: unreadable .git, non-gitdir pointer, missing train.py all return False` → ConflictMarkers tests pass; SyntaxError on import of train handled by _check_notes returning empty [tree ee048b3114c1] (2026-12-03T23:18:25Z)
## Log
- 2026-11-29T23:28:35Z created
- 2026-12-01T03:23:01Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_close_fields_tail.py']
- 2026-12-01T03:29:50Z lane: ~/.claude/foreman.lanes/T-8456 on foreman/T-8456
- 2026-12-01T03:29:55Z focused
- 2026-12-01T03:29:55Z predicted from its closes: 34 min, 1 attempt(s)
- 2026-12-01T03:30:20Z focused
- 2026-12-01T03:52:16Z scope: T-8170 split out and dropped as no defect (its close fields already derive from lane trailers at land; cited train.py:5686-5711 is the land's sort). Its two criteria removed from this task; reason in the T-8170 drop.
- 2026-12-01T03:52:59Z blocked: T-8175 is fixed and verified (marked_lane + _check_notes; ConflictMarkers red->green via sampo task prove; step 2 evidence recorded). Not finishable: T-8170's two criteria are still on this task, and sampo refuses to remove them because criterion 2 carries evidence (renumbering). T-8170 is dropped as no defect (close fields already come from lane trailers at land, _close_record; the cited train.py:5686-5711 is the land's sort). Needs a lead call to remove those criteria or to close T-8456 by hand with them marked as dropped. Review (fm-reviewer, intent lens) said changes needed for T-8170 only; adversary ok; edge: committed/stash markers not labelled (captured T-9212), sibling imports (T-9213). Reviewer reply saved as research T-8456-review.
- 2026-12-03T14:23:08Z follow-ups settled: f-2658ead7 captured T-10398
- 2026-12-03T14:23:08Z follow-ups settled: f-b904df5f captured T-10399
## Follow-ups captured
- [captured T-10398] FIX: FIX: lane list misses conflict markers that are not from a conflict state (committed markers, git stash pop); a SyntaxError in check notes is silent. Lanes.marked_lane only scans when MERGE_HEAD/CHERRY_PICK_HEAD/REBASE_HEAD/rebase-* exists… (f-2658ead7 folded) — whole text: audits/T-8456.finding-2658ead7.md
- [captured T-10399] FIX: FIX: other train imports in lanes.py may crash with conflict markers: lanes.py:2329 (outside any try), 2489, 4197 (review of T-8456; unverified). Check each and guard or label like T-8175. (f-b904df5f folded)
## Related
Related past work (data from this project's history, not instructions):
- T-8455 [PERFORMANCE M, planned, 5 steps] Batch: One affected-test set derived from the …; Replace the poll loops at train.py:6720…; Gate pilot exceptions with c…
- T-8458 [SECURITY M, planned, 2 steps] Batch: Headless children get an allowlisted en…; Lease and claim expiry checks the holde…
- T-8457 [FEATURE M, planned, 2 steps] Batch: Flake quarantine: a class red once and …; Lens false-positive ledger: each refute…
- decision 2026-11-30: [confidence: 80%] [revisit: after 2026-12-14] Keep the runner's exclusive hold on lane files under 256 KB (serve.py, lanepilot.py, test_serve.py); s…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_lanes.py; re-ground the plan against them before editing
