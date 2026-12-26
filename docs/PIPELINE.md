# Why Sampo gets stuck between a request and a verified change

**The expensive unit is a verified delivery.** A cheap first call saves money only if the worker can finish, pass review, and land. Sampo usually chose Haiku, often left its worker to rediscover the task, sometimes lost the most important review detail, and compared model results using a subset that had already landed. These mechanisms can waste even a capable model. The trace cannot measure what a frontier model would have done with identical work.

## Evidence

The observation window runs from November 23 at 23:30 UTC through December 14 at 23:30 UTC, excluding the end. From the Sampo checkout run

```sh
python3 scripts/sampo_pipeline.py --start 2026-11-23T23:30:00Z --end 2026-12-14T23:30:00Z --retrieval
```

This reads state/projects/foreman-4a056f/ledger.jsonl in append order and that project's task briefs. The optional file replay also reads local Git history and tracked paths. It makes no model calls. Briefs and tracked files are current snapshots, so rerunning later can change the breakdown. This replay covers the live ledger file. If the window has rolled into archives, these figures will be incomplete.

### Where the work goes

There were 2,719 ordinary routing decisions, including 2,707 Haiku picks (99.6%) and 12 Opus picks. Escalated resumes separately requested Sonnet 289 times. Of 6,613 review cost events, 6,423 named Haiku, 189 Sonnet and one a Qwen model. Reusing one family for both stages risks shared blind spots. These counts do not establish correlated mistakes.

There were 1,825 actual queue launches on 1,015 IDs. They requested Haiku 1,451 times, Sonnet 172 and Opus 12. The other 190 launches lack a clear request. Historical launches use the preceding unused route for the task, cleared on session return. New launches record the requested model directly. A request cannot prove the backend that served it.

|First request in window|IDs|Relaunched|Refused at least once|Reviewed|Changes requested|Blocked|Landed|
|---|---:|---:|---:|---:|---:|---:|---:|
|Haiku|895|464|539|402|357|345|291|
|Sonnet|54|17|35|23|20|22|20|
|Opus|5|4|5|5|5|0|4|
|Unknown|61|51|26|26|19|13|6|

Columns overlap. Launches after escalation remain in the original cohort. A change request is a pilot lens observation, possibly one of several, and may be mistaken. Landed requires a recorded landing with a tip and no later reopening seen in the window. Only the [daily audit](BASELINE.md) checks delivery with ordered proof. A task can enter or leave the window partway through its life.

Even among medium FIX tasks, the Haiku group relaunched 125 of 224 IDs, had changes requested on 88 of 96 reviewed IDs, and landed 74. The Sonnet group relaunched 4 of 18, had changes requested on 7 of 8 reviewed IDs, and landed 9. Those groups are small or differently selected. Sonnet can inherit earlier work and harder recoveries. This is poor evidence for ranking model intelligence. Sampo has no matched trial here against Codex or an unassisted frontier model.

### Specific breaks in the pipeline

