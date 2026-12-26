# Fix plan

## December 22 at 09:25 UTC · First release decisions

Keep the existing launch and verification pipeline while testing the
scheduling correction. Start with these actions before the longer
plan below.

1. Keep the running diagnostic isolated and retain every failure.
2. Recheck the ordinary green commit case on the combined branch.
3. Verify forced runs and attribution after a new quick merge.
4. Reconcile the 544 assignments and their original requirements.
5. Match each cited test and commit to the exact integration tree.
6. Rerun affected checks and review the production paths.
7. Resolve worker placement misses without sharing verdicts.
8. Run the full release check on one immutable candidate.
9. After clearance, replay one worker task with linked usage.
10. Compare a full unattended day with the 09:25 UTC baseline.

The [diagnosis](DIAGNOSIS.md) explains the measured costs.
Treat a false close or repeated identical failed attempt beyond
the third as a stop condition.

## December 21 at 23:32 UTC · Keep the one-writer plan below

Use the ten actions and time ranges in the release plan with these
updated inputs. The two newest launch groups add three more timeouts
and two live workers. Prioritize the acceptance checks for T-10333,
T-10339 and T-10341 in the [lane review](LANE_REVIEW.md) before extra
module sweeps. Run the complete destination gate. Avoid restarting a
worker to collect evidence that is already on its branch.

After release, run a Sampo-only recovery trial. The operations owner
records elapsed time, outcome and linked usage for every launch.
A fourth identical stop, a false completion or a second owner on a
checkout ends the trial. A 50% reduction in the six timeouts would
still leave three. Require a verified landing before scaling. Compare
the later 24-hour result to 19 verified deliveries, with zero automatic
deliveries among 11 launches, using the inclusive tool series.

## December 21 at 23:00 UTC · Release the verified subset first

Retain the current runner, one integration writer and the independent
destination check. The immediate constraints are proof and time lost to
repeated work. Raising the launch limit would add more unresolved work.

| Priority | Owner and first ten actions | Expected effect and evidence | Failure response |
|---|---|---|---|
| 1 | Integration lead inspects the full log and checks the destination hash. | One exact receipt for 531da43746 plus its four included branches. Target zero unexplained failures. | Split the first failing branch. Keep T-14090 separate. |
| 2 | Release engineer replays review fixes and checks the path policy. | Reproduce 121 focused tests including the prior 13 failing classes. Check every receiving tree. | Reject a mismatched parent and refresh the affected receipts. |
| 3 | Builder lead reproduces each returned card and checks its integrated ranking. | All four cards pass their own tests, the portable suite and negative controls. Keep the 270/800 count visible. | Separate a failing card from the rest. Preserve the original return. |
| 4 | Hook owner exercises a mixed merge and measures retained scope notes. | Exclude all 32 pure imports and retain all five edits in the fixture. Collect one fresh live observation. | Retain all events on uncertain evidence. Revert on a hidden edit. |
| 5 | Operations matches usage to one verified delivery and compares a full day. | One matched recovery, then 24 hours with no false credit or repeated stall. | Pause new admissions on missing evidence or repeated failure. |

Allow 0–2 hours for receipt review and the isolated checks, including
30–90 minutes of engineering time and 5–80 minutes of machine time in
parallel. Allow hours 2–8 for a fresh combined check, a changed recovery
attempt and cost matching. Use hours 8–24 for review and handoff if
verification passes. Start a separate full-day observation after the
restart conditions are met. These are estimates and depend on the native verdict.

During a hold the private branch can run all fixtures and static checks.
The [diagnosis](DIAGNOSIS.md) and [report](../REPORT.md) give the affected
paths, evidence, risks and reversals. Avoid a fresh worker launch to
reproduce a condition that is already covered by a deterministic check.

## December 21 at 22:00 UTC · Priorities after the first six resumes

Use one release writer and retain the running verification. Keep the
five existing merges and the UI correction separate from later review
changes. Cost and elapsed-time estimates below are planning assumptions.

| Order | Owner and two actions | Expected outcome, check and fallback |
|---|---|---|
| 1–2 | Integration lead records the native verdict and reproduces each failure on the exact tested tree. | One complete receipt, zero unexplained reds. Review time 15–60 minutes plus remaining suite time. Keep failures open if the tree differs. |
| 3–4 | Release engineer checks the native dispatch pins and validates each subsequent mailbox on its recorded parent. | Zero source mismatches. Allow 15–45 minutes for review and focused tests. Split on the first failing change. |
| 5–6 | Closure engineer checks ordinary release receipts and same-second reviewed edits on the combined tree. | Reject all 13 invalid receipt fixtures and the changed tree. Keep the valid merged review. Allow 10–30 minutes. Require a fresh pass on any mismatch. |
| 7–8 | Builder lead reconciles the three exit-zero blocks and compares active card work before reopening a lane. | A specific next check for each blocked task, zero duplicate launches. Allow 20–60 minutes. Retain partial work and the approval boundary. |
| 9–10 | Measurement owner checks one linked delivery and then records a complete day after resumption. | One exact verified credit with matched spend, followed by a 24-hour window with no false closes. Return to the hold on lost evidence or a third unchanged failure. |

Use the first two hours for review and the focused replay, hours 2–8 for
the exact combined gate and selected blocked checks, then hours 8–24 for
the supervised delivery if its prerequisites hold. The full day begins
only after that delivery. Do not infer a completion date from class count.
The [baseline](BASELINE.md) shows why more workers alone cannot establish
the target.

## December 21 at 06:45 UTC · Order after replay

Preserve the one release writer. Apply corrections in reviewed groups on top of the exact trees in [the handoff](../HANDOFF.md). Each row names two actions in order. The time ranges are estimates. The rolling counts in [the baseline](BASELINE.md) include supervised work only.

| Order | Action and owner | Gate, cost and failure response |
|---|---|---|
| 1–2 | Integration owner reconciles both release checks, then reviews each failing class on its exact tree. | Require zero unexplained failures or unrun jobs. Allow 0.5–2 hours of review plus machine time. Preserve any failed receipt and isolate the first cause before repeating. |
| 3–4 | Transfer owner validates the 36 follow-ups and replays the review corrections. | Check all intermediate trees and interrupt after the first and last commits. Allow 15–45 minutes. Refuse a changed parent, scope or manifest. |
| 5–6 | Verification owner checks empty automatic proof, then confirms failure and interrupted-retry reporting. | Require zero false credits, 17 proof cases and nine interruption cases. Allow 15–30 minutes. Keep the explicit proof refusal on an empty range. |
| 7–8 | Verification owner checks cache writes, then runs shape and full tests on combined source. | Require all 12,012 values, at least 80% fewer bytes on single edits and a clean verdict. Allow 20–45 minutes of review. A repeat of 15,347 CPU seconds at 3.35 cores takes at least 76 minutes before I/O. Revert a cache regression and reparse. |
| 9–10 | Closure owner checks the OPS route and reconciles returned branches with fresh acceptance. | Allow 1–3 hours. Refuse missing approvals. Nine returned clean lanes need review, 13 need a new return. Count each task once after the independent gate passes. |

During hours 0–2, use spare capacity for focused tests only. During hours 2–8, resolve any release failures and rehearse the combined transfer. During hours 8–24, continue contract and review work while the scheduler stays held. Use the [decision log](../DECISIONS.md) for implementation IDs, causal evidence and undo instructions.

## December 21 at 03:35 UTC · Restore reliable closure before raising concurrency

Keep the current implementation, one integration writer and the existing scheduler hold. A rewrite would still need to establish the same release and acceptance evidence. The latest private run is documented in [the handoff](../HANDOFF.md). The ordering below supersedes the earlier release order. Effort estimates are for one engineer. Elapsed machine time varies with foreground work.

**Update at 05:26 UTC.** T-14740 supersedes the earlier T-14737 close attempt. Its original full-module check could skip a PostgreSQL case. Preserve the replacement criteria and attach the separate database run. The corrected candidate passed 100 preflight and 535 combined tests. Keep the individual task checks below separate from that release evidence. Integration still requires an uncached pass on the exact corrected tree, then verification of the destination. If it fails, retain the first counterexample and separate an environment failure from a changed assertion before rerunning. Keep the proof scheduling and transfer changes on a separate branch until then.

| Order | Owner and action | Expected result, cost and rollback trigger |
|---|---|---|
| 1–2 | Integration owner preserves the corrected check and verifies T-14737's six exact ancestors. Keep the existing test and operational audit requirements. | Remove the obsolete 60-subject lookup. About 15–30 minutes to reconcile scope and evidence. Stop on missing ancestors or an unverifiable operation. |
| 3–4 | Proof owner validates the three changes in series 347 and reviews T-12707 and T-10830 on the actual tip. | Zero credits from a single failing reversal and zero lost focused verdicts on timeout. About 30–60 minutes of review. A successful supplement pays for two trials within one deadline. Revert on any false credit. |
| 5–6 | Integration owner tests the T-14736 controls from 341 and diagnostic changes from 348. Compare the timeout at the same load with controlled repetitions. | Two false CPU verdicts prevented on the recorded sample, 33 fewer Git starts in the three-lane case. Allow 30–90 minutes for review and the next full integration run. Do not raise production thresholds to pass the gate. |
| 7–8 | Performance owner checks resume identity and mechanical settlement in 341. Then review T-12609 and T-12183 in 335 independently. | Keep a 25% minimum reduction in checkpoint selection CPU on the fixed benchmark, zero writes for an unchanged retry and zero lost audit holds. Allow 1–2 hours. Revert a group on mismatched ownership, skipped checks or repeated side effects. |
| 9–10 | Integration owner reconciles the remaining independently tested groups in the handoff with the current tip, then reviews still-open work by original criterion and exact branch lineage. | Require one current return per integrated lane and no duplicate credit. Divide into groups of at most ten commits. Repeat the full run when the candidate changes. A new failure suspends that group and preserves unrelated evidence. |

Reserve the first two hours for the pending proofs and investigation while the combined test runs. At the last observed 16,929 CPU seconds, a 3.35-core cap alone implies at least 84 minutes of machine time for equal work before scheduling and I/O. During hours 2–8 reconcile failed tests and the next reviewed groups. During hours 8–24 keep working through the held inventory and independent proofs. The [next milestones](ROADMAP.md) require an authorized live window. No date for emptying the queue follows from these estimates.

## December 21 · Current release order

Keep the existing orchestrator and one integration writer. A and B landed locally through `01f0924449`. Their three corrections landed through `e90dd8eafe`. Complete the new gate before dependent work. A rewrite would still require all the same independent proofs. The [diagnosis](DIAGNOSIS.md) distinguishes the first timeout from the current test findings.

| Order | Owner and action | Target, cost and recovery |
|---|---|---|
| 1–2 | Keep the original combined verdict. Reproduce all three failed classes separately and compare them with their predecessors. Completed for T-14735. | One full run with the foreground rule respected. Allow up to the configured 3,600 s. Never credit a partial run. |
| 3–4 | The integration owner reviewed the three fixes in `series-325/urgent.bundle`. All three source trees matched the replay. This replaces standalone 0199. | Keep at most 220 unclassified sites, the 3,000-byte role limit and a single real receipt. All 100 requested tests passed. A provisional marker alone cannot block a release. |
| 5–6 | Integration owner runs the complete check on the resulting revision. Only on green, finish T-14730, T-14731, T-12707, T-6673, T-10830 and T-14678 individually with current proofs. | Six opportunities, never six assumed closes. Preserve any refusal and continue independently eligible work. No extra gate for an unchanged eligible tree. |
| 7–8 | Review the seven corrections and the five foreground changes from series-306. Then review its ten worker and batch changes. | Check the new tests, same scheduling decisions on the reference fixtures, one lease per owner, no direct launch or implicit approval. Split a failing group at the first changed result. |
| 9–10 | Review six intake and cost commits from series-314, then reconcile the independent T-13513, T-12332 and T-10416 changes with their original task requirements. | Target eight pending checks for the 61-row case, one owner per attributed cost, zero false default paths in the narrowed fixtures. Repeat the repository inventories on the combined tree. |

During the next two engineering hours keep candidate checks local and bounded while integration runs. Use the following six hours for destination review, independent closes and the next gated group. Reserve hours 8–24 for the remaining eligible merges and verification. These time boxes guide the order of work. Each new source tree has its own machine time and evidence. The supervised canary and the unattended measurement still depend on the [roadmap](ROADMAP.md) conditions.

## December 21 at 00:36 UTC · Current order

The first nine changes are on `66a11714ee`. The full check was still running at observation time. Keep a single integration owner. Start with the [75-change handoff](../HANDOFF.md) and its scratch-index comparison. Test T-14731 on a cold cache with both 30-second limits. Apply the optional packaging diagnostic only to investigate the private npm failure. Preserve the sandbox and get an independent release result on the actual destination.

The first ten actions are to confirm the destination, read its gate results, isolate any failing class, compare the old and new behavior, review the 56 remaining changes, review the six required corrections, review the eleven secondary corrections, include the two cold-routing fixes, compare the ordered tree and run the destination gate. If a stage fails, preserve the evidence and omit the affected unit and its dependents from a fresh candidate. Do not advance an unchanged failure.

After a green result, verify T-14678, T-12707, T-10830 and T-6673 individually. T-5050 still needs positive attribution. Before adding new code to the two high-impact train branches, review what already landed under other commits. See the [current dependency snapshot](LANE_REVIEW.md). Preserve held automation and the operator's existing work.

## December 20 at 23:45 UTC · Order for train and close work

Keep the existing single integration writer. Check the corrected six first. For the next train, start with 77 and 102 and include 107, 108 and the T-6673 detectors in 113 before retrying the four missed proofs. Keep the other independent changes separate if one fails. See `series-260/MANIFEST.md` for the latest additions. `series-243/MANIFEST.md` indexes the branches and checks. Each unit can be omitted before landing or undone by reverting its applied commit. Use the earlier scope and cost limits. Refresh inputs on the actual destination.

| Order and owner | Problem and files | Change, risk and acceptance |
|---|---|---|
| A · Proof reviewer | Deferred and batch proofs lost relevant callers. Generated files lacked a symbol to search. | In `plugin/lib/sampo/cli.py` apply 124 then 125 after 107 and 108. Run `test_hunks` and the four task detectors. Require 2/2 on each control fixture, no second retry, no verdict for a survivor and full gates on the destination. Roll back on missed guards or timeouts. |
| B · Train reviewer | Held tasks could automatically close ahead of runnable tasks. | In `train.py` apply 123 then 126. Require 40/40 runnable entries on the recorded snapshot, zero writes to held tasks, a successful release after replanning and pending commits preserved. Run `test_land_merged` and `test_land_empty_lane`. |
| C · Intake reviewer | Stop missed one check. Zero-check outcomes distorted rates. A warm environment hid a cold launch failure. | Test 119 with `test_hooks.PromiseNamesTask` and reject a second attachment. With 121 require 1/2 checked instead of 1/3 in the parity fixture. With 122 require two stub planner fills on a private runtime and refusal under writable parents. Preserve the runtime guard. |
| D · Test reviewer | T-14732 direct calls in `plugin/tests/test_parallel.py` could replace unittest halfway through a release. | Apply 133 and force a stale runner. Require zero replacements, both cleanup paths and the full combined rerun. Keep production handoff enabled. |
| E · Runtime reviewer | T-12831 retry history could lose the only worker handoff. | Apply 129 in `serve.py`. In `test_serve.ReexecHandoff` retain one valid worker and discard invalid history. Run the entire `test_serve` suite before review. Roll back for any ignored valid history. |
| F · Dispatch reviewer | T-4120 duplicate starts, lost budget and invisible repeated failures. | Apply 127 then 128 in `lanes.py`, followed by 131 in `scripts/sampo_flow.py`. Require one start under contention, zero consumed slots for failed launches, one diagnostic after three matches and continued progress on another task. Repeat `test_steer_audit.IdleTick` and the nine-process replay. Stop on an incorrect refund. |
| G · Reporting reviewer | The census omitted deferred tasks and gave no member count. | Apply 130 in `scripts/sampo_flow.py` before 131. Reconcile to the open index, check all 1,769 original bindings and accept no credit from a draft. Run `test_sampo_flow`, `test_sampo_reconcile` and `test_sampo_fold_audit`. Refuse a malformed record or a changed denominator without explanation. |
| H · UI reviewer | T-13198 titles lost their suffix at every size. | Apply 132 in `picture.py` separately. Require 8/8 samples intact and bounded, 29 passing `test_picture` checks and the [visual checks](../GAPS.md). Leave the design hold in place. |
| 1 · Merge reviewer | T-6673 reached its fifteenth reversal after more than half an hour. The gate missed the lease exception. | Add 113 in `plugin/tests/test_lane_train.py`. In the same linked modules require two extra detections, restored controls green, and a fresh actual close. Review the crash-only outcomes separately. |
| 2 · Test reviewer | T-14732 cold imports can restart unittest during pilot checks. | Add 114 in `plugin/tests/test_lanepilot.py`. Require 85 green with all six restart-path checks. Reject any change that disables production restart. |
| 3 · Proof reviewer | Four filters in T-6673 supplied no preference. | Apply 112 after 110 in `cli.py` and `tests/run.py`. Target at least 20% paired CPU savings. Require identical jobs and detection on all 14 historical pairs. Keep the inert control green. |
| 4 · Test reviewer | Two cold guard classes compile the same tree. | Add 115 in `tests/run.py` and `tests/test_guard.py` with other runner changes. Require one build instead of two, a rebuild on change and no access to caller state. Budget for a one-time full cold gate. |
| 5 · Train reviewer | Duplicate reads inside review, ancestry and automatic screenshot checks. | Measure 116 in `lanes.py`, 117 in `cli.py` and 118 in `cli.py` and `concerns.py`. Aim for 10% fewer Git calls on 21 lanes. Block on any changed disposition, stale result or missing visual proof. Keep all three publication boundaries. |

