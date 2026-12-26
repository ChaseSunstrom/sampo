# Sampo inbox review · December 18 UTC

## December 21 at 10:47 UTC · Evidence for split tasks

In the no-wait sample seven children supplied only their parents' regression checks. The following are proposed additional criteria for independent review on the combined candidate. Run each selector with `python3 plugin/tests/run.py` from a disposable checkout. Preserve parent criteria and any outstanding review or proof requirements.

| Child | Required outcome | Independent selector |
|---|---|---|
| T-13601 | Reject inaccurate positions and omitted counts. Respect opt-in, confinement, fallback and a raw read path. | `test_callcards.OutlineCap test_card_substitution.CardSubstitution` |
| T-13602 | Fit all 500 definitions when details would force a cut. Fall back on 1,500 definitions if complete ranges cannot fit. | `test_callcards.OutlineCap.test_the_private_read_can_fit_all_ranges_where_the_detailed_outline_is_cut test_callcards.OutlineCap.test_private_read_requires_exact_checked_ranges_or_an_honest_overflow` |
| T-13617 | Give the builder relevant library sections and retain mandatory verification. | `test_edit_cards.ScopedCardBriefs.test_builder_guidance_and_scoped_sections_keep_the_required_checks` |
| T-13618 | Keep active markers through eviction when a current roster is available. Count reads separately from injection. | `test_edit_cards.CardClaims test_edit_cards.ImportCards.test_show_and_injection_share_the_task_but_keep_separate_counts` |
| T-13619 | Catch a missed imported library even when another section was offered. A real day still needs an eligibility denominator and returned-section evidence. | `test_context_tax.ContextTax.test_replay_keeps_a_missed_import_even_with_a_language_note_and_an_explicit_read` |

T-11374 still requires caller search, long-output handling, guidance and measured builder-day usage above 300 calls and 80% passing. T-12579's 70% delivery target remains unknown. T-13625 and T-13626 retain their provider-specific proof requirements. No task changes or proof credits came from this diagnostic.

## Review at 17:59 UTC on 5bfe3b8fc2

Of 130 preliminary done claims, four were reserved elsewhere and 126 matched their original digests. Sixteen S tasks lacked sole credit or a proven completed host. Of 110 M tasks, 62 had no match, 12 multiple matches, three an unnamed reference and 33 one post-creation commit naming that ID. Ten were on the first parent and 23 were side commits. Reviewed all 33. Preserve every request until its own checks succeed.

Sixteen native plans with current step checks and dry finishes passed in isolated replicas. They confer no live credit.

* T-13054, T-14296, T-14313, T-14405, T-14547 and T-14252 cover snapshot reuse, label deduplication, folded dependencies, refusal reporting, wait ownership and lane recovery.
* T-11560, T-13313, T-10368 and T-13248 cover failure boundaries, timeouts, code classification and busy wait prevention.
* T-14108 and T-14505 required additional measurement evidence. The first dry checks refused both. See [cost coverage](DIAGNOSIS.md).
* T-7436 adds an explicit regression assertion for existing behavior. T-14419, T-14443 and T-11142 cover machine prompts, restart checks and isolated shadow verification. The T-11142 rehearsal ran three tests and recorded four sandbox launches.

The private inbox3693 and inbox3730 reviews include old failures, integrated results and residual gaps. The other 17 require separate disposition. Examples include dependencies, shared historical credit, incomplete browser evidence and a test that already passed on the parent of a requested fix. Recheck digests, current dependencies, linked checks and reachable commits before every native finish.

## 17:05 UTC · Historical fixes and remaining evidence

* T-14339. The proposed removal of ward_prebuild on session start is already absent. The function appeared on the unmerged T-14292 line at cc67008cfd and was removed by 626fb22b62. Current cli._warm_index has other callers on dispatch, land and install. Eight checks at 3666 include WriterPrebuildCLI and the 95-start replay. Wall-time savings remain unknown.
* T-8056. The behavior tested by test_train.InsertionUnionLib is already in a95143b969 and covered in 3674.
* T-10445 and T-11632. The current reporting and owner controls pass python3 -m pytest -q plugin/tests/test_lanepilot.py -k CacheHitReport in the private test environment. Preserve unresolved reviews on the original line. See [lane dispositions](LANE_REVIEW.md) and [controls](../DECISIONS.md).

## 16:39 UTC · Evidence on the held build and repair branch

The [individual tests and rollback instructions](../DECISIONS.md) cover usage gaps, lease checks, optional dispatch and a partial verification failure. No inbox record has been closed by the parallel checks.