1. **Planning lost intent.** In serve.py, the scope call sent titles and up to 1,000 paths. File selection could use log chatter. The fill call flattened sections and clipped the first 2,500 characters. The worker summary could silently stop at three criteria. Today 263 of the 1,015 briefs have more than three criteria. Of 126 batch or compound-batch briefs, 89 exceed three and six have only one. The pipeline now uses bounded contract fields, an explicit count and a targeted criteria lookup, plus member IDs and regression guidance.
2. **The runner repeated failures without improving the next input.** The ledger contains 958 plan refusals. Sixty exact task/reason pairs reached three. T-11389 reached 102 in December. At most 553 historical rows occurred beyond the third identical pair. This upper bound ignores intervening successes and changed inputs. It is neither saved calls nor a dollar estimate. A single call can fill multiple tasks. The new counter survives a handoff, includes prior feedback, skips held lanes, and resets when the contract changes. The separate worker no longer buys a replacement it cannot apply.
3. **Reviews could lose actionable details.** In 6,523 reported task findings with severity, 374 lacked a file and started with a dash, including 38 high. Of the 374, 364 still had a fix field. Only the fixture establishes the parsing defect. A two-location citation displaced the explanation into the fix field and dropped the proposed fix. Twelve low findings could also crowd a high one out of the next worker's 600-character recovery message. The parser and ordering now preserve the issue and prioritize blockers.
4. **Model selection ignored downstream cost.** On 150 IDs in the initial Haiku group the queue launched Haiku after at least two distinct tips had attracted change requests. Distinct rejected tips are a warning signal, not the exact escalation rule. The builder brief enforced a review floor that the headless scheduler bypassed. The repaired route observes critical or repeated failed rounds, including structured severity and headless boundaries. The configured adaptive mode gives large work and timed-out fixes stronger support, leaving manual overrides intact. The old 5,000-row lookback lost widely separated rounds. The incremental review summary now survives unrelated traffic and rotation.
5. **Closing is an expensive integration problem.** Of 13,602 gate refusals the largest groups were close audit (2,313), missing fields (2,149), acceptance gaps (1,639), other close gates (1,236), changelog (1,072), and run (909). These are events, not unique bugs. Some checks caught real omissions. A close attempt could be counted while verification was pending, and one unrelated passing command could satisfy the additional machine check for a batch. Strict mode now requires meaningful recorded evidence tied to each credited member. This is a minimum. It cannot tell whether an assertion tests the right behavior.

### Concrete examples in the Sampo ledger

* T-14367 named ten tasks in one compound request with one broad criterion. On December 14 at 19:08:51 UTC a reviewer flagged a lock timeout in the resume path that could stop sibling work. The regression for busy exits exercises that boundary. A repository shape test alone cannot demonstrate it.
* T-14534 grouped nine tasks. At 22:56:07 UTC a reviewer reported missing coverage of T-14524, T-14525 and T-14526. This illustrates why each member needs its own evidence link. The reviewer report alone cannot determine the final state of those tasks.
* At 21:19:49 UTC a reviewer on T-14439 questioned treating a red check as inherited merely because a fix had been filed. The suspended lane retains ownership. This report does not certify its change.

### Why earlier work missed it

Git shows substantial work on these problems. Commit 881b029f0c (November 22) made Haiku the explicit default and documented escalation after two failures. cd48df82fd extended the preference to pilot review. The launch paths drifted. On December 10 the project fixed the planning worker's command invocation (T-12574), added backoff (8b63e57044), and persisted backoff through re-exec (f31d6409ac). Backoff alone leaves the same bad input eligible. Separately, the existing model comparison in models.py could see only 18 classified Haiku builder units in this replay and had no comparator. It used lane_builder events and shipped units, missing queue failures and many launches. The new view retains all queue launches alongside the old shipped-unit comparison.

These are ordinary engineering failures with reproducible mechanisms. The sampled lead responses contain no explicit refusal to work on AI research. The lead and scheduler are separate processes, and the lead was waiting while the queue was struggling. There is no evidence here of deliberate sabotage or a basis for assigning motives.

## Offline file selection experiment

Use distinct task/path pairs from Edit and Write events after a launch, restricted to current tracked plugin and scripts paths. The two selectors see the same present-day contract without history, and the new one gets filenames from 150 non-merge commits before the window. Both use one task per prompt. Of 760 eligible IDs sorted lexically, every fifth was the design sample. A 240-path cutoff looked good on those 152 IDs and lost 53 edited paths on the remaining 608. That design was discarded. The revised format retains every baseline candidate, adds at most 120 frequently changed paths and related tests, then groups repeated directory prefixes. Ordinary formatting is retained on lookup failure, retry or when grouping costs more.

|608-task comparison|Old|Discarded cap|Revised|
|---|---:|---:|---:|
|File-list characters|17,910,973|4,409,863|11,690,864|
|Edited paths represented, of 1,856 pairs|1,530|1,477|1,653|
|Tasks with every observed edit represented|393|382|467|

File-list text fell 34.7%. This comparison reuses the validation set after revising the design. It measures candidate availability, not file choice, actual token bills, or code quality. Current briefs can contain facts learned after launch. New and untracked files, Bash edits, and multi-task prompts are outside the experiment. The narrower contract can add some text elsewhere.

