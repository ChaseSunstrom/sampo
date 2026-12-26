# Sampo diagnosis

## December 22 at 09:25 UTC · Why old merges kept getting tested

1. **A green tip with no merge record resets the count.**
   In `plugin/lib/sampo/fastmerge.py`, `_shape_rows` used zero
   as the sequence for the last green commit `a315b0e11a`. It
   was an ordinary changelog commit. Of 2,096 post-merge records,
   497 quick merges were counted as new. All were reachable
   from that green tip. The scheduler could also include covered
   merges in a search for a later failure. Staging `c25bf86332`
   checks actual history when no sequence is available.
2. **A parent task can hide missing work.** In a review of 36
   selected returns, 25 were incomplete. The initial comparison
   of 108 reports found every cited test name. This illustrates why
   names alone cannot validate the original request. Compare the
   exact folded task IDs against the parts reported and inspect
   the production callers.
3. **The scheduler relearns which jobs fail on a worker.** Of
   788 remote failures retried locally in the second diagnostic,
   693 repeated a job ID and printed failure signature from the
   first. In 470 cases the worker also matched. Of those, 49
   passed locally both times. The runner could not persist
   scheduling hints in its read-only state. Preserve independent
   checks when changing placement. Repeated failures alone cannot
   identify which side is correct.

For the first finding, group Sampo run records with origin `probe`
from `sampo-fast-` scratch directories by start time. The selector
was `test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv test_canary`.
The 01:01, 02:05, 05:00, 07:00 and 08:00 UTC groups each ran six
suites. All repeated the last five tree fingerprints. They ran 11,362
tests in total with failures in every suite. The 07:00 and 08:00
groups matched on all six trees. They recorded 4,603.83 CPU seconds
against 4,998.575 in the two service journals. These counters use
different accounting and give an approximate share.

## December 22 · Staging and the worker shortfall

The latest 24-hour reading through 03:18 UTC counted 104,468
timed steps and 17 verified deliveries. The denominator includes
the operator and parallel review activity. It cannot measure a
speedup of the unattended runner. This window still includes
the six December 21 worker timeouts below. They consumed
21,676.338 worker seconds, with 65.6% of their tool time in
verification. The timing join is in `metrics-907/timing.log`.
The timeout count overlaps the earlier windows.

1. **Staging has an acceptance backlog.** At 03:24:54 UTC, 490
   of 734 current holds matched to `fd63d53f3b` had no criteria.
   A staging hold can include partial work. Titles, commit
   counts and method names cannot support blanket closure.
   No final combined test result was available at this snapshot.
2. **Discovery hid existing work.** In `scripts/sampo_reconcile.py`,
   the former 24 MiB total budget silently dropped 1,334 versions.
   A duplicate in a later object could make an earlier test name
   look unique. Batched reads retain one comparison across all
   owners. The first live scan also invalidated its queue snapshot
   during parsing. Checking the queue twice after reading immutable
   history kept the second snapshot consistent.
3. **Usage and ownership waits leaked across process boundaries.**
   In `lanepilot._record_rows` an appended lens note changed a usage
   hold to an indefinite gate. In `train._review_ask` the same-tip
   report still blocked a fresh review after reset. In
   `pilotsig.resolve` a manual review could start while a resolver
   was planning, and a busy row could dispatch a second worker.
   The late lease path in `lanepilot._drain_escalation` returned
   the same result as a failed repair. All four behaviors reproduced
   in isolated regression cases. Their full-day cost is unknown.

During a two-second sample at 03:16 UTC, Rust compilers in
Sampo and integration directories used about three CPU cores
and 12.9 GiB of summed resident memory. Other compilers accounted
for another three cores and 6.9 GiB. Shared pages can be counted
more than once. No sample identifies the cause of a restart.

## December 22 · One extra launch after the third identical result

A 96-test worker run found one failure. A separate reproduction on
the newer branch showed three workers but only two post-work results.
The first failure was the baseline. In `cli._evidence_repeat`, three
unchanged checks already stopped further execution. In `smith._drive`,
`_verify_streak` tracked only post-work results. The next worker
therefore ran before discovering its check was blocked. The message
reported missing evidence and obscured the cause.

The recorder now signals the hold as soon as it is persisted. On
restart it can explicitly refuse a check without creating a result.
The two paths are tested in `test_code_worker.Worker` and
`test_execution.RepeatBoundary`. See `index-913-results/why913`,
`evidence915` and `resume917`. The no-change fixture saves one
launch. Its production frequency remains unknown. The six worker
timeouts below are a separate problem.

## December 21 at 23:32 UTC · Six workers exhausted their budgets

1. **Long checks dominate the six failed sessions.** The scoped join of
   ledger session IDs and tool events matched 414 timed calls, 18 failed.
   Of 16,071.929 summed tool seconds, 62 verification-like commands took
   10,537.711 seconds (65.6%). A check was recognized from its recorded
   Bash target. Targets truncate at 120 characters in `hooks.py`. The 28
   repeated targets costing 2,732.408 seconds can include different
   commands. They do not prove exact redundant work.
2. **Worker instructions hide the shared deadline.** In the previous
   `serve._claude_cmd` and `serve._session_env`, neither path passed the
   pool limit to the recovered worker. Of 48 direct runner command and
   response pairs in four of those six sessions, 17 were module invocations,
   28 used a filter and three were shards. Four module responses contained
   exit 143. All four had tool limits above two minutes. Only two of 48
   commands omitted the tool timeout and neither reported an error.
   Nine responses explicitly reported a total 397 seconds waiting for
   CPU slots. The output may be clipped. The absence of a wait line
   cannot rule out contention. No identical command was seen twice between
   recorded edits in that subset. See `verify-880/direct.log`.
3. **Preservation obscures a stall.** In `serve.ended`, retained work
   can reset the consecutive failure counter and emit run_session with
   stop timeout without emitting run_stalled. This avoids killing unrelated
   work, but a stall-only dashboard misses all six. The recovery cap also
   allowed one final escalation after three identical stops. The regression
   exercised a persisted timeout plus two earlier matching attempts and
   saw another launch offered. The fix applies per task and budget.
   Older untyped history gives no evidence of a particular stop.
4. **Exit and delivery diverge.** All three zero exits were blocked.
   Recording a lane build as verifying until landing remains essential.
   Of 83 apparently clean branches only two had review markers in the
   cache. Missing returns and old reviews need separate treatment.
5. **Telemetry distorted prioritization.** The old tool-only step sample
   omitted 133 timed failures in the later window. Use the inclusive sample
   for operations. There were no measured usage rows for verified IDs.
   Changes in call mix prevent attributing the p95 change to any patch.

| Later 24-hour failure signal | Count | Summed seconds |
|---|---:|---:|
| Exit 143 | 9 | 4,130.953 |
| Finish refused | 30 | 987.919 |
| Expected negative answer | 10 | 946.614 |
| Other command refused | 43 | 373.959 |
| Exit 1 | 28 | 253.000 |
| Exit 124 | 1 | 104.083 |
| Timeout message | 2 | 40.178 |
| Exit 2 | 19 | 14.444 |
| Unclassified | 22 | 6.648 |
| Missing input | 32 | 2.421 |
| Invalid input | 8 | 0.585 |
| Exit 3 | 1 | 0.029 |
| Exit 129 | 1 | 0.026 |

Eight of the nine exit-143 events occurred on the six timed-out workers
and consumed 4,010.725 seconds. These overlap the check totals. The signal
does not identify who sent it. No evidence here establishes intentional
obstruction by a model or a cause for the host restart.

## December 21 at 23:00 UTC · Where the nine resumes stopped

The order below prioritizes recoverable work. Losses overlap. There is
no measured attribution of the machine restart to Sampo or Claude.

1. **Release failures delayed every waiting branch.** The first combined
   suite spent 3,512.9 seconds reaching 26 failing classes. Half reproduced
   on the private base. Small test selections missed interactions with
   native mirrors, locks and shared fixtures. The other half involved
   separate branch changes. See native logs 1221-2122 and 1221-2221-astra801.
   Run whole affected modules before the next combined check.
2. **Resumed work encountered a different checkout contract.** T-10325,
   T-10328 and T-10331 consumed 10,874.179 worker seconds and returned
   commits without a verified result. The latter two manifests failed
   current pattern checks. The tally checker accepted nine inconsistent
   results. These defects require new checks even if the builder gets
   more time. They do not account for every minute of the timeouts.
3. **A zero exit did not supply acceptance evidence.** T-10163 and T-10324
   recorded check refusals. Both T-10276 acceptance commands now pass
   on unchanged a315b0e11a. Reconcile what the original return required
   before launching a replacement. Leaving these tasks open prevented
   false credit.
4. **Tool and review retries consumed substantial capacity.** Six exit-143
   events account for 2,820.455 cumulative seconds. There were also 31
   finish refusals and 25 repeated review reads. Preserve causes and compare
   actual command, tree and evidence before another attempt. A signal alone
   cannot identify which process or timeout caused the stop.
5. **The Bash hook misattributed imports.** On an unfinished merge,
   `hooks._bash_touches` treated recent staged paths as edits. The old
   close-time diff filter in `cli._task_view` runs after notes have already
   entered history. Comparing six merge pairs found 11,461 candidate
   imports. A linked Git fixture reproduces the flood. Use only provable
   imports to reduce it and retain uncertain touches.

The new cards also changed existing search rankings. The portable suite
caught 26 failing assertions and one error. The README alone could
promote code-slice into a three-item offer. In another case an incidental
example put tests-for above py-outline. Test the whole catalogue and a
host without confinement before release. See the [baseline](BASELINE.md)
for timings and the [lane review](LANE_REVIEW.md) for exact returns.

## December 21 at 22:00 UTC · What happened after dispatch

* **Proof is still limiting delivery.** Six lanes resumed in the
  automatic cohort. At the cutoff the three finished processes had
  taken 132, 189 and 527 seconds. All exited zero. All three tasks
  remained blocked. T-10163 at 21:18:31 and T-10324 at 21:25:17
  report a refusal to run their acceptance checks. T-10276 at
  21:21:11 reports no progress after exit. These are task-log reasons.
  Individual command causes require separate reproduction before a
  rule or permission change. Repeating these launches without that
  information would spend more without supplying missing evidence.
* **The retry warning conflated commands and errors.** In T-10328
  step 3 the first three observations were failures of the FileOutline
  class on 752427717729, 62dfa8871fb1 and d8d88a631b0e. The fourth on
  f64ce591ac96 could not find the card. A subsequent run passed.
  `cli._step_checks` used the command alone to drive the old wording
  at 21:36:39 and 21:38:54. A hard stop on that counter would have
  interrupted genuine progress. The new decision compares the stored
  result and tested inputs before refusing a fourth attempt.
* **The reported concurrency gap was transient.** At 22:00 three
  live reservations exceeded the published width of two. With
  `run.adaptive` present, `serve._pressure_width` caps refill at two
  once one-minute load reaches twice the CPU count, here 32. The
  published width later returned to four. This snapshot provides
  no evidence of an extra worker starting beyond the limit.
* **Review overhead persists.** Of 48 attempts, 25 were read retries.
  There were 30 missing-reader attempts and nine related escalations.
  The [baseline](BASELINE.md) separates these from scheduler readmissions.
  Check the read path on the reviewed release before raising parallelism.

## December 21 at 21:15 UTC · Five obstacles to verified delivery

1. **Proof and review hold the train.** Of 139 ahead lanes, 83 were
   mechanically clean. The later snapshot at 21:22 had 56 without a return,
   13 stale returns, 12 returned tips and two reviewed tips. None of these
   83 had matching acceptance. All 14 returned or reviewed tips matched
   their recorded local branches. T-14090's earlier review referred to
   282bf86aaf2c while its return had moved to 8998be00634c. A pilot message
   alone cannot settle a new tip. Four of the 14 are now in a separate
   integration candidate. The 288 limit refusals are downstream pressure.
2. **Some checks consume most of the failed time.** In state/events.jsonl
   31 refused finishes took 989.523 cumulative seconds. Three scratch
   baseline timeouts accounted for 522.470 seconds, almost entirely
   T-12707 at 15:14 UTC. Four reached-test holds took 333.548 seconds.
   Eighteen incomplete submissions consumed 126.015 seconds. The other
   six took 7.490 seconds. A timeout is inconclusive. Reproduce T-12707
   with the same control before tuning its proof budget.
3. **Refused accepts trained the deadline.** In the Sampo ledger,
   970797 and 974631 took 1.900 and 3.252 seconds. Both lacked proof.
   Twice their p90 gave T-7473 only 6.504 seconds at 975457. A fix
   attempt followed at 975503 without a commit. Require successful
   accept samples in breaker.py and separate timeouts from code defects
   in lanepilot.py.
4. **Replay deadlines could expand.** For T-14706, 975603–975604
   show 379.98 seconds against 243.5. Loaded retries and confirmation
   could outlive the stage. All 373 recorded replay stops examined had
   ran=false and were skipped as if cached. Bound workers by the original
   deadline in selfgate.py. Keep explicit stops as backoff samples.
5. **Interrupted searches restarted.** After 973402, three incomplete
   lenses repeated two cheaper attempts at 975431 and 975505 on T-13995
   before escalation at 975519. The tip stayed at 170a30354293. The old
   log cannot establish complete input equality or avoidable cost.
   Require that equality before resuming in lanepilot.py. Record added
   evidence bytes and attempt usage in auditrun.py for future comparisons.

## December 21 at 20:42 UTC · Review cost, blocked landings and suite contention

1. **Returns and approvals limit throughput.** Of 142 ahead entries in
   the cached merge view, 86 were mechanically clean. Of those, 59
   lacked returns, 14 had stale returns, 11 had returns, two were
   reviewed and zero had current acceptance. Identify the 13 with
   returns or reviews by exact branch and tip before adding builders.
   The 268 unmerged-limit refusals are consequences of the backlog.
2. **Missing reads consume the shared review budget.** Between 18:35
   and 20:42 UTC the Sampo ledger recorded 16 review runs across four
   supervised tasks and 32 lens calls, including 17 read retries. The
   recorded outcomes include 21 missing readers, six approvals, four
   requests for changes and one absent verdict. All four pilot runs
   ended in exceptions. The changes found on a retry of T-13995 show
   why ignoring missing reads would be unsafe. These calls recorded no
   permission denials. The cause of each missing read remains unknown.
3. **One return dominates cost.** T-14090 accounts for 6,240,394 of
   9,792,161 review tokens (63.7%) over nine runs at two tips. The
   remaining tasks used 394,320 (T-14706), 720,581 (T-7473) and
   2,436,866 (T-13995). Review tokens include 8,074,577 cache reads.
   See ledger rows 974074–974635. Count evidence added and time left
   before treating every changed read request as useful.
4. **Review deadlines were obscured.** T-7473 ran 84.1 s with an 82.5 s
   limit and T-13995 ran 169.4 s with a 168.4 s limit (ledger 972872
   and 973402). Initial errors filled the 300-character messages at
   972882 and 973417. The private pilot fix preserves the original retry
   identity and surfaces the deadline and outstanding findings first.
5. **Nested verification can block its own parent.** The December 21
   native run on tree 4813417c4aa1 held the real suite lock while
   waiting for a child that needed the same lock. The Main test ran for
   1,034 s before it was stopped. WholeSuiteInALane hit 60 s. The parent
   completed the run in 4,798.6 s with six failing classes. See the local
   night/native/logs/1221-1916/log. Give the fixtures private slots
   and fail a recursive whole-suite request before waiting. External
   runs still queue. The filtered six-class check does not certify the
   full release.

## December 21 at 20:03 UTC · What delayed verified closes

1. **Acceptance and return gaps.** Of 85 clean merge candidates on the
   cached view, 72 had missing or stale returns and zero had current
   acceptance. The cap recorded 224 refusals. A mechanical merge cannot
   supply the missing evidence. Reconcile the 11 returned and two reviewed
   candidates first, checking exact current tips before use.
2. **Late close refusals.** Thirteen failed finish invocations used 926 of
   1,410 cumulative failed-tool seconds (65.7%). Separately, 98 ledger
   refusal rows for finish included 33 review, 15 scope and 11 documentation
   entries. One command may emit several rows. T-14543's first criterion
   ended in an unconditional success fallback. The ordinary silent assertion
   passed in the control test. Removing the fallback now reopens the check.
3. **Duplicate work and misleading status.** T-14092 had a strong close at
   18:57:40 followed at 18:57:58 by a duplicate finish. The latter recorded
   a new gate refusal, which runway correctly treated as revocation.
   Reject the duplicate before evaluating gates. Keep historical records.
4. **Competing checks.** The 19:16 native check waited 168 seconds for
   a slot while a full background check held slots. On an earlier run the
   first 190 classes accounted for 5,898 of 22,598 summed class seconds.
   Class count alone is a poor ETA. Scheduling and shared-pass behavior
   need a fresh measurement on the installed system.
5. **Cost attribution.** None of the 30 verified deliveries had matched
   token usage. The lead context monitor separately measured a median
   280,015.5 cache-read tokens across 2,906 turns in three days. The median
   cannot identify which messages are waste. Test bounded displays on
   identical inputs, then measure live calls after rollout.

T-14792 is a separate signal. The local ledger contained 431 decisions for
431 distinct tasks between 19:31:46 and 19:36:04 UTC, lines 971495–972203.
There were 347 raises and 84 plans. A second pass over the same inputs in
the Clock fixtures preserved both outcomes. Keep the alert for a future
change in volume. These events do not count as deliveries.

## December 21 at 19:02 UTC · A failed handoff and two sources of contention

* T-14706 returned at 18:53:50. Both review lenses passed. At 18:58:17 the
  pilot recorded a refusal for missing red-to-green evidence. The builder
  contract in lanes.brief_contract assigns that proof to the lead. The
  acceptance path in lanepilot._accept_once treated the refusal as a code
  finding. Replaying it called fix_round once. The revised path calls it
  zero times and keeps the gate until inputs change. A passing test alone
  cannot establish what the same test does on the previous implementation.
* At 18:59:12 the 16-CPU host had 82 Chrome processes below ten simultaneous
  Factory test workers. CPU pressure reached 55% over ten seconds. A burst
  of split methods can fill the whole executor. The scheduling tests bound
  those jobs and prove ordinary work can proceed. The observed burst does
  not establish the cause of the earlier reboot.
* Each distinct escape category used to ask for the full live set and, if
  unowned, the full archive. The 11-category fixture reproduced 22 loads.
  Two suffice for all those filing lookups. Editing an existing report also
  broke next week's deduplication because the lookup ignored its stored
  capture key. Old unkeyed filings still need the original line match.

## December 21 at 18:19 UTC · Why foreground finishes cost so much

In the 24 hours ending at 17:58 UTC seven Sampo refusals occupied 744.023 seconds.
Two associated with T-12707 took 119.925 and 522.067 seconds. That is 86.3% of
refusal time. One T-14765 call used 87.373 seconds. The other four together took
14.658 seconds. These are elapsed tool times, which include other work in the
same call. The replay in failures-716-results filters only Sampo tool records,
saves task IDs and fixed diagnostic categories and reconciles the total.
The local failures-716-results/reasons.log receipt has SHA-256 prefix
`7ccfe9fcef0c9369`. In file order the seven durations in milliseconds
were 1604, 325, 6183, 6546, 87373 (T-14765), 119925 and 522067
(both T-12707). The split and timings remain unverified from this checkout
alone.

The T-12707 log at 15:14:49 UTC records 126 passing tests across 11 modules,
then a 276.5-second timeout on the scratch control while a full suite was
running. The 15:51:26 note records an incomplete post-merge suite blocking a
later retry. A passing linked check does not show that undoing the change
fails its tests. Keep those verdicts separate. Run this proof alone after the
release check and record control, reversals and waits before changing its budget.
Neither the tool durations nor the overlap establish the cost of contention alone.

## December 21 at 13:00 UTC · Remaining verification cost

* The native `1221-1148` receipt recorded 19,518 CPU seconds, 22,806 occupied slot seconds and 821,813 Git processes in 2,625.8 elapsed seconds. A duration of 1,800 seconds would require 10.84 sustained CPU cores at that cost. The run averaged 7.43. Waiting overlapped useful work. Additional worker launches alone have no demonstrated benefit.
* On four private train and lane scenarios, branch reads at the measured sites fell from 120 to 76. All Git starts went from 2,975 to 2,931 and elapsed time from 55.6 to 55.4 seconds. That single pair supports the process count reduction only. See `calls-602-results/{prior,namedafter}`.
* A synthetic retired-method estimate dropped from 10,577 to 28 seconds. On the 7,754 recorded timings from the full check the estimate remained 24,341.5 total job seconds. The first filter took 1.126 CPU seconds versus 0.154 previously. Restricting the extra scan to uncertain entries took 0.304 versus 0.227 for the original in a new pair. Medians cover four alternating samples after warm-up. See `checks-604-results/estimate` and `release-607-results/trimmed`. These are estimation costs only.
* The Python caller checker rejected three valid results. On twelve synthetic files after the repair, median CPU rose from 7.577 to 8.001 ms for direct calls and 12.555 to 13.174 ms with bindings over 30 samples per case. Keep this correctness cost visible. See `calls-602-results/timing/log`.

## December 21 at 05:21 UTC · Cost of work still in flight after a reversal

The T-6673 control and 26 reversals took 3,244.4 seconds in the test runner. Recorded CPU was 11,274.21 seconds. Matching the 27 per-class sidecars assigns 1,192.75 seconds to the runner process through accounting and 10,081.46 to measured local attempts. Of the latter, 438.76 seconds belonged to classes named in a failure. Timing counters overlap and worker CPU is incomplete. The data cannot support subtracting all other attempts from wall time.

The runner schedules a large group in `plugin/tests/run.py::_submit_jobs`. A remote call already waiting in `_run_remote` can survive the local stop decision. A controlled callback held its future after a stop. Giving a likely witness a short lead can avoid launching those requests in the first place. The tradeoff is a slower green control if that witness takes time.

The replay of 22 reconstructed reversals placed a failing class in the first four positions in 15 cases. Six had an unsplit early class with two local attempts costing under four CPU seconds together and also had remote work. Their total elapsed time was 1,055 seconds before the change. This is the cost of those cases, not projected savings. See `proofcost-392-results/{NOTES.md,costs.csv,projected.json}` in the private records folder.

With the original control at 156.9 seconds and gaps between invocations at 28.833 seconds, the five-minute target leaves at most 4.395 seconds per reversal. Warm discovery and cache work alone cost about three CPU seconds in the replay. Compare the entire original control, all 26 pieces, the failure confirmations and interruption behavior before crediting this change. Never shrink the test selection for the timing comparison.

## December 21 at 04:06 UTC · Why individual proof runs take minutes

For T-6673 the production runner already received literal check preferences. The last observed delay was not entirely model time or queueing. The first 19 runs used 7,903.77 CPU seconds. One reversal reached 1,034 tests before finding a failure. Its first failure came from `test_lane_train.LeaseClashSkip`. Several others stopped after nine tests but still took about 40 seconds. See [the cost breakdown](../REPORT.md) and `metrics-359/first19.json` under the private evidence directory.

1. The class selection in `plugin/tests/run.py` switched from exact patterns to general discovery when the selection crossed the small-worker threshold. Ten modules imported the full directory. The paired fixture walked 38,716 IDs for 2,103 required methods. Decouple discovery from slot admission and retain existing small-module callbacks.
2. `_matching_records` reached `_units` across 1,819 blobs on a copy of the same class records. The existing memo lived only within one process. Each new reversal could parse every blob again. The new bounded summary retains only hashes and names. Verify source identity before reuse, keep the green-record digest gate and drain pending writes before saving.
3. `_suite_run` scheduled the requested thread count without accounting for slots reserved for small checks. The isolated four-slot run logged a 1,292-second wait with only its own process holding slots. A long internal wait can reorder jobs even while the machine remains busy. It does not mean the entire run was idle for 1,292 seconds. Use effective local width for broad runs and full-suite estimates. Keep the reservation available to short work.

These costs overlap. The runner tests establish selection equivalence and local resource behavior. Measuring how often a prioritized failing job is actually found earlier still requires an equivalent live or isolated mutation replay.

## December 21 at 03:15 UTC · Two stages kept the corrected check from closing the queue