* T-13865. A lease already marked correctly could be rechecked on release. The additional failures involved direct merge refusals without a reason, a pre-pass ID retained in train._land_keep_loop, quoted file names and uncertain Git reads. The controls hold twice across a simulated half hour and launch once after release. Leave old unqualified refusals alone.
* T-12600 and T-14334. At 60 seconds, three real fixture lanes previously took four Git reads and 23.19 ms to refresh. The candidate took zero and 2.73 ms. With 80 simulated linked lanes the query avoided 80 status calls for planned work and 79 with one active lane. The historical cache at 67319deb18 still showed three lanes and 200 usage rows after a sensitivity change. The current report immediately showed zero of both. The historical multi-second cost and the cause of three pilot exceptions remain unconfirmed.
* T-14677 and T-14678. The historical controls at 078df27b96aa include 72 and 50 passing tests. Reversing an inline comment at train.py line 12962 stopped both earlier attempts with 19 regions untried. Keep that evidence separate from the new fixture tests. Both original commands and their negative controls are still required. No text-matching test or waiver was added.
* T-10885 and T-14172. Interrupted sessions and refused cards now have bounded fixture coverage. Other role paths, including the T-6071 builder steer, still need independent evidence.

## Train timing and proof review at 15:51 UTC

T-14610 and T-14632 have a [log reconstruction](DIAGNOSIS.md) and new instrumentation on the repair branch. No causal commit is established for either historical alert. T-13723, T-14286, T-13428 and T-13443 have further checks for specific gaps from earlier reviews. [Decisions](../DECISIONS.md) lists residual risks. A patch or a dry run alone confers no queue credit.

## 15:14 UTC · 22 more intake records with code and regression coverage

Match task IDs against the 8ab23d0a8f inventory. All 22 have matching source digests in the private intake proposals. The proposals have no completion authority. The proposed build through 60e546ef13 passed 735 combined tests in 251.572 seconds (3493) after individual checks. The subsequent fixes and their controls appear below. See [rollback by commit](../DECISIONS.md). The inventory still has 882 visible inbox entries. A proposed fix does not resolve a brief automatically.

| Tasks | Check on the integration branch | Outcome and limits |
|---|---|---|
| T-9250 | test_landlock.RefsUndo | Reject uncertain ancestry, malformed Git output and redirected sibling writes. A same-value alias itself can still be replaced. |
| T-8145 | test_probe_loss, test_finished_lanes_batch, test_ledger_focus | A failed stack needs a fresh pass. 3494 reproduced readiness under an older review in the same second. feb6fb19d8 passed 28 checks. 3496 reproduced a Unicode traceback. 8b8c62615d passed 36 checks including corrupt files, sync and rollback. T-3306's historical writer and older acceptance wording are unresolved. |
| T-14544, T-11257, T-7972, T-10848 | test_fastmerge.UnfinishedJudge, SelectedJudge, ChangedTestsFirst, test_train.CodeStampReexec, ShapeCullKnownRed, test_close_fields_trailer.DraftedCloseLines | Stop on partial results. One failed early module in the wide fixture avoided starting the other 389. Keep the complete selection on viable merges. A recovered stamp still sees later changes. Read errors confer no exemption. |
| T-7024, T-7091 | test_proof_red_on_unfixed.Unit, test_smith_keep_passing.NoTestsFound | Missing selectors and setup failures confer no regression proof. A printed zero count cannot conceal a real pass. |
| T-7770, T-13861 | test_close_affected, test_close_gates.OversizedClose | 78 affected tests passed. Recheck edited tests, all stages of native proof and direct import or literal-path readers on strict deferrals. Three premature finishes now refused. This leaves dynamic readers and the broader historical failure set to audit. |
| T-12324, T-13884, T-3987 | test_recover.DoneUnlandedSweep, test_gates.SettleReportedFindings, test_split.ParentAllPartsClosed | Preserve corrupt records. Two simultaneous closes wrote one settlement. Consult explicitly named children even when archived. None of 3,611 inspected legacy archives identified a parent field. Do not guess old relationships. |
| T-12528 | test_second.SessionWindow and Session | Five proposed filings now read one inventory, down from five. Keep 40 open and 40 closed titles and five filings at most. Confirmation survives a simulated interruption. Lexical ranking can miss paraphrases. |
| T-13555, T-14365 | test_batch.BatchAvailable, test_train.DeadEndTask | Optional partial batches retain revision checks. Replayed 13 historical tips without moving a ref. See [diagnosis](DIAGNOSIS.md) before any synchronization. |
| T-14344, T-13881, T-9254 | test_hooks.PromptOutline, test_map.Map, test_mapmerge, test_fast_equiv.MirrorSource | Three repeated outline parses became one. Two lanes retain independent maps. The driver, doctor and write hook share one line limit. |
| T-14322 | test_sampo_flow | [Measured cost components](BASELINE.md). No change in the price paid is established. |
| T-14406 | test_cargo_disk.GateSweepSnapshot | The gate already inherits its incremental switch from cargo_lane_env. The separate native build uses its own environment. trim_gate and sweep_gate_stale enforce different limits. Keep the size helper and the new lock and link checks. A malicious replacement after the final path check remains possible. |
| T-7528 | test_core.RunCommand, test_run.ChildEnv | 3498 reproduced two leaks when the caller supplied a home without a state override. Isolate direct Sampo suite launches at the verifier boundary. Direct invocations outside verification still require a private home. |

Prior work also covers T-14450 in 9adf8c2c0e, T-14247 in 5386801fbb, and T-14258 and T-14262 in 0bbc4ec3fb. Consult the exact installed CLI in the check evidence. Keep the same-size edit, cache relisting and failed-import controls.