## What would establish model quality and price

Freeze a stratified set of Sampo-only bugs by tier, batch size and failure mode. Use the pre-fix tree and original request. Keep later fixes, reference tests and reviewer comments hidden until scoring. Run the identical contract and tool budget with each candidate, the baseline frontier model alone, and the candidate with Sampo. Include timeout and refusal cases in the denominator. Score repeatable hidden failure-to-pass tests, untouched adjacent tests, landed state, review rounds, reversions and total cost including rescue and review. Separate input, output and cache tokens. Never treat missing prices as zero. Select a cheaper route only if quality holds at the same task mix and total cost per verified delivery falls. Live trials remain deferred during the hold.

## Recovery and escalation accounting

T-12809 reported that escalating two aliases to one backend could repeat the same request. The regression uses the same model string for all three attempts and ignores the temporary output filename. Before the change there was one distinct prompt for the planner and one for the builder. After the change there are three each. The planner gets a redacted refusal and a repair instruction. The builder changes its investigation strategy by recovery number. A repeated missing plan file blocks the fourth paid worker. Changing the request is a mechanism. A matched live trial must establish whether it actually helps.

Use the same replay command with `--escalations` to include task IDs, reason codes, digests and the next observed landing, reopening or pilot exception. Of 305 escalations, 147 were followed first by a landing, 113 by an exception, and 45 had no outcome in the window. There were 199 rows without a recognized code. A later landing may be due to other work, and multiple escalations can belong to one task. The join avoids exposing the raw reason or prompt.

A missing worker return could also strand a corrected lane during an explicit pilot retry. T-14481 now has a guarded path back to review, tested on a synthetic lane. The review still runs. T-11883 now counts different random scratch directory names against the same failure budget. In the paid review path, a forced I/O error writing an unparsed outcome used to raise after the model returned. It now preserves the unresolved result, and the ledger flush returns the unwritten suffix without repeating successful rows.

## Why cheap workers kept getting the same assignment

A replay computed the same escalation predicate immediately before each of 2,707 Haiku route decisions. The old tail identified 237 eligible decisions. The accumulated review history identified 676 on 420 IDs. Of the additional 439 decisions across 288 IDs, 305 on 203 IDs also had two distinct rejected pilot tips by that point. Another 88 decisions had no such tip. A route is a proposal. A reviewer can be mistaken. This establishes lost state and exposure to the policy, not a forecast of better results or lower prices.

The replacement stores counts, current review and maximum severity in a versioned checkpoint. The old 5,000-row view of the measured ledger returned 32 IDs, taking 5.39 ms median over ten reads. Full reconstruction in scratch state took 1.047 seconds for 3,753 IDs. The checkpoint used 83,550 bytes and a warm lookup took 0.992 ms median over 20 reads. Rotation or a bad checkpoint causes a rebuild. It stores no finding bodies.

### Worker input and cost

The 53 sessions with final usage envelopes were matched by exact Sampo lane path and session. Median tool count was 79, p95 was 149, and the median number of assistant messages was 48. Shell calls included 397 task-show lookups. Of these 220 requested their own task without options, 143 used --full on their own task and four requested one section. The approximate result sizes were 856,165 of 3,837,072 characters. This sample omits the interrupted majority. Some reads were necessary.

For the 47 distinct briefs available from those sessions, 46 have scope. At least one scoped path was absent from the title and first three full criteria on 44 briefs. A literal substring comparison found 24 of 198 scope entries in that input. Including the new handoff raised this to 192 and covered every scope entry on 44 of the 46 briefs. The other two provide a targeted scope lookup. Median added text was 410 characters and the maximum was 649. Current briefs can differ from the originals. No model savings are inferred.