For 116–118 run `python3 plugin/tests/run.py test_lanes.SecurityLandGate test_lanes.HoldOnChangesAsked test_land_merged.Merged test_close_gates.VisualProofCloses test_surface_run_gate test_train.PipelineLanesTrainFirst`. Include all CLI and live map checks before the full release suite.

## December 20 · Increment after T-14730 and T-14733

Preserve the release order below. Claude owns the live checkout and the full integration gate. Use `series-236/MANIFEST.md` in the private handoff for patches and logs. Each unit can be left out independently of the other unit.

| Priority and owner | Problem and private implementation | Required result and control | Risk and rollback |
|---|---|---|---|
| 1 · Proof reviewer | After 102 apply 108 and 110. Reuse only commit line maps inside one automatic fallback. Resolve single-parent history directly and deduplicate merge walks. Files are `plugin/lib/sampo/cli.py` and `plugin/tests/test_hunks.py`. | Halve eight blame calls in the wider-proof case. Same tip plus fresh task evidence must select the new obligation. A new tip with identical contents must cause eight reads. Identical ordered digests on every historical case. | Cross-task contamination would undermine proof. On the first discrepancy stop the unit and revert 110 then 108 by destination hash. |
| 2 · Merge reviewer | Apply 109 and 111 together. Check matching owners on the admission path in `plugin/lib/sampo/lanes.py`. `bus.py` supplies the unreadable review policy. `plugin/tests/test_lanes.py` exercises both the train and lane. | Two known terminal states must stop blocking. Active, unknown, reopened and resumable owners must continue blocking. A duplicated matching owner needs one brief lookup in that decision. | A premature release could permit a collision. Keep the lease data intact. Revert 111 then 109 on any incorrect admission. |

Check the exact base before application. Run `python3 plugin/tests/run.py test_cli test_live_map_coverage test_hunks` and `python3 plugin/tests/run.py test_lanes.LaneRecovery test_lanes.IntentMergeHint test_leases test_train_stacked_hold test_bus` in an isolated checkout with disposable state. Run the integration suite before publication. A moved tip requires a new result. No change authorizes a task close.

## December 20 at 22:12 UTC · Next ten actions after review

Claude owns the integration checkout and the native release checks. Leave the scheduler held. The changes below are on private Sampo branches. The latest full pass cited by the supervised closes is from 20:39 UTC. It cannot certify these new edits.

| Order | Action and ownership | Acceptance and response to failure |
|---|---|---|
| 1 | Integration owner reconciles the ongoing queue on its current tree. | Record distinct results. For T-6710 and T-12527 inspect the scope evidence in a2c-229 before any retry. |
| 2 | Reviewer checks the six replacement T-14730 commits through `f8e5e9b1d3` from `221cf36a6f`. | Compare actual source after any intervening publication. Drop the superseded six. Require the full CLI and live map pair with every CLI change. |
| 3 | Include the T-14732 test fixtures, 105 and optionally 106 for cold in-process runs. | Preserve the real budget reservation assertion and the real restart suite. Stop on any caller file write. |
| 4 | Integration owner runs the full gate. | Investigate any red class. Preserve refusals and the task record. Keep the review record current after relevant source edits. |
| 5 | Review bounded closes and linked callers, especially 77 and 102. | Recheck T-12707 and T-14678 against the actual linked tests. The six selected detectors for T-14678 must still catch all nine edits. |
| 6 | For T-10830 consider 107 after 102 and use the final figures class named in the [lane review](LANE_REVIEW.md). | Both old figures must turn the checker red. Keep all five original modules. Refuse any surviving change. |
| 7 | Review the timer, scheduling pair and optional 104. | Check time and verdicts on actual closures. The [paired trial](ROADMAP.md) met the controlled threshold. Revert ordering on a mismatch. |
| 8 | Evaluate the inbox, class selection and checked tool changes in groups with unchanged test coverage. | Reject duplicate work, missing callers or inaccurate results. A patch applying cleanly needs separate behavior checks. |
| 9 | Recheck the integrated tree and remaining close receipts. | Reconcile the final heads before credit. Keep T-5050 open while attribution is unresolved. |
| 10 | When the hold ends, run T-14706 under supervision before a full unattended day. | Stop on a false close, third repeated failure or machine pressure. Record verified yield and cost per delivery. |

## December 20 at 21:00 UTC · Next ten actions

Keep Sampo's queue and train. Improve the order in which a reversal searches for a proof. Require full checks on the selected integration tree before accepting any release. Keep the scheduler held.

| Order | Owner and action | Exit or escalation |
|---|---|---|
| 1 | Claude retains sole intake to `foreman/build`. Preserve the native run on `221cf36a6f`. | The full run failed one routing timing test. That class passed a separate repeat. Retain both records. |
| 2 | Verifier retains the T-9589 and T-14719 close logs. | Both now show done. See the [measurements](BASELINE.md) for the proof cost. |
| 3 | Claude records T-14721 and T-14708 at their actual trees, then the T-14720 group. | Treat every refusal separately. Keep the disputed T-5050 attribution open. |
| 4 | Integration owner reviews the six T-14730 changes first. | Reapply only missing commits. If the target changes, recheck the diff and proof inputs. |
| 5 | Review patches 71–77 separately, beginning with bounded closes and stale receipt handling. | Restore the last passing revision on changed outcomes. Preserve historical receipts. |
| 6 | Review T-4600 and T-14728. Add proof timing, then take scheduling with its shape-filter follow-up together. | Green controls, unchanged job sets, failure confirmed twice. Compare per-reversal CPU and wall time in both directions. |
| 7 | Review inbox ordering, cycle handling and the overdue report. | No cross-call disappearance, no independent planning of a live batch member, urgent captures first. |
| 8 | Resolve the T-14431 review against current selection. | Keep standing checks and true coverage in all evidence paths. Reject a speedup based on omitted tests. |
| 9 | Run the complete native suite on the chosen integration tree and inspect omitted and failed classes. | Resolve red classes and repeat. Neither the private tests nor a single green class certify the whole tree. |
| 10 | Operations retains the T-14706 canary until the hold is released. | One supervised builder, review and verify before testing unattended capacity for a full day. |

The release order depends on evidence and shared runner availability. A paired scheduling improvement is a reason to trial that fix. It does not forecast the remaining work or a date for 500 tasks a day.

## December 20 at 20:10 UTC · Updated gate and trial order

The last full check failed one live-map class. Claude corrected the preview defaults in `221cf36a6f` and started a new check. Use this head for steps 1–6 below until superseded. For any entry or parser change run the complete `test_live_map_coverage` and `test_cli` modules together before starting the expensive native run. Preserve an isolated cold-checkout run for in-process worker tests.

For steps 7–8, series-202 now applies to `221cf36a6f`. Port only once, record the combined tree and review optional 67 and 69 separately. Omit 68. For step 10 the preparatory T-14706 scope and step 3 corrections are now present. Keep the trial held. Run T-14700 only in a disposable Sampo checkout until a full suite and recovery trial pass.

## December 20 at 19:46 UTC · Release and close sequence

Keep the existing train. The 50-lane fixture spent a median 4.238 seconds in its gate with a stand-in runner. The last native check spent 1,681.1 seconds on a different workload and failed on a stale review record. Verify source and review identity **before** paying for the full run. The following order supersedes earlier controller assignments.

| Order | Action and exit | Owner |
|---|---|---|
| 1 | Pin the current release to `22c6eaa244` and record the actual suite exit, class coverage and tree. | Claude |
| 2 | On failure isolate the first failed class, repair or obtain fresh review, then repeat the gate. No close on partial coverage. | Claude |
| 3 | On success recompute the T-9589 selection. The previous repair cut 15 pieces to nine. Check all remaining edits. | Verifier |
| 4 | Verify T-14719 next with its cache checks and a working helper. | Verifier |
| 5 | Repeat T-14721 and T-14708 with their linked tests and exact inputs. | Verifier |
| 6 | Resolve each T-14720 member once or log its blocker. Keep the 967 disputed changes in T-5050 uncredited. | Claude |
| 7 | During the freeze check the new proof, parallel fixture, watchdog and lock changes in private. Require both positive and negative controls. | Astra |
| 8 | When the freeze ends port reviewed changes once, check their source identities including the Factory record and verify the actual landing tree. | Claude |
| 9 | Reconcile the [23 new records](LANE_REVIEW.md), refresh all 168 tips and select only reviewed returns whose object IDs still match. | Review owner |
| 10 | After explicit release, use T-14705 to exercise one supervised T-14706 builder. Require both retry outcomes and independent verification. | Operations |

A change of tree expires the old release result. A third identical failure stops that attempt for investigation. For current measurements see [the baseline](BASELINE.md) and [report](../REPORT.md).

## December 19 UTC · Integrate the measured repairs

Use the existing train, proof reader and model routes. The immediate constraint is verified output. A port to another language would leave the two different slot directories and the missing proof handoff intact. Keep the current read-only inventory while the integration owner holds the shared checkout.

| Order | Owner and action | Target, risk and exit |
|---|---|---|
| 1 | Integration owner records the current verification on 3421f91db2 | Keep its real exit code and scope. No retroactive train membership. |
| 2 | Runner owner ports 01 to run.py and doctor.py | One holder per slot in the two-process test. Drain older processes before switching. |
| 3 | Train owner ports 02 to lanes.py | Two original deliveries, zero accepted altered receipts. An unmatched module still runs. |
| 4 | Integration owner takes 05 and 06 together, each in its own commit | At most seven Git calls in the 24-path case. Retain the warning and fall back on ambiguous output. |
| 5 | Gate owner takes 04 and 07 | Exercise a 900-second limit on a simulated clock and seven failure-boundary cases. Watch long explicitly sized jobs. |
| 6 | CLI owner takes 08 and 09 | One bounded hint. Detect self-merge checks without rejecting a prerequisite. |
| 7 | Review owner inspects the coverage changes 03 and 10–13 | Require safe recovery, refusal on a missing class, cycle retention, independent builder dispatch and still-layer UI tests. Verify each against its brief. |
| 8 | Integration owner checks the complete tree | Repeat linked tests on changes, then one native uncached suite and the required diagnostics. Separate skipped tests from verified modules. On red, isolate the first bad commit. |
| 9 | Verifier reselects T-10858, T-11758 and T-9983 | Measure actual duplicate CPU time and retain individual check results. No reuse of stale inputs. See [environment check](../GAPS.md). |
| 10 | Lead admits the supervised workload only after the hold is released | One hour with no false close or unbounded repeat before the 24-hour trial. Measure cost and actual delivery rate at each stage. |

See [source commits, test records and counts](../REPORT.md), [individual reversals](../DECISIONS.md) and [remaining milestones](ROADMAP.md). Patches are independently reviewable in the private checkout. The estimates below were made against earlier revisions.

## December 19 UTC · Decision and next ten actions

Keep the existing planner, merge train and native proof path. The first release passed on 90b8b08ba7. The integration owner published the queue and installer repairs locally through d57ab36a66. The decision for workers depends on the [integrated result](../REPORT.md), the exact task evidence and a successful isolated return. Continue local verification while dispatch is paused. Do not use a machine-wide restart to clear an isolated worker failure.

| Order | Owner and action | Exit condition or response |
|---|---|---|
| 1 | Integration owner checks the exact release receipt | Require unchanged tree, uncached complete execution, controller success and six diagnostics. On failure preserve the first failing case and test the affected callers. |
| 2 | Verifier recomputes T-10858 and T-11758 checks | New selection and brief fingerprints agree. Leave either task open on mismatch. |
| 3 | Verifier repeats one individual close through Sampo | Require positive test coverage, unchanged external manifest, correct audit and a strong done result. Stop on refusal. |
| 4 | Verifier inspects T-4881 and T-13054 | Reconcile historical meaning flags and any linked checks against the actual criteria. Preserve the earlier ledger. |
| 5 | Reviewer revisits T-8289 and T-5083 | Check every requested change on the landed code. Preserve original dirty or interrupted checkouts. |
| 6 | Delivery lead checks T-9633 and T-8045 | Record real task evidence, including the paired proof for T-8045. Split the batch on a failed prerequisite. |
| 7 | Delivery lead supplies T-5121's missing measurement and two connections | Require working callers, measured cost and a passing preview before attempting a real finish. |
| 8 | Intake owner prepares ten independent Sampo tasks from the inbox | Each has a named owner, a testable goal and an executable criterion. Preserve all overlapping entries. |
| 9 | Model evaluator runs a new isolated task | Require a genuine scoped return, independently passing checks and clean teardown. A failed candidate keeps that route closed. |
| 10 | Operations admits one supervised Sampo worker after all prerequisites | Require measurable verified delivery and no unsafe outcome. Stop immediately on pressure, false completion, repeated failure or an unexpected write. |

Allow 0–2 hours for receipt review and the first task under stable load, 2–8 hours for the scoped reviews and first ten contracts, then 8–24 hours for an isolated comparison and supervised hour if ready. Actual completion depends on the measured checks. A release alone has taken about 66 minutes. The [roadmap](ROADMAP.md) keeps the unattended day separate. See [the current diagnosis](DIAGNOSIS.md) and the earlier work cards below for file paths, acceptance, assumptions and rollback.

## December 19 UTC · Sequence after the startup repairs

1. Pin primary at 292bf68d3b through release 4741 and its six diagnostics. Check the controller, the original uncached record, all module names and the task state. A resource stop supplies no verdict. Keep competing jobs away from the diagnostics.
2. Integrate the same primary into the private queue candidate after the review corrections. Test the exact staged tree. Build the native helper from this checkout. Recheck the configured terms list and every changed test. Preserve the older clean candidates.
3. Apply the existing trial and publication requirements below to these new pins. Only an individual task with current evidence can close. Repeat the full release and diagnostics after the local fast-forward. Keep routing and concurrency unchanged until the supervised trial supports a decision.

## December 19 UTC · Current release sequence after check 4699

Keep one local publisher. The queue candidate b447839975 passed 4699. The separate candidate based on it contains the six [follow-up corrections](../DECISIONS.md). Use the following sequence in place of the older run numbers below.

1. Keep primary pinned at f527c06d7e until 4681 and all six trailing checks return. Confirm the exact tree, probe owner, native task state and test-module coverage. A fresh red failure calls for a focused reproducer and a new candidate. Pressure stops earn no verdict.
2. Require the independent combined check on the exact intended queue revision. Use b447839975 as the fallback for unrelated work if follow-up tests fail. Preserve the affected holds. Verify both checkouts, the merged ancestry, native helper, screenshots and all new paths before integration.
3. On a clean released primary with free resources, run the isolated local model fixture with the unchanged independent judge. Keep the Sampo user model setting and worker holds. Inspect the named task proofs and attempt only individually eligible finishes through native checks. Refused routes, failed checks and missing evidence stay visible.
4. Fast-forward locally under both locks once the prerequisites hold. Run an uncached release with all six diagnostics on the resulting tree. Refresh the private inventory against changed refs and obligations. Resolve linked checks and retained lanes individually. Measure the supervised worker before deciding on an unattended day.