## 14:18 UTC · Review of all 24 copied split contracts

At 6058746e12 all 24 briefs named only inherited checks. A read-only comparison with 90d8d85893 reduced eligible plans in that set from 11 to zero. Three already had lanes. Keep parent regressions and require a distinct child result before starting more work. Check inferred dependencies too. A blank depends_on list is insufficient. No task, review decision or approval changed during this comparison.

| Parent and children | Findings and remaining proof |
|---|---|
| T-3042 → T-13543, T-13544 | Grounding already classifies survivors in moonground.py. No separate grounding work is specified. The scale fixtures at 11e77110d8, da1f741411 and d09ccf1819 exercise a 250-item export. Reconcile 10,000 real novelty-kept IDs, export, use and T-3045–47 before deciding the parent. |
| T-11333 → T-13599, T-13600 | The old timing in GAPS.md was superseded by 229 checks in 199.6 s at c865bf0f37. Reuse must still reject changed shims. The train invalidation regression was restored in test_lane_land.Land by 62257f2f8b. Preserve the complete group and observe an actual land after the release. |
| T-11374 → T-13601, T-13602 | dc73e1b872 and ccad591107 cover scoped, opt-in outline reads and a 24,000-byte cap. Check test_card_substitution and test_callcards.OutlineCap. Caller searches, long output summaries, brief guidance, real savings and over 300 calls above 80% passing in a builder day still need proof. |
| T-10242 → T-13603, T-13604 | b3c508c615 and 7b3335a659 implement the conservative queue forecast in runway.py. Text and JSON matched on the 14:19:28 UTC project snapshot. The long.py, loop.py and watchdog.py assignments are misplaced. ddb9b39ba3 contains separate hold work, adapted at 2b1faf6e87 and bd0c50d7a3. |
| T-10825 → T-13605–07 | 1b8bf0c22d and 723242bf10 address the lazy imports, verdict keys and test doubles. Retain the checks in test_core, test_train, test_release, test_ship and test_bench_hooks. The refused pilot cf4de657ba8d remains separate. |
| T-11993 → T-13608–09 | 723242bf10 includes guard, hook and import changes. Retain T-10507, the combined check including test_exam.LeanKindGateVerb and independent Factory review. |
| T-10417 → T-13613–14 | 6e599414ae and 4365645f67 supply the compact display. 22d3ed3b0b and 2f2983793f implement explicit admission. A stale or blocked root appearing in status grants no launch authority. Preserve live status and creation checks. |
| T-11379 → T-13617–19 | 594468cc44 specifies builder guidance. fb86306fb8 and 372b81332b wire card delivery. 72ff02b074 and 8189a967e0 count scoped offers and reads. T-12579 still needs a day with at least 70% of tasks touching a carded library receiving its section once. Skill descriptions and four synthetic hits cannot establish this. |
| T-11207 → T-13620–23 | The 17 design files match 25b1c9daf6. Phone emulation leaves physical performance unmeasured. The other three splits point to T-12210 integration assets. All 40 committed PNGs are distinct. test_factory_ui reshoots only sign-in and org at two viewport and theme combinations. Require the remaining views to be independently checked. |
| T-10512 → T-13625–26 | 68c082227a includes provider and breaker changes. The hub mounts the providers. Key-backed harness failover still lacks evidence. The half-window backoff is covered by test_breaker.Deadline. b57c7cf033 reversed the separate deadline change described in the historical changelog. test_selfgate.ReplayHalves preserves the half-and-half split. |

Fixture 3419 on e5cdef4bb9 passed 111 tests in 41.7 s. It exercised train invalidation, both forecast formats, edit and Smith card routing, gating, backoff, replay halves, parity and verifier controls. This subset supplied no external deployment, host demonstration or task closure.

Additional matches deserve targeted verification. T-7300's rewrite path shipped with T-3111 at df1e720c4b. Fixture 3404 passed 31 tests in test_works_gallery.Rewrites and test_works_grow.TheLoop. T-8198 and T-8261 were unbatched after dropped hosts. 16b45a4c27 requires an observed green check for first-pass credit. 826ceb382e keeps scope acquisition after a cleanup fault and preserves policy refusals. T-14275's missing-ref suppression and restoration checks are in 2e2d3ca061. Fixture 3418 passed 66 tests across these and T-7594. Its original review_cost_events filter missed the older overflow cases. The new test names exercise that exact filter.

## 14:00 UTC · Seven staged investigations

T-10189, T-7532, T-10155, T-14107, T-8031, T-6050 and T-14249 now have regression tests and branch changes. See [evidence and limitations](DIAGNOSIS.md) and [commit-by-commit reversal](../DECISIONS.md). No record was resolved by editing an inbox proposal. The full task gate remains separate for each one. T-14450 is under independent review in a private copy.

## 13:41 UTC · Repeated requests