Reviewers and planners now supply project and task or group identifiers. An interrupted builder can recover token counts from one matching regular transcript up to 32 MiB under its project store, omitting sidechains and taking the last usage per message ID. The final envelope wins. On 51 of the 53 complete sessions the reconstructed total matched. On two it differed. The combined estimate was 219,717,280 versus 213,475,049 reported tokens. Recovered rows carry a source tag and no invented price. Cache lifetime breakdown can be absent. Session summaries now derive weighted usage from this same receipt instead of scanning all contemporaneous work in the project.

### Repeatable comparison

Run from the Sampo checkout with its full Git history. These commands use local code and disposable files.

```sh
python3 scripts/sampo_quality.py
python3 scripts/sampo_quality.py --case citations --candidate "$(git rev-parse HEAD)"
python3 scripts/sampo_trial.py --count 500 --batch 25
```

The eight cases cover citations, routing, batch evidence, board publication, verification ownership, planning, review memory and cost. Each original must fail one named assertion while its neighbor passes. Both must pass after repair. Missing, skipped or errored tests invalidate the case. For a later matched trial, export a new private directory with --case NAME --prepare DIRECTORY. Give only that directory to the worker. It includes pre-repair plugin source and a short reconstructed request, without history or reference tests. Review the resulting patch, then score the full ID of a local candidate commit based on the exported revision. Only plugin/lib comes from the candidate. Both checks come from the reference. The evaluator executes trusted local Python code. A temporary home is not a sandbox for unreviewed changes.

The second script uses a scripted worker in an isolated Git fixture. It exercises the serial runner, a failing file-content check, a commit, the strict finish command and a fresh check of every blob in HEAD. Each batch starts a new fixture. This separates basic plumbing from the cost of solving a bug, waiting on other lanes, reviewing the change and merging it. Use the 24-hour validation in ROADMAP.md to measure those costs.

## When the check passes but the recorder fails

Replay with `python3 scripts/sampo_pipeline.py --start 2026-11-23T00:00:00Z --end 2026-12-14T23:30:00Z`. Read smith_evidence. This uses only per-task Smith event files and omits duplicate message journals. Nine out of nine recorded verifications returned the project lock error on T-6088, T-6095, T-6360 and T-6361. That result applies to this small historical path. Most ordinary headless launches used a separate path.

In test_smith_budget.CriterionEvidence a scripted builder made the correct edit. Sampo tried to write its project lock under the same limits it gave the test. This broke recording even when the test passed. Moving the scratch directory left it broken. A larger model would still have received an error. Previous command-only checks could miss the failure at the transition into persistent state.

The coordinator now records the restricted command's result and emits a receipt for the task, criterion and exit status after persistence. Without a matching receipt Smith blocks and reports a recording fault. Only a recorded failure is suitable feedback for another edit. The fixture now reports exit 1 before editing, exit 0 after editing, matching tree evidence and no repair turn. Missing required setup stops execution. No retry widens the command's access. No change is made to existing opt-outs.

To track subsequent quality, use the steward labels command with `--use intake-tier --json` or a supported `--lens`. The five outcome counts use one read of the archived briefs and ledger. A label is useful for stratifying an evaluation. It is insufficient to establish which model would have done better on an identical task.

## Where an apparent quality gain can come from, December 15 UTC

The close path could reward a passing test that also passed on the original bug. A clipped suite could hide a second failure. A successful verification step could also produce a delivery event while the task remained open. These defects undermine feedback to both the worker and the routing policy. An aggregate comparison of historic close counts by model would confound both workload and evidence quality. The 99.6% Haiku share in ordinary routing leaves only 12 Opus picks on different work. There is no matched frontier comparison in those logs.

Run `python3 scripts/sampo_quality.py` in a trusted Sampo checkout with the local commit history. Twelve pairs now include interrupted suites, clipped logs, delayed landings and weak proofs. Each reference parent failed the intended test and passed its neighbor. Each repaired version passed both. That is calibration of the test, not a score for a model. The worker must receive the pre-fix source and request only. Score the candidate with independent tests, log the first and final results, and charge unsuccessful work, review, proof and retry costs to the same task. Use fresh defects for the final comparison.

An unchanged audit is a coordination issue. The closer records close_audit_held after three identical refusals. New evidence or a tip change permits another attempt. The stage holding a task must be visible before routing another edit to a worker. A stronger model editing a previously correct file cannot replace a missing independent review.