The uncached runner on `e90dd8eafe` completed at 03:08:56 UTC. See the local run record `~/.cache/sampo/run-cache/a8ba6251713c6cfe.runs/01797822536685860214-4164913-w4a056f51.json`. The earlier assertion about an unreadable core file was incidental startup output from a toy repository. Both `test_run_cpu.EndToEnd` failures were cold starts measuring 0.26 CPU s against a 0.05 s synthetic history and a 0.20 s fixture floor. The no-op was counted as a regression and so was the short retry. The private control reproduced both errors deterministically. T-14736 keeps production thresholds and verifies that true 0.45 s and 0.60 s burns still fail. The third failure was a multi-ID merge exceeding 40.284 s in `helpers.py` and `forkcli.py`. The split-job summary had lost its traceback. Its underlying delay has not been reproduced. Removing the first unused landing report saved 33 of 1,229 Git starts in two trials, with mixed wall times.

The index measured 15,600 bytes against the existing 15,498-byte budget. A repeat check on the same revision passed the health gate after the initial three tests passed twice alone. The 03:10:55 UTC run reused the suite. The log at `night/close/check-AB2.log` was reused by the second invocation, so consult the timestamped run record for the raw suite. At 1,950.4 seconds this execution exceeded the 30-minute target by 150.4 seconds. The 571,275 Git starts are a suite-wide count. The smaller trace under `records/trace343` recorded 99 scratch snapshots in three train scenarios. Their work supports separate checks, so sharing an unchecked tree across writes could cause incorrect approval.

A fresh audit identified two additional defects in `cli._ablate`. One failed reversal on a widened module could grant undeserved credit. Conversely, a budget expiry returned an empty set of proven changes and replaced the narrower refusal. Regressions in `test_hunks.DeferredProbes` exercise both outcomes. The candidate repeats a successful supplement with a fresh control and identical selected changes under one deadline. Incomplete or contradictory trials retain the focused refusal. The real snapshot's two model-scene assets each selected `test_readme_figures.Check` separately. The conflict helper selected `test_audit_prep.ConflictGuest`. These selection checks do not close either task.

## December 21 · Why the release check stopped making progress

The run on `66a11714ee` hit its wall limit. Six remote exits of 137 came in the last seconds of the same deadline, with ten relevant checks green in isolation. This does not measure worker reliability. The important earlier change occurred on the local host. Its foreground rule activated around 00:35 UTC. `plugin/lib/sampo/cpu.py` counted the lead session and missed its Python suite. The shared scope received 25,000 microseconds per 100,000, one quarter of one CPU. Local green markers fell from 570 in the 20–25 minute interval to 17 in the 30–35 minute interval. Markers can be superseded and exclude work on other machines. The local retry started with one slot. At 01:25:38 its runner had received 21.9 seconds of CPU during 169 elapsed seconds and spent 146.9 seconds waiting to run.

Preserve the user's foreground allocation. The private app changes recognize the suite and explain an active limit before an uncached full check. The unchanged 15% policy across 16 logical CPUs permits up to 2.4 CPUs together. An explicit request to start a full check under the rule does not lift it. No measurement here predicts the speed of a remote worker or a model.

The next check began at 01:51:26 UTC on `01f0924449` after the restriction ended. Its local inventory failure reproduced independently. The selected hunk reversal in `cli._reverse_python_group` and the checked conflict edit in `callcards._apply_resolution` were new destinations. The focused tests for each feature had omitted the repository-wide inventory. The conservative count reached 222 against a ceiling of 220. Comparing the changed Python modules to `1874eab2ef` found exactly those two sites. See `records/compare318b/log` and `ab318red`. Review the actual write, its caller and its destination before expanding any inventory. Preserve the ceiling and count the directory handle as part of a relative destination.

The unconstrained run finished at 02:21 UTC. The suite reported 38,429 tests in 1,708.8 s, three failed classes and no unstarted jobs. In addition to the two inventory assertions, `test_shadow_run.PreviewDiscovery` still expected a call to `update_meta` after `66a038e178` moved the freeze to a locked write. A dry run must leave the file intact. The real launch must freeze exactly once. The last failure was `test_roles.Lean`. Instructions added in `99f96f3a89` pushed the resolver to 3,201 bytes against a 3,000-byte ceiling. See `night/close/check-AB.log` and `records/{ab318red,ab324red,repair325}`. The fixes retain all three constraints.

### Why a provisional red led to a redundant browser check

The `Joins` class in `plugin/tests/run.py` publishes the same unshareable state for a nonzero job, a skip, an expected failure or missing read coverage. A later flush can also refuse input confirmation. Gallery had a red marker but was absent from the three failing classes. The isolated rehearsal took 125.2 s and had two skips. Its cause cannot be inferred for the earlier run. Report the reason separately on new markers and keep the final runner verdict authoritative. The observer reads only local markers for the same repository, PID and start tick.

A separate 180 s wait occurred only when the join fixture ran after importing Sampo with sharing disabled. `mirror_env` transfers an operator switch to `FOREMAN_NO_JOIN`. Resetting just the newer spelling left the scratch runner unable to join. `records/env323red` reproduces the conflict. The native runner strips both variables, which explains the difference between the two invocations.

### Why a repeated plan can pass coverage and then take longer to close

`serve._apply_plan_worker` sends a file to `cli.plan_file`. The check counted proposal rows before testing whether their descriptions and commands differed. Two copies could appear to cover two edits. A 61-row replay saved 61 checks for eight distinct requirements. The private correction keeps the first occurrence of each exact pair on both intake paths. Deduplication alone also moved the meaning of references such as `AC 02` or `criteria 1 to 2`. Six failing examples in `records/padded314red` show why those plans require explicit renumbering before any write. The [baseline](BASELINE.md) separates these deterministic cases from delivery rates.

## December 20 · Failures before a worker starts and during restart

1. **Missing acceptance after consolidation.** Grouping requests obscured the difference between proving one aggregate change and satisfying each original. The [contract audit](LANE_REVIEW.md) found 1,769 unbound requirements. Only 74 had literal test links matching current files. This is a limit on what the train can safely verify. The recoverable delivery count is unknown.
2. **Double reservations and lost starts.** Two simulated overlapping calls to `lanes.idle_tick` each consumed one mature wait. A failed sixth spawn exhausted a daily budget despite five starts. The retry counter for a running worker never sees this failure. The new lock and refund fix both cases. A nine-process fixture held the third identical failure across restarts, emitted one event and let independent work through. This is a pre-launch bug and does not explain time spent inside a model.
3. **Lost handoff.** `serve._plan_fails_in` could throw on an invalid map or huge timestamp after taking the handoff. The only worker record could then be lost. Keep valid workers and valid backoff rows independently. See `records/bad259red`, `bad259green` and `native259`.
4. **False test failures.** An in-process pool could replace the interpreter after the fixture had cleared its import paths. `records/release260/log` line 459 was followed by 32 module errors. The exact stale signal is unknown. A forced stale check reached the replacement call in 2.9 seconds. Patch 133 prevents it in that test class. Production handoff is still exercised independently.

## December 20 · Two ways a verified close loses its turn

* The 40-task sweep checked for landing history without checking whether work could start. Eight ineligible tasks took slots. One deferred fixture closed ahead of a planned task. The ordinary manual transition is permitted, which made the missing scheduling check consequential. See [the matched replay](LANE_REVIEW.md).
* `cli._ablate` could miss an existing detector when it only tried edited tests. In the isolated `cli.affected` replay using the Sampo map at `1874eab2ef`, the T-14678 and T-12707 suites included the missing callers among 347 and 372 linked files. Both deferred and batch proofs skipped that fallback. Of 381 files for T-10830, the mapped, checked module for the generated SVG was `test_readme_figures`. The narrower fallback can now try it automatically. T-6673 still needs separate train coverage. These are membership checks, with historical touches and without live cache and graph edges. Recompute on the integrated tree.

## December 20 · Why an expensive close still refused T-6673

1. **Missing train coverage.** Reverting the union-file exception in `plugin/lib/sampo/lanes.py::_lease_clashes` left the nine selected modules green. A test in a different module already detected the issue. The suite chosen for the close still missed it. The saved failure is in `close/out/T-6673.finish`. The same gap existed for the trial head in a fixture merge without a trial. Replaying the two affected classes before and after adding train tests reproduced both gaps and both detections.
2. **Expensive ordering.** The acceptance criteria contain four literal `-k` filters without modules. The old `_proof_first` ignored all four. A full control plus fifteen broad reversals cost 3.57 CPU-hours. The private ordering change uses filters only when no named preference exists. The [paired results](BASELINE.md) establish lower cost for the six-class replay.
3. **Repeated setup.** The two slow guard classes each built the writer index for the same sources. Their measured cost fell with a shared per-run index. Git process volume has another cause. The train fixture runs real worktrees and checks publication at several boundaries. In a 21-lane profile, 63 review decisions each read a clean checkout even when no audit needed it.

**Evidence limit.** The exact 25-change selection at `1874eab2ef` matched the earlier selection digest. With two tests added, the direct probes caught every reversal. Twelve produced assertion failures and thirteen produced exceptions. For instance, reversing #14 removes an import used by #15. An exception can show a damaged program without isolating the intended behavior. Retain the actual acceptance checks and the complete integration gate. See `records/exact247`, `records/witness247b` and `records/checks245b`.

## December 20 · Repeated history work during proof and stale merge leases

1. **Repeated selection before a wider proof.** In `plugin/lib/sampo/cli.py`, `_ablate` can call `task_prove_hunks` twice on the very same snapshot. The second call repeated expensive forward and reverse blame, including move and copy detection. Four reads consumed 17.6 seconds of T-12707's 20.0-second earlier selection. In a fixture a widened proof performed eight history reads across its two runs. It needed four. New task edits can still change the proof obligations, so caching a verdict would be unsafe.
2. **Redundant history walks within a selection.** T-6673 took 1,100 Git calls to identify 25 runnable changes from 3,720. Of these, 1,002 were `rev-list`. The old `_own_hunks.cut_by_us` walked even single-parent ranges, then walked a merge again for every affected path. The new code performed 460 such walks. The remaining cost is real. The first pass still needed 28 blame calls and a control and mutations must follow selection.
3. **A completed task can still hold up an unaccepted lane.** The shared lane and train check in `plugin/lib/sampo/lanes.py::_lease_clashes` matched project, path and symbol but ignored owner completion. A paused T-9706 repair predated the newer merge policy and review hand-backs. On current base the new cases failed for done and dropped owners. The historical report of 37 lanes stopped predates the accepted-lane and prior-admission exceptions. No present-day count of recovered deliveries is available.

See the [paired selection measurements](BASELINE.md) and [independent rollback decisions](../DECISIONS.md). No proof class was removed from an actual close.

## December 20 · Where the last close attempts lost time

At 22:15 UTC, six finish refusals consumed 717.6 seconds in the last day. The failure report attributes 62.3% of recorded failure time to them. This is an upper bound on avoidable loss. A refusal can be the correct result. A further 383.1 seconds were one exit with code 1. See [windows and denominators](BASELINE.md).

* T-12707, T-14678 and T-10830 each had a test that could detect the change. `plugin/lib/sampo/cli.py::_deferred_probes` starts from tests touched by the task. A different module holding the assertion was absent, and the entire fallback exceeded the close budget. For T-14678 the fallback reported 22,578 recorded seconds over 793 modules. Patches 102 and 107 target those cases without relaxing verification.
* A green edited test followed by a red mutation can also mislead. A missing helper wrapped in another exception looked like task evidence. Two real T-14729 fixtures incorrectly obtained proof. The final exception chain now determines whether a missing helper explains the result. Printed exceptions alone still cannot invalidate the evidence.
* The broad worker check on a private tree took 720.5 s at one slot and 468.5 CPU s for 106 jobs. It spawned Git 6,630 times and fm 2,863 times. The three longest classes took 67, 56 and 49 seconds. This isolated run measures the test cost. It supplies no basis for increasing production concurrency.

## December 20 · Rechecking a change can cost more than implementing it

T-9589 crossed its proof gate at 20:57 UTC. The longest-first sort in `plugin/tests/run.py::plan` minimizes the tail when every class must finish. In `plugin/lib/sampo/cli.py::task_prove_hunks`, a reversal can end once one class has failed twice. A long unrelated class at the front can delay that answer. The existing stop rule limited work only after the right job got a slot.

* The changed modules required five test files. The brief explicitly named the two guest checks with `-k test_conflict_guest`. Trees `147c6ace412dfc2b`, `beb9ab2d6c294385` and `217bdc3c575d8336` ran 970, 1,023 and 1,017 tests before a named class supplied the only confirmed failure. These were deliberate mutations in scratch copies.
* The gate cost was hard to see. The 1,115.7-second close labeled 983.3 seconds as other. The control and nine reversal receipts alone explain 887.3 seconds. The missing timer was at the call to `_ablate` after the linked-check timer had ended.
* In the [paired replay](BASELINE.md), scheduling the criterion first saved 44.769 seconds. This isolates the scheduling effect on one mutation. A green reversal must still finish the whole set, and an irrelevant hint can cost a slot before a different class fails.

At 500 tasks per day, one serial path has 172.8 s per task. A T-9589-size close alone takes 6.46 such intervals. No observed frequency supports treating this hard case as the daily average.

## December 19 UTC · Three verified sources of wasted work

1. **Duplicated slot capacity.** At 17:36 UTC PID 3973884 held multiple CPU locks including number 3 in the temporary directory. PID 4174800 held number 3 in the login runtime on the same machine. Both could see the same private login directory. In `plugin/tests/run.py`, the old `_slot_folder` chose a directory from the caller's environment. A headless task finish and a login check could each use a separate pool of 14 slots on 16 logical CPUs. The two pools could admit up to 28 combined. The peak number actually running is unknown. The two-process replay in `test_slots.Slots` went from two successful claims to one. The desktop freeze itself has no confirmed single cause.
2. **Lost evidence on the ordinary train path.** The strict verification writer in `plugin/lib/sampo/lanes.py` kept batch evidence on the non-shareable path. A shareable train could execute a fresh native run with follow-up checks and leave a later close without the original module proof. In `test_pm_strict_batch.StrictBatch` the old proof was absent. The repair covers two original deliveries and still refuses changed or incomplete records. The impact depends on how many future tasks have an exact match. No credit for the historical 449-path overlap until actual repeats are measured.
3. **Repeated Git processes.** In `lanes.silent_reverts`, each lane path could require four blob lookups, even when the merge left that path alone. A base lookup, one name list and 24 groups of four reads cost 98 calls. Filtering with a second name list limits that case to seven calls when just one edited path was lost. A failed, truncated or ambiguous comparison still takes the original path. See `test_lanes.SilentRevert`.

These are additional findings from the running system and bounded replays. They explain duplicate work at three stages. They do not establish model quality, autonomous throughput, or the motive of any session. [Results and limits](../REPORT.md) separate the changes from the earlier operational baseline.

## December 19 UTC · Why verified work is still scarce

1. **Blocked intake and review.** Only six of 866 inbox captures have criteria. Of the 168 unmerged task branches, four returned and all four have additional holds. The integration of T-8289 changed reachability without settling its review. Repeated train scans cannot create the missing evidence. See [the lane review](LANE_REVIEW.md).
2. **Repeated full verification.** A green uncached suite on 90b8b08ba7 needed 3,450.8 seconds before the additional diagnostics. The previous two failing tests involved deferred startup imports and a changing guard input. The corrected inputs passed the complete suite without increasing the time limits. A single such release per task is incompatible with 500 deliveries per day. Even using just the suite time requires at least 20 verified deliveries per passing run with no idle time.
3. **Different state during task verification.** The 4769 close reused 445 modules but the residual run spent 261.7 seconds and failed five installer groups. The fixture supplied a fake home while a higher-priority state path stayed inherited. The independent full suite did not exercise that same launch boundary. The regression now tests real installation paths inside disposable directories. Once they had separate homes, each one could start a detached writer-index build. Explicitly disabling background work inside these fixtures cut observed peak memory from 3,151 to 510 MiB for 96 checks. See [the paired run](BASELINE.md).
4. **Repeated reads outlast the response budget.** One private worker spent 36,250 tokens without an edit. Semantically overlapping requests evaded exact-action matching and context trimming caused repeated restores. [The model experiment](LOCAL_EVAL.md) distinguishes an earlier intervention in a scripted test from proven coding quality.
5. **Unobserved usage looked like zero.** In `scripts/sampo_flow.py`, a missing Counter key returned zero even when there were no spend rows. A later linked pass supplied the denominator. That combination made a zero-cost result appear plausible. Original, partial and measured windows now have separate regression cases.

This ranking puts the size of the blocked population first and the cost of each attempt second. It does not sum overlapping tasks or assign forecast throughput to an untested routing change.

Release 4799 exposed three ways the earlier focused checks missed problems. The hold test still waited for a sleep after the implementation moved to file notifications. It reached the class limit of 1,280 seconds. In `smith.Run` the new early prompt and the old reset after repeated forced turns each worked alone. Together they let unchanged reads buy more time. In `cli._task_finish_body` the writer-free caller deferred prose and page proof together, while the receiving land needed the page proof before drafting prose. The [recovery record](../DECISIONS.md) identifies each change. All 16 failed classes and a new task-transition check passed together in 4808. An integrated release is still a separate gate.

## December 19 UTC · Why apparently landed work still needs intervention