## December 19 UTC · After the 4441 and 4580 results

Run 4601 on f546b95ff1, then reconcile its pending record and all six trailing checks. The private candidate at 1741e59beb includes the same startup fix plus the four changes tested at 4584–4592. Run 4604 as its combined check, including the documentation update. Preserve the two separate screenshot results on unchanged sources. Run one isolated canary on the released pin only after green. Do not start the general service or use an unscoped sweep. [The latest review](LANE_REVIEW.md) covers T-13455. These steps supersede the older numeric check order below.

## December 19 UTC · Current check order

Release 4441 stays on 18ffd0da58. Combined check 4528 supersedes the unstarted 4490 with the same test groups plus all follow-up methods and related checks. Keep one publisher. Use the exact tested batch tree only after the existing release, receipt reconciliation and isolated trial. Verify the integrated revision again. The [decision log](../DECISIONS.md) records the split point and rollback.

## December 19 UTC · Two independent checks

Keep the primary checkout pinned at 18ffd0da58 for release 4441. On a free desktop, start the native check and then the combined check 4490 against the frozen repair branch. Verify all six release diagnostics and the linked obligations at their exact revisions. If either check fails, save the failing inputs, repair only the affected branch and repeat with a changed candidate. Recheck any affected evidence after integration. Run the isolated local trial on the released primary first. Never credit a test of the private branch to an unmerged task.

## December 18 UTC · After the 4003 interruption

Run the actual self-docs check in both the isolated combined test and native preflight. Include the changed methods, prior cross-file failures, restore and undo tests, refused planner and resumed worker cases, stale review controls and the orchestrator modules using fake engines. Publish the exact green tree under both locks. Require a full release with all diagnostics before collecting task credit. Then test the pinned Sampo-only trial, stopping at its first pressure, routing or evidence violation.

## December 18 UTC · Additional checks before the next protected release

Extend step 2 below after preflight 3984. Run every changed test plus test_left_out.LeftOut, test_docs.PluginFiles and test_prompt_site_inventory.PromptSiteInventory, including after regenerating embedded evaluations. Also run the merged and empty lane suites, the retry and rejected-tail cases, CSV proof, and the release guard. Require zero unreadable checkouts admitted, zero retry writer calls and equal valid CSV results. Review the [measured controls](BASELINE.md). Keep all three prior red signatures as evidence. A new failure blocks publication until its cause is isolated.

## December 18 UTC · Restart sequence after the freeze

1. Keep the project and model holds in place. During a foreground reservation run only small isolated checks at low priority under a 1.5 GiB ceiling and 60% of a core. The two independent reviewers finished their existing assignments. Preserve the unsuccessful release's evidence.
2. Check every changed test and the cross-component controls. Recheck the candidate tree and both clean checkouts under train and publication locks. Fast-forward locally only if green. Reconcile any pending obligations immediately before claiming a new run.
3. For the release run `python3 -B scripts/sampo_release_guard.py -- python3 -B "$AUDIT/check.py"` in the main checkout. The private probe must pin the new SHA, boot, hold owner, task set, required commands and native batch. Recreate this snapshot if any input changed. No command override, cache credit, skip or old runner. Capture stdout and stderr separately in the private audit directory. Use the live foreground rules. The guard verifies a 7 GiB high threshold, 9 GiB maximum, six CPU equivalents and group cleanup. It requires 24 GiB available at admission, stops immediately below 9 GiB or on an app reservation, and stops after two samples below 12 GiB or above 3% memory full avg10.
4. A guard exit of 75 has no verdict. Inspect the actual runner and native claim and reconcile any dead owner as interrupted. Escalate after three interruptions with identical inputs. Never retry in a tight loop. After a real pass reconcile every diagnostic, original obligation and receipt separately.
5. Run one bounded Sampo-only trial, then an hour of supervised work and one measured unattended day if and only if all safety, model, desktop and scope checks remain green. Do not reactivate pre-reboot sessions or run a general multi-project queue. Track verified unique deliveries and spend per verified result.

## December 18 UTC · After the first green release

1. Pin 99bb2d70ce for native acceptance and linked evidence. Review every missing direct test before another close. Require actual evidence of the changed behavior. Stop after three identical refusals. The [latest diagnosis](DIAGNOSIS.md) identifies the first repeat and the independent mutation failure.
2. Screen scope, cost and proof corrections on the repair branch alongside all selected ports. Resolve each failure and repeat the combined screen before advancing the integration branch under both publication locks. Only a strong native finish tied to an exact first-parent merge can register its missing check. Require the new strict receipt plus all diagnostics before settling any task.
3. Verify the scoped controller with a safe route. Keep scheduler holds in place through any escape, notification, unknown cost, unbounded background activity or failed release. Use the [milestone sequence](ROADMAP.md). Do independent checks in private copies. The numbered work cards below remain the implementation detail.

## December 18 UTC · 17:39 release order

1. Keep 5bfe3b8fc2 fixed through 3692. This run started at 17:22:57. The 45 original checks and 19 linked items must be reconciled separately. Preserve the single writer and hold the old processes.
2. On failure correct only the new release defects on a branch from the checked version. On success reconcile all six diagnostics and every receipt. Verify the original tasks at this exact revision first. Complete any finish that writes a new changelog commit last. Never apply a triage label as a verdict.
3. Require combined tests on the waiting repair branch, a clean integration and a fresh release at its own revision. The [comparison repairs and trial](../DECISIONS.md) do not change the go-live conditions. Use actual task criteria, route isolation and the session limits in the [roadmap](ROADMAP.md).

## December 18 UTC · Release 3618

1. Hold foreman/build at 9021e782ae for the full suite and diagnostics. The [previous failures](DIAGNOSIS.md) passed their combined screen before this advance. Keep the three suspended processes stopped. Keep one publication owner.
2. Check each of the 45 pending records and the separate 19 linked obligations against native evidence. On failure investigate the earliest distinct failing case and keep the incomplete work open. Do not retry an unchanged release.
3. With complete proof, run the [prepared finishes](LANE_REVIEW.md) and the earlier T-8000, T-8045 and T-9633 sequence on that revision first. Keep confirmed hand merges waiting for their own receipts. Reconcile the inventory before the next batch.
4. Integrate the [parallel corrections](../DECISIONS.md) only after testing them together. Require a new release on the exact result before considering fresh builders. Retain the workload, route and pressure checks in the [roadmap](ROADMAP.md).

## December 18 UTC · Current release and integration order

1. Leave foreman/build fixed at 9af83dff1e until release 3537 finishes. The 58 earlier commits reached that branch after 1,098 checks. Keep the old scheduler and keeper paused. The repair branch may run isolated checks.
2. On failure preserve the 45 obligations. Reproduce the first distinct failure on the same inputs, test a correction, then run the combined checks before advancing once. Never repeat an unchanged failure. On success audit the batch receipt and each linked obligation before moving the build.
3. Prioritize native verification at that exact revision. Start with T-8000, T-8045 and T-9633. Check the other twelve selected candidates individually and T-9039 separately. A dry refusal or changed input blocks only that item. Update the private inventory after transitions.
4. Require the current repair branch to pass its own integration checks and release. Next use a fresh scoped canary, a supervised hour and then the unattended day per [roadmap](ROADMAP.md). Keep bulk automatic publication disabled. The latest [paired test](BASELINE.md) gives no reason to increase worker count on small steps.

## December 18 UTC · After the early screen on 11a894e15e

1. Keep release 3446 pinned at 8ab23d0a8f. Require the cold run, all six diagnostics and the exact batch receipt. While it runs, test the 36-commit sibling batch independently and leave the live worktrees alone.
2. With a passing release, audit each record and the linked checks, then run the native closure sequence below while the evidence still matches HEAD. On failure retain pending obligations and isolate the first failing class or command. Apply a tested correction before another cold run.
3. Integrate the sibling batch only against the expected parent under the train and publication locks. Refresh the inventory and verify the resulting tree. Reuse no stale proof. [The inbox review](INBOX_REVIEW.md) lists work left after each repair.
4. Validate two fresh workers with the scope and route held fixed before considering sustained operation. Follow [the roadmap](ROADMAP.md) for resource limits and stop conditions.

## December 18 UTC · After release 3375

1. Verify the candidate through 8954c76e28 with both formerly failing classes, fresh proof controls, nested denial and budget cases, launch and file inventories, environment classification, reporting and documentation. Keep the project paused. The two failures now have deterministic controls. This step costs minutes and a missed defect can consume 43 minutes of cold testing.
2. Confirm the clean build is still 6058746e12 and the repair tree matches the tested index under the train and publication locks. Advance by fast-forward and reconcile all refs, checkouts, task digests, inbox entries and proof obligations. Start one cold release and its six diagnostics. Preserve all obligations on failure. Investigate the first new cause before starting another run.
3. On green check all 45 individual receipts and 19 linked obligations separately. Rehearse each native finish. Begin with T-8000, T-8045 and T-9633, then use the 12 reviewed candidates in the previous plan and inspect T-9039 separately. Reject changed inputs, weak proof, unrecorded reviews and duplicate transitions. No worker has restart or publication authority.
4. Validate fresh worker admission and controller ownership. The old eight-worker helper also remains paused. Verify the actual route and an isolated two-worker run before supervised operation. Use the thresholds in the roadmap and stop for a false close, an uncontrolled retry, sustained pressure, scope escape or unexpected charge.

## December 18 UTC · After run 3307

1. Check the combined candidate through 939844b57c with the release selector, launch scanners, prompt inventory, dispatch, dead code, environment, Git and documentation checks. The four earlier failures cleared on f8d625f45d. The four new failures passed on the repair branch.
2. Compare both clean heads and the tested tree under the train and publication locks. Fast-forward only on a match. Reconcile the private inventory. Run one strict release with the six follow-up checks. Keep the project pause. A red result keeps all unsettled obligations open. Record the first failure and change its input before another attempt.
3. On green separate the 45 records and 19 linked checks. Start exact proofs for T-8000, T-8045 and T-9633. Revalidate T-12782, T-14268, T-14433, T-9589, T-10812, T-4881, T-11758, T-14601, T-14592, T-14277, T-14484 and T-11548 individually. Inspect T-9039's environment separately. Dry-run every close, preserve all open conditions and stop each changed task for fresh review.
4. Inspect actual worker route, hold owner, resources and side effects. Use a fresh two-worker Sampo-only canary only if safe and green. Never resume the old scheduler. No managed repositories, external messages or paid calls.

## December 18 UTC · After run 3244

1. The first three source-wide failures now run ahead of the full suite. Keep them in the batch preflight. Test the timed CLI on fresh input, confirm identical output and rerun the late failures together. Check the prompt and file inventories too.
2. Advance only the tested tree under both publication locks. Reconcile every task, branch, checkout and post-merge record against the new head. Run one full release with six ordered diagnostics. A failing class or diagnostic keeps all pending records open. Keep the agent-owned pause through verification.
3. On green reconcile 45 individual records and 19 linked obligations separately. Start with T-8000, T-8045 and T-9633, then screen current acceptance for T-4881 and T-11758. T-14592 and T-14601 need the updated reflog check. Stop on changed evidence. Keep T-14580's different parent and T-14459's unresolved changes visible.

## December 18 UTC · 11:51 execution order

1. Keep automatic work paused. The detached hook screen passed after refreshing the disposable index. Run integration checks, check the build head and acquire the train and publication locks before advancing. Verify the private inventory against the resulting head.
2. Run one fresh uncached suite and the six ordered diagnostics under a single claim. On failure keep all debt outstanding, isolate the first red input and stop at three identical failures. A raw runner report cannot replace the complete proof.
3. On success reconcile exact receipts, recheck T-8000, T-8045 and T-9633 first and expand only on verified acceptance. Keep the T-14555 review separate. Continue disjoint Sampo work in isolated copies. Reassess the hold before a controlled canary.

## December 18 UTC · 10:44 execution order

1. The run on 168a7ee1d4 failed seven classes. The isolated repair and combined 72-test replay are complete. Check the candidate, lock publication and advance only to its tested tree. Refresh the exact-object inventory.
2. Run one cold verification across the 45 pending merges including all six required extras. Keep the 19 linked obligations visible. Preserve original inputs and isolate any new failures before retrying. During the run use independent clones for other branch work.
3. Check the dry candidates below against the actual record and revision, beginning with T-8000 and the two inbox tasks T-8045 and T-9633. Recheck T-10812 and T-14389 against all original requirements. Keep one task writer. Continue to the [next milestones](ROADMAP.md) only after release.

## December 18 UTC · 09:38 execution order

1. Preserve the one release result on d2b7deb889. A red class keeps the 45 pending and 19 linked obligations outstanding. Reproduce and correct it before running again.
2. On success confirm the native receipts, run T-8000, T-8045, T-9633, T-12782, T-14268 and T-9589 against unchanged inputs and keep any unmet requirement open. T-10812 has new [blocking evidence](DIAGNOSIS.md).
3. Integrate the independent repairs only after their own checks. Refresh the inventory and distinguish closed tasks from check coverage. Recheck the earlier dependency repairs before choosing a train. Preserve the local inference hold and the supervised restart conditions below.

## December 18 UTC · Delivered pilot and next three milestones

The interruption controls and four supervised repairs shipped to the local build. A fresh-contract check is available in scripts/sampo_lanes.py. T-10827 passed native close. Continue the earlier manual candidate list with T-10812, checking its original step evidence and review obligations first. No automatic closure from a green module.

1. Preserve the 07:52 UTC T-14235 prerequisite repair, finish the merged-backlog audit and prove one live train on independently reviewed, eligible Sampo lanes. Inspect the 20 slowest groups in the existing cold receipt first. Require zero lost lanes and zero double credits.
2. Produce a complete, revision-bound release receipt with the original replay inputs, the full suite and all six additional commands. Keep targeted checks for screening. No reduction in required proof based on elapsed time.
3. Prove local-only routing, a fixed set of tasks and isolation from publishing in a two-worker trial. Measure verified output, usage and resource pressure with a supervised hour and then a full uninterrupted day. Stop on any false close, repeated uncontrolled failure or sustained pressure. Compare small and strong models on the same blind tasks before changing the default route.

## December 18 UTC · Joint execution order after the cold suite

**Decision.** Keep one publisher and the current scheduler hold. All three interruption controls passed on disposable repositories. A production launch must first demonstrate scope, routing, bounded cost and publication isolation. Adding more workers while 61 manual closures depend on the same folded item will not settle it.

1. Revalidate the private inventory against the checkout and effective waits before starting any worker.
2. Review the five remaining metadata candidates in [the lane review](LANE_REVIEW.md), starting with T-10812. T-10827 closed after the first screen. Run the original commands, audit the actual diff and use native close only when all evidence agrees.
3. Reconcile the nested returns for T-13451 and T-13454 with the batch receipt. Keep the 210-test diagnostic separate from their individual requirements.
4. Split the T-8289 gate from the T-13455 outcome audit. Retain the original inputs and verify both tasks that feed back into the audit. Recompute effective waits before moving any lane.
5. Review the 18 integration-sensitive ready proposals. Replace presence checks with positive and negative behavior tests before admitting them.
6. Recover independent ownership and review for the 21 current returns. Run the train interruption tests before any publication.
7. Prove a two-builder run restricted to vetted Sampo inputs. Fail a test when a builder can publish, when the target project changes or when a paid route is selected.
8. Collect the missing authorized replay inputs. Validate a pinned combined tree under all six commands and the cold suite. Reject a changed scope or missing comparison.
9. Compare small and strong models on the same private blind inputs with matched scoring and full usage coverage.
10. Only after the preceding controls, supervise one hour and measure a full unattended day. Restore the hold on false completion, uncontrolled recurrence or sustained resource pressure. Use fresh processes on the tested revision.

Build a persistent, Sampo-only stop into the supervised runner before the unattended trial. A false close, scope escape, unauthorized publication, third identical failure or sustained resource pressure must stop new dispatch. Preserve evidence, reason and task owner across restart. Pair one failing fixture per condition with a healthy control. Recheck the condition before clearing a hold. Never clear a hold just because the process restarted.