The one changed overlapping intake row is T-14675. Keep the fresh brief authoritative. The proposed duplicate links T-13728 to T-14627 and vice versa. A reciprocal pair cannot identify a surviving owner. Both ask for timed scratch cleanup and disk admission. The existing admission rule and the project-scoped hourly action in ed0d5602f9 now cover those behaviors in fixtures. T-14258 and T-14262 describe the same stale class selection. The red and green tests for 0bbc4ec3fb pin the selected class as well as the settings restored after interruption. These pairs remain distinct records pending native verification.

## December 18 UTC · 13:21 comparison

Of 882 inbox briefs, 878 matched the original content digests in Claude's 879 overlapping proposals. One overlapping record changed and T-14685, T-14687 and T-14688 were absent. Matching proposals included 338 unresolved, 253 ready for planning, 130 labeled done, 64 possible folds, 52 possible duplicates, 36 requesting owner input and five labeled obsolete. No label changed live state. A title, a matching digest or a grep alone cannot establish acceptance.

T-13870 illustrates why. The code already checks file type after a nonblocking open. The old FIFO tests put the FIFO there before the scan. The new regression swaps it in between stat and open for a source and its cache and checks refusal and descriptor closure. T-14246 has stronger evidence now that an unrelated refusal cannot satisfy the original 26 bare assertions. Both still need their own queue review. The proposal concerning T-12715 would require preserving the mixed history. Do not rewrite commits to make the earlier subject lines disappear.

## December 18 UTC · Timeout and recovery review

T-14688 is a new capture concerning T-12661. An earlier review had already asked for changes. A later attempt ended in a timeout. The obsolete wait survived the cooldown. The fix in b1f253b09f tests eligibility, spawn and the third-attempt stop. The incident did not authorize another live run or resolve any of the review findings.

T-13140's failing description is tied to foreman/T-6159 at 415eb2ad7c. A later pilot at 7e48eb0bed includes that history and additional changes. The current code already charges the actual byte length of the truncation line and excludes symlink blobs. The original helper and its documentation no longer exist on the integration branch. Treat the opt-in lane behavior separately. T-4109's model comparison still requires a suitable Sampo-only evaluation set.

## December 18 UTC · Lesson alerts reviewed at 07:28

Ten unsolicited captures claimed a recurrence after a lesson was shown. I checked the request, original lesson, detector, filing window and later recipient. All ten were still captured with no owner, steps, criteria, batch or other task waiting on them. The review pinned the ten file digests in the private recovery workspace. Only apply to unchanged records after verification releases the checkout.

| Captured item | Source lesson | Finding |
|---|---|---|
| T-14569, T-14570 | T-10931.1, T-11331.1 | No attributable repeat after delivery |
| T-14571, T-14572 | T-12170.1, T-12170.2 | A single ledger event at row 909579 cannot establish separate failures of both lessons |
| T-14573, T-14611 | T-12890.1, T-12168.1 | No attributable repeat after delivery |
| T-14612, T-14613 | T-12891.1, T-13134.1 | Named exposures without a matching later failure |
| T-14614 | T-12764.1 | fmguard.py detector. The first three cited tasks came from a group of 32 timeout matches |
| T-14686 | T-12896.1 | The detector test_core.LazyPatterns passed three checks. The named recipient was T-14596, not the alleged T-1231 |

For T-14686 compare Sampo failures.jsonl rows 3990 and 4625, ledger.jsonl row 954269 and state/events.jsonl row 1115536. The same generic timeout lacked a file. T-14596's timeout at row 4586 preceded its delivery at 03:52:08 UTC on December 17. Row 4626 concerned state_write_inventory. The available records show no delivery to T-1231. Keep the source lessons. A mistaken alert is eligible for administrative disposition only. A later matching failure in its recipient deserves a new review.

The filing-window reconstruction used the last 50,000 ledger events, 30,000 state events and 1,000 failures at each cutoff. Results for the current rolling window can differ. The ten reproductions now file zero tasks while the named positive control still files one. No real delivery is attributed to this reclassification.

## December 18 UTC · Four confirmed transitions after the proposal audit

T-13679, T-4881, T-10858 and T-11758 moved from captured to active with native plans and file scopes. Their four code changes were integrated locally. Verify the final diffs and closure evidence separately. These four are no longer ordinary ready proposals. 891 matching proposals remain from the 895 in the earlier audit, plus the stale and later capture described below. See [the lane review](LANE_REVIEW.md).

## December 18 UTC · Inbox and manual close review at 04:14:04

The coordinating Claude session prepared a 45-batch manifest for 896 visible items at f9b1c1820b. Each ID initially matched the live inbox and its brief's SHA-256 prefix. The first count of 14 checklists included eight outside the native criteria parser. Six briefs had criteria, two had runnable commands. The three additional captures relative to the 894-item snapshot below had neither at intake. T-14685 arrived after this manifest and is indexed separately.

