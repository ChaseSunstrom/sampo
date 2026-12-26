# Sampo milestones

## December 22 at 09:25 UTC · Next three milestones

1. **Remove redundant checks.** Test the ordinary green commit
   fix on the release candidate. Require zero old quick merges
   selected on the recorded graph and successful detection of a
   later quick merge. Preserve forced and uncertain checks.
2. **Prove the full request.** Match every assignment and folded
   ID to its disposition. Verify active requirements against the
   production path and independent checks. A missing part or
   stale return keeps that task open.
3. **Measure unattended delivery.** After the combined checks
   pass and holds clear, verify one metered worker task and run
   for 24 hours. Compare throughput, tail latency, retries,
   stalls and cost with [the baseline](BASELINE.md). Require
   zero false completions. Expand only after measuring capacity
   against 20.83 verified deliveries per hour.

## December 22 at 04:30 UTC · Release and worker validation

Start with 15 verified deliveries per day. Keep all failures of the
combined check in scope until their cause and affected revision are
known. Verify that a live replacement worker holds its slot through
a stale return, that one requested reviewer means one reviewer and
that automatic observations cannot refill the inbox. Then complete
a worker task with independent acceptance evidence and linked usage.
Follow that with one unattended day after release. The [current
report](../REPORT.md) gives the measurements and rollback order.

## December 22 at 03:18 UTC · Release checkpoints

Use the latest 17 verified deliveries per day as a comparison.
Trunk was `1312dfac16`. The implementation work on staging
needs a combined check before release.

1. Test the integrated merge and replay the six worker cases.
   Require a clean result and preserve each unresolved item.
2. Recover a current worker return with explicit acceptance
   criteria, independent checks and linked usage. Check that
   usage resets, busy reviews and stale check results keep
   their separate retry rules.
3. After restart is authorized, sustain a full unattended day
   without a false close, a fourth identical attempt or a
   silent timeout. Report the gap to 500 unique deliveries
   and the cost per verified result on fully metered samples.

## December 22 · Release order

Use the three milestones below with 18 verified tasks as the latest
daily observation and e318040c57 as the observed trunk. Rebuild the
first gate on the final staging tree including later fleet merges.
Stop on an incomplete release, an extra unchanged attempt or a false
close. One recovered task must carry both verification and usage.
Only then measure the authorized unattended day against the target
of 20.83 unique verified tasks per hour.

## December 21 at 23:32 UTC · Updated release criteria

Keep the three milestones below. Use 19 verified deliveries as the
newer daily comparison. For the first landing exercise the three
recovered returns against their actual parent, including cache expiry
and an interrupted run. For the second require both worker budget paths
and a replan at the third matching stop. For the third collect the
inclusive tool timing series, six timeout controls and coverage of all
delivered task IDs. Continue to evaluate model routing separately with
the [held-out workload](LOCAL_EVAL.md).

## December 21 at 23:00 UTC · Next three testable milestones

1. **Release the checked branch set.** The integration lead starts at
   531da43746 with four branches and the release repairs. Require zero
   failed classes, independent review and a fresh destination receipt.
   Split the first failure and retain other receipts for their exact
   trees. This unlocks measured recovery.
2. **Verify one recovery end to end.** The builder lead selects one
   preserved return, reproduces its failure and proves a changed attempt.
   Exercise the mixed Git merge fixture, portable card suite and matched
   builder usage. Require one verified land, no duplicate credit and no
   unexplained spend. Leave relays disabled. Revert any port that accepts
   incorrect results or hides an edit. This unlocks unattended observation.
3. **Measure an unattended day.** Operations starts after release and
   restart clearance. Require 24 hours with zero false closes, no fourth
   identical attempt, no unresolved stalls and complete usage attribution.
   Stop on a violation or persistent resource pressure. Compare unique
   verified output to 20 per day and the 500-per-day objective, with
   separate launch cohorts. Increase parallelism only after measuring
   the slowest stage. A shorter test cannot establish this milestone.

## December 21 at 22:00 UTC · Next three releases

1. **Verified release and closure.** The integration lead starts with
   the combined release verdict. Check the review and evidence fixes on
   the actual candidate. Require zero unexplained errors, no credit on a
   stale tree and a fresh complete destination check. On failure preserve
   individual results and separate the first bad change.
2. **One measured recovery.** The builder lead starts from a preserved
   Sampo return. Reproduce the missing check, verify a changed attempt,
   match usage through review and landing, then resume once without
   duplicate credit. Any false close or unpriced attempt prevents a
   cost comparison. Stop on the third unchanged failure.
3. **One unattended day.** The operations lead starts after the above
   checks and restart clearance. Compare against the two 22:00 UTC
   windows with the same verified delivery definition. Track actual
   spend, errors, stalls and foreground pressure. The threshold is 500
   distinct verified deliveries in 24 hours with no false closes.
   Pause on lost work, uncontrolled retries or sustained resource
   pressure and preserve completed receipts.

## December 21 at 18:37 UTC · Next three independently testable releases

1. **Finish the release and reduce repeated checks.** Keep the native check and
   the trunk check sequential. The 230 changes passed the former and landed.
   Require the latter on the changelog revision before the next run. Validate
   the 54 and then the later follow-up on their own trees. Preserve the 21-lane
   outcome with at most 1,285 Git starts in the isolated landing. Track red
   classes, retries and omitted tests independently.
2. **Prove one complete delivery.** With supervised operation resumed, track
   one owned Sampo task with runnable criteria and a spending limit. Measure
   start, model usage, proof, review, landing and verified close. Check that
   resuming the same task does not create another credit. Stop on lost work,
   duplicate delivery or the third repeated failure.
3. **Measure a full day.** Compare 24 hours of unattended operation with the
   supervised windows. Publish unique verified closes, tails, errors, stalls,
   retries, tokens and actual spend. Require at least 500 independently verified
   deliveries in the day before claiming that capacity. Discontinue a trial that
   marks unfinished work complete or creates sustained memory pressure.

## December 21 at 03:35 UTC · Release criteria for the next three milestones

At 06:45 UTC the first milestone still needed both release verdicts. Two interrupted transfers on the corrected private path resumed after commits 1 and 36 and reproduced all 36 commits without a duplicate or orphaned record. Require the same result after transfer changes. Use the same control and 26 reversal obligations as T-6673 to time a complete proof. A faster single reversal does not establish the five-minute target.

1. **Reliable verification.** The integration owner starts from the corrected gate and individually reviewed bundles. Require a fresh full pass on the exact destination, no known flakes in that run, and a sub-30-minute full test at normal capacity. A single flaky reversal must never close a task. Roll back only the offending group if a control fails. The capped private run measures correctness under isolation, not full machine speed.
2. **One supervised delivery.** Once the operator authorizes resumption, the operations owner follows one Sampo task through review, integration and independent proof. Require a close under five minutes, no lost task after a restart and correct billing coverage before comparing costs. Stop and preserve receipts on a false close or duplicate start.
3. **An unattended day.** After the canary, the evaluation owner measures 24 consecutive hours. Require 500 unique verified deliveries, a lower cost per landed lane on equal accounting coverage, and no false completions, persistent stalls or repeated failures past the third occurrence. Preserve the prior settings and stop on a failed quality check or resource pressure. The reported seven-day cost of $18.67 per landed lane needs reconciliation with the same accounting view on the later day.

## December 21 · From the integrated changes to verified capacity

1. **Verify and release.** The integration owner runs the existing full check on the merged source with foreground capacity restored, followed by the six pending finishes in [the handoff](../HANDOFF.md). Require a clean verdict for the exact tree and a proof for each close. One failure holds the affected work. Keep the launcher paused during diagnosis. Revert only the responsible change after reproducing it in isolation.
2. **Prove one complete delivery.** Once the release and restart conditions hold, the operations owner admits one bounded Sampo task. Require an owner, runnable acceptance, a reviewed exact tip, one successful gate, one verified credit and a resumable checkpoint. A false close, lost edit or repeat beyond the limit ends the canary. Preserve the evidence and return to the hold.
3. **Measure an unattended day.** After the canary, the evaluation owner measures 24 continuous hours. Compare unique verified deliveries, p50/p95, errors, retries, stalls, tokens and cost against [the baseline](BASELINE.md). Test the distribution policy separately using three alternating matched pairs with and without workers. Report each result. A target of 500 verified tasks requires 20.83 per hour. Stop on false credit or sustained resource pressure and restore the last proven admission settings.

## December 20 at 23:45 UTC · Proof scheduling passed the controlled trial

1. **Release proof scheduling.** The integration owner should take the timer and reviewed scheduling changes together after the full check. The private ten-pair trial below exceeded the 20% median CPU target. Keep the live release open until real closes on the selected tree retain the same test set, prove the same changes and save time. Undo the scheduling patches newest first if verdicts change or CPU rises. Retain the timer.
2. **Make intake reliable.** After release of the hold, the operator runs one supervised builder and merge. Require a review receipt, no lost request, no duplicate start or split batch member, and one verified result. Test recommendation cycles over a restart. Repeat the three-failure launch hold and malformed planning history cases with a disposable launcher first. Verify all original requirements for a consolidated task before counting its delivery. Pause starts and reconcile by ID on any mismatch.
3. **Measure unattended capacity.** After the supervised trial passes, the evaluation owner runs a full day with unique verified results, service times, resource pressure, local model quality, retries, tokens and cost. Stop on false completion, a third identical failure or sustained pressure. Resume only after a changed input. The target remains 500 verified results per day.

### First milestone evidence

Private commit `76089ca39f` used native `plugin/tests/run.py -j 1`, five fixed classes in `test_callcards`, isolated state, disabled result reuse and a frozen set of job estimates from a green control. Two edits per class were tested under both orders. The first arm alternated. The preference came from synthetic `test_callcards -k CLASS --deadline 850` criteria. These model precise checked criteria. The actual tool briefs generally name the whole module. CPU is the sum of user and system time for the child processes. A passing first run and a passing restored run surround the trials.