The earlier implementation cards below retain the estimates and reversal steps. The measured gate now takes 3,099 seconds. At that duration at least 18 independent verified results per gate are needed to average 500 a day, even at continuous utilization. One fixture train or one historic cohort cannot establish that rate.

## December 18 UTC · Adjustments after the inbox and wiring checks

Update the ten actions below in place of another blind batch. The review of the six close results is complete. T-14673 passed all nine hunk checks. Five tasks still need proof. Test T-14680 using both RemoteInstall and ReadBack before another finish attempt. Inspect the shared edits on T-14677–79 and the docstring on T-14681 for attribution. No close should depend on testing literal source comments. The graph work in action 8 shipped in 23ab7dec86 with identical output on four full scans. Repeat only on changed inputs. Include CodeTreeDocs and the synthetic release doctor on every new module.

The [inbox review](INBOX_REVIEW.md) assigns the missing evidence across four broad requests. First finish T-10547's worker containment without granting generic writes to state. Test all write paths, links and the workspace directory itself, then test the held draft and one approved fake delivery. Keep the protected guard under independent review. The [lane review](LANE_REVIEW.md) separates two ports from the old task tips and a third historical patch. See [the handoff](../HANDOFF.md) for the integration order, status of the cold run and remaining proof debt.

## December 18 UTC · Current decision and first actions

Keep the current orchestrator and one integration writer. Three independent repair branches landed. Additional writers would compete for test slots and the same brief records. The six latest fixes passed 501 overlapping checks and the original controls. Check their native completion results in [the handoff](../HANDOFF.md) before funding repeat runs. The next ten actions update the sequence below. Times are estimates, with no production restarts.

1. Check HEAD, the scheduler hold, the live verifier and the private inventory. Stop publication on a changed tip.
2. Inspect the six saved close results. Preserve failed witnesses and reject claims based only on preflight.
3. Reconcile linked checks with the latest native receipt. Run a new suite only for a candidate with current evidence.
4. Recover an approved overlapping Sampo replay sample for the separate 43 records. Keep them open if none exists.
5. Recheck the 21 returned tips against current ownership and start trees. Route missing or stale returns to their owners.
6. Prove one isolated train with two independent survivors and a conflicting change. Preserve the original branches.
7. Verify crash recovery before and after publication. A repeated delivery invalidates the run.
8. Profile repeated call graph scans against changed files and invalid module names. Require identical output and fresh reads after edits.
9. Resolve cycles on real scheduling units before assigning work. Check archived dependencies and fill missing acceptance criteria from the original requests.
10. Use the held-out model trial and hour-long pilot below only when permitted. Continue to the unattended day if all safety thresholds hold.

For the first two hours use one verifier and the saved probes. The resource budgets, ownership, rollback and 2–8 and 8–24 hour schedules below still apply. The last fresh suite used 31 minutes. Its result cannot be transferred to the latest changes.

## December 17 UTC · Critical path after 23:46 UTC

Keep one integration writer. The full run at 9eefbcbfb6 passed and settled all four eligible obligations. Replace the repeat run in action 2 below with focused checks of changes since that receipt. Recheck the current inventory before dispatch. With the scheduler held, run three disjoint reviews of finish and land rules (T-14677–79), Factory reporting (T-14680–82) and turn losses (T-14673). Test each fix on its own branch, check the combined tree and retain original proof gaps. Preserve the exact six commands for the separate 43 pending records. Recover overlapping replay evidence before spending another 31 minutes on those records. The ten actions and work cards below give the remaining order, owners and stop conditions.

## December 17 UTC · Recovery sequence after the 18:36 census

**Keep the Python orchestrator and repair the path from a request to a verified result.** All 21 tasks with a current return still need review. All 201 unmerged task refs have at least one unresolved condition. A faster language cannot supply that evidence. Keep the train, single integration writer, task ledger and native verification. Consider replacing a single measured hot path after two equivalent workload replays show it still consumes at least 20% of end-to-end time. Budget 1–2 days for a prototype then require compatible replay and a measurable win. A full rewrite would need state migration, replay parity and every gate rebuilt. Its cost and completion date are unknown.

Read [the planning prompt](RECOVERY_PROMPT.md) after context compaction. The private inventory at 18:36:34 UTC contains 5,240 distinct objects on f4b18e0e8d. See REPORT.md for the snapshot identifier and status. It records proposed owners, dispositions and evidence references. Treat a changed head as new work for review.

### First ten actions

| Order | Owner and input | Action and release condition |
|---|---|---|
| 1 | Lead, integration checkout | Confirm branch, tree, paused PID identity and active verifier. Pin one clean tree per probe. The run on f4b18e0e8d ended at 18:26:31 UTC. |
| 2 | Verifier, 21 frozen obligations | Both failing classes reproduced and passed in repeat2354. Freeze the currently eligible keys again. Run the complete uncached launcher and UI on the same revision. Credit only exact matches. Retain all failures. |
| 3 | Recovery, returned work | Start with T-10604, T-11010 and T-11016. Compare the recorded return with the ref, current base, requirements and uncommitted work. Produce fresh reviews or precise blockers. No inherited review on a later edit. |
| 4 | Planner, six active or verifying briefs lacking a check | Inspect the actual acceptance text and ownership. Define observable checks for missing contracts before redispatch. Count approved manual criteria separately. |
| 5 | Planner, duplicate acceptance criteria | Inspect T-12053, T-12596 and T-12164 first. Together they have 519 repeated entries. Coalesce exact equivalent work for display and execution, retain individual criterion numbers and evidence. Reject any different command or precondition. |
| 6 | Verifier, T-14564 | Reconstruct the two named repairs on an isolated current tree. Compare every changed hunk with the surrounding history. Require a green control and a genuine failure on reversal for each behavioral change. Leave unattributable edits open. |
| 7 | Scheduling engineer, T-11425 and T-6083 | Review the unchanged-refusal and orphan-writer fixes together. Require a usable retry slot and zero late writes. Preserve a live resolver claim when cleanup times out. |
| 8 | Evaluation engineer, T-5655 and T-6817 | Verify model attribution, held-out isolation, redaction, generated assertions and comparison by model. Never train on an evaluation miss. |
| 9 | Integrator, tested candidate commits | Check disjoint diffs, rerun the union of regressions, verify no tracked secrets, then fast-forward under publication locks. Recompute receipts on the new tree. Split any failing train in half on private refs and retest each side on the same base. |
| 10 | Lead, operational release | Only after the hold ends and all restart prerequisites pass, run an isolated Sampo canary, then a supervised hour, then a full unattended day. Stop at the first false completion, uncontrolled retry or pressure breach. |

### What can proceed during the hold

The lead alone may publish. Preserve the pinned tree, verify the held process identities and take the publication locks only for integration. No task or review transitions during planning. Keep the next cold run separate from large batch tests. A card stops when its inputs move, a required check fails or a writer survives. Save the attempt, observed signature, base and remaining tests. Back off between attempts. After three identical failures write the cause and route to the lead before any further dispatch. Resume from the last proven result after revalidating the tree and claim.

| Parallel assignment | Exclusive work and stopping point | Return to the lead |
|---|---|---|
| A · proof reviewer, R1 and R6 | On a private ref inspect T-14564, cli.py and core.py. Do not edit dispatch or use a live checkout for reversals. Stop at the first inseparable change. | Exact selected hunks, revision, positive control, reversal outcome for each criterion and remaining ambiguity |
| B · planner, R4 and R5 | Inspect the six briefs below and the T-14671 dependencies. Limit code work to big.py, budget.py and their tests. Propose any overlapping cli.py work to A through the lead. | Per-ID contract, dependency ordering, duplicate counts, terse input and proposed checks. No automatic requeue |
| C · lane reviewer, R2 and R3 | Compare the 21 frozen returns with Git objects. Read only in the original lanes. Review the separate recovery patches in train.py, pilotsig.py, lanes.py and ideas.py. Stop on a moved tip. | Exact overlap, owner, disposition and minimum ordered checks per candidate. No approval, branch deletion or promotion |

Use at most one low-priority worker per reviewer under load and no model during the verification run. Keep model benchmarking R7 separate. Budget zero paid tokens and zero GPU memory for these deterministic checks. Estimated wall time for a focused rerun is 2–5 minutes given repeat2346 and repeat2354. Reserve 30–45 minutes for a full Python attempt, plus the measured UI time once available. Memory peaks per card remain unknown. At 18:33 UTC the machine had about 14 GiB available memory, no swap and 16 GiB available disk. Recheck before creating new worktrees, respect the runner's space floor and record peaks from a single trial before adding work. Pause admissions if the first trial consumes the available margin.

### Six live contracts that need repair

| ID | Evidence and acceptance before another dispatch |
|---|---|
| T-10454 | A checked line contains an informal command. Require one row per heartbeat, one filing for a repeated red, no filing on green and no heartbeat with a pending merge. Check test_trunk_heartbeat. |
| T-12201 | Same format issue. A named failing test must defeat the environment excuse. Preserve the import-only control in test_close_affected. Both active tasks still name dropped T-13455. Review that dependency separately. |
| T-13244 | Require generated types and the specific generated settings file to pass without excusing an unrelated dirty file. Check test_accept_check.PluginTestOutputIsNotDirty. |
| T-13249 | Require criterion priority, respect an explicit override and report time spent waiting for a slot. Check test_accept_check.CriterionSlots. |
| T-13646 | Require validated revision arguments and fail safely on an invalid ref. Check test_drive_side.CantMove and the current hook implementation. |
| T-13673 | Inventory every constituent of batch 18 against its original proof and combined tree. Require exact coverage for each member. A branch title cannot establish the list. |

The first two use prose that omits the word “with” in the canonical verification suffix. Keep core.verify_of strict. Review the intent and original evidence before recording any canonical command. The other four lack criteria entirely. A disposable checkout with an isolated home and the installed test browser passed the following selectors as part of repeat2354.

`python3 plugin/tests/run.py test_trunk_heartbeat test_close_affected test_accept_check.PluginTestOutputIsNotDirty test_accept_check.CriterionSlots test_drive_side.CantMove`

### Work cards and acceptance

All estimates below are planning ranges. They assume one integration owner and a maximum of three independent contributors, with one expensive verification at a time. They exclude unknown external waits. No paid model call is budgeted. Use a private HOME and state, the repository's tests and a disposable Sampo checkout. Never run a command copied straight from a task body. Each card's rollback is a revert of its own recovery commit in reverse dependency order on a repair branch, followed by the named checks.

| Card and estimate | Failure, implementation and scope | Regression, target and stop rule |
|---|---|---|
| R1 · verifier · 1–3 h plus a cold suite | Repeated checks cost 78.3 s in the second recorder close. In cli.py use the exact command, process environment, commit, world and individual native stage records from core.py and tests/run.py. Allow one fresh shape criterion to supply the oversized fallback in the same close. | `python3 plugin/tests/run.py test_close_gates.OversizedClose test_run_record.Last test_close_reuse_row`. Two identical runs become one. A missing first record, stale receipt, skip or untracked edit must rerun. No transferred linked debt. |
| R2 · scheduling · 2–5 h | A changed request can miss a pilot sweep while a stale refusal consumes the only retry. Bound waits in train.py and serve.py. Use the current lane tip only after detecting a historical refusal. Keep the serial land check authoritative. | `python3 plugin/tests/run.py test_runner.MergedHandClose test_lane_land.LeftoverBackoff test_serve.HollowDeadEnd test_lanepilot.PilotModuleSweep`. One free slot reaches ready work. A moved tip can retry, unchanged refusal cannot. |
| R3 · scheduling · 2–5 h after R2 | A child can keep writing after its parent exits. Reuse process ownership in pilotsig.py, ideas.py and lanes.py. Bound the wait, then keep the claim if the group cannot be proved stopped. | `python3 plugin/tests/run.py test_pilotsig.Confined test_pilotsig.HeadlessEdit test_lanes.LocalBuilder test_reaper`. Zero late fixture writes, no double launch or review after incomplete cleanup. Detached children require separate evidence. |
| R4 · planner · 3–6 h | A restart can leave stale sibling dependencies. Overlap checks did 79,201 comparisons in a sparse 200-block example. Rewire before publishing replacements in big.py. Index literal prefixes, keep exact glob checks. Read recent priced rows once in budget.py. | `python3 plugin/tests/run.py test_big_plan.Resume test_big_plan.Overlap test_budget.Budget test_scorecard.Scorecard`. Preserve foreign prerequisites and quoted cost. Require one comparison on the sparse fixture, identical decisions for wildcard input and no automatic filing from the report. |
| R5 · planner · 4–12 h after R4 | In serve._plan_done and cli._plan_gaps, report all missing fields for one repair. Reconcile 2,019 briefs without a verify command. Start with six already active or verifying. Keep unresolved work held. In problems.kind keep exact successful readmission notices out of failure filing. | `python3 plugin/tests/run.py test_problems test_serve.HeldHolds test_serve.PlanReply test_serve.PlanWorkers`. No duplicate filing after three successful recoveries. Hold the third identical failure and persist its cause before a fourth call. Test restart from this state. |
| R6 · verifier · 4–12 h after R1 | Distinguish original edits from later unrelated changes in cli._proof_snapshot and core.reverse_early_series. Reject ambiguous attribution. Test with mixed file history, a reverted and reintroduced line, and a foreign task change. Keep explicit full audits available. | `python3 plugin/tests/run.py test_hunks.DeferredProbes test_hunks.Hunks test_hunks.Ablate`. Zero unrelated changes selected when ownership is proved, no narrowed proof on ambiguity. A skipped, timed-out or surviving reversal remains open. |
| R7 · evaluation · 3–8 h | callcards.py could send held-out misses into training and pool incomplete results. cardauthor.py accepted vacuous checks. Keep grades only for complete matched pairs and require a test of the actual output plus a deliberate refusal. | `python3 plugin/tests/run.py test_callcards.Bench test_callcards.Misses test_cardauthor.Gate test_cardauthor.Mutants`. No leaked holdouts, no counted infrastructure failures, no accepted empty assertions. Separate models with insufficient evidence. |
| R8 · integrator · 1–3 h per small train after R1–R7 | Check exact returns and dependencies in train._check and lanes.land_holds. Retain independent review on security changes. Group only disjoint ready work. On a failed whole run, isolate the first newly failing class before resubmitting. | Run `python3 plugin/tests/run.py` uncached and without joining, then `claude plugin test mods/foreman-ui` with a private config. The extra six-command records remain separate. Require zero untested or skipped obligations before declaring health. |

### Timing, limits and economic test

* **0–2 hours** cover actions 1–5, triage and isolated regression runs for R1, R2 and R7. Use one low-priority test slot per assistant if the main suite is already running. Preserve a readable snapshot on interruption.
* **2–8 hours** cover R3, R4, R6 and the first proof-ready train. Measure actual stage service time and blocked time. A missing review stays with the reviewer. A broken test goes to its change owner.
* **8–24 hours** cover the rest of the launch contracts, second train, restart rehearsal and held-out comparison. These are work budgets, not promises to clear 3,696 tasks in a day. External checks can proceed only after the dependencies in GAPS.md are available.
* **Subsequent days** compare admitted starts and verified cohort completions. For each stage estimate hourly capacity as concurrent slots × 3,600 × first-pass yield divided by mean occupied seconds per attempt. Use measured retry attempts when eventual success is possible. Use the lowest stage capacity. Never add simultaneous stage times as if serial.

At 500/day a serial stage has 172.8 seconds per delivery. At 18:36 there were zero aligned task tips among 201, so the first constraint is review readiness. After that, a 1,638.5-second Python run allows at most 52.7 whole runs/day with one verifier. These sensitivity cases assume one whole run per train, one session per attempted task and the same nominal utilization and yield at both stages. They exclude UI time and additional reviews.

| Assumed utilization and yield | Minimum deliveries submitted per train | Sessions per slot per day after losses | Slots needed for 500/day |
|---|---:|---:|---:|
| 70% and 70% | 20 | 21.0 | 24 |
| 80% and 90% | 14 | 30.8 | 17 |
| 100% and 100% | 10 | 42.8 | 12 |