After my first audit Claude corrected a malformed header and added an evidence validator. I read the filtered proposals in out-valid and checked row shape, one-to-one IDs, base and source hashes independently. 895 proposals passed those metadata checks and 1 were missing, changed or malformed at the snapshot. 1 source hashes differed, including T-14675 after a repeated report at 03:39. The proposed classifications among the matching rows were 130 done, 53 duplicate, 64 fold, 36 needs-user, 5 obsolete, 261 ready, 346 unresolved. **This is proposal coverage.** None of those labels authorizes a transition or supplies a review. The 18 proposals assigned to integration now have fixture and counterexample designs, with five rows still missing evidence. The validated set demoted 36 of the original 896 rows. Among the 261 classed as ready, 146 commands began with grep and four rows lacked an unmet requirement. No proposed command was executed as supplied.

* Git confirms 34eb9f4abf and cd71aa3cb1 are ancestors. For T-12817 I found repeat_class_hold in lanepilot.py at line 3864. For T-12810 I found paragraph_bindings in commitments.py at line 81 and its use in cli.py at line 10942. Each still requires behavioral proof against the whole request.
* The first batch proposed T-10491 through T-10494 as duplicates because related children exist. Those parents have 35 requirements between them. The evidence below includes partial coverage. Keep each parent until every requirement has its own proof. T-4843's initially cited agent identifier cannot establish Git ancestry. Batch 020 originally had a 15-field header above 12-field rows. I flagged both issues for correction.
* Keep the proposals private in the Claude coordination directory. Use the original manifest with the matching output batch and recheck every changed source. The private triage2686.py and triagefinal2690.json contain the independent census and evidence flags. Any new or changed item needs fresh intake before dispatch.

## Scope and results

On build `74b4ce8592`, the current inbox listed 894 captured briefs with 890 distinct titles. These are a subset of open work. A common title cannot establish duplication. The source counts include 652 discoveries, 134 follow-ups, 47 user requests and 21 steering requests. The rest come from smaller sources. Only six visible briefs contain acceptance criteria. Of their 39 criteria, four have commands. The other 888 briefs still need individual decisions on scope and proof.

Two reviewers mapped all 35 manual criteria in the four large requests below. The starting distribution was **8 covered in source, 22 partial and 5 gaps**. I ran all 51 referenced test selections, collapsing three methods into their enclosing classes. The 48 resulting selections passed 467 tests in 172.127 seconds in a read-only source export with networking isolated. Reproduction data lives in the integration checkout under `.fm-scratch/contracts2637/{labels.json,proof}`. The tests also exercise the nearest existing behavior on several gaps. These results do not constitute acceptance of all 35 requirements. No parent task changed state.

| Parent | Children | Done | Dropped | Active | Blocked | Planned |
|---|---|---:|---:|---:|---:|---:|
| T-10491 | T-10542–51 | 1 | 1 | 0 | 0 | 8 |
| T-10492 | T-10529–41 | 7 | 0 | 1 | 1 | 4 |
| T-10493 | T-10562–72 | 3 | 0 | 0 | 0 | 8 |
| T-10494 | T-10552–59 | 1 | 1 | 0 | 1 | 5 |
| All | 42 | 12 | 2 | 1 | 2 | 25 |

## The two other requests

* **T-4109** asks for a shared model across many tasks. On the pinned build, `python3 plugin/tests/run.py test_steward` passed 34 tests and the `-k monitor` selection passed two. This does not prove elimination of all separate calls or model parity. The remaining `sampo exam models --loo` requires an authorized evaluation corpus. Do not open managed repositories or generalize from [the isolated evaluation](LOCAL_EVAL.md).
* **T-13140** reports that a truncation marker containing a long filename can exceed the byte cap. The stored `python3 plugin/tests/run.py test_lanes -k BriefCarriesCode` passed four current tests. The affected implementation belongs to a different line of development. See [the port and the distinct old branch](LANE_REVIEW.md). The three current commands above ran in isolated fixtures with the ordinary scratch admission floor after the initial small sandbox was refused. See `.fm-scratch/contracts2639/{steward,monitor,cap}`.

## Work following the initial review

* **T-10491, criterion 3** now has the [deliverable checker](check-deliverable.md). `cli.cmd_check` calls `deliverable.check` through the dedicated command. `test_deliverable.DeliverableCheck` checks good and bad documents, research notes and saved spreadsheets. Citations establish the presence of a separate local source. A reviewer still assesses whether it supports a claim. Numerical checks compare cached cells with a CSV and accept matching constants.
* **T-10491, criterion 4** has stronger workspace containment in `work.py` with `test_work.NonCodeWorkspace`. The enforcement path in T-10547 remains separate. An earlier attempt exempted a redirected state path and the workspace directory itself. Preserve the existing guard until proper integration tests cover those cases.
* **T-10492, criterion 7** now has a [loopback receiver](connect-inbound.md) and `test_connectors_inbound`. It authenticates the exact timestamp, path and payload, checks replay across restarts and only creates captured work. A receipt and task are separate writes. Inspect both after interruption. The receiver is off by default.

## Evidence at the original revision

The tables preserve the original findings at `74b4ce8592`. Apply the updates above when planning the next batch.

### T-10491 — Non-code work

AC numbers follow the stored checklist order. Source paths start at `plugin/lib/sampo/` and test selectors at `plugin/tests/` unless prefixed by `plugin/` or `docs/`. A selector on a gap identifies the closest related test. These tables describe source coverage only.