| Change | CPU s ordinary → priority | Wall s ordinary → priority |
|---|---:|---:|
| Outline byte order mark | 9.10 → 5.39 | 12.90 → 6.45 |
| Range snapped to an earlier definition | 10.44 → 6.82 | 12.47 → 7.86 |
| Wrapped attribute line | 8.46 → 4.43 | 11.77 → 5.83 |
| Boolean accepted as conflict number | 10.38 → 3.70 | 14.45 → 4.61 |
| Missing version validation | 6.83 → 6.87 | 9.59 → 10.41 |
| Outline identifier spelling | 9.48 → 3.94 | 14.56 → 5.29 |
| Range overrun | 7.11 → 4.61 | 11.05 → 6.92 |
| Omitted standalone tests | 8.25 → 4.08 | 11.47 → 5.50 |
| Reordered conflicts | 10.63 → 4.17 | 14.76 → 5.06 |
| Stale conflict recovery advice | 7.01 → 6.63 | 9.45 → 9.12 |
| Wrong class first, same version defect | 6.73 → 8.24 | 9.40 → 11.35 |
| Absent class, same wrapped attribute | 8.49 → 8.13 | 11.79 → 11.54 |
| Harmless comment, both green | 9.36 → 9.74 | 13.29 → 13.48 |

All 28 selections had the identical five jobs. The runner stopped after the same expected class failed twice in all 24 failing runs. It never counted either passing comment as proof. Among the first ten pairs, median savings computed per pair were 44.18% CPU and 50.22% elapsed. Totals were 87.70 → 50.66 CPU seconds and 122.47 → 67.07 wall seconds. A wrong hint cost 22.42% more CPU. The experiment cannot predict queue-wide yield, multi-slot results or how often a hint matches an actual failure. See `series-228/paired.py` and `records/paired228/{results.jsonl,frozen.json,log}` under that same private root.

## December 20 at 21:00 UTC · Next three milestones

| Ship independently | Entry, workload and owner | Exit, rollback and next step |
|---|---|---|
| 1. Measured proof search | Integration owner takes the reviewed subset at one pinned tree. Compare the scheduling pair and proof timing with the original order on the same reversals. Retain green controls, survivors and unrelated failures. | Require identical job sets, no false proofs and at least 20% lower median CPU for targeted failures over ten paired examples. Reverse the scheduling pair on a mismatch. Keep the timer for diagnosis. |
| 2. Reliable inbox review | After release of the hold, operations exercises one planner on a supervised task. Track oldest independent request, new arrivals, busy assignments and stale returns. Separately test reciprocal recommendations across a restart. | Require a receipt for every review, zero disappearing requests, no reassignment of a batch member, no double starts and one reviewed delivery. Pause admission on a mismatch and reconcile by exact ID. |
| 3. Unattended capacity | After the supervised builder and train pass, the evaluation owner runs a full day. Record unique verified deliveries, compute cost, tool failures and model usage at every stage. Run the blind local comparison in the evaluation plan separately. | Stop on a false close, third identical failure without escalation or sustained resource pressure. Resume only on a changed input after diagnosis. Compare measured throughput with 500 per day. Expand concurrency only if headroom and yield support it. |

A 51.5% wall saving in one paired mutation run supplies one example for milestone 1. It leaves nine more examples and a full integration gate outstanding.

## December 20 at 19:46 UTC · Next three milestones

| Milestone and owner | Entry and acceptance | Stop and recovery |
|---|---|---|
| Release and close the verified work · integration owner | Start at the reviewed Factory record. Require a full green run, zero missing classes and a result for each of the four linked closes and all 17 older tasks. Report verified deliveries and written blockers separately. | On a changed tree, omitted class or unsupported proof, preserve the logs, repair the cause and rerun that gate. |
| One supervised builder and a reviewed train · operations | After explicit release, run T-14705 with T-14706. Require a bounded launch, clean process return and both retry cases. Refresh branch tips and verify two eligible returns on one integration tree. | On any stale return, duplicate worker, false proof or sustained resource pressure, stop dispatch and retain the lane. |
| A measured day · operations and evaluation | After a clean supervised trial, run 24 hours with full token and cost accounting. Report unique verified deliveries against 500, step percentiles, spend per delivery, errors, retries and stalls. Compare assisted and direct model results on held-out tasks before changing routing. | Stop on a false close, a third identical failure or resource pressure. Restore the previous route and concurrency. Publish missing coverage and the limiting stage. |

## December 19 UTC · Next three milestones after isolated tests

| Milestone | Entry and owner | Workload and exit | Stop or rollback |
|---|---|---|---|
| Shared verification | Integration owner, current native run terminated and inspected | Port reviewed changes onto the current base. Run the cross-process lock test, strict train tests including altered evidence, actual UI plugin checks, full uncached suite and six diagnostics. Require one shared slot for the paired processes, no failed or omitted classes, all required modules proven, stable inputs and successful controller exit. | Drain runners, isolate any failed patch and use its [rollback](../DECISIONS.md). Preserve the last green build. |
| Deliver two tasks and test one supervised hour | Lead and verifier, release accepted and task inputs refreshed | Recompute T-10858 and T-11758 or select two genuinely ready tasks. Use a single fresh train when eligible. Run every remaining module and non-Python gate. Require two distinct receipts, zero false closes, measured duplicate CPU cost and a clean supervised hour at the established safe width. | Hold dispatch on pressure, missing checks or a repeated failure at the three-attempt limit. Preserve receipts and escalate the failing task. |
| Validate sustained delivery | Operations owner, clean supervised trial and restart released | Measure a full 24 hours without intervention. Report independent verified IDs, starts, step p50/p95, queue ages, tokens, spend, repeated errors and stalls. Reach 500 verified deliveries at the measured cost and quality or report the shortfall and limiting stage. | Stop on false completion, repeated failures past the limit or sustained pressure. Return to the last supervised width. |

Start with the [latest report](../REPORT.md) and [unresolved checks](../GAPS.md). The older milestone labels below describe the local build at the time.

## December 19 UTC · Earlier local integration on 909833ee8c

The [current report](../REPORT.md) records the full test verdict and separate live diagnostic recheck. The suite was green with partial coverage and the original controller detected drift. Individual verification is next. Keep the project hold.

For T-10858 and T-11758 the measurable opportunity is 449 overlapping files out of 956 selections. Before changing the verifier, confirm actual repeated executions and their cost. A useful result would preserve two independent complete task proofs with at most 507 distinct files selected on unchanged inputs. Require separate negative controls for a missing criterion, a changed task, a stale branch, a later failure, a failed UI stage, a missing run record and a changed external input. Retain the existing proof path on any mismatch. Run the individual checks directly when no current proof is reusable. The supervised and unattended milestones below still depend on actual verified deliveries.

## December 19 UTC · Delivery after the local integration

The design still requires scoped ownership, testable work and independent evidence. Use the [recovery report](../REPORT.md) for the release verdict and [evaluation notes](LOCAL_EVAL.md) for routing restrictions.

| Milestone | Entry and owner | Workload and exit | Rollback trigger and next dependency |
|---|---|---|---|
| Local integration | Integration lead, checked queue candidate and known baseline | Land state isolation, guided reads and usage reporting with focused tests. Require a fresh complete suite and six diagnostics for release. | On any red keep dispatch held and isolate the failing change using [the decisions](../DECISIONS.md). Green permits task verification. |
| Individual verification | Verifier, integrated green and clean current inputs | T-10858 first, T-11758 next. Recompute exact scope, test with private state and obtain two real, strongly verified closes. Review T-4881 independently. | Any missing check or manifest change stops the batch. Keep earlier evidence and the remaining tasks open. This unlocks the worker trial. |
| One worker for one hour | Operations lead, isolated route first passes the independent judge and teardown | One named Sampo contract at a time with a known cost ceiling. Require at least one attributable verified result, complete usage evidence and no false closes. | A failed return, pressure, third identical failure or route change stops the worker. Restore the pause before considering another route. Success permits the day test. |
| Unattended day | Operations and verification leads, successful supervised hour | Observe 24 continuous hours. Reconcile starts to unique verified closes and record token, latency, error, retry and pressure distributions. Require no unhandled stalls, repeats beyond the bound or false closes. | On any violation stop admission, save receipts and replay the failure privately. Only passing runs inform increases in concurrency. |

The 500-per-day target requires 20.83 verified deliveries per hour. A 66-minute release would have to cover at least 23 such deliveries even with perfect yield, continuous utilization and no other bottleneck. Neither a returned branch nor an administrative close counts toward this target.

## December 19 UTC · From the verified queue candidate to measured delivery

1. **Release and integrate.** Integration owner. Enter with the exact b447839975 pass, optional independently checked follow-ups and a green primary. Require the private local edit to pass all eight checks with no live side effects. Publish the checked revision, run the complete uncached suite plus six diagnostics and reconcile each real obligation. Restore the held state on a failure. Revert the responsible commit on a branch as described in [the decisions](../DECISIONS.md).
2. **One supervised worker.** Operations owner. After release, confirm the permitted local route and one Sampo contract with an owner and tests. Observe one hour, with zero false closes, orphaned children, over-limit retries or unplanned expenditure. Retain the current operator settings. Stop the worker on pressure or a broken invariant.
3. **One unattended day.** Operations and verification owners. After the supervised sample, count distinct verified deliveries by both launch and close cohort for 24 hours. Report latency, errors, retry counts, stalls, token coverage, actual cost and resource headroom. Hold on a false close, unexplained stall, resource stop or fourth identical attempt. Compare a wider worker setting only with measured headroom. Keep 500 per day as a target until measured.

## December 19 UTC · Verification and costs

Keep milestones 1–4 below in order. The next three after the protected release are the isolated trial, supervised integration of proven tasks and one unattended day. Track scheduler throughput and real limits separately from fixture CPU. The integration owner must also check test selection on landed affected trains. Collect a 28-day baseline using train.selection_summary with counts of measured and unmeasured outcomes. Record missing verdicts and incomplete selector lists. Withhold learned test selection until independent coverage and failure attribution are established. If the instrument changes the gate, remove it and keep the original checks.

## December 18 UTC · After the machine restart

The 3750 checkpoint shipped. The full run on 542f0709f4 exposed eight failures. This sequence supersedes the earlier two-worker start and keeps the single publisher and independent checks in [the fix plan](FIX_PLAN.md).

1. The integration owner verifies 1ff3ab19e6. Require fresh native preflight, the complete uncached suite and all six T-10858 checks on the exact revision. A resource stop is inconclusive. On red isolate the failed class, correct only the blocker and run a fresh check. This unlocks one trial.
2. The evaluation owner gives one private local worker a failing Sampo scoring case, no credentials or external network, and an immutable grader. Require a passing independent result, preserved tests, exact model identity and bounded resource use. Withhold expansion on a bad edit, three repeated failures or a pressure breach. Discard only the private trial process on stop, keep its evidence and repair the first failed step.
3. The integration owner checks existing landed work against the actual criteria, then tests a batch with distinct owners and fresh reviews. Require zero false closes, a rollback drill and a verified result for every claimed success. A changed tip expires its review. Split on red and leave unaffected tasks available. Retain the prior published pin until checks pass.
4. Operations measures one supervised hour on Sampo alone before a full unattended day. Begin with one worker and admit a second only after measured margin. Stop dispatch on pressure, false completion, a fourth identical attempt or an unexplained stall. Report unique verified deliveries, cost, coverage and latency per launch cohort. Increase width only if delivery rises without higher error or cost per result. At 500 per day the system must sustain one verification every 172.8 seconds.