The worker sample is 1,111.36 minutes across 33 sessions including eight timeouts. The slot calculation uses 1,440 divided by the mean 33.68 minutes and multiplied by utilization and yield. These are sensitivity estimates only. Launch-cohort yield was zero in the current window. At three slots and 80% utilization with 90% yield, mean session time must fall to 6.22 minutes for 500/day. Do not turn on 17 workers on this machine. First reduce wasted sessions and retries. Measure time in queue, review service time, usable train sizes, total cost and memory before increasing concurrency. Revisit this choice if the measured bottleneck moves.

## December 17 UTC · Order for the follow-up work

| Priority | Cause and change | Risk and acceptance |
|---|---|---|
| 1 | Obsolete clean flags invalidated the UI cache. Fix finished_lanes in core.py and bound _LaneReads in lanes.py. | Avoid hiding unstaged work. Reduce 69 repeated probes to zero only while candidates are fresh. Require the untracked-edit control. |
| 2 | Runner fixtures, command inventory and timing assumptions prevented a complete check. Repair test_run.py, test_hooks.py, Factory tests, command documentation and guard refusal ordering. | Preserve all denials. Pass all 10 failed classes and retain the real nested negative test. |
| 3 | Empty worker output and unreadable verification inputs could yield an incorrect pass. Require complete summaries in plugin/tests/run.py and readable evidence at close and during trains. | Extra local reruns. Zero false accepts in injected failures and no removal after a changed tip. |
| 4 | A stopped PID could appear overdue and interrupted filing could create duplicate work. Change overrun.py, scripts/sampo_paused.py, eco.py, trials.py and steerrecur.py. | Longer grace period and possible missed legacy filings. Require zero watchdog stops during a hold and one task after an interrupted filing. |
| 5 | The planner repeated irrelevant rules on sparse tasks. Trim direct planner instructions in serve.py and measure two groups of six medium tasks. | Require at least 20% fewer tokens overall without reducing aggregate plan-check passes. Report group-level regressions before considering routing changes. |

## December 17 UTC · Remaining verification and scheduling work

| Priority | Change and measured target | Risk and check |
|---|---|---|
| 1 | In core.py, train.py and lanes.py admit verification above 9 GB and release stopped owners. | False reverts or leaked trees. Require zero of both on disk refusal and two signal cases in test_postmerge. |
| 2 | Align pilot retry limits and stop losing review requests in pilotsig.py, lanepilot.py, lanes.py and train.py. | Missed review. Preserve all five newly eligible commits and hold three unchanged requests. Exercise changed-worker and lock retry cases. |
| 3 | Reconcile uncached linked evidence in ledger.py, lanes.py and runway.py. Remove redundant bookkeeping between independent check streams. | False completion. Refuse all four empty or incomplete UI examples and never settle a later deferral. |
| 4 | Bound lead lists in cli.py, eco.py and the status and next skills. Group stored criteria on the same task. | Lost blockers or stale evidence. Target 90% less rendered input and 25% less elapsed time over four checks. Verify every receipt and the failure path. |

## December 17 UTC · Land throughput without weaker evidence

| Priority | Change and target | Risk and verification |
|---|---|---|
| 1 | Consolidate verification in lanes.py and cli.py. Clear 1,300 eligible records with one suite and bring unchanged shape lookup under a second. | Stale proof. Require exact identity, coverage and delivered events. Test partial, aged and changed inputs. |
| 2 | Preserve ownership and review in serve.py, train.py and the hook launch paths. Zero cross-worker returns or blocked publications. | A real handoff could wait. Exercise failed launch, changed tip, held sibling and retry. |
| 3 | Replace five expected failures with real probe assertions. Keep UI debt visible in ledger.py. | Lost results could mask genuine failures. Compare exact base output and test mixed obligations. |
| 4 | Remove the fixed grouping assumption from lanes.py. Recover all 187 usable outcomes with a 1–8 member range. | A damaged batch could increase size. Test invalid history and bound group creation. |
| 5 | Share Stop claims, cap planner prefill and remove repeated schema instructions. Target one claim out of six simultaneous attempts. | Missing checks. Exercise expired and failed claims, both schemas and existing required checks. |

## December 17 UTC · Prevent duplicate verification and misleading progress

| Order | Problem and change | Risk, target and check |
|---|---|---|
| 1 | Match a sweep to the strict verifier's run_at and process identity in train.py and lanes.py. Let independent close checks run outside the land lock. | Stale ownership could suppress a run. Require a live, unchanged claim. Target zero duplicate suites in test_land_merged and zero unintended closes. |
| 2 | Reject incomplete evidence in core.py, cli.py and ledger.py. Use one rule in runway.py, tidy.py and sampo_flow.py. | Reported completion falls. Hold every incomplete fixture, retain fully verified results and rescore both windows. |
| 3 | Resume only an unchanged proven prefix in lanes.py. Avoid known refusals in serve.py. | A later task could inherit a pass. Require exactly one whole run and every new command in test_pm_strict_batch. Skip at least 25% of futile selections in the saved cohort. |
| 4 | Remove redundant agent instructions and skip an unchanged negative tool search in callcards.py. | Lost safeguards or offers. Retain the inventory checks and restore an offer on a change. Target 5% fewer shared instruction bytes and 10% lower warm startup median on the empty-match fixture. |
| 5 | Update test_hooks.py to check the exact recorded refusal deadline. | A looser assertion could hide a timing bug. Require the full local date, second and zone and zero failures in both switch and grant tests. |

## December 17 UTC · Batch verification and inbox recovery

| Order | Bottleneck and intervention | Target and test | Risk |
|---|---|---|---|
| 1 | Split legacy reader caches in core.py, sampo_flow.py, sampo_lanes.py and sampo_reconcile.py. Stop the stale reporter during the operator hold. | Zero reparses after an interleaved older write. Check identical metadata and CPU on an 11k-task copy. | A legacy consumer still needs its old file. Keep readers versioned. |
| 2 | Avoid rerunning the suite and shared commands after interruption or timeout in lanes.py. Separate the oldest independently verifiable records. | One full run for unchanged proof inputs. After three identical timeouts hold the batch. Simulate interruption and changed evidence in test_sampo_receipts and the post-merge tests. | Stale results. Bind publication to the revision, effective commands, rebuilds and attempt. |
| 3 | Fix the setup failures in helpers.py, the pytest fixtures and the scorecard fixture. Restore the reviewer checklist contract and author call checks. | Rerun every failing class with zero missing, then require an uncached complete run. | A passing fixture can hide real defects. Keep the runner guard and the model permission tests. |
| 4 | Keep credited changes separate in core.py and cli.py. Use the attributed commit when reporting. Find possible post-request tests in scripts/sampo_reconcile.py. | T-13710 should select two changes, both caught by its test. Deliberately restore a duplicate and reject changed ownership. | A matching title is insufficient. Never grant closure on the static result. |
| 5 | Combine concern filing decisions in eco.py and concerns.py and keep archive and steering state consistent. Fix clock windows in watch.py and lanes.py. | At most one new concern FIX per project date. Count all 4,001 calls in the mixed fixture and reject late poll overwrites. | Delay and extra reads. Keep explicit requests and safety reports separate and retain bounded reads. |

The common boundary is a single authorized publisher. Discovery and independent checks can run in parallel. Reuse requires matching proof inputs. Publish only with ownership unchanged and keep ambiguous work in the queue. Remove repeated historical runs, unconditional retries, duplicated matching logic and redundant prompt text.

## December 17 UTC · Follow-ups from real closes and the long diagnostic

| Priority and problem | Implementation and checks | Risk and expected improvement |
|---|---|---|
| 1. A resolver can read its own missing claim. | In pilotsig.py, reread once under the publication lock. Exercise actual admission and release in test_lanepilot_trigger, test_lane_train and test_train. | At most five seconds on a miss. Target zero lost launches in the synchronized case and zero attempts charged on a busy lock. |
| 2. A proposal can be reported as a completed join. | In cli.py, check the current target, write the step and log together and return the resulting placement. Exercise test_capture_place. | Consumers see a separate result for an unavailable join. Target zero of five invalid reports. |
| 3. A rejected close spends the rest of its time checking changes. | Stop on the first definitive refusal in cli.py. Preserve explicit full audits in test_hunks. | Less detail in an automatic refusal. Target two launches instead of three on the two-change control. |
| 4. Historical proof includes unrelated changes. | Use the existing task view in cli.py and a private Git index in core.py. Validate current bytes, line attribution and full reversals. Exercise test_close_one_view, test_hunks and the real yardstick task. | Ambiguity retains a slow check. Target fewer than 20 of the original 252 reversals on the pinned example, with every owned change still tested. |
| 5. Review prompts repeat data and lose performance instructions. | Shorten repeated directions in cli.py. Deduplicate only a complete matching diff in auditrun.py and lanepilot.py. Exercise test_audit and test_audit_run. | Lost scope if a comparison is too loose. Target less than 7,800 characters on the long-path control and one complete diff in the capped local example. |
| 6. Temporary paths change guard behavior. | Use existing home and service selectors in homemove.py. Protect temporary ancestors in fmguard.py and measure SSH socket paths in workers.py in bytes. Run test_state_write_inventory, test_migrate, test_guard and test_workers under long paths. | More refusals on unsafe locations. Target zero missed nested roots, two fewer unreviewed derivations and zero insecure control directories accepted. |

The shared file list remains the common source for acceptance, scope and verification. Narrow only the historical mutation checks when the original work can be reconstructed. A full train receipt is a separate decision.

## December 17 UTC · Follow-up work on batch completion

| Order | Problem and change | Target and check | Risk |
|---|---|---|---|
| 1 | Replace one-hop checks in lanes.py with the task graph in core.py. Validate cli.py edits at write time. | Reject all three reproduced invalid changes and allow independent edits. Run test_batch, test_blocked_review and the lane symbol tests. | Additional graph read for a new wait. |
| 2 | Preserve partial test summaries in run.py, core.py, cli.py and lanes.py. | Zero automatic closes on the skipped device and zero reused partial receipts in four examples. | A required environment or device can keep work open. |
| 3 | Remove redundant implementation work with smaller groups and separate final checks in scripts/sampo_unblock.py. | 35 cyclic units to zero with all original criteria unchanged. Replay and reverse the journal before applying. | Later edits require selective recovery. |
| 4 | Bound optional close logging and check busy waits before the background exemption in hooks.py. | At most two seconds lost to optional timing rows in test_lock_wait and zero known spin cases in test_hooks. | Missing optional timing rows and conservative shell parsing. |
| 5 | Bound callcards.py output and compare only matching cohorts in louhi.py, rune.py and placebench.py. | Remove at least 80% of default listing bytes. Reject all mismatched comparisons in the selected tests. | File matching adds latency. Prior unbound grades need reruns. |

One graph controls scheduling. A task can wait for another and verify its result without acquiring its ownership. Keep the existing runner and train, including the separate post-merge proof step.

## December 17 UTC · From simultaneous starts to useful parallel work

| Priority | Change and files | Expected improvement and verification | Risk |
|---|---|---|---|
| 1 | Confirm an apparent queue stall against changed records in overrun.py. | Zero stops for a settled runner in test_overrun. | One extra scan on a suspected stall. |
| 2 | Use the same batch requirements when granting proof, waking a hold and retrying in lanes.py. Keep the existing full-pass store. | Seven commands instead of fourteen in the early crash case in scripts/test_sampo_receipts.py. Zero stale credits in two test_pm_strict_batch cases. | A receipt with a different command order is deliberately insufficient. |
| 3 | Reserve changed paths with the existing pilot claim in pilotsig.py and recheck just before counting the attempt. Use launch-aware returns in train.py. | Four repeated path occurrences to zero in the fixed six-slot replay. Zero paid starts in the two stale-input fixtures in test_lanepilot_trigger. | Large or unreadable diffs wait for an exclusive slot. |
| 4 | Remove the premature forty-row stop in concerns.py. Use the lane base in cli.py. Track finding decisions in order in outcomes.py. | Read one recent concern behind 48 stale entries, reduce a four-file selection to one, and keep one repeated finding visible. Test with test_concerns_hold, test_lanes.BaseTree and test_gates. | The reader may reach its existing 32 KiB limit. Explicit comparison ranges must still win. |
| 5 | Adapt returned link handling in fmguard.py to current home and checkout protections. Use the existing scratch names and per-command cache. | Zero failed linked-target and confinement checks in test_guard.RmOutside. | A conservative reading can block an ambiguous operation. |
| 6 | Use the current train counters, cost reader and benchmark reports in targets.py, cost.py, bench.py, eco.py and site/. | All four recoverable timestamps counted. At most one three-second version probe per comparison or sweep. Missing proof clearly identified for all 100 sampled tips. | Historical evidence is incomplete. |
| 7 | Use scripts/sampo_warm.py once after integration on clean changed modules. Keep the scheduler read-only. | Target at least a 30% median import reduction. Compare identical modules in fresh processes. Exercise same-size edits and refused targets in test_sampo_warm. | Untrusted paths stop the refresh. Python can continue to read source. |

Keep the process cap, Git worktrees and serialized publication. Parallelism belongs in independently claimed checks and repairs. Check the actual combined revision before advancing the local branch.

## December 17 UTC · Keep successful verification recoverable

| Priority | Failure and change | Target and check | Risk |
|---|---|---|---|
| 1 | Correct the private test environment using fence.py's owner map and an isolated home. Keep installer checks on the host filesystem. | Revisit each of 797 distinct failures. Keep the 47 installer tests separate. | Different revisions cannot establish a full green suite. |
| 2 | Reconcile verification receipts by task, merge and delivery token in lanes.py. Use the existing wake-up throttle. | Zero lost or duplicate receipts in scripts/test_sampo_receipts.py, seven command executions across 1,343 records, including a hard exit. | More local writes. Do not infer success from an unacknowledged token. |
| 3 | Replace the repeated live and archive scans in recall.seen_before with one lazy lookup for each index. | Four archive walks to one. Test the empty archive, active fix priority and archived lesson separately. | An optional hint that moves during lookup can wait for the next request. |
| 4 | Match the workers.py browser candidate rules to the test helper. Align the command inventories and exercise real review and verification gates in fixtures. | All thirteen discovery cases agree. Reject a modified plan, missing review and a script with zero assertions. | Discovery alone does not establish browser readiness. |

Keep the existing scheduler, test runner, ledger and checks. The only new durable state for crash recovery lives on the verification record. The matching ledger token allows retry without a second queue or a full history import.

## December 17 UTC · Protect check ownership and simplify planning

| Order | Problem and implementation | Target and check | Risk |
|---|---|---|---|
| 1 | In lanes.py, bind post-merge writes and releases to the live attempt and validate changed obligations under lock. | Zero stale reverts, timeout charges or state overwrites in test_pm_behind_checks. | A changed gate must yield without stranding its replacement. |
| 2 | Remove core._test_dirs and use _verify_scope with indexed literal names and module-only globbing. | At least 50% less CPU in the six-check replay. Run test_core.DerivedScope and compare every unscoped open brief. | Avoid accepting paths outside the runner folder. Flag any lost candidate. |
| 3 | Recover original goals only for missing folded member checks in serve.py. | Restore hints to at least ten partial briefs. Run test_serve.PlanPrefill and FoldedProof. | Explicit scope, prior check commands and numbered evidence must stay untouched. |
| 4 | Normalize opt-in control settings in cpu.py and child launches. | One target in parent and child on fake controllers. Zero controller writes by default. Run test_memory.LaneMemory. | A sibling scope changes service accounting. Keep optional. |
| 5 | Check named benchmark comparisons before spending a run in louhi.py. Version cache keys and use the frozen map in bench.py. | Four of four to three of four must fail the regression bar. Zero incompatible overwrites. Run test_exam_kinds.Compare and test_levelcache. | Historical rows without complete provenance stay unavailable. |

## December 17 UTC · Reduce duplicate and stale work

