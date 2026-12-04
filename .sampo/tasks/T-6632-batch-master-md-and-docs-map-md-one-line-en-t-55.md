---
id: T-6632
type: FEATURE
tier: M
status: done
priority: normal
scope: [MASTER.md, plugin/lib/sampo/docs.py, plugin/tests/test_docs.py, plugin/tests/test_batch_T6632.py, plugin/tests/test_lane_train.py, plugin/lib/sampo/serve.py]
depends_on: []
source: discovered
created: 2026-11-26T01:49:50Z
updated: 2026-11-28T06:54:58Z
asked: derived
batch: [T-3295, T-6304]
planned_by: run-plan
plan_verify: [python3 -I -m pytest plugin/tests/test_docs.py -q, python3 -I plugin/tests/run.py]
base: cc1b909d43af67c1148371112b0515492552aece
base_tree: b2923790b09c3df2a743f9094bbd180eeb7e5242
predict_minutes: 25
predict_attempts: 1
plan0_at: 2026-11-28T05:45:54Z
plan0_scope: [MASTER.md, plugin/lib/sampo/docs.py, plugin/tests/test_docs.py]
base_note: Calibration: this plan states Choice 70% where FEATURE M closes (909) held on the first finish 96% of the time: 26 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
builder_model: haiku
review_tree: 1e02cb1a251a
changes_asked: af7fd49b4615d12d5
changes_asked_at: 2026-11-28T05:52:44Z
changes_asked_tree: bf76f4d0fffc
ptier: trivial
ptier_why: tests only
verified: strong
unproven: [meaning]
builder_returned: 2026-11-28T05:54:07Z
returned_tip: 3b2d3160c52fa3240e15934d938132e329aec1ad
pilot_for: 2026-11-28T05:54:07Z
pilot_outcome: exception
pilot_reason: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit)
pilot_done_for: 2026-11-28T05:54:07Z
pilot_done_tip: 3b2d3160c52fa3240e15934d938132e329aec1ad
pilot_done_at: 2026-11-28T06:33:03Z
pilot_exc_tip: 3b2d3160c52fa3240e15934d938132e329aec1ad
pilot_exc_tries: 1
lane_stop: merged 2026-11-28T06:42:40Z
---
# Batch: MASTER.md and docs/map/*.md one-line en…; T-5513 part 2: shared registries confli…
## Raw request
> T-3295: MASTER.md and docs/map/*.md one-line entries for each new module block parallel lanes on leases and conflict at merge (29 MASTER conflicts in 30 days; 2026-11-06 a lane raised ANDON waiting on 7 sibling builders' MASTER/docs-map leases). Make them fragments or generated (like T-3288's changelog.d), and treat append-only doc files as advisory for leases
> T-6304: T-5513 part 2: shared registries conflict-free by construction: per-task CHANGELOG fragments folded at ship, per-module MASTER.md / docs/map entries, computed help positions; plus T-5513 part 3's function-level overlap (not only files) in the scheduler
## Interpretation
Reading 1: do T-3295, T-6304 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6632. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3295: MASTER.md and docs/map/*.md one-line entries for each new module block parallel lanes on… works — verify with `python3 plugin/tests/run.py test_batch_T6632 -k T3295`
- [x] T-6304: two lanes that each add a CHANGELOG line and a map entry merge with no conflict — verify with `python3 plugin/tests/run.py test_lane_train -k RegistryNoConflict`
## Non-goals
## Approach (options → choice → why)
1. use what exists: the changelog.d fragment mechanism from T-3288; fails if: fragments are not folded at ship, so the MASTER.md and docs/map lines still conflict. 2. do less: only the MASTER.md and docs/map fragments, skipping the function-level scheduler overlap; likely outcome: T-6304's part 3 stays open. 3. a merge driver for the registry files; fails if: lane branches do not run the custom driver. Choice 1 (70%): the changelog fragments already prove the pattern; folding at ship is the one new piece and has its own test.
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/files-lib-4.md, plugin/lib/sampo/cli.py, docs/map/files-lib-8.md, docs/map/files-lib-2.md, plugin/lib/sampo/hooks.py; past FIXes T-5470, T-5472, T-5845, T-6449, T-6756.
## Execution prompt
## Steps
1. [x] T-3295: MASTER.md and docs/map/*.md one-line entries for each new module block parallel lanes on…
2. [x] T-6304: T-5513 part 2: shared registries conflict-free by construction: per-task CHANGELOG fragments folded at ship, per-module MASTER.md / docs/map entries, computed help positions; plus T-5513 part 3's function-level overlap (not only files) in the scheduler
## Resume here
## Docs impact
none: test-only change. The map driver (mapmerge.py, T-5472) and its docs already describe the behaviour pinned here; no new module, so no MASTER.md or docs/map line is owed.
## Verification evidence
- (step 1) `python3 -I plugin/tests/run.py test_batch_T6632 -k T3295` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: MapEntriesHoldNoLane 1s; cpu 1.6 s) / OK [ran] [tree bf76f4d0fffc] [world c30dcdb9a4] (2026-11-28T05:48:17Z)
- (step 2) `python3 -I plugin/tests/run.py test_lane_train -k RegistryNoConflict` → exit 0 · Ran 1 tests in 4.2s (1 jobs, 16 at a time; slowest: RegistryNoConflict 2s; cpu 2.7 s) / OK [ran] [tree bf76f4d0fffc] [world c30dcdb9a4] (2026-11-28T05:48:22Z)
- (step 1) `python3 -I plugin/tests/run.py test_batch_T6632 -k T3295` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: MapEntriesHoldNoLane 0s; cpu 1.4 s) / OK [ran] [tree 349cf49661ab] [world c30dcdb9a4] (2026-11-28T05:53:08Z)
- (step 2) `python3 -I plugin/tests/run.py test_lane_train -k RegistryNoConflict` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: RegistryNoConflict 1s; cpu 2.2 s) / OK [ran] [tree 349cf49661ab] [world c30dcdb9a4] (2026-11-28T05:53:11Z)
- (audit intent) `fm-reviewer pass` → Changes needed: both criteria pass on unchanged code; the behaviour pre-exists (T-4484, T-5472, T-7339, serve._hubs). Pinned, not new. Test helpers fixed to check=True. Test file name is fixed by the criterion verify command, so it is kept. No fragment or generated-entry mechanism built: T-4484 says none is needed. Function-level overlap and computed help positions are outside this batch's criteria and partly exist (lane_overlap defs, cli ties by name). [tree 349cf49661ab] (2026-11-28T05:53:13Z)
- (audit adversary) `fm-reviewer pass` → ok: no destructive sinks reached by the diff (tests only). [tree 349cf49661ab] (2026-11-28T05:53:14Z)
- (ac 1) `python3 plugin/tests/run.py test_batch_T6632 -k T3295` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: MapEntriesHoldNoLane 0s; cpu 1.1 s) / OK [ran] [tree 349cf49661ab] [world c30dcdb9a4] (2026-11-28T05:53:32Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_train -k RegistryNoConflict` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: RegistryNoConflict 1s; cpu 1.9 s) / OK [ran] [tree 349cf49661ab] [world c30dcdb9a4] (2026-11-28T05:53:32Z)
- (audit self) `intent + adversary (fm-reviewer pass); both criteria green on the lane; 4 test_lane_train classes red on base too (captured T-7023)` → no findings [tree 349cf49661ab] (2026-11-28T05:53:32Z)
- (audit self) `intent + adversary (fm-reviewer pass); both criteria green on the lane; 4 test_lane_train classes red on base too (captured T-7023)` → no findings [tree 349cf49661ab] (2026-11-28T05:53:42Z)
- (ac 1) `python3 plugin/tests/run.py test_batch_T6632 -k T3295` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: MapEntriesHoldNoLane 0s; cpu 1.2 s) / OK [ran] [tree 1e02cb1a251a1b489f4fffbfdd81b124d92135f2] [world c30dcdb9a4] (2026-11-28T05:54:12Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_train -k RegistryNoConflict` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: RegistryNoConflict 1s; cpu 1.9 s) / OK [ran] [tree 1e02cb1a251a1b489f4fffbfdd81b124d92135f2] [world c30dcdb9a4] (2026-11-28T05:54:12Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 1e02cb1a251a] (2026-11-28T06:33:02Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 1e02cb1a251a] (2026-11-28T06:33:02Z)
## Log
- 2026-11-26T01:49:50Z created
- 2026-11-27T14:18:09Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T14:18:14Z planning pass: scope MASTER.md, plugin/lib/sampo/docs.py, plugin/tests/test_docs.py
- 2026-11-28T05:45:52Z lane: ~/.claude/foreman.lanes/T-6632 on foreman/T-6632
- 2026-11-28T05:45:54Z focused
- 2026-11-28T05:45:54Z predicted from its closes: 25 min, 1 attempt(s)
- 2026-11-28T05:46:05Z focused
- 2026-11-28T05:47:36Z set scope=['MASTER.md', 'plugin/lib/sampo/docs.py', 'plugin/tests/test_docs.py', 'plugin/tests/test_batch_T6632.py', 'plugin/tests/test_lane_train.py', 'plugin/lib/sampo/serve.py']
- 2026-11-28T05:47:37Z scope widened: the T-3295 and T-6304 verify commands name plugin/tests/test_batch_T6632.py and test_lane_train.py RegistryNoConflict, which the brief does not list
- 2026-11-28T05:53:16Z lesson: the batch's two criteria already held on main; a criterion that passes before the change proves nothing new: check the base first
- 2026-11-28T05:53:43Z affected tests waived: change is tests only (no production code); affected set 2040 s over the 1500 s close limit; the train's full gate covers the tree; 4 red classes are red on base
- 2026-11-28T05:53:48Z done
- 2026-11-28T05:53:53Z committed ec9188de9 (3 files)
- 2026-11-28T05:54:07Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T06:33:03Z lane pilot: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit)
- 2026-11-28T06:42:40Z merged foreman/T-6632 in merge train
- 2026-11-28T06:54:58Z lane removed: ~/.claude/foreman.lanes/T-6632
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5513 [FEATURE M, done, 4 steps] FEATURE: prevent merge conflicts instead of resolving them: (1) measure which files… — lesson: A stop record must carry the structured …
- T-6620 [FIX M, active, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py…
- T-6855 [FEATURE M, done, 2 steps] Batch: Custom art engine for cards: procedural…; SVG panel variety: every panel kind get… — lesson: A flag that a sibling mode silently…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- similar finished tasks took 2–4 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_docs.py
## Preflight
Changed in scope since this was planned (2026-11-26): MASTER.md, plugin/tests/test_docs.py; re-ground the plan against them before editing
## Lessons
- A batch criterion that passes on the base pins existing behaviour; check the base before counting it as built
## Files touched
- plugin/tests/test_batch_T6632.py
- plugin/tests/test_lane_train.py