## A committed fix could miss the integration queue

The parallel runner and the closer had conflicting assumptions. In serve._run_pool.ended the pool sent only a done task to land_later. The closer in cli.py and lanes.close_status leaves a task with unmerged commits in verifying. In a private two-worker trial all three simulated workers correctly committed first and then called finish. All three exited successfully. All three stayed verifying and the pool reported an empty queue. Changing only the model cannot fix this control flow.

For the original 21 days, pair run_lane to the next run_session by ID. Require a finish with positive runs and zero failures and then a task_done or task_verifying event in that session. There were 375 such observations on 334 IDs. Current task files for 30 of those IDs contain a landable, not landed note. Matching the note to the second of the close event gives 18 events on 16 IDs, 13 rated strong and five ok. For example T-11518 line 120 records it on December 14 at 06:54:20 UTC. Only two of the 16 have a subsequent lane_landed event in the replay. The brief corpus is incomplete and the historic session rows lack the necessary exit field. Other paths can also land work. This is a signal to investigate, not a count of lost deliveries caused by this defect.

A clean worker exit with strong evidence in the assigned lane can now enter review from verifying. A re-exec retains the same eligibility test. A configured integration branch still needs its train and identified merge. Without a pilot the ordinary direct integration path checks the existing review and patch IDs, repeats criteria after a rebase, checks that the contract and lane still match, and calls finish on the integrated tree. A pending or refused close gets no credit. This fixed the trial without changing any real pending task. The worker never adjudicates its own delivery.

Run `python3 scripts/sampo_trial.py --width 2 --count 8` from Sampo to exercise the direct path. The script records the observed peak, requires the ordered proof and checks each committed file. The scoped tasks use real Git operations, a scripted worker, no API, and no external repository. In the width trial every batch had eight verified files with zero retries, unresolved launches or stalls.

|Worker limit|Observed peak|Seconds in run|Seconds including setup|
|---:|---:|---:|---:|
|1|1|7.562|8.723|
|2|2|9.948|11.263|
|3|3|10.198|11.507|
|4|4|10.077|11.436|

A width of one uses a different path, with no lane per task. At higher widths the merge worker is serial. On tiny changes the extra checkouts and gates cost more than parallelizing the edit saves. This experiment measured neither model latency nor the configured train. Keep the live width conservative until a comparable real workload establishes the best verified yield.

### Separating model capability from process failures

The offline suite in scripts/sampo_quality.py now has 19 paired cases. Seven additions cover the original exception, release provenance, incomplete landing coverage, overlapping runs, registration, deterministic launch errors and the integration handoff. Each known parent must fail its intended assertion alone and the reviewed repair must pass both checks. A separate run of the combined library at 9b43675e49 passed all 38 checks. These are historical regressions and can be memorized. For a genuine model trial, use fresh tasks, the same starting commit and tool budget for each model, independent acceptance tests and a cost ceiling. Include failed launches, rework and reviews in the cost of each verified delivery. A worker that passes its fixture but never reaches review is an orchestration failure. A patch that fails an independent criterion with complete instructions is a candidate for stronger reasoning or a narrower repair step.

## Paired model and two-worker checks

[Local results](LOCAL_EVAL.md) include all incomplete responses in the denominator. Adding a concrete failing example and tightening output helped on this small sample. Giving builders specific observed test names costs no new run. Acceptance, landing and postmerge proof remain external to the model.

The 9d5b32855f run used scripts/sampo_trial.py --count 500 --batch 25 --width 2 in a private, offline clone. Twenty batches verified 500 distinct fixture tasks. A separate reader sampled the active ledgers every 0.7 s, with one-second event resolution. Percentiles use nearest ranks. For 500 observations per stage, creation to launch took 12/21 s at p50/p95, lane creation to launch 0/1 s, launch to verifying 1/1 s, and verifying to landing 3/5 s. For 484 observations, landing to done took 1/1 s. The other sixteen final events disappeared when the successful disposable batches were removed before the reader sampled them. The reader saw 828 resource samples over 588.8 seconds, 978.65 cumulative CPU seconds for the parent and reaped children, at most eight subprocesses and 358 MiB aggregate sampled RSS including shared pages. This is a partial process-tree sample.