| Priority | Fix and files | Verification target | Risk and limit |
|---|---|---|---|
| 1 | Bind reserved peers and terminal results to the same check attempt in train.py. Use existing slot locks and release automatically on exit. | Six distinct lanes in two three-lane checks, zero stale green or solo results in test_accept_batch. | A busy lane must keep its place. Exercise disk failure and slot contention. |
| 2 | Remove duplicate PR failure processing in pr.py and use one registry and one directory pass in live.py. | Eleven duplicate observations become three captures. Reduce directory CPU by at least 40%. | Keep different jobs distinct. Invalidate cached sensitive data. Run test_pr_train and test_factory_agent. |
| 3 | Parse the generated finish hint in train.py and share the seven checks in cli.py. | Detect all five affected historical refusals. No fourth attempt or unrun incident check. | Never discard a mixed refusal. Exercise LeftoverBackoff and test_close_gates. |
| 4 | Resolve explicit duplicate targets in steward_labels.py and distinguish single-label majority diagnostics in steward_exam.py. | Correct 386 pairs. Zero claimed wins from a one-label comparison. | Preserve timings, independent review and abstention policy. Run the Steward suites. |
| 5 | Extend scripts/sampo_batches.py and scripts/sampo_queue_checks.py to select the external prerequisites of circular waits. Keep a seven-day instability summary in runflakes.py. | Ten prerequisite IDs. Zero accidental blame on the combined-only failure fixture. | Simulation grants no task credit. Require existing proof gates, explicit ownership and a reproduced failure before blaming a disputed lane. |

The design change is confined to ownership and evidence. One worker reserves a waiting task, fresh attempts reject superseded writes, and each shared test still has a defined tree and scope. Independent lanes can proceed together. The final integration update remains serialized.

## December 17 UTC · Parallel execution and shared proof

| Order | Change and affected files | Target and test | Risk |
|---|---|---|---|
| 1 | Preserve class fixtures and limit splitting in plugin/tests/run.py and the three inventory suites | At least 30% fewer jobs, identical test ID multiset. Replay the saved timings with six workers. | A large class can become the last worker. Retain splitting for measured slow cases. |
| 2 | Settle a shared command once in reverify.py and require a detached result in auto_evidence.py and cli.py | Six timeout calls to three. Zero completions on missing receipts. Run test_backlog and test_routine_close. | Do not erase a concurrent request. |
| 3 | Reconcile reviews while scheduling in lanes.py, train.py and lanepilot.py. Expose current refs in scripts/sampo_flow.py. | Both stale approval regressions pass and every live ref has one category. | Keep the independent publication check and reject moving snapshots. |
| 4 | Resolve batch and resume ancestry in lanes.py and train.py | Recover four historical notes with zero state changes. Check foreign IDs and reverts. | Avoid credit for unrelated first-parent changes. |
| 5 | Remove repeated scoring, unneeded startup imports and disposable disk syncs in callcards.py, lib.py, py.py, selfcheck.py, watch.py, cpu.py and recover.py | At least 50% lower calibration CPU, 100% matching phrase results and 150 ms hook p95. | Keep settings durable and ambiguous recovery conservative. Test both cold and warm operation. |

Keep separate worktrees for independent edits. Each train needs an immutable set of reviewed inputs, one combined tree and one publisher. Split a failing group by the evidence it lacks. Reuse proof only when the recorded tree, command, environment, coverage and history qualify.

## December 17 UTC · Clearing independent lanes

| Priority | Root cause and change | Files | Expected result and regression check | Risk |
|---|---|---|---|---|
| 1 | Stop treating shell negation as a program. Check the underlying executable and recognize a loop header. | lanepilot.py, test_capture.py | 23 lookup refusals removed from the live replay, zero approvals granted by the replay | Quoted commands must still resolve literally. |
| 2 | Keep an incomplete suite out of the red-assertion retry. | lanes.py, test_lanes.py | Zero red receipts for one unfinished suite. Check a true failure and a nested timeout. | A misleading footer must not hide a real failure. |
| 3 | Limit conflict reads and share failed tips with the held-lane sweep. | train.py, test_train.py | One attempt per failed tip instead of three. One unrelated lane lands in each fixture. | Preserve actual conflicts, judge ordering and the next land's retry. |
| 4 | Remove stale index labeling and compare each hook sidecar row by digest. | test_fast_equiv.py | One fresh retry on a changing tree, zero retries on an invalid guard. Verify that a changed digest still fails comparison. | Concurrent writes must never certify stale code. |
| 5 | Reuse bytecode in a dedicated interpreter and keep the subprocess environment restricted. | run.py, test_run.py | Zero generated checkout files on 34 hook tests. Compare CPU with the parent on a fresh tree. | The first approach leaked files and was reverted. |

## December 17 UTC · Close and recovery work

| Priority | Problem and change | Files in plugin/lib/sampo | Risk | Check and target |
|---|---|---|---|---|
| 1 | Collapse per-merge Git reads into groups of at most 256 and retain first-parent semantics | core.py | Missing ownership on incomplete output | At most six calls on the 687-merge replay, exact owner equality, fallback regression in test_lanes |
| 2 | Index changed lines once and reuse the symbol map across dependency, import and hub decisions | map.py, cli.py | Selecting different definitions | Same names for 12,413 lines, one scan per selection in test_affected_symbols |
| 3 | Preserve overlapping landed files and bind already-true evidence to direct execution on the verified revision | cli.py, lanes.py | More conservative decisions and more checks | No lost companion in test_close_own_change, no false closure for the two shell cases in test_lane_brief |
| 4 | Remove already-landed exceptions from the recovery list and allow one guarded new attempt | lanepilot.py, lanes.py | Spending twice or acting on another worker's checkout | 38 retired candidates, no replay of stored receipt, scope and ownership tests in test_lanepilot_fix |
| 5 | Prove an explicitly credited historical repair in a temporary index when the original code patch reverses exactly | cli.py, core.py | Excluding a concurrent edit | Exact forward round trip, two independently detected reversals on T-11020, broad fallback under edits in test_hunks |
| 6 | Bind first-turn deadline recovery to the task's private journal and attach the process registry before installing the fixture launcher | smith.py, plus tests/helpers.py | Wrong task resumed or child signalled | Zero extra unclassified writes, runner tests for refused starts, deadline resume and reaping |

Keep parallel preparation and a single conditional publication step. The new work removes repeated discovery, duplicate scans and redundant escalations. The project suite, pending-receipt accounting and separate approval checks still control release.

## December 17 UTC · Additional work from live evidence

| Problem and change | Risk | Target and verification |
|---|---|---|
| Correct train.py reporting and receipts before relying on throughput | Losing an actual narrow pass | Zero invented module counts. Cover live, zero front checks and gated reuse in test_train_live. |
| Keep the existing CPU limit and increase the bounded replay chunk in selfgate.py | Longer retry on a timeout | At most four children for 2,121 cases. Compare every verdict, taint flag and recorded path. Re-run timeout tests. |
| Stop writing invalid event names from py.py | Valid hooks could lose their warm cache | Three invalid inputs leave zero files. Confirm a second normal hook parses zero patterns in test_fmpy. |
| Use the first credited parent when a clean recorded start already contains it. Limit deferred reversals to explicitly selected linked classes in cli.py | Missing a changed module or prior uncommitted work | Two actual mutations in the credited fixture. Detect one surviving hunk. Reject partial module coverage and shell fragments in test_hunks. |
| Reconcile old Sampo lanes with scripts/sampo_reconcile.py | Accidental credit based on a similar task name | Zero closures by the tool. Compare all changed paths and independently test changed inputs, missing files, reverts and duplicate subjects. |

## December 17 UTC · Return, review and train follow-up

| Order and issue | Change and files | Risk and measurement |
|---|---|---|
| 1. Nested waits | Keep the parent's slot through plugin/tests/test_docs.py and plugin/lib/sampo/demo.py. Give the scaffold fixture its own Git identity. | A stale slot could admit extra work. Both parent/child probes must finish under 18 s at one worker. |
| 2. Browser failures | Share shot.chrome with tests/helpers.py. Locate the existing Playwright package from the saved tool home in test_lanes.py. | A broken browser must still fall through the startup probe. Require zero failures in the four classes on both interpreter paths. |
| 3. Repeated blocked work | Skip unchanged escalations and refresh late evidence in serve.py. Carry search fallback into escalation in lanepilot.py. | Avoid suppressing changed input. Stop the third same failure. Recheck changed tips, renewed claims and fresh evidence. |
| 4. Review before ownership | Move the return record from lanes.py inside the lanepilot.py lock. Test with a second pilot, lead and live worker. | Avoid lock inversion. Require zero duplicate calls in PilotBusy with one normal call after release. |
| 5. Repeated cold base work | In selfgate.py reserve the base cache briefly, reload signed results and release before comparing the branch. | Never trust forged, expired or changed inputs. Base calls should go from two to one with both branch checks still running. |
| 6. Load waiting | In train.py and lanes.py wait once for the shared gate. Preserve the standalone merge and trial paths. | The unit is wait calls. Require three to one in a two-lane test and two to zero on a retry with remaining criteria. |

Keep the existing Python scheduler, guard, verification and delivery protocols. Remove duplicate discovery, waits and replay. A replacement runtime would still need to resolve these ownership races.

## CPU admission and diagnostic follow-up · December 17 UTC

|Priority|Problem and change|Risk, expected effect and check|
|---|---|---|
|1|Remove the duplicate slot claim by plain check dispatchers in core.py. Default a nested run in plugin/tests/run.py to one job.|Avoid bypassing shell admission for compound commands. Reduce peak children from ten to one in the one-slot replay while executing ten tests. Exercise test_budget.SharedBudget and test_run.Args.|
|2|Keep the caller deadline in core.py. Reap a streamed child in _wait_echoed and close its pipe with the reader.|Preserve exit 124, partial output and the open-pipe diagnostic. Expect no unreaped direct children. Run test_check_progress with and without a simulated slot wait.|
|3|Reconcile builder evidence instructions in builder.md and lanes.py with explicit ownership tests. Separate the two archive size checks in test_redfirst_cap.py.|Require zero conflicting commands, a brief under the 550-character test ceiling excluding the path, and detection of a one-byte payload excess. Run the builder, agent and cap tests.|
|4|Preserve CLI fixture evidence before parsing in scripts/sampo_trial.py. Count launches still awaiting a result.|No collisions for two reports within one second, no linked files followed, and no lost report on malformed input. Verify test_sampo_trial and a disposable two-worker smoke run.|

## December 17 follow-up · Throughput from existing branches

Prioritize reproducible failures that block multiple tasks. Retain the existing roles, task files, review checks, Git history and model interfaces.

|Priority and evidence|Action and affected files|Risk and measurable test|
|---|---|---|
|1. A valid change was judged against the wrong checkout|Use the same lane for touches and companion checks in train.py. Align the missing control entry in fmguard.py with the existing branch fix.|Expect one observed scope refusal to clear. A second unrelated line must still fail. Run test_lane_preflight and both guard classes.|
|2. A full suite was repeated for each code reversal|In cli.py use the exact changed linked test modules when the same suite has already been deferred. Remove the redundant measure.py call change.|A narrower test can miss a change. Require zero surviving reversals and preserve the broad gate. Exercise test_hunks with one deliberate survivor.|
|3. Repeated global discovery|Use literal patterns in plugin/tests/run.py for small exact selections. Keep ordinary discovery for broad and ambiguous requests.|Target at least 90% fewer imports for the two affected modules. Compare complete selections including imported cases, failures, and seven actual groups.|
|4. Lock contention and dropped handoffs|Move the scans in concerns.py outside the lock. Preserve pending returns and resume reservations across re-exec and contention in serve.py.|Halve brief reads. Preserve 100% of still-owned returns in fixtures and accept zero stale ones. Verify with concurrent changes and reassignment.|
|5. Redundant verification and interruptions|Reuse the existing responsibility for a full check on a live tip in train.py. Track interrupted inputs in lanes.py. Use the flow report to expose stuck stages.|Expect zero duplicate shared runs in the two-task example. No fourth attempt at an unchanged interrupted probe. Keep failing tasks open and test gated mode.|
|6. A stale Factory review and wider token permissions|Review the two changed files, enforce agentapi.py's two documented scopes, test role and parent revocation, and record the reviewed package.|Reject all three stale or over-scoped proposals in test_factory_agentapi. Keep protected publication dependent on its owner review.|

## December 17 update

Continue repairs on the existing scheduler and verifier. The working queue, acceptance records and tested Rust hooks have high replacement cost. Measure an entire day after adoption before deciding what to replace. The next steps preserve one writer and one independent proof per task. The numbers in the target column are release criteria.

|Order and problem|Change and files|Risk|Target and check|
|---|---|---|---|
|1. A canceled suite launches another run|Keep the parent signal summary distinct from child output in plugin/tests/run.py and plugin/lib/sampo/lanes.py|Misreading an assertion as a stop|Zero diagnostic starts for an interrupted suite. A bare red still fails. Run PmSignalEnded and TimingProvenance.|
|2. Isolated HOME loses installed tools|Pin existing default homes only for self-verification in plugin/lib/sampo/lanes.py|Overriding a configured location or another project|Zero hidden-default errors on four failing probes. Test overrides, unrelated roots and cancellation cleanup.|
|3. Workers rescan the library|Serialize shared routing initialization in plugin/lib/sampo/workers.py on T-14595|Serial access to a warm cache|One cold solve for eight simultaneous callers. Compare local and pooled execution.|
|4. Bad evidence keeps starting historical checks|Stop strict repeats on identical inputs. Skip the parent for owned failures in plugin/lib/sampo/lanes.py|Keeping a task pending indefinitely|At most three attempts before a visible hold. Zero proof from a partial run. Test StrictBatch and inspect the oldest live record.|
|5. Stale branches compete with delivery|Compare reviewed tips, real Git ancestry and pending receipts in scripts/sampo_flow.py and scripts/sampo_lanes.py. Reconcile prior work before dispatch.|Closing changed work or losing a builder's edits|Preserve all edits. No automated credit from Git alone. Check each task against its receipt.|
|6. A 35-node dependency cycle|Use scripts/sampo_batches.py to plan separation. Reconcile prior work and ownership before changes to the queue.|Duplicate execution or bypassing existing review|Zero simulated cycles and all 22 host verification steps retained. Recompute under the project lock before any cutover.|
|Additional routing failures in the test fixtures|Separate defaults and overrides in plugin/tests/test_usage_age.py. Test explicit native and fallback decisions in plugin/tests/test_fast_equiv.py.|A sample consisting only of deferrals could hide a missing native path.|Four false negatives to zero. A fixed native read must pass and a one-line deferral sample must replay.|
|Already implemented work remains in circular batches|Inspect four independent member briefs against existing commits and use task finish with their exact commands. Strengthen docs/proofs.json and plugin/tests/test_kalevala_inputs.py where review found gaps.|A batch may have its own remaining checks.|Keep every host and require separate proof. Target four checkable members with zero duplicate implementations.|

Remove repeated scans, shell polling and duplicate rebuilds before considering a language change. Reuse the existing Rust crate only for a measured hot path. The migration tests and rollback points are in ROADMAP.md and REPORT.md.

## Earlier priorities

Keep the existing project lock, brief store, reviewer, close gates and runner. Separate discovery, admission and actual launch. Each row changes plugin/lib/sampo/serve.py with tests in plugin/tests/test_scheduler_flow.py.

|Order|Change and removal|Risk|Target and check|
|---|---|---|---|
|1|Remove recovery debit from both queue paths, count after spawn|Crash between launch and stamp|0 charges for 100 waiting candidates, test queue and launch|
|2|Skip redundant preflight and unchanged park writes|Stale diagnosis|0 writes on repeated identical park, retain changed note|
|3|Limit refill under CPU and temporary inode pressure|Underuse during short spikes|8 to 2 or 1 under pressure, restore when clear, test thresholds|
|4|Stop repeated launch holds at three, preserve dependency waits|Transient failures may wait longer|0 fourth tries, test reason change and handoff|
|5|Recheck live goal, criteria and assignment, summarize checks, strengthen hard bug routing|Legacy incomplete briefs wait|0 invalid launches in fixtures, three criteria max in prompt, test model overrides|

Then add a read-only evidence and status report, exercise restart behavior and observe live recovery. Do not remove any proof requirement.

Additional fixes from the live trace

* serve.py and test_serve.py move inherited worker supervision ahead of discovery. Target zero duplicate starts and no discovery on a full adopted pool. Risk is delayed housekeeping, checked with a real child fixture.
* serve.py and test_scheduler_flow.py inspect one unmerged commit before git status. Target 20% lower median inspection time. Compare both decisions in read-only mode on 16 Sampo worktrees. A read failure still preserves the lane.
* selfgate.py and test_selfgate.py cap four parallel replay children at two or one above two or three loads per CPU. Target 75% lower peak fanout at saturation. Test order, retry and deadline behavior. Longer individual checks are possible.
* cli.py and scripts/sampo_flow.py distinguish verifying from done. Target zero credit for a verifying fixture. Historical status can drift. Tests cover new and old rows.

