---
id: T-9287
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/tests/test_private_sink_inventory.py, plugin/tests/test_private_terms.py, plugin/tests/test_state_write_inventory.py, plugin/tests/test_evidence_quality.py, plugin/tests/state_write_pins.json, plugin/lib/sampo/panels.py, plugin/lib/sampo/smith.py, plugin/lib/sampo/custompanels.py, plugin/lib/fmguard.py]
depends_on: []
source: discovered
created: 2026-12-01T06:49:53Z
updated: 2026-12-02T15:00:45Z
asked: derived
plan_verify: [python3 plugin/tests/run.py test_serve.UnlandedShare, python3 -m unittest plugin.tests.test_lanepilot_trigger, sampo research show brainstorm-20261130-intelligence]
rival_at: 2026-12-02T08:00:57Z
rival_split: true
base: 9060bbf7f5d04f0af64d9ccab69dbfabacc4f519
base_tree: ccf71c3514cf2c810fcd308ed11cda1b755f2307
lane_born: 2026-12-02T08:30:49Z
predict_minutes: 39
predict_attempts: 1
plan0_at: 2026-12-02T08:30:53Z
plan0_scope: [plugin/tests/test_private_sink_inventory.py, plugin/tests/test_private_terms.py, plugin/tests/test_state_write_inventory.py, plugin/tests/test_evidence_quality.py, plugin/tests/state_write_pins.json, plugin/lib/sampo/panels.py, plugin/lib/sampo/smith.py, plugin/lib/sampo/custompanels.py, plugin/lib/fmguard.py]
builder_model: haiku
review_tree: 9ab042354a14
changes_asked: af01907e7ef6e6e17
changes_asked_at: 2026-12-02T09:00:39Z
changes_asked_tree: 0135ca79a2f1
ptier: normal
ptier_why: claimed M; 4 files; no linked test for plugin/lib/sampo/custompanels.py
verified: strong
unproven: [meaning]
builder_returned: 2026-12-02T09:18:52Z
returned_tip: 2b18130e0977a2898654395c951bd1531229f99f
pilot_tip: 2b18130e0977a2898654395c951bd1531229f99f
pilot_inputs: b2f45cae940a04e8e3157c811c0c17b09c9425785ff0a2814cdeb417a90a6d45
pilot_code: 513569450f61
pilot_ok: [adversary:2b18130e0977a2898654395c951bd1531229f99f, edge:2b18130e0977a2898654395c951bd1531229f99f]
pilot_escalated: 1 fix round made no commit: intent
pilot_outcome: accepted
pilot_reason: 
dead_ask_said: 2b18130e0977a2898654395c951bd1531229f99f
deferred_to: T-10016
deferred_tree: 9ab042354a14
reviewed_tip: 2b18130e0977a2898654395c951bd1531229f99f
accepted_tip: 2b18130e0977a2898654395c951bd1531229f99f
accepted_at: 1796210560.8
lane_stop: merged 2026-12-02T14:59:47Z
lane_stop_tip: 2b18130e0977a2898654395c951bd1531229f99f
---
# Ship refused: 30 classes red alone on trunk since 2026-11-30 23:58…
## Raw request
> Ship refused: 30 classes red alone on trunk since 2026-11-30 23:58 (test_audit_prep.AuditPrepTrunkBase … test_train.StandingShip, list in ship.log 00:40:51); nothing pushes to GitHub until they are classified (real, load, flaky) and the real ones fixed
## Interpretation
Reading 1 (chosen): of the reds listed on 2026-11-30, the four named privacy classes were run today. StateWriteInventory (-k StateWriteInventory) and EvidenceRedacts (-k EvidenceRedacts) pass, so the fmguard.py home reads and custompanels.py _def_from are already done. PrivateSinkInventory (-k PrivateSinkInventory) fails on two tests: the ratchet reads 253 against UNCLASSIFIED_MAX = 240 (test_private_sink_inventory.py:426), and three repo-bound writes are unrouted and unreviewed: ('panelmotion.py','frame') at panelmotion.py:39, ('panels.py','sheet') at panels.py:179-190 and ('smith.py','put_back') at smith.py:7679. PrivateTerms Unreadable (-k Unreadable) was not run today; the builder runs it first and drops it if it passes. Reading 2 (ruled out): raise UNCLASSIFIED_MAX to 245 or loosen a judge. Ruled out by the task text and by the comment at test_private_sink_inventory.py:426, which forbids it.
## Assumptions (confidence)
## Acceptance criteria
- [x] every repo-bound write is routed or reviewed, the ratchet is at 240 or less, and the limit is unchanged — verify with `python3 plugin/tests/run.py test_private_sink_inventory -k PrivateSinkInventory`
- [x] PrivateTerms Unreadable passes with custompanels.py classified strict or lenient and the reason in the module — verify with `python3 plugin/tests/run.py test_private_terms -k Unreadable`
- [x] StateWriteInventory stays green with _trusted_tree and _draft_run reviewed — verify with `python3 plugin/tests/run.py test_state_write_inventory -k StateWriteInventory`
- [x] EvidenceRedacts stays green — verify with `python3 plugin/tests/run.py test_evidence_quality -k EvidenceRedacts`
## Non-goals
## Approach (options → choice → why)
1. Use what exists: route each write that carries user words through the redaction helper it names (core.py:4664 redact_local; core.py:4644 cmd_for_log), which drops it from both the unrouted list and the ratchet. Fails if: redaction rewrites bytes a restore must keep (smith.py:7679 put_back copies bytes back) or the svg markup (panels.py:190). Likely outcome: the sheet write is routed and the unrouted list shrinks by one. 2. Review into REVIEWED_UNROUTED (test_private_sink_inventory.py:43) with the reason read at each site. Fails if: a reviewed site carries user words, so its reason is false. Likely outcome: the unrouted list empties; whether the ratchet count drops depends on how the walk counts reviewed sites, which the first test run shows. 3. Do less: clear only the three unrouted entries and leave the count. Fails always: 253 stays above 240, so PrivateSinkInventory stays red. Choice 1 (65%): route the sheet text if it carries user words, review the byte restore and the frame function with a reason read at the site, then place the strict sites the walk lists until the count is 240 or less; this is the only option that clears both failing assertions.
## Risks and rollback
A guard change in fmguard.py is a privacy-sensitive edit: keep the diff to reviewed-list entries unless a site is proven to write; a redaction in a restore path could corrupt a watched file; a strict classification of custompanels could refuse the board's read on a damaged list where it used to draw; never print a secret while reading the private-terms list.
Blast radius (sampo graph blast): co-changes plugin/tests/test_guard.py, plugin/tests/test_guard_sampo.py, plugin/lib/sampo/core.py, CHANGELOG.md, plugin/lib/sampo/hooks.py; past FIXes T-3538, T-5906, T-6572, T-6668, T-6677.
## Execution prompt
## Steps
1. [x] Red first, no new test (the failing classes exist): on the start tree run python3 plugin/tests/run.py test_private_sink_inventory -k PrivateSinkInventory (red today: 253 above 240; unrouted panelmotion.py frame, panels.py sheet, smith.py put_back) and python3 plugin/tests/run.py test_private_terms -k Unreadable (not run today: record its result before any edit). Drop a class from the plan if it passes on the start tree.
2. [x] Read each site: panelmotion.py:39-60 (frame: if it returns svg text only, review it with that reason; if it writes a repo file, route it), panels.py:179-200 (sheet: route the user words through c.redact_local, keep the svg markup), smith.py:7679 (put_back: review the byte restore with the reason it copies the bytes back unchanged). Custompanels.py: classify it in test_private_terms.py STRICT or LENIENT with a reason in the comment (a display-only reader is lenient, a reader that writes repo files is strict).
3. [x] Apply the edits in plugin/lib/sampo/panels.py, plugin/lib/sampo/smith.py, plugin/lib/sampo/panelmotion.py and plugin/tests/test_private_sink_inventory.py (REVIEWED_UNROUTED entries). Never raise UNCLASSIFIED_MAX.
4. [x] Lower the placed count: run PrivateSinkInventory once, read the strict sites its failing assertion lists, and route or review them until the count is 240 or less. Then run the four classes alone: PrivateSinkInventory, PrivateTerms Unreadable, StateWriteInventory, EvidenceRedacts.
5. [x] Run plugin/bin/sampo check --affected on the touched files, then record the four verify results in the log.
## Resume here
<!-- auto -->
- 2026-12-02T09:00:48Z step 1/5: Red first, no new test (the failing classes exist): on the start tree run python3 plugin/tests/run.py test_private_sink_inventory -k PrivateSinkInventory (red today: 253 above 240; unrouted panelmotion.py frame, panels.py sheet, smith.py put_back) and python3 plugin/tests/run.py test_private_terms -k Unreadable (not run today: record its result before any edit). Drop a class from the plan if it passes on the start tree.
- git: foreman/T-9287; 3 uncommitted: plugin/lib/sampo/custompanels.py, plugin/tests/test_private_sink_inventory.py, plugin/tests/test_private_terms.py
## Docs impact
none: the inventory walk is documented in its test module and in custompanels' docstrings, both updated
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_private_sink_inventory -k PrivateSinkInventory; python3 plugin/tests/run.py test_private_terms -k Unreadable` → ✗ exit 1 · Ran 15 tests in 36.6s (15 jobs, 14 at a time; slowest: Unreadable.test_a_new_reader_of_the_list_must_be_classified 12s, Unreadable.test_every_damage_mode_is_refused_by_the_cli_and_the_file_is_kept 1s, Unreadable.test_private_add_and_rm_never_overwrite_a_damaged_list_and_list_says_so 1s; cpu 11.9 s; waited 22 s of 37 s wall for a slot (60%), 214 s summed over jobs) / FAILED (1 classes: test_private_terms.Unreadable.test_a_new_reader_of_the_list_must_be_classified) [ran] [tree 3487c7d70595] [world c30dcdb9a4] (2026-12-02T08:36:20Z)
- (step 2) `python3 plugin/tests/run.py test_private_sink_inventory -k PrivateSinkInventory` → ✗ exit 1 · Ran 7 tests in 85.9s (7 jobs, 14 at a time; slowest: PrivateSinkInventory.test_every_write_bound_for_the_repo_is_routed_through_redact_local_or_review … t_place_does_not_grow 36s, PrivateSinkInventory.test_the_walk_follows_a_wrap_through_an_alias_a_name_and_a_helper 0s; cpu 46.6 s; waited 20 s of 86 s wall for a slot (23%), 72 s summed over jobs) / FAILED (2 classes: test_private_sink_inventory.PrivateSinkInventory.test_every_write_bound_for_the_repo_is_routed_through_redact_local_or_reviewed, test_private_sink_inventory.PrivateSinkInventory.test_the_target_the_walk_cannot_place_does_not_grow) [ran] [tree 3487c7d70595] [world c30dcdb9a4] (2026-12-02T08:37:51Z)
- (step 4) `python3 plugin/tests/run.py test_private_sink_inventory -k PrivateSinkInventory && python3 plugin/tests/run.py test_private_terms -k Unreadable && python3 plugin/tests/run.py test_state_write_inventory -k StateWriteInventory && python3 plugin/tests/run.py test_evidence_quality -k EvidenceRedacts` → exit 0 · Ran 60 tests in 44.4s (60 jobs, 14 at a time; slowest: EvidenceRedacts.test_every_ledger_cmd_is_written_through_cmd_for_log 11s, EvidenceRedacts.test_the_runner_evidence_of_a_verify_with_a_secret_is_stored_redacted 1s, EvidenceRedacts.test_a_long_run_of_name_text_is_linear 1s; cpu 34.1 s; waited 41 s of 44 s wall for a slot (93%), 494 s summed over jobs) / OK [ran] [tree 0135ca79a2f1] [world c30dcdb9a4] (2026-12-02T08:48:40Z)
- (step 5) `python3 plugin/tests/run.py test_private_sink_inventory && python3 plugin/tests/run.py test_custompanels && python3 plugin/tests/run.py test_private_terms -k Unreadable` → exit 0 · Ran 15 tests in 22.4s (15 jobs, 14 at a time; slowest: Unreadable.test_a_new_reader_of_the_list_must_be_classified 14s, Unreadable.test_every_damage_mode_is_refused_by_the_cli_and_the_file_is_kept 0s, Unreadable.test_private_add_and_rm_never_overwrite_a_damaged_list_and_list_says_so 0s; cpu 15.0 s; waited 20 s of 22 s wall for a slot (90%), 111 s summed over jobs) / OK [ran] [tree 0135ca79a2f1] [world c30dcdb9a4] (2026-12-02T08:57:41Z)
- (ac 1) `python3 plugin/tests/run.py test_private_sink_inventory -k PrivateSinkInventory` → exit 0 · Ran 7 tests in 52.6s (7 jobs, 14 at a time; slowest: PrivateSinkInventory.test_every_write_bound_for_the_repo_is_routed_through_redact_local_or_reviewed 31s, PrivateSinkInventory.test_the_target_the_walk_cannot_place_does_not_grow 30s, PrivateSinkInventory.test_strict_mode_flags_a_target_it_cannot_show_is_local 0s; cpu 47.7 s; waited 20 s of 53 s wall for a slot (38%), 122 s summed over jobs) / OK [ran] [tree f3fcaa05402a] [world c30dcdb9a4] (2026-12-02T09:10:36Z)
- (ac 1) `python3 plugin/tests/run.py test_private_sink_inventory -k PrivateSinkInventory` → exit 0 · Ran 7 tests in 53.8s (7 jobs, 14 at a time; slowest: PrivateSinkInventory.test_every_write_bound_for_the_repo_is_routed_through_redact_local_or_reviewed 32s, PrivateSinkInventory.test_the_target_the_walk_cannot_place_does_not_grow 32s, PrivateSinkInventory.test_a_helper_whose_every_return_is_local_places_its_callers_only 0s; cpu 48.0 s; waited 20 s of 54 s wall for a slot (38%), 128 s summed over jobs) / OK [ran] [tree f3fcaa05402a] [world c30dcdb9a4] (2026-12-02T09:10:44Z)
- (ac 2) `python3 plugin/tests/run.py test_private_terms -k Unreadable` → exit 0 · Ran 15 tests in 23.2s (15 jobs, 14 at a time; slowest: Unreadable.test_a_new_reader_of_the_list_must_be_classified 14s, Unreadable.test_private_add_and_rm_never_overwrite_a_damaged_list_and_list_says_so 1s, Unreadable.test_every_damage_mode_is_refused_by_the_cli_and_the_file_is_kept 1s; cpu 15.0 s; waited 21 s of 23 s wall for a slot (89%), 250 s summed over jobs; left free slots to others: a priority run 2 s of 23 s wall) / OK [ran] [tree f3fcaa05402a] [world c30dcdb9a4] (2026-12-02T09:11:01Z)
- (ac 2) `python3 plugin/tests/run.py test_private_terms -k Unreadable` → exit 0 · Ran 15 tests in 25.2s (15 jobs, 14 at a time; slowest: Unreadable.test_a_new_reader_of_the_list_must_be_classified 14s, Unreadable.test_every_damage_mode_is_refused_by_the_cli_and_the_file_is_kept 1s, Unreadable.test_private_add_and_rm_never_overwrite_a_damaged_list_and_list_says_so 1s; cpu 14.9 s; waited 21 s of 25 s wall for a slot (82%), 239 s summed over jobs; left free slots to others: a priority run 1 s of 25 s wall) / OK [ran] [tree f3fcaa05402a] [world c30dcdb9a4] (2026-12-02T09:11:15Z)
- (ac 3) `python3 plugin/tests/run.py test_state_write_inventory -k StateWriteInventory` → exit 0 · Ran 7 tests in 24.1s (7 jobs, 14 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 14s, StateWriteInventory.test_a_derivation_routed_through_the_sandbox_env_is_not_reported 0s, StateWriteInventory.test_a_reviewed_function_cannot_gain_a_home_use 0s; cpu 12.1 s; waited 20 s of 24 s wall for a slot (84%), 89 s summed over jobs) / OK [ran] [tree f3fcaa05402a] [world c30dcdb9a4] (2026-12-02T09:11:26Z)
- (ac 3) `python3 plugin/tests/run.py test_state_write_inventory -k StateWriteInventory` → exit 0 · Ran 7 tests in 37.0s (7 jobs, 14 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 15s, StateWriteInventory.test_the_walk_finds_a_nested_function_and_a_class_method_by_name 0s, StateWriteInventory.test_a_derivation_routed_through_the_sandbox_env_is_not_reported 0s; cpu 12.3 s; waited 20 s of 37 s wall for a slot (54%), 117 s summed over jobs) / OK [ran] [tree f3fcaa05402a] [world c30dcdb9a4] (2026-12-02T09:11:54Z)
- (ac 4) `python3 plugin/tests/run.py test_evidence_quality -k EvidenceRedacts` → exit 0 · Ran 60 tests in 88.5s (60 jobs, 14 at a time; slowest: EvidenceRedacts.test_every_ledger_cmd_is_written_through_cmd_for_log 13s, EvidenceRedacts.test_the_runner_evidence_of_a_verify_with_a_secret_is_stored_redacted 2s, EvidenceRedacts.test_the_hooks_auto_evidence_is_stored_redacted 1s; cpu 35.1 s; waited 86 s of 88 s wall for a slot (97%), 1015 s summed over jobs; left free slots to others: a priority run 4 s of 88 s wall) / OK [ran] [tree f3fcaa05402a] [world c30dcdb9a4] (2026-12-02T09:12:56Z)
- (ac 4) `python3 plugin/tests/run.py test_evidence_quality -k EvidenceRedacts` → exit 0 · Ran 60 tests in 71.6s (60 jobs, 14 at a time; slowest: EvidenceRedacts.test_every_ledger_cmd_is_written_through_cmd_for_log 12s, EvidenceRedacts.test_the_runner_evidence_of_a_verify_with_a_secret_is_stored_redacted 1s, EvidenceRedacts.test_a_long_run_of_name_text_is_linear 1s; cpu 34.4 s; waited 69 s of 72 s wall for a slot (96%), 861 s summed over jobs; left free slots to others: a priority run 3 s of 72 s wall) / OK [ran] [tree f3fcaa05402a] [world c30dcdb9a4] (2026-12-02T09:13:07Z)
- (step 1) `python3 plugin/tests/run.py test_private_terms -k Unreadable` → exit 0 · Ran 15 tests in 23.4s (15 jobs, 14 at a time; slowest: Unreadable.test_a_new_reader_of_the_list_must_be_classified 14s, Unreadable.test_a_term_that_straddles_the_cut_leaves_no_head_in_a_public_message 1s, Unreadable.test_every_damage_mode_is_refused_by_the_cli_and_the_file_is_kept 1s; cpu 15.2 s; waited 20 s of 23 s wall for a slot (86%), 268 s summed over jobs) / OK [ran] [tree f3fcaa05402a] [world c30dcdb9a4] (2026-12-02T09:13:44Z)
- (step 3) `python3 plugin/tests/run.py test_private_sink_inventory test_private_terms test_custompanels` → exit 0 · Ran 12 tests in 74.4s (12 jobs, 14 at a time; slowest: PrivateSinkInventory.test_every_write_bound_for_the_repo_is_routed_through_redact_local_or_reviewed 32s, PrivateSinkInventory.test_the_target_the_walk_cannot_place_does_not_grow 31s, UnroutedSinksTheWalkFound.test_a_retire_with_an_unreadable_list_refuses_before_it_changes_anything 2s; cpu 66.2 s; waited 20 s of 74 s wall for a slot (27%), 191 s summed over jobs); 73 more green in the cache / OK [ran] [tree f3fcaa05402a] [world c30dcdb9a4] (2026-12-02T09:14:12Z)
- (step 2) `python3 plugin/tests/run.py test_private_sink_inventory -k PrivateSinkInventory` → exit 0 · Ran 7 tests in 53.1s (7 jobs, 14 at a time; slowest: PrivateSinkInventory.test_the_target_the_walk_cannot_place_does_not_grow 31s, PrivateSinkInventory.test_every_write_bound_for_the_repo_is_routed_through_redact_local_or_reviewed 31s, PrivateSinkInventory.test_a_wrap_on_a_different_value_does_not_hide_an_unwrapped_sink 0s; cpu 48.3 s; waited 20 s of 53 s wall for a slot (38%), 94 s summed over jobs) / OK [ran] [tree f3fcaa05402a] [world c30dcdb9a4] (2026-12-02T09:14:39Z)
- (step 3) `python3 plugin/tests/run.py test_custompanels` → exit 0 · Ran 0 tests in 6.3s (0 jobs, 14 at a time; slowest: ; cpu 4.5 s); 52 more green in the cache / OK [ran] [tree f3fcaa05402a] [world c30dcdb9a4] (2026-12-02T09:14:47Z)
- (step 5) `python3 plugin/tests/run.py test_private_sink_inventory test_private_terms` → exit 0 · Ran 0 tests in 16.4s (0 jobs, 14 at a time; slowest: ; cpu 12.4 s); 33 more green in the cache / OK [ran] [tree f3fcaa05402a] [world c30dcdb9a4] (2026-12-02T09:15:09Z)
- (audit intent) `read the brief's Reading 1 scope and the four criteria against the diff` → Scope = the four privacy classes the criteria name; the other ~30 classes are out of scope (decision recorded). Criteria 1-4 green on the lane tree. [tree f3fcaa05402a] (2026-12-02T09:15:23Z)
- (audit adversary) `reviewer pass on the walker: a reassigned parameter, and a helper's return` → Finding fixed: _local_return treated a reassigned parameter as local; a parameter is now never local (test: reassigned p). The ../ escape under p.dir is captured as T-9982. [tree f3fcaa05402a] (2026-12-02T09:15:24Z)
- (audit edge) `unreadable private list: add() of a project def, user def, and cmd_board --out` → Unreadable list: add() of a project def refuses with no write; the user def still writes (new test in test_custompanels). cmd_board --out with an unreadable list raises unhandled (captured T-9983); no partial write. [tree f3fcaa05402a] (2026-12-02T09:15:25Z)
- (audit maintainer) `the ratchet and REVIEWED_UNROUTED entries read against the measured counts` → UNCLASSIFIED_MAX lowered 240 -> 236 to the measured count (never raised); the comment names the T-9287 changes. Each REVIEWED_UNROUTED reason is >= 20 chars and says why it is not repo-bound or is routed by value. [tree f3fcaa05402a] (2026-12-02T09:15:27Z)
- (ac 1) `python3 plugin/tests/run.py test_private_sink_inventory -k PrivateSinkInventory` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T09:14:39Z [ran] [tree f3fcaa05402a] [world c30dcdb9a4] (2026-12-02T09:17:46Z)
- (ac 2) `python3 plugin/tests/run.py test_private_terms -k Unreadable` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T09:13:44Z [ran] [tree f3fcaa05402a] [world c30dcdb9a4] (2026-12-02T09:17:46Z)
- (ac 3) `python3 plugin/tests/run.py test_state_write_inventory -k StateWriteInventory` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T09:11:54Z [ran] [tree f3fcaa05402a] [world c30dcdb9a4] (2026-12-02T09:17:46Z)
- (ac 4) `python3 plugin/tests/run.py test_evidence_quality -k EvidenceRedacts` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T09:13:07Z [ran] [tree f3fcaa05402a] [world c30dcdb9a4] (2026-12-02T09:17:46Z)
- (ac 1) `python3 plugin/tests/run.py test_private_sink_inventory -k PrivateSinkInventory` → exit 0 · Ran 7 tests in 54.3s (7 jobs, 14 at a time; slowest: PrivateSinkInventory.test_every_write_bound_for_the_repo_is_routed_through_redact_local_or_reviewed 33s, PrivateSinkInventory.test_the_target_the_walk_cannot_place_does_not_grow 32s, PrivateSinkInventory.test_strict_mode_flags_a_target_it_cannot_show_is_local 0s; cpu 47.1 s; waited 20 s of 54 s wall for a slot (37%), 74 s summed over jobs; left free slots to others: a priority run 2 s of 54 s wall) / OK [ran] [tree 9ab042354a1406862c2ca5a07bb0260e6f5c70ea] [world c30dcdb9a4] (2026-12-02T09:21:32Z)
- (ac 2) `python3 plugin/tests/run.py test_private_terms -k Unreadable` → exit 0 · Ran 15 tests in 23.0s (15 jobs, 14 at a time; slowest: Unreadable.test_a_new_reader_of_the_list_must_be_classified 15s, Unreadable.test_every_damage_mode_is_refused_by_the_cli_and_the_file_is_kept 1s, Unreadable.test_private_add_and_rm_never_overwrite_a_damaged_list_and_list_says_so 1s; cpu 15.0 s; waited 21 s of 23 s wall for a slot (90%), 260 s summed over jobs; left free slots to others: a priority run 2 s of 23 s wall) / OK [ran] [tree 9ab042354a1406862c2ca5a07bb0260e6f5c70ea] [world c30dcdb9a4] (2026-12-02T09:21:32Z)
- (ac 3) `python3 plugin/tests/run.py test_state_write_inventory -k StateWriteInventory` → exit 0 · Ran 7 tests in 21.0s (7 jobs, 14 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 14s, StateWriteInventory.test_a_mention_of_the_env_name_that_does_not_read_it_is_not_routing 0s, StateWriteInventory.test_a_derivation_routed_through_the_sandbox_env_is_not_reported 0s; cpu 12.1 s; waited 19 s of 21 s wall for a slot (89%), 56 s summed over jobs) / OK [ran] [tree 9ab042354a1406862c2ca5a07bb0260e6f5c70ea] [world c30dcdb9a4] (2026-12-02T09:21:32Z)
- (ac 4) `python3 plugin/tests/run.py test_evidence_quality -k EvidenceRedacts` → exit 0 · Ran 60 tests in 53.3s (60 jobs, 14 at a time; slowest: EvidenceRedacts.test_every_ledger_cmd_is_written_through_cmd_for_log 12s, EvidenceRedacts.test_the_runner_evidence_of_a_verify_with_a_secret_is_stored_redacted 1s, EvidenceRedacts.test_a_long_run_of_name_text_is_linear 1s; cpu 33.6 s; waited 50 s of 53 s wall for a slot (94%), 487 s summed over jobs) / OK [ran] [tree 9ab042354a1406862c2ca5a07bb0260e6f5c70ea] [world c30dcdb9a4] (2026-12-02T09:21:32Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 9ab042354a14] (2026-12-02T09:24:49Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 9ab042354a14] (2026-12-02T09:24:50Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 9ab042354a14] (2026-12-02T11:22:22Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 9ab042354a14] (2026-12-02T11:22:22Z)
- (audit intent) `fm audit run (findings deferred to T-10016)` → ok [tree 9ab042354a14] (2026-12-02T11:22:23Z)
## Log
- 2026-12-01T06:49:53Z created
- 2026-12-01T06:49:58Z set type=FIX
- 2026-12-01T07:29:17Z planning pass: scope plugin/lib/sampo/release.py, plugin/skills/playbooks/references/release/ship-to-main.md, plugin/tests/test_ship.py, plugin/tests/test_ship_refusal_names.py
- 2026-12-01T07:35:22Z set scope=['plugin/tests/test_private_sink_inventory.py', 'plugin/tests/test_private_terms.py', 'plugin/tests/test_state_write_inventory.py', 'plugin/tests/test_evidence_quality.py', 'plugin/tests/state_write_pins.json', 'plugin/lib/sampo/panels.py', 'plugin/lib/sampo/smith.py', 'plugin/lib/sampo/custompanels.py', 'plugin/lib/fmguard.py']
- 2026-12-02T08:30:49Z lane: ~/.claude/foreman.lanes/T-9287 on foreman/T-9287
- 2026-12-02T08:30:53Z focused
- 2026-12-02T08:30:53Z predicted from its closes: 39 min, 1 attempt(s)
- 2026-12-02T08:42:52Z step 3: walker follows a helper's returned name (_local_return) → 239 strict; 3 unrouted reviewed with reasons; cmd_board/cmd_lane dropped as routed. Next: custompanels STRICT, then run the four classes
- 2026-12-02T09:17:13Z surface waived: the diff changes no rendered output (tests, a docstring, and the add() refusal for an unreadable private list); no URL or browser to reach
- 2026-12-02T09:17:14Z scope: test_custompanels.py and test_private_terms.py are edited for the unreadable-list test and the STRICT entry; both are the privacy walk's own tests
- 2026-12-02T09:18:09Z done
- 2026-12-02T09:18:29Z committed 7591a9ef45 (5 files)
- 2026-12-02T09:18:52Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T12:57:45Z land: parked: its change lands in plugin/tests/test_private_sink_inventory.py::* (task T-8441 (session 781588ce)), plugin/tests/test_private_sink_inventory.py::_local_return (task T-8441 (session 781588ce)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-02T14:59:47Z merged foreman/T-9287 in merge train
- 2026-12-02T15:00:45Z lane removed: ~/.claude/foreman.lanes/T-9287
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: the trunk ship gate — likely `fm doctor` backed by `plugin/lib/fmguard.py` — is blocking GitHub pushes because `ship.log` at `00:40:51` lists 30 pytest classes that are red only on trunk since `2026-11-30 23:58`, from `test_audit_prep.AuditPrepTrunkBase` to `test_train.StandingShip`; pus…
- “Red alone on trunk” most likely means red in the trunk CI/replay environment, not red locally or on branches, so the work is triage of trunk-only failures rather than treating all 30 as product regressions.
- “Classes” are test classes, not source classes: the authoritative scope is the named range in `ship.log`, e.g. `test_audit_prep.AuditPrepTrunkBase`, `test_train.StandingShip`, and the intervening 28 classes.
- The requirement is to keep the gate active until it consumes durable triage state and fresh pass evidence, not to silence `ship.log`, skip tests, or bypass `fm doctor`.
Approaches:
- Add triage state to the gate in `plugin/lib/fmguard.py`: a `red_ship_triage()` check reads the `ship.log 00:40:51` list, requires `.sampo/tasks/ship_red_triage.json` entries for all 30 classes with status and evidence, and makes `fm doctor` fail before push if any class is unclassified or any `real…
- Build evidence collection around `plugin/tests/run.py`, `fm replay`, and `python3 -m pytest -q`: run each class separately on trunk, under replay, and under load where relevant using `plugin/tests/bench_hooks.py --runs 20`; label `real` when reproducible on trunk and clean local, `load` when tied t…
- Fix `real` failures at the source behaviour, not the assertions: inspect `plugin/lib/sampo/train.py` for `test_train.StandingShip`, and inspect `plugin/lib/sampo/core.py`, `plugin/lib/sampo/lanes.py`, or `plugin/lib/sampo/hooks.py` for `AuditPrepTrunkBase`; change the product/trunk state so the exi…
- Wire the refusal into the push path: have `plugin/bin/fm` or `fm doctor` run `plugin/tests/run.py`, `plugin/tests/bench_hooks.py --runs 20`, `plugin/lib/sampo/workflowlint.py`, and `python3 -m pytest -q`, then let `plugin/lib/fmguard.py` exit non-zero so `git push` cannot proceed.
Failure modes:
- Mis-scoping: the gate blocks on every red from `python3 -m pytest -q` instead of only the 30 trunk-only classes in `ship.log 00:40:51`, so unrelated local failures block ship or conversely the real list is ignored.
- Stale triage: `.sampo/tasks/ship_red_triage.json` keys only by class name, so when HEAD moves from `fe0e0cbc` or `ship.log` regenerates, old classifications remain valid; the gate must require HEAD/timestamp/run evidence and re-run.
- Flaky/load collapse: one passing retry of `test_train.StandingShip` or `test_audit_prep.AuditPrepTrunkBase` after a load spike is recorded as `flaky` or `load`, hiding a real trunk regression.
- Test-only rubber stamping: updating `plugin/tests/test_audit_prep.py` or `plugin/tests/test_train.py` expectations to match broken trunk instead of fixing `plugin/lib/sampo/train.py` or `plugin/lib/sampo/core.py`; `fm doctor` should reject test-only fixes unless source behaviour is separately verif…
## Dissent
- [x] rival reading: Likeliest: the trunk ship gate — likely `fm doctor` backed by `plugin/lib/fmguard.py` — is blocking GitHub pushes because `ship.log` at `00:40:51` lists 30 pytest classes that are red only on trunk since `2026-11-30 23:58`, from `test_audit_prep.AuditPrepTrunkBase` to `test_train.StandingShip`; pus… — answered: adopted: the ship gate is the scope; this plan covers the classes it still lists red (PrivateSinkInventory, PrivateTerms Unreadable)
- [x] rival reading: “Red alone on trunk” most likely means red in the trunk CI/replay environment, not red locally or on branches, so the work is triage of trunk-only failures rather than treating all 30 as product regressions. — answered: rejected: step 1 reproduces each class on the start tree, so no CI-only environment is assumed
- [x] rival reading: “Classes” are test classes, not source classes: the authoritative scope is the named range in `ship.log`, e.g. `test_audit_prep.AuditPrepTrunkBase`, `test_train.StandingShip`, and the intervening 28 classes. — answered: adopted: classes are test classes; this plan covers only the privacy classes named above, the other listed classes are outside it
- [x] rival reading: The requirement is to keep the gate active until it consumes durable triage state and fresh pass evidence, not to silence `ship.log`, skip tests, or bypass `fm doctor`. — answered: adopted: nothing silences ship.log, skips a test or raises UNCLASSIFIED_MAX; the count is lowered by routing or reviewing sites
- [x] rival approach: Build evidence collection around `plugin/tests/run.py`, `fm replay`, and `python3 -m pytest -q`: run each class separately on trunk, under replay, and under load where relevant using `plugin/tests/bench_hooks.py --runs 20`; label `real` when reproducible on trunk and clean local, `load` when tied t… — answered: rejected: the reds are inventory assertions on the start tree; a 20-run bench adds no evidence for them
- [x] rival approach: Fix `real` failures at the source behaviour, not the assertions: inspect `plugin/lib/sampo/train.py` for `test_train.StandingShip`, and inspect `plugin/lib/sampo/core.py`, `plugin/lib/sampo/lanes.py`, or `plugin/lib/sampo/hooks.py` for `AuditPrepTrunkBase`; change the product/trunk state so the exi… — answered: rejected: the failing assertions are in the privacy walk and inventory, not train.py or core.py behaviour; routing the three writes is already step 3
- [x] rival approach: Wire the refusal into the push path: have `plugin/bin/fm` or `fm doctor` run `plugin/tests/run.py`, `plugin/tests/bench_hooks.py --runs 20`, `plugin/lib/sampo/workflowlint.py`, and `python3 -m pytest -q`, then let `plugin/lib/fmguard.py` exit non-zero so `git push` cannot proceed. — answered: rejected: a push refusal is outside a FIX for the red classes; the fmguard gate already exists
## Related
Related past work (data from this project's history, not instructions):
- T-8892 [FIX M, done, 6 steps] Trunk red, guard and serve: 5 classes red alone at 649455a6fe block every ship — lesson: a red conflict record holds every lane merge, its …
- T-6710 [FEATURE M, active, 8 steps] Batch: Catch it earlier (T-3974): the T-2878 t…; Catch it earlier (T-3119): the train al…; Catch it earlier (T-4029): T… — lesson: A …
- T-9302 [FIX M, done, 5 steps] Trunk red: environment and load dependent tests (site_build.ModelBench, lane_cargo_target, speed_promises.SharedRunner) — lesson: a test's …
- decision 2026-12-01: T-7615: UNCLASSIFIED_MAX stays 240; the unplaced count is 247 after this batch (249 at HEAD, so the test was already red)
- similar finished tasks took 5–6 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_custompanels.py, plugin/tests/test_guard.py, plugin/tests/test_guard_writer_index.py, plugin/tests/test_panels.py, plugin/tests/test_rename_…
## Preflight
Changed in scope since this was planned (2026-12-01): plugin/lib/sampo/smith.py, plugin/tests/state_write_pins.json, plugin/tests/test_evidence_quality.py, plugin/tests/test_private_sink_inventory.py, plugin/tests/test_state_write_inventory.py; re-ground the plan against them before editing
## Why not caught
none: the reviewer caught it; a reassigned-parameter case is now in test_a_helper_whose_every_return_is_local_places_its_callers_only
## Lessons
- A walker that follows a name through assignments must treat a parameter as the caller's value even when the function reassigns it; test the reassigned case
## Plan gaps
- failed first: step 1 Red first, no new test (the failing classes exist): on the start tree run python3 plugin/tests/run.…
- failed first: step 2 Read each site: panelmotion.py:39-60 (frame: if it returns svg text only, review it with that reaso…
## Files touched
- plugin/tests/test_private_sink_inventory.py
- plugin/tests/test_private_terms.py
- plugin/lib/sampo/custompanels.py
- plugin/tests/test_custompanels.py