| AC | Requirement | Evidence | Source and test selectors | Limits and next step |
| --- | --- | --- | --- | --- |
| 1 | Four tagged kinds, initial criterion, command and type announcement | Covered in source | `core.py WORK_TAGS`, `kinds.py fill`, `cli.py cmd_intake` and `cmd_capture` · `test_kinds.py::KindsRegistry` | Intake prints one line per task. The four-kind test checks JSON and saved criteria. Add a plain-text assertion for the announcement. |
| 2 | Per-kind policy, outward defaults and overrides | Partial | `kinds.py KINDS`, `POLICIES`, `policy`, `lanes.py noncode_brief` · `test_kinds.py::KindsRegistry`, `test_lane_noncode.py::LaneNonCode` | Task and project metadata support ask and auto. Outward briefs always ask. Add notify-after and test override precedence while preserving explicit send approval. |
| 3 | Failing checks for documents, analysis and research | Gap | `cli.py cmd_check`, `office.py check`, `kinds.py verify_for` · `test_office.py::Office`, `test_kinds.py::KindsRegistry` | No `check deliverable` route found. Add passing and failing fixtures for headings, word limits, placeholders, workspace links and citations, recomputed cells and claims with saved notes. |
| 4 | Restricted worker and enforced workspace boundary | Partial | `work.py workspace` and `inside`, `plugin/agents/worker.md`, `hooks.py _pre_tool_use` · `test_work.py::NonCodeWorkspace` | The role has Write and lacks Edit and Bash. Only tests call `work.inside`. Bind the guard to the worker's task and test actual Write decisions for local paths, traversal and escaping links. |
| 5 | Human-approved message draft and guarded delivery | Partial | `lanes.py noncode_brief`, `connectors/outbox.py submit` and `send` · `test_lane_noncode.py::LaneNonCode`, `test_connectors_outbox.py::Outbox` | Pending task approval and the connector outbox are separate. Bind approval to the exact draft and recipient. Test one fake delivery and reject unsigned, changed or direct sends. |
| 6 | Finish requires fresh output evidence and a kind-specific audit | Gap | `cli.py _task_finish_body`, `work.py brief` · `test_round_i.py::RoundI`, `test_work.py::NonCodeWorkspace` | Generic finish checks and a lens in the brief leave no demonstrated kind-specific gate. Bind evidence to output and source digests. Test changed files, missing citations, wrong totals and missing undo steps at finish. |
| 7 | Scheduled jobs and a safe one-run preview | Partial | `orders.py run`, `_seed` and `test_run` · `test_orders_kind.py::KindOrders` | Preview writes a brief and optional draft from the order text. Exercise a worker against fixture input and assert the computed output, proposed send and zero deliveries. |
| 8 | Unattended workspace execution stops for approval | Partial | `lanes.py builder_brief` and `noncode_brief` · `test_lane_noncode.py::LaneNonCode` | The brief returns a launch prompt and pending state. Drive a fake worker through the lane, assert the workspace files and show execution stops before a protected action. |
| 9 | Task and job history with outcome, reason and evidence | Partial | `workhist.py rows`, `_row` and `_waits` · `test_workhist.py::WorkHistory` | One row per task exposes the brief status, waits, order and recent evidence. Test separate attempts with running, failed, succeeded and waiting outcomes, each retaining its own reason and evidence. |
| 10 | Document all kinds, commands and settings with runnable examples | Partial | `docs/beyond-code.md`, `kinds.py KINDS` · `test_beyond_code_docs.py::BeyondCodeDocs` | Tests check table text, tags and leading verbs. Update the policy description, cover lane, order and history commands, and exercise each example in an isolated fixture with fake delivery. |

### T-10492 — Connectors