## Follow-up verification

1. In lanes.py preserve claimed checks and unknown histories. A retry may wait longer. Require zero overwritten claims, unknown greens or lost lanes in test_pm_reopen.py.
2. In cli.py defer batch credit until host delivery and exclude inconclusive or empty evidence. Legacy tasks may need a fresh check. Require zero premature member closes in test_batch.py and zero passes across four invalid results in test_scheduler_flow.py.
3. Add one optional Git batch to scripts/sampo_flow.py. Resolve at least 95% of pending trees without changing queue state. A timeout leaves identities unknown. Add hashed session attribution to budget.py and measure coverage without increasing budgets.
4. Replace repeated positive ancestry queries in lanes.py with one bounded history read for large batches. Target 90% fewer Git calls on 1,303 pending records. Compare every answer with merge-base and inject a failed walk in test_pm_reopen.py. A mostly unrelated history can cost one additional Git process.

## Follow-up on cost and code quality

Keep one queue, durable briefs, existing model adapters and existing verification runners. Connect the same review policy to every worker, carry the task contract across the handoffs, and measure each launch through landing. Preserve the previous model comparison for its narrower question.

|Priority|Change and files under plugin/lib/sampo|Risk|Numerical check|
|---|---|---|---|
|1|Remove discarded history reads, apply escalation to serve.py and lanes.py, retain finding locations and fixes|Extra Sonnet charges for rescues|Zero discarded history reads on fixed routes, escalation on one critical or two failed rounds, high finding survives twelve low ones|
|2|Suppress irrelevant plans and persist refusal counts in serve.py, isolate child input in ideas.py|Transient refusals may require a changed brief, scratch usage|Zero fourth identical refusal on unchanged input, no sibling loss on early exit, 1 s timeout on unread input|
|3|Add launch and rejection denominators in models.py and scripts/sampo_pipeline.py|Initial route attribution can include rescues|All 1,825 launches represented, unmatched requests explicit|
|4|Enforce linked proof in cli.py and historical pass provenance in lanes.py|Additional checks for older work|Zero closures with only a no-op, zero strict reuse after a command, environment or tree mismatch|
|5|Summarize task fields and group file paths in serve.py|A model may misread a grouped path|Retain every baseline candidate and reduce list characters by at least 25% on replay. Validate selected files separately during a live run|
|6|Group stale coverage and defer derived views in lanes.py|Publication lags during a pass|One board rebuild for 24 settlements. No overwrite after another verifier takes ownership|

## Additional delivery checks

Retain the task store and scheduler. Prevent duplicate history scans, use the same proof rule at reuse and closure, and measure all workers from launch through exit. The order below favors measured savings or preventing false credit.

|Priority and files|Problem and change|Risk|Numerical acceptance and verification|
|---|---|---|---|
|1 · lanes.py, lanepilot.py|Batch the revert lookup, keep confirmed ancestry mandatory|Changed HEAD requires falling back|At least 90% lower sweep lookup time, all 1,303 answers identical, test_pm_reopen|
|2 · lanes.py|Remove the 5,000-event review horizon using a compact incremental summary|More escalations, rebuild latency|Preserve a critical finding across 5,001 rows and rotation, warm lookup below 5 ms on the snapshot, RunRoute|
|3 · ideas.py, budget.py, serve.py, cost.py|Tag every reviewer and plan, remove the project-wide usage scan, keep estimates separate|Missing or interrupted session attribution|One charge per grouped plan, zero unrelated charges, transcript source explicit, ChildUsage and PlanWorkers|
|4 · serve.py, core.py, cli.py|Remove stale calls and duplicate file-list loads. Pass goal and whole file paths with section lookups|Additional input text|Zero launches in four stale fixtures. Cover at least 90% of sampled paths, test_serve and test_cli|
|5 · cli.py, core.py|Reject stale, empty and masked green checks and require a real before revision for benchmarks|Additional reruns, SIGPIPE on early readers|Zero false closes for three reproductions, valid repairs still close, CurrentWorkerProof and Bench|
|6 · serve.py, models.py, scripts/sampo_*.py|Close gaps for serial retries, error cost, external launchers and repeatable evaluation|Incomplete process visibility and historical attribution|Two observations for two attempts. Group all 746 negatives. Calibrate eight bugs and process 500 isolated fixtures without unproved credit|

## Verification capacity and incorrect repair feedback

Keep the existing scheduler, Git proof and reviewer. Separate execution of a criterion from recording its result. Apply one deadline across the entire test invocation. This follow-up lists fixes in implementation order within the verification work. File names below are under plugin/tests, plugin/lib/sampo or scripts.

|Priority and problem|Change and files|Risk|Acceptance target and check|
|---|---|---|---|
|1. Late test starts|Debit admission, add wait counts in run.py|Less time after contention|7 s waiting leaves 13 of 20 s in test_run and test_run_cache|
|2. Shared reds and duplicate runs|Restore runner fixtures, share setup, shorten MASTER.md with linked map shards, tighten doctor.py, correct py.py, prof.py and state_write_pins.json|Lost coverage or hidden write|Retain all 81 distinct cases and over 11,000 bytes of headroom, run hygiene, inventory, map and profile tests in a full tree|
|3. Competing queues|Use existing priority and reserve rules, stop expired work before slot waits in run.py, restore worker imports after fixtures|Starved background work|Zero slot attempts on 16,024 expired jobs, check merge and background behavior and combined scheduler tests|
|4. Repeated scans and leaks|Index results once in run.py, release forkcli.py handles, stream syntax trees through helpers.py, report counts in sampo_flow.py|Changed classification or partial history|At least 50% lower peak memory, identical 193 inventory entries, unchanged pass and stop partitions, test startup errors and missing counters|
|5. Invalid repair feedback|Separate Smith command and recording in smith.py, cli.py and core.py. Require receipt and count failures in sampo_pipeline.py|Inconclusive checks now block|Zero false repair turns in CriterionEvidence, reject missing proof and retain worker limits|
|6. Missing quality report|Connect steward.py and steward_labels.py, reuse one snapshot and document mocked cases in test_suite_hygiene.py|Filter drift|Five reads to one, identical labels, pass test_steward_labels and ConfigDir|

## Close and proof follow-up, December 15 UTC

Keep the train and the existing verifier. Separate validation, integration, delivery and cleanup at their existing boundaries. The following priorities are ordered by expected benefit per change within this pass.

|Order and issue|Change and code|Risk|Target and verification|
|---|---|---|---|
|1. Unfinished checks|Centralize incomplete-run detection and failed class parsing in lanes.py|A cautious retry can wait longer|Zero green or inherited verdicts for interrupted runs and zero lost named failures in PmIncomplete and PmJudgeTimeout|
|2. Stale Smith contracts|In smith.py add named proof outputs to the work step, track current proof identity and require all promised proofs under strict mode|A previously accepted weak solution blocks|Zero unsupported closes across two known counterexamples and one genuine red to green success in test_proof_red_on_unfixed|
|3. Slow feedback and unreachable review|Remove redundant fixture waits, share tier decoding, restore drive dispatch and reduce always-loaded text in hooks.py, models.py, cli.py, MASTER.md, plugin/rules/sampo.md and corresponding tests|Older task formats or checks regress|Restore 24 selected jobs to green and reduce wall time by at least 30%|
|4. Premature delivery and overlapping commits|Separate task_verifying from task_done in cli.py and train.py. Recheck one transient changelog preflight|Legacy consumers assume one completion event|Zero delivery marks or commit attempts before a landing. One bounded index recheck. DoneUnlanded, CloseLock, CloseFieldsTrailer and RestartClose|
|5. Default branch mismatch|Add optional branch-specific landing proof to lanes.py, preflight in train.py and counts in scripts/sampo_flow.py|Missing evidence keeps work open|Recognize one verified test landing and refuse pending, reverted, abandoned or wrongly attributed changes. Leave all 25 historical cases pending|
|6. Repetitive review|Replace project ledger scans with one bounded digest and counter per gate and task in train.py. Expose holds in scripts/sampo_flow.py|An unwritable state file leaves a review waiting|Seven identical calls cause three refusals, one escalation and zero full ledger reads in RepeatedAuditRefusal|
|7. Model evaluation blind spots|Extend scripts/sampo_quality.py with four paired cases on these failure modes|Known tasks can overstate generalization|12 of 12 pairs discriminate between the known parent and fix without changing the adjacent expectation|

## Shared verification and launch recovery

Keep the existing queue and verifier. One runner claims the oldest waiting merge and identifies the exact tree it is checking. The configured strict build needs a complete, uncached pass before the batch can satisfy delivery. Persist failed attempts in the existing record. Use the same success evidence at release and close.

|Order|Problem and change|Files|Risk and acceptance test|
|---|---|---|---|
|1|Stop unearned release credit and repeated testing of identical trees|release.py, lanes.py, test_release.py, test_full_pass_shared.py|Older ambiguous receipts become unusable. Accept zero of seven invalid fixtures and perform zero extra runs on a fresh match|
|2|Capture the first exception before diagnostic tests change the evidence|lanes.py, test_pm_first_failure.py|Diagnostic text may be sensitive. Redact, limit and match the run ID. Run no extra tests|
|3|Remove unbounded load scaling and size Sampo's whole run by actual available workers|run.py, lanes.py, test_pm_workload.py|Old samples can overestimate. Bound diagnostics to three times their base, the measured full run to one day and leave per-class timers intact|
|4|Keep one pending batch until it can deliver proof and expose repeated cuts|lanes.py, scripts/sampo_flow.py, test_pm_strict_batch.py, scripts/test_sampo_flow.py|A persistent fault blocks delivery. Require one call in the interrupted fixture, one escalation by the third failure and recovery on a changed HEAD|
|5|Free empty failed starts, retain existing edits and skip retries for invalid setup|serve.py, test_parallel.py|An operator may need to correct an argument. Require one deterministic failure, at most three registration attempts and no loss of an existing lane|

The parallel smoke trial added a top priority delivery defect. In serve.py, cli.py and test_parallel.py, route a checked verifying lane to normal review, preserve it on refusal, recheck after rebase and require finish on the integrated code. Risk is mistaking review admission for delivery. Require zero credit before landing, 3 of 3 completed repairs afterward and no advance on a rebased failing criterion. Extend scripts/sampo_trial.py to measure actual width and peak.

## December 15 pressure and routing follow-up

|Order|Change and files|Target, risk and check|
|---|---|---|
|1|Move selfgate.py and cli.py proof checkouts into locked project scratch. Stream bounded blob reads from a batch spool.|Zero ordinary self-gate and proof trees under shared /tmp. Reduce extraction peak at least 60%. Additional disk writes. Check byte and mode identity, lock lifetime and truncated input.|
|2|Fix malformed replay durations in breaker.py. Guard missing project records in lanepilot.py and the deadline stop path.|Zero exceptions in 7 invalid-history cases and one stop for a detached timeout. Invalid samples are excluded. Check Deadline and StageCuts.|
|3|Separate planner pricing from route location in breaker.py and serve.py. Set alternate context policy in ideas.py and serve.py.|Zero unintended free routes in six private proxy tests. Legitimate free endpoints may need declaration. Check synthetic child environments and charged and uncharged calls.|
|4|Correct builder evidence in lanes.py. Skip expired checkouts and include up to three named failures.|Zero checkouts after expiration. One shared diagnostic for duplicate criteria. Test mixed and skipped checks, size caps and log exclusion.|
|5|Add scripts/sampo_local_eval.py to compare local model prompts.|Measure 48 responses with zero paid API calls. Small samples can distort routing. Fix the scorer, rerun all cases and keep production mapping unchanged until full patches pass.|

## Historical replay follow-up · December 15 UTC

|Priority and issue|Change and files under plugin/lib/sampo|Risk|Measured target and check|
|---|---|---|---|
|1. Missing start and unreliable negative proof|Use the recorded start and reject abnormal exits in mandate.py. Ignore the old cache namespace.|A pruned snapshot may leave work unproven.|Zero approvals for eight abnormal results and no fallback to a later start, test_goal.GoalRedBefore.|
|2. Repeated brief scans and lost file relevance|Use the active index and remove path rebasing in recall.py.|A stale index may miss a new task.|Under 1 ms warm median at 3,000 tasks, 1.5× match from outside the checkout, test_cognition.Activation.|
|3. Stale owners|Share process identity reads across cli.py, hooks.py, lanes.py, board.py, train.py and eta.py. Remove duplicate pid-only checks.|Legacy records have no timestamp. Mixed running versions can read markers differently.|Zero stale-owner decisions in ClosingMarker, TrunkTurnLock and LandLockProbe. Retain old-format coverage.|
|4. Incorrect status and measurements|Read compaction metadata before filtering, distinguish an unqueried profile and make missing dashboard addresses an error in steermeter.py, slow.py, watch.py and cli.py.|CLI scripts that relied on a zero exit for an unset address will now see a failure.|Count both summaries, no profile scan per listed task, zero URL successes without a hub. Test Stamped, Slow and Url.|

## Proof and evaluation controls

* First, align the proof request and the proof file set in cli.py. Compare every changed build and configuration file in the mixed fixture. Restore the whole path when it has no text hunk. A failed Git restore leaves the remaining changes untested. Require both the permission-only change and the empty file to be detected independently in test_hunks.
* Second, reject incomplete checks in core.py, cli.py and mandate.py, including saved results used by a later close. Reject all three simulated failures for a task with a newly added test. Keep the bounded hang regression in test_prove.HangingRedRun working.
* Third, separate experiment verdicts inside louhi.py. Reuse the expensive benchmark inputs. Require all three growth comparisons to detect their planted change and distinguish the changed judge. Extra evaluation time is preferable to credit for a cached decision.

## Integration follow-up

|Priority and problem|Change and scope|Risk|Target and test|
|---|---|---|---|
|Stop writes idle state|Read the kernel lock in hooks.py and defer the lane import.|A manual close resembles a train.|No idle file writes. Test active train, manual close and two-window 150 ms p95.|
|Workflow lost during conflict resolution|Restore the pull request job in test.yml. Assert the trigger, three suites and required Chrome in test_ci_matrix.py.|Shared browser performance varies.|Zero skipped pull request jobs by design. Run all three suites and inspect actual hosted checks when available.|
|The installer mistakes phase times for differing behavior|Compare validated optional timings separately from results in fastbuild.py and test_fast_equiv.py.|Overly broad normalization could hide different outcomes.|Zero unexplained differences across 30 matched reads. Reject different exit, state and invalid metadata.|
|False historical failures|Correct the setup for CLI, rules, documentation, review order and capacity in the affected tests. Repair the site and skill text in place.|A fixture edit can hide a real problem.|Require all 76 methods to pass with an explicit account of test edits and environment differences.|

## Worker test guidance

|Problem|Change and files|Risk|Target and test|
|---|---|---|---|
|Repeated Python tree walks and path checks|Reuse the traversal and one directory decision per scan in fmguard.py. Add test_guard_cpu.py coverage.|Stale state across contexts.|One walk, at least 15% less cold latency. Switch directories and test errors.|
|Blocked runner recommended to the worker|Check both rules before suggesting it in hooks.py. Cover both outcomes in test_builder_wide_check.py.|Extra work on a wide refusal.|Zero repeated recommendations for the two blocked fixtures. Keep the valid lane suggestion.|
|Quoted patterns reported blocked|Add the exact and mixed cases to test_guard.py. Keep the existing parser.|Overbroad allowance.|All four cases match, including refusal of the unquoted glob.|
|Unknown impact of old runners|Add an optional report in scripts/sampo_lanes.py with test_sampo_lanes.py coverage.|Committed source can differ from a working file.|One metadata query, one scan per distinct source, zero lane commands.|

## December 16 UTC · Handoff and verification follow-up

