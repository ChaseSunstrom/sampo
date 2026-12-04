---
id: T-6690
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/panels.py, plugin/lib/sampo/recall.py, plugin/lib/sampo/risk.py, plugin/tests/test_panels.py, plugin/tests/test_recall.py, plugin/tests/test_risk.py, plugin/tests/test_feed.py, plugin/lib/sampo/moonscale.py, plugin/tests/test_moons_scale.py, plugin/lib/sampo/docs.py, plugin/tests/test_docsdrift.py]
depends_on: []
source: discovered
created: 2026-11-26T01:50:27Z
updated: 2026-11-29T16:11:19Z
asked: derived
batch: [T-3818, T-4373, T-4751, T-4757, T-4782, T-4800, T-6451]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_panels.py -q, python3 -m pytest plugin/tests/test_recall.py -q, python3 -m pytest plugin/tests/test_risk.py -q]
base: 9357b03c286aa54a9662a14c50bd9c26378a7119
base_tree: 9f13433706ad939cba01b1c456497787552745ce
predict_minutes: 20
predict_attempts: 1
plan0_at: 2026-11-29T14:02:01Z
plan0_scope: [plugin/lib/sampo/panels.py, plugin/lib/sampo/recall.py, plugin/lib/sampo/risk.py, plugin/tests/test_panels.py, plugin/tests/test_recall.py, plugin/tests/test_risk.py]
builder_model: haiku
review_tree: adf206e1f1ec
changes_asked: lane-pilot
changes_asked_at: 2026-11-29T14:18:05Z
changes_asked_tree: adf206e1f1ec
ptier: normal
ptier_why: claimed M; 8 files; 131 changed lines; no linked test for plugin/lib/sampo/docs.py, plugin/lib/sampo/moonscale.py, plugin/lib/sampo/recall.py
verified: strong
unproven: [meaning]
builder_returned: 2026-11-29T14:16:14Z
returned_tip: 8be605ad1c35703deffa409da977c1eb87c860d7
pilot_tip: 8be605ad1c35703deffa409da977c1eb87c860d7
pilot_inputs: 1e2e4acd9711242b7f5794802e5db279014349995cc4d76e3c10af5b4ceb4d97
pilot_code: f763ae50c11c
pilot_ok: [adversary:8be605ad1c35703deffa409da977c1eb87c860d7, edge:8be605ad1c35703deffa409da977c1eb87c860d7]
pilot_outcome: accepted
pilot_reason: 
pilot_for: 2026-11-29T14:16:14Z
deferred_to: T-8044
deferred_tree: adf206e1f1ec
reviewed_tip: 8be605ad1c35703deffa409da977c1eb87c860d7
accepted_tip: 8be605ad1c35703deffa409da977c1eb87c860d7
accepted_at: 1795963454.9
pilot_done_for: 2026-11-29T14:16:14Z
pilot_done_tip: 8be605ad1c35703deffa409da977c1eb87c860d7
pilot_done_at: 2026-11-29T14:44:15Z
lane_stop: merged 2026-11-29T15:42:58Z
---
# Batch: AC says six panels but nine shipped, so…; meaning_unproven` (recall.py:829) ignor…; The `risk` directory is also…
## Raw request
> T-3818: AC says six panels but nine shipped, so the task text needs updating. No test exercises a real `Feed` for idle writes or cost
> (noticed by an agent; research T-3699-review)
> T-4373: meaning_unproven` (recall.py:829) ignores Non-goals while `unchecked_clauses` honours them, so a clause the plan excused is labelled unproven at close
> (noticed by an agent; research T-4363-review)
> T-4751: the `risk` directory is also read by other code. A one-line test that `forgive` stays cheap after the first block ever would pin the import cost
> (noticed by an agent; research T-4742-review2)
> T-4757: docs.py:98-101` `_ignored` is keyed on the full `::` id while findings now use the file part, so ignore entries may no longer match. Worth a test
> (noticed by an agent; research T-4155-review)
> T-4782: orphan `.prio-*`/`.wait-*` temp files remain if a process dies between create and rename (pre-existing, no cleanup)
> (noticed by an agent; research T-4688-review)
> T-4800: - `_waiter_pids`, `_holds_a_slot`, `_prio_first` and `_free_slot` each rescan all n+2 slot files per pass per waiting thread. Take one snapshot per pass
> (noticed by an agent; research T-4789-review)
> T-6451: moonscale.py:1978-1984: promote's `spent` list is unbounded and shares the 200-entry cap (pre-existing). The builder's lens pass is missing, per the brief
> (noticed by an agent; research T-5184-review)
## Interpretation
Reading 1: do T-3818, T-4373, T-4751, T-4757, T-4782, T-4800, T-6451 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6690. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3818: AC says six panels but nine shipped, so the task text needs updating. No test exercises… works — verify with `python3 plugin/tests/run.py test_feed -k real_feed_idle_cost`
- [x] T-4373: meaning_unproven` (recall.py:829) ignores Non-goals while `unchecked_clauses` honours… works — verify with `python3 plugin/tests/run.py test_recall -k meaning_unproven_non_goals`
- [x] T-4751: The `risk` directory is also read by other code. A one-line test that `forgive` stays… works — verify with `python3 plugin/tests/run.py test_risk -k forgive_cheap_after_first_block`
- [x] T-4757: docs.py:98-101` `_ignored` is keyed on the full `::` id while findings now use the file… works — verify with `python3 plugin/tests/run.py test_docsdrift -k id_an_ignore_entry_matches`
- [x] T-4782: Orphan `.prio-*`/`.wait-*` temp files remain if a process dies between create and rename… works — verify with `python3 plugin/tests/run.py test_run_lend -k the_temp_file_of_a_marker`
- [x] T-4800: - `_waiter_pids`, `_holds_a_slot`, `_prio_first` and `_free_slot` each rescan all n+2… works — verify with `python3 plugin/tests/run.py test_run_lend -k a_pass_reads_the_slots_and_the_waiters_once`
- [x] T-6451: moonscale.py:1978-1984: promote's `spent` list is unbounded and shares the 200-entry cap… works — verify with `python3 plugin/tests/run.py test_moons_scale -k spent_list_bounded`
## Non-goals
## Approach (options → choice → why)
1. use what exists: one shared RED test file per member, run each member's own -k subset per step, and run the full gates once at close; likely outcome: one plan read and one gate run serve all seven members with no new harness. 2. do less: close only the one-line fixes now (T-4751, T-4800) and leave the rest open; fails if: the batch is closed done in T-6690 while five members still have no failing test. 3. one commit per member instead of one batch commit; fails if: a single review and commit hides which member broke the gate, which the batch reading does not allow. Choice 1 (70%): option 1 is what Reading 1 asks for, and it keeps each member's criteria separately checkable while paying for one gate run.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/cards/_lib/panelkit.py, plugin/tests/test_art_engine.py, plugin/lib/sampo/hooks.py, plugin/cards/art-abstract/gen.py, plugin/lib/sampo/cli.py.
## Execution prompt
## Steps
1. [x] T-3818: AC says six panels but nine shipped, so the task text needs updating. No test exercises…
2. [x] T-4373: meaning_unproven` (recall.py:829) ignores Non-goals while `unchecked_clauses` honours…
3. [x] T-4751: The `risk` directory is also read by other code. A one-line test that `forgive` stays…
4. [x] T-4757: docs.py:98-101` `_ignored` is keyed on the full `::` id while findings now use the file…
5. [x] T-4782: Orphan `.prio-*`/`.wait-*` temp files remain if a process dies between create and rename…
6. [x] T-4800: - `_waiter_pids`, `_holds_a_slot`, `_prio_first` and `_free_slot` each rescan all n+2…
7. [x] T-6451: moonscale.py:1978-1984: promote's `spent` list is unbounded and shares the 200-entry cap…
## Resume here
<!-- auto -->
- 2026-11-29T14:12:58Z steps 7/7 done
- git: foreman/T-6690; 6 uncommitted: plugin/lib/sampo/moonscale.py, plugin/lib/sampo/recall.py, plugin/tests/test_moons_scale.py, plugin/tests/test_recall.py, plugin/tests/test_risk.py, plugin/tests/test_feed.py
- touched since last checkpoint: plugin/tests/test_moons_scale.py, plugin/lib/sampo/moonscale.py
## Docs impact
None: the batch changes behaviour only in moonscale's moons_drawn logging (chunked, not truncated) and recall's meaning_unproven (a Non-goals line excuses its clause); the rest pins existing behaviour with tests. No user-facing docs name these.
## Verification evidence
- (ac 2) `timeout 600 python3 plugin/tests/run.py test_recall -k meaning_unproven_non_goals 2>&1 | tail -25` → ✗ exit 1 · Ran 1 tests in 6.0s (1 jobs, 16 at a time; slowest: MeaningNonGoals 0s; cpu 5.7 s) / FAILED (1 classes: test_recall.MeaningNonGoals) [ran] [tree de06e0c37f23] [world c30dcdb9a4] (2026-11-29T14:04:47Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_feed -k real_feed_idle_cost 2>&1 | tail -15` → ✗ exit 1 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: FeedIdle 0s; cpu 1.2 s) / FAILED (1 classes: test_feed.FeedIdle) [ran] [tree aee13cb1ef4f] [world c30dcdb9a4] (2026-11-29T14:05:18Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_feed -k real_feed_idle_cost 2>&1 | tail -15` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: FeedIdle 0s; cpu 1.2 s) / OK [ran] [tree 60bc71e22054] [world c30dcdb9a4] (2026-11-29T14:05:24Z)
- (step 2) `timeout 900 python3 plugin/tests/run.py test_feed -k real_feed_idle_cost 2>&1 | tail -15` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: FeedIdle 0s; cpu 1.2 s) / OK [ran] [tree 60bc71e22054] [world c30dcdb9a4] (2026-11-29T14:05:24Z)
- (ac 3) `timeout 900 python3 plugin/tests/run.py test_risk -k forgive_cheap_after_first_block 2>&1 | tail -15` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: ForgiveCost 0s; cpu 1.3 s) / OK [ran] [tree 2efb79cadd13] [world c30dcdb9a4] (2026-11-29T14:05:42Z)
- (step 3) `timeout 900 python3 plugin/tests/run.py test_risk -k forgive_cheap_after_first_block 2>&1 | tail -15` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: ForgiveCost 0s; cpu 1.3 s) / OK [ran] [tree 2efb79cadd13] [world c30dcdb9a4] (2026-11-29T14:05:42Z)
- (step 1) `python3 plugin/tests/run.py test_feed -k real_feed_idle_cost` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: FeedIdle 0s; cpu 1.3 s) / OK [ran] [tree 2efb79cadd13] [world c30dcdb9a4] (2026-11-29T14:06:47Z)
- (step 4) `python3 plugin/tests/run.py test_docsdrift -k id_an_ignore_entry_matches` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: TaskDocsDrift 0s; cpu 1.3 s) / OK [ran] [tree 2efb79cadd13] [world c30dcdb9a4] (2026-11-29T14:06:49Z)
- (step 5) `python3 plugin/tests/run.py test_run_lend -k the_temp_file_of_a_marker` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: Tidy 0s; cpu 1.2 s) / OK [ran] [tree 2efb79cadd13] [world c30dcdb9a4] (2026-11-29T14:06:54Z)
- (step 6) `python3 plugin/tests/run.py test_run_lend -k a_pass_reads_the_slots_and_the_waiters_once` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: Gate 0s; cpu 1.2 s) / OK [ran] [tree 2efb79cadd13] [world c30dcdb9a4] (2026-11-29T14:06:59Z)
- (step 7) `python3 plugin/tests/run.py test_moons_scale -k spent_list_bounded` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: Catalogue 0s; cpu 1.3 s) / OK [ran] [tree 3e91720d6ffe] [world c30dcdb9a4] (2026-11-29T14:07:52Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_recall -k meaning_unproven_non_goals 2>&1 | tail -15` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: MeaningNonGoals 0s; cpu 1.4 s) / OK [ran] [tree 3e91720d6ffe] [world c30dcdb9a4] (2026-11-29T14:08:18Z)
- (step 2) `python3 plugin/tests/run.py test_recall -k meaning_unproven_non_goals` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: MeaningNonGoals 0s; cpu 1.4 s) / OK [ran] [tree 3e91720d6ffe] [world c30dcdb9a4] (2026-11-29T14:08:25Z)
- (ac 4) `python3 plugin/tests/run.py test_docsdrift -k id_an_ignore_entry_matches` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: TaskDocsDrift 0s; cpu 1.3 s) / OK [ran] [tree 3e91720d6ffe] [world c30dcdb9a4] (2026-11-29T14:08:33Z)
- (ac 5) `python3 plugin/tests/run.py test_run_lend -k the_temp_file_of_a_marker` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: Tidy 0s; cpu 1.2 s) / OK [ran] [tree 3e91720d6ffe] [world c30dcdb9a4] (2026-11-29T14:08:36Z)
- (ac 6) `python3 plugin/tests/run.py test_run_lend -k a_pass_reads_the_slots_and_the_waiters_once` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: Gate 0s; cpu 1.2 s) / OK [ran] [tree 3e91720d6ffe] [world c30dcdb9a4] (2026-11-29T14:08:38Z)
- (ac 7) `python3 plugin/tests/run.py test_moons_scale -k spent_list_bounded` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: Catalogue 0s; cpu 1.3 s) / OK [ran] [tree 3e91720d6ffe] [world c30dcdb9a4] (2026-11-29T14:08:41Z)
- (ac 4) `python3 plugin/tests/run.py test_docsdrift -k ignore_entry` → exit 0 · Ran 2 tests in 1.6s (1 jobs, 16 at a time; slowest: TaskDocsDrift 0s; cpu 1.3 s) / OK [ran] [tree c27b577bce19] [world c30dcdb9a4] (2026-11-29T14:14:47Z)
- (step 4) `python3 plugin/tests/run.py test_docsdrift -k ignore_entry` → exit 0 · Ran 2 tests in 1.6s (1 jobs, 16 at a time; slowest: TaskDocsDrift 0s; cpu 1.3 s) / OK [ran] [tree c27b577bce19] [world c30dcdb9a4] (2026-11-29T14:14:50Z)
- (audit intent) `sampo:fm-reviewer, intent lens on the diff` → reviewer: the T-4757 prove-rung gap (docs.py claims) found and fixed with test claims_ignore_entry; the LOW spent-assertion note is covered by the set equality already in the test; T-4800, T-6451, T-4373, T-4751 match their criteria [tree c27b577bce19] (2026-11-29T14:15:03Z)
- (audit adversary) `sampo:fm-reviewer, adversary lens (sinks read by hand; /security-review not run)` → ok: all destructive sinks guarded (kill_group pid int guard, _path fixed names, SHAPE fullmatch) [tree c27b577bce19] (2026-11-29T14:15:03Z)
- (audit edge) `sampo:fm-reviewer, edge lens on the diff` → ok: no verified finding; meaning_unproven binds twice (cost only, not a defect) [tree c27b577bce19] (2026-11-29T14:15:04Z)
- (audit edge) `sampo:fm-reviewer intent+adversary+edge on the diff; each member's pin test run green: test_feed real_feed_idle_cost, test_recall meaning_unproven_non_goals, test_risk forgive_cheap_after_first_block, test_docsdrift ignore_entry (28/28 module), test_run_lend the_temp_file_of_a_marker + a_pass_reads_the_slots_and_the_waiters_once, test_moons_scale spent_list_bounded; full changed modules run: KeepGrow 6 errors pre-existing (captured T-8039)` → meaning_unproven double bind is cost only; no defect [tree c27b577bce19] (2026-11-29T14:15:25Z)
- (ac 1) `python3 plugin/tests/run.py test_feed -k real_feed_idle_cost` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: FeedIdle 0s; cpu 1.2 s) / OK [ran] [tree adf206e1f1ec42a6bfd20b3f36531a700e32859c] [world c30dcdb9a4] (2026-11-29T14:17:32Z)
- (ac 2) `python3 plugin/tests/run.py test_recall -k meaning_unproven_non_goals` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: MeaningNonGoals 0s; cpu 1.3 s) / OK [ran] [tree adf206e1f1ec42a6bfd20b3f36531a700e32859c] [world c30dcdb9a4] (2026-11-29T14:17:32Z)
- (ac 3) `python3 plugin/tests/run.py test_risk -k forgive_cheap_after_first_block` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: ForgiveCost 0s; cpu 1.2 s) / OK [ran] [tree adf206e1f1ec42a6bfd20b3f36531a700e32859c] [world c30dcdb9a4] (2026-11-29T14:17:32Z)
- (ac 4) `python3 plugin/tests/run.py test_docsdrift -k id_an_ignore_entry_matches` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: TaskDocsDrift 0s; cpu 1.2 s) / OK [ran] [tree adf206e1f1ec42a6bfd20b3f36531a700e32859c] [world c30dcdb9a4] (2026-11-29T14:17:32Z)
- (ac 5) `python3 plugin/tests/run.py test_run_lend -k the_temp_file_of_a_marker` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: Tidy 0s; cpu 1.2 s) / OK [ran] [tree adf206e1f1ec42a6bfd20b3f36531a700e32859c] [world c30dcdb9a4] (2026-11-29T14:17:32Z)
- (ac 6) `python3 plugin/tests/run.py test_run_lend -k a_pass_reads_the_slots_and_the_waiters_once` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: Gate 0s; cpu 1.2 s) / OK [ran] [tree adf206e1f1ec42a6bfd20b3f36531a700e32859c] [world c30dcdb9a4] (2026-11-29T14:17:32Z)
- (ac 7) `python3 plugin/tests/run.py test_moons_scale -k spent_list_bounded` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: Catalogue 0s; cpu 1.3 s) / OK [ran] [tree adf206e1f1ec42a6bfd20b3f36531a700e32859c] [world c30dcdb9a4] (2026-11-29T14:17:32Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree adf206e1f1ec] (2026-11-29T14:18:34Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree adf206e1f1ec] (2026-11-29T14:18:34Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree adf206e1f1ec] (2026-11-29T14:44:09Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree adf206e1f1ec] (2026-11-29T14:44:10Z)
- (audit intent) `fm audit run (findings deferred to T-8044)` → ok [tree adf206e1f1ec] (2026-11-29T14:44:10Z)
## Log
- 2026-11-26T01:50:27Z created
- 2026-11-29T14:01:51Z planning pass: wrote approach, criteria from one model call
- 2026-11-29T14:01:57Z planning pass: scope plugin/lib/sampo/panels.py, plugin/lib/sampo/recall.py, plugin/lib/sampo/risk.py, plugin/tests/test_panels.py, plugin/tests/test_recall.py, plugin/tests/test_risk.py
- 2026-11-29T14:01:59Z lane: ~/.claude/foreman.lanes/T-6690 on foreman/T-6690
- 2026-11-29T14:02:01Z focused
- 2026-11-29T14:02:01Z predicted from its closes: 20 min, 1 attempt(s)
- 2026-11-29T14:02:16Z focused
- 2026-11-29T14:07:57Z set scope=['plugin/lib/sampo/panels.py', 'plugin/lib/sampo/recall.py', 'plugin/lib/sampo/risk.py', 'plugin/tests/test_panels.py', 'plugin/tests/test_recall.py', 'plugin/tests/test_risk.py', 'plugin/tests/test_feed.py', 'plugin/lib/sampo/moonscale.py', 'plugin/tests/test_moons_scale.py']
- 2026-11-29T14:07:59Z scope widened: each batch member's pin test and fix lives in its own module (recall, risk, moonscale, feed); the AC verify paths named the wrong modules (test_docs, test_prio, test_moonscale, test_slots did not exist) and are repointed to the real test names in the evidence
- 2026-11-29T14:08:04Z criterion 4 verify: `python3 plugin/tests/run.py test_docs -k ignore_matches_file_part` → `python3 plugin/tests/run.py test_docsdrift -k id_an_ignore_entry_matches`
- 2026-11-29T14:08:04Z criterion 5 verify: `python3 plugin/tests/run.py test_prio -k orphan_temp_cleanup` → `python3 plugin/tests/run.py test_run_lend -k the_temp_file_of_a_marker`
- 2026-11-29T14:08:05Z criterion 6 verify: `python3 plugin/tests/run.py test_slots -k single_snapshot_per_pass` → `python3 plugin/tests/run.py test_run_lend -k a_pass_reads_the_slots_and_the_waiters_once`
- 2026-11-29T14:08:06Z criterion 7 verify: `python3 plugin/tests/run.py test_moonscale -k spent_list_bounded` → `python3 plugin/tests/run.py test_moons_scale -k spent_list_bounded`
- 2026-11-29T14:10:57Z T-3818 and T-4757 and T-4782 and T-4800 were already fixed on trunk: their pin tests (test_feed, test_docsdrift, test_run_lend x2) are the AC evidence; only the new pins (test_feed, ForgiveCost, MeaningNonGoals, spent_list_bounded) are added
- 2026-11-29T14:10:59Z fixed on trunk: T-3818, T-4757, T-4782, T-4800 (already fixed); the new pin tests are the AC evidence
- 2026-11-29T14:14:23Z set scope=['plugin/lib/sampo/panels.py', 'plugin/lib/sampo/recall.py', 'plugin/lib/sampo/risk.py', 'plugin/tests/test_panels.py', 'plugin/tests/test_recall.py', 'plugin/tests/test_risk.py', 'plugin/tests/test_feed.py', 'plugin/lib/sampo/moonscale.py', 'plugin/tests/test_moons_scale.py', 'plugin/lib/sampo/docs.py', 'plugin/tests/test_docsdrift.py']
- 2026-11-29T14:14:23Z scope: docs.py and test_docsdrift.py: T-4757 is the prove-docs rung too (claims()), the review found the fix was only in scan(); its pin test is the AC evidence
- 2026-11-29T14:15:21Z surface waived: the diff changes no screen, panel or page; it is library code (recall, risk, moonscale, docs) and test pins (smithboard Feed is pinned, not changed), so no URL or browser shows any of it
- 2026-11-29T14:15:37Z done
- 2026-11-29T14:15:46Z committed 0ef419473d (9 files)
- 2026-11-29T14:16:14Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T15:42:58Z merged foreman/T-6690 in merge train
- 2026-11-29T16:11:19Z lane removed: ~/.claude/foreman.lanes/T-6690
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6632 [FEATURE M, done, 2 steps] Batch: MASTER.md and docs/map/*.md one-line en…; T-5513 part 2: shared registries confli… — lesson: A batch criterion that passes on th…
- T-6746 [FIX M, blocked, 8 steps] Batch: FIX: run.py reads core.TEST_OVERRIDES f…; FIX: sampo code: a criterion whose veri…; FIX: sampo code: the plan ga…
- T-6831 [PERFORMANCE M, blocked, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesso…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_moons_ground.py, plugin/tests/test_panels.py, plugin/tests/test_recall.py, plugin/tests/test_risk.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/panels.py, plugin/lib/sampo/recall.py, plugin/tests/test_panels.py; re-ground the plan against them before editing
## Lessons
- a fix at one call site of a shared helper needs every call site pinned: docs.py scan() and claims() both build the ignore list, and only scan() had the fix
## Files touched
- plugin/tests/test_recall.py
- plugin/lib/sampo/recall.py
- plugin/tests/test_feed.py
- plugin/tests/test_risk.py
- plugin/tests/test_moons_scale.py
- plugin/lib/sampo/moonscale.py
- plugin/tests/test_docsdrift.py
- plugin/lib/sampo/docs.py