| AC | Requirement | Evidence | Source and test selectors | Limits and next step |
| --- | --- | --- | --- | --- |
| 1 | Registration, action classes, configuration, secret references and inspection | Covered in source | `connectors/registry.py Action`, `_check` and `add`, `connectors/cmd.py cmd_list` and `cmd_show` · `test_connectors_registry.py::Store`, `test_connectors_registry.py::Verb` | Tests inspect stored references and output and reject sample pasted values. Arbitrary configuration values rely on secret-pattern detection. |
| 2 | Task and role grants, deny precedence and read isolation | Covered in source | `connectors/perms.py set_rule`, `_matches`, `_answer` and `decide` · `test_connectors_perms.py::Rules` | Tests cover task and role separation, competing rules and read grants that exclude act and send. |
| 3 | One gateway enforces permissions, modes, redaction, timeout and one event | Partial | `connectors/gateway.py call` and `_route`, `connectors/outbox.py _deliver`, `connectors/registry.py Connector.call` · `test_connectors_gateway.py::Gateway`, `test_connectors_outbox.py::Outbox` | The outbox calls the connector directly. The gateway's ledger callback is optional. Route delivery through the gateway and assert one redacted event per fake outcome, including denial and timeout. |
| 4 | Chat and mail stay in draft until human send unless auto | Partial | `connectors/outbox.py submit`, `_refuse_in_lane` and `send`, `connectors/gateway.py MODES` and `_signed_yes` · `test_connectors_outbox.py::Outbox`, `test_connectors_gateway.py::Verb` | The outbox checks lane context. Signed approval applies to held gateway calls, whose modes omit draft. Join the paths and test unsigned rejection, approved send once and explicit auto using fakes. |
| 5 | Finish or block notification to a connector | Covered in source | `serve.py _run_with_resources`, `_notify` and `_notify_targets` · `test_connectors_notify.py::NotifyTargetsCase` | The run loop calls the notifier on both outcomes. The fake HTTP test starts at the notifier. Add a transition test for both outcomes with the shell command unset. |
| 6 | Fake-tested HTTP, webhook, MCP and service definitions | Partial | `connectors/http.py Http`, `connectors/mcpclient.py Mcp`, `connectors/cmd.py MODULES` · `test_connectors_http.py::Http`, `test_connectors_mcpclient.py::Stdio`, `test_connectors_notify.py::NotifyTargetsCase` | HTTP POST and stdio MCP have fixtures. Add fake-tested definitions for chat, issues, mail, calendar, docs, storage and CI. Optional module names alone supply no definitions. |
| 7 | Authenticated, replay-safe webhook capture | Gap | `connectors/cmd.py MODULES` and `_load`, `cli.py cmd_capture` · `test_connectors_registry.py::Modules` | The loader skips the absent inbound module. Add a local handler test with a signed fixture, reject bad and stale signatures, and assert one captured task after repeated delivery. |
| 8 | Granted calls from CLI and MCP, dry run and history | Partial | `connectors/gateway.py cmd_call` and `cmd_pending`, `connectors/cmd.py subcommands`, `mcp.py TOOLS` · `test_connectors_gateway.py::Verb`, `test_mcp.py::McpTools` | CLI caller claims require a human check. Pending calls exclude completed history. Add a task-bound MCP tool, a zero-delivery dry run and a redacted history view. Test grant and denial through both interfaces. |

### T-10493 — Layered configuration

Code paths start in `plugin/lib/sampo/` and test selectors in `plugin/tests/`. The numbers follow the stored criteria in order.

| AC | Requirement | Code | Test selectors | Evidence and next step |
| --- | --- | --- | --- | --- |
| 1 | One typed registry with defaults, help and secret references | `knobs/registry.py` `Knob.check_definition`, `Registry.register`, `load_catalog`, `clean` | `test_knobs_registry.py::Register`, `test_knobs_registry.py::Validate`, `test_knobs_registry.py::Catalog` | Partial. The catalogue has seven keys. Add an inventory test for missing feature keys and check each secret reference with synthetic values. |
| 2 | Narrowest of four layers wins, with sources and default | `knobs/layers.py` `set`, `resolve`, `explain` and `knobs/cli.py` `_describe` | `test_knobs_layers.py::Precedence`, `test_knobs_cli.py::Config::test_layers_explain_and_diff` | Covered in source. Resolution checks task, project, organization, machine, then default. |
| 3 | Read and write existing settings in their original stores | `knobs/cat_spend.py` `KNOBS`, `ADAPTERS`, `PROJECT_ADAPTERS` | `test_knobs_cat_spend.py::Catalogue`, `test_knobs_cat_spend.py::Adapters` | Partial. Caps, weekly stop, horizon, autonomy, drive and risk have adapters. Add round trips against temporary native stores for trigger budgets, routes, gates, standing orders and schedules. |
| 4 | List, get, set, unset, explain, diff and reject bad choices at any layer | `knobs/cli.py` `_scope`, `_run`, `_write`, `_allow` and `knobs/registry.py` `clean` | `test_knobs_cli.py::Config`, `test_knobs_layers.py::Refusals::test_bad_choice_names_the_choices` | Partial. Reads resolve a scope. Protected live edits require dedicated commands. Test each verb across four scopes, including shadowed values and refusal messages, preserving protection for live controls. |
| 5 | Local page lists defaults, help, winner and origins and shares the setter | `knobs/page.py` `SHOWN_LAYERS`, `_section`, `edit` | `test_knobs_page.py::Page`, `test_knobs_page.py::RealCatalogue` | Partial. Machine and project values appear. Edits call the layer setters for caps and weekly stop. Add isolated organization and task views and compare them with CLI explanations. |
| 6 | Higher pins refuse loosening and identify the owner and reason | `knobs/pins.py` `pin`, `check`, `_why_text` and `knobs/layers.py` `_change_locked` | `test_knobs_pins.py::Lower`, `test_knobs_pins.py::Fixed`, `test_knobs_pins.py::Consistency` | Covered in source for machine and organization pins on local layer writes. Earlier conflicts remain visible. Factory pin metadata is separate. |
| 7 | Log actor, time, layer and old/new values, undo and preview named presets | `knobs/layers.py` `_log_change`, `knobs/history.py` `undo`, `knobs/presets.py` `apply` | `test_knobs_history.py::Rows`, `test_knobs_history.py::Undo`, `test_knobs_cli.py::Config::test_dry_run_and_scoped_batch_undo` | Partial. Layer changes support preview and batch undo. Dedicated command edits fall outside this history. Test shared recording and guarded reversal on temporary stores, keeping secret references out of history. |
| 8 | Task overrides affect only that run and unset layers preserve behavior | `knobs/consume.py` `task_values`, `budget.py` `_run_caps`, `profile.py` `standing_autonomy` | `test_knobs_consume.py::Consume`, especially `test_knobs_consume.py::Consume::test_the_model_resolution_is_unchanged_by_a_task_layer` | Partial. Task caps and standing autonomy can tighten. Routes stay unchanged and task files use the ID alone. Test duplicate IDs across projects, task-specific model selection and unset fallback with local fixtures. |
| 9 | Factory organization provider and API | `factory/config.py` `StoreOrgProvider`, `install`, `routes` and `factory/serve.py` `MODULES` | `test_factory_config.py::OrgConfigRoutes`, `test_factory_config.py::StoreOrgProvider` | Covered in source. Tests install the store provider and exercise scoped GET and PUT with separate organizations. The local default uses files. |