## December 18 UTC · Following release 3750

The first release checkpoint has shipped on foreman/build. The next three independently testable steps retain the single publisher and isolated reviewers.

1. Integration owner ships mixed proof reuse and scoped startup. Enter with the 99bb2d70ce pass. Prove retained suffixes on all five recorded commands, no cross-task state writes, and a complete new strict pass. Revert the offending commit on a failing control. This unlocks individual recovery on the new revision.
2. Operations owner runs two fresh controlled workers once route and cost checks pass. Both must stay assigned, within pressure limits, with no new paid or external actions. Require a supervised hour of actual work. Stop immediately on an unsafe effect or false close. Shadow ticks alone cannot pass this milestone.
3. Operations owner measures 24 hours unattended after the supervised hour. Require zero false completions, stalls and uncontrolled retries, and report verified launch cohorts and usage coverage. Stop on the same conditions as the supervised run. Increase capacity only if cost per verified task and headroom support it. Run the paired model tests under the existing evaluation protocol before changing routing.

## December 18 UTC · 14:33 release queue

The repaired branch includes bounded reviewer retries, separate fresh-work and proof-review suggestions, and checks for duplicate closes. Both release failures cleared in 54 isolated tests. The original build remains on hold pending the complete release.

1. **Verified batch delivery.** Integration lead. Pass the combined check, advance one exact tested tree and settle all 45 records with a cold release and every diagnostic. Check linked obligations separately. Close individually proved tasks through native commands and measure distinct deliveries. Preserve pending state and revert the responsible change on regression.
2. **Bounded parallel work.** Operations lead. With verified routing and isolated publication, run two fresh Sampo builders on independent explicit contracts. Compare one against two workers on elapsed time, paid and local usage per verified result, and regressions. Require zero false credit and an hour of supervised work within limits. Reapply the hold on any breach.
3. **Sustained delivery.** Operations and verification leads. Require a complete unattended day without false completions, runaway retries or orphaned jobs. Count verified outcomes once. Compare with 500 per day using the same definitions. Restore the last verified worker width and hold the affected lanes on breach.

## December 18 UTC · Batch readiness at 12:48

The next three milestones below remain in order. The first now includes early source inventories and exact review attribution for history-only joins. Require a green current receipt and a separately verifiable receipt for every credited task. For the second, measure delivery yield after all native checks. A 50-minute cycle needs 18 unique verified tasks, with headroom for retries. For the third, keep the one-day unattended measurement separate from the 500 scripted CLI checks. Regressions in latency, scope, approval or reviewer attribution stop expansion.

## December 18 UTC · Next three after the startup repair

1. **Release the current batch.** Integration lead. With the detached performance check green, require an uncached run plus six diagnostics on one unchanged Git tree. Confirm all 45 pending records and report the 19 linked outcomes independently. Preserve pending state and isolate any red check before a new attempt.
2. **Deliver through the queue.** Queue lead. On green receipts, verify original acceptance through the native close path and run a small independent reviewed train. Measure unique verified completions, elapsed time and total usage. Stop on any incorrect credit or a repeated refusal without new evidence. Revert only the responsible change.
3. **Demonstrate safe autonomous capacity.** Operations lead. After those checks, use a fresh bounded two-worker Sampo canary with recorded routes and costs, then a supervised hour before an unattended day. Restore the project hold on any false close, runaway retry, pressure or scope violation. Compare to 500 verified tasks per 24 hours only with a full-day trace.

## December 18 UTC · After the 10:35 release failure

The cycle correction and interruption controls have reached the local build. The read-only branch ordering and audit snapshot protection have passed focused tests. Three independently testable milestones remain on the critical path.

1. **Pass the release on one fixed build.** The integration lead starts with the seven failing classes then runs the full check and every required extra. Require receipts for all 45 pending records and reconcile the 19 linked obligations separately. Preserve the pending records on a mismatch. Stop on the third identical failure and record the cause before any new attempt.
2. **Demonstrate verified delivery through a train.** With a green build the queue lead rechecks original task evidence and dry runs before native close. Try a bounded train of independent, reviewed Sampo lanes. Compare one- versus multi-lane delivery time. Require zero wrong credits, lost tasks or launches outside scope. On failure hold the affected set and split the batch.
3. **Measure unattended work.** With isolated publishing and verified routing, the operations lead starts two workers on a fixed roster, then observes a supervised hour before a full day. Keep the host model switch unchanged until the conditions in [the gaps](../GAPS.md) are resolved. Stop for a false completion, an uncontrolled third retry, unexpected spend, or sustained memory below 10 GiB available or load above 24. Measure distinct verified results per day and cost, with the blind model comparison in [the local evaluation](LOCAL_EVAL.md).

## December 18 UTC · Recovery sequence after the 07:14 sample