The 500-task serial run took 396.357 seconds on an earlier revision. Two-worker wall time was 55% higher. Worktree and handoff costs matter when the worker is nearly instantaneous. The versions and worker paths differ. Do not infer the best width for real repair sessions from either test.

## Stage replay through December 15 at 04:00 UTC

I replayed Sampo's own ledger from December 8 at 04:00 UTC, excluding probes. The stage report in sampo cost --stages and the daily digest now use flowreport.stage_scorecard. The seven-day sample contained 17,801 relevant events. Aggregation took 0.05 s after reading them.

|Stage|Distinct tasks|Starts|First passes|Retries|Retries per task|Unresolved|
|---|---:|---:|---:|---:|---:|---:|
|Plan|742|1,740|525|998|1.345|0|
|Build|786|1,302|183|516|0.656|916|
|Review|474|1,820|21|1,346|2.840|465|
|Accept|435|1,209|85|774|1.779|0|
|Land|613|1,082|314|469|0.765|0|
|Close|813|4,049|122|3,236|3.980|0|

Each stage counts the first observation of each task in the window once across all models. A later attempt adds a retry. A task can begin before the window. Stages have different populations, so the columns cannot be multiplied into an end-to-end yield.

* Builds start with run_lane or run_serial and pass on run_return or an explicit builder_mark return. Exit zero alone earns no pass. The old launch events lack model identity. Reviews start with pilot_review. A reviewed event passes, pilot_changes or pilot_exception fails, and several different recorded review models count as mixed. Unresolved attempts have no matching terminal event. They could indicate incomplete logging.
* Plan, accept, land and close infer starts from decisions, so missing attempts here are invisible. Plan uses plan gate decisions, acceptance uses accepted or refusal, and land counts each distinct lane_landed member and recorded refusals. Close counts task_done at any grade and refusals. Distinct gaps in a finish with the same task and timestamp count together, an approximation. Use the independent verification measure for delivery.
* Among 4,818 gate refusals, 1,482 were missing close fields, 930 were close audit failures and 771 were acceptance gaps. The missing fields came from 59 task, location and message combinations, all at land. Of these, 38 repeated more than three times and one reached 48. A ceiling of three per combination would exclude 1,341 events. That is an upper bound on avoidable repeats because a tip or evidence change earns fresh attempts. The fixed-input test reduced drafts from six to three.

## Two-worker repeat on December 15 UTC

At 3d5255fe0f the same isolated command, `python3 scripts/sampo_trial.py --count 500 --batch 25 --width 2`, passed 20 fresh batches between 11:14 and 11:26 UTC. Each reached two workers. The harness checked 500 launches, 500 exited sessions, 500 verified outcomes, a fail-then-pass command per brief and each resulting file in Git. No stalls, retries, unmatched launches or remaining blocks. Total time was 638.368 s including setup, with 560.652 s inside the batch run commands. The elapsed time was 3.6% longer than 616.081 s. Other tests were running. There is no controlled speed comparison.

|Stage|Measured tasks|p50 seconds|p95 seconds|
|---|---:|---:|---:|
|Created to launch|500|13|22|
|Lane created to launch|500|0|1|
|Launch to verifying|500|1|1|
|Verifying to landing|500|3|5|
|Landing to done|489|1|1|
|Created to done|489|17|28|

The independent reader sampled every 0.7 s and used the first event of each kind per batch and task with one-second timestamps and nearest ranks. It missed 11 final events before fixture teardown. The harness inspected each full ledger before teardown. Over 625.8 s, 877 samples showed at most nine subprocesses, 384.3 MiB peak summed RSS including shared pages and at least 22.2 GiB host memory available. The change in cumulative process and reaped child CPU time was 969.46 s. No inference or novel programming was involved.