1. The primary release and individual task checks are independent. Seven cold release attempts consumed [26,041 seconds](BASELINE.md#december-19-utc--cost-of-seven-failed-releases). At 4641, one simulator announced a process before it was ready, and a parity test compared a transient slow-hook diagnostic as a durable output. The worktree can contain the intended code and still lack a release receipt. Check both the release and the per-task evidence after integration.
2. T-11454 exposed two interpretations of the same log. At b447839975, lanes._capped scanned only colon-form blocks, while blocked._block_entry also recognized legacy assignments. A newer manual block could leave an old automatic recovery eligible. An ordinary note with block wording could also replace the recorded cause. Control 4701 reproduced both before 31a4ccd930. A recovery cap is still separate from a pilot's permission to edit.
3. At the same revision, lanes._lane_ptier scored a move from agent instructions into ordinary documentation using only the destination. Control 4701 measured small where normal was required. f1a946d4d8 tests the destination, source and literal path handling. This protects the review decision for future lanes.
4. In T-9983 a readable list could still prevent both previews. The network kind selector was replaced before drawing. Invalid inputs also reached validation output with quoted private details. See [the review](LANE_REVIEW.md) and the three separate changes in [the decision log](../DECISIONS.md). A passing historical preview test did not cover these inputs.
5. The history scan repeated Git calls for equal checks. [The T-13178 replay](BASELINE.md#december-19-utc--queue-integration-and-history-reads) held eight missing positions constant while removing 78 calls. This addresses one stage of intake. Release time still dominates the observed recovery window.

## December 19 UTC · Extra work despite green unit checks

- The pre-review PATH check only saw the first command. A missing program after a simple conjunction still consumed a review launch. The [paired fixture](BASELINE.md) detected the second missing program while keeping all three controls. Warm brief lookup cost stayed approximately 0.009 ms at the median. It does not explain minutes of waiting in these cases.
- A 200 response reset the browser failure counter before the first complete event. An unreadable frame therefore retried forever and retained an unread stream. Run 4425 still showed reconnecting after 30 seconds. Run 4427 checked the third refusal, teardown, increasing waits and subsequent recovery from one bad frame. A replayed prefix at the same cursor cannot reset this limit.
- Two presence calculations disagreed at 90 seconds of silence. One also missed pending machines, and the org stream never saw the stored transition. The shared transaction now publishes the change once. It still needs a read or an accepted report to notice silence. Idle wall-clock changes alone do not generate an event.

## December 19 UTC · A missing profile wasted a full release attempt

The first failing decision was launching a strict verifier with an empty private CLAUDE_CONFIG_DIR and no guard baseline. This was a recovery setup error. The native doctor correctly refused missing measured files. The next targeted run also showed why replay must establish a real comparison. Neither failure implicates an agent's intent or a bad merge. The release had already used 15,352 CPU seconds. The budget, guard and coverage rules should stay intact.

The new preflight runs before verify_scratch in lanes._pm_green_at on the current Sampo checkout with a strict isolated profile. It checks for required context and replay inputs. Missing input returns 124 and no credit. An existing file still needs a passing native diagnostic. See [the measurements](BASELINE.md) and [tests](../DECISIONS.md).

## December 18 UTC · The unused last slot and misread landing evidence

* In fixture 4023 the pool reported one free slot and an empty queue with a retained checkout ready. In serve._run_pool the urgent planner's eligibility had already withheld that slot before _plan_start could refuse its budget or busy accelerator. The corrected test 4025 requires a resume that tick, one refused submission, and a separate expiring wait with no failure debit. The same pool can now revisit dependencies using the actual lane stack. The serial path still requires them closed.
* The dependency reader used subject text for undos. Three Git fixtures at 4010 produced the wrong decision on a custom undo, a misleading title and a restored change. Reading the target SHA keeps eligibility separate from strict full-history close evidence. On 300 IDs T-14301 through T-14600 at 6b9c8b6268 the final reader preserved all 31 positive results. Six warm reads used median Python CPU about 9.3 → 11.1 ms each. The correct reader costs slightly more.
* Failure to start a model, a broken benchmark stream or a missing case could look like useful capacity. The first-level error, incomplete responses, late release, stale assignment and inconsistent workloads are covered by the orchestrator tests. This evidence comes from fake endpoints. Actual sustained model quality and capacity are unknown.

## December 18 UTC · A small close can read the entire coverage history

In the T-9983 preview investigation, test selection reached the 900 MiB soft limit at about 20:50:42. The host had roughly 45 GiB available. I stopped the reader at 20:51:15 when memory stalls appeared. The cache alone reproduced the issue under a 530 MiB data limit. The old reader materialized 22,029,186 Python integers spread over 5,711 classes. The indexed file was only 121 MiB. Compact integer arrays retained all IDs at 167,520 KiB peak RSS. The full read-only selection finished at 328,388 KiB peak in 23.806 s under a 60% CPU quota.

The 1,338 selected files have overlapping causes. Recorded coverage contributed 1,323, rule tests 299 and hub symbols 52. T-9983 had eleven attributed commits. Its only edit to core.py in 2e8b6ee55d affected _private_read. Comparing the first base to current trunk also sees other authors' intervening changes. A broad fallback reached 5,088 classes on several core keys. Investigate exact landed ranges and coverage on intervening changes before narrowing. Never suppress a required check to make the number smaller.

The write path also decoded every class while holding the shared lock. In the isolated 900-class sample a one-class update decoded 3,290 records. With unchanged path IDs it now decodes four records and carries the others through intact. The sample preserved the full decoded digest. Evidence is private under write3947 and reboot3910.

## December 18 UTC · Why the verifier continued under memory pressure

The kernel logged a **global out-of-memory event** at 20:22:21 UTC in the previous boot. Two Python processes were killed. Their parentage is unknown. The desktop, browser, game and Sampo verifier were sharing 60 GiB without swap. At that instant the game used about 8,908 MiB of RSS, the browser 7,992 MiB and the 37 Python processes 3,280 MiB, including about 1.3 GiB for the test controller. Shared memory and slab also occupied substantial space. Do not add those counters to RSS. No evidence establishes one program as the sole cause.

Run 3864 started at 19:43:51. The previous boot's private `load.jsonl` shows 5,876 MiB available at 20:15:48, 4,513 at 20:19:08, and 4,187 at 20:20:09 with memory full avg10 at 55.51%. The last sample at 20:23:15 showed 3,898 MiB, load 145.28 and full avg10 at 75.74%. The machine rebooted at 20:24:44. There was no final result.

The Sampo controller in `plugin/tests/run.py` took a slot, then imported fixture code through `classes`. The defaults in `plugin/tests/helpers.py` changed the floor from 6,144 MiB to 1 and the ceiling from 10% to 100%. The next admission was effectively blind to pressure. An isolated import of test_proof.py in discovery3913 changed a 5,000 MiB sample from held to admitted. Discovery3926 now keeps it held before and after. Test fixtures retain their controlled environment. The previous process had no independent hard memory ceiling. I let that run continue after the first low-memory observations. The recovery wrapper now stops on a foreground reservation, a low reserve or persistent pressure, and checks kernel-enforced aggregate limits before executing the verifier.

The current worker issue is separate. Switching between busy, refused and unfinished holds previously reset the failure count. After 96238a9d4f a third failed attempt escalates even across a handoff. Dependency release does not spend a failure attempt. f069e9b544 also prevents recovery of a missing Git reading from being mistaken for new code.

## December 18 UTC · Release pressure and the cost of verification

**One process can generate a large memory spike.** During release 3864 load reached 25.10 at 19:52:48 UTC. Available memory fell to 7,273 MiB at 19:52:58. The test_guard_sampo.StateEnvAsk process had 3,591,152 KiB of anonymous proportional memory at 19:53:14 and exited by 19:53:28. Browser and other tests overlapped. This does not explain all machine use. A 640 MiB data limit reproduced a swallowed MemoryError in fmguard._subst_bodies via _state_walk and state_env_run. For 60,000 opening substitutions the body-only call copied 3,599,940,000 unused suffix characters.

At 12,000 openers, cold isolated process peak RSS fell from 167,516 to 86,440 KiB (48% lower) and parser CPU from 66.45 to 6.49 ms (90% lower). The revised walk handled 60,000 at 89,140 KiB and 35.6 ms. All 20,000 deterministic comparisons matched across four flag combinations. In fixture 3878 the complete 109-test class peaked at 158,516 KiB with no refused allocation. The live proportional sample and the fixture RSS have different denominators. Repeat under the release load before quantifying machine savings. Sources include gate3864/load.jsonl, mem3874.py and alloc3877/{cold,compare} in the private recovery evidence.

**A small remainder can cost more foreground time than the entire assigned gate.** In the 19:48 sizing replay, T-9983, T-11560 and T-14313 each linked 1,338 files. Eighteen remained after proof reuse. They represented 1,984 recorded seconds and a 1,548-second allowance on two slots, above 1,500. T-8000 went from 1,154 to 13 with 988 recorded seconds. Subtraction before sizing could force slow foreground work, and unscoped reversal probes could repeat the same original selection per hunk. These are overlapping sets. Do not total them or claim measured time saved. See cli._close_affected and cli._ablate. Rerun after a fresh batch.

**Duplicate intake and false warnings.** Three overlapping security hooks requested the same capture before d91a44eaaf. One did so afterward. A failed append could also mark a finding accounted for. A separate parked-task replay reported a 3,000-second warning after the blocker reopened because the actual event was task_set. The monitoring change affects operator attention. It cannot unblock work on its own.

## December 18 UTC · First failures after the green release

* The release passed but individual closes rebuilt mixed commands. In cli._batch_remainder an all-module parser rejected a class selector or a literal secondary UI command. The captured invocations for T-14268, T-9589, T-13054, T-8000 and T-14433 already had 1,209/1,223, 1,321/1,339, 497/506, 1,141/1,154 and 1,321/1,339 module or linked-file counts respectively. The five private shape3808 cases retain identical command suffixes on the repair branch. These are counts of eligible work, not seconds saved. No proof applies across different trees or environments.
* T-8000, T-14268 and T-11758 each stopped at the direct reader gate. A generic list hid which readers actually lacked a complete result. Direct misses were test_serve, then test_guard_interp_leftovers, test_leftover_procs and test_sandbox, then test_private_terms and test_serve. T-8000 also needs actionlint on the close path. Stop blind retries. A suite with an intentional skip can be green while the module proof remains incomplete. T-9983 and T-14313 illustrate the same issue with an installed foldcheck module.
* T-14296's close then reached a different gate. The first of 27 reversals restored an older module description and the behavioral check still passed. Preserve that refusal. A passing acceptance command alone cannot attest to every hunk.
* T-14275's private native preview passed. An independent reproduction with U+0085, U+2028 or U+2029 inside a branch name made the vanished-lane warning repeat. Git delimits these rows with LF. Python splitlines consumed legal name characters. This escaped the original fixture with an ordinary branch name.
* The 30-minute shadow trial proves the controllers can wait safely. A named task fixes the runner width at one. The ordinary worker policy requires a session route. A zero spend limit can still reach watchers and notifications. Never interpret shadow ticks as builds or use a budget cap as a network boundary.

## December 18 UTC · 18:09 live latency release failure

Cold run bdc25ffcee0599cb on 5bfe3b8fc2 took 2,644.4 s and 19,192 CPU seconds for 37,306 tests across 5,729 jobs. No cache hits, joins or unstarted classes. One failure held all 45 records. In plugin/tests/test_speed_promises.py the Stop hook exceeded 150 ms with p95 of 194.8 and 152.9 ms. At 17:42:23 UTC the 3692 sampler recorded Live alongside seven other test classes. Load was 12.08 on 16 logical CPUs and CPU pressure 7.52 percent, below the busy thresholds of 16 and 10 percent.

A separate 25-call Stop profile in the same scratch scenario had a 246.2 ms first call and 48.9 ms median. Host competition is a plausible contributor. These samples cannot distinguish every source of latency. The runner demonstrably scheduled the parallel load during the latency test. Isolate that test without changing its budget. Keep the full cold release and subsequent hook diagnostic mandatory.

## December 18 UTC · Cost evidence failure

A Sampo cost reader returned zero for missing data. Its close gate matched the words “all-in” without a measurement. Both failures can make a pipeline change look cheaper than it is. At 17:54 UTC, four done records in the active brief store still had a pending measurement line, T-10931, T-12842, T-12877 and T-8915. Cost evidence remains outstanding. This alone cannot determine whether their functional work was correct.

The initial 24 hours before T-14108 and T-14505 had 51 and 64 landed tasks respectively and zero recorded model replies. Both baselines are unknown. With 48 hours on each side of the first integration, all four windows contain replies.

| Task and integration on Dec 16 UTC | Replies before / after | UTC hour bins with replies before / after | Unique landings before / after | Estimated USD per landed lane before / after |
|---|---:|---:|---:|---:|
| T-14108, 585f63c726 at 05:19:17 | 29,106 / 9,156 | 19 / 21 | 100 / 61 | 14.641853 / 6.058053 |
| T-14505, f14d43b494 at 15:59:51 | 17,479 / 9,842 | 8 / 31 | 102 / 46 | 6.472462 / 10.178832 |

Read Sampo transcript families only. Use the accounting of `sampo cost --all-in` with the November 22 price table. Restrict usage timestamps and cost._trunk_merges to each half-open interval. Count each reply ID once and each landed task once per interval. Divide allin.rollup total USD by the landing count. Receipts cost3736, cost3741 and cost3743 contain only aggregates. Changing activity, sparse coverage, external recovery work and concurrent changes rule out causal attribution. These figures do not measure billed dollars or cost per verified result.

## December 18 UTC · Release 3618 on 9021e782ae

Run 652c0592333e9c88 ended at 17:14:08 UTC. 37,303 tests, 5,729 classes, zero cached, joined or unrun, two failed jobs. 2,625.9 seconds elapsed and 19,227.36 CPU seconds. The six follow-up checks did not run. All 45 pending records remain open. Across 263 samples at ten-second intervals, lowest MemAvailable was 11,468 MiB and peak one-minute load was 21.26. The final samples included a single CheckCounts job.

The first failure was a fixture ignoring the suite's config directory requirement. The second was two successive TreeChanged refusals at fmguard._build_stamped. A test reproduced both refusals using concurrent bytecode creation. The exact files changed during the original run were not logged. See [reproduction and rollback](../DECISIONS.md).

## December 18 UTC · Review costs and coverage

A read-only ledger replay with lanepilot.cache_report over 14 days ending 16:50 UTC on 9021e782ae found 8,969 pilot_lens events. Of 7,730 rows with verdicts, 1,403 reported hits and 6,327 misses (18.15% hits). The other 1,239 were unresolved. Adversary recorded 209/2,030 hits, edge 329/1,704, intent 405/2,066, maintainer 231/965 and operator 229/965. Historical rows lack a digest. Repetition across tasks and savings in tokens or dollars remain unknown. Retain the independent checks on misses.

A separate coverage fault could make review look faster by dropping a changed path. Line splitting or quoting altered valid names containing tabs, quotes, backslashes, U+0085 or U+2028. A landing could look like a documentation change with code still in scope. core, cli and map now preserve Git path bytes where unambiguous. Incomplete history, ambiguous CR/LF or replacement characters and unsupported C-quoted hunks still stop proof. See the [20-task comparison and regressions](../DECISIONS.md).

## December 18 UTC · Cold run a4f2bd176d793fed

* 13 classes involve tree identity. Ordinary Python imports created untracked bytecode during an otherwise read-only check. T-13855 correctly rejected a different tree but the command created that change itself. This affected ToolProof, AffectedPairs, both task ergonomics classes, four NoTaskGate classes, CurrentWorkerProof, BatchTasksPerWorker, NotVerified and Train. A separate Worker case restored a protected source after a worker edit, making the worker's bytecode stale. The verifier removed it after pinning. Compare 3586–3590 and 3604. The native guard must still detect an untracked source or a modified dependency.
* PipelineLanesTrainFirst and ExpressTrainsTogether. A parallel close committed the changelog mid-run. The generic file-change refusal bypassed train._close's retry for trunk movement. trace3593 records six such differences, with identical environment and committed code tree on either side. Keep the original evidence invalid, accept only a new successful run, and keep manual escalation for other changes.
* KalevalaWatch. An overlapping exam read reset the shared selector between the stored seal and generation-zero checks. The watcher reported an intact tower unsealed, so no restart ran. A deterministic two-thread fixture reproduced the wrong state. Nested mandate and exam comparisons independently exposed two further stale selector reads.
* SpawnBudget exceeded its unchanged limit by one. core.merged_in requested history for equal endpoints. OptionInventory traced a project selector through the automation profile's directory rather than its command. ParkLines combined timestamp-only assumptions with an exact accepted tip. Repeat wrote a counter into the measured checkout. Replay timed out during baseline creation. The three full corpus reads were expensive and path-sensitive in private copies, but the precise contribution of host contention is unknown.

See the [decision log](../DECISIONS.md) for the test IDs and what each repair changes.

## December 18 UTC · What makes a late finish expensive

On build 9af83dff1e, compare the 131 previously screened tasks with five later candidates T-14677 through T-14681. The 136 include 45 below M and 91 at M or above. For the latter, take core.task_base to HEAD, the code paths selected by cli._own_view(...).proof_files and cli._proof_path, and count zero-context regions with git diff --no-ext-diff --no-textconv --no-renames -U0. Across all 91 the median is 766. Three have zero. 67 exceed 100, 51 exceed 600 and 39 exceed 1,000. The total is 103,776 with extensive overlap. This is potential scope. A first failure can end a proof long before the remaining checks.

For 87 with at least one region attributed to a landing or individual credited commit, the same calculation gives 102,725 across the broad ranges versus 3,183 summed across the individual changes. This includes T-14370 at 721 versus nine and T-13390 at 2,152 versus 56. A sum can count nested changes twice, miss interactions or include changes later undone. Using the smaller count without checking ownership would risk false credit. See private scope3570.json and scope3571.json.

The earlier single-file rule could narrow none of these 91. The first obstacle for 47 was a missing lane or recorded start. For 37 it was task status. Three had no code, two changed multiple files, one had mixed history and one had an earlier base. Delayed review and loss of the lane leave unrelated edits on the verification path. Preserve the source tree, own changes, reviewed tip and independent checks at landing. Do not infer ownership from filenames alone.

T-14484 was one of the two multi-file examples. A private Git replay retained both the card and mcp.py while reducing seven potential regions to four. The earlier start, landing's first parent and reviewed files agree. Only mcp.py has disjoint later edits. For T-13723 both files drifted. Keep its ordinary comparison. A correct scope still needs the actual tests to catch every regression.

## December 18 UTC · Why the slow train blamed the survivor

For T-14632, land 3531858-1797452831 train 1 at 21:58:08 UTC on December 16 named T-14592 alone. The Sampo land.log lines 57427–57442 show three inputs. T-14601 failed a combined recover.py change. T-8640 failed the shape checks. The train also compared failing classes with the base and hit its limit for extra modules. Three Stop lock waits were logged. Smoke, shape and timing account for 2.3, 2,828.8 and 377.2 seconds of the 5,160.7-second gate. That leaves 1,952.4 seconds unassigned. The log shows a first union failure about 36 minutes after train start. It cannot price that proof alone. There is no evidence that the survivor alone caused the increase over the 1,760.7-second reference.

For T-14610, land 1628122-1797443781 train 4 at 20:18:08 UTC on December 16, lines 57282–57287 show T-8640 excluded before the gate and T-14455 landed. The gate took 2,019.6 seconds, 12.7 outside those three measured phases. Landing took 22.7 seconds against 7.6 seconds. The old record cannot distinguish publication locks, Git and recording. train._train_times stored only winners on partial success and file_speed_tasks asked for a culprit. Now both the train and the alert retain excluded IDs. New gate and land intervals partition their respective clocks. A controlled replay must still establish any speedup.

A separate correctness issue affects retries of a combined edit. train._union_proof treated a different named failure as success and could clear an interrupted result against the base. _proved keyed that decision by the merged tree alone. The regression fixtures showed both false passes. They establish mechanisms only. Neither incident is proof that these paths approved an actual faulty lane.

## December 18 UTC · Four causes behind 57 failing classes

* 44 test_lanepilot_fix classes, eight test_lanepilot and two test_baseline_close shared simulated reviewers. They returned markdown and then crashed parsing the repair prompt as an initial review. The former parser accepted a heading even after a nonzero repair exit. 85b7a2c6b9 correctly ended that fallback. In the first 60 retained failures, 37 contain StopIteration. In 3518 both sampled pilot classes failed again. At 3b283abd19 all 54 classes passed 251 tests in six groups. test_lanepilot.AuditRefusedRetry still rejects the failed repair.
* test_fastpath.GuardReplay in test_bash and test_monitor raised fmguard.IndexBroken at fmguard.py in _build_stamped. A sibling import changing bytecode during the read reproduced this twice. Isolating the test copy gave 16 passes including actual Rust and Python hook comparisons, fixture 3526. The production check still rejects a changed tree.
* test_hooks.Subagents expected two trailing events after the stop hook gained a third timing event. All eight checks in 3527 passed with explicit ordering, identity and timing assertions.
* test_scheduler_flow.SchedulerFlow used three incomplete doubles without task metadata. Six errors in 3518 became zero in 3528, 26 passing tests. A new split test rejects both inherited-only and wrong-tree evidence.

The affected modules escaped narrow first-pass testing. Keep a representative reviewer round, the scheduler guard, the complete hook event check and a real native command comparison in preflight when changing those paths. The full diagnostic sequence is still required.

## December 18 UTC · Merge retries and early exits

1. T-14365. Seven of 13 historical pilot messages missed the existing retry-limit handler. Real numbered removal and import failure text differed from the recognizer. ce8aa2c7c2 narrows a remedy to the observed shapes. replay3461.json records a read-only replay of the original objects against 8ab23d0a8f in a disposable Git repository. Both passes agreed. Eleven reached dry synchronization and seven had conflicts (T-14331, 14333, 14334, 14337, 14350, 14353, 14354). The other four concern a closed parent (14330), dirty checkouts (14332, 14336) or a moved tip (14335). The empty change for 14351 cannot prove a merge. Recheck 14352 before acceptance. No automatic merge or new follow-up was justified.
2. T-8145. An exact tip mismatch could still fall through to integer-second time comparisons in core.finished_lanes. A different Git commit became eligible for the merge queue during the same second. Fixture 3494 reproduced this in a fresh walk, 3495 checks both fresh and cached paths. Eligibility does not establish a bad landing. Independently, a failed stacked merge could clear a red probe with no tests. The new single ordered pass preserves dependency order and demands a completed result.
3. T-14544 and T-7770. Full coverage could be lost either when a failure appeared inherited while other classes remained unrun, or when one native footer covered a multi-command check. Preserve the native selection, all command stages, tree and environment. Rejecting an early failure saves a wide run. A green preliminary screen can add work. See [the isolated controls](INBOX_REVIEW.md).
4. T-14322 and T-14249. In the latest seven-day sample, calls carrying at least 200k input tokens consumed 43.74% of weighted usage. This is an opportunity to test smaller contexts on paired tasks. The existing data do not measure which tokens were irrelevant or let us infer a model quality change. The [baseline](BASELINE.md) separates those measurements from recovery-day traffic.

## December 18 UTC · Completion and reviewer behavior on the staged build

* The same task could be closed twice through either verb. From November 20 through December 18 at 14:16 UTC there were 2,311 task_done records for 1,663 IDs. 365 IDs repeated. T-7986 recorded 13 done lines interleaved with land attempts. These totals include legitimate reopenings. They are an upper bound on waste. Since December 16 UTC all 54 rows had distinct IDs. Fixture 3421 isolated the duplicate write without a reopen.
* The pilot could pay for the same failed search at each level. In the nested test_lanepilot.AuditRefusedRetry fixture a repeated transient denial made six calls and a fixed denial made three. With per-lens stops those counts became two and one. The same refused input in the next pass made zero calls. An invalid reply followed by a nonzero repair containing a successful markdown header previously produced a clean audit. The regression covers both denied and ordinary failures and retains a successful repair control. Count savings in the fixture only.
* Rolling up the four friction signals against the project ledger with a fresh disposable cache took 4,192.5 ms cold and 120.85 ms median on seven subsequent reads with the process memo cleared. At 899af746c7, checkpointing took 1,052.7 ms cold and 3.18 ms warm. The signal sets matched for T-10428, T-14601, T-13626, T-8045, T-11548, T-10812 and T-14592, then T-10428 again. This is a small single-host timing for a new check only.
* Of 851 queued entries at 14:19 UTC, 47 planned and 22 active entries had every step and criterion checked. Existing assignments, dependencies and outstanding proof still matter. Both report formats agreed on 38 urgent, 138 blocked in the project and 33 verified in the last day at the fixed cutoff of 14:19:28. The conservative seven-day close and arrival rates were 9.0 and 252.6 per day. The queue cannot drain at those rates. The first 23 inspected entries included ten assigned, three dependent, eight lacking a plan and two requiring proof review. T-14564 was the first of the last group. It used to be the first suggested independent plan. See the [split-contract audit](INBOX_REVIEW.md) for a related source of repeat work.

## December 18 UTC · Test and review costs

In 1,934 retained Sampo runs from December 14 at 22:59:16 through December 18 at 13:34:33 UTC, 25 full verification runs accounted for 367,861.21 of 632,940.81 CPU seconds (58.1%). Unsuccessful runs across all origins accounted for 486,124.80 seconds (76.8%). Those populations overlap. The 87 verify runs used 399,085.04 seconds, 1,770 builder runs 168,780.64, 70 land runs 52,167.19 and seven probes 12,907.94. No ship run was retained. The costliest opportunity is preventing avoidable failed full runs.

Of 5,690 latest green class samples, 1,335 had a whole-tree footprint. They cost 11,167.42 of 17,628.39 CPU seconds (63.3%). These are latest samples across runs. The complete runner hash participates in every key. Across the primary first-parent history during this interval 70 edits produced 67 distinct runner blobs. No evidence shows that all were executed. Historical active cache misses by class are unavailable. Use `python3 plugin/tests/cachecost.py --classes` on the staged implementation after new runs accumulate. Private aggregates and reproduction commands are under .fm-scratch/batch3376c/notes.md.

On 6058746e12 the 20,000-commit first-parent scan yielded 2,587 squash candidates after excluding merges. The first 144 produced identical ordered files in the per-commit and batch implementations. Time was 0.9834 s versus 0.0717 s and 0.0413 s on either side. All candidates took 0.349 s in 11 batch calls. This measures only Git file retrieval. On 2,500 synthetic tasks, one warmup and five alternating warm samples per version, median builder return time fell from 78.7 ms to 33.9 ms (57%). A simulated pilot and an already marked task isolate handoff cost. The historical 65-second delay remains unattributed.

For T-14249 run `python3 scripts/sampo_flow.py --review-rounds --start 2026-12-04T13:43:00Z --end 2026-12-18T13:43:00Z`. Of 2,927 cost rows, 1,516 were Haiku reviews for 326 tasks that had only M-class pilot records in the window. All tiers were inferred. There were 119 Haiku-to-Sonnet escalation events on medium tasks, 113 with code run_failed. No safe per-round pairing exists. There were 444 runs listing five lenses with 1,038,281,137 cache reads and 146,944,798 cache creation tokens. The 452 single-lens runs had 145,749,611 reads and 23,356,699 creation tokens. These groups differ in review scope and retries. No historical run recorded a per-call stop reason. Keep the 8,000-token limit and five-way maximum while collecting future measurements. A causal parallelism comparison requires the same cases and model under both widths.

## December 18 UTC · Lost merge evidence, 12:39

A task can pass review and the suite and still be unsafe to close. On the 11:57 build three members had matching reviewed, accepted and returned tips. Each first-parent delivery contained precisely the reviewed diff. The ordinary first-parent task lookup could only see the wrapper. The old scope fallback included files brought in by a prior train. A second failure then held the lane because editing a commit subject leaves the previous object in the reflog. Of five older objects, four had the same sole parent and tree as a delivered commit. The fifth shared a patch with a different base, so the stage still holds it. See [the screen](LANE_REVIEW.md) and [proof checks](SAMPO_MAP.md).

Bringing in a tree-neutral branch can separately change which commit the reviewer sees. A trial with c66009d5d6 replaced three sources because the parser trusted the newest traversal match. Comparing first-parent ownership, subjects and lane ancestry preserved all three. A whole-history walk costs more on a cold cache. This is a correctness change and has no measured delivery-rate gain.

## December 18 UTC · Review waits and cold task closure

* Eight notices for T-14555 include land.log lines 59213, 59471 and 59724. The pilot held the same tip for a sealed fixture. Train review already knew that asking again would do nothing. Both timers saw a nonempty list and launched anyway. The fix checks current review eligibility at dispatch, preserving the task in status and leaving all proof requirements in place.
* In the cold T-4881 screen a lookup for green tests accounted for 83.5% of profiled time. cli._tests_linked called map.load, rebuilding churn, fix history, ledger joins and library suggestions. Only the tests field was used. The new lookup shares the existing join, skips unrelated history and avoids writing a partial map. See [paired measurements](BASELINE.md).
* Overrun confirmation bypassed the time throttle but still trusted a repeated directory timestamp. A record could settle before a signal and remain unseen. The new regression resets a temporary directory timestamp after a settlement. It failed before the change and passed with a fresh final read.
* Headless fresh launches missed the fix suggestion path used by interactive briefs. Missing session joins and late briefs left no valid causal comparisons in the observed sample. A model-quality explanation cannot be inferred from missing observations.

## December 18 UTC · The first call could invalidate a complete suite

In release 3157 one cold startup blocked 45 post-merge records after a 43-minute suite. The first startup calls hooks._heal_note, py.heal and py._worktree_clean. Git can reread files that might have changed in the same timestamp window as a new index. Fixture 3231 measured 530.56 ms in diff-files alone before a refresh. The strict build already compiles candidate sources. Validate stat data there and compare the staged tree again. Slow repeated startup has separate causes including reloading the same briefs for Next, double compilation of cold regular expressions and eagerly importing lane code. The [measurements](BASELINE.md) separate full and sparse paths. A fast empty reboot scan alone still leaves selfcheck.split loading lanes.

The failure was expensive because the strict receipt is created after every required check. A successful test report alone cannot recover ownership, linked eligibility or ordered diagnostics. Screen the actual benchmark early without release credit. The scheduler suspension also left a separate timer eligible for automatic landing. The project-level hold covers that path.

## December 18 UTC · Why work waited while capacity was free

* **A planning reservation could starve a runnable resume.** In plugin/lib/sampo/serve.py, _plan_start checked the 40-round yield stop, while _plan_urgent_wanted reserved a slot even during the stop. A one-slot pool reported an empty queue with a resumable lane. The stop can last 86,400 seconds. The observed result was zero launches during the fixture. After 6b25f6cb7 the waiting lane resumed and normal urgent priority returned at expiry. Actual hours lost are unknown.
* **A stale review request kept blocking selection.** Sampo's land.log had 26 T-12661 notices through line 59211, including 25 with no outstanding request. The project ledger recorded change findings at 815522 and 815525, then exceptions at 815532 and 815976. At 815977 a 2,700 s review had lasted 2,775.8 s. A previous request survived the newer timeout and cooldown. T-12685 and T-6419 also matched the narrow signature. The repair preserves review requirements. Details are in [the inbox review](INBOX_REVIEW.md).
* **Background work was started through a separate path.** Suspending the old scheduler did not disable the night timer. A replay of the already rejected 168a7ee1d4 started while the corrected tree was ready. The fix brings automatic verifier startup under the same hold checks. It does not cancel an explicitly claimed manual run.
* **The first attempt at a branch audit could never finish in its scheduler budget on this sample.** The walk needed 19.471 s including 18.812 s in 108 Git log calls. A one-second foreground budget would discard the scan. The new worker moves the walk off the scheduling path and reads only the task ownership headers. It still pays the Git cost. The 17.627 s repeat used warm filesystem caches and a different load, so the timing difference cannot establish a speedup.
* **The first outcome could be attributed to a later intervention.** The last 50,000 events contained 165 tasks with finishes. Across 7,350 finish records for 4,581 tasks, ten recent outcomes differed from their first recorded result. Six were attributed to a split brief absent at the first finish. Workset.class_gate used the first result within the tail and any split in all history. The new decision keeps the recent cohort, takes the actual first finish and uses the latest preceding note. Red-first uses the earliest flag before the first finish, and the latest twenty comparable lanes.
* **An expired time limit could admit new work.** The outer loop checked contract.over before entering the pool, which could process the entire queue without returning. Both 3192 fixtures launched one worker after expiry. Both now launch zero. The active-session case completes one session and admits no replacement. The bound controls admission, so a long-running current job can still take time.

## December 18 UTC · Failure analysis for ad4d1abf7fd704cc

The short pass missed a cross-module dependency. Registering Interrupt changed three inventories outside the default selection. The remaining failures involved two outdated fixtures, a changed weekly stop and incomplete process cleanup. Running the same seven classes in test2582 (green3141) reproduced six of seven. The last failure recurred separately with a real child (4801). The scheduler stayed suspended throughout.

| Failure group | Where it broke | What exposed it |
|---|---|---|
| Three hook inventories | T-13496 registered Interrupt without a Spar payload, a Smith event disposition or an updated showcase count. | Native green3145 ran the three affected classes plus test_pm_first_failure in 3.6 s and failed all three inventories. The separate-session probe caught a shared session suppressing subsequent Stop coverage. Green3150 passed the same 18 tests in 3.5 s. |
| Two stale fixtures | serve._mark_resume reads a brief before the first retry. lanes._land_start checks project metadata and launch holds. The old tests returned a string and omitted project state. | 4901 and 4904. The corrected tests assert exactly one recovery, no cooldown on a blocked launch, and throttling when permitted. |
| One budget boundary | T-10815 made the default 80% weekly stop decisive on a pace hold. The older T-6311 test still expected an 85% session to continue. | test_hooks.StopOnlyWaits now checks the original preparation rule at 79%, the exact threshold at 80% and the old 85% case. |
| One orphaned drill process | drill._run_stage treated a terminated leader and pipe EOF as proof of exit of the entire tree. A separate session can still be exiting. | test_drill.Descendant reproduced under isolation. Check PID and start time within one cleanup deadline, preserving the existing signal policy. |

The schedule cost is shared. The seven classes caused one rejected 2,617-second suite. Use [the measured load](BASELINE.md) when sizing the next pass. Additional parallel builders would contend with verification and cannot correct these failures.

## December 18 UTC · Acceptance and local comparison

1. A successful criterion could write an untracked file or create an empty commit. Both previously inherited the audit, even when the status view had cached the earlier Git state. Test case `test_accept_check.Starts.test_a_lane_that_changes_during_criteria_cannot_inherit_the_audit` failed both controls. At 975e756aee the original review and a fresh tree and tip must agree before the first stamp. This isolates a correctness problem. Its production incidence is unknown.
2. The same acceptance called worktree_tree repeatedly to ask about one revision. A test that introduced an edit after the names read put the new file in the patch without naming it. At 745d467412 the names, patch and lens decision use a single full tree object. A subsequent review still sees the edit. The final stamp uses a fresh check.
3. On the same 17 ShapeBatch cases, the main Python process issued 6,126 Git calls at db2b1bc19 and 5,748 after both changes. That saves 378 calls, 6.17%. Timings were 50.192 and 44.760 seconds during concurrent verification. A single pair cannot establish a deployment latency improvement. Evidence is in the private green3099 and green3107 output, obtained with the same Python audit hook, on the same CPU pair. Forked child calls are excluded. The previous full 5e1dd3509d10e879 run reported 888,213 Git spawns across all jobs. The sample ratio does not apply to that entire count.
4. The local watcher used the selected model for its label, then launched its child with an unregistered name. See [the local probe](LOCAL_EVAL.md). A pre-generation error says nothing about the model's reasoning. Keep these cases separate from measured quality failures.

## December 18 UTC · 09:43 release failures

The [release](BASELINE.md) uncovered three distinct issues. The count is by failed test, with no inference that the same number of production tasks was lost.

1. Thirteen issue-sync and inbox postback cases. The new lazy import in eco exposed a fixture patch that missed Git's remote reachability query and returned an empty Git tree on another path. A synthetic commit was never pushed. Both direct and native runners failed. See test_triggers.IssueSync and test_inbox_more.PostBack.
2. Four planning cases. The evidence check read methods missing from a synthetic brief in three lint cases. The fourth case submitted an approved replacement when testing risk text. Real detached briefs and separate approval cases exercise these requirements now.
3. One lane preview case. Git commits on opposite sides of a whole second legitimately sort newest first. A controlled timestamp difference reproduces the failure.

Separately, `land_start.json` and the 09:03:33 lane land completion show a 236-second job overlapping the live release claim. The night timer invokes lanes.idle_tick independently of a running scheduler. Two conflict stops occurred at 09:00:55 and 09:00:57, followed by a resolver giving up on T-12388. There is no evidence this caused the 18 test failures. It is an independent source of repeated work.

## December 18 UTC · 09:38 branch checks

* T-5083. A repeated big close could replace the pending record, drop the claim and erase additional checks. The joined suite path also lost check obligations. See `test_big_close`, `test_postmerge` and `test_pm_behind_checks` at 4eac9477e. These bugs waste runs or give incomplete coverage.
* T-9719 and T-8834. A generic failure message discarded the stop cause before the next builder decision. The runner could treat a verified return like an unfinished one or repeat an interrupted step with no change. Tests in `test_lanes` and `test_serve` exercise per-cause recovery.
* T-4306. Backfilled older messages can follow a new one and displace it outside the tail the Stop hook reads. The [bounded decision benchmark](BASELINE.md) tests this ordering. It does not guarantee detection at arbitrary positions.
* T-10812. Filtering a serialized gallery missed quoted terms and could replace a numeric token, a required field name or SVG content. The earlier inventory measured whether a writer called a filter. It did not decode and validate these outputs. Keep the export blocked pending the new cases.

## December 18 UTC · 09:21 further findings

* Concurrent Chromium software rendering contributed to the CPU pressure during the 09:00 UTC suite. One old `test_factory_web.ServedShot` kept rendering to the 40-second poll for a cookie flush. It then accepted any nonempty screenshot. The [paired result](BASELINE.md) isolates one test. Several contrast jobs were also running. The joint peak cannot be attributed to this test alone.
* A false close *prompt* is distinct from a false ledger verdict. The previous `hooks._lane_ahead` ignored a recorded branch and `_on_trunk` treated an empty Git failure as deletion. Both gave wrong advice in the two reproductions in `test_drive_side.CantMove`.
* At the weekly hold, the side-work gate checked pace but the fallback queue prompt still demanded a focus. Even a delivery already on trunk could be presented as new work. The 95% fixture in `test_drive_cutoff` reproduced both paths. A second independent spending problem let a muted trigger with no remaining brief bypass its daily budget.
* Missing progress in the inbox included a routing defect. A global text replacement of a short name inside longer paths could create a false topic match. The new case in `test_discovered_fold.Fold` proves that the independent defect remains visible.

## December 18 UTC · The missing regression tests

After 9cadf767bc, workset._local required the project to decide whether the model could be called. redfirst._job and redfirst.finding_tests still passed just the prompt. The first caught the argument error and recorded a writer that never answered. The second discarded the proposed test. Neither reached a model. A model upgrade would leave both errors in place. A mock accepted the incorrect signature in the review path, while an older working-set stub rejected the correct signature and simulated a local outage, exercising the fallback instead.

Run ac898f2912291fef identifies the failing assertion and the missing keyword in test_lanes.RedFirst.test_a_huge_assertion_message_stays_red_and_its_failure_lines_are_cut. The owner checks now exercise the real local wrapper and the pilot-to-finding dispatch. They never invoke a live endpoint. The 08:55 isolated reproduction had one failed criterion, two review errors and a successful corrected working-set fixture. All four passed after the call-site repair.

## December 18 UTC · Hidden work on each prompt and ambiguous worker output

* T-14327. A prompt signs its event in core.prompt_sealer via selfgate. The import trace from test_bench_hooks.HotPathImports identified hooks.py line 4127, core.py line 7022, then selfgate.py lines 21 and 23 on 878f1a223d. Moving only those imports left the same dependencies in steer, selfstate and other readers. The existing tests protected heavy imports in tool events and one goal reader in prompt events. The ordinary prompt now has its own guard against four unnecessary imports. See [paired CPU measurements](BASELINE.md).
* T-10491. The task ID was local to a registration, while the path in work.path was global. Two synthetic projects with T-0001 and identical titles shared an output directory. A report with no project owner appeared in the other project's history. Another fixture changed the directory before writing BRIEF.md and redirected it to the other project. The fix uses project-local directories throughout, checks the task file and writes relative to an open folder. The direct state-write guard remains in place.

## December 18 UTC · Three losses at completion

**A failed test command can hide a missing test.** In a private copy of 07c9690e4, task prove overlaid 1,115 files for T-8000. The starting code lacked repo_shape_cmd, which the newer test_lane_train.py imported indirectly. T-9039 failed in test setup when helpers.py tried to patch absent consent_overridden. Both formerly produced proof. In plugin/lib/sampo/cli.py, task_prove accepted the nonzero status after core.incomplete_check missed both cases. A later success on an explicit failure request could also credit a broken fixture. The repaired predicates keep the failures visible and exclude these pairs from regression evidence. An independent journal probe showed five jobs and a stale oversized PID before repair, three distinct lock winners and no such record afterwards. The routing probe changed from one spurious capture to zero while retaining the unused flag. Both probes reached their assertions.

**The mutation check can target unrelated changes.** The T-9589 merge 34e88fbf59 changed seven text hunks in three code files. cli._proof_snapshot selected 1,516 on this build. T-10812 had 29 versus 1,244. Proving those broader changes by the original task's tests does not establish which task owns them. Of 31 open M/L handoffs with identical accepted, reviewed and second-parent tips, 19 had a single green landing, the same code file set and no additional code credit or touched paths. Only two of those 19 reversed cleanly as one patch with one line of context. Both still had dependencies. These counts are a diagnostic screen. No proof was transferred, and ambiguous changes still need reconstruction. See the private proof2947 snapshot.

**An incomplete search makes the common case expensive.** The early alphabetical candidates for recover.forget spent the 1.5 MB parsing budget on mentions of the words in separate places. serve._inhibit was absent from the smaller graph. The complete scan in wired._close_rows consumed 97% of CPU samples from a dry T-8000 finish. Qualified references now get first use of the same budget. Only graph reachability can establish a positive result. The ordinary full scan still runs when the smaller graph is inconclusive. [Measurements](BASELINE.md) cover both paths.

## December 18 UTC · Two avoidable sources of repeated work

* A status refresh was paying for the whole queue. In plugin/lib/sampo/concerns.py, _fold called _unlanded before identifying which tasks a concern actually links. With 898 concerns and 11,076 briefs that sent 1,053 lane or branch records through scheduler and Git checks. Only 99 tasks could affect a landed verdict and just one of those carried a lane. In the [paired measurement](BASELINE.md), the Git phase accounted for 6.885 of 8.226 seconds. The fix preserves dirty, missing, timed-out, parked and ahead-of-build checks. The new cache does not replace the scheduler's broader result.
* The six-report T-14687 was a false recurrence. A recorded answer removed K-186048 from the open list. steerrecur._acted_at looked only for repeat events, then interpreted the lack of an open-list intervention as a failure. It counted all six old reports again. The repaired path counts reports after that answer. This explains a specific unwanted task, without assuming that other recurrence records can be dropped. A separate case, T-10279, has an unresolved mismatch between the requested trigger label and the tests.

## December 18 UTC · Time lost inside the guard

The replay slowdown was visible even without any model, network access or tool execution. Profiling identified plugin/lib/fmguard.py between check_bash, _target_cats, _possible, classify_read and _variants. Expanded loops and nested substitutions revisit identical candidate paths from many possible working directories. In one four-second instrumented sample 34,860 read classifications covered just 103 distinct paths. A second case exceeded 32,768 cache entries. Caching paths alone was insufficient. Sharing the parent walk and retaining the symlink checks reduced the measured 5,000-command run by 523.5 seconds. See docs/BASELINE.md for coverage and limits.

This cost is independent of queue slots. T-7318 also spent 397 of 518 seconds waiting for slots with 14 jobs on a 16-CPU host. One unrelated outbox test failed there and passed twice in isolation. There is no proof that slot pressure caused the failure. Sampo must still check the combined revision.

## December 18 UTC · Two paths that lose a reviewed change

A direct hand merge can have the correct two parents and lack a pending record. The pilot task finishes at 05:23:56 and 05:26:18 UTC entered verifying for 58909b472f68 and f87e4e386d4d. Both had strong native checks. Neither had an individual post-merge file. The normal train calls lanes.pm_record, but a direct Git publication does not. A verifier looking only at pending rows had no reason to test them. The recovery command in 6839f9ee3a queues missing checks under the train, publication and project locks. It never replaces failed or unreadable evidence.

On the same build, the T-13451 and T-13454 returns reached the first-parent chain through T-13460. The earlier system searched commit messages separately for each task and reported both as missing. The two children each recorded 35 resume_park events from December 14 through 16. Those events are not evidence of 70 model calls. Their host recorded four strong task_done events before its post-merge success, yet its current state was verifying. Counting events overstates throughput. See [the lane evidence](LANE_REVIEW.md) and the 05:40 measurement in [the report](../REPORT.md).

A focused failure test then reproduced lost task contracts. Clearing a section persisted immediately before its replacements were prepared. An exception in the next step could leave zero checks or a partial new plan, which prevented a clean retry. The repaired paths stage changes before saving. In test_trunk_red_capture the interrupted planner must be able to try again without duplicating its checks.

## December 18 UTC · Two measured losses before productive work

The standalone sandbox suite timed out after 131.183 seconds overall. A sandboxed `task evidence --run true` had spent the 120-second command deadline trying to open idle, read-only CPU slot files for writing. In plugin/tests/run.py, _take now retries only EROFS on Linux with a read-only descriptor on the same existing file. It still requires a regular file, matching device and inode and the same exclusive lock. It never creates an alternate pool. Tests cover a busy slot from either side, unchanged bytes, symlinks, absent slots and a denied open. Repeating the 94-test module finished in 12.431 seconds with one optional Docker check skipped. The earlier run failed, so this comparison measures removal of a timeout. With no pre-existing pool the isolated fixture failed separately. The worker test now uses the private runtime mount that the real sandbox creates. All 16 focused checks passed. The production rule for an unavailable slot remains unchanged.

Claude's harness reported 211,850 tokens for four first attempts that stopped before editing, 530,874 for the subsequent builds and corrections and 394,603 for their reviews. That totals **1,137,327 reported tokens** for four integrated code changes, about 284,332 per change. These counts include repeated context and exclude the lead, triage, design and my own work. Cache splits and monetary cost are unknown. They are a separate measurement from Sampo's usage events. Do not add them to the reported rolling ratios or count integrations as verified deliveries. The initial four holds consumed 18.6% of the measured pilot tokens. The measured cost of the holds bounds the potential saving on these same four attempts.

The initial builders could not edit because hooks._lane_tasks requires a runnable native assignment. All four targets were captured. The failure was dispatch before a cheap ownership check. The new screen in scripts/sampo_lanes.py rejects these launches before the model is called. It must be invoked by the supervisor. It changes no production dispatch policy.

## December 18 UTC · A dependency graph can miss a circular acceptance condition

Of 88 open manual closures, 61 resolve through dropped T-13455 to T-14235. The earlier contract itself requires two of those waiting tasks to finish. T-14235 also combined an unrelated eight-member lane. Two repairs it waits on arrived inside T-13460 and lack their own first-parent records. See [the dependency and merge evidence](LANE_REVIEW.md). A larger worker pool cannot satisfy those requirements. Separate the prerequisites from the outcome checks and retain the per-task proof requirements.

## December 18 UTC · Correcting the verifier environment

My private verification wrapper propagated PYTHONDONTWRITEBYTECODE=1 to every child. A launcher can use python3 -B without exporting that restriction to other processes. Python's bytecode flag also governs two application caches. py._rx_save skips the compiled regular expressions and recall._kept skips its JSON writes. Every new hook or CLI process can then repeat work. This is independent of test result reuse.

At 74b4ce8592 the run 85880b25309e3da3 took 86 minutes 49 seconds and reported ten failing cases in seven groups. The UI step did not run. The three cache groups failed again in 2.3 seconds with the inherited flag. With the flag removed all 23 tests from the seven groups passed in 66.5 seconds on the same source. Four groups had timing or timeout failures. Their passing retry used two jobs and a different load, so the cache effect on their timings is not isolated. These failures cannot establish an unrelated application regression or explain the entire historical backlog.

A second attempt at 366e48fc41, receipt 134f32d22d70ac92, stopped in 109 seconds in the preliminary repository check. I had covered the new module in the detailed map but missed the separate legacy import rule. The old and new import paths must return the same object. I reversed the incomplete feature at 2f930833f on the repair branch. With that backout 68 checks passed. I then restored it with plugin/lib/fmdeliverable.py and the matching top-level index entry. The net change to 366e48fc41 was five lines. Two manifest checks failed in the sparse checkout. Including the tracked .sampo/fleet and plugins/foreman-design folders there made all 180 tests pass on the same staged tree. The original sparse selection is in .fm-scratch/selection2679. Restore it in the repair checkout only with `git sparse-checkout set --stdin < .fm-scratch/selection2679` after leaving this workload.

To retire the feature after cc817c8c6a, revert that commit, which reintroduced the feature with its wrapper. Keep the independent inbound map entry. The older reversal instructions describe the earlier integration only. Run test_rename_aliases, test_rename_scan, test_docs.PluginFiles, test_doctor.CodeTreeDocs and test_board_verbs on the same tree before publication.

The next native run on cc817c8c6a took 48 minutes 17 seconds. Receipt 26854ef43cfb5627 identified one failing group, BuilderCheckConfine. The parser knew that --spec had a value. The guard did not. I backed out the feature again on the repair branch in 0f05b10ae. All 36 control checks passed. Restoring it with explicit tests reproduced three assertion failures. At f9b1c1820b, fmguard.check_args consumes the value in both accepted spellings. Confined builders still cannot pass --spec. No gate modification, new verb permission, deployment or send is granted. The broader selection passed 320 tests. From cc817c8c6a to f9b1c1820b only the guard and regression tests changed. Reverting f9b1c1820b alone removes the checker and restores the earlier guard. Use test_guard_exec_vectors.BuilderCheckConfine and test_builder_wide_check in the preflight on every check parser change.

The corrected launcher rejects an inherited no-write flag, checks the child interpreter and still prohibits both cached test results and joined runs. For a quick preflight, run `python3 plugin/tests/run.py -j 2 test_fmpy.RegexPrograms test_recall.KeptPlaybooks test_recall.KeptVerbDocs test_speed_promises.Live test_hook_cpu_budgets.Live test_watch.UiCost test_outcome_probes.Probes` in a fresh private writable export. Keep read-only harness policies intact and use a clean verifier for this workload. Reproduce the original failure only in a disposable fixture. The evidence is in gate2633.path, original2674, combined2675 and finalgate2675.py under sampo-flow/.fm-scratch.

## December 18 UTC · One source read per wiring check

The previous graph builder parsed cli.py and lanes.py again when filtering the default path. An edit between parses could change the automatic view without changing the optional view. In the failing control, lanes.preflight appeared wired though the first snapshot reached it only via an optional action. A green check could then mask an unwired feature. The new graph shares the unmodified nodes and copies only changed parents. Editing the file between invocations is visible on the next scan. This addresses both the false positive and the redundant parsing. See test_wired.DefaultPath and the paired timing in [the report](../REPORT.md).

A separate release failure explains how green feature tests stranded a port. PluginFiles lists top-level wrappers, while doctor.missing_modules checks every Python module in sampo/ against the complete map. A new direct module needs a detailed map entry. The isolated release doctor exposed the missing one in the first deliverable integration. The correction and backout are in [the decision log](../DECISIONS.md).

## December 18 UTC · Why a green criterion still stopped at finish

On fec85cdc27 six original criteria and six before-and-after checks passed. All six still stopped at the first surviving reversal. Two were real gaps in operator-facing coverage, the event label and the remote installation help. Four were changes to comments or docstrings. The first failures left 8, 19, 19, 17, 34 and 5 later checks unrun in task order. Several overlap because T-14677–79 share files. The proof cost cannot be divided by a count of unique tasks without accounting for those intersections.

There is no evidence of deliberate obstruction in this sequence. The planner and acceptance tests model behavior at the brief level. The final gate also expects every individual zero-context diff hunk to be detectable by the selected tests. Earlier checks never asked if an isolated textual reversal could change behavior. The first surviving hunk blocks the rest of that proof. The durable records are batch2586/*-close2612 and the selective retries in *-close2616. Early comparison of scoped diffs and original acceptance criteria is cheaper than repeated full attempts. No skip or waiver was applied.

## December 18 UTC · Where startup and parallel verification spent time

The diagnostic environment prevented fresh processes from keeping compiled Python modules. In the 20-sample hook test all 16 fixtures exceeded their budgets. Writable private caches reduced total wall time from 127.65 to 28.75 seconds. One first-start issue remained. With the normal doctor preparation it still reached 159.2 ms against a 150 ms budget. The benchmark definition at 20 samples uses the maximum. Thresholds and sample selection stayed unchanged.

A profile pointed to 22,772 lstat calls in py.heal. Git marked 17,858 entries skipped in the disposable checkout, including 17,770 under a missing .sampo directory. One flagged entry sends _worktree_clean to the full size check because an existing skipped file may still be damaged. Rechecking each child of the absent directory consumed work with no additional information. Sixteen alternating dry runs on the same sparse checkout gave a median of 50.835 ms before and 26.825 ms after 3de4e5053f. The primary checkout had 22,772 ordinary entries. A warm session on it need not see this improvement.

The separate cost center is test admission. During two concurrent groups on fec85cdc27, the native launcher attributed 31 of 32 seconds on T-14680 and 74 of 89 seconds on T-14681 to slot waits. These waits can overlap useful work. T-14677 consumed 114.7 CPU seconds and 87.2 seconds of wall time. Its repeated real-tree scans took about 20 seconds each. Measure one shared, identical-tree census against fresh process and stale-edit controls before adding workers. Never reuse a receipt for a different command or tree.

## December 17 UTC · Evidence after the second clean full run

The measured bottleneck moved from a failing suite to proof and ownership. The December 17 window ending 23:46:06 had 14 starts and no same-window delivery from those starts. A fast model cannot supply a missing return, an eligible review or the historical comparison for a changed guard. The 201 unmerged task tips and 43 pending merge records overlap. See [lane review](LANE_REVIEW.md) and [remaining checks](../GAPS.md).

A slow reversal exposed an independent lock problem. At 23:08:41 UTC two isolated T-14667 workers each held their own project log lock on descriptor 6 and waited for the same inode on descriptor 7 in locks_lock_inode_wait. This happened after restoring the older save_brief call inside _raise. The 481-second wait belonged to a deliberately reverted implementation. 1e7277bc5c bounds automatic trials and keeps incomplete evidence open. It does not establish that every production lock is safe.

Cold run 809e850c70b545ef on d58de84c50 failed private sink and configuration checks. Run 9fef091f72c1a48c on f91c451dde failed the hands example, terms privacy and prompt inventory. Local tests had omitted cross-cutting documentation and privacy contracts. Registering the prompt, requiring private reads and executing the complete example fixed those failures. The next full run e2f647bc5b78587a passed. Reproduce all three classes before another large run.

## December 17 UTC · Why the train and verifier still limit progress

The seven days ending at 20:33 UTC contain 29 trains, 25 lanes landed and 16.49 train-hours. Only 14 of 28 nonempty attempts landed anything. Five trains landed multiple lanes. The observed 1.516 lanes per train-hour is 3.1% of the 49.6 target on T-10604. To deliver 500 per day requires 20.83 verified deliveries per wall hour. Even with perfect uptime and verification, one train stream sustaining that historical mix would need a 13.7× increase if every delivery went through it. These are different denominators. The current target reader found no matching complete uncached probe for any of 80 historical tips, so the verified share on those tips remains unknown. Private evidence is in .fm-scratch/train2458.json in the sibling worktree.

1. **No candidate ready.** The 20:48 preview returned zero lanes. Each of the 21 current returns still lacks an independent release condition. The [review table](LANE_REVIEW.md) shows the primary reason for each. Repeating the sweep cannot recover the four lost task boundaries, a dirty checkout or a refused review. Two reports now expose the recorded stops. A human or a separate recovery worker still has to resolve the underlying issue.
2. **Rejected runs hid their own costs.** Eight rejected gated trains booked all 23,855.8 s as waiting. In `train.py` an exception discarded the stage times when no lane landed. A proven 91.2-second gate appeared as zero. New records preserve the timings. The actual split for those eight is unknowable from this counter. Ten successful gated trains spent 28,973.3 of 31,095.0 seconds in gates, or 93.2%. Optimize successful test work and isolate the first failed member before adding builders.
3. **Repeated verification.** The close ran the same 73 tests at two priorities. A fresh receipt was rejected solely because the acceptance run used priority. Four ordinary closes now use the exact evidence from their own check. A fifth with no eligible receipt still ran the real check. Independent obligations stay open.
4. **Replaying context per lane.** The former steer lookup rescanned recent ledger text for each task and missed archived instructions. Three paired reads over 21 real returns cut median wall time from 10.027 s to 0.302 s with identical output. The pilot also ran a self-change replay for read-only plans. It now names applicable checks still due and performs them on real reviews. The 16.676 s empty sweep took most of its time before lane planning. The measured lookup reduction cannot be applied to the whole sweep.
5. **Proof noise across workers.** A global checkout count in `test_bench_family.Versions` changed by one during run 70415f8a85473084. That single assertion stopped the UI stage and left 26 checks outstanding. Benchmark cleanup could prune unrelated registrations. Check the exact registration, and remove only what the current benchmark created. No evidence identifies the specific concurrent process behind the count change.

A separate ledger bias inflated the catch rate at acceptance. Successful checks on a stamped lane now log their actual scope. A successful review does not prove the later merge. These changes address observed behavior. They supply no evidence of deliberate interference by a Claude session or a general model quality improvement.

## December 17 UTC · Nine reproduced failures

For each row, the same regression on the historical parent failed an assertion, passed on the listed repair and passed again on c6d1f0d754. The private .fm-scratch/witness2417.path report records exact selectors, full revisions and output. These 27 observations isolate specific behavior. Passing one assertion is insufficient to close its whole task.

| Task | Parent | Repair | First incorrect decision |
|---|---|---|---|
| T-14294 | dab14c23bf | 454552af09 | Held the land lock through pre-run and both finishes, leaving an intervening edit unchecked. |
| T-14444 | 76e526352e | c2b5bc686c | Set builder_returned despite an unreadable tip. A worker could seem finished while its work was unavailable. |
| T-14481 | 5de4c47442 | 9ad67ecd6e | Removed the escalation before confirming a worker had exited. A busy lane lost its retry path. |
| T-14382 | e606cfb832 | 3f53240437 | A lost acknowledgement after delivery escaped the original deadline. A fresh call could duplicate work. |
| T-14261 | 8b0fa67c4b | ebedd36df0 | A partial startup marker could outlive the caller's timeout. Budget the lock and the entire readiness line. |
| T-14607 | 0d82f2b7a3 | df03636180 | Split jobs exhausted local admission behind the same run's jobs. The method test returned 124. A longer overall deadline fails to address that wait. |
| T-14532 | a091f6eeec | 98adaae73e | The scratch control could consume all remaining proof time, leaving zero for the actual mutation test. |
| T-14446 | 8b0fa67c4b | 5de4c47442 | Three quiet waits triggered five dry scans. Reuse the in-memory repaired briefs and the two time windows. A later idle-sweep test caught another unnecessary scan. |
| T-14598 | 5e4384c2f3 | d45ade4246 | A load message displaced the identity of the command that failed. Structured results preserve the failed gate and count. |

The highest observed waiting costs still come from full verification, stale acceptance and conflicting changes. A faster classifier cannot remove the requirement for fresh proof. See [the current lane review](LANE_REVIEW.md) and [the measurements](BASELINE.md).

## December 17 UTC · New evidence from recovery

The order below reflects observed exposure. Counts overlap and do not add up to a delivery forecast.

1. **Review and integration are out of sync.** All 201 tips lacked current acceptance. Actual Git trials found 190 conflicts. Eleven clean applications still have review, return or ownership gaps. Rechecking all 201 in a single train would reproduce those problems. Start with the clean subset, then recover individual behaviors from older branches. See [the review matrix](LANE_REVIEW.md).
2. **The history of a file can be much larger than the repair.** T-13314's three named commits overlap one another and later CLI checks. In cli._proof_snapshot the strict historical reversal cannot prove unique ownership, so it retains the full range. A display edit then survives the test for a selector change. T-12918 took 454.4 seconds to reject the first of 880 changes. The right boundary is an immutable owned revision captured at dispatch. No rewrite of past evidence can supply that boundary.
3. **A late discovery can waste an entire close.** cli._claimed refreshed persisted documentation before the proposed impact was saved. T-14639 passed a dry check, then failed after 83.3 seconds for two named reports. The temporary preflight view now includes incoming references without granting permission to edit. Three regression cases reproduced first.
4. **Some contexts spend most of their bytes repeating requirements.** On T-12053, T-12596 and T-12164 the compact view rendered 591 numbered rows for 72 distinct text and state combinations. Execution already caches exact commands per close. The worker prompt sampled the first three rows even when identical. Coalescing display and selecting distinct checks saves context without changing stored evidence.
5. **The verifier still had load-sensitive and stale fixtures.** The cold run c34b7f4eff14b804 failed three tests in two classes. A mocked builder returned no status. The peer review fixture relied on available memory at two different times. A simulated change from 8,191 to 8,192 MB reproduced both peer failures. The real readings at failure are unknown. The corrected tests exercise the real memory boundary and completion type. Production protections still apply.

Observed at 19:11 UTC, the rolling window had 342 unmerged-limit observations, 149 missing-reader attempts and 85 escalations. These are event counts. A waiting agent can generate several. The comparison does not identify which model would have produced better code or establish intentional obstruction.

## December 17 UTC · Where work is being lost

The recovery inventory and flow2340 cover one Sampo checkout. These counts overlap. Rank reflects the first barrier to a verified result. Converting affected objects into engineering hours would require measured per-stage yields.

1. **Verification cannot consume all results.** At 18:12, 16 of 27 strong closes lacked linked proof. T-14409 spent 27.3 s verifying and another 29.0 s on an oversized fallback. T-14472 repeated a 78.3 s linked command immediately after T-14471. A return code alone can hide skipped stages or a stale worker response. Check cli._close_affected, cli._shape_run_stands_in and run.py's _run_remote.
2. **There is no fully aligned train candidate among 201 refs.** The largest groups are 73 missing returns, 51 requests for changes and 28 outside the open index. Another 21 have current returns, 17 lack a reliable binding, ten have stale returns and one has mismatched acceptance. Firing more builders cannot grant reviews. In serve._next_retry a stale refusal could consume the only retry slot. The earlier one-shot sweep could also miss a request while another sweep held the lock.
3. **Task preparation and reporting distort the queue.** Among 3,696 nondeferred tasks, 1,990 have no recorded criterion and 2,019 have no verify command. Most are early intake. Two active and four verifying tasks lack commands. Manual verification may be appropriate, but evidence must be explicit. Forty-nine tasks account for 1,223 duplicate criteria. In T-14577, problems.kind misread the word “held” in 54 successful re-admission notices over 35 passes as failures. A three-pass fixture reproduced a phantom chronic report.
4. **A stopped or exited worker can still obstruct another attempt.** The T-6083 control reproduced a late file write after the group leader returned. An unbounded second wait after timeout could also hand off a lane too early. Guard ownership before signaling, keep the claim on uncertainty and bound the wait. A child in a separate session is outside this evidence.
5. **Some model comparisons were invalid.** A failed held-out case could be filed back into the training queue. Two of 21 synthetic comparison pairs lacked two valid grades. Five generated card fixtures passed without meaningful output checks or a deliberate failure. Fixing the benchmark does not improve the model's reasoning by itself. Split the model report and test fresh held-out cases before changing routing.

### What blocked the 18:26 run

* In test_concerns.Fold, 20 and 200 simulated lanes took 26 and 206 Git calls. The fixture omitted checked_at after 73cff9092f added expiry to lanes._LaneReads.clean. Each cached fact was therefore unknown. In f1615d272e a fresh sample still has constant cost and each single stale or undated sample adds one Git lookup and catches the untracked edit. This is a fixture correction. No runtime speedup is inferred.
* The token expiry repair ae06f2c041 changed the Factory source without a corresponding current review record. The shipped record named bac26508496b, while the source produced 2ae0bdb8a76e. The pre-merge shape check runs on a changed record. A source-only change can reach the separate shipped-record test before this is noticed. Include both tests in the first check of every change under plugin/lib/sampo/factory. In e34e978b9a the reviewed source includes stricter section and date checks and has digest 6bb01e0a6c8e.
* During the hold, workflow fixture denials reached the live meter at 18:24:55 UTC. The test invoked the hook without a private working directory and state. Commit 6ecec68d77 isolates both. Other historical rows of the same shape have uncertain origin. Keep them in the source log.

## December 17 UTC · Evidence after run abf392845b43ef13

1. **A green exit could still block all recorder work.** test_run.AskedToFail intentionally skipped itself during a normal run. On T-14471 the 357-test and nine-test stages both exited successfully on run e5fa970cce8d79a1. One skip made the linked proof incomplete. The close spent 144.3 seconds on these checks. A two-class replay reproduced one skip. Exercise the injected assertion and its negative control in every run. Keep core.partial_tests strict.
2. **The UI was repeatedly asking for unchanged local state.** Four polls from the existing Claude session consumed about 33 CPU seconds in a 62.7 s sample, including children. In finished.json, 12 old clean answers had no remaining commit ahead of trunk. core.finished_lanes expired the entire table on their age but never checked them again. A copy of the 849-row snapshot requested 69 status checks before and zero after, with identical 38 candidates. This is a replay with cached status responses. lanes._LaneReads also trusted the same index indefinitely after an unstaged edit. A separate regression enforces the original expiry.
3. **A wall-clock alert was misclassified.** Sampo recorded 149,457 s on e41dec9b055c. PID 3904198 matches the original boot and start in running/manual-dcfd10.json and repair-paused.json entry 38. The holds recorded in a507803c10 and 7ac5fe1ef4 overlap about 147,780 s, 98.9%. postmerge/lock-holds.log line 158 shows the claim 11 s after registration. ledger.jsonl line 942222 records its stale recovery. About 28 minutes outside the hold fall below the 54 minute typical. The missing child history cannot establish the exact phase. The independent ship wait simulation remains useful.
4. **Passing the suite and proving one repair are different.** T-14564 passed its acceptance commands. The current proof selects 31 changes, starting with a later unrelated edit to lanes.land_holds. The first reversal survived test_overrun, leaving 30 unchecked. This is an attribution and test coverage problem. No approval follows from the waiting-time diagnosis.
5. **The automation could repeat its own reports.** A break after the first brief write lost the identity used to limit another filing. The next sweep created T-0002 in a two-request fixture. Repeating a quoted key could also reopen an unrelated request. The new first write includes the original key and trigger. See test_concerns_repeat.OneFilingADay and test_steer_recur.

## December 17 UTC · What remained after the first certification

* Twelve strong closes still lacked linked checks at 16:10. ledger.update_deferrals read check_run while the post-merge path wrote its own receipt. A genuine run could leave debt behind. An independent problem was accepting a silent exit as a UI pass. Four reproductions returned credit with no valid test output.
* In a scan of open tasks with branches, 23 had at least three exceptions at the same commit. Eight lacked the matching return guard. The sweep and detached review paths disagreed on the retry clock. Among 62 branches carrying a matching notice, 25 had a later commit with no exhausted request. train.py conflated a printed notice with a finished review.
* At 12 GiB of available space a new checkout could start before the runner's 9 GB floor check. Receipt handling interpreted the refusal as a failing test. A signal during a verification command could also leave a worktree behind. Both faults reproduced in isolation.
* Sampo asked for 833 ordered queue rows to show eight or ten. An explicit inbox limit was ignored in plain output. Each request read about 120–140 kB before formatting. This explains an avoidable input cost. It does not explain the entire observed lead median.

## December 17 UTC · Ranked remaining constraints after the first green suite

1. Verification fan-out. A single suite covered 96.8% of 1,343 pending records. In plugin/lib/sampo/lanes.py a late extra could force a rerun. In cli.py even an unchanged, proven revision paid another 43–56 seconds per shape check. Keep six-command debt separate.
2. Handoff and review loss. 73 missing returns and 51 requested changes account for 124 of 201 unmerged task refs. serve._clear_return could clear a handoff on a deferred resume. Two race regressions also showed the wrong assignment could receive credit. No evidence attributes all 73 historical cases to those races.
3. Evidence gaps. In the sampled 50,000 ledger entries, 34 of 39 deferrals touched test files with a .test extension. ledger._needed_checks must require the correct plugin commands alongside Python. Five expected failures in test_probe_loss.py concealed a gap in the handling of lost probe results.
4. Batch feedback. lanes.recorded_batch_cap returned early on T-6784. T-6796 had the same shape. Each cycle repair had extracted seven checks as dependencies, leaving one member. The early exit discarded 187 outcomes. A validated split now permits the measured cap of six.
5. Repeated scans. Simultaneous Stop checks could all decide that the same work was due. Atomic claims reduced six successful claims to one in both new and expired cases. The wall tail still needs observation.

## December 17 UTC · The runner and the sweep disagreed

* At 15:02 UTC the actual verification of ad3ed8b280 was running under 900610d6f0 (T-5017). The current tip had no merge record. train._sweep_verify_due returned false. lanes._pm_claim owns the oldest item and records the tested revision in run_at. Reading the tip's file alone could admit another suite after the wait. A two-task reproduction launched one duplicate. The repaired lookup took 37.7 ms on the live queue and detected the exact worker. No duplicate production run was started for this experiment.
* Finishing 35,347 tests took 2,109.1 wall seconds and 11,855.08 CPU seconds. One dated deadline message still broke test_hooks.FmSwitchPrompt at line 4341. The old expression looked for hours immediately after the word “after”. The hook added the date, seconds and zone in 3274df434d. An isolated run reproduced it. Verify against the actual terminal stamp plus 900 seconds, rounded up to the next whole second.
* A separate false positive came from treating a missing selector as failing behavior. Both earlier T-11366 probes printed success with no matching tests. A missing selection must be inconclusive even with other valid results. A second reporting gap came from accepting truncated linked-test lists. T-13710 and T-13709 needed 335 and 326 modules, respectively. Only the first 200 survived in each event. The repaired reader rejects missing coverage.

## December 17 UTC · Why a large test queue can stall again

1. **A missing runtime setting caused widespread setup failures.** On 34aa66eb9b, the full uncached run e9aedf30ce7f0eff ran 35,270 tests in 2,052.7 s with 253 failures in 212 groups. No class was omitted. The first retained diagnostic in test_lanepilot.PilotHaiku about starting Claude reports no private directory outside /tmp. I had omitted XDG_RUNTIME_DIR from the launch. plugin/tests/helpers.py moved HOME below shared /tmp, so ideas.safe_root refused the replacement home. Existing remote workers set the directory explicitly. On the same revision, 207 groups passed in a local rerun with a private directory. Scheduling and worker placement also changed. Focused experiments separately reproduced the runtime dependency. The remaining five groups failed in 1,553 tests over 352.4 seconds.
2. **The five residual groups had four distinct causes.** A scorecard stub lacked round_plan. Two inventories still described three old author call sites, and the shared model helper could be called without project authorization. The shorter audit brief broke an explicit checklist heading. A pytest installation in the launching user's site became invisible after changing HOME. The latter affected four checks across two groups in a controlled local fixture. The original full run retained details for only 60 individual failures. Do not attribute every failed assertion to the first diagnostic.
3. **A repair can be present while its proof still covers unrelated changes in the same file.** T-13710 reproduced the missing usage error on 404fd03751 and passed on 6a82f3f31e. On integration the close then reversed unrelated prose and refused 1 of 50 changes with 49 untested. With an exact historical parent and surviving patch the checker selected two. The second would have passed unnoticed without the duplicate-guard regression. T-13699 lost one new line and T-13713 lost all 29. Their 343-change fallback remains conservative.
4. **A success message can misidentify the result.** T-13712's close on 34aa66eb9b attributed the work to 69de8e81b9 because that newer commit touched the same test file. The task's own history identifies f6b8ade56a. Separately, the old checkout for T-13773 printed done while its stored status was verifying. The authoritative decision on foreman/build says no matching merge. The current integration CLI already distinguishes these statuses. The earlier checkout is retained as comparison evidence.
5. **New work could crowd out existing requests.** Repeat, sweep and steering could each self-file. Matching an archived fix could then update the archived copy without returning it to scheduling. The new common limit and archive tests exercise all three paths. The status reader also dropped records under high probe traffic. Its 4,001-call mixed fixture displayed only 1,334. Correct coverage cost about 2 ms more on this fixture.

## December 17 UTC · Repeated work after a crash and during upgrades

* The interruption test used to run the whole suite, an extra check, then the whole suite again. In plugin/lib/sampo/lanes.py the rule that rejects generic proof after reconstruction also rejected the exact batch's own interrupted publication. Of 1,343 pending records, the first 870 had reconstruction history. The earlier scale fixture contained zero such records. scripts/test_sampo_receipts.py now kills its disposable publisher on record 257 with the first 870 rebuilt and the last 43 owing six additional checks.
* At 13:29:23 UTC the live Sampo task indexes showed version 1. At 13:29:26, 13:30:00, 13:30:11 and 13:30:17 their format switched to 2, 1, 2 and 1. A long-lived Factory service started before 85141eb927. During the 55-second sample its process counters showed 1,376,420 KiB read and 38,234 KiB written, just 92 KiB of physical reads. Those counters include the ledger and other reporting work. The metadata files in plugin/lib/sampo/core.py shared names despite incompatible parsers. Rejecting stale values is necessary. Replacing the other generation's valid cache on every refresh created repeated parsing and writes.
* After stopping the old reporter, a separate 63-second observation caught zero version changes. In a private copy of 11,060 Sampo tasks I interleaved three old-format metadata writes with three new loads on each revision, clearing the process memo each time. The median CPU cost fell from 998.8 to 148.0 ms. The parser count fell from 11,360 calls per load to zero with identical returned metadata. This measures the conflict on a single reader. It does not measure whole-machine CPU or task throughput.

## December 17 UTC · Why work already on the branch can stay open

1. **A late task start made unrelated edits look like its implementation.** On 35f9346958 the automatic proof for T-5009 selected 252 changes, including 233 in cli.py. In 0903f12dd0 the task added four lines to that file. In plugin/lib/sampo/cli.py, _proof_snapshot moved the base back to the parent of the first credited commit. The file list was limited, but the diff inside each file still spanned other people's changes. On the same checkout the revised checker selected ten reversals, including one in cli.py. The task's separate acceptance, linked tests and full gate remain due. This measurement counts reversals, not seconds.
2. **The close kept working after a definite refusal.** T-5151's final stage selected 118 changes. Five of eight attempted reversals broke the checks, three survived, one was inconclusive and 109 never ran. The first undetected change was already enough to hold the close. A regression in test_hunks.py now measures two launches for a control and the first surviving reversal against three launches for a complete two-change audit.
3. **Overstated intake results made work hard to find.** cli.cmd_capture previously formatted a proposed join before rechecking whether the target could be changed. Both separate flags, a closed or missing target and a failed write reproduced inaccurate logs. test_capture_place.py verifies the reply, ledger, target and new task. The original small-request log-only fold remains separate.

## December 17 UTC · Why the queue can stay full even when code is present

1. **Batch ownership introduced cycles.** The 11:50 capture in flow2055.json had one connected cycle of 35 units, including 33 batches with 228 members. A dependency on another member routes through that member's host. cli.task_new, task set and lanes.builder_brief could add edges after the initial grouping. The symbol check tested only the direct reverse direction. The test_missing_symbol_cannot_create_a_transitive_wait fixture reproduced a saved three-task deadlock. After the split and guards both queue readers found zero cycles.
2. **A skipped check could make work look finished.** In test_lane_brief.AlreadyTrue a device test was skipped beside a passing control. The old code returned closed=True because the total included both. The parent runner had lost the skip count. The evidence parser accepted four historical variants. The new fixture stays open and the strict finish test closes only after its device becomes available.
3. **An implementation and its task could lose their connection.** All four newly available selectors passed 116 tests together. Whole-module checks conservatively fail the new-test selector rule. T-5009 and T-5021 have no recorded start for step attribution. T-5021 shares its commit with T-6458. Four pending follow-ups also constrain T-5151. None is a reason to commission a duplicate rewrite.
4. **Waiting could consume CPU and hide a real refusal.** A timed read from an always-ready device can spin even when submitted as a background job. In a separate held-ledger fixture, two optional close timing writes consumed 120 simulated seconds after a refused close. The warnings pushed the actual cause beyond the train's summary limit. These are reproducible defects. Historical host CPU attribution is incomplete.
5. **Comparisons could reward an incorrect routing decision.** A wrong child prediction could remove grades, replay adoption could change the graded cohort and ungraded results could count toward a capability. Local tests in test_placebench_live, test_genesis and test_exam_kinds now reject those cases. The size of any real model-quality effect requires new blind grades.

## December 17 UTC · Why concurrent work still stalls

1. **A verdict could transfer to a different task.** In lanes._pm_cover_records the final compare-and-write protected only the interval after rereading a record. Two tests in plugin/tests/test_pm_strict_batch.py changed a task while testing or requeued it while an earlier receipt was published. Both went green on the old result. Either mistake can inflate throughput and hide a later failure. Compare against the planning snapshot as well.
2. **Workers could compete for the same files.** pilotsig.resolve checked process count and task identity. The first six conflicted returns in a fixed-order replay shared four incoming path occurrences. Two more tests showed a changed diff and a moved park reached the detached model call. Reserve the incoming files and check the claim again before spending a try. A clean merge alone cannot settle intent or review.
3. **Proof recovery used inconsistent rules.** In the early crash of scripts/test_sampo_receipts.py, an identical suite and six additional commands were repeated. In lanes._pm_probe_wait a secondary record could still require a fresh check after the first record appeared satisfied. Conversely, a complete pass including every extra command could leave the batch asleep. Both conditions reproduced before the change.
4. **The stop decision could lag progress.** overrun.queue reused a recent scan when the verifier had already settled work. In test_overrun, an update three seconds after the cached reading was missed. Confirm changed records before acting on a stall.
5. **Cost and quality evidence had gaps.** cost._iso_ms lost four planted out-of-range replies. bench.py omitted the Claude Code release on comparisons and sweeps. Of 100 distinct landing tips in the preceding seven-day sample, none had a retained exact complete receipt. This is missing evidence. It establishes neither a failed test nor a verified task.

Repeated Python startup is a separate cost. With bytecode writes disabled, each fresh process can compile the same changed modules in memory. In a private copy of plugin/lib with only the unchanged sources compiled, importing six scheduler and guard modules took 766.3 ms at the median. Compiling the 13 changed sources once reduced that to 165.9 ms. This explains a large part of the spread between CLI rehearsals. It does not measure model inference or explain all long agent steps.

These are reproduced mechanisms and exposure counts. Historical logs do not establish a frequency for every race or any deliberate interference by an operator session.

## December 17 UTC · Where a verified batch can lose progress

1. **The verdict and the receipt could disagree.** In plugin/lib/sampo/lanes.py a successful state write preceded the lane_verified event. A failure at cli.mutate left a green row that the next runner skipped. In the interrupted 1,343-record replay, green rows reached 1,343 and receipts stopped at 1,342. The test in test_pm_reopen reproduces it with three merges. The original state format cannot tell how often this happened historically.
2. **Verification failures came from several sources.** In the private 4a59b107a8 diagnostic, 578 of 797 distinct failing tests mentioned file ownership. The diagnostic omitted the root owner descriptor used by Sampo's fence. Correcting the environment and replaying on a newer revision left 15 non-installer classes to investigate. Examples included stale review fixtures, an incomplete command inventory, and a test that imported unittest without running a case. A missing root descriptor in this experiment is no evidence of a broken production installation.
3. **One missing task could trigger repeated scans.** plugin/lib/sampo/recall.py called find_brief and traversed the archive on each matching miss in the tail. test_recall.Recurring reproduced four archive walks to retrieve a single earlier lesson. The new search reads each candidate ID once, after the file filter. The open-fix priority test still charges only once per new task.
4. **A worker could be routed to the wrong tests.** workers.BROWSER_CODE accepted a directory as an executable and ignored the configured browser cache. Thirteen candidate cases now agree with local discovery. The probe does not verify browser startup.

## December 17 UTC · Ownership after a worker yields

An individual post-merge verifier could still reset, charge or revert a replacement claim. The same process can yield, take the same merge again and keep its PID and process start ticks. Several exception paths never compared ownership. In the failing tests in plugin/tests/test_pm_behind_checks.py a stale owner returned the replacement to pending, spent its retry or reached the mocked revert. A changed obligation also left an apparently running job. These are reproduced failure modes. The ledger does not identify how often they occurred in production.

The partial plan and scope paths lost information before a model saw it. Having any criterion suppressed all earlier member goals. A second directory parser in core.derive_scope matched each bare module against every Python folder in the command and repeatedly scanned the full file list. The 10:08 baseline section gives the observed CPU cost and affected tasks. These defects can waste a planning turn or create a false file conflict even with a correct model answer.

## December 17 UTC · Four ways Sampo credited the wrong work

1. **Parallel acceptance overlapped.** In plugin/lib/sampo/train.py two simultaneous leaders could see the same waiters. In test_accept_batch.Grouping with six lanes and two slots each leader selected lanes 3 and 4. Two checks covered four distinct inputs. The leader checked only state and tip when writing. Three fixtures reproduced a stale green or solo mark, and a replaced leader ran a redundant second check. The repair reserves work before selection and compares the current attempt again under the task lock.
2. **Historical feedback taught the wrong task pair.** plugin/lib/sampo/steward_labels.py took the first ID from a bulk review. Of 629 rows in the live-ledger replay, 386 pointed at T-12171. For T-10030 the explicit target was T-8420. A second issue in steward_exam.py let a classifier and an always-same rule both report 100% on 123 held-out rows. Neither had seen a negative training example. No production model win follows from that result.
3. **A help message could hold a completed implementation.** Of 218 nonclosed briefs with a prior close refusal, 94 latest reasons included a usage example. Five reasons named only fields the land can supply before the example. Four still matched the brief hash. T-5121's Log at 2026-12-14T12:45:40Z contains a clipped command with semicolons in its sample lens text. The parser treated the sample as an outstanding condition. The merged second parent's history supplies both fields. Its original audits are still stale and its post-merge check remains pending.
4. **A batch can hide its own prerequisites.** The 09:56 snapshot has one 35-unit circular wait involving 33 hosts and 228 members. The original individual dependencies and the host verification obligations both matter. Grouping mutually dependent T-5278 and T-5279 and separating 22 hosts removed the cycle only in simulation. Seven of those hosts have existing work. The ten external roots provide a smaller verification target. Counting only open records missed the T-3282 redirect to T-13901.

One hot path was independent of model speed. Each new Factory report in plugin/lib/sampo/live.py walked the same 11,066 entries three times. The status cache also failed to notice a project newly marked sensitive. test_factory_agent.ReportShape reproduced both failures.

## December 17 UTC · Why parallel work still waited

| Rank | Cause | Evidence | Effect |
|---|---|---|---|
| 1 | The runner split classes even when there was ample parallel work and repeated class setup | plugin/tests/run.py and .fm-scratch/wide1835.path → jobs.out. The same 34,959 test IDs generated 17,837 jobs. Three repeated inventories alone used 85.5 CPU seconds. | More workers repeated scans and spawned more processes. Unsuccessful runs used 80.82% of the observed CPU seconds across all test runs. The share caused by splitting is unknown. |
| 2 | Acceptance, current review and the builder's return could disagree | At ba44b2f1c2 four branches matched acceptance but two carried changes requested and one lacked a matching return. In lanes.review_hold two tests reproduced an unchanged-tip green decision after the brief changed. | A late hold can waste the whole check. The final publication check already re-read the brief. |
| 3 | Recovery assumed a surviving lane or one close identity | T-9846. Four real histories gave zero recovered changelog fields in lanes.lane_trailers before the patch. A resumed lane can record an advanced base. | Recovered work can lose its close notes or be sent back for another pass. This does not prove every historical merge. |
| 4 | The queue could repeat a timed-out check for each consumer, or advance after launching a detached check | test_backlog.Reverify and test_routine_close. Three shared timeouts ran six times. A launched background process had no matching result. | Duplicate work and false confidence have distinct paths. Only a matching receipt can settle a detached check. |
| 5 | Startup repeated full checkout scans, lexical calibration and imports | py.heal walked 22,746 paths. callcards._own_rates rebuilt the deck index on 221 probes. Hooks logged 407.8 and 171.7 ms p95 on a disk-backed fixture. | The cold path penalized short tasks. A fresh Git index and disk syncs also affected the wall result. |

The evidence points to scheduling and verification overhead. It provides no basis for attributing intent to a model. Even a flawless model cannot supply a missing receipt. Whether model choices improve correctness needs matched tasks and independent checks.

## December 17 UTC · Three reasons an otherwise ready train lost time

1. In plugin/lib/sampo/train.py the held path limited conflict reads to 60 seconds. The ready path left them unbounded. Both T-10281 failure fixtures stopped the train before the fix. After the first correction the held sweep retried the same call twice. The resolution limits the lookup and shares the failed tip within one landing attempt.
2. The native hook suite spent 2,371.6 seconds and stopped with 170 jobs unrun and zero failures. The verification path in plugin/lib/sampo/lanes.py treated exit 124 with the runner's reserved incomplete footer as a failed assertion. An assertion retry could consume another full attempt. Incomplete checks now block with a capacity message.
3. In plugin/lib/sampo/lanepilot.py a shell operator was interpreted as a program. Twenty-one live briefs first hit this on negation and two on loop headers. T-12596 recorded the exact refusal. The replay now clears these lookups while a missing program under negation is still refused.

The status view separates branch integration from proof. On df0e0fc753, 1,341 records remained pending after three integrations. The distinct project commands are already deduplicated by the verifier. The remaining cost is getting a complete pass on a stable tree and ruling out unrelated failures.

## December 17 UTC · Why finishing several tasks at once still costs so much

| Priority | Cause and evidence | Symptom |
|---|---|---|
| 1 | The automatic hunk proof in plugin/lib/sampo/cli.py used the first credited parent against the entire current tree. T-11020 on 23d2fb39a1 attributed 727 hunks in lanes.py, 703 in cli.py and 480 in train.py to a task whose two credited commits contain an identical two-hunk cli.py change. The native refusal reported 1,907 unrun hunks after ten minutes. | A real code repair repeatedly misses the finish budget. |
| 2 | Acceptance in plugin/lib/sampo/lanes.py treated a printed count with unused arguments and a shell branch that never ran as proof. A historical Land selector also matched NoLand in an unrelated module. Conversely the exact mandatory repository check was expected to supply a new feature test. | False completion and redundant rebuilding can coexist. |
| 3 | cli.affected subtracted files any later merge owned. The T-11020 selection dropped five known landed paths, including the regression and shared harness. A fixture with a second lane editing one shared file reproduced the missing test. The corrected selection legitimately reaches 1,302 files, so the shared full gate matters. | A smaller linked set can be a missed regression. An explicit long timeout also suppressed the normal size check. |
| 4 | core.merged_in started one Git diff for each cold merge, and map.py walked syntax statements repeatedly for each changed line. T-11020 made 689 Git queries for file ownership, with 687 distinct landing commits. The train read the same symbol map three times. | Parallel closes competed for CPU and test slots before starting useful tests. |
| 5 | A stale escalation scan still included 38 integrated tips among 59 candidates. Separately the Smith deadline returned a resume code before a first-turn journal existed, and the reaper test process registry was installed on a temporary launcher subclass. | Old work crowded out real exceptions. An interrupted worker could have no checkpoint. Test order affected ownership. |

At 07:27 UTC, 248 recorded capacity holds, 149 missing-reader attempts and 94 escalations involving missing readers were still visible in the rolling day. A dedicated branch with green checks cannot establish success for branches that share helpers, selectors and guard inventories. The 259-case combined run caught an additional unplaced journal write. There is no telemetry here that attributes stalled throughput to deliberate interference or demonstrates parity of small models with larger ones.

## December 17 UTC · How a clean merge can still fail

1. The dashboard integration at 4b70f0804e passed 247 Python tests, yet its real plugin run failed 10 of 276 checks. The details page had lost waiting IDs during the shared feed handoff. The desktop test read a Board view waiting for a snapshot while the live router facts were on the map. The new terminal state also lacked a grounded loading row. The replay differed only in redundant wrappers around identical buttons. Compare the pending view, actual map and completed feed separately in mods/sampo-ui/tests.
2. On f96db7c298 the listed checks passed. A broader combined run then failed two of 181 checks because an unused canvas type import violated the renderer boundary. On 952b6d54b3 the map builder over the three mod suites and actual tracked mod files selected only test_mod_jobs.py for hooks/register.tsx. The two relevant suites inspect TypeScript from Python and were absent from the inferred links. Explicit links in test_mod_details.py and test_mod_kitpane.py now include all three. Removing the import fixed both failures without changing either assertion.
3. The real plugin failure had a 130,319-character report. On 952b6d54b3, core.judged returned success when given exit zero with that failing report. This was a controlled masked-exit replay. The real nonzero exit did stop the lane. The gate matched other runners' totals and missed the plugin footer. lanes._verify kept the last 15 lines and a generic assertion. Its stored step said only that 10 cases failed. The repair keeps the first case and its assertion plus the other names in the refusal. An unrelated bare count stays ordinary output.
4. core.never_ran searched every suffix of an unbroken encoded frame for a missing file. The same failure took 9.5582 CPU seconds in core.run_result before 3f7db561b8 and 0.0051 seconds afterward. The 32 KiB regression fixture spent 3.15 CPU seconds before the fix. Now a possible path begins only at a token boundary. This removes a delay in handling long failures. It does not account for the hours spent in full verification.
5. A control on unmodified 952b6d54b3 and the candidate at 1b611abd8a had identical failures for the unplaced-write inventory (230 against 224) and the argv comparison in ideas._prompt_env. An independent check of the latter found a comparison of arguments and a separate launch gate. Both checks passed with the T-14596 candidate, whose inventory ceiling is 223. The guard changes require a separate review of the exact branch.

## December 17 UTC · Lost failure names

The retained daily run records ending 963436-w51408462.json, 2908749-w4a056f51.json and 1410184-w0b8de7ca.json showed 60, 47 and 80 failing classes. The 60-example cap retained only 44, 30 and 21 distinct classes respectively. That omits 92 class occurrences across the three runs. These counts differ from failed jobs because one class can have several jobs or failure examples.

In plugin/tests/run.py, record_failures kept the example prefix. In plugin/lib/sampo/train.py, _shape_run preferred any nonempty list of examples to the runner's output. The affected-test command had the same behavior. A failure buried after repeated subcases could disappear from the next diagnosis. The new job list is independent of the example cap. In a five-second, single-worker negative control with 75 failed classes, both readers named all 75 and the report still kept 60 examples.

## December 17 UTC · Why adding workers did not clear the train

1. The live candidate ran 3,780 tests in 337.7 s. A simultaneous speculative base run spent 1,132.57 CPU seconds on eight modules. It timed out after 1,486 tests with 453 unrun. Only four of the eight modules failed on the candidate. In plugin/lib/sampo/train.py, _extra_note_red retained the other four until displaced by future failures. _live_shape also read the whole metadata file per extra while selecting speculative comparisons. The archive records end with 3627314.json and 3628897.json. Solving this does not remove the candidate's required checks.
2. The 19-test recovery run ending 3588887.json waited 376.1 of 395.7 s. The 53-test run ending 3602246.json waited 402.2 of 422.2 s. In plugin/tests/run.py a waiting wide priority job barred builders from slots it could not use. Even after correcting that test, class admission restarted the same grace repeatedly. A two-class replay with one continuous land reproduced the second wait. The reserve remains subordinate to small priority work.
3. On four real lane histories the security decision expanded patches totalling over 64 MB to answer a question the changed paths had already answered. In plugin/lib/sampo/lanes.py the security gate compares against the recorded base. The reviewers can see a much smaller diff. The optimization keeps the same base and verdict. When the names are insufficient it reads the content as before.
4. At 05:36 the integration branch contained the 13 retained heads while the default branch lagged. Repeating removal could never repair this. In the same snapshot 69 of 104 clean ahead branches lacked a return. More builders can increase that count while the review and post-merge queues grow. No evidence here establishes deliberate obstruction by a model.

## December 17 UTC · Inside the remaining waits

* In plugin/lib/sampo/selfgate.py, each process starts with a private state directory. On the 131 labelled cases, the first use of the writer index took 19.71 of 22.86 CPU seconds. The stack was in fmguard.py, _writer_index → _build_stamped → _build_index, reading compiled caches and parsing source. With 2,121 inputs, 250 per process meant nine processes even when only one ran at a time. Sharing a signed base between reviews leaves this within-review cost.
* A second count used train._dirty_lane on 110 cached-clean Sampo worktrees. Only 86 cleared that check. Five first failed on regex-.cpython-314.marshal, three on scratch material and 16 on other output. The producer in py.py accepted an empty or non-ASCII event slug while lanes.py recognizes only 1–40 ASCII alphanumerics. On T-14578 the old cache persisted across precheck. Keep the stricter consumer.
* At 03:46:56 the T-14608 close refused after 299.17 seconds in the scratch control. The deferred suite was 1,300 of 1,325 test files. The hunk check narrowed that to two modules but still ran all of test_lanes. The start revision 605bbd0ee9 already included the two credited commits. cli._proof_snapshot selected the right four paths but used the start revision. Its patch for shot.py was empty, so even the fallback would have restored the very same bytes. Against the first credited parent f5bd3ae4ee the browser code differs.
* In the first live T-14579 train, _cmd_report in train.py took the length of the string `live` as a module count. At 03:29:57 the CLI reported zero gate runs and four affected modules together. The postmerge record for e0cd60df33 was pending. Review, guard checks and verification of the merged revision are distinct.

## December 17 UTC · Time lost between worker return and delivery

1. **Repeated checks on the same inputs.** At 03:04 UTC pilot process 1810710 started test process 1811426 on T-14295 while lead precheck 1749096 already held its reservation. In plugin/lib/sampo/lanes.py the pilot command called record_at_return before lanepilot.pilot acquired its lock. The first call can run checks and change the commit. The second caller could do both before discovering it had to wait. Three regression cases observed work under a busy lock, under a reservation and outside the lock.
2. **Concurrent guard replay.** The project ledger's replay stage at 02:28:57 recorded 1,471.085 and 1,471.799 seconds for T-14578 and T-7010. At 03:14 UTC five simultaneous children of three pilots and the train were running the same replay program. The source tree and commands can differ. In a controlled simultaneous cold start in test_selfgate.BaseCache both callers evaluated the same base before either saved its signed snapshot. Only the cold base portion is shareable. The change leaves branch and timing checks independent.
3. **Broken browser discovery after home isolation.** On d917af5c22 all four classes named by T-14608 failed in a direct host run, including five Playwright lookup failures in DomSvgBoxExtraction. The fixture moved HOME and set PLAYWRIGHT_BROWSERS_PATH, but helpers.headless_chrome reconstructed the old default from the new home. The DOM test independently searched the empty npm cache. This explains a subset of the historical full-suite failures.
4. **Waiting on one's own CPU allocation.** A documentation or demo test running at land priority dropped the caller's slot before starting its child. The child waited behind that same parent. Both isolated 18-second probes timed out. This is distinct from T-3924's extra load checks per train lane.
5. **Repeated selection without new information.** Across the day ending 02:40 UTC, the runner log showed 96 no-lane outcomes, including 60 missing planner answers on 20 tasks. There were 22 passes over eight already escalated heads. These were avoidable scheduler passes. The earlier stop already prevented another planner call. Separately, 37 of 265 pilot lens observations from December 16 at 02:40 through December 17 at 02:50 reported an incomplete search. That result alone cannot distinguish a missing tool from an unfinished search.

During the hour ending 03:10 the build changed several times. The earlier T-14306 worker exit, late evidence and contract refusal occurred in that order at 02:31:32, 02:31:37 and 02:31:45 UTC. This is consistent with the stale snapshot race reproduced by test_serve. The log cannot establish which field changed. Substituting a larger model would leave these coordination and verification costs in place.

## December 17 UTC · Why two builders could still overload the host

An additional high-impact cause emerged during the live replay. Reducing builder width alone does not bound test workers. At 02:19 UTC PID 3456505 was finishing T-14306. Its fourth criterion, `sampo check --affected`, held CPU slot 11 in PID 3473658. The child runner PID 3477808 inherited FOREMAN_SLOT=11 and received 333 test modules. It had ten child processes in one sample. Two other suite runners, 963436 and 2908749, were also active. CPU pressure at 02:17 was about 58% over one minute. A separate short Git evidence operation waited 28 seconds just for admission. The T-14306 task records the outcome at 02:31:37 UTC. Criterion four timed out after 1,763.2 seconds. Its separate 253-test slice passed in 183.5 seconds. Both commands ran on the older lane.

* In core.py _command_slot a wrapper claimed the same resource as the check it dispatched. In plugin/tests/run.py a nested run skips normal admission, worker routing, cache reads and the final run record. Its job count still defaulted to the whole machine. The isolated replay confirmed ten concurrent test bodies inside a single inherited slot. The correction separates dispatch from actual work and defaults genuine nested runs to one job.
* In core.py run_command, the timeout printed after admission used the remaining fraction, making identical deadlines appear different. On c2a2c8a343 the two-second test reported 1.99966 seconds. _wait_echoed killed the tree but returned without waiting for the shell or closing the output stream. A new test found the process return code still unset. The caller already had its output. Two separate fixes retain the original budget in the message and reap the process in the component that stopped it.
* The archive limit test compared only total estimated archive bytes with the limit including header padding. In redfirst.py _extract checks the payload against ARCHIVE_MAX alone. The old test passed a 10,001-byte payload with a 10,000-byte cap when extraction refused it. The same payload and header allowance now exercise the two checks independently.
* At 02:08 UTC the only failure in nine routing and builder control cases was test_lanes.BuilderChores. It failed with either archive cap. test_agent_tools required the evidence call while BuilderChores forbade it. Aligning the instructions and tests removed the conflict and kept proof ownership explicit. An unrelated strict check on T-14595 had previously stopped in test_docs.Fences. T-14595 still requires its own result.

## December 17 UTC · No candidates for the train

The cache on f7f52e2c21 at 01:47 UTC had 180 branches ahead, 108 clean open or unmatched entries and no clean branch with current acceptance. Of the clean set, 70 lacked a builder return, 15 only had an old return, 20 had a current return, two carried a review on their current commit and one had no open brief. Eighteen old acceptances overlapped these groups. Both current reviews still needed resolution. These are observations of recorded steps. A review can request changes. Cache freshness, checkout identity and current tests must still be checked before a merge.

1. **The review handoff can vanish.** In plugin/lib/sampo/serve.py, _run_pool used to save pending resumes across re-exec but omit pending returns. A worker exiting while the project lock was taken could lose its return permanently across that transition. A second reproduced defect dropped an unfinished resume on its first busy lock. A read-only follow-up found 67 retained clean branches without a return, including 61 plausible scheduler resume candidates and six non-runnable tasks. Those counts do not establish how many were caused by these defects.
2. **A detached scan delayed project writers.** The project lock log at 01:30:46 UTC records 50,024 ms for process 2470100, concerns.py note_plans, called by steermeter.tick. The T-5321 command recorded that same holder while waiting. Loading briefs and computing unfinished plan sections under the lock meant a background scan could delay acceptance and worker state changes.
3. **Acceptance mixed two checkouts.** In train.py _close_refusals, the list of touched files came from the lane but the code testing ownership of changelog and map edits read trunk. On T-14399 the branch's single task bullet was refused as outside scope. Of 15 historical cases in open briefs, one refusal cleared with this fix, five remained, two no longer touched the file and seven did not have matching checkouts. Keep the other holds.
4. **A large verification set was deferred, then restarted.** In cli.py _ablate the proof used all 371 linked files on T-5321 and 353 on T-5284, including a sweep, after _shape_run_stands_in already deferred those suites. Their estimates were 19,421 and 22,516 test seconds respectively. The unmodified scratch control had at most 300 seconds of wall time. Both controls failed before any reversal. The failure lists included test_guard.KnownVars and test_factory_security.ShippedReviewRecord. The normal full gate still owns broad compatibility.
5. **Interruptions did not spend a retry or delay another attempt.** In lanes.py _pm_ended_record a killed strict HEAD probe was released as pending. The unchanged-command fixture reproduced three immediate probes. The correction preserves a separate interruption count. A repeated signal alone cannot prove a bad commit. The ongoing verifier on cb51a4dd35 was progressing, so it was left running.

## December 17 UTC · Verification and handoff

The latest replay isolated two unrelated problems in the routing gate. The helper at plugin/tests/helpers.py lines 251–252 supplied both spawn overrides. The native admission rule at plugin/native/crates/sampo-fast/src/main.rs lines 575–604 correctly deferred, causing four false negatives in test_usage_age.RustMirror. Separately, test_fast_equiv.Recorded required a native hit even when a sample consisted solely of calls that belong to Python. A single synthetic untyped agent reproduced it. A language rewrite would preserve both incorrect expectations.

In the 24 hours ending 00:48 UTC, the merge cache had zero clean accepted tips at the end, with 104 clean candidates. The postmerge queue held 1,313 pending records for 1,219 distinct tasks. Manual inspection of four independent prerequisites in a circular group found all four implementations on trunk. Replaying the checks and attaching evidence is cheaper than another implementation. One measured close spent 51.6 seconds outside its 24.8-second verification step. Profile the affected-file and completion checks before widening the worker pool.

## December 17 UTC · Why launches are not becoming deliveries

1. **A deterministic environment failure blocks unrelated changes.** In the Sampo run cache the verification of 69ad2443f7 (run 2c689a81ceb694ee, PID 3702282) recorded 26 failures in five native equivalence classes. There were 23 rustup diagnostics about a missing default. Its isolated retry (PID 3758259) repeated the diagnostic 15 times. Those runs used 573.88 and 233.38 recorded CPU seconds respectively. The toolchain works until plugin/tests/helpers.py replaces HOME. The verifier in plugin/lib/sampo/lanes.py must keep the tool paths across older revisions too. A separate transient index change appeared on the first run. It merits investigation if it recurs.
2. **A failed current build falls back to old work repeatedly.** The November 22 T-5005 merge had seven later revert invalidations. Its full replay returned after interruption and the failed current check. At 00:25 UTC there were 1,306 pending verification records for 1,212 distinct tasks plus one running and one in conflict. A record is not a task. Bound attempts on the same inputs, diagnose the rebuilt merge and parent, and insist on fresh evidence. The interrupted-run test also shows how a prior assertion masks the final cancellation and launches another diagnostic.
3. **Failed gate and admission work dominates CPU.** There were 102,983 CPU seconds in unsuccessful runs of 117,424 measured during the latest day. A cold routing race in T-14595 let eight callers scan the same dependency tree eight times. On the live machine an affected runner had 41 threads after 14 minutes and still only the two startup log lines. The regression now observes one scan. See plugin/lib/sampo/workers.py on T-14595. Adding more builders during these stalls worsens contention.
4. **Integration and dispatch disagree on readiness.** At 00:15 UTC only seven of 184 ahead lanes were clean with an acceptance at their current tip. Two were subsequently parked on the same Site and Fences classes at 00:23 UTC (land.log for T-12388 and T-14620). Treat the shared error as a lead. Retest both on the actual combined tree and retain separate task credits.
5. **Reviewer tools and admission hold up the next job.** In the resumed interval there were 145 outstanding-work refusals and 26 missing-reader escalations. Nine of the next 25 corresponding reviews requested changes. Fix the reader fallback and surface its absence without auto-approving. See plugin/lib/sampo/lanepilot.py and scripts/sampo_flow.py.

This evidence explains delay, repeated spend and idle workers. It does not show intent by the lead or a measured difference in general model intelligence. See REPORT.md for denominators and the limits on comparisons.

## Ranked causes at 244425adf7

Paths below are under plugin/lib/sampo. Line references are to the live project ledger unless stated.

1. Recovery is charged when queued. serve.py:5731 mutates every kept candidate before room is known. 1,118 run_resume from line 882685 vs 121 session results. A restart can burn all three chances without launching. This can strand real work.
2. Discovery changes state twice. serve.py:6008 probes _kept_lanes even when a runnable head already exists. The pool repeats it at 4729. _set_resume rewrites the same diagnosis and records another park. 3,829 park rows from 879670, identical reasons up to 34 times for T-10423. This contends for the project lock.
3. Admission ignores machine pressure in _live_width (serve.py:1331). Seven or eight live in 337 samples, 564 capacity refusals from 873968. Load exceeds five per core, hooks slow down and /tmp ran out of inodes on an isolated checkout. Causality of individual slow calls is unknown.
4. Busy and refused starts are lifted indefinitely by _readmit_held. Unfinished work gets three additional attempts. The observed 54 lifts are unfinished. Repeated red commands also occur inside agents, outside this scheduler. A clock alone supplies no diagnosis.
5. A queued brief can go stale. settle checks ownership contention but never rechecks goal and criteria before Popen. _prompt passes commands and next action without bounded acceptance text. 579 audit refusals and 88 acceptance gaps (gate_refused from 874347) justify earlier feedback. Attribution to missing context remains a hypothesis.

The live lead was idle awaiting input while the queue ran independently. No explicit research refusal in assistant text sampled from the old and current sessions. No evidence of intentional interference. A 4.1 GB transcript is disk history, not the prompt size. The remaining loose ends include pilot exceptions, prolonged integration and high lead context. GPU churn and loss of all state do not explain this trace.

## Findings during live recovery

* Around 23:48 UTC, eight process groups each ran four replay children. CPU pressure was 95.32% over 60 seconds. selfgate.py used four workers for every replay on top of test and agent pools. Reducing builder width alone leaves this fanout untouched.
* The operator run.log at 23:39:10 records a re-exec with three named workers. run.state.json then said zero live for over ten minutes, though all three brief PIDs and start times matched. The old _cmd_run sorted leftovers and scanned retained lanes before adopting the workers. This produced 5,890 unreadable HEAD notices over the retained log, including 23:39:54. Never delete a worktree on that signal.
* cli.py signs both verifying and done outcomes with task_done. The previous event payload omitted the destination. 42 of 85 IDs were still verifying. This was a reporting error, not evidence that a human or agent deliberately sabotaged work.
* Post-merge coverage could overwrite another verifier's live claim after reading its state. A failed revert lookup was also treated as permission to verify. Both reproduced in test_pm_reopen.py before correction. Git rev-list failures could hide merges from the patch-match fallback. Historical frequency is unknown.
* A verifying host prematurely closed all its batch members. The regression in test_batch.py demonstrated three premature closures in a four-brief fixture. The strict machine-pass filter also needed explicit exclusion of empty runs and inconclusive results.
* The 873 pending records marked requeued are downstream of reverts, not 873 failed worker retries. All 873 include 3dac014e66 in after_reverts. Of those, 819 also include df3b54c10d. There are 86 records with seven invalidations. The loop in lanes.py near 15522 correctly invalidates later checks. The expensive part is repeated Git inspection in _pm_cover. Coverage already shares a green descendant when safe.

## Cross-stage causes identified during the second pass

See [the pipeline evidence](PIPELINE.md) for the 21-day replay. The main amplifiers, ranked by affected work and strength of evidence, are

1. Selection bias and routing drift. The shipped-unit comparison classified only 18 Haiku builder units while the headless queue launched 1,015 task IDs. The latter path skipped a documented review floor. A cheap initial request can be expensive after rework.
2. Missing information across planning, execution and review. The planner saw titles, the worker could lose criteria after the third, and the reviewer parser could drop the proposed fix. These defects are reproducible. A causal fraction of rejected edits has yet to be measured.
3. Paying to repeat a refused or inapplicable plan. The worst exact task/refusal pair occurred 102 times. One fast-exiting child could also abort a whole group and hold planning for 30 minutes. This last race was reproduced in fixtures, with unknown live incidence.
4. Credit without adequate linkage. A broad successful command could supply the last machine check to an entire batch. Historical reuse could treat an old or reconstructed result as current. Neither a green summary nor a cheap unit price demonstrates good code.
5. Verification work repeated per record. A coverage pass rebuilt the visible board after each merge. The stale-record path called the entire pass once per record, bypassing batched ancestry. An individual improvement to the inner loop could not solve that outer loop.

## Further evidence across the chain

* **Time in failed calls.** state/events.jsonl contains 115 exit-143 calls in the audited day. They account for 44,759.731 of 57,878.769 cumulative seconds across all 746 negative tool observations. Of these calls 55 lasted at least 590 seconds and 35 targets mention testing. A 120-character target can misclassify calls. Exit 143 is evidence of termination, not its cause. Check actual slot waits and child timeouts in the canary before changing the limit. hooks.py distinguishes a shell exit from refusal text. BASELINE.md ranks the complete structured inventory.
* **Missing history and context.** A short tail hid 439 potential escalations. The builder had to request its own full brief 143 times in 53 sampled sessions. See PIPELINE.md for the query populations and current-brief replay. A small model cannot use a constraint it never receives. Extra retrieval also competes with the time available for tests and review.
* **Misleading efficiency and completion.** An instrumented serial fixture returned two done tasks and zero launches. A second lost its failed attempt before failover. The reviewer had no project tag, the task cost view matched IDs from other projects and the serial summary read project-wide usage. These defects make any decision based on reported cost per success unreliable.
* **False green results.** In test_serve.CurrentWorkerProof a later self-audit let a stale pass close edited files. A failing test followed by a successful tail also closed. The 21-day ledger includes 141 successful finish checks on 53 IDs matching common pipe readers and the old substantive filter, 13 mentioning pipefail. This is exposure only. The original exit of an earlier pipeline stage is unavailable. The fixes preserve the verification requirement.

## Why verification work backed up

Ranked within the verification stage. See [the retained sample](BASELINE.md#inside-the-verification-queue) for denominators. These causes cut across all models except where indicated.

1. **The test queue could outlive its budget.** plugin/tests/run.py admitted cache work without the merge priority and reserve policy of the main scheduler. The deadline restarted after waiting. Seven seconds of admission plus a 20-second allowance could consume 27 seconds. Already expired jobs still sought slots. The full run cut 16,024 jobs. Some waiting overlapped productive work. The new observations separate admission from in-run waiting.
2. **Shared checks repeatedly stopped unrelated changes.** Among 68 inherited post-merge records, SuiteHygiene occurred 43 times, MapRoom 41 and StateWriteInventory 34. Counts overlap. Oversize map entries, unreviewed state paths and shared fixtures caused failures in clean checkouts. Synthetic merge tests omitted the runner after 277272cfa8 made runner absence meaningful. Repeating a model edit in an unrelated file cannot repair those checks.
3. **A failed evidence write looked like a code defect.** In the separate Smith path, smith.py applied worker restrictions to the CLI recording the result. In code/T-6360.events.jsonl after 09:38:41 UTC November 25, six lock denials across stages accompanied two repair events and 1,105,970 reported tokens. A passing action could still produce exit 4. The isolated reproduction sent a good edit back to the model until its script ran out. See [the repair](PIPELINE.md#when-the-check-passes-but-the-recorder-fails). The archive is too small to assign this cause to the general queue.
4. **Repeated work inside checks amplified contention.** Two inventory tests each retained around 900 MiB of syntax trees. Five test families ran 46 identical inherited cases. Job summarization rescanned the same list per class and performed list membership per failure. The checks can be computed once per input. Estimates for those substeps are in REPORT.md.
5. **Failures were hard to separate.** The rotating CPU log omitted unstarted jobs and admission. A test left the worker module cache pointing to None, contaminating 58 scheduler cases in a joint run. Leaked fork helper handles and a disconnected steward labels command made repeated diagnosis harder. Historical impact beyond the reproduced selections is unknown.

## Additional causes at verification and close, December 15 UTC

The following ranking prioritizes incorrect credit and repeated work. The earlier delivery baseline stands.

1. **The close protocol confused a successful check with delivery.** The cli.py done mutation used to write a done line, task_done event and deferred commit marker even if close_status returned verifying. The train immediately sent a commit-only finish, valid only for done. The symptom was a missing audit argument on 56 of 86 close:commit refusals. The abandoned-change test reproduces the mechanism. The historical messages alone do not identify every caller.
2. **The merge target disagreed with the close target.** The land uses the checked-out integration history. The close and removal paths shared the origin default through lanes._trunk. All 25 verifying tasks with a pending close mark were on the build branch alone. Merely switching cleanup to HEAD would endanger work on feature branches. The delivery check now needs independent evidence.
3. **Incomplete test results could appear conclusive.** A deadline with one red job and one unstarted job can exit 1. A green retry proved only the named red. Also, a clipped traceback caused _pm_judge to label a persistent failure flaky even when the runner's footer still named it. PmIncomplete and PmJudgeTimeout reproduce both errors. Historical false-green frequency is unknown.
4. **Review escalation lacked a stop condition.** The third refusal prepared an audit but subsequent identical closes logged the same refusal and queried ledger history again. The day contained 579 close:audit events for 154 task and reason pairs. A replay with seven unchanged calls now produces three refusals, one hold and zero historical scans. This cannot supply the 321 missing reviews.
5. **One good criterion could cover a weak regression.** In test_proof_red_on_unfixed.Run both a weak proof alongside a passing check and a deadline exit reached closed on the old implementation. An earlier digest could also keep stale red credit. Correctness requires a discriminating test on the original implementation and a pass on the changed one. This signal is independent of the model's confidence.

## Why a passing worker can still leave the queue stuck

1. **The requested proof and the scheduled test differ.** In plugin/lib/sampo/lanes.py, _integration_wait requires a standing whole pass. The previous _pm_green_at could accept an empty affected set or spend its uncached allowance on a failed attempt. A passing partial result then left no pending request to get the missing evidence. test_pm_strict_batch reproduced both paths. The consequence is a green merge whose task cannot be closed.
2. **One incomplete batch multiplied into per-merge checks.** In _pm_pass a cut batch with no names fell back to the oldest merge and its retries. Two pending merges led to five test invocations across two runner calls. An assumed one-hour allowance did not account for the test inventory. At the other extreme, diagnostic load scaling gave a 900-second job ten hours at a simulated 40x load. These numbers measure the fixtures and deadlines. The historical builder examples in BASELINE use a separate explicit timer.
3. **Release and verification disagreed about proof.** release._proof_trees could trust a green record without the environment or the command. A resumed selection could mint a new whole receipt. A concurrent release saw the oldest claimed merge while the batch tested HEAD. Seven incompatible proof cases and a missed wait are isolated in test_full_pass_shared. A fresh matching proof was also being ignored in the reverse direction.
4. **The next worker lacked the failing assertion.** The rerun could replace the initial record. All four original exception fixtures failed to retrieve it. test_pm_first_failure now also runs the command and reader in separate processes. A builder can see a bounded excerpt on recovery without another model call to rediscover it.
5. **A worker could disappear before it started.** In serve._run_pool.settle a failed run registration returned without releasing an empty new lane. The next picker reported an empty queue. A separate TypeError paid three start attempts even when the arguments were identical. The isolated Parallel test stand-in itself rejected cwd, revealing how much wall time a failing start could consume. No live frequency is inferred from this fixture.

**A higher-impact handoff defect surfaced in the width trial.** The old serve._run_pool.ended at 96c649f175 sent work to land_later only when it was already done. Unmerged commits force verifying. Three clean workers produced zero deliveries. This circular requirement precedes every later verification optimization in that path. The corrected end-to-end test and the historical association with 16 task IDs are in [PIPELINE.md](PIPELINE.md#a-committed-fix-could-miss-the-integration-queue). A background pilot could previously recover some returned work. No historical attempt is retroactively credited.

## Why stopping computation alone left the PC under pressure

At 03:46 UTC, 395 stopped processes held 17.7 GiB of unique resident memory and RAM-backed /tmp used 17 GiB. Available RAM was about 7.7 GiB with no swap. SIGSTOP preserved the memory. Repeated verification also left two full plugin copies per interrupted self-gate and complete detached worktrees per proof. selfgate.gate and the proof paths in cli.py allocated these directly under the shared temp root. selfgate._tree collected every blob into a single subprocess output buffer. The per-process peak was about 140 MiB for one extraction. These costs multiply across concurrent lanes independently of generation speed.

The old Basalt log reported 440 low-RAM warnings, 9.3 GiB of host weights and an eight-slot configuration. The fresh bounded trial used one slot and put the excess experts on SSD. All four local models missed at least one behavior, even with a few hundred input tokens. The first-order failure in the helper experiment was incomplete understanding of precise input and output conventions. A longer prompt alone did not consistently help. An unrun criterion previously labelled red in lanes.builder_brief supplied incorrect evidence even before generation. See LOCAL_EVAL.md for the limits of this inference.

## Where useful work was lost before and after execution

* **A plan could fail before a worker had a chance to write code.** In plugin/lib/sampo/smith.py, _m_gaps constructed a partial brief without type. Normal scoring in core.ptier_of needed that value. With rival review disabled the usual tests did not exercise the same call chain. test_smith_small.FixPlanCheck now forces the standard scoring path. A second gap allowed a medium plan with two changes and one criterion through Smith, only for cli.task_new to reject it later. Both callers now use core.change_coverage_gap. Counting checks is a minimum. It cannot prove their semantic independence.
* **Tool selection was locked in too early.** Run.offered cached the request-only choice during inspection, before the title existed. A tool could count as offered before the read-only filter hid it. On the same 217 internal probes, two checked function helpers were also below the existing per-tool eligibility floor. Revising their descriptions improved their own held-out matches from one of three to two of three and from one of four to two of four. This is evidence about retrieval. It does not establish parity between models.
* **A successful merge could still require manual intervention.** In test_train.PipelineLanesTrainFirst, T-0011 was left active with “files changed since the audit” while 20 other tasks closed. The queue priority change left the train path list identical. In test_lane_land.AuditSurvives, staging another close's changelog while checking the audited files reproduced the refusal. The previous commit preflight retried that window but core.audit_tree_past_merges did not. Rechecking after the sibling commit avoids preserving a temporary dirty state. The original run did not trace every file write, so this is a reproduced mechanism and a plausible cause of that instance.

## Additional evidence from the historical replay · December 15 UTC

* **Missing goal evidence.** At e2ba311fa6, mandate.start_tree selected only completed tasks with an obtainable base. core.task_base could infer a fork point even if no start had been saved. In the failing GoalRedBefore case this returned a verdict about a check passing before work when the starting state was unknown. A second defect in red_before counted abnormal exits other than timeout as failed checks. A missing executable is insufficient evidence that the change fixed a bug.
* **A close could hide work after a crash.** Three hook readers used only the pid. Giving a task the current pid and another process's start tick caused _live_close to return true. A hand close also compared only the pid when deciding who may share the train lock. The ETA reader reported a live merge even after the process released the lock. These are deterministic reproductions in isolated checkouts. They do not establish how many historical stalls were due to pid reuse.
* **Recall could miss the active file.** recall.activation interpreted an already relative path against the process working directory and scanned all briefs to find the active one. A worker outside the checkout received a 1.0 multiplier in place of 1.5 for the exact file match. In the 3,000-task fixture this single lookup cost 13.720 ms at the median. See the [paired timings](BASELINE.md#active-task-recall-cost--december-15-utc).
* **Measurement missed context changes.** steermeter._scan tried to count summary text after claude._events had filtered machine messages. The fourth user request had two prior summaries but the meter credited only one. That biases comparisons by context age. It does not prove the worker lost memory.

## How unsupported checks earned credit · December 15 UTC

1. At 7d09c8db90 the decision to request proof in cli._code_changed covered every changed path outside tests and common prose. The later cli.task_prove_hunks had a shorter allowlist. A fixture changing Python, TOML and a Dockerfile returned 1/1 proven when the test checked only Python. Even after unifying the filters, a metadata change and an empty file returned 0/0 with exit 0. Both cases now require the check to notice each change.
2. An automatic hunk check accepted exit 127, exit 137 and a report that collected no tests. At 869d2109e8 the separate repair command accepted all three as long as a test file had been added. Brief.red_green_cmd could pair an inconclusive record with a later pass. New and historical records need consistent interpretation. See test_hunks.Hunks, test_prove.TaskProveRunner and test_lanes.BuilderChores.
3. In the comparison in louhi._GATE_RUNNER the in-memory judge changed while its on-disk source key stayed fixed. selfgate.gate could reuse the initial refusal before reaching the comparison. The three affected growth checks passed after separating the judges' verdict keys. This explains why a quality check could appear ineffective during evaluation.

## Why the same defects survived integration

* The end of a branch was treated as evidence of the result. In c2864ea857 a browser job became mandatory. In 880a1d5529 a conflict resolution retained its test and restored the workflow's earlier exclusion. The integrated workflow both skipped pull requests and tolerated failures. Run the newly added tests on the resulting merge tree and include the actual browser invocation. All 82 local checks passed after restoration.
* Two environments measured different failure modes. The first five installer cases stopped at ownership checks. With normal file ownership, one still failed. In plugin/lib/sampo/fastbuild.py the comparison kept a Python-only dictionary of phase durations in hook_ms events. That made otherwise equivalent executions differ. hooks.py records those durations, while plugin/native/crates/sampo-fast/src/main.rs records its own overall time. On a fresh read the direct native call took 0.611 ms at the median versus 25.248 ms for Python. The frequency of this defect and the fraction of eligible calls on the installed runner are unknown.
* A failed test can measure its own setup. The old test_standing_steers.py looked one directory above the repository and depended on a global executable. The cleanup test generated a call that never reached project rules. Updating the test arrangements gives better evidence for triage. It earns no credit for fixing a production delivery.

## Why comparison data and branch state could mislead the scheduler

* A task may have multiple branches. The renderer could call work merged based on an earlier subject while the named or default ref had newer commits. Checking only the assigned T-9204 branch missed two more commits on its default branch. The [six reviewed cases](LANE_REVIEW.md#eight-retained-refs-on-december-15) demonstrate the difference between branch eligibility and verified closure.
* The old reference run in plugin/lib/sampo/louhi.py reused the ordinary answer and work directories. A successful reference replaced the prior answers, and an exception after cleanup left no saved answer. Separate grading could also read during a write. In _search_vs_frontier the code used a historical grade and a mutable answer folder to compute one row. A controlled 40-second case became 75 seconds with no change to the scored result. This is evidence of measurement error. It does not quantify how many historical comparisons were affected or establish that one model can replace another.

## Planning work continued after landing

The scheduler and planner in plugin/lib/sampo/serve.py used different eligibility rules. The builder recognized a landing while _plan_group and _plan_worker_heads could still include it. At ddddf144f4 the complete worker selection included one such candidate, T-10830. A fixture in test_serve.PlanHeads merged two tasks during their fill request. The old path asked twice more, once for an omitted entry and once for scope. Their unchanged brief contents alone gave no indication of the new merge. The revised path checks the trunk again after the reply, suppresses both requests, and preserves the original briefs and refusal counts.

A second cost was independent of model speed. Selecting two worker heads evaluated 411 scoped plans in advance. An urgent-only request also evaluated all 411 before discarding the entire planned list. At the tested queue size this consumed over 800 ms even without a model. Selecting only the candidates a slot could use preserved the ordered choices. The measured urgent-only call had no eligible output. Its caller already short-circuits when there are no urgent captures, so this is a function measurement, not savings on every tick.

## Where batch membership obscured requests

T-13535 joined T-13546 on December 13 at 18:57:52 UTC. The December 14 07:25 UTC sweep dropped the source as joined. The source had zero acceptance criteria and the host remained planned. In plugin/lib/sampo/cli.py, _proof_required previously skipped all dropped members and treated any one tagged criterion as sufficient. In selfcheck.py the normal waiting list also omitted these sources. Ten requests disappeared from view this way, including one with a done host lacking member proof. A batching decision had silently changed what counted as delivered.

In plugin/lib/sampo/lanepilot.py, _record_rows could replay an exhausted three-attempt write as a different outcome. This both doubled scheduled backoff and turned an ordinary gate refusal into a charge. A separate failure in serve.py discarded the entire recovery scan when a single lane timed out after earlier take-backs. The [contention replay](BASELINE.md#december-15--batch-proof-and-lock-contention) separates these two costs from time inside the model.

## Why local model traffic produced no comparison

The 102 local_build_parity rows in the Sampo ledger all recorded a model family, zero tokens and no commit. Reference tests passed in 86, but zero rows measured two implementations. The old watcher discarded the child exit detail. It is impossible to assign every historical failure to one cause from that log.

* In plugin/lib/sampo/shadow.py, _seed copied the project and brief into a fresh HOME. It left the new ledger empty. In smith.py, cmd_code requires replay.enforce before unattended inference. The empty home reproduced the refusal. [Running the real corpus](BASELINE.md#december-15--local-model-evidence-and-status-latency) in the child's home satisfied that gate without copying consent.
* In shadow.py, _watch_build originally passed the accepted tip as the starting revision. On a solved task, smith.py's _plan_problem can reject an already passing criterion before inference. The accepted side passed on 69 FIX or FEATURE rows. These rows were exposed to that condition. The number of actual preflight refusals is unknown. A [disposable repository](BASELINE.md#december-15--shadow-starting-code) reproduced the solved input and verified the corrected starting revision.
* The watcher still graded the reference after every zero-token run. The rollup in shadow.py correctly excluded those rows, leaving no training signal or usable agreement estimate. The verdict of the pilot is independent of the comparison. A low-quality candidate still has to pass the ordinary proof gates.

## Lost ranking work and unplanned model calls

Only 198 of 3,641 open briefs had scores. Two independent conditions explain missing refreshes. The hourly timer showed no next firing despite a successful prior result. The recorded scorer timeout was followed by no persisted reduction in batch size. In a four-day replay it retried 120 items four times. The fallback in models.py can also start the installed CLI when no key is set. Ordinary test fixture creation therefore incurred a model attempt per capture. See [measurements](BASELINE.md#december-15--queue-ranking-and-capture).

Separate from speed, rerank.py used older flags after failed scoring, ignored some backlog protections and coerced JSON true to score 1. Replays reproduced all three failures. Those mechanisms can lose work without any deliberate interference. They do not establish the cause of an individual live task's removal.

## Incorrect context and duplicated work at builder handoff

The helper picker in quality.inventory selected the first eight matches by path even when the builder's task named a function exactly. Read ranges in lanes._defs counted embedded separators in long files as new lines. The report check then reparsed old functions once per new function per file. These mechanisms respectively deprive a model of existing APIs, misdirect source reads and spend CPU on repeated work. See the [two task samples and matched return benchmark](BASELINE.md#december-15--builder-context-and-return-cost). The separate [small-model trial](LOCAL_EVAL.md#december-15--corrected-insertion-prompts) still found wrong calls and behaviors after supplying more precise context. More context alone cannot establish correctness.

## December 15 · Costs missing from admission

The October 1 Sampo contract sum missed $347.4817 through December 15. At 938ef244b8, contract.py spent() used a default limit of 20,000 rows across all projects in budget.ledger before selecting its project. Separate problems include builder tags hiding the source, missing projects in three callers, absent reconciliation of detached results and a job tag raising the per-command ceiling. Budget decisions could admit extra work even with unchanged settings. See the [window comparison](BASELINE.md#december-15--spend-limits-and-recovery). These findings explain bad budget signals. They do not establish a particular invoice or model failure.

## December 15 · When the selector rewards the wrong result

At bb44548c59 lanes._failing excluded a timeout from failures. Both _side and pick then treated the absence of failures as success. The smaller timed-out candidate won the two-worktree regression. This demonstrates a scoring error. The normal merge has additional checks, so it establishes no historical false closure.

At fddfc8d04c Smith checked every draw even when its edit was identical. It compared failure counts and discarded complementary partial results. The local search replay at [BASELINE](BASELINE.md#december-15--candidate-decisions-and-their-costs) isolates the extra verification and the missed repair. It cannot measure how often a deployed backend will produce this pattern.

## December 15 · Repeated failure and concurrent spending

The old Smith phase wrote a second consecutive user message on the first rejected action. A template with alternating roles could then reject the replan. The actual verifier saw one failed criterion but the next model request omitted its number. The separate small-mode repair case at 18dcf623df exhausted a fixed script because the first edit changed the text targeted by the correct second proposal. Testing both against the same starting tree fixed that case.

In budget.reserve at 257504f66f, multiplying a new estimate of $0.25 by two yielded $0.50 while $0.80 was already held. The actual combined estimate was $1.05 against $1. Different features shared no holds, and a second process saw none of the first process's pending charges. Three incorrect admissions are reproduced in test_budget.Budget.

## December 15 · Pool and close behavior

At 1dd6a02608, combining exclusions in plugin/lib/sampo/serve.py (_run_pool) dropped the reason mapping. The underlying waits remained, while 1,846 pool records in the 21-day sample grouped at least one held task under a generic label. Treat generic counts as repeated observations. The independent census found 162 scoped briefs with plan gaps and 185 without a unique scope under the first-applicable classification. Adding builders cannot supply an acceptance contract for them.

In plugin/lib/sampo/cli.py, _cached_pass rejected incomplete receipts while _residual could select an older green on the same code. The two-module fixture in test_close_reuse_row.py showed both decisions in the same close. The older _red_full_check and _cached_pass readers also counted all events irrespective of type. A busy pool could therefore hide both red and green results before the next close. See [the measurements](BASELINE.md#december-15--pool-holds-and-merge-verification). At 5adb74c13d core.gate_history supplies all four readers. The number of failures of the suite itself remains a larger limit than the cost of finding the result.

## December 15 · What the planner could see

The December 14 consolidation retained a complete index on disk but clipped individual requests. In plugin/lib/sampo/serve.py, _contract_data cut the resulting list again. As a result none of 330 short excerpts named all requests. The scope selection and plan filling calls also used fixed groups even when only a small fraction of the output budget remained. In a 4K simulation the median eight-wide fill batch could return just 256 tokens for the entire group. These are upstream limitations even for a stronger model. The [replay](BASELINE.md#december-15--consolidated-requests-and-local-batch-size) measures visibility and sizing. It does not establish that a particular live backend made these errors or that additional context fixes reasoning mistakes.

## Aborted batch launches and duplicated work

The [December 13 workflow archives](WAVE3_OUTCOMES.md) show two aborted pools with 23 lanes never observed starting. The second launch assigned 27 lanes to four workers. All four were still on their first lane at termination. The final aggregate was empty even though the workers spent 740,854 tokens. The summary alone hides both the interrupted work and the untouched tail. Compare the dispatch membership, worker starts and reports before deciding to retry. An observed 893 added lines shared between two lane locations and two separate implementations of the same queue forecast also establish a real risk of paying twice. Neither proves deliberate interference.

## Why capacity and self-fix scores were misleading

The old backlog report and duplicate discovery threshold counted every task_done row in plugin/lib/sampo/backlog.py. On the [baseline week](BASELINE.md#december-16-utc--delivered-work-and-intake), 624 events included 209 repeated IDs beyond the first event per task. Only 27 distinct tasks retained ordered proof. The threshold was therefore 90 instead of four. This delayed matching discoveries to existing requests. It cannot explain every new item. The baseline day also included 330 replacement briefs from consolidation.

The CI watcher's _join_or_brief already identified a failure by the class set or jobs, but _brief keyed trials to the whole workflow. Of 20 current CI briefs with both fields, 19 shared one trial key for 18 causes. This can label a prior repair ineffective when another class fails. A muted trigger could also change the original cause on an unrelated brief. Both faults reproduced in isolated repositories. Existing verdicts lack enough detail for automatic regrading.

## Why model prompts could miss the implementation

The test reader in plugin/lib/sampo/serve.py used only the first module component after sampo. For a test importing a nested implementation, a nonexistent parent filename could then disappear under the tracked-file filter. Increasing model size would leave exactly the same missing hint. A transient empty Git read could also be cached as a completed lookup. The [historical replay](LOCAL_EVAL.md#december-16--test-imports-in-nested-packages) showed zero of 99 nested source changes in the first two suggestions before the fix and 96 afterward. The regression tests are in test_serve.PlanPrefill.

Recent fix recall had a separate problem. The last 5,000 events represented too little elapsed work for even one of 684 candidate fixes to retain its proof in the window. The [paired replay](BASELINE.md#december-16-utc--reviewing-the-factory-and-testing-recall) found five eligible pointers after indexing across the ledger. These changes improve the evidence available to small and large models. They do not eliminate the need for independent checks of a proposed edit.

## Why a worker could be sent back to a refused command

T-14317 reported every Python command blocked. T-5015 reproduced a narrower failure. Its stale plugin/tests/run.py triggered the Python state-write check on the .sampo mirror. The current runner already contains the upstream fix. The separate wide-check rule in plugin/lib/sampo/hooks.py recommended a runner based on file existence alone, without considering either that refusal or the environment check. A worker following both messages could keep switching commands without producing evidence.

The [cold timings](BASELINE.md#december-16-utc--worker-test-commands) also exposed repeated work in plugin/lib/fmguard.py. The state scan rebuilt the same Python traversal for name and flow analysis, then checked the working directory for each bare string. This cost is paid on changed scripts and cold verdicts. It cannot explain the entire live step latency.

## December 16 UTC · Why competent steps could still produce poor results

1. **The work order lost information before inference.** At 8dcb6ed9c8, plugin/lib/sampo/serve.py clipped criteria before preserving commands. The old Smith path in smith.py repeated a title but left out the scope and constraints available to the CLI. Only 104 of 1,442 sampled briefs exposed every command in the initial criteria summary. Smith lacked all path hints on 734 scoped briefs. A model may spend a turn recovering the same information or edit an unrelated file. The [handoff replay](BASELINE.md#december-16-utc--what-reaches-a-worker) measures this mechanism. It cannot attribute every bad patch to the prompt.
2. **Reload could turn a known empty test into evidence.** core._fmt_value joined command entries with commas. _parse_value split shell arguments and stripped trailing quotes. Brief._verify_gapped then missed the original command. The new test_no_test_result_cannot_turn_green_after_command_with_comma_is_reloaded demonstrates the effect even when the tool exits successfully. A second clipping point in serve._prompt also rewrote planned commands. Fixing only one reader would leave the other failure.
3. **The retry had no way to create the missing audit.** train.py consumed a merged retry slot and rebuilt a scratch tree despite unchanged missing evidence. The ledger sample gives an upper bound of 158 excess refusals. The fixture shows another lane can now advance. A live saving has not been measured.
4. **A cheap model can pass a narrow test with an incomplete repair.** The 9B typed insertion for citations passed both hidden methods and failed a third in FindingCorpus. The earlier benchmark could miss that distinction. No production promotion follows from four historical examples.
5. **The cost comparison mixed scopes.** cost.py and flowreport.py disagreed on project folders and child sessions. second.py and measure.py lacked a reliable join for a paid rival read. A cheaper-looking lane could be missing cost. Fixing the attribution changes the report, with no demonstrated decrease in the bill.

These are reproducible software and evaluation errors. The evidence provides no basis for attributing intent to a Claude session.

## December 16 UTC · Intake and verification feedback

* **Excess task creation.** In eco.py the last daily slot was counted before taking the filing lock. When all older briefs were closed, the fallback could file another. concerns.act also filed every eligible concern at once. A cap alone would have left the remaining items indistinguishable from unhandled misses in steerrecur. An explicit deferred set and a retry on a quiet tick keep distinct requests available.
* **The scheduler repeatedly loaded its own input.** fastmerge.shape_due looked up the green mark by reloading all postmerge records inside the quick-merge filter. For 459 quick merges, one marked decision implied 460 scans of 2,048 records. Small batches also took a timestamp arithmetic path that could raise an exception. The current project had no green mark, so the worst timing is a replay of a later state. The separate ancestry work was present even without a mark.
* **A warning made every later prompt slower.** lanes.pm_stuck_line indexed only the earliest record. Once anything was late, it reloaded the whole collection separately to display pending and failed records, even if the user saw the same three names. This cost 53 ms per warm call here.
* **Reused proof could outlive its inputs.** The class digest and core.env_id omitted home roots. An earlier passing check also settled a postmerge conflict after the record's failing classes or the checked HEAD changed. The [replay](BASELINE.md#december-16-utc--queue-growth-cache-reuse-and-postmerge-cost) separates reproduced stale passes from historical production outcomes.
* **Repeated cleanup obscured actionable failures.** The leftover sweep had no representation for a recorded branch that vanished after the lane folder. A rejected changelog draft lost its rejection reason and pending commits lacked the same retry accounting as other closes. A fresh branch inventory and a common refusal path preserve recoverability.

## December 16 UTC · Why a landed change can wait for days

1. An unchecked acceptance command, proof that has gone stale, and a transient refusal are different conditions. Of 85 landed briefs, 58 have unchecked commands and 82 have some historic pass. Only 25 have all declared checks ticked with no check recorded for the current tree. These groups overlap. One regression in `cli.task_finish` accepted an unrelated pass while a checked command would now fail. Another in `train._refused_before` retained T-12436 after a lock wait because progress output hid the refusal.
2. The cost repeats for every attempted close. Two `core.code_tree` calls consumed 59% of one T-12311 preview. They removed 17,771 tracked mirror paths individually from a temporary index. T-11985 selected 293 test names, including 285 without a recorded code link. T-10453, T-12311 and T-12456 selected 316, 338 and 344. Narrow criteria alone do not bound close time.
3. Conflicts and environment changes affect which result is usable. A path outside the candidate blocked two merge paths. An old verdict could release a different command, environment or malformed record. Current candidate paths and current inputs must agree again under the lock.
4. Scheduling overbooked two slots and could send a planner and a worker to the same slot. The planner also scanned the archive once per adoption, examined up to ten attempts across two paths with a budget of five, and missed newly available work. The earlier tests covered each path separately. See [measurements](BASELINE.md#december-16-utc--replaying-real-sampo-work).

## December 16 UTC · A concrete failed finish

A private replay of T-11985 on e9bb319a3a took 1,202.65 s and refused completion. Its own five tests passed in 20.6 s. The linked step then used 1,155.3 s. The first runner took 582.4 s and reported two failures. The second took 572.0 s and reported five. Both left classes unrun. The 600 s limit applied twice because `cli._close_affected` retried ordinary nonzero exits, including cut-short runs that reported failures. A short criterion pass alone cannot settle this task.

Four of the five failures were stale checks. Two prompt inventory tests lacked the new bounded `smith.Run.draw` call. The rival fixture omitted task and role attribution and the moved-state fixture still granted trust by a short ID. The remaining failure was the 30 s census subprocess timeout in test_outcome_probes. `wired._scan` indexed the same unchanged modules for the default and all-verb graphs, repeating module binding and most edges. Reuse within a single scan brought the replay to 20.75 s with identical results.

A separate selection defect in `cli._run_py_names` read a second runner's directory as a test name. In the mixed-runner reproduction the actual Python argv was correct. That distinguishes an error in accounting from a proven argv failure. The red verdict now includes an unmatched selector. The original T-12731 command is still missing for a complete historical reproduction.

## December 16 UTC · How a local edit becomes a long close

1. In plugin/lib/sampo/cli.py, rule_test_names deliberately treats an unlinked test as a repository rule. Six subprocess modules used a fake model through test_code. Their names did not match smith.py and none declared a scope. On 46ade68f02 they ran for fastmerge.py as readily as for Smith. Their earlier cached class times summed to 325.05 s. Real standing rules must keep this fallback.
2. T-10453 exposed environment leakage in plugin/tests/test_lanes.py. CompactSecret set HOME but inherited FOREMAN_STATE. A normal rerun hid all seven failures. Giving it a separate outer state reproduced all seven and exposed writes intended for the temporary fixture. A passing rerun in a clean shell alone was insufficient.
3. T-5841 had four apparent capability failures from two commands. The outer invocation recorded the inner failure twice. Deduplication requires matching task, evidence wrapper and failure kind. The two real failures still count. T-12271 separately retained one newer failed run despite an earlier passing command.
4. A lock timeout in plugin/lib/sampo/commitments.py lost a baseline measurement. Its judge also accepted a command quoted in failure evidence on another task. Both made status misleading. Deferred measurements need their original timestamp and current owner, and coverage needs the same evidence checks as a close.

## December 16 UTC · Why apparently completed work keeps occupying the queue

1. In plugin/lib/sampo/train.py a deferred close could rely on proof from before a sibling landed. In the reproduction sibling.txt changed from the tested value to 2 before publication. Requiring a fresh unwaived pass on the integrated tree and serializing publication removes the stale success. A rebased runner must measure changes from the actual landing range.
2. In plugin/lib/sampo/cli.py two large suites were pulled in through local fastmerge imports. Historical timing for 271 classes was 2,045.6 worker seconds. The five required classes in that sample used 76.9 seconds. Only explicitly supported modules get this narrowing. Ambiguous discovery and other triggers retain the full selection. A later missing UI executable also invalidated 851.3 seconds of otherwise green linked work.
3. A growing age field defeated the existing exact-match filter in serve._park_once. The reason for resuming was identical. Separately, friction._instances used to reload and save once per line. A burst of 25 now takes one inventory read, one save and one log edit, preserving order. The longest sampled red-failure ticket already held 1,101 instances in 296,497 characters. No history was discarded.
4. A quoted prediction key could close another planned task. T-7688 requires the appropriate deferred prediction and rechecks its identity under lock. T-8839 also requires checking explicit step coverage after criteria are supplied later. Two changes with checks only for the first now fail initial focus.
5. Old selector names can silently remove test coverage. The class name BuilderChecklist occurred twice in one file, hiding earlier methods. The static test audit now fails on duplicate definitions. T-6722 and T-8619 have eight concrete checks at their original selectors, including a real failing change, review, train and saved close text. A controlled process status by itself is insufficient evidence.

The T-0012 contention failure did not recur. The retained output had no underlying refusal. The separate, reproducible stale-proof defect does not establish the cause of that observation.

## December 16 UTC · Why apparently finished work came back

1. **Publication raced with proof.** In the 21-lane case, two final tree reads surrounded a sibling's CHANGELOG.md write. Three lanes saw the changelog, its temporary file or both and refused perfectly good self-audits. Forcing a 180 ms rename window and a 750 ms post-stamp delay reproduced this. The ordinary case and two widened runs closed all 21 after 460cbd9c88. Genuine edits still invalidate proof. The fix shares the publication lock across a short write or pair of reads in cli.py and train.py.
2. **One short job acquired several wait budgets.** The worker loop, gate and CPU admission could wait against separate deadlines. In the controlled 200 ms case admission took up to 30 s. workers.py and plugin/tests/run.py share one monotonic admission deadline. A 125 ms debit leaves 75 ms for CPU admission. The independent memory limit and running transport remain in force.
3. **The report lost historical evidence.** cost.builder_parity_rows compared all done work with the most recent 50,000 events. A busy day discarded older finishes and a finish was treated as a landing. The archived event join recovers 4,095 measurements and 1,817 merge records in the comparison cohort. This fixes attribution. It provides no evidence of intent or of a change in a model's ability.
4. **An unverified speculative plan could become available to another agent.** draft.ahead could continue after a failed commit. Creating a normal worktree also materialized 22,371 paths to add one file. Check the index against the parent, reserve the plan path exclusively and require a successful one-file commit. Keep failed attempts for inspection and exclude them from adoption.
5. **The three diagnostic failures had different causes.** PipelineLanesTrainFirst affected T-12137 and T-7908. LastLineReaders pointed to an unregistered final planner envelope reader for T-9589. SampoEnvNames found a parallel environment reader in T-12070. Test the final envelope, share the resource parser and verify native and Python decisions. A blanket rerun would leave every underlying cause in place.

## December 16 UTC · Failures that waste a full attempt

1. **Missing verification targets.** Of 501 unresolved named requests, 361 refer to absent modules. The old train started a process for a missing module in test_approval.NoSuchTest. The new literal check returns a gap before launch. Dynamic selectors still require discovery.
2. **Local selection lost its purpose.** Smith, direct planners and structured choices could reach models.complete without an identifiable job. The extra reasoning path re-entered the same guard without the approved purpose. test_models.OpenAIShape reproduced four false exclusions and two budget records without transport.
3. **A priority hint could survive the launch it requested.** In test_fm_run the serial run picked T-0002 again ahead of T-0001 after an unproductive return. The pool also left a request behind. Stale priority was a scheduling defect even with a single writer.
4. **Failure attribution could require another run.** All five recovered first-failure test classes failed before the ports. The gate and affected stage did not retain the precise run record through retries and truncated console output.
5. **Release state could disagree with history.** Fault injection after a pin replacement lost the corresponding ledger append. Retrying an interrupted rollback could reverse it. The watchdog could act on an earlier promotion. test_control and test_watchdog cover these boundaries.

These are additional defects in the held build. The frequency of live failures caused by each one remains unknown.

## December 16 UTC · Active queue and retained fixes

1. **Delivery costs dominate the throughput target.** From Nov 26 to Dec 14, 334 landed singles averaged 48.39 builder minutes per credited request. Even the 132 landed batch hosts averaged 13.09. Three continuously busy builders at 500/day have just 8.64 minutes per delivery before other serial work. The historical mix cannot reach that at width three. Dispatch reuse helps, but the measurements in [the batch analysis](run-batch-ab.md) contain neither token counts nor a causal experiment. A batch member must still prove its own result.
2. **Verification debt is persistent.** The baseline identified 361 checks pointing at absent modules, before considering renamed classes. Restoring actual tests and implementations made 45 more checks selectable. The 1,107 records without acceptance rows include unplanned intake. Dispatching them as code tasks would bypass the contract. scripts/sampo_queue_checks.py counts them separately.
3. **Test results depended on the launcher.** In train._base_red_once the nice wrapper hid a unittest request. The old command also failed to acquire the runner ID used to compare failures. test_train.BaseCheckNormalize reproduced it. All three OperatorSwitches cases saw an inherited load override before the fix. test_evidence.StateRelative reproduced a check that passed against a file available only in the root checkout.
4. **Repeated observations looked like new faults.** In the Dec 9–14 pilot replay, 62 candidate groups reached the old threshold and only five reached it counting distinct non-verdict tips. These are trigger candidates, not delivered alarms. test_watchdog.PilotRepeat, test_pilot and test_stalled_work also exercise stable refusals, changed evidence and relaunch identity. Replanning for a gate that still lacks the same proof spends a worker without changing the result.
5. **Selection and verification used different evidence.** Fast token generation cannot certify repairs. The serving probe, gap reader and matched comparison now expose the denominator and holdout IDs. The split Smith path had no independent failing assertion from its planner. test_smith_planned_tests exercises the generated case, false red, red digest on resume and hidden grade. Actual lift on novel tasks remains unknown.
6. **A branch count overstates distinct work.** Git ancestry omitted 18 already-applied commits on 13 unoccupied refs. A matching subject or patch ID alone was insufficient. scripts/sampo_lanes.py --replayed compares the exact before/after file objects and requires a matching ancestor order. A later revert still needs separate review.

## December 16 UTC · Why extra model calls can waste a turn

1. **The author could be its own reviewer.** There was no working T-4317 council module on a716bd2a13. In the first local experiment the original prompt led with an affirmative example. Its final answers accepted nine defective proposals in 16. An objection could turn into an incorrect acceptance after discussion. The separate follow-up on T-5208/9 agreed with that concern. The balanced prompt reduced false acceptance to two but rejected five correct proposals, up from three. See the [matched rows](local-council-20261216.csv). External proof remains decisive. There is no evidence of frontier-level coding ability.
2. **GPU fit hid host costs.** The server reported both models fully GPU-resident but host MemAvailable crossed below 8 GiB while their two processes showed over 12 GiB combined anonymous RSS. They expired and MemAvailable recovered by more than 11 GiB. Admission now checks memory on each extra opinion. An interrupted plan review no longer triggers another planner call. The trial does not establish the allocator or ownership of every page.
3. **Work could be acknowledged by the wrong consumer.** PreToolUse consumed mail before Smith saw it, a short run address could match another task and equal send timestamps could incorrectly move two cursors. The new nine `test_bus_agents` cases include delivery, collision and project isolation. Only actual worker launch acknowledges a runner hand-off.
4. **The old scan missed 2,142 held and batched briefs.** Of 1,098 matches on newly recovered checks, 719 were repeats. A missing module was often repeated by a child, a batch and a programme. One diagnostic selection now covers all 379 distinct tests. It never distributes or publishes a single pass as proof for unrelated revisions.
5. **Review and measurement could depend on incidental state.** An isolated forecast test needed an earlier import. The old command registry missed a model report and a card. Training switches could enter test processes. The new tests isolate that environment and enforce attribution of training and receipt writes. These are independent of machine speed.

## December 16 UTC · Causes confirmed in the grouped backlog

1. **Work still needed planning.** Of 681 ordered briefs, 305 had no criteria. The 304 groups represented 1,532 distinct original requests marked dropped by consolidation. Only 96 originals had criteria. These are unresolved commitments, not 1,532 successful deliveries. The ordering placed complete records in all of the first 50 spots. This argues against blaming these groups alone for idle workers.
2. **The scheduler did work twice.** The selection test counted two calls to `core.order_queue` for a single pick. The cap warning scanned three times at one unchanged cap and counted five candidates with one eligible. The fix preserves the actual launch gates. These numbers are fixture results, not timings for the production loop.
3. **Small prompts lost distinctions.** `serve._contract_data` clipped many group titles immediately after common prefixes. In 1,049 short excerpts the description was under 32 characters. The corrected allocator preserved at least 32 characters for every longer title. A larger excerpt costs tokens. Actual model quality still needs a blind comparison.
4. **Routing could depend on irrelevant words.** In a synthetic Steward history with 50 feature and three research examples, 400 unseen words alone flipped the classification to research. The old smoothing formula multiplied the unseen term's class bias. The new scorer ignores absent buckets. No observation establishes intentional obstruction by a session.
5. **Hidden work consumed resources.** A two-attempt model session could spend a third attempt through provider fallback. The Board created 15 drawing contexts even for a complete shared feed. A locked reservation and lazy drawing removed those extra operations. Browser counts are measured. VRAM savings and model spend remain unmeasured.

## December 16 UTC · Why grouping could lose work

1. The fold ledger treated batched members as independent if they lacked a parent. It ignored the `batched_in` field used by the queue. All 925 references in the snapshot pointed to open hosts. In a disposable test, an old drop verdict still removed a held task. The current snapshot, proposal, acceptance and apply checks now share the queue's ownership rule.
2. The prior `foldapply._action` treated a line in a file as adequate evidence of a built request. The proposal pass found 522 such possible matches. A regression with an unrelated line was accepted without a second reading. The new check requires an explicit current review. This is a demonstrated risk, with no estimate of historical production losses.
3. Bulk recall recomputed intersections for every title against every completed task and parsed identical requests repeatedly. An index restricted to terms in this batch preserved all results at 14.3% of the prior wall time. No tokens are spent on this step.
4. Card writer attempts could be consumed repeatedly by the first declined request. Long text was also clipped before rebuilding its identifier. The queue and ledger could disagree indefinitely. The UI example scheduler supplied the same prior count to concurrent paid attempts. These are separate defects from model reasoning quality. See the fixed fixtures in test_card_authoring and test_ui_examples.

## December 16 UTC · Repeated criteria, stale reviews and mismatched tests

* The builder counted and copied every saved acceptance row. T-10786 had 106 rows but 13 distinct requirements. Its task text exceeded the 8,000-character gate before a builder could start. The fill planner already reduced repeats in its own request. The separate builder path in lanes.builder_brief and repeated CLI additions still produced waste. The historical source of every duplicate is unknown.
* A missing exact module in core._run_py_misses triggered a fallback scan across all 1,319 test modules. The old substring search could accept nonexistent modules and partial methods. The real selector in plugin/tests/run.py requires whole dotted parts for test names.
* Intake used the manual batch path after choosing a group automatically. Without strict project settings, the host could pass the proof check with a stale result. Independently, foldcheck.build counted an old approval as current while foldapply rejected it. Both problems make the status overstate readiness. The paired fixture, counts and limits are in docs/BASELINE.md.
