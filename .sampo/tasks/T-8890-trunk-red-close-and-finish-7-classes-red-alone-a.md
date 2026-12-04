---
id: T-8890
type: FIX
tier: M
status: planned
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-30T16:41:01Z
updated: 2026-12-03T06:28:53Z
asked: verbatim
inferred_deps: [T-7619, T-8785, T-8866, T-8875]
inferred_why: T-7619: named in its request; T-8785: named in its request; T-8866: named in its request; T-8875: named in its request
builder: 2026-12-03T06:28:53Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Trunk red, close and finish: 7 classes red alone at 649455a6fe block every ship
## Raw request
> FIX!: Trunk red, close and finish: 7 classes red alone at 649455a6fe block every ship
> CONTEXT: The user, 2026-11-30: "why hasn't anything been pushed to github in like a week?" T-8866's ship at trunk 649455a6fe exited 1: 38 classes stay red when rerun alone, so every ship since 2026-11-26 was refused before the push. Trains gate on affected tests only and live trains land past known-red classes, so trunk drifts red and only the ship's full suite sees it. 192 trunk-red or baseline-red tasks were filed so far, and about 60 are open duplicates nobody works (e.g. T-8785, T-8806, T-8807, T-8820, T-8875 all name test_private_sink_inventory). T-8773's lane (active, fix round 1 findings untaken) already fixes test_drive_wait.DriveWait, test_drive_wait_requeue.EndToEndPush and test_perf_cost.DegradeOnPace: land it rather than fix those twice. T-7619's lane (stale since 2026-11-28) fixes guard and hook classes from an older red set.
> CONTEXT: Classes: test_close_fields_trailer.CloseFieldsTrailer, test_file_map_close.FileMapClose, test_finish_proved.ProvedPaths, test_finish_self_docs.SelfDocsGap, test_secrets.Secrets, test_evidence_quality.EvidenceRedacts, test_private_sink_inventory.PrivateSinkInventory. Related: T-8866, T-7719, T-7728, T-8773 and the open private-sink duplicates T-8785, T-8806, T-8807, T-8820, T-8875 (close them with this task).
> DONE-WHEN: the seven classes pass alone :: python3 plugin/tests/run.py test_close_fields_trailer test_file_map_close test_finish_proved test_finish_self_docs test_secrets test_evidence_quality test_private_sink_inventory
## Interpretation
Reading 1 (chosen): of the seven named classes, six are red alone on trunk 6cb83238f2 and one is already green (test_evidence_quality.EvidenceRedacts: 83 tests OK alone, nothing to do). Five distinct causes, all stale tests or ratchets except possibly one: (a) test_file_map_close, test_finish_self_docs and test_finish_proved patch core.task_base but cli._file_map_gaps, _self_docs_gaps and _proved_gaps now read the base through core.lane_base (T-7297) and cli._own_view, so the diff is empty; patching lane_base turns all 13 tests green (checked on scratch copies); (b) test_secrets.test_finish_commit_leaves_out_what_was_staged_before_the_task expects a pre-staged file to be left staged, but cli.py ~3827 now refuses it (T-3905, T-6620; test_lane_train already pins the refusal); (c) test_close_fields_trailer.test_a_lane_whose_tip_carries_no_trailers_is_still_a_hand_close: the land now says '1 closed, 0 left for a hand close' (T-9061 accept runs close gates before merge, T-7329 fills missing close fields); (d) test_private_sink_inventory.test_the_target_the_walk_cannot_place_does_not_grow counts 239 against UNCLASSIFIED_MAX = 236: three new writes the walk cannot place. Reading 2 (ruled out): fix the seven classes by loosening tests or raising UNCLASSIFIED_MAX; the cap comment says it is kept, not raised, and (c) needs a root-cause look first. Not this task: the other red classes (T-8773 lane, T-9873, T-10298..T-10302 cover them); the dedupe/full-suite-after-land work is T-8894.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the three mock-based close readers pass alone: file map, self docs, proved paths — verify with `python3 plugin/tests/run.py test_file_map_close test_finish_self_docs test_finish_proved`
- [ ] a finish refuses a pre-staged file it did not change and still commits only the task's own file once unstaged; a lane with no trailers lands per the current contract — verify with `python3 plugin/tests/run.py test_secrets test_close_fields_trailer`
- [ ] the unplaced-write ratchet holds at or below its cap and the evidence redaction class stays green — verify with `python3 plugin/tests/run.py test_private_sink_inventory test_evidence_quality`
## Non-goals
## Approach (options → choice → why)
Option 1: patch the real seam in each stale test (lane_base for a, rewrite b to the new refusal then unstage, route or place the three new sinks for d, read the land path for c and either rewrite the test or fix a regression). likely outcome: six classes green, no lib change except the three sink writes, about 40 lines. Option 2: use-what-exists: the three mock tests could use a real temp git repo and the real lane_base (tests/helpers has ForemanTestCase git helpers); likely outcome: sturdier but 3x the lines and slower, no extra bug caught. Option 3: do-less: raise UNCLASSIFIED_MAX to 239 and delete the stale tests; fails if: it hides the next real new unplaced write and drops coverage of the refusals the tests pin. Option 4: revert the commits that changed the behaviour; fails if: those changes (T-7297, T-6620, T-9061) are deliberate and pinned by newer tests. Choice 1 (80%): smallest change that keeps every pin; d and c are the only ones that may need a lib edit, and the step says to look before rewriting.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test-first for (a): in plugin/tests/test_file_map_close.py, test_finish_self_docs.py and test_finish_proved.py swap mock.patch.object(cli.c, 'task_base', ...) for 'lane_base'; run the three modules green (red today: 2 errors in proved, 1 failure in file map, 2 in self docs)  <- CURRENT
2. [ ] For (b): rewrite test_secrets.test_finish_commit_leaves_out_what_was_staged_before_the_task so the first finish raises the 'staged file(s) it didn't change' refusal naming staged.txt, then git reset -q -- staged.txt, finish again and assert the commit holds only c.py and staged.txt (the slack-token file) is not committed
3. [ ] For (c): run test_close_fields_trailer alone, read what the land filled (train.py close-fields fill, T-7329, and accept's pre-merge close gates, T-9061); if the new close is the designed contract rewrite the test to assert 'closed' and the filled close lines, else fix the regression in train.py and keep the test
4. [ ] For (d): list the strict findings (sink_findings(parse_lib(), strict=True)[1] minus REVIEWED_UNROUTED) beyond the 236 baseline, find the three new writes by git log -S on plugin/lib/sampo, and place each under p.dir / c.state_dir() or route its text through c.redact_local; only if one is repo-bound and reviewed add it to REVIEWED_UNROUTED with a reason; never raise UNCLASSIFIED_MAX
5. [ ] Run the three criteria commands, then close the open private-sink duplicates (T-8785, T-7898, T-8571, and T-8806/T-8807/T-8875 if still open) as duplicates of this task, and sampo task finish with the lens notes
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_file_map_close test_finish_self_docs test_finish_proved` → ✗ exit 1 · Ran 13 tests in 170.9s (4 jobs, 14 at a time; slowest: FinishAfterARedGate 9s, FileMapClose 1s, SelfDocsGap 1s; cpu 30.5 s; waited 62 s of 171 s wall for a slot (36%), 116 s summed over jobs) / FAILED (3 classes: test_finish_proved.ProvedPaths, test_file_map_close.FileMapClose, test_finish_self_docs.SelfDocsGap) [ran] [world c30dcdb9a4] (2026-12-03T06:28:30Z)
- (ac 2) `python3 plugin/tests/run.py test_secrets test_close_fields_trailer` → ✗ exit 1 · Ran 31 tests in 301.8s (31 jobs, 14 at a time; slowest: CloseFieldsTrailer.test_a_cached_draftable_refusal_from_older_code_is_retried_at_once 14s, Clo … inish_commit_tags_the_task_logs_it_and_refuses_a_secret 13s; cpu 93.8 s; waited 194 s of 302 s wall for a slot (64%), 1955 s summed over jobs; left free slots to others: a priority run 16 s of 302 s wall); 12 more green in the cache / FAILED (2 classes: test_close_fields_trailer.CloseFieldsTrailer.test_a_lane_whose_tip_carries_no_trailers_is_still_a_hand_close, test_secrets.Secrets.test_finish_commit_leaves_out_what_was_staged_before_the_task) [ran] [world c30dcdb9a4] (2026-12-03T06:28:30Z)
- (ac 3) `python3 plugin/tests/run.py test_private_sink_inventory test_evidence_quality` → ✗ exit 124 (timed out after 119.637s) · run.py: known red again: test_private_sink_inventory.PrivateSinkInventory.test_the_target_the_walk_cannot_place_does_not_grow: FAILED (failures=1) / timed out after 119.637s [ran] [world c30dcdb9a4] (2026-12-03T06:28:30Z)
## Log
- 2026-11-30T16:41:01Z created
- 2026-12-03T06:28:53Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8890.builder.md
## Follow-ups captured