At fae4046784 all 48 tests from 24 pairs passed together in 39.710 s. Historical calibration independently tested both the parent and fix for each pair. The added cases cover acceptance preservation, scope timeouts, legacy suite reruns, ledger rotation and uncertain trial merges. Keep these cases out of blind model evaluation.

## Recovery across a worker interruption

The queue already preserved the failure reason on a kept task. Its normal session used that reason, while the named worker path cleared it without showing it to the worker. The first worker step now gets the same bounded evidence inside the task data. The next failure gets an independent check. After three matching failed results, the harness stops or uses a separately configured escalation target. The journal records a fingerprint and count so rechecking a completed attempt on resume cannot consume a second attempt. The harness still requires current verification before completion.

The controlled worker used one call with recovery evidence and four without it. Its script was written to depend on that evidence. This demonstrates that information reaches the worker. Whether a small model can use the evidence reliably needs a separate comparison on unseen tasks. No real Sampo worker examples were available in the 18 execution journals inspected.

## Reviewed bundle transfers

The proposed `sampo edit --series` mode serves a supervised integration owner. Start with a clean checkout on the reviewed destination branch, an active task with the intended scope and an independent review of the source commits and resulting group trees. Keep the builder pause and project holds intact.

Store one JSON manifest beside its local bundles. Its `base` is the full destination commit ID. Its `branch` is the short destination branch name. Its `groups` array is ordered. Each group contains `bundle` (a sibling file name), `base` (the source parent), `tip` (the advertised source commit) and `tree` (the expected cumulative tree after applying this group on the destination). Use full 40-character lowercase IDs. A group may have the same source parent as another group. The intermediate tree must include all preceding groups.

1. Run `sampo edit --series "$MANIFEST" --json` to preview the transfer. Compare its branch, base, total and tree with the reviewed record. The preview builds a private index and checks every group without requiring an active task scope. It writes no destination files or refs.
2. Check that the approval covers the exact manifest and that verification passed for the intended final tree. The printed digest identifies the input. It does not confer review or approval.
3. The integration owner can run `sampo edit --series "$MANIFEST" --apply-series "$REVIEWED_SHA256"` on the supervised checkout. Every pending commit requires a nonempty task scope, including after resumption. List the reviewed files on the task. Each commit must match the path rules and expected bytes. Changes to any path containing a `.gitattributes` or `.githooks` component require separate review outside this transfer. Hooks remain enabled. A busy index gets three attempts. An unrelated failure stops the series immediately.
4. If interrupted, compare the last verified count and reported HEAD with `git status --short` and the reviewed trees. An unverified prefix needs investigation. Once the cause is resolved, rerun the preview and use the same reviewed digest. Resume requires an exact history prefix and a matching pending record for any partial writes. After a stop at the final commit, a matching apply retires the pending record without adding another commit. Preview leaves that record intact. Keep unrelated changes separate. Never delete a lock to force progress.
5. Compare the final tree, rerun the destination checks and record independent task evidence. A published commit alone cannot close a task.

The transfer accepts linear changes to regular UTF-8 files without mode changes. A new file must be non-executable, in scope, in an existing directory and absent even from untracked files. Ignored paths are refused. Git records intent to add before committing only the reviewed paths. An interruption can leave that intent and pending edits visible for inspection and resume. Removals, merges, mode changes, private additions and tree mismatches require separate review. Stop before publishing a partial interpretation of the manifest. To undo a completed transfer, revert the receiving commits in reverse order and rerun the same checks.

## Lowering repeated tool output

Use `sampo cost --tool-price` to rank the estimated cost of carrying tool results forward. For a named Python change, prepare one definition in a file. The edit command checks the active task's scope and the resulting Python before writing. The two examples below show previews. Leave out the dry-run flag to apply a reviewed change.

```sh
sampo edit --replace-fn module.py::Queue.resume --from method.py --dry-run
sampo edit --append test_module.py --from regression.py --dry-run
```

To compare command discovery across windows, use the [lookup report](BASELINE.md#december-15--repeated-tool-context-and-command-discovery). Include both session counts and rates. A changed mix of main and subagent sessions affects the combined number.