|Priority and issue|Smallest change and files under plugin/lib/sampo unless noted|Risk and testable target|Verification|
|---|---|---|---|
|1. Missing command suffixes|Reserve space for whole checks in serve.py and remove partial commands|Shorter goal excerpt. Aim for zero partial commands|Replay all 4,708 criteria and run test_scheduler_flow|
|2. Smith lost the assignment|Share worker_target in core.py and project one task snapshot in cli.py and smith.py. Remove the duplicate title|Bound the extra model text. Zero missing paths without a lookup|Worker, task, consent and recovery tests plus the same scoped briefs|
|3. Repeated audit refusal|Check the existing attempt record in train.py before duplicate scratch work|A new audit must wake the lane. Halve two redundant checkouts to one|test_runner and test_close_gates|
|4. Misattributed usage|Share project folder reads in cost.py and flowreport.py. Match paid readings once in second.py and measure.py|Keep unknown amounts unknown. Zero sibling tokens or duplicate receipts|Cost, flow, second-reader and measure fixtures|
|5. Broken command persistence|Use escaped arrays for two fields in core.py and remove destructive prompt rewriting in serve.py. Add targeted sections in cli.py|One cold metadata rebuild. Zero green records for a known no-test result after reload|test_core, test_runner and surrounding gates|
|6. Overstated local quality|In scripts/sampo_repair_trial.py compare the same task using a typed field and gate positive scores on the remaining declared class methods|More evaluation time. Reject every known false pass without more inference|Pinned reference, deliberate failure, skip and frozen local candidates|

The target is one durable assignment per worker and one consistent proof boundary. Keep the current scheduler, consent checks, independent review and final repository tests.

## December 16 UTC · Queue growth and verification work

|Problem|Files and change|Risk and numerical target|Verification|
|---|---|---|---|
|False cache hits|Key run.py and core.py on home inputs once per observed tree|One-time cache misses. Zero reuse after a changed root|Use a real cached assertion, ambient close and shared suite receipts|
|Unbounded repeat filings|Count under the eco.py lock. Pass deferred IDs through concerns.py, steermeter.py and steerrecur.py|Quiet ticks must still drain. At most three new repeat FIXes per pass|Ten-slot exhaustion, closed records, distinct concerns and concurrent ownership|
|Cost of shape checks|Remove the per-row mark lookup in fastmerge.py and walk backward to fill the window|Preserve all 32 eligible candidates, including when newer rows are unrelated|Count scans, compare ordered SHAs and check small-batch timestamps|
|Repeated warning scans|Use a bounded advisory index in lanes.py|Zero full scans on unchanged warm calls. Expire by age and directory change|Time 21 calls, move the clock and corrupt the index|
|Wrong conflict settled|Use fresh HEAD and individual record reads in lanes.py|Zero stale settlements. Leave a changed conflict pending|Inject two concurrent changes and run the settle and revert suites|
|Recurring lane noise and drafts|Use a per-sweep branch listing in lanes.py and a shared refusal handler in train.py|Zero duplicate missing-branch writes and at most three draft calls|Restore a missing branch and supply a corrected changelog|

## December 16 UTC · Verification and queue follow-through

|Order|Change and files|Risk|Target and test|
|---|---|---|---|
|1|Use actual candidate paths and fresh verdicts in lanes.py.|An unknown path could be admitted.|Two unrelated blocks and three stale releases to zero. Test ordinary and stacked merges including a late change.|
|2|Classify lock waits in train.py and recheck each command in cli.py.|A checked criterion may be red now.|Release one transient hold. Reject the two paths to false completion in test_close_gates.|
|3|Replace per-path temporary index work in core.py with one NUL-delimited operation.|Wrong proof tree on unusual names.|Under 1 s on both revisions and identical hashes. Check the real index is unchanged.|
|4|Reuse bounded work in serve.py and keep waiting lanes eligible.|Duplicate assignment or missed work.|Two bookings for two slots and one archive scan for four adoptions. Test contention, expiry, late discovery and partial retries.|
|5|Port checked pieces from abandoned branches. Keep older broad edits separate.|Stale assumptions, repeated alerts or misleading proof.|One archive scan, five repeat attempts at most, zero model calls for a whole status question. Run replay and hook tests after integration.|

The scheduling and verification fixes use the existing queue, task format and gates. Remove redundant Ruff coverage and repeated Git calculations. Continue to run general rules when a dependency is unknown.

## December 16 UTC · Addressing the real close failures

|Priority|Problem, change and files|Risk and check|Target|
|---|---|---|---|
|1|Avoid repeated slow linked checks in cli.py, retaining quick flake confirmation.|A failed retry could mask a named failure. Test both errors and successful recovery in test_close_affected.|Two slow attempts to one, both quick attempts recorded.|
|2|Share runner coverage validation and honor a zero front-gate override in train.py and cli.py.|Accidental skip of pending live checks. Use explicit pending and mixed-runner cases.|One silent omission to zero.|
|3|Index source stems once and handle annotated imports in map.py.|Incorrect links on aliases or short names. Compare ordered results and replay affected commits.|Under 10,000 stem calls and zero malformed names.|
|4|Repair the prompt inventory, rival cost fixture and moved-state proof in three test files.|Weakening trust or spending evidence. Assert both identifiers, the reviewed sender and full-record trust only on the original state.|Four failures to zero.|
|5|Reuse identical ASTs in wired.py while recomputing changed modules.|A changed re-export could hide a path. Invalidate derived edges when names change and compare a complete real scan.|Below the existing 30 s guard with the same rows.|

## December 16 UTC · Verified queue and branch work

|Order|Problem and change|Risk and measurable check|
|---|---|---|
|1|In lanes.py, cli.py and hooks.py, collapse duplicate misses, refuse ambiguous record resets and avoid equal task writes.|Losing a real miss or an event. Keep both genuine T-5841 misses, change zero records on collisions, and preserve transitions and notes.|
|2|In commitments.py persist lock-delayed measurements and reuse the close parser for hosted work.|Stale or duplicate credit. One append after replay, zero credit for failed, empty or quoted checks.|
|3|Repair isolated state in test_lanes.py, and account for the test-only environment list in rules.py.|Masking a production defect. Reproduce all seven writes in isolation, check the parent remains empty, then run both rule inventory classes.|
|4|Use the existing map-links convention in six Smith subprocess modules. Keep rule detection, history, imports and full runs intact.|Coverage gaps. Rebuild a real map. Require 6 of 6 on each primary dependency and zero on an unrelated file via the rule and map paths. Run every scoped module.|
|5|In hooks.py bound unassigned findings at the established logging cap. In fixes.py restrict learned advice to the failing program.|Lost detail or unrelated advice. Flag clipping, preserve full clean lens counts, reject three cross-program cases and keep taught advice.|

No new scheduler or separate task database is necessary for these changes. Remove redundant state writes, competing evidence parsers and global selection of the six scoped modules.

## December 16 UTC · Delivery and repeated work

|Priority|Problem and action|Files|Risk and guard|Expected result and check|
|---|---|---|---|---|
|1|A repeated age or log line creates repeated disk writes. Compare the diagnosis and append ordered groups.|serve.py, friction.py, core.py|Reset on new activity, changed lane, reason or blocker. Preserve capped ticket ownership.|At least 50% fewer replayed park writes and one save for 25 instances. Run SchedulerFlow and FailureLogBatch.|
|2|A missing program after a long test run wastes a whole pass. Check the literal executable first.|cli.py, test_close_affected.py, state_write_pins.json|Leave unknown shell syntax to the shell. A missing runner leaves the task open.|Zero Python launches in the missing-runner fixture. Run CloseSized and StateWriteInventory.|
|3|Unrelated test imports expand every close. Limit proven cases and audit hidden methods.|cli.py, test_lanes.py, test_train.py, scripts/sampo_test_audit.py|Keep fallback modules and transitive classes. Avoid broad filters.|At least 25% fewer worker seconds on the T-11985 replay. Require zero tests left unrun.|
|4|Rebased scopes, concurrent closes and ownership races misapply proof. Recheck the exact contract before publication.|train.py, serve.py, fastmerge.py, eco.py, rune.py|More refusals when a sibling moves. Retain every failed lane ID.|No stale green or unrelated closure in the concurrent and quoted-key fixtures.|
|5|Batching can hide missing steps or check files. Split per member and verify each input twice when needed.|lanes.py, cli.py, core.py, serve.py, scripts/sampo_queue_checks.py|Decline ambiguous splits. Group only rediscovered test IDs.|All four criteria and steps retained once. At least 30% fewer duplicate method executions in the merged cohort.|

The diagnostic shares discovery and execution on one tree. It has no task mutation or acceptance path. Keep a separate final gate per task until shared results can be bound to the same tree, inputs, deadline, filters and required checks.

## December 16 UTC · Closing already merged work

|Priority and issue|Change and files|Risk|Target and check|
|---|---|---|---|
|1. Repeated acceptance demand|Share discovery and exact returned method IDs in scripts/sampo_queue_checks.py. Keep the signed close separate.|Incorrectly sharing different commands|Remove over 4,000 repeated matches and require zero omitted selected methods.|
|2. Small jobs wait behind busy workers|Share admission time in workers.py and tests/run.py. Remove the fresh local wait allowance.|A denied job could be misreported as failed|200 ms maximum in the synthetic case. SmallRunWait, MemoryGate and DeadlineIsNotFailure must distinguish incomplete from red.|
|3. Unneeded speculative checkout|Use the current parent index in draft.py. Remove the full working copy and refuse failed publication.|Unexpected tree changes|Reduce median preparation by at least 90%, confirm identical parent tree and one added plan.|
|4. Stale audit at close|Use the publication lock in cli.py and train.py only during short final reads and publication.|Excessive serialization|Zero false stale audits across 21 lanes under a widened race, preserve external edit refusal.|
|5. Misleading builder comparison|Single archived event join in cost.py, localruns.py and outcomes.py. Reuse the same brief list.|Unknown history scored as a pass|Explicit unknown count and over 4,000 observed finishes. BuilderParity and LocalParity plus snapshot totals.|
|6. Incomplete model actions|Keep cut responses out of Smith history and parse only a complete action in smith.py.|Discard useful partial text|Zero dispatches from incomplete actions and every turn charged in test_smith_cut.|

## December 16 UTC · Recovered work in priority order

|Problem|Change and files|Risk|Target and check|
|---|---|---|---|
|Unnecessary model repair turns|Normalize unambiguous Smith plan labels, keep only paired thinking comparisons and check finding locations in smith.py.|Accept a mistaken plan or discard a real finding|One response for the simple PERF case, no default from an unmatched pair. Run test_smith_plan_alias, test_smith_armdefault and test_exam_smith_findings.|
|Premature failure or excluded model|Reuse bounded search and the existing route and approved job in smith.py, models.py and modelcard.py. Remove a second unclassified entry.|More calls or accidental fallback|One bounded recovery in the scripted early failure and zero attempts on excluded planners. Run test_code.Search, test_models and test_modelcard.|
|Duplicate priority or stranded handback|Keep one writer and consume its exact request at spawn in serve.py. Preserve existing launch ceilings.|Lose a concurrent replacement|Zero second launches on the same request in both paths. Run test_fm_run and test_serve.ParallelStart.|
|Unconfirmed evidence or pin state|Verify launch ownership in cli.py and finish a pending ledger suffix in control.py. Match it in watchdog.py.|Wrong attribution after a crash|Zero forged receipts accepted and exactly one completed row on retry. Run test_evidence_tree, test_control and test_watchdog.|
|Repeated diagnostics and broken acceptance|Share failure reading in core.py, release.py and train.py. Check missing modules, warn about broad filters and separate typed instructions in core.py and cli.py.|Over-reject dynamic tests or weaken proof|Zero launches for the missing-module fixture and zero false exclusions in the snapshot. Run test_first_failures, test_approval and test_task.|

## December 16 UTC · Queue and history pass

The estimates below are bounded targets for this pass. Validation uses the original Sampo snapshot and isolated checks.

|Priority and problem|Change and files|Risk and test|Target|
|---|---|---|---|
|1. Repeated verification and stale branch work|Use exact file transitions in scripts/sampo_lanes.py and restore the affected tests|A revert can invalidate a fix. Check later changes and scripts/test_sampo_lanes.py before any merge|Avoid replaying 13 duplicate refs and resolve at least 40 checks|
|2. False retries and unreliable intake checks|Correct lanepilot, watchdog, train, core, lanes and pilotsig|A true fault might vanish. Test new tips, legacy failures, new proof and external settings|Keep one event per repeated tip and zero leaked launch overrides in three fixtures|
|3. Repeated setup|Admit bounded, overlapping small tasks in serve and lanes, keep a proof per member|Incorrect grouping or credit. Use test_run_batch with mutation, staged changes and drift|Two starts become one in the eligible fixture|
|4. Context and ownership|Limit callcards outlines, preserve the worker's scope and add planner cases in Smith|False red or truncated evidence. Use test_card_substitution and test_smith_planned_tests|At most 24,000 bytes per outline, one call on two reads, zero accepted pre-green cases|
|5. Model sizing|Probe and compare through models and smaller, save compact measurements in state|GPU contention, false comparison or unwanted model creation. Test the lease, fake server, fake creator and window|At most one generation per probe and zero model creations after the first excessive loss|
|6. Missed stalls and misleading status|Use selfcheck, steward_stall, holdscore, measure, board, watch and the terminal map|False positives, unwanted tidy or a partial count. Test damaged state, relaunch and clipping|No duplicate launch in simultaneous sweeps and all 41 observed calls counted despite 16 visible links|

Remove the redundant nice shell layer, multiple readings of active briefs, duplicate probe submissions and repeated full-file reads. Keep the existing train and one owner per real task. A second writer is unnecessary for a matched prefix comparison.

## December 16 UTC · Queue, call cost and coordination

|Priority and issue|Change and files|Risk|Numeric target and check|
|---|---|---|---|
|1. Overlapping checks hid progress|Widen explicit discovery in scripts/sampo_queue_checks.py and share exact method selections|Missing prose requirements|Zero excluded valid selections and one execution per unique method in the diagnostic|
|2. Unnecessary hook and selector work|Single decode in hooks.py, conservative links and red replay in selection and train modules|Dropping a required duty or test|Four decodes to one, no lost red in test_post_lean, test_affected_narrow_links and test_select_backtest|
|3. Invisible repeated cost|proccpu.py, cpuforecast.py, tests/run.py, native binary and CPU budgets|Measurement overhead or charging a child twice|Count both attempts, hold on a second spawn overrun, require observed data for the 10% projection|
|4. Duplicate or incompatible calls|models.py, smith.py, steward_retrain.py, callcards.py, cardgap.py and cardrender.py|Automatic spend or optimistic promotion|Zero incompatible or automatically paid calls in routing fixtures, two required render checks, no unpaired promotions|
|5. Lost coordination|bus.py, hooks.py, handover.py, serve.py and cli.py|False receipt or orphaned note|Zero receipts from a failed launch, uptake tested with blocked siblings and save faults|
|6. Review quality and host pressure|council.py, councilrisk.py and smith.py|Extra tokens, correlated votes and memory growth|At most four votes, no risky step over a split, no extra model call under 8 GiB available. Test a second set of 32 judgments before adopting a prompt|

Retain the existing guard and independent proof path. Remove duplicated JSON work, repeated selector scans and hidden extra sampling. Do not promote larger pools on scripted results.

## December 16 UTC · Backlog throughput checks

|Order|Problem and scope|Expected change|Risk and verification|
|---|---|---|---|
|1|Prevent a repeat drain from serving only the first declined card. Change cardauthor.py and retain original request keys.|Two eligible items receive one attempt each.|An intentional later retry must remain possible. Check persisted requests, prompt clipping and caps.|
|2|Protect held batch members in foldpage.py, foldapply.py and foldpropose.py. Share state counts with cli.py.|Remove up to 925 duplicate standalone entries and avoid a redundant full scan when nothing reopened.|Missing hosts could hide work. Test release on dropped and absent hosts. Compare the entire copied queue twice.|
|3|Replace all-pairs intersections with a per-request index in recall.py.|Reduce the 1,687-title batch by at least 50% with zero changed outputs.|Common terms and ties can change quality. Compare all outputs and eight subsamples, including frozen exclusions.|
|4|Bind built moves to a current review in foldcheck.py and foldapply.py.|Zero successful unreviewed or stale drops in the fixtures.|Old reviews require another check. Test document drift, contract changes and an edit during application.|
|5|Keep ordered Smith work in existing capture, run and verification paths. Check budgets, labels, hooks, closure and model routing on the integrated tree.|Two verified dependent tasks in one request. Zero continuation on invalid proof. One shared attempt limit.|Run a scripted sequence and the negative cases without enabling live models. Do not infer quality lift from a scripted adapter.|