The local build includes verification proof reuse. The repair branch also contains the read-only cycle inspection, reduced concern scans and launch controls. The next three milestones retain the [earlier exit checks](#december-18-utc--delivered-pilot-and-next-three-milestones).

1. **Clear the shared verification backlog.** Integration lead runs the new inventory screen and the original cold suite on one clean commit with the six extra commands. Require current receipts covering all 45 records, zero inferred task credits and no unresolved red. On failure keep the batch pending and reproduce the first failing class in isolation.
2. **Clear the audited cycle and land an independent train.** Queue lead reviews the four prerequisite records in [the lane audit](LANE_REVIEW.md), isolates the two upstream waits and retains all four closure requirements. Exit on an acyclic recheck and one independently verified train with zero duplicate task credits. Restore both wait edges if any requirement goes missing.
3. **Measure a bounded Sampo-only run.** Operations lead checks local availability and the fixed task roster before a two-builder trial. Require no paid fallback, no unowned launch, no workspace escape and no publication by a builder. Stop on the first violation. Run a supervised hour then a full unattended day and compare verified deliveries, resource use and cost. The target remains one verified delivery every 172.8 seconds across the system.

## December 18 UTC · Delivered pilot and next three milestones

The interruption controls and four supervised repairs shipped to the local build. A fresh-contract check is available in scripts/sampo_lanes.py. T-10827 passed native close. Continue the earlier manual candidate list with T-10812, checking its original step evidence and review obligations first. No automatic closure from a green module.

1. Resolve the T-14235 dependency cycle without erasing prerequisites and prove one live train on independently reviewed, eligible Sampo lanes. Inspect the 20 slowest groups in the existing cold receipt first. Require zero lost lanes and zero double credits.
2. Produce a complete, revision-bound release receipt with the original replay inputs, the full suite and all six additional commands. Keep targeted checks for screening. No reduction in required proof based on elapsed time.
3. Prove local-only routing, a fixed set of tasks and isolation from publishing in a two-worker trial. Measure verified output, usage and resource pressure with a supervised hour and then a full uninterrupted day. Stop on any false close, repeated uncontrolled failure or sustained pressure. Compare small and strong models on the same blind tasks before changing the default route.

## December 18 UTC · Train recovery checks through 6a31db13a

Local verification now covers the wiring snapshot, non-code deliverables, signed local capture, workspace redirection and a repeated three-lane train. The three-lane trial passed once and then 12 times in fresh isolated Git repositories. Each train kept both independent tips, held the conflict open and left HEAD unchanged on redelivery in a new process. The repeated set took 131.303 seconds. The permanent regression in test_lane_train and 83 related tests of overlap, restart and recovery passed in 162.330 seconds. These fixture changes count as zero production deliveries. This ships the conflict and duplicate-publication check. Forced exits after the lock, before fast-forward with recorded merge marks and after fast-forward all passed in real temporary Git repositories. Run `python3 plugin/tests/run.py test_lane_train.TrainInterruption`. The fixture cannot establish throughput or real review quality. The next three releases are below.

1. **One production train.** The integration lead starts with the T-13455 dependency reconstruction and current returns. Require exact ownership, independent review and complete original checks on each selected tip. Stop on a duplicate, an unmatched review or a lost independent change. This permits sizing a real batch.
2. **One complete release receipt.** The verifier needs a current candidate and approved Sampo replay overlap. Require an uncached run with all six extra commands. Invalidate on missing evidence or drift. This permits settling eligible pending records.
3. **Measured operation.** The lead compares matched local and strong model trials in planning, repair, review, orchestration and integration. After establishing a bounded route and a single publisher, run a supervised hour before a 24-hour unattended session. Require zero false completions, runaway retries and persistent stalls. Reapply the hold on a breach. Count only verified outcomes and report cost coverage. Use the native evidence and exact commit in [the report](../REPORT.md) before starting another gate.

## December 18 UTC · Local release through fec85cdc27

The integration owner combined all three scoped repairs and the sparse startup fixes. The six original acceptance commands and six negative controls passed. The sparse doctor run met all 16 hook budgets. Retain the stricter wiring, private reporting and duplicate controls unless their focused tests regress. Roll back the affected change using [the decision record](../DECISIONS.md).

The next three milestones below keep their order. Start with the failure and restart controls on an isolated train. In parallel the verifier can validate the approved replay inputs without launching the scheduler. The capacity milestone still requires a fresh cohort of tasks and a full day of observation. The current 41 delayed verified results do not establish an autonomous rate.

## December 17 UTC · Release evidence and next three milestones

**Shipped locally on 9eefbcbfb6.** Exact native proof, bounded reversals and pending-lane retention passed 36,043 cold Python tests and the UI check. Four eligible obligations cleared. The 43 extra-check records require separate evidence. Roll back any path that grants credit on stale or partial results using [the commit register](../DECISIONS.md).

1. **Reproducible train.** The integrator starts with a current return and confirmed ownership. Replay three independent tips, inject one conflict and interrupt after claim and commit. Require both unaffected tips to survive, zero duplicate deliveries and a complete review on each. Revert scheduling on a lost reservation. This unlocks wider batching.
2. **Candidate verification.** The verifier starts with a pinned combined tree, an approved Sampo-only comparison corpus and the original six checks. Require every authorized step and the uncached suite to pass. Revoke the candidate on a changed command, a missing comparison or a skipped test. This unlocks release of genuinely covered records.
3. **Autonomous capacity.** The lead starts after operator release of the hold. Use the blind paired tasks below and a supervised hour before an unattended day. Require zero false closes, unbounded retries or stuck workers. Measure confirmed deliveries per dollar and per day against 500. Restore the last safe model and slot limits on any safety regression. This unlocks evidence-based expansion.

## December 17 UTC · Verification milestone on 2ad6feb877

The clean Python and UI release check passed. All 34 eligible keys reconciled exactly. The verification release is pinned to that revision. The [report](../REPORT.md) records the cold receipt, subsequent changes and narrower evidence. Work can continue during the operational hold.

1. **Finish the next verification release.** The verifier owns the additional checks on the seven subsequent changes. Require a fresh passing full Python and UI receipt on the chosen release revision, exact current proofs for eligible tasks and an isolated Sampo environment for the 43 pending historical records. Reject any inherited result that outlives its inputs.
2. **Land one real train.** The integration lead starts with the 21 returns and the four recovered ranges in [the review](LANE_REVIEW.md). The isolated three-lane test passed. Recover three real disjoint changes, require exact current reviews, inject a failure in a disposable copy, and verify the real combined result. Pause the affected train on duplicate delivery, a surviving writer or missing proof.
3. **Measure model quality and capacity.** The evaluation lead has 500 scripted checks as an operational control. Run the blind model comparisons and supervised hour described below before a full unattended day. Keep concurrency at the proven setting until a wider trial improves verified results per cost without excess memory pressure. Stop on any false completion or runaway retry.

## December 17 UTC · Next three releases

1. **Exact verification and recovery.** Land tested fixes for shared records, safe worker exits, bounded waits and review scheduling. Require one clean cold Python and UI run on the target revision. Reconcile only the original covered obligations. Track the outstanding six-command records separately. Roll back any shared result that survives a changed input, stale record or skipped stage.
2. **One reproducible merge train.** Recover exact returns and the current reviews for three independent changes. Isolate one injected conflict, preserve the other two and verify every criterion on the combined result. Rehearse a crash after claim and after commit. Require zero duplicate deliveries and no stranded reservation. Roll back train scheduling independently if ownership or provenance is lost.
3. **Measured autonomous capacity.** With the hold lifted, run blind direct and assisted trials on the same local model, then a stronger available model, over planning, coding, review, lead decisions and integration. Record median and tail latency, quality, GPU memory, cost, successful outputs and failures. Admit one model at a time until a second improves verified throughput without memory pressure. After an isolated rehearsal and a supervised hour, run 24 hours unattended. Report the measured rate even if it falls short of 500 verified results. Revert routing or concurrency on any false pass, unbounded retry or resource breach.

| Release owner | Entry condition | Evidence that unlocks the next release |
|---|---|---|
| Verification lead | Pinned clean tree and a fresh set of eligible keys. Both previous failing classes passed in the 540-test selection. | Zero failed, skipped or unrun obligations in the release check. Reconcile original keys individually and retain separate held records. |
| Integration lead | Three exact reviewable tips and the verification release. No such group existed at 18:36. | Three tasks in one tested train, one injected failure correctly isolated in a separate rehearsal and zero duplicate credits on restart. |
| Evaluation lead | Reproducible train, isolated workloads and permission to resume. | At least 50 distinct blind cases, cost per verified result, one supervised hour and a full unattended day with zero false completions. Retain the observed output even below target. |

See [the ordered work cards](FIX_PLAN.md) for the first ten actions and acceptance commands.

## December 17 UTC · Delivery after the dashboard fixes

The first local performance increment shipped in 73cff9092f. A stable dashboard sample no longer asks Git about dirty lanes because an unrelated merged lane has an old status. A separate reader must still detect an untracked edit once the snapshot expires. The two regressions and 45 related checks passed.

1. **Verify the current integration.** Pass the full cold Python suite and the real UI checks on one unchanged revision. Verify each receipt in the ledger. Test again after any later change. Run the extra command set for the 43 distinct merge claims only in its authorized environment.
2. **Recover outstanding lane work.** Reconcile claims against the current revision. Start with shared-file proofs and missing returns. For every kept change require original evidence, a passing control, failure on reversal and review at the current tip. Measure waiting time and completed tasks per train.
3. **Test unattended throughput and quality.** After the operational hold, compare identical blind tasks under the same budget. Report verified throughput and actual billable cost with unpriced work separate. Stop on any false positive. Require at least 500 verified deliveries over 24 hours before raising capacity targets.

## December 17 UTC · Work after the joint retest

Local focused checks passed for shared shape verification, bounded planning attempts, recovery of unavailable Git roots, bounded ship waits and activity replay. The prior 1,300 verified records remain attributable to a874365fb3.

1. **Certify the combined changes.** Run all native classes without cache or joining, then the actual UI plugin tests on the same clean revision. Reconcile each original outstanding linked requirement exactly once. Require no credit on the 43 additional obligations without all six checks.
2. **Deliver outstanding work.** Verify recovered tasks through their original checks. Account for all 201 unmerged tips, require explicit review at the actual returned commit and test conflicting changes against intervening work. Preserve failed and held cases in the queue.
3. **Evaluate coding quality and cost.** After the hold ends, run direct and assisted Basalt on identical blind tasks including planning, code and review. Require zero false completions and no fourth identical failure. Track verified results per GPU hour and per dollar. The 500 per day target requires a sustained mean of one verified delivery every 172.8 seconds.

## December 17 UTC · Integration after review recovery

**Shipped locally with focused tests.** The verifier distinguishes insufficient disk space from incorrect code and releases interrupted checks. A resumed review preserves the current assignment and observes one shared failure budget. The lead can read a limited queue and invoke a group of stored criteria. A fresh Python and plugin run can cover the corresponding linked obligations.

1. **Certify the combined revision.** Require a complete uncached native result, real plugin test counts, an unchanged checkout and zero credit for reopened or later requests. Keep six-command records separate.
2. **Recover remaining branches and shared-file changes.** Resolve original requests with current integration tests. Retain every intervening edit. Require a passing control and meaningful failures for the actual changes. Use the original review path for anything awaiting review.
3. **Measure unattended performance.** After the hold ends, compare identical blind cases on Basalt and the existing baseline. Include reported and unpriced usage, correct results per hour, critical defects, retries and peak memory. Require a sustained 500 verified tasks per day before claiming the target.

## December 17 UTC · After certification of a874365fb3

The first certification milestone delivered 1,300 unique records from one verified revision. The 500-case offline orchestration drill had zero false completions. Later integrations need their own proof.

1. **Complete remaining evidence.** Verify the six additional requirements in a Sampo-only environment. Retain each failure and demand a complete passing run for each of the 43 claims.
2. **Recover valuable branch work.** Use handoff causes and stale comparisons to isolate still-needed pieces. Validate the original acceptance tests and review each current tip. Require zero accidental grants or approvals in changed-tip and concurrent-worker tests.
3. **Measure autonomous coding.** After the hold ends, compare direct and assisted models on the same unseen work. Track correct changes per dollar, per day and per GPU hour, including retries. The operational goal is one verified completion per 172.8 seconds averaged over a day.

## December 17 UTC · Reduce repeated work, then measure delivery

**Shipped locally with focused tests.** A close worker releases the publication lock before expensive checks. A sweep recognizes the live strict batch on its actual target. A surviving receipt prefix can be delivered after a crash with fresh work behind it. Unfinished linked checks remain visible. A negative tool search is reused only on a complete, unchanged inventory.

1. **Certify one revision.** Run the uncached whole suite. Compare every eligible record with its original task and proof inputs. Require zero missing classes, duplicate receipts or false completions. Keep supplemental requirements separate.
2. **Recover existing work.** Recheck the original requests, exercise ten further eligible cases, demonstrate a real conflict and later edits in the same files, and require every applicable mutation test to detect its reversal. Keep ambiguous owners and results visible.
3. **Grade unattended work.** After the hold ends, compare planners and builders on blind tasks and record correct results per GPU hour, per dollar and per elapsed day. Count retries and model switches. Require zero false completion or runaway loops. The 500 per day target needs a verified completion every 172.8 seconds on average.

## December 17 UTC · Reuse work before dispatch

**Implemented and tested locally.** Preserve exact proof across a crash during publication. Split failed extra commands from earlier standard-only work, bound shared timeouts, and verify recovered changes against their own history. Keep new concern filings under the shared cap and make the live status reader respect the observation window. A read-only inbox report finds possible matches for review.

1. **Certify the backlog.** Obtain a complete uncached pass on the intended integration revision, then post only receipts with matching inputs and authority. Run all six additional checks in the right scope for the 43 dependent records. Ship when every posted receipt has a matching task, commit, tree, attempt and required commands, with no false completions after an interruption.
2. **Recover mixed history and overlapping returns.** Test T-13699, T-13713 and T-5151 after the subsequent rewrites. Keep a mapping between superseding code and regression cases. Rehearse conflicting returns together, with one isolated publisher. Ship when unrelated edits are never credited and an independently failing result leaves every affected task open. Reconcile at least ten additional genuine requests without dispatching duplicate work.
3. **Measure autonomous throughput and quality.** Use an identical blind set for local planners, builders, reviewers and the stronger control. Compare task acceptance, turns, resident memory, GPU seconds and total cost per verified task. After the hold ends, record a bounded unattended session, then a full rolling day without unbounded retries, skipped proof or ownerless starts. The ultimate 500 verified completions per day require one verified result per 173 seconds on average across the system. Treat that as a target.

## December 17 UTC · Review and recovery milestones

**Shipped locally.** Independent workers can reserve disjoint files before dispatch. A resolver that starts before publication waits once for the claim. Released requests keep their acceptance and verification requirements. A single named change predating the start can be isolated without removing unrelated later insertions. The queue repair is journaled. Two recovered requests passed all 13 of their mutation checks.

1. **Certify the current tree.** Verify all classes uncached inside the regular fence. Keep the count of missing or failed classes explicit. For each eligible descendant run the six additional checks where required. Ship when interruption and resume agree on every receipt, the clean control passes, and reverted and failed controls stay out.
2. **Finish recoverable work first.** Review the 21 returned refs against actual differences, ownership and exact acceptance evidence. Record a disposition for each, including why any were rejected. Add support for multiple independent pre-start patches only after controls for overlapping changes, duplicate patches, later edits and reverted branches pass. Use T-5151 as the first replay. Always keep the full check for ambiguous work.
3. **Measure the cost of verified work.** With a permitted local server, use fixed blind planning, code, review and conflict cases. Measure correct results per GPU-hour and per dollar at increasing concurrency, all retries included. Require zero unverified completions and no unbounded waits before widening admission. Measure an unattended day after the hold ends. The target of 500 strong results per rolling day means one every 172.8 seconds on average.

## December 17 UTC · After separating implementation from final verification

**Delivered locally.** The 35-unit circular wait is gone. The repair preserves the acceptance checks on all 128 original briefs it touched. The release test covers crash recovery, reversal and refusal after later work. New task edits and missing-symbol dependencies are checked against current host ownership. Automated closing now distinguishes partial test runs.

1. **Finish one certified train.** Exercise the current code with the full uncached inventory in the regular fence and the six additional checks. Require a matching receipt for each eligible result and zero duplicate test launches after simulated interruption. Publish the counts with failed, invalidated and held results separated.
2. **Recover existing work before assigning it again.** Reconcile the four released requests and the oldest clean, ownerless or rejected returns against the actual implementation. Keep task-specific proof through a batch and successive review rounds. Test on shared commits, moved files, unrelated changes and a rejected finding. Require zero blanket closures.
3. **Measure routing and sustained output.** Use the same blind coding, lead, review and conflict cases across local-only, assisted and stronger control runs. Compare verified outcomes per dollar and GPU hour, then run a bounded unattended session after the hold is lifted. Use 500 strong completions in a rolling day as a target. Exclude administrative work, ungraded attempts, repeats, late reversals and mock work.

## December 17 UTC · Independent repairs and durable verification

**Shipped locally in this round.** Admit resolvers whose current incoming files do not intersect, release claims when workers exit, recheck at launch and separate fresh review requests from earlier launches. Batch verification can recover the exact extra checks after an early interruption. A proof cannot move to a different task during publication. Exercise these independently with test_lanepilot_trigger.ResolverPaths, test_pilotsig.StallRoot, test_pm_strict_batch, test_pm_behind_checks and scripts/test_sampo_receipts.py. See REPORT.md for the distinction between diagnostic and live results.

1. **Complete a full pass and account for the backlog.** On a stable build, run the standard shape checks and then the uncached inventory in the normal fence. Inspect each failed class separately before any revert. Include six approved supplemental checks where owed. Reconcile the 1,343 records by task, revision and receipt. Count green, still pending, invalidated and reopened separately. Ship when one clean, one invalidated, one reverted and one failed-extra-check control give the expected outcomes and no receipt is lost or duplicated.
2. **Repair the circular wait without losing earlier work.** Of ten outside prerequisites, eight have diagnostic coverage for their named checks, including a twenty-run stress criterion. The model evaluation and upgrade requests still have gaps. Confirm original criteria, current reviews and task evidence before settlement. Preserve all 22 host verification steps, all 228 affected members and the seven hosts with recorded work. Exercise T-5278 and T-5279 together. Require zero cycles and zero lost task IDs in a fresh snapshot before applying a split.
3. **Measure useful work per hardware hour.** Run the same held-out lead, build, review and merge cases on a small local model alone, with Sampo assistance and with a stronger control. Pin the grader and releases. Measure verified first-pass rate, regressions, tokens and latency at one and two workers. Only increase parallelism when accepted work per hour rises and memory stays within limits. Require an uninterrupted production day to evaluate the 500/day objective.

## December 17 UTC · From parallel checks to verified batches

**Verified locally.** Two check slots now reserve distinct work and discard obsolete results. A six-lane contention fixture covered all six lanes once. The crash replay recovered all 1,343 receipts without a duplicated command or receipt. The replay is checked in as scripts/test_sampo_receipts.py. External prerequisites are queryable. The label replay excluded ambiguous targets and the single-label score is withheld. See REPORT.md for fixture sizes and limits.

1. **Prove one cohort on one build.** Lock the source revision before the uncached run. Use the regular test fence, inventory, environment and completion recorder. Exercise one invalidated result, one additional-check failure, one revert and one clean ancestor. Confirm only eligible records advance. Count CPU seconds and verified closures.
2. **Repair the circular queue.** Verify the ten external prerequisites first. Preserve each original requested outcome in the consolidated plan. Exercise a two-member mutual dependency and a split with a held member. Require unchanged numbered evidence, no lost original IDs, an acyclic proposed graph and zero invalidated reviews before applying any split.
3. **Measure whole-pipeline quality.** Run a blind mixed-label duplicate set and a fixed coding, review and lead workload with a local baseline, assisted local model and a stronger control. Pin the grading version and case snapshots. Record regressions, cost and accepted tasks per hour at one and two workers. Require an uninterrupted day and independently checked closures before extrapolating to 500 per day.

## December 17 UTC · After local integration at 5d2e2d0a02

**Delivered locally.** Scheduling notices changed approvals, the verifier avoids repeated setup, background checks need a matching result and the live view shows unmerged refs. The job replay retained all 34,959 test IDs at 54.4% fewer jobs. The representative 53-test run took 17.5% less wall time. The final hook benchmark passed all 16 rows. REPORT.md lists the regression runs.

1. **Finish one shared proof.** Pin the current build and run the uncached suite once in an isolated Sampo environment. Require all six checks for the records that owe them. Recheck ancestry and reversals. Compare the strict standing pass, newly eligible receipts, actual closures, unresolved holds and CPU seconds. Never credit an interrupted or partial result.
2. **Close work from new intake.** Prove one owned task from criteria through close, then two disjoint tasks with an interrupted worker and an unrelated conflicting input. Verify one result per task, no false completion and no repeated check after restart. Reconcile the twelve historical identity mismatches separately using the original task, second parent, current branch and review evidence.
3. **Tune quality per dollar.** Run the same Sampo tasks through small local models, assisted local models and a stronger control. Measure tests passed on first attempt, accepted changes, regressions, tokens, elapsed time and memory at one and two workers. Require a full unattended day before a daily throughput claim. Keep model and resource limits conservative while correctness is unmeasured.

## December 17 UTC · After the independent lane repair

The local milestone covers isolating a failed merge lookup, reducing avoidable review refusals, observing repeated checks and separating test interruption from failure. The release test requires an unrelated lane to land when its neighbor's lookup hangs, fails to start or cannot read a commit. The new lane tests exercise all three.

1. **Establish a full pass.** Pin a combined revision and run the uncached suite and the six distinct authorized checks. Measure covered pending records, held cases and CPU per record. Keep the provenance and reversal checks intact.
2. **Close new work reliably.** Reconcile T-11020's credited change and older integration record. Prove one fresh intake can complete, then two disjoint tasks with an interruption. Require correct ownership, independent checks and no duplicate attempts.
3. **Measure throughput per dollar.** Compare matched tasks on local models at one and two builders and an independently checked stronger baseline. Verify the winning configuration unattended over a full day. Report accepted work, failures, queue delay, total tokens and incomplete prices. The current rate of eight verified closures would need to rise by a factor of 62.5 to reach 500.

## December 17 UTC · Delivery after the recovery and proof fixes

The current local increment targets eligibility and cost per decision. Its acceptance is the exact-file ownership replay, an already-true test that refuses sham evidence, two isolated historical mutations, a pre-turn checkpoint and a combined pipeline pass. Leave the existing release checks in force.

1. **Verify a whole train once.** Run the pinned full suite and every distinct outstanding project check on the combined tree. Record precisely which merge receipts were covered. Refuse any unmatched receipt. Measure pending trees retired per CPU hour and require a current green build before broad dispatch.
2. **Ship a new task from intake through closure.** Choose one owned Sampo task with a concrete check, then a pair with disjoint edits. Verify each against the combined result. Report a verified closure from the same cohort, forced restart recovery, no duplicate model attempt and zero ignored gates.
3. **Measure routing and concurrency on matched tasks.** Compare the same small-model baseline with the assisted pipeline, keeping independent correctness tests and the same task set. Compare one and two builders, queue delay, memory pressure, review failures and cost per verified task. Expand only after an unattended run stays healthy. A full day at 500 verified tasks requires an average of one every 172.8 seconds. A fast replay or a large test count does not establish this rate.

## December 17 UTC · After T-10056

T-14578 and T-10056 landed separately. The latter changes the judging code and must run alone. The first tested milestone here reduces avoidable work in the train. A completed candidate retires resolved speculative comparisons, and repeated cleanup leaves every retained checkout and warning intact.

1. **Settle the integrated revision.** Resolve the missing independent reviews of T-14596 and recheck the real merged tree. Run the full suite on a pinned revision. Count precisely how many of the 1,334 pending checks have evidence, including any invalidated by reversals. Never close the remainder as a group.
2. **Get new work through the full cycle.** Start with one ready Sampo task. Verify its owner, scope and criteria, land it with review and record an independent verified closure from the same window. Use the dependency preview to resolve the 35 waiting units without losing recorded work or host checks. Require fewer waiting units in the fresh report.
3. **Measure capacity at equal quality.** Compare one and two builders on matched work with the same models and review. Include cost, test CPU, waiting time, defects and retries. Then run a full day with no false closures, no repeated failure beyond three tries and an explicit record of stalls. The 500 verified tasks per day goal is 62.5 times the measured eight.

## December 17 UTC · After the three concern lanes

The 04:31 land isolated the failing T-14580 while the other two branches merged. T-14580 subsequently passed on the corrected revision and landed at 45b048c553. The single-train target was only partially met. The next releases each have a separate exit check.

1. **Settle the build.** Run a full suite on an immutable recovery revision and test the strict refresh against interrupted runs, reverts and later branch changes. Report how many of the 1,331 pending records at 05:02 were actually covered. Keep unresolved and newer records visible.
2. **Verify a new task end to end.** Choose one unambiguous Sampo intake with an owner and runnable criteria. Track launch, review, merge, post-merge proof and closure in the same observation window. Require no repeated failure beyond the third attempt and no weak closes. The reference cohort was zero verified out of 28 starts.
3. **Measure verified output per dollar.** Replay matched work at two widths with the same review and model routing. Include tokens from cache, reader retries, integration CPU and failed sessions. Require a lower cost per verified task without extra reverts or stalls, then measure a full unattended day against the 500-task goal. Scripted queue fixtures cannot certify real model quality.

## December 17 UTC · Next releases after 9ba8880724

The local build through 9ba8880724 shares the cold base replay and the inventory parse. Live train reports distinguish pending verification. A real train integrated e0cd60df33. Its full verification is still owed.

1. **Complete one shared train.** Test the bounded replay, verify the independent reviews and trial-merge the concern branches together. Count distinct landed tasks and actual gate executions. Keep retry and standalone waits bounded. Ship only reviewed revisions.
2. **Prove delivery on a pinned build.** Pass a complete suite, settle only matching records, show a reduction from 1,327 pending entries and close a newly launched task with evidence. Track an extended unattended window without a repeated refusal, stall or weak close.
3. **Measure cost per verified task.** Compare the same Sampo tasks at two concurrency settings with matched model assignments and review. Include cache reads, failed attempts and regressions. Increase concurrency only when verified throughput rises and the machine remains responsive. Keep 500 per day as the measured exit target.

## Milestones after the December 17 return fixes

The first milestone shipped locally through 1c3af5a4a4. A returning worker can retain its proof through handoff, the review starts under the lane reservation, and the two browser paths pass the same acceptance classes. The next releases have separate exit tests.

1. **Less repeated verification.** Share one signed base replay across cold concurrent reviews, keep one library parse for the private write inventory and land the corrected train wait logic. Measure both CPU and elapsed time. Require a real train to pass with current acceptance and its original checks.
2. **Verified delivery from new intake.** Close and verify at least one task launched in the same observation window. Get a complete passing suite on an immutable integration revision, settle only its proven ancestors and record how many pending revisions remain. Keep changed, interrupted and reverted work separate.
3. **Cost and capacity.** Compare two scheduling widths on the same hardware with independent review enabled. Measure the cost of every attempt and defect on matched tasks, including local model failures. Require 500 distinct verified deliveries in a 24-hour window with no unresolved loops or false completions before claiming that rate. Seven verified deliveries in the latest window leaves a factor of 71.4 to reach the target.

## Local delivery checkpoint · December 17 UTC

The current recovery milestone reached e141d4aeff on foreman/build. Handoffs survive re-exec, the builder brief identifies missing proof, trial failures retain evidence, checks admit their own work and narrow test selection avoids global discovery. The integrations and their independent checks are in [REPORT.md](../REPORT.md). Full settlement is still open.

The next delivery milestone must demonstrate an actual drop in pending verification records and at least one verified delivery from a newly started task. Measure this on a fixed build with the live verifier. Then replay interruption and recovery through one review and one publication per revision. Finally run the matched model trial and a full unattended day. Each stage retains the original task and its verification history.

## Delivery update · December 17 UTC

Recovery shipped on the local build. The second milestone now includes early verification of pending steps, fewer repeated ledger reads and a bounded retry for oversized verification sets. A full gate and an observable fall in pending records are still required. Follow that with event-driven handoff, then cost and sustained throughput trials. Do not advance the routing rollout on speed results alone.

## Current plan · December 17 UTC

One design for intake through delivery. Ship one change at a time with a replay of the old and new behavior. The older sections below record earlier proposals and measurements.

**Capacity.** The target of 500 verified tasks in 24 hours allows 172.8 seconds between completions. At width two that gives 345.6 builder seconds per task at perfect utilization, including failed attempts. The latest measured session median was 2,672 seconds. A serial gate taking 5,160.7 seconds needs an average of about 30 independent verified tasks per batch to keep up. One slow sample is a capacity illustration. Do not pad the batch, split a brief to inflate throughput or count a verification record as a delivered task.

### Target design

1. **Intake and planning.** Keep one immutable request ID. Resolve the owner, intended result, scope, dependencies and executable acceptance checks before dispatch. A batch keeps its original IDs and separate evidence. Return ambiguous work to planning with the exact gap. Use stored commands only through the existing command and scope checks.
2. **Admission and execution.** One scheduler owns the queue. Claude can delegate work by claiming a lane through the same state writer. Record the claim, deadline and start identity before launch. Give the worker only its goal, relevant files, last failed check and a bounded summary. Emit a completion or failure event when the process exits. The lead can work on independent tasks until that event arrives. A watchdog checks expired claims after a crash.
3. **Review and integration.** Bind decisions to the exact commit, diff, scope and reviewer configuration. Keep the independent review on sensitive changes. Accumulate compatible candidates behind one publication lock and check the combined tree once. Capped retries diagnose the original cause. Admission timeouts, tool refusals and assertion failures need different actions.
4. **Verification and delivery.** Give one verifier responsibility for each distinct proof. Include the exact tree, test command, source dependencies, runtime, environment and invalidations in its identity. Keep full uncached gates where required. A failed build probe tries the failing classes on the rebuilt boundary and its parent. Three inconclusive attempts on the same inputs lead to a visible hold. Credit a task only after independent evidence, delivery and readback agree. A revert invalidates dependent credits.
5. **Resource limits and storage.** Keep Git worktrees, the existing briefs and append-only ledger during migration. Build read-only indexes from those sources. No second writer or database migration during recovery. Limit concurrent builds using measured CPU, RAM and GPU availability, queue age and verification capacity. Reserve interactive CPU. Cache immutable routing inputs once per process. Expensive observers yield to delivery.

### Implementation sequence

|Stage|Ship independently|Release test and removal|
|---|---|---|
|1. Recovery and diagnosis|Published locally via 4fe0ea557b. Separate stale acceptances, missing tools and admission delays. Reserve lead-owned lanes. Bound strict replays and detached observers.|Run the affected suites in isolation. A failed shape probe grants zero credit. Three identical inconclusive probes hold. Check one live publication and its receipt before increasing width.|
|2. Drain current work|Check adoption of the local build published between trains. Land the reviewed T-14595 toolchain change with its routing lock. Recheck the current revision and the oldest blocked boundary. Keep one verifier.|Zero duplicate library solves in an eight-thread start. Ten consecutive current-revision capability probes pass. Pending and oldest age trend down for two hours. Remove repeated historical probes only when the replacement proves the same facts.|
|3. Event-driven handoff|Replace per-agent shell polling with one durable completion notification and a timeout. Run the new decision logic in read-only comparison before switching admission.|Replay 100 interrupted handoffs, including changed tips, duplicate callbacks and lost workers. Zero duplicate owners, zero missed resumptions, zero unauthorized completions. Keep the existing scheduler as the rollback path.|
|4. Cost and sustained rate|Compare fast and strong routes on hidden Sampo tasks. Select by verified result, cost including retries, defect rate and tool availability. Test widths 1, 2 and 3 against the same workload.|Use at least 100 paired cases per supported task family. Require no increase in important missed defects and at least 20% lower tokens per verified delivery before expanding a cheaper route. Require an uninterrupted 24-hour real run for any daily throughput claim.|

### Where Rust earns its cost

Keep the Python control flow while the queue contracts change. The existing native crate under `plugin/native/crates/sampo-fast` is a place to test a measured bottleneck such as reading immutable event segments. First eliminate duplicate work. Profile again. A candidate must account for at least 10% of end-to-end CPU, beat the corrected implementation by at least 2× on identical inputs and improve end-to-end p95 by at least 10%. Compare outputs on malformed, partial, reordered and concurrent input. Keep a Python fallback and disable the new path on disagreement. Revisit the thresholds after measuring a representative release. No language change can guarantee a correct first pass or frontier-level judgment.

## Earlier milestones

The Smith lifecycle in MASTER.md and the operator priorities in DESIGN.md come first. Keep Rune and Moons behind their existing gates. Count distinct verified deliveries. Do not split work for credit.

1. **Recovery and visibility.** Charge on launch, restore waiting lanes across re-exec, bound repeated failures and expose a read-only UTC status snapshot. Ship when the restart fixture carries workers, 100 queued entries consume zero retries and replay rejects out-of-order proof.
2. **Verification capacity.** Group pending records by exact tree, environment and command. Report duplicate demand before sharing results. Ship a read-only census first. Allow reuse only after invalidation and failure isolation pass against a full run. Target 50% fewer redundant checks and no hidden reds.
3. **Cost per outcome.** Join worker usage to task and session, separate cache reads, record unpriced calls, benchmark succinct leads against identical work. Require 95% attribution and 30% lower tokens per verified result without lower audit pass rate before enabling auto-routing changes.
4. **Sustained throughput.** Test widths 1, 2, 3 and 4 on the same isolated workload. Require 24 hours at each viable width, no unhandled stalls, no unproved closes, falling verification backlog. Advance toward 500/day only after evidence. At 15 minutes per independent task the target needs 5.21 continuously occupied slots at perfect yield. Two slots would need 5.76 minutes per success or better. Keep proof and budget limits fixed.

## December 14 checkpoint

Milestone 1 is integrated locally. Milestone 2 has a read-only census in scripts/sampo_flow.py --trees. Only 21 of 1,303 records could be redundant on tree identity alone. Prioritize safe coverage of ancestors by an already verified descendant and investigate the 873 requeues before building a cache. Require explicit proof of ancestry, absence of reverts, compatible checks and unchanged environment. A partial check never substitutes for the full suite. Milestone 3 now records hashed session IDs when supplied and measures task-session token coverage. No historical session attribution was fabricated. Milestone 4 awaits live testing.

The first verification performance change now batches ancestry evidence. All 1,303 pending revisions were reachable in the benchmark. Read invalidations in the status view before investigating retries. The remaining test selection work must distinguish reverts and different verification environments even where original Git trees match.

## Quality checkpoint

The first milestone now includes planner refusal recovery, launch cohorts and stage-by-stage reporting. Milestone 2 requires an uncached full run with matching tree, command and environment before historical proof is reused under strict mode. The verifier batches eligible stale work and respects intervening ownership. A fresh pass over the actual invalidated backlog remains open.

The next three independently measurable deliveries are

1. **Verification backlog.** After the hold, measure a full HEAD probe against the 873 requeued records. Require all invalidations accounted for, no reused mismatched proof, and a falling backlog. Keep stale coverage away from reconstructed records.
2. **Model evaluation and cost.** Use the matched experiment in PIPELINE.md. Compare automatic and fixed routes on the same hidden tests, including retries and review. Ship a routing change only after 95% cost attribution and 30% lower tokens per verified change with equivalent quality. Check that file selection accuracy holds when a model reads the grouped format.
3. **Unattended throughput.** Measure sustained, verified Sampo work across the width trials above. Record one 24-hour window per viable width. No unresolved stalls, repeated uncontrolled failures or unsupported closures are acceptable. Daily rate remains an observed outcome.

## Offline progress toward the next releases

* The coverage path now has bounded ancestry and revert scans with conservative fallback. All 1,303 sampled revert answers agreed. A live, full verification pass and queue settlement still belong to milestone 2.
* Milestone 3 has session receipts, planner and reviewer accounting, bounded worker targets and eight calibrated paired cases. Run the held-out comparison on a fixed cost ceiling. Require the same regression and adjacent tests, and track rescue costs before promoting a model.
* Milestone 4 has a serial smoke workload. At f5640277b2, 20 isolated batches of 25 scripted tasks completed in 396.357 seconds without stalls or retries. Independent checks read all 500 commits' resulting files from HEAD. This says nothing about inference, parallel merges, sustained throughput or a model’s ability to solve novel tasks. Leave live acceptance criteria unchanged.

## Verification checkpoint, December 15 UTC

The local milestone 2 implementation now covers admission, bounded verification memory, shared-check repairs and explicit Smith receipts. The cost view separates admission, thread waits, failed jobs and unstarted jobs. Check the oldest retained timestamp before comparing windows. A clean checkout passed both the inherited and expanded selections. The next release gate is a cold full check and verified backlog settlement after the maintenance hold. Milestones 3 and 4 retain the matched quality, cost and daily throughput criteria above.

## Delivery integrity checkpoint, December 15 UTC

The first milestone remains shipped locally. The next three releases have distinct acceptance tests.

1. **Verified integration.** The local branch now separates verification from delivery, guards build-branch provenance, preserves unmerged work and limits repeated review failures. Finish the milestone with an uninterrupted whole-suite pass, current proof for each landing and fewer than the current 1,304 pending or running records. Explain the 12 unmatched tips before any historical reconciliation.
2. **Matched quality and cost.** Twelve historical pairs are calibrated. Use unseen Sampo tasks under identical budgets, independent checks, recorded backend and per-session price. Require 95% attribution and 30% lower tokens per verified outcome without lower correctness. Do not promote a cheaper route from these reference fixes alone.
3. **Sustained throughput.** Start at width one, then two. Advance only while proof debt falls and latency stays controlled. At width two the 500/day target allows 345.6 worker-seconds per delivered task including rework at full occupancy. Require 500 distinct real deliveries in a measured day with no unsupported closures, repeated unattended failures or stalls.

## Verification capacity checkpoint

The receipt and retry portions of milestone 2 are implemented locally. The acceptance run still needs an uninterrupted pass at the final head and measured settlement in Sampo's real queue. A complete run may cover many merges, yet each delivery still needs its own contract and standing work. Follow with a held-out comparison by verified outcome and a sustained costed throughput trial. Do not count historical test fixtures as autonomous deliveries.

## December 15 delivery

The two-worker offline trial and the first small local model comparison are shipped. The next three releases remain independent.

1. Run clean full verification at a pinned current revision. Reconcile real backlog records under the hold-release procedure. Require no credit for an interrupted run, an absent proof or a tree mismatch.
2. Replace the helper-only comparison with blinded full patches and a matched strong-model control. Include all retries, reviewer labor, token charges and failed attempts. Keep the 95% attribution and 30% savings thresholds.
3. Measure actual daily delivery at safe widths. Require 500 unique accepted deliveries in a real UTC day without a growing verification backlog, false closures or unresolved loops. Keep the task mix fixed.

## Evidence added during the hold

A fresh 500-fixture concurrency run and 24 paired regression cases are recorded in [PIPELINE.md](PIPELINE.md#two-worker-repeat-on-december-15-utc). The automatic local planner and explorer can now be evaluated separately with explicit model profiles. The [post-merge investigation](POSTMERGE_1729.md) records the two intermittent failures and passing follow-up. Whole-suite acceptance, a matched trial on unseen repairs, and sustained live throughput remain the next three milestones.

## Release checks after 9b72e18d7f

1. **Verification recovery.** Use the [branch survey](LANE_REVIEW.md) to review outstanding integrations and the [replay](HISTORICAL_REPLAY.md) to reproduce the environment split. Retain the compiler ownership check. Verify the clean install in a new checkout, then compare hook timing on representative calls, including the wrapper. Require a complete clean run with recorded revision, environment, nonzero test count and no lost jobs before settling the backlog.
2. **Quality per unit of cost.** Keep model selection provisional until a blinded task set shows the effect on verified deliveries per dollar, including review and repair. Separate known examples from unseen tasks. A backend that cannot report usage must be labeled unpriced.
3. **Daily capacity.** After the hold is released, run a Sampo-only canary and then measure one full UTC day at each viable width. Require 500 distinct verified deliveries, a flat or falling backlog, and zero false closes or unresolved stalls. The earlier 500 scripted fixtures remain a pipeline stress check.

## December 16 UTC · Status after the real queue replay

The verified local milestones now include child admission, one correction for an unmetered planner, accounting for interrupted builders, opt-in per-task budgets and a bounded lead handoff. The next three delivery tests remain independently shippable.

1. Complete a real landed-task replay on one revision with the ordinary acceptance, proof and linked checks. Keep the five failures from T-11985 as regression cases. Require no skipped failing or interrupted work and a durable receipt before counting live throughput.
2. Compare task cost and quality under the same acceptance suite for the smallest usable local profile and the existing route. Publish actual completed cost, number of corrections, and verified wins or losses. Keep all paid or higher-cost changes explicit.
3. After the hold, measure a full day of Sampo-only work at a safe width. Compare verified deliveries with the ten per day baseline, retries, stalls and host headroom. Increase parallelism only with measured gains.

## December 16 UTC · Delivery verification

The local verification milestone now includes a queue diagnostic. From a disposable Sampo checkout with an isolated home, run `python3 scripts/sampo_queue_checks.py /path/to/sampo-project-snapshot --scope landed` to see selected, unresolved and unsupported criteria. Use `--scope inbox` or `--scope queue` for the other cohorts. The snapshot should contain tasks/ and INBOX.md. Test discovery imports the checkout. Add `--run -j 2` in the isolated environment to run only the selected tests together. An empty selection cannot launch the full suite. Keep individual task deadlines and gates for acceptance.

The next releases should be independently testable.

1. **Landed task recovery.** Verify the complete acceptance, UI and repository checks on a single build. Require a trace from accepted tree to evidence and zero unproved live completions. Extend to the remaining merged backlog only where branch, audit, scope and tree still agree.
2. **Local model quality and cost.** Compare the same blind work for the strongest available route and the inexpensive local route. Record corrections, unseen tests passed, tokens, elapsed time and cost per verified delivery. A better retrieval score alone cannot establish a general capability improvement.
3. **Sustained delivery.** Resume only after the hold. Start with one safe Sampo-only pool. Collect 24 hours per viable width, measuring verified tasks, p50 and p95 steps, stalls, errors, retries, memory headroom and cost. Increase width only on demonstrated improvement.

## December 16 UTC · One-pass discovery delivered

The queue and inbox can be scanned together. The new report matched both individual reports exactly on all 1,499 IDs. A real isolated replay of T-11985 reached strong completion. The corrected historical comparison separates recorded changes, first attempts and actual landings.

1. **Recover landed work.** Reconcile the missing scope on T-11985 and the remaining non-runner criteria. Require immutable links between task, accepted tree, every acceptance check and final close. Verify on copies before using the held runner.
2. **Improve the work given to small models.** Start with the 305 main-queue entries that yielded no acceptance rows. Measure one valid, scoped contract per request before dispatch. Compare blind results, correction turns and cost per ordered delivery for the same contract on each model. Require an adequate measured cohort before changing defaults.
3. **Measure sustained delivery.** After the hold, measure an isolated Sampo-only canary and a 24-hour cohort at each viable width. Report ordered delivery, p50 and p95 step time, spend, retries, stalls and peak memory. Stop on an invalid close or a repeated unresolved failure. The 500/day target remains open.

## December 16 UTC · Recovered routing and gate diagnostics

Shipped in the repair branch with regression checks for exact job routing, a bounded alternative when a step fails, queue handoff, interrupted pin recovery, missing test targets and failure explanations. The shared discovery scan is now cross-checked against literal missing-module detection.

1. **Restore acceptance coverage.** Group the 361 missing-module requests by exact target, recover the highest-coverage tests first and rerun each distinct method once per identical environment. Require zero selected tests rejected by the preflight. Repeat T-11985's full close on the accepted tree and record any unverified criteria separately.
2. **Measure model and lead quality.** Pair identical task contracts across model sizes, including planning and repair. Report first-pass verification, corrections, ordered delivery and cost by role. Require enough paired outcomes for a comparison before changing the default profile.
3. **Demonstrate sustained delivery.** Once the hold ends, run Sampo alone through an unattended canary and a complete measurement day. Publish the five baseline measures, resource headroom and false-close audit. Require 500 distinct verified deliveries in 24 hours for the throughput target.

## December 16 UTC · Recoverable verification and measured local work

Delivered locally through a4a87695e6. The dispatch, proof, model measurement and operator paths are independently testable. The [experiment guide](SMALLER.md), [batch comparison](run-batch-ab.md) and [history review](LANE_REVIEW.md) give their operating limits.

1. **Reconcile verification debt.** Restore the 319 remaining missing-module checks on 47 tasks and separate obsolete requests from the other 137 unresolved named checks. Ship small groups with negative tests. Each must pass the current runner without regressing any of the 684 resolved checks. Never close from discovery alone.
2. **Compare planning and implementation on the same work.** Use a frozen Sampo-only set with held-out checks. Compare direct local repair against a separate planner and a local worker. Require lower tokens per verified delivery and no regression on controls. Report first-green prefix counts, rejected attempts, cold loads, wall latency and incomplete cases. Promote no model on serving speed alone.
3. **Demonstrate sustainable delivery.** After the hold, test single versus shared dispatch at one then two workers. Require durable member proof, no duplicate or silent completion, and no increase in stalls. At 500/day the wall budget is 172.8 seconds per delivery, or 345.6 worker-seconds at width two. Establish a full observed day before treating the target as met. Scale further only when measured headroom and outcomes permit.

## December 16 UTC · Local review and recoverable hand-offs

The queue-wide diagnostic, CPU budget checks, bounded steward refresh, matched card measurements, local second opinions, hand-offs and project-scoped task mail are integrated on the repair line. Release checklists are in REPORT.md. The next three milestones are independently measurable.

1. **Finish the expensive verification paths.** Reconcile the remaining 261 missing-module requests in the 1,499-item population, including obsolete timed requests that cannot become executable checks. Start with T-6729's live adoption and T-6728's build gates. Reconcile each retained ref against the current tree and test each accepted change. Keep the old path on any missing proof.
2. **Bound review cost on real tasks.** Run a frozen Sampo-only repair set, scoring the final patch against held-out tests. Compare the same IDs with one profile, a separate planner and paired review. Report accepted defects, tokens per verified patch and peak host RAM. Require an improvement on these outcomes before enabling further automatic sampling.
3. **Establish the sustainable rate.** After the hold, run a Sampo-only canary with one worker then two, increasing width only under measured headroom. Track an uninterrupted 24-hour cohort per viable width. Require unique proof at the landed SHA, zero false closes and no unresolved stalls. Check the target of 500 verified deliveries in a day against this cohort.

## December 16 UTC · Verification from intake through release

The local recovery milestone now covers project-scoped reboot notes, pilot startup identity and bounded state fallback. The verification milestone includes all 24 named positions on T-6772, T-6773 and T-6787. A verified landing can reuse evidence for the exact tree only when the configured checks are covered. Each item below has its own acceptance test.

1. **Prove more of the existing work.** Resolve the next 50 unresolved named positions against actual implementations. Protect existing selections. For each retained tip compare the complete history and verify its replacement in isolation. Reconcile parked claims separately. Test with the Sampo-only snapshot, the combined selection command in SAMPO_MAP.md and individual close checks. Continue with Board authorization before serving cached bodies.
2. **Measure cost per correct repair.** Compare local planning, building, review and escalation on a held-out matched set. Count retries, rejected patches, tests and waiting time. Accept a cheaper route only with no increase in false approvals or unverified closes, at least 95% usage attribution and 30% lower cost per verified repair.
3. **Demonstrate sustained delivery.** After maintenance, measure at least one complete production day at each viable width, beginning with the smallest. Use independent distinct task evidence. Require a falling verification backlog, no unbounded retries, no unresolved stalls and no false closes. The target remains 500 verified tasks in one day. Synthetic runs do not qualify.

## December 16 UTC · Shared verification and use of delivered work

The previous fifty-check milestone cleared its selection target. The three batches T-6782, T-6789 and T-6796 have 24 of 24 positions selectable. A new public function or verb needs wiring evidence, an explicit opt-in or a logged disposition. Board access is checked before returning cached drawings. The next three independently testable milestones follow.

1. **Reduce the cost of a verified close.** Prove the default route for common changes from a small graph. Preserve parity with full analysis, including ambiguous imports and unreachable definitions. Resolve at least 50 more named checks with independent failure fixtures. Keep the slow full check for an inconclusive graph.
2. **Measure and route by correct repairs.** Include the planner, tool calls, waits, revisions and false approvals in matched small-model and stronger-model trials. Require 95% usage attribution and 30% lower cost at equal or better correctness before changing the default.
3. **Validate sustained operation.** After maintenance, test a Sampo-only canary, restart recovery and complete production days at measured widths. Require independent proof, no unresolved stalls, no false closes and no runaway repeats. Record 500 distinct verified closes in a day before claiming the goal.

## December 16 UTC · Next milestones after e4e0d625f5

1. **Finish shared checks and close evidence gaps.** The previous 50-position selection target gained 74. Resolve 50 more, validate fresh terminal and browser evidence after edits, and rerun failed groups on the combined revision. Preserve the complete analysis fallback for uncertain reachability.
2. **Compare routes on matched repairs.** Require independent confirmation, a measured error budget, at least 95% usage attribution and 30% lower cost without lost quality. Keep current routes until the evidence supports a switch.
3. **Measure sustained verified delivery.** After maintenance, restart only in the controlled canary described above. Measure real priority waits, restart survival, individual costs and completions for full days. Require no false closes, runaway retries or unresolved stalls and 500 independent verified task IDs in a day.

## December 16 UTC · Next deliveries after eaf156b3d1

1. **Recover failed batches efficiently.** Keep the original task-to-test map, rerun only failed classes against the current selection and report missing or changed coverage separately. Prove that a failed class shared by two briefs runs once, skipped controls refuse the run, and a partial diagnostic can never become a completion.
2. **Compare model decisions on identical inputs.** Start with local, time-separated planning, coding and review cases. Compare the same model with and without assistance and compare against a stronger reference where available. Track quality, paid and local cost per independently verified result, abstentions, and latency. Keep deployment off when evidence is missing.
3. **Validate unattended capacity.** After maintenance and final owner reconciliation, start with a Sampo-only queue. Measure verified landings, false closes, pauses, queue wait, retry rate, tokens and GPU memory by width. Require a complete day at a sustainable width before claiming the 500 per day target. Preserve the stop and revert procedure in REPORT.md.

## December 16 UTC · After the failure replay milestone

The failed-job selector shipped locally. It reproduced the eleven affected classes from a complete runner log, shared the 47 selected methods across 97 briefs and refused malformed, out-of-scope or incomplete input. The original 457 briefs were rediscovered for comparison. Automatic drift reporting remains open.

1. **Close verified merged lanes without losing evidence.** Compare old and new test selections by task and report additions and removals. Verify first-parent history, the exact accepted tip, independent proof and outstanding edits. Measure manual closure frequency with no false closes in the fixtures.
2. **Compare routes on identical tasks.** Run paired planning, repair and review cases with model identity and a held-out grader. Keep the target of at least 95% usage attribution and 30% lower cost per verified result at equal or better quality. Abstain where paid or hardware evidence is missing.
3. **Demonstrate sustainable throughput.** Once maintenance is finished, start with the Sampo-only canary and increase width only inside measured memory and latency limits. Require a full day of 500 independently verified completions, zero false closes and no unbounded retries before reporting the target met.

## December 16 UTC · Delivery checkpoint 9b01d18225

Shipped locally on the repair line with isolated tests. The first milestone now covers exact selection comparisons, mainline audit continuity, stale file preservation at all three decision points, terminal attempt limits and read-only measurement of recorded advice. No live close was attempted.

1. **Reduce verification cost.** Profile the 372.8-second acceptance group and reach 300 seconds with all 229 checks and identical coverage. Preserve all deadlines and inspect the remaining unresolved selectors separately.
2. **Calibrate builder and lead routes.** Compare held-out, matched local repairs and planning cases with the same independent checks. Report usage coverage, routing failures and paired cost per accepted result. Keep the 95% attribution and 30% savings targets. Require sufficient coverage before promotion.
3. **Measure sustained operation.** After maintenance, run an isolated Sampo-only canary and then an eligible full day under CPU, VRAM and memory limits. Require 500 distinct verified completions in a day with no false closes or unbounded retries. Review any stalls and compare the two subsequent complete fortnights before expanding automation.

## December 16 UTC · Next deliveries after c865bf0f37

The 229-test verification milestone now fits five minutes with identical selection. The complete-brief planner and the acceptance slot controls are integrated locally. Preserve the exact CLI and cumulative CPU measurements on the next run.

1. **Recover verifiable backlog.** Group the remaining 40 unresolved runner positions by missing module, stale name and real implementation gap. For each, recover the behavior or show the exact conflict. Evaluate the 420 unsupported positions separately. Keep the 1,107 briefs without acceptance rows off the ready path until scope, evidence and ownership are established. Test a real task end to end on its own tree, including negative cases.
2. **Calibrate small-model routing.** Run blinded, matched repair and lead tasks with and without the brief examples and budgets. Keep the same hidden tests, owners, resource ceilings and allowed tools. Report first-pass quality by model and size, measured cost per independently verified close and the share of ungraded sessions. Promotion requires evidence on each class.
3. **Sustained delivery.** When the maintenance hold ends, start an isolated Sampo-only canary. Measure available RAM, VRAM, slots, tool errors, retries and independently verified throughput over a full day at each viable concurrency. Require at least 500 distinct verified outcomes, no false closes, no unattended loops or unhandled stalls. Keep all managed projects excluded.

## December 16 UTC · Milestones after af9509c1a5

The grouped-brief change, dispatch recheck and pipeline comparison have shipped to the local integration branch. The 100-task scripted trial produced independent Git readback for every task with no retries or unmatched launches. Preserve those checks.

1. **Clear recoverable work in one pass.** Recover ordered, dependency-aware small tasks, fair card retry processing and missing checks from older branches. Test two dependent tasks through the actual close gates, force the first one to fail, and verify the second remains untouched. In a two-request retry run, attempt each at most once. Recheck remaining branch tips using the current implementation and preserve conflicting work.
2. **Compare model-assisted delivery.** Collect blind builder and planning cases with and without Sampo on identical inputs. Separate tool errors, ungraded cases and extra work imposed on the reviewer. Require measured improvements in independently passed repairs per dollar and report the token distribution before changing defaults.
3. **Demonstrate sustained throughput on Sampo alone.** When the hold ends, check for live leases, memory pressure and stale runners. Measure a full production day over eligible tasks, retaining task-specific evidence. Require 500 distinct verified completions, no false completions or unbounded retries and explicit reasons for every stopped lane. Use smaller widths when load interferes with useful progress.

## December 16 UTC · Ordered recovery shipped locally

The first milestone after af9509c1a5 now covers ordered S/M intake and execution, one retry per available job in a drain, active batch ownership and verified evidence for existing work. The scripted Smith fixture closed two dependent requests through the real gates. Missing proof, drift, revocation and a shared deadline are exercised. There is no model-quality result for the scripted wire.

1. **Review independent requests once.** Start with the 522 possible matches and six merge suggestions. Preserve the 177 batch hosts. Check each match against its own contract and disprove false matches before moving work. Benchmark the combined scan against the current 1.193-second sample. Keep zero unreviewed drops. Continue resolving blocked original tips independently.
2. **Measure builder and lead quality.** Compare the same tasks with and without Sampo. Blind the grader to model identity. Report completion, rework, tool failures, review time, token cost and the share of ungraded cases. Only promote a model for task classes where matched results justify it.
3. **Validate sustained throughput.** After the maintenance hold, run one Sampo-only day at each viable width. Accept a width only with 500 independently verified outcomes, no false closures or indefinite retries and tolerable host pressure. Compare measured p50 and p95, attempts and tokens per verified outcome to the frozen baseline.

## December 16 UTC · Handoff priorities

Delivered locally are shared inbox triage, current-review checks after checkout cleanup, bounded pilot escalation and selective replay of failed jobs. See REPORT.md for test boundaries.

1. **Verify the pending landings.** Replay the 85 already merged candidates against the pinned build, with genuinely current review and ownership for each. Start with the 28 having fully selectable checks. Keep one pass per identical input, confirm proof and record every hold. Ship only independently verified completions.
2. **Measure quality per token.** Compare top-three against top-twelve recall, then paired hidden coding and lead tasks with a fixed budget. Keep the fast route only if pass rates hold and measured tokens per verified delivery fall.
3. **Prove reliability at sustainable width.** Diagnose any missing session with retained launch, task and exit evidence. After release of the hold, start with at most two workers. Require zero false completions and three-strike loops before widening. Use a full UTC day at each viable width and count distinct verified tasks toward 500.