### T-10494 — Human decisions by stage

| AC | Requirement | Code | Test selectors | Evidence and next step |
| --- | --- | --- | --- | --- |
| 1 | Seven stages, four modes, layered choices, stricter organization floor and gate CLI | `hitl.py` `STAGES`, `MODES`, `_decide`, `_floor`, `set_stage`, `cmd_gate` | `test_hitl_policy.py::Shape`, `test_hitl_policy.py::Layers`, `test_hitl_policy.py::Cli` | Covered in source. Show and explain name the deciding layer. Set supports machine, project and task. |
| 2 | Expiring, redacted ask cards, human-only replies and intact guards | `hitl.py` `stage_hold`, `agent_session`, `_terminal_yes` and `connectors/gateway.py` `_signed_yes` | `test_porcelain.py::AgentGate`, `test_connectors_gateway.py::Verb` | Partial. Terminal checks and signed connector grants are separate. Test a persisted stage/task/tool card with redacted arguments and expiry, the next typed prompt, one-use replies, agent rejection and guard denial under every mode. |
| 3 | Run modes, park asks, advance the queue and enforce timeouts | `hitl.py` `stage_hold`, `ON_TIMEOUT`, `porcelain.py` `cmd_make`, `lanes.py` `cmd_lane` | `test_porcelain.py::Ceremony`, `test_hitl_policy.py::Fields`, `test_hitl_policy.py::Refusals` | Partial. Intake and landing have holds. Timeout fields alone leave expiry unproven. Use a two-task queue and fake clock to test all stages, awaiting-human, next-task selection, safe skips, notify after completion and pause, deny or proceed on expiry. |
| 4 | Deliver asks and replies through registered channels with fallback and token checks | `hitl.py` `channel_status`, `cmd_gate` and `serve.py` `_notify_targets` | `test_hitl_channels.py::ChannelReadiness`, `test_connectors_notify.py::NotifyTargetsCase` | Gap. Tests cover readiness and ordinary notifications. Exercise terminal, command, inbox, page and connector doubles through a shared card interface. Assert logged failure, ordered retry and rejection of mismatched or reused tokens. |
| 5 | Send one threshold digest and pause asks after prolonged absence | `hitl.py` `_notify_decision`, `_digest`, `show_digest` | `test_hitl_digest.py::NotifyDigest` | Partial. A human terminal read drains decision counts at five or any outward decision. Test completion events, single delivery on retry and suspension of new asks past the absence limit with a fake clock. |
| 6 | Allow once, always allow or deny, with up to 20 reusable rules | `connectors/perms.py` `_answer`, `MAX_RULES` and `hitl.py` `_decide` | `test_connectors_perms.py::Rules`, `test_hitl_policy.py::Layers` | Gap. Connector permissions allow 200 rules per connector. Test the three card actions separately, including exact repeat, changed arguments, rule 21, ask precedence and stricter organization policy. |
| 7 | Hold outward drafts or require a human yes before connector dispatch | `connectors/outbox.py` `submit`, `send` and `connectors/gateway.py` `_route`, `answer` | `test_connectors_outbox.py::Outbox`, `test_connectors_gateway.py::Verb` | Partial. Draft and pending-call paths have separate checks. Trace a simulated agent message from the outward stage to a fake connector and assert zero dispatches before human authorization and one after, including retries. |
| 8 | One attributed action log and doctor warnings for expired asks or three consecutive failures | `hitl.py` `set_stage`, `connectors/gateway.py` `_ledger_event`, `doctor.py` `check_notify` | `test_hitl_policy.py::SetStage`, `test_connectors_gateway.py::Gateway`, `test_notify_delivery.py::NotifyDeliveryCase`, `test_connectors_notify.py::NotifyTargetsCase` | Partial. Gate changes, connector events and notification failure warnings have tests. Add a single log fixture covering ask, answer, expiry, automatic pass and draft with decision source. Check stale asks and per-channel failure resets. |
